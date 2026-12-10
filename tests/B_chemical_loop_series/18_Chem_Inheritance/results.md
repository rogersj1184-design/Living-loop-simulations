
# MAIN RUN (seed 18001; eta 0.08, delta 0.06; dt 0.25): 20 lineages per condition, 1200 generations, first rule change at gen 300

## Checkpoints (mean over lineages): born-knowing P (chance 0.167) / hunch strength S
| cond | gen 0 | gen 10 | gen 25 | gen 50 | gen 100 | gen 200 | gen 299 |
|---|---|---|---|---|---|---|---|
| USE | 0.17 / 0.00 | 0.21 / 0.10 | 0.63 / 0.93 | 0.96 / 2.13 | 0.97 / 2.61 | 0.97 / 2.75 | 0.63 / 1.57 |
| SHUFFLED | 0.17 / -0.00 | 0.16 / -0.01 | 0.15 / -0.03 | 0.10 / -0.09 | 0.06 / -0.31 | 0.05 / -0.37 | 0.12 / -0.13 |
| PLAIN | 0.17 / 0.00 | 0.20 / 0.08 | 0.37 / 0.46 | 0.57 / 0.83 | 0.68 / 1.08 | 0.74 / 1.18 | 0.49 / 0.65 |
| NONE | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 |
| GENETIC | 0.19 / 0.05 | 0.48 / 0.65 | 0.71 / 1.21 | 0.83 / 1.64 | 0.91 / 2.21 | 0.94 / 2.67 | 0.62 / 1.63 |
| USE-NOSEL | 0.17 / -0.00 | 0.17 / -0.00 | 0.17 / 0.02 | 0.19 / 0.09 | 0.18 / 0.19 | 0.15 / 0.06 | 0.13 / -0.04 |
| USE-NOLOOP | 0.17 / 0.00 | 0.17 / 0.02 | 0.18 / 0.04 | 0.19 / 0.06 | 0.19 / 0.06 | 0.19 / 0.07 | 0.18 / 0.03 |
| GENETIC-NOLOOP | 0.18 / 0.04 | 0.49 / 0.69 | 0.81 / 1.47 | 0.89 / 1.92 | 0.96 / 2.54 | 0.97 / 3.01 | 0.63 / 1.83 |

## Late-window summary (generations 200-300, before first change)
| cond | born-knowing P | S | time to first product | share producing | lifetime product (biomass) | clutter mean abs H elsewhere |
|---|---|---|---|---|---|---|
| USE | 0.978 | 2.76 | 11.4 | 1.00 | 5.67 | 0.43 |
| SHUFFLED | 0.055 | -0.37 | 51.1 | 0.31 | 0.58 | 0.50 |
| PLAIN | 0.742 | 1.18 | 13.0 | 1.00 | 5.07 | 0.31 |
| NONE | 0.167 | 0.00 | 27.4 | 0.99 | 1.29 | 0.00 |
| GENETIC | 0.946 | 2.80 | 10.0 | 1.00 | 6.72 | 1.04 |
| USE-NOSEL | 0.143 | 0.04 | 44.3 | 0.74 | 1.15 | 0.15 |
| USE-NOLOOP | 0.189 | 0.06 | 26.4 | 0.99 | 1.41 | 0.05 |
| GENETIC-NOLOOP | 0.973 | 3.18 | 10.1 | 1.00 | 6.36 | 1.09 |

## A. born-knowing P, gens 200-300
- P USE vs NONE: 0.978 vs 0.167 (n=20), p=0.0000, Holm p=0.0000
- P USE vs PLAIN: 0.978 vs 0.742 (n=20), p=0.0000, Holm p=0.0000
- P USE vs GENETIC: 0.978 vs 0.946 (n=20), p=0.0121, Holm p=0.0121
- P USE vs SHUFFLED: 0.978 vs 0.055 (n=20), p=0.0000, Holm p=0.0000
- P USE vs USE-NOSEL: 0.978 vs 0.143 (n=20), p=0.0000, Holm p=0.0000
- P USE vs USE-NOLOOP: 0.978 vs 0.189 (n=20), p=0.0000, Holm p=0.0000
- P GENETIC vs NONE: 0.946 vs 0.167 (n=20), p=0.0000, Holm p=0.0000
- P GENETIC-NOLOOP vs NONE: 0.973 vs 0.167 (n=20), p=0.0000, Holm p=0.0000

