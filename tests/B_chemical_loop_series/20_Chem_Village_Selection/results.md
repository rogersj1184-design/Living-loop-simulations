# Test 20 results (auto-generated, v2 model). Severity dial; 2000 time units

# Severity 1.0: 3 world draws x 15 villages = 45 villages per condition, 2000 time units

| condition | extinct | mean population | recovery after regime change (min after / mean before) | newborn survival to age 10 | collapse deaths / births | log kr shift (stress - benign) |
|---|---|---|---|---|---|---|
| LOOP-FULL | 0/45 | 117.9 | 0.855 (n=45) | 0.350 | 0.061 | -0.022 |
| LOOP-BODY | 0/45 | 119.1 | 0.846 (n=45) | 0.349 | 0.055 | +0.049 |
| LOOP-MIND | 40/45 | 44.4 | 0.599 (n=37) | 0.353 | 0.062 | +0.003 |
| LOOP-NONE | 33/45 | 60.8 | 0.617 (n=41) | 0.356 | 0.031 | +0.002 |
| OPEN-BODY | 0/45 | 118.6 | 0.855 (n=45) | 0.355 | 0.048 | -0.043 |
| OPEN-NONE | 0/45 | 117.3 | 0.873 (n=45) | 0.353 | 0.055 | +0.002 |

## sev 1.0 F1 loop
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| LOOP-BODY vs OPEN-BODY | mpop | 119.092 | 118.587 | 45 | 0.041 | 0.083 |
| LOOP-BODY vs OPEN-BODY | rec | 0.846 | 0.855 | 45 | 0.091 | 0.091 |
| LOOP-NONE vs OPEN-NONE | mpop | 60.819 | 117.258 | 45 | 5.7e-14 | 2.3e-13 |
| LOOP-NONE vs OPEN-NONE | rec | 0.617 | 0.872 | 41 | 1e-10 | 3e-10 |
- extinctions LOOP-BODY 0/45 vs OPEN-BODY 0/45: Fisher p = 1
- extinctions LOOP-NONE 33/45 vs OPEN-NONE 0/45: Fisher p = 1.4e-14

## sev 1.0 F2 inheritance
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| LOOP-FULL vs LOOP-NONE | mpop | 117.858 | 60.819 | 45 | 5.7e-14 | 6.8e-13 |
| LOOP-FULL vs LOOP-NONE | rec | 0.853 | 0.617 | 41 | 4.1e-10 | 4.1e-09 |
| LOOP-FULL vs LOOP-NONE | nb | 0.350 | 0.356 | 45 | 6.5e-06 | 4.2e-05 |
| LOOP-BODY vs LOOP-NONE | mpop | 119.092 | 60.819 | 45 | 5.7e-14 | 6.8e-13 |
| LOOP-BODY vs LOOP-NONE | rec | 0.844 | 0.617 | 41 | 2.5e-09 | 2.3e-08 |
| LOOP-BODY vs LOOP-NONE | nb | 0.349 | 0.356 | 45 | 9.1e-06 | 4.6e-05 |
| LOOP-MIND vs LOOP-NONE | mpop | 44.400 | 60.819 | 45 | 3e-06 | 2.4e-05 |
| LOOP-MIND vs LOOP-NONE | rec | 0.616 | 0.653 | 36 | 0.5 | 0.5 |
| LOOP-MIND vs LOOP-NONE | nb | 0.353 | 0.356 | 45 | 0.017 | 0.067 |
| LOOP-FULL vs LOOP-BODY | mpop | 117.858 | 119.092 | 45 | 6e-06 | 4.2e-05 |
| LOOP-FULL vs LOOP-BODY | rec | 0.855 | 0.846 | 45 | 0.074 | 0.15 |
| LOOP-FULL vs LOOP-BODY | nb | 0.350 | 0.349 | 45 | 0.023 | 0.069 |

## sev 1.0 F3 body tracks regimes
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| LOOP-BODY vs LOOP-NONE | krshift | 0.033 | 0.002 | 33 | 0.2 | 0.4 |
| LOOP-FULL vs LOOP-NONE | krshift | -0.036 | 0.002 | 33 | 0.26 | 0.4 |

