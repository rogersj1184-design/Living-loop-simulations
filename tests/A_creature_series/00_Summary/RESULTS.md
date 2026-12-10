# Living Loop — Stage 1 results

These numbers came from the runs that wrote this file. They were not invented.

Protocol throughout: **180-step gestation** in a safe womb, then an 
**800-step harder world**. Every design was run on **15 trials** 
(seeds 7, 11, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71).

## 1. Earlier test: feelings removed (before Pillar 3)

Same protocol, previous Stage 1 run, Scout only. Those numbers were not invented.

| Creature | Survived | Mean life steps | Mean unique cells | Mean battery | Mean damage |
|---|---|---|---|---|---|
| Scout | 13/15 | 699.9 ± 255.3 | 75.9 ± 20.7 | 0.716 | 0.043 |
| Scout (no feelings) | 12/15 | 697.3 ± 243.4 | 69.9 ± 20.6 | 0.755 | 0.042 |

Difference: **2.6** steps. Not a clear survival benefit from the feelings layer alone.

## 2. Open-loop ablation (before Pillar 3 was added)

The creature still sensed and acted with the same seed priors. The loop was opened 
at UPDATE: no predictor learning, no sleep replay into weights, no world-model update. 
A second variant used **scripted (random legal) actions** while the models still ran.

The three scripted-act rows are identical: the random policy ignores personality dials, 
and the same seeds were used, so the worlds and action sequences match.

| Creature | Survived | Mean life steps | Mean unique cells | Mean battery | Mean damage |
|---|---|---|---|---|---|
| Scout | 13/15 | 699.9 ± 255.3 | 75.9 ± 20.7 | 0.716 | 0.043 |
| Guardian | 13/15 | 699.7 ± 255.8 | 51.4 ± 15.9 | 0.821 | 0.003 |
| Buddy | 11/15 | 599.3 ± 332.9 | 40.1 ± 12.7 | 0.653 | 0.019 |
| Scout (open loop) | 2/15 | 231.5 ± 243.9 | 29.7 ± 11.5 | 0.623 | 0.016 |
| Guardian (open loop) | 2/15 | 254.5 ± 268.3 | 27.4 ± 14.0 | 0.634 | 0.000 |
| Buddy (open loop) | 3/15 | 289.0 ± 312.3 | 27.0 ± 10.0 | 0.588 | 0.004 |
| Scout (scripted act) | 0/15 | 59.5 ± 8.9 | 14.9 ± 4.0 | 0.433 | 0.155 |
| Guardian (scripted act) | 0/15 | 59.5 ± 8.9 | 14.9 ± 4.0 | 0.433 | 0.155 |
| Buddy (scripted act) | 0/15 | 59.5 ± 8.9 | 14.9 ± 4.0 | 0.433 | 0.155 |

- **Scout:** full 13/15 survived, 699.9 ± 255.3 steps. Open loop: 2/15, 231.5 ± 243.9 (difference **468.3**). Scripted act: 0/15, 59.5 ± 8.9 (difference **640.3**).
- **Guardian:** full 13/15 survived, 699.7 ± 255.8 steps. Open loop: 2/15, 254.5 ± 268.3 (difference **445.1**). Scripted act: 0/15, 59.5 ± 8.9 (difference **640.1**).
- **Buddy:** full 11/15 survived, 599.3 ± 332.9 steps. Open loop: 3/15, 289.0 ± 312.3 (difference **310.3**). Scripted act: 0/15, 59.5 ± 8.9 (difference **539.7**).

The gaps are **clear** for every personality. Opening the loop at UPDATE, or scripting actions while the models still run, both produced a qualitative drop in self-maintenance, which is what the thesis predicts.

Chart: `openloop_chart.png`

## 3. Six-pillar test (Pillar 3 self-model added)

A small self-model module now learns this body's capabilities (range per charge, 
heat tolerance, move success) and a sense of agency (it predicts the consequences 
of its own actions and tags a match as "self," a mismatch as "world"). Those 
summaries can bias what it does next. The full loop now runs all six pillars.

Each personality was run four ways: **full loop**, **open loop** (no UPDATE, 
including no self-model update), **feelings removed**, and **self-model removed**.

