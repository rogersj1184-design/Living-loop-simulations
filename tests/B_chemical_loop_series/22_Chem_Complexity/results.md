# Test 22 results (auto-generated). 5 random networks per K (each with its own world draw) x 400 reactors; mean [min-max over networks]

| harshness | K extra species | OPEN L | OPEN alive | CLOSED L | CLOSED alive | food flux OPEN / CLOSED |
|---|---|---|---|---|---|---|
| mild | 0 | 0.000 [0.000-0.000] | 0.000 | 0.941 [0.934-0.947] | 1.000 | 3.75 / 3.55 |
| mild | 4 | 0.000 [0.000-0.000] | 0.000 | 0.929 [0.924-0.933] | 1.000 | 3.45 / 3.74 |
| mild | 12 | 0.000 [0.000-0.000] | 0.000 | 0.870 [0.832-0.900] | 1.000 | 3.27 / 3.80 |
| mild | 36 | 0.000 [0.000-0.000] | 0.000 | 0.832 [0.693-0.879] | 0.999 | 3.36 / 3.81 |
| medium | 0 | 0.000 [0.000-0.000] | 0.000 | 0.902 [0.890-0.913] | 0.999 | 2.27 / 3.62 |
| medium | 4 | 0.000 [0.000-0.000] | 0.000 | 0.834 [0.797-0.879] | 0.973 | 2.15 / 3.68 |
| medium | 12 | 0.000 [0.000-0.000] | 0.000 | 0.697 [0.561-0.818] | 0.935 | 2.39 / 3.71 |
| medium | 36 | 0.000 [0.000-0.000] | 0.000 | 0.664 [0.483-0.817] | 0.931 | 2.68 / 3.71 |
| harsh | 0 | 0.000 [0.000-0.000] | 0.000 | 0.793 [0.610-0.857] | 0.932 | 2.04 / 3.62 |
| harsh | 4 | 0.000 [0.000-0.000] | 0.000 | 0.414 [0.200-0.683] | 0.533 | 2.03 / 3.61 |
| harsh | 12 | 0.000 [0.000-0.000] | 0.000 | 0.206 [0.089-0.468] | 0.285 | 2.15 / 3.61 |
| harsh | 36 | 0.000 [0.000-0.000] | 0.000 | 0.186 [0.055-0.540] | 0.254 | 2.36 / 3.61 |

## Predictions
1. OPEN L < 0.5 x CLOSED(K=0) L at every K and harshness: yes; max OPEN alive over all cells: 0.000
2. mild: CLOSED L(K=36) - L(K=0) = -0.109 (within 0.10: NO)
2. medium: CLOSED L(K=36) - L(K=0) = -0.238 (within 0.10: NO)
2. harsh: CLOSED L(K=36) - L(K=0) = -0.606
3. mild: largest network-to-network range of L, OPEN 0.000, CLOSED 0.186
3. medium: largest network-to-network range of L, OPEN 0.000, CLOSED 0.334
3. harsh: largest network-to-network range of L, OPEN 0.000, CLOSED 0.485

## Time-step check (dt 0.00625 vs 0.025; networks 0-1; L OPEN / CLOSED)
- mild K=0: main 0.000 / 0.938, fine 0.000 / 0.938
- mild K=4: main 0.000 / 0.930, fine 0.000 / 0.930
- mild K=12: main 0.000 / 0.896, fine 0.000 / 0.896
- mild K=36: main 0.000 / 0.876, fine 0.000 / 0.877
- medium K=0: main 0.000 / 0.903, fine 0.000 / 0.904
- medium K=4: main 0.000 / 0.847, fine 0.000 / 0.839
- medium K=12: main 0.000 / 0.689, fine 0.000 / 0.681
- medium K=36: main 0.000 / 0.667, fine 0.000 / 0.668
- harsh K=0: main 0.000 / 0.848, fine 0.000 / 0.847
- harsh K=4: main 0.000 / 0.433, fine 0.000 / 0.416
- harsh K=12: main 0.000 / 0.191, fine 0.000 / 0.179
- harsh K=36: main 0.000 / 0.132, fine 0.000 / 0.137
Largest difference 0.016