# Test 30 - The "other three": self, feelings, and replay on non-survival probes (Dec 14, 2026)

**Question.** Across Tests 1-29, the closed survival loop (with memory) carried the results, and self-tracking, feelings, and prediction/replay added little on survival outcomes. Test 30 asks a narrower question directly: on probes that are *not* about raw survival, do the "other three" pillars (self, feelings, replay) give anything beyond a matched-memory control? This is a negative-control test of the other three.

**Registration note.** Unlike Tests 16-29, this folder has no hashed PLAN.md. The design was fixed in code before the 60-seed run (a 5-seed pilot, seeds 30001-30005, came first), but it was not timestamped by a hash.

## Design
- Brain B (TDLinear reinforcement learner) with the trained B_1 weights from Tests 27/28 (`models/B_1.npy`). With untrained weights the creature dies around life step 45, before the probe events.
- The womb + life loop mirrors `L.run_one`; with probes off, core_only and core_plus_three reproduce `NB.run_trial` exactly (checked).
- Main run: seeds 10000-10059 (60 per cell), 3 conditions x 3 probes, plus a no-cue arm of Probe A paired by seed (720 trials).
- Built from Gem's revised `t30_family.py`. The changes needed to make it run correctly are listed in `FIXES.md`.

## Conditions
| Condition | Pillars |
|---|---|
| core_only | self, feelings, memory, replay OFF |
| capacity_control | self, feelings, replay OFF; memory ON, plus a bounded 24-item (position, action -> mean battery change) store added to action scores |
| core_plus_three | everything ON |

## Probes
- **A aptitude_prep:** a warning cue (bias feature column 35 set to 2.0 instead of 1.0) in life steps 35-49, then a harsher body regime from step 50. Outcomes: arousal and REST/MOVE share in the cue window, battery after hardship, life length. Cued vs uncued, paired by seed.
- **B dream_recombine:** FOOD<->HEAT tile swap at life step 45; core_plus_three adds recombined replay items at each sleep. Outcome: steps to recover the pre-flip eat rate (capped 755), fraction recovered.
- **C novelty_craft:** LOOK immediately followed by EAT on a non-FOOD tile gives +0.03 battery. Outcomes: novel finds per LOOK and per 100 life steps.

## Key results (results/t30_analysis.txt)
- **A:** REST share in the cue window rose with the cue for capacity_control (+0.066, p<.0001) but not for core_plus_three (+0.005, p=.11). Battery after hardship: core_plus_three +0.018 (n.s.), capacity_control -0.007 (n.s.); the cue effect of c+3 vs cap was n.s. (p=.33). The cue shortened life for both memory conditions (capacity_control -125 steps, p=.005; core_plus_three -112 steps, p=.006).
- **B:** steps to recover: core_plus_three 119.9, capacity_control 135.8, core_only 376.1. c+3 vs cap diff -15.9, p=.74 (Holm 1.0); both beat core_only.
- **C:** novel finds per LOOK: core_plus_three 0.024 vs capacity_control 0.055 (g=-0.56, Holm .006, in favor of the control); per 100 steps 0.142 vs 1.837 (Holm <.0001). LOOK per 100 steps was 5.1 vs 32.6, so the combo (LOOK then EAT) and the control's LOOK-heavy mix were confounded.

**Verdict.** No advantage for core_plus_three over the matched-memory capacity_control on any probe; both beat core_only on B and C. Gem's review raised confounds: Probe A had no chance to learn the cue-to-hardship link, Probe B's recovery metric was dominated by deaths and the cap, and Probe C depended on LOOK. These were addressed in Test 30b (../test30b-refined-probes/).

## Files
- `FIXES.md`: fixes to Gem's draft; `gem_v3.txt`: Gem's design notes and draft code (design review)
- `code/`: t30_family.py, t30_run.py, t30_pilot.py, t30_analyze.py, plus shared modules
- `models/B_1.npy`; `pilot/`: pilot runs; `data/t30_results.csv`; `results/t30_analysis.txt`

## Rerun
```
cd code
/workspace/ll-venv/bin/python t30_pilot.py     # optional 5-seed pilot
/workspace/ll-venv/bin/python t30_run.py       # writes ../data/t30_results.csv
/workspace/ll-venv/bin/python t30_analyze.py > ../results/t30_analysis_rerun.txt
```

Credits: James Earl Rogers IV (author); Nori (AI research partner), implementation, fixes, and analysis; Gem, design reviewer.
