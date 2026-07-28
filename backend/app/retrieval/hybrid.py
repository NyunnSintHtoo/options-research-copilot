"""Hybrid retrieval pipeline.

    query ──> BM25 top-k ──┐
                           ├──> Reciprocal Rank Fusion ──> re-rank ──> top-5
    query ──> dense top-k ─┘

RRF (Cormack et al. 2009): score(d) = Σ 1 / (rrf_k + rank_i(d)); robust to
the incomparable score scales of BM25 vs cosine similarity.
"""
from __future__ import annotations

import threading
from dataclasses import dataclass

from ..config import DATA_DIR, get_settings
from ..storage import get_store
from .bm25 import BM25Index
from .embedder import HashedTfidfEmbedder, get_embedder
from .reranker import get_reranker

IDF_PATH = DATA_DIR / "embedder_idf.json"


@dataclass
class RetrievedChunk:
    id: str
    doc: str
    section: str
    text: str
    score: float
    bm25_rank: int | None
    dense_rank: int | None


class HybridRetriever:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.store = get_store()
        self.embedder = get_embedder(IDF_PATH)
        self.bm25 = BM25Index()
        chunks = self.store.all_chunks()
        self.bm25.fit([c.id for c in chunks], [c.text for c in chunks])
        self.reranker = get_reranker(df=self.bm25.df, n_docs=self.bm25.n_docs)
        # If the embedder was not fitted at ingest (fresh index), fit now.
        if isinstance(self.embedder, HashedTfidfEmbedder) and not self.embedder.idf:
            self.embedder.fit([c.text for c in chunks])

    # ------------------------------------------------------------------
    def bm25_only(self, query: str, k: int = 5) -> list[RetrievedChunk]:
        hits = self.bm25.search(query, k=k)
        return [self._to_chunk(cid, score, i + 1, None) for i, (cid, score) in enumerate(hits)]

    def dense_only(self, query: str, k: int = 5) -> list[RetrievedChunk]:
        qv = self.embedder.embed([query])[0]
        hits = self.store.vector_search(qv, k=k)
        return [self._to_chunk(cid, score, None, i + 1) for i, (cid, score) in enumerate(hits)]

    def search(
        self, query: str, k: int | None = None, rerank: bool = True, rrf_k: int = 60
    ) -> list[RetrievedChunk]:
        s = self.settings
        k = k or s.top_k_final
        bm25_hits = self.bm25.search(query, k=s.top_k_bm25)
        qv = self.embedder.embed([query])[0]
        dense_hits = self.store.vector_search(qv, k=s.top_k_dense)

        bm25_rank = {cid: i + 1 for i, (cid, _) in enumerate(bm25_hits)}
        dense_rank = {cid: i + 1 for i, (cid, _) in enumerate(dense_hits)}

        fused: dict[str, float] = {}
        for cid, rank in bm25_rank.items():
            fused[cid] = fused.get(cid, 0.0) + 1.0 / (rrf_k + rank)
        for cid, rank in dense_rank.items():
            fused[cid] = fused.get(cid, 0.0) + 1.0 / (rrf_k + rank)

        candidates = sorted(fused.items(), key=lambda x: -x[1])
        # keep a wider candidate pool for the re-ranker
        pool = candidates[: max(k * 3, 15)]

        if rerank and pool:
            texts = []
            ids = []
            for cid, _ in pool:
                chunk = self.store.get_chunk(cid)
                if chunk is not None:
                    ids.append(cid)
                    texts.append(chunk.text)
            rr_scores = self.reranker.score(query, texts)
            # Second-stage reciprocal rank fusion: combine the RRF-fused
            # ranking with the re-ranker's ranking *by rank*, which is robust
            # to the incomparable score scales of the two stages.
            fused_rank = {cid: i + 1 for i, (cid, _) in enumerate(pool)}
            rr_order = sorted(zip(ids, rr_scores), key=lambda x: -x[1])
            rr_rank = {cid: i + 1 for i, (cid, _) in enumerate(rr_order)}
            blended = [
                (
                    cid,
                    1.0 / (rrf_k + fused_rank[cid]) + 1.0 / (rrf_k + rr_rank[cid]),
                )
                for cid in ids
            ]
            blended.sort(key=lambda x: -x[1])
            final = blended[:k]
        else:
            final = pool[:k]

        return [
            self._to_chunk(cid, score, bm25_rank.get(cid), dense_rank.get(cid))
            for cid, score in final
        ]

    def _to_chunk(
        self, cid: str, score: float, b_rank: int | None, d_rank: int | None
    ) -> RetrievedChunk:
        chunk = self.store.get_chunk(cid)
        assert chunk is not None, f"chunk {cid} missing from store"
        return RetrievedChunk(
            id=chunk.id,
            doc=chunk.doc,
            section=chunk.section,
            text=chunk.text,
            score=round(float(score), 4),
            bm25_rank=b_rank,
            dense_rank=d_rank,
        )


_retriever: HybridRetriever | None = None
_lock = threading.Lock()


def get_retriever() -> HybridRetriever:
    global _retriever
    with _lock:
        if _retriever is None:
            _retriever = HybridRetriever()
        return _retriever


def reset_retriever() -> None:
    global _retriever
    with _lock:
        _retriever = None
