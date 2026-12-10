# Test 11 — Defend Others: results

48 villages (DO-LOOP, SS-LOOP, SO-LOOP, DO-OPEN × 12 seeds, 3,000 ticks) + Test 10 references (OFF-LOOP, SOC-LOOP; same 12 seeds). Protocol: README.md (written before the run). Code: `code/village11.py`, `analysis11.py`. Numbers: `stats.json`, `analysis_out.txt`. Unit = village, paired Wilcoxon, Holm within family; "exploratory" = not pre-specified.

## Plain verdicts (numbers first)
**1. Do defenders and coalitions emerge? YES, defending others is common and coalitions form, but they are a minority of thefts.** In DO-LOOP, 3,208 steal attempts: 40.8% drew ≥ 1 intervener, 11.2% a coalition (≥ 2), 2.6% ≥ 3 (1,774 interventions, 148 per village). Success rises with coalition size exactly as built (blocked: 1 defender 46%, 2 → 75%, 3 → 84%, 4 → 100%; n = 952 / 273 / 68 / 13). Overall 22.4% of attempts were blocked, 77.6% of steals succeeded. Interveners were selective in loop villages: 56% of interventions were for kin/partners and 78% for victims the defender rated positively; in DO-OPEN (no memory) only 15% were for kin and 0% for positively-rated victims, so the selectivity is learned/remembered, not inherited. Defender type (≥ 3 interventions in 500 ticks) was 10–27% of the living, 19% at tick 500, 10% at 1500, 15% at 2500, 27% at 3000 (exploratory; 67–81 creatures per snapshot).

**2. Do they suppress stealing over time? NO.** Steal attempts per living creature per 100 ticks in ticks 1500–3000: DO 1.38, SO (no defence) 1.17, SS (self-shield) 1.29 (DO vs SO Holm p = 0.85; DO vs SS Holm 0.85). Within DO-LOOP the rate did not fall: 1.38 (ticks 500–1500) → 1.51 (2000–3000), Holm p = 0.70; by 500-tick block it went 0.92 → 1.69 (chart_stealing.png). Thieves (exploiter + occasional thief) were 41–56% of the living at the four snapshots shown in analysis_out.txt (500/1500/2500/3000) in DO and 39–57% in SO. The coalition share also did not grow over time (11% → 13%).

**3. Does compassion / protectiveness PAY? NOT DETECTABLY.** Per-village Spearman (creatures ≥ 200 ticks, DO-LOOP, 12 villages): protectiveness dial vs offspring +0.08 (Holm 1.0), vs lifespan +0.005 (1.0); generosity vs offspring −0.02 (1.0), vs lifespan −0.08 (1.0); greed vs offspring −0.07 (1.0), vs lifespan −0.07 (1.0). Dial drift at tick 3000 (DO-LOOP, 11 surviving villages): greed 0.61 (Holm 0.71), protectiveness 0.47, generosity 0.46, trust 0.55, kin bias 0.45, punitiveness 0.47, conformity 0.51 — nothing significant. Exploratory lifetime comparison (DO-LOOP, creatures ≥ 200 ticks, offspring per 100 ticks of life): thieves (≥ 5 steals) 0.21, protectors (≥ 5 interventions) 0.28, both 0.28, neither 0.24; in SS-LOOP thieves 0.33, protectors 0.27, neither 0.27; in SO-LOOP thieves 0.24, neither 0.24. Groups are 36–138 creatures, overlapping, and "both" lives longest (stealing and defending are largely done by the same long-lived creatures), so there is no consistent winner; neither stealing nor protecting clearly pays.

**4. Resentment / targeting of defenders and givers? No resentment; thieves slightly AVOID recent defenders.** Share of steals aimed at generous creatures minus neighbour baseline: −0.1 points (Holm 1.0); punishes on generous −0.3 (1.0); punishes on recent defenders −0.8 points (Holm 0.80). Steals aimed at recent defenders: **−2.0 points** (Holm p = 0.002), a small but significant avoidance, probably because thieves learn that defenders' standing/neighbourhoods are costly (blocked steals carry a fine). Retaliation (exploratory): of 2,174 harmful acts (steal/punish) by thieves within 300 ticks after being fined, 36.6% were aimed at one of their fining defenders; a crude chance estimate (fraction of neighbours who are those defenders) is higher (~93%, because villages are small and defenders are usually the neighbours), so there is no evidence of targeted revenge.

