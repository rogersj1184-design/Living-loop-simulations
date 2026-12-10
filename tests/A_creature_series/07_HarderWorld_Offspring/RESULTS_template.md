# Test 07 — Results: harder, changing world (with matched open-loop twins)

All numbers come from `code/offspring.py` + `analysis.py` (15 lineages; A–E: 7,200 offspring; open-loop twins F, G, H: 4,320; 120 founders). Protocol: README.md. TTC = time-to-competence, capped at 500. Unit of analysis = lineage (n = 15).

## Verdicts
**TRANSFER (map vs brain): the MAP transfers; the BRAIN (weights + drives) did not, detectably.**
- A (seed with map) vs B (blank), gens 1–2: survival 0.775 vs 0.412 (Holm p = 0.024); TTC 118 vs 302 steps (Holm p = 0.014).
- E (weights + drives, NO map) vs B, gens 1–2: survival 0.442 vs 0.412 (Holm p = 1.0); TTC 288 vs 302 (Holm p = 1.0). No detectable transfer from the learned weights/drives alone. (15 lineages: a small effect cannot be excluded.)
- When the layout changes and the map goes stale (gens 3, 5, 7, 9, 11), A falls to E/B level: A 0.463 vs E 0.493 survival (exploratory p = 0.74); when the parents lived in the same layout (gens 4, …, 12) A is far ahead of E: 0.792 vs 0.473 (p = 1.7e-5, exploratory). So in this setup the benefit of inheritance is the map, and it lasts exactly as long as the layout does.

**IMPROVEMENT across generations: NO.**
- A last 3 (gens 10–12) vs first 3 (gens 1–3): survival 0.719 vs 0.672 (Holm p = 1.0); TTC 148 vs 171 (Holm p = 1.0). The same-window controls also did not move (B: 0.483 vs 0.433, p = 0.49; A−B difference-in-differences 0.236 vs 0.239, p = 0.93; all exploratory).
- A vs C (clone) over all post-shift generations 3–12: survival 0.627 vs 0.691 (Holm p = 1.0); TTC 195 vs 170 (Holm p = 1.0). A copy of the best parent was equal or nominally better than merge + mutation + critical period.
- A's generation-by-generation curve is a sawtooth (≈0.77 in current-layout generations, ≈0.45 right after each layout change), not a climb; gen 12 is 0.88 but gen 10 is 0.76, so I do not read that as a trend.

## LOOP vs NO-LOOP (the matched open-loop twins) — primary second family, Holm over 16 tests
**The loop matters enormously, in every pair, on every measure.** Frozen-after-birth twins collapse once the world changes, and without a map they never get started.

| Pair (loop vs open-loop twin) | Survival, all gens | TTC, all gens | Shock (1st gen after change) survival | Recovery (2nd gen after change) survival |
|---|---|---|---|---|
| A Seeded vs D | 0.652 vs 0.178 | 182 vs 328 | 0.463 vs 0.075 | 0.792 vs 0.100 |
| C Clone vs F | 0.718 vs 0.233 | 157 vs 319 | 0.527 vs 0.112 | 0.855 vs 0.110 |
| E No-map vs G | 0.476 vs 0.004 | 273 vs 388 | 0.493 vs 0.003 | 0.473 vs 0.007 |
| B Blank vs H | 0.431 vs 0.013 | 294 vs 394 | 0.453 vs 0.015 | 0.415 vs 0.012 |

All 16 Holm p-values are ≤ 1.5e-4 (full table below). Before any change (gens 1–2), a frozen seed with a map does nearly as well as a learning one (A vs D survival 0.775 vs 0.633, Holm p = 0.63; TTC 118 vs 167, Holm p = 0.60 — not significant); after changes it collapses (gens 3–12: survival 0.627 vs 0.087, Holm p = 3.8e-5; TTC 195 vs 360, Holm p = 2.6e-4). D, F never recover through generation 12, because their offspring inherit the stale frozen map. Population size over time is not applicable in this design (fixed 8 per generation); it belongs to the village test.

