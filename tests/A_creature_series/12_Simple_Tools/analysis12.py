#!/usr/bin/env python3
import json
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon, fisher_exact
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent
R = json.load(open(H / "raw_tools.json")); seeds = R["config"]["seeds"]; NP = 120; T = 3000
CO = ["TOOL-LOOP", "TOOL-OPEN", "NOTOOL-LOOP", "TOOL-LOOP-NOIMIT", "TOOL-LOOP-NOINH"]
by = {c: {r["seed"]: r for r in R["runs"] if r["cond"] == c} for c in CO}
L = []; out = {}
def P(*a):
    s = " ".join(str(x) for x in a); print(s); L.append(s)
def popser(r): return np.array(list(r["pop"]) + [0] * (NP - len(r["pop"])), float)
def mean_pop(r): return popser(r).mean()
def newborn(r):
    rec = [x for x in r["recs"] if x["birth_t"] > 0 and x["birth_t"] <= T - 100]
    return np.mean([(x["death_t"] is None) or (x["death_t"] - x["birth_t"] >= 100) for x in rec]) if rec else np.nan
def thirds(r):
    p = popser(r); a = p[:40].mean(); return p[80:].mean() / a if a > 0 else np.nan
def meal_rate(r): ct = popser(r).sum() * 25; return r["n_eat_tool"] * 100.0 / ct if ct > 0 else np.nan
def wp(a, b):
    a, b = np.array(a, float), np.array(b, float); k = ~(np.isnan(a) | np.isnan(b)); a, b = a[k], b[k]
    return (float(wilcoxon(a, b).pvalue) if len(a) >= 5 and not np.allclose(a, b) else 1.0), int(k.sum()), float(a.mean()), float(b.mean())
def paired(name, f, ca, cb):
    p, n, a, b = wp([f(by[ca][s]) for s in seeds], [f(by[cb][s]) for s in seeds]); return dict(name=name, a=a, b=b, n=n, p=p)
def holm(ts):
    ps = np.array([t["p"] for t in ts]); o = np.argsort(ps); m = len(ps); run = 0
    for rank, i in enumerate(o): run = max(run, (m - rank) * ps[i]); ts[i]["holm"] = float(min(1, run))
    return ts
A = holm([paired(f"A: TOOL-LOOP vs NOTOOL-LOOP, {nm}", f, "TOOL-LOOP", "NOTOOL-LOOP") for nm, f in (("mean population", mean_pop), ("newborn survival", newborn), ("pop last/first third", thirds))] +
         [paired(f"A: TOOL-LOOP vs TOOL-OPEN, {nm}", f, "TOOL-LOOP", "TOOL-OPEN") for nm, f in (("mean population", mean_pop), ("newborn survival", newborn))])
def share(c, f): return sum(1 for r in by[c].values() if f(r))
anyf = lambda r: r["n_eat_tool"] >= 1; susf = lambda r: r["n_eat_tool"] >= 20; madef = lambda r: len(r["combos"]) >= 1
B = []
for nm, f in (("≥1 tool meal", anyf), ("sustained (≥20 tool meals)", susf)):
    a, b = share("TOOL-LOOP", f), share("TOOL-OPEN", f); n = len(seeds)
    p = float(fisher_exact([[a, n - a], [b, n - b]])[1]); B.append(dict(name=f"B: share of villages with {nm}, TOOL-LOOP vs TOOL-OPEN", a=a, b=b, n=n, p=p))
holm(B)
C = holm([paired(f"C: tool meals/creature/100t, TOOL-LOOP vs {x}", meal_rate, "TOOL-LOOP", x) for x in ("TOOL-LOOP-NOIMIT", "TOOL-LOOP-NOINH")] +
         [paired(f"C: mean population, TOOL-LOOP vs {x}", mean_pop, "TOOL-LOOP", x) for x in ("TOOL-LOOP-NOIMIT", "TOOL-LOOP-NOINH")])
def imit_end(r):
    v = [x["imit"] for x in r["recs"] if x["death_t"] is None]; return np.mean(v) if v else np.nan
