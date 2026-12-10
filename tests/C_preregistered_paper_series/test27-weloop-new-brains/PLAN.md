# Test 27 plan - Test 18's we-loop with the new brains (written 2026-12-10 ~4:55 AM PT, BEFORE confirmatory training or trials)

SHA-256 of this file goes in PLAN.sha256 right after writing; code hashes in CODE_HASHES.txt at the same time.

## Question
Test 18 (original hand-designed brain) found: two-way coupled pairs 31.1% vs uncoupled solo pairs 20.0% (Holm p=0.13,
pre-registered test failed); one-way 27.8% (n.s.); scrambled (33.9%) and delayed (32.8%) partner sensing did as well as
live sensing, so the (non-significant) lift went with the shared place-memory channel; helping was rare and, when
sensing was live, targeted at needy partners; the self-model had no effect. Do these findings hold with the Test 26
brains (A = evolved recurrent network; B = linear TD learner)?

## Code (frozen)
code/t27_weloop.py: Test 18's coupling (weloop.py) ported unchanged in rules and constants (LOW 0.25, HORIZON 100,
GIVE_COST 0.10, GIVE_EFF 0.8, V_RATE 0.01, MAP_RANGE 2, DELAY 40, range margin 8) onto t26_brains.py (Test 26, unchanged).
Forced differences, listed in the docstring: reserve 0.43 (caution 0.5; no temperaments); no sociability/skin term;
pairs are two copies of one trained individual; "self-model off" = Test 26 NO_SELF lesion. Same pair protocol
(separate wombs, move order alternates, rng scheme, pushes, world changes) and same 7 conditions:
SOLO, SOLO_NOSELF, ONE_WAY, TWO_WAY, TWO_WAY_NOSELF, TWO_WAY_SCRAMBLED, TWO_WAY_DELAYED.

## Training (paired world, all channels available)
- Brain A: 3 independent GA runs (ids 1-3), same GA as Test 26 (40 gens, pop 32, 3 worlds, elitism 8, sd 0.08),
  evolved in TWO_WAY pairs (live sense, self-model on), changing world; fitness = mean over both pair members of
  (steps alive / 980 + survived). Seeds 7,000,000 + run*100,000 + gen*100 + k.
- Brain B: 3 independent learners (chains 1-3), 300 TWO_WAY pair-lives each; both members start from shared weights,
  learn online (step 0.02, then 0.01 for the last 30%), weights averaged after each life. Seeds 8,000,000 + chain*10,000 + i.
- In test lives Brain B keeps learning online (step 0.01), as in Test 26.

## Pilot (done; exploratory; seeds 27901-27940 + smoke seed 27999, never reused)
One A (id 900) and one B (chain 900), trained as above. Pair survival, changing world, 40 pairs: A SOLO 12, TWO_WAY 16;
B SOLO 6, TWO_WAY 15. Zero successful gives in all four. Only SOLO and TWO_WAY were piloted; nothing was changed afterwards.

## Confirmatory trials
- Changing ("survivable") world: seeds 27001-27300, n = 300 pairs per condition per brain (primary).
- Static ("hard") world: seeds 27001-27150, n = 150 pairs per condition per brain (secondary).
- Seed i is run by individual i mod 3 in every condition. 2 brains x 7 conditions x 450 = 6,300 pair trials.
- No trials excluded; no conditions added or re-run after results.

## Power (results/power_analysis.json; Fisher, alpha 0.05/6)
n = 300 per arm: power 0.66 for the original 11-point lift (20% -> 31%), 0.92 for 15 points (from 20%), 0.98 for 20
points (from 30%). The original n = 180 had power 0.36 for its own observed lift.

## Hypotheses (Test 18's, re-registered per brain)
P1 TWO_WAY > SOLO. P2 ONE_WAY > SOLO. P3 TWO_WAY > TWO_WAY_SCRAMBLED (P3a) and > TWO_WAY_DELAYED (P3b).
P4 TWO_WAY > TWO_WAY_NOSELF (and the self-model effect is larger in TWO_WAY than SOLO).
Primary family per brain (pair survival, changing world; two-sided Fisher exact; Holm over 6): TWO_WAY vs SOLO; ONE_WAY vs
SOLO; TWO_WAY vs TWO_WAY_NOSELF; TWO_WAY vs SCRAMBLED; TWO_WAY vs DELAYED; SOLO vs SOLO_NOSELF.
Secondary families per brain (each its own Holm): the same 6 on individual survival (approximate: pair members are not
independent); the same 6 on static-world pair survival; % pairs with >= 1 successful give (TWO_WAY vs SCRAMBLED, DELAYED,
NOSELF; ONE_WAY vs TWO_WAY). Descriptive: gives, needy gives (partner truly < 0.25), failed gives, help-moves and how many
truly closed distance, partner-sourced meals, ONE_WAY includer vs non-includer, self-model interaction with 95% bootstrap
CI (2,000 resamples of seeds). Wilson 95% CIs on all proportions.

## Replication rule (fixed now), per primary comparison and brain
Original significance (Holm < 0.05) vs new: same significance, and same direction if significant -> "replicated";
original n.s. but new significant -> "NEW: significant"; original significant but new n.s. -> "not replicated".
All six original primary comparisons were n.s., so "replicated" here means "also not significant".
Descriptive replication checks (not tests): helping rare (< 10% of TWO_WAY pairs give); live-sense gives mostly to needy
partners (> 75%) while scrambled gives mostly miss; partner-sourced meals similar across the three TWO_WAY variants.
