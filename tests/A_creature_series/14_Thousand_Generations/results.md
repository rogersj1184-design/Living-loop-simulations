
# MAIN RUN (eta 0.08, delta 0.06): 20 lineages per condition, 1200 generations, first rule change at gen 300

## Checkpoints (mean over lineages): born-knowing P (chance 0.167) / hunch strength S
| cond | gen 0 | gen 10 | gen 25 | gen 50 | gen 100 | gen 200 | gen 299 |
|---|---|---|---|---|---|---|---|
| USE | 0.20 / 0.09 | 0.39 / 0.46 | 0.76 / 1.13 | 0.95 / 2.05 | 0.97 / 2.61 | 0.97 / 2.65 | 0.61 / 1.45 |
| PLAIN | 0.22 / 0.12 | 0.43 / 0.53 | 0.69 / 0.97 | 0.81 / 1.24 | 0.82 / 1.32 | 0.82 / 1.32 | 0.54 / 0.76 |
| NONE | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 |
| GENETIC | 0.18 / 0.04 | 0.48 / 0.67 | 0.76 / 1.33 | 0.89 / 1.95 | 0.95 / 2.58 | 0.97 / 3.23 | 0.66 / 2.17 |
| SHUFFLED | 0.17 / 0.00 | 0.17 / 0.01 | 0.18 / 0.02 | 0.18 / 0.06 | 0.18 / 0.08 | 0.18 / 0.08 | 0.17 / 0.02 |
| USE-NOSEL | 0.18 / 0.05 | 0.28 / 0.26 | 0.58 / 0.77 | 0.90 / 1.72 | 0.96 / 2.50 | 0.97 / 2.60 | 0.60 / 1.42 |

## Late-window summary (generations 200-300, before first change)
| cond | born-knowing P | S | time to first reward | share rewarded | lifetime reward | clutter mean abs H elsewhere |
|---|---|---|---|---|---|---|
| USE | 0.965 | 2.60 | 9.8 | 1.00 | 7.59 | 0.03 |
| PLAIN | 0.814 | 1.31 | 11.4 | 1.00 | 7.14 | 0.07 |
| NONE | 0.167 | 0.00 | 34.8 | 0.72 | 2.19 | 0.00 |
| GENETIC | 0.974 | 3.38 | 9.8 | 1.00 | 7.61 | 1.10 |
| SHUFFLED | 0.184 | 0.08 | 37.2 | 0.63 | 1.98 | 0.10 |
| USE-NOSEL | 0.956 | 2.56 | 10.0 | 1.00 | 7.55 | 0.03 |

## A. born-knowing P, gens 200-300
- P USE vs NONE: 0.965 vs 0.167 (n=20), p=0.0000, Holm p=0.0000
- P USE vs PLAIN: 0.965 vs 0.814 (n=20), p=0.0000, Holm p=0.0000
- P USE vs GENETIC: 0.965 vs 0.974 (n=20), p=0.0266, Holm p=0.0266
- P USE vs SHUFFLED: 0.965 vs 0.184 (n=20), p=0.0000, Holm p=0.0000
- P USE vs USE-NOSEL: 0.965 vs 0.956 (n=20), p=0.0001, Holm p=0.0002
- P GENETIC vs NONE: 0.974 vs 0.167 (n=20), p=0.0000, Holm p=0.0000

## B. time to first reward (steps; lower = faster), gens 200-300
- tfirst USE vs NONE: 9.8 vs 34.8 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs PLAIN: 9.8 vs 11.4 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs GENETIC: 9.8 vs 9.8 (n=20), p=0.0400, Holm p=0.0800
- tfirst USE vs SHUFFLED: 9.8 vs 37.2 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs USE-NOSEL: 9.8 vs 10.0 (n=20), p=0.2305, Holm p=0.2305
- tfirst GENETIC vs NONE: 9.8 vs 34.8 (n=20), p=0.0000, Holm p=0.0000

## C. whole-run mean lifetime reward
- fitness USE vs NONE: 7.74 vs 2.47 (n=20), p=0.0000, Holm p=0.0000
- fitness USE vs SHUFFLED: 7.74 vs 2.25 (n=20), p=0.0000, Holm p=0.0000
- fitness USE vs GENETIC: 7.74 vs 7.26 (n=20), p=0.0759, Holm p=0.0759
- fitness USE vs PLAIN: 7.74 vs 7.51 (n=20), p=0.0000, Holm p=0.0000

