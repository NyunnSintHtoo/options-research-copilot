"""Test fixtures.

Environment is pinned BEFORE any app import so the module-level config
(DATA_DIR, rate limits, JWT secret) picks up test values: the SQLite index
and embedder IDF live in a throwaway temp directory, and the rate limit is
high enough not to interfere with the suite.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

_TMP = tempfile.mkdtemp(prefix="orc-test-")
os.environ["ORC_DATA_DIR"] = _TMP
os.environ["RATE_LIMIT_REQUESTS"] = "100000"
os.environ["JWT_SECRET"] = "test-secret"
os.environ.pop("DATABASE_URL", None)
os.environ.pop("REDIS_URL", None)
os.environ.pop("ANTHROPIC_API_KEY", None)
os.environ.pop("GEMINI_API_KEY", None)

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.retrieval.embedder import HashedTfidfEmbedder  # noqa: E402
from app.retrieval.hybrid import IDF_PATH, reset_retriever  # noqa: E402
from app.storage import get_store, reset_store  # noqa: E402
from ingest import load_chunks  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def indexed_corpus():
    """Ingest the real corpus into the temp SQLite store once per session."""
    reset_store()
    reset_retriever()
    chunks = load_chunks()
    embedder = HashedTfidfEmbedder(dim=512)
    embedder.fit([c.text for c in chunks])
    IDF_PATH.parent.mkdir(parents=True, exist_ok=True)
    embedder.save(IDF_PATH)
    store = get_store()
    store.replace_chunks(
        chunks, embedder.embed([c.text for c in chunks]), meta={"n_chunks": len(chunks)}
    )
    reset_retriever()
    yield store


@pytest.fixture(scope="session")
def client(indexed_corpus):
    from app.main import create_app

    return TestClient(create_app())


@pytest.fixture(scope="session")
def auth_headers(client):
    resp = client.post(
        "/auth/register",
        json={"email": "tester@example.com", "password": "hunter2hunter2"},
    )
    assert resp.status_code == 201, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
