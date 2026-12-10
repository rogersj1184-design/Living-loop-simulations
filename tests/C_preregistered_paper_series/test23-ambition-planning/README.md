# Test 23 — Ambition and committed planning  (run Dec 10, 2026, PT)

**Plan:** PLAN.md, SHA-256 `2dfa67ae2d71bf8ff518881f81562d68a81e3f50e9ab7c9a72a27b1d5b23647f`, hashed before the main run, verified unchanged.
**Run:** 2,400 trials (13 conditions × 60 seeds × 3 temperaments + REACTIVE × 60), seeds 8001-8060, life 800 steps; 174 s on 6 workers
(full 60 seeds, no scale-down). **Exploratory (labelled, not analysed):** smoke run seeds 9971-9972 and single-seed mechanism checks on 9971-9972 while coding.

## What changed vs Test 22
1. **Ambition:** the comfort signal's battery term is now u(E) = (1 − e^(−E/0.35)) / (1 − e^(−1/0.35)), E = battery + 0.5 × banked energy
   (capped at 1.5). Concave, never flat: surplus above 0.45 and banked reserves have real value, with diminishing returns.
2. **Committed plans:** every 10 steps the planner picks the best positive-value plan (build shelter/path at one of the 6 cells it expects
   to use most; bank surplus at a remembered food site; withdraw from a store), walks there, and executes it until done or a re-plan
   trigger (energy emergency, hazard, timeout, unreachable, site gone, value collapse). No per-step bonus.
3. Life back to 800 steps (pre-registered; 1,200 had left only 9-19% survivors).

## Result in one line
The committed planner clearly changed what creatures DID — about twice as much investment, five times as much time sheltered, more energy
banked — but none of that turned into significantly better survival or thriving. No pillar ablation reached significance. The closest was the
self-model: creatures without a projected self survived less (16.1% vs 26.7%, raw p = 0.020), but it does not survive Holm correction (0.24).

## Key numbers (n = 180, Wilson 95% CI)
| condition | survived | thriving | invest acts/life | % life on shelter | mean banked |
|---|---|---|---|---|---|
| FULL (ambition + planner) | 26.7% [20.7-33.6] | 36.7% [30.0-43.9] | 74 | 16.1% | 1.47 |
| planner off | 23.3% [17.8-30.0] | 29.4% [23.3-36.5] | 37 | 3.2% | 0.85 |
| no projected self | 16.1% [11.5-22.2] | 35.0% [28.4-42.2] | 69 | 18.9% | 1.39 |
| no feelings | 20.6% [15.3-27.0] | 30.0% [23.8-37.1] | 65 | 17.4% | 1.30 |
| no damage sense | 21.1% [15.8-27.6] | 31.7% [25.3-38.8] | 62 | 10.1% | 1.48 |
| no ambition (Test 22 utility, planner kept) | 26.1% [20.2-33.0] | 34.4% [27.9-41.6] | 84 | 20.1% | 0.57 |
| ambition, building impossible | 30.0% [23.8-37.1] | 41.1% [34.2-48.4] | 0 | 0% | 0 |
| reactive (n=60) | 15.0% [8.1-26.1] | 38.3% [27.1-51.0] | 0 | 0% | 0 |
| open loop / no memory / no energy sense | 0-0.6% | 0-1.1% | — | — | — |
| horizon 10 / 50 / 100 / 200 | 24.4 / 27.2 / 26.7 / 27.8% | 40.0 / 36.1 / 36.7 / 38.3% | 63-78 | | |

Primary (12 Fisher, Holm): smallest Holm p = 0.24 (survival, no projected self). Every ablation is numerically below FULL on both
survival and thriving except building-impossible (above FULL) — a consistent but non-significant pattern.
Secondary: planner off invests far less (Holm p = 2e-11) and banks less (Holm p = 3e-6) — the planner works as a behaviour; comfort
fraction does not differ for any ablation. Horizon trend: p = 0.48 (survival), 0.66 (thriving) — flat. Full loop plans ~13 times per life
and finishes ~11; abandonments are almost all energy emergencies (~1.2 per life).

## Why (descriptive)
Planners built and banked a lot, but only ~15% of banked energy was ever withdrawn, and the world with nothing to build did as well or better.
The investments are real but their payoff in this world is small relative to their cost in time and energy.

## Honest limits
- One utility form and one set of plan types/constants, fixed in advance.
- Survival in all building-world conditions (~16-30%) is lower than Test 21's full loop (42%, different seeds and world); this run
  does not isolate why (larger action set, ambition's effect on feelings, and stores are all candidates).
- The self-model signal (raw p = 0.02 on survival) is the only candidate worth a confirmatory test; as pre-registered it is NOT significant.

## Files
code/make_t23_sim.py · code/living_loop_t23.py (generated) · code/living_loop_t22.py, self_model_t22.py (inputs) · code/run_t23.py ·
code/analyze23.py · code/chart23.py · data/raw_trials.csv · data/seeds.json · data/smoke_EXPLORATORY.csv · data/main_run.log ·
results/results_table.txt · results/stats_test23.json · results/test23_ambition_planning_chart.png · test23_code_and_data.tar.gz
