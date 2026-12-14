# Test 30b - The "other three" with refined probes (Dec 14, 2026)

**Question.** Same as Test 30: do self, feelings, and replay (core_plus_three) add anything over a matched-memory capacity_control on three non-survival probes? Test 30b reruns the test with the confounds Gem raised after Test 30 fixed. Built from the fixed Test 30 code; ../test30-other-three is left untouched. See DESIGN.md.

**Registration note.** There is no hashed PLAN.md; the design is written in DESIGN.md, which was saved at about the same time as the analysis output.

## Design
- Brain B with trained B_1 weights; same loop as `L.run_one` (with probes off, parity with `NB.run_trial` checked on 10 seeds each).
- Main run: seeds 10000-10059, 3 conditions x 3 probes plus the no-cue arm of Probe A.
- Conditions as in Test 30: **core_only** (self/feelings/memory/replay off), **capacity_control** (memory on plus the bounded memory store; self/feelings/replay off), **core_plus_three** (all on).

## Probe changes
- **A aptitude_prep:** 5 cue-then-hardship drills (cue windows 15-19, 40-44, 65-69, 90-94, 115-119, each followed by a 5-step light hardship pulse), then a final cue window 140-154 and test hardship from step 155. Primary: REST share in the final cue window, cued minus uncued (paired; only seeds alive at 140 in both arms). Diagnostic: change in cue-column weights from birth to step 140.
- **B dream_recombine:** FOOD<->HEAT flip at step 45. Recovery steps scored only for creatures alive at step 245 (flip+200), capped at 200; eat-rate slope over the first 100 post-flip steps; survival reported separately.
- **C novelty_craft:** new combo with no LOOK: REST, then a move onto a HEAT or COLD tile (+0.03 battery, inside the step). Metrics: combo uses per non-LOOK action, per 100 steps, fraction discovering it, reuses; LOOK per 100 as an action-mix check.

## Key results (results/t30b_analysis.txt)
| Probe | core_plus_three | capacity_control | core_only | c+3 vs cap |
|---|---|---|---|---|
| A: REST-share shift, cued - uncued | +0.098 | +0.299 | +0.015 | diff -0.201, g=-1.77, Holm <.0001 (control reacts more) |
| A: battery 155-169, cued - uncued | +0.000 | -0.016 | +0.126 | n.s. (p=.56) |
| A: life length, cued - uncued | -68 steps (p=.075) | -147 steps (p=.0002) | +33 (n.s.) | n.s. |
| B: alive at step 245 | 87% | 85% | 37% | n.s. |
| B: recovery steps (survivors at 245) | 22.2 | 26.6 | 21.4 | g=-0.52, p=.011, Holm .087 |
| C: combo uses per non-LOOK action | 0.0016 | 0.0015 | 0.0000 | p=.76 |
| C: fraction discovering the combo | 53% | 30% | 0% | g=+0.48, p=.009, Holm .074 |

- **A:** cue-column weights changed online (cued vs uncued: core_plus_three 0.117 vs 0.030; capacity_control 0.087 vs 0.047), so the cue was registered. But resting ahead of hardship did not protect battery, and cueing tended to shorten life.
- **B:** the big split is survival to step 245 (core_only 37% vs 85-87%). Among survivors, recovery is about 21-27 steps for all conditions, near the floor of the 20-step window; the eat-rate slope difference was n.s. after correction (Holm .32).
- **C:** core_plus_three beats core_only (g 1.1-1.5) but ties capacity_control on the rate. LOOK per 100 steps still differed (5.4 vs 33.1) and still correlated with combo rate (Spearman rho=+0.30, p<.0001).

**Verdict.** Across Test 30 and Test 30b, core_plus_three shows no reliable advantage over a matched-memory capacity_control. Memory plus the survival loop does the work, matching Tests 1-29. Logged as a clean null / boundary finding (a negative control for the other three), not a claim about consciousness.

## Files
- `DESIGN.md`; `code/`: t30b_family.py, t30b_run.py, t30b_pilot.py, t30b_analyze.py, plus shared modules
- `models/B_1.npy`; `pilot/pilot_trials.csv`; `data/t30b_results.csv`; `results/t30b_analysis.txt`

## Rerun
```
cd code
/workspace/ll-venv/bin/python t30b_pilot.py    # optional 5-seed pilot
/workspace/ll-venv/bin/python t30b_run.py      # writes ../data/t30b_results.csv
/workspace/ll-venv/bin/python t30b_analyze.py > ../results/t30b_analysis_rerun.txt
```

Credits: James Earl Rogers IV (author); Nori (AI research partner), implementation and analysis; Gem, design reviewer.