v = np.array([imit_end(r) for r in by["TOOL-LOOP"].values()]); v = v[~np.isnan(v)] - 0.5
Dt = [dict(name="D: TOOL-LOOP imitation dial at end vs 0.5", mean=float(v.mean() + 0.5), n=len(v), p=float(wilcoxon(v).pvalue) if len(v) >= 5 and not np.allclose(v, 0) else 1.0, holm=None)]
Dt[0]["holm"] = Dt[0]["p"]
out.update(A=A, B=B, C=C, D=Dt)
for fam in (A, B, C, Dt):
    for t in fam: P(t["name"] + ": " + ", ".join(f"{k}={v_:.4g}" if isinstance(v_, float) else f"{k}={v_}" for k, v_ in t.items() if k != "name"))
# emergence / timing / table
tab = {}
for c in CO:
    rs = list(by[c].values()); n = len(rs)
    fm = [min(e[0] for e in r["combos"]) for r in rs if r["combos"]]; ft = [min(e[0] for e in r["teats"]) for r in rs if r["teats"]]
    users = [sum(1 for x in r["recs"] if x["tool_first_t"] is not None) for r in rs]
    tab[c] = dict(n=n, mean_pop=float(np.mean([mean_pop(r) for r in rs])), extinct=sum(r["extinct_at"] is not None for r in rs), newborn=float(np.nanmean([newborn(r) for r in rs])),
                  thirds=float(np.nanmean([thirds(r) for r in rs])), made=share(c, madef), any_meal=share(c, anyf), sustained=share(c, susf),
                  first_made_median=float(np.median(fm)) if fm else None, first_meal_median=float(np.median(ft)) if ft else None,
                  tools_made_per_village=float(np.mean([len(r["combos"]) for r in rs])), tool_meals_per_village=float(np.mean([r["n_eat_tool"] for r in rs])),
                  tool_meal_share=float(np.sum([r["n_eat_tool"] for r in rs]) / max(1, np.sum([r["n_eat_tool"] + r["n_eat_norm"] for r in rs]))),
                  users_per_village=float(np.mean(users)), users_median_sustained=float(np.median([u for u, r in zip(users, rs) if r["n_eat_tool"] >= 20])) if any(r["n_eat_tool"] >= 20 for r in rs) else None)
    og = [x["origin"] for r in rs for x in r["recs"] if x["origin"]]
    tab[c]["origins"] = {k: og.count(k) for k in ("self", "imitated", "inherited")}
out["table"] = tab; P(json.dumps(tab, indent=1))
# cumulative emergence curve
grid = list(range(0, 3001, 250)); curve = {}
for c in CO:
    rs = list(by[c].values())
    curve[c] = dict(meal=[float(np.mean([any(e[0] <= g for e in r["teats"]) for r in rs])) for g in grid], made=[float(np.mean([any(e[0] <= g for e in r["combos"]) for r in rs])) for g in grid])
out["curve"] = curve; P("curve", json.dumps({c: [round(x, 2) for x in curve[c]["meal"]] for c in CO}))
# spread: share of living that has ever eaten with a tool
sp = {}
for c in CO:
    M = []
    for r in by[c].values():
        u = np.array(list(r["users"]) + [0] * (NP - len(r["users"])), float); p = popser(r); M.append(np.where(p > 0, u / np.maximum(p, 1), np.nan))
    Mq = np.array(M); sp[c] = np.nanmean(Mq, 0); sp[c][np.sum(~np.isnan(Mq), 0) < 3] = np.nan   # needs >=3 villages alive
out["spread_end"] = {c: float(np.nanmean(sp[c][100:])) for c in CO}; P("share of living with tool experience (ticks 2500-3000)", out["spread_end"])
# origin by time of first meal (early vs late users) in TOOL-LOOP
org_t = {}
for c in ("TOOL-LOOP", "TOOL-LOOP-NOIMIT", "TOOL-LOOP-NOINH"):
    rows = [(x["tool_first_t"], x["origin"]) for r in by[c].values() for x in r["recs"] if x["origin"]]
    for lo, hi in ((0, 1000), (1000, 2000), (2000, 3000)):
        q = [o for t, o in rows if lo <= t < hi]; org_t[f"{c} {lo}-{hi}"] = {k: q.count(k) for k in ("self", "imitated", "inherited")}
