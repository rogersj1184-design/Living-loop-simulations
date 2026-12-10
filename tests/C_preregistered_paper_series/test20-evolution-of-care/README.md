# Test 20 - evolution of care (Dec 10, 2026)
Plan saved 1:07:54 AM PT before any run (SHA-256 0949adb6... in PLAN.sha256). Exploratory before the run: a timing
smoke test of 24 families on seeds 9201-9224 (data/smoke_exploratory_timing.log). It projected 37.7 min for 20
replicates, so per the pre-registered rule the main run used 12 replicate populations per condition (not 20).
Main run 1:08-1:43 AM PT, 48 populations x 30 generations x 12 families = 17,280 family trials, 1,903 s logged
(~32 min - over the ~20 min target and the 23 min projection; the box was shared with other busy processes).

## Files
- code/evo_care.py (population model; docstring), run_t20.py, analyze20.py, chart20.py, plus unchanged Test 19/18/16-17
  code (parent_infant.py, weloop.py, living_loop_t17.py, living_loop_v2.py, self_model.py, make_t17_sim.py, statsmodels_free.py)
- data/generations_raw.csv (one row per population x generation), data/final_populations.csv (final K of every
  individual), data/run.log, data/smoke_exploratory_timing.log
- results/results_table.txt, results/stats_test20.json, results/test20_evolution_of_care_chart.png
- Seeds: family seed = (5001 + replicate) * 100000 + generation * 100 + slot; evolution rng [5001 + replicate, 999, condition]

## Results
Established threshold (pre-registered rule) = max(0.20, DRIFT 95th pct 0.251) = 0.251.
- EVOLVE final mean K median 0.234 (mean 0.218); established 5/12 (41.7%, Wilson 19.3-68.0)
- S1 median 0.123; 2/12 (16.7%, 4.7-44.8). NONKIN median 0.140; 3/12 (25.0%, 8.9-53.2). DRIFT median 0.141; 1/12 (8.3%, 1.5-35.4)
- Primary (Holm over 6): EVOLVE vs DRIFT established p=0.155 (Holm 0.93), final K p=0.175 (Holm 0.93); vs S1 and NONKIN all Holm p=1.
  -> Care did NOT evolve detectably beyond drift in this run.
- No extinctions. Infant maturation (pooled): EVOLVE 38.5% -> 51.8% (gens 1-5 vs 26-30; replicate Wilcoxon Holm p=0.013), but NONKIN
  rose the same (39.4% -> 51.7%), DRIFT stayed flat (38.2% -> 40.0%), S1 73-74%. The rise tracks K drifting into the range where
  help triggers (K > ~0.1), not kin selection.
- Targeting: 100% of successful gives went to an infant truly below 0.25 in every condition; no failed gives.
