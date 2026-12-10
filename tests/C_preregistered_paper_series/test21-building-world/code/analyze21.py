import csv, json
import numpy as np
from scipy.stats import fisher_exact, mannwhitneyu
from statsmodels_free import wilson, holm
R = list(csv.DictReader(open("../data/raw_trials.csv")))
C = ["FULL", "NO_SELF", "NO_PREDICT", "NO_FEEL", "NO_DAMAGE_SENSE", "NO_REPLAY", "NO_REPAIR",
     "OPEN", "NO_MEMORY", "NO_ENERGY_SENSE", "NO_BODY_SENSE", "FULL_NOBUILD", "REACTIVE"]
SIX = C[1:7]; ESS = ["OPEN", "NO_MEMORY", "NO_ENERGY_SENSE", "NO_BODY_SENSE", "REACTIVE"]
rows = lambda c, p=None: [r for r in R if r["cond"] == c and (p is None or r["profile"] == p)]
col = lambda c, k, p=None: np.array([float(r[k]) for r in rows(c, p)])
def prop(k, n):
    lo, hi = wilson(k, n); return dict(k=int(k), n=int(n), pct=round(100 * k / n, 1), ci=[round(100 * lo, 1), round(100 * hi, 1)])
out = {"conditions": {}}; L = ["TEST 21 — building world (seeds 6001-6060 x 3 temperaments; REACTIVE 60 seeds)", ""]
L.append(f"{'condition':16s} {'survival':>24s} {'thriving':>24s} {'comfort':>7s} {'life':>6s} {'builds(med/mean)':>17s} {'mean shelter':>12s} {'%life on shelter':>16s}")
for c in C:
    s, t = col(c, "survived"), col(c, "thriving")
    ps, pt = prop(s.sum(), len(s)), prop(t.sum(), len(t))
    b = col(c, "builds"); ms = col(c, "mean_shelter"); fo = col(c, "frac_life_on_shelter")
    d = dict(survival=ps, thriving=pt, comfort_mean=float(col(c, "comfort_frac").mean()), life_mean=float(col(c, "life_steps").mean()),
             builds_median=float(np.median(b)), builds_mean=float(b.mean()), any_build_pct=round(100 * float((b > 0).mean()), 1),
             mean_shelter=float(ms.mean()), frac_life_on_shelter=float(fo.mean()), womb_builds_mean=float(col(c, "womb_builds").mean()),
             end_shelter=float(col(c, "end_shelter").mean()))
    # use among survivors / builders
    d["by_profile"] = {}
    for p in ("Scout", "Guardian", "Buddy"):
        if rows(c, p):
            d["by_profile"][p] = dict(survival=prop(col(c, "survived", p).sum(), len(rows(c, p))),
                                      thriving=prop(col(c, "thriving", p).sum(), len(rows(c, p))),
                                      builds_mean=float(col(c, "builds", p).mean()))
    out["conditions"][c] = d
    L.append(f"{c:16s} {ps['k']:3d}/{ps['n']} {ps['pct']:5.1f}% [{ps['ci'][0]:4.1f}-{ps['ci'][1]:4.1f}] "
             f"{pt['k']:3d}/{pt['n']} {pt['pct']:5.1f}% [{pt['ci'][0]:4.1f}-{pt['ci'][1]:4.1f}] {d['comfort_mean']:7.3f} {d['life_mean']:6.0f} "
             f"{d['builds_median']:7.0f}/{d['builds_mean']:7.1f} {d['mean_shelter']:12.2f} {100*d['frac_life_on_shelter']:15.1f}%")
L.append("\nPer temperament (survival % / thriving % / mean builds)")
for c in C:
    if c == "REACTIVE": continue
    bp = out["conditions"][c]["by_profile"]
    L.append(f"{c:16s} " + "  ".join(f"{p}: {bp[p]['survival']['pct']:4.1f}/{bp[p]['thriving']['pct']:4.1f}/{bp[p]['builds_mean']:5.1f}" for p in bp))
def fis(a, b, k):
    x, y = col(a, k), col(b, k)
    return fisher_exact([[x.sum(), len(x) - x.sum()], [y.sum(), len(y) - y.sum()]])[1]