Exploratory mechanism check: mean food stock F and mean catalytic activity u of living cells in the first 50 time units of each regime type (villages alive at the regime start)
- LOOP-BODY: benign F 0.22 u 4.38 (n 90); hot F 0.27 u 5.14 (n 90); poison F 0.28 u 5.31 (n 90); cold-lean F 0.26 u 3.33 (n 90)
- LOOP-NONE: benign F 1.97 u 2.65 (n 47); hot F 0.99 u 4.20 (n 50); poison F 0.60 u 4.90 (n 49); cold-lean F 2.83 u 0.95 (n 73)
- OPEN-BODY: benign F 0.24 u 0.98 (n 90); hot F 0.30 u 0.98 (n 90); poison F 1.00 u 0.98 (n 90); cold-lean F 0.22 u 0.98 (n 90)
- OPEN-NONE: benign F 0.25 u 0.98 (n 90); hot F 0.30 u 0.98 (n 90); poison F 0.85 u 0.98 (n 90); cold-lean F 0.22 u 0.98 (n 90)

## Time-step check (draw 0: dt 0.05 with 15 villages vs dt 0.0125 with 5 villages; different per-village severities, so compare roughly)
- LOOP-FULL: extinct 0.00 vs 0.00; mean pop 118.1 vs 121.2; recovery 0.875 vs 0.896
- LOOP-BODY: extinct 0.00 vs 0.00; mean pop 119.7 vs 121.7; recovery 0.855 vs 0.863
- LOOP-MIND: extinct 0.93 vs 0.80; mean pop 19.0 vs 22.8; recovery 0.347 vs 0.398
- LOOP-NONE: extinct 0.67 vs 0.80; mean pop 49.5 vs 70.9; recovery 0.514 vs 0.721
- OPEN-BODY: extinct 0.00 vs 0.00; mean pop 120.0 vs 121.8; recovery 0.867 vs 0.881
- OPEN-NONE: extinct 0.00 vs 0.00; mean pop 117.7 vs 119.6; recovery 0.891 vs 0.896

# Severity 1.5: 3 world draws x 15 villages = 45 villages per condition, 2000 time units

| condition | extinct | mean population | recovery after regime change (min after / mean before) | newborn survival to age 10 | collapse deaths / births | log kr shift (stress - benign) |
|---|---|---|---|---|---|---|
| LOOP-FULL | 2/45 | 105.2 | 0.789 (n=43) | 0.325 | 0.117 | -0.015 |
| LOOP-BODY | 0/45 | 111.9 | 0.781 (n=45) | 0.321 | 0.110 | +0.089 |
| LOOP-MIND | 45/45 | 26.3 | 0.762 (n=30) | 0.327 | 0.161 | +0.006 |
| LOOP-NONE | 45/45 | 27.1 | 0.629 (n=30) | 0.326 | 0.120 | +0.004 |
| OPEN-BODY | 19/45 | 74.6 | 0.546 (n=45) | 0.342 | 0.088 | -0.112 |
| OPEN-NONE | 1/45 | 103.6 | 0.832 (n=45) | 0.324 | 0.113 | +0.004 |

## sev 1.5 F1 loop
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| LOOP-BODY vs OPEN-BODY | mpop | 111.894 | 74.647 | 45 | 5.7e-13 | 1.7e-12 |
| LOOP-BODY vs OPEN-BODY | rec | 0.781 | 0.546 | 45 | 1.8e-05 | 1.8e-05 |
| LOOP-NONE vs OPEN-NONE | mpop | 27.090 | 103.567 | 45 | 1.1e-13 | 4.5e-13 |
| LOOP-NONE vs OPEN-NONE | rec | 0.629 | 0.824 | 30 | 3.8e-06 | 7.6e-06 |
- extinctions LOOP-BODY 0/45 vs OPEN-BODY 19/45: Fisher p = 3.4e-07
- extinctions LOOP-NONE 45/45 vs OPEN-NONE 1/45: Fisher p = 8.9e-25