## Inheritance level (added at James's request; A–E as designed, I/J run afterwards, exploratory/uncorrected)
Is a parent's experience transmitted, or only traits? The levels already in the design map onto it: **FULL ≈ A** (weights + full place map + drives; note A's seed is the parent's *end-of-life* state, 80%-lossy map, no episodic buffer — the village test does the conception-moment snapshot with the episodic buffer), **weights + drives, no map = E**, **TRAITS-ONLY = I** (merged/mutated dials, fresh random weights, empty map; added after A–E), **NONE = B**; open-loop twins D, G, J, H.
- At birth (gens 1–2, survival / TTC): NONE 0.412 / 302; TRAITS-ONLY 0.388 / 314; weights+drives (no map) 0.442 / 288; FULL 0.775 / 118. Only FULL differs: A vs I p = 0.0028 (survival), 0.0032 (TTC); A vs E p = 0.0052, 0.0009; I vs B p = 0.95, 0.90 (all uncorrected, exploratory).
- After world changes (stale map; gens 3, 5, 7, 9, 11): FULL falls to the NONE level: survival 0.463 vs 0.453 (p = 0.95), TTC 269 vs 285 (p = 0.65). So the full experience helps at birth, and hurts/helps nothing once the map is stale: its advantage is exactly its map and ends with the layout. It never fell *below* blank here.
- Traits-only (I) never beat blank over all generations (survival 0.439 vs 0.431, p = 0.97; TTC 289 vs 294, p = 0.90) — fresh weights have to be relearned and the dials alone are not enough in this controller (I drifts up to 0.56 by gen 12 versus B 0.51; not distinguishable).
- Loop vs no-loop for traits-only: I 0.439 vs J 0.024 survival (p = 3.1e-6): a creature with inherited traits but no learning cannot live.

## Pre-specified family 1 (James's 12 tests; Holm over 12)
{{FAM1}}

## Pre-specified family 2: loop vs no-loop (Holm over 16)
{{FAM2}}

## Mean survival / TTC by generation
Founders (gen 0): {{FOUNDERS}}. New random layout at the start of gens 3, 5, 7, 9, 11.

{{PERGEN}}

Charts: `chart_main.png` (survival and TTC by generation, A–E, layout changes marked), `chart_loop_vs_noloop.png` (each design vs its open-loop twin), `chart_lineage.png` (diversity and drive drift).

## Exploratory (uncorrected; do not over-read)
{{EXPL}}

## Honest caveats
1. **World calibration.** The pilot (separate seeds) suggested blank gen-1 survival ≈ 45% with 1 food / 10 hazards. On the final lineages blank gen-1 survival was 0.38 (gens 1–2: 0.41), at the low edge of the 40–60% target. Blank survival then stayed 0.31–0.53, so the world is hard but not unlivable.
2. **Improvement was not found, and "no" has limits:** 15 lineages, 8 creatures per generation, 12 generations; layouts differ between early and late windows (the blank condition is the control for that). The sawtooth is dominated by whether the inherited map is current. A real accumulation of skill in the weights/drives would show up in E and in the stale-map generations of A; neither moved.
3. **Brain-vs-map transfer is tested only through survival and time-to-find-food** in a simulator where the predictor mostly informs a small part of action scoring; place memory drives the foraging. The weights may carry value that this creature's controller cannot use.
4. **Clone ≥ Seeded again:** no evidence that merging + mutation + critical period helps; A vs C at gens 1–2 was 0.775 vs 0.854 (p = 0.20, exploratory).
5. **Open-loop twins are strict:** no predictor updates and no place-memory updates (the creature still sees adjacent tiles each step). H and G have almost no way to find the single food tile, so their near-zero survival mainly shows that this world cannot be handled reactively.
6. Founders (gen 0) are shared across conditions and are the first parents; parents are chosen by an experimenter score (10·survived + food + life-steps/episode) in this test by design. The village test (separate) uses purely natural selection.
7. The loop-vs-no-loop family was added by James's request after the A–E run had started but before any result was analysed; F, G, H were run afterwards on the same lineages.

## Files
`raw_results.json` (A–E) · `raw_results_twins.json` (F–H) · `raw_results_traits.json` (I, J) · `stats.json` · `analysis.py` · `make_results.py` · `code/` · charts above.
