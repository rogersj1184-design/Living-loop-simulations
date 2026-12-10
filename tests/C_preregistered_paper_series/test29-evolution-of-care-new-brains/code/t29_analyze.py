"""Test 29 analysis (fixed in PLAN.md). Per brain, exactly Test 20's analysis, plus the pre-registered selection-
differential secondary and the descriptive original-size (replicates 0-11) check.
usage: t29_analyze.py <datadir> <resultsdir>"""
import csv, json, sys
import numpy as np
from scipy.stats import fisher_exact, mannwhitneyu, wilcoxon
from statsmodels_free import wilson, holm
D, R = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ("../data", "../results")
G = list(csv.DictReader(open(f"{D}/generations_raw.csv")))
FP = list(csv.DictReader(open(f"{D}/final_populations.csv")))
C = ["EVOLVE", "S1", "NONKIN", "DRIFT"]
ORIG = {"EVOLVE vs DRIFT": "n.s. (Holm 0.93)", "EVOLVE vs S1": "n.s. (Holm 1)", "EVOLVE vs NONKIN": "n.s. (Holm 1)"}


def prop(k, n):
    lo, hi = wilson(k, n); return dict(k=int(k), n=n, pct=round(100 * k / n, 1), ci=[round(100 * lo, 1), round(100 * hi, 1)])


def primary(fin, nrep, est):
    ps, labs, dirs = [], [], []
    for b in ("DRIFT", "S1", "NONKIN"):
        ps.append(fisher_exact([[est["EVOLVE"], nrep["EVOLVE"] - est["EVOLVE"]], [est[b], nrep[b] - est[b]]])[1])
        labs.append(f"established EVOLVE vs {b} (Fisher)"); dirs.append(est["EVOLVE"] / nrep["EVOLVE"] > est[b] / nrep[b])
    for b in ("DRIFT", "S1", "NONKIN"):
        ps.append(mannwhitneyu(fin["EVOLVE"], fin[b], alternative="two-sided").pvalue)
        labs.append(f"final K EVOLVE vs {b} (Mann-Whitney)"); dirs.append(np.median(fin["EVOLVE"]) > np.median(fin[b]))
    return [dict(test=l, p=float(p), p_holm=float(h), evolve_higher=bool(d), supported=bool(h < 0.05 and d))
            for l, p, h, d in zip(labs, ps, holm(ps), dirs)]


