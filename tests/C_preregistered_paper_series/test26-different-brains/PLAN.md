# Test 26 plan - different brains (written 2026-12-10 ~3:50 AM PT, BEFORE any training or trial of the confirmatory run)

SHA-256 of this file goes in PLAN.sha256 immediately after writing; SHA-256 of every code file goes in
CODE_HASHES.txt at the same time. Nothing below is changed after the hash.

## Question
Tests 16-17 found that, for the original hand-designed controller, only three pillars were necessary for survival
(closed loop, energy sense, place memory) and six had no detectable effect (damage sense, prediction, self-model,
feelings, sleep replay, repair rule). Is that a property of the loop, or a quirk of that controller?

## Brains and pillar mapping
See PILLARS.md (frozen with this plan). Brain A = evolved recurrent neural network (genetic algorithm);
Brain B = linear temporal-difference (Q-learning) learner. Same body, world, physics and life protocol as Tests 16-17
(survivable changing world; survival = alive at life step 800).

## Pilot (done, exploratory, seeds 26001-26040 only; never reused)
Purpose: check full-loop survival is reasonable. Two rounds were needed: (1) first designs survived ~2.5%; Brain A was
changed to shared-weight action scoring over a feature table, Brain B got a curiosity reward and gamma 0.99.
(2) Final pilot (1 evolved genome; 2 trained learners; 40 seeds each): Brain A FULL 27/40, Brain B FULL 16/40 and 17/40.
The pilot also ran OPEN, NO_ENERGY_SENSE and NO_MEMORY to check the switches work (A: 6, 25, 7 of 40;
B: 3/1, 0/0, 0/0 of 40). No design change was made after seeing these lesion results. One change after the pilot:
feelings are now always computed and P4 only gates their use (matches the original; FULL unaffected).
Brain A FULL (67%) sits a little above the 20-60% target; it was left as is rather than weakened.

## Training (all fixed now)
- PRIMARY: 3 independent Brain A evolution runs (run ids 1-3; 40 generations, population 32, 3 worlds per genome per
  generation, elitism 8, uniform crossover, Gaussian mutation sd 0.08; champion = best of final top 8 on 12 extra
  training worlds) and 3 independent Brain B learners (chains 1-3; 300 training lives, step size 0.02 then 0.01 for the
  last 30%), ALL pillars on.
- SECONDARY (labelled secondary): for each of the 9 pillars, one Brain A evolution run and one Brain B learner with that
  pillar ABSENT throughout training (ids 10-18 in condition order). For Brain B with the loop open, in-life learning is
  impossible, so the life is logged and learned from between lives.
- Training seeds: A 4,000,000 + run*100,000 + gen*100 + k; B 3,000,000 + chain*10,000 + i. Disjoint from all test seeds.

## Confirmatory trials
- Fresh seeds 26101-26340 (n = 240 per condition). Not used by any earlier test (earlier: 7-71, 1001-1060, 2001-2060,
  3001-3060, 4001-4060, 5001+, 6001-6060, 7001-7060, 8001-8060, 9001-9120, 99xx; pilot 26001-26040).
- Primary: per brain, FULL + 9 single-pillar lesions applied at test time (womb and life), using the primary
  individuals; seed i is always run by individual (i mod 3), the same in every condition (80 seeds each).
- Secondary: per brain, 9 conditions with the never-had-it individual on the same 240 seeds.
- Reference: the original REACTIVE forager (Tests 16-17 baselines.py) on the same 240 seeds.
- Total: 2 x (10 + 9) x 240 + 240 = 9,360 trials. No trials excluded; no conditions added or re-run after results.

## Power
Simulated two-sided Fisher at the strictest Holm level (0.05/9): with n = 240 per arm, power to detect a 20-point drop
is 0.98 (FULL 40%) and 0.96 (FULL 67.5%); 25 points: >= 0.99. The original essential effects were ~34-point drops.
(results/power_analysis.json). A quiet-pillar null therefore rules out large effects (~20+ points) but not small ones.

## Pre-registered prediction and tests
For EACH brain separately (primary family): two-sided Fisher exact, each lesion vs that brain's FULL; Holm correction
across the 9 lesions. Wilson 95% CIs on every survival proportion.
PREDICTION: removing the closed loop, energy sense or place memory significantly LOWERS survival (Holm p < 0.05);
removing each of damage sense, prediction, self-model, feelings, sleep replay, repair rule does NOT significantly change
survival (Holm p >= 0.05).
Per pillar, per brain, vs the original: "replicated" (same pattern), "not replicated" (an essential pillar shows no
significant drop), "new effect" (a quiet pillar's removal significantly lowers - or raises - survival).
The prediction is CONFIRMED for a brain only if all 9 pillars replicate.
SECONDARY family (never-had-it individuals vs the primary FULL; Holm over 9 per brain) is reported separately as
secondary and cannot confirm or refute the prediction.
Descriptive only: mean life steps, eats, sleeps, death causes, per-individual counts.
