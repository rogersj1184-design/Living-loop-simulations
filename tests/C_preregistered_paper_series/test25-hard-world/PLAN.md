# Test 25 — The hard world: does the self-model pay off when body signals alone are not enough? — PRE-REGISTERED PLAN
Written Dec 10, 2026 (PT). SHA-256 in PLAN.sha256; code hashes in CODE_HASHES.txt, both recorded BEFORE the confirmatory run. No changes after the hash.

## Hypothesis
Tests 17-24 found no reliable effect of the self-model on survival. James's idea: the worlds were too easy; the self-model should matter when body signals alone are
not enough. **H1 (primary):** in the hard world, survival to life step 800 differs between the full loop and the self-model-off loop (expected: full higher).
**H2 (interaction):** the self-model's survival benefit is larger in the hard world than in the easy (Test 24) world.

## Simulator
Test 23/24 world and agents (living_loop_t23.py: stores/paths/shelter, ambition utility, committed planner H = 100, changing "survivable" world, 800-step life, Scout /
Guardian / Buddy temperaments). living_loop_t25.py + self_model_t25.py are generated/derived from it; **with all three hardships off the code reproduces Test 24
exactly** (checked: survival, life steps and investment acts identical on 12 of 12 Test 24 lives). New behaviour is gated by switches.

## Three hardships (hard world = all three)
1. **Changing bodies (runner-level).** Aging: by the end of an 800-step life, move drain +50%, food gain −25%, move-failure probability +0.10, all × AGE_SCALE
   (linear in life step). Random injuries: each step, probability 0.006 × INJ_SCALE of an injury lasting 40 steps: move-failure +0.30 and move drain ×1.4.
   The pre-existing step-250 degradation stays. Creatures see none of this directly; the self-model relearns its costs from experience.
2. **Lagging hunger.** In life the energy gauge reads the true battery from 8 steps ago plus Gaussian noise (sd 0.02). The womb is unaffected.
   - Self-model OFF: the controller uses the raw delayed noisy gauge as its battery.
   - Self-model ON: the controller uses the self-model's estimate (below).
3. **Harsh seasons.** Life begins in a summer of 150 steps; then winters of WINTER_LEN steps (food gives zero energy) alternate with 150-step summers. All creatures
   receive a perceptual "winter now" cue; nothing else about the season is given.

## What the self-model does (the mechanism; only these parts differ between arms)
All learned from the creature's own history and actions, using the delayed gauge:
- **Own-cost learning.** From each gauge change, aligned to the action taken 8 steps earlier, it learns its battery cost of moving, resting, other acts, the gain from
  eating (separately for summer and winter), the effect of build/deposit/withdraw acts, and the eating-bout rhythm (steps between meals, energy per meal).
  Relearning is continuous (rate 0.05) so aging and injuries change its numbers; abilities are NOT extrapolated into the future (only relearned).
- **Current-state estimator (predict before it feels).** Estimated battery now = average over the last 4 gauge readings of (reading + modelled battery effect of the actions taken since that reading).
- **Seasonal forecast.** From the winter cue it learns summer length, winter length and the winter/summer income ratio (first winter observed; later winters forecast).
- **Energy projection for the planner.** Projected battery over the next H = 100 steps (drain per step, meal refills, income scaled by the forecast season). The planner uses it
  (via the marginal comfort of energy at each future time) to value BANK, WITHDRAW, SHELTER, PATH and HOLD plans. With the self-model off the planner assumes energy stays as it is now,
  and the self-model's Test 17 action adjustments are off (as in Tests 23-24).
**Planner changes shared by all arms in seasonal worlds:** (a) new **HOLD** plan (go to the best site by stored energy and shelter, rest there through winter, withdraw when battery < 0.55);
its value = energy saved vs wandering × the marginal comfort of energy at the end of a wandering winter + site reserve − travel; (b) BANK gets a value for energy needed later (zero extra
when the projection is flat); (c) a BANK plan never deposits from a battery below 0.6.

