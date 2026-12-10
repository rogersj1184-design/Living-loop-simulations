"""Power for Test 27 (simulated two-sided Fisher at the strictest Holm step, 0.05/6)."""
import numpy as np, json
from scipy.stats import fisher_exact
rng = np.random.default_rng(27); alpha = 0.05 / 6
def power(p1, p2, n, sims=1500):
    return np.mean([fisher_exact([[a := rng.binomial(n, p1), n - a], [b := rng.binomial(n, p2), n - b]])[1] < alpha for _ in range(sims)])
out = {}
for n in (180, 240, 300):
    for base, d in ((0.20, 0.111), (0.20, 0.15), (0.30, 0.15), (0.30, 0.20)):
        out[f"n={n} base={base} diff={d}"] = float(power(base + d, base, n))
for k, v in out.items(): print(k, round(v, 3))
json.dump(out, open("../results/power_analysis.json", "w"), indent=1)
