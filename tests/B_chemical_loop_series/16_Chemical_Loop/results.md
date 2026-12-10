# Test 16 results (auto-generated)

## LIVELINESS INDEX (primary): transition fits per axis and harshness
| harshness | axis | call | logistic c0 [95% CI] | 10-90% width w [95% CI] | step c0 [CI] | dBIC lin-logistic | dBIC step-logistic (>0: logistic better) | rise (hi-lo) |
|---|---|---|---|---|---|---|---|---|
| mild | gain | STEEP-CONTINUOUS | -0.050 [-0.050, -0.050] | 0.188 [0.188, 0.188] | 0.016 [0.016, 0.016] | 167642 | 2733 | 3.96 |
| mild | reliability | SMOOTH | 0.238 [0.213, 0.263] | 0.766 [0.681, 0.861] | 0.266 [0.266, 0.297] | 9741 | 4993 | 1.20 |
| mild | delay | STEEP-CONTINUOUS | 0.875 [0.875, 0.875] | 0.167 [0.167, 0.167] | 0.891 [0.891, 0.891] | 327770 | 42043 | 1.00 |
| medium | gain | STEEP-CONTINUOUS | 0.150 [0.150, 0.163] | 0.083 [0.074, 0.105] | 0.141 [0.141, 0.141] | 242890 | 503 | 0.90 |
| medium | reliability | SMOOTH | 1.025 [0.962, 1.050] | 0.427 [0.379, 0.427] | 0.922 [0.891, 0.922] | 79898 | 1689 | 2.06 |
| medium | delay | SHARP | 0.875 [0.875, 0.875] | 0.074 [0.074, 0.083] | 0.859 [0.859, 0.859] | 343565 | 31558 | 0.88 |
| harsh | gain | SHARP | 0.288 [0.275, 0.288] | 0.093 [0.074, 0.093] | 0.297 [0.266, 0.297] | 10367 | 346 | 0.62 |
| harsh | reliability | STEEP-CONTINUOUS | 1.050 [1.012, 1.050] | 0.188 [0.167, 0.211] | 0.953 [0.953, 0.953] | 2850 | 407 | 3.02 |
| harsh | delay | SHARP | 0.875 [0.875, 0.875] | 0.066 [0.066, 0.074] | 0.859 [0.859, 0.859] | 9759 | 924 | 0.69 |

## FRACTION ALIVE AT END (second): transition fits per axis and harshness
| harshness | axis | call | logistic c0 [95% CI] | 10-90% width w [95% CI] | step c0 [CI] | dBIC lin-logistic | dBIC step-logistic (>0: logistic better) | rise (hi-lo) |
|---|---|---|---|---|---|---|---|---|
| mild | gain | SHARP | 0.025 [0.025, 0.025] | 0.023 [0.018, 0.026] | 0.016 [0.016, 0.016] | 217635 | 111 | 1.01 |
| mild | reliability | SMOOTH | 0.225 [0.213, 0.238] | 0.427 [0.379, 0.427] | 0.234 [0.203, 0.234] | 21557 | 1923 | 1.11 |
| mild | delay | SHARP | 0.800 [0.800, 0.800] | 0.029 [0.026, 0.032] | 0.797 [0.797, 0.797] | 571795 | 87 | 1.00 |
| medium | gain | SHARP | 0.150 [0.150, 0.150] | 0.066 [0.058, 0.074] | 0.141 [0.141, 0.141] | 360777 | 326 | 1.00 |
| medium | reliability | SMOOTH | 0.988 [0.938, 1.050] | 0.427 [0.379, 0.480] | 0.891 [0.891, 0.922] | 78961 | 1644 | 1.88 |
| medium | delay | SHARP | 0.850 [0.850, 0.850] | 0.023 [0.023, 0.023] | 0.859 [0.859, 0.859] | 606107 | 235 | 1.00 |
| harsh | gain | SHARP | 0.275 [0.275, 0.288] | 0.074 [0.074, 0.083] | 0.266 [0.266, 0.297] | 12566 | 298 | 0.74 |
| harsh | reliability | STEEP-CONTINUOUS | 1.038 [1.012, 1.050] | 0.188 [0.167, 0.211] | 0.953 [0.953, 0.953] | 3149 | 413 | 2.94 |
| harsh | delay | SHARP | 0.850 [0.850, 0.850] | 0.032 [0.032, 0.036] | 0.859 [0.859, 0.859] | 11451 | 190 | 0.86 |

