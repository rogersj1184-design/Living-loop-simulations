# Test 34b — Pillar 5 v2 Domain Dissection (2×2 factorial): Report
Prepared by Nori, James's AI research partner. Run Dec 23, 2026, 22:40–22:46 PT.

## Verdict: **MIXED** (by the locked rule in PLAN.md)

Plain statement of what survived and what did not, on overall survival (Holm across the 4 primary contrasts, decision test = Fisher exact + Holm):

| Contrast | Result | Holm p | Passes? |
|---|---|---|---|
| F1 foraging effect, threat real (both_real vs threat_real_forage_scram) | **+5.54 pts** | 3.3e-05 | **YES** |
| F2 foraging effect, threat scrambled (forage_real_threat_scram vs both_scram) | **+3.54 pts** | 0.010 | **YES** |
| T1 threat effect, foraging real (both_real vs forage_real_threat_scram) | **+3.21 pts** | 0.023 | **YES** |
| T2 threat effect, foraging scrambled (threat_real_forage_scram vs both_scram) | +1.21 pts | 0.319 | NO |

- **Foraging memory: confirmed.** Real foraging memory raised survival in BOTH contexts (whether threat memory was real or scrambled). Both foraging contrasts passed.
- **Threat memory: conditional.** Real threat memory raised survival only when foraging memory was also real (T1 passed); when foraging memory was scrambled, real threat memory added nothing detectable (T2: +1.21 pts, Holm p 0.32).
- Not FORAGING_ONLY, because one threat contrast (T1) passed. Not BOTH_ADDITIVE_OR_SYNERGISTIC, because T2 did not pass. Not NULL. So MIXED.
- The formal interaction test was not significant (I = +2.00 pts, 95% CI −1.36 to +5.36, p = 0.24), so a synergy between the two domains is not statistically established; the pattern is descriptively consistent with threat memory helping only on top of real foraging memory, but that specific claim is not proven by the interaction test.
- Mechanism: the survival gains track **starvation**, not raider damage. Both foraging contrasts significantly reduced starvation deaths (Holm p 0.00028 and 0.0026). No contrast significantly changed raider damage deaths after Holm correction.

## Integrity
- PLAN.md written and locked before any confirmatory seed ran: LOCK_TIME 2026-12-23 22:40:36 PST. Run started 22:40:39 PST, finished 22:45:55 PST (315.0 s wall, 48 lineages).
- PLAN.md SHA-256: `a2837da75852f417c5249b37950af250f2e56fb7a08aac44e730e45108570d71`
- LOCK_SHA256.txt SHA-256: `26c254cadedfcf0eb985cad7e932eab8baf24d15fe8fc5924ca7dae85d1e9342` (23 entries: PLAN.md, all code files, override diff, sanity script and sanity result).
- Post-run `sha256sum -c LOCK_SHA256.txt`: **all 23 OK, exit=0** (logs/post_run_sha256_check.txt). Pre-run check also all OK.
- World/brain/Pillar 5 code is byte-identical to the Test 34 confirmatory run (t34p3_world.py ecd9b1b1…, t34_world.py 67c7d4bb…, B_1.npy cae0aa55…; every shared file compared with `cmp`).
- Seeds 34501–34512, each run once; 9,600 creature-lives, 2,400 per arm, verified from the output CSV.
- Pre-lock sanity dry-run (seed 99901, 3 generations, discarded): both_real reproduced p5_on exactly and both_scram reproduced p5_placebo exactly (all generation and creature records identical apart from the arm label). Memory-store audit: in forage_real_threat_scram the foraging memory was never altered (24/24 lives, 0 foraging swaps, all foraging recalls read real values) while threat memory was Fisher-Yates permuted (all threat recalls read scrambled values); mirror result for threat_real_forage_scram. Zero cross-domain leakage. See logs/sanity_dryrun_99901.json and logs/override_diff.txt (the only code change is the two scramble-condition lines).

## Four-arm summary (2,400 lives per arm)

