# Test 31 PLAN - the leisure world (pre-registration)

Written Dec 14, 2026, after the calibration pilot (pilot/, seeds 31001-31004) and BEFORE any confirmatory run.
The SHA-256 of this file is recorded in DESIGN.md. Any later change must be saved as a separate dated amendment.

## Question
Tests 1-30b put creatures under survival pressure, and memory plus the survival loop did the work. Test 31 asks
whether self, feelings, and replay (core_plus_three) start to matter over a matched-memory capacity_control once
life is easy and there is leisure time, while needs stay on and nothing forces any action (James's "free will").

## Setup
- Code: code/t31_family.py, built on the Test 30b code (copied unchanged into code/). Brain B (TDLinear), trained
  B_1 weights (models/B_1.npy). Womb + 800-step life as in Test 30b.
- Conditions (identical to Test 30/30b): core_only (self, feel, memory, replay off), capacity_control (memory on
  plus the 24-item store; self, feel, replay off), core_plus_three (all on). Same parameters and memory parity.
- Abundance dial (4 levels):
  - A0: survivable world of Tests 5-30 (3 food, 6 hazard, food moves every 200, degrade at 250) + 2 berries.
  - A1: 6 food, 4 berries, 3 hazard; food moves every 400; berries regrow every 60 steps; no degrade.
  - A2: 10 food, 8 berries, 1 hazard; nothing moves; berries regrow every 40.
  - A3: 14 food, 12 berries, 0 hazard; nothing moves; berries regrow every 25.
- Leisure layer (all levels): LOOK on a berry picks it up (carry max 3). LOOK on an empty tile while carrying
  builds a cache there. LOOK on a cache while carrying deposits (cache holds max 5). EAT at a stocked cache gives
  eat_gain + 0.10 battery. Berries and caches look like food to the creature's senses.
- Reward modes (survival needs on in both):
  - external: TD reward +0.3 pickup, +0.3 deposit, +0.6 build, +0.4 cache eat.
  - curiosity: no leisure rewards; TD reward + min(1, 3 x forward-model squared error).
- The built-in visit-novelty curiosity of TDLinear (0.3) stays as in Tests 26-30b in both modes.

## Design
3 conditions x 4 abundance levels x 2 reward modes = 24 cells, 60 seeds per cell (20000-20059), 1,440 trials.
Seeds are shared across cells (same world seed), so contrasts are paired by seed where stated.

## Outcomes
Primary outcome: leisure_index = mean of four 0-1 parts:
  bigram action entropy / log2(49); coverage (unique cells / 100 interior cells);
  min(1, (builds + deposits) per 100 steps / 2); min(1, cache eats per 100 steps / 2).
Primary contrast: gap(level) = mean leisure_index(core_plus_three) - mean leisure_index(capacity_control).

## Primary hypothesis and test
H1: in external mode, the gap grows with abundance. Test: OLS of leisure_index on condition (c+3 = 1, cap = 0),
abundance (0, 1, 2, 3) and their product, using only core_plus_three and capacity_control rows in external mode;
the interaction coefficient is the slope of the gap per abundance level. Two-sided p from a permutation test
(10,000 permutations, seed 31): condition labels are swapped within each (seed, level) pair with probability 1/2.
H1 is supported only if the interaction is positive and its Holm-adjusted p < .05.

## Confirmatory family (Holm across these 4 tests)
1. external: interaction of condition x abundance on leisure_index (H1).
2. curiosity: same interaction on leisure_index.
3. external: c+3 vs capacity_control on leisure_index at A3 (paired by seed, two-sided sign-flip permutation).
4. curiosity: same at A3.

## Secondary (reported, not in the Holm family)
- Sanity: survival, life steps, battery ("forgot to eat or recharge") deaths, by cell.
- Self-care as leisure rises: eat rate while hungry (battery < 0.5), mean battery, share of steps not hungry.
- Leisure share (LOOK share while not hungry), action and bigram entropy, coverage, LOOK share.
- Pickups, builds, deposits, max cache stock, cache eats, discovery of cache food (any cache eat).
- LOOK-adjusted building: (builds + deposits) / LOOK count, because the pilot showed capacity_control LOOKs
  3-6x more than core_plus_three and LOOK is the leisure action.
- core_only vs the other two, descriptive.
- Per-level gaps with 95% bootstrap CIs.

## Decision rules
- If survival of c+3 or capacity_control falls below 50% at A2 or A3, that level is reported as not leisure and
  the interaction is also rerun on A0-A1 vs A2-A3 as a sensitivity check.
- If the index is at floor or ceiling (cell SD < 0.01) the test is reported as uninformative.
- No changes to outcomes, tests, or seeds after the confirmatory run starts; deviations are listed in the README.
