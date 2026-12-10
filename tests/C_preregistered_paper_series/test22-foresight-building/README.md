# Test 22 — Foresight building world  (run Dec 10, 2026, PT)

**Plan:** PLAN.md, SHA-256 `28d70ab3a28228b10582b64ae78dc15816591959c5d5a3336345d17206b0fb87`, hashed before the main run, verified unchanged.
**Run:** 2,400 trials (13 conditions × 60 seeds × 3 temperaments + REACTIVE × 60), seeds 7001-7060, life 1,200 steps; 266 s on 6 workers
(full 60 seeds, no scale-down). A first launch was killed when the box restarted mid-run; it was re-run unchanged from the same code and seeds.
**Exploratory (labelled, not analysed):** smoke run seeds 9951-9952 (timing/crash only); diag_planner_EXPLORATORY.py (after the main analysis, logging only).

## Result in one line
Giving the loop a genuine 100-step planner and a projected self did not help. Neither planner-off nor self-model-off did worse than the
full loop, the planning horizon (1 to 200 steps) made no difference, and the world with building possible was slightly WORSE than the
same loop with building impossible. The essentials (closed loop, memory, energy sense) remained essential.

## Key numbers (n = 180, Wilson 95% CI)
| condition | survived | thriving | invest acts/life | % banked energy withdrawn |
|---|---|---|---|---|
| FULL (planner H=100) | 9.4% [6.0-14.6] | 23.3% [17.8-30.0] | 43 | 20% |
| planner off | 13.3% [9.1-19.1] | 22.8% [17.3-29.4] | 48 | 22% |
| no projected self | 11.7% [7.8-17.2] | 16.1% [11.5-22.2] | 45 | 26% |
| no feelings | 11.1% [7.3-16.5] | 22.2% [16.8-28.8] | 38 | 22% |
| no damage sense | 9.4% [6.0-14.6] | 18.3% [13.4-24.6] | 40 | 20% |
| FULL, building impossible | 18.9% [13.8-25.2] | 30.6% [24.3-37.6] | 0 | — |
| reactive (n=60) | 8.3% [3.6-18.1] | 30.0% [19.9-42.5] | 0 | — |
| open loop / no memory / no energy sense | 0% | 0% | 7-8 | — |
| horizon 1 / 10 / 50 / 100 / 200 | 11.1 / 10.0 / 10.0 / 9.4 / 11.7% | 22.2 / 21.1 / 18.9 / 23.3 / 21.7% | 40-43 | — |

Primary (10 Fisher tests, Holm): all Holm p ≥ 0.15. Closest: FULL vs building-impossible survival, raw p = 0.015 (Holm 0.15) — in the
direction AGAINST building. Secondary: building-impossible has higher comfort than FULL (Holm p = 0.025); planner/self-model don't change
how much creatures invest or bank. Horizon trend p = 0.93 (survival), 0.95 (thriving): flat — no dial, no cliff.

## Why (exploratory diagnostic)
The planner did compute positive values (shelter and path positive on ~70-76% of steps), but small: its added score was above 0.1 on only
1-3% of steps for shelter/path and ~14% for deposit, against a softmax temperature of 0.12-0.35. So investing was driven mostly by ordinary
action noise (planner-off creatures invest as much), creatures recovered only ~20% of the energy they banked, and the energy spent on
building and banking was a net cost — which is why the no-building world did slightly better.

## Honest limits
- Planner values are in the creature's own viability units, whose battery term saturates at 0.45 — so energy above that has no value
  to it. A creature that valued surplus (or the thriving line at 0.5) might plan differently. Changing that would be a new pre-registered test.
- The planner was added onto the existing softmax scorer, not given control; "planning" competes with noise rather than choosing plans.
- The world model is a learned place-transition matrix; structure rules were given. One set of constants, fixed in advance.
- Longer life (1,200 steps) lowered survival for everyone (~9-19% vs ~41% at 800 steps in Test 21), so survival tests have less power.

## Files
code/make_t22_sim.py (all edits) · code/living_loop_t22.py · code/self_model_t22.py · code/run_t22.py · code/analyze22.py · code/chart22.py ·
code/diag_planner_EXPLORATORY.py · data/raw_trials.csv · data/seeds.json · data/smoke_EXPLORATORY.csv · data/main_run.log ·
results/results_table.txt · results/stats_test22.json · results/diag_planner_EXPLORATORY.json · results/test22_foresight_building_chart.png ·
test22_code_and_data.tar.gz
