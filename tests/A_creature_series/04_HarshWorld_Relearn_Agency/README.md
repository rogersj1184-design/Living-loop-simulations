# 04 — Harsher world: can feelings and the self-model matter now?

**Question.** In the plain grid, cutting feelings or the self-model did not clearly 
change survival. Does a world that *changes* — moving chargers, shifting heat, 
a body that weakens mid-life, and external shoves — make those pillars do work?

**Method.** Same 15-trial protocol and the same three personalities, four ways: 
full loop, open loop, feelings removed, self-model removed. The womb is unchanged. 
The hard world adds four pressures:

- Chargers (food) relocate every 80 life steps.
- Heat and cold zones relocate every 70 life steps.
- At life step 200 the body degrades: moves cost more battery (0.030 instead of 0.020), 
  eating restores less (0.26 instead of 0.34), and 12% of moves fail (weaker motor).
- Each step has a 6% chance of an external shove onto a neighboring non-wall tile, 
  which the self-model should tag as world-caused, not self-caused.

**Results (real numbers, not invented).**

| Creature | Survived | Mean life steps | Unique cells | Mean battery | Mean damage | Self-agency |
|---|---|---|---|---|---|---|
| Scout | 1/15 | 307.4 ± 185.4 | 64.5 ± 18.1 | 0.620 | 0.054 | 0.938 |
| Scout (open loop) | 0/15 | 141.3 ± 118.9 | 30.8 ± 14.7 | 0.558 | 0.015 | n/a |
| Scout (no feelings) | 0/15 | 255.4 ± 121.3 | 58.1 ± 15.3 | 0.630 | 0.074 | 0.945 |
| Scout (no self-model) | 0/15 | 247.3 ± 115.8 | 63.7 ± 17.3 | 0.628 | 0.055 | n/a |
| Guardian | 1/15 | 325.4 ± 250.3 | 54.6 ± 19.8 | 0.667 | 0.014 | 0.943 |
| Guardian (open loop) | 0/15 | 134.4 ± 88.8 | 23.2 ± 8.6 | 0.626 | 0.007 | n/a |
| Guardian (no feelings) | 0/15 | 264.8 ± 204.5 | 48.9 ± 16.1 | 0.681 | 0.009 | 0.951 |
| Guardian (no self-model) | 1/15 | 296.1 ± 214.0 | 51.5 ± 18.5 | 0.682 | 0.020 | n/a |
| Buddy | 0/15 | 205.7 ± 119.7 | 40.9 ± 10.0 | 0.592 | 0.021 | 0.950 |
| Buddy (open loop) | 0/15 | 118.8 ± 87.6 | 26.7 ± 9.1 | 0.540 | 0.012 | n/a |
| Buddy (no feelings) | 0/15 | 176.6 ± 118.1 | 38.2 ± 9.4 | 0.581 | 0.028 | 0.961 |
| Buddy (no self-model) | 0/15 | 291.4 ± 145.4 | 39.5 ± 9.1 | 0.632 | 0.024 | n/a |

On this run, counting each tile each time it was relocated, chargers moved about 10.2 times per trial and heat/cold tiles about 30.4 times; creatures were shoved about 18.1 times (Scout full-loop means).

**Comparisons (full loop minus each ablation).** A gap is called clear if mean 
steps differ by 80 or more, or survival counts differ by 4 or more of 15.

- **Scout full loop:** 1/15 survived, 307.4 ± 185.4 steps, battery 0.620, damage 0.054, 64.5 cells, self-agency 0.938.
  vs open loop: 0/15, 141.3 ± 118.9 (difference **166.1** steps) — gap is clear.
  vs feelings removed: 0/15, 255.4 ± 121.3 (difference **52.0** steps) — gap is not clear.
  vs self-model removed: 0/15, 247.3 ± 115.8 (difference **60.1** steps) — gap is not clear.
  Deaths — full: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, survived, battery.
  Deaths — open: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no feelings: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no self-model: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
- **Guardian full loop:** 1/15 survived, 325.4 ± 250.3 steps, battery 0.667, damage 0.014, 54.6 cells, self-agency 0.943.
  vs open loop: 0/15, 134.4 ± 88.8 (difference **191.0** steps) — gap is clear.
  vs feelings removed: 0/15, 264.8 ± 204.5 (difference **60.6** steps) — gap is not clear.
  vs self-model removed: 1/15, 296.1 ± 214.0 (difference **29.3** steps) — gap is not clear.
  Deaths — full: battery, battery, battery, battery, battery, battery, battery, battery, battery, survived, battery, battery, battery, battery, battery.
  Deaths — open: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no feelings: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no self-model: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, survived, battery, battery, battery.
- **Buddy full loop:** 0/15 survived, 205.7 ± 119.7 steps, battery 0.592, damage 0.021, 40.9 cells, self-agency 0.950.
  vs open loop: 0/15, 118.8 ± 87.6 (difference **86.9** steps) — gap is clear.
  vs feelings removed: 0/15, 176.6 ± 118.1 (difference **29.1** steps) — gap is not clear.
  vs self-model removed: 0/15, 291.4 ± 145.4 (difference **-85.7** steps) — gap is not clear.
  Deaths — full: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
  Deaths — open: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no feelings: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no self-model: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.

**Verdict.**
The open-loop gap was clear for 3 of 3 personalities. The feelings-removed gap was clear for 0 of 3. The self-model-removed gap was clear for 0 of 3.
Also: Buddy lasted longer with self removed (291.4 vs 205.7 steps).
The thesis predicts that cutting a pillar, or opening the loop, should change self-maintenance in a qualitative way. Where a gap is not clear, that prediction is not yet supported in this world either.

**Chart.** `harshworld_chart.png`. Raw figures: `harshworld_raw.json`.

**Code.** `code/living_loop.py` and `code/self_model.py` are the exact files used for this run.

