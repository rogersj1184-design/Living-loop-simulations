#!/usr/bin/env python3
"""Stats + charts for Test 07 (harder changing world). Reads raw_results.json (+ raw_results_twins.json)."""
import json
from pathlib import Path
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
D = json.load(open(ROOT / "raw_results.json"))
for fn in ("raw_results_twins.json", "raw_results_traits.json"):
    tw = ROOT / fn
    if tw.exists():
        T2 = json.load(open(tw))
        for k in ("records", "diversity", "parents"):
            D[k] = D[k] + T2[k]
CAP = D["config"]["EP_LEN"]; NG = D["config"]["N_GEN"]
R, F = D["records"], D["founders"]; LINS = D["config"]["lineages"]
CONDS = sorted(set(r["cond"] for r in R))
NAMES = {"A": "A Seeded", "B": "B Blank", "C": "C Clone", "D": "D Seeded open-loop", "E": "E Seeded no-map",
         "F": "F Clone open-loop", "G": "G No-map open-loop", "H": "H Blank open-loop", "I": "I Traits-only", "J": "J Traits-only open-loop"}
COL = {"A": "#1b9e77", "B": "#7570b3", "C": "#d95f02", "D": "#666666", "E": "#e6ab02", "F": "#d95f02", "G": "#e6ab02", "H": "#7570b3", "I": "#e7298a", "J": "#e7298a"}
GENS = list(range(1, NG + 1))
SHIFTS = [3, 5, 7, 9, 11]
def ttc(r): return r["ttc"] if r["ttc"] is not None else CAP
IDX = {}
for r in R: IDX.setdefault((r["cond"], r["lineage"], r["gen"]), []).append(r)

def lm(cond, gens, key):
    out = []
    for l in LINS:
        v = [(float(r["survived"]) if key == "surv" else ttc(r) if key == "ttc" else float(r["competent"])) for g in gens for r in IDX[(cond, l, g)]]
        out.append(np.mean(v))
    return np.array(out)
def mw(x, y):
    try: return float(stats.mannwhitneyu(x, y, alternative="two-sided").pvalue)
    except ValueError: return 1.0
def wil(x, y):
    d = np.asarray(x) - np.asarray(y)
    if np.all(d == 0): return 1.0
    try: return float(stats.wilcoxon(x, y, alternative="two-sided").pvalue)
    except ValueError: return 1.0
def counts(c, gens):
    v = [r["survived"] for g in gens for l in LINS for r in IDX[(c, l, g)]]
    return [int(sum(v)), len(v)]

def make(fam, label, x, y, kind):
    t = dict(family=fam, label=label, mean_1=float(np.mean(x)), mean_2=float(np.mean(y)), diff=float(np.mean(x) - np.mean(y)),
             p_raw=mw(x, y) if kind == "mw" else wil(x, y), kind=kind)
    if kind == "mw": t["p_sens_paired"] = wil(x, y)
    return t
def holm(ts):
    o = np.argsort([t["p_raw"] for t in ts]); m = len(ts); run = 0.0
    for k, i in enumerate(o):
        run = max(run, min(1.0, (m - k) * ts[i]["p_raw"])); ts[i]["p_holm"] = run

G12, G3_12, FIRST3, LAST3 = [1, 2], list(range(3, NG + 1)), [1, 2, 3], [NG - 2, NG - 1, NG]
ALL = GENS
M = {"surv": "survival", "ttc": "time-to-competence"}
# Family 1: the 12 James pre-specified
fam1 = []
for k in M:
    fam1.append(make("TRANSFER", f"A vs B, gens 1-2: {M[k]}", lm("A", G12, k), lm("B", G12, k), "mw"))
for k in M:
    fam1.append(make("TRANSFER", f"E vs B (brain, no map), gens 1-2: {M[k]}", lm("E", G12, k), lm("B", G12, k), "mw"))
for k in M:
    fam1.append(make("IMPROVEMENT", f"A last 3 (gens {LAST3[0]}-{LAST3[-1]}) vs first 3 (gens 1-3): {M[k]}", lm("A", LAST3, k), lm("A", FIRST3, k), "wil"))
