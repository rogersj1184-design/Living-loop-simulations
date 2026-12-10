import json
S = json.load(open("stats.json")); T = S["tests"]; cap = S["cap"]
def f(p): return f"{p:.2g}" if p >= 1e-3 else f"{p:.1e}"
L = []
L.append("""# Test 06 — Results: offspring and seed code

All numbers below were produced by `code/offspring.py` + `analysis.py` (15 lineages × 5 conditions × 8 generations × 8 creatures = 4,800 offspring; 120 founders). Nothing is hand-entered except the prose. Protocol: README.md.

## Verdict
- **TRANSFER: YES — but almost all of it is the handed-down place map, not the brain.** Seeded (A) offspring beat Blank (B) in generations 1–2 on survival (0.979 vs 0.787; Holm p = 5.3e-4) and on time-to-competence (44.7 vs 92.0 steps; Holm p = 2.4e-3). A seed *without* the map (exploratory condition E) was not distinguishable from Blank (survival 0.829 vs 0.787, p = 0.28; TTC 81.4 vs 92.0, p = 0.30, uncorrected).
- **IMPROVEMENT: NO across generations (limited by a ceiling); partly vs. founders.** In A, generation 4 vs 1: survival 0.992 vs 0.975 (Holm p = 0.79), TTC 40.9 vs 44.6 steps (Holm p = 1.0) — no significant gain. After the world shift, A vs Clone (C) at generations 5–6: survival 0.929 vs 0.912 (Holm p = 1), TTC 55.1 vs 60.7 (Holm p = 1) — no advantage for merge+mutation+critical period over a plain copy. Offspring were actually *worse* than the selected parents (see below). The only "improvement" signal is exploratory: A generation 4 beat the founder generation (survival 0.992 vs 0.883, p = 0.027; TTC 40.9 vs 68.7, p = 0.041, uncorrected) — i.e. the one-time jump from founders to inheritors, which is the transfer effect again.
""")
L.append("## Pre-specified tests (Holm across all 12)\n")
L.append("Unit = lineage (n = 15). 'MW' = Mann–Whitney on per-lineage means; 'W' = paired Wilcoxon signed-rank. Means are means of per-lineage means; TTC capped at %d.\n" % cap)
L.append("| Family | Test | Stat | Mean 1 | Mean 2 | raw p | **Holm p** |\n|---|---|---|---|---|---|---|")
for t in T:
    stat = "MW" if t["test"].startswith("Mann") else "W"
    L.append(f"| {t['family']} | {t['label']} | {stat} | {t['mean_1']:.3f} | {t['mean_2']:.3f} | {f(t['p_raw'])} | **{f(t['p_holm'])}** |")
L.append("\nCreature-level survival counts (descriptive; Fisher p treats creatures as independent, which they are not, so it is over-confident):\n")
for t in T:
    if "creature_counts_1" in t:
        a, b = t["creature_counts_1"], t["creature_counts_2"]
        L.append(f"- {t['label']}: {t['name_1']} {a[0]}/{a[0]+a[1]} alive vs {t['name_2']} {b[0]}/{b[0]+b[1]} (Fisher p = {f(t['fisher_creature_level_p'])})")
L.append("\nPaired-Wilcoxon sensitivity for the between-condition tests (same founders and world in each lineage): " +
         "; ".join(f"{t['label']} p = {f(t['p_paired_sensitivity'])}" for t in T if 'p_paired_sensitivity' in t) + ".\n")
L.append("## Mean by generation (survival fraction / mean TTC; TTC capped at %d)\n" % cap)
fo = S["founders"]
L.append(f"Founders (gen 0, with womb, no inheritance): survival {fo['surv']:.3f}, TTC {fo['ttc']:.1f}, competent {fo['competent']:.3f} (n={fo['n']}).\n")
L.append("| Cond | " + " | ".join(f"g{g}" for g in range(1, 9)) + " |\n|---|" + "---|" * 8)
nm = {"A": "A Seeded", "B": "B Blank", "C": "C Clone", "D": "D Seeded-open-loop", "E": "E no-map (exploratory)"}
for c in "ABCDE":
    L.append(f"| {nm[c]} | " + " | ".join(f"{S['per_gen'][c][str(g)]['surv']:.2f} / {S['per_gen'][c][str(g)]['ttc']:.0f}" for g in range(1, 9)) + " |")
