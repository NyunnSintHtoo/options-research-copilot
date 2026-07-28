"""Pricing engines: closed-form Black-Scholes(-Merton) and Monte Carlo.

Black-Scholes returns the full Greeks set.  Monte Carlo simulates terminal
GBM prices with antithetic variates and reports the standard error and a
95% confidence interval alongside the price estimate.
"""
from __future__ import annotations

import math

import numpy as np

from ..models import Greeks, MonteCarloStats, OptionParams, PricingResult

SQRT_2PI = math.sqrt(2.0 * math.pi)


def _norm_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / SQRT_2PI


def _norm_cdf(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def black_scholes(params: OptionParams) -> PricingResult:
    S, K = params.spot, params.strike
    T, r = params.time_to_expiry, params.rate
    sigma, q = params.volatility, params.dividend_yield

    sqrt_t = math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma**2) * T) / (sigma * sqrt_t)
    d2 = d1 - sigma * sqrt_t
    df_r = math.exp(-r * T)   # discount factor
    df_q = math.exp(-q * T)   # dividend discount

    if params.option_type == "call":
        price = S * df_q * _norm_cdf(d1) - K * df_r * _norm_cdf(d2)
        delta = df_q * _norm_cdf(d1)
        theta_annual = (
            -(S * df_q * _norm_pdf(d1) * sigma) / (2 * sqrt_t)
            - r * K * df_r * _norm_cdf(d2)
            + q * S * df_q * _norm_cdf(d1)
        )
        rho = K * T * df_r * _norm_cdf(d2) / 100.0
    else:
        price = K * df_r * _norm_cdf(-d2) - S * df_q * _norm_cdf(-d1)
        delta = -df_q * _norm_cdf(-d1)
        theta_annual = (
            -(S * df_q * _norm_pdf(d1) * sigma) / (2 * sqrt_t)
            + r * K * df_r * _norm_cdf(-d2)
            - q * S * df_q * _norm_cdf(-d1)
        )
        rho = -K * T * df_r * _norm_cdf(-d2) / 100.0

    gamma = df_q * _norm_pdf(d1) / (S * sigma * sqrt_t)
    vega = S * df_q * _norm_pdf(d1) * sqrt_t / 100.0  # per vol point

    greeks = Greeks(
        delta=round(delta, 6),
        gamma=round(gamma, 6),
        theta=round(theta_annual / 365.0, 6),  # per calendar day
        vega=round(vega, 6),
        rho=round(rho, 6),
    )
    return PricingResult(
        engine="black_scholes",
        params=params,
        price=round(price, 6),
        greeks=greeks,
    )


def monte_carlo(
    params: OptionParams, n_paths: int = 100_000, seed: int | None = 7
) -> PricingResult:
    """European option under GBM with antithetic variates.

    S_T = S * exp((r - q - 0.5*sigma^2) T + sigma * sqrt(T) * Z)
    Antithetic pairing (Z, -Z) halves variance for near-linear payoffs and
    guarantees the drift term is sampled symmetrically.
    """
    S, K = params.spot, params.strike
    T, r = params.time_to_expiry, params.rate
    sigma, q = params.volatility, params.dividend_yield

    half = max(n_paths // 2, 1)
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(half)
    z = np.concatenate([z, -z])  # antithetic pairs

    drift = (r - q - 0.5 * sigma**2) * T
    st = S * np.exp(drift + sigma * math.sqrt(T) * z)

    if params.option_type == "call":
        payoff = np.maximum(st - K, 0.0)
    else:
        payoff = np.maximum(K - st, 0.0)

    df = math.exp(-r * T)
    disc = df * payoff

    # SE computed over antithetic *pair means* -- pairs are the i.i.d. unit.
    pair_means = 0.5 * (disc[:half] + disc[half:])
    price = float(pair_means.mean())
    se = float(pair_means.std(ddof=1) / math.sqrt(half))

    stats = MonteCarloStats(
        paths=2 * half,
        antithetic=True,
        std_error=round(se, 6),
        ci_low=round(price - 1.96 * se, 6),
        ci_high=round(price + 1.96 * se, 6),
    )
    return PricingResult(
        engine="monte_carlo",
        params=params,
        price=round(price, 6),
        mc=stats,
    )
