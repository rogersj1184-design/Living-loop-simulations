# Test 24 — Does the self-model lead replicate?  (Dec 10, 2026, PT)

**Answer: No. It did not replicate.**

In Test 23, creatures with the self-model switched off survived less than the full loop (16.1% vs 26.7%, raw p = 0.02, but p = 0.24 after correcting
for 12 comparisons). Test 24 reran exactly that one comparison with fresh seeds and twice the sample, with the rules written down and hashed first.

- Plan: PLAN.md, SHA-256 `344a94f0d84802de690231109aae5ab748557927c8385ce263eca8907b69adfb` (written and hashed before any run; unchanged).
- Code: Test 23's world, agents, ambition utility, committed planner and 800-step life, byte-identical (hashes in CODE_HASHES.txt).
- Sample: seeds 9001-9120 × 3 temperaments = 360 lives per arm, no overlap with Test 23's seeds. Power calculation: 313 per arm for 90% power at the
  Test 23 difference; 360 gives about 92%. Runtime 64 seconds.

## Primary result (survival to step 800)
| arm | survived | Wilson 95% CI |
|---|---|---|
| Full loop | 96/360 = 26.7% | 22.4–31.5% |
| Self-model off | 82/360 = 22.8% | 18.7–27.4% |

Fisher exact p = 0.26. Risk difference (full − self-model off) = 3.9 points, 95% CI −2.4 to +10.2 (includes zero). Verdict by the pre-registered rule: **NOT REPLICATED.**
The full loop landed on exactly the same 26.7% as in Test 23; the self-model-off arm came back up from 16.1% to 22.8%, so Test 23's gap was mostly a low draw for the self-model-off arm.

## Secondaries (descriptive, uncorrected p)
Thriving 38.6% vs 36.7% (p = 0.64). Comfort fraction 0.390 vs 0.401 (p = 0.63). Energy banked 1.48 vs 1.52 (p = 0.65). Investment acts 75.8 vs 76.4 (p = 0.80).
Life steps 408 vs 409 (p = 0.83). Time on shelter: 16.5% (full) vs 19.3% (self-model off), p = 0.024 raw, Holm 0.15 across the six — not significant, and in the
opposite direction to "self-model helps" (without the self-model creatures spent slightly MORE time sheltered). By temperament the full loop led for Guardian
(29% vs 18%) but not for Scout or Buddy; not a pre-registered analysis.

## Exploratory pooled look (Test 23 + 24, 540 per arm; NOT a confirmation)
Full 26.7% vs self-model off 20.6%, Fisher p = 0.022, risk difference 6.1 points (CI 1.0 to 11.1). This is contaminated, because Test 23 is the data that suggested the test.
Read it as "a possible small effect of a few points can't be ruled out", not as evidence. Pooled thriving: 38.0% vs 36.1% (p = 0.57).

## Plain-language conclusion
The self-model's apparent survival benefit in Test 23 was most likely chance. With 360 lives per arm the confirmatory test had about 92% power for the effect seen in
Test 23 and found a difference less than half that size, not distinguishable from zero. It cannot rule out a true effect of around 3–5 points (the CI reaches +10).
So the pattern across Tests 17, 21, 22, 23 and 24 stands: in these worlds only the closed loop, place memory and energy sense were necessary; the self-model never showed a reliable effect on survival or thriving.

## Files
PLAN.md · PLAN.sha256 · CODE_HASHES.txt · code/ (run_t24.py, analyze24.py, chart24.py, Test 23 sources) · data/raw_trials.csv · data/seeds.json ·
results/results_table.txt · results/stats_test24.json · results/test24_self_model_confirm_chart.png · test24_code_and_data.tar.gz