| Creature | Survived | Mean life steps | Mean unique cells | Mean battery | Mean damage | Self-agency |
|---|---|---|---|---|---|---|
| Scout | 12/15 | 649.8 ± 300.4 | 70.3 ± 24.2 | 0.680 | 0.062 | 0.980 |
| Scout (open loop) | 2/15 | 231.5 ± 243.9 | 29.7 ± 11.5 | 0.623 | 0.016 | n/a |
| Scout (no feelings) | 12/15 | 650.1 ± 299.9 | 67.5 ± 24.5 | 0.706 | 0.068 | 0.981 |
| Scout (no self-model) | 13/15 | 699.9 ± 255.3 | 75.9 ± 20.7 | 0.716 | 0.043 | n/a |
| Guardian | 10/15 | 578.3 ± 330.0 | 50.5 ± 18.2 | 0.749 | 0.005 | 0.990 |
| Guardian (open loop) | 2/15 | 254.5 ± 268.3 | 27.4 ± 14.0 | 0.634 | 0.000 | n/a |
| Guardian (no feelings) | 11/15 | 598.9 ± 333.5 | 45.5 ± 14.9 | 0.770 | 0.005 | 0.993 |
| Guardian (no self-model) | 13/15 | 699.7 ± 255.8 | 51.4 ± 15.9 | 0.821 | 0.003 | n/a |
| Buddy | 12/15 | 649.1 ± 301.7 | 42.6 ± 14.8 | 0.657 | 0.027 | 0.979 |
| Buddy (open loop) | 3/15 | 289.0 ± 312.3 | 27.0 ± 10.0 | 0.588 | 0.004 | n/a |
| Buddy (no feelings) | 12/15 | 649.4 ± 301.2 | 41.1 ± 11.8 | 0.661 | 0.025 | 0.982 |
| Buddy (no self-model) | 11/15 | 599.3 ± 332.9 | 40.1 ± 12.7 | 0.653 | 0.019 | n/a |

Self-agency is the share of changes the self-model tagged as self-caused. 
It is n/a when the self-model was off or the loop was open (no update).

### Comparisons

- **Scout full loop:** 12/15 survived, 649.8 ± 300.4 steps, battery 0.680, damage 0.062, 70.3 cells, self-agency 0.980.
  vs open loop: 2/15, 231.5 ± 243.9 (difference **418.3** steps) — gap is clear.
  vs feelings removed: 12/15, 650.1 ± 299.9 (difference **-0.3** steps) — gap is not clear.
  vs self-model removed: 13/15, 699.9 ± 255.3 (difference **-50.1** steps) — gap is not clear.
  Deaths — full: survived, survived, survived, survived, battery, survived, survived, battery, battery, survived, survived, survived, survived, survived, survived.
  Deaths — open: battery, battery, battery, battery, survived, battery, battery, survived, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no feelings: survived, survived, survived, survived, battery, survived, survived, battery, battery, survived, survived, survived, survived, survived, survived.
  Deaths — no self-model: survived, survived, survived, survived, battery, survived, survived, survived, battery, survived, survived, survived, survived, survived, survived.
- **Guardian full loop:** 10/15 survived, 578.3 ± 330.0 steps, battery 0.749, damage 0.005, 50.5 cells, self-agency 0.990.
  vs open loop: 2/15, 254.5 ± 268.3 (difference **323.7** steps) — gap is clear.
  vs feelings removed: 11/15, 598.9 ± 333.5 (difference **-20.6** steps) — gap is not clear.
  vs self-model removed: 13/15, 699.7 ± 255.8 (difference **-121.4** steps) — gap is not clear.
  Deaths — full: survived, survived, battery, survived, battery, battery, survived, battery, battery, survived, survived, survived, survived, survived, survived.
  Deaths — open: battery, battery, temperature, battery, survived, battery, battery, survived, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no feelings: battery, survived, survived, battery, battery, survived, survived, battery, survived, survived, survived, survived, survived, survived, survived.
  Deaths — no self-model: survived, survived, survived, survived, survived, survived, survived, survived, survived, survived, battery, survived, survived, survived, battery.
- **Buddy full loop:** 12/15 survived, 649.1 ± 301.7 steps, battery 0.657, damage 0.027, 42.6 cells, self-agency 0.979.
  vs open loop: 3/15, 289.0 ± 312.3 (difference **360.1** steps) — gap is clear.
  vs feelings removed: 12/15, 649.4 ± 301.2 (difference **-0.3** steps) — gap is not clear.
  vs self-model removed: 11/15, 599.3 ± 332.9 (difference **49.9** steps) — gap is not clear.
  Deaths — full: battery, survived, survived, survived, survived, survived, survived, survived, battery, survived, survived, survived, battery, survived, survived.
  Deaths — open: battery, survived, survived, battery, survived, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no feelings: survived, survived, survived, battery, survived, survived, survived, survived, battery, survived, survived, survived, battery, survived, survived.
  Deaths — no self-model: survived, survived, survived, battery, survived, survived, survived, survived, battery, survived, survived, survived, battery, battery, survived.

On this six-pillar run, the open-loop gap was clear for 3 of 3 personalities, the feelings-removed gap for 0 of 3, and the self-model-removed gap for 0 of 3. The thesis says cutting a pillar, or opening the loop, should change self-maintenance in a qualitative way, not just a slight score difference.

