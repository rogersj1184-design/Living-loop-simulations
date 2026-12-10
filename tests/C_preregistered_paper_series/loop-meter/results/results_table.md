# Loop meter: results tables (validation = pre-registered; fitting = exploratory)
Validation: 90,000 fresh creatures, 300 held-out mixed loop configurations, 3 worlds (d = 0.03, 0.06, held-out 0.045). Overall survival 14.6%.
95% CIs: cluster bootstrap over configurations (B = 1000).

## Pre-registered predictions
| # | prediction | result | met? |
|---|---|---|---|
| P1 | AUC >= 0.85, CI low >= 0.80 | AUC 0.920 (0.892-0.946) | YES |
| P2a | config-level Spearman >= 0.70 | 0.68 (0.62-0.73) | NO (just short) |
| P2b | creature-level Spearman (LCI vs share of life survived) >= 0.50 | 0.64 | YES |
| P3 | ECE <= 0.05 and calibration slope 0.8-1.25 | ECE 0.032, slope 0.72 (intercept -0.12) | NO (overconfident at the top) |
| P4 | LCI beats each of Strength, Coverage, Timeliness, MI (CI > 0, Holm p < .05) | all four, Holm p = 0.004 each | YES |
| P5 | knee LCI50 in 0.34-0.54 | 0.43 (0.39-0.46) | YES |
| P5 shape | width <= 0.25 knee; > 0.50 ramp; else steep dial | width 0.26 (0.16-0.32) | "steep dial" (borderline knee) |
| Verdict | CONFIRMED needs P1, P2a, P2b, P4 | P2a missed | **PARTLY CONFIRMED** |

## AUC for survival: one number vs single parts (validation)
| measure | AUC | LCI minus this (95% CI) |
|---|---|---|
| **LCI** | **0.920** | - |
| Strength only | 0.728 | +0.19 (0.14 to 0.24) |
| Coverage only | 0.736 | +0.18 (0.15 to 0.22) |
| Timeliness only | 0.488 | +0.43 (0.36 to 0.50) |
| Information flow (MI, bits) | 0.801 | +0.12 (0.07 to 0.18) |
| raw gain (descriptive) | 0.536 | +0.38 (0.32 to 0.44) |
| raw duty (descriptive) | 0.733 | +0.19 (0.13 to 0.25) |
| raw latency (descriptive) | 0.658 | +0.26 (0.20 to 0.32) |
Config-level Spearman with survival rate: LCI 0.68; strength 0.29; coverage 0.48; timeliness -0.03; MI 0.43.

## Knee (4-parameter logistic of survival on LCI)
| | value | 95% CI |
|---|---|---|
| take-off LCI10 | 0.30 | 0.26-0.34 |
| knee LCI50 | 0.43 | 0.39-0.46 |
| LCI90 | 0.56 | 0.48-0.61 |
| 10-90% width | 0.26 | 0.16-0.32 |
| floor / ceiling | 0.00 / 0.89 | |
Fitting data (exploratory): LCI50 0.44 (0.43-0.46), width 0.20, AUC 0.953. Highest LCI seen in validation: 0.59 (best loops in these worlds score about 0.55-0.6).

## Calibration (frozen map P = sigmoid(-9.40 + 21.41 LCI)), 10 bins
| predicted | n | mean predicted | observed |
|---|---|---|---|
| 0.0-0.1 | 59,303 | 0.009 | 0.021 |
| 0.1-0.2 | 9,065 | 0.146 | 0.120 |
| 0.2-0.3 | 5,478 | 0.247 | 0.249 |
| 0.3-0.4 | 4,105 | 0.348 | 0.460 |
| 0.4-0.5 | 2,962 | 0.447 | 0.564 |
| 0.5-0.6 | 2,271 | 0.545 | 0.619 |
| 0.6-0.7 | 1,250 | 0.647 | 0.540 |
| 0.7-0.8 | 2,060 | 0.756 | 0.633 |
| 0.8-0.9 | 2,108 | 0.846 | 0.614 |
| 0.9-1.0 | 1,398 | 0.926 | 0.870 |

## Secondary (not part of the verdict)
| world | n | survival | AUC (CI) | config Spearman | knee LCI50 (CI) | ECE | cal. slope |
|---|---|---|---|---|---|---|---|
| mild d=0.03 | 30,000 | 29.1% | 0.904 (0.849-0.948) | 0.80 | 0.39 (0.30-0.43) | 0.078 | 0.62 |
| medium d=0.06 | 30,000 | 2.3% | 0.916 (0.828-0.968) | 0.42 | 0.56 (0.19-0.65) | 0.058 | 0.77 |
| held-out d=0.045 | 30,000 | 12.4% | 0.908 (0.859-0.947) | 0.66 | 0.43 (0.35-0.47) | 0.050 | 0.67 |
- Full measured coverage only (53,700 creatures, 24.5% survive): LCI AUC 0.848 vs strength 0.773, MI 0.776, duty 0.743.
- No-loop controls (no action, yoked replay, random actions; 2,700 creatures): LCI = 0.000 for every creature, survival 0%. As predicted.
- Tests 21-24 cross-world check: NOT DONE (those agents would need step-by-step instrumentation of a 2,500-line simulator; skipped to keep compute modest).
