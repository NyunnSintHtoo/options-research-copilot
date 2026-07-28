"""Parameter extraction for pricing queries.

Strategy (in order):
1. If ``ANTHROPIC_API_KEY`` is set: ask Claude to emit strict JSON matching
   ``OptionParams``; on Pydantic validation failure the error is fed back and
   extraction is retried (up to ``MAX_LLM_ATTEMPTS`` total attempts).
2. Deterministic regex fallback: pattern-matches spot/strike/expiry/vol/rate
   from the query text.  Always available, fully offline, and used directly
   when no API key is configured.
"""
from __future__ import annotations

import json
import re

from pydantic import ValidationError

from ..config import get_settings
from ..models import OptionParams

MAX_LLM_ATTEMPTS = 2

_EXTRACTION_PROMPT = """Extract option pricing parameters from the user's question.
Respond with ONLY a JSON object, no prose, matching this schema:
{{"spot": <number>, "strike": <number>, "time_to_expiry": <years, number>,
 "rate": <annualised decimal, default 0.05>, "volatility": <annualised decimal>,
 "option_type": "call" | "put", "dividend_yield": <decimal, default 0>}}

Rules: convert months/days to years (3 months = 0.25). Convert percentages to
decimals (20% vol = 0.2). If rate is unstated use 0.05. If dividend yield is
unstated use 0.

Question: {query}
{feedback}"""


class ExtractionFailure(Exception):
    pass


# --------------------------------------------------------------------------
# Deterministic regex fallback
# --------------------------------------------------------------------------
_NUM = r"\$?([0-9]+(?:\.[0-9]+)?)"

_PATTERNS: dict[str, list[str]] = {
    "spot": [
        rf"(?:spot|underlying|stock|share|current)\s*(?:price)?\s*(?:of|at|is|=|:)?\s*{_NUM}",
        rf"(?:trading|priced)\s+at\s+{_NUM}",
        rf"\bs\s*=\s*{_NUM}",  # queries are lowercased before matching
    ],
    "strike": [
        rf"(?:strike|exercise\s*price)\s*(?:of|at|is|=|:)?\s*{_NUM}",
        rf"\bk\s*=\s*{_NUM}",
        rf"{_NUM}[\s-]*(?:strike|struck)",
    ],
    "volatility": [
        rf"(?:vol|volatility|sigma|iv|implied\s*vol(?:atility)?)\s*(?:of|at|is|=|:)?\s*{_NUM}\s*%?",
        rf"{_NUM}\s*%\s*(?:vol|volatility|iv)",
    ],
    "rate": [
        rf"(?:rate|risk[\s-]*free|interest)\s*(?:rate)?\s*(?:of|at|is|=|:)?\s*{_NUM}\s*%?",
        rf"r\s*=\s*{_NUM}",
    ],
    "dividend_yield": [
        rf"(?:dividend|div)\s*(?:yield)?\s*(?:of|at|is|=|:)?\s*{_NUM}\s*%?",
    ],
}

_EXPIRY_PATTERNS = [
    (rf"{_NUM}[\s-]*(?:year|yr)s?", 1.0),
    (rf"{_NUM}[\s-]*(?:month|mo)s?\b", 1.0 / 12.0),
    (rf"{_NUM}[\s-]*(?:week|wk)s?", 7.0 / 365.0),
    (rf"{_NUM}[\s-]*(?:day|d)s?\b", 1.0 / 365.0),
]


def regex_extract(query: str) -> OptionParams:
    q = query.lower()
    found: dict[str, float] = {}

    for field, patterns in _PATTERNS.items():
        for pat in patterns:
            m = re.search(pat, q)
            if m:
                found[field] = float(m.group(1))
                break

    for pat, factor in _EXPIRY_PATTERNS:
        m = re.search(pat, q)
        if m:
            found["time_to_expiry"] = float(m.group(1)) * factor
            break

    if "put" in q:
        opt_type = "put"
    elif "call" in q:
        opt_type = "call"
    else:
        raise ExtractionFailure("Could not determine option type (call or put).")

    # percentage heuristics
    if "volatility" in found and found["volatility"] > 5:
        found["volatility"] /= 100.0
    if "rate" in found and found["rate"] > 0.5:
        found["rate"] /= 100.0
    if "dividend_yield" in found and found["dividend_yield"] > 0.5:
        found["dividend_yield"] /= 100.0

    missing = [f for f in ("spot", "strike", "volatility", "time_to_expiry") if f not in found]
    if missing:
        raise ExtractionFailure(
            f"Missing required parameters: {', '.join(missing)}. "
            "Include spot, strike, volatility and time to expiry in the question."
        )

    try:
        return OptionParams(option_type=opt_type, **found)
    except ValidationError as exc:
        raise ExtractionFailure(f"Extracted parameters failed validation: {exc}") from exc


# --------------------------------------------------------------------------
# LLM extraction with validation-driven retries
# --------------------------------------------------------------------------
def llm_extract(query: str) -> tuple[OptionParams, int]:
    """Returns (params, attempts_used). Raises ExtractionFailure if all
    attempts produce invalid JSON/parameters."""
    settings = get_settings()
    if not settings.anthropic_api_key:
        raise ExtractionFailure("No ANTHROPIC_API_KEY configured")

    import anthropic

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    feedback = ""
    last_error = "unknown"
    for attempt in range(1, MAX_LLM_ATTEMPTS + 1):
        message = client.messages.create(
            model=settings.anthropic_model,
            max_tokens=300,
            messages=[
                {
                    "role": "user",
                    "content": _EXTRACTION_PROMPT.format(query=query, feedback=feedback),
                }
            ],
        )
        raw = "".join(b.text for b in message.content if b.type == "text").strip()
        raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.MULTILINE).strip()
        try:
            data = json.loads(raw)
            return OptionParams.model_validate(data), attempt
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = str(exc)
            feedback = (
                f"\nYour previous answer was invalid: {last_error}\n"
                "Fix it and return only the corrected JSON object."
            )
    raise ExtractionFailure(f"LLM extraction failed after {MAX_LLM_ATTEMPTS} attempts: {last_error}")


def extract_params(query: str) -> tuple[OptionParams, str, int]:
    """Full extraction pipeline.

    Returns (params, method, attempts) where method is 'llm' or
    'regex_fallback'.  LLM extraction (if configured) is tried first with
    retries; the deterministic regex extractor is the guaranteed fallback.
    """
    settings = get_settings()
    attempts = 0
    if settings.anthropic_api_key:
        try:
            params, attempts = llm_extract(query)
            return params, "llm", attempts
        except ExtractionFailure:
            attempts = MAX_LLM_ATTEMPTS
        except Exception:
            attempts = MAX_LLM_ATTEMPTS  # network/SDK errors also fall through
    params = regex_extract(query)
    return params, "regex_fallback", attempts + 1