## Coverage axis (all 8 subsets of regulated species; L / fraction alive)
| harshness | call | share of rise in last step (2 -> 3 covered) | (0, 0, 0) | (0, 0, 1) | (0, 1, 0) | (0, 1, 1) | (1, 0, 0) | (1, 0, 1) | (1, 1, 0) | (1, 1, 1) |
|---|---|---|---|---|---|---|---|---|---|---|
| mild | GRADED | 0.39 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.49 / 0.62 | 0.01 / 0.01 | 0.57 / 0.72 | 0.56 / 0.70 | 0.94 / 1.00 |
| medium | CLIFF | 1.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.90 / 1.00 |
| harsh | CLIFF | 1.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.72 / 0.87 |
(subset order = (M1,M2,M3) regulated: 1 yes, 0 no)

## Other outcomes (point fits only)
| harshness | axis | outcome | c0 | w | dBIC lin-logistic |
|---|---|---|---|---|---|
| mild | gain | surv | 0.025 | 0.014 | 31859 |
| mild | gain | err | -0.050 | 0.167 | 62522 |
| mild | gain | rec | 0.025 | 0.093 | 206317 |
| mild | reliability | surv | 0.100 | 0.480 | 23127 |
| mild | reliability | err | -0.050 | 1.088 | 14570 |
| mild | reliability | rec | 0.300 | 0.480 | 6025 |
| mild | delay | surv | 0.775 | 0.093 | 405145 |
| mild | delay | err | 0.850 | 0.238 | 258032 |
| mild | delay | rec | 0.900 | 0.032 | 466833 |
| medium | gain | surv | 0.050 | 0.211 | 83593 |
| medium | gain | err | 0.000 | 0.337 | 97249 |
| medium | gain | rec | 0.150 | 0.074 | 163253 |
| medium | reliability | surv | 1.050 | 1.738 | 1981 |
| medium | reliability | err | 1.050 | 1.546 | 3232 |
| medium | reliability | rec | 1.000 | 0.379 | 75862 |
| medium | delay | surv | 0.812 | 0.083 | 410194 |
| medium | delay | err | 0.850 | 0.132 | 267038 |
| medium | delay | rec | 0.900 | 0.032 | 280948 |
| harsh | gain | surv | -0.025 | 0.539 | 14839 |
| harsh | gain | err | -0.038 | 0.606 | 13943 |
| harsh | gain | rec | 0.288 | 0.093 | 8469 |
| harsh | reliability | surv | 1.050 | 0.539 | 2959 |
| harsh | reliability | err | 1.050 | 0.766 | 1574 |
| harsh | reliability | rec | 1.038 | 0.167 | 1833 |
| harsh | delay | surv | 0.838 | 0.083 | 33206 |
| harsh | delay | err | 0.850 | 0.066 | 31560 |
| harsh | delay | rec | 0.900 | 0.026 | 4094 |

## Pre-registered verdict rule on L: SHARP on 2/4 axes at medium harshness, 5/12 overall, SHARP-or-STEEP 9/12 -> claim PARTLY
Calls on L: mild/gain: STEEP-CONTINUOUS; mild/reliability: SMOOTH; mild/delay: STEEP-CONTINUOUS; mild/coverage: SMOOTH; medium/gain: STEEP-CONTINUOUS; medium/reliability: SMOOTH; medium/delay: SHARP; medium/coverage: SHARP; harsh/gain: SHARP; harsh/reliability: STEEP-CONTINUOUS; harsh/delay: SHARP; harsh/coverage: SHARP

