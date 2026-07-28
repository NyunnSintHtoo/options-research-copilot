"""Pydantic v2 request/response schemas shared across routers."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator


# --- auth -----------------------------------------------------------------
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    email: str


# --- search / chat --------------------------------------------------------
class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=2000)
    k: int = Field(default=5, ge=1, le=20)
    mode: Literal["hybrid", "bm25", "dense"] = "hybrid"
    rerank: bool = True


class SourceChunk(BaseModel):
    id: str
    doc: str
    section: str
    text: str
    score: float
    bm25_rank: int | None = None
    dense_rank: int | None = None


class SearchResponse(BaseModel):
    query: str
    mode: str
    results: list[SourceChunk]


class ChatRequest(BaseModel):
    query: str = Field(min_length=2, max_length=2000)


class ChatResponse(BaseModel):
    kind: Literal["answer", "pricing"]
    answer: str | None = None
    sources: list[SourceChunk] = []
    pricing: "PricingResult | None" = None
    model: str | None = None  # which generator produced the answer


# --- pricing agent --------------------------------------------------------
class OptionParams(BaseModel):
    """Validated parameter schema the agent must fill before pricing."""

    spot: float = Field(gt=0, description="Current underlying price S")
    strike: float = Field(gt=0, description="Strike price K")
    time_to_expiry: float = Field(
        gt=0, le=30, description="Time to expiry in years (e.g. 0.5 = 6 months)"
    )
    rate: float = Field(
        default=0.05, ge=-0.05, le=0.5, description="Annualised risk-free rate"
    )
    volatility: float = Field(
        gt=0, le=5, description="Annualised volatility, e.g. 0.2 = 20%"
    )
    option_type: Literal["call", "put"]
    dividend_yield: float = Field(default=0.0, ge=0, le=0.5)

    @field_validator("volatility", mode="before")
    @classmethod
    def _pct_vol(cls, v):
        # tolerate "20" meaning 20%
        if isinstance(v, (int, float)) and v > 5:
            return v / 100.0
        return v

    @field_validator("rate", mode="before")
    @classmethod
    def _pct_rate(cls, v):
        if isinstance(v, (int, float)) and v > 0.5:
            return v / 100.0
        return v


class PriceRequest(BaseModel):
    query: str | None = None            # natural-language pricing question
    params: OptionParams | None = None  # or explicit parameters
    engine: Literal["auto", "black_scholes", "monte_carlo"] = "auto"
    mc_paths: int = Field(default=100_000, ge=1_000, le=2_000_000)


class Greeks(BaseModel):
    delta: float
    gamma: float
    theta: float   # per calendar day
    vega: float    # per 1 vol point (0.01)
    rho: float     # per 1% rate move


class MonteCarloStats(BaseModel):
    paths: int
    antithetic: bool
    std_error: float
    ci_low: float
    ci_high: float


class PricingResult(BaseModel):
    engine: Literal["black_scholes", "monte_carlo"]
    params: OptionParams
    price: float
    greeks: Greeks | None = None
    mc: MonteCarloStats | None = None
    extraction: Literal["llm", "regex_fallback", "explicit"] = "explicit"
    extraction_attempts: int = 0
    notes: list[str] = []


ChatResponse.model_rebuild()
