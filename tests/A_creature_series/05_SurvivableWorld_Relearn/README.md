# 05 — A changing but survivable world

**Question.** Test 04 was so lethal that almost no one finished, which left little room for feelings or the self-model to show a survival effect. In a milder changing world — aimed at roughly 40–70% full-loop survival — do those pillars now matter?

**Method.** Same 15-trial protocol and the same three personalities, four ways: 
full loop, open loop, feelings removed, self-model removed. The womb is unchanged.

The life world is still changing, but milder than test 04:

- Chargers relocate every 200 life steps.
- Heat and cold zones relocate every 160 life steps.
- At life step 250 the body degrades mildly: move cost 0.024 (was 0.020), eat gain 0.30 (was 0.34), and 5% of moves fail.
- Each step has a 2% chance of an external shove.

Before this run, the self-model was fixed so that *relearned range* (battery divided by the learned step cost) decides when to head for a known charger, even if the old caution-reserve has not yet tripped, and so that a sudden rise in move cost is learned faster. That fix is in the CHANGELOG.

**Results (real numbers, not invented).**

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

On this run, counting each tile each time it was relocated, chargers moved about 6.4 times per trial and heat/cold tiles about 20.3 times; creatures were shoved about 9.8 times (Scout full-loop means).

**Comparisons (full loop minus each ablation).** A gap is called clear if mean 
steps differ by 80 or more, or survival counts differ by 4 or more of 15.

- **Scout full loop:** 5/15 survived, 520.1 ± 235.4 steps, battery 0.666, damage 0.055, 73.7 cells, self-agency 0.962.
  vs open loop: 0/15, 166.1 ± 137.6 (difference **354.0** steps, full loop lasted longer) — gap is clear.
  vs feelings removed: 8/15, 551.4 ± 297.1 (difference **-31.3** steps, ablation lasted longer) — gap is not clear.
  vs self-model removed: 6/15, 613.1 ± 206.3 (difference **-92.9** steps, ablation lasted longer) — gap is clear.
  Deaths — full: survived, survived, battery, survived, survived, battery, battery, battery, battery, battery, survived, battery, battery, battery, battery.
  Deaths — open: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no feelings: survived, survived, survived, survived, survived, battery, battery, battery, survived, battery, survived, battery, survived, battery, battery.
  Deaths — no self-model: battery, battery, survived, survived, battery, battery, battery, battery, battery, survived, battery, battery, survived, survived, survived.
- **Guardian full loop:** 5/15 survived, 509.3 ± 283.2 steps, battery 0.745, damage 0.006, 58.5 cells, self-agency 0.966.
  vs open loop: 0/15, 170.4 ± 139.3 (difference **338.9** steps, full loop lasted longer) — gap is clear.
  vs feelings removed: 7/15, 555.3 ± 296.9 (difference **-46.1** steps, ablation lasted longer) — gap is not clear.
  vs self-model removed: 5/15, 457.9 ± 307.0 (difference **51.4** steps, full loop lasted longer) — gap is not clear.
  Deaths — full: battery, battery, survived, battery, survived, survived, battery, battery, battery, battery, battery, survived, survived, battery, battery.
  Deaths — open: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no feelings: battery, battery, survived, battery, battery, battery, survived, battery, battery, survived, survived, survived, survived, survived, battery.
  Deaths — no self-model: survived, battery, survived, battery, battery, survived, battery, battery, battery, survived, survived, battery, battery, battery, battery.
- **Buddy full loop:** 9/15 survived, 642.6 ± 235.7 steps, battery 0.670, damage 0.020, 48.7 cells, self-agency 0.953.
  vs open loop: 0/15, 147.5 ± 143.2 (difference **495.1** steps, full loop lasted longer) — gap is clear.
  vs feelings removed: 5/15, 543.7 ± 275.1 (difference **98.9** steps, full loop lasted longer) — gap is clear.
  vs self-model removed: 5/15, 530.1 ± 254.5 (difference **112.5** steps, full loop lasted longer) — gap is clear.
  Deaths — full: battery, survived, survived, battery, survived, survived, survived, battery, battery, survived, survived, battery, survived, survived, battery.
  Deaths — open: battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery, battery.
  Deaths — no feelings: battery, battery, survived, battery, survived, battery, survived, battery, battery, survived, battery, survived, battery, battery, battery.
  Deaths — no self-model: battery, survived, survived, survived, battery, battery, battery, battery, battery, survived, battery, battery, battery, battery, survived.

**Verdict.**
Full-loop survival was 5/15 Scout (33%), 5/15 Guardian (33%), and 9/15 Buddy (60%) — 19/45 trials (42%) across the three. The aim was roughly 40–70% so feelings and the self-model would have room to matter. Buddy landed in that band; Scout and Guardian were a little under it. Combined, the set sits at the low end of the aim. Most deaths were still empty battery.

The open-loop gap was clear for all three personalities (0/15 survived in every open-loop row).

Feelings were clear only for Buddy, in the predicted direction: 9/15 and 642.6 ± 235.7 steps vs 5/15 and 543.7 ± 275.1 without feelings (difference **98.9** steps, **+4** of 15). For Scout and Guardian the feelings-off creatures lasted slightly longer (Scout 8/15 and 551.4 vs 5/15 and 520.1, a −31.3-step gap; Guardian 7/15 and 555.3 vs 5/15 and 509.3, a −46.1-step gap). Neither reverse lean crossed the clear bar.

The self-model was mixed, and the two “clear” gaps go in opposite directions. Buddy lasted clearly longer *with* the self-model (9/15 and 642.6 vs 5/15 and 530.1; **+112.5** steps, **+4** of 15). Scout lasted clearly longer *without* it (6/15 and 613.1 vs 5/15 and 520.1; **−92.9** steps). Guardian had a not-clear edge with the self-model (**+51.4** steps, same 5/15 survival). Agency was about 0.95–0.97.

The loop itself is still the result the paper predicted. In this milder changing world, feelings and the self-model helped Buddy clearly, and did not clearly help Scout or Guardian — the self-model clearly lowered Scout’s mean life. That is a split, not a uniform pillar win.

We did not run 30 trials. The open-loop result was already clear, Buddy’s feelings and self-model gaps already crossed the bar, and the remaining gaps were not sitting on the 80-step / 4-of-15 line in a way that a doubling was needed to call them.

**Chart.** `survivable_chart.png`. Raw figures: `survivable_raw.json`.

**Code.** `code/living_loop.py` and `code/self_model.py` are the exact files used for this run.

