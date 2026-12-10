# Test 10 — Compassion / Social Village (protocol, written BEFORE the main run)

Builds on the Test 09 village (`code/village09.py`): homeostasis is the only built-in objective, breeding is optional and gated,
food depletes and regrows, the layout changes every 500 ticks, BODY+MIND inheritance is the default, loop vs no-loop. 3,000 ticks, 12 founders, population cap 60.
Code for this test: `code/village10.py` (extends Test 09; analysis in `analysis.py`).

## What is added (capabilities only — no scripted personalities)
* **GIVE** energy to a creature within 2 tiles. The amount is 0.04 + 0.16 × (own generosity dial); the giver keeps ≥ 0.30 battery; the receiver gets 80% (20% lost in transfer = a real cost to the giver).
* **PUNISH**: pay 0.03 energy to drain 0.10 energy from a creature within 2 tiles (the drained energy goes nowhere — pure spite; it can kill).
* **IGNORE / REFUSE**: the default. Every tick each creature with a neighbour has a 20% chance to consider one random neighbour and pick GIVE / PUNISH / IGNORE by a softmax over three scores.
* **Social memory** (loop creatures only; a no-loop creature never updates any memory after birth): (a) tally of energy each other creature has given to it and drained from it; (b) a reputation tally of what it has *observed* each creature do to anyone (observation radius 3 tiles), plus a running count of observed gives vs punishes (the local "norm").
* **Five inherited, mutable social dials** (founders spread evenly 0.03–0.97, each dial shuffled independently; child = average of the two parents + Gaussian mutation sd 0.07):
  generosity (give amount and base propensity to give), trust (weight on *own* past experience with the target vs hearsay reputation; it also sets how much standing moves give/punish), kin bias (extra propensity to give to parents/children/siblings and to the last breeding partner), punitiveness (base propensity to punish), conformity (shift of both scores toward the locally observed norm: gives vs punishes).
* **Learned loop, where natural:** standing of a target is updated from outcomes (tallies), and each creature's give/punish scoring weights are updated by a delta rule from what came back: an action toward j is credited with all energy j gave back within 150 ticks minus the action's cost (×20). Founding weights come from the dials; learned weights are *not* inherited. In the no-loop conditions standing = 0, no norm, no weight updates: behaviour is the inherited dials only.
* **Pairs:** the last breeding partner is flagged; partners can give to each other (kin-bias dial raises it) and can free-ride on each other — nothing prevents one-sided flow and nothing enforces fairness.
* **No resentment is coded.** No rule says "punish the generous" or "dislike the rich"; standing only ever moves from what the target did to *me* or was *seen* doing. A creature can only end up punishing the generous via the dials (propensity, conformity), mis-judged standing, or what it learned. Whether that happens is measured, not assumed.

## Conditions (15 villages each; same 15 seeds across conditions so founders and layouts are matched)
| code | social actions | punish | loop |
|---|---|---|---|
| SOC-LOOP | on | yes | closed |
| SOC-OPEN | on | yes | no-loop (frozen after birth) |
| OFF-LOOP | off (= Test 09 BM-LOOP) | – | closed |
| OFF-OPEN | off (= Test 09 BM-OPEN) | – | no-loop |
| GIVE-LOOP | on, give only | no | closed |
75 villages. Pilot (seeds 9901+43i, n = 4) was used only to check the code ran and that giving/punishing occur at non-trivial rates (≈2,000–3,400 gives, 0–130 punishes per village); nothing was tuned afterwards. Main-run seeds are 5001+41i.

## Behavioural social types (measured from actions, never from the dials)
At ticks 500, 1000, …, 3000, for each creature alive then, using its social events in the previous 500 ticks. Targets are labelled at the event time: **generous** = target gave ≥ 0.10 energy in the prior 300 ticks; **cheater / free-rider** = target received ≥ 0.15 and gave ≤ 0.02 in the prior 300 ticks. For each punish event the logger also records how many of the actor's candidate neighbours were generous/cheaters, so "punishes generous more than chance" is compared with the neighbour baseline. Priority order:
1. **Anti-social punisher** — ≥ 3 punishes, share on generous targets ≥ 0.5 and ≥ 0.15 above the neighbour baseline.
2. **Punisher of cheaters** — ≥ 3 punishes, share on cheaters ≥ 0.25 and ≥ 0.15 above baseline (if both 1 and 2 qualify, the larger excess wins).
3. **Other (indiscriminate) punisher** — ≥ 3 punishes, neither.
4. **Free-rider / exploiter** — received ≥ 0.15 and gave ≤ 0.02 in the window.
5. **Giver** (≥ 4 gives): **reciprocator** if ≥ 50% of gives went to targets with positive standing in the giver's own memory; else **kin-only giver** if ≥ 70% went to kin/partner; else **stranger-giver** if ≤ 30% went to kin/partner; else **unconditional (mixed) giver**.
6. **Loner** — everything else (fewer than 4 gives, fewer than 3 punishes, not a free-rider).

## Pre-specified tests (unit = village; paired by seed, Wilcoxon signed-rank; Holm correction within each family; everything else is exploratory and labelled so)
* **Family A — does sharing change the village (loop)?** SOC-LOOP vs OFF-LOOP and GIVE-LOOP vs OFF-LOOP on (i) mean population over 3,000 ticks (extinct = 0), (ii) newborn survival to age 100, (iii) population last third ÷ first third; plus SOC-LOOP vs GIVE-LOOP mean population. 7 tests.
* **Family B — does the loop still matter?** SOC-LOOP vs SOC-OPEN and OFF-LOOP vs OFF-OPEN on mean population, newborn survival to 100, recovery (population 200 ticks after a layout change ÷ at the change). 6 tests (villages with no value, e.g. extinct before any change/birth, are dropped and n is stated).
* **Family C — dial drift:** mean dial of the living at tick 3000 vs 0.5 (founders' mean) in SOC-LOOP (5 dials) and GIVE-LOOP (4 dials, no punitiveness). 9 tests.
* **Family D — anti-social targeting (SOC-LOOP):** per village (≥ 5 punishes), share of punishes aimed at generous targets minus the neighbour baseline vs 0; and share aimed at cheaters minus baseline vs 0. 2 tests.
* **Family E — does generosity convert others (SOC-LOOP)?** Per village, OLS over creatures that lived ≥ 400 ticks: gives per 100 ticks after age 200 ~ generosity dial + exposure (gives *seen* in the first 200 ticks of life) + received (energy received in the first 200 ticks) + exposure × conformity dial. Coefficients of exposure (conformity route), received (reciprocity route) and exposure × conformity, each vs 0 across villages with ≥ 10 eligible creatures. 3 tests.
* **Exploratory (not corrected):** type shares over time, when anti-social punishers first appear, retaliation rate, share of one-sided partner pairs and family flows (free-riding), SOC-OPEN vs OFF-OPEN, anything else in RESULTS marked "exploratory".

## Charts
`chart_types.png` (social-type shares over time, SOC-LOOP and GIVE-LOOP), `chart_population.png` (population by condition), `chart_dials.png` (dial drift).

## Known limitations stated up front
Social memory and learned weights are not inherited (only dials, body, and the Test 09 mind snapshot). Type thresholds are my choice; shares depend on them. The Test 09 body genes have unbalanced costs (documented there). Villages are small (≈10 creatures), so counts per type are small. "Conversion" is correlational: exposure to givers is confounded with living in a generous neighbourhood.
