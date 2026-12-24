# Test 34b — Pillar 5 v2 Domain Dissection (2x2 factorial) — Pre-Registered CONFIRMATORY Plan (12 seeds)
Written Dec 23, 2026 (PT), BEFORE any confirmatory seed 34501–34512 was run. Prepared by Nori, James's AI research partner.
James asked on Dec 23, 2026 to nail down the Test 34 confirmatory caveat ("No caveats nail everything down I don't like caveats").

## Question
The Test 34 confirmatory run (seeds 34401–34412) CONFIRMED that whole-life Pillar 5 v2 memory raises survival:
p5_on 33.0% vs p5_off 26.9% (+6.0 pts, Holm p 1.7e-05) and vs p5_placebo 24.2% (+8.8 pts, Holm p 7.3e-11).
But p5_on cut raider damage deaths vs p5_off (383 vs 477) and NOT vs p5_placebo (383 vs 353); the placebo gap came mostly from starvation (1,217 vs 1,458).
Open question: does the survival advantage come from FORAGING episodic memory, THREAT episodic memory, or BOTH?

## System under test (zero changes to world, brain, perception, or Pillar 5 mechanics)
All code from /workspace/thesis-paper/test34-pillar5-confirmatory/code/ is copied byte-for-byte (same SHA-256 values as that run's LOCK):
- code/t34p3_world.py sha256 ecd9b1b1e888c5c685443ab83477e906aed20625e27b2ef7c0a7e5cd363621ce (Pillar 5 v2 world, unmodified)
- code/t34_world.py sha256 67c7d4bb5a307bd026713ffc718e0ec4504918ffb6087e48ffc1f99e6eb7e649
- code/B_1.npy sha256 cae0aa552eea3e358580e5ab08aea6c2c16a7bba4584e51e489c79f1703954bb
New files only:
- code/t34b_world.py: subclass of t34p3_world.P3World. The two methods that implement scrambling (_close_episodes, the incremental Fisher-Yates swap of (outcome, salience) within a domain; _recall_bias, which reads the scrambled arrays in placebo mode) are generated at import time from the ORIGINAL source text of P3World, changing exactly two condition lines:
    _close_episodes:  if self.mem_mode == "placebo" and len(dlist) > 1:  ->  if self.scram[dom] and len(dlist) > 1:
    _recall_bias:     if self.mem_mode == "placebo":                    ->  if self.scram[dom]:
  (diff recorded in logs/override_diff.txt). dom = 0 is the foraging/energy domain, dom = 1 the threat/safety domain, exactly as assigned by t34p3_world (threat domain when a live raider is within THREAT_RANGE or the creature was struck within RECENT_STRUCK steps).
- code/t34b_run.py: runner (same setup as t34c_run.py: Brain B padded 36->42, P4 on, two-parent on), 4 arms.
- code/t34b_analyze.py: analysis, reads outputs only.
Python: /workspace/ll-venv/bin/python.

## Arms (2x2: foraging memory real/scrambled  x  threat memory real/scrambled)
1. both_real — foraging real + threat real (identical to p5_on).
2. forage_real_threat_scram — foraging real + threat scrambled (exact incremental Fisher-Yates within the threat domain).
3. threat_real_forage_scram — foraging scrambled (exact incremental Fisher-Yates within the foraging domain) + threat real.
4. both_scram — foraging scrambled + threat scrambled (identical to p5_placebo).
RNG note: the placebo swap RNG (per-creature p3rng) is the same single stream as in the confirmatory placebo; in the split arms swaps (and RNG draws) occur only in the scrambled domain. The swap rule itself is unchanged.

## Pre-lock sanity check (dry-run seed 99901, 3 generations, discarded; logs/sanity_dryrun_99901.json)
- both_real == p5_on: all generation and creature records identical (ignoring arm label). PASS.
- both_scram == p5_placebo: identical. PASS.
- forage_real_threat_scram: foraging placebo arrays equal true arrays in 24/24 lives, 0 foraging swaps, all 3,805 foraging recalls read real values; threat placebo arrays are a permutation of the true values in 21/21 lives and differ in order in 20/21, 694 threat swaps, all 953 threat recalls read scrambled values. PASS (zero cross-domain leakage).
- threat_real_forage_scram: threat placebo arrays equal true arrays in 20/20 lives, 0 threat swaps, all 956 threat recalls read real values; foraging placebo arrays permuted and differ in order in 24/24 lives, 3,399 foraging swaps, all 3,793 foraging recalls read scrambled values. PASS.
- both_real and both_scram domain audits also matched p5_on / p5_placebo. PASS.

## Design
- Seeds: 12 fresh confirmatory seeds 34501, 34502, 34503, 34504, 34505, 34506, 34507, 34508, 34509, 34510, 34511, 34512 (never used before).
- 25 generations x 8 creatures per lineage; 12 x 25 x 8 = 2,400 lives per arm; 9,600 lives total.
- Command: /workspace/ll-venv/bin/python code/t34b_run.py results 25 34501 34502 34503 34504 34505 34506 34507 34508 34509 34510 34511 34512
- Deterministic per seed (all RNG streams derived from the seed). Each seed run exactly once; no seed dropped, replaced or re-run except to recover from a crash (which would be reported).

## Primary confirmatory comparisons — overall survival (one Holm-Bonferroni family of 4)
- F1 foraging effect (threat real): both_real vs threat_real_forage_scram
- F2 foraging effect (threat scrambled): forage_real_threat_scram vs both_scram
- T1 threat effect (foraging real): both_real vs forage_real_threat_scram
- T2 threat effect (foraging scrambled): threat_real_forage_scram vs both_scram
Each: 2-sided Fisher's exact test on pooled lives (2,400 vs 2,400), risk difference (real-domain arm minus scrambled-domain arm) with 95% Wald CI, Holm-adjusted p across the 4, per-seed wins out of 12 (win = real-domain arm higher survival rate in that seed; ties separate), paired two-sided Wilcoxon signed-rank and exact sign test on the 12 seed-level survival rates.
A contrast "passes" only if Holm-adjusted Fisher p < 0.05 AND the real-domain arm has HIGHER survival. The Fisher + Holm result is the decision test; seed-level tests are reported for consistency.

## Classification rule (locked)
- FORAGING_ONLY: F1 and F2 both pass, and neither T1 nor T2 passes.
- THREAT_ONLY: T1 and T2 both pass, and neither F1 nor F2 passes.
- BOTH_ADDITIVE_OR_SYNERGISTIC: F1, F2, T1 and T2 all pass.
- NULL: none of F1, F2, T1, T2 passes.
- MIXED: every other pattern (e.g. one foraging and both threat contrasts pass, or only one contrast of a domain passes). The report states exactly which contrasts passed.
A contrast that is Holm-significant in the OPPOSITE direction (real-domain arm lower survival) does not pass and is reported plainly.

## Co-primary mechanism checks (do not change the classification; explain which deaths move)
Same 4 contrasts (F1, F2, T1, T2) on:
- Starvation deaths (death == "battery"), one Holm family of 4. A contrast "passes" if Holm p < 0.05 AND the real-domain arm has FEWER starvation deaths.
- Raider damage deaths (death == "damage"), one Holm family of 4. A contrast "passes" if Holm p < 0.05 AND the real-domain arm has FEWER damage deaths.
Reported with RD, 95% CI, Fisher p, Holm p, seed wins, Wilcoxon p.

## Secondary checks (one Holm family of 17 tests; do not change the classification)
Per-seed values compared with paired two-sided Wilcoxon signed-rank across the 12 seeds, for each of the 4 contrasts:
- Food eaten per life (4 tests)
- Wave 1 -> Wave 4 raider away-move change (away/moves in wave 4 minus wave 1, creatures alive at start of both waves) (4 tests)
- Wave 1 -> Wave 4 cover-hiding change (hidden/steps, same creatures) (4 tests)
- Past-strike-spot avoidance = 1 - near_strike_site_steps / after_first_strike_steps (4 tests)
- Interaction on survival (1 test): I = p(both_real) - p(forage_real_threat_scram) - p(threat_real_forage_scram) + p(both_scram), i.e. both_real minus the additive prediction p(forage_real_threat_scram) + p(threat_real_forage_scram) - p(both_scram). Two-sided Wald z test on pooled lives; also per-seed interaction with Wilcoxon vs 0 (descriptive). I > 0 = synergy, I < 0 = sub-additive.
Descriptive only: marginal effects, temperature deaths, life length, recalls/replays by domain, survival by generation block.

## Integrity
PLAN.md and every code/ and logs/ script are hashed into LOCK_SHA256.txt, with the time in LOCK_TIME.txt, before any confirmatory seed runs. After the run, sha256sum -c LOCK_SHA256.txt is re-run and logged in DISSECTION_REPORT.md.
