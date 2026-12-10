#!/usr/bin/env python3
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent.parent
CH = 1 / 6; L = []
def P_(*a):
    s = " ".join(str(x) for x in a); print(s); L.append(s)
COL = {"USE": "#1b9e77", "PLAIN": "#d95f02", "NONE": "#999999", "GENETIC": "#7570b3", "SHUFFLED": "#e7298a", "USE-NOSEL": "#66a61e", "USE-NOLOOP": "#a6761d", "GENETIC-NOLOOP": "#000000"}
def load(fs):
    X = {k: {} for k in ("P", "S", "Pold", "Sold", "tfirst", "frac", "fit", "absH_other")}; conds = []
    for f in fs:
        d = np.load(f, allow_pickle=True); cs = list(d["conds"]); co = d["cond_of"]
        for i, c in enumerate(cs):
            conds.append(c)
            for k in X: X[k][c] = d[k][:, co == i].astype(float)
        sched = json.loads(str(d["sched"])); G = d["P"].shape[0]
    return X, conds, sched, G
def wp(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); k = ~(np.isnan(a) | np.isnan(b)); a, b = a[k], b[k]
    return (float(wilcoxon(a, b).pvalue) if len(a) >= 5 and not np.allclose(a, b) else 1.0), len(a), float(a.mean()), float(b.mean())
def holm(ts):
    ps = np.array([t["p"] for t in ts]); o = np.argsort(ps); m = len(ps); run = 0
    for rank, i in enumerate(o): run = max(run, (m - rank) * ps[i]); ts[i]["holm"] = float(min(1, run))
    return ts
def cmp(name, fa, fb): p, n, a, b = wp(fa, fb); return dict(name=name, a=a, b=b, n=n, p=p)
def show(ts, fmt="{:.3f}"):
    for t in ts: P_(f"- {t['name']}: {fmt.format(t['a'])} vs {fmt.format(t['b'])} (n={t['n']}), p={t['p']:.4f}, Holm p={t['holm']:.4f}")