## B. time to first product (steps; lower = faster), gens 200-300
- tfirst USE vs NONE: 11.4 vs 27.4 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs PLAIN: 11.4 vs 13.0 (n=20), p=0.0014, Holm p=0.0014
- tfirst USE vs GENETIC: 11.4 vs 10.0 (n=20), p=0.0001, Holm p=0.0002
- tfirst USE vs SHUFFLED: 11.4 vs 51.1 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs USE-NOSEL: 11.4 vs 44.3 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs USE-NOLOOP: 11.4 vs 26.4 (n=20), p=0.0000, Holm p=0.0000
- tfirst GENETIC vs NONE: 10.0 vs 27.4 (n=20), p=0.0000, Holm p=0.0000
- tfirst GENETIC-NOLOOP vs NONE: 10.1 vs 27.4 (n=20), p=0.0000, Holm p=0.0000

## C. whole-run mean lifetime product (biomass)
- fitness USE vs NONE: 3.17 vs 1.23 (n=20), p=0.0000, Holm p=0.0000
- fitness USE vs SHUFFLED: 3.17 vs 1.02 (n=20), p=0.0000, Holm p=0.0000
- fitness USE vs GENETIC: 3.17 vs 4.21 (n=20), p=0.0027, Holm p=0.0054
- fitness USE vs PLAIN: 3.17 vs 2.68 (n=20), p=0.0153, Holm p=0.0153

## D. first rule change (gen 300): fade of the old hunch / rebuild of a new one (gens; censored at 150; lineages with pre-change P>0.30)
| cond | lineages defined | pre-change P | P_old at +0/+10/+50 | P(new rule) at +0/+10/+50 | median fade | median rebuild |
|---|---|---|---|---|---|---|
| USE | 20/20 | 0.98 | 0.97/0.93/0.64 | 0.20/0.21/0.23 | 75 | 150 |
| SHUFFLED | 1/20 | 0.05 | 0.06/0.07/0.12 | 0.20/0.20/0.15 | 150 | 150 |
| PLAIN | 20/20 | 0.74 | 0.73/0.64/0.51 | 0.19/0.21/0.22 | 93 | 150 |
| NONE | 0/20 | 0.17 | 0.17/0.17/0.17 | 0.17/0.17/0.17 | nan | nan |
| GENETIC | 20/20 | 0.95 | 0.94/0.86/0.78 | 0.19/0.38/0.51 | 150 | 14 |
| USE-NOSEL | 2/20 | 0.13 | 0.13/0.13/0.14 | 0.14/0.15/0.15 | 107 | 150 |
| USE-NOLOOP | 0/20 | 0.19 | 0.19/0.17/0.17 | 0.16/0.18/0.19 | nan | nan |
| GENETIC-NOLOOP | 20/20 | 0.97 | 0.97/0.95/0.84 | 0.17/0.36/0.63 | 142 | 20 |
- fade time USE vs PLAIN: 86.4 vs 88.1 (n=20), p=0.9750, Holm p=0.9750
- fade time USE vs GENETIC: 86.4 vs 114.8 (n=20), p=0.1914, Holm p=0.3829
- rebuild time USE vs PLAIN: 117.4 vs 105.6 (n=20), p=0.4581, Holm p=0.4581
- rebuild time USE vs GENETIC: 117.4 vs 67.5 (n=20), p=0.0543, Holm p=0.1087

## F. does hunch strength keep growing? slope of S per 100 generations over gens 100-299 (one-sample Wilcoxon vs 0)
- slope S/100gen USE: 0.063 vs 0.000 (n=20), p=0.3488, Holm p=0.6976
- slope S/100gen PLAIN: 0.040 vs 0.000 (n=20), p=0.4304, Holm p=0.6976
- slope S/100gen GENETIC: 0.333 vs 0.000 (n=20), p=0.0003, Holm p=0.0010

## Exploratory: successive rule changes (does the hunch rebuild faster later?) - median generations to rebuild (midpoint rule, defined if previous plateau P>0.30), by epoch
- USE: epoch 1: 150 (n=20); epoch 2: 99 (n=7); epoch 3: 98 (n=12); epoch 4: 52 (n=10); epoch 5: n/a
- PLAIN: epoch 1: 150 (n=20); epoch 2: 44 (n=10); epoch 3: 40 (n=12); epoch 4: 18 (n=9); epoch 5: n/a
- GENETIC: epoch 1: 14 (n=20); epoch 2: 18 (n=14); epoch 3: 46 (n=16); epoch 4: 33 (n=10); epoch 5: n/a
- USE-NOSEL: epoch 1: 150 (n=2); epoch 2: 150 (n=3); epoch 3: 150 (n=5); epoch 4: 65 (n=1); epoch 5: n/a

