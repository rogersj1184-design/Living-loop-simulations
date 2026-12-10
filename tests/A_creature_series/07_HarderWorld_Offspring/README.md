# 07 — Harder, changing world: offspring and seed code (Test 07)

**Question.** Test 06 showed seed code transfers, but survival was at ceiling (~0.98) and the benefit was almost all the handed-down place map. In a **harder world that changes every 2 generations** (so an inherited map goes stale), (1) do the learned **weights and drives** transfer (not just the map), and (2) is there **generational improvement**?

Status: protocol written BEFORE the final run. Outcomes: RESULTS.md. Code: `code/offspring.py` (same creature/seed machinery as Test 06; frozen copies of the Test-05 `living_loop.py`, `self_model.py`).

## Seed (unchanged from Test 06)
Taken from a parent at the end of its life: **predictor weights** (+ which hidden units survived), **drive dials** (curiosity, caution, sociability; all start as "Scout" 0.90 / 0.20 / 0.25), and a **lossy place memory** (each remembered cell kept with p = 0.8). Two parents → average the seeds (union of surviving hidden units), then Gaussian mutation with sd = 7% of each array's RMS (dials sd 0.07). Dials are fixed for life (low plasticity). Predictor and place memory get a **critical period**: learning rate 0.08 for the first 12% of life (60 of 500 steps), then 0.02.

## Conditions (Scout for all)
| | Rule |
|---|---|
| A Seeded | merged 2-parent seed incl. map + mutation + critical period |
| B Blank | random init, default Scout dials, empty map, same learning incl. critical period |
| C Clone | exact copy of the best parent's seed (incl. map), no mutation, no critical-period boost |
| D Seeded-open-loop | seed as A, but no learning after birth (predictor frozen, no sleep replay, map not updated) |
| E Seeded, no map | as A but the place memory is NOT passed on (weights + drives only). **Pre-specified this time.** |

## Design
- Generation 0 = 8 founders per lineage (shared across conditions; all grown from one ancestor net, with a womb, then a life), top 2 by score = 10·survived + food + life-steps/episode = parents of gen 1. Gens 1–**12**, **8 creatures/generation**, top 2 become parents. **15 lineages** (seeds 2003, 2022, …, 2269) per condition → 15 × 5 × 12 × 8 = 7,200 offspring in A–E (+ 4,320 more in the open-loop twins F, G, H, see addendum).
- **Harder world** (tuned in a pilot on *different* seeds 9001+17k, 8 lineages, conditions A/B, 4 generations; I looked only at survival of A and B): **1 food tile** (Test 06: 2), **10 hazard tiles** (Test 06: 6), **500-step episodes** (Test 06: 300), shoves 2%/step. Pilot grid (blank gen-1 survival): 1 food/6 hazards 0.61; 1/10 0.45; 1/10 with 5% shoves 0.44; 1/14 with 5% shoves 0.50. I chose 1 food / 10 hazards / 2% shoves (blank ≈ 45%, target 40–60%). Food does not deplete (as in all earlier tests; depletion was not used).
- **World changes every 2 generations:** the layout (food, hazards, heat, cold, start, camp) is replaced by a **new random layout** at the start of gens 3, 5, 7, 9, 11. Founders and gens 1–2 share layout 0. Layouts are identical across conditions within a lineage, different across lineages. So in every odd generation ≥3 the inherited map is stale (parents lived in a different layout); in even generations the parents lived in the same layout so the map is current.
- Self-model off (as in Test 06; it is not part of the seed). Compute: same code as Test 06 (~94 s on 8 cores for 4,800 offspring), ~2–3× that here.

