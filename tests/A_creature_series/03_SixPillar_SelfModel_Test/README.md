# 03 — Six-pillar test: add a self-model, then cut pieces

**Question.** If we add Pillar 3 (a small self-model of capabilities and agency) so all six pillars are in the loop, do feelings or the self-model now change survival? Does the open-loop gap still hold?

**Method.** Same 15-trial protocol and personalities. A new module, `self_model.py`, learns range per charge, heat tolerance, and move success, and tags each change as “self” or “world.” Those summaries can bias the next act. Each personality was run four ways: full loop, open loop (no UPDATE, including no self-model update), feelings removed, self-model removed.

**Results (real numbers, not invented).**

| Creature | Survived | Mean life steps | Unique cells | Mean battery | Mean damage | Self-agency |
|---|---|---|---|---|---|---|
| Scout (full) | 12/15 | 649.8 ± 300.4 | 70.3 ± 24.2 | 0.680 | 0.062 | 0.980 |
| Scout (open loop) | 2/15 | 231.5 ± 243.9 | 29.7 ± 11.5 | 0.623 | 0.016 | n/a |
| Scout (no feelings) | 12/15 | 650.1 ± 299.9 | 67.5 ± 24.5 | 0.706 | 0.068 | 0.981 |
| Scout (no self-model) | 13/15 | 699.9 ± 255.3 | 75.9 ± 20.7 | 0.716 | 0.043 | n/a |
| Guardian (full) | 10/15 | 578.3 ± 330.0 | 50.5 ± 18.2 | 0.749 | 0.005 | 0.990 |
| Guardian (open loop) | 2/15 | 254.5 ± 268.3 | 27.4 ± 14.0 | 0.634 | 0.000 | n/a |
| Guardian (no feelings) | 11/15 | 598.9 ± 333.5 | 45.5 ± 14.9 | 0.770 | 0.005 | 0.993 |
| Guardian (no self-model) | 13/15 | 699.7 ± 255.8 | 51.4 ± 15.9 | 0.821 | 0.003 | n/a |
| Buddy (full) | 12/15 | 649.1 ± 301.7 | 42.6 ± 14.8 | 0.657 | 0.027 | 0.979 |
| Buddy (open loop) | 3/15 | 289.0 ± 312.3 | 27.0 ± 10.0 | 0.588 | 0.004 | n/a |
| Buddy (no feelings) | 12/15 | 649.4 ± 301.2 | 41.1 ± 11.8 | 0.661 | 0.025 | 0.982 |
| Buddy (no self-model) | 11/15 | 599.3 ± 332.9 | 40.1 ± 12.7 | 0.653 | 0.019 | n/a |

**Verdict.** The open-loop gap stayed **clear** for all three personalities. Feelings removed was **not** a clear gap (within a step or two for Scout and Buddy). The self-model was learning — agency was about 0.98, meaning almost every change was tagged “I did that” — but it did not help survival. Scout and Guardian actually lasted longer without it. In this simple grid the body is easy to predict, so agency had little surprise to work with. That is why test 04 puts the same loop in a world that changes out from under it.

**Chart.** `sixpillar_chart.png`. Raw figures: `sixpillar_raw.json`.

**Code.** `code/living_loop.py` and `code/self_model.py` are the exact files used for this run.
