"""BM25 (Okapi) implementation -- pure Python, no dependencies.

Standard Robertson/Sparck-Jones IDF with k1/b defaults tuned for short
technical passages.
"""
from __future__ import annotations

import math

from .embedder import tokenize


class BM25Index:
    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.doc_ids: list[str] = []
        self.doc_tokens: list[list[str]] = []
        self.doc_len: list[int] = []
        self.avgdl: float = 0.0
        self.df: dict[str, int] = {}
        self.n_docs: int = 0

    def fit(self, ids: list[str], texts: list[str]) -> None:
        self.doc_ids = list(ids)
        self.doc_tokens = [tokenize(t) for t in texts]
        self.doc_len = [len(toks) for toks in self.doc_tokens]
        self.n_docs = len(ids)
        self.avgdl = (sum(self.doc_len) / self.n_docs) if self.n_docs else 0.0
        self.df = {}
        for toks in self.doc_tokens:
            for term in set(toks):
                self.df[term] = self.df.get(term, 0) + 1

    def _idf(self, term: str) -> float:
        df = self.df.get(term, 0)
        return math.log((self.n_docs - df + 0.5) / (df + 0.5) + 1.0)

    def search(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        q_terms = tokenize(query)
        scores = [0.0] * self.n_docs
        for term in q_terms:
            idf = self._idf(term)
            if idf <= 0:
                continue
            for i, toks in enumerate(self.doc_tokens):
                tf = toks.count(term)
                if tf == 0:
                    continue
                dl = self.doc_len[i]
                denom = tf + self.k1 * (1 - self.b + self.b * dl / (self.avgdl or 1.0))
                scores[i] += idf * tf * (self.k1 + 1) / denom
        ranked = sorted(range(self.n_docs), key=lambda i: -scores[i])
        return [
            (self.doc_ids[i], scores[i]) for i in ranked[:k] if scores[i] > 0
        ]
