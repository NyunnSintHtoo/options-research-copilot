from __future__ import annotations

import math

import pytest
from pydantic import ValidationError

from app.agent.engines import black_scholes, monte_carlo
from app.models import OptionParams

ATM = dict(spot=100, strike=100, time_to_expiry=1.0, rate=0.05, volatility=0.2)


def test_black_scholes_known_value():
    """Hull's textbook case: S=K=100, T=1, r=5%, sigma=20% -> C ~ 10.4506."""
    result = black_scholes(OptionParams(option_type="call", **ATM))
    assert result.price == pytest.approx(10.4506, abs=1e-3)


def test_black_scholes_put_call_parity():
    call = black_scholes(OptionParams(option_type="call", **ATM)).price
    put = black_scholes(OptionParams(option_type="put", **ATM)).price
    forward_leg = ATM["spot"] - ATM["strike"] * math.exp(-ATM["rate"] * ATM["time_to_expiry"])
    assert call - put == pytest.approx(forward_leg, abs=1e-4)


def test_black_scholes_greeks_sanity():
    call = black_scholes(OptionParams(option_type="call", **ATM))
    put = black_scholes(OptionParams(option_type="put", **ATM))
    assert 0.0 < call.greeks.delta < 1.0
    assert -1.0 < put.greeks.delta < 0.0
    # delta_call - delta_put = e^{-qT} = 1 with q=0
    assert call.greeks.delta - put.greeks.delta == pytest.approx(1.0, abs=1e-4)
    assert call.greeks.gamma > 0 and call.greeks.vega > 0
    assert call.greeks.gamma == pytest.approx(put.greeks.gamma, abs=1e-6)
    assert call.greeks.theta < 0


def test_dividend_yield_lowers_call_price():
    no_div = black_scholes(OptionParams(option_type="call", **ATM)).price
    with_div = black_scholes(
        OptionParams(option_type="call", dividend_yield=0.03, **ATM)
    ).price
    assert with_div < no_div


def test_monte_carlo_matches_closed_form():
    params = OptionParams(option_type="call", **ATM)
    bs = black_scholes(params)
    mc = monte_carlo(params, n_paths=200_000, seed=42)
    assert mc.mc is not None
    assert mc.mc.antithetic is True
    assert mc.mc.paths == 200_000
    assert mc.mc.std_error > 0
    # MC price within 3 standard errors of the analytic price
    assert abs(mc.price - bs.price) < 3 * mc.mc.std_error
    # 95% CI is ordered and contains the MC estimate
    assert mc.mc.ci_low < mc.price < mc.mc.ci_high


def test_monte_carlo_seed_reproducibility():
    params = OptionParams(option_type="put", **ATM)
    a = monte_carlo(params, n_paths=50_000, seed=7)
    b = monte_carlo(params, n_paths=50_000, seed=7)
    assert a.price == b.price


def test_option_params_percentage_normalisation():
    p = OptionParams(
        spot=100, strike=105, time_to_expiry=0.25, volatility=25, rate=4,
        option_type="call",
    )
    assert p.volatility == pytest.approx(0.25)
    assert p.rate == pytest.approx(0.04)


def test_option_params_validation_rejects_nonsense():
    with pytest.raises(ValidationError):
        OptionParams(spot=-5, strike=100, time_to_expiry=1, volatility=0.2, option_type="call")
    with pytest.raises(ValidationError):
        OptionParams(spot=100, strike=100, time_to_expiry=100, volatility=0.2, option_type="call")
    with pytest.raises(ValidationError):
        OptionParams(spot=100, strike=100, time_to_expiry=1, volatility=0.2, option_type="swaption")


def test_price_endpoint_with_explicit_params(client, auth_headers):
    r = client.post(
        "/price",
        json={
            "params": {
                "spot": 100, "strike": 100, "time_to_expiry": 1.0,
                "rate": 0.05, "volatility": 0.2, "option_type": "call",
            },
            "engine": "black_scholes",
        },
        headers=auth_headers,
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["engine"] == "black_scholes"
    assert body["extraction"] == "explicit"
    assert body["price"] == pytest.approx(10.4506, abs=1e-3)
    assert body["greeks"]["delta"] == pytest.approx(0.6368, abs=1e-3)


def test_price_endpoint_monte_carlo_includes_ci(client, auth_headers):
    r = client.post(
        "/price",
        json={
            "params": {
                "spot": 50, "strike": 55, "time_to_expiry": 0.5,
                "rate": 0.03, "volatility": 0.3, "option_type": "put",
            },
            "engine": "monte_carlo",
            "mc_paths": 50_000,
        },
        headers=auth_headers,
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["engine"] == "monte_carlo"
    mc = body["mc"]
    assert mc["ci_low"] < body["price"] < mc["ci_high"]
    # cross-check note from the closed form is attached
    assert any("cross-check" in n for n in body["notes"])
