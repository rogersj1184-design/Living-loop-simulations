# Test 31 design - the leisure world

Credits: James Earl Rogers IV (author, idea); Nori (AI research partner), design, implementation, pilot; Gem, design reviewer.

**Pre-registration.** PLAN.md was written on Dec 14, 2026 at 01:18 PT, after the calibration pilot and before any
confirmatory run. SHA-256 of PLAN.md:
`50b4fe9c6650e7b64fa2ae5ca1d176b955491a21c847d517de88cb90af4c9321`
Unlike Tests 30/30b, this test has a hashed plan. The confirmatory run has NOT been done.

## Why
Tests 1-30b all used survival-pressure worlds. Memory plus the survival loop did all the work, and the "other
three" (self-model, feelings, replay) never beat a matched-memory control. James asked (Dec 14): what if survival
were close to guaranteed, when life gets easier than pure instinct and there is leisure time?

## James's spec
Food is plentiful, but needs stay ON. Creatures must still choose to eat and keep their power (battery) up; if
they forget, they die. Nothing forces any action: free will. Rewards come for building, collecting, and finding
better ways of getting food.

Nori's addition: a curiosity-only arm, where the only extra drive is intrinsic (the forward model's prediction
error), with no outside reward for building. This checks that we have not just swapped one survival score for another.

## Design (details and all numbers in PLAN.md)
- **Abundance dial, 4 levels.** A0 = the survivable world of Tests 5-30 (plus 2 berries). A1 = more food, fewer
  hazards, slow change. A2 = plentiful, static, 1 hazard. A3 = most plentiful, no hazards, fast berry regrowth.
- **Needs always on.** Battery drains with every action; battery, temperature, and damage deaths unchanged.
  Nothing forces eating.
- **Leisure layer.** Berries can be picked up with LOOK (carry up to 3). LOOK on an empty tile while carrying
  builds a cache; LOOK on a cache deposits more (up to 5). EAT at a stocked cache gives a stored berry, worth
  +0.10 battery over a plain eat: a better way of getting food that the creature has to build and stock itself.
  Berries and caches look like food to the senses.
- **Reward modes.** external: TD reward for pickup (+0.3), deposit (+0.3), build (+0.6), cache eat (+0.4).
  curiosity: no leisure rewards; + min(1, 3 x forward-model error).
- **Conditions.** core_only, capacity_control, core_plus_three, exactly as Test 30/30b (same pillars, same
  capacity store, brain B, trained B_1 weights).
- **Measures.** Survival and "forgot" (battery) deaths; share of not-hungry steps; leisure share; action and
  bigram entropy; coverage; pickups, builds, deposits, cache stock; cache eats and discovery of cache food;
  self-care (eat rate while hungry, mean battery) as leisure rises; LOOK share.
- **Primary.** leisure_index (4-part composite, see PLAN). Hypothesis: the core_plus_three - capacity_control gap
  grows with abundance (condition x abundance interaction), external mode. 4-test Holm family.
- **Sample.** 60 seeds per cell x 24 cells = 1,440 trials.

