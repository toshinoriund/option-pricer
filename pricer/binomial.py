"""
Cox-Ross-Rubinstein (CRR) binomial tree.

Chop time into n small steps of length dt = T/n. In each step the stock either
goes UP by a factor u or DOWN by a factor d:

    u = e^(sigma * sqrt(dt))     (chosen so the tree has the right volatility)
    d = 1 / u                    (so an up then a down returns to the same price)
    p = (e^(r*dt) - d) / (u - d) (risk-neutral probability of an up move)

Why that p? Under the risk-neutral measure the stock must grow at the risk-free
rate on average:  p*u + (1-p)*d = e^(r*dt). Solve for p and you get the formula.

Pricing = start at expiry (where the option is just worth its payoff) and step
backward: each node is the discounted average of its two children.
For an AMERICAN option, at every node also ask "is exercising now worth more?"
"""
import numpy as np


def payoff(stock_prices, K, kind):
    if kind == "call":
        return np.maximum(stock_prices - K, 0.0)
    return np.maximum(K - stock_prices, 0.0)


def price(S, K, T, r, sigma, kind="call", steps=500, american=False):
    dt = T / steps
    u = np.exp(sigma * np.sqrt(dt))
    d = 1 / u
    p = (np.exp(r * dt) - d) / (u - d)
    discount = np.exp(-r * dt)

    # Stock prices at expiry: j = number of down moves (0 .. steps)
    j = np.arange(steps + 1)
    values = payoff(S * u ** (steps - j) * d ** j, K, kind)

    # Walk backward through the tree one step at a time
    for step in range(steps - 1, -1, -1):
        values = discount * (p * values[:-1] + (1 - p) * values[1:])
        if american:
            j = np.arange(step + 1)
            exercise_now = payoff(S * u ** (step - j) * d ** j, K, kind)
            values = np.maximum(values, exercise_now)

    return float(values[0])
