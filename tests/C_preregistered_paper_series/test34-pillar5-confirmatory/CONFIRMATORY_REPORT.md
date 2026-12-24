# Test 34 Whole-Life Pillar 5 v2 — Pre-Registered 12-Seed CONFIRMATORY Report
Dec 23, 2026 (PT). Prepared by Nori, James's AI research partner. James approved this run on Dec 23, 2026.

## Verdict: **CONFIRMED** (by the pre-registered survival rule), with one important caveat on how the benefit arises

By the locked rule in PLAN.md, the verdict is CONFIRMED: real whole-life Pillar 5 memory (`p5_on`) survived significantly better than **both** no memory (`p5_off`) and the scrambled false-memory placebo (`p5_placebo`) after Holm correction, and won 11 of 12 seeds against each.

- Survival: **p5_on 33.0% (791/2400)** vs **p5_off 26.9% (646/2400)** vs **p5_placebo 24.2% (580/2400)**.
- p5_on vs p5_off: **+6.0 pts**, Holm p = **1.7e-05**, seed wins **11/12**.
- p5_on vs p5_placebo: **+8.8 pts**, Holm p = **7.3e-11**, seed wins **11/12**.

**The caveat (co-primary damage deaths):** the survival gain over the placebo did **not** come from fewer raider kills. Raider damage deaths: p5_off 477 (19.9%), p5_on 383 (16.0%), p5_placebo 353 (14.7%).
- p5_on had significantly fewer damage deaths than p5_off (−3.9 pts, Holm p = 0.00092).
- p5_on did **not** have fewer damage deaths than the placebo; it had slightly *more* (+1.25 pts, Holm p = 0.245, not significant).
- The placebo's survival cost came from **starvation**: battery deaths were p5_placebo 1458, p5_off 1264, p5_on 1217 (post-hoc, not pre-registered: placebo vs off Fisher p = 1.8e-08; p5_on vs placebo p = 2.9e-12).
- So the honest reading is: **real lived memory content matters for survival** (scrambled memories hurt, mainly by wrecking foraging), and real memory reduces raider deaths relative to having no memory. But this run does **not** show that real memory protects against raiders better than scrambled memory does. The placebo also recalls and replays about as often as real memory (186 vs 204 recalls/life; 33 vs 34 sequence replays/life), so the placebo is a fair "same machinery, wrong content" control.

## Pre-registration lock and verification
- PLAN.md and all code were hashed into `LOCK_SHA256.txt` at **22:26:50 PST, Dec 23, 2026**, before any confirmatory seed ran.
- PLAN.md SHA-256: `42fa51b05fcea489ff69250ec0baadeaf6111b3ab1d9604261f847fe1bb3d30e`
- World/brain/Pillar 5 code is byte-for-byte identical to Pilot 3 (verified with `cmp`; see `code/PILOT3_CODE_IDENTITY.txt`):
  - `code/t34p3_world.py` `ecd9b1b1e888c5c685443ab83477e906aed20625e27b2ef7c0a7e5cd363621ce`
  - `code/t34_world.py` `67c7d4bb5a307bd026713ffc718e0ec4504918ffb6087e48ffc1f99e6eb7e649`
  - `code/B_1.npy` `cae0aa552eea3e358580e5ab08aea6c2c16a7bba4584e51e489c79f1703954bb`
  - The runner `code/t34c_run.py` differs from Pilot 3's runner only in output file names, the label, and the docstring. `code/t34c_analyze.py` is new and only reads outputs.
- Post-run check: `sha256sum -c LOCK_SHA256.txt` → **all 19 entries OK, exit code 0** (saved in `logs/post_run_sha256_check.txt`). Pilot 3's own `CODE_RESULTS.sha256` also still verifies, so Pilot 3 was not touched.
- Run log note: the first launch at 22:26:53 PST failed immediately on import because the system `python3` lacks matplotlib; no simulation ran. It was relaunched with `/workspace/ll-venv/bin/python` at 22:27:01 PST and finished in 308.5 s. No seed was dropped or re-run.
- Seeds 34401–34412 (fresh; Pilot 3 used 34301–34303), 25 generations × 8 creatures × 3 arms = **7,200 creature-lives**, 2,400 per arm. Output counts verified: 2,400 lives per arm, all 12 seeds present.

## Summary by arm (2,400 lives each)

