"""Agentic intent routing.

``detect_intent`` classifies a query as ``pricing`` (route to a quantitative
engine) or ``research`` (route to the RAG pipeline).  ``run_pricing`` picks
the engine (Black-Scholes closed form by default; Monte Carlo when requested
or when a dividend/exotic hint suggests simulation) and returns a structured
``PricingResult``.
"""
from __future__ import annotations

import re
from typing import Literal

from ..models import OptionParams, PriceRequest, PricingResult
from .engines import black_scholes, monte_carlo
from .extractor import ExtractionFailure, extract_params

_PRICING_HINTS = re.compile(
    r"\b(price|value|worth|premium|fair value|cost|compute|calculate)\b", re.I
)
_PARAM_HINTS = re.compile(
    r"(\bstrike\b|\bspot\b|\bvol(atility)?\b|\bexpir\w+\b|\bmaturity\b|"
    r"\$\d|\bS\s*=|\bK\s*=|\bsigma\b|\bmonte\s*carlo\b|\bblack[\s-]*scholes\b)",
    re.I,
)
_MC_HINT = re.compile(r"\bmonte\s*carlo\b|\bsimulat\w+\b", re.I)


def detect_intent(query: str) -> Literal["pricing", "research"]:
    has_action = bool(_PRICING_HINTS.search(query))
    has_params = bool(_PARAM_HINTS.search(query))
    # a query like "price a call, spot 100 strike 105 ..." → pricing
    if has_action and has_params:
        return "pricing"
    # explicit "use monte carlo / black-scholes" with numbers → pricing
    if has_params and re.search(r"\d", query) and re.search(r"\b(call|put)\b", query, re.I):
        return "pricing"
    return "research"


def choose_engine(query: str | None, requested: str) -> Literal["black_scholes", "monte_carlo"]:
    if requested in ("black_scholes", "monte_carlo"):
        return requested  # type: ignore[return-value]
    if query and _MC_HINT.search(query):
        return "monte_carlo"
    return "black_scholes"


def run_pricing(req: PriceRequest) -> PricingResult:
    notes: list[str] = []
    if req.params is not None:
        params: OptionParams = req.params
        method, attempts = "explicit", 0
    elif req.query:
        params, method, attempts = extract_params(req.query)
        if method == "regex_fallback" and attempts > 1:
            notes.append(
                "LLM extraction failed validation; deterministic regex fallback used."
            )
    else:
        raise ExtractionFailure("Provide either a natural-language query or explicit params.")

    engine = choose_engine(req.query, req.engine)
    if engine == "monte_carlo":
        result = monte_carlo(params, n_paths=req.mc_paths)
        # cross-check against closed form for European payoffs
        bs = black_scholes(params)
        notes.append(f"Black-Scholes closed-form cross-check: {bs.price:.4f}")
        result.greeks = bs.greeks  # greeks from closed form
    else:
        result = black_scholes(params)

    result.extraction = method  # type: ignore[assignment]
    result.extraction_attempts = attempts
    result.notes = notes
    return result
