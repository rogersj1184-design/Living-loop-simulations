# Test 24 — Confirmatory rerun: self-model off vs full loop — PRE-REGISTERED PLAN
Written Dec 10, 2026 (PT) before any Test 24 trial was run. SHA-256 in PLAN.sha256. No changes after the hash.

## Background / hypothesis
In Test 23 (seeds 8001-8060, n = 180 per arm) the self-model-off arm survived less than the full loop: 16.1% (29/180) vs 26.7% (48/180),
raw Fisher p = 0.020, Holm-adjusted p = 0.24 across 12 primary tests. It was the only lead, found after looking at the data.
**H1 (two-sided):** survival to life step 800 differs between FULL and SELF-MODEL OFF (expected direction: FULL higher).
**H0:** no difference in survival probability.

## Design (everything frozen from Test 23)
- Code: Test 23's living_loop_t23.py, self_model_t22.py, run_t23.py (SHA-256 of these three files recorded in CODE_HASHES.txt before the
  run). World ("survivable", changing), life length 800, ambition utility, committed planner (H = 100), stores/paths/shelter, temperaments
  Scout / Guardian / Buddy: all unchanged. Only two arms:
  - FULL = Test 23 "FULL" (dials: feelings on, self-model on, everything else default).
  - NO_SELF = Test 23 "NO_SELF" (use_self_model = False: no self-model action adjustments and no projected self for the planner).
- **Seeds 9001-9120 (120 seeds) × 3 temperaments = 360 lives per arm.** Disjoint from every Test 21-23 seed (6001-6060, 7001-7060, 8001-8060,
  smoke seeds 99xx other than 9001-9120). As in all earlier tests, a seed fixes the worlds and all randomness, and the two arms share seeds.
  The pre-registered test treats lives as independent (unpaired Fisher), as in Test 23.

## Sample size
Detecting 26.7% vs 16.1% (risk difference 10.6 points), two-sided alpha 0.05: normal-approximation n = 234 per arm for 80% power and
313 per arm for 90% power. Simulated Fisher-exact power: n = 300 → 87%, n = 360 → 92%. **Chosen n = 360 per arm (92% power at the Test 23
effect).** Compute is about one minute. Caveat stated in advance: a lead found by looking at many comparisons tends to overstate the true effect;
if the true difference is half as large (5 points) this n has only about 30% power, so a null result would rule out only large effects.

## Endpoints
- **Primary (single test, alpha = 0.05 two-sided, no multiplicity correction):** survival (alive at life step 800), Fisher exact test, FULL vs NO_SELF.
  Also reported: Wilson 95% CIs per arm; risk difference (FULL − NO_SELF) with Newcombe-Wilson 95% CI.
- **Verdict rule:** "REPLICATED" if p < 0.05 and NO_SELF is lower than FULL. "NOT REPLICATED" otherwise (including p < 0.05 in the opposite
  direction, which would be reported as a reversal). No other criterion.
- **Secondary (descriptive; Mann-Whitney or Fisher, raw p, labelled as uncorrected; Holm over the 6 for reference):** thriving (comfort fraction ≥ 0.5, Fisher);
  comfort fraction (MWU); mean energy banked in stores (MWU); percent of life on a shelter ≥ 0.25 (MWU); investment acts = shelter + path + deposit (MWU);
  life steps (MWU).
- **Pooled exploratory look (labelled EXPLORATORY, not a confirmation):** Test 23 + Test 24 combined (540 per arm): Fisher, Wilson CIs, risk difference.
  It is contaminated by the fact that Test 23's result is what motivated this test.

## Reporting
Report plainly whatever happens. If not replicated, say so, and treat the Test 23 signal as chance. Draft manuscript wording only if replicated.
