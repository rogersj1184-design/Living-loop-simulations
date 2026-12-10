# Test 19 results (auto-generated). 3 world draws x 15 villages = 45 per condition, 2000 time units

| condition | shield s at end (mean) | villages with s > 0.05 | public enzyme q at end | villages with q > 0.05 | share of enzyme benefit to other cells | mean population | extinct | shock survival (min during / mean before) |
|---|---|---|---|---|---|---|---|---|
| FULL | 0.3783 | 45/45 | 0.0087 | 0/45 | 0.989 | 113.5 | 0/45 | 0.436 (n=40) |
| HUNCH | 0.0014 | 0/45 | 0.0014 | 0/45 | 0.974 | 116.4 | 0/45 | 0.491 (n=40) |
| NOINH | 0.0013 | 0/45 | 0.0012 | 0/45 | nan | 116.3 | 0/45 | 0.490 (n=40) |
| NOLOOP | 0.4010 | 45/45 | 0.0089 | 0/45 | 0.989 | 105.9 | 0/45 | 0.564 (n=40) |
| NOACT | 0.0000 | 0/45 | 0.0000 | 0/45 | nan | 114.3 | 0/45 | 0.503 (n=40) |

## a. emergence of shield (s) and public enzyme (q)
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| FULL vs NOINH | s_end | 0.378 | 0.001 | 45 | 5.7e-14 | 4.5e-13 |
| HUNCH vs NOINH | s_end | 0.001 | 0.001 | 45 | 0.038 | 0.11 |
| FULL vs HUNCH | s_end | 0.378 | 0.001 | 45 | 5.7e-14 | 4.5e-13 |
| NOLOOP vs FULL | s_end | 0.401 | 0.378 | 45 | 0.069 | 0.14 |
| FULL vs NOINH | q_end | 0.009 | 0.001 | 45 | 5.7e-14 | 4.5e-13 |
| HUNCH vs NOINH | q_end | 0.001 | 0.001 | 45 | 7.2e-05 | 0.00029 |
| FULL vs HUNCH | q_end | 0.009 | 0.001 | 45 | 5.7e-14 | 4.5e-13 |
| NOLOOP vs FULL | q_end | 0.009 | 0.009 | 45 | 0.93 | 0.93 |

## b. population
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| FULL vs NOACT | mpop | 113.518 | 114.254 | 45 | 0.28 | 0.28 |
| NOLOOP vs FULL | mpop | 105.916 | 113.518 | 45 | 4.6e-05 | 9.1e-05 |

## c. shock survival
| contrast | measure | A | B | n pairs | raw p | Holm p |
|---|---|---|---|---|---|---|
| FULL vs NOACT | shock | 0.436 | 0.503 | 40 | 1e-07 | 1e-07 |

## Time-step check (draw 0, villages 0-4: dt 0.05 vs dt 0.0125)
- FULL: s end 0.434 vs 0.377; q end 0.0076 vs 0.0089; mean pop 118.3 vs 107.8
- HUNCH: s end 0.001 vs 0.002; q end 0.0013 vs 0.0015; mean pop 115.9 vs 118.5
- NOINH: s end 0.001 vs 0.001; q end 0.0012 vs 0.0012; mean pop 116.4 vs 118.6
- NOLOOP: s end 0.422 vs 0.400; q end 0.0086 vs 0.0070; mean pop 105.7 vs 111.7
- NOACT: s end 0.000 vs 0.000; q end 0.0000 vs 0.0000; mean pop 113.5 vs 116.4