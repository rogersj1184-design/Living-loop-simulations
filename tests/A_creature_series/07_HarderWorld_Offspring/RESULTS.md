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
| Test | Mean 1 | Mean 2 | raw p | **Holm p** | paired-Wilcoxon sensitivity p |
|---|---|---|---|---|---|
| A vs B, gens 1-2: survival | 0.775 | 0.412 | 0.0027 | **0.024** | 0.0025 |
| A vs B, gens 1-2: time-to-competence | 118.246 | 302.329 | 0.0014 | **0.014** | 8.5e-04 |
| E vs B (brain, no map), gens 1-2: survival | 0.442 | 0.412 | 0.79 | **1** | 0.61 |
| E vs B (brain, no map), gens 1-2: time-to-competence | 287.796 | 302.329 | 0.77 | **1** | 0.68 |
| A last 3 (gens 10-12) vs first 3 (gens 1-3): survival | 0.719 | 0.672 | 0.45 | **1** | (test is already paired) |
| A last 3 (gens 10-12) vs first 3 (gens 1-3): time-to-competence | 147.764 | 171.322 | 0.28 | **1** | (test is already paired) |
| A vs C, post-shift gens 3-12: survival | 0.627 | 0.691 | 0.18 | **1** | 0.019 |
| A vs C, post-shift gens 3-12: time-to-competence | 194.985 | 170.435 | 0.3 | **1** | 0.083 |
| A vs D, gens 1-2 (no change yet): survival | 0.775 | 0.633 | 0.09 | **0.63** | 0.0076 |
| A vs D, gens 1-2 (no change yet): time-to-competence | 118.246 | 167.479 | 0.074 | **0.6** | 0.013 |
| A vs D, gens 3-12 (changing world): survival | 0.627 | 0.087 | 3.2e-06 | **3.8e-05** | 6.5e-04 |
| A vs D, gens 3-12 (changing world): time-to-competence | 194.985 | 359.703 | 2.3e-05 | **2.6e-04** | 6.1e-05 |

## Pre-specified family 2: loop vs no-loop (Holm over 16)
| Test | Mean 1 | Mean 2 | raw p | **Holm p** | paired-Wilcoxon sensitivity p |
|---|---|---|---|---|---|
| A vs D, all gens: survival | 0.652 | 0.178 | 3.3e-06 | **3.3e-05** | 6.1e-05 |
| A vs D, all gens: time-to-competence | 182.195 | 327.665 | 2.3e-05 | **9.3e-05** | 6.1e-05 |
| A vs D, shock (1st gen after each change: gens 3,5,7,9,11): survival | 0.463 | 0.075 | 5.6e-06 | **3.4e-05** | 6.5e-04 |
| A vs D, recovery (2nd gen after each change: gens 4,6,8,10,12): survival | 0.792 | 0.100 | 3.0e-06 | **3.3e-05** | 6.4e-04 |
| C vs F, all gens: survival | 0.718 | 0.233 | 3.3e-06 | **3.3e-05** | 6.5e-04 |
| C vs F, all gens: time-to-competence | 156.506 | 319.369 | 4.8e-05 | **1.4e-04** | 6.1e-05 |
| C vs F, shock (1st gen after each change: gens 3,5,7,9,11): survival | 0.527 | 0.112 | 1.0e-05 | **5.1e-05** | 6.5e-04 |
| C vs F, recovery (2nd gen after each change: gens 4,6,8,10,12): survival | 0.855 | 0.110 | 3.0e-06 | **3.3e-05** | 6.4e-04 |
| E vs G, all gens: survival | 0.476 | 0.004 | 1.3e-06 | **1.9e-05** | 6.5e-04 |
| E vs G, all gens: time-to-competence | 273.170 | 388.424 | 4.8e-05 | **1.4e-04** | 6.1e-05 |
| E vs G, shock (1st gen after each change: gens 3,5,7,9,11): survival | 0.493 | 0.003 | 1.3e-06 | **1.9e-05** | 6.5e-04 |
| E vs G, recovery (2nd gen after each change: gens 4,6,8,10,12): survival | 0.473 | 0.007 | 9.5e-07 | **1.5e-05** | 6.5e-04 |
| B vs H, all gens: survival | 0.431 | 0.013 | 3.0e-06 | **3.3e-05** | 6.5e-04 |
| B vs H, all gens: time-to-competence | 293.887 | 393.858 | 1.4e-04 | **1.4e-04** | 6.1e-05 |
| B vs H, shock (1st gen after each change: gens 3,5,7,9,11): survival | 0.453 | 0.015 | 2.4e-06 | **2.9e-05** | 6.5e-04 |
| B vs H, recovery (2nd gen after each change: gens 4,6,8,10,12): survival | 0.415 | 0.012 | 2.2e-06 | **2.8e-05** | 6.5e-04 |