for k in M:
    fam1.append(make("IMPROVEMENT", f"A vs C, post-shift gens 3-{NG}: {M[k]}", lm("A", G3_12, k), lm("C", G3_12, k), "mw"))
for gens, gl in ((G12, "gens 1-2 (no change yet)"), (G3_12, f"gens 3-{NG} (changing world)")):
    for k in M:
        fam1.append(make("A_vs_D", f"A vs D, {gl}: {M[k]}", lm("A", gens, k), lm("D", gens, k), "mw"))
holm(fam1)
# Family 2: loop vs no-loop, 4 pairs x 4 measures
SHOCK, RECOV = SHIFTS, [g + 1 for g in SHIFTS]
fam2 = []
PAIRS = [("A", "D"), ("C", "F"), ("E", "G"), ("B", "H")]
PAIRS = [p for p in PAIRS if p[1] in CONDS]
for a, b in PAIRS:
    fam2.append(make("LOOP", f"{a} vs {b}, all gens: survival", lm(a, ALL, "surv"), lm(b, ALL, "surv"), "mw"))
    fam2.append(make("LOOP", f"{a} vs {b}, all gens: time-to-competence", lm(a, ALL, "ttc"), lm(b, ALL, "ttc"), "mw"))
    fam2.append(make("LOOP", f"{a} vs {b}, shock (1st gen after each change: gens 3,5,7,9,11): survival", lm(a, SHOCK, "surv"), lm(b, SHOCK, "surv"), "mw"))
    fam2.append(make("LOOP", f"{a} vs {b}, recovery (2nd gen after each change: gens 4,6,8,10,12): survival", lm(a, RECOV, "surv"), lm(b, RECOV, "surv"), "mw"))
holm(fam2)
for t in fam1 + fam2: pass
# creature-level counts (descriptive)
cnt = {}
for a, b in [("A", "B"), ("E", "B"), ("A", "C"), ("A", "D")] + PAIRS:
    for nm, g in (("g1-2", G12), (f"g3-{NG}", G3_12), ("all", ALL)):
        cnt[f"{a}|{b}|{nm}"] = dict(a=counts(a, g), b=counts(b, g), fisher_p=float(stats.fisher_exact([[counts(a, g)[0], counts(a, g)[1] - counts(a, g)[0]], [counts(b, g)[0], counts(b, g)[1] - counts(b, g)[0]]])[1]))
# Exploratory
ex = []
HAVE_I = "I" in CONDS
def e(label, x, y, kind="mw"): ex.append(dict(label=label, mean_1=float(np.mean(x)), mean_2=float(np.mean(y)), p_raw=mw(x, y) if kind == "mw" else wil(x, y)))
ODD = [g for g in GENS if g in SHIFTS]; EVEN = [g for g in GENS if g >= 4 and g % 2 == 0]
for k in M:
    for c in "ABCE":
        e(f"{c}: stale-map gens (3,5,7,9,11) vs current-map gens (4,...,12), {M[k]} (paired)", lm(c, ODD, k), lm(c, EVEN, k), "wil")
    e(f"E last 3 vs first 3, {M[k]} (paired)", lm("E", LAST3, k), lm("E", FIRST3, k), "wil")
    e(f"B last 3 vs first 3 (same layouts; drift/difficulty control), {M[k]} (paired)", lm("B", LAST3, k), lm("B", FIRST3, k), "wil")
    e(f"C last 3 vs first 3, {M[k]} (paired)", lm("C", LAST3, k), lm("C", FIRST3, k), "wil")
    e(f"(A-B) last 3 vs (A-B) first 3, {M[k]} (paired difference-in-differences)", lm("A", LAST3, k) - lm("B", LAST3, k), lm("A", FIRST3, k) - lm("B", FIRST3, k), "wil")
    e(f"(E-B) last 3 vs (E-B) first 3, {M[k]} (paired difference-in-differences)", lm("E", LAST3, k) - lm("B", LAST3, k), lm("E", FIRST3, k) - lm("B", FIRST3, k), "wil")
    e(f"A vs E, stale-map gens (3,5,...,11), {M[k]}", lm("A", ODD, k), lm("E", ODD, k))
    e(f"A vs E, current-map gens (4,...,12), {M[k]}", lm("A", EVEN, k), lm("E", EVEN, k))
    e(f"E vs B, post-shift gens 3-{NG}, {M[k]}", lm("E", G3_12, k), lm("B", G3_12, k))
    e(f"A vs B, post-shift gens 3-{NG}, {M[k]}", lm("A", G3_12, k), lm("B", G3_12, k))
    e(f"A vs C, gens 1-2, {M[k]}", lm("A", G12, k), lm("C", G12, k))
