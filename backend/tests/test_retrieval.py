from __future__ import annotations

import numpy as np

from app.retrieval.embedder import HashedTfidfEmbedder, tokenize
from app.retrieval.hybrid import get_retriever


def test_corpus_indexed_to_target_size(indexed_corpus):
    assert indexed_corpus.count_chunks() >= 100


def test_tokenizer_drops_stopwords():
    toks = tokenize("What is the delta of an option?")
    assert "delta" in toks and "option" in toks
    assert "the" not in toks and "of" not in toks


def test_embedder_deterministic_and_normalised():
    emb = HashedTfidfEmbedder(dim=256)
    emb.fit(["volatility smile skew", "delta hedging gamma"])
    a = emb.embed(["implied volatility surface"])
    b = emb.embed(["implied volatility surface"])
    assert np.allclose(a, b)
    assert abs(float(np.linalg.norm(a[0])) - 1.0) < 1e-5


def test_bm25_finds_parity_chunk():
    retriever = get_retriever()
    hits = retriever.bm25_only("put-call parity relation for European options", k=5)
    assert hits, "BM25 returned nothing"
    assert any("parity" in h.id for h in hits)


def test_dense_returns_ranked_results():
    retriever = get_retriever()
    hits = retriever.dense_only("antithetic variates variance reduction", k=5)
    assert len(hits) == 5
    assert hits[0].dense_rank == 1


def test_hybrid_beats_random_on_known_query():
    retriever = get_retriever()
    hits = retriever.search("How is the VIX index calculated?", k=5)
    assert any(h.id == "volatility::vix-and-variance-pricing" for h in hits)


def test_hybrid_populates_rank_provenance():
    retriever = get_retriever()
    hits = retriever.search("gamma scalping profits", k=5, rerank=True)
    assert len(hits) == 5
    assert any(h.bm25_rank is not None or h.dense_rank is not None for h in hits)


def test_search_endpoint_modes(client, auth_headers):
    for mode in ("hybrid", "bm25", "dense"):
        r = client.post(
            "/search",
            json={"query": "early exercise of American puts", "k": 5, "mode": mode},
            headers=auth_headers,
        )
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["mode"] == mode
        assert 1 <= len(body["results"]) <= 5
        top = body["results"][0]
        assert {"id", "doc", "section", "text", "score"} <= set(top)
