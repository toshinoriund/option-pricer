"""
Each test checks a fact that MUST be true if the code is right.
Run with:  pytest -v
"""
import math
import pytest 

from pricer import black_scholes, binomial, monte_carlo, greeks

# The example option used throughout: stock $100, strike $105, 1 year, 4% rate, 20% vol
S, K, T, r, sigma = 100, 105, 1.0, 0.04, 0.20


def test_black_scholes_textbook_example():
    # Standard textbook case (Hull): S=42, K=40, T=0.5, r=10%, sigma=20%
    # Call is about 4.76, put about 0.81
    assert black_scholes.price(42, 40, 0.5, 0.10, 0.20, "call") == pytest.approx(4.76, abs=0.01)
    assert black_scholes.price(42, 40, 0.5, 0.10, 0.20, "put") == pytest.approx(0.81, abs=0.01)


def test_put_call_parity():
    # Call - Put = S - K e^(-rT), for any European option. No model needed.
    call = black_scholes.price(S, K, T, r, sigma, "call")
    put = black_scholes.price(S, K, T, r, sigma, "put")
    assert call - put == pytest.approx(S - K * math.exp(-r * T), abs=1e-10)


def test_price_bounds():
    call = black_scholes.price(S, K, T, r, sigma, "call")
    assert max(S - K * math.exp(-r * T), 0) <= call <= S


@pytest.mark.parametrize("kind", ["call", "put"])
def test_binomial_converges_to_black_scholes(kind):
    bs = black_scholes.price(S, K, T, r, sigma, kind)
    assert binomial.price(S, K, T, r, sigma, kind, steps=2000) == pytest.approx(bs, abs=0.005)


def test_american_call_equals_european_without_dividends():
    # Never optimal to exercise a call early on a non-dividend stock
    eu = binomial.price(S, K, T, r, sigma, "call", steps=1000)
    am = binomial.price(S, K, T, r, sigma, "call", steps=1000, american=True)
    assert am == pytest.approx(eu, abs=1e-10)


def test_american_put_worth_more_than_european():
    eu = binomial.price(S, K, T, r, sigma, "put", steps=1000)
    am = binomial.price(S, K, T, r, sigma, "put", steps=1000, american=True)
    assert am > eu


@pytest.mark.parametrize("antithetic", [False, True])
def test_monte_carlo_within_3_standard_errors(antithetic):
    bs = black_scholes.price(S, K, T, r, sigma)
    est, se = monte_carlo.price(S, K, T, r, sigma, n_paths=200_000, antithetic=antithetic, seed=1)
    assert abs(est - bs) < 3 * se


def test_antithetic_reduces_standard_error():
    _, se_plain = monte_carlo.price(S, K, T, r, sigma, n_paths=200_000, seed=2)
    _, se_anti = monte_carlo.price(S, K, T, r, sigma, n_paths=200_000, antithetic=True, seed=2)
    assert se_anti < se_plain


def test_standard_error_shrinks_like_one_over_root_N():
    _, se_small = monte_carlo.price(S, K, T, r, sigma, n_paths=10_000, seed=3)
    _, se_big = monte_carlo.price(S, K, T, r, sigma, n_paths=1_000_000, seed=4)
    assert se_small / se_big == pytest.approx(10, rel=0.1)   # 100x paths -> 10x smaller


@pytest.mark.parametrize("kind", ["call", "put"])
def test_greeks_analytic_matches_finite_difference(kind):
    a = greeks.analytic(S, K, T, r, sigma, kind)
    fd = greeks.finite_difference(S, K, T, r, sigma, kind)
    for name in a:
        assert fd[name] == pytest.approx(a[name], rel=1e-3), name


def test_greek_sanity():
    c = greeks.analytic(S, K, T, r, sigma, "call")
    p = greeks.analytic(S, K, T, r, sigma, "put")
    assert 0 < c["delta"] < 1 and -1 < p["delta"] < 0
    assert c["delta"] - p["delta"] == pytest.approx(1.0)     # from put-call parity
    assert c["gamma"] == pytest.approx(p["gamma"])           # same gamma
    assert c["vega"] == pytest.approx(p["vega"])             # same vega
