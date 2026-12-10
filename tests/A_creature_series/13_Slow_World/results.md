# Test 13 results (auto-generated)

## Basic numbers per condition (mean over villages)
| cond | mean pop | extinct | plants/1000 creature-ticks | farming bites (self/kin)/1000 | all crop bites/1000 | farm>=3 | farm>=10 | cover cells built/1000 | covered share |
|---|---|---|---|---|---|---|---|---|---|
| LOOP-FULL | 11.6 | 8/12 | 0.16 | 0.10 | 0.63 | 7/12 | 1/12 | 0.14 | 0.31 |
| LOOP-HUNCH | 11.3 | 5/12 | 0.31 | 0.25 | 1.20 | 11/12 | 6/12 | 0.49 | 0.34 |
| LOOP-NOINH | 11.5 | 7/12 | 0.41 | 0.39 | 1.61 | 12/12 | 11/12 | 0.33 | 0.33 |
| NOLOOP | 8.8 | 7/12 | 0.58 | 0.36 | 1.61 | 12/12 | 6/12 | 0.56 | 0.31 |
| LOOP-NOACT | 12.3 | 9/12 | 0.00 | 0.00 | 0.00 | 0/12 | 0/12 | 0.00 | 0.19 |
| LOOP-NODELAY | 11.3 | 8/12 | 0.17 | 0.12 | 0.63 | 7/12 | 2/12 | 0.13 | 0.32 |

## F1 farming emergence vs chance (NOLOOP)
- share of villages with farming (>=3 bites) LOOP-FULL vs NOLOOP: 7 vs 12 (n=12), p=0.037, Holm p=0.112
- share of villages with farming (>=3 bites) LOOP-HUNCH vs NOLOOP: 11 vs 12 (n=12), p=1.000, Holm p=1.000
- share of villages with farming (>=3 bites) LOOP-NOINH vs NOLOOP: 12 vs 12 (n=12), p=1.000, Holm p=1.000
- share of villages with sustained farming (>=10) LOOP-FULL vs NOLOOP: 1 vs 6 (n=12), p=0.069, Holm p=0.206
- share of villages with sustained farming (>=10) LOOP-HUNCH vs NOLOOP: 6 vs 6 (n=12), p=1.000, Holm p=1.000
- share of villages with sustained farming (>=10) LOOP-NOINH vs NOLOOP: 11 vs 6 (n=12), p=0.069, Holm p=0.206
- farming bites per 1000 creature-ticks LOOP-FULL vs NOLOOP: 0.10 vs 0.36 (n=12), p=0.000, Holm p=0.001
- farming bites per 1000 creature-ticks LOOP-HUNCH vs NOLOOP: 0.25 vs 0.36 (n=12), p=0.233, Holm p=0.467
- farming bites per 1000 creature-ticks LOOP-NOINH vs NOLOOP: 0.39 vs 0.36 (n=12), p=0.470, Holm p=0.470

## F2 does inheritance speed it up
- share of gen>=2 creatures that ever planted LOOP-FULL vs LOOP-NOINH: 0.02 vs 0.15 (n=12), p=0.001, Holm p=0.003
- share of gen>=2 creatures that ever planted LOOP-HUNCH vs LOOP-NOINH: 0.11 vs 0.15 (n=12), p=0.021, Holm p=0.021
- share of gen>=2 creatures that ever planted LOOP-FULL vs LOOP-HUNCH: 0.02 vs 0.11 (n=12), p=0.001, Holm p=0.003
- median age at first planting, gen>=2 planters LOOP-FULL vs LOOP-NOINH: 407 vs 121 (n=8), p=0.031, Holm p=0.094
- median age at first planting, gen>=2 planters LOOP-HUNCH vs LOOP-NOINH: 110 vs 121 (n=12), p=0.910, Holm p=0.910
- median age at first planting, gen>=2 planters LOOP-FULL vs LOOP-HUNCH: 407 vs 121 (n=8), p=0.250, Holm p=0.500

## F3 hunch strength and planting by generation (pooled creatures)
- LOOP-HUNCH: n=1006; gen vs birth hunch strength rho=+0.27 (p=1.11e-17); gen vs ever-planted rho=-0.06 (p=0.0684)
- LOOP-FULL: n=1058; gen vs birth hunch strength rho=+0.77 (p=2.54e-208); gen vs ever-planted rho=-0.07 (p=0.0314)
- LOOP-NOINH: n=1035; gen vs birth hunch strength rho=n/a; gen vs ever-planted rho=-0.06 (p=0.0451)
- NOLOOP: n=681; gen vs birth hunch strength rho=n/a; gen vs ever-planted rho=-0.13 (p=0.000844)
  mean birth hunch strength by generation (gen:n,mean):
  LOOP-HUNCH: 1:95,0.011, 2:96,0.011, 3:117,0.022, 4:113,0.038, 5:108,0.024, 6:108,0.026, 7:93,0.025
  LOOP-FULL: 1:92,0.603, 2:95,1.040, 3:92,1.230, 4:101,1.817, 5:107,2.077, 6:91,2.318, 7:87,2.697
  share that ever planted, by generation (gen:n,share):
  LOOP-FULL: 0:144,0.21, 1:92,0.07, 2:95,0.04, 3:92,0.02, 4:101,0.03, 5:107,0.01, 6:91,0.02, 7:87,0.02
  LOOP-HUNCH: 0:144,0.18, 1:95,0.16, 2:96,0.06, 3:117,0.14, 4:113,0.12, 5:108,0.17, 6:108,0.10, 7:93,0.13
  LOOP-NOINH: 0:144,0.16, 1:94,0.17, 2:97,0.20, 3:99,0.16, 4:97,0.22, 5:90,0.12, 6:99,0.24, 7:90,0.13
  NOLOOP: 0:144,0.40, 1:88,0.23, 2:93,0.26, 3:76,0.21, 4:79,0.19, 5:78,0.18, 6:61,0.13, 7:50,0.22

