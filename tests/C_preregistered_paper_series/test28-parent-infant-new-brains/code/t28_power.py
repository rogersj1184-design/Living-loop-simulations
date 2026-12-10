"""Power (simulated two-sided Fisher; alpha 0.05/7 = strictest Holm step of the primary family)."""
import numpy as np, json
from scipy.stats import fisher_exact
rng = np.random.default_rng(28); alpha = 0.05 / 7
def power(p1, p2, n, sims=1500):
    return float(np.mean([fisher_exact([[a := rng.binomial(n, p1), n - a], [b := rng.binomial(n, p2), n - b]])[1] < alpha for _ in range(sims)]))
out = {}
for n in (180, 240):
    for p1, p2 in ((0.15, 0.30), (0.15, 0.35), (0.40, 0.55), (0.40, 0.60), (0.85, 0.95), (0.20, 0.63)):
        out[f"n={n} {p1} vs {p2}"] = power(p1, p2, n)
for k, v in out.items(): print(k, round(v, 3))
json.dump(out, open("../results/power_analysis.json", "w"), indent=1)
