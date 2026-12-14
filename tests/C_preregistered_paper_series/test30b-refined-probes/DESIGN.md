# Test 30b design (refined probes)

Built from the fixed Test 30 code (test30-other-three left untouched). Brain B, trained B_1 weights. Same loop as
L.run_one, so with probes off core_only and core_plus_three reproduce NB.run_trial exactly (checked, 10 seeds each).

## A aptitude_prep
- Cue = feature column 35 (bias, normally 1.0) set to 2.0, as in Test 30.
- 5 drills. Cue windows (1-based life steps): 15-19, 40-44, 65-69, 90-94, 115-119. Each is followed by a 5-step
  light hardship pulse (move_drain 0.022, eat_gain 0.32, move_fail_p 0.02), then the body goes back to normal.
- Final cue window 140-154, then the test hardship (same light values) from step 155 until the preset degrade at 250.
- Uncued arm: same seed, same pulses and test hardship, no cue.
- Online learning: TDLinear updates weights during life by default (learn_now=True, alpha 0.01) and all three
  conditions keep the loop pillar on, so the weights do change during a life. Checked: max weight change 0.03-0.13.
- Primary outcome: REST share in the final cue window, cued minus uncued (paired). Also MOVE share, and battery in
  steps 155-169. Secondary: life length, survival. Only seeds where both arms were alive at step 140 are paired.
- Diagnostic: change in the cue-column weights from birth to step 140.

## B dream_recombine
- FOOD<->HEAT flip at life step 45, as before. Recombined replay items for core_plus_three as before.
- W = 200: recovery steps (rolling 20-step eat rate back to >= 75% of the pre-flip rate) scored only for creatures
  alive at step 245. Not recovered by then = capped at 200.
- Slope: linear slope of the rolling 20-step eat rate over the first 100 steps after the flip, for creatures alive
  at step 145.
- Survival to flip+200 and life length reported separately.

## C novelty_craft
- New combo, no LOOK: REST, then a move that steps onto a HEAT or COLD tile. It gives +0.03 battery, applied inside
  the step so the TD reward sees it.
- Metrics: combo uses per non-LOOK action, per 100 life steps, fraction that discovered it, reuses per 100 steps
  after first discovery, and LOOK per 100 steps as an action-mix check.
- capacity_control bonus still only on moves and EAT.
