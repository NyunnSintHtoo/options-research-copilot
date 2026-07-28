from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends

from ..agent.extractor import ExtractionFailure
from ..agent.router import detect_intent, run_pricing
from ..models import ChatRequest, ChatResponse, PriceRequest, SourceChunk
from ..rag.answerer import generate_answer
from ..retrieval.hybrid import get_retriever
from ..security import get_current_identity

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(body: ChatRequest, _user: str = Depends(get_current_identity)) -> ChatResponse:
    intent = detect_intent(body.query)

    if intent == "pricing":
        try:
            result = run_pricing(PriceRequest(query=body.query))
            return ChatResponse(kind="pricing", pricing=result)
        except ExtractionFailure:
            # fall through to research if parameters can't be extracted
            pass

    retriever = get_retriever()
    hits = retriever.search(body.query, k=5)
    answer, model = generate_answer(body.query, hits)
    return ChatResponse(
        kind="answer",
        answer=answer,
        model=model,
        sources=[SourceChunk(**asdict(h)) for h in hits],
    )
