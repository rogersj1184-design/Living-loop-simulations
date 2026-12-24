# Test 25-nb: the hard world (Test 25) with different brains - PRE-REGISTERED PLAN
(written Dec 23, 2026, ~7:10 PM PT, BEFORE any confirmatory training or trial)

SHA-256 of this file goes in PLAN.sha256 immediately after writing; SHA-256 of every code file goes in CODE_HASHES.txt
at the same time. Nothing below is changed after the hash.

## Question
Test 25 (original brain) found that in the hard world (changing bodies, lagging hunger, harsh seasons) removing the
self-model cut survival from 7.8% to 0.2% (Fisher p 5.6e-10). The benefit came mainly from the self-model's estimate of
current energy from the delayed gauge. Does this hold for Brain A (evolved RNN) and Brain B (TD learner) from Test 26?

## Port (code/nb_brains.py, code/nb_runner.py)
- Test 23 world and ambition as ported for Test 23-nb (11 actions, shelter/path/store senses), checked identical to the
  original physics with identical action sequences.
- Hardships exactly as test25-hard-world/code/run_t25.py: aging and injuries (AGE_SCALE, INJ_SCALE), lagging hunger
  (LAG 8, noise sd 0.02), winters (WINTER_LEN 20; hard_severe 60, AGE/INJ 0.5). Constants unchanged.
- Lagging hunger: the controller's battery reading is the delayed noisy gauge. Self-model ON and loop closed: the reading is
  the Test 25 self-model estimate (dead reckoning from the last 4 gauge readings plus learned effects of its own actions;
  SelfModel25 estimator ported). Otherwise: the raw delayed gauge. Energy sense off would override to 0.88 (not used here).
- Winter-now cue: one extra always-on input (as every original creature received it).
- NOT ported (original controller parts): committed planner, HOLD plans, seasonal forecast. The new brains must find any
  storing / sheltering themselves.
- Self-model off = Test 26 NO_SELF lesion (self-model not updated or used; with lag, raw delayed gauge).

## Training
- Brain A: 3 GA runs (ids 1-3) evolved in the HARD world, Test 26 GA settings.
- Brain B: 3 learners (chains 1-3), 300 lives, trained in the EASY world (Test 24 world, no hardships), then tested in
  every world. Reason (pilot): Brain B trained in the hard world never learned to eat (0% survival in its last 100
  training lives; 0/40 on pilot seeds, even in the easy world).
- Training seeds: A 5,250,000 + run*100,000 + gen*100 + k; B 6,250,000 + chain*10,000 + i.

## Pilot (done, exploratory, seeds 95501-95540, never reused)
Round 1 (A and B trained in hard world): FULL survival A easy 23/40, hard 21/40, hard_nolag 8/40; B 0/40 in all three.
Exploratory diagnostic (pilot seeds, FULL and, for the easy-trained B, also NO_SELF): B trained in easy 13/40 easy;
B trained 600 lives in hard 7/40 hard; B trained in hard_nolag 7/40. Round 2: B retrained in the easy world (same as the
diagnostic, identical weights): FULL easy 13/40, hard 7/40, hard_nolag 11/40. Disclosure: the diagnostic also printed
NO_SELF for the easy-trained B (easy 1/40, hard 4/40, hard_nolag 7/40); the training-world choice was made from FULL survival.

## Confirmatory trials
- Seeds 55101-55250 (150 seeds); each seed is run once by each of the 3 individuals = 450 lives per arm.
- Worlds: easy, hard, hard_severe, hard_nobody, hard_nolag, hard_noseason. Arms: FULL, NO_SELF.
- 2 brains x 6 worlds x 2 arms x 450 = 10,800 lives. Disjoint from all earlier seeds and training seeds.
- No exclusions; nothing added or re-run after results.

## Analysis (per brain)
- PRIMARY (one test, alpha 0.05): survival at 800, FULL vs NO_SELF in the hard world, Fisher exact two-sided; Wilson CIs;
  risk difference with Newcombe CI. CONFIRMED if p < 0.05 and FULL higher; otherwise NOT CONFIRMED (a significant reversal
  is reported as such).
- INTERACTION (pre-specified): logistic regression on easy + hard: survived ~ self_on + hard + self_on x hard, Wald z on the
  interaction; difference-in-differences with normal 95% CI.
- SECONDARY (Holm over 5): FULL vs NO_SELF survival in easy, hard_severe, hard_nobody, hard_nolag, hard_noseason.
- Descriptive: thriving, comfort, banked, % life on shelter, investment acts, life steps, withdrawals, per-individual counts.
Original Test 25: primary confirmed; easy +4.9 pts (n.s.); hard_severe, hard_nobody, hard_nolag, hard_noseason all
significant in favour of FULL; logistic interaction p 0.001, absolute DiD +2.7 pts (CI -3.6 to 8.9).
