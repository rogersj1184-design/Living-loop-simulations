# Test 29 - Test 20 (evolution of care) replicated with Brain A and Brain B: pre-registered plan
Written 2026-12-10 ~5:41 AM PT (exact save time = file timestamp and the hash's creation), BEFORE any confirmatory run.
SHA-256 of this file in PLAN.sha256; code, allocation and model hashes in CODE_HASHES.txt.

## Done before this plan (exploratory, labelled)
- Timing test (t29_timing.py): 2 x 48 single families, seeds 2990000-2990023 (pilot base). ~0.04-0.05 s wall per family.
- Pilot (t29_run.py, pilot/pilot_alloc.json): 2 replicate populations x 4 conditions x 2 brains x 30 generations, seed base
  29900 (reps 29900-29901). Never reused. 5,760 families in 250 s (0.0434 s/family wall on Pool(6)). Pilot results
  (pilot/results/) are NOT part of any test. Nothing in the model was changed after the pilot; afterwards I only added a
  logged column (survK = mean K of the survivors) needed for the new secondary, and wrote the analysis and chart code.
- Power analysis (t29_power.py, results/power_analysis.json), effect = the ORIGINAL Test 20 effect (EVOLVE final K
  bootstrapped vs DRIFT; established 5/12 vs 1/12). At the strictest Holm step (alpha 0.05/6) / at alpha 0.05:
  n=12: MWU 0.08/0.27, Fisher 0.08/0.31 (the original had ~8-30% power);  n=30: MWU 0.34/0.62, Fisher 0.55/0.83;
  n=40: MWU 0.50/0.75, Fisher 0.78/0.92. So even n=30 is only moderately powered for an effect as small as the
  original's; a larger effect (the pilot hints Brain B's may be larger, but 2 replicates cannot estimate it) is well powered.

## Compute allocation (fixed now; budget ~45 min on 6 cores)
Projected cost = populations x 360 families x 0.0434 s. Brain B is prioritised (where kin care helped most in Test 28):
- Brain B: EVOLVE 30, NONKIN 30, DRIFT 30, S1 12 replicate populations.
- Brain A: 12 per condition (the original's size; labelled as original-power).
Total 150 populations x 30 generations x 12 families = 54,000 family trials, projected ~39 min. Whatever the run
takes, nothing is cut or extended afterwards; the actual time is reported.

## Model (code/t29_evo.py + t29_run.py) = Test 20's model with the new brains
- The family trial is Test 28's port of Test 19 (t28_family.run_family, unchanged) with KIN = the caregiver's gene K.
  L.LIFE_STEPS = 300: one generation = one rearing period (infant maturity), changing world, independent world per family.
- Controller weights FIXED: the 3 Test 27 individuals per brain (copies). The individual playing a family rotates with
  the family seed (1 + seed % 3), not heritable (as Test 20's temperament rotation). Parent and infant are copies of it.
  Brain B's online learning within a life is never inherited.
- Wright-Fisher, N = 12 adults, 30 generations, K starts at 0; child K = |parent K + Normal(0, 0.05)|.
  Survivors = adults alive at step 300 + newborns alive at step 300; next generation = 12 draws with replacement;
  none -> extinction. Nothing rewards helping directly. Self-model on throughout.
- Conditions: EVOLVE (s = 2/7, own child); S1 (s = 1, own child); NONKIN (s = 2/7, adult raises the child of a random
  other adult via a fresh derangement each generation; the child carries its genetic parent's gene); DRIFT (s = 2/7, own
  child, the sim uses KIN = 0 for everyone, so K is neutral).
## Seeds
Main seed base 29001: replicate r -> family seed = (29001 + r) * 100000 + gen * 100 + slot (common random numbers across
conditions and brains); evolution rng = default_rng([29001 + r, 999, condition index, brain index]). Pilot base 29900.

## Hypotheses (the ORIGINAL Test 20 predictions, pre-registered per brain)
H1 EVOLVE > DRIFT, H2 EVOLVE > S1, H3 EVOLVE > NONKIN, each in fraction of replicates with care ESTABLISHED and in
final mean K. Expected: S1 ~ DRIFT, NONKIN ~ DRIFT. (Original Test 20 result: none supported; EVOLVE 5/12 vs DRIFT 1/12,
Holm 0.93; NONKIN rose similarly; inconclusive and underpowered.)
## Outcomes and fixed definitions (as Test 20)
- Final mean K per replicate (population mean after generation 30). Care ESTABLISHED if final mean K >= max(0.20, 95th
  percentile of that brain's DRIFT replicates' final mean K) (numpy percentile, linear).
- Extinct replicates count as not established and are excluded from K tests (reported).
## Analysis (fixed; code/t29_analyze.py; per brain, separately)
- PRIMARY (Holm over 6 per brain): fraction established, two-sided Fisher exact, EVOLVE vs DRIFT, vs S1, vs NONKIN; final
  mean K, two-sided Mann-Whitney U, EVOLVE vs DRIFT, vs S1, vs NONKIN. A prediction is SUPPORTED if Holm p < 0.05 in the
  predicted direction (EVOLVE higher). "Replicates Test 20" is recorded per test as whether the answer (supported or not)
  is the same as the original's (not supported in all 6).
- SECONDARY (Holm over 4 per brain): final K S1 vs DRIFT; final K NONKIN vs DRIFT (MWU); EVOLVE infant maturation in
  generations 1-5 vs 26-30 (replicate-level paired Wilcoxon); NEW: selection differential (per generation, mean K of the
  survivors minus mean K of the adults; averaged per replicate over the 30 generations), EVOLVE vs DRIFT (MWU).
- DESCRIPTIVE "does more power change the answer?": the same 6 primary tests on replicates 0-11 only (the original's
  size), with the threshold recomputed from those DRIFT replicates. Reported, not tested.
- Wilson 95% CIs on all proportions (fraction established; pooled maturation, labelled pooled). Targeting (share of
  successful gives to an infant truly below 0.25; failed gives), survivors and adult survival are descriptive.
  Anything else is exploratory and labelled.
