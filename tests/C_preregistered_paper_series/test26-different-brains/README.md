# Test 26: Different brains (Dec 10, 2026)

**Question.** In Tests 16 and 17, only three of the nine pillars mattered for survival: the closed loop, energy sense and place memory. Was that a real rule about the loop, or a quirk of how the original creature's brain was built?

**What we did.** We kept the same body, world, womb and life, and the same "survivable" changing world. We swapped in two completely new kinds of brain and removed each pillar one at a time. The plan was fixed and hashed before any confirmatory training or trial (PLAN.md, SHA-256 `fbf660c7a0a25418ff5eda6e1c97cc392ff7adbb63457469ad74b95ce8e34946`). There were 9,360 trials on 240 fresh seeds (26101-26340), and the run took about 42 minutes on 6 cores.

## The brains in plain words
- **Original brain:** a hand-written scoring rule plus a learned forecaster.
- **Brain A, evolved recurrent network:** a small neural network with a short inner memory. Nobody wrote its rules; it was bred over 40 generations by survival of the fittest, and its wiring doesn't change during its life.
- **Brain B, reinforcement learner:** it learns by trial and error. It feels good when its body gets better and bad when it gets worse. It practises over 300 lives and keeps learning during each test life.

PILLARS.md shows how each pillar is built and removed in each brain. Removals copy Test 17 exactly; for example, the energy gauge is stuck at 0.88.

## Results (survival to life step 800, n = 240 each; Fisher exact vs the same brain's full loop, Holm over 9)
| Pillar removed | Original (T17) | Brain A evolved RNN | Brain B TD learner |
|---|---|---|---|
| none (full loop) | 34.4% | 57.5% | 51.2% |
| Closed loop | 0.6%, essential | 13.3%, p=7e-24, replicated | 6.2%, p=7e-29, replicated |
| Energy sense | 0%, essential | 48.3%, p=0.38, **not replicated** | 0%, p=8e-46, replicated |
| Place memory | 0%, essential | 15.0%, p=8e-22, replicated | 0%, p=8e-46, replicated |
| Damage sense | no effect | 55.4%, replicated | 47.5%, replicated |
| Prediction | no effect | 57.5%, replicated | 39.6% (raw p=0.013, Holm 0.08), replicated |
| Self-model | no effect | 49.2%, replicated | 60.4%, replicated |
| Feelings | no effect | 56.2%, replicated | 46.7%, replicated |
| Sleep replay | no effect | 51.7%, replicated | 41.2% (raw p=0.035, Holm 0.18), replicated |
| Repair rule | no effect | 58.8%, replicated | 45.0%, replicated |

The p values above are Holm-adjusted unless marked raw. The original REACTIVE forager survived 39/240 (16.2%) on the same seeds.

**Pre-registered prediction:**
- **Brain B:** confirmed. All 9 pillars matched the original pattern.
- **Brain A:** 8 of 9 matched. Energy sense did not replicate.

**Why energy sense didn't matter for Brain A (descriptive, not pre-registered).** Brain A's evolved strategy was to eat almost every time it stood on food, about 190 meals per life compared with about 45 for Brain B. That kept its battery near full (mean 0.87), so it never needed to read its fuel gauge. Its survival without the gauge dropped by 9 points, which was not significant. A brain that never waits until it's hungry doesn't need to feel hunger. Brain B, like the original, waits until it's hungry and then forages, so without the gauge it starved every time (0/240).

**What this means.** The closed loop and place memory were essential under all three brains. That's the strongest evidence so far that they're properties of the loop and not of one design. The six quiet pillars stayed quiet under both new brains, so there was no new effect in the primary tests. Energy sense was essential only for brains whose strategy depends on reading their reserves.

## Secondary: brains that never had the pillar (one individual per pillar; exploratory)
- **Matched the primary results:**
  - Closed loop and place memory: lower in both brains.
  - Brain A without energy sense: no effect.
  - Brain B without energy sense: 0%.
  - All other quiet pillars: no significant effect.
- **One flag: the Brain B learner trained without a self-model survived 0/240.**
  - Its training never got off the ground (0% survival during training), and it never learned to eat (0 meals).
  - It was a single training run, so we can't separate a real self-model effect from one failed run.
  - Treat it as uninterpretable until it's retrained with several independent runs. Brain A evolved without a self-model did fine (64.2%).

## Caveats
- **Brain B's design:** it shares the original's "add up action features" form, but its weights come from reward, not from hand-tuning. Brain A is the most different brain.
- **Shared modules:** both new brains read the same feature table, so the modules for memory, forecast, self-model and feelings are shared between them.
- **Brain A's full-loop survival:** 57.5% in the confirmatory run, inside the 20-60% target; the pilot was 67.5% on 40 seeds.
- **Closed loop and place memory overlap:** removing the closed loop also stops map writing, exactly as in Test 17.
- **Power:** n = 240 gives about 96-98% power for a 20-point drop. Small effects of about 10 points can't be ruled out; Brain B's prediction and replay numbers lean that way but weren't significant.
- **Interruption note:** the orchestrating session was interrupted at about 4:00 AM PT, after the plan was hashed and while training was running. The background run was not affected. It finished all 9,360 trials once, from the frozen plan and code. PLAN.sha256 and CODE_HASHES.txt were both verified with `sha256sum -c` (all OK) before analysis, so nothing was rerun or changed.

## Files
- **Plan and hashes:** PLAN.md, PLAN.sha256, CODE_HASHES.txt, PILLARS.md
- **Code:** `code/` contains:
  - t26_brains.py (brains and pillars), t26_train.py (GA and TD training), t26_run.py (run)
  - t26_analyze.py and t26_chart.py
  - t26_power.py, t26_pilot.py and t26_tuneB_pilot.py, plus unchanged copies of the Test 16-17 simulator
- **Models:** `models/`, with the evolved genomes and learned weights plus training_log.json
- **Data:** data/raw_trials.csv (one row per trial), data/seeds.json and data/run.log
- **Pilot:** `pilot/`, pilot logs (seeds 26001-26040)
- **Results:**
  - results/results_table.txt, results_by_condition.csv and stats_test26.json
  - results/power_analysis.json
  - results/test26_different_brains_heatmap.png
- **Rebuild:**

  ```
  cd code && ../../tests16-17/venv/bin/python t26_run.py all && ../../tests16-17/venv/bin/python t26_analyze.py && ../../tests16-17/venv/bin/python t26_chart.py
  ```
