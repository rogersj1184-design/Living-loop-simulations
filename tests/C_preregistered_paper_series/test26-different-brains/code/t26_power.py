"""Power analysis for Test 26 (simulation, two-sided Fisher exact at the strictest Holm step alpha = 0.05/9)."""
import numpy as np, json
from scipy.stats import fisher_exact
rng = np.random.default_rng(26)
alpha = 0.05 / 9
def power(p1, p2, n, sims=1500):
    hit = 0
    for _ in range(sims):
        a = rng.binomial(n, p1); b = rng.binomial(n, p2)
        hit += fisher_exact([[a, n - a], [b, n - b]])[1] < alpha
    return hit / sims
out = {}
for full in (0.40, 0.675):
    for n in (160, 240):
        for drop in (0.15, 0.20, 0.25):
            out[f"full={full} n={n} drop={drop}"] = power(full, max(0.0, full - drop), n)
for k, v in out.items(): print(k, round(v, 3))
json.dump(out, open("../results/power_analysis.json", "w"), indent=1)
