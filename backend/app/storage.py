"""Storage abstraction.

Two interchangeable backends implement the same interface:

* ``SqliteStore``   -- zero-dependency local mode.  Chunks + users live in a
  SQLite file; embeddings are stored as BLOBs and vector search is a NumPy
  cosine-similarity scan (fine for a ~100-chunk corpus).
* ``PgVectorStore`` -- production mode, selected when ``DATABASE_URL`` is
  set.  Uses Postgres with the pgvector extension; vector search is a real
  ``ORDER BY embedding <=> $1`` query so it scales to millions of chunks.

Both stores expose identical methods, so every router is backend-agnostic.
"""
from __future__ import annotations

import json
import sqlite3
import threading
import time
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from .config import DATA_DIR, get_settings


@dataclass
class Chunk:
    id: str
    doc: str
    section: str
    text: str
    tokens: list[str] = field(default_factory=list)


# --------------------------------------------------------------------------
# SQLite backend (default, fully local)
# --------------------------------------------------------------------------
class SqliteStore:
    def __init__(self, path: str | None = None) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.path = path or str(DATA_DIR / "orc.sqlite3")
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._init_schema()
        # In-memory vector matrix for fast cosine scans.
        self._ids: list[str] = []
        self._matrix: np.ndarray | None = None
        self._chunks: dict[str, Chunk] = {}
        self._load_cache()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    email TEXT PRIMARY KEY,
                    password_hash TEXT NOT NULL,
                    created_at REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS chunks (
                    id TEXT PRIMARY KEY,
                    doc TEXT NOT NULL,
                    section TEXT NOT NULL,
                    text TEXT NOT NULL,
                    embedding BLOB NOT NULL
                );
                CREATE TABLE IF NOT EXISTS meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                """
            )
            self._conn.commit()

    def _load_cache(self) -> None:
        rows = self._conn.execute(
            "SELECT id, doc, section, text, embedding FROM chunks ORDER BY id"
        ).fetchall()
        self._ids = [r[0] for r in rows]
        self._chunks = {
            r[0]: Chunk(id=r[0], doc=r[1], section=r[2], text=r[3]) for r in rows
        }
        if rows:
            self._matrix = np.vstack(
                [np.frombuffer(r[4], dtype=np.float32) for r in rows]
            )
        else:
            self._matrix = None

    # --- users -----------------------------------------------------------
    def create_user(self, email: str, password_hash: str) -> bool:
        with self._lock:
            try:
                self._conn.execute(
                    "INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)",
                    (email, password_hash, time.time()),
                )
                self._conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def get_user(self, email: str) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT email, password_hash FROM users WHERE email = ?", (email,)
        ).fetchone()
        if row is None:
            return None
        return {"email": row[0], "password_hash": row[1]}

    # --- chunks ----------------------------------------------------------
    def replace_chunks(
        self, chunks: list[Chunk], embeddings: np.ndarray, meta: dict[str, Any]
    ) -> None:
        assert len(chunks) == embeddings.shape[0]
        with self._lock:
            self._conn.execute("DELETE FROM chunks")
            for chunk, vec in zip(chunks, embeddings):
                self._conn.execute(
                    "INSERT INTO chunks (id, doc, section, text, embedding) VALUES (?, ?, ?, ?, ?)",
                    (
                        chunk.id,
                        chunk.doc,
                        chunk.section,
                        chunk.text,
                        np.asarray(vec, dtype=np.float32).tobytes(),
                    ),
                )
            self._conn.execute(
                "INSERT OR REPLACE INTO meta (key, value) VALUES ('index_meta', ?)",
                (json.dumps(meta),),
            )
            self._conn.commit()
        self._load_cache()

    def get_meta(self) -> dict[str, Any] | None:
        row = self._conn.execute(
            "SELECT value FROM meta WHERE key = 'index_meta'"
        ).fetchone()
        return json.loads(row[0]) if row else None

    def all_chunks(self) -> list[Chunk]:
        return [self._chunks[cid] for cid in self._ids]

    def get_chunk(self, chunk_id: str) -> Chunk | None:
        return self._chunks.get(chunk_id)

    def count_chunks(self) -> int:
        return len(self._ids)

    def vector_search(self, query_vec: np.ndarray, k: int) -> list[tuple[str, float]]:
        """Cosine-similarity scan over the in-memory matrix."""
        if self._matrix is None or not len(self._ids):
            return []
        q = np.asarray(query_vec, dtype=np.float32)
        qn = np.linalg.norm(q)
        if qn == 0:
            return []
        norms = np.linalg.norm(self._matrix, axis=1)
        norms[norms == 0] = 1e-9
        sims = (self._matrix @ q) / (norms * qn)
        order = np.argsort(-sims)[:k]
        return [(self._ids[i], float(sims[i])) for i in order]

    def close(self) -> None:
        self._conn.close()


# --------------------------------------------------------------------------
# Postgres + pgvector backend (production)
# --------------------------------------------------------------------------
class PgVectorStore:
    """Same interface, backed by Postgres + pgvector.

    Requires ``pip install psycopg[binary] pgvector`` and a database with
    ``CREATE EXTENSION vector``.  The ``<=>`` operator is pgvector's cosine
    distance; similarity = 1 - distance.
    """

    def __init__(self, dsn: str, dim: int = 512) -> None:
        import psycopg  # imported lazily; only needed in production mode

        self._psycopg = psycopg
        self.dsn = dsn
        self.dim = dim
        self._init_schema()

    def _connect(self):
        return self._psycopg.connect(self.dsn)

    def _init_schema(self) -> None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    email TEXT PRIMARY KEY,
                    password_hash TEXT NOT NULL,
                    created_at DOUBLE PRECISION NOT NULL
                )
                """
            )
            cur.execute(
                f"""
                CREATE TABLE IF NOT EXISTS chunks (
                    id TEXT PRIMARY KEY,
                    doc TEXT NOT NULL,
                    section TEXT NOT NULL,
                    text TEXT NOT NULL,
                    embedding vector({self.dim}) NOT NULL
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )
            conn.commit()

    @staticmethod
    def _vec_literal(vec: np.ndarray) -> str:
        return "[" + ",".join(f"{x:.6f}" for x in np.asarray(vec, dtype=float)) + "]"

    # --- users -----------------------------------------------------------
    def create_user(self, email: str, password_hash: str) -> bool:
        with self._connect() as conn, conn.cursor() as cur:
            try:
                cur.execute(
                    "INSERT INTO users (email, password_hash, created_at) VALUES (%s, %s, %s)",
                    (email, password_hash, time.time()),
                )
                conn.commit()
                return True
            except self._psycopg.errors.UniqueViolation:
                conn.rollback()
                return False

    def get_user(self, email: str) -> dict[str, Any] | None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT email, password_hash FROM users WHERE email = %s", (email,)
            )
            row = cur.fetchone()
        if row is None:
            return None
        return {"email": row[0], "password_hash": row[1]}

    # --- chunks ----------------------------------------------------------
    def replace_chunks(
        self, chunks: list[Chunk], embeddings: np.ndarray, meta: dict[str, Any]
    ) -> None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("DELETE FROM chunks")
            for chunk, vec in zip(chunks, embeddings):
                cur.execute(
                    "INSERT INTO chunks (id, doc, section, text, embedding)"
                    " VALUES (%s, %s, %s, %s, %s::vector)",
                    (
                        chunk.id,
                        chunk.doc,
                        chunk.section,
                        chunk.text,
                        self._vec_literal(vec),
                    ),
                )
            cur.execute(
                "INSERT INTO meta (key, value) VALUES ('index_meta', %s)"
                " ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value",
                (json.dumps(meta),),
            )
            conn.commit()

    def get_meta(self) -> dict[str, Any] | None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT value FROM meta WHERE key = 'index_meta'")
            row = cur.fetchone()
        return json.loads(row[0]) if row else None

    def all_chunks(self) -> list[Chunk]:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT id, doc, section, text FROM chunks ORDER BY id")
            rows = cur.fetchall()
        return [Chunk(id=r[0], doc=r[1], section=r[2], text=r[3]) for r in rows]

    def get_chunk(self, chunk_id: str) -> Chunk | None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id, doc, section, text FROM chunks WHERE id = %s", (chunk_id,)
            )
            row = cur.fetchone()
        if row is None:
            return None
        return Chunk(id=row[0], doc=row[1], section=row[2], text=row[3])

    def count_chunks(self) -> int:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM chunks")
            return int(cur.fetchone()[0])

    def vector_search(self, query_vec: np.ndarray, k: int) -> list[tuple[str, float]]:
        lit = self._vec_literal(query_vec)
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id, 1 - (embedding <=> %s::vector) AS similarity"
                " FROM chunks ORDER BY embedding <=> %s::vector LIMIT %s",
                (lit, lit, k),
            )
            rows = cur.fetchall()
        return [(r[0], float(r[1])) for r in rows]

    def close(self) -> None:  # connections are per-call
        pass


# --------------------------------------------------------------------------
_store: SqliteStore | PgVectorStore | None = None
_store_lock = threading.Lock()


def get_store() -> SqliteStore | PgVectorStore:
    global _store
    with _store_lock:
        if _store is None:
            settings = get_settings()
            if settings.database_url:
                _store = PgVectorStore(settings.database_url, dim=settings.embedding_dim)
            else:
                _store = SqliteStore()
        return _store


def reset_store() -> None:
    """Test helper: drop the cached store so a fresh one is created."""
    global _store
    with _store_lock:
        if _store is not None:
            _store.close()
        _store = None