## Predictions vs observed (L logistic c0)
| harshness | axis | predicted range | observed c0 [CI] | step c0 | as predicted? |
|---|---|---|---|---|---|
| mild | gain | [0.00, 0.20] | -0.050 [-0.050, -0.050] | 0.016 | NO |
| mild | reliability | [0.00, 0.30] | 0.238 [0.213, 0.263] | 0.266 | yes |
| mild | delay | [0.70, 0.90] | 0.875 [0.875, 0.875] | 0.891 | yes |
| medium | gain | [0.12, 0.33] | 0.150 [0.150, 0.163] | 0.141 | yes |
| medium | reliability | [0.25, 0.55] | 1.025 [0.962, 1.050] | 0.922 | NO |
| medium | delay | [0.70, 0.90] | 0.875 [0.875, 0.875] | 0.859 | yes |
| harsh | gain | [0.25, 0.45] | 0.288 [0.275, 0.288] | 0.297 | yes |
| harsh | reliability | [0.50, 0.80] | 1.050 [1.012, 1.050] | 0.953 | NO |
| harsh | delay | [0.70, 0.90] | 0.875 [0.875, 0.875] | 0.859 | yes |
(reliability mean-field p* = g*/6 -> c* = 2 x gain-dial c*)

## Does the threshold move with harshness? (L; bootstrap c0(harsh) - c0(mild))
- gain: c0 mild -0.050, medium 0.150, harsh 0.288; diff harsh-mild +0.336 [+0.325, +0.338]
- reliability: c0 mild 0.238, medium 1.025, harsh 1.050; diff harsh-mild +0.798 [+0.756, +0.832]
- delay: c0 mild 0.875, medium 0.875, harsh 0.875; diff harsh-mild +0.000 [+0.000, +0.000]

## Cross-axis consistency in authority Gamma = g*p (gain axis Gamma0 = 12 c0; reliability axis Gamma0 = 6 c0)
- mild: Gamma0 gain -0.60, reliability 1.43, ratio 1425.00 (consistent if 0.75-1.33)
- medium: Gamma0 gain 1.80, reliability 6.15, ratio 3.42 (consistent if 0.75-1.33)
- harsh: Gamma0 gain 3.45, reliability 6.30, ratio 1.83 (consistent if 0.75-1.33)

