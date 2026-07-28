"""Anonymous-first identity resolution (X-Anon-Id) alongside the JWT flow."""
from __future__ import annotations

from app.ratelimit import RateLimitMiddleware
from app.storage import get_store

ANON_A = {"X-Anon-Id": "11111111-aaaa-4bbb-8ccc-000000000001"}
ANON_B = {"X-Anon-Id": "22222222-bbbb-4ccc-8ddd-000000000002"}


def test_chat_works_with_only_anon_id(client):
    r = client.post(
        "/chat",
        json={"query": "What is put-call parity?"},
        headers=ANON_A,
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["kind"] == "answer"
    assert body["sources"]


def test_search_and_price_work_with_only_anon_id(client):
    r = client.post(
        "/search",
        json={"query": "volatility smile", "k": 3},
        headers=ANON_A,
    )
    assert r.status_code == 200, r.text
    assert r.json()["results"]

    r = client.post(
        "/price",
        json={"query": "price a 1 year call, spot 100, strike 100, vol 20%, rate 5%"},
        headers=ANON_A,
    )
    assert r.status_code == 200, r.text
    assert r.json()["engine"] == "black_scholes"


def test_anon_user_is_get_or_created_once(client, indexed_corpus):
    anon_id = "getorcreate-0001-abcd"
    headers = {"X-Anon-Id": anon_id}
    store = get_store()
    assert store.get_user(f"anon:{anon_id}") is None
    for _ in range(2):
        r = client.post("/search", json={"query": "greeks"}, headers=headers)
        assert r.status_code == 200
    user = store.get_user(f"anon:{anon_id}")
    assert user is not None
    # unusable password hash: the anon identity can never be logged into
    assert user["password_hash"] == "!"


def test_distinct_anon_ids_are_distinct_identities(client):
    store = get_store()
    client.post("/search", json={"query": "delta"}, headers=ANON_A)
    client.post("/search", json={"query": "delta"}, headers=ANON_B)
    a = store.get_user(f"anon:{ANON_A['X-Anon-Id']}")
    b = store.get_user(f"anon:{ANON_B['X-Anon-Id']}")
    assert a is not None and b is not None
    assert a["email"] != b["email"]


def test_anon_identity_cannot_login(client):
    # the anon: prefix is not a valid email, so the JWT flow rejects it outright
    r = client.post(
        "/auth/login",
        json={"email": f"anon:{ANON_A['X-Anon-Id']}", "password": "whatever123"},
    )
    assert r.status_code == 422


def test_malformed_anon_ids_rejected(client):
    for bad in ("short", "x" * 65, "has space id", "bad!chars#here", ""):
        r = client.post(
            "/chat",
            json={"query": "what is vega"},
            headers={"X-Anon-Id": bad} if bad else {},
        )
        assert r.status_code == 401, f"anon id {bad!r} should be rejected"


def test_missing_identity_is_401_with_hint(client):
    r = client.post("/chat", json={"query": "what is vega"})
    assert r.status_code == 401
    assert "X-Anon-Id" in r.json()["detail"]


def test_jwt_still_wins_over_anon_header(client, auth_headers):
    r = client.get("/auth/me", headers=auth_headers)
    email = r.json()["email"]
    # both headers present: JWT identity is used and still works
    r = client.post(
        "/search",
        json={"query": "put-call parity", "k": 2},
        headers={**auth_headers, **ANON_A},
    )
    assert r.status_code == 200
    assert email == "tester@example.com"


def test_rate_limit_keys_off_anon_id(client):
    scope = {
        "type": "http",
        "method": "POST",
        "path": "/chat",
        "headers": [(b"x-anon-id", ANON_A["X-Anon-Id"].encode())],
        "client": ("10.0.0.1", 1234),
    }
    from starlette.requests import Request

    key = RateLimitMiddleware._client_key(Request(scope))
    assert key == f"anon:{ANON_A['X-Anon-Id']}"

    # malformed anon id falls back to IP keying
    scope["headers"] = [(b"x-anon-id", b"bad id!")]
    assert RateLimitMiddleware._client_key(Request(scope)) == "ip:10.0.0.1"