def fam(name, tests):
    ps = [t[1] for t in tests]; hs = holm(ps); res = []
    L.append(f"\n== {name} (Holm over {len(tests)})")
    for (lab, p, dirn), h in zip(tests, hs):
        res.append(dict(test=lab, p=p, p_holm=h, direction=dirn))
        L.append(f"{lab:52s} p={p:.3g}  Holm={h:.3g}  {dirn}{'  *' if h < 0.05 else ''}")
    out[name] = res; return res
def dirn(a, b, k):
    return f"{b} {'lower' if col(b, k).mean() < col(a, k).mean() else 'higher' if col(b, k).mean() > col(a, k).mean() else 'equal'} than {a}"
prim = []
for c in SIX:
    for k in ("survived", "thriving"):
        prim.append((f"{k}: FULL vs {c} (Fisher)", fis("FULL", c, k), dirn("FULL", c, k)))
for k in ("survived", "thriving"):
    prim.append((f"{k}: FULL vs FULL_NOBUILD (Fisher)", fis("FULL", "FULL_NOBUILD", k), dirn("FULL", "FULL_NOBUILD", k)))
prim = fam("PRIMARY", prim)
sec = []
for c in SIX + ["FULL_NOBUILD"]:
    sec.append((f"comfort: FULL vs {c} (MWU)", mannwhitneyu(col("FULL", "comfort_frac"), col(c, "comfort_frac")).pvalue, dirn("FULL", c, "comfort_frac")))
for c in SIX:
    sec.append((f"builds: FULL vs {c} (MWU)", mannwhitneyu(col("FULL", "builds"), col(c, "builds")).pvalue, dirn("FULL", c, "builds")))
sec = fam("SECONDARY", sec)
ref = fam("REFERENCE", [(f"survived: FULL vs {c} (Fisher)", fis("FULL", c, "survived"), dirn("FULL", c, "survived")) for c in ESS])
# verdicts
V = {}
for c in SIX:
    pr = [r for r in prim if r["test"].endswith(f"vs {c} (Fisher)")]
    sc = [r for r in sec if r["test"].endswith(f"vs {c} (MWU)") and r["test"].startswith("comfort")]
    worse_p = [r for r in pr if r["p_holm"] < 0.05 and "lower" in r["direction"]]
    better_p = [r for r in pr if r["p_holm"] < 0.05 and "higher" in r["direction"]]
    if worse_p: v = "MATTERS HERE (ablation worse)"
    elif better_p: v = "ablation BETTER than full loop"
    elif any(r["p_holm"] < 0.05 for r in sc): v = "hint only (comfort differs, " + sc[0]["direction"] + ")"
    else: v = "no detectable effect"
    V[c] = v
out["verdicts"] = V
L.append("\n== VERDICTS"); L += [f"{c:16s} {v}" for c, v in V.items()]
f = out["conditions"]["FULL"]
L.append(f"\nBuilding used (pre-registered: FULL median builds >= 1 and >= 5% life on shelter): median {f['builds_median']}, "
         f"on shelter {100*f['frac_life_on_shelter']:.1f}% -> {'YES' if f['builds_median'] >= 1 and f['frac_life_on_shelter'] >= 0.05 else 'NO'}")
out["building_used"] = bool(f["builds_median"] >= 1 and f["frac_life_on_shelter"] >= 0.05)
# exploratory: does building/use relate to thriving within FULL (not pre-registered)
x = col("FULL", "frac_life_on_shelter"); y = col("FULL", "comfort_frac"); b = col("FULL", "builds")
from scipy.stats import spearmanr
rs = spearmanr(x, y); rb = spearmanr(b, y)
out["exploratory"] = dict(spearman_onshelter_comfort=[float(rs.statistic), float(rs.pvalue)], spearman_builds_comfort=[float(rb.statistic), float(rb.pvalue)])
L.append(f"\nEXPLORATORY (not pre-registered), FULL only: Spearman(on-shelter share, comfort) = {rs.statistic:.2f} (p={rs.pvalue:.3g}); "
         f"Spearman(builds, comfort) = {rb.statistic:.2f} (p={rb.pvalue:.3g})")
open("../results/results_table.txt", "w").write("\n".join(L) + "\n")
json.dump(out, open("../results/stats_test21.json", "w"), indent=1)
print("\n".join(L))