## Exploratory: plateau born-knowing P (mean of the last 50 gens of each epoch) by epoch
- USE: 0.98, 0.30, 0.48, 0.45, 0.41
- SHUFFLED: 0.05, 0.11, 0.20, 0.14, 0.17
- PLAIN: 0.74, 0.28, 0.31, 0.26, 0.28
- NONE: 0.17, 0.17, 0.17, 0.17, 0.17
- GENETIC: 0.95, 0.63, 0.74, 0.58, 0.48
- USE-NOSEL: 0.13, 0.19, 0.26, 0.12, 0.11
- USE-NOLOOP: 0.19, 0.19, 0.19, 0.19, 0.19
- GENETIC-NOLOOP: 0.97, 0.87, 0.65, 0.65, 0.62

# REPLICATE WORLD SET (seed 18002): 20 lineages per condition, 1200 generations, first rule change at gen 300

## Checkpoints (mean over lineages): born-knowing P (chance 0.167) / hunch strength S
| cond | gen 0 | gen 10 | gen 25 | gen 50 | gen 100 | gen 200 | gen 299 |
|---|---|---|---|---|---|---|---|
| USE | 0.17 / 0.00 | 0.21 / 0.10 | 0.60 / 0.88 | 0.94 / 1.92 | 0.98 / 2.63 | 0.97 / 2.45 | 0.60 / 1.29 |
| SHUFFLED | 0.17 / 0.00 | 0.17 / -0.00 | 0.15 / -0.06 | 0.12 / -0.14 | 0.09 / -0.27 | 0.10 / -0.23 | 0.15 / -0.03 |
| PLAIN | 0.17 / 0.00 | 0.19 / 0.07 | 0.36 / 0.43 | 0.52 / 0.75 | 0.62 / 0.96 | 0.61 / 0.99 | 0.46 / 0.68 |
| NONE | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 |
| GENETIC | 0.19 / 0.05 | 0.50 / 0.70 | 0.74 / 1.27 | 0.85 / 1.71 | 0.92 / 2.32 | 0.94 / 2.67 | 0.65 / 1.81 |
| USE-NOSEL | 0.17 / 0.00 | 0.17 / 0.01 | 0.20 / 0.09 | 0.23 / 0.20 | 0.13 / 0.03 | 0.10 / -0.17 | 0.12 / -0.14 |
| USE-NOLOOP | 0.17 / 0.00 | 0.17 / 0.01 | 0.18 / 0.05 | 0.19 / 0.05 | 0.19 / 0.06 | 0.19 / 0.06 | 0.18 / 0.03 |
| GENETIC-NOLOOP | 0.18 / 0.03 | 0.42 / 0.55 | 0.78 / 1.45 | 0.93 / 2.15 | 0.96 / 2.69 | 0.97 / 3.15 | 0.63 / 1.78 |

## Late-window summary (generations 200-300, before first change)
| cond | born-knowing P | S | time to first product | share producing | lifetime product (biomass) | clutter mean abs H elsewhere |
|---|---|---|---|---|---|---|
| USE | 0.957 | 2.44 | 11.4 | 1.00 | 5.42 | 0.38 |
| SHUFFLED | 0.105 | -0.20 | 44.5 | 0.52 | 0.99 | 0.44 |
| PLAIN | 0.619 | 1.01 | 13.9 | 1.00 | 4.51 | 0.34 |
| NONE | 0.167 | 0.00 | 27.4 | 0.99 | 1.22 | 0.00 |
| GENETIC | 0.951 | 2.90 | 9.9 | 1.00 | 6.33 | 1.10 |
| USE-NOSEL | 0.093 | -0.19 | 43.9 | 0.78 | 0.79 | 0.11 |
| USE-NOLOOP | 0.190 | 0.06 | 26.4 | 0.99 | 1.33 | 0.05 |
| GENETIC-NOLOOP | 0.974 | 3.30 | 10.1 | 1.00 | 5.98 | 1.11 |

