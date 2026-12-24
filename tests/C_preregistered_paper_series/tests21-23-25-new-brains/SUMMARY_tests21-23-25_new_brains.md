# Different-brains replications of Tests 21, 22, 23 and 25: combined summary
James Rogers, with Nori as AI research partner. Finished Dec 23, 2026, about 7:50 PM PT.

## In plain words
We re-ran four earlier worlds with two different brains instead of the original hand-designed controller. Brain A is an evolved recurrent network. Brain B is a reinforcement (Q-learning) learner. Each world had its own pre-registered plan, locked and hashed before any confirmatory training. Each brain had 3 independently trained individuals.

- **Test 21 (building world): mostly replicated.** None of the quiet pillars mattered for Brain A or Brain B, and being able to build did not help either brain. There is **one new finding**: Brain B creatures *without* a self-model thrived more (79.2% vs 64.2%, Holm p = 0.005). Without the self-model they built about 5 times as much and spent 42% of life on shelter instead of 4.5%. One difference from the original: body sense was essential for the original brain but not for either new brain.
- **Test 22 (foresight building world): replicated for both brains.** No ablation differed from the full loop on survival or thriving. The essentials (closed loop, memory, energy sense) stayed essential.
- **Test 23 (ambition and planning): replicated for both brains.** Nothing in the primary family was significant after Holm correction. Brain B showed the same pattern as the original: removing the self-model lowered survival, and preventing building raised it. Neither reached significance after correction. Brain A did not need its energy sense as much as the original did.
- **Test 25 (hard world): NOT confirmed for either brain.** In the original, removing the self-model dropped hard-world survival from 7.8% to 0.2%. With the new brains, the hard-world gap was small and not significant: Brain A 16.7% vs 13.6% (p = 0.23), Brain B 13.3% vs 14.4% (p = 0.70). Brain B had been trained in the easy world, as the plan set in advance, and it transferred to the hard world. For Brain B the self-model mattered a lot in the *easy* world (+21.6 points, Holm p = 2.5e-13), not in the hard world.

## Setup and checks
| World | Locked plan SHA-256 | Confirmatory seeds | Lives | Training |
|---|---|---|---|---|
| Test 21-nb building | 8e777495216f99f49aa0db0bc9edd62ceeb15fe24a9c890d2612a8d2af68e394 | 51101-51340, n = 240 per condition per brain | 5,760 | train secs 1073 |
| Test 22-nb foresight | be20d8c712570eaeeaa0618a99ab52bd56e2ebb2b11a90b3f8ec11e1df3b1bfe | 52101-52340, n = 240 | 4,320 | train secs 1529 |
| Test 23-nb ambition | 39c109f80298ea2e74619c3c8dd0ef480d068b9878d3f5dfd41bd84bb4576281 | 53101-53340, n = 240 | 4,800 | train secs 1155 |
| Test 25-nb hard world | c342c21a63c743ae5da4d4884d8469123ae8a39b867277f3675bc884b6afae18 | 55101-55250, 150 seeds x 3 individuals = 450 per arm | 10,800 | train secs 899 |

- Before analysis, every PLAN.md matched its PLAN.sha256, and every code file matched CODE_HASHES.txt, in all four folders.
- Every raw_trials.csv has exactly the planned number of lives, the planned seeds, the planned cells (240 or 450 each), and no duplicate seed/individual pairs.
- Nothing was retrained or re-run. The chained jobs (train, then run) that were already going finished on their own, and the pre-registered nb_analyze.py was run once per folder.
- The earlier worker was interrupted while training was still running. That training kept going and finished normally.
- Odds ratios below are a descriptive addition and were not pre-registered. They use the Haldane-Anscombe 0.5 correction and compare the ablation with FULL, unless noted otherwise.

## Test 21-nb: building world
Original Test 21: all 14 primary Holm p = 1. The essentials (OPEN, no memory, no energy sense, no body sense) were all worse than FULL (Holm <= 0.005).