| Measure | p5_off | p5_placebo | p5_on |
|---|---|---|---|
| Survival | 26.9% (646/2400), Wilson 25.2–28.7% | 24.2% (580/2400), Wilson 22.5–25.9% | **33.0% (791/2400)**, Wilson 31.1–34.9% |
| Raider damage deaths | 477 (19.9%) | 353 (14.7%) | 383 (16.0%) |
| Starvation (battery) deaths | 1,264 (52.7%) | 1,458 (60.8%) | 1,217 (50.7%) |
| Temperature deaths | 13 | 9 | 9 |
| Mean life steps | 223.9 | 221.7 | 239.6 |
| Food eaten per life | 13.88 | 13.62 | **15.33** |
| Strikes taken per life | 2.12 | 2.05 | 2.07 |
| Cover hiding (out of LOS), Wave 1 → Wave 4 | 8.3% → 12.4% (+4.1) | 10.2% → 12.5% (+2.3) | 11.4% → 14.3% (+2.9) |
| Away-moves from raider, Wave 1 → Wave 4 | 51.3% → 50.1% (−1.2) | 51.4% → 49.4% (−2.1) | 51.6% → 52.2% (+0.6) |
| Past-strike-spot avoidance | 58.4% | 61.3% | 63.4% |
| LOOK actions per life (share of actions) | 2.70 (1.20%) | 2.85 (1.28%) | 2.98 (1.24%) |
| Pushes per life | 11.57 | 12.83 | 12.98 |
| Tall stacks by creature per life | 2.23 | 2.42 | 2.51 |
| Rock pickups per life | 0.11 | 0.12 | 0.11 |
| Object hits on raiders per life | 0.044 | 0.064 | 0.062 |
| Episodes stored, survivors | 400 | 400 | 400 |
| Recalls / life | 0 | 186.2 | 203.6 |
| Survival by generation block (0–4, 5–9, 10–14, 15–19, 20–24) | 22.7, 28.8, 28.1, 28.3, 26.7% | 19.8, 24.6, 23.5, 25.0, 27.9% | 28.8, 26.9, 33.3, 38.3, 37.5% |

Wave 1 → Wave 4 values use the same creatures alive at the start of both Wave 1 and Wave 4 (p5_off n = 871, placebo n = 817, p5_on n = 1,005).

## Primary statistics (family of 4, Holm-corrected together)

| Comparison | p5_on | Comparator | Risk difference [95% CI] | Fisher p (2-sided) | Holm p | Seed wins W/L/T (of 12) | Paired Wilcoxon p | Sign test p |
|---|---|---|---|---|---|---|---|---|
| P1a Survival: p5_on vs p5_off | 791/2400 (33.0%) | 646/2400 (26.9%) | +6.04 pts [+3.46, +8.63] | 5.6e-06 | **1.7e-05** | 11/1/0 | 0.0063 | 0.0063 |
| P1b Survival: p5_on vs p5_placebo | 791/2400 (33.0%) | 580/2400 (24.2%) | +8.79 pts [+6.25, +11.34] | 1.8e-11 | **7.3e-11** | 11/1/0 | 0.0015 | 0.0063 |
| P2a Damage deaths: p5_on vs p5_off | 383/2400 (16.0%) | 477/2400 (19.9%) | −3.92 pts [−6.08, −1.75] | 0.00046 | **0.00092** | 9/2/1 | 0.0049 | 0.065 |
| P2b Damage deaths: p5_on vs p5_placebo | 383/2400 (16.0%) | 353/2400 (14.7%) | +1.25 pts [−0.79, +3.29] | 0.245 | 0.245 | 4/7/1 | 0.102 | 0.549 |

For damage deaths, a "win" means p5_on had fewer damage deaths in that seed. The seed-level paired tests agree with the Fisher tests on both survival comparisons.

## Secondary statistics (SECONDARY; one Holm family of 14 paired seed-level Wilcoxon tests; they do not change the verdict)

| Endpoint | p5_on mean | Comparator mean | Seed wins W/L/T | Wilcoxon p | Holm p | Sign p |
|---|---|---|---|---|---|---|
| S1 cover-hiding change W1→W4, vs off | +0.0280 | +0.0397 | 6/6/0 | 0.569 | 1.00 | 1.00 |
| S1 cover-hiding change W1→W4, vs placebo | +0.0280 | +0.0229 | 6/6/0 | 0.733 | 1.00 | 1.00 |
| S2 away-move change W1→W4, vs off | +0.0060 | −0.0121 | 9/3/0 | 0.027 | 0.211 | 0.146 |
| S2 away-move change W1→W4, vs placebo | +0.0060 | −0.0218 | 11/1/0 | 0.0024 | **0.029** | 0.0063 |
| S3 food eaten per life, vs off | 15.33 | 13.88 | 10/2/0 | 0.0034 | **0.038** | 0.039 |
| S3 food eaten per life, vs placebo | 15.33 | 13.62 | 11/1/0 | 0.0049 | **0.049** | 0.0063 |
| S4 past-strike-spot avoidance, vs off | 0.634 | 0.584 | 12/0/0 | 0.00049 | **0.0068** | 0.00049 |
| S4 past-strike-spot avoidance, vs placebo | 0.634 | 0.613 | 7/5/0 | 0.204 | 1.00 | 0.774 |
| S5 LOOK per life, vs off | 2.98 | 2.70 | 9/3/0 | 0.026 | 0.211 | 0.146 |
| S5 LOOK per life, vs placebo | 2.98 | 2.85 | 7/5/0 | 0.519 | 1.00 | 0.774 |
| S5 pushes per life, vs off | 12.98 | 11.57 | 12/0/0 | 0.00049 | **0.0068** | 0.00049 |
| S5 pushes per life, vs placebo | 12.98 | 12.83 | 10/2/0 | 0.151 | 0.908 | 0.039 |
| S5 tall stacks per life, vs off | 2.51 | 2.23 | 10/2/0 | 0.0049 | **0.049** | 0.039 |
| S5 tall stacks per life, vs placebo | 2.51 | 2.42 | 8/4/0 | 0.339 | 1.00 | 0.388 |