## A. born-knowing P, gens 200-300
- P USE vs NONE: 0.957 vs 0.167 (n=20), p=0.0000, Holm p=0.0000
- P USE vs PLAIN: 0.957 vs 0.619 (n=20), p=0.0000, Holm p=0.0000
- P USE vs GENETIC: 0.957 vs 0.951 (n=20), p=0.2024, Holm p=0.2024
- P USE vs SHUFFLED: 0.957 vs 0.105 (n=20), p=0.0000, Holm p=0.0000
- P USE vs USE-NOSEL: 0.957 vs 0.093 (n=20), p=0.0000, Holm p=0.0000
- P USE vs USE-NOLOOP: 0.957 vs 0.190 (n=20), p=0.0000, Holm p=0.0000
- P GENETIC vs NONE: 0.951 vs 0.167 (n=20), p=0.0000, Holm p=0.0000
- P GENETIC-NOLOOP vs NONE: 0.974 vs 0.167 (n=20), p=0.0000, Holm p=0.0000

## B. time to first product (steps; lower = faster), gens 200-300
- tfirst USE vs NONE: 11.4 vs 27.4 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs PLAIN: 11.4 vs 13.9 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs GENETIC: 11.4 vs 9.9 (n=20), p=0.0001, Holm p=0.0001
- tfirst USE vs SHUFFLED: 11.4 vs 44.5 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs USE-NOSEL: 11.4 vs 43.9 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs USE-NOLOOP: 11.4 vs 26.4 (n=20), p=0.0000, Holm p=0.0000
- tfirst GENETIC vs NONE: 9.9 vs 27.4 (n=20), p=0.0000, Holm p=0.0000
- tfirst GENETIC-NOLOOP vs NONE: 10.1 vs 27.4 (n=20), p=0.0000, Holm p=0.0000

## C. whole-run mean lifetime product (biomass)
- fitness USE vs NONE: 3.04 vs 1.23 (n=20), p=0.0000, Holm p=0.0000
- fitness USE vs SHUFFLED: 3.04 vs 1.19 (n=20), p=0.0000, Holm p=0.0000
- fitness USE vs GENETIC: 3.04 vs 4.41 (n=20), p=0.0000, Holm p=0.0000
- fitness USE vs PLAIN: 3.04 vs 2.88 (n=20), p=0.4980, Holm p=0.4980

## D. first rule change (gen 300): fade of the old hunch / rebuild of a new one (gens; censored at 150; lineages with pre-change P>0.30)
| cond | lineages defined | pre-change P | P_old at +0/+10/+50 | P(new rule) at +0/+10/+50 | median fade | median rebuild |
|---|---|---|---|---|---|---|
| USE | 20/20 | 0.95 | 0.95/0.92/0.75 | 0.17/0.18/0.20 | 150 | 150 |
| SHUFFLED | 2/20 | 0.11 | 0.11/0.12/0.13 | 0.21/0.20/0.16 | 100 | 75 |
| PLAIN | 20/20 | 0.62 | 0.61/0.56/0.51 | 0.27/0.32/0.37 | 86 | 38 |
| NONE | 0/20 | 0.17 | 0.17/0.17/0.17 | 0.17/0.17/0.17 | nan | nan |
| GENETIC | 20/20 | 0.95 | 0.95/0.90/0.81 | 0.23/0.39/0.61 | 150 | 20 |
| USE-NOSEL | 1/20 | 0.09 | 0.09/0.08/0.07 | 0.17/0.18/0.22 | 16 | 150 |
| USE-NOLOOP | 0/20 | 0.19 | 0.19/0.18/0.17 | 0.16/0.18/0.19 | nan | nan |
| GENETIC-NOLOOP | 20/20 | 0.97 | 0.97/0.96/0.87 | 0.17/0.30/0.47 | 150 | 57 |
- fade time USE vs PLAIN: 114.7 vs 86.2 (n=20), p=0.0454, Holm p=0.0908
- fade time USE vs GENETIC: 114.7 vs 116.2 (n=20), p=0.9750, Holm p=0.9750
- rebuild time USE vs PLAIN: 120.0 vs 64.4 (n=20), p=0.0126, Holm p=0.0126
- rebuild time USE vs GENETIC: 120.0 vs 44.3 (n=20), p=0.0055, Holm p=0.0110

