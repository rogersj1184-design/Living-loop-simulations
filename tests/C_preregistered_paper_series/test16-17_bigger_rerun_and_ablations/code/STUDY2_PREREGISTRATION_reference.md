# Pre-registration: Living Loop confirmatory study (Study 2)

Written 2026-11-30 at about 11:05 PM PT, **before any Study 2 trial was run**. The SHA-256 of this file is recorded in
`PREREGISTRATION.sha256` right after it was written, before the runs. Nothing below may change after results are seen.
Any deviation will be reported as a deviation in the manuscript.

## 1. Purpose
Test (a) whether the loop-closure effect from the pilot holds at a larger sample size, (b) which single component of
the loop carries it, and (c) whether the creature beats simple baseline foragers in the same world.

## 2. Code
`living_loop_v2.py` is a copy of the Experiment 4 simulator (`05_SurvivableWorld_Relearn/code`) with these changes only:
five extra on/off switches (below), an optional agent class, and two baseline agents. With every switch on, it must
reproduce the Experiment 4 result for Scout, seed 7 (survived, 800 steps). That single-seed check, on an old seed,
is the only run allowed before the study. The parameters, the worlds, and the self-model are frozen as in Experiment 4.

## 3. Worlds and seeds
- **Primary world:** "survivable" changing world (Experiment 4 settings: food relocates every 200 steps, heat and cold
  every 160, body degrades at step 250, 2% shove chance).
- **Secondary world:** static "hard" world (Experiments 1 and 2), for the closed versus open replication only.
- **Seeds:** 60 new seeds, 1001 to 1060 inclusive. None of these was used in the pilot.
- 180-step gestation, then an 800-step life, as before.

## 4. Conditions (each run for Scout, Guardian, and Buddy; 60 trials each)
In the primary world, the self-model is on for every creature condition, as in the Experiment 4 full loop.

| Code | Condition | What is switched off |
|---|---|---|
| FULL | Full loop | nothing |
| OPEN | Open loop | all UPDATE (as in pilot): no predictor learning, no place memory, no uncertainty map, no replay, no pruning, no self-model updating or use |
| NO_LEARN | Predictor learning off | no predictor weight updates (waking and replay); memory, map, self-model on |
| NO_MEMORY | Place memory off | food and visit map never written (food-seeking sees only food on the current or adjacent tile); uncertainty map frozen; predictor learning on |
| NO_REPLAY | Sleep replay off | no sleep replay; waking learning on |
| NO_PRUNE | Pruning off | all 28 hidden units kept at birth |
| NO_FEEL | Feelings off | valence and arousal do not modulate action (as in pilot) |
| NO_SELF | Self-model off | self-model neither updated nor used (as in pilot) |
| NO_HUNGER | Hunger rule off | the hand-coded "hungry → move toward remembered food / search" bonus removed (the self-model's range-based steering stays) |

Secondary world (static): FULL (self-model on) and OPEN for the three profiles, 60 seeds each.

Baselines (primary world, 60 seeds each, one agent each; temperament dials do not apply):
- **RANDOM:** random legal actions (the pilot's scripted-act condition).
- **REACTIVE:** hand-coded forager with no learning or memory. It eats on food when battery < 0.95, otherwise steps onto
  adjacent food, otherwise makes a random legal move that avoids hazards (and heat or cold when temperature is
  already off set point), and rests when damage > 0.3.
- **QLEARN:** tabular Q-learning forager (state = on-food, direction of adjacent food or none, battery in 5 bins,
  temperature in 3 bins, hazard adjacent yes/no; reward = 10 × change in viability, −10 on death; α = 0.1, γ = 0.9,
  ε = 0.1). It learns online through gestation and life. It has no place memory and no body model.

In total: 27 creature conditions in the primary world, 6 in the static world, and 3 baselines, i.e. 36 × 60 = 2,160 trials.

## 5. Outcomes
- **Primary:** survival to life step 800 (yes/no).
- **Secondary:** life steps (0–800).

## 6. Hypotheses and predictions
- **H1 (replication):** FULL > OPEN in survival, pooled over profiles, in both worlds.
- **H2 (components):** for each single-component ablation X in {NO_LEARN, NO_MEMORY, NO_REPLAY, NO_PRUNE, NO_FEEL,
  NO_SELF, NO_HUNGER}, FULL > X. The thesis predicts that each pillar contributes. We make no directional bet
  on which component is largest. Exploratory expectation (not a test): memory and learning matter most.
- **H3 (baselines):** FULL (pooled over profiles) > each of RANDOM, REACTIVE, QLEARN in survival.

## 7. Analysis (fixed)
- **Confirmatory family:** two-sided Fisher exact tests on survival counts, FULL pooled over the 3 profiles (n = 180)
  versus:
  - each ablation pooled (n = 180), 7 tests;
  - OPEN in the primary world, 1 test;
  - OPEN in the static world, 1 test;
  - each baseline (n = 60), 3 tests.
  That is 12 tests. Holm correction across all 12 at α = 0.05. A hypothesis "holds" if its Holm-adjusted p < 0.05
  **and** the difference is in the predicted direction. A significant difference in the opposite direction will be
  reported as a contradiction.
- **Secondary family:** per-profile two-sided Mann–Whitney U tests on life steps, FULL versus each ablation
  (8 ablations × 3 profiles = 24 tests), plus per-profile static-world FULL versus OPEN (3 tests), 27 tests,
  Holm-corrected together. Cliff's δ is reported as the effect size. Survival per profile is also reported, with Fisher tests,
  descriptively.
- Trials are treated as independent (seeds fix initial worlds, not later randomness).
- No trials are excluded. No conditions are added, removed, or re-run after seeing results. Parameters are not tuned.
- Everything else (e.g. per-profile Fisher tests, behaviour descriptors) is labelled exploratory.
