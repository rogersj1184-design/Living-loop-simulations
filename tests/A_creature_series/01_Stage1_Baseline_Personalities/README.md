# 01 — Stage 1 baseline: do personalities diverge?

**Question.** If three creatures share the same loop but start with different seed priors (curiosity, caution, sociability), do they grow into different styles of living? And does removing the feelings layer change survival?

**Method.** 15 trials (seeds 7, 11, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71). 180-step safe womb (overbuilt predictor, then prune 28→12 hidden units, parent praise on), then an 800-step harder grid (scarcer food, heat, cold, hazards, a wandering companion). Rewards are internal. Scout (0.90, 0.20, 0.25), Guardian (0.20, 0.90, 0.25), Buddy (0.40, 0.40, 0.90), plus Scout with feelings off.

**Results (real numbers, not invented).**

| Creature | Survived | Mean life steps | Unique cells | Mean battery | Mean damage | Time near other |
|---|---|---|---|---|---|---|
| Scout | 13/15 | 699.9 ± 255.3 | 75.9 ± 20.7 | 0.716 | 0.043 | 29.8% |
| Guardian | 13/15 | 699.7 ± 255.8 | 51.4 ± 15.9 | 0.821 | 0.003 | 26.9% |
| Buddy | 11/15 | 599.3 ± 332.9 | 40.1 ± 12.7 | 0.653 | 0.019 | 68.2% |
| Scout (no feelings) | 12/15 | 697.3 ± 243.4 | 69.9 ± 20.6 | 0.755 | 0.042 | 27.9% |

**Verdict.** Personalities diverged the way the dials predicted: Scout explored most, Guardian kept the fullest battery and the least damage, Buddy stayed closest to the companion (and sometimes missed a meal doing it). Feelings removed was not a clear survival gap (13/15 vs 12/15, difference 2.6 steps).

**Chart.** `results_chart.png`. Raw figures: `results_raw.json`.

**Code.** `code/` is a snapshot of the simulator as of the later six-pillar work. The closed-loop path with the self-model turned off still reproduces these full-loop numbers exactly (checked in test 03). The feelings-off row above was run before the self-model existed.
