"""
The Greeks: how the option price changes when one input changes.

    delta = dV/dS       change per $1 move in the stock
    gamma = d2V/dS2     how fast delta changes (curvature)
    vega  = dV/dsigma   change per 1.00 (i.e. 100 percentage points) of volatility
    theta = dV/dt       change per year of time passing (usually negative)
    rho   = dV/dr       change per 1.00 of interest rate

Two ways to compute them:
  1. analytic(): exact formulas from differentiating Black-Scholes.
  2. finite_difference(): nudge an input up and down and measure the price change.
     Works with ANY pricer, which is how you'd get Greeks when no formula exists.
If both give the same numbers, both are probably right.
"""

import math
from scipy.stats import norm

from . import black_scholes


def analytic(S, K, T, r, sigma, kind="call"):
    d1, d2 = black_scholes.d1_d2(S, K, T, r, sigma)
    pdf = norm.pdf(d1)
    disc_K = K * math.exp(-r * T)

    gamma = pdf / (S * sigma * math.sqrt(T))          # same for calls and puts
    vega = S * pdf * math.sqrt(T)                     # same for calls and puts
    if kind == "call":
        delta = norm.cdf(d1)
        theta = -S * pdf * sigma / (2 * math.sqrt(T)) - r * disc_K * norm.cdf(d2)
        rho = T * disc_K * norm.cdf(d2)
    else:
        delta = norm.cdf(d1) - 1
        theta = -S * pdf * sigma / (2 * math.sqrt(T)) + r * disc_K * norm.cdf(-d2)
        rho = -T * disc_K * norm.cdf(-d2)
    return {"delta": delta, "gamma": gamma, "vega": vega, "theta": theta, "rho": rho}


def finite_difference(S, K, T, r, sigma, kind="call", pricer=black_scholes.price):
    """Central differences: (f(x+h) - f(x-h)) / (2h)."""
    def V(**changes):
        args = dict(S=S, K=K, T=T, r=r, sigma=sigma, kind=kind)
        args.update(changes)
        return pricer(**args)

    hS, h = 0.01 * S, 1e-4
    up, mid, down = V(S=S + hS), V(), V(S=S - hS)
    return {
        "delta": (up - down) / (2 * hS),
        "gamma": (up - 2 * mid + down) / hS**2,
        "vega": (V(sigma=sigma + h) - V(sigma=sigma - h)) / (2 * h),
        "theta": -(V(T=T + h) - V(T=T - h)) / (2 * h),   # time passing = T shrinking
        "rho": (V(r=r + h) - V(r=r - h)) / (2 * h),
    }