## Time to first farming / cover (exploratory; ticks, extinct or none = censored at 4000)
- LOOP-FULL: median first farming 1110 (farming in 7/12); gen of the planter behind the 3rd farming bite: [0, 0, 1, 2, 2, 2, 4]; median first cover cell 232 (in 9/12)
- LOOP-HUNCH: median first farming 603 (farming in 11/12); gen of the planter behind the 3rd farming bite: [0, 1, 2, 2, 3, 4, 4, 5, 5, 5, 9]; median first cover cell 367 (in 12/12)
- LOOP-NOINH: median first farming 409 (farming in 12/12); gen of the planter behind the 3rd farming bite: [0, 0, 1, 1, 1, 2, 2, 3, 3, 4, 4, 5]; median first cover cell 158 (in 12/12)
- NOLOOP: median first farming 506 (farming in 12/12); gen of the planter behind the 3rd farming bite: [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 5, 9]; median first cover cell 256 (in 12/12)

## F1/F2 spread: origin of each creature's first plant / first crop meal / first cover (exploratory)
- LOOP-FULL first plant: {'self': 39, 'imitated': 12, 'inherited': 7}
- LOOP-FULL first crop meal: {'self': 37, 'imitated': 42, 'inherited': 43}
- LOOP-FULL first cover cell: {'self': 16, 'imitated': 15, 'inherited': 14}
- LOOP-HUNCH first plant: {'self': 106, 'imitated': 30, 'inherited': 0}
- LOOP-HUNCH first crop meal: {'self': 72, 'imitated': 116, 'inherited': 4}
- LOOP-HUNCH first cover cell: {'self': 43, 'imitated': 66, 'inherited': 7}
- LOOP-NOINH first plant: {'self': 149, 'imitated': 40, 'inherited': 0}
- LOOP-NOINH first crop meal: {'self': 80, 'imitated': 163, 'inherited': 0}
- LOOP-NOINH first cover cell: {'self': 56, 'imitated': 67, 'inherited': 0}
- NOLOOP first plant: {'self': 180, 'imitated': 0, 'inherited': 0}
- NOLOOP first crop meal: {'self': 327, 'imitated': 0, 'inherited': 0}
- NOLOOP first cover cell: {'self': 185, 'imitated': 0, 'inherited': 0}

## One creature feeds many (exploratory; pooled over villages)
- LOOP-FULL: crop bites produced 336; eaten 330; of eaten: self 6%, kin 11%, others 83%; planters 58, of which feeders (>=2 other eaters) 49
- LOOP-HUNCH: crop bites produced 644; eaten 622; of eaten: self 4%, kin 17%, others 79%; planters 136, of which feeders (>=2 other eaters) 92
- LOOP-NOINH: crop bites produced 940; eaten 925; of eaten: self 6%, kin 18%, others 76%; planters 189, of which feeders (>=2 other eaters) 124
- NOLOOP: crop bites produced 968; eaten 693; of eaten: self 3%, kin 19%, others 78%; planters 180, of which feeders (>=2 other eaters) 142

## S1 shelter
- covered share of creature-ticks LOOP-FULL vs NOLOOP: 0.312 vs 0.315 (n=12), p=0.791, Holm p=0.791
- covered share of creature-ticks LOOP-FULL vs LOOP-NOACT: 0.312 vs 0.194 (n=12), p=0.000, Holm p=0.001
- cover cells built per 1000 creature-ticks LOOP-FULL vs NOLOOP: 0.14 vs 0.56 (n=12), p=0.000, Holm p=0.000
- cover cells built per 1000 creature-ticks LOOP-HUNCH vs NOLOOP: 0.49 vs 0.56 (n=12), p=0.519, Holm p=0.519
- cover cells built per 1000 creature-ticks LOOP-NOINH vs NOLOOP: 0.33 vs 0.56 (n=12), p=0.000, Holm p=0.001

## P1 population / surplus
- mean population LOOP-FULL vs LOOP-NOACT: 11.6 vs 12.3 (n=12), p=0.233, Holm p=0.814
- mean population LOOP-FULL vs LOOP-NOINH: 11.6 vs 11.5 (n=12), p=1.000, Holm p=1.000
- mean population LOOP-FULL vs NOLOOP: 11.6 vs 8.8 (n=12), p=0.005, Holm p=0.024
- mean population LOOP-HUNCH vs LOOP-FULL: 11.3 vs 11.6 (n=12), p=0.607, Holm p=1.000
- mean population LOOP-HUNCH vs LOOP-NOACT: 11.3 vs 12.3 (n=12), p=0.204, Holm p=0.814
- newborn survival LOOP-FULL: 0.82
- newborn survival LOOP-HUNCH: 0.83
- newborn survival LOOP-NOINH: 0.87
- newborn survival NOLOOP: 0.80
- newborn survival LOOP-NOACT: 0.79
- newborn survival LOOP-NODELAY: 0.82

## D1 delayed credit
- farming bites per 1000 creature-ticks LOOP-FULL vs LOOP-NODELAY: 0.10 vs 0.12 (n=12), p=1.000, Holm p=1.000