# Test 18 - the "we-loop": pre-registered plan
Written 2026-12-10 ~12:20 AM PT, BEFORE any Test 18 trial. SHA-256 in PLAN.sha256, written right after this file.
Allowed before the main run: a crash/sanity smoke test on seeds 9001-9002 (not in the main set), labelled
exploratory, used only to catch code errors. No constant below may change after it except to fix a bug,
which would be reported as a deviation.

## Question
If two creatures' self-correcting loops include each other (each senses the other's energy gauge and
position, and they can exchange place memory), does helping emerge with no helping reward and no empathy
rule, and does it improve survival? Does the self-model matter in this social setting, when it did not alone?

## Code
code/weloop.py on top of code/living_loop_t17.py (Tests 16-17 simulator, all switches at Study 2 defaults;
that simulator reproduced 240 Study 2 trials exactly). The single creature, world, body and parameters are
unchanged. The coupling is fully described in the docstring of weloop.py. Fixed constants (set now, not tuned):
LOW = 0.25 (partner gauge below which loss is likely), HORIZON = 100 steps, GIVE_COST = 0.10 battery,
GIVE_EFF = 0.8 (partner receives 0.08), V_RATE = 0.01, MAP_RANGE = 2 cells, DELAY = 40 steps, range margin 8.
The ONLY value in the help decision is the helper's own expected energy (V_share = learned average of its own
energy gained from partner-sourced food). The partner's welfare is not a term anywhere. Hand-designed parts
(stated plainly): the decision formula, the GIVE action and its costs, and the map channel.

## Design
- Pairs of the same temperament (Scout, Guardian, Buddy), 60 seeds each: 3001-3060. Each creature gestates
  alone in its own womb (rng [seed,1] / [seed,2]); the life world comes from rng(seed); scramble noise from
  rng([seed,3]). Creature A starts at the usual start cell, B at the old companion camp. Move order alternates.
- The partner replaces the old scripted companion in ALL conditions (pre-existing skin + sociability terms).
- Conditions (7): SOLO (two full-loop creatures, no coupling); SOLO_NOSELF (same, self-model off);
  ONE_WAY (A includes B, B does not); TWO_WAY; TWO_WAY_NOSELF; TWO_WAY_SCRAMBLED (sensed gauge U(0,1),
  sensed position random each step); TWO_WAY_DELAYED (sensed values 40 steps old). The map channel is
  physical and identical in the three TWO_WAY variants; only the partner-state sense differs.
- Worlds: survivable changing world (primary) and static hard world (secondary). 7 x 180 x 2 = 2,520 pair trials.

## Outcomes
- Pair survival (both alive at life step 800) - PRIMARY. Individual survival (each creature) - secondary.
- Helping: successful gives, failed gives, help-moves, % of pairs with >= 1 successful give; directedness =
  share of gives made when the partner's TRUE gauge was < 0.25, share of help-moves that really reduced
  distance to the partner; V_share; partner-sourced food eats.

## Predictions (thesis)
P1 TWO_WAY > SOLO in pair survival. P2 ONE_WAY > SOLO. P3 TWO_WAY > TWO_WAY_SCRAMBLED and > TWO_WAY_DELAYED.
P4 TWO_WAY > TWO_WAY_NOSELF, and the self-model effect is larger in TWO_WAY than in SOLO.
My own honest expectation (not a test): helping will be rare, because V_share only grows when partner-sourced
food actually feeds the helper; the map channel alone may carry most of any benefit.

## Analysis (fixed)
Primary family (changing world, pair survival pooled over temperaments, n = 180 pairs per arm, two-sided Fisher
exact, Holm over 6): TWO_WAY vs SOLO; ONE_WAY vs SOLO; TWO_WAY vs TWO_WAY_NOSELF; TWO_WAY vs SCRAMBLED;
TWO_WAY vs DELAYED; SOLO vs SOLO_NOSELF.
Secondary (each its own Holm family): the same 6 on individual survival (n = 360 creatures; creatures in a
pair are not independent, so these p-values are approximate); the same 6 on pair survival in the static world;
% pairs with >= 1 successful give for TWO_WAY vs SCRAMBLED, DELAYED, NOSELF, and ONE_WAY vs TWO_WAY (4 tests);
ONE_WAY: includer A vs non-includer B survival (Fisher, plus exact McNemar as exploratory).
Self-model interaction: (TWO_WAY - TWO_WAY_NOSELF) minus (SOLO - SOLO_NOSELF) in pair survival, 95% bootstrap CI
(2,000 resamples of seed x temperament units), descriptive.
Wilson 95% CIs on every proportion. No trials excluded. No conditions added or re-run after seeing results.
Anything not listed here is labelled exploratory.
