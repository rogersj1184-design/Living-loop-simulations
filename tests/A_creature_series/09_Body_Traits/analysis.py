#!/usr/bin/env python3
"""Stats + charts for Test 09 (inherited body traits). Reads raw_body.json."""
import json
from pathlib import Path
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
D = json.load(open(ROOT / "raw_body.json")); C = D["config"]; RUNS = D["runs"]
T_END = C["T_END"]; LOGE = C["LOG_EVERY"]; NS = T_END // LOGE; NAGE = C["NEWBORN_AGE"]; TR = C["traits"]; SEEDS = C["seeds"]
DES = ["BM", "BO", "MO", "NO", "MIX"]; LOOPS = ["LOOP", "OPEN"]
NAME = {"BM": "BODY+MIND", "BO": "BODY-only", "MO": "MIND-only", "NO": "NONE", "MIX": "MIX"}
COL = {"BM": "#1b9e77", "BO": "#d95f02", "MO": "#7570b3", "NO": "#888888", "MIX": "#222222"}
R = {(r["design"], r["loop"], r["seed"]): r for r in RUNS}
FIRST, LAST = slice(0, 1000 // LOGE), slice(2000 // LOGE, 3000 // LOGE)

def popfull(r): return np.array(r["pop"] + [0] * (NS - len(r["pop"])), dtype=float)
def meanpop(r): return float(popfull(r).mean())
def ratio_thirds(r): return float(popfull(r)[LAST].mean() / max(1e-9, popfull(r)[FIRST].mean()))
def newborn_surv(r, fresh=None, lo=0, hi=None):
    hi = T_END if hi is None else hi; v = []
    for x in r["recs"]:
        if x["founder"] or x["birth_t"] > T_END - NAGE or not (lo <= x["birth_t"] < hi): continue
        if fresh is not None and x["fresh"] != fresh: continue
        v.append(1.0 if x["age"] >= NAGE else 0.0)
    return float(np.mean(v)) if v else np.nan
def recovery(r):
    p = popfull(r); out = []
    for tc in r["changes"]:
        i0, i1 = tc // LOGE, (tc + 200) // LOGE
        if p[i0] > 0 and i1 < NS: out.append(p[i1] / p[i0])
    return float(np.mean(out)) if out else np.nan
def end_trait(r, j):
    return float(r["traits"][-1][j]) if r["end_pop"] > 0 and r["traits"] and r["traits"][-1] is not None else np.nan
def share(r, fam):
    if r["end_pop"] == 0: return np.nan
    s = r["modes"][-1]; tot = sum(s.values())
    return sum(s[m] for m in fam) / tot if tot else np.nan
def vals(d, lp, f): return np.array([f(R[(d, lp, s)]) for s in SEEDS], dtype=float)
def mw(x, y):
    x1, y1 = x[~np.isnan(x)], y[~np.isnan(y)]
    if len(x1) < 3 or len(y1) < 3: return np.nan, f"{len(x1)}/{len(y1)}"
    try: return float(stats.mannwhitneyu(x1, y1, alternative="two-sided").pvalue), f"{len(x1)}/{len(y1)}"
    except ValueError: return 1.0, f"{len(x1)}/{len(y1)}"
def wil(x, y):
    ok = ~(np.isnan(x) | np.isnan(y)); d = (x - y)[ok]
    if len(d) < 3: return np.nan, str(int(ok.sum()))
    if np.all(d == 0): return 1.0, str(int(ok.sum()))
    try: return float(stats.wilcoxon(x[ok], y[ok]).pvalue), str(int(ok.sum()))
    except ValueError: return 1.0, str(int(ok.sum()))
def T(label, x, y, kind):
    p, n = mw(x, y) if kind == "mw" else wil(x, y)
    t = dict(label=label, mean_1=float(np.nanmean(x)) if np.any(~np.isnan(x)) else np.nan, mean_2=float(np.nanmean(y)) if np.any(~np.isnan(y)) else np.nan, p_raw=p, n=n)
    if kind == "mw": t["p_sens"] = wil(x, y)[0]
    return t
def holm(ts):
    idx = [i for i, t in enumerate(ts) if not np.isnan(t["p_raw"])]; o = sorted(idx, key=lambda i: ts[i]["p_raw"]); m = len(idx); run = 0.0
    for k, i in enumerate(o): run = max(run, min(1.0, (m - k) * ts[i]["p_raw"])); ts[i]["p_holm"] = run
    for i, t in enumerate(ts):
        if i not in idx: t["p_holm"] = np.nan

L = "LOOP"
CONTR = [("BM", "MO", "body effect | full mind"), ("BO", "NO", "body effect | blank mind"), ("BM", "BO", "mind effect | inherited body"), ("MO", "NO", "mind effect | random body")]
Q1 = [T(f"Q1 fresh-period newborn survival: {a} vs {b} ({w})", vals(a, L, lambda r: newborn_surv(r, True)), vals(b, L, lambda r: newborn_surv(r, True)), "mw") for a, b, w in CONTR]
holm(Q1)
Q2a = []
for d in ("BM", "BO"):
    for j, g in enumerate(TR):
        Q2a.append(T(f"Q2a {d}-LOOP: {g} gene, living at end vs founders' mean", vals(d, L, lambda r, j=j: end_trait(r, j)), vals(d, L, lambda r, j=j: float(np.mean([b[j] for b in r["founder_body"]]))), "wil"))
holm(Q2a)
Q2b = [T(f"Q2b population last third / first third: {a} vs {b} ({w})", vals(a, L, ratio_thirds), vals(b, L, ratio_thirds), "mw") for a, b, w in CONTR]
holm(Q2b)
Q2c = [T(f"Q2c {d}-LOOP newborn survival, births in last third vs first third", vals(d, L, lambda r: newborn_surv(r, None, 2000, T_END)), vals(d, L, lambda r: newborn_surv(r, None, 0, 1000)), "wil") for d in ("BM", "BO", "MO", "NO")]
holm(Q2c)
Q3 = [T("Q3 mean population: BM vs BO", vals("BM", L, meanpop), vals("BO", L, meanpop), "mw"), T("Q3 mean population: BM vs MO", vals("BM", L, meanpop), vals("MO", L, meanpop), "mw")]
for lp in LOOPS:
    x = vals("MIX", lp, lambda r: share(r, ["BM", "BO"])); p, n = wil(x, np.full(len(x), 0.5))
    Q3.append(dict(label=f"Q3 MIX-{lp}: end share of body-inheriting families (BM+BO) vs 1/2", mean_1=float(np.nanmean(x)) if np.any(~np.isnan(x)) else np.nan, mean_2=0.5, p_raw=p, n=n))
    x = vals("MIX", lp, lambda r: share(r, ["BM"])); p, n = wil(x, np.full(len(x), 0.25))
    Q3.append(dict(label=f"Q3 MIX-{lp}: end share of BODY+MIND vs 1/4", mean_1=float(np.nanmean(x)) if np.any(~np.isnan(x)) else np.nan, mean_2=0.25, p_raw=p, n=n))
holm(Q3)
Q4 = []
for d in DES:
    Q4.append(T(f"Q4 {d}: LOOP vs OPEN mean population", vals(d, "LOOP", meanpop), vals(d, "OPEN", meanpop), "mw"))
    Q4.append(T(f"Q4 {d}: LOOP vs OPEN newborn survival to {NAGE}", vals(d, "LOOP", lambda r: newborn_surv(r)), vals(d, "OPEN", lambda r: newborn_surv(r)), "mw"))
    Q4.append(T(f"Q4 {d}: LOOP vs OPEN recovery ratio (+200/at change)", vals(d, "LOOP", recovery), vals(d, "OPEN", recovery), "mw"))
holm(Q4)
# exploratory
EX = []
def ex(label, x, y, kind="mw"):
    p, n = mw(x, y) if kind == "mw" else wil(x, y)
    EX.append(dict(label=label, mean_1=float(np.nanmean(x)) if np.any(~np.isnan(x)) else np.nan, mean_2=float(np.nanmean(y)) if np.any(~np.isnan(y)) else np.nan, p_raw=p, n=n))
for a, b, w in CONTR:
    ex(f"settled-period newborn survival: {a} vs {b} ({w})", vals(a, L, lambda r: newborn_surv(r, False)), vals(b, L, lambda r: newborn_surv(r, False)))
    ex(f"newborn survival, all births: {a} vs {b} ({w})", vals(a, L, lambda r: newborn_surv(r)), vals(b, L, lambda r: newborn_surv(r)))
    ex(f"mean population: {a} vs {b} ({w})", vals(a, L, meanpop), vals(b, L, meanpop))
for d in ("MO", "NO"):
    for j, g in enumerate(TR):
        ex(f"{d}-LOOP (body NOT inherited): {g} gene of the living at end vs 0.5 (survival selection only)", vals(d, L, lambda r, j=j: end_trait(r, j)), np.full(len(SEEDS), 0.5), "wil")
for d in ("BM", "BO"):
    for j, g in enumerate(TR):
        ex(f"{d}-LOOP: {g} gene, first-third mean of living vs last-third mean of living (paired)",
           vals(d, L, lambda r, j=j: float(np.nanmean([t[j] for t in r["traits"][FIRST] if t is not None])) if any(t is not None for t in r["traits"][FIRST]) else np.nan),
           vals(d, L, lambda r, j=j: float(np.nanmean([t[j] for t in r["traits"][LAST] if t is not None])) if len(r["traits"]) > LAST.start and any(t is not None for t in r["traits"][LAST]) else np.nan), "wil")
for a, b in (("BM", "MO"), ("BO", "NO")):
    for j, g in enumerate(TR):
        ex(f"END GENE inheritance effect: {a}-LOOP vs {b}-LOOP, {g} gene of the living at end (inherited body vs random-body survival filtering)", vals(a, L, lambda r, j=j: end_trait(r, j)), vals(b, L, lambda r, j=j: end_trait(r, j)))
# gene-vs-offspring (selection) correlations, descriptive
sel = {}
for d in DES[:4]:
    allm = [x for s in SEEDS for x in R[(d, L, s)]["recs"] if x["mature"]]
    sel[d] = {}
    for j, g in enumerate(TR):
        xs = [x["body"][j] for x in allm]; ys = [x["n_off"] for x in allm]
        rho, p = stats.spearmanr(xs, ys) if len(set(ys)) > 1 else (np.nan, np.nan)
        sel[d][g] = dict(rho=float(rho), p=float(p), n=len(xs))
# descriptive
desc = {}
for d in DES:
    for lp in LOOPS:
        rs = [R[(d, lp, s)] for s in SEEDS]
        allm = [x for r in rs for x in r["recs"] if x["mature"]]
        desc[f"{d}-{lp}"] = dict(mean_pop=float(np.mean([meanpop(r) for r in rs])), end_pop=float(np.mean([r["end_pop"] for r in rs])),
            extinct=int(sum(r["extinct_at"] is not None for r in rs)),
            median_extinct=(float(np.median([r["extinct_at"] for r in rs if r["extinct_at"] is not None])) if any(r["extinct_at"] is not None for r in rs) else None),
            births=float(np.mean([sum(1 for x in r["recs"] if not x["founder"]) for r in rs])),
            nb_settled=float(np.nanmean([newborn_surv(r, False) for r in rs])), nb_fresh=float(np.nanmean([newborn_surv(r, True) for r in rs])),
            recovery=(float(np.nanmean([recovery(r) for r in rs])) if any(~np.isnan(recovery(r)) for r in rs) else None),
            ratio_thirds=float(np.mean([ratio_thirds(r) for r in rs])), pop_first=float(np.mean([popfull(r)[FIRST].mean() for r in rs])), pop_last=float(np.mean([popfull(r)[LAST].mean() for r in rs])),
            never=(sum(x["n_off"] == 0 for x in allm), len(allm)),
            end_traits={g: (float(np.nanmean([end_trait(r, j) for r in rs])) if any(~np.isnan(end_trait(r, j)) for r in rs) else None) for j, g in enumerate(TR)},
            mix_end={m: float(np.nanmean([share(r, [m]) for r in rs])) for m in ("BM", "BO", "MO", "NO")} if d == "MIX" and any(r["end_pop"] > 0 for r in rs) else None)
def clean(o):
    if isinstance(o, float) and np.isnan(o): return None
    return float(o) if isinstance(o, (np.floating,)) else o
json.dump(dict(Q1=Q1, Q2a=Q2a, Q2b=Q2b, Q2c=Q2c, Q3=Q3, Q4=Q4, exploratory=EX, selection=sel, descriptive=desc, config=C), open(ROOT / "stats.json", "w"), indent=1, default=lambda o: None if (isinstance(o, float) and np.isnan(o)) else float(o))

tt = np.arange(NS) * LOGE
def shade(a):
    for tc in range(C["CHANGE_EVERY"], T_END, C["CHANGE_EVERY"]): a.axvline(tc, color="red", ls=":", lw=1)
def meanseries(d, lp, f, minn=3):
    M = np.array([[f(R[(d, lp, s)], i) for i in range(NS)] for s in SEEDS], dtype=float)
    cnt = (~np.isnan(M)).sum(0)
    with np.errstate(all="ignore"): mu = np.nanmean(M, 0)
    return np.where(cnt >= minn, mu, np.nan)
trait_at = lambda j: (lambda r, i: r["traits"][i][j] if i < len(r["traits"]) and r["traits"][i] is not None else np.nan)
fig, ax = plt.subplots(1, 5, figsize=(21, 4.4))
for j, g in enumerate(TR):
    for d in ("BM", "BO", "MO", "NO"):
        ax[j].plot(tt, meanseries(d, "LOOP", trait_at(j)), color=COL[d], label=NAME[d], lw=2 if d in ("BM", "BO") else 1.4, ls="-" if d in ("BM", "BO") else "--")
    ax[j].axhline(0.5, color="gray", ls=":"); shade(ax[j]); ax[j].set_title(f"{g} gene: mean of the living\n(LOOP villages; founders' mean 0.5)", fontsize=10); ax[j].set_xlabel("tick (red = new layout)"); ax[j].set_ylim(0.2, 0.9); ax[j].grid(alpha=.25)
ax[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(ROOT / "chart_traits.png", dpi=140); plt.close(fig)

fig, ax = plt.subplots(2, 2, figsize=(13, 9))
for jj, lp in enumerate(LOOPS):
    for d in DES:
        M = np.array([popfull(R[(d, lp, s)]) for s in SEEDS]); mu = M.mean(0); se = M.std(0, ddof=1) / np.sqrt(len(SEEDS))
        ax[0, jj].plot(tt, mu, color=COL[d], label=NAME[d], lw=2); ax[0, jj].fill_between(tt, mu - se, mu + se, color=COL[d], alpha=.1)
    shade(ax[0, jj]); ax[0, jj].set_title(f"Population over time - {lp} villages (extinct = 0)"); ax[0, jj].legend(fontsize=8); ax[0, jj].grid(alpha=.25); ax[0, jj].set_xlabel("tick")
    for m in ("BM", "BO", "MO", "NO"):
        f = lambda r, i, m=m: (r["modes"][i][m] / sum(r["modes"][i].values())) if i < len(r["modes"]) and sum(r["modes"][i].values()) > 0 else np.nan
        ax[1, jj].plot(tt, meanseries("MIX", lp, f), color=COL[m], label=NAME[m], lw=2)
    shade(ax[1, jj]); ax[1, jj].axhline(.25, color="gray", ls="--"); ax[1, jj].set_ylim(0, 1); ax[1, jj].set_title(f"MIX {lp}: share of living by family\n(only ticks with >=3 villages alive)", fontsize=10); ax[1, jj].legend(fontsize=8); ax[1, jj].grid(alpha=.25); ax[1, jj].set_xlabel("tick")
fig.tight_layout(); fig.savefig(ROOT / "chart_population.png", dpi=140); plt.close(fig)

fig, ax = plt.subplots(1, 5, figsize=(21, 4.2), sharey=True)
for a, d in zip(ax, DES):
    for lp, ls in (("LOOP", "-"), ("OPEN", "--")):
        M = np.array([popfull(R[(d, lp, s)]) for s in SEEDS]); mu = M.mean(0); se = M.std(0, ddof=1) / np.sqrt(len(SEEDS))
        a.plot(tt, mu, ls, color=COL[d], lw=2, label=lp); a.fill_between(tt, mu - se, mu + se, color=COL[d], alpha=.1)
    shade(a); a.set_title(f"{NAME[d]}: loop (solid) vs no-loop (dashed)", fontsize=10); a.set_xlabel("tick"); a.grid(alpha=.25)
ax[0].set_ylabel("living creatures (extinct = 0)")
fig.tight_layout(); fig.savefig(ROOT / "chart_loop_vs_noloop.png", dpi=140); plt.close(fig)

def fm(p): return "nan" if p is None or (isinstance(p, float) and np.isnan(p)) else f"{p:.3g}"
for k, d in desc.items(): print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in d.items() if a != "end_traits"}, {g: (round(v, 2) if v is not None else None) for g, v in d["end_traits"].items()})
for nm, ts in (("Q1", Q1), ("Q2a", Q2a), ("Q2b", Q2b), ("Q2c", Q2c), ("Q3", Q3), ("Q4", Q4)):
    for t in ts: print(nm, f"{t['label'][:100]:100s} {fm(t['mean_1'])} vs {fm(t['mean_2'])} n={t['n']} p={fm(t['p_raw'])} holm={fm(t['p_holm'])}")
for t in EX: print("EX", f"{t['label'][:100]:100s} {fm(t['mean_1'])} vs {fm(t['mean_2'])} n={t['n']} p={fm(t['p_raw'])}")
for d, v in sel.items(): print("SEL", d, {g: round(x["rho"], 2) for g, x in v.items()})
