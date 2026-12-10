# Test 18 - the we-loop (Dec 10, 2026)
Plan fixed before running: PLAN.md (SHA-256 b61f1dba... in PLAN.sha256). Main run 12:13-12:18 AM PT. (Note: PLAN.md says "written ~12:20 AM"; the file was actually saved at 12:12 AM PT, before any run - the estimate in the text was wrong and is left as-is to keep the hash.)
2,520 pair trials (7 conditions x 3 temperaments x 60 seeds x 2 worlds), 317 s on 6 cores.
Exploratory before the run: one crash/sanity smoke test on seed 9001 (data/smoke_exploratory_seed9001.log); nothing changed after it.

## Files
- code/weloop.py (the coupling; full description in its docstring), run_t18.py, analyze18.py, chart18.py,
  living_loop_t17.py + living_loop_v2.py + self_model.py + make_t17_sim.py (unchanged simulator from Tests 16-17), statsmodels_free.py
- data/seeds.json (seeds 3001-3060, rng scheme, constants), data/raw_pairs.csv (one row per pair trial), data/run.log
- results/results_table.txt, results/stats_test18.json, results/test18_weloop_chart.png
- Rebuild: cd code && ../venv/bin/python run_t18.py && ../venv/bin/python analyze18.py && ../venv/bin/python chart18.py
  (venv: numpy 2.5.5, scipy 1.18.1, matplotlib; see Tests 16-17 README)

## Results (changing world = primary; pair survival = both alive at step 800; Wilson 95% CI; Fisher, Holm over 6)
- Two-way we-loop 56/180 (31.1%, 24.8-38.2) vs uncoupled solo pair 36/180 (20.0%, 14.8-26.4): p=0.021, Holm p=0.13 -> NOT significant
- One-way 50/180 (27.8%) vs solo: p=0.11, Holm 0.54. Includer A 77/180 vs non-includer B 69/180, p=0.45
- Two-way vs scrambled sense 61/180 (33.9%) and delayed sense 59/180 (32.8%): p=0.65 / 0.82 -> the controls did as well
- Self-model: two-way 56/180 vs two-way self-model off 57/180 (p=1); solo 36 vs solo self-model off 42 (p=0.52);
  interaction +2.8 pts, 95% CI [-6.7, +12.2] -> self-model still does not matter
- Static world: two-way 149/180 (82.8%) vs solo 131/180 (72.8%), p=0.031, Holm 0.19; scrambled/delayed/no-self all 149/180
- Helping: 14/180 two-way pairs had >=1 energy give (19 gives); all 19 went to a partner truly below 0.25, and 51/53 help-moves
  really closed distance. Scrambled sense: 88/180 pairs "gave", but 151 failed and only 1 of 162 delivered gives hit a needy
  partner. Delayed: 18 gives, 0 to a needy partner, 13 failed. Helping was too rare to move survival.
- Most of the coupling's (non-significant) lift goes with the automatic shared place-memory channel, which is identical in the
  scrambled and delayed controls: about 600 meals per condition came from partner-sourced map knowledge.
