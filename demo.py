"""
Run:  python demo.py
Prices one option three ways, compares the Greeks, and saves two charts to figures/.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from pricer import black_scholes, binomial, monte_carlo, greeks

S, K, T, r, sigma = 100, 105, 1.0, 0.04, 0.20
os.makedirs("figures", exist_ok=True)

bs = black_scholes.price(S, K, T, r, sigma)
tree = binomial.price(S, K, T, r, sigma, steps=1000)
mc, se = monte_carlo.price(S, K, T, r, sigma, n_paths=200_000, seed=0)

print(f"Call option: S={S}, K={K}, T={T}, r={r}, sigma={sigma}\n")
print(f"  Black-Scholes      {bs:.4f}")
print(f"  Binomial (1000)    {tree:.4f}   (diff {tree - bs:+.4f})")
print(f"  Monte Carlo (200k) {mc:.4f} +/- {se:.4f}   (diff {mc - bs:+.4f}, {abs(mc - bs) / se:.1f} standard errors)")

put = black_scholes.price(S, K, T, r, sigma, "put")
print(f"\n  Put-call parity: C - P = {bs - put:.6f}, S - Ke^(-rT) = {S - K * math.exp(-r * T):.6f}")
am_put = binomial.price(S, K, T, r, sigma, "put", steps=1000, american=True)
print(f"  American put {am_put:.4f} vs European put {put:.4f} (early-exercise premium {am_put - put:.4f})")

a = greeks.analytic(S, K, T, r, sigma)
fd = greeks.finite_difference(S, K, T, r, sigma)
print("\n  Greek     analytic   finite-difference")
for g in a:
    print(f"  {g:<8}{a[g]:>10.4f}{fd[g]:>14.4f}")

# Chart 1: binomial tree price as steps increase
steps = range(10, 301)
plt.figure(figsize=(7, 4))
plt.plot(steps, [binomial.price(S, K, T, r, sigma, steps=n) for n in steps], lw=0.8, label="Binomial tree")
plt.axhline(bs, color="black", ls="--", label=f"Black-Scholes = {bs:.4f}")
plt.xlabel("Number of steps"); plt.ylabel("Call price")
plt.title("Binomial tree converges to Black-Scholes")
plt.legend(); plt.tight_layout()
plt.savefig("figures/binomial_convergence.png", dpi=150)

# Chart 2: Monte Carlo standard error vs number of paths
Ns = [1_000, 3_000, 10_000, 30_000, 100_000, 300_000, 1_000_000]
se_plain = [monte_carlo.price(S, K, T, r, sigma, n_paths=n, seed=i)[1] for i, n in enumerate(Ns)]
se_anti = [monte_carlo.price(S, K, T, r, sigma, n_paths=n, antithetic=True, seed=i)[1] for i, n in enumerate(Ns)]
plt.figure(figsize=(7, 4))
plt.loglog(Ns, se_plain, "o-", label="Plain Monte Carlo")
plt.loglog(Ns, se_anti, "s-", label="Antithetic variates")
plt.xlabel("Number of paths"); plt.ylabel("Standard error")
slope = np.polyfit(np.log(Ns), np.log(se_plain), 1)[0]
plt.title(f"Standard error shrinks like 1/sqrt(N) (fitted slope {slope:.2f})")
plt.legend(); plt.tight_layout()
plt.savefig("figures/mc_standard_error.png", dpi=150)
print("\nSaved charts to figures/")
