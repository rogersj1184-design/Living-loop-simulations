import json, numpy as np
from scipy.stats import fisher_exact, mannwhitneyu
R = json.load(open("study2_raw.json"))
P = ["Scout", "Guardian", "Buddy"]
def sel(world, cond, prof=None):
    return [r for r in R if r["world"] == world and r["cond"] == cond and (prof is None or r["profile"] == prof)]
def surv(rs): return sum(r["survived"] for r in rs)
def steps(rs): return [r["life_steps"] for r in rs]
def cliff(a, b):
    a = np.array(a); b = np.array(b); return float(np.mean(np.sign(a[:, None] - b[None, :])))
def holm(ps):
    o = np.argsort(ps); m = len(ps); adj = [0] * m; run = 0
    for i, j in enumerate(o):
        run = max(run, min(1, (m - i) * ps[j])); adj[j] = run
    return adj
out = {"descriptive": [], "confirmatory": [], "secondary": []}
for world in ["survivable", "hard"]:
    for cond in sorted({r["cond"] for r in R if r["world"] == world}, key=lambda c: c):
        for prof in (P + [None]) if cond not in ("RANDOM", "REACTIVE", "QLEARN") else ["-"]:
            rs = sel(world, cond, prof if prof != "-" else None)
            if not rs: continue
            s = steps(rs)
            deaths = {}
            for r in rs: deaths[r["death"]] = deaths.get(r["death"], 0) + 1
            out["descriptive"].append(dict(world=world, cond=cond, profile=prof or "pooled", n=len(rs), survived=surv(rs),
                mean=float(np.mean(s)), sd=float(np.std(s)), median=float(np.median(s)), deaths=deaths,
                womb=sum(r["womb_survived"] for r in rs), cells=float(np.mean([r["unique_cells"] for r in rs]))))
full = sel("survivable", "FULL")
fam = []
for c in ["NO_LEARN", "NO_MEMORY", "NO_REPLAY", "NO_PRUNE", "NO_FEEL", "NO_SELF", "NO_HUNGER", "OPEN"]:
    fam.append(("survivable", c, full, sel("survivable", c)))
fam.append(("hard", "OPEN", sel("hard", "FULL"), sel("hard", "OPEN")))
for b in ["RANDOM", "REACTIVE", "QLEARN"]:
    fam.append(("survivable", b, full, sel("survivable", b)))
ps = []
for w, c, a, b in fam:
    _, p = fisher_exact([[surv(a), len(a) - surv(a)], [surv(b), len(b) - surv(b)]])
    ps.append(p)
    out["confirmatory"].append(dict(world=w, comparison="FULL vs " + c, full=f"{surv(a)}/{len(a)}", other=f"{surv(b)}/{len(b)}",
        full_rate=surv(a)/len(a), other_rate=surv(b)/len(b), p=p, full_mean=float(np.mean(steps(a))), other_mean=float(np.mean(steps(b)))))
for d, a in zip(out["confirmatory"], holm(ps)):
    d["p_holm"] = a; d["holds"] = bool(a < 0.05 and d["full_rate"] > d["other_rate"]); d["contradiction"] = bool(a < 0.05 and d["full_rate"] < d["other_rate"])
ps = []
for prof in P:
    for c in ["OPEN", "NO_LEARN", "NO_MEMORY", "NO_REPLAY", "NO_PRUNE", "NO_FEEL", "NO_SELF", "NO_HUNGER"]:
        a, b = steps(sel("survivable", "FULL", prof)), steps(sel("survivable", c, prof)); ps.append(mannwhitneyu(a, b).pvalue)
        out["secondary"].append(dict(world="survivable", profile=prof, comparison="FULL vs " + c, diff=float(np.mean(a) - np.mean(b)), cliff=cliff(a, b), p=ps[-1],
            surv=f"{surv(sel('survivable','FULL',prof))} vs {surv(sel('survivable',c,prof))}", p_fisher=fisher_exact([[surv(sel('survivable','FULL',prof)),60-surv(sel('survivable','FULL',prof))],[surv(sel('survivable',c,prof)),60-surv(sel('survivable',c,prof))]])[1]))
    a, b = steps(sel("hard", "FULL", prof)), steps(sel("hard", "OPEN", prof)); ps.append(mannwhitneyu(a, b).pvalue)
    out["secondary"].append(dict(world="hard", profile=prof, comparison="FULL vs OPEN", diff=float(np.mean(a) - np.mean(b)), cliff=cliff(a, b), p=ps[-1],
        surv=f"{surv(sel('hard','FULL',prof))} vs {surv(sel('hard','OPEN',prof))}", p_fisher=fisher_exact([[surv(sel('hard','FULL',prof)),60-surv(sel('hard','FULL',prof))],[surv(sel('hard','OPEN',prof)),60-surv(sel('hard','OPEN',prof))]])[1]))
for d, a in zip(out["secondary"], holm(ps)): d["p_holm"] = a
json.dump(out, open("study2_stats.json", "w"), indent=1)
print("== DESCRIPTIVE")
for d in out["descriptive"]: print(f"{d['world']:10s} {d['cond']:9s} {d['profile']:8s} {d['survived']:3d}/{d['n']:3d}  {d['mean']:6.1f}±{d['sd']:5.1f} womb {d['womb']} cells {d['cells']:.1f} {d['deaths']}")
print("== CONFIRMATORY (Fisher, Holm over 12)")
for d in out["confirmatory"]: print(f"{d['world']:10s} {d['comparison']:18s} {d['full']:>7s} vs {d['other']:>7s} p={d['p']:.3g} holm={d['p_holm']:.3g} holds={d['holds']} contra={d['contradiction']}")
print("== SECONDARY (MWU, Holm over 27)")
for d in out["secondary"]: print(f"{d['world']:10s} {d['profile']:8s} {d['comparison']:18s} surv {d['surv']:9s} pF={d['p_fisher']:.3g} d={d['diff']:+7.1f} cliff={d['cliff']:+.2f} p={d['p']:.3g} holm={d['p_holm']:.3g}")