## F. does hunch strength keep growing? slope of S per 100 generations over gens 100-299 (one-sample Wilcoxon vs 0)
- slope S/100gen USE: -0.118 vs 0.000 (n=20), p=0.3118, Holm p=0.6236
- slope S/100gen PLAIN: 0.020 vs 0.000 (n=20), p=0.5706, Holm p=0.6236
- slope S/100gen GENETIC: 0.393 vs 0.000 (n=20), p=0.0000, Holm p=0.0000

## Exploratory: successive rule changes (does the hunch rebuild faster later?) - median generations to rebuild (midpoint rule, defined if previous plateau P>0.30), by epoch
- USE: epoch 1: 150 (n=20); epoch 2: 88 (n=7); epoch 3: 91 (n=13); epoch 4: 62 (n=8); epoch 5: n/a
- PLAIN: epoch 1: 38 (n=20); epoch 2: 42 (n=14); epoch 3: 48 (n=12); epoch 4: 26 (n=9); epoch 5: n/a
- GENETIC: epoch 1: 20 (n=20); epoch 2: 68 (n=18); epoch 3: 14 (n=15); epoch 4: 32 (n=15); epoch 5: n/a
- USE-NOSEL: epoch 1: 150 (n=1); epoch 2: 150 (n=8); epoch 3: 150 (n=4); epoch 4: 57 (n=8); epoch 5: n/a

## Exploratory: plateau born-knowing P (mean of the last 50 gens of each epoch) by epoch
- USE: 0.95, 0.28, 0.56, 0.41, 0.38
- SHUFFLED: 0.11, 0.17, 0.15, 0.13, 0.12
- PLAIN: 0.62, 0.41, 0.32, 0.32, 0.31
- NONE: 0.17, 0.17, 0.17, 0.17, 0.17
- GENETIC: 0.95, 0.82, 0.69, 0.79, 0.46
- USE-NOSEL: 0.09, 0.31, 0.19, 0.28, 0.20
- USE-NOLOOP: 0.19, 0.19, 0.19, 0.19, 0.19
- GENETIC-NOLOOP: 0.97, 0.73, 0.63, 0.77, 0.49

## Pooled main + replicate (40 lineages), gens 200-299 born-knowing P (Wilcoxon unpaired across sets is not used; pooled paired by lineage within set)
- P USE vs NONE: 0.968 vs 0.167 (n=40), p=1.8e-12 (uncorrected)
- P USE vs GENETIC: 0.968 vs 0.949 (n=40), p=0.0064 (uncorrected)
- P USE vs PLAIN: 0.968 vs 0.681 (n=40), p=1.8e-12 (uncorrected)
- P USE vs SHUFFLED: 0.968 vs 0.080 (n=40), p=5.5e-12 (uncorrected)
- P USE vs USE-NOLOOP: 0.968 vs 0.189 (n=40), p=1.8e-12 (uncorrected)
- P GENETIC-NOLOOP vs NONE: 0.974 vs 0.167 (n=40), p=1.8e-12 (uncorrected)

# SLOW-TRANSMISSION SET (seed 18003; eta 0.02, delta 0.015; 2000 gens): 20 lineages per condition, 2000 generations, first rule change at gen 300

## Checkpoints (mean over lineages): born-knowing P (chance 0.167) / hunch strength S
| cond | gen 0 | gen 10 | gen 25 | gen 50 | gen 100 | gen 200 | gen 299 |
|---|---|---|---|---|---|---|---|
| USE | 0.17 / 0.00 | 0.18 / 0.05 | 0.30 / 0.31 | 0.54 / 0.74 | 0.86 / 1.45 | 0.96 / 2.27 | 0.60 / 1.30 |
| PLAIN | 0.17 / 0.00 | 0.18 / 0.04 | 0.27 / 0.25 | 0.43 / 0.55 | 0.62 / 0.89 | 0.74 / 1.14 | 0.50 / 0.66 |
| NONE | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 | 0.17 / 0.00 |
| GENETIC | 0.18 / 0.04 | 0.47 / 0.64 | 0.71 / 1.21 | 0.87 / 1.80 | 0.91 / 2.26 | 0.94 / 2.69 | 0.59 / 1.59 |
| USE-NOSEL | 0.17 / 0.00 | 0.17 / -0.00 | 0.16 / -0.01 | 0.15 / -0.05 | 0.15 / -0.02 | 0.14 / -0.00 | 0.16 / 0.07 |

