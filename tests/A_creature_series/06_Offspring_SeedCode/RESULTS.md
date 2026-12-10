# Test 06 — Results: offspring and seed code

All numbers below were produced by `code/offspring.py` + `analysis.py` (15 lineages × 5 conditions × 8 generations × 8 creatures = 4,800 offspring; 120 founders). Nothing is hand-entered except the prose. Protocol: README.md.

## Verdict
- **TRANSFER: YES — but almost all of it is the handed-down place map, not the brain.** Seeded (A) offspring beat Blank (B) in generations 1–2 on survival (0.979 vs 0.787; Holm p = 5.3e-4) and on time-to-competence (44.7 vs 92.0 steps; Holm p = 2.4e-3). A seed *without* the map (exploratory condition E) was not distinguishable from Blank (survival 0.829 vs 0.787, p = 0.28; TTC 81.4 vs 92.0, p = 0.30, uncorrected).
- **IMPROVEMENT: NO across generations (limited by a ceiling); partly vs. founders.** In A, generation 4 vs 1: survival 0.992 vs 0.975 (Holm p = 0.79), TTC 40.9 vs 44.6 steps (Holm p = 1.0) — no significant gain. After the world shift, A vs Clone (C) at generations 5–6: survival 0.929 vs 0.912 (Holm p = 1), TTC 55.1 vs 60.7 (Holm p = 1) — no advantage for merge+mutation+critical period over a plain copy. Offspring were actually *worse* than the selected parents (see below). The only "improvement" signal is exploratory: A generation 4 beat the founder generation (survival 0.992 vs 0.883, p = 0.027; TTC 40.9 vs 68.7, p = 0.041, uncorrected) — i.e. the one-time jump from founders to inheritors, which is the transfer effect again.

## Pre-specified tests (Holm across all 12)

Unit = lineage (n = 15). 'MW' = Mann–Whitney on per-lineage means; 'W' = paired Wilcoxon signed-rank. Means are means of per-lineage means; TTC capped at 300.

| Family | Test | Stat | Mean 1 | Mean 2 | raw p | **Holm p** |
|---|---|---|---|---|---|---|
| TRANSFER | A vs B, gens 1-2: survival | MW | 0.979 | 0.787 | 4.8e-05 | **5.3e-04** |
| TRANSFER | A vs B, gens 1-2: time-to-competence | MW | 44.721 | 92.021 | 2.6e-04 | **0.0024** |
| IMPROVEMENT | A gen 4 vs gen 1: survival | W | 0.992 | 0.975 | 0.16 | **0.79** |
| IMPROVEMENT | A gen 4 vs gen 1: time-to-competence | W | 40.867 | 44.592 | 0.52 | **1** |
| IMPROVEMENT | A offspring (gens 1-4) vs their parents: survival | W | 0.985 | 1.000 | 0.02 | **0.12** |
| IMPROVEMENT | A offspring (gens 1-4) vs their parents: time-to-competence | W | 43.050 | 37.425 | 0.0034 | **0.027** |
| IMPROVEMENT | A vs C, gens 5-6 (after shift): survival | MW | 0.929 | 0.912 | 0.7 | **1** |
| IMPROVEMENT | A vs C, gens 5-6 (after shift): time-to-competence | MW | 55.142 | 60.729 | 0.52 | **1** |
| A_vs_D | A vs D, gens 1-4 (before shift): survival | MW | 0.985 | 0.944 | 0.012 | **0.082** |
| A_vs_D | A vs D, gens 1-4 (before shift): time-to-competence | MW | 43.050 | 45.200 | 0.59 | **1** |
| A_vs_D | A vs D, gens 5-6 (after shift): survival | MW | 0.929 | 0.167 | 6.7e-06 | **8.0e-05** |
| A_vs_D | A vs D, gens 5-6 (after shift): time-to-competence | MW | 55.142 | 160.654 | 9.6e-05 | **9.6e-04** |

Creature-level survival counts (descriptive; Fisher p treats creatures as independent, which they are not, so it is over-confident):

- A vs B, gens 1-2: survival: A 235/240 alive vs B 189/240 (Fisher p = 1.0e-11)
- A vs C, gens 5-6 (after shift): survival: A 223/240 alive vs C 219/240 (Fisher p = 0.61)
- A vs D, gens 1-4 (before shift): survival: A 473/480 alive vs D 453/480 (Fisher p = 6.7e-04)
- A vs D, gens 5-6 (after shift): survival: A 223/240 alive vs D 40/240 (Fisher p = 4.7e-71)

Paired-Wilcoxon sensitivity for the between-condition tests (same founders and world in each lineage): A vs B, gens 1-2: survival p = 0.0014; A vs B, gens 1-2: time-to-competence p = 3.1e-04; A vs C, gens 5-6 (after shift): survival p = 0.73; A vs C, gens 5-6 (after shift): time-to-competence p = 0.56; A vs D, gens 1-4 (before shift): survival p = 0.014; A vs D, gens 1-4 (before shift): time-to-competence p = 0.8; A vs D, gens 5-6 (after shift): survival p = 6.1e-04; A vs D, gens 5-6 (after shift): time-to-competence p = 6.1e-05.

## Mean by generation (survival fraction / mean TTC; TTC capped at 300)

Founders (gen 0, with womb, no inheritance): survival 0.883, TTC 68.7, competent 0.883 (n=120).

