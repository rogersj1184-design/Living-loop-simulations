# Test 21 — The building (niche-construction) world — PRE-REGISTERED PLAN
Written Dec 10, 2026 (PT) before any analysed run. Hashed with SHA-256 (PLAN.sha256) before the main run.

## Hypothesis (James's)
The minimal loop (closed loop, energy sense, place memory) is enough to survive. The other pillars
(self-model, prediction, feelings, damage sense, sleep replay, repair) are what let a loop EXPAND:
improve its own environment and thrive. Tests 17-19 only rewarded short-term survival.
Prediction under the hypothesis: in a world where building pays off later, at least one of those
six ablations is significantly worse than the full loop on survival or thriving, and building itself helps
(FULL beats FULL_NOBUILD).

## Simulator
Frozen Tests 16-17 simulator (living_loop_t17.py, Study 2 behaviour with all switches on), changing
"survivable" world (food moves every 200 steps, climate every 160, body weakens at life step 250,
pushes p=0.02), 180 womb steps + 800 life steps. living_loop_t21.py is generated from it by
make_t21_sim.py; every edit is an asserted exact-text replacement listed there.

## What is added (identical in every condition)
1. **Structure layer: shelter.** Each tile has a shelter level S in [0,1]. Starts at 0 in every new world.
2. **New action BUILD** (8th action). Cost 0.030 battery now (a step costs 0.020-0.024), +0.008 temperature.
   Adds 0.25 shelter to the current tile (cap 1).
3. **Decay.** Every tile loses 0.002 shelter per step; one BUILD lasts 125 steps unless renewed;
   a full shelter disappears after 500 steps without maintenance. Shelters stay where built
   (food moving away can strand them).
4. **Delayed payoff.** On a tile with shelter S (the tile the body ends the step on): 60%·S of the act's
   battery cost is refunded, damage heals an extra 0.010·S per step, temperature is pulled toward 0.5 by an
   extra 15%·S, and hazard damage is cut by 70%·S. A single BUILD costs more than it saves on that step;
   it pays only if the creature returns to that tile repeatedly over the following ~125 steps.
5. **Predictor sees structures.** The learned predictor gets one more input (shelter level of the current
   tile) and one more action (BUILD). It must learn what shelter does from experience.
6. **The one foresight extension.** BUILD is scored by the same machinery as every other act
   (predicted viability of the act's forecast, caution/pain terms, feelings modulation, self-model
   adjustments, softmax). No rule says "build when X". The only addition is a foresight term added to
   BUILD's score: via_w × H × D, where
   - D = predictor's forecast of the one-step viability gain from resting here with shelter S+0.25
     versus S (Pillar 2). With prediction unused the forecast is "nothing changes", so D = 0.
   - H = 125 × (share of my visits in this world spent on this tile) = expected steps I will be here while
     the new shelter lasts (place memory). With memory off/open loop visits are 0, so H = 0.
   The self-model is NOT wired into this term (doing so would mean hand-designing what it "should"
   conclude); it keeps its Test 17 role and treats BUILD like any other act (cost_other).
   Consequence stated in advance: NO_PREDICT, NO_MEMORY and OPEN creatures can still build, but only
   through ordinary softmax noise, never because of expected future benefit.
7. **No-building world.** FULL_NOBUILD = same full loop, BUILD can never be chosen (score -inf) and no
   shelter exists. This is the Test 17 world with the Test 21 predictor shape.
Physics constants were fixed before any run and will not be changed.

## Conditions (temperaments Scout / Guardian / Buddy as in Tests 16-17)
FULL; NO_SELF; NO_PREDICT; NO_FEEL; NO_DAMAGE_SENSE; NO_REPLAY; NO_REPAIR (the six no-effect pillars of
Test 17); OPEN; NO_MEMORY; NO_ENERGY_SENSE; NO_BODY_SENSE (Test 17 essentials, reference);
FULL_NOBUILD (tie-back); REACTIVE baseline (Tests 16-17 fixed policy, never builds; 60 seeds, no temperament).
Seeds 6001-6060 (60 × 3 temperaments per condition = 180). Each seed fixes both worlds and all randomness.

## Measures (per trial)
- **Survival**: alive at life step 800.
- **Thriving (pre-registered)**: comfort fraction = life steps with battery ≥ 0.50 AND damage < 0.20 AND
  |temp − 0.5| ≤ 0.12, divided by 800 (steps after death count as not comfortable).
  Binary **thriving** = comfort fraction ≥ 0.50.
- **Amount built / maintained**: BUILD acts in life; mean total shelter on the map over life; shelter at end.
- **Use**: fraction of life steps spent on a tile with S ≥ 0.25.

## Analysis
- Wilson 95% CIs on all proportions (pooled over temperaments; per-temperament shown descriptively).
- **Primary family (Holm over 14):** Fisher exact two-sided, FULL vs each of the six ablations on survival and on
  thriving (12), plus FULL vs FULL_NOBUILD on survival and on thriving (2).
- **Secondary family (Holm over 13):** Mann-Whitney U, FULL vs each of the six ablations and FULL_NOBUILD on
  comfort fraction (7); FULL vs each of the six ablations on life BUILD count (6).
- **Reference family (Holm over 5):** Fisher survival, FULL vs OPEN, NO_MEMORY, NO_ENERGY_SENSE, NO_BODY_SENSE, REACTIVE.
- **Verdict per pillar:** "matters here" = Holm-adjusted p < 0.05 on survival or thriving in the primary family,
  ablation worse than FULL. "Hint only" = secondary significant but not primary. Otherwise "no detectable
  effect". A pillar that "matters here" is a major finding because none of the six differed in Test 17.
  An ablation significantly BETTER than FULL is reported as such.
- **Does building help?** FULL vs FULL_NOBUILD (primary). Building is "used" if FULL's median life BUILD
  count ≥ 1 and FULL spends ≥ 5% of life on shelter on average.

## Compute and scaling rule
Budget ≈ 20 minutes. A 2-seed smoke run (seeds 9901-9902, labelled EXPLORATORY, never analysed, only for timing
and crashes) projects the full run. If projected > 20 min: 40 seeds (6001-6040); if still > 20 min: 30 seeds.
No parameter is changed after seeing any outcome; if a bug is found it is fixed, documented, and the full run repeated.