## Mean survival / TTC by generation
Founders (gen 0): survival 0.442, TTC 288. New random layout at the start of gens 3, 5, 7, 9, 11.

| Cond | g1 | g2 | g3 | g4 | g5 | g6 | g7 | g8 | g9 | g10 | g11 | g12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A Seeded | 0.76/133 | 0.79/104 | 0.47/277 | 0.78/122 | 0.42/284 | 0.78/138 | 0.42/305 | 0.77/146 | 0.48/234 | 0.76/105 | 0.53/246 | 0.88/93 |
| B Blank | 0.38/316 | 0.44/289 | 0.47/276 | 0.41/306 | 0.41/307 | 0.31/341 | 0.42/304 | 0.44/297 | 0.42/283 | 0.41/287 | 0.53/256 | 0.51/265 |
| C Clone | 0.83/94 | 0.88/80 | 0.56/246 | 0.82/120 | 0.50/267 | 0.88/73 | 0.51/265 | 0.89/95 | 0.53/225 | 0.81/74 | 0.54/244 | 0.88/95 |
| D Seeded open-loop | 0.66/170 | 0.61/165 | 0.04/399 | 0.03/384 | 0.16/331 | 0.21/299 | 0.03/411 | 0.06/393 | 0.00/402 | 0.00/387 | 0.14/301 | 0.20/289 |
| E Seeded no-map | 0.41/297 | 0.47/278 | 0.54/253 | 0.51/265 | 0.47/277 | 0.39/308 | 0.47/283 | 0.39/316 | 0.40/295 | 0.50/254 | 0.57/223 | 0.57/229 |
| F Clone open-loop | 0.84/106 | 0.85/105 | 0.02/387 | 0.03/396 | 0.22/291 | 0.18/287 | 0.09/377 | 0.12/363 | 0.01/429 | 0.00/413 | 0.23/341 | 0.23/338 |
| G No-map open-loop | 0.00/395 | 0.00/391 | 0.00/411 | 0.00/383 | 0.01/390 | 0.03/371 | 0.00/418 | 0.00/399 | 0.01/380 | 0.00/381 | 0.00/367 | 0.00/375 |
| H Blank open-loop | 0.01/394 | 0.02/400 | 0.01/410 | 0.03/390 | 0.03/422 | 0.02/398 | 0.01/423 | 0.00/379 | 0.03/367 | 0.02/377 | 0.00/382 | 0.00/383 |
| I Traits-only (post-hoc add-on) | 0.38/312 | 0.39/316 | 0.42/301 | 0.50/266 | 0.37/315 | 0.42/303 | 0.40/312 | 0.42/302 | 0.44/285 | 0.46/263 | 0.52/258 | 0.56/236 |
| J Traits-only open-loop (post-hoc add-on) | 0.03/419 | 0.05/388 | 0.02/386 | 0.01/355 | 0.04/363 | 0.03/366 | 0.02/377 | 0.01/395 | 0.05/374 | 0.03/366 | 0.00/385 | 0.01/376 |

Charts: `chart_main.png` (survival and TTC by generation, A–E, layout changes marked), `chart_loop_vs_noloop.png` (each design vs its open-loop twin), `chart_lineage.png` (diversity and drive drift).