out["origin_by_time"] = org_t; P(json.dumps(org_t))
# who uses tools / does it pay (exploratory)
rows = [x for r in by["TOOL-LOOP"].values() for x in r["recs"] if x["age"] >= 200]
us = [x for x in rows if x["tool_first_t"] is not None]; nu = [x for x in rows if x["tool_first_t"] is None]
out["users_vs_nonusers"] = dict(n_users=len(us), n_non=len(nu), imit_users=float(np.mean([x["imit"] for x in us])) if us else None, imit_non=float(np.mean([x["imit"] for x in nu])) if nu else None,
                                off_users=float(np.mean([x["n_off"] for x in us])) if us else None, off_non=float(np.mean([x["n_off"] for x in nu])) if nu else None,
                                age_users=float(np.mean([x["age"] for x in us])) if us else None, age_non=float(np.mean([x["age"] for x in nu])) if nu else None)
P("users vs non-users (TOOL-LOOP, age>=200, exploratory)", out["users_vs_nonusers"])
json.dump(out, open(H / "stats.json", "w"), indent=1, default=float); (H / "analysis_out.txt").write_text("\n".join(L))
# charts
colr = {"TOOL-LOOP": "C3", "TOOL-OPEN": "C1", "NOTOOL-LOOP": "C0", "TOOL-LOOP-NOIMIT": "C2", "TOOL-LOOP-NOINH": "C4"}
fig, axes = plt.subplots(1, 2, figsize=(12, 4.3))
for c in CO:
    if c == "NOTOOL-LOOP": continue
    axes[0].plot(grid, curve[c]["made"], marker="o", color=colr[c], label=c); axes[1].plot(grid, curve[c]["meal"], marker="o", color=colr[c], label=c)
axes[0].set_title("Share of villages with ≥1 tool made, by tick"); axes[1].set_title("Share of villages with ≥1 tool MEAL, by tick")
for a_ in axes: a_.set_xlabel("tick"); a_.set_ylim(0, 1.02)
axes[0].legend(fontsize=8); plt.tight_layout(); plt.savefig(H / "chart_emergence.png", dpi=140); plt.close()
fig, axes = plt.subplots(1, 2, figsize=(12, 4.3)); xs = np.arange(NP) * 25
for c in ("TOOL-LOOP", "TOOL-OPEN", "TOOL-LOOP-NOIMIT", "TOOL-LOOP-NOINH"): axes[0].plot(xs, sp[c], color=colr[c], label=c)
axes[0].set_title("Share of the living who have ever eaten with a tool"); axes[0].set_xlabel("tick"); axes[0].legend(fontsize=8)
cs = ["TOOL-LOOP", "TOOL-LOOP-NOIMIT", "TOOL-LOOP-NOINH"]; bottom = np.zeros(3)
for k, col in (("self", "#2ca02c"), ("imitated", "#1f77b4"), ("inherited", "#ff7f0e")):
    vals = np.array([tab[c]["origins"][k] for c in cs], float); tot_ = np.array([sum(tab[c]["origins"].values()) for c in cs], float); frac = vals / np.maximum(tot_, 1)
    axes[1].bar(cs, frac, bottom=bottom, color=col, label=k); bottom += frac
axes[1].set_title("Origin of tool users' knowledge (at first tool meal)"); axes[1].legend(fontsize=8); axes[1].tick_params(axis="x", labelsize=8)
plt.tight_layout(); plt.savefig(H / "chart_spread.png", dpi=140); plt.close()
fig, ax = plt.subplots(figsize=(8.5, 4.8))
for c in CO:
    Mx = np.array([popser(by[c][s]) for s in seeds]); m = Mx.mean(0); se = Mx.std(0, ddof=1) / np.sqrt(len(Mx))
    ax.plot(xs, m, color=colr[c], label=c, ls="--" if "OPEN" in c else "-"); ax.fill_between(xs, m - se, m + se, color=colr[c], alpha=.12)
ax.set_xlabel("tick"); ax.set_ylabel("living (mean ± SE, 15 villages)"); ax.set_title("Population by condition"); ax.legend(fontsize=8); plt.tight_layout(); plt.savefig(H / "chart_population.png", dpi=140); plt.close()
