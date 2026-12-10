# Test 10b — Robustness grid (STEAL + DEFEND), results

Protocol (pre-registered before the run): README_robustness.md. 3 steal-profitability levels k (0.40 / 0.65 / 0.90 kept fraction of the 0.10 stolen) × 3 defense costs d (0.01 / 0.03 / 0.06 per 10-tick shield) × 8 villages × {loop, no-loop} = 144 villages, same 8 seeds as the main run (OFF-LOOP and SOC-LOOP references are the main-run villages for those seeds). Note: the main Test 10 had no steal/defend action; STEAL+DEFEND is a new condition built for this grid (code/village10x.py; with the extension off it reproduces the main SOC-LOOP village exactly — checked).

## Phase map (pre-registered rules; late = ticks 2000–3000, loop villages)
**Every one of the 9 cells is "MIX". No cell is "exploiters dominate", none is "givers/defenders dominate", none collapsed.** (chart_grid_phase.png)

| k \ d | 0.01 | 0.03 | 0.06 |
|---|---|---|---|
| 0.40 | MIX — thieves 46%, give+defend 41% | MIX — thieves 26%, give+defend 70% | MIX — 39% / 53% |
| 0.65 | MIX — 47% / 47% | MIX — 46% / 47% | MIX — 46% / 48% |
| 0.90 | MIX — 43% / 51% | MIX — 46% / 42% | MIX — 38% / 54% |

Early (ticks 500–1250) labels were also MIX everywhere, so every cell is "stable MIX". Thieves (exploiter + occasional thief) were 33–42% of the living early and 26–47% late (the cell with k = 0.4, d = 0.03 is the lowest at 26%, the only one near the 15–50% edge on the low side). Across the 9 cells the thief share did not track k or d (Spearman 0.16 with k, −0.26 with d, 9 cells, n.s.; exploratory).

## Diversity: polymorphic, not collapsing
Normalised Shannon entropy of the six-type mix (1 = even): **0.75–0.80 early → 0.77–0.91 late; all 9 cells polymorphic** (rule: late H ≥ 0.35 and ≥ 0.7 × early). The biggest single type was only 26–39% of the living late. Late mix (pooled) per cell: exploiters 9–20%, occasional thieves 16–34%, defenders 14–39%, givers 14–37%, punishers 0–6%, loners 3–8%.

## Do the main conclusions hold? (criteria fixed beforehand)
| conclusion | cells where it holds | verdict |
|---|---|---|
| **C1** sharing/stealing doesn't change the village (SD-LOOP vs OFF-LOOP mean pop, Holm p ≥ 0.05) | **9 of 9** (Holm p 0.21–0.66) — **but the direction is consistent: SD-LOOP lower in all 9 cells** (6.1–7.9 vs 8.81) | holds formally, with a caveat: n = 8 per cell is underpowered. Exploratory: averaging the 9 cells per seed, SD 6.85 vs OFF 8.81 (SOC 9.13 for those seeds); SD was lower than OFF in 57 of 72 villages (seed-level paired p = 0.11). Stealing probably costs the village roughly 2 creatures; the main-run "sharing barely changes anything" holds for giving/punishing, not clearly for stealing. |
| **C2** the loop still matters (SD-LOOP > SD-OPEN, Holm p < 0.05) | 0 of 9 by the pre-registered rule | **Failed only because of arithmetic**: with n = 8, the smallest possible two-sided Wilcoxon p is 0.0078, and ×9 Holm = 0.070. In substance it holds everywhere: loop pop 6.1–7.9 vs open 1.3–2.4, loop > open in **71 of 72 villages** (exploratory pooled-by-seed p = 0.0078, 8 of 8 seeds). |
| **C3** no anti-social punishment (punish on generous − neighbour baseline ≤ +0.05, ≥ 10 punishes) | **9 of 9** (−0.017 to +0.012; 375–726 punishes per cell) | holds |
| **C4** one cooperative type dominates (givers ≥ 50% late, thieves < 15%) — the main-run pattern | **0 of 9** | **does not carry over.** Once stealing exists, the mix stays a many-type mix (thieves 26–47%, defenders and givers each 14–39%). |

## Plain answer: robust or specific?
* **Holds across the whole grid:** no anti-social punishment (9/9); the loop matters (substantively 9/9, 71/72 villages; formally 0/9 only because of the small n); no cell collapsed and none was taken over by exploiters or by givers.
* **Does not hold:** "one cooperative type dominates" (0/9) — adding steal/defend replaced it with a persistent polymorphic mix in **every** cell.
* **Leans one way, under-powered:** stealing seems to lower population by ~2 creatures in every cell (all 9 lower).
* **The grid is flat:** nothing changed across k = 0.4–0.9 or d = 0.01–0.06, and no phase boundary was found. That means the conclusions are not sensitive to *these* parameters; it does not prove robustness beyond this range. Even k = 0.4 is a net-positive steal (keep 0.04 for 0.01 cost) so a regime where stealing does not pay (k ≲ 0.1) was not sampled; neither were d values big enough to make defending unprofitable.

## Caveats
8 villages per cell; small villages (~7–8 living); type thresholds are my choice (stated in advance); learning credits (steal credited its kept energy, debited on retaliation within 150 ticks; defend credited when it blocks) are a design choice that could favour a particular equilibrium; the steal/defend dials (greed, vigilance) drifted little (late means 0.40–0.60, no test run); thief/defender labels are behavioural counts per 500 ticks, so a creature that steals thrice and gives often is "occasional thief".

Files: stats_grid.json, grid_out.txt, chart_grid_phase.png, chart_grid_types.png, raw_grid.json, grid_analysis.py, code/village10x.py.
