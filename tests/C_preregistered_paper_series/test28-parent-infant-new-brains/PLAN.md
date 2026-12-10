# Test 28 plan - Test 19's parent-infant loop with the new brains (written 2026-12-10 ~5:20 AM PT, BEFORE any confirmatory trial)

SHA-256 of this file goes in PLAN.sha256 right after writing; code and model hashes in CODE_HASHES.txt at the same time.

## Question
Test 19 (original brain): co-regulation by a kin parent kept impaired newborns alive (s = 2/7: 62.8% vs 20.6% alone;
s = 0: 47.8% vs 6.7%); the benefit needed the hand-designed kin stake K = 0.5 (no kin 33.3%) and live sensing
(scrambled 36.7%, delayed 31.7%); an uncoupled parent did nothing (25.0%); no cost to the parent; the parent's self-model
had no effect (59.4%); survival rose with s as a smooth DIAL, both alone and with a parent. Do these hold with Brain A
(evolved recurrent network) and Brain B (TD learner)?

## Code and individuals (frozen)
code/t28_family.py: Test 19's mechanism (parent_infant.py) ported with the same rules and constants (infant r(t) =
s + (1 - s) min(1, t/M), M = 300; blocked acts -> REST; battery reading r*true + (1-r)*0.88; parent help rule with
KIN = 0.5 and Test 18 affordability; LOW 0.25, HORIZON 100, GIVE_COST 0.10, GIVE_EFF 0.8, DELAY 40, MAP_RANGE 2;
two-way map exchange when coupled; parent starts next to the infant). Built on t27_weloop.py and t26_brains.py
(unchanged). Individuals: the 3 Brain A and 3 Brain B individuals trained in Test 27 (paired world, all channels on),
reused with NO new training (as Test 19 reused the unchanged Tests 16-18 creature). Parent and infant are two copies of
the same individual. Brain B keeps learning online in each life (step 0.01). "Self-model off" = Test 26 NO_SELF lesion.

## Pilot (done; exploratory; seeds 28901-28920 x 3 individuals = 60 per cell; never reused)
Infant maturity: Brain A ALONE s=0 26/60, s=2/7 40/60; KIN s=0 53/60, s=2/7 59/60. Brain B ALONE s=0 0/60,
s=2/7 9/60; KIN s=0 31/60, s=2/7 43/60. Nothing changed afterwards. Note: Brain A with a kin parent is near ceiling
at s = 2/7, which limits the power of its KIN-vs-control contrasts; this is accepted, not tuned away.

## Confirmatory trials (changing world only, as Test 19)
- Seeds 28001-28080. Each seed is run once by each of the 3 individuals (paired across conditions).
- Cells at s = 2/7, M = 300 (primary family + self-model checks): n = 240 (seeds 28001-28080 x 3).
- All other cells: n = 180 (seeds 28001-28060 x 3).
- Cells per brain: dial sweep ALONE and KIN at s in {0, 1/7, ..., 1}; UNCOUPLED, NOKIN, KIN_SCRAMBLED, KIN_DELAYED,
  KIN_NOSELF at s = 0 and 2/7; maturation sweep ALONE and KIN at s = 2/7 with M = 150, 600; NEW: ALONE_NOSELF (infant
  self-model off) at s = 2/7 and s = 1, KIN_BOTH_NOSELF (parent and infant self-model off) at s = 2/7.
- Total 2 brains x (9 x 240 + 24 x 180) = 12,960 family trials. No exclusions; nothing added or re-run.

## Power (results/power_analysis.json; Fisher, alpha 0.05/7)
n = 240 per arm: 0.88 for 15 -> 30%, 0.94 for 40 -> 60%, 0.81 for 85 -> 95%; the original primary effects (~30-40 points)
have power ~1.0. n = 180: 0.74 / 0.86 / 0.65 respectively.

## Hypotheses (Test 19's, re-registered per brain)
P1 KIN > ALONE and KIN > UNCOUPLED. P2 KIN > KIN_SCRAMBLED and > KIN_DELAYED. P3 KIN > NOKIN (kin stake needed).
P4 (thesis) KIN > KIN_NOSELF. P5 DIAL: survival rises smoothly with s, alone and with a kin parent.
Primary family per brain (infant alive at maturity = life step 300; s = 2/7; two-sided Fisher exact; Holm over 7):
KIN vs ALONE; KIN vs UNCOUPLED; KIN vs NOKIN; KIN vs KIN_SCRAMBLED; KIN vs KIN_DELAYED; KIN vs KIN_NOSELF; UNCOUPLED vs ALONE.
Secondary families (each its own Holm): the same 7 at s = 0; parent alive at 800, KIN vs UNCOUPLED at s = 0 and 2/7;
KIN vs ALONE at each of the 8 levels; KIN vs ALONE at M = 150 and 600.
Dial vs cliff: Test 19's rule unchanged (fits_common.py; weighted linear / logistic / step fits; width CI from 1,000
bootstrap resamples within level, using each level's actual n; SHARP if BIC(lin)-BIC(logi) >= 10 and upper CI of
w <= 0.10; STEEP-CONTINUOUS if BIC diff >= 10 and w <= 0.35; SMOOTH otherwise; FLAT if total rise < 10 points).
Wilson 95% CIs everywhere.

## Secondary pre-registered check of Test 27's finding (Brain B: removing the self-model raised survival)
Family (own Holm over 5, per brain; two-sided Fisher): ALONE_NOSELF vs ALONE at s = 2/7 (maturity); ALONE_NOSELF vs ALONE
at s = 1 (maturity, and alive at 800); KIN_BOTH_NOSELF vs KIN at s = 2/7; KIN_NOSELF vs KIN at s = 2/7 (parent only).
Prediction for Brain B: no-self-model > with-self-model in the infant-self-model comparisons (first four). For Brain A
the same comparisons are run with no directional prediction (Test 27: n.s., same direction).

## Replication rule (fixed now)
Per primary comparison and brain vs Test 19: same significance (Holm < 0.05), and the same direction if significant ->
"replicated"; original significant but new not -> "not replicated"; original n.s. but new significant -> "NEW:
significant". P5 replicated if the verdict is SMOOTH for both curves. Descriptive replication checks: parent cost
n.s.; live-sense gives go to infants truly below 0.25; scrambled/delayed gives mostly fail.