**Brain A** (FULL survival 58.3% (140/240), thriving 74.6%): all 14 primary comparisons have Holm p = 1, so all are "replicated (both n.s.)". The largest differences were FULL_NOBUILD thriving +5.4 pts (raw p 0.19) and NO_FEEL survival -5.0 pts (raw p 0.31).
Reference essentials, survival: OPEN 15.0% (Holm 6.6e-23) and no memory 19.2% (Holm 2.3e-18) were much worse. No energy sense 43.8% was worse (Holm 0.0038). **No body sense 59.6% was not worse (p = 0.85), so this one is not replicated for Brain A.**
Secondary family: nothing significant.

**Brain B** (FULL survival 42.5% (102/240), thriving 64.2%): 13 of 14 primary comparisons are "replicated (both n.s.)".
- **NEW: significant.** FULL vs NO_SELF thriving: 64.2% (154/240) vs 79.2% (190/240), +15.0 pts, raw p = 0.000372, **Holm p = 0.0052**, OR 2.11.
- NO_SELF survival: 52.1% vs 42.5%, +9.6 pts, raw p = 0.044, Holm p = 0.57, so not significant after correction.
- Behaviour: NO_SELF built 91.1 times per life vs 19.3 for FULL (MWU Holm 4.9e-48) and spent 42.3% of life on shelter vs 4.5%. Its comfort fraction was higher (0.722 vs 0.662, Holm 5.7e-06).
Reference essentials: OPEN 6.2%, no memory 0%, no energy sense 0%, all much worse than FULL. **No body sense 39.6% was not worse (p = 0.58), so this one is not replicated for Brain B.**

## Test 22-nb: foresight building world (life 1,200)
Original Test 22: all 10 primary Holm p >= 0.15. The essentials all had 0% survival.

**Brain A** (FULL survival 39.2% (94/240), thriving 68.3%): all 10 primary comparisons have Holm p = 1, so all are "replicated (both n.s.)". FULL_NOBUILD survived 44.6% (+5.4 pts, raw p 0.27).
Reference: OPEN 2.1%, no memory 2.9%, no energy sense 22.5%, all worse than FULL (Holm <= 1.1e-4).
Secondary: nothing significant.

**Brain B** (FULL survival 11.7% (28/240), thriving 36.7%): all 10 primary comparisons are "replicated (both n.s.)". The closest was FULL_NOBUILD thriving +8.3 pts (raw p 0.078, Holm 0.78). FULL_NOBUILD survived 15.4%.
Reference: OPEN 0.4%, no memory 0%, no energy sense 0%, all worse.
Secondary: NO_SELF changed behaviour a lot. It deposited 71.5 times per life vs 8.0 for FULL and banked 1.42 vs 0.38 (invest acts Holm 7.3e-11, banked Holm 1.2e-05), but survival did not change (9.2% vs 11.7%).

## Test 23-nb: ambition and planning
Original Test 23: smallest primary Holm p = 0.24 (survival, no projected self: 16.1% vs 26.7%).

**Brain A** (FULL survival 54.6% (131/240), thriving 78.8%): all 12 primary comparisons have Holm p = 1, so all are "replicated (both n.s.)". NO_SELF survival was 47.5% (-7.1 pts, raw p 0.14). FULL_NOBUILD survived 59.2%.
Secondary: NO_SELF had lower comfort (0.685 vs 0.732, Holm 0.011).
Reference: OPEN 14.2% and no memory 17.1% were worse. **No energy sense 47.5% was not significantly worse (p = 0.14), unlike the original.**

**Brain B** (FULL survival 34.6% (83/240), thriving 56.2%): all 12 primary comparisons are "replicated (both n.s.)".
- NO_SELF survival 24.2% (-10.4 pts, raw p 0.016, Holm 0.17, OR 0.60). This is the same direction as the original's non-significant lead.
- FULL_NOBUILD survival 45.8% (+11.2 pts, raw p 0.015, Holm 0.17). FULL_NOBUILD thriving 68.3% (+12.1 pts, raw p 0.008, Holm 0.099).
- NO_PREDICT survival 44.6% (+10.0 pts, raw p 0.032, Holm 0.29).
Secondary: FULL_NOBUILD had higher comfort (Holm 0.042). NO_SELF invested more (Holm 1.5e-10) but banked less (0.19 vs 0.25, Holm 0.0007).
Reference: OPEN 5.0%, no memory 0%, no energy sense 0%, all worse.