## Open-loop controls (feedback cut) vs the nominal closed loop
| harshness | condition | liveliness L | alive | persistence (time/95) | error E | mean u (activity) | mean food flux |
|---|---|---|---|---|---|---|---|
| mild | closed_ref | 0.940 | 1.000 | 1.000 | 0.090 | 0.96 | 3.556 |
| mild | yoked | 0.000 | 0.000 | 0.144 | 0.922 | 0.96 | 3.668 |
| mild | fixed_mean | 0.000 | 0.000 | 0.191 | 0.903 | 0.96 | 3.764 |
| mild | ff_schedule | 0.000 | 0.000 | 0.187 | 0.894 | 0.96 | 3.656 |
| mild | fixed3 | 0.001 | 0.002 | 0.194 | 0.905 | 3.00 | 3.935 |
| mild | fixed_max | 0.552 | 0.832 | 0.944 | 0.974 | 6.00 | 1477024354926592.000 |
| mild | open_none | 0.000 | 0.000 | 0.192 | 0.903 | 1.00 | 3.781 |
| medium | closed_ref | 0.897 | 1.000 | 1.000 | 0.153 | 1.55 | 3.621 |
| medium | yoked | 0.000 | 0.000 | 0.134 | 0.924 | 1.55 | 3.700 |
| medium | fixed_mean | 0.000 | 0.000 | 0.158 | 0.912 | 1.55 | 3.681 |
| medium | ff_schedule | 0.000 | 0.000 | 0.156 | 0.907 | 1.55 | 3.697 |
| medium | fixed3 | 0.000 | 0.000 | 0.159 | 0.913 | 3.00 | 3.861 |
| medium | fixed_max | 0.121 | 0.183 | 0.683 | 0.957 | 6.00 | 292996218880.000 |
| medium | open_none | 0.000 | 0.000 | 0.157 | 0.911 | 1.00 | 2.246 |
| harsh | closed_ref | 0.702 | 0.842 | 0.914 | 0.275 | 2.00 | 3.607 |
| harsh | yoked | 0.000 | 0.000 | 0.116 | 0.932 | 2.00 | 3.694 |
| harsh | fixed_mean | 0.000 | 0.000 | 0.141 | 0.918 | 2.00 | 3.128 |
| harsh | ff_schedule | 0.000 | 0.000 | 0.139 | 0.916 | 2.00 | 3.689 |
| harsh | fixed3 | 0.000 | 0.000 | 0.141 | 0.918 | 3.00 | 3.785 |
| harsh | fixed_max | 0.002 | 0.002 | 0.468 | 0.942 | 6.00 | 155974608.000 |
| harsh | open_none | 0.000 | 0.000 | 0.139 | 0.917 | 1.00 | 2.078 |
- mild: controls reaching life (L >= 0.5 x closed loop 0.94): fixed_max
- medium: controls reaching life (L >= 0.5 x closed loop 0.90): none
- harsh: controls reaching life (L >= 0.5 x closed loop 0.70): none

## Which event kills? Share of deaths by phase (gain axis, gain dial levels c=0.1,0.2,0.3; phases: pre-event, heat(15-38), starve(38-52), poison(52-70), cold(70+))
- mild g=1.1: no deaths
- mild g=2.2: no deaths
- mild g=3.8: no deaths
- medium, g=1.1: alive 0.01; deaths by phase pre 0.00, heat 0.00, starve 0.03, poison 0.97, cold 0.00
- medium, g=2.2: alive 0.92; deaths by phase pre 0.00, heat 0.00, starve 0.00, poison 1.00, cold 0.00
- medium g=3.8: no deaths
- harsh, g=1.1: alive 0.00; deaths by phase pre 0.00, heat 0.14, starve 0.39, poison 0.47, cold 0.00
- harsh, g=2.2: alive 0.00; deaths by phase pre 0.00, heat 0.01, starve 0.28, poison 0.71, cold 0.00
- harsh, g=3.8: alive 0.59; deaths by phase pre 0.00, heat 0.02, starve 0.45, poison 0.53, cold 0.00

## Part C: single-perturbation worlds (medium harshness, gain axis, N=200): logistic fit on L
- heat only: c0 -0.050, w 0.238, dBIC(lin-logistic) 132508; L at g=0 0.00, at g=12 0.95; alive at g=0 0.00
- starve only: c0 -0.050, w 0.238, dBIC(lin-logistic) 102791; L at g=0 0.00, at g=12 0.94; alive at g=0 0.00
- poison only: c0 0.150, w 0.083, dBIC(lin-logistic) 230784; L at g=0 0.00, at g=12 0.94; alive at g=0 0.00
- cold only: c0 -0.050, w 0.238, dBIC(lin-logistic) 135356; L at g=0 0.00, at g=12 0.96; alive at g=0 0.00

## Non-monotonicity check: L at gain dial c = 0.5 (g=6) vs c = 1.0 (g=12)
- mild: L(g=6) 0.940, L(g=12) 0.958; max L over gain 0.958 at g=12.0; mean u at g=12 1.12
- medium: L(g=6) 0.897, L(g=12) 0.905; max L over gain 0.910 at g=10.9; mean u at g=12 2.14
- harsh: L(g=6) 0.720, L(g=12) 0.432; max L over gain 0.724 at g=6.4; mean u at g=12 2.76