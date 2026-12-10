# Test 29 - Test 20 (evolution of care) with the new brains (Dec 10, 2026)

**Question.** In Test 19 and Test 28, a parent fed its weak newborn because its kin stake K was set by hand to 0.5. Test 20 asked whether K evolves on its own when it starts at 0 and is inherited with mutation. With the original brain that result was inconclusive: care was established in 5 of 12 populations vs 1 of 12 under drift (Holm 0.93), the non-kin control rose about as much, and the test was badly underpowered. Here I reran Test 20's model with Brain A (an evolved recurrent net) and Brain B (a TD reinforcement learner).

## Plan and timing
- **Plan:** PLAN.md, SHA-256 `034ae8254d26b4edae0cfa2d52fc83acc05529482a19cf275f03725d9bd9e888`.
- **Plan timing:** the plan was first hashed at 5:40:49 AM PT. Seconds later I corrected its written time from "~5:50" to "~5:41" and re-hashed it, still before the run started. `sha256sum -c` is OK, and all code, allocation and model hashes in CODE_HASHES.txt are OK.
- **Main run:** 5:40:53-6:17:17 AM PT (2,184 s, about 36 min on 6 cores).
  - 150 populations x 30 generations x 12 families = 54,000 family trials.
  - Brain B: EVOLVE, NONKIN and DRIFT at 30 replicate populations each; S1 at 12.
  - Brain A: 12 per condition, the original's size.
  - Allocation was fixed in the plan from the pilot timing.
