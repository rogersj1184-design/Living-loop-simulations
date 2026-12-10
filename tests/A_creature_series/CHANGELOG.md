# Changelog

## 2026-11-30 — Test 05, a changing but survivable world

- Before the run, fixed the self-model’s effect on action so *relearned range* (battery ÷ learned move cost) decides when to head for a known charger, even if the old caution-reserve has not yet tripped, and so a sudden rise in move cost is learned faster. The previous rule only steered toward a charger once the creature was already “hungry” and the charger was already near the edge of remaining range — too late, and it ignored the learned range when deciding *when* to go.
- Added a `survivable` world preset (test 05), milder than test 04: chargers relocate every 200 life steps, heat/cold every 160, a milder body change at step 250 (move cost 0.024, eat gain 0.30, 5% missed moves), and a 2% shove chance. The frozen test-04 `harsh` world and the static `hard` grid were left unchanged.
- Ran the same 15-trial protocol (Scout, Guardian, Buddy × full / open / feelings-off / self-model-off). Full-loop survival was 5/15, 5/15, and 9/15 (19/45 combined, 42%). Open loop was clear for all three (0/15 every open row). Feelings and the self-model each helped Buddy clearly; they did not clearly help Scout or Guardian, and Scout lasted clearly longer without the self-model. Filed under `05_SurvivableWorld_Relearn/`.

## 2026-11-30 — Test 04, records reorganized

- Reorganized the project into labeled folders: `00_Summary`, `01_Stage1_Baseline_Personalities`, `02_OpenLoop_Test`, `03_SixPillar_SelfModel_Test`, `04_HarshWorld_Relearn_Agency`, plus a live `code/` folder.
- Each test folder holds a frozen copy of the code used, raw JSON, chart PNG(s), and a short README (question, method, real results, verdict).
- Ran test 04: moving chargers, shifting heat/cold, mid-life body degradation (higher move cost, smaller eat gain, 12% missed moves), and external shoves. Same 15-trial protocol, three personalities, full vs open loop vs feelings-off vs self-model-off.
- Wrote `00_Summary/SUMMARY_FOR_JOSH.md`.

## 2026-11-30 — Test 03, six pillars / self-model

- Added `self_model.py` (Pillar 3): range per charge, heat tolerance, move success, and a self-vs-world agency comparator that can bias action.
- Reran Scout, Guardian, and Buddy as full loop, open loop, feelings removed, and self-model removed.

## 2026-11-30 — Test 02, open-loop ablation

- Added an open loop (no UPDATE: no predictor learning, no sleep replay, no map memory) and a scripted-action variant (models still run, acts are random).
- Clear survival drop for every personality.

## 2026-11-29 — Test 01, Stage 1 baseline

- First working 2D creature: body budget, digital skin, predictor, feelings, curiosity, personality dials, sleep replay, womb then harder world.
- Personalities diverged as the dials predicted. Feelings-off was not a clear survival gap.
## 06 - Offspring and seed code (Dec 1, 2026): new test folder 06_Offspring_SeedCode; see its README/RESULTS.
## 07 Harder world offspring + open-loop twins + traits-only (Dec 1 2026); 08 Village natural selection (Dec 1 2026)
## 09 Inherited body traits in the village (Dec 1 2026): 09_Body_Traits
## 16 Chemical loop replication of Test 15 (Dec 1 2026): 16_Chemical_Loop (flow-through reactor, autocatalytic set, chemical feedback controller; verdict PARTLY; FIXED-MAX artifact found and corrected by finer-dt re-run)
## 17-22 Chemistry versions of the creature tests (Dec 1-2 2026), summary in Chem_Series_Summary/CHEM_VS_CREATURE_SUMMARY.md
- 17_Chem_SelfTracking: loop x self-tracking 2x2 + onset (mirrors 15). PARTLY: tracking rescues open loop at mild, but hurts a strong loop at medium/harsh (windup).
- 18_Chem_Inheritance: use-it-or-lose-it chemical marks, 1200-2000 generations, rule changes (mirrors 14). PARTLY: builds fast and needs the loop; fails without selection; poor after rule changes vs plain selection.
- 19_Chem_SlowWorld_NicheConstruction: private shield vs public enzyme (mirrors 13 and giving in 10). PARTLY: shield evolves only with inheritance; public enzyme never evolves.
- 20_Chem_Village_Selection: protocell villages, body vs mind inheritance x loop (mirrors 08/09). v1 model flaw (runaway traits) found, fixed (damage ~ production^2), recalibrated, rerun as v2 with a severity dial. PARTLY.
- 21_Chem_HorizontalTransfer: new enzyme spread by vertical vs horizontal transfer (mirrors 12/13). PARTLY.
- 22_Chem_Complexity: random extra reaction networks with and without the loop (mirrors 02/15). Complexity never rescues the open loop; it hurts the closed one.
- Shared code: chemlib/ (chemcore.py, popcore.py v2, runpop.py, popstats.py). Skipped: 01 (personalities/feelings), 10-11 punishment/defense (no chemical analogue).