## sev 1.5 F2 inheritance
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| LOOP-FULL vs LOOP-NONE | mpop | 105.170 | 27.090 | 45 | 1.1e-13 | 1.3e-12 |
| LOOP-FULL vs LOOP-NONE | rec | 0.809 | 0.629 | 30 | 1.9e-09 | 1.7e-08 |
| LOOP-FULL vs LOOP-NONE | nb | 0.325 | 0.326 | 45 | 0.99 | 0.99 |
| LOOP-BODY vs LOOP-NONE | mpop | 111.894 | 27.090 | 45 | 5.7e-14 | 6.8e-13 |
| LOOP-BODY vs LOOP-NONE | rec | 0.797 | 0.629 | 30 | 1.9e-09 | 1.7e-08 |
| LOOP-BODY vs LOOP-NONE | nb | 0.321 | 0.326 | 45 | 0.44 | 0.99 |
| LOOP-MIND vs LOOP-NONE | mpop | 26.270 | 27.090 | 45 | 1.5e-08 | 1.1e-07 |
| LOOP-MIND vs LOOP-NONE | rec | 0.762 | 0.629 | 30 | 1.4e-06 | 8.5e-06 |
| LOOP-MIND vs LOOP-NONE | nb | 0.327 | 0.326 | 45 | 0.035 | 0.14 |
| LOOP-FULL vs LOOP-BODY | mpop | 105.170 | 111.894 | 45 | 4.3e-10 | 4.3e-09 |
| LOOP-FULL vs LOOP-BODY | rec | 0.789 | 0.784 | 43 | 0.33 | 0.99 |
| LOOP-FULL vs LOOP-BODY | nb | 0.325 | 0.321 | 45 | 0.0091 | 0.046 |

## sev 1.5 F3 body tracks regimes
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| LOOP-BODY vs LOOP-NONE | krshift | 0.052 | 0.004 | 15 | 0.21 | 0.42 |
| LOOP-FULL vs LOOP-NONE | krshift | 0.020 | 0.004 | 15 | 0.76 | 0.76 |

Exploratory mechanism check: mean food stock F and mean catalytic activity u of living cells in the first 50 time units of each regime type (villages alive at the regime start)
- LOOP-BODY: benign F 0.22 u 4.17 (n 90); hot F 0.27 u 5.25 (n 90); poison F 0.28 u 5.37 (n 90); cold-lean F 0.86 u 2.53 (n 90)
- LOOP-NONE: benign F 0.22 u 3.02 (n 15); hot F 0.37 u 4.83 (n 30); poison F 0.41 u 5.13 (n 30); cold-lean F 5.12 u 0.86 (n 45)
- OPEN-BODY: benign F 0.26 u 0.98 (n 54); hot F 0.39 u 0.97 (n 72); poison F 6.17 u 0.98 (n 72); cold-lean F 0.25 u 0.98 (n 62)
- OPEN-NONE: benign F 0.36 u 0.98 (n 88); hot F 0.39 u 0.98 (n 89); poison F 3.16 u 0.98 (n 89); cold-lean F 0.31 u 0.98 (n 88)

## Time-step check (draw 0: dt 0.05 with 15 villages vs dt 0.0125 with 5 villages; different per-village severities, so compare roughly)
- LOOP-FULL: extinct 0.13 vs 0.00; mean pop 94.6 vs 111.9; recovery 0.745 vs 0.731
- LOOP-BODY: extinct 0.00 vs 0.20; mean pop 111.6 vs 91.4; recovery 0.749 vs 0.750
- LOOP-MIND: extinct 1.00 vs 1.00; mean pop 0.9 vs 0.9; recovery nan vs nan
- LOOP-NONE: extinct 1.00 vs 1.00; mean pop 1.1 vs 1.1; recovery nan vs nan
- OPEN-BODY: extinct 0.60 vs 1.00; mean pop 66.1 vs 58.0; recovery 0.575 vs 0.574
- OPEN-NONE: extinct 0.00 vs 0.00; mean pop 106.5 vs 109.2; recovery 0.849 vs 0.897

# Severity 2.0: 3 world draws x 15 villages = 45 villages per condition, 2000 time units

| condition | extinct | mean population | recovery after regime change (min after / mean before) | newborn survival to age 10 | collapse deaths / births | log kr shift (stress - benign) |
|---|---|---|---|---|---|---|
| LOOP-FULL | 35/45 | 46.0 | 0.659 (n=31) | 0.320 | 0.173 | +0.044 |
| LOOP-BODY | 14/45 | 76.5 | 0.705 (n=35) | 0.309 | 0.160 | +0.116 |
| LOOP-MIND | 45/45 | 23.0 | 0.694 (n=30) | 0.279 | 0.255 | +0.003 |
| LOOP-NONE | 45/45 | 24.0 | 0.591 (n=30) | 0.291 | 0.212 | +0.002 |
| OPEN-BODY | 43/45 | 21.4 | 0.210 (n=34) | 0.303 | 0.080 | -0.226 |
| OPEN-NONE | 43/45 | 15.4 | 0.264 (n=30) | 0.231 | 0.237 | +0.006 |

