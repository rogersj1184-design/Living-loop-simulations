"""Power analysis (before the plan is frozen). Effect sizes taken from the ORIGINAL Test 20 (12 replicates/condition):
(a) final mean K: bootstrap-resample the original EVOLVE and DRIFT replicate values (mean 0.218 vs 0.144), two-sided
    Mann-Whitney U; (b) fraction established: binomial 5/12 = 0.417 vs 1/12 = 0.083 (and a smaller 0.30 vs 0.08),
    two-sided Fisher exact. alpha = 0.05/6 (strictest Holm step of the 6-test primary family) and 0.05 (largest step)."""
import csv, json
import numpy as np
from scipy.stats import fisher_exact, mannwhitneyu
rng = np.random.default_rng(29)
rows = list(csv.DictReader(open("../../test20-evolution-of-care/data/final_populations.csv")))
ev = np.array([float(r["finalK"]) for r in rows if r["cond"] == "EVOLVE"])
dr = np.array([float(r["finalK"]) for r in rows if r["cond"] == "DRIFT"])
def p_mwu(n, a, sims=2000):
    return float(np.mean([mannwhitneyu(rng.choice(ev, n), rng.choice(dr, n), alternative="two-sided").pvalue < a for _ in range(sims)]))
def p_fis(n, p1, p2, a, sims=2000):
    return float(np.mean([fisher_exact([[x := rng.binomial(n, p1), n - x], [y := rng.binomial(n, p2), n - y]])[1] < a for _ in range(sims)]))
out = {}
for n in (12, 20, 24, 30, 36, 40, 48):
    for a, tag in ((0.05 / 6, "a=0.05/6"), (0.05, "a=0.05")):
        out[f"n={n} {tag} MWU finalK (orig effect)"] = p_mwu(n, a)
        out[f"n={n} {tag} Fisher 0.417 vs 0.083"] = p_fis(n, 5 / 12, 1 / 12, a)
        out[f"n={n} {tag} Fisher 0.30 vs 0.083"] = p_fis(n, 0.30, 1 / 12, a)
for k, v in out.items(): print(k, round(v, 3))
json.dump(dict(note=__doc__, power=out), open("../results/power_analysis.json", "w"), indent=1)