## Exploratory (uncorrected; do not over-read)
| Comparison | Mean 1 | Mean 2 | p (uncorrected) |
|---|---|---|---|
| A: stale-map gens (3,5,7,9,11) vs current-map gens (4,...,12), survival (paired) | 0.463 | 0.792 | 6.5e-04 |
| B: stale-map gens (3,5,7,9,11) vs current-map gens (4,...,12), survival (paired) | 0.453 | 0.415 | 0.11 |
| C: stale-map gens (3,5,7,9,11) vs current-map gens (4,...,12), survival (paired) | 0.527 | 0.855 | 6.1e-05 |
| E: stale-map gens (3,5,7,9,11) vs current-map gens (4,...,12), survival (paired) | 0.493 | 0.473 | 0.29 |
| E last 3 vs first 3, survival (paired) | 0.550 | 0.475 | 0.31 |
| B last 3 vs first 3 (same layouts; drift/difficulty control), survival (paired) | 0.483 | 0.433 | 0.49 |
| C last 3 vs first 3, survival (paired) | 0.744 | 0.756 | 0.95 |
| (A-B) last 3 vs (A-B) first 3, survival (paired difference-in-differences) | 0.236 | 0.239 | 0.93 |
| (E-B) last 3 vs (E-B) first 3, survival (paired difference-in-differences) | 0.067 | 0.042 | 0.64 |
| A vs E, stale-map gens (3,5,...,11), survival | 0.463 | 0.493 | 0.74 |
| A vs E, current-map gens (4,...,12), survival | 0.792 | 0.473 | 1.7e-05 |
| E vs B, post-shift gens 3-12, survival | 0.483 | 0.434 | 0.42 |
| A vs B, post-shift gens 3-12, survival | 0.627 | 0.434 | 0.0013 |
| A vs C, gens 1-2, survival | 0.775 | 0.854 | 0.2 |
| A: stale-map gens (3,5,7,9,11) vs current-map gens (4,...,12), time-to-competence (paired) | 269.278 | 120.692 | 6.1e-05 |
| B: stale-map gens (3,5,7,9,11) vs current-map gens (4,...,12), time-to-competence (paired) | 285.150 | 299.247 | 0.23 |
| C: stale-map gens (3,5,7,9,11) vs current-map gens (4,...,12), time-to-competence (paired) | 249.420 | 91.450 | 6.1e-05 |
| E: stale-map gens (3,5,7,9,11) vs current-map gens (4,...,12), time-to-competence (paired) | 266.190 | 274.300 | 0.39 |
| E last 3 vs first 3, time-to-competence (paired) | 235.550 | 276.111 | 0.23 |
| B last 3 vs first 3 (same layouts; drift/difficulty control), time-to-competence (paired) | 269.125 | 293.650 | 0.56 |
| C last 3 vs first 3, time-to-competence (paired) | 137.981 | 139.881 | 0.98 |
| (A-B) last 3 vs (A-B) first 3, time-to-competence (paired difference-in-differences) | -121.361 | -122.328 | 0.93 |
| (E-B) last 3 vs (E-B) first 3, time-to-competence (paired difference-in-differences) | -33.575 | -17.539 | 0.52 |
| A vs E, stale-map gens (3,5,...,11), time-to-competence | 269.278 | 266.190 | 0.97 |
| A vs E, current-map gens (4,...,12), time-to-competence | 120.692 | 274.300 | 1.3e-05 |
| E vs B, post-shift gens 3-12, time-to-competence | 270.245 | 292.198 | 0.36 |
| A vs B, post-shift gens 3-12, time-to-competence | 194.985 | 292.198 | 5.8e-04 |
| A vs C, gens 1-2, time-to-competence | 118.246 | 86.862 | 0.22 |
| INHERITANCE LEVEL I (traits only) vs B (none), gens 1-2, survival | 0.388 | 0.412 | 0.95 |
| INHERITANCE LEVEL I (traits only) vs B (none), all gens, survival | 0.439 | 0.431 | 0.97 |
| INHERITANCE LEVEL E (weights+drives, no map) vs I (traits only), all gens, survival | 0.476 | 0.439 | 0.43 |
| INHERITANCE LEVEL A (full snapshot) vs E (no map), gens 1-2, survival | 0.775 | 0.442 | 0.0052 |
| INHERITANCE LEVEL A (full) vs I (traits only), gens 1-2, survival | 0.775 | 0.388 | 0.0028 |
| INHERITANCE LEVEL A (full) vs B (none), stale-map gens (3,5,...,11), survival | 0.463 | 0.453 | 0.95 |
| INHERITANCE LEVEL I vs J (traits-only loop vs no-loop), all gens, survival | 0.439 | 0.024 | 3.1e-06 |
| INHERITANCE LEVEL I (traits only) vs B (none), gens 1-2, time-to-competence | 313.650 | 302.329 | 0.9 |
| INHERITANCE LEVEL I (traits only) vs B (none), all gens, time-to-competence | 288.948 | 293.887 | 0.9 |
| INHERITANCE LEVEL E (weights+drives, no map) vs I (traits only), all gens, time-to-competence | 273.170 | 288.948 | 0.46 |
| INHERITANCE LEVEL A (full snapshot) vs E (no map), gens 1-2, time-to-competence | 118.246 | 287.796 | 9.0e-04 |
| INHERITANCE LEVEL A (full) vs I (traits only), gens 1-2, time-to-competence | 118.246 | 313.650 | 0.0032 |
| INHERITANCE LEVEL A (full) vs B (none), stale-map gens (3,5,...,11), time-to-competence | 269.278 | 285.150 | 0.65 |
| INHERITANCE LEVEL I vs J (traits-only loop vs no-loop), all gens, time-to-competence | 288.948 | 379.123 | 0.0011 |
| A gens 1-2 vs founders (gen 0), survival (paired) | 0.775 | 0.442 | 0.0014 |
| B gens 1-2 vs founders (gen 0), survival (paired) | 0.412 | 0.442 | 0.6 |
| A gens 1-2 vs founders (gen 0), time-to-competence (paired) | 118.246 | 288.233 | 3.1e-04 |
| B gens 1-2 vs founders (gen 0), time-to-competence (paired) | 302.329 | 288.233 | 0.56 |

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