## Late-window summary (generations 200-300, before first change)
| cond | born-knowing P | S | time to first product | share producing | lifetime product (biomass) | clutter mean abs H elsewhere |
|---|---|---|---|---|---|---|
| USE | 0.968 | 2.40 | 11.0 | 1.00 | 5.64 | 0.40 |
| PLAIN | 0.753 | 1.16 | 12.5 | 1.00 | 5.10 | 0.44 |
| NONE | 0.167 | 0.00 | 27.5 | 0.99 | 1.23 | 0.00 |
| GENETIC | 0.947 | 2.86 | 9.8 | 1.00 | 6.49 | 1.06 |
| USE-NOSEL | 0.131 | -0.01 | 40.2 | 0.83 | 1.10 | 0.17 |

## A. born-knowing P, gens 200-300
- P USE vs NONE: 0.968 vs 0.167 (n=20), p=0.0000, Holm p=0.0000
- P USE vs PLAIN: 0.968 vs 0.753 (n=20), p=0.0000, Holm p=0.0000
- P USE vs GENETIC: 0.968 vs 0.947 (n=20), p=0.0532, Holm p=0.0532
- P USE vs USE-NOSEL: 0.968 vs 0.131 (n=20), p=0.0000, Holm p=0.0000
- P GENETIC vs NONE: 0.947 vs 0.167 (n=20), p=0.0000, Holm p=0.0000

## B. time to first product (steps; lower = faster), gens 200-300
- tfirst USE vs NONE: 11.0 vs 27.5 (n=20), p=0.0000, Holm p=0.0000
- tfirst USE vs PLAIN: 11.0 vs 12.5 (n=20), p=0.0002, Holm p=0.0002
- tfirst USE vs GENETIC: 11.0 vs 9.8 (n=20), p=0.0000, Holm p=0.0001
- tfirst USE vs USE-NOSEL: 11.0 vs 40.2 (n=20), p=0.0000, Holm p=0.0000
- tfirst GENETIC vs NONE: 9.8 vs 27.5 (n=20), p=0.0000, Holm p=0.0000

## C. whole-run mean lifetime product (biomass)
- fitness USE vs NONE: 2.45 vs 1.24 (n=20), p=0.0000, Holm p=0.0000
- fitness USE vs GENETIC: 2.45 vs 4.07 (n=20), p=0.0000, Holm p=0.0000
- fitness USE vs PLAIN: 2.45 vs 3.06 (n=20), p=0.0042, Holm p=0.0042

## D. first rule change (gen 300): fade of the old hunch / rebuild of a new one (gens; censored at 150; lineages with pre-change P>0.30)
| cond | lineages defined | pre-change P | P_old at +0/+10/+50 | P(new rule) at +0/+10/+50 | median fade | median rebuild |
|---|---|---|---|---|---|---|
| USE | 20/20 | 0.97 | 0.97/0.96/0.89 | 0.10/0.14/0.17 | 150 | 150 |
| PLAIN | 20/20 | 0.76 | 0.77/0.72/0.65 | 0.16/0.19/0.25 | 150 | 132 |
| NONE | 0/20 | 0.17 | 0.17/0.17/0.17 | 0.17/0.17/0.17 | nan | nan |
| GENETIC | 20/20 | 0.95 | 0.96/0.93/0.75 | 0.09/0.27/0.57 | 136 | 22 |
| USE-NOSEL | 2/20 | 0.13 | 0.11/0.11/0.10 | 0.22/0.23/0.24 | 75 | 75 |
- fade time USE vs PLAIN: 134.4 vs 123.5 (n=20), p=0.3074, Holm p=0.3074
- fade time USE vs GENETIC: 134.4 vs 105.8 (n=20), p=0.0938, Holm p=0.1875
- rebuild time USE vs PLAIN: 125.2 vs 98.9 (n=20), p=0.1002, Holm p=0.1002
- rebuild time USE vs GENETIC: 125.2 vs 53.9 (n=20), p=0.0105, Holm p=0.0209

## F. does hunch strength keep growing? slope of S per 100 generations over gens 100-299 (one-sample Wilcoxon vs 0)
- slope S/100gen USE: 0.503 vs 0.000 (n=20), p=0.0000, Holm p=0.0000
- slope S/100gen PLAIN: 0.128 vs 0.000 (n=20), p=0.0002, Holm p=0.0002
- slope S/100gen GENETIC: 0.363 vs 0.000 (n=20), p=0.0001, Holm p=0.0001