## sev 2.0 F1 loop
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| LOOP-BODY vs OPEN-BODY | mpop | 76.523 | 21.351 | 45 | 2.8e-08 | 1.1e-07 |
| LOOP-BODY vs OPEN-BODY | rec | 0.743 | 0.174 | 24 | 3.6e-07 | 1.1e-06 |
| LOOP-NONE vs OPEN-NONE | mpop | 23.991 | 15.368 | 45 | 0.11 | 0.11 |
| LOOP-NONE vs OPEN-NONE | rec | 0.538 | 0.021 | 15 | 6.1e-05 | 0.00012 |
- extinctions LOOP-BODY 14/45 vs OPEN-BODY 43/45: Fisher p = 8e-11
- extinctions LOOP-NONE 45/45 vs OPEN-NONE 43/45: Fisher p = 0.49

## sev 2.0 F2 inheritance
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| LOOP-FULL vs LOOP-NONE | mpop | 45.954 | 23.991 | 45 | 3.8e-06 | 3.4e-05 |
| LOOP-FULL vs LOOP-NONE | rec | 0.659 | 0.591 | 30 | 0.025 | 0.05 |
| LOOP-FULL vs LOOP-NONE | nb | 0.320 | 0.291 | 45 | 0.0021 | 0.013 |
| LOOP-BODY vs LOOP-NONE | mpop | 76.523 | 23.991 | 45 | 9.6e-12 | 1.2e-10 |
| LOOP-BODY vs LOOP-NONE | rec | 0.706 | 0.591 | 30 | 0.00015 | 0.0011 |
| LOOP-BODY vs LOOP-NONE | nb | 0.309 | 0.291 | 45 | 0.016 | 0.049 |
| LOOP-MIND vs LOOP-NONE | mpop | 23.014 | 23.991 | 45 | 1.1e-06 | 1.1e-05 |
| LOOP-MIND vs LOOP-NONE | rec | 0.694 | 0.591 | 30 | 3e-05 | 0.00024 |
| LOOP-MIND vs LOOP-NONE | nb | 0.279 | 0.291 | 45 | 0.0036 | 0.018 |
| LOOP-FULL vs LOOP-BODY | mpop | 45.954 | 76.523 | 45 | 2e-07 | 2.2e-06 |
| LOOP-FULL vs LOOP-BODY | rec | 0.659 | 0.706 | 30 | 0.0087 | 0.035 |
| LOOP-FULL vs LOOP-BODY | nb | 0.320 | 0.309 | 45 | 0.04 | 0.05 |

## sev 2.0 F3 body tracks regimes
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| LOOP-BODY vs LOOP-NONE | krshift | 0.044 | 0.002 | 15 | 0.33 | 0.66 |
| LOOP-FULL vs LOOP-NONE | krshift | -0.019 | 0.002 | 14 | 0.71 | 0.71 |

Exploratory mechanism check: mean food stock F and mean catalytic activity u of living cells in the first 50 time units of each regime type (villages alive at the regime start)
- LOOP-BODY: benign F 0.43 u 3.74 (n 66); hot F 0.28 u 5.25 (n 66); poison F 0.34 u 5.36 (n 66); cold-lean F 2.51 u 1.89 (n 76)
- LOOP-NONE: benign F 0.22 u 2.89 (n 15); hot F 0.36 u 4.98 (n 30); poison F 0.44 u 5.19 (n 30); cold-lean F 6.81 u 0.75 (n 45)
- OPEN-BODY: benign F 0.22 u 0.98 (n 5); hot F 1.37 u 0.97 (n 37); poison F 12.76 u 0.98 (n 48); cold-lean F 0.45 u 0.98 (n 21)
- OPEN-NONE: benign F 1.02 u 0.98 (n 4); hot F 0.35 u 0.97 (n 32); poison F 12.23 u 0.98 (n 47); cold-lean F 0.52 u 0.98 (n 17)