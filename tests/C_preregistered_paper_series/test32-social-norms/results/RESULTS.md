# Test 32 confirmatory results (run Dec 14, 2026, after locking)

Locked plan: PLAN.md SHA-256 472654dda59acb4a2e3103b9f5aafbeef91390a0c1a5d3a907ce29db4649bdcc (locked Dec 14, 2026,
10:58 AM PT; approved by James 10:57 AM PT). Hash verified unchanged before and after the run. Code t32_world.py
SHA-256 5f3c02026bcda0e8ca4259186a0fd2338f84a0f97907850b3ff11b55042802af, same as at lock.
Run: seeds 42000-42019 (never used in any pilot; pilots used 32001-32004, 32011-32014, 32021-32024), 20 lineages per
cell, 6 cells, 10 generations, 120 lineages, 9,600 creature-lives, 287.3 s wall.
Files: confirmatory_generations.csv, confirmatory_creatures.csv, confirmatory_transmission.csv,
confirmatory_summary.txt (t32_analyze.py), confirmatory_lr_analysis.txt (t32_lr_analysis.py),
confirmatory_extra.txt (t32_confirmatory_extra.py: Wilson CIs, Fisher tests, decision-rule checks, secondary contrasts).

## DEVIATIONS
None. The run followed PLAN.md exactly. One reporting note, not a deviation: t32_analyze.py ends its contrast block
with the line "(pilot contrasts are descriptive only; n is far too small for inference)", a leftover label from the
pilot analyses. The contrasts themselves are the planned ones (paired by seed, 10,000 sign flips, seed 32, Holm over
H1-H3) with n = 20.

## CONFIRMATORY (pre-registered)

### Per cell (mean over 20 lineages)
| cell | survival (creature-lives) | tokens/gen | score gen 0 -> gen 9 | ratchet slope | unseeded norms (Wilson 95% CI) |
|---|---|---|---|---|---|
| c+3 social | 1600/1600 | 1744 | 0.830 -> 0.817 | -0.0011 | 7/20 (0.181-0.567), all explore |
| c+3 inherit | 1596/1600 (3 battery, 1 temperature) | 1503 | 0.830 -> 0.809 | -0.0019 | 1/20 (0.009-0.236), explore |
| c+3 none | 1600/1600 | 1506 | 0.830 -> 0.829 | -0.0001 | 0/20 (0.000-0.161) |
| cap social | 1600/1600 | 1747 | 0.917 -> 0.789 | -0.0146 | 13/20 (0.433-0.819), explore 13, reciprocity 1 |
| cap inherit | 1580/1600 (20 battery) | 1326 | 0.917 -> 0.854 | -0.0063 | 0/20 (0.000-0.161) |
| cap none | 1600/1600 | 1341 | 0.917 -> 0.919 | +0.0001 | 0/20 (0.000-0.161) |

### Hypotheses (two-sided, paired by seed, sign-flip permutation 10,000, Holm over H1-H3; confirmed = Holm p < .05)
| hypothesis | estimate | raw p | Holm p | verdict |
|---|---|---|---|---|
| H1 c+3: social - inherit ratchet slope | +0.0008 | 0.3622 | 0.3622 | NOT CONFIRMED |
| H2 cap: social - inherit ratchet slope | -0.0083 | 0.0001 | 0.0003 | CONFIRMED |
| H3 social: c+3 - cap ratchet slope | +0.0136 | 0.0001 | 0.0003 | CONFIRMED |

Decision-rule checks: survival over the last 3 generations was 0.983-1.000 in every cell (threshold 75%), so no cell
is survival-limited. SD of group_score across lineages within a cell: the c+3 none cell is below 0.005 in every
generation (0.0029-0.0043), and cap none is below 0.005 pooled (0.0048) and in some generations. The none cells are
not part of H1-H3, so no primary test is affected; the descriptive social/inherit vs none comparisons involving
them should be read with that in mind. c+3 social and c+3 inherit fall below 0.005 only in their lowest generation
(min 0.0037).

### Unseeded norms (secondary, descriptive)
Fisher exact: c+3 social 7/20 vs inherit 1/20 p 0.0436; c+3 social vs none 0/20 p 0.0083; cap social 13/20 vs
inherit 0/20 p 0.00001; cap social vs none 0/20 p 0.00001.

