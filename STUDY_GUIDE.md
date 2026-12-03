# Study Guide: Understand This Project for Interviews

Suggested order: about one hour per day.

| Day | Read | Then do |
|---|---|---|
| 1 | `black_scholes.py`, Section 1 below | Price an option by hand with a calculator; compare to the code |
| 2 | `binomial.py`, Section 2 | Draw a 2-step tree on paper and price it by hand |
| 3 | `monte_carlo.py`, Section 3 | Change `n_paths` and watch the standard error |
| 4 | `greeks.py`, Section 4 | Explain each Greek out loud in one sentence |
| 5 | `tests/`, Section 5 | Break the code on purpose (e.g. remove `- 0.5*sigma**2`) and see which tests fail |
| 6+ | Rewrite each file yourself without looking | Pass the tests with your own code |

Day 6 is the important one. If you can rewrite it from a blank file, it's yours.

---

## 1. Black-Scholes

**Q: What are the Black-Scholes assumptions?**
Stock follows geometric Brownian motion (log-returns are normal) with constant volatility;
constant risk-free rate; no dividends; no transaction costs; continuous trading; European exercise.

**Q: Why doesn't the stock's expected return (mu) appear in the formula?**
Because the option can be hedged perfectly with the stock. A hedged portfolio has no risk, so
it must earn the risk-free rate, whatever the stock's expected return. That's why we price
"as if" the stock grows at r (the *risk-neutral* measure).

**Q: What do N(d1) and N(d2) mean?**
N(d2) is the risk-neutral probability the call finishes in the money.
N(d1) is the call's delta.

**Q: Derive put-call parity.**
Portfolio A: one call + cash worth K e^(-rT). Portfolio B: one put + one share.
At expiry both are worth max(S_T, K). Same payoff means same price today, so
C + K e^(-rT) = P + S, i.e. **C - P = S - K e^(-rT)**. No model needed; it's pure no-arbitrage.

**Q: What happens to a call's price as volatility goes up? As time to expiry goes up?**
Both increase it (more chance of a big upside move; the downside is capped at zero).

## 2. Binomial tree

**Q: Where does p = (e^(r dt) - d)/(u - d) come from?**
Under the risk-neutral measure, the expected stock price after one step must equal
S e^(r dt): p*S*u + (1-p)*S*d = S e^(r dt). Solve for p.

**Q: Why u = e^(sigma sqrt(dt))?**
So the variance of log-returns per step is sigma^2 dt, matching the continuous model.

**Q: Why does the tree's price oscillate as you add steps?**
The strike's position relative to the tree's final nodes shifts as the number of steps
changes, so the payoff near the strike alternates between slightly over- and under-counting.
It still converges.

**Q: When is it optimal to exercise an American option early?**
*Call on a non-dividend stock: never.* The call is always worth at least S - K e^(-rT),
which is more than the S - K you'd get by exercising. Exercising throws away time value.
*Put: sometimes*, when deep in the money. Exercising gets you K now, and you earn interest on it.

## 3. Monte Carlo

**Q: Why the -sigma^2/2 in the simulation?**
E[e^(sigma sqrt(T) Z)] = e^(sigma^2 T / 2), not 1. Subtracting sigma^2/2 in the exponent
cancels that, so the average simulated S_T is exactly S e^(rT). (This is Itô's lemma in disguise.)

**Q: How accurate is the estimate?**
Standard error = (sample std of discounted payoffs) / sqrt(N). Halving the error needs 4x the paths.

**Q: Why use Monte Carlo if Black-Scholes exists?**
For European options on one stock you wouldn't. Monte Carlo matters when there is no formula:
options that depend on the whole price path, many underlying assets, or complex models.
Here it's validated against Black-Scholes so you can trust it in those cases.

**Q: Why do antithetic variates help?**
Pairing Z with -Z makes the two payoffs negatively correlated (a high price pairs with a low
one), so their average varies less than two independent draws.

## 4. Greeks

| Greek | Meaning | Rule of thumb |
|---|---|---|
| Delta | $ change per $1 stock move | Call 0 to 1, put -1 to 0; about 0.5 at the money |
| Gamma | How fast delta changes | Largest at the money, near expiry |
| Vega | $ change per unit of volatility | Largest at the money, longer expiry |
| Theta | $ change per year of time passing | Usually negative ("time decay") |
| Rho | $ change per unit of interest rate | Positive for calls, negative for puts |

**Q: Why do a call and put with the same strike have the same gamma and vega?**
Put-call parity: C - P = S - K e^(-rT). The right side is linear in S and doesn't depend on
volatility, so its second derivative in S and its derivative in sigma are zero.
Same reason call delta - put delta = 1.

**Q: What is delta hedging?**
Holding -delta shares per option so small stock moves don't change the portfolio's value.
You rebalance as delta changes (that's what gamma measures).

**Q: Why check finite differences against the formulas?**
It tests both at once. And finite differences work for any pricer (tree, Monte Carlo),
so it's how you'd get Greeks where no formula exists.

## 5. Testing approach

Every test is a fact that must hold if the code is right: a textbook value, put-call parity,
price bounds, convergence between methods, early-exercise logic, and the 1/sqrt(N) error rate.
Being able to explain *why* each test must pass is a strong interview answer about how you
check your own work.

## Possible extensions (if you have time)
* **Implied volatility:** given a market price, solve for sigma (Newton's method, using vega).
* **Delta-hedging simulation:** simulate a stock path, rebalance a hedge daily, and measure
  hedging error. A great talking point for trading roles.
* **Dividends:** add a dividend yield q and see when American calls get exercised early.