| Arm | Survival | 95% Wilson | Raider damage deaths | Starvation deaths | Temp deaths | Food / life | Away-moves W1→W4 | Cover hiding W1→W4 | Strike-spot avoidance |
|---|---|---|---|---|---|---|---|---|---|
| both_real (forage real, threat real) | **26.9%** (645) | 25.1–28.7% | 337 (14.0%) | 1,412 (58.8%) | 6 | 13.46 | 51.7% → 52.2% | 8.6% → 13.0% | 0.633 |
| forage_real_threat_scram | 23.7% (568) | 22.0–25.4% | 386 (16.1%) | 1,435 (59.8%) | 11 | 12.65 | 51.6% → 51.0% | 7.8% → 11.3% | 0.635 |
| threat_real_forage_scram | 21.3% (512) | 19.7–23.0% | 335 (14.0%) | 1,547 (64.5%) | 6 | 12.33 | 51.8% → 52.4% | 8.5% → 12.3% | 0.623 |
| both_scram (forage scram, threat scram) | 20.1% (483) | 18.6–21.8% | 354 (14.8%) | 1,548 (64.5%) | 15 | 12.19 | 50.3% → 51.3% | 9.0% → 12.1% | 0.609 |

both_real − both_scram = +6.75 pts survival (645 vs 483). Decomposition of the 162 extra survivors: 136 fewer starvation deaths, 17 fewer damage deaths, 9 fewer temperature deaths.

Context vs the Test 34 confirmatory run (different seeds, so levels are not expected to match exactly): there p5_on was 33.0% and p5_placebo 24.2%; here the equivalent arms are 26.9% and 20.1%. The both-real vs both-scrambled gap (+6.75 pts) is in the same direction and similar size to the earlier p5_on vs p5_placebo gap (+8.8 pts).

## Primary 2×2 contrasts — overall survival (Holm across 4)

| Contrast | Real-domain arm | Scrambled-domain arm | Risk diff [95% CI] | Fisher p | Holm p | Seed wins (W/L/T) | Wilcoxon p | Pass |
|---|---|---|---|---|---|---|---|---|
| F1 foraging (threat real) | both_real 645/2400 | threat_real_forage_scram 512/2400 | +5.54 pts [+3.13, +7.96] | 8.3e-06 | **3.3e-05** | 10/1/1 | 0.025 | YES |
| F2 foraging (threat scrambled) | forage_real_threat_scram 568/2400 | both_scram 483/2400 | +3.54 pts [+1.20, +5.88] | 0.0034 | **0.010** | 7/5/0 | 0.170 | YES |
| T1 threat (foraging real) | both_real 645/2400 | forage_real_threat_scram 568/2400 | +3.21 pts [+0.75, +5.67] | 0.012 | **0.023** | 8/4/0 | 0.301 | YES |
| T2 threat (foraging scrambled) | threat_real_forage_scram 512/2400 | both_scram 483/2400 | +1.21 pts [−1.08, +3.50] | 0.319 | 0.319 | 6/5/1 | 0.577 | NO |

Seed-level consistency: F1 agrees (Wilcoxon p 0.025). F2 and T1 pass the locked pooled Fisher + Holm decision test, but their paired seed-level Wilcoxon tests are not significant (p 0.17 and 0.30; seed wins 7/12 and 8/12). Per the plan, the Fisher + Holm result decides.

Marginal effects (descriptive): foraging +4.54 pts, threat +2.21 pts.

## Co-primary mechanism checks

### Starvation deaths (Holm across 4; pass = real-domain arm has fewer)
| Contrast | Real-domain arm | Scrambled-domain arm | Risk diff [95% CI] | Fisher p | Holm p | Seed W/L/T | Wilcoxon p | Pass |
|---|---|---|---|---|---|---|---|---|
| F1 foraging (threat real) | 1,412 | 1,547 | −5.62 pts [−8.37, −2.88] | 6.9e-05 | **0.00028** | 11/1/0 | 0.016 | YES |
| F2 foraging (threat scrambled) | 1,435 | 1,548 | −4.71 pts [−7.45, −1.97] | 0.00086 | **0.0026** | 8/2/2 | 0.105 | YES |
| T1 threat (foraging real) | 1,412 | 1,435 | −0.96 pts [−3.74, +1.82] | 0.518 | 1.00 | 8/4/0 | 0.568 | NO |
| T2 threat (foraging scrambled) | 1,547 | 1,548 | −0.04 pts [−2.75, +2.67] | 1.00 | 1.00 | 6/6/0 | 1.00 | NO |

