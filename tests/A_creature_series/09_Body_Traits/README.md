# 09 — Inherited body traits in the village (Test 09)

**Question (James).** Is it only the mind (learned weights, map, memory, dials) that is passed on, or also the *body* ("muscle memory"/physiology — e.g. one parent has stronger lungs, the other a stronger heart)? Does an inherited body help after the world changes (unlike an inherited map, which goes stale)? Do body traits climb over time? Does BODY+MIND beat each alone? Does the loop still matter when bodies are inherited?

**Status:** protocol written BEFORE the final run. Outcomes: RESULTS.md. Code: `code/village09.py` (Test 08 village + body genome; frozen `living_loop.py`, `self_model.py`, `offspring.py`).

## Same rules as Test 08 (unchanged)
One 12×12 shared world, 12 founders, 3,000 ticks, **new random layout every 500 ticks**, depleting/regrowing food (8 patches × 10 bites, regrow 20 ticks), 4 hazards/4 heat/4 cold, 2% shoves. **The only built-in objective is homeostasis** (energy, integrity, temperature); **no fitness function, no chosen parents, no reward for breeding**; breeding is an optional, gated choice (maturity ≥ 80, cooldown 100, battery ≥ 0.55, willingness = 0.30 × drive × energy margin × (1 − damage), a willing mate within 2 cells, each parent pays 0.22, child born with 0.44). Natural selection only. Founders: womb + 150-step solo apprenticeship (with their bodies), reproductive drives spread over 0.03–0.97.

