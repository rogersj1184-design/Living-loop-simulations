# Test 28 - Test 19's parent-infant loop with the new brains (Dec 10, 2026)

**Question.** Test 19 found that, with the original brain, a kin parent kept impaired newborns alive, and that survival rose with the newborn's own self-regulation as a smooth dial. Does that hold with the Test 26 brains? Brain A is an evolved recurrent network; Brain B is a reinforcement (TD) learner.

**Plan.** PLAN.md was hashed before any confirmatory trial: SHA-256 `0cebebf8f0b7429399b3fdc2b335432c5b6f3b6d1f60a97b5ea504dde50034c9`. The text says it was written "~5:20 AM PT", but it was actually saved and hashed at about 5:11 AM PT. That estimate was wrong and is left as-is to keep the hash. The hashes of the code and the 6 models were verified before analysis.

**Run.** 5:11-5:23 AM PT: 12,960 family trials in 690 s on 6 cores, changing world only. There was no new training: the 3 Brain A and 3 Brain B individuals trained in Test 27 were reused unchanged. Parent and infant are copies of the same individual.

**Pilot.** Seeds 28901-28920, never reused. Nothing was changed after it.

**What was kept from Test 19.** The rules and constants were ported unchanged:
- The infant's self-regulation rises after birth as r(t) = s + (1-s)·min(1, t/300).
- Each step the infant acts with probability r; otherwise it rests. Its battery gauge reads r·true + (1-r)·0.88.
- The parent's help rule uses kin stake K = 0.5 and the Test 18 affordability check.
- Parent and infant share place memory when coupled.

## Results: infant alive at maturity, s = 2/7, n = 240 (Fisher exact, Holm over 7)
| Comparison | Original (Test 19, n=180) | Brain A | Brain B |
|---|---|---|---|
| Kin parent vs alone | 62.8 vs 20.6, significant | 90.0 vs 67.9, Holm 2e-8, **replicated** | 60.4 vs 17.9, Holm 3e-21, **replicated** |
| Kin vs uncoupled parent | 62.8 vs 25.0, significant | 90.0 vs 65.0, replicated | 60.4 vs 17.1, replicated |
| Kin vs no kin stake | 62.8 vs 33.3, significant | 90.0 vs 71.7, replicated | 60.4 vs 26.7, replicated |
| Kin vs scrambled sense | 62.8 vs 36.7, significant | 90.0 vs 67.9, replicated | 60.4 vs 18.3, replicated |
| Kin vs delayed sense | 62.8 vs 31.7, significant | 90.0 vs 71.2, replicated | 60.4 vs 19.2, replicated |
| Kin vs parent with no self-model | 62.8 vs 59.4, not significant | 90.0 vs 90.8, replicated (not significant) | 60.4 vs 65.0, replicated (not significant) |
| Uncoupled parent vs alone | 25.0 vs 20.6, not significant | 65.0 vs 67.9, replicated | 17.1 vs 17.9, replicated |
| Dial (P5) | alone SMOOTH, kin SMOOTH | SMOOTH, SMOOTH | SMOOTH, SMOOTH |

All 7 primary comparisons and the dial replicated under both brains: 16 of 16.

**At s = 0 (secondary):**
- Brain A: kin parent 81.1% vs alone 42.8%.
- Brain B: kin parent 45.6% vs alone 1.1%. The original was 47.8% vs 6.7%.
- All controls, under both brains, were below the kin parent and significant: no kin stake, scrambled sense, delayed sense and uncoupled parent. Removing the parent's self-model had no effect.

**Dial.** Infant survival by self-regulation at birth, s = 0, 1/7, …, 1:
- Brain A alone: 42.8 → 85.0%. With a kin parent: 81.1 → 94.4%.
- Brain B alone: 1.1, 3.3, 17.9, 36.7, 68.3, 78.9, 78.3, 84.4%. With a kin parent: 45.6 → 92.8%.
- Every curve is SMOOTH under the pre-registered rule.
- One honest caveat: Brain B's alone curve is S-shaped. The logistic fit beats the linear fit by a BIC difference of 96, and its width is 0.43 (95% CI 0.34-0.54), just over the 0.35 cut-off for "steep-continuous". The original curve was wider, at 0.86. It's a dial, but a steeper one.
- The parent's benefit shrinks smoothly as s rises: Brain A from +38 to +9 points, Brain B from +44 to +8.

**Maturation speed.** Kin beats alone at M = 150 and at M = 600 for both brains. The original showed the same.

**Cost to the parent.** No significant cost:
- Brain A: kin 68.3% vs uncoupled 62.5% at s = 2/7.
- Brain B: 43.8% vs 43.8%.

**Targeting.** Every successful give with live sensing went to an infant truly below 0.25: Brain A 277 of 277 at s = 2/7, Brain B 1,354 of 1,354. No gives failed. Under scrambled or delayed sensing most gives failed (Brain A scrambled: 555 failed, 3 needy hits; Brain B delayed: 893 failed, 4 needy hits).

## Pre-registered secondary: Test 27's self-model finding (Holm over 5)
**Brain B: replicated in 3 of the 4 infant comparisons.** Taking away the self-model raised survival:
- Impaired infant alone, s = 2/7: 49.2% vs 17.9%, Holm 2e-12. All 3 individuals went up: 23/5, 48/24, 47/14.
- Healthy creature, s = 1, alive at step 800: 54.4% vs 39.4%, Holm 0.018.
- Parent and infant both without a self-model, s = 2/7: 80.4% vs 60.4%, Holm 9e-6.
- The exception was the healthy creature at maturity (step 300): 80.6% vs 84.4%, not significant. The benefit shows up later in life.
- Removing only the parent's self-model: 65.0% vs 60.4%, not significant. Descriptively, though, the parent itself survived more often (65.4% vs 43.8%).
- Without a self-model, Brain B ate more (s = 2/7 infants: 20 vs 6 meals).

**Brain A:** no self-model effect in any comparison (all Holm 1).

## Caveats
- **Brain A near the ceiling:** with a kin parent, Brain A's infants are near the top (90%), so its contrasts are compressed. They were still all significant.
- **Reused individuals:** the individuals were trained in Test 27's paired world, not in this one, just as Test 19 reused the unchanged creature. That's by design.
- **Brain B keeps learning:** it learns online in every life, so removing its self-model or impairing it is partly adaptable.
- **Paired seeds:** each seed is run by all 3 individuals and across conditions. Fisher's test treats the samples as independent, which is conservative.

## Files
- **Plan and hashes:** PLAN.md, PLAN.sha256, CODE_HASHES.txt
- **Code (`code/`):**
  - t28_family.py: the ported mechanism
  - t28_run.py, t28_analyze.py, t28_chart.py, t28_power.py, t28_pilot.py
  - unchanged copies: t27_weloop.py, t26_brains.py, fits_common.py, simulator
- **Models (`models/`):** A_1-3 and B_1-3, copies of the Test 27 models
- **Data (`data/`):** raw_families.csv, seeds.json, run.log
- **Results (`results/`):** results_table.txt, stats_test28.json, power_analysis.json, test28_parent_infant_new_brains_chart.png
- **Rebuild:**
  ```
  cd code && ../../tests16-17/venv/bin/python t28_run.py && ../../tests16-17/venv/bin/python t28_analyze.py && ../../tests16-17/venv/bin/python t28_chart.py
  ```
