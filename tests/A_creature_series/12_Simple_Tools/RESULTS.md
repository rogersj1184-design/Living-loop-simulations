# Test 12 — Simple 2D tools: results

75 villages (TOOL-LOOP, TOOL-OPEN, NOTOOL-LOOP, TOOL-LOOP-NOIMIT, TOOL-LOOP-NOINH × 15 seeds, 3,000 ticks). Protocol: README.md (written before the main run, including the pilot calibration that changed the design). Code: `code/village12.py`, `analysis12.py`. Numbers: `stats.json`, `analysis_out.txt`. Unit = village; paired Wilcoxon or Fisher exact; Holm within family; "exploratory" = not pre-specified.

What "discover" means here: creatures were given the actions (PICKUP / DROP / COMBINE) and the world's physics (stick + stone = reach tool, stone + stone = digger, reach tool eats fruit next to it, digger eats from a mound). Nothing tells them to use any of it. What they have to find out, through the loop, is which of those actions in which context lead to energy.

## Plain verdicts (numbers first)
**1. Does tool making/use emerge? YES in the loop, almost never without it.** TOOL-LOOP: a tool was made in **15 of 15** villages (median first tool at tick 99, 13.5 tools per village), a creature ate with a tool in **15 of 15** (median first tool meal tick 541; cumulative share of villages by tick 250 / 500 / 750 / 1,000 / 1,500 = 27% / 47% / 73% / 87% / 100%), and use was sustained (≥ 20 tool meals) in **11 of 15**. TOOL-OPEN (no learning after birth): tools made in 10 of 15 villages (by chance), a tool meal in **3 of 15**, sustained in **0 of 15**; Fisher exact TOOL-LOOP vs TOOL-OPEN Holm p = 2e-5 (any meal) and 5e-5 (sustained). Baseline NOTOOL-LOOP: none, as it must be.

**2. How much is it used?** In TOOL-LOOP about 400 tool meals per village = **8.7%** of all meals (the rest is ordinary food), by about 7 distinct creatures per village (median 11 in villages with sustained use). The share of the living who have ever eaten with a tool peaked near 38% around tick 2,050 and averaged 26% over ticks 2,500–3,000.

**3. How does it spread — inheritance or imitation? Both, and which dominates changes over time.** Origin of each tool user's knowledge at their first tool meal (TOOL-LOOP, 107 users, all villages): inherited 64, imitated 20, self-discovered 23. By period: ticks 0–1,000: self 18 / imitated 10 / inherited 1; 1,000–2,000: 4 / 9 / 25; 2,000–3,000: 1 / 1 / 38 — first discoveries are individual, imitation bridges the middle, later generations mostly start with inherited know-how. Ablations: without imitation (NOIMIT) users are mostly self-discoverers (48 self, 18 inherited) and tool meals per living creature fall from 1.54 to 0.60 per 100 ticks (raw p = 0.035, **Holm p = 0.14**, n.s. after correction); without inheritance of the value table (NOINH) users are 36 self / 52 imitated and the rate is 1.06 (Holm p = 0.99). Every village still made and ate with tools without either route (15/15, 15/15), so neither route is necessary here; imitation looks more helpful than inheritance but that contrast is not significant after correction.

**4. Does it change the village? No detectable effect on population or survival.** Mean population TOOL-LOOP 7.32 vs NOTOOL-LOOP 6.51 (Holm p = 0.99); newborn survival 0.825 vs 0.843 (Holm 1.0); last/first-third 0.84 vs 0.81 (Holm 1.0). Extinct villages: 3 of 15 with tools vs 0 of 15 without (exploratory, not tested). Tools were a side source of energy (8.7% of meals), too small and too unevenly spread to move the population.

**5. Does the loop still matter? Yes.** Population TOOL-LOOP 7.32 vs TOOL-OPEN 1.30 (Holm p = 0.0003; TOOL-OPEN 13 of 15 extinct); newborn survival 0.82 vs 0.60 (raw p = 0.058, Holm 0.23, n = 14).