## Exploratory: successive rule changes (does the hunch rebuild faster later?) - median generations to rebuild (midpoint rule, defined if previous plateau P>0.30), by epoch
- USE: epoch 1: 150 (n=20); epoch 2: 150 (n=7); epoch 3: 106 (n=13); epoch 4: 78 (n=12); epoch 5: 85 (n=11)
- PLAIN: epoch 1: 132 (n=20); epoch 2: 74 (n=16); epoch 3: 85 (n=17); epoch 4: 69 (n=15); epoch 5: 101 (n=17)
- GENETIC: epoch 1: 22 (n=20); epoch 2: 64 (n=16); epoch 3: 10 (n=15); epoch 4: 100 (n=13); epoch 5: 36 (n=16)
- USE-NOSEL: epoch 1: 75 (n=2); epoch 2: 150 (n=5); epoch 3: 150 (n=5); epoch 4: 150 (n=7); epoch 5: 150 (n=3)

## Exploratory: plateau born-knowing P (mean of the last 50 gens of each epoch) by epoch
- USE: 0.97, 0.33, 0.54, 0.49, 0.47
- PLAIN: 0.76, 0.59, 0.59, 0.53, 0.60
- NONE: 0.17, 0.17, 0.17, 0.17, 0.17
- GENETIC: 0.95, 0.73, 0.70, 0.62, 0.76
- USE-NOSEL: 0.13, 0.25, 0.22, 0.32, 0.22

## Slow set: gens 1000-1999 means
- USE: P 0.37, S 0.48, time to product 27.4, biomass 2.20
- PLAIN: P 0.46, S 0.64, time to product 21.0, biomass 2.97
- NONE: P 0.17, S 0.00, time to product 27.4, biomass 1.23
- GENETIC: P 0.58, S 1.23, time to product 18.7, biomass 3.70
- USE-NOSEL: P 0.22, S 0.21, time to product 32.7, biomass 1.69

## Build-up speed: first generation at which the lineage-mean P (10-gen running mean) exceeds 0.9 (median over lineages; 'never' if not by gen 299)
- main USE: median 44 gens; reached in 19/20 lineages
- main PLAIN: median inf gens; reached in 7/20 lineages
- main GENETIC: median 78 gens; reached in 20/20 lineages
- main USE-NOSEL: median inf gens; reached in 2/20 lineages
- main GENETIC-NOLOOP: median 46 gens; reached in 20/20 lineages
- rep USE: median 44 gens; reached in 20/20 lineages
- rep PLAIN: median inf gens; reached in 6/20 lineages
- rep GENETIC: median 72 gens; reached in 20/20 lineages
- rep USE-NOSEL: median inf gens; reached in 1/20 lineages
- rep GENETIC-NOLOOP: median 47 gens; reached in 20/20 lineages
- slow USE: median 116 gens; reached in 19/20 lineages
- slow PLAIN: median inf gens; reached in 2/20 lineages
- slow GENETIC: median 68 gens; reached in 20/20 lineages
- slow USE-NOSEL: median inf gens; reached in 1/20 lineages

## Time-step check: dt 0.0625 vs dt 0.25 (main seed), gens 200-299 and 300-599 means (P / time to product / biomass)
- USE gens 200-299: P 0.978 vs fine 0.976; tfirst 11.4 vs 12.0; biomass 5.67 vs 5.51
- USE gens 300-599: P 0.226 vs fine 0.260; tfirst 31.6 vs 28.7; biomass 1.88 vs 2.09
- NONE gens 200-299: P 0.167 vs fine 0.167; tfirst 27.4 vs 28.2; biomass 1.29 vs 1.30
- NONE gens 300-599: P 0.167 vs fine 0.167; tfirst 27.4 vs 28.2; biomass 1.21 vs 1.21
- GENETIC gens 200-299: P 0.946 vs fine 0.943; tfirst 10.0 vs 10.6; biomass 6.72 vs 6.65
- GENETIC gens 300-599: P 0.542 vs fine 0.724; tfirst 20.8 vs 16.9; biomass 3.54 vs 4.06
- USE-NOLOOP gens 200-299: P 0.189 vs fine 0.187; tfirst 26.4 vs 27.2; biomass 1.41 vs 1.39
- USE-NOLOOP gens 300-599: P 0.188 vs fine 0.184; tfirst 26.5 vs 27.5; biomass 1.31 vs 1.28