| Cond | g1 | g2 | g3 | g4 | g5 | g6 | g7 | g8 |
|---|---|---|---|---|---|---|---|---|
| A Seeded | 0.97 / 45 | 0.98 / 45 | 0.99 / 42 | 0.99 / 41 | 0.87 / 71 | 0.99 / 39 | 0.98 / 41 | 0.97 / 43 |
| B Blank | 0.75 / 103 | 0.82 / 81 | 0.80 / 91 | 0.80 / 89 | 0.68 / 120 | 0.72 / 106 | 0.75 / 98 | 0.73 / 104 |
| C Clone | 1.00 / 40 | 1.00 / 37 | 1.00 / 41 | 1.00 / 39 | 0.82 / 85 | 1.00 / 36 | 1.00 / 37 | 1.00 / 40 |
| D Seeded-open-loop | 0.94 / 43 | 0.96 / 44 | 0.93 / 46 | 0.94 / 48 | 0.14 / 162 | 0.19 / 159 | 0.20 / 150 | 0.23 / 158 |
| E no-map (exploratory) | 0.83 / 83 | 0.82 / 80 | 0.88 / 66 | 0.83 / 80 | 0.82 / 83 | 0.78 / 93 | 0.81 / 85 | 0.78 / 94 |

World shift (food + hazards relocate) happens at the start of generation 5.

Parents of each A generation (the top-2 selected from the previous generation): g1: surv 1.00, TTC 38, g2: surv 1.00, TTC 36, g3: surv 1.00, TTC 38, g4: surv 1.00, TTC 39, g5: surv 1.00, TTC 35, g6: surv 1.00, TTC 32, g7: surv 1.00, TTC 35, g8: surv 1.00, TTC 33.

## A vs D (seeded learner vs seeded, no learning after birth)

- **Before the shift (gens 1–4)** a frozen seed works almost as well as a learning seed: survival 0.944 vs 0.985 (raw p = 0.012, Holm p = 0.082 — not significant after correction), TTC 45.2 vs 43.1 (Holm p = 1). So the *inherited* knowledge alone carries most of the functionality in an unchanged world — that is the cleanest evidence the seed itself transfers function.
- **After the shift (gens 5–6)** the frozen seed collapses: survival 0.167 vs 0.929 (Holm p = 8.0e-5), TTC 160.7 vs 55.1 (Holm p = 9.6e-4). The inherited map is now wrong and D cannot update it, and (since D's own offspring inherit D's frozen map) it never recovers through gen 8 (survival 0.14–0.23). Inheritance gives a head start; continued learning is what handles change. This is consistent with the thesis that the loop (learning after birth) matters.

## Exploratory (uncorrected; do not over-read)

| Comparison | Mean 1 | Mean 2 | p |
|---|---|---|---|
| E vs B gens 1-2 survival | 0.829 | 0.787 | 0.28 |
| A vs E gens 1-2 survival | 0.979 | 0.829 | 5.0e-04 |
| A vs E gens 5-6 survival | 0.929 | 0.800 | 0.093 |
| A vs B gens 5-6 survival | 0.929 | 0.700 | 0.0055 |
| A vs B gens 1-4 survival | 0.985 | 0.794 | 5.8e-05 |
| C vs B gens 1-2 survival | 1.000 | 0.787 | 2.5e-06 |
| A vs C gens 1-4 survival | 0.985 | 1.000 | 0.008 |
| A vs C gens 7-8 survival | 0.979 | 1.000 | 0.017 |
| A gen 8 vs gen 4 survival (paired) | 0.975 | 0.992 | 0.32 |
| A gen 5 vs gen 4 survival (shift drop, paired) | 0.867 | 0.992 | 0.033 |
| B gen 4 vs gen 1 survival (paired) | 0.800 | 0.750 | 0.31 |
| E vs B gens 1-2 TTC | 81.354 | 92.021 | 0.3 |
| A vs E gens 1-2 TTC | 44.721 | 81.354 | 0.0062 |
| A vs E gens 5-6 TTC | 55.142 | 88.154 | 0.23 |
| A vs B gens 5-6 TTC | 55.142 | 112.787 | 0.018 |
| A vs B gens 1-4 TTC | 43.050 | 90.958 | 1.9e-04 |
| C vs B gens 1-2 TTC | 38.138 | 92.021 | 3.7e-05 |
| A vs C gens 1-4 TTC | 43.050 | 39.225 | 0.25 |
| A vs C gens 7-8 TTC | 41.875 | 38.763 | 0.38 |
| A gen 8 vs gen 4 TTC (paired) | 42.658 | 40.867 | 0.89 |
| A gen 5 vs gen 4 TTC (shift drop, paired) | 71.283 | 40.867 | 0.28 |
| B gen 4 vs gen 1 TTC (paired) | 88.867 | 102.608 | 0.33 |
| A gen 1 vs founders (gen 0) survival (paired) | 0.975 | 0.883 | 0.064 |
| B gen 1 vs founders (gen 0) survival (paired) | 0.750 | 0.883 | 0.038 |
| A gen 4 vs founders (gen 0) survival (paired) | 0.992 | 0.883 | 0.027 |
| A gen 6 vs gen 4 survival (recovery after shift, paired) | 0.992 | 0.992 | 1 |
| A gen 1 vs founders (gen 0) TTC (paired) | 44.592 | 68.725 | 0.12 |
| B gen 1 vs founders (gen 0) TTC (paired) | 102.608 | 68.725 | 0.048 |
| A gen 4 vs founders (gen 0) TTC (paired) | 40.867 | 68.725 | 0.041 |
| A gen 6 vs gen 4 TTC (recovery after shift, paired) | 39.000 | 40.867 | 0.28 |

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
