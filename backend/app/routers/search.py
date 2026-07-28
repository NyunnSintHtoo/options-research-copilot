from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends

from ..models import SearchRequest, SearchResponse, SourceChunk
from ..retrieval.hybrid import get_retriever
from ..security import get_current_identity

router = APIRouter(prefix="/search", tags=["search"])


@router.post("", response_model=SearchResponse)
def search(body: SearchRequest, _user: str = Depends(get_current_identity)) -> SearchResponse:
    retriever = get_retriever()
    if body.mode == "bm25":
        hits = retriever.bm25_only(body.query, k=body.k)
    elif body.mode == "dense":
        hits = retriever.dense_only(body.query, k=body.k)
    else:
        hits = retriever.search(body.query, k=body.k, rerank=body.rerank)
    return SearchResponse(
        query=body.query,
        mode=body.mode,
        results=[SourceChunk(**asdict(h)) for h in hits],
    )