if HAVE_I:
    for k in M:
        e(f"INHERITANCE LEVEL I (traits only) vs B (none), gens 1-2, {M[k]}", lm("I", G12, k), lm("B", G12, k))
        e(f"INHERITANCE LEVEL I (traits only) vs B (none), all gens, {M[k]}", lm("I", ALL, k), lm("B", ALL, k))
        e(f"INHERITANCE LEVEL E (weights+drives, no map) vs I (traits only), all gens, {M[k]}", lm("E", ALL, k), lm("I", ALL, k))
        e(f"INHERITANCE LEVEL A (full snapshot) vs E (no map), gens 1-2, {M[k]}", lm("A", G12, k), lm("E", G12, k))
        e(f"INHERITANCE LEVEL A (full) vs I (traits only), gens 1-2, {M[k]}", lm("A", G12, k), lm("I", G12, k))
        e(f"INHERITANCE LEVEL A (full) vs B (none), stale-map gens (3,5,...,11), {M[k]}", lm("A", ODD, k), lm("B", ODD, k))
        e(f"INHERITANCE LEVEL I vs J (traits-only loop vs no-loop), all gens, {M[k]}", lm("I", ALL, k), lm("J", ALL, k))
fo_l = lambda k: np.array([np.mean([(float(r["survived"]) if k == "surv" else ttc(r)) for r in F if r["lineage"] == l]) for l in LINS])
for k in M:
    e(f"A gens 1-2 vs founders (gen 0), {M[k]} (paired)", lm("A", G12, k), fo_l(k), "wil")
    e(f"B gens 1-2 vs founders (gen 0), {M[k]} (paired)", lm("B", G12, k), fo_l(k), "wil")

table = {c: {g: dict(surv=float(np.mean([r["survived"] for l in LINS for r in IDX[(c, l, g)]])),
                      ttc=float(np.mean([ttc(r) for l in LINS for r in IDX[(c, l, g)]])),
                      competent=float(np.mean([r["competent"] for l in LINS for r in IDX[(c, l, g)]]))) for g in GENS} for c in CONDS}
fo = dict(surv=float(np.mean([r["survived"] for r in F])), ttc=float(np.mean([ttc(r) for r in F])), n=len(F))
divt = {c: {g: {k: float(np.mean([d[k] for d in D["diversity"] if d["cond"] == c and d["gen"] == g])) for k in ("dial_sd", "weight_dist", "mean_curiosity", "mean_caution", "mean_sociability")} for g in GENS} for c in CONDS}
json.dump(dict(family1=fam1, family2_loop=fam2, exploratory=ex, per_gen=table, founders=fo, counts=cnt, diversity=divt, config=D["config"]), open(ROOT / "stats.json", "w"), indent=1)

def series(c, key):
    Mx = np.array([[np.mean([(float(r["survived"]) if key == "surv" else ttc(r)) for r in IDX[(c, l, g)]]) for g in GENS] for l in LINS])
    return Mx.mean(0), Mx.std(0, ddof=1) / np.sqrt(len(LINS))
def shade(a):
    for s in SHIFTS: a.axvline(s - .5, color="red", ls=":", lw=1.3)
