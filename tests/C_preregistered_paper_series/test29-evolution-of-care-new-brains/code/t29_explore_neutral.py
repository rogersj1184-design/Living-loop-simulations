"""EXPLORATORY (written after seeing the confirmatory results; not pre-registered).
Why it was written: S1 (healthy newborns, almost no help given) ended with K as high as EVOLVE for Brain B, and above
DRIFT. In the Test 20 model the child's gene is |K + Normal(0, 0.05)| (reflected at 0), so every surviving newborn
adds an upward nudge to K, while surviving adults carry no mutation. Conditions with more surviving newborns therefore
drift K upward faster even with no selection on K at all.
Check: for every replicate population, simulate a NEUTRAL population that has exactly the same number of surviving
adults and surviving newborns in every generation as the real one, but picks who survives at random (K has no effect).
The excess = observed final mean K - mean neutral final K (400 neutral runs per replicate) estimates selection on K
beyond this mutation-input effect. Tests: excess vs 0 (Wilcoxon signed-rank) and EVOLVE vs each control (MWU)."""
import csv, json
import numpy as np
from scipy.stats import mannwhitneyu, wilcoxon
from statsmodels_free import holm
G = list(csv.DictReader(open("../data/generations_raw.csv")))
FP = {(r["brain"], r["cond"], int(r["rep"])): float(r["finalK"]) for r in csv.DictReader(open("../data/final_populations.csv"))}
N, SIG, SIMS = 12, 0.05, 400
rng = np.random.default_rng(29777)
counts = {}
for r in G:
    counts.setdefault((r["brain"], r["cond"], int(r["rep"])), {})[int(r["gen"])] = (int(r["parent_survived"]), int(r["infant_mature"]))


def neutral(cnt):
    K = np.zeros((SIMS, N))
    for g in range(30):
        a, i = cnt[g]
        child = np.abs(K + rng.normal(0, SIG, K.shape))
        ia = np.argsort(rng.random((SIMS, N)), 1)[:, :a]; ii = np.argsort(rng.random((SIMS, N)), 1)[:, :i]
        surv = np.concatenate([np.take_along_axis(K, ia, 1), np.take_along_axis(child, ii, 1)], 1)
        K = np.take_along_axis(surv, rng.integers(0, a + i, (SIMS, N)), 1)
    return K.mean(1)


out, L = {}, ["EXPLORATORY: final K in excess of a survivor-count-matched neutral population (mutation-input control)"]
for b in "AB":
    ex = {}
    for c in ("EVOLVE", "S1", "NONKIN", "DRIFT"):
        keys = sorted(k for k in counts if k[0] == b and k[1] == c)
        nm = {k: float(neutral(counts[k]).mean()) for k in keys}
        ex[c] = [FP[k] - nm[k] for k in keys]
        out[f"{b} {c}"] = dict(neutral_mean=float(np.mean(list(nm.values()))), observed_mean=float(np.mean([FP[k] for k in keys])),
                               excess_mean=float(np.mean(ex[c])), excess_median=float(np.median(ex[c])),
                               p_excess_vs_0=float(wilcoxon(ex[c]).pvalue))
        o = out[f"{b} {c}"]
        L.append(f"{b} {c:7s} observed mean K {o['observed_mean']:.3f} | matched-neutral mean {o['neutral_mean']:.3f} | "
                 f"excess mean {o['excess_mean']:+.3f} (median {o['excess_median']:+.3f}), Wilcoxon vs 0 p={o['p_excess_vs_0']:.3g}")
    ps = [mannwhitneyu(ex["EVOLVE"], ex[c], alternative="two-sided").pvalue for c in ("DRIFT", "S1", "NONKIN")]
    for c, p, h in zip(("DRIFT", "S1", "NONKIN"), ps, holm(ps)):
        out[f"{b} excess EVOLVE vs {c}"] = dict(p=float(p), p_holm=float(h))
        L.append(f"{b} excess EVOLVE vs {c:7s} MWU p={p:.3g} Holm(3)={h:.3g}")
json.dump(dict(note=__doc__, results=out), open("../results/exploratory_neutral_matched.json", "w"), indent=1)
open("../results/exploratory_neutral_matched.txt", "w").write(__doc__ + "\n" + "\n".join(L) + "\n")
print("\n".join(L))