**5. Population by condition and does the loop matter?** Mean population (12 villages): OFF-LOOP 8.59, SOC-LOOP 8.30 (Test 10 refs), **SS 7.38, DO 6.67, SO 6.08**, DO-OPEN 1.84. Stealing costs the village (SO is 29% below OFF) but none of the contrasts among stealing conditions is significant: DO vs SO 6.67 vs 6.08 (Holm 1.0), DO vs SS 6.67 vs 7.38 (Holm 0.88), SS vs SO 7.38 vs 6.08 (Holm 0.46); newborn survival DO 0.848, SS 0.868, SO 0.827 (all Holm 1.0). Defending others did **not** beat the self-shield and was no better than doing nothing, once stealing is allowed. 1 of 12 DO-LOOP villages went extinct (SS 0, SO 0). **The loop still matters:** DO-LOOP vs DO-OPEN mean population 6.67 vs 1.84 (Holm p = 0.001); newborn survival 0.85 vs 0.56 (p = 0.064, n.s.); DO-OPEN extinct in 10 of 12 villages, and stealing there dies out because the thieves do (0.2 → 0 attempts/creature).

## Pre-specified tests (Holm within family)
| test | A | B | n | raw p | Holm p |
|---|---|---|---|---|---|
| A: DO vs SO mean pop | 6.67 | 6.08 | 12 | 0.42 | 1.0 |
| A: DO vs SS mean pop | 6.67 | 7.38 | 12 | 0.18 | 0.88 |
| A: SS vs SO mean pop | 7.38 | 6.08 | 12 | 0.077 | 0.46 |
| A: newborn survival DO/SO, DO/SS, SS/SO | 0.848/0.827, 0.848/0.868, 0.868/0.827 | | 12 | 0.79, 0.70, 0.27 | 1.0 each |
| B: DO-LOOP vs DO-OPEN mean pop | 6.67 | 1.84 | 12 | 0.0005 | **0.001** |
| B: newborn survival | 0.85 | 0.56 | 12 | 0.064 | 0.064 |
| C: steal rate 1500–3000 DO vs SO | 1.38 | 1.17 | 12 | 0.42 | 0.85 |
| C: DO vs SS | 1.38 | 1.29 | 12 | 0.68 | 0.85 |
| C: DO late vs early | 1.51 | 1.38 | 12 | 0.23 | 0.70 |
| D: 7 dials vs 0.5 (DO-LOOP) | greed 0.61 largest | 0.5 | 11 | min raw 0.10 | min Holm 0.71 |
| E: 6 dial→offspring/lifespan correlations | −0.08 … +0.08 | 0 | 12 | min raw 0.18 | 1.0 |
| F: steals on generous − baseline | −0.001 | 0 | 12 | 0.97 | 1.0 |
| F: steals on recent defenders − baseline | −0.020 | 0 | 12 | 0.0005 | **0.002** |
| F: punishes on generous / on defenders − baseline | −0.003 / −0.008 | 0 | 12 | 0.64 / 0.27 | 1.0 / 0.80 |

## Caveats
1. A single setting of the mechanism (intervention cost 0.03, fine 0.05, block probability 1 − 0.5ⁿ, radius 3, steal k = 0.65). 10b found the self-shield results insensitive to k and d; I have not swept this mechanism, so "defending others did not help" applies to this setting. A stronger fine, cheaper intervention or larger coalition effect might change it.
2. Villages are small (~7 living), so coalitions of ≥ 3 are rare (2.6% of thefts); a "coalition effect" is therefore hard to see at village level.
3. Thieves and defenders are largely the same creatures ("both" is the biggest long-lived group), so "protectors vs thieves" is not a clean contrast.
4. Types and group thresholds are my choice. Social memory is not inherited. Dial-to-outcome correlations are within-village and exploratory in meaning even though pre-specified.
5. DO-OPEN is 10/12 extinct, so its type and targeting numbers rest on few creatures.
6. The retaliation "chance" estimate is crude; read it as "no sign of revenge", not as a rate comparison.
7. Test 10 references (OFF-LOOP, SOC-LOOP) are the same seeds but not re-run here.

## Charts
`chart_types.png` (type shares: DO, SS, SO), `chart_population.png` (population by condition), `chart_stealing.png` (steal rate over time; coalition/blocked share), `chart_dials.png` (all 7 dials by condition).