## Test 25-nb: hard world
Original Test 25: primary confirmed. Hard world FULL 7.8% vs NO_SELF 0.2% (p 5.6e-10).

| World | Brain A FULL | Brain A NO_SELF | Diff (Newcombe 95% CI) | p | Brain B FULL | Brain B NO_SELF | Diff (Newcombe 95% CI) | p |
|---|---|---|---|---|---|---|---|---|
| easy | 28.4% (128/450) | 23.8% (107/450) | +4.7 [-1.1, +10.4] | 0.13 (Holm 0.52) | 35.3% (159/450) | 13.8% (62/450) | +21.6 [+16.0, +26.9] | 5.0e-14 (Holm 2.5e-13) |
| **hard (PRIMARY)** | **16.7% (75/450)** | **13.6% (61/450)** | **+3.1 [-1.6, +7.8]** | **0.226** | **13.3% (60/450)** | **14.4% (65/450)** | **-1.1 [-5.7, +3.4]** | **0.70** |
| hard_severe | 6.0% | 4.4% | +1.6 | 0.37 (Holm 1) | 0.0% (0/450) | 1.3% (6/450) | -1.3 | 0.031 (Holm 0.062) |
| hard_nobody | 18.9% | 14.0% | +4.9 | 0.059 (Holm 0.29) | 21.3% | 15.1% | +6.2 | 0.020 (Holm 0.059) |
| hard_nolag | 16.7% | 16.4% | +0.2 | 1 (Holm 1) | 18.4% | 12.0% | +6.4 | 0.009 (Holm 0.037) |
| hard_noseason | 16.0% | 15.1% | +0.9 | 0.78 (Holm 1) | 14.7% | 12.2% | +2.4 | 0.33 (Holm 0.33) |

- **Brain A primary: NOT CONFIRMED** (p = 0.226, OR FULL/NO_SELF 1.27). No secondary world was significant. Interaction: logistic p = 0.997; difference-in-differences -1.6 pts [-9.0, +5.8]. The direction matched the original in every world, but the gaps were small.
- **Brain B primary: NOT CONFIRMED** (p = 0.70, OR 0.91). Interaction: logistic p = 2.5e-07, difference-in-differences -22.7 pts [-29.7, -15.6]. This is the opposite of the original pattern: the self-model helped in the easy world, not the hard world.
- **Brain B easy-trained transfer:** the plan trained Brain B in the easy world, because in the pilot Brain B trained in the hard world never learned to eat (0/40). It transferred: FULL survival was 35.3% in easy and 13.3% in hard, and 0% in hard_severe.
- **Per-individual spread (descriptive):**
  - Brain B individual 2 in the hard world survived 17/150 with the self-model and 0/150 without it. Individuals 1 and 3 went the other way (23 vs 30, 20 vs 35).
  - Brain A individuals 2 and 3 were weak in every world (for example, easy FULL 22 and 14 of 150), while individual 1 survived 92/150.
- In the hard world, Brain B FULL spent only 0.6% of life on shelter, vs 12.4% for NO_SELF. Its thriving was lower (27.8% vs 39.6%, uncorrected p = 0.0002).

## Overall
- The "quiet pillars don't matter" results of Tests 21-23 hold across brain types, with one new exception: Brain B in the building world thrived more without its self-model.
- The original brain's Test 25 hard-world self-model benefit did not carry over to either new brain.
- Some essentials are brain-dependent. Body sense was not needed by either new brain in Test 21. Removing Brain A's energy sense lowered its survival in Tests 21 and 22 but not significantly in Test 23, and it never dropped Brain A to 0% the way it did the original brain.

## Files
- Per world: /workspace/thesis-paper/test21-building-new-brains/, test22-foresight-new-brains/, test23-ambition-new-brains/, test25-hard-world-new-brains/. Each holds PLAN.md, PLAN.sha256, CODE_HASHES.txt, code/, models/, data/raw_trials.csv, data/seeds.json, results/results_table.txt and results/stats_t2X_new_brains.json.
- This summary: /workspace/thesis-paper/new-brains-replications-21-25/
