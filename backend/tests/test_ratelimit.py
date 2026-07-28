from __future__ import annotations

from app.ratelimit import MemoryRateLimiter


def test_memory_limiter_allows_up_to_limit():
    limiter = MemoryRateLimiter(max_requests=5, window_seconds=60)
    for _ in range(5):
        allowed, _ = limiter.allow("user:a")
        assert allowed
    allowed, retry_after = limiter.allow("user:a")
    assert not allowed
    assert retry_after >= 1


def test_memory_limiter_keys_are_independent():
    limiter = MemoryRateLimiter(max_requests=2, window_seconds=60)
    assert limiter.allow("user:a")[0]
    assert limiter.allow("user:a")[0]
    assert not limiter.allow("user:a")[0]
    # a different user is unaffected
    assert limiter.allow("user:b")[0]


def test_window_expiry_frees_capacity(monkeypatch):
    import app.ratelimit as rl

    t = [1000.0]
    monkeypatch.setattr(rl.time, "monotonic", lambda: t[0])
    limiter = rl.MemoryRateLimiter(max_requests=2, window_seconds=10)
    assert limiter.allow("k")[0]
    assert limiter.allow("k")[0]
    assert not limiter.allow("k")[0]
    t[0] += 11  # advance beyond the window
    assert limiter.allow("k")[0]


def test_health_endpoint_reports_backends(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["chunks_indexed"] >= 100
    assert body["storage"] == "sqlite"
    assert body["rate_limit_backend"] == "memory"
    assert body["llm"] == "extractive-fallback"
