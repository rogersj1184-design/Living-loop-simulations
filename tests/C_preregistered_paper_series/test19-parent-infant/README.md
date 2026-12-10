# Test 19 - parent-infant ("staircase") loop (Dec 10, 2026)
Plan saved 12:39:58 AM PT, before any trial (SHA-256 0959a4fa... in PLAN.sha256). Exploratory before the run: one
crash/sanity smoke test on seed 9101 (data/smoke_exploratory_seed9101.log); nothing changed after it.
Main run ~12:41-12:48 AM PT: 5,400 family trials, 425 s on 6 cores. Changing ("survivable") world only.

## Files
- code/parent_infant.py (infant impairment, parent help rule, explicit KIN assumption - see docstring), run_t19.py,
  analyze19.py, chart19.py, fits_common.py (Tests 15-17 curve fits), weloop.py (Test 18), living_loop_t17.py,
  living_loop_v2.py, self_model.py, make_t17_sim.py, statsmodels_free.py
- data/seeds.json, data/raw_families.csv (one row per family trial), data/run.log
- results/results_table.txt, results/stats_test19.json, results/test19_parent_infant_chart.png
- Rebuild: cd code && ../venv/bin/python run_t19.py && ../venv/bin/python analyze19.py && ../venv/bin/python chart19.py

## Results (infant alive at maturity = life step 300; Wilson 95% CI; Fisher, Holm)
Primary (s = 2/7): kin-coupled parent 113/180 (62.8%, 55.5-69.5) vs alone 37/180 (20.6%), Holm p=2e-15; vs uncoupled
parent 45/180 (25.0%), Holm p=3e-12; vs no kin stake 60/180 (33.3%), Holm p=1e-7; vs scrambled sense 66/180 (36.7%),
Holm p=3e-6; vs delayed sense 57/180 (31.7%), Holm p=2e-8; vs parent self-model off 107/180 (59.4%), Holm p=0.76;
uncoupled vs alone p=0.38 (Holm 0.76).
s = 0: kin 86/180 (47.8%) vs alone 12/180 (6.7%); uncoupled 28/180, no-kin 29, scrambled 30, delayed 31, self-model off 87.
Parent cost: parent alive at 800, kin vs uncoupled 63 vs 62 (s=0), 82 vs 69 (s=2/7), Holm p=1 / 0.4; mean energy given per
family 0.44 (s=0) falling to 0.035 (s=1). Targeting (live sense): every successful give went to an infant below 0.25
(789/789 at s=0), no failed gives, 1,343/1,348 help-moves closed distance. Scrambled: 137 of 141 attempts at s=0 failed
(only 3 needy hits); delayed: 496 failed, 1 needy hit.
Dial sweep (8 levels): alone 6.7 -> 16.1 -> 20.6 -> 27.2 -> 43.3 -> 57.2 -> 64.4 -> 65.0%; with kin parent 47.8 -> 53.3 ->
62.8 -> 62.8 -> 67.8 -> 67.8 -> 67.8 -> 71.1%. Both SMOOTH (dial): logistic no better than linear (BIC diff 1.5 and 0.0),
widths 0.86 [0.43-1.95] and 0.97; a step model is far worse than linear for the alone curve (BIC 51 worse).
Parent benefit shrinks smoothly from +41 points (s=0) to ~+3-6 points (s >= 6/7).
Maturation speed (s = 2/7): M=150 kin 77.2% vs alone 50.0%; M=300 62.8 vs 20.6; M=600 34.4 vs 6.1.
