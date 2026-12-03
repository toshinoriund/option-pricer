# Option Pricer: Three Methods, One Answer

Prices European and American options three independent ways (the Black-Scholes formula,
a binomial tree, and Monte Carlo simulation) and checks that they agree. Also computes
the Greeks two ways (exact formulas and numerical differentiation) and checks those agree too.

```bash
pip install numpy scipy matplotlib pytest
pytest -v          # 14 tests
python demo.py     # prints the comparison and saves charts to figures/
```

## Results

Call option: stock \$100, strike \$105, 1 year, 4% rate, 20% volatility.

| Method | Price |
|---|---|
| Black-Scholes formula | 7.5670 |
| Binomial tree (1000 steps) | 7.5668 |
| Monte Carlo (200,000 paths) | 7.580 ± 0.029 |

* Put-call parity holds exactly (to floating-point precision).
* The American put is worth about \$0.64 more than the European one (early exercise).
  The American call equals the European call, as theory predicts with no dividends.
* All five Greeks match between the exact formulas and numerical differentiation
  to 4+ decimal places.

![Binomial convergence](figures/binomial_convergence.png)
![Monte Carlo standard error](figures/mc_standard_error.png)

## Structure

| File | What it does |
|---|---|
| `pricer/black_scholes.py` | Closed-form price |
| `pricer/binomial.py` | Cox-Ross-Rubinstein tree, European or American |
| `pricer/monte_carlo.py` | Simulation with standard error and antithetic variates |
| `pricer/greeks.py` | Greeks: exact formulas and finite differences |
| `tests/test_pricer.py` | 14 checks of things that must be true |
| `demo.py` | Prints comparison, saves charts |

## Limitations

Black-Scholes assumes constant volatility, a constant interest rate, no dividends, no trading
costs, and normally distributed log-returns. Real markets violate all of these; in particular,
options at different strikes trade at different implied volatilities (the "volatility smile").