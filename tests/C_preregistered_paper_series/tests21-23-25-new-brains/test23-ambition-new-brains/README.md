# README: test23-ambition-new-brains (different-brains replication, Dec 23, 2026)

Plain-language summary across all four worlds: ../new-brains-replications-21-25/SUMMARY_tests21-23-25_new_brains.md

Pre-registered plan: PLAN.md (SHA-256 in PLAN.sha256). Code hashes: CODE_HASHES.txt. Both verified unchanged before analysis.

## Pre-registered analysis output (results/results_table.txt)

```

===== Brain A =====
condition | survival | thriving | mean comfort | builds/life | deposits | withdrawals | % life on shelter | mean banked
FULL (FULL) | 54.6% (131/240) [48.3-60.8] | 78.8% (189/240) [73.1-83.5] | 0.732 | 53.5 | 8.4 | 20.5 | 48.2% | 0.53   [surv by individual {'1': 45, '2': 35, '3': 51}]
NO_PREDICT (planner off (prediction unused)) | 57.1% (137/240) [50.8-63.2] | 79.6% (191/240) [74.0-84.2] | 0.745 | 55.2 | 8.7 | 20.4 | 48.8% | 0.55   [surv by individual {'1': 42, '2': 41, '3': 54}]
NO_SELF (NO_SELF) | 47.5% (114/240) [41.3-53.8] | 74.2% (178/240) [68.3-79.3] | 0.685 | 44.3 | 5.5 | 10.5 | 37.4% | 0.33   [surv by individual {'1': 27, '2': 42, '3': 45}]
NO_FEEL (NO_FEEL) | 57.9% (139/240) [51.6-64.0] | 81.2% (195/240) [75.8-85.7] | 0.746 | 58.5 | 8.5 | 22.9 | 48.2% | 0.49   [surv by individual {'1': 42, '2': 44, '3': 53}]
NO_DAMAGE_SENSE (NO_DAMAGE_SENSE) | 52.1% (125/240) [45.8-58.3] | 78.3% (188/240) [72.7-83.1] | 0.724 | 53.0 | 8.2 | 19.9 | 48.5% | 0.52   [surv by individual {'1': 43, '2': 37, '3': 45}]
FULL_NOBUILD (FULL_NOBUILD) | 59.2% (142/240) [52.9-65.2] | 82.1% (197/240) [76.7-86.4] | 0.765 | 0.0 | 0.0 | 0.0 | 0.0% | 0.00   [surv by individual {'1': 46, '2': 40, '3': 56}]
NO_AMBITION (NO_AMBITION) | 52.1% (125/240) [45.8-58.3] | 76.2% (183/240) [70.5-81.2] | 0.714 | 53.6 | 8.6 | 19.6 | 48.6% | 0.55   [surv by individual {'1': 39, '2': 36, '3': 50}]
OPEN (OPEN) | 14.2% (34/240) [10.3-19.1] | 30.8% (74/240) [25.3-36.9] | 0.332 | 12.3 | 1.2 | 1.3 | 20.5% | 0.10   [surv by individual {'1': 14, '2': 20, '3': 0}]
NO_MEMORY (NO_MEMORY) | 17.1% (41/240) [12.8-22.4] | 43.3% (104/240) [37.2-49.7] | 0.413 | 22.8 | 3.5 | 7.8 | 27.5% | 0.22   [surv by individual {'1': 12, '2': 17, '3': 12}]
NO_ENERGY_SENSE (NO_ENERGY_SENSE) | 47.5% (114/240) [41.3-53.8] | 70.8% (170/240) [64.8-76.2] | 0.658 | 53.9 | 8.7 | 20.1 | 46.2% | 0.51   [surv by individual {'1': 37, '2': 24, '3': 53}]
PRIMARY family (Holm over 12): FULL vs ...
  NO_PREDICT survived: ablation-FULL = +2.5 pts, raw p=0.646, Holm p=1 -> replicated (both n.s.)
  NO_PREDICT thriving: ablation-FULL = +0.8 pts, raw p=0.911, Holm p=1 -> replicated (both n.s.)
  NO_SELF survived: ablation-FULL = -7.1 pts, raw p=0.144, Holm p=1 -> replicated (both n.s.)
  NO_SELF thriving: ablation-FULL = -4.6 pts, raw p=0.282, Holm p=1 -> replicated (both n.s.)
  NO_FEEL survived: ablation-FULL = +3.3 pts, raw p=0.52, Holm p=1 -> replicated (both n.s.)
  NO_FEEL thriving: ablation-FULL = +2.5 pts, raw p=0.568, Holm p=1 -> replicated (both n.s.)
  NO_DAMAGE_SENSE survived: ablation-FULL = -2.5 pts, raw p=0.647, Holm p=1 -> replicated (both n.s.)
  NO_DAMAGE_SENSE thriving: ablation-FULL = -0.4 pts, raw p=1, Holm p=1 -> replicated (both n.s.)
  FULL_NOBUILD survived: ablation-FULL = +4.6 pts, raw p=0.357, Holm p=1 -> replicated (both n.s.)
  FULL_NOBUILD thriving: ablation-FULL = +3.3 pts, raw p=0.421, Holm p=1 -> replicated (both n.s.)
  NO_AMBITION survived: ablation-FULL = -2.5 pts, raw p=0.647, Holm p=1 -> replicated (both n.s.)
  NO_AMBITION thriving: ablation-FULL = -2.5 pts, raw p=0.585, Holm p=1 -> replicated (both n.s.)
SECONDARY family (Holm over 10):
  NO_PREDICT comfort_frac MWU: raw p=0.59, Holm p=1
  NO_SELF comfort_frac MWU: raw p=0.00113, Holm p=0.0113
  NO_FEEL comfort_frac MWU: raw p=0.569, Holm p=1
  NO_DAMAGE_SENSE comfort_frac MWU: raw p=0.572, Holm p=1
  FULL_NOBUILD comfort_frac MWU: raw p=0.561, Holm p=1
  NO_AMBITION comfort_frac MWU: raw p=0.549, Holm p=1
  NO_PREDICT invest_acts MWU: raw p=0.731, Holm p=1
  NO_PREDICT mean_banked MWU: raw p=0.87, Holm p=1
  NO_SELF invest_acts MWU: raw p=0.0156, Holm p=0.14
  NO_SELF mean_banked MWU: raw p=0.0538, Holm p=0.431
REFERENCE essentials (Holm over 3), survival:
  OPEN: 14.2% (34/240) [10.3-19.1] vs FULL 54.6% (131/240) [48.3-60.8], raw p=3.5e-21, Holm p=1.1e-20
  NO_MEMORY: 17.1% (41/240) [12.8-22.4] vs FULL 54.6% (131/240) [48.3-60.8], raw p=6.3e-18, Holm p=1.3e-17
  NO_ENERGY_SENSE: 47.5% (114/240) [41.3-53.8] vs FULL 54.6% (131/240) [48.3-60.8], raw p=0.144, Holm p=0.144
Building used? FULL median builds = 44, mean % life on shelter = 48.2%

===== Brain B =====
condition | survival | thriving | mean comfort | builds/life | deposits | withdrawals | % life on shelter | mean banked
FULL (FULL) | 34.6% (83/240) [28.9-40.8] | 56.2% (135/240) [49.9-62.4] | 0.595 | 12.2 | 3.1 | 0.4 | 2.3% | 0.25   [surv by individual {'1': 35, '2': 23, '3': 25}]
NO_PREDICT (planner off (prediction unused)) | 44.6% (107/240) [38.4-50.9] | 65.0% (156/240) [58.8-70.8] | 0.662 | 14.9 | 3.3 | 0.2 | 2.0% | 0.28   [surv by individual {'1': 39, '2': 30, '3': 38}]
NO_SELF (NO_SELF) | 24.2% (58/240) [19.2-30.0] | 55.4% (133/240) [49.1-61.6] | 0.517 | 23.9 | 2.4 | 1.7 | 12.8% | 0.19   [surv by individual {'1': 21, '2': 17, '3': 20}]
NO_FEEL (NO_FEEL) | 42.9% (103/240) [36.8-49.2] | 64.2% (154/240) [57.9-70.0] | 0.633 | 11.4 | 3.1 | 0.3 | 1.3% | 0.26   [surv by individual {'1': 38, '2': 31, '3': 34}]
NO_DAMAGE_SENSE (NO_DAMAGE_SENSE) | 38.8% (93/240) [32.8-45.0] | 57.1% (137/240) [50.8-63.2] | 0.583 | 12.8 | 3.3 | 0.3 | 2.0% | 0.28   [surv by individual {'1': 32, '2': 34, '3': 27}]
FULL_NOBUILD (FULL_NOBUILD) | 45.8% (110/240) [39.6-52.2] | 68.3% (164/240) [62.2-73.9] | 0.668 | 0.0 | 0.0 | 0.0 | 0.0% | 0.00   [surv by individual {'1': 40, '2': 37, '3': 33}]
NO_AMBITION (NO_AMBITION) | 40.0% (96/240) [34.0-46.3] | 65.4% (157/240) [59.2-71.1] | 0.636 | 13.3 | 3.4 | 0.2 | 2.1% | 0.29   [surv by individual {'1': 35, '2': 35, '3': 26}]
OPEN (OPEN) | 5.0% (12/240) [2.9-8.5] | 23.3% (56/240) [18.4-29.1] | 0.262 | 5.5 | 1.5 | 0.5 | 9.1% | 0.12   [surv by individual {'1': 5, '2': 2, '3': 5}]
NO_MEMORY (NO_MEMORY) | 0.0% (0/240) [0.0-1.6] | 0.8% (2/240) [0.2-3.0] | 0.074 | 1.2 | 0.6 | 0.1 | 0.7% | 0.05   [surv by individual {'1': 0, '2': 0, '3': 0}]
NO_ENERGY_SENSE (NO_ENERGY_SENSE) | 0.0% (0/240) [0.0-1.6] | 0.0% (0/240) [0.0-1.6] | 0.026 | 0.6 | 0.3 | 0.0 | 0.0% | 0.03   [surv by individual {'1': 0, '2': 0, '3': 0}]
PRIMARY family (Holm over 12): FULL vs ...
  NO_PREDICT survived: ablation-FULL = +10.0 pts, raw p=0.0317, Holm p=0.285 -> replicated (both n.s.)
  NO_PREDICT thriving: ablation-FULL = +8.8 pts, raw p=0.0616, Holm p=0.431 -> replicated (both n.s.)
  NO_SELF survived: ablation-FULL = -10.4 pts, raw p=0.016, Holm p=0.169 -> replicated (both n.s.)
  NO_SELF thriving: ablation-FULL = -0.8 pts, raw p=0.927, Holm p=1 -> replicated (both n.s.)
  NO_FEEL survived: ablation-FULL = +8.3 pts, raw p=0.0749, Holm p=0.45 -> replicated (both n.s.)
  NO_FEEL thriving: ablation-FULL = +7.9 pts, raw p=0.0931, Holm p=0.466 -> replicated (both n.s.)
  NO_DAMAGE_SENSE survived: ablation-FULL = +4.2 pts, raw p=0.394, Holm p=1 -> replicated (both n.s.)
  NO_DAMAGE_SENSE thriving: ablation-FULL = +0.8 pts, raw p=0.927, Holm p=1 -> replicated (both n.s.)
  FULL_NOBUILD survived: ablation-FULL = +11.2 pts, raw p=0.0154, Holm p=0.169 -> replicated (both n.s.)
  FULL_NOBUILD thriving: ablation-FULL = +12.1 pts, raw p=0.00828, Holm p=0.0994 -> replicated (both n.s.)
  NO_AMBITION survived: ablation-FULL = +5.4 pts, raw p=0.257, Holm p=1 -> replicated (both n.s.)
  NO_AMBITION thriving: ablation-FULL = +9.2 pts, raw p=0.0494, Holm p=0.395 -> replicated (both n.s.)
SECONDARY family (Holm over 10):
  NO_PREDICT comfort_frac MWU: raw p=0.0132, Holm p=0.0923
  NO_SELF comfort_frac MWU: raw p=0.435, Holm p=0.87
  NO_FEEL comfort_frac MWU: raw p=0.135, Holm p=0.589
  NO_DAMAGE_SENSE comfort_frac MWU: raw p=0.604, Holm p=0.87
  FULL_NOBUILD comfort_frac MWU: raw p=0.00526, Holm p=0.0421
  NO_AMBITION comfort_frac MWU: raw p=0.163, Holm p=0.589
  NO_PREDICT invest_acts MWU: raw p=0.0669, Holm p=0.401
  NO_PREDICT mean_banked MWU: raw p=0.118, Holm p=0.589
  NO_SELF invest_acts MWU: raw p=1.5e-11, Holm p=1.5e-10
  NO_SELF mean_banked MWU: raw p=7.9e-05, Holm p=0.000715
REFERENCE essentials (Holm over 3), survival:
  OPEN: 5.0% (12/240) [2.9-8.5] vs FULL 34.6% (83/240) [28.9-40.8], raw p=4.8e-17, Holm p=4.8e-17
  NO_MEMORY: 0.0% (0/240) [0.0-1.6] vs FULL 34.6% (83/240) [28.9-40.8], raw p=3.7e-29, Holm p=1.1e-28
  NO_ENERGY_SENSE: 0.0% (0/240) [0.0-1.6] vs FULL 34.6% (83/240) [28.9-40.8], raw p=3.7e-29, Holm p=1.1e-28
Building used? FULL median builds = 8, mean % life on shelter = 2.3%
```