Group-mean token weights, gen 0 -> gen 5 -> gen 9:
| cell | respect | kindness | cooperation | near_peer | explore | rest | look | reciprocity |
|---|---|---|---|---|---|---|---|---|
| c+3 social | 1.00, 0.97, 0.97 | 0.99, 0.91, 0.87 | 1.03, 1.27, 1.40 | +0.02, +0.13, +0.24 | +0.04, +0.31, +0.60 | -0.00, -0.04, -0.05 | +0.01, +0.04, +0.02 | +0.02, +0.13, +0.25 |
| c+3 inherit | 1.00, 0.96, 1.00 | 0.99, 0.98, 0.99 | 1.03, 1.02, 0.98 | +0.02, +0.05, +0.00 | +0.04, +0.10, +0.09 | -0.00, -0.00, +0.02 | +0.01, +0.04, +0.06 | +0.02, +0.04, +0.09 |
| c+3 none | 1.00, 0.99, 1.00 | 0.99, 0.98, 0.99 | 1.03, 1.03, 1.04 | +0.02, +0.02, +0.03 | +0.04, +0.05, +0.04 | -0.00, -0.00, +0.00 | +0.01, +0.01, -0.00 | +0.02, +0.02, +0.02 |
| cap social | 1.01, 0.99, 0.97 | 0.99, 0.90, 0.85 | 1.03, 1.27, 1.46 | +0.00, +0.06, +0.20 | +0.05, +0.42, +0.77 | +0.00, -0.04, -0.06 | -0.03, -0.08, -0.11 | +0.01, +0.10, +0.23 |
| cap inherit | 1.01, 0.99, 0.99 | 0.99, 1.00, 0.92 | 1.03, 1.02, 1.03 | +0.00, +0.02, +0.03 | +0.05, +0.06, +0.05 | +0.00, +0.00, -0.01 | -0.03, +0.04, +0.13 | +0.01, +0.03, +0.03 |
| cap none | 1.01, 1.01, 1.02 | 0.99, 0.99, 0.99 | 1.03, 1.03, 1.03 | +0.00, +0.00, +0.01 | +0.05, +0.04, +0.05 | +0.00, +0.00, +0.00 | -0.03, -0.03, -0.04 | +0.01, -0.00, +0.01 |

capacity_control social decline (acknowledged before locking): confirmed in the confirmatory data. Group score
0.917 -> 0.789, slope -0.0146; LOOK share of observed acts 0.42 -> 0.03; survival 1600/1600. cap inherit also
declines, less (slope -0.0063; LOOK 0.42 -> 0.25; 20 battery deaths). cap none stays flat (LOOK about 0.42-0.43).

### Other secondary contrasts (descriptive, not Holm)
- Persistence social - inherit: c+3 +0.0038 (p 0.0001), cap +0.0045 (p 0.0001).
- Agreement social - inherit: c+3 +0.0009 (p 0.2410), cap +0.0104 (p 0.0001).
- Seeded retention social - inherit: c+3 +0.0875 (p 0.0180), cap +0.1129 (p 0.0042).
- Complexity at gen 9 social - inherit: c+3 +0.60 (p 0.0019), cap +1.05 (p 0.0001).
- Ratchet slope social - none: c+3 -0.0010 (p 0.0001), cap -0.0148 (p 0.0001); inherit - none: c+3 -0.0019
  (p 0.0288), cap -0.0064 (p 0.0001).
- Transmission check: newborn token rule vs source cosine 0.989-0.990.

### Learning rate (pre-registered secondary, descriptive)
- Mean rate stays near 0.05 in every cell (gen 0 mean 0.0525; gen 9 means 0.0495-0.0527). SD falls from 0.0244 at
  gen 0 to 0.0147-0.0180 at gen 9. Slope of mean log rate per generation: c+3 social -0.0039, c+3 inherit +0.0023,
  c+3 none +0.0016, cap social +0.0054, cap inherit +0.0037, cap none -0.0003. Rates stayed within 0.0144-0.1265;
  none reached the clip bounds. No selection for faster or slower learning: offspring-weighted genetic-parent rate
  minus group mean was between -0.0002 and +0.0001.
- Fast learners and norm leadership: on the outcome-learning-only change, r(rate, contribution to the explore
  shift) = +0.465 (c+3 social) and +0.449 (cap social); within-generation demeaned +0.311 and +0.319. On the
  whole-life change, r = +0.163 (c+3 social, p 4.8e-11) and +0.147 (cap social, p 3.7e-9), but within-generation
  demeaned +0.008 and -0.016. So faster learners change their own rule more through outcome learning; once
  conformity has spread changes within the group, faster learners do not stand out in their whole-life change
  relative to their group-mates. Inherit and none cells: whole-life r between -0.027 and +0.029.
- Social-copying models are not faster learners: top-2 token earners vs others, mean rate 0.0498 vs 0.0499
  (c+3 social) and 0.0504 vs 0.0514 (cap social); copied-count-weighted 0.0498 vs 0.0498 (c+3) and 0.0504 vs 0.0511
  (cap).

## Caveats
- The primary outcome is the ratchet slope of group score. H2 and H3 are confirmed as differences, and the
  difference is a decline under social copying in capacity_control, not an improvement.
- Unseeded norms are defined on token-rule weights, i.e. what creatures reward, not on what they do. The outcome
  signal is battery-based, so a feature can gain weight because it tends to occur while battery rises.
- Explore norms appear under social copying while capacity_control social groups lose score, so norm emergence and
  group welfare move apart.
- Claim boundary: social and collective dynamics only, not consciousness.