### Raider damage deaths (Holm across 4; pass = real-domain arm has fewer)
| Contrast | Real-domain arm | Scrambled-domain arm | Risk diff [95% CI] | Fisher p | Holm p | Seed W/L/T | Wilcoxon p | Pass |
|---|---|---|---|---|---|---|---|---|
| F1 foraging (threat real) | 337 | 335 | +0.08 pts [−1.88, +2.05] | 0.967 | 0.967 | 5/7/0 | 0.927 | NO |
| F2 foraging (threat scrambled) | 386 | 354 | +1.33 pts [−0.71, +3.38] | 0.215 | 0.646 | 4/7/1 | 0.178 | NO |
| T1 threat (foraging real) | 337 | 386 | −2.04 pts [−4.06, −0.02] | 0.053 | 0.211 | 8/3/1 | 0.044 | NO |
| T2 threat (foraging scrambled) | 335 | 354 | −0.79 pts [−2.78, +1.19] | 0.459 | 0.917 | 7/5/0 | 0.349 | NO |

Reading: foraging memory reduces starvation deaths and does not change damage deaths. Threat memory shows no significant effect on starvation. On damage deaths, threat memory with foraging real went in the protective direction (−2.04 pts) but did not survive Holm (raw p 0.053, Holm p 0.211), so threat memory is **not** shown to reduce raider kills in this test. The T1 survival gain (+3.21 pts = 77 lives) is spread across deaths: 49 fewer damage deaths (386 → 337), 23 fewer starvation deaths (1,435 → 1,412) and 5 fewer temperature deaths (11 → 6); none of these components is individually Holm-significant.

## Secondary checks (paired seed-level Wilcoxon, one Holm family of 17)

| Test | Contrast | Real-domain arm | Scrambled-domain arm | Diff | Seed W/L/T | Wilcoxon p | Holm p |
|---|---|---|---|---|---|---|---|
| Food/life | F1 | 13.456 | 12.328 | +1.128 | 9/3/0 | 0.042 | 0.722 |
| Food/life | F2 | 12.646 | 12.188 | +0.458 | 7/5/0 | 0.470 | 1 |
| Food/life | T1 | 13.456 | 12.646 | +0.810 | 9/3/0 | 0.110 | 1 |
| Food/life | T2 | 12.328 | 12.188 | +0.140 | 6/6/0 | 0.791 | 1 |
| Away-move change W1→W4 | F1 | +0.0043 | +0.0042 | +0.0001 | 6/6/0 | 1.000 | 1 |
| Away-move change W1→W4 | F2 | −0.0049 | +0.0093 | −0.0142 | 4/8/0 | 0.339 | 1 |
| Away-move change W1→W4 | T1 | +0.0043 | −0.0049 | +0.0092 | 6/6/0 | 0.569 | 1 |
| Away-move change W1→W4 | T2 | +0.0042 | +0.0093 | −0.0051 | 4/8/0 | 0.569 | 1 |
| Cover-hiding change W1→W4 | F1 | +0.0441 | +0.0364 | +0.0078 | 6/6/0 | 0.791 | 1 |
| Cover-hiding change W1→W4 | F2 | +0.0364 | +0.0311 | +0.0053 | 6/6/0 | 0.791 | 1 |
| Cover-hiding change W1→W4 | T1 | +0.0441 | +0.0364 | +0.0077 | 7/5/0 | 0.910 | 1 |
| Cover-hiding change W1→W4 | T2 | +0.0364 | +0.0311 | +0.0052 | 6/6/0 | 0.733 | 1 |
| Strike-spot avoidance | F1 | 0.6333 | 0.6227 | +0.0106 | 8/4/0 | 0.233 | 1 |
| Strike-spot avoidance | F2 | 0.6345 | 0.6093 | +0.0252 | 9/3/0 | 0.092 | 1 |
| Strike-spot avoidance | T1 | 0.6333 | 0.6345 | −0.0011 | 5/7/0 | 0.850 | 1 |
| Strike-spot avoidance | T2 | 0.6227 | 0.6093 | +0.0134 | 7/5/0 | 0.266 | 1 |
| Interaction (survival) | I = BR − FR − TR + BS | — | — | +2.00 pts [−1.36, +5.36] | 8 seeds >0, 4 <0 | 0.243 (Wald) | 1 |

