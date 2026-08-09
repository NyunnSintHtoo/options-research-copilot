from __future__ import annotations

import json

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import EVAL_DIR, get_settings
from .ratelimit import RateLimitMiddleware
from .routers import auth, chat, price, search
from .storage import get_store


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Options Research Copilot API",
        version="1.0.0",
        description=(
            "RAG assistant for options & derivatives research: hybrid retrieval "
            "(BM25 + dense + re-rank), agentic pricing (Black-Scholes / Monte "
            "Carlo), JWT auth, rate limiting."
        ),
    )

    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router)
    app.include_router(search.router)
    app.include_router(chat.router)
    app.include_router(price.router)

    @app.get("/health", tags=["ops"])
    def health() -> dict:
        store = get_store()
        return {
            "status": "ok",
            "chunks_indexed": store.count_chunks(),
            "storage": "pgvector" if settings.database_url else "sqlite",
            "rate_limit_backend": "redis" if settings.redis_url else "memory",
            "llm": (
                "anthropic"
                if settings.anthropic_api_key
                else "gemini" if settings.gemini_api_key else "extractive-fallback"
            ),
        }

    @app.get("/metrics/eval", tags=["ops"])
    def eval_metrics() -> dict:
        """Serves the latest benchmark results (produced by eval/run_eval.py)."""
        path = EVAL_DIR / "results.json"
        if not path.exists():
            return {"available": False, "hint": "Run backend/eval/run_eval.py first."}
        return {"available": True, **json.loads(path.read_text(encoding="utf-8"))}

    return app


app = create_app()
