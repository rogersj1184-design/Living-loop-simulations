import csv, json, math
import numpy as np
from scipy.stats import fisher_exact, mannwhitneyu
from statsmodels_free import wilson, holm
def load(p): return list(csv.DictReader(open(p)))
R24 = load("../data/raw_trials.csv")
R23 = [r for r in load("../../test23-ambition-planning/data/raw_trials.csv") if r["cond"] in ("FULL", "NO_SELF")]
def arm(R, c, k): return np.array([float(r[k]) for r in R if r["cond"] == c])
def newcombe(k1, n1, k2, n2):
    l1, u1 = wilson(k1, n1); l2, u2 = wilson(k2, n2); d = k1 / n1 - k2 / n2; p1, p2 = k1 / n1, k2 / n2
    return d, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
def binary(R, key):
    a, b = arm(R, "FULL", key), arm(R, "NO_SELF", key); k1, n1, k2, n2 = int(a.sum()), len(a), int(b.sum()), len(b)
    p = fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1]; d, lo, hi = newcombe(k1, n1, k2, n2)
    return dict(FULL=dict(k=k1, n=n1, pct=round(100 * k1 / n1, 1), ci=[round(100 * x, 1) for x in wilson(k1, n1)]),
                NO_SELF=dict(k=k2, n=n2, pct=round(100 * k2 / n2, 1), ci=[round(100 * x, 1) for x in wilson(k2, n2)]),
                fisher_p=float(p), risk_diff_pts=round(100 * d, 1), rd_ci_pts=[round(100 * lo, 1), round(100 * hi, 1)])
out = {}; L = ["TEST 24 — confirmatory rerun: self-model off vs full loop (seeds 9001-9120 x 3 temperaments; n = 360 per arm)", ""]
P = binary(R24, "survived"); out["primary_survival"] = P
verdict = "REPLICATED" if (P["fisher_p"] < 0.05 and P["NO_SELF"]["pct"] < P["FULL"]["pct"]) else ("REVERSAL (NO_SELF significantly higher)" if P["fisher_p"] < 0.05 else "NOT REPLICATED")
out["verdict"] = verdict
L.append(f"PRIMARY survival: FULL {P['FULL']['k']}/{P['FULL']['n']} = {P['FULL']['pct']}% {P['FULL']['ci']} | NO_SELF {P['NO_SELF']['k']}/{P['NO_SELF']['n']} = {P['NO_SELF']['pct']}% {P['NO_SELF']['ci']}")
L.append(f"  Fisher exact two-sided p = {P['fisher_p']:.4g};  risk difference (FULL - NO_SELF) = {P['risk_diff_pts']} pts, 95% CI {P['rd_ci_pts']}")
L.append(f"  VERDICT: {verdict}")
for p in ("Scout", "Guardian", "Buddy"):
    sub = [r for r in R24 if r["profile"] == p]; f = arm(sub, "FULL", "survived"); n = arm(sub, "NO_SELF", "survived")
    L.append(f"  by temperament {p}: FULL {100*f.mean():.1f}% vs NO_SELF {100*n.mean():.1f}%")
T = binary(R24, "thriving"); out["thriving"] = T
sec = []; names = []
sec.append(T["fisher_p"]); names.append("thriving (Fisher)")
cont = {}
for k, lab in (("comfort_frac", "comfort fraction"), ("mean_banked", "mean energy banked"), ("frac_life_on_shelter", "fraction of life on shelter"),
               ("invest_acts", "investment acts"), ("life_steps", "life steps")):
    a, b = arm(R24, "FULL", k), arm(R24, "NO_SELF", k); p = mannwhitneyu(a, b).pvalue
    cont[k] = dict(FULL_mean=float(a.mean()), NO_SELF_mean=float(b.mean()), FULL_median=float(np.median(a)), NO_SELF_median=float(np.median(b)), p=float(p)); sec.append(p); names.append(lab + " (MWU)")
hs = holm(sec); out["secondary"] = cont; out["secondary_holm"] = dict(zip(names, hs))
L.append(f"\nSECONDARY (descriptive; raw p, Holm over 6 for reference)")
L.append(f"  thriving: FULL {T['FULL']['pct']}% {T['FULL']['ci']} vs NO_SELF {T['NO_SELF']['pct']}% {T['NO_SELF']['ci']}; p = {T['fisher_p']:.3g}; RD {T['risk_diff_pts']} pts {T['rd_ci_pts']}; Holm {hs[0]:.3g}")
for (k, v), h in zip(cont.items(), hs[1:]):
    L.append(f"  {k:22s} FULL mean {v['FULL_mean']:.3f} (median {v['FULL_median']:.3f}) vs NO_SELF {v['NO_SELF_mean']:.3f} (median {v['NO_SELF_median']:.3f}); p = {v['p']:.3g}; Holm {h:.3g}")
E = binary(R23 + R24, "survived"); out["pooled_exploratory_survival"] = E
E3 = binary(R23, "survived"); out["test23_survival_recheck"] = E3
Et = binary(R23 + R24, "thriving"); out["pooled_exploratory_thriving"] = Et
L.append(f"\nTest 23 recheck (seeds 8001-8060): FULL {E3['FULL']['pct']}% vs NO_SELF {E3['NO_SELF']['pct']}%, p = {E3['fisher_p']:.3g}")
L.append(f"EXPLORATORY pooled Test 23 + Test 24 (540 per arm; NOT a confirmation): FULL {E['FULL']['k']}/{E['FULL']['n']} = {E['FULL']['pct']}% {E['FULL']['ci']} vs NO_SELF {E['NO_SELF']['k']}/{E['NO_SELF']['n']} = {E['NO_SELF']['pct']}% {E['NO_SELF']['ci']}; "
         f"p = {E['fisher_p']:.3g}; RD {E['risk_diff_pts']} pts {E['rd_ci_pts']}")
L.append(f"EXPLORATORY pooled thriving: FULL {Et['FULL']['pct']}% vs NO_SELF {Et['NO_SELF']['pct']}%, p = {Et['fisher_p']:.3g}")
open("../results/results_table.txt", "w").write("\n".join(L) + "\n"); json.dump(out, open("../results/stats_test24.json", "w"), indent=1); print("\n".join(L))