- **Pilot:** seed base 29900; 2 replicates per condition per brain. Nothing was changed after it except adding one logged column (survivors' mean K) for the new secondary.
- **Main seeds:** base 29001, replicates 29001-29030.

## Model
This is Test 20's model, unchanged:
- **Population:** Wright-Fisher, N = 12 adults, 30 generations of 300 steps each, changing world.
- **Inheritance:** K starts at 0; a child's K is |parent K + Normal(0, 0.05)|.
- **Selection:** the survivors are adults and newborns alive at step 300, and the next generation is drawn from them. Nothing rewards helping directly.
- **Families:** each family is Test 28's port of Test 19 with KIN set to the caregiver's gene K.
- **Brains:** controller weights are fixed to the 3 Test 27 individuals per brain, rotating with the family seed (not heritable). Brain B's learning within a life is not inherited.
- **Conditions:**
  - EVOLVE: s = 2/7, adult raises its own child.
  - S1: newborns fully self-regulating.
  - NONKIN: adult raises a random other adult's child.
  - DRIFT: K has no effect.

## Results (pre-registered; Holm over 6 per brain)
| Prediction | Original (Test 20, n=12) | Brain A (n=12) | Brain B (n=30; S1 n=12) |
|---|---|---|---|
| H1 EVOLVE > DRIFT, established | 5/12 vs 1/12, Holm 0.93, not supported | 1/12 vs 1/12, Holm 1, not supported (same answer) | 11/30 vs 2/30, Holm 0.041, **supported** (answer changed) |
| H1 EVOLVE > DRIFT, final K | median 0.234 vs 0.141, Holm 0.93 | 0.136 vs 0.123, Holm 1, not supported (same) | 0.188 vs 0.077, Holm 0.009, **supported** (changed) |
| H2 EVOLVE > S1, established | 5/12 vs 2/12, Holm 1 | 1/12 vs 4/12, Holm 1, not supported (same) | 11/30 vs 4/12, Holm 1, not supported (same) |
| H2 EVOLVE > S1, final K | 0.234 vs 0.123, Holm 1 | 0.136 vs 0.240, Holm 1, not supported (same) | 0.188 vs 0.183, Holm 1, not supported (same) |
| H3 EVOLVE > NONKIN, established | 5/12 vs 3/12, Holm 1 | 1/12 vs 1/12, Holm 1, not supported (same) | 11/30 vs 2/30, Holm 0.041, **supported** (changed) |
| H3 EVOLVE > NONKIN, final K | 0.234 vs 0.140, Holm 1 | 0.136 vs 0.140, Holm 1, not supported (same) | 0.188 vs 0.097, Holm 0.022, **supported** (changed) |

"Care established" means final mean K is at least max(0.20, the 95th percentile of DRIFT's final K): 0.295 for Brain A and 0.227 for Brain B. No population went extinct.

**Secondary (Holm over 4 per brain):**
- Brain B:
  - EVOLVE infant maturation rose from 32.3% in generations 1-5 to 51.1% in generations 26-30 (Holm 3e-5). NONKIN rose only 32.0% → 41.9%, and DRIFT 30.7% → 33.9%.
  - Selection differential, EVOLVE vs DRIFT: Holm 2e-4.
  - NONKIN vs DRIFT: not significant.
  - **S1 vs DRIFT: final K higher, Holm 0.004.** This was not predicted.
- Brain A: nothing significant. EVOLVE maturation went 77.6% → 83.1% (Holm 0.13), and the selection differential had Holm 0.105.

**Does more power change the answer? (descriptive; replicates 0-11 only):**
- At the original's size, Brain B would have found EVOLVE > NONKIN on established care (7/12 vs 0/12, Holm 0.028).
- EVOLVE vs DRIFT would have been only borderline at that size: Holm 0.06-0.08.
- So yes: with 30 replicates, Brain B's evidence that care evolves beyond drift and beyond the non-kin control is clear, whereas the original's 12 replicates were inconclusive.

**Targeting:** 100% of successful gives went to an infant truly below 0.25, and no give failed, in every condition and both brains.

## Exploratory (written after seeing the results; not pre-registered): why S1 rose
In this model a child's gene is |K + noise|, reflected at 0, so every surviving newborn nudges K upward, while surviving adults carry no mutation. Conditions with more surviving newborns therefore drift upward faster even with no selection on K. S1 newborns survive 88-90%, versus about 31-51% in the s = 2/7 conditions.

`code/t29_explore_neutral.py` simulates a neutral population for every replicate. It matches the real survivor counts of adults and newborns in each generation, but K has no effect. It runs 400 times per replicate.

| | Brain A | Brain B |
|---|---|---|
| EVOLVE excess K over matched neutral | -0.004 (p 0.73) | **+0.067 (p 0.0015)** |
| S1 excess | +0.070 (p 0.15) | +0.029 (p 0.38) |
| NONKIN excess | -0.002 (p 0.57) | -0.005 (p 0.45) |
| DRIFT excess | +0.006 (p 0.91) | -0.011 (p 0.07) |

Comparing excess K between conditions for Brain B:
- EVOLVE vs DRIFT: Holm 0.008.
- EVOLVE vs NONKIN: Holm 0.011.
- EVOLVE vs S1: Holm 0.30.

So Brain B's EVOLVE gain is real selection for kin care beyond the mutation-input effect. S1's high K is mostly that artifact plus noise, though EVOLVE vs S1 still can't be separated.

## Interpretation and caveats
**Brain B:** with enough replicates, care evolves when it matters. It rose above drift and above the non-kin control, and the populations' infant survival went up with it.

**Brain A:** care did not evolve. Its infants survive 77% even without help, and parents gave little: 538 gives in total across all EVOLVE populations, against 18,139 in Brain B's EVOLVE populations. So K was nearly neutral for Brain A. Only 12 replicates were run per Brain A condition, so a small effect cannot be excluded.

**Caveats:**
- **H2 (EVOLVE > S1) fails for both brains,** partly because of the model's mutation-input artifact described above. A future test could mutate adults too or use unreflected mutation, but that would change Test 20's model, so it wasn't done here.
- **Threshold:** the "established" threshold is brain-specific, as the rule requires (it's computed from each brain's own DRIFT).
- **Common random numbers:** the conditions share family seeds, and Mann-Whitney treats replicates as independent.

## Files
- **Plan and hashes:** PLAN.md, PLAN.sha256, CODE_HASHES.txt
- **Code (`code/`):**
  - t29_evo.py (model), t29_run.py, t29_alloc.json, t29_analyze.py, t29_chart.py, t29_power.py, t29_timing.py
  - t29_explore_neutral.py (exploratory)
  - unchanged copies: t28_family.py, t27_weloop.py, t26_brains.py, living_loop_t17.py, living_loop_v2.py, self_model.py, statsmodels_free.py
- **Models (`models/`):** A_1-3 and B_1-3, the Test 27 individuals
- **Data (`data/`):** generations_raw.csv, final_populations.csv, run.log
- **Pilot (`pilot/`):** pilot data and pilot results
- **Results (`results/`):** results_table.txt, stats_test29.json, power_analysis.json, exploratory_neutral_matched.txt/.json, test29_evolution_of_care_new_brains_chart.png
- **Rebuild (from `code/`):**
  ```
  ../../tests16-17/venv/bin/python t29_run.py t29_alloc.json 29001 ../data
  ../../tests16-17/venv/bin/python t29_analyze.py
  ../../tests16-17/venv/bin/python t29_chart.py
  ../../tests16-17/venv/bin/python t29_explore_neutral.py
  ```