## D. first rule change (gen 300): fade of the old hunch / rebuild of a new one (gens; censored at 150; lineages with pre-change P>0.30)
| cond | lineages defined | pre-change P | P_old at +0/+10/+50 | P(new rule) at +0/+10/+50 | median fade | median rebuild |
|---|---|---|---|---|---|---|
| USE | 20/20 | 0.96 | 0.96/0.87/0.33 | 0.15/0.42/0.87 | 32 | 16 |
| PLAIN | 20/20 | 0.81 | 0.81/0.59/0.22 | 0.16/0.45/0.78 | 16 | 12 |
| NONE | 0/20 | 0.17 | 0.17/0.17/0.17 | 0.17/0.17/0.17 | nan | nan |
| GENETIC | 20/20 | 0.97 | 0.98/0.93/0.85 | 0.17/0.55/0.81 | 150 | 10 |
| SHUFFLED | 1/20 | 0.18 | 0.18/0.19/0.18 | 0.15/0.17/0.20 | 47 | 150 |
| USE-NOSEL | 20/20 | 0.95 | 0.94/0.85/0.29 | 0.16/0.31/0.80 | 28 | 24 |
- fade time USE vs PLAIN: 30.8 vs 16.2 (n=20), p=0.0001, Holm p=0.0002
- fade time USE vs GENETIC: 30.8 vs 121.0 (n=20), p=0.0001, Holm p=0.0002
- rebuild time USE vs PLAIN: 22.4 vs 13.2 (n=20), p=0.0006, Holm p=0.0013
- rebuild time USE vs GENETIC: 22.4 vs 20.1 (n=20), p=0.1614, Holm p=0.1614

## F. does hunch strength keep growing? slope of S per 100 generations over gens 100-299 (one-sample Wilcoxon vs 0)
- slope S/100gen USE: -0.065 vs 0.000 (n=20), p=0.5706, Holm p=1.0000
- slope S/100gen PLAIN: -0.023 vs 0.000 (n=20), p=0.6215, Holm p=1.0000
- slope S/100gen GENETIC: 0.409 vs 0.000 (n=20), p=0.0000, Holm p=0.0000

## Exploratory: successive rule changes (does the hunch rebuild faster later?) - median generations to rebuild (midpoint rule, defined if previous plateau P>0.30), by epoch
- USE: epoch 1: 16 (n=20); epoch 2: 12 (n=20); epoch 3: 14 (n=20); epoch 4: 12 (n=18); epoch 5: n/a
- PLAIN: epoch 1: 12 (n=20); epoch 2: 10 (n=20); epoch 3: 12 (n=20); epoch 4: 10 (n=18); epoch 5: n/a
- GENETIC: epoch 1: 10 (n=20); epoch 2: 12 (n=20); epoch 3: 11 (n=20); epoch 4: 10 (n=16); epoch 5: n/a
- USE-NOSEL: epoch 1: 24 (n=20); epoch 2: 18 (n=20); epoch 3: 18 (n=20); epoch 4: 14 (n=18); epoch 5: n/a

## Exploratory: plateau born-knowing P (mean of the last 50 gens of each epoch) by epoch
- USE: 0.96, 0.92, 0.93, 0.94, 0.89
- PLAIN: 0.81, 0.82, 0.83, 0.85, 0.82
- NONE: 0.17, 0.17, 0.17, 0.17, 0.17
- GENETIC: 0.97, 0.96, 0.96, 0.87, 0.86
- SHUFFLED: 0.18, 0.18, 0.21, 0.13, 0.19
- USE-NOSEL: 0.95, 0.89, 0.91, 0.92, 0.84

# SLOW-TRANSMISSION ROBUSTNESS SET (eta 0.02, delta 0.015), same tests, window gens 200-299: 20 lineages per condition, 2000 generations, first rule change at gen 300

## Checkpoints (mean over lineages): born-knowing P (chance 0.167) / hunch strength S
| cond | gen 0 | gen 10 | gen 25 | gen 50 | gen 100 | gen 200 | gen 299 |
|---|---|---|---|---|---|---|---|
| USE | 0.18 / 0.02 | 0.21 / 0.12 | 0.31 / 0.32 | 0.49 / 0.63 | 0.78 / 1.23 | 0.94 / 2.12 | 0.60 / 1.33 |
| PLAIN | 0.18 / 0.03 | 0.23 / 0.16 | 0.35 / 0.39 | 0.52 / 0.68 | 0.72 / 1.03 | 0.81 / 1.27 | 0.53 / 0.73 |
| NONE | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 |
| GENETIC | 0.18 / 0.03 | 0.45 / 0.62 | 0.73 / 1.28 | 0.88 / 1.93 | 0.95 / 2.59 | 0.97 / 3.09 | 0.67 / 2.03 |
| SHUFFLED | 0.17 / -0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.01 | 0.18 / 0.04 | 0.18 / 0.07 | 0.17 / 0.03 |
| USE-NOSEL | 0.17 / 0.01 | 0.19 / 0.06 | 0.23 / 0.16 | 0.33 / 0.36 | 0.62 / 0.87 | 0.88 / 1.81 | 0.59 / 1.23 |

