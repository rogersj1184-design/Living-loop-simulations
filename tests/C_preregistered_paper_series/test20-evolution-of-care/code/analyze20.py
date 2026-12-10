import csv, json
import numpy as np
from scipy.stats import fisher_exact, mannwhitneyu, wilcoxon
from statsmodels_free import wilson, holm
G = list(csv.DictReader(open("../data/generations_raw.csv")))
F = list(csv.DictReader(open("../data/final_populations.csv")))
C = ["EVOLVE", "S1", "NONKIN", "DRIFT"]
fin = {c: [float(r["finalK"]) for r in F if r["cond"] == c and r["extinct"] == "0"] for c in C}
ext = {c: sum(r["extinct"] == "1" for r in F if r["cond"] == c) for c in C}
nrep = {c: sum(r["cond"] == c for r in F) for c in C}
thr = max(0.20, float(np.percentile(fin["DRIFT"], 95)))
est = {c: sum(k >= thr for k in fin[c]) for c in C}
def prop(k, n):
    lo, hi = wilson(k, n); return dict(k=int(k), n=n, pct=round(100 * k / n, 1), ci=[round(100 * lo, 1), round(100 * hi, 1)])
out = dict(threshold=thr, extinct=ext, n_replicates=nrep); L = []
L.append(f"Established threshold = max(0.20, DRIFT 95th pct {np.percentile(fin['DRIFT'],95):.3f}) = {thr:.3f}")
for c in C:
    k = np.array(fin[c]); e = prop(est[c], nrep[c])
    out[c] = dict(finalK=k.tolist(), median=float(np.median(k)), mean=float(k.mean()), q=[float(x) for x in np.percentile(k, [10, 90])],
                  established=e, extinct=ext[c])
    L.append(f"{c:7s} final mean K: median {np.median(k):.3f}, mean {k.mean():.3f}, 10-90% [{np.percentile(k,10):.3f}, {np.percentile(k,90):.3f}] "
             f"| established {e['k']}/{e['n']} ({e['pct']}%, Wilson {e['ci']}) | extinct {ext[c]}")
ps, labs = [], []
for b in ("DRIFT", "S1", "NONKIN"):
    ps.append(fisher_exact([[est["EVOLVE"], nrep["EVOLVE"] - est["EVOLVE"]], [est[b], nrep[b] - est[b]]])[1]); labs.append(f"established EVOLVE vs {b} (Fisher)")
for b in ("DRIFT", "S1", "NONKIN"):
    ps.append(mannwhitneyu(fin["EVOLVE"], fin[b], alternative="two-sided").pvalue); labs.append(f"final K EVOLVE vs {b} (Mann-Whitney)")
hs = holm(ps); out["primary"] = [dict(test=l, p=p, p_holm=h) for l, p, h in zip(labs, ps, hs)]
L.append("\n== PRIMARY (Holm over 6)"); L += [f"{l:42s} p={p:.3g} Holm={h:.3g}" for l, p, h in zip(labs, ps, hs)]
# secondary
def mat(c, gens):
    by = {}
    for r in G:
        if r["cond"] == c and int(r["gen"]) in gens:
            by.setdefault(r["rep"], []).append(int(r["infant_mature"]) / int(r["n_families"]))
    return {k: np.mean(v) for k, v in by.items()}
e5, l5 = mat("EVOLVE", range(0, 5)), mat("EVOLVE", range(25, 30)); ks = sorted(set(e5) & set(l5))
p2 = [mannwhitneyu(fin["S1"], fin["DRIFT"]).pvalue, mannwhitneyu(fin["NONKIN"], fin["DRIFT"]).pvalue,
      wilcoxon([e5[k] for k in ks], [l5[k] for k in ks]).pvalue]
h2 = holm(p2); l2 = ["final K S1 vs DRIFT (MWU)", "final K NONKIN vs DRIFT (MWU)", "EVOLVE maturation gens 1-5 vs 26-30 (Wilcoxon)"]
out["secondary"] = [dict(test=l, p=p, p_holm=h) for l, p, h in zip(l2, p2, h2)]
L.append("\n== SECONDARY (Holm over 3)"); L += [f"{l:48s} p={p:.3g} Holm={h:.3g}" for l, p, h in zip(l2, p2, h2)]
# descriptive per condition: pooled maturation early/late, targeting, survivors
L.append("\n== Descriptive (pooled over replicates; families are not independent across generations)")
for c in C:
    rows = [r for r in G if r["cond"] == c]
    def pool(gs):
        x = [r for r in rows if int(r["gen"]) in gs]
        return prop(sum(int(r["infant_mature"]) for r in x), sum(int(r["n_families"]) for r in x))
    a, b = pool(range(0, 5)), pool(range(25, 30))
    gv = sum(int(r["gives"]) for r in rows); nd = sum(int(r["needy_gives"]) for r in rows); fl = sum(int(r["failed_gives"]) for r in rows)
    sv = np.mean([int(r["survivors"]) for r in rows if int(r["gen"]) >= 25])
    pa = prop(sum(int(r["parent_survived"]) for r in rows if int(r["gen"]) >= 25), sum(int(r["n_families"]) for r in rows if int(r["gen"]) >= 25))
    out[c].update(maturation_gens1_5=a, maturation_gens26_30=b, gives=gv, needy_gives=nd, failed_gives=fl, mean_survivors_late=float(sv), parent_survival_late=pa)
    L.append(f"{c:7s} infant maturation gens 1-5 {a['pct']}% {a['ci']} -> gens 26-30 {b['pct']}% {b['ci']} | adult survival gens 26-30 {pa['pct']}% "
             f"| survivors/gen (late) {sv:.1f} of 24 slots | gives {gv} (to needy infant {nd}, {100*nd/max(gv,1):.0f}%), failed {fl}")
# trajectories
traj = {}
for c in C:
    M = np.full((nrep[c], 31), np.nan)
    for r in G:
        if r["cond"] == c:
            M[int(r["rep"]), int(r["gen"])] = float(r["meanK"])
    for rr in F:
        if rr["cond"] == c and rr["extinct"] == "0":
            M[int(rr["rep"]), 30] = float(rr["finalK"])
    traj[c] = M.tolist()
out["trajectories"] = traj
json.dump(out, open("../results/stats_test20.json", "w"), indent=1, default=float)
open("../results/results_table.txt", "w").write("TEST 20 EVOLUTION OF CARE (12 replicate populations x 4 conditions; N=12, 30 generations)\n" + "\n".join(L) + "\n")
print("\n".join(L))
