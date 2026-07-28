"""Re-ranker abstraction.

The demo ships ``LexicalProximityReranker``: a lightweight scorer that
combines (a) IDF-weighted query-term coverage, (b) term-proximity (how
tightly query terms cluster in the passage), and (c) exact-bigram matches.
It is deterministic and dependency-free, standing in for a neural
cross-encoder in this fully-local build.

Production slot
---------------
Implement ``Reranker.score`` with a real cross-encoder for a large quality
jump, e.g.:

* ``sentence-transformers`` CrossEncoder ``ms-marco-MiniLM-L-6-v2`` (local)
* Cohere Rerank v3 / Voyage rerank-2 (API)

``HybridRetriever`` only calls ``score(query, texts) -> list[float]``.
"""
from __future__ import annotations

import math
from abc import ABC, abstractmethod

from .embedder import tokenize


class Reranker(ABC):
    @abstractmethod
    def score(self, query: str, texts: list[str]) -> list[float]:
        """Higher is more relevant."""


class LexicalProximityReranker(Reranker):
    def __init__(self, df: dict[str, int] | None = None, n_docs: int = 0) -> None:
        # Optional corpus stats let coverage be IDF-weighted.
        self.df = df or {}
        self.n_docs = n_docs

    def _idf(self, term: str) -> float:
        if not self.n_docs:
            return 1.0
        df = self.df.get(term, 0)
        return math.log((self.n_docs + 1) / (df + 1)) + 1.0

    def score(self, query: str, texts: list[str]) -> list[float]:
        q_terms = tokenize(query)
        q_set = set(q_terms)
        q_bigrams = set(zip(q_terms, q_terms[1:]))
        scores: list[float] = []
        for text in texts:
            d_terms = tokenize(text)
            d_set = set(d_terms)
            if not q_set or not d_terms:
                scores.append(0.0)
                continue

            # (a) IDF-weighted coverage of query terms
            total_w = sum(self._idf(t) for t in q_set)
            hit_w = sum(self._idf(t) for t in q_set if t in d_set)
            coverage = hit_w / total_w if total_w else 0.0

            # (b) proximity: minimal window in the doc containing the matched
            # query terms (tighter window -> higher score)
            positions: dict[str, list[int]] = {}
            for i, t in enumerate(d_terms):
                if t in q_set:
                    positions.setdefault(t, []).append(i)
            matched = list(positions)
            proximity = 0.0
            if len(matched) >= 2:
                window = self._min_window(positions)
                proximity = len(matched) / (1.0 + math.log1p(window))
            elif len(matched) == 1:
                proximity = 0.25

            # (c) exact bigram hits
            d_bigrams = set(zip(d_terms, d_terms[1:]))
            bigram_hits = len(q_bigrams & d_bigrams)
            bigram_score = bigram_hits / (len(q_bigrams) or 1)

            scores.append(2.0 * coverage + 1.0 * proximity + 1.5 * bigram_score)
        return scores

    @staticmethod
    def _min_window(positions: dict[str, list[int]]) -> int:
        """Smallest span of doc positions covering one occurrence of each term."""
        events = sorted(
            (pos, term) for term, plist in positions.items() for pos in plist
        )
        need = len(positions)
        have: dict[str, int] = {}
        best = events[-1][0] - events[0][0] if events else 0
        left = 0
        for right in range(len(events)):
            term = events[right][1]
            have[term] = have.get(term, 0) + 1
            while len(have) == need:
                best = min(best, events[right][0] - events[left][0])
                lterm = events[left][1]
                have[lterm] -= 1
                if have[lterm] == 0:
                    del have[lterm]
                left += 1
        return best


def get_reranker(df: dict[str, int] | None = None, n_docs: int = 0) -> Reranker:
    """Factory. Extend here to return a neural cross-encoder in production."""
    return LexicalProximityReranker(df=df, n_docs=n_docs)
