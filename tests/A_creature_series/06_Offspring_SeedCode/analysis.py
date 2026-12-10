#!/usr/bin/env python3
"""Stats + charts for Test 06. Reads raw_results.json, writes stats.json, RESULTS tables, PNGs."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
D = json.load(open(ROOT / "raw_results.json"))
CAP = D["config"]["EP_LEN"]
R, F = D["records"], D["founders"]
LINS = D["config"]["lineages"]
NAMES = {"A": "A Seeded", "B": "B Blank", "C": "C Clone", "D": "D Seeded-open-loop", "E": "E Seeded, no map (expl.)"}
COL = {"A": "#1b9e77", "B": "#7570b3", "C": "#d95f02", "D": "#666666", "E": "#e6ab02"}

def ttc(r): return r["ttc"] if r["ttc"] is not None else CAP

def lin_mean(cond, gens, key):
    out = []
    for l in LINS:
        v = [(float(r["survived"]) if key == "surv" else ttc(r) if key == "ttc" else float(r["eats"]) if key == "eats" else float(r["competent"]))
             for r in R if r["cond"] == cond and r["lineage"] == l and r["gen"] in gens]
        out.append(np.mean(v))
    return np.array(out)

def parent_vals(cond, gens, key):
    P = [p for p in D["parents"] if p["cond"] == cond and p["gen"] in gens]
    out = []
    for l in LINS:
        ps = [p for p in P if p["lineage"] == l]
        if key == "surv": out.append(np.mean([p["parent_survived"] for p in ps]))
        else: out.append(np.mean([np.mean([CAP if t is None else t for t in p["parent_ttc"]]) for p in ps]))
    return np.array(out)

def mw(x, y):
    try: return float(stats.mannwhitneyu(x, y, alternative="two-sided").pvalue)
    except ValueError: return 1.0

def wil(x, y):
    d = np.asarray(x) - np.asarray(y)
    if np.all(d == 0): return 1.0
    try: return float(stats.wilcoxon(x, y, alternative="two-sided").pvalue)
    except ValueError: return 1.0

def fisher_surv(c1, c2, gens):
    a = [r["survived"] for r in R if r["cond"] == c1 and r["gen"] in gens]
    b = [r["survived"] for r in R if r["cond"] == c2 and r["gen"] in gens]
    t = [[sum(a), len(a) - sum(a)], [sum(b), len(b) - sum(b)]]
    return t, float(stats.fisher_exact(t)[1])

tests = []
def add(family, label, x, y, kind, xl, yl, metric, extra=None):
    p = mw(x, y) if kind == "mw" else wil(x, y)
    t = dict(family=family, label=label, metric=metric, test="Mann-Whitney (lineage means)" if kind == "mw" else "Wilcoxon signed-rank (paired lineages)",
             mean_1=float(np.mean(x)), mean_2=float(np.mean(y)), median_1=float(np.median(x)), median_2=float(np.median(y)),
             diff=float(np.mean(x) - np.mean(y)), p_raw=p, n=len(x), name_1=xl, name_2=yl)
    if kind == "mw": t["p_paired_sensitivity"] = wil(x, y)
    if extra: t.update(extra)
    tests.append(t)

G12, G14, G56, G1, G4 = [1, 2], [1, 2, 3, 4], [5, 6], [1], [4]
for key, nm in (("surv", "survival"), ("ttc", "time-to-competence")):
    ex = {}
    if key == "surv":
        tb, pf = fisher_surv("A", "B", G12); ex = dict(creature_counts_1=tb[0], creature_counts_2=tb[1], fisher_creature_level_p=pf)
    add("TRANSFER", f"A vs B, gens 1-2: {nm}", lin_mean("A", G12, key), lin_mean("B", G12, key), "mw", "A", "B", nm, ex)
for key, nm in (("surv", "survival"), ("ttc", "time-to-competence")):
    add("IMPROVEMENT", f"A gen 4 vs gen 1: {nm}", lin_mean("A", G4, key), lin_mean("A", G1, key), "wil", "A gen4", "A gen1", nm)
for key, nm in (("surv", "survival"), ("ttc", "time-to-competence")):
    add("IMPROVEMENT", f"A offspring (gens 1-4) vs their parents: {nm}", lin_mean("A", G14, key), parent_vals("A", G14, key), "wil", "A offspring", "A parents", nm)
for key, nm in (("surv", "survival"), ("ttc", "time-to-competence")):
    ex = {}
    if key == "surv":
        tb, pf = fisher_surv("A", "C", G56); ex = dict(creature_counts_1=tb[0], creature_counts_2=tb[1], fisher_creature_level_p=pf)
    add("IMPROVEMENT", f"A vs C, gens 5-6 (after shift): {nm}", lin_mean("A", G56, key), lin_mean("C", G56, key), "mw", "A", "C", nm, ex)
for gens, gl in ((G14, "gens 1-4 (before shift)"), (G56, "gens 5-6 (after shift)")):
    for key, nm in (("surv", "survival"), ("ttc", "time-to-competence")):
        ex = {}
        if key == "surv":
            tb, pf = fisher_surv("A", "D", gens); ex = dict(creature_counts_1=tb[0], creature_counts_2=tb[1], fisher_creature_level_p=pf)
        add("A_vs_D", f"A vs D, {gl}: {nm}", lin_mean("A", gens, key), lin_mean("D", gens, key), "mw", "A", "D", nm, ex)

# Holm over the 12
order = np.argsort([t["p_raw"] for t in tests]); m = len(tests); run = 0.0
for rank, i in enumerate(order):
    run = max(run, min(1.0, (m - rank) * tests[i]["p_raw"])); tests[i]["p_holm"] = run

# exploratory extras (uncorrected)
expl = []
def ex_add(label, x, y, kind="mw"):
    expl.append(dict(label=label, mean_1=float(np.mean(x)), mean_2=float(np.mean(y)), p_raw=mw(x, y) if kind == "mw" else wil(x, y), test=kind))
for key, nm in (("surv", "survival"), ("ttc", "TTC")):
    ex_add(f"E vs B gens 1-2 {nm}", lin_mean("E", G12, key), lin_mean("B", G12, key))
    ex_add(f"A vs E gens 1-2 {nm}", lin_mean("A", G12, key), lin_mean("E", G12, key))
    ex_add(f"A vs E gens 5-6 {nm}", lin_mean("A", G56, key), lin_mean("E", G56, key))
    ex_add(f"A vs B gens 5-6 {nm}", lin_mean("A", G56, key), lin_mean("B", G56, key))
    ex_add(f"A vs B gens 1-4 {nm}", lin_mean("A", G14, key), lin_mean("B", G14, key))
    ex_add(f"C vs B gens 1-2 {nm}", lin_mean("C", G12, key), lin_mean("B", G12, key))
    ex_add(f"A vs C gens 1-4 {nm}", lin_mean("A", G14, key), lin_mean("C", G14, key))
    ex_add(f"A vs C gens 7-8 {nm}", lin_mean("A", [7, 8], key), lin_mean("C", [7, 8], key))
    ex_add(f"A gen 8 vs gen 4 {nm} (paired)", lin_mean("A", [8], key), lin_mean("A", [4], key), "wil")
    ex_add(f"A gen 5 vs gen 4 {nm} (shift drop, paired)", lin_mean("A", [5], key), lin_mean("A", [4], key), "wil")
    ex_add(f"B gen 4 vs gen 1 {nm} (paired)", lin_mean("B", [4], key), lin_mean("B", [1], key), "wil")

# founders (gen 0) per lineage, exploratory
def fo_lin(key):
    return np.array([np.mean([(float(r["survived"]) if key == "surv" else ttc(r)) for r in F if r["lineage"] == l]) for l in LINS])
for key, nm in (("surv", "survival"), ("ttc", "TTC")):
    ex_add(f"A gen 1 vs founders (gen 0) {nm} (paired)", lin_mean("A", [1], key), fo_lin(key), "wil")
    ex_add(f"B gen 1 vs founders (gen 0) {nm} (paired)", lin_mean("B", [1], key), fo_lin(key), "wil")
    ex_add(f"A gen 4 vs founders (gen 0) {nm} (paired)", lin_mean("A", [4], key), fo_lin(key), "wil")
    ex_add(f"A gen 6 vs gen 4 {nm} (recovery after shift, paired)", lin_mean("A", [6], key), lin_mean("A", [4], key), "wil")

# per-gen table
table = {}
for c in "ABCDE":
    table[c] = {}
    for g in range(1, 9):
        rs = [r for r in R if r["cond"] == c and r["gen"] == g]
        table[c][g] = dict(surv=float(np.mean([r["survived"] for r in rs])), eats=float(np.mean([r["eats"] for r in rs])),
                           ttc=float(np.mean([ttc(r) for r in rs])), competent=float(np.mean([r["competent"] for r in rs])),
                           surv_n=int(sum(r["survived"] for r in rs)), n=len(rs))
fo = dict(surv=float(np.mean([r["survived"] for r in F])), ttc=float(np.mean([ttc(r) for r in F])),
          eats=float(np.mean([r["eats"] for r in F])), competent=float(np.mean([r["competent"] for r in F])), n=len(F))
par_tab = {}
for g in range(1, 9):
    P = [p for p in D["parents"] if p["cond"] == "A" and p["gen"] == g]
    par_tab[g] = dict(surv=float(np.mean([p["parent_survived"] for p in P])),
                      ttc=float(np.mean([np.mean([CAP if t is None else t for t in p["parent_ttc"]]) for p in P])))
divt = {}
for c in "ABCDE":
    divt[c] = {}
    for g in range(1, 9):
        ds = [d for d in D["diversity"] if d["cond"] == c and d["gen"] == g]
        divt[c][g] = {k: float(np.mean([d[k] for d in ds])) for k in ("dial_sd", "weight_dist", "mean_curiosity", "mean_caution", "mean_sociability")}
json.dump(dict(tests=tests, exploratory=expl, per_gen=table, founders=fo, parents_A=par_tab, diversity=divt, cap=CAP,
               config=D["config"]), open(ROOT / "stats.json", "w"), indent=1)

# ---- main chart ----
def series(c, key):
    M = np.array([[ (np.mean([ (float(r["survived"]) if key == "surv" else ttc(r)) for r in R if r["cond"] == c and r["lineage"] == l and r["gen"] == g])) for g in range(1, 9)] for l in LINS])
    return M.mean(0), M.std(0, ddof=1) / np.sqrt(len(LINS))
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
gens = np.arange(1, 9)
for a, key, yl in ((ax[0], "surv", "Survival (fraction alive at end of episode)"), (ax[1], "ttc", f"Time-to-competence (steps to 3rd food; cap {CAP})")):
    for c in "ABCDE":
        mu, se = series(c, key)
        a.plot(gens, mu, "-o" if c != "E" else "--s", color=COL[c], label=NAMES[c], lw=2.2 if c in "AB" else 1.4, ms=4, alpha=1 if c != "E" else .7)
        a.fill_between(gens, mu - se, mu + se, color=COL[c], alpha=.12)
    a.axvline(4.5, color="red", ls=":", lw=2); a.text(4.55, a.get_ylim()[1], " world shift\n (food + hazards move)", color="red", va="top", fontsize=9)
    a.set_xlabel("Generation (offspring)"); a.set_ylabel(yl); a.set_xticks(gens); a.grid(alpha=.25)
ax[0].set_ylim(0, 1.05); ax[0].legend(fontsize=8, loc="lower left")
fig.suptitle(f"Test 06 - Offspring and seed code ({len(LINS)} lineages per condition, 8 creatures/generation; bands = ±1 SE over lineages)", fontsize=12, fontweight="bold")
fig.tight_layout(); fig.savefig(ROOT / "chart_main.png", dpi=140); plt.close(fig)

# ---- lineage chart ----
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
for c in "ABCDE":
    ax[0].plot(gens, [divt[c][g]["weight_dist"] for g in gens], "-o", color=COL[c], label=NAMES[c], ms=3)
    ax[1].plot(gens, [divt[c][g]["dial_sd"] for g in gens], "-o", color=COL[c], ms=3)
ax[0].set_title("Predictor-weight diversity\n(mean pairwise RMS distance, newborns)"); ax[1].set_title("Drive-dial diversity\n(SD of curiosity/caution/sociability)")
ax[2].plot(gens, [divt["A"][g]["mean_curiosity"] for g in gens], "-o", label="curiosity", color="#1b9e77")
ax[2].plot(gens, [divt["A"][g]["mean_caution"] for g in gens], "-o", label="caution", color="#d95f02")
ax[2].plot(gens, [divt["A"][g]["mean_sociability"] for g in gens], "-o", label="sociability", color="#7570b3")
ax[2].set_title("Condition A: mean drive dials by generation\n(Scout start: 0.90 / 0.20 / 0.25)"); ax[2].legend(fontsize=8)
for a in ax:
    a.axvline(4.5, color="red", ls=":"); a.set_xlabel("Generation"); a.set_xticks(gens); a.grid(alpha=.25)
ax[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(ROOT / "chart_lineage.png", dpi=140); plt.close(fig)

# ---- print tables ----
print(f"founders: {fo}")
for c in "ABCDE":
    print(c, " ".join(f"g{g}:{table[c][g]['surv']:.2f}/{table[c][g]['ttc']:.0f}" for g in range(1, 9)))
for c in "ABCDE":
    print("DIV", c, " ".join(f"g{g}:w{divt[c][g]['weight_dist']:.3f}/d{divt[c][g]['dial_sd']:.3f}" for g in range(1,9)))
print("A dials", {g: (round(divt['A'][g]['mean_curiosity'],3), round(divt['A'][g]['mean_caution'],3), round(divt['A'][g]['mean_sociability'],3)) for g in range(1,9)})
print("parents A:", {g: (round(v['surv'], 2), round(v['ttc'])) for g, v in par_tab.items()})
for t in tests:
    print(f"{t['family']:12s} {t['label']:58s} {t['mean_1']:.3f} vs {t['mean_2']:.3f}  p={t['p_raw']:.4g}  holm={t['p_holm']:.4g}  paired_sens={t.get('p_paired_sensitivity', float('nan')):.4g}")
for t in expl:
    print("EXPL", f"{t['label']:50s} {t['mean_1']:.3f} vs {t['mean_2']:.3f} p={t['p_raw']:.4g}")