## Late-window summary (generations 200-300, before first change)
| cond | born-knowing P | S | time to first reward | share rewarded | lifetime reward | clutter mean abs H elsewhere |
|---|---|---|---|---|---|---|
| USE | 0.951 | 2.27 | 10.0 | 1.00 | 7.56 | 0.03 |
| PLAIN | 0.814 | 1.29 | 11.3 | 1.00 | 7.15 | 0.07 |
| NONE | 0.167 | 0.00 | 34.8 | 0.72 | 2.19 | 0.00 |
| GENETIC | 0.969 | 3.13 | 9.8 | 1.00 | 7.60 | 1.12 |
| SHUFFLED | 0.184 | 0.08 | 37.1 | 0.64 | 1.98 | 0.09 |
| USE-NOSEL | 0.909 | 2.03 | 10.6 | 1.00 | 7.42 | 0.03 |

## A. born-knowing P, gens 200-300
- P USE vs NONE: 0.951 vs 0.167 (n=20), p=0.0000, Holm p=0.0000
- P USE vs PLAIN: 0.951 vs 0.814 (n=20), p=0.0000, Holm p=0.0000
- P USE vs GENETIC: 0.951 vs 0.969 (n=20), p=0.8408, Holm p=0.8408
- P USE vs SHUFFLED: 0.951 vs 0.184 (n=20), p=0.0000, Holm p=0.0000
- P USE vs USE-NOSEL: 0.951 vs 0.909 (n=20), p=0.0000, Holm p=0.0000
- P GENETIC vs NONE: 0.969 vs 0.167 (n=20), p=0.0000, Holm p=0.0000

## B. time to first reward (steps; lower = faster), gens 200-300
- tfirst USE vs NONE: 10.0 vs 34.8 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs PLAIN: 10.0 vs 11.3 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs GENETIC: 10.0 vs 9.8 (n=20), p=0.8124, Holm p=0.8124
- tfirst USE vs SHUFFLED: 10.0 vs 37.1 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs USE-NOSEL: 10.0 vs 10.6 (n=20), p=0.0003, Holm p=0.0005
- tfirst GENETIC vs NONE: 9.8 vs 34.8 (n=20), p=0.0000, Holm p=0.0000

## C. whole-run mean lifetime reward
- fitness USE vs NONE: 6.85 vs 2.46 (n=20), p=0.0000, Holm p=0.0000
- fitness USE vs SHUFFLED: 6.85 vs 2.23 (n=20), p=0.0000, Holm p=0.0000
- fitness USE vs GENETIC: 6.85 vs 7.13 (n=20), p=0.1054, Holm p=0.2108
- fitness USE vs PLAIN: 6.85 vs 6.85 (n=20), p=0.9854, Holm p=0.9854

## D. first rule change (gen 300): fade of the old hunch / rebuild of a new one (gens; censored at 150; lineages with pre-change P>0.30)
| cond | lineages defined | pre-change P | P_old at +0/+10/+50 | P(new rule) at +0/+10/+50 | median fade | median rebuild |
|---|---|---|---|---|---|---|
| USE | 20/20 | 0.96 | 0.96/0.94/0.81 | 0.15/0.21/0.50 | 122 | 62 |
| PLAIN | 20/20 | 0.82 | 0.82/0.76/0.54 | 0.16/0.23/0.51 | 62 | 46 |
| NONE | 0/20 | 0.17 | 0.17/0.17/0.17 | 0.17/0.17/0.17 | nan | nan |
| GENETIC | 20/20 | 0.97 | 0.97/0.93/0.85 | 0.13/0.56/0.83 | 150 | 8 |
| SHUFFLED | 1/20 | 0.18 | 0.18/0.18/0.18 | 0.15/0.16/0.19 | 150 | 150 |
| USE-NOSEL | 20/20 | 0.92 | 0.93/0.90/0.75 | 0.16/0.19/0.36 | 94 | 94 |
- fade time USE vs PLAIN: 109.8 vs 64.7 (n=20), p=0.0001, Holm p=0.0002
- fade time USE vs GENETIC: 109.8 vs 122.8 (n=20), p=0.1981, Holm p=0.1981
- rebuild time USE vs PLAIN: 72.2 vs 51.1 (n=20), p=0.0002, Holm p=0.0002
- rebuild time USE vs GENETIC: 72.2 vs 17.1 (n=20), p=0.0001, Holm p=0.0002

