# Tests 16-17 (Dec 10, 2026) - bigger rerun + single-pillar ablations

Run 2026-12-10 ~12:05 AM PT. 2,580 trials, 103 s on 6 cores. Plan fixed before running: PLAN.md (SHA-256 in PLAN.sha256).

## Files
- PLAN.md / PLAN.sha256 - conditions, seeds, tests and the essential/helps rule, written before the runs
- code/living_loop_v2.py, self_model.py, baselines.py, run_study2.py - frozen Study 2 code (unchanged copies)
- code/make_t17_sim.py -> code/living_loop_t17.py - Study 2 simulator + 5 off-switches (asserted text edits)
- code/check_repro.py - with all switches on, re-ran 240 Study 2 trials: 0 mismatches
- code/run_t16_t17.py, analyze.py, statsmodels_free.py (Wilson CI + Holm), chart.py
- data/seeds.json (seeds 2001-2060, conditions), data/raw_trials.csv (one row per trial), data/run.log
- results/results_table.txt, results_by_condition.csv, stats_tests16_17.json, tests16-17_survival_chart.png
- Rebuild: uv venv venv && uv pip install --python venv/bin/python numpy scipy matplotlib;
  cd code && ../venv/bin/python run_t16_t17.py && ../venv/bin/python analyze.py && ../venv/bin/python chart.py

## Headline numbers (survival to life step 800; Wilson 95% CI; two-sided Fisher, Holm)
Test 16 (fresh seeds, replicates Study 2):
- Changing world: full loop 62/180 (34.4%, 27.9-41.6) vs open loop 1/180 (0.6%, 0.1-3.1), p=3e-20 (Holm 2e-19)
- Static world: full 161/180 (89.4%, 84.1-93.1) vs open 25/180 (13.9%, 9.6-19.7), p=1e-51
- Reactive baseline: 6/60 changing (10%, 4.7-20.1; full beats it p=2e-4), 40/60 static (66.7%, 54.1-77.3; p=2e-4)
- Random baseline: 0/60 in both worlds
- Feelings off 67/180, self-model off 65/180 vs full 62/180 (Holm p=1). Buddy: full 21/60 vs no-feelings 16/60
  (p=0.43) and no-self-model 22/60 (p=1): the pilot's 9/15 vs 5/15 hint did not replicate.
Test 17 (one pillar removed, changing world, 180 each; full 62/180, reactive 6/60):
- ESSENTIAL (0-1/180, below even the reactive baseline): body gauges off 0, energy gauge off 0, place memory off 0,
  loop opened 1
- NO DETECTABLE EFFECT: damage gauge off 65, prediction unused 70, self-model off 65, feelings off 67,
  sleep replay off 60, repair rule off 74 (all Holm p=1 vs full)
- No pillar fell in the HELPS class. "Slow bounded drift" has no counterpart in this creature's code, so it was not run.