## New: a heritable BODY genome (5 genes in [0,1]; bodies are fixed within a life)
| Gene | Effect | Cost / trade-off |
|---|---|---|
| **metab** (metabolic efficiency) | per-step energy burn × (1.3 − 0.6·m) (0.7–1.3×) | digests less per bite: gain × (1.15 − 0.30·m) (0.85–1.15×) |
| **reserve** ("lungs"/max energy) | effective tank size 0.8 + 0.6·r (0.8–1.4×): all energy changes divided by it | heavier body: burn × (0.85 + 0.30·r); fills more slowly per bite |
| **heart** (damage resistance + healing) | damage taken × (1.4 − 0.8·h); healing × (0.7 + 0.6·h) | burn × (0.90 + 0.20·h) |
| **speed** | chance 0.5·s of covering a second cell in the same direction on a move | extra 0.03 energy per extra cell (a normal move costs ~0.02) |
| **sense** (sensing radius) | radius 1, 2 or 3 (Manhattan) for reading tile types into place memory (live view in no-loop creatures) | 0.003 energy per step per ring beyond 1 |
Mechanics: body effects scale each step's *net* change in energy and damage after the base creature has stepped; the speed and sensing effects are applied as described. A neutral body (all genes 0.5) is close to, but not exactly, the Test-08 creature.
**Founders are varied:** each gene is spread evenly over [0.10, 0.90] across the 12 founders (shuffled independently per gene).
**Offspring body (when inherited):** per gene, 50% *blend* (mean of the two parents), 50% *crossover* (one parent's gene), then Gaussian mutation sd = 0.05, clipped to [0,1]. **Random body (when not inherited):** each gene U(0.10, 0.90), redrawn at every birth (same distribution as the founders).

## Conditions (pre-specified; ~15 villages each)
Mind inheritance = Test 08's FULL snapshot at conception (predictor weights, complete place map, last-30 episodic buffer of each parent, current dials incl. reproductive drive; merged, mutated) vs blank (fresh weights, empty memory, default dials, random reproductive drive).
| Code | Name | Mind | Body |
|---|---|---|---|
| BM | BODY+MIND | full snapshot | inherited |
| BO | BODY-only | blank | inherited |
| MO | MIND-only | full snapshot | random each birth |
| NO | NONE | blank | random each birth |
| MIX | competition | 3 founders each of BM, BO, MO, NO; a child takes the rules of a randomly chosen "lead" parent (the other parent still contributes genes/mind where the lead's rules use both parents) |
Each × **LOOP** (learn throughout life) vs **OPEN** (no-loop: every creature, founders included, senses and acts but never updates after birth — predictor frozen, no replay, no map/visit updates) → 5 × 2 × **15 villages** (seeds 4001, 4032, …) = 150 villages.

## Metrics
Population every 25 ticks; mean population; extinctions; **newborn survival** = fraction of births reaching age 100 ("fresh" = born < 150 ticks after a layout change, i.e. inherited map stale; "settled" = otherwise); **recovery** = pop at +200 ÷ pop at a change (mean over changes); **trait means of the living** over time vs the founders' mean (0.5); **thirds**: mean population (and newborn survival) in ticks 0–1,000 vs 2,000–3,000; never-reproduced fraction; MIX shares of the living by family.

## Pre-specified tests (unit = village, n = 15; Mann–Whitney for between-design contrasts, paired Wilcoxon for within-village comparisons; paired-Wilcoxon sensitivity shown for between-design contrasts since founders and layouts are shared by seed; Holm within each family; villages where a quantity is undefined are excluded and counted)
- **Q1 — do inherited bodies help after world changes? (LOOP villages, newborn survival to 100 in fresh periods):** BM vs MO (body effect given a full mind); BO vs NO (body effect given a blank mind); BM vs BO (mind effect given a body); MO vs NO (mind effect given a random body). 4 tests. The same four contrasts for *settled* periods are reported as exploratory.
- **Q2 — do body traits climb?** (a) BM-LOOP and BO-LOOP: mean of each of the 5 genes among the living at the end vs the founders' mean (paired Wilcoxon over villages) → 10 tests. (b) Ratio R = mean population in the last third ÷ mean population in the first third, per village: BM vs MO, BO vs NO, BM vs BO, MO vs NO (4 tests). (c) Newborn survival to 100, births in the last third vs births in the first third, for BM, BO, MO, NO LOOP (4 paired tests). Q2b/c are about village population/survival over time; they are not trait means.
- **Q3 — BODY+MIND vs each alone; mixed village:** mean population BM vs BO and BM vs MO (2 tests); in MIX-LOOP and MIX-OPEN: end share of body-inheriting families (BM+BO) vs 1/2, and BM share vs 1/4 (Wilcoxon vs the chance share) (4 tests). 6 tests.
- **Q4 — loop vs no-loop:** for each of BM, BO, MO, NO, MIX: mean population, newborn survival to 100, recovery ratio, LOOP vs OPEN (15 tests).
Everything else — trait-by-trait selection (corr. of gene with offspring count among mature creatures), gene variance over time, settled-period contrasts, per-gene OPEN results, which genes climbed — is **exploratory (uncorrected) and labelled**.

## Calibration (stated; pilot on separate seeds 9801+37k)
Before the final run I checked that no gene is free: with founders' bodies fixed at 0.5 except one gene set to 0 or 1 (8 villages, 12 founders each, mindless NO-LOOP villages, founder survival to tick 400): neutral 0.39; metab 0/1: 0.19/0.61; reserve 0/1: 0.36/0.52; heart 0/1: 0.51/0.38; speed 0/1: 0.61/0.24; sense 0/1: 0.30/0.48. So **speed and heart carry real costs (their high extreme is worse here); metab, reserve and sense are net-beneficial at the high extreme in this world** — the trade-offs are *not balanced*. I did **not** retune; consequently some genes are expected to be driven by selection in a consistent direction (high metab/reserve/sense, low speed/heart), and "body traits climb" mostly means that. Pilot n is small and noisy (96 founders per setting).

## Caveats to keep in mind
Simplified physiology; effects on a net per-step basis; speed's extra cell skips environmental effects of the intermediate cell; creatures do not seek mates; no aging; a simulator result only. Test 07-style generational version: **not run** (kept to the village, as the cheap optional piece was judged not worth the extra compute).