out, TXT = {}, []
for brain in "AB":
    Gb = [r for r in G if r["brain"] == brain]; Fb = [r for r in FP if r["brain"] == brain]
    nrep = {c: sum(r["cond"] == c for r in Fb) for c in C}
    fin = {c: [float(r["finalK"]) for r in Fb if r["cond"] == c and r["extinct"] == "0"] for c in C}
    ext = {c: sum(r["extinct"] == "1" for r in Fb if r["cond"] == c) for c in C}
    thr = max(0.20, float(np.percentile(fin["DRIFT"], 95)))
    est = {c: sum(k >= thr for k in fin[c]) for c in C}
    O = dict(threshold=thr, drift_p95=float(np.percentile(fin["DRIFT"], 95)), n_replicates=nrep, extinct=ext); L = []
    L.append(f"\n######## BRAIN {brain}  (replicates: " + ", ".join(f"{c} {nrep[c]}" for c in C) + ")")
    L.append(f"Established threshold = max(0.20, DRIFT 95th pct {O['drift_p95']:.3f}) = {thr:.3f}")
    for c in C:
        k = np.array(fin[c]); e = prop(est[c], nrep[c])
        O[c] = dict(finalK=k.tolist(), median=float(np.median(k)), mean=float(k.mean()),
                    q=[float(x) for x in np.percentile(k, [10, 90])], established=e, extinct=ext[c])
        L.append(f"{c:7s} final mean K: median {np.median(k):.3f}, mean {k.mean():.3f}, 10-90% [{np.percentile(k,10):.3f}, "
                 f"{np.percentile(k,90):.3f}] | established {e['k']}/{e['n']} ({e['pct']}%, Wilson {e['ci']}) | extinct {ext[c]}")
    O["primary"] = primary(fin, nrep, est)
    L.append("== PRIMARY (Holm over 6)")
    L += [f"{x['test']:42s} p={x['p']:.3g} Holm={x['p_holm']:.3g}  prediction supported: {x['supported']}" for x in O["primary"]]

    # secondary (Holm over 4)
    def per_rep(c, gens, f):
        by = {}
        for r in Gb:
            if r["cond"] == c and int(r["gen"]) in gens:
                v = f(r)
                if v is not None:
                    by.setdefault(r["rep"], []).append(v)
        return {k: float(np.mean(v)) for k, v in by.items()}
    matf = lambda r: int(r["infant_mature"]) / int(r["n_families"])
    self_ = lambda r: (float(r["survK"]) - float(r["meanK"])) if r.get("survK", "") not in ("", None) else None
    e5, l5 = per_rep("EVOLVE", range(0, 5), matf), per_rep("EVOLVE", range(25, 30), matf); ks = sorted(set(e5) & set(l5))
    sdE, sdD = per_rep("EVOLVE", range(30), self_), per_rep("DRIFT", range(30), self_)
    p2 = [mannwhitneyu(fin["S1"], fin["DRIFT"], alternative="two-sided").pvalue,
          mannwhitneyu(fin["NONKIN"], fin["DRIFT"], alternative="two-sided").pvalue,
          wilcoxon([e5[k] for k in ks], [l5[k] for k in ks]).pvalue,
          mannwhitneyu(list(sdE.values()), list(sdD.values()), alternative="two-sided").pvalue if sdE and sdD else float("nan")]
    l2 = ["final K S1 vs DRIFT (MWU)", "final K NONKIN vs DRIFT (MWU)", "EVOLVE maturation gens 1-5 vs 26-30 (Wilcoxon)",
          "selection differential EVOLVE vs DRIFT (MWU)"]
    h2 = holm(p2)
    O["secondary"] = [dict(test=l, p=float(p), p_holm=float(h)) for l, p, h in zip(l2, p2, h2)]
    O["selection_differential"] = dict(EVOLVE_mean=float(np.mean(list(sdE.values()))) if sdE else None,
                                       DRIFT_mean=float(np.mean(list(sdD.values()))) if sdD else None)
    O["evolve_maturation_rep_means"] = dict(early=float(np.mean([e5[k] for k in ks])), late=float(np.mean([l5[k] for k in ks])))
    L.append("== SECONDARY (Holm over 4)")
    L += [f"{l:48s} p={p:.3g} Holm={h:.3g}" for l, p, h in zip(l2, p2, h2)]
    L.append(f"   selection differential (mean K of survivors - mean K of adults, per generation, replicate mean): "
             f"EVOLVE {O['selection_differential']['EVOLVE_mean']}, DRIFT {O['selection_differential']['DRIFT_mean']}")
    # descriptive: original-size check (replicates 0-11 only)
    sub = {c: [float(r["finalK"]) for r in Fb if r["cond"] == c and r["extinct"] == "0" and int(r["rep"]) < 12] for c in C}
    nsub = {c: sum(r["cond"] == c and int(r["rep"]) < 12 for r in Fb) for c in C}
    thr_s = max(0.20, float(np.percentile(sub["DRIFT"], 95))); est_s = {c: sum(k >= thr_s for k in sub[c]) for c in C}
    O["original_size_check"] = dict(threshold=thr_s, established={c: [est_s[c], nsub[c]] for c in C},
                                    primary=primary(sub, nsub, est_s))
    L.append(f"== DESCRIPTIVE original-size check (replicates 0-11 only, threshold {thr_s:.3f}): established " +
             ", ".join(f"{c} {est_s[c]}/{nsub[c]}" for c in C))
    L += [f"   {x['test']:42s} p={x['p']:.3g} Holm={x['p_holm']:.3g}" for x in O["original_size_check"]["primary"]]
    # descriptive pooled
    L.append("== Descriptive (pooled over replicates; families not independent across generations)")
    for c in C:
        rows = [r for r in Gb if r["cond"] == c]
        def pool(gs, key="infant_mature"):
            x = [r for r in rows if int(r["gen"]) in gs]
            return prop(sum(int(r[key]) for r in x), sum(int(r["n_families"]) for r in x))
        a, b = pool(range(0, 5)), pool(range(25, 30)); pa = pool(range(25, 30), "parent_survived")
        gv = sum(int(r["gives"]) for r in rows); nd = sum(int(r["needy_gives"]) for r in rows); fl = sum(int(r["failed_gives"]) for r in rows)
        sv = float(np.mean([int(r["survivors"]) for r in rows if int(r["gen"]) >= 25]))
        O[c].update(maturation_gens1_5=a, maturation_gens26_30=b, parent_survival_late=pa, gives=gv, needy_gives=nd,
                    failed_gives=fl, mean_survivors_late=sv)
        L.append(f"{c:7s} infant maturation gens 1-5 {a['pct']}% {a['ci']} -> gens 26-30 {b['pct']}% {b['ci']} | adult survival "
                 f"gens 26-30 {pa['pct']}% | survivors/gen (late) {sv:.1f} of 24 | gives {gv} (needy {nd}, "
                 f"{100*nd/max(gv,1):.0f}%), failed {fl}")
    traj = {}
    for c in C:
        M = np.full((nrep[c], 31), np.nan)
        for r in Gb:
            if r["cond"] == c:
                M[int(r["rep"]), int(r["gen"])] = float(r["meanK"])
        for rr in Fb:
            if rr["cond"] == c and rr["extinct"] == "0":
                M[int(rr["rep"]), 30] = float(rr["finalK"])
        traj[c] = M.tolist()
    O["trajectories"] = traj
    out[brain] = O; TXT += L
out["original_test20"] = ORIG
json.dump(out, open(f"{R}/stats_test29.json", "w"), indent=1, default=float)
open(f"{R}/results_table.txt", "w").write("TEST 29 EVOLUTION OF CARE, NEW BRAINS (N = 12 adults, 30 generations, Test 20 model)\n" + "\n".join(TXT) + "\n")
print("\n".join(TXT))
