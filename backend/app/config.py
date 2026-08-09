"""Central configuration.

Everything is driven by environment variables so the same code runs:
  - fully local  (SQLite + in-process rate limiting, no API keys)
  - production   (Postgres/pgvector + Redis + Anthropic API)
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel

BACKEND_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("ORC_DATA_DIR", BACKEND_DIR / "data"))
CORPUS_DIR = BACKEND_DIR / "corpus"
EVAL_DIR = BACKEND_DIR / "eval"


class Settings(BaseModel):
    # --- storage ---------------------------------------------------------
    # When set (e.g. postgresql://user:pw@host:5432/orc) the app uses
    # Postgres + pgvector.  When unset it falls back to SQLite + NumPy.
    database_url: str | None = os.environ.get("DATABASE_URL") or None
    # When set the rate limiter uses Redis sorted sets; otherwise an
    # in-process sliding window is used.
    redis_url: str | None = os.environ.get("REDIS_URL") or None

    # --- auth ------------------------------------------------------------
    jwt_secret: str = os.environ.get("JWT_SECRET", "dev-secret-change-me")
    jwt_algorithm: str = "HS256"
    jwt_expiry_minutes: int = int(os.environ.get("JWT_EXPIRY_MINUTES", "720"))

    # --- rate limiting ---------------------------------------------------
    rate_limit_requests: int = int(os.environ.get("RATE_LIMIT_REQUESTS", "60"))
    rate_limit_window_seconds: int = int(os.environ.get("RATE_LIMIT_WINDOW", "60"))

    # --- LLM (optional) --------------------------------------------------
    # Provider precedence for answer generation: Anthropic > Gemini > extractive.
    anthropic_api_key: str | None = os.environ.get("ANTHROPIC_API_KEY") or None
    anthropic_model: str = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5")
    gemini_api_key: str | None = os.environ.get("GEMINI_API_KEY") or None
    # flash-lite has the largest free-tier quota; override via GEMINI_MODEL.
    gemini_model: str = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash-lite")

    # --- retrieval -------------------------------------------------------
    embedding_dim: int = 512
    top_k_dense: int = 20
    top_k_bm25: int = 20
    top_k_final: int = 5

    cors_origins: list[str] = [
        o.strip()
        for o in os.environ.get(
            "CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
        ).split(",")
        if o.strip()
    ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
