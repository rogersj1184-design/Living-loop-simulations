# Test 31 - the leisure world (Dec 14, 2026)

Pre-registered: PLAN.md SHA-256 50b4fe9c6650e7b64fa2ae5ca1d176b955491a21c847d517de88cb90af4c9321 (verified unchanged before the run).
Confirmatory run: seeds 20000-20059, 1,440 trials (code/t31_run.py). Analysis: code/t31_analyze.py -> results/t31_analysis.txt.
Deviations from PLAN: none in design, outcomes, tests, or seeds. Permutation p-values use the (1 + count) / (1 + nperm) correction.
Added after approval, clearly labeled: building per non-LOOK action and per-component breakdowns (exploratory).
Cache-eat battery gain is 0.10 x cache eats (the extra +0.10 battery per cache eat), so it tracks cache eats exactly.

Credits: James Earl Rogers IV (author, idea); Nori (AI research partner), design, implementation, analysis; Gem, design reviewer.

## Wording note (Dec 14, 2026, after review; numbers unchanged)
The LOOK-adjusted building figure (A3: core_plus_three 0.038 vs capacity_control 0.020 external, 0.063 vs 0.026
curiosity) is not evidence of "more deliberate" building. It reflects a different action mix: core_plus_three uses
LOOK about 5-8x less, so the small denominator inflates the ratio. capacity_control leads on builds per non-LOOK
action and on total builds + deposits (A3 external 6.6 vs 1.5). Fair summary: core_plus_three wanders wider, has
more action variety, and takes better care of itself (A0 battery deaths 9/6 vs 19/26); capacity_control builds and
uses caches far more. Test 31 is a clean negative / boundary result for solitary leisure. See the note at the end
of results/t31_analysis.txt.
