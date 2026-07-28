from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ..agent.extractor import ExtractionFailure
from ..agent.router import run_pricing
from ..models import PriceRequest, PricingResult
from ..security import get_current_identity

router = APIRouter(prefix="/price", tags=["pricing"])


@router.post("", response_model=PricingResult)
def price(body: PriceRequest, _user: str = Depends(get_current_identity)) -> PricingResult:
    try:
        return run_pricing(body)
    except ExtractionFailure as exc:
        raise HTTPException(status_code=422, detail=str(exc))
