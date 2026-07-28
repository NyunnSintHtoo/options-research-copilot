from __future__ import annotations

import pytest

from app.agent.extractor import ExtractionFailure, regex_extract
from app.agent.router import choose_engine, detect_intent, run_pricing
from app.models import PriceRequest


# --- intent routing -------------------------------------------------------
def test_detect_intent_pricing_queries():
    assert detect_intent(
        "Price a 6-month call, spot 100, strike 105, vol 20%, rate 5%"
    ) == "pricing"
    assert detect_intent(
        "What is the value of a put with strike 90 and spot 100, 30% volatility, 3 months?"
    ) == "pricing"


def test_detect_intent_research_queries():
    assert detect_intent("What is put-call parity?") == "research"
    assert detect_intent("Explain the volatility smile") == "research"
    assert detect_intent("Why are OTM puts expensive?") == "research"


def test_choose_engine():
    assert choose_engine("price this with monte carlo simulation", "auto") == "monte_carlo"
    assert choose_engine("price a call spot 100", "auto") == "black_scholes"
    assert choose_engine(None, "monte_carlo") == "monte_carlo"


# --- deterministic regex extraction --------------------------------------
def test_regex_extract_full_query():
    p = regex_extract(
        "Price a 3-month European call option, spot 100, strike 105, "
        "volatility 25%, risk-free rate 4%"
    )
    assert p.option_type == "call"
    assert p.spot == 100
    assert p.strike == 105
    assert p.time_to_expiry == pytest.approx(0.25)
    assert p.volatility == pytest.approx(0.25)
    assert p.rate == pytest.approx(0.04)


def test_regex_extract_symbolic_style():
    p = regex_extract("put with S = 50, K = 45, vol 30%, 6 months, r = 2%")
    assert p.option_type == "put"
    assert p.spot == 50 and p.strike == 45
    assert p.time_to_expiry == pytest.approx(0.5)


def test_regex_extract_missing_type_fails():
    with pytest.raises(ExtractionFailure):
        regex_extract("price an option spot 100 strike 105 vol 20% 1 year")


def test_regex_extract_missing_params_fails_with_hint():
    with pytest.raises(ExtractionFailure) as exc:
        regex_extract("price a call, spot 100")
    assert "strike" in str(exc.value)


# --- pricing pipeline (keyless -> regex fallback path) --------------------
def test_run_pricing_from_natural_language():
    result = run_pricing(
        PriceRequest(query="price a 1 year call, spot 100, strike 100, vol 20%, rate 5%")
    )
    assert result.engine == "black_scholes"
    assert result.extraction == "regex_fallback"
    assert result.price == pytest.approx(10.4506, abs=1e-3)


def test_run_pricing_monte_carlo_hint():
    result = run_pricing(
        PriceRequest(
            query="use monte carlo to price a 6 month put, spot 100, strike 95, vol 30%",
            mc_paths=20_000,
        )
    )
    assert result.engine == "monte_carlo"
    assert result.mc is not None
    assert any("cross-check" in n for n in result.notes)


def test_run_pricing_requires_query_or_params():
    with pytest.raises(ExtractionFailure):
        run_pricing(PriceRequest())


# --- chat endpoint routes both intents ------------------------------------
def test_chat_routes_pricing_intent(client, auth_headers):
    r = client.post(
        "/chat",
        json={"query": "Price a 3 month call, spot 100, strike 105, vol 25%, rate 4%"},
        headers=auth_headers,
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["kind"] == "pricing"
    assert body["pricing"]["extraction"] == "regex_fallback"
    assert body["pricing"]["price"] > 0


def test_chat_routes_research_intent_with_citations(client, auth_headers):
    r = client.post(
        "/chat",
        json={"query": "Why are out-of-the-money index puts so expensive?"},
        headers=auth_headers,
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["kind"] == "answer"
    assert body["model"] == "extractive-fallback"  # keyless mode
    assert body["answer"]
    assert len(body["sources"]) == 5


def test_chat_unpriceable_pricing_query_falls_back_to_research(client, auth_headers):
    # pricing-flavoured wording but no extractable parameters
    r = client.post(
        "/chat",
        json={"query": "How do you calculate the fair value of a strike using volatility?"},
        headers=auth_headers,
    )
    assert r.status_code == 200
    assert r.json()["kind"] == "answer"


def test_price_endpoint_unparseable_returns_422(client, auth_headers):
    r = client.post("/price", json={"query": "price an option please"}, headers=auth_headers)
    assert r.status_code == 422