L.append("\nWorld shift (food + hazards relocate) happens at the start of generation 5.\n")
L.append("Parents of each A generation (the top-2 selected from the previous generation): " + ", ".join(f"g{g}: surv {v['surv']:.2f}, TTC {v['ttc']:.0f}" for g, v in S["parents_A"].items()) + ".\n")
L.append("## A vs D (seeded learner vs seeded, no learning after birth)\n")
L.append("""- **Before the shift (gens 1–4)** a frozen seed works almost as well as a learning seed: survival 0.944 vs 0.985 (raw p = 0.012, Holm p = 0.082 — not significant after correction), TTC 45.2 vs 43.1 (Holm p = 1). So the *inherited* knowledge alone carries most of the functionality in an unchanged world — that is the cleanest evidence the seed itself transfers function.
- **After the shift (gens 5–6)** the frozen seed collapses: survival 0.167 vs 0.929 (Holm p = 8.0e-5), TTC 160.7 vs 55.1 (Holm p = 9.6e-4). The inherited map is now wrong and D cannot update it, and (since D's own offspring inherit D's frozen map) it never recovers through gen 8 (survival 0.14–0.23). Inheritance gives a head start; continued learning is what handles change. This is consistent with the thesis that the loop (learning after birth) matters.
""")
L.append("## Exploratory (uncorrected; do not over-read)\n\n| Comparison | Mean 1 | Mean 2 | p |\n|---|---|---|---|")
for t in S["exploratory"]:
    L.append(f"| {t['label']} | {t['mean_1']:.3f} | {t['mean_2']:.3f} | {f(t['p_raw'])} |")
L.append("""
## Honest caveats and nulls
1. **Most of the transfer is the map.** Seed-without-map (E) ≈ Blank. So what transferred is "where the food/hazards are in this layout", i.e. place memory. The predictor weights + drives alone showed no detectable benefit in this setup (E vs B n.s., with 15 lineages — a small benefit cannot be ruled out). The test did not check whether the weights help in a *new* layout, because each lineage lives in one layout (needed for a handed-down map to mean anything). Generalised skill transfer to unseen worlds is untested.
2. **No gains over generations in A — ceiling effect.** A is at ~0.97–0.99 survival from generation 1 on, so there was little room to improve (survival gen 4 vs 1: Holm p = 0.79; TTC: Holm p = 1). A one-generation inheritance already saturates the task. A harder task would be needed to see accumulation.
3. **Offspring vs parents goes the wrong way, partly by construction.** Parents are the top 2 of 8 by score (nearly always 100% survivors with fast TTC), so offspring (gens 1–4) trail them: survival 0.985 vs 1.000 (Holm p = 0.12, n.s.), TTC 43.1 vs 37.4 (Holm p = 0.027). This is largely selection/regression-to-the-mean (and mutation noise + a re-opened high learning rate), not evidence of degradation. It does show offspring did not exceed their selected parents.
4. **Clone ≥ Seeded.** C (exact copy, no mutation, no critical-period boost) was equal or slightly better than A: pre-shift survival 1.000 vs 0.985 (uncorrected p = 0.008), TTC 39.2 vs 43.1 (p = 0.25); after the shift, no difference. So in this world, merging two parents + 7% mutation + high-rate critical period buys nothing over copying the best parent; the extra variation is, if anything, a small cost. (Exploratory comparison; not in the pre-specified Holm family.)
5. **The shift hurts everyone for one generation, then it is gone.** A generation 5 survival 0.867 (vs 0.992 in gen 4; uncorrected paired p = 0.033), then 0.992 in generation 6 — because gen-5 parents who lived in the shifted world pass on the new map. Condition D never recovers.
6. **Trait diversity.** Weight diversity among A newborns is tiny (RMS pairwise distance 0.011, essentially just the mutation noise) vs 0.354 for Blank random inits, and 0.000 for clones. Dial diversity in A: SD ≈ 0.06 per dial each generation. Mean dials in A drifted from curiosity 0.892 → 0.772 and caution 0.206 → 0.241 over 8 generations (sociability 0.257 → 0.201) — a drift toward less curious, slightly more cautious foragers, i.e. selection on drives is visible, but it was not tested against drift with a control, so treat it as descriptive. See `chart_lineage.png`.
7. **Design changes from test 05 (see README):** 300-step episodes (not 800), no in-life relocation/degradation, 2 food tiles (set from a pilot on disjoint seeds), self-model off, foods never deplete. Founders (gen 0) are shared across conditions within a lineage and also serve as the first parents. Results are for this simulator and these settings only.
8. Lineage = unit of analysis (n = 15); with 15 lineages only large effects are detectable after Holm.

## Files
`raw_results.json` · `stats.json` · `chart_main.png` · `chart_lineage.png` · `analysis.py` · `make_results.py` · `code/`
""")
open("RESULTS.md", "w").write("\n".join(L))
