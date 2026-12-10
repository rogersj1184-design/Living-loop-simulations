# Test 16 numerical-convergence check (dt 0.025 main run vs dt 0.00625; N=200 vs 400; every second dial level)

Added after the main run, because FIXED-MAX controls showed absurd food-flux values (explicit-Euler instability when u is near its cap of 6). The main-run numbers are kept as pre-registered; this table shows which results survive a 4x finer time step.

| harshness | axis | L main (dt .025) at every 4th level | L fine (dt .00625) at the same levels | logistic c0 main -> fine | width main -> fine | max |L diff| |
|---|---|---|---|---|---|---|
| mild | gain | 0.00 0.88 0.91 0.93 0.94 0.95 0.95 0.96 0.96 | 0.00 0.88 0.91 0.93 0.94 0.95 0.95 0.96 0.96 | -0.050 -> -0.050 | 0.188 -> 0.211 | 0.01 |
| mild | reliability | 0.00 0.12 0.40 0.63 0.75 0.82 0.87 0.90 0.94 | 0.00 0.09 0.36 0.63 0.75 0.81 0.87 0.90 0.94 | 0.250 -> 0.263 | 0.766 -> 0.766 | 0.04 |
| mild | delay | 0.00 0.00 0.00 0.00 0.00 0.00 0.00 0.41 0.94 | 0.00 0.00 0.00 0.00 0.00 0.00 0.00 0.43 0.94 | 0.875 -> 0.875 | 0.132 -> 0.118 | 0.02 |
| medium | gain | 0.00 0.19 0.86 0.89 0.90 0.90 0.91 0.91 0.90 | 0.00 0.20 0.85 0.88 0.89 0.90 0.91 0.91 0.91 | 0.150 -> 0.150 | 0.083 -> 0.083 | 0.01 |
| medium | reliability | 0.00 0.00 0.00 0.00 0.01 0.03 0.13 0.35 0.90 | 0.00 0.00 0.00 0.00 0.00 0.06 0.15 0.39 0.89 | 1.012 -> 1.000 | 0.427 -> 0.427 | 0.05 |
| medium | delay | 0.00 0.00 0.00 0.00 0.00 0.00 0.00 0.44 0.90 | 0.00 0.00 0.00 0.00 0.00 0.00 0.00 0.44 0.89 | 0.875 -> 0.875 | 0.066 -> 0.058 | 0.01 |
| harsh | gain | 0.00 0.00 0.11 0.65 0.72 0.68 0.56 0.46 0.43 | 0.00 0.00 0.12 0.61 0.65 0.60 0.50 0.47 0.46 | 0.288 -> 0.275 | 0.093 -> 0.083 | 0.08 |
| harsh | reliability | 0.00 0.00 0.00 0.00 0.00 0.00 0.00 0.05 0.72 | 0.00 0.00 0.00 0.00 0.00 0.00 0.00 0.03 0.65 | 1.050 -> 1.038 | 0.188 -> 0.167 | 0.07 |
| harsh | delay | 0.00 0.00 0.00 0.00 0.00 0.00 0.00 0.36 0.72 | 0.00 0.00 0.00 0.00 0.00 0.00 0.00 0.34 0.65 | 0.875 -> 0.875 | 0.046 -> 0.046 | 0.07 |

## Controls with constant high activity (400 reactors)
| harshness | condition | L main | alive main | food flux main | L fine | alive fine | food flux fine |
|---|---|---|---|---|---|---|---|
| mild | fixed3 | 0.001 | 0.002 | 3.93 (median) | 0.000 | 0.000 | 3.93 (median) |
| mild | fixed_max | 0.552 | 0.832 | 2.25e+07 (median) | 0.000 | 0.000 | 3.95 (median) |
| medium | fixed3 | 0.000 | 0.000 | 3.86 (median) | 0.000 | 0.000 | 3.86 (median) |
| medium | fixed_max | 0.121 | 0.183 | 8.87e+04 (median) | 0.000 | 0.000 | 3.9 (median) |
| harsh | fixed3 | 0.000 | 0.000 | 3.79 (median) | 0.000 | 0.000 | 3.79 (median) |
| harsh | fixed_max | 0.002 | 0.002 | 8.3e+03 (median) | 0.000 | 0.000 | 3.86 (median) |

## Gain-axis tail (does high gain hurt?): L at g = 6, 9, 12
- mild: main 0.94, 0.95, 0.96 | fine 0.94, 0.95, 0.96 | mean food flux fine at g=12: 3.50
- medium: main 0.90, 0.91, 0.90 | fine 0.89, 0.91, 0.91 | mean food flux fine at g=12: 3.61
- harsh: main 0.72, 0.56, 0.43 | fine 0.65, 0.50, 0.46 | mean food flux fine at g=12: 3.64