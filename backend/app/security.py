"""Password hashing (PBKDF2-HMAC-SHA256), JWT issuing/verification, and
identity resolution.

Two identity mechanisms:

* JWT bearer tokens (register/login) -- the full auth flow, always available
  through the /auth endpoints.
* Anonymous per-browser identities via the ``X-Anon-Id`` header: the frontend
  generates a UUID once, stores it in localStorage, and sends it on every
  request; the backend get-or-creates a lightweight user for it.  This powers
  the frictionless demo flow -- no login required in the UI.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import re
import time

import jwt
from fastapi import Depends, Header, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .config import get_settings

PBKDF2_ITERATIONS = 260_000

ANON_ID_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
# Anonymous users are stored with this prefix; it can never collide with a
# registered account because EmailStr rejects it at the /auth endpoints, and
# the unusable password hash "!" fails verify_password.
ANON_EMAIL_PREFIX = "anon:"


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return (
        f"pbkdf2_sha256${PBKDF2_ITERATIONS}$"
        f"{base64.b64encode(salt).decode()}${base64.b64encode(digest).decode()}"
    )


def verify_password(password: str, stored: str) -> bool:
    try:
        _, iterations_s, salt_b64, digest_b64 = stored.split("$")
        salt = base64.b64decode(salt_b64)
        expected = base64.b64decode(digest_b64)
        actual = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, int(iterations_s)
        )
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def create_access_token(email: str) -> str:
    s = get_settings()
    now = int(time.time())
    payload = {
        "sub": email,
        "iat": now,
        "exp": now + s.jwt_expiry_minutes * 60,
        "iss": "options-research-copilot",
    }
    return jwt.encode(payload, s.jwt_secret, algorithm=s.jwt_algorithm)


def decode_token(token: str) -> dict:
    s = get_settings()
    return jwt.decode(
        token,
        s.jwt_secret,
        algorithms=[s.jwt_algorithm],
        issuer="options-research-copilot",
    )


_bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> str:
    """FastAPI dependency: returns the authenticated user's email."""
    if credentials is None:
        raise HTTPException(status_code=401, detail="Missing bearer token")
    try:
        payload = decode_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    email = payload.get("sub")
    if not email:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    request.state.user_email = email
    return email


async def get_current_identity(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    anon_id: str | None = Header(default=None, alias="X-Anon-Id"),
) -> str:
    """FastAPI dependency: resolve the caller's identity.

    A valid JWT bearer token wins; otherwise a well-formed ``X-Anon-Id``
    header (8-64 chars of A-Za-z0-9_-) get-or-creates a lightweight anonymous
    user.  Neither -> 401.  Returns the identity string ("email" for JWT
    users, "anon:<id>" for anonymous users).
    """
    if credentials is not None:
        return await get_current_user(request, credentials)

    if anon_id and ANON_ID_RE.fullmatch(anon_id):
        from .storage import get_store  # local import to avoid a cycle

        identity = f"{ANON_EMAIL_PREFIX}{anon_id}"
        store = get_store()
        if store.get_user(identity) is None:
            # "!" is an unusable password hash: verify_password always fails.
            store.create_user(identity, "!")
        request.state.user_email = identity
        return identity

    raise HTTPException(
        status_code=401,
        detail=(
            "Provide a bearer token or an X-Anon-Id header "
            "(8-64 chars of A-Za-z0-9_-)"
        ),
    )