Secondary reading:
- **Pilot 3's cover-hiding learning signal did not replicate.** All three arms hid more by Wave 4, and p5_on's Wave 1→4 increase was not larger than either control's (6/6 seeds each).
- The evasion (away-move) signal partly held: p5_on was the only arm whose away-moves rose from Wave 1 to Wave 4, significantly more than the placebo after Holm, but not significantly more than off after Holm.
- **Foraging did not degrade; it improved.** p5_on ate significantly more than both controls.
- Strike-spot avoidance, pushes, and tall stacks were higher for p5_on than for p5_off, but not significantly higher than the placebo. So these look like effects of having memory machinery at all, not of real memory content. Material use stayed small in every arm (LOOK ~1.2% of actions, ~0.1 rock pickups/life), and no defensive building emerged.

## Per-seed breakdown (200 lives per arm per seed)

| Seed | p5_off surv | p5_placebo surv | p5_on surv | p5_off dmg | placebo dmg | p5_on dmg | p5_off batt | placebo batt | p5_on batt |
|---|---|---|---|---|---|---|---|---|---|
| 34401 | 37 | 39 | 61 | 36 | 36 | 40 | 127 | 125 | 99 |
| 34402 | 66 | 58 | 69 | 32 | 35 | 33 | 102 | 107 | 97 |
| 34403 | 52 | 54 | 55 | 38 | 28 | 26 | 109 | 117 | 118 |
| 34404 | 61 | 57 | 62 | 40 | 25 | 35 | 98 | 116 | 103 |
| 34405 | 56 | 31 | 73 | 46 | 28 | 35 | 96 | 141 | 90 |
| 34406 | 65 | 47 | 59 | 40 | 35 | 40 | 90 | 117 | 100 |
| 34407 | 38 | 51 | 81 | 38 | 28 | 22 | 123 | 121 | 97 |
| 34408 | 47 | 41 | 74 | 45 | 29 | 29 | 108 | 127 | 96 |
| 34409 | 60 | 64 | 63 | 44 | 24 | 31 | 96 | 111 | 105 |
| 34410 | 47 | 31 | 55 | 37 | 31 | 27 | 114 | 137 | 116 |
| 34411 | 52 | 54 | 72 | 39 | 26 | 32 | 108 | 120 | 96 |
| 34412 | 65 | 53 | 67 | 42 | 28 | 33 | 93 | 119 | 100 |
| **Total** | **646** | **580** | **791** | **477** | **353** | **383** | **1,264** | **1,458** | **1,217** |

p5_on lost on survival only in seed 34406 against p5_off (59 vs 65) and only in seed 34409 against the placebo (63 vs 64).

## What this means for the thesis (plain English)
- **Confirmed:** with complete whole-life memory, Pillar 5 v2 gives a real, replicated survival advantage in this raider world. It beat both no memory and false memories across 12 fresh seeds, with the plan locked in advance. James's push for whole-life memory instead of ~39 snippets is what made Pillar 5 work: Pilot 2's narrow memory was null, and this version is now confirmed on survival.
- **Not confirmed:** that the advantage is specifically "remembering raids and defending better." Against the placebo, real memory did not reduce raider deaths. The placebo had the fewest raider deaths but starved the most, and p5_on ate the most food. Much of the confirmed survival edge comes from real memory keeping foraging intact (and improving it), while scrambled memory disrupts it. Real memory did cut raider deaths compared with no memory at all.
- **Did not replicate:** Pilot 3's progressive cover-hiding across waves. The away-move shift held only against the placebo.
- **Still missing:** active defensive building or material use against raiders. It did not emerge in any arm.
- **Suggested next step (not run):** separate the threat-memory and foraging-memory contributions, for example with an arm that has real foraging memory but scrambled threat memory and the reverse. That would show directly whether lived memory helps creatures survive raiders specifically, or mainly helps them keep eating. Spatial/object memory cues for cover could then be tested for defensive building.

## Files
- `PLAN.md`, `LOCK_SHA256.txt`, `LOCK_TIME.txt`, `CONFIRMATORY_REPORT.md`
- `code/`: Pilot 3 code copied byte-for-byte, plus `t34c_run.py`, `t34c_analyze.py`, `PILOT3_CODE_IDENTITY.txt`
- `results/`: `confirmatory_generations.csv`, `confirmatory_creatures.csv`, `confirmatory_params.json`, `confirmatory_analysis.json`, `confirmatory_analysis.txt`
- `logs/`: `confirmatory_run.log`, `post_run_sha256_check.txt`, Pilot 3 check scripts (copies)
