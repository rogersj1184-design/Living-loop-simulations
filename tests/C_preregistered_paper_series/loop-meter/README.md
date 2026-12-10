# Loop meter: one number for how closed a creature's loop is  (Dec 10, 2026, PT)
Part of "A Loop of Loops" (James Earl Rogers IV). Question: can a single number for how closed a creature's sense-then-act loop is predict whether it lives?
The idea is to treat "alive" as a dial, not a switch.

**Answer: mostly yes. Pre-registered verdict: PARTLY CONFIRMED.**
The Loop Closure Index (LCI) told survivors from non-survivors well on brand-new creatures and loop settings it had never seen (AUC 0.92). It beat every single
part of the loop on its own, and survival takes off at a clear knee around LCI 0.43. It fell just short on one ranking target (0.68 against a 0.70 bar), and its
built-in survival odds were too confident for the best loops. Those two misses are why the verdict is "partly".

## What the number is, in plain words
A creature's loop gets three scores between 0 and 1, and the LCI is the three multiplied together:
1. **Strength**: how much of its safe range the loop keeps free against the world's push. A loop that pushes back hard compared to how hard the world shoves scores near 1.
   One that barely keeps up scores near 0.
2. **Coverage**: whether every part of the body is under the loop. This acts as all-or-nothing: leave even one of the 20 body variables unwatched and the score
   collapses, because that variable drifts out and kills the creature.
3. **Timeliness**: how far the loop is from reacting so late that it overshoots and shakes itself apart. Each delay has a known limit on how hard a loop can push
   and stay steady.

Because it's a product, a loop is only as closed as its weakest part. That matches Test 15: weakness fades survival gradually, while lateness and coverage gaps are cliffs.

All three scores are **measured from behaviour, not read from the settings**. Each creature is put in a calm "test chamber" where nothing can die, and we watch how
its actions follow its own state: how long the lag is, how many body parts it responds to, how strongly and how often it responds. Only the world-push part uses the
creature's real life, from its first 20 moments. Because the test chamber can't kill anything, the measurement can't secretly know who lives.

## How it was tested
- **Simulator:** the Dec 1-2 loop-threshold test (Living Loop Test 15). Rerunning it here reproduced every one of its 268 original runs exactly.
- **Exploratory fitting (allowed to look):** Test 15's single-dial sweeps plus 80 mixed settings, 158,000 creatures. I tried five formula shapes. The simplest
  stable one was frozen (results/lci_frozen.json), along with the exact code hashes (CODE_HASHES_at_freeze.txt).
- **Pre-registered check:** PLAN.md was written and hashed (SHA-256 `bb76c91f660ef0d36da540af2a42d1fc1c4be8200a2323893300aa85b74c5233`) before any
  validation data existed. The check used fresh random worlds and 300 new combinations of strength, firing reliability, lateness and coverage, none of them a
  setting used in fitting. It also included one world harshness (0.045) that the fitting never saw. That's 90,000 creatures, 14.6% of whom survived.

## Results (validation)
| prediction | result | met? |
|---|---|---|
| Predicts survival (AUC >= 0.85) | **0.920** (95% CI 0.892-0.946) | yes |
| Ranks settings by survival (Spearman >= 0.70) | 0.68 (0.62-0.73) | **no, just short** |
| Ranks individual creatures (Spearman >= 0.50) | 0.64 | yes |
| Well calibrated (error <= 0.05, slope 0.8-1.25) | error 0.032, slope **0.72** | **no**: too confident at the top |
| Beats each single part | strength 0.73, coverage 0.74, timeliness 0.49, information flow 0.80, all well below 0.92 | yes |
| Knee where survival takes off | **LCI 0.43 (95% CI 0.39-0.46)**; take-off (10%) at 0.30, 90% of the rise by 0.56 | yes, inside the predicted 0.34-0.54 |

**Dial or switch?** By the rule set in advance it's a "steep dial". The 10-90% rise spans 0.26 LCI units (CI 0.16-0.32), just past the 0.25 line for calling it a
switch. Below about 0.2 nothing survives; between 0.3 and 0.56 survival climbs from about 10% to about 80%. Even the best loops top out around 89%, because luck and
harsh worlds still kill some.

**Controls:** creatures with no loop, creatures replaying another creature's actions, and creatures acting at random all scored exactly 0 and all died. That's the
point of measuring from behaviour: lots of action isn't the same as a closed loop.

**Held-out world (harshness 0.045, never used in fitting):** AUC 0.91, knee 0.43. The meter carried over to a world it hadn't seen.

## Honest caveats
- This is one toy world (Test 15's body-variable model). The LCI hasn't yet been applied to the grid-world creatures of Tests 21-24. That optional check was skipped
  to keep compute down, because it needs step-by-step logging added to a large simulator.
- The formula went through several exploratory versions. The first one measured the loop from the creature's own life, which leaks who died, so it was replaced by
  the test chamber. More flexible shapes fit the fitting data better, but their parameters ran off to extremes, so the simpler one was frozen. All of this happened
  before the plan was hashed and is listed in PLAN.md.
- Timeliness on its own predicts nothing (0.49). It only matters in combination: being late is fatal only for a loop that also pushes hard.
- The ranking miss (0.68) comes mostly from the medium world, where only 2.3% survived, so most settings tie at zero survival.
- The probabilities built into the meter are too optimistic for the best loops (predicted 85%, observed 61%). The ranking is good, but read the exact survival odds loosely.

## Files
PLAN.md, PLAN.sha256, CODE_HASHES_at_freeze.txt · code/ (lm_sim.py simulator; lm_measures.py behaviour measurements; fit_lci.py exploratory fitting;
build_train.py, build_validate.py; analyze.py, run_validation_analysis.py, chart.py; sim15_original_frozen.py) · data/ (train_t15, train_mix, validate,
validate_controls .npz + cell lists) · results/ (loop_meter_chart.png, results_table.md, validation_results.json, validation_scores.npz, lci_frozen.json,
explore_*.json, train_metrics_EXPLORATORY.json, t15_reproduction_check.txt) · loop_meter_code_and_data.tar.gz.
Rerun: `cd code && python build_train.py && python fit_lci.py M_max && python build_validate.py && python run_validation_analysis.py && python chart.py`
(numpy, scipy, matplotlib; about 20 minutes of CPU in total).