## F. does hunch strength keep growing? slope of S per 100 generations over gens 100-299 (one-sample Wilcoxon vs 0)
- slope S/100gen USE: 0.560 vs 0.000 (n=20), p=0.0000, Holm p=0.0000
- slope S/100gen PLAIN: 0.114 vs 0.000 (n=20), p=0.0003, Holm p=0.0006
- slope S/100gen GENETIC: 0.223 vs 0.000 (n=20), p=0.0023, Holm p=0.0023

## Exploratory: successive rule changes (does the hunch rebuild faster later?) - median generations to rebuild (midpoint rule, defined if previous plateau P>0.30), by epoch
- USE: epoch 1: 62 (n=20); epoch 2: 46 (n=20); epoch 3: 42 (n=20); epoch 4: 42 (n=20); epoch 5: 48 (n=20)
- PLAIN: epoch 1: 46 (n=20); epoch 2: 41 (n=20); epoch 3: 40 (n=20); epoch 4: 40 (n=20); epoch 5: 43 (n=20)
- GENETIC: epoch 1: 8 (n=20); epoch 2: 10 (n=20); epoch 3: 18 (n=18); epoch 4: 16 (n=20); epoch 5: 15 (n=20)
- USE-NOSEL: epoch 1: 94 (n=20); epoch 2: 54 (n=18); epoch 3: 56 (n=17); epoch 4: 60 (n=20); epoch 5: 55 (n=17)

## Exploratory: plateau born-knowing P (mean of the last 50 gens of each epoch) by epoch
- USE: 0.96, 0.90, 0.90, 0.93, 0.87
- PLAIN: 0.82, 0.81, 0.83, 0.85, 0.81
- NONE: 0.17, 0.17, 0.17, 0.17, 0.17
- GENETIC: 0.97, 0.97, 0.88, 0.96, 0.96
- SHUFFLED: 0.18, 0.19, 0.18, 0.12, 0.19
- USE-NOSEL: 0.92, 0.82, 0.82, 0.87, 0.78

## Slow set: late window (last 100 gens of the first epoch is 200-299 above; here also gens 1000-1999 mean P / S)
- USE: P 0.70, S 1.49, tfirst 15.9, fitness 6.79
- PLAIN: P 0.68, S 1.04, tfirst 14.9, fitness 6.86
- NONE: P 0.17, S 0.00, tfirst 34.8, fitness 2.48
- GENETIC: P 0.81, S 2.48, tfirst 16.6, fitness 6.97
- SHUFFLED: P 0.17, S 0.01, tfirst 37.6, fitness 2.20
- USE-NOSEL: P 0.59, S 1.20, tfirst 19.5, fitness 6.11# Exploratory add-on (main run; not in the pre-registered families)
- whole-run lifetime reward: SHUFFLED 2.249 vs NONE 2.474, Wilcoxon p=0.06958 (uncorrected, 9-12 exploratory tests)
- whole-run lifetime reward: USE-NOSEL 7.506 vs NONE 2.474, Wilcoxon p=1.907e-06 (uncorrected, 9-12 exploratory tests)
- whole-run lifetime reward: GENETIC 7.260 vs USE-NOSEL 7.506, Wilcoxon p=0.5217 (uncorrected, 9-12 exploratory tests)
- time to first reward gens 200-299: SHUFFLED 37.201 vs NONE 34.782, Wilcoxon p=0.3488 (uncorrected, 9-12 exploratory tests)
- time to first reward gens 200-299: USE-NOSEL 9.991 vs NONE 34.782, Wilcoxon p=1.907e-06 (uncorrected, 9-12 exploratory tests)
- time to first reward gens 200-299: GENETIC 9.754 vs USE-NOSEL 9.991, Wilcoxon p=0.02958 (uncorrected, 9-12 exploratory tests)
- share rewarded gens 200-299: SHUFFLED 0.632 vs NONE 0.722, Wilcoxon p=0.5958 (uncorrected, 9-12 exploratory tests)
- share rewarded gens 200-299: USE-NOSEL 0.999 vs NONE 0.722, Wilcoxon p=8.708e-05 (uncorrected, 9-12 exploratory tests)
- share rewarded gens 200-299: GENETIC 1.000 vs USE-NOSEL 0.999, Wilcoxon p=0.9546 (uncorrected, 9-12 exploratory tests)
- clutter gens 200-299: SHUFFLED 0.096 vs NONE 0.000, Wilcoxon p=1.907e-06 (uncorrected, 9-12 exploratory tests)
- clutter gens 200-299: USE-NOSEL 0.025 vs NONE 0.000, Wilcoxon p=1.907e-06 (uncorrected, 9-12 exploratory tests)
- clutter gens 200-299: GENETIC 1.097 vs USE-NOSEL 0.025, Wilcoxon p=1.907e-06 (uncorrected, 9-12 exploratory tests)