Feelings removed stayed within a step or two of the full loop for Scout and Buddy, so that pillar still is not carrying survival in this 2D world. Removing the self-model did not hurt survival either: Scout and Guardian actually lasted longer without it (Scout 13/15 and 699.9 steps vs 12/15 and 649.8; Guardian 13/15 and 699.7 vs 10/15 and 578.3). Buddy was a little better with the self-model (12/15 and 649.1 vs 11/15 and 599.3), but not enough to call the gap clear. Self-agency was very high (about 0.98), which means almost every change was tagged "I did that" — in a simple grid, the body is easy to predict, so the agency signal had little surprise to work with. The self-model is in the loop and learning, but in this world it is not yet the difference between living and dying.

Where a gap is not clear, that prediction is not supported for that pillar at this scale.

Chart: `sixpillar_chart.png`

## 4. Harsh world (test 04)

See `04_HarshWorld_Relearn_Agency/README.md` for the full table and deaths. Same 15-trial, four-condition protocol, in a harsh changing world (chargers every 80 steps, climate every 70, body degrade at 200, 6% shoves). Almost no one finished 800 steps; most deaths were battery.

- Scout full: 1/15, 307.4 ± 185.4 steps. Open 0/15, 141.3 (gap 166.1, clear). Feelings-off 0/15, 255.4 (not clear). Self-model-off 0/15, 247.3 (not clear).
- Guardian full: 1/15, 325.4 ± 250.3. Open 0/15, 134.4 (191.0, clear). Feelings-off 0/15, 264.8 (not clear). Self-model-off 1/15, 296.1 (not clear).
- Buddy full: 0/15, 205.7 ± 119.7. Open 0/15, 118.8 (86.9, clear). Feelings-off 0/15, 176.6 (not clear). Self-model-off 0/15, 291.4 (Buddy lasted longer without the self-model; −85.7 steps).

Feelings leaned the predicted way for all three but stayed under the clear bar. Chart: `charts/04_harshworld.png`.

## 5. Survivable changing world (test 05)

See `05_SurvivableWorld_Relearn/README.md` for the full table, deaths, and verdict. Milder changing world (chargers every 200, climate every 160, milder degrade at 250, 2% shoves). The self-model now uses relearned range to decide when to head for a known charger.

| Creature | Survived | Mean life steps | Unique cells | Mean battery | Mean damage | Self-agency |
|---|---|---|---|---|---|---|
| Scout | 5/15 | 520.1 ± 235.4 | 73.7 ± 20.7 | 0.666 | 0.055 | 0.962 |
| Scout (open loop) | 0/15 | 166.1 ± 137.6 | 27.2 ± 11.6 | 0.568 | 0.030 | n/a |
| Scout (no feelings) | 8/15 | 551.4 ± 297.1 | 67.6 ± 16.6 | 0.678 | 0.070 | 0.963 |
| Scout (no self-model) | 6/15 | 613.1 ± 206.3 | 78.1 ± 18.0 | 0.694 | 0.059 | n/a |
| Guardian | 5/15 | 509.3 ± 283.2 | 58.5 ± 17.5 | 0.745 | 0.006 | 0.966 |
| Guardian (open loop) | 0/15 | 170.4 ± 139.3 | 24.3 ± 10.7 | 0.637 | 0.001 | n/a |
| Guardian (no feelings) | 7/15 | 555.3 ± 296.9 | 55.3 ± 18.2 | 0.770 | 0.006 | 0.971 |
| Guardian (no self-model) | 5/15 | 457.9 ± 307.0 | 52.4 ± 18.8 | 0.732 | 0.003 | n/a |
| Buddy | 9/15 | 642.6 ± 235.7 | 48.7 ± 11.5 | 0.670 | 0.020 | 0.953 |
| Buddy (open loop) | 0/15 | 147.5 ± 143.2 | 26.3 ± 9.2 | 0.540 | 0.007 | n/a |
| Buddy (no feelings) | 5/15 | 543.7 ± 275.1 | 43.7 ± 10.1 | 0.647 | 0.018 | 0.964 |
| Buddy (no self-model) | 5/15 | 530.1 ± 254.5 | 45.5 ± 13.0 | 0.666 | 0.011 | n/a |

- **Scout:** vs open, **+354.0** steps (clear). vs feelings-off, **−31.3** (not clear; ablation lasted longer). vs self-model-off, **−92.9** (clear; ablation lasted longer).
- **Guardian:** vs open, **+338.9** (clear). vs feelings-off, **−46.1** (not clear; ablation lasted longer). vs self-model-off, **+51.4** (not clear).
- **Buddy:** vs open, **+495.1** (clear). vs feelings-off, **+98.9** and +4 of 15 (clear). vs self-model-off, **+112.5** and +4 of 15 (clear).

Full-loop survival 19/45 (42%). Chart: `charts/05_survivable.png`.

## How to rerun

```bash
python code/living_loop.py
```

Needs numpy and matplotlib. The script runs the latest suite (test 05, survivable world) and writes into `05_SurvivableWorld_Relearn/`. Earlier tests are preserved in their numbered folders and in the sections above.
