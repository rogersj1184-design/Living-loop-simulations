# README: test22-foresight-new-brains (different-brains replication, Dec 23, 2026)

Plain-language summary across all four worlds: ../new-brains-replications-21-25/SUMMARY_tests21-23-25_new_brains.md

Pre-registered plan: PLAN.md (SHA-256 in PLAN.sha256). Code hashes: CODE_HASHES.txt. Both verified unchanged before analysis.

## Pre-registered analysis output (results/results_table.txt)

```

===== Brain A =====
condition | survival | thriving | mean comfort | builds/life | deposits | withdrawals | % life on shelter | mean banked
FULL (FULL) | 39.2% (94/240) [33.2-45.5] | 68.3% (164/240) [62.2-73.9] | 0.654 | 160.2 | 4.6 | 4.6 | 47.3% | 0.32   [surv by individual {'1': 26, '2': 40, '3': 28}]
NO_PREDICT (planner off (prediction unused)) | 35.4% (85/240) [29.6-41.7] | 61.2% (147/240) [55.0-67.2] | 0.609 | 142.9 | 4.4 | 4.4 | 47.1% | 0.31   [surv by individual {'1': 15, '2': 43, '3': 27}]
NO_SELF (NO_SELF) | 41.2% (99/240) [35.2-47.6] | 66.2% (159/240) [60.1-71.9] | 0.658 | 145.7 | 6.7 | 3.9 | 50.1% | 0.50   [surv by individual {'1': 32, '2': 34, '3': 33}]
NO_FEEL (NO_FEEL) | 40.4% (97/240) [34.4-46.7] | 65.8% (158/240) [59.6-71.5] | 0.657 | 157.3 | 4.7 | 4.3 | 47.0% | 0.32   [surv by individual {'1': 23, '2': 35, '3': 39}]
NO_DAMAGE_SENSE (NO_DAMAGE_SENSE) | 41.2% (99/240) [35.2-47.6] | 66.7% (160/240) [60.5-72.3] | 0.657 | 155.8 | 4.9 | 4.7 | 47.1% | 0.35   [surv by individual {'1': 22, '2': 42, '3': 35}]
FULL_NOBUILD (FULL_NOBUILD) | 44.6% (107/240) [38.4-50.9] | 70.4% (169/240) [64.4-75.8] | 0.679 | 0.0 | 0.0 | 0.0 | 0.0% | 0.00   [surv by individual {'1': 32, '2': 41, '3': 34}]
OPEN (OPEN) | 2.1% (5/240) [0.9-4.8] | 4.6% (11/240) [2.6-8.0] | 0.098 | 2.9 | 0.3 | 0.1 | 5.0% | 0.02   [surv by individual {'1': 0, '2': 0, '3': 5}]
NO_MEMORY (NO_MEMORY) | 2.9% (7/240) [1.4-5.9] | 10.8% (26/240) [7.5-15.4] | 0.179 | 9.7 | 0.6 | 0.2 | 10.3% | 0.04   [surv by individual {'1': 0, '2': 4, '3': 3}]
NO_ENERGY_SENSE (NO_ENERGY_SENSE) | 22.5% (54/240) [17.7-28.2] | 51.7% (124/240) [45.4-57.9] | 0.511 | 112.3 | 5.6 | 5.7 | 45.5% | 0.38   [surv by individual {'1': 2, '2': 24, '3': 28}]
PRIMARY family (Holm over 10): FULL vs ...
  NO_PREDICT survived: ablation-FULL = -3.7 pts, raw p=0.45, Holm p=1 -> replicated (both n.s.)
  NO_PREDICT thriving: ablation-FULL = -7.1 pts, raw p=0.126, Holm p=1 -> replicated (both n.s.)
  NO_SELF survived: ablation-FULL = +2.1 pts, raw p=0.71, Holm p=1 -> replicated (both n.s.)
  NO_SELF thriving: ablation-FULL = -2.1 pts, raw p=0.697, Holm p=1 -> replicated (both n.s.)
  NO_FEEL survived: ablation-FULL = +1.3 pts, raw p=0.852, Holm p=1 -> replicated (both n.s.)
  NO_FEEL thriving: ablation-FULL = -2.5 pts, raw p=0.627, Holm p=1 -> replicated (both n.s.)
  NO_DAMAGE_SENSE survived: ablation-FULL = +2.1 pts, raw p=0.71, Holm p=1 -> replicated (both n.s.)
  NO_DAMAGE_SENSE thriving: ablation-FULL = -1.7 pts, raw p=0.77, Holm p=1 -> replicated (both n.s.)
  FULL_NOBUILD survived: ablation-FULL = +5.4 pts, raw p=0.267, Holm p=1 -> replicated (both n.s.)
  FULL_NOBUILD thriving: ablation-FULL = +2.1 pts, raw p=0.692, Holm p=1 -> replicated (both n.s.)
SECONDARY family (Holm over 9):
  NO_PREDICT comfort_frac MWU: raw p=0.221, Holm p=1
  NO_SELF comfort_frac MWU: raw p=0.71, Holm p=1
  NO_FEEL comfort_frac MWU: raw p=0.869, Holm p=1
  NO_DAMAGE_SENSE comfort_frac MWU: raw p=0.949, Holm p=1
  FULL_NOBUILD comfort_frac MWU: raw p=0.233, Holm p=1
  NO_PREDICT invest_acts MWU: raw p=0.474, Holm p=1
  NO_PREDICT mean_banked MWU: raw p=0.368, Holm p=1
  NO_SELF invest_acts MWU: raw p=0.573, Holm p=1
  NO_SELF mean_banked MWU: raw p=0.24, Holm p=1
REFERENCE essentials (Holm over 3), survival:
  OPEN: 2.1% (5/240) [0.9-4.8] vs FULL 39.2% (94/240) [33.2-45.5], raw p=7.5e-27, Holm p=2.2e-26
  NO_MEMORY: 2.9% (7/240) [1.4-5.9] vs FULL 39.2% (94/240) [33.2-45.5], raw p=6.9e-25, Holm p=1.4e-24
  NO_ENERGY_SENSE: 22.5% (54/240) [17.7-28.2] vs FULL 39.2% (94/240) [33.2-45.5], raw p=0.000109, Holm p=0.000109
Building used? FULL median builds = 120, mean % life on shelter = 47.3%

===== Brain B =====
condition | survival | thriving | mean comfort | builds/life | deposits | withdrawals | % life on shelter | mean banked
FULL (FULL) | 11.7% (28/240) [8.2-16.3] | 36.7% (88/240) [30.8-42.9] | 0.476 | 24.2 | 8.0 | 1.6 | 1.4% | 0.38   [surv by individual {'1': 12, '2': 8, '3': 8}]
NO_PREDICT (planner off (prediction unused)) | 15.0% (36/240) [11.0-20.1] | 39.6% (95/240) [33.6-45.9] | 0.495 | 25.4 | 8.4 | 1.5 | 1.4% | 0.38   [surv by individual {'1': 13, '2': 12, '3': 11}]
NO_SELF (NO_SELF) | 9.2% (22/240) [6.1-13.5] | 41.2% (99/240) [35.2-47.6] | 0.423 | 25.8 | 71.5 | 13.0 | 7.8% | 1.42   [surv by individual {'1': 4, '2': 5, '3': 13}]
NO_FEEL (NO_FEEL) | 10.8% (26/240) [7.5-15.4] | 41.7% (100/240) [35.6-48.0] | 0.466 | 22.6 | 5.1 | 1.4 | 1.0% | 0.31   [surv by individual {'1': 7, '2': 13, '3': 6}]
NO_DAMAGE_SENSE (NO_DAMAGE_SENSE) | 16.7% (40/240) [12.5-21.9] | 40.0% (96/240) [34.0-46.3] | 0.476 | 26.9 | 10.5 | 2.0 | 2.0% | 0.45   [surv by individual {'1': 16, '2': 11, '3': 13}]
FULL_NOBUILD (FULL_NOBUILD) | 15.4% (37/240) [11.4-20.5] | 45.0% (108/240) [38.8-51.3] | 0.512 | 0.0 | 0.0 | 0.0 | 0.0% | 0.00   [surv by individual {'1': 14, '2': 15, '3': 8}]
OPEN (OPEN) | 0.4% (1/240) [0.1-2.3] | 3.3% (8/240) [1.7-6.4] | 0.154 | 3.6 | 1.2 | 0.4 | 1.6% | 0.10   [surv by individual {'1': 0, '2': 0, '3': 1}]
NO_MEMORY (NO_MEMORY) | 0.0% (0/240) [0.0-1.6] | 0.0% (0/240) [0.0-1.6] | 0.060 | 1.3 | 0.6 | 0.1 | 0.7% | 0.06   [surv by individual {'1': 0, '2': 0, '3': 0}]
NO_ENERGY_SENSE (NO_ENERGY_SENSE) | 0.0% (0/240) [0.0-1.6] | 0.0% (0/240) [0.0-1.6] | 0.015 | 0.6 | 0.3 | 0.0 | 0.0% | 0.02   [surv by individual {'1': 0, '2': 0, '3': 0}]
PRIMARY family (Holm over 10): FULL vs ...
  NO_PREDICT survived: ablation-FULL = +3.3 pts, raw p=0.347, Holm p=1 -> replicated (both n.s.)
  NO_PREDICT thriving: ablation-FULL = +2.9 pts, raw p=0.573, Holm p=1 -> replicated (both n.s.)
  NO_SELF survived: ablation-FULL = -2.5 pts, raw p=0.455, Holm p=1 -> replicated (both n.s.)
  NO_SELF thriving: ablation-FULL = +4.6 pts, raw p=0.349, Holm p=1 -> replicated (both n.s.)
  NO_FEEL survived: ablation-FULL = -0.8 pts, raw p=0.885, Holm p=1 -> replicated (both n.s.)
  NO_FEEL thriving: ablation-FULL = +5.0 pts, raw p=0.304, Holm p=1 -> replicated (both n.s.)
  NO_DAMAGE_SENSE survived: ablation-FULL = +5.0 pts, raw p=0.15, Holm p=1 -> replicated (both n.s.)
  NO_DAMAGE_SENSE thriving: ablation-FULL = +3.3 pts, raw p=0.511, Holm p=1 -> replicated (both n.s.)
  FULL_NOBUILD survived: ablation-FULL = +3.8 pts, raw p=0.286, Holm p=1 -> replicated (both n.s.)
  FULL_NOBUILD thriving: ablation-FULL = +8.3 pts, raw p=0.0775, Holm p=0.775 -> replicated (both n.s.)
SECONDARY family (Holm over 9):
  NO_PREDICT comfort_frac MWU: raw p=0.548, Holm p=1
  NO_SELF comfort_frac MWU: raw p=0.389, Holm p=1
  NO_FEEL comfort_frac MWU: raw p=0.726, Holm p=1
  NO_DAMAGE_SENSE comfort_frac MWU: raw p=0.829, Holm p=1
  FULL_NOBUILD comfort_frac MWU: raw p=0.214, Holm p=1
  NO_PREDICT invest_acts MWU: raw p=0.759, Holm p=1
  NO_PREDICT mean_banked MWU: raw p=0.767, Holm p=1
  NO_SELF invest_acts MWU: raw p=8.1e-12, Holm p=7.3e-11
  NO_SELF mean_banked MWU: raw p=1.5e-06, Holm p=1.2e-05
REFERENCE essentials (Holm over 3), survival:
  OPEN: 0.4% (1/240) [0.1-2.3] vs FULL 11.7% (28/240) [8.2-16.3], raw p=5.1e-08, Holm p=5.1e-08
  NO_MEMORY: 0.0% (0/240) [0.0-1.6] vs FULL 11.7% (28/240) [8.2-16.3], raw p=3.2e-09, Holm p=9.7e-09
  NO_ENERGY_SENSE: 0.0% (0/240) [0.0-1.6] vs FULL 11.7% (28/240) [8.2-16.3], raw p=3.2e-09, Holm p=9.7e-09
Building used? FULL median builds = 16, mean % life on shelter = 1.4%
```
