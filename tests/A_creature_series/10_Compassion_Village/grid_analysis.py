#!/usr/bin/env python3
import json
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent
G = json.load(open(H / "raw_grid.json")); M = json.load(open(H / "raw_social.json"))
KS, DS = [0.40, 0.65, 0.90], [0.01, 0.03, 0.06]; NP = 120
seeds = G["config"]["seeds"]
ref = {c: {r["seed"]: r for r in M["runs"] if r["cond"] == c and r["seed"] in seeds} for c in ("OFF-LOOP", "SOC-LOOP")}
cell = {}
for r in G["runs"]: cell.setdefault((r["k"], r["d"], r["cond"]), {})[r["seed"]] = r
TY = ["Exploiter", "Occasional thief", "Defender", "Punisher", "Giver", "Loner"]
SNAP = list(range(500, 3001, 250)); EARLY = [500, 750, 1000, 1250]; LATE = [2000, 2250, 2500, 2750, 3000]
def popser(r): return np.array(list(r["pop"]) + [0] * (NP - len(r["pop"])), float)
def mp(r): return popser(r).mean()
def classify(r):
    res = {}
    for t in SNAP:
        w = [e for e in r["events"] if t - 500 < e[0] <= t]
        cnt = np.zeros(6)
        S, Dd, Pn, Gv = {}, {}, {}, {}
        for e in w:
            d = {3: S, 4: Dd, 2: Pn, 1: Gv}[e[3]]; d[e[1]] = d.get(e[1], 0) + 1
        for x in r["recs"]:
            if not (x["birth_t"] <= t - 50 and (x["death_t"] is None or x["death_t"] > t)): continue
            c = x["cid"]; s, dd, pn, gv = S.get(c, 0), Dd.get(c, 0), Pn.get(c, 0), Gv.get(c, 0)
            if s >= 3: cnt[0 if s >= gv else 1] += 1
            elif dd >= 3: cnt[2] += 1
            elif pn >= 3: cnt[3] += 1
            elif gv >= 4: cnt[4] += 1
            else: cnt[5] += 1
        res[t] = cnt
    return res
def Hn(v):
    p = v / v.sum() if v.sum() > 0 else None
    if p is None: return np.nan
    p = p[p > 0]; return float(-(p * np.log(p)).sum() / np.log(6))
def holm(ps):
    ps = np.array(ps); o = np.argsort(ps); m = len(ps); adj = np.zeros(m); run = 0
    for rank, i in enumerate(o): run = max(run, (m - rank) * ps[i]); adj[i] = min(1, run)
    return adj
def wp(a, b): 
    a, b = np.array(a), np.array(b)
    return 1.0 if np.allclose(a, b) else float(wilcoxon(a, b).pvalue)

rows = {}
for k in KS:
    for d in DS:
        L = cell[(k, d, "SD-LOOP")]; O = cell[(k, d, "SD-OPEN")]
        tot = {t: np.zeros(6) for t in SNAP}
        for r in L.values():
            cl = classify(r)
            for t in SNAP: tot[t] += cl[t]
        def share(snaps):
            v = sum(tot[t] for t in snaps); return v / v.sum() if v.sum() > 0 else np.full(6, np.nan)
        e, l = share(EARLY), share(LATE)
        thief = lambda s: s[0] + s[1]; gd = lambda s: s[2] + s[4]
        def label(s):
            if thief(s) >= 0.5: return "EXPLOITERS"
            if thief(s) < 0.15 and gd(s) >= 0.5: return "GIVERS/DEFENDERS"
            return "MIX"
        ext = sum(r["extinct_at"] is not None for r in L.values())
        lab_e, lab_l = label(e), label(l)
        if ext > 4: lab_e = lab_l = "COLLAPSE"
        He, Hl = np.nanmean([Hn(tot[t]) for t in EARLY]), np.nanmean([Hn(tot[t]) for t in LATE])
        poly = (Hl >= 0.35) and (Hl >= 0.7 * He)
        pm_sd = [mp(L[s]) for s in seeds]; pm_off = [mp(ref["OFF-LOOP"][s]) for s in seeds]; pm_op = [mp(O[s]) for s in seeds]
        ps = [e_ for r in L.values() for e_ in r["events"] if e_[3] == 2]
        exc = (np.mean([x[7] for x in ps]) - np.mean([x[11] / max(x[10], 1) for x in ps])) if len(ps) >= 10 else None
        allev = [e_ for r in L.values() for e_ in r["events"]]
        steals = [x for x in allev if x[3] == 3]
        rows[(k, d)] = dict(early=e.tolist(), late=l.tolist(), lab_e=lab_e, lab_l=lab_l, stable=(lab_e == lab_l), He=float(He), Hl=float(Hl), poly=bool(poly), top_late=float(np.nanmax(l)),
                            pop_sd=float(np.mean(pm_sd)), pop_off=float(np.mean(pm_off)), pop_open=float(np.mean(pm_op)), ext_loop=ext, ext_open=sum(r["extinct_at"] is not None for r in O.values()),
                            p_c1=wp(pm_sd, pm_off), p_c2=wp(pm_sd, pm_op), n_pun=len(ps), pun_excess=None if exc is None else float(exc),
                            steals_per_village=len(steals) / 8, blocked_share=float(np.mean([x[4] == 0 for x in steals])) if steals else None,
                            defends_per_village=sum(1 for x in allev if x[3] == 4) / 8, gives_per_village=sum(1 for x in allev if x[3] == 1) / 8,
                            greed_end=float(np.nanmean([r["dials"][-1][5] for r in L.values() if len(r["pop"]) == NP and r["dials"][-1]] or [np.nan])),
                            vigil_end=float(np.nanmean([r["dials"][-1][6] for r in L.values() if len(r["pop"]) == NP and r["dials"][-1]] or [np.nan])),
                            gen_end=float(np.nanmean([r["dials"][-1][0] for r in L.values() if len(r["pop"]) == NP and r["dials"][-1]] or [np.nan])),
                            tot={str(t): tot[t].tolist() for t in SNAP})
