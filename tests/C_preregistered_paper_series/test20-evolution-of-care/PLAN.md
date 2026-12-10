# Test 20 - evolution of care: pre-registered plan
Written 2026-12-10 ~1:10 AM PT (exact save time = file timestamp), BEFORE any Test 20 run. SHA-256 in PLAN.sha256.
Allowed before the main run (exploratory, labelled): a timing/crash smoke test of family_job on seeds 9201-9212
(not main seeds). Compute rule fixed now: if the smoke timing projects the main run above 25 minutes on 6 cores,
replicates are cut from 20 to 12 per condition (and nothing else changes); this is reported either way.

## Question
Test 19's kin stake K was hand-set (0.5). If K starts at 0 and is inherited with mutation, does care (K large
enough to trigger feeding of offspring) evolve and spread, with fitness coming only from survival and reproduction?

## Model (code/evo_care.py, on top of Test 19 parent_infant.run_family, unchanged)
- Wright-Fisher population of N = 12 adults per replicate, 30 generations. A generation = one rearing period of
  300 life steps (infant maturity) in the changing world; each adult raises one newborn in an independent copy of
  the world (a Test 19 family trial, parent help rule with KIN = the adult's gene K, Test 18/19 constants).
- Genome: K only (help threshold/cost willingness NOT made heritable - kept fixed at Test 18/19 values, to stay
  minimal and cheap). K starts at 0 in every individual. Child gene = |parent K + Normal(0, 0.05)| (reflected at 0).
- Survivors = adults alive at step 300 + newborns alive at step 300. Next generation = 12 draws with replacement
  from the survivors; none -> extinction. No fitness term for helping. Learning is not inherited.
- Temperament (Scout/Guardian/Buddy) rotates with the family seed; it is not heritable.
- Self-model on throughout (self-model on/off NOT run: not cheap enough, and Tests 17-19 found no effect).
## Conditions (20 replicate populations each)
EVOLVE (s = 2/7, own child); S1 (s = 1, own child); NONKIN (s = 2/7, each adult raises the child of a random other
adult via a fresh derangement each generation; child carries its genetic parent's gene); DRIFT (s = 2/7, own child,
the simulator uses KIN = 0 for everyone so K has no effect - neutral null).
## Seeds
Replicate r (0-19): family seed = (5001 + r) * 100000 + gen * 100 + slot (same across conditions: common random
numbers); evolution rng = default_rng([5001 + r, 999, condition index]).
## Outcomes and fixed definitions
- Final mean K per replicate (population mean after generation 30). Primary.
- Care ESTABLISHED in a replicate if final mean K >= max(0.20, 95th percentile of the DRIFT replicates' final mean K).
  (0.20 is where a parent feeds an infant whose gauge is below 0.125.)
- Infant maturation rate per generation; extinction; survivors per generation; targeting (share of successful
  gives that went to an infant truly below 0.25; failed gives).
## Predictions
EVOLVE > DRIFT, EVOLVE > S1, EVOLVE > NONKIN in final mean K and in fraction established. S1 and NONKIN ~ DRIFT.
## Analysis (fixed)
Primary family (Holm over 6): fraction established, two-sided Fisher exact (20 vs 20 replicates), EVOLVE vs DRIFT,
vs S1, vs NONKIN; final mean K, two-sided Mann-Whitney U, EVOLVE vs DRIFT, vs S1, vs NONKIN.
Secondary (Holm over 3): S1 vs DRIFT, NONKIN vs DRIFT (Mann-Whitney on final K), and EVOLVE infant maturation in
generations 1-5 vs 26-30 (replicate-level paired Wilcoxon). Wilson 95% CIs on all proportions (fraction established;
pooled maturation rates, labelled as pooled). Extinct replicates are counted as not established and excluded from K
tests (reported). Anything else is exploratory.