fig, ax = plt.subplots(1, 2, figsize=(14, 5))
for a, key, yl in ((ax[0], "surv", "Survival (alive at end of 500-step episode)"), (ax[1], "ttc", f"Time-to-competence (steps to 3rd food; cap {CAP})")):
    for c in "ABCDEI":
        if c not in CONDS: continue
        mu, se = series(c, key)
        a.plot(GENS, mu, marker="o" if c != "E" else "s", color=COL[c], label=NAMES[c], lw=2.4 if c in "AB" else 1.5, ms=4, ls="--" if c == "D" else "-")
        a.fill_between(GENS, mu - se, mu + se, color=COL[c], alpha=.10)
    shade(a); a.set_xlabel("Generation (red dotted = new random layout)"); a.set_ylabel(yl); a.set_xticks(GENS); a.grid(alpha=.25)
ax[0].set_ylim(0, 1.05); ax[0].legend(fontsize=8, loc="lower left")
fig.suptitle(f"Test 07 - Harder changing world ({len(LINS)} lineages; 8 creatures/gen; bands ±1 SE over lineages)", fontweight="bold")
fig.tight_layout(); fig.savefig(ROOT / "chart_main.png", dpi=140); plt.close(fig)
if PAIRS:
    fig, ax = plt.subplots(1, len(PAIRS), figsize=(4.2 * len(PAIRS), 4.4), sharey=True)
    for a, (p, q) in zip(np.atleast_1d(ax), PAIRS):
        for c, ls in ((p, "-"), (q, "--")):
            mu, se = series(c, "surv"); a.plot(GENS, mu, ls, marker="o", ms=3, color=COL[c], label=NAMES[c]); a.fill_between(GENS, mu - se, mu + se, color=COL[c], alpha=.12)
        shade(a); a.set_title(f"{NAMES[p]} (solid) vs open-loop twin (dashed)", fontsize=9); a.set_xlabel("Generation"); a.set_xticks(GENS); a.grid(alpha=.25); a.legend(fontsize=7, loc="lower left")
    np.atleast_1d(ax)[0].set_ylabel("Survival"); np.atleast_1d(ax)[0].set_ylim(0, 1.05)
    fig.suptitle("Test 07 - Loop vs no-loop twins (survival by generation)", fontweight="bold"); fig.tight_layout(); fig.savefig(ROOT / "chart_loop_vs_noloop.png", dpi=140); plt.close(fig)
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
for c in "ABCDE":
    ax[0].plot(GENS, [divt[c][g]["weight_dist"] for g in GENS], "-o", color=COL[c], label=NAMES[c], ms=3)
    ax[1].plot(GENS, [divt[c][g]["dial_sd"] for g in GENS], "-o", color=COL[c], ms=3)
ax[0].set_title("Predictor-weight diversity (newborns)"); ax[1].set_title("Drive-dial diversity (SD)")
for k, col in (("mean_curiosity", "#1b9e77"), ("mean_caution", "#d95f02"), ("mean_sociability", "#7570b3")):
    ax[2].plot(GENS, [divt["A"][g][k] for g in GENS], "-o", label=k[5:], color=col)
ax[2].set_title("Condition A: mean drive dials"); ax[2].legend(fontsize=8); ax[0].legend(fontsize=7)
for a in ax: shade(a); a.set_xlabel("Generation"); a.set_xticks(GENS); a.grid(alpha=.25)
fig.tight_layout(); fig.savefig(ROOT / "chart_lineage.png", dpi=140); plt.close(fig)

print("founders", fo)
for c in CONDS: print(c, " ".join(f"{table[c][g]['surv']:.2f}/{table[c][g]['ttc']:.0f}" for g in GENS))
for t in fam1: print(f"F1 {t['label'][:75]:75s} {t['mean_1']:.3f} {t['mean_2']:.3f} p={t['p_raw']:.3g} holm={t['p_holm']:.3g}")
for t in fam2: print(f"F2 {t['label'][:90]:90s} {t['mean_1']:.3f} {t['mean_2']:.3f} p={t['p_raw']:.3g} holm={t['p_holm']:.3g}")
for t in ex: print(f"EX {t['label'][:95]:95s} {t['mean_1']:.3f} {t['mean_2']:.3f} p={t['p_raw']:.3g}")