keys = list(rows)
h1 = holm([rows[x]["p_c1"] for x in keys]); h2 = holm([rows[x]["p_c2"] for x in keys])
for x, a, b in zip(keys, h1, h2):
    r = rows[x]; r["holm_c1"] = float(a); r["holm_c2"] = float(b)
    r["C1"] = bool(a >= 0.05); r["C2"] = bool(b < 0.05 and r["pop_sd"] > r["pop_open"])
    r["C3"] = (r["pun_excess"] is not None and r["pun_excess"] <= 0.05)
    r["C4"] = bool(r["late"][4] >= 0.5 and (r["late"][0] + r["late"][1]) < 0.15) if not np.isnan(r["late"][0]) else False
summ = {c: sum(rows[x][c] for x in keys) for c in ("C1", "C2", "C3", "C4")}
out = dict(rows={f"{k}|{d}": v for (k, d), v in rows.items()}, summary=summ)
json.dump(out, open(H / "stats_grid.json", "w"), indent=1, default=float)
L_ = []
def P(s): print(s); L_.append(s)
P("| k | d | late label (early) | thieves early→late | givers+def late | Hnorm early→late | top type late | poly | pop SD / OFF / OPEN | ext loop/open | C1 hp | C2 hp | punish excess (n) | steals/vil | blocked |")
for (k, d), r in rows.items():
    P(f"| {k} | {d} | {r['lab_l']} ({r['lab_e']}) | {r['early'][0]+r['early'][1]:.2f}→{r['late'][0]+r['late'][1]:.2f} | {r['late'][2]+r['late'][4]:.2f} | {r['He']:.2f}→{r['Hl']:.2f} | {r['top_late']:.2f} | {r['poly']} | {r['pop_sd']:.2f} / {r['pop_off']:.2f} / {r['pop_open']:.2f} | {r['ext_loop']}/{r['ext_open']} | {r['holm_c1']:.3f} | {r['holm_c2']:.4f} | {('%.3f' % r['pun_excess']) if r['pun_excess'] is not None else 'NA'} ({r['n_pun']}) | {r['steals_per_village']:.0f} | {r['blocked_share'] if r['blocked_share'] is None else round(r['blocked_share'],2)} |")
P(str(summ))
for (k, d), r in rows.items(): P(f"k={k} d={d} late shares " + ", ".join(f"{n}:{v:.2f}" for n, v in zip(TY, r["late"])) + f" | dials end generosity {r['gen_end']:.2f} greed {r['greed_end']:.2f} vigilance {r['vigil_end']:.2f}")
(H / "grid_out.txt").write_text("\n".join(L_))
# charts
col = {"EXPLOITERS": "#d62728", "GIVERS/DEFENDERS": "#2ca02c", "MIX": "#ff7f0e", "COLLAPSE": "#7f7f7f"}
fig, ax = plt.subplots(figsize=(6.6, 5.4))
for i, k in enumerate(KS):
    for j, d in enumerate(DS):
        r = rows[(k, d)]
        ax.add_patch(plt.Rectangle((j, 2 - i), 1, 1, color=col[r["lab_l"]], alpha=.75))
        ax.text(j + .5, 2 - i + .5, f"{r['lab_l']}\nthieves {r['late'][0]+r['late'][1]:.0%}\ngive+def {r['late'][2]+r['late'][4]:.0%}\nH {r['Hl']:.2f} {'poly' if r['poly'] else 'collapsing'}\npop {r['pop_sd']:.1f} (OFF {r['pop_off']:.1f})", ha="center", va="center", fontsize=7.5)
ax.set_xlim(0, 3); ax.set_ylim(0, 3); ax.set_xticks([.5, 1.5, 2.5]); ax.set_xticklabels([f"d={d}" for d in DS]); ax.set_yticks([.5, 1.5, 2.5]); ax.set_yticklabels([f"k={k}" for k in KS[::-1]])
ax.set_xlabel("defense cost d (energy per shield)"); ax.set_ylabel("steal profitability k (kept fraction)"); ax.set_title("Phase map, STEAL+DEFEND loop villages (late = ticks 2000–3000)")
plt.tight_layout(); plt.savefig(H / "chart_grid_phase.png", dpi=140); plt.close()
fig, axes = plt.subplots(3, 3, figsize=(12, 8), sharex=True, sharey=True); colors = plt.cm.tab10(np.linspace(0, 1, 6))
for i, k in enumerate(KS):
    for j, d in enumerate(DS):
        r = rows[(k, d)]; Mx = np.array([r["tot"][str(t)] for t in SNAP]); Mx = Mx / np.maximum(Mx.sum(1, keepdims=True), 1)
        axes[i, j].stackplot(SNAP, Mx.T, colors=colors, labels=TY); axes[i, j].set_title(f"k={k}, d={d}  H={r['Hl']:.2f}", fontsize=9); axes[i, j].set_ylim(0, 1)
axes[0, 2].legend(fontsize=7, loc="upper left", bbox_to_anchor=(1, 1)); fig.supxlabel("tick"); fig.supylabel("share of living"); plt.tight_layout(); plt.savefig(H / "chart_grid_types.png", dpi=130); plt.close()
