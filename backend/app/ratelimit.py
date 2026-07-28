"""Sliding-window rate limiting middleware.

Two interchangeable backends:

* ``MemoryRateLimiter`` -- in-process deque per key (default, no services).
* ``RedisRateLimiter``  -- Redis sorted-set sliding window (selected when
  ``REDIS_URL`` is set), safe across multiple app replicas:
    ZREMRANGEBYSCORE key 0 (now - window)
    ZCARD key
    ZADD key now now:nonce
    EXPIRE key window

Keying: authenticated requests are limited per user (JWT ``sub``), anonymous
requests per client IP.
"""
from __future__ import annotations

import threading
import time
import uuid
from collections import deque

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from .config import get_settings
from .security import ANON_ID_RE, decode_token

EXEMPT_PATHS = {"/health", "/docs", "/openapi.json", "/redoc"}


class MemoryRateLimiter:
    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def allow(self, key: str) -> tuple[bool, int]:
        now = time.monotonic()
        with self._lock:
            dq = self._hits.setdefault(key, deque())
            cutoff = now - self.window
            while dq and dq[0] < cutoff:
                dq.popleft()
            if len(dq) >= self.max_requests:
                retry_after = int(dq[0] + self.window - now) + 1
                return False, max(retry_after, 1)
            dq.append(now)
            return True, 0


class RedisRateLimiter:
    def __init__(self, redis_url: str, max_requests: int, window_seconds: int) -> None:
        import redis  # lazy import; only needed when REDIS_URL is set

        self.client = redis.Redis.from_url(redis_url, decode_responses=True)
        self.max_requests = max_requests
        self.window = window_seconds

    def allow(self, key: str) -> tuple[bool, int]:
        now = time.time()
        rkey = f"ratelimit:{key}"
        pipe = self.client.pipeline()
        pipe.zremrangebyscore(rkey, 0, now - self.window)
        pipe.zcard(rkey)
        results = pipe.execute()
        count = int(results[1])
        if count >= self.max_requests:
            oldest = self.client.zrange(rkey, 0, 0, withscores=True)
            retry_after = 1
            if oldest:
                retry_after = int(oldest[0][1] + self.window - now) + 1
            return False, max(retry_after, 1)
        pipe = self.client.pipeline()
        pipe.zadd(rkey, {f"{now}:{uuid.uuid4().hex[:8]}": now})
        pipe.expire(rkey, self.window + 1)
        pipe.execute()
        return True, 0


def build_rate_limiter():
    s = get_settings()
    if s.redis_url:
        return RedisRateLimiter(s.redis_url, s.rate_limit_requests, s.rate_limit_window_seconds)
    return MemoryRateLimiter(s.rate_limit_requests, s.rate_limit_window_seconds)


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limiter=None) -> None:
        super().__init__(app)
        self.limiter = limiter or build_rate_limiter()

    @staticmethod
    def _client_key(request: Request) -> str:
        """Resolved identity: JWT sub, else X-Anon-Id, else client IP."""
        auth = request.headers.get("authorization", "")
        if auth.lower().startswith("bearer "):
            try:
                payload = decode_token(auth.split(" ", 1)[1])
                if payload.get("sub"):
                    return f"user:{payload['sub']}"
            except Exception:
                pass
        anon_id = request.headers.get("x-anon-id", "")
        if anon_id and ANON_ID_RE.fullmatch(anon_id):
            return f"anon:{anon_id}"
        host = request.client.host if request.client else "unknown"
        return f"ip:{host}"

    async def dispatch(self, request: Request, call_next):
        if request.method == "OPTIONS" or request.url.path in EXEMPT_PATHS:
            return await call_next(request)
        key = self._client_key(request)
        allowed, retry_after = self.limiter.allow(key)
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Slow down."},
                headers={"Retry-After": str(retry_after)},
            )
        return await call_next(request)