## Metrics
Survival (alive at the end of the 500-step episode); food eaten; **time-to-competence** = life step of the 3rd successful food find, **capped at 500** if never reached; fraction competent; trait diversity (SD of the three dials; mean pairwise RMS distance of newborns' predictor weights).

## Pre-specified tests (Holm across all 12; unit = lineage, n = 15)
Per-lineage means of survival and of time-to-competence (2 tests each):
1. **TRANSFER A vs B**, gens 1–2 (Mann–Whitney).
2. **TRANSFER E vs B** (brain without map), gens 1–2 (Mann–Whitney).
3. **IMPROVEMENT, A last 3 vs first 3 generations** (gens 10–12 vs gens 1–3; paired Wilcoxon over lineages). Each window holds one stale-map generation (3 and 11) and two current-map ones.
4. **IMPROVEMENT, A vs C over all post-shift generations** (gens 3–12; Mann–Whitney).
5. **A vs D**: gens 1–2 (before any change) and gens 3–12 (after changes; Mann–Whitney).

Mann–Whitney tests on lineage means are conservative; a paired-Wilcoxon sensitivity check is reported for between-condition tests. Creature-level Fisher counts are descriptive only. Everything else (e.g. stale-map vs current-map generations, E last-3 vs first-3, B same-window control, A−B difference-in-differences) is **exploratory, uncorrected, and labelled**.

## ADDENDUM (James, 10:46 AM PT, before any result was analysed): every design gets a matched open-loop twin
The A–E run was already running when this was requested; I had not opened any result. Open-loop twins = same seeds, same parent pairing rules, same layouts and same random streams as the full-loop design, but the creature senses and acts and **never updates after birth** (predictor frozen, no sleep replay, place memory and visit counts not updated; it uses its inherited map plus what is adjacent right now):

| Full loop | Open-loop twin |
|---|---|
| A Seeded | **D** Seeded-open-loop (already in the design) |
| C Clone | **F** Clone-open-loop |
| E Seeded, no map | **G** No-map-open-loop |
| B Blank | **H** Blank-open-loop (random untrained predictor, no memory; the "reactive floor") |

F, G, H were run as a second invocation (`--conds FGH`) on the same lineages/founders after A–E finished (everything is seeded by lineage/condition/generation, so this is equivalent to one run).

**Primary LOOP vs NO-LOOP family** (second Holm family, 16 tests; unit = lineage; Mann–Whitney on per-lineage means, paired-Wilcoxon sensitivity): for each pair (A–D, C–F, E–G, B–H):
1. survival, gens 1–12 pooled
2. time-to-competence, gens 1–12 pooled
3. **shock** = survival in the first generation after each world change (gens 3, 5, 7, 9, 11)
4. **recovery** = survival in the second generation after each change (gens 4, 6, 8, 10, 12), i.e. whether the lineage re-adapts within one generation.

"Population size over time" is not applicable here: population is fixed at 8 per generation. It belongs to the village design, which is not part of this folder (see RESULTS.md).

## Known confound to keep in mind
Layouts differ across blocks, so "last 3 vs first 3" also compares different random layouts. The Blank condition lives in the same layouts and serves as a same-window control (exploratory).

Rerun: `python code/offspring.py --conds ABCDE --out raw_results.json && python code/offspring.py --conds FGH --out raw_results_twins.json && python analysis.py && python make_results.py` (defaults = Test 07 settings).

## ADDENDUM 2 (James, ~10:51 AM PT; after the A–H results were analysed): inheritance level as an explicit factor
Added post hoc, therefore **exploratory (uncorrected)**: **I = TRAITS-ONLY** (inherited merged/mutated dials; fresh random weights; empty map; critical period; full loop) and **J = its open-loop twin** (same, frozen after birth). Together with B (NONE), E (weights + drives, no map) and A (FULL snapshot: weights + map + drives; end-of-life state, lossy map, no episodic buffer) they span the inheritance levels; D, G, J, H are the no-loop versions. The pre-specified conception-moment FULL-SNAPSHOT / TRAITS-ONLY / NONE design, with episodic buffers and natural selection, is in `../08_Village_NaturalSelection/`.
