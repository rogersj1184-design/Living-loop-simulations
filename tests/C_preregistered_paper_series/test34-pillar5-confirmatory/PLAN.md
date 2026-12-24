# Test 34 Whole-Life Pillar 5 v2 — Pre-Registered CONFIRMATORY Plan (12 seeds)
Written Dec 23, 2026 (PT), BEFORE any confirmatory seed was run. Prepared by Nori, James's AI research partner.
James approved this confirmatory run on Dec 23, 2026 ("Yes 1 run it! It's promising enough in my book").

## Background
Test 34 Pilot 3 (exploratory; seeds 34301–34303; 600 lives/arm) tested complete whole-life autobiographical memory (Pillar 5 v2, every step of the 400-step life recorded) plus a dedicated 6-feature predator sensory channel:
- survival: p5_off 25.5% (153/600), p5_placebo 28.0% (168/600), p5_on 30.7% (184/600)
- p5_on vs p5_off +5.2 pts (Fisher raw p = 0.054); p5_on vs p5_placebo +2.7 pts (Holm p = 0.68)
- damage deaths: off 116, placebo 105, on 93
- only p5_on increased cover-hiding (out of line of sight) across raid waves 1→4 (8.9% → 13.5%) and away-moves by wave 4 (50.6% → 54.5%).
This confirmatory run tests the exact Pilot 3 system with fresh seeds and higher power.

## System under test (zero changes from Pilot 3)
All world physics, brain (Brain B, zero-padded 36→42 inputs), dedicated predator channel, Pillar 5 v2 mechanism, and the Fisher-Yates scrambled placebo are the Pilot 3 code, copied byte-for-byte:
- code/t34p3_world.py  sha256 ecd9b1b1e888c5c685443ab83477e906aed20625e27b2ef7c0a7e5cd363621ce
- code/t34_world.py    sha256 67c7d4bb5a307bd026713ffc718e0ec4504918ffb6087e48ffc1f99e6eb7e649
- code/B_1.npy         sha256 cae0aa552eea3e358580e5ab08aea6c2c16a7bba4584e51e489c79f1703954bb
- all other shared modules identical to Pilot 3 (see LOCK_SHA256.txt and code/PILOT3_CODE_IDENTITY.txt).
The only new/changed file is the runner code/t34c_run.py, which differs from Pilot 3's code/t34p3_run.py ONLY in output file names (confirmatory_*) , the label string, and its docstring. The analysis code/t34c_analyze.py is new and only reads outputs.

## Design
- Seeds: 12 fresh confirmatory seeds 34401, 34402, 34403, 34404, 34405, 34406, 34407, 34408, 34409, 34410, 34411, 34412.
  (Pilot seeds 34101–34103, 34201–34203, 34301–34303 are never used.)
- 25 generations × 8 creatures per lineage; arms p5_off, p5_on, p5_placebo (raiders ON, curiosity ON, dedicated predator perception ON in all arms).
- 12 × 25 × 8 = 2,400 creature-lives per arm; 7,200 lives total.
- Command: python3 code/t34c_run.py results 25 34401 34402 34403 34404 34405 34406 34407 34408 34409 34410 34411 34412
- All RNG streams are seeded from the seed value (numpy default_rng with seed-derived SeedSequence), so results are deterministic per seed regardless of worker/parallel scheduling. Every seed is run exactly once; no seed is dropped, replaced, or re-run except to recover from a crash (which would be reported).

## Arms
1. p5_off — no Pillar 5 memory.
2. p5_placebo — identical memory machinery, outcomes and salience uniformly permuted within each domain (incremental Fisher-Yates).
3. p5_on — complete 400-step whole-life Pillar 5 v2 (domain-separated threat vs foraging outcomes, salience weighting, soft interruptible 3-step replay).

## Primary confirmatory endpoints (family of 4 comparisons, Holm-Bonferroni corrected together)
- P1a: Overall survival rate, p5_on vs p5_off.
- P1b: Overall survival rate, p5_on vs p5_placebo.
- P2a: Raider damage-death rate (fraction of lives with death == "damage"), p5_on vs p5_off.
- P2b: Raider damage-death rate, p5_on vs p5_placebo.
For each comparison report: 2-sided Fisher's exact test on pooled lives (2,400 vs 2,400), Holm-adjusted p across the 4 primary comparisons, risk difference (p5_on − comparator) with 95% Wald CI, per-seed win count out of 12 (a "win" = p5_on higher survival, or p5_on lower damage-death rate, than the comparator in that seed; ties counted separately), and paired per-seed tests on the 12 seed-level rates: two-sided Wilcoxon signed-rank test and two-sided exact sign test.

## Verdict rule (locked)
A primary survival comparison "passes" only if Holm-adjusted Fisher p < 0.05 AND p5_on survival is HIGHER than the comparator.
- CONFIRMED: P1a (p5_on > p5_off) AND P1b (p5_on > p5_placebo) both pass.
- PARTIAL: P1a passes but P1b does not → p5_on beats no-memory but not the scrambled placebo, i.e. consistent with a non-specific memory/replay perturbation rather than genuine episodic content.
- NULL: P1a does not pass (whether or not P1b passes). If P1b passes while P1a does not, it is still reported as NULL and described plainly.
- The reverse case (p5_on significantly worse) is reported as NULL with the direction stated.
The damage-death primaries (P2a, P2b) are reported as co-primary supporting endpoints; the verdict label itself is decided by the survival comparisons P1a/P1b as above. Consistency between the seed-level paired tests and the Fisher tests is reported; the Fisher + Holm result is the decision test.

## Secondary endpoints (explicitly SECONDARY; one Holm-corrected family; do not change the verdict)
Per-seed values, compared pairwise across the 12 seeds with two-sided Wilcoxon signed-rank and exact sign tests, Holm across all secondary comparisons:
- S1: Within-life cover-hiding change, Wave 1 → Wave 4: hidden fraction (w_hidden/w_steps) in wave 4 minus in wave 1, among creatures alive at the start of both wave 1 and wave 4. p5_on vs p5_off; p5_on vs p5_placebo.
- S2: Within-life raider-evasion change, Wave 1 → Wave 4: away-move fraction (w_away/w_moves) in wave 4 minus in wave 1, same creatures. p5_on vs p5_off; p5_on vs p5_placebo.
- S3: Food eaten per life (checks whole-life memory does not degrade foraging). p5_on vs p5_off; p5_on vs p5_placebo.
- S4: Past-strike-spot avoidance = 1 − (near_strike_site_steps / after_first_strike_steps). p5_on vs p5_off; p5_on vs p5_placebo.
- S5: Material defense/building: LOOK actions per life, pushes per life, tall stacks (stack3_by_creature) per life. p5_on vs p5_off; p5_on vs p5_placebo.
Also reported descriptively: starvation (battery) deaths, mean life steps, strikes, episodes stored/recalled, sequence replays, per-wave stats, survival by generation block.

## Integrity
PLAN.md and every code file are hashed into LOCK_SHA256.txt before any confirmatory seed runs. After the run, sha256sum -c LOCK_SHA256.txt is re-run and the result logged in CONFIRMATORY_REPORT.md.