## Calibration pilot (seeds 31001-31004, 4 per cell, 96 trials, 4.3 s wall on 8 cores)
```
level mode cond | surv forgot life | leisure nothungry look | H2 cov | pick build dep cacheEat disc | idx hungryEatRate
A0 curiosity capacity_control | 0.50 0.50 637 | 0.25 0.93 0.24 | 0.72 0.80 | 1.8 1.8 0.0 1.8 1.00 | 0.451 0.37
A0 curiosity core_only | 0.25 0.75 420 | 0.02 0.79 0.02 | 0.75 0.30 | 0.2 0.0 0.0 0.0 0.00 | 0.261 0.12
A0 curiosity core_plus_three | 0.75 0.25 611 | 0.07 0.84 0.06 | 0.79 0.85 | 0.8 0.8 0.0 0.5 0.50 | 0.430 0.20
A0 external capacity_control | 0.75 0.25 724 | 0.38 0.94 0.36 | 0.78 0.90 | 2.2 2.2 0.0 2.2 1.00 | 0.500 0.31
A0 external core_only | 0.00 1.00 457 | 0.02 0.74 0.02 | 0.76 0.45 | 1.0 0.5 0.0 0.5 0.25 | 0.318 0.12
A0 external core_plus_three | 0.50 0.25 574 | 0.08 0.84 0.07 | 0.79 0.85 | 0.5 0.5 0.0 0.5 0.50 | 0.427 0.17
A1 curiosity capacity_control | 1.00 0.00 800 | 0.27 0.99 0.27 | 0.72 0.91 | 4.2 4.2 0.0 4.2 1.00 | 0.541 0.29
A1 curiosity core_only | 0.75 0.25 644 | 0.01 0.89 0.01 | 0.72 0.30 | 1.0 0.5 0.0 0.5 0.25 | 0.269 0.19
A1 curiosity core_plus_three | 1.00 0.00 800 | 0.03 1.00 0.03 | 0.87 1.00 | 1.0 0.8 0.0 0.8 0.75 | 0.490 0.21
A1 external capacity_control | 1.00 0.00 800 | 0.42 1.00 0.42 | 0.75 0.91 | 4.5 3.8 0.8 3.8 1.00 | 0.544 0.25
A1 external core_only | 0.50 0.50 672 | 0.01 0.90 0.01 | 0.73 0.33 | 1.0 0.5 0.0 0.5 0.50 | 0.282 0.14
A1 external core_plus_three | 1.00 0.00 800 | 0.06 1.00 0.06 | 0.89 1.00 | 0.5 0.5 0.0 0.5 0.25 | 0.487 0.38
A2 curiosity capacity_control | 1.00 0.00 800 | 0.28 1.00 0.28 | 0.75 0.95 | 5.0 5.0 0.0 4.8 1.00 | 0.576 0.06
A2 curiosity core_only | 1.00 0.00 800 | 0.01 0.90 0.01 | 0.66 0.21 | 1.0 0.8 0.0 0.8 0.50 | 0.240 0.26
A2 curiosity core_plus_three | 1.00 0.00 800 | 0.04 1.00 0.04 | 0.87 1.00 | 0.8 0.8 0.0 0.5 0.50 | 0.486 0.25
A2 external capacity_control | 1.00 0.00 800 | 0.42 1.00 0.42 | 0.74 0.96 | 3.5 3.5 0.0 3.2 1.00 | 0.532 0.09
A2 external core_only | 1.00 0.00 800 | 0.01 0.87 0.01 | 0.66 0.20 | 1.0 0.8 0.0 0.8 0.50 | 0.240 0.23
A2 external core_plus_three | 1.00 0.00 800 | 0.08 1.00 0.08 | 0.88 1.00 | 1.2 1.2 0.0 1.0 0.75 | 0.504 0.28
A3 curiosity capacity_control | 1.00 0.00 800 | 0.30 1.00 0.30 | 0.74 0.83 | 4.5 4.2 0.2 4.5 0.75 | 0.534 0.12
A3 curiosity core_only | 1.00 0.00 800 | 0.01 0.87 0.01 | 0.59 0.16 | 1.8 1.0 0.0 1.0 0.75 | 0.220 0.24
A3 curiosity core_plus_three | 1.00 0.00 800 | 0.05 1.00 0.05 | 0.87 1.00 | 1.8 1.8 0.0 1.2 0.75 | 0.514 0.33
A3 external capacity_control | 1.00 0.00 800 | 0.45 0.99 0.45 | 0.70 0.76 | 5.8 5.2 0.5 5.8 1.00 | 0.547 0.32
A3 external core_only | 1.00 0.00 800 | 0.01 0.85 0.01 | 0.60 0.20 | 2.8 1.0 0.0 0.8 0.50 | 0.226 0.21
A3 external core_plus_three | 1.00 0.00 800 | 0.07 1.00 0.07 | 0.88 1.00 | 1.0 1.0 0.0 0.5 0.25 | 0.493 0.25
Counter({'survived': 80, 'battery': 15, 'damage': 1})
```
Findings:
- **The dial works.** At A0, capacity_control and core_plus_three survive 50-75% and core_only 0-25%. From A1 up,
  capacity_control and core_plus_three survive 100% (core_only 50-100%), and 87-100% of steps are spent not hungry.
  So A1-A3 are leisure worlds, and needs still bite: 15 of the 16 pilot deaths were battery (forgot-to-eat) deaths, 12 at A0 and 3 core_only deaths at A1; the 16th was a damage death at A0.
- **They neither die off nor sit idle.** From A1 up every creature ate (core_only 8-47 eats per life, core_plus_three 56-79, capacity_control 75-190) and kept moving.
- **Leisure acts happen but are rare.** Builds per life: capacity_control 1.8-5.2, core_plus_three 0.5-1.8,
  core_only 0-1. Deposits almost never happen (0-0.8). Most builders also eat from their cache at least once.
- **LOOK confound.** Building uses LOOK, and capacity_control LOOKs far more (LOOK share about 0.36-0.45 vs
  0.07-0.09 for core_plus_three and 0.01 for core_only). So raw build counts favor capacity_control. PLAN adds a
  LOOK-adjusted building measure as a secondary outcome.
- **Pilot gaps (4 seeds, not evidence).** leisure_index gap (c+3 - cap), external: -0.07, -0.06, -0.03, -0.05
  across A0-A3; curiosity: -0.02, -0.05, -0.09, -0.02. No upward trend. core_plus_three is ahead on coverage
  (up to +0.24 at A3) and bigram entropy (about +0.13), and behind on building.
- **Runtime.** About 0.29 s CPU per trial. Full run: 1,440 trials, about 7 minutes of CPU, about 1-1.5 minutes
  wall with 8 cores.

## Caveats
- The built-in visit-novelty curiosity of TDLinear (weight 0.3) is on in both modes, as in Tests 26-30b.
- core_only never updates its visit counts (memory off), so its novelty features are flat; it is descriptive only.
- Leisure actions share LOOK with inspection, so action mix matters (see LOOK confound).
- Leisure rewards are in TD units, not battery, except the cache-eat bonus, which is real food.

## Planned follow-on: Test 32 society norms
Design sketch only, no code. Put a small group of creatures (for example 6-8) in the A3 leisure world, each with
the Test 31 brain plus a social channel: a creature can give or withhold a reward token to another after seeing
its act. Seed three basic norms as starting reward rules: respect (do not take another creature's food or cache,
or crowd its space), kindness (bring food to a low-energy creature), and cooperation (build or stock a cache
together). Then let each creature's reward rules drift, through inheritance (offspring copy parents with
mutation) or social learning (copy whoever is rewarded most). Run across generations and measure: whether shared,
stable norms emerge (agreement between creatures' reward rules, persistence over generations); whether new norms
appear that were not seeded (clusters of reward rules unlike the three seeds); and whether self, feelings, and
replay matter, by comparing core_plus_three groups with capacity_control groups on norm stability and novelty.
