"""Dense embedder abstraction.

The demo ships with ``HashedTfidfEmbedder`` -- a deterministic, dependency-free
embedder that maps word unigrams/bigrams and character trigrams into a fixed
512-dim space via feature hashing, weighted by IDF learned from the corpus at
ingest time.  It is fast, fully local, and reproducible, which is exactly what
we want for a self-contained demo and for CI.

Production slot
---------------
Swap in a real neural embedder by implementing ``Embedder`` and wiring it in
``get_embedder()``.  Typical choices:

* ``sentence-transformers`` (e.g. ``all-MiniLM-L6-v2``) for local inference
* OpenAI ``text-embedding-3-small`` / Voyage ``voyage-3`` via API

The rest of the pipeline (storage, hybrid fusion, re-ranking, eval harness)
is embedder-agnostic; only ``dim`` and ``embed()`` matter.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np

_WORD_RE = re.compile(r"[a-z0-9]+(?:[\-'][a-z0-9]+)?")

STOPWORDS = frozenset(
    """a an and are as at be by for from has have how in is it its of on or that the
    this to was what when where which who will with does do can could would should
    you your i we they he she them their our us if then than so not no yes into
    about over under between there here also more most some any each other""".split()
)


def tokenize(text: str) -> list[str]:
    return [t for t in _WORD_RE.findall(text.lower()) if t not in STOPWORDS]


def _hash_index(feature: str, dim: int) -> tuple[int, float]:
    digest = hashlib.md5(feature.encode("utf-8")).digest()
    idx = int.from_bytes(digest[:4], "little") % dim
    sign = 1.0 if digest[4] % 2 == 0 else -1.0
    return idx, sign


class Embedder(ABC):
    dim: int

    @abstractmethod
    def embed(self, texts: list[str]) -> np.ndarray:
        """Return an (n, dim) float32 matrix of L2-normalised embeddings."""


class HashedTfidfEmbedder(Embedder):
    """IDF-weighted hashed n-gram embedder (deterministic, no model weights)."""

    def __init__(self, dim: int = 512, idf: dict[str, float] | None = None) -> None:
        self.dim = dim
        self.idf: dict[str, float] = idf or {}

    # ---- fitting ---------------------------------------------------------
    def fit(self, corpus_texts: list[str]) -> None:
        n_docs = len(corpus_texts)
        df: dict[str, int] = {}
        for text in corpus_texts:
            for term in set(self._features(text)):
                df[term] = df.get(term, 0) + 1
        self.idf = {
            term: math.log((n_docs + 1) / (count + 1)) + 1.0
            for term, count in df.items()
        }

    @staticmethod
    def _features(text: str) -> list[str]:
        words = tokenize(text)
        feats = list(words)
        feats += [f"{a}_{b}" for a, b in zip(words, words[1:])]  # bigrams
        for w in words:
            if len(w) > 3:
                feats += [f"#{w[i:i + 3]}" for i in range(len(w) - 2)]  # char trigrams
        return feats

    # ---- embedding -------------------------------------------------------
    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for row, text in enumerate(texts):
            counts: dict[str, int] = {}
            for f in self._features(text):
                counts[f] = counts.get(f, 0) + 1
            for feat, tf in counts.items():
                idx, sign = _hash_index(feat, self.dim)
                weight = (1.0 + math.log(tf)) * self.idf.get(feat, 1.0)
                out[row, idx] += sign * weight
            norm = np.linalg.norm(out[row])
            if norm > 0:
                out[row] /= norm
        return out

    # ---- persistence -----------------------------------------------------
    def save(self, path: Path) -> None:
        path.write_text(json.dumps({"dim": self.dim, "idf": self.idf}), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "HashedTfidfEmbedder":
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(dim=data["dim"], idf=data["idf"])


def get_embedder(idf_path: Path | None = None) -> Embedder:
    """Factory. Extend here to return an API-backed embedder in production."""
    if idf_path is not None and idf_path.exists():
        return HashedTfidfEmbedder.load(idf_path)
    return HashedTfidfEmbedder()