## Calibration pilot (labelled PILOT; FULL arm only, arm contrast never examined; seeds 9301-9430, never reused)
Rule fixed in advance: take the hardest config (largest WINTER_LEN, then INJ_SCALE, then AGE_SCALE) whose FULL survival is in [20%, 40%]; if none, the config closest to 30%.
Round 1 (WINTER_LEN 60/90/120 × AGE 0.5/1.0), round 2 (30/45/60 × 0.25/0.5) and round 3 (20/40 × (age, injury) 0.25/0.25, 0.25/0.5, 0.5/0.5; 90 lives each) all gave FULL survival
below 20% (best 18.9%). Round 3 pick (closest to 30%): **WINTER_LEN = 20, AGE_SCALE = 0.25, INJ_SCALE = 0.25, LAG = 8** (FULL 18.9%). LAG = 8 was set before the pilot and not varied.
**Honest consequence:** the calibrated winters are short (20 steps) and the aging/injuries mild; in this simulator stronger hardships push FULL below 15%. To test a harsher setting anyway,
a second pre-registered world **hard_severe** (WINTER_LEN 60, AGE_SCALE 0.5, INJ_SCALE 0.5; FULL survival about 7% in the pilot) is run as a secondary.
**Disclosure:** before the pilot, debugging runs on seeds 9201 and 9901-9902 looked at both arms, including one with LAG = 12 where the self-model-off creature died at step 29 (the raw gauge
was too stale). That is why LAG was lowered to 8. No confirmatory seed was used.

## Arms and seeds
Worlds: easy (no hardship = Test 24 world), hard, hard_severe, hard_nobody (hard without bodies), hard_nolag, hard_noseason. In each: FULL vs NO_SELF (use_self_model = False).
Seeds **10001-10150 (150 seeds) × 3 temperaments = 450 lives per arm**; 12 arms, 5,400 lives, about 7 minutes. Disjoint from all earlier seeds (6001-6060, 7001-7060, 8001-8060, 9001-9120, 9201, 9301-9430, 9901-9972).
Lives are treated as independent in the tests (the two arms share seeds, as in earlier tests).

## Power
Primary, Fisher exact two-sided α = 0.05, n = 450 per arm (simulated): FULL 19% vs NO_SELF 10% → 97%; vs 12% → 80%; vs 14% → 50%; vs 17% → 12%.
Interaction (logistic Wald): an interaction equal to a difference-in-differences of 10.5 risk-difference points has 80% power; if the hard-world gap is 9 points (19% vs 10%) and the easy-world gap is
Test 24's 3.9 points, the interaction has only about 28% power. A null interaction therefore cannot rule out a modest interaction.

## Endpoints and analysis
- **PRIMARY (one test, α = 0.05, no correction):** survival at 800 steps, FULL vs NO_SELF in the **hard** world; Fisher exact two-sided; Wilson 95% CIs; risk difference (FULL − NO_SELF) with Newcombe-Wilson 95% CI.
  Verdict: REPLICATED-IN-HARD-WORLD (i.e. CONFIRMED) if p < 0.05 and FULL higher; otherwise NOT CONFIRMED (a significant reversal would be reported as such).
- **INTERACTION (second pre-specified test, α = 0.05):** logistic regression on easy + hard worlds: survived ~ self_on + hard + self_on×hard + temperament dummies (Scout reference); Wald z-test on the
  self_on×hard coefficient, two-sided. Also reported: the difference-in-differences of risk differences with a normal-approximation 95% CI. (Not corrected for the primary; stated as a separate pre-specified hypothesis.)
- **Secondary (Holm over 5, Fisher survival FULL vs NO_SELF):** easy; hard_severe; hard_nobody; hard_nolag; hard_noseason. Plus, descriptive: interaction logistic for hard_severe vs easy.
  Reading of the ablation pairs: if removing one hardship shrinks the gap, that hardship carries the self-model benefit.
- **Descriptive secondaries in hard (uncorrected, labelled):** thriving (comfort fraction ≥ 0.5; Fisher), comfort fraction, mean energy banked, % life on shelter, investment acts, life steps, gauge error
  (|controller's battery − true|), winters survived, battery and reserve at the first winter onset (MWU or Fisher).
- Report plainly whatever happens. Draft manuscript wording only if the primary is confirmed. The manuscript will not be edited.
