from __future__ import annotations

from app.security import hash_password, verify_password


def test_password_hash_roundtrip():
    stored = hash_password("s3cret-password")
    assert verify_password("s3cret-password", stored)
    assert not verify_password("wrong-password", stored)
    assert not verify_password("s3cret-password", "malformed-hash")


def test_register_login_me_flow(client):
    email = "flow@example.com"
    r = client.post("/auth/register", json={"email": email, "password": "longenough1"})
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == email
    assert body["token_type"] == "bearer"

    r = client.post("/auth/login", json={"email": email, "password": "longenough1"})
    assert r.status_code == 200
    token = r.json()["access_token"]

    r = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == email


def test_duplicate_registration_conflict(client):
    payload = {"email": "dupe@example.com", "password": "longenough1"}
    assert client.post("/auth/register", json=payload).status_code == 201
    assert client.post("/auth/register", json=payload).status_code == 409


def test_wrong_password_rejected(client):
    client.post("/auth/register", json={"email": "wp@example.com", "password": "longenough1"})
    r = client.post("/auth/login", json={"email": "wp@example.com", "password": "not-the-password"})
    assert r.status_code == 401


def test_short_password_rejected(client):
    r = client.post("/auth/register", json={"email": "short@example.com", "password": "short"})
    assert r.status_code == 422


def test_protected_routes_require_token(client):
    assert client.get("/auth/me").status_code == 401
    assert client.post("/search", json={"query": "what is delta"}).status_code == 401
    assert client.post("/chat", json={"query": "what is delta"}).status_code == 401
    assert client.post("/price", json={"query": "price a call"}).status_code == 401


def test_garbage_token_rejected(client):
    r = client.get("/auth/me", headers={"Authorization": "Bearer not.a.jwt"})
    assert r.status_code == 401
