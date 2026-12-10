# Test 19 - parent-infant ("staircase") loop: pre-registered plan
Written 2026-12-10 shortly after 12:40 AM PT (the exact save time is the file's timestamp), BEFORE any Test 19
trial. SHA-256 in PLAN.sha256, written right after this file. Allowed before the main run: one crash/sanity smoke
test on seed 9101 (not in the main set), labelled exploratory, for code errors only. No constant below may change
after it except to fix a bug, which would be reported as a deviation.

## Question (James)
A newborn's loop cannot fully regulate itself; does co-regulation by a caregiver loop keep it alive, and as the
infant's self-regulation at birth rises, does survival rise smoothly (dial) or jump at a threshold (cliff/staircase)?
James leans DIAL. (Dec 1-2 runs: weakness was gradual, lateness and coverage gaps were cliffs.)

## Code
code/parent_infant.py on top of code/weloop.py (Test 18) and code/living_loop_t17.py (Tests 16-17 simulator,
reproduces Study 2 exactly). Full mechanism in the parent_infant.py docstring. Summary:
- Infant self-regulation r(t) = s + (1 - s) * min(1, t/M). With probability 1 - r its own chosen action is replaced by
  REST; its controller reads battery as r*true + (1-r)*0.88. Gestation is unchanged (impairment starts at birth).
- Parent = full-loop creature with the Test 18 help rule plus an EXPLICIT HAND-DESIGNED KIN ASSUMPTION:
  benefit = (V_share * 100 + KIN) * P_loss, KIN = 0.5 battery units (stand-in for kin selection; NOT a welfare
  or comfort term). NOKIN condition (KIN = 0) tests whether the stand-in is needed.
- In coupled conditions the infant also copies the parent's newer place memory within 2 cells.
Constants fixed now: M = 300 life steps (maturity), KIN = 0.5, and Test 18 values LOW 0.25, HORIZON 100,
GIVE_COST 0.10, GIVE_EFF 0.8, DELAY 40, MAP_RANGE 2. World: survivable changing world only (static not run).

## Seeds and sampling
Seeds 4001-4060 x 3 temperaments (Scout, Guardian, Buddy; parent and infant share the temperament) = 180 families
per cell. rng: world rng(seed); parent [seed,1]; infant [seed,2]; scramble [seed,3]; infant impairment [seed,4].
ALONE infants keep the original scripted companion (as the solo creature always had); with a parent, the parent
replaces it.

## Conditions
- Dial sweep: s in {0, 1/7, 2/7, 3/7, 4/7, 5/7, 6/7, 1} for ALONE and KIN (2 x 8 x 180 = 2,880 trials).
- Main contrasts at s = 0 and s = 2/7: UNCOUPLED (parent nearby, no coupling), NOKIN, KIN_SCRAMBLED, KIN_DELAYED,
  KIN_NOSELF (parent self-model off) (5 x 2 x 180 = 1,800). ALONE and KIN at these levels come from the sweep.
  (No separate "one-way" cell: every coupled condition here is one-way, parent includes infant.)
- Secondary maturation-speed sweep at s = 2/7: M in {150, 600} for ALONE and KIN (720); M = 300 from the sweep.
Total 5,400 trials.

## Outcomes
Primary: infant alive at life step M (maturity). Secondary: infant alive at 800; parent alive at 800 (parent cost);
parent energy given; gives, gives to an infant truly below 0.25 (targeting), failed gives, help-moves that
really closed distance.

## Predictions
P1 KIN > ALONE and KIN > UNCOUPLED at s = 0 and 2/7. P2 KIN > SCRAMBLED, > DELAYED. P3 KIN > NOKIN (the kin stake is
needed; my expectation: Test 18 learned value alone rarely triggers help because an infant contributes little map
knowledge). P4 (thesis) KIN > KIN_NOSELF. P5 James: dial (SMOOTH) with and without a parent.

## Analysis (fixed)
Primary family (s = 2/7, infant maturity, n = 180 per arm, two-sided Fisher exact, Holm over 7): KIN vs ALONE;
KIN vs UNCOUPLED; KIN vs NOKIN; KIN vs KIN_SCRAMBLED; KIN vs KIN_DELAYED; KIN vs KIN_NOSELF; UNCOUPLED vs ALONE.
Secondary families (own Holm each): the same 7 at s = 0; parent survival at 800, KIN vs UNCOUPLED at s = 0 and 2/7
(2 tests); KIN vs ALONE at each of the 8 sweep levels (8 tests); maturation sweep KIN vs ALONE at M = 150 and 600.
Wilson 95% CIs everywhere.
Dial vs cliff (per curve: ALONE, KIN; and the KIN - ALONE difference descriptively): y = maturity proportion at the
8 levels, se = max(sqrt(p(1-p)/180), 0.01). Fit weighted linear (2 par), logistic (4 par: lo, hi, c0, k) and free
step (3 par) as in fits_common.py (Tests 15-17). 10-90% width w = 4.394/k in dial units; 95% CI from 1,000 bootstrap
resamples of families within each level. Rule (same as Tests 15-17): SHARP (cliff) if BIC(linear) - BIC(logistic)
>= 10 and upper CI of w <= 0.10; STEEP-CONTINUOUS if BIC diff >= 10 and w <= 0.35; SMOOTH (dial) otherwise.
Resolution caveat stated now: levels are 1/7 = 0.143 apart, so a w below ~0.14 cannot be resolved; a jump between
two adjacent levels would show as w at the grid floor with a wide CI. Descriptive staircase index: largest rise
between adjacent levels as a share of the total rise. Curve flat (total rise < 10 points) -> verdict "FLAT".
Nothing else is tested; anything else is exploratory.
