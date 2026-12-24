# README: test25-hard-world-new-brains (different-brains replication, Dec 23, 2026)

Plain-language summary across all four worlds: ../new-brains-replications-21-25/SUMMARY_tests21-23-25_new_brains.md

Pre-registered plan: PLAN.md (SHA-256 in PLAN.sha256). Code hashes: CODE_HASHES.txt. Both verified unchanged before analysis.

## Pre-registered analysis output (results/results_table.txt)

```

===== Brain A =====
world | FULL survival | NO_SELF survival | diff FULL-NO_SELF (Newcombe 95% CI) | Fisher p | FULL thriving | NO_SELF thriving | FULL life | NO_SELF life
easy | 28.4% (128/450) [24.5-32.8] | 23.8% (107/450) [20.1-27.9] | +4.7 pts [-1.1, +10.4] | 0.129 | 53.6% (241/450) [48.9-58.1] | 45.6% (205/450) [41.0-50.2] | 466 | 425  [per individual FULL/NO_SELF survivors: {'1': [92, 84], '2': [22, 19], '3': [14, 4]}]
hard | 16.7% (75/450) [13.5-20.4] | 13.6% (61/450) [10.7-17.0] | +3.1 pts [-1.6, +7.8] | 0.226 | 39.8% (179/450) [35.4-44.4] | 31.6% (142/450) [27.4-36.0] | 364 | 315  [per individual FULL/NO_SELF survivors: {'1': [56, 52], '2': [10, 5], '3': [9, 4]}]
hard_severe | 6.0% (27/450) [4.2-8.6] | 4.4% (20/450) [2.9-6.8] | +1.6 pts [-1.4, +4.6] | 0.369 | 16.4% (74/450) [13.3-20.2] | 16.7% (75/450) [13.5-20.4] | 270 | 251  [per individual FULL/NO_SELF survivors: {'1': [20, 16], '2': [4, 2], '3': [3, 2]}]
hard_nobody | 18.9% (85/450) [15.5-22.8] | 14.0% (63/450) [11.1-17.5] | +4.9 pts [+0.0, +9.7] | 0.0587 | 44.2% (199/450) [39.7-48.8] | 36.2% (163/450) [31.9-40.8] | 390 | 334  [per individual FULL/NO_SELF survivors: {'1': [62, 55], '2': [14, 5], '3': [9, 3]}]
hard_nolag | 16.7% (75/450) [13.5-20.4] | 16.4% (74/450) [13.3-20.2] | +0.2 pts [-4.6, +5.1] | 1 | 43.3% (195/450) [38.8-47.9] | 40.0% (180/450) [35.6-44.6] | 378 | 361  [per individual FULL/NO_SELF survivors: {'1': [45, 59], '2': [17, 10], '3': [13, 5]}]
hard_noseason | 16.0% (72/450) [12.9-19.7] | 15.1% (68/450) [12.1-18.7] | +0.9 pts [-3.9, +5.6] | 0.783 | 40.2% (181/450) [35.8-44.8] | 32.0% (144/450) [27.9-36.4] | 359 | 323  [per individual FULL/NO_SELF survivors: {'1': [55, 59], '2': [8, 6], '3': [9, 3]}]
PRIMARY (hard world, FULL vs NO_SELF survival, single test alpha 0.05): p=0.226 -> NOT CONFIRMED
SECONDARY worlds (Holm over 5):
  easy: raw p=0.129, Holm p=0.516
  hard_severe: raw p=0.369, Holm p=1
  hard_nobody: raw p=0.0587, Holm p=0.294
  hard_nolag: raw p=1, Holm p=1
  hard_noseason: raw p=0.783, Holm p=1
INTERACTION self_on x hard (logistic Wald, easy+hard): coef=0.001, z=0.00, p=0.997; difference-in-differences -1.6 pts, 95% CI [-9.0, +5.8]
Descriptive secondaries in hard (uncorrected): comfort_frac: FULL 0.405 vs NO_SELF 0.342, MWU p=0.0206; mean_banked: FULL 0.072 vs NO_SELF 0.058, MWU p=0.00139; frac_life_on_shelter: FULL 0.279 vs NO_SELF 0.270, MWU p=0.794; invest_acts: FULL 39.069 vs NO_SELF 34.778, MWU p=0.0162; life_steps: FULL 363.678 vs NO_SELF 314.502, MWU p=0.0725; withdrawals: FULL 6.898 vs NO_SELF 5.416, MWU p=0.000251
  thriving hard: Fisher p=0.0122

===== Brain B =====
world | FULL survival | NO_SELF survival | diff FULL-NO_SELF (Newcombe 95% CI) | Fisher p | FULL thriving | NO_SELF thriving | FULL life | NO_SELF life
easy | 35.3% (159/450) [31.1-39.9] | 13.8% (62/450) [10.9-17.3] | +21.6 pts [+16.0, +26.9] | 5.0e-14 | 57.6% (259/450) [52.9-62.0] | 42.9% (193/450) [38.4-47.5] | 527 | 382  [per individual FULL/NO_SELF survivors: {'1': [62, 34], '2': [49, 9], '3': [48, 19]}]
hard | 13.3% (60/450) [10.5-16.8] | 14.4% (65/450) [11.5-18.0] | -1.1 pts [-5.7, +3.4] | 0.7 | 27.8% (125/450) [23.8-32.1] | 39.6% (178/450) [35.1-44.1] | 378 | 394  [per individual FULL/NO_SELF survivors: {'1': [23, 30], '2': [17, 0], '3': [20, 35]}]
hard_severe | 0.0% (0/450) [0.0-0.8] | 1.3% (6/450) [0.6-2.9] | -1.3 pts [-2.9, -0.2] | 0.0307 | 0.0% (0/450) [0.0-0.8] | 6.2% (28/450) [4.3-8.8] | 162 | 245  [per individual FULL/NO_SELF survivors: {'1': [0, 5], '2': [0, 0], '3': [0, 1]}]
hard_nobody | 21.3% (96/450) [17.8-25.4] | 15.1% (68/450) [12.1-18.7] | +6.2 pts [+1.2, +11.2] | 0.0195 | 34.9% (157/450) [30.6-39.4] | 40.2% (181/450) [35.8-44.8] | 421 | 402  [per individual FULL/NO_SELF survivors: {'1': [34, 42], '2': [24, 0], '3': [38, 26]}]
hard_nolag | 18.4% (83/450) [15.1-22.3] | 12.0% (54/450) [9.3-15.3] | +6.4 pts [+1.7, +11.1] | 0.00919 | 46.0% (207/450) [41.4-50.6] | 39.1% (176/450) [34.7-43.7] | 452 | 363  [per individual FULL/NO_SELF survivors: {'1': [30, 31], '2': [20, 6], '3': [33, 17]}]
hard_noseason | 14.7% (66/450) [11.7-18.2] | 12.2% (55/450) [9.5-15.6] | +2.4 pts [-2.0, +6.9] | 0.329 | 25.8% (116/450) [22.0-30.0] | 39.8% (179/450) [35.4-44.4] | 391 | 382  [per individual FULL/NO_SELF survivors: {'1': [23, 28], '2': [17, 3], '3': [26, 24]}]
PRIMARY (hard world, FULL vs NO_SELF survival, single test alpha 0.05): p=0.7 -> NOT CONFIRMED
SECONDARY worlds (Holm over 5):
  easy: raw p=5.0e-14, Holm p=2.5e-13
  hard_severe: raw p=0.0307, Holm p=0.0615
  hard_nobody: raw p=0.0195, Holm p=0.0586
  hard_nolag: raw p=0.00919, Holm p=0.0368
  hard_noseason: raw p=0.329, Holm p=0.329
INTERACTION self_on x hard (logistic Wald, easy+hard): coef=-1.322, z=-5.16, p=2.5e-07; difference-in-differences -22.7 pts, 95% CI [-29.7, -15.6]
Descriptive secondaries in hard (uncorrected): comfort_frac: FULL 0.338 vs NO_SELF 0.442, MWU p=8.3e-07; mean_banked: FULL 0.206 vs NO_SELF 0.227, MWU p=0.0124; frac_life_on_shelter: FULL 0.006 vs NO_SELF 0.124, MWU p=2.8e-95; invest_acts: FULL 11.129 vs NO_SELF 23.844, MWU p=3.0e-52; life_steps: FULL 378.276 vs NO_SELF 393.729, MWU p=0.0445; withdrawals: FULL 0.311 vs NO_SELF 1.236, MWU p=5.4e-30
  thriving hard: Fisher p=0.000239
```
