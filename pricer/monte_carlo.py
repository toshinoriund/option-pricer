"""
Monte Carlo pricing: simulate many possible final stock prices, average the
payoffs, and discount back to today.

Under the risk-neutral measure, the stock price at expiry is

    S_T = S * exp( (r - sigma^2/2) * T  +  sigma * sqrt(T) * Z ),   Z ~ Normal(0, 1)

Why "- sigma^2/2"? Because E[exp(sigma*sqrt(T)*Z)] = exp(sigma^2 * T / 2), not 1.
Subtracting sigma^2/2 cancels that, so the average S_T is exactly S * e^(rT).

The estimate is random, so we also report its STANDARD ERROR:
    standard error = (std of discounted payoffs) / sqrt(N)
To make it 10x more precise you need 100x more paths.

Antithetic variates: for every Z also use -Z. If Z gives a high price, -Z gives
a low one, so the pair's average is less noisy than two independent draws.
"""
import numpy as np


def price(S, K, T, r, sigma, kind="call", n_paths=100_000, antithetic=False, seed=None):
    """Returns (price estimate, standard error)."""
    rng = np.random.default_rng(seed)
    drift = (r - 0.5 * sigma**2) * T
    vol = sigma * np.sqrt(T)

    def discounted_payoff(Z):
        ST = S * np.exp(drift + vol * Z)
        pay = np.maximum(ST - K, 0) if kind == "call" else np.maximum(K - ST, 0)
        return np.exp(-r * T) * pay

    if antithetic:
        Z = rng.standard_normal(n_paths // 2)
        samples = 0.5 * (discounted_payoff(Z) + discounted_payoff(-Z))  # one sample per pair
    else:
        Z = rng.standard_normal(n_paths)
        samples = discounted_payoff(Z)

    estimate = samples.mean()
    standard_error = samples.std(ddof=1) / np.sqrt(len(samples))
    return float(estimate), float(standard_error)