**6. Selection on imitation / who uses tools.** Mean imitation dial of the living at tick 3000 = 0.56 vs founders' 0.5 (p = 0.30, n = 12; no selection detected). Exploratory: among creatures that lived ≥ 200 ticks in TOOL-LOOP, tool users (n = 105) had 3.3 offspring and lived 1,048 ticks vs non-users (n = 317) 1.7 offspring and 623 ticks — but that is largely survivorship (you cannot eat with a tool before you have lived long enough to find one), so it does not show that tool use pays.

## Pre-specified tests (Holm within family)
| test | A | B | n | raw p | Holm p |
|---|---|---|---|---|---|
| A: TOOL-LOOP vs NOTOOL-LOOP, mean population | 7.32 | 6.51 | 15 | 0.33 | 0.99 |
| A: newborn survival | 0.825 | 0.843 | 15 | 0.83 | 1.0 |
| A: last/first third | 0.84 | 0.81 | 15 | 0.93 | 1.0 |
| A: TOOL-LOOP vs TOOL-OPEN, mean population | 7.32 | 1.30 | 15 | 6e-5 | **0.0003** |
| A: newborn survival | 0.82 | 0.60 | 14 | 0.058 | 0.23 |
| B: villages with ≥ 1 tool meal, LOOP vs OPEN | 15/15 | 3/15 | 15 | 1e-5 | **2e-5** |
| B: villages with sustained use (≥ 20 meals) | 11/15 | 0/15 | 15 | 5e-5 | **5e-5** |
| C: tool meals/creature/100 ticks, LOOP vs NOIMIT | 1.54 | 0.60 | 15 | 0.035 | 0.14 |
| C: same, LOOP vs NOINH | 1.54 | 1.06 | 15 | 0.42 | 0.99 |
| C: mean population, LOOP vs NOIMIT / NOINH | 7.32 | 6.86 / 7.06 | 15 | 0.33 / 0.68 | 0.99 / 0.99 |
| D: imitation dial at end vs 0.5 (TOOL-LOOP) | 0.56 | 0.5 | 12 | 0.30 | 0.30 |

## Caveats
1. Creatures are *given* the action set and the recipes; what emerges is discovery of the sequence and context, not invention of tools. The learning layer that makes the chain discoverable (a tabular TD(λ) value table) is my addition on top of the one-step predictor; my first pilot draft of that table (single-step updates, no traces) produced only one-off tool meals per village; I never ran the predictor alone, so I cannot say the predictor by itself would discover tool use. It is part of "the loop" in these runs, not a Test 09 feature.
2. The design was calibrated in a 6-seed pilot (documented in README): my first draft hurt the baseline's survival and had to be restricted to tool-relevant contexts. The main run used new seeds and no further tuning, but the settings (densities, TD constants, recipes, "navigate to a source only if the learned value is positive") were chosen by me.
3. Tools lie on the ground after being dropped and can be picked up by anyone, so some "spread" is the artifact being passed on, not only knowledge; I did not isolate that route.
4. "Inherited" origin = the creature's value table already valued tool-eating at birth (q0 > 0.2); "imitated" = it had replayed at least one observed tool meal; this is a classification rule, and a creature can be in more than one category in reality.
5. The baseline is more variable than Test 09's (impassable fruit tiles and a bigger action set lowered and noised population; NOTOOL-LOOP 6.5 vs ~8.7 in Test 09), so small population effects (< ~2 creatures) are not detectable with n = 15.
6. TOOL-OPEN tool meals (3 villages) are accidents by frozen creatures; its small-sample curves are not informative after ~tick 1,000 (13 of 15 extinct).
7. Tool use covers only ~9% of meals; no claim about a tool-based economy.

## Charts
`chart_emergence.png` (share of villages with a tool made / a tool meal by tick), `chart_spread.png` (share of the living with tool experience over time; origin of users' knowledge), `chart_population.png` (population by condition).
