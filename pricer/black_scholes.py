"""
Black-Scholes formula for European options (no dividends).

The idea: if a stock follows geometric Brownian motion with constant volatility,
you can hedge an option perfectly with the stock, so its price must equal the
cost of that hedge. That gives one closed-form answer:

    Call = S * N(d1) - K * e^(-rT) * N(d2)
    Put  = K * e^(-rT) * N(-d2) - S * N(-d1)

    d1 = [ ln(S/K) + (r + sigma^2 / 2) * T ] / (sigma * sqrt(T))
    d2 = d1 - sigma * sqrt(T)

N(x) is the standard normal cumulative distribution function (CDF).
Interpretation:  N(d2) = risk-neutral probability the call finishes in the money.
                 N(d1) = the call's delta (how much it moves per $1 in the stock).
"""
import math
from scipy.stats import norm


def d1_d2(S, K, T, r, sigma):
    d1 = (math.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    return d1, d2


def price(S, K, T, r, sigma, kind="call"):
    """
    S     : current stock price
    K     : strike price
    T     : time to expiry, in years
    r     : risk-free interest rate (continuously compounded), e.g. 0.04 for 4%
    sigma : volatility, e.g. 0.20 for 20% per year
    kind  : "call" or "put"
    """
    d1, d2 = d1_d2(S, K, T, r, sigma)
    discounted_K = K * math.exp(-r * T)      # value today of paying K at expiry
    if kind == "call":
        return S * norm.cdf(d1) - discounted_K * norm.cdf(d2)
    if kind == "put":
        return discounted_K * norm.cdf(-d2) - S * norm.cdf(-d1)
    raise ValueError("kind must be 'call' or 'put'")