No secondary test survives Holm correction. Food per life moved in the foraging direction (F1 +1.13, raw p 0.042) but not after Holm. Wave 1→4 evasion and cover-hiding changes did not differ between arms on any contrast. Interaction: both_real observed 26.9% vs additive prediction 24.9%; difference +2.0 pts, not significant.

## Per-seed breakdown (survivors / 200; damage deaths; starvation deaths)

| Seed | both_real | forage_real_threat_scram | threat_real_forage_scram | both_scram |
|---|---|---|---|---|
| 34501 | 44 / dmg 21 / stv 135 | 27 / 27 / 144 | 30 / 22 / 148 | 33 / 27 / 139 |
| 34502 | 51 / 25 / 124 | 69 / 30 / 100 | 46 / 28 / 125 | 38 / 34 / 126 |
| 34503 | 61 / 34 / 105 | 62 / 31 / 107 | 45 / 31 / 124 | 49 / 36 / 113 |
| 34504 | 27 / 28 / 145 | 50 / 29 / 121 | 44 / 31 / 125 | 21 / 30 / 149 |
| 34505 | 50 / 41 / 106 | 56 / 36 / 107 | 38 / 34 / 128 | 58 / 31 / 109 |
| 34506 | 62 / 29 / 109 | 32 / 29 / 137 | 41 / 25 / 133 | 56 / 36 / 107 |
| 34507 | 50 / 28 / 120 | 35 / 35 / 130 | 41 / 27 / 132 | 41 / 29 / 130 |
| 34508 | 69 / 23 / 108 | 35 / 32 / 132 | 53 / 28 / 118 | 33 / 30 / 132 |
| 34509 | 67 / 27 / 106 | 63 / 37 / 100 | 54 / 32 / 114 | 36 / 28 / 136 |
| 34510 | 61 / 25 / 114 | 55 / 42 / 101 | 34 / 23 / 143 | 56 / 27 / 116 |
| 34511 | 45 / 27 / 128 | 31 / 25 / 143 | 28 / 26 / 143 | 22 / 20 / 158 |
| 34512 | 58 / 29 / 112 | 53 / 33 / 113 | 58 / 28 / 114 | 40 / 26 / 133 |
| **Total** | **645 / 337 / 1,412** | **568 / 386 / 1,435** | **512 / 335 / 1,547** | **483 / 354 / 1,548** |

Seed wins on survival: F1 both_real > threat_real_forage_scram in 10 seeds (1 loss, 1 tie); F2 forage_real_threat_scram > both_scram in 7 (5 losses); T1 both_real > forage_real_threat_scram in 8 (4 losses); T2 threat_real_forage_scram > both_scram in 6 (5 losses, 1 tie).

## Thesis-ready takeaway
In a pre-registered, hash-locked 2×2 dissection (12 fresh seeds, 9,600 lives), the confirmed survival advantage of whole-life Pillar 5 v2 memory is carried mainly by **foraging episodic memory**: real foraging memory raised survival both when threat memory was real (+5.54 pts, Holm p 3.3e-05) and when it was scrambled (+3.54 pts, Holm p 0.010), and both foraging contrasts significantly reduced starvation deaths. **Threat episodic memory** helped survival only when foraging memory was also real (+3.21 pts, Holm p 0.023); with foraging memory scrambled it added nothing detectable (+1.21 pts, Holm p 0.32). Under the locked rule this is classified **MIXED**, specifically: foraging memory is a reliable survival factor on its own; threat memory contributes only in combination with real foraging memory; and no domain was shown to reduce raider damage deaths after correction. This resolves the earlier open question about the p5_on vs placebo gap: that gap is a foraging/starvation effect, with a smaller threat contribution that depends on foraging memory being intact.

## Files
- PLAN.md, LOCK_SHA256.txt, LOCK_TIME.txt
- code/ (unmodified confirmatory code + t34b_world.py, t34b_run.py, t34b_analyze.py)
- logs/ (override_diff.txt, sanity_check.py, sanity_dryrun_99901.json, run log, pre/post SHA-256 checks)
- results/ (dissection_creatures.csv, dissection_generations.csv, dissection_params.json, dissection_analysis.json/.txt)
