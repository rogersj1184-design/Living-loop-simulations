# Test 21 results (auto-generated). 3 world draws x 15 villages = 45 per condition, 1500 time units, switch at ~500

| condition | carriers before switch (t 400-450) | villages reaching 50% carriers after switch | median time to 50% (censored 1000) | population dip (min 200 after / mean 100 before) | mean population after switch | carriers at end | extinct |
|---|---|---|---|---|---|---|---|
| BOTH-h0.3 | 0.990 | 45/45 | 0 | 0.972 | 156.6 | 1.000 | 0/45 |
| BOTH-h0.03 | 0.448 | 43/45 | 0 | 0.795 | 141.6 | 0.884 | 0/45 |
| VERT | 0.011 | 40/45 | 150 | 0.337 | 111.2 | 0.750 | 0/45 |
| HGT-h0.3 | 0.623 | 45/45 | 0 | 0.981 | 156.0 | 0.646 | 0/45 |
| HGT-h0.03 | 0.001 | 0/45 | 1000 | 0.100 | 21.7 | 0.002 | 0/45 |
| NEITHER | 0.001 | 0/45 | 1000 | 0.102 | 21.5 | 0.001 | 0/45 |
| BOTH-NOLOOP-h0.03 | 0.464 | 44/45 | 5 | 0.801 | 150.2 | 0.925 | 0/45 |

## Pre-registered contrasts
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| BOTH-h0.03 vs VERT | t50 | 112.778 | 339.556 | 45 | 0.001 | 0.002 |
| BOTH-h0.03 vs VERT | dip | 0.795 | 0.337 | 45 | 4.6e-06 | 1.4e-05 |
| VERT vs HGT-h0.03 | t50 | 339.556 | 1000.000 | 45 | 3.5e-08 | 2.4e-07 |
| VERT vs HGT-h0.03 | dip | 0.337 | 0.100 | 45 | 1.8e-07 | 9e-07 |
| BOTH-h0.3 vs VERT | t50 | 0.000 | 339.556 | 45 | 5e-09 | 4e-08 |
| BOTH-h0.3 vs VERT | dip | 0.972 | 0.337 | 45 | 3.1e-12 | 2.8e-11 |
| VERT vs NEITHER | t50 | 339.556 | 1000.000 | 45 | 3.5e-08 | 2.4e-07 |
| VERT vs NEITHER | dip | 0.337 | 0.102 | 45 | 1.2e-06 | 4.7e-06 |
| BOTH-h0.03 vs BOTH-NOLOOP-h0.03 | mpop_post | 141.568 | 150.165 | 45 | 0.002 | 0.002 |

## Exploratory: pre-switch carriers and dip for the high-rate conditions
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| HGT-h0.3 vs VERT | X_pre | 0.623 | 0.011 | 45 | 5.7e-14 | 1.7e-13 |
| BOTH-h0.3 vs BOTH-h0.03 | dip | 0.972 | 0.795 | 45 | 0.2 | 0.2 |
| HGT-h0.3 vs HGT-h0.03 | dip | 0.981 | 0.100 | 45 | 5.7e-14 | 1.7e-13 |

## Time-step check (draw 0, villages 0-4: dt 0.05 vs dt 0.0125)
- BOTH-h0.3: carriers before 1.000 vs 1.000; median t50 0 vs 0; dip 0.935 vs 0.985; pop after 155.8 vs 162.7
- BOTH-h0.03: carriers before 0.228 vs 0.181; median t50 450 vs 0; dip 0.426 vs 0.622; pop after 103.3 vs 139.8
- VERT: carriers before 0.013 vs 0.001; median t50 150 vs 370; dip 0.280 vs 0.210; pop after 104.5 vs 90.4
- HGT-h0.3: carriers before 0.650 vs 0.653; median t50 0 vs 0; dip 0.923 vs 0.924; pop after 154.4 vs 159.5
- HGT-h0.03: carriers before 0.001 vs 0.000; median t50 1000 vs 1000; dip 0.106 vs 0.100; pop after 22.1 vs 21.8
- NEITHER: carriers before 0.000 vs 0.001; median t50 1000 vs 1000; dip 0.104 vs 0.088; pop after 21.3 vs 21.5
- BOTH-NOLOOP-h0.03: carriers before 0.562 vs 0.202; median t50 0 vs 45; dip 0.779 vs 0.434; pop after 150.5 vs 151.2