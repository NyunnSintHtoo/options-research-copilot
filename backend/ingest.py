"""Corpus ingestion: chunk markdown docs, fit the embedder, build the index.

Usage (from backend/):
    python ingest.py

Chunking strategy: every ``## Section`` in every ``corpus/*.md`` file becomes
one chunk (heading + body).  Chunk ids are stable slugs -- ``doc::section`` --
so the eval benchmark can reference them across re-ingests.

The embedder's IDF table is fitted on the corpus and persisted next to the
index so queries at serve time use identical weights.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from app.config import CORPUS_DIR, DATA_DIR, get_settings
from app.retrieval.embedder import HashedTfidfEmbedder
from app.retrieval.hybrid import IDF_PATH, reset_retriever
from app.storage import Chunk, get_store

_SECTION_RE = re.compile(r"^## +(.+?)\s*$", re.MULTILINE)


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug


def load_chunks(corpus_dir: Path | None = None) -> list[Chunk]:
    corpus_dir = corpus_dir or CORPUS_DIR
    chunks: list[Chunk] = []
    for path in sorted(corpus_dir.glob("*.md")):
        doc_slug = slugify(path.stem)
        text = path.read_text(encoding="utf-8")
        matches = list(_SECTION_RE.finditer(text))
        for i, m in enumerate(matches):
            section = m.group(1).strip()
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[start:end].strip()
            if not body:
                continue
            chunks.append(
                Chunk(
                    id=f"{doc_slug}::{slugify(section)}",
                    doc=path.stem,
                    section=section,
                    text=f"{section}. {body}",
                )
            )
    return chunks


def main() -> int:
    settings = get_settings()
    chunks = load_chunks()
    if not chunks:
        print(f"No chunks found under {CORPUS_DIR}", file=sys.stderr)
        return 1

    print(f"Loaded {len(chunks)} chunks from {len(set(c.doc for c in chunks))} documents.")

    embedder = HashedTfidfEmbedder(dim=settings.embedding_dim)
    embedder.fit([c.text for c in chunks])
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    embedder.save(IDF_PATH)
    print(f"Fitted embedder ({settings.embedding_dim}-dim) -> {IDF_PATH}")

    embeddings = embedder.embed([c.text for c in chunks])
    store = get_store()
    store.replace_chunks(
        chunks,
        embeddings,
        meta={
            "n_chunks": len(chunks),
            "n_docs": len(set(c.doc for c in chunks)),
            "embedding_dim": settings.embedding_dim,
            "embedder": "hashed-tfidf",
        },
    )
    reset_retriever()
    backend = "pgvector" if settings.database_url else "sqlite"
    print(f"Indexed {store.count_chunks()} chunks into {backend} store.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