def analyse(f, tag, window=(200, 300)):
    X, conds, sched, G = load(f); n = X["P"]["USE"].shape[1]; w = slice(*window)
    mean_w = lambda k, c: X[k][c][w].mean(0)
    P_(f"\n# {tag}: {n} lineages per condition, {G} generations, first rule change at gen {sched[0][0][1]}\n")
    P_("## Checkpoints (mean over lineages): born-knowing P (chance 0.167) / hunch strength S")
    cps = [0, 10, 25, 50, 100, 200, 299]
    P_("| cond | " + " | ".join(f"gen {g}" for g in cps) + " |"); P_("|---" * (len(cps) + 1) + "|")
    for c in conds:
        P_(f"| {c} | " + " | ".join(f"{X['P'][c][max(0,g-4):g+5].mean():.2f} / {X['S'][c][max(0,g-4):g+5].mean():.2f}" for g in cps) + " |")
    P_("\n## Late-window summary (generations %d-%d, before first change)" % window)
    P_("| cond | born-knowing P | S | time to first product | share producing | lifetime product (biomass) | clutter mean abs H elsewhere |"); P_("|---" * 7 + "|")
    for c in conds: P_(f"| {c} | {mean_w('P', c).mean():.3f} | {mean_w('S', c).mean():.2f} | {mean_w('tfirst', c).mean():.1f} | {mean_w('frac', c).mean():.2f} | {mean_w('fit', c).mean():.2f} | {mean_w('absH_other', c).mean():.2f} |")
    res = {}
    P_("\n## A. born-knowing P, gens %d-%d" % window)
    pairs = [p for p in [("USE", "NONE"), ("USE", "PLAIN"), ("USE", "GENETIC"), ("USE", "SHUFFLED"), ("USE", "USE-NOSEL"), ("USE", "USE-NOLOOP"), ("GENETIC", "NONE"), ("GENETIC-NOLOOP", "NONE")] if p[0] in conds and p[1] in conds]
    A = holm([cmp(f"P {a} vs {b}", mean_w("P", a), mean_w("P", b)) for a, b in pairs]); show(A); res["A"] = A
    P_("\n## B. time to first product (steps; lower = faster), gens %d-%d" % window)
    B = holm([cmp(f"tfirst {a} vs {b}", mean_w("tfirst", a), mean_w("tfirst", b)) for a, b in pairs]); show(B, "{:.1f}"); res["B"] = B
    P_("\n## C. whole-run mean lifetime product (biomass)")
    C = holm([cmp(f"fitness {a} vs {b}", X["fit"][a].mean(0), X["fit"][b].mean(0)) for a, b in (("USE", "NONE"), ("USE", "SHUFFLED"), ("USE", "GENETIC"), ("USE", "PLAIN")) if a in conds and b in conds]); show(C, "{:.2f}"); res["C"] = C
    # rule changes
    def event_stats(c, k, g0, g1, pre0):
        P_pre = X["P"][c][pre0:g0].mean(0)                      # [n]
        Po = X["Pold"][c]; Pn = X["P"][c]
        fade = np.full(n, np.nan); rebuild = np.full(n, np.nan)
        for i in range(n):
            if P_pre[i] < 0.30: continue
            mid = CH + 0.5 * (P_pre[i] - CH)
            seg = Po[g0:g1, i]; h = np.where(seg <= mid)[0]; fade[i] = h[0] if len(h) else (g1 - g0)
            seg = Pn[g0:g1, i]; h = np.where(seg >= mid)[0]; rebuild[i] = h[0] if len(h) else (g1 - g0)
        return fade, rebuild, P_pre
    g1c = sched[0][0][1]; ev = {c: event_stats(c, "P", g1c, min(G, g1c + 150), g1c - 50) for c in conds}
    P_("\n## D. first rule change (gen %d): fade of the old hunch / rebuild of a new one (gens; censored at 150; lineages with pre-change P>0.30)" % g1c)
    P_("| cond | lineages defined | pre-change P | P_old at +0/+10/+50 | P(new rule) at +0/+10/+50 | median fade | median rebuild |"); P_("|---" * 7 + "|")
    for c in conds:
        fade, rb, pre = ev[c]; ok = ~np.isnan(fade)
        po = [np.nanmean(X["Pold"][c][g1c + d]) for d in (0, 10, 50)]; pn = [X["P"][c][g1c + d].mean() for d in (0, 10, 50)]
        P_(f"| {c} | {ok.sum()}/{n} | {pre.mean():.2f} | " + "/".join(f"{v:.2f}" for v in po) + " | " + "/".join(f"{v:.2f}" for v in pn) + f" | {np.nanmedian(fade) if ok.any() else float('nan'):.0f} | {np.nanmedian(rb) if ok.any() else float('nan'):.0f} |")
    D = []
    for a, b in [x for x in (("USE", "PLAIN"), ("USE", "GENETIC")) if x[1] in conds]:
        for j, nm in ((0, "fade"), (1, "rebuild")): D.append(dict(meas=nm, **cmp(f"{nm} time {a} vs {b}", ev[a][j], ev[b][j])))
    for nm in ("fade", "rebuild"):
        sub = holm([d for d in D if d["meas"] == nm]); show(sub, "{:.1f}")
    res["D"] = D
    P_("\n## F. does hunch strength keep growing? slope of S per 100 generations over gens 100-299 (one-sample Wilcoxon vs 0)")
    Fres = []
    for c in [c for c in ("USE", "PLAIN", "GENETIC") if c in conds]:
        sl = np.array([np.polyfit(np.arange(100, 300), X["S"][c][100:300, i], 1)[0] * 100 for i in range(n)])
        p = float(wilcoxon(sl).pvalue) if not np.allclose(sl, 0) else 1.0; Fres.append(dict(name=f"slope S/100gen {c}", a=float(sl.mean()), b=0.0, n=n, p=p))
    holm(Fres); show(Fres, "{:.3f}"); res["F"] = Fres
    P_("\n## Exploratory: successive rule changes (does the hunch rebuild faster later?) - median generations to rebuild (midpoint rule, defined if previous plateau P>0.30), by epoch")
    for c in [c for c in ("USE", "PLAIN", "GENETIC", "USE-NOSEL") if c in conds]:
        row = []
        for e in range(1, 6):
            vals = []
            for i in range(n):
                ts = sched[i][0]
                if e >= len(ts): continue
                g0 = ts[e]; g1 = min(G, g0 + 150); pre = X["P"][c][max(0, g0 - 50):g0, i].mean()
                if pre < 0.30: continue
                mid = CH + 0.5 * (pre - CH); seg = X["P"][c][g0:g1, i]; h = np.where(seg >= mid)[0]; vals.append(h[0] if len(h) else g1 - g0)
            row.append(f"epoch {e}: {np.median(vals):.0f} (n={len(vals)})" if vals else f"epoch {e}: n/a")
        P_(f"- {c}: " + "; ".join(row))
    P_("\n## Exploratory: plateau born-knowing P (mean of the last 50 gens of each epoch) by epoch")
    for c in conds:
        row = []
        for e in range(0, 5):
            vals = []
            for i in range(n):
                ts = sched[i][0] + [G]
                if e + 1 >= len(ts): continue
                vals.append(X["P"][c][ts[e + 1] - 50:ts[e + 1], i].mean())
            if vals: row.append(f"{np.mean(vals):.2f}")
        P_(f"- {c}: " + ", ".join(row))
    return X, conds, sched, G, res

