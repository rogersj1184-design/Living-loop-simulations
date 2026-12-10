# Test 21 — The building (niche-construction) world  (run Dec 10, 2026, PT)

**Plan:** PLAN.md, SHA-256 `dfa3fc0b7951dfbb92e0b209e21549ce461d42ec6d9d15b8b2258c424f823cd9` (hashed before the main run; unchanged).
**Run:** 2,220 trials (12 conditions × 60 seeds × 3 temperaments + REACTIVE × 60), seeds 6001-6060, 121 s on 6 workers. Full 60 seeds; no scaling needed.
**Exploratory (labelled, not analysed):** smoke run seeds 9901-9902 (timing only); `diag_foresight_EXPLORATORY.py` (after the main analysis, logging only).

## Result in one line
The pillars still don't matter. In a world where creatures can build shelters that pay off later, none of the six
"quiet" pillars (self-model, prediction, feelings, damage sense, sleep replay, repair) changed survival or thriving,
and being able to build did not help the full loop either. The essentials (closed loop, place memory, energy sense) stayed essential.

## Key numbers (pooled over temperaments, n = 180; Wilson 95% CI)
| condition | survived | thriving | builds/life (mean) | % life on shelter |
|---|---|---|---|---|
| FULL | 41.7% [34.7-49.0] | 52.2% [45.0-59.4] | 20.7 | 5.4% |
| no self-model | 42.8% [35.8-50.1] | 60.0% [52.7-66.9] | 29.2 | 8.5% |
| prediction unused | 41.7% [34.7-49.0] | 53.3% [46.1-60.5] | 23.2 | 5.3% |
| no feelings | 35.0% [28.4-42.2] | 52.8% [45.5-59.9] | 19.9 | 5.7% |
| no damage sense | 35.0% [28.4-42.2] | 42.8% [35.8-50.1] | 20.1 | 5.6% |
| no sleep replay | 40.6% [33.7-47.9] | 55.0% [47.7-62.1] | 21.7 | 6.3% |
| no repair rule | 40.0% [33.1-47.3] | 50.0% [42.8-57.2] | 21.6 | 5.9% |
| FULL, building impossible | 41.1% [34.2-48.4] | 53.3% [46.1-60.5] | 0 | 0% |
| OPEN loop | 0.6% [0.1-3.1] | 4.4% | 5.9 | 5.0% |
| no place memory | 0.0% [0.0-2.1] | 0.6% | 3.0 | 1.3% |
| no energy sense | 0.0% [0.0-2.1] | 0.6% | 5.4 | 4.9% |
| no body sense | 0.0% [0.0-2.1] | 0.6% | 5.8 | 4.9% |
| REACTIVE (n=60) | 21.7% [13.1-33.6] | 45.0% [33.1-57.5] | 0 | 0% |

Primary family (14 Fisher tests, Holm): every Holm-adjusted p = 1 (smallest raw p = 0.091, thriving, FULL vs no damage sense).
Secondary (13 tests): only difference = no-self-model creatures BUILD more than full ones (29.2 vs 20.7, Holm p = 0.0001); comfort no different.
Reference: OPEN, no memory, no energy sense, no body sense, REACTIVE all survive worse than FULL (Holm p ≤ 0.005).
Test 17 tie-back: FULL in the no-build world 41.1% vs Test 17 FULL 34.4% (different seeds; CIs overlap).

## Why (mechanism)
Creatures did build (median 19 BUILD acts per life) and did spend ~5% of life on shelters, meeting the pre-registered
"building used" bar. But building was not driven by foresight: "prediction unused" creatures, whose foresight term is
zero by construction, built just as much. The exploratory diagnostic shows why: the predictor never learned a reliable
shelter benefit — its forecast gain was positive on only 40% of steps and slightly negative on average. Building came from
ordinary action noise, and the payoff was too small and too local (food moves every 200 steps) to change outcomes.

## Honest limits
- One structure type (shelter), one set of physics constants, fixed in advance. A richer or larger payoff (food caches,
  paths, longer lives) could behave differently. That would be a new pre-registered test, not tuning of this one.
- The self-model was deliberately not wired into building value (would have been hand-designing its conclusion).
- The foresight term relies on a one-step predictor; a creature with genuine multi-step rollouts was not tested.
- Builds vs comfort correlation inside FULL (rho 0.87) is confounded by lifespan (longer life = more builds); not evidence.

## Files
code/make_t21_sim.py (all simulator edits) · code/living_loop_t21.py · code/run_t21.py · code/analyze21.py · code/chart21.py ·
code/diag_foresight_EXPLORATORY.py · data/raw_trials.csv · data/seeds.json · data/smoke_EXPLORATORY.csv ·
results/results_table.txt · results/stats_test21.json · results/diag_foresight_EXPLORATORY.json ·
results/test21_building_world_chart.png · test21_code_and_data.tar.gz
