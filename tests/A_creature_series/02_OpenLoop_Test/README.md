# 02 — Open-loop ablation: is the loop doing the work?

**Question.** The thesis says life is a loop, not a part: if you cut UPDATE, or if the models run but actions are scripted, self-maintenance should fail in a qualitative way — not just a slight score drop.

**Method.** Same 15-trial protocol and the same three personalities as test 01. Two openings of the loop: (1) **no UPDATE** — the creature still senses and acts with the same dials, but there is no predictor learning, no sleep replay, and no map memory (it can only react to what is in view right now); (2) **scripted act** — models still run and learn, but each act is a random legal move.

**Results (real numbers, not invented).**

| Creature | Survived | Mean life steps | Unique cells | Mean battery | Mean damage |
|---|---|---|---|---|---|
| Scout (full) | 13/15 | 699.9 ± 255.3 | 75.9 ± 20.7 | 0.716 | 0.043 |
| Guardian (full) | 13/15 | 699.7 ± 255.8 | 51.4 ± 15.9 | 0.821 | 0.003 |
| Buddy (full) | 11/15 | 599.3 ± 332.9 | 40.1 ± 12.7 | 0.653 | 0.019 |
| Scout (open loop) | 2/15 | 231.5 ± 243.9 | 29.7 ± 11.5 | 0.623 | 0.016 |
| Guardian (open loop) | 2/15 | 254.5 ± 268.3 | 27.4 ± 14.0 | 0.634 | 0.000 |
| Buddy (open loop) | 3/15 | 289.0 ± 312.3 | 27.0 ± 10.0 | 0.588 | 0.004 |
| Scout / Guardian / Buddy (scripted act) | 0/15 | 59.5 ± 8.9 | 14.9 ± 4.0 | 0.433 | 0.155 |

The three scripted-act rows are identical: the random policy ignores personality dials, and the same seeds were used. Most open-loop deaths were empty battery — without a learned map they often never found the charger again.

**Gaps (full minus open / scripted).** Scout 468.3 / 640.3 steps; Guardian 445.1 / 640.1; Buddy 310.3 / 539.7. All clear.

**Verdict.** Supported. Opening the loop, or scripting actions while the models still run, produced a qualitative drop in self-maintenance — the result the thesis predicted.

**Chart.** `openloop_chart.png`. Raw figures: `openloop_raw.json`.

**Code.** `code/` is the simulator snapshot that still reproduces these figures with the open-loop and scripted-act flags (self-model present in the file but off).