def charts(X, conds, sched, G, tag, g1c):
    out = H / "charts"; out.mkdir(exist_ok=True)
    fig, ax = plt.subplots(2, 2, figsize=(13, 8)); gs = np.arange(G)
    for k, a, ttl in (("P", ax[0, 0], "born-knowing P (before learning); chance 0.167"), ("S", ax[0, 1], "hunch strength S on the rewarded pair"), ("tfirst", ax[1, 0], "time to cumulative product 0.5 (time units; 60 = never)"), ("fit", ax[1, 1], "mean lifetime biomass")):
        for c in conds:
            y = X[k][c].mean(1); ys = np.convolve(y, np.ones(10) / 10, mode="valid"); a.plot(gs[9:], ys, label=c, color=COL[c], lw=1.2)
        for t in {t for s in sched for t in s[0][1:]}: a.axvline(t, color="k", alpha=0.04)
        a.set_title(ttl); a.set_xlabel("generation")
    ax[0, 0].legend(fontsize=7); plt.tight_layout(); plt.savefig(out / f"18_{tag}_timeline.png", dpi=115); plt.close()
    fig, ax = plt.subplots(1, 2, figsize=(12, 4)); rel = np.arange(-30, 151)
    for c in conds:
        pn = np.array([X["P"][c][g1c + r].mean() for r in rel]); po = np.array([np.nanmean(X["Pold"][c][g1c + r]) if r >= 0 else np.nan for r in rel])
        ax[0].plot(rel, pn, color=COL[c], label=c); ax[1].plot(rel, po, color=COL[c], label=c)
    ax[0].set_title(f"born-knowing P for the NEW rule around the change (gen {g1c} = 0)"); ax[1].set_title("born-knowing P for the OLD rule after the change (fade)")
    for a in ax: a.axvline(0, color="k", alpha=0.3); a.set_xlabel("generations since rule change"); a.axhline(CH, color="gray", ls=":")
    ax[0].legend(fontsize=7); plt.tight_layout(); plt.savefig(out / f"18_{tag}_rule_change.png", dpi=115); plt.close()


def F(tag): return [H / f"raw18_{tag}_{x}.npz" for x in "abcd" if (H / f"raw18_{tag}_{x}.npz").exists()]
allres = {}
X, conds, sched, G, res = analyse(F("main"), "MAIN RUN (seed 18001; eta 0.08, delta 0.06; dt 0.25)"); charts(X, conds, sched, G, "main", sched[0][0][1]); allres["main"] = res
XR, cR, sR, GR, resR = analyse(F("rep"), "REPLICATE WORLD SET (seed 18002)"); charts(XR, cR, sR, GR, "rep", sR[0][0][1]); allres["rep"] = resR
P_("\n## Pooled main + replicate (40 lineages), gens 200-299 born-knowing P (Wilcoxon unpaired across sets is not used; pooled paired by lineage within set)")
for a, b in [("USE", "NONE"), ("USE", "GENETIC"), ("USE", "PLAIN"), ("USE", "SHUFFLED"), ("USE", "USE-NOLOOP"), ("GENETIC-NOLOOP", "NONE")]:
    fa = np.concatenate([X["P"][a][200:300].mean(0), XR["P"][a][200:300].mean(0)]); fb = np.concatenate([X["P"][b][200:300].mean(0), XR["P"][b][200:300].mean(0)])
    p, n, ma, mb = wp(fa, fb); P_(f"- P {a} vs {b}: {ma:.3f} vs {mb:.3f} (n={n}), p={p:.2g} (uncorrected)")
X2, c2, s2, G2, res2 = analyse(F("slow"), "SLOW-TRANSMISSION SET (seed 18003; eta 0.02, delta 0.015; 2000 gens)"); charts(X2, c2, s2, G2, "slow", s2[0][0][1]); allres["slow"] = res2
P_("\n## Slow set: gens 1000-1999 means")
for c in c2: P_(f"- {c}: P {X2['P'][c][1000:].mean():.2f}, S {X2['S'][c][1000:].mean():.2f}, time to product {X2['tfirst'][c][1000:].mean():.1f}, biomass {X2['fit'][c][1000:].mean():.2f}")
P_("\n## Build-up speed: first generation at which the lineage-mean P (10-gen running mean) exceeds 0.9 (median over lineages; 'never' if not by gen 299)")
for tag, XX in (("main", X), ("rep", XR), ("slow", X2)):
    for c in [c for c in ("USE", "PLAIN", "GENETIC", "USE-NOSEL", "GENETIC-NOLOOP") if c in XX["P"]]:
        fg = []
        for i in range(XX["P"][c].shape[1]):
            y = np.convolve(XX["P"][c][:300, i], np.ones(10) / 10, mode="valid"); h = np.where(y > 0.9)[0]; fg.append(h[0] + 9 if len(h) else np.inf)
        P_(f"- {tag} {c}: median {np.median(fg):.0f} gens; reached in {np.isfinite(fg).sum()}/{len(fg)} lineages")
Xf, cf, sf, Gf = load(F("fine"))
P_("\n## Time-step check: dt 0.0625 vs dt 0.25 (main seed), gens 200-299 and 300-599 means (P / time to product / biomass)")
for c in cf:
    for w0, w1 in ((200, 300), (300, 600)):
        P_(f"- {c} gens {w0}-{w1-1}: P {X['P'][c][w0:w1].mean():.3f} vs fine {Xf['P'][c][w0:w1].mean():.3f}; tfirst {X['tfirst'][c][w0:w1].mean():.1f} vs {Xf['tfirst'][c][w0:w1].mean():.1f}; biomass {X['fit'][c][w0:w1].mean():.2f} vs {Xf['fit'][c][w0:w1].mean():.2f}")
json.dump(allres, open(H / "stats18.json", "w"), indent=1)
(H / "results.md").write_text("\n".join(L))
