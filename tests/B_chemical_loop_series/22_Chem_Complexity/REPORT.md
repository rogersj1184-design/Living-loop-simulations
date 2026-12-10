# Test 22 - Loop vs complexity (chemistry): report (real results, toy model)

**Question.** Can a bigger, busier random reaction network (K = 0, 4, 12, 36 extra species with random catalysis, so it contains undesigned feedback cycles) keep the Test 16 reactor alive without the designed feedback loop? And does it help a reactor that has the loop?
**Setup.** 5 random networks per K (each with its own world draw) x 3 harshness levels x 400 reactors, OPEN (g 0) vs CLOSED (g 6). Time-step check: 2 networks at dt 0.00625 (4x finer) on every condition. All numbers from results.md / stats22.json.

## Plain verdicts (numbers first)
1. **Complexity does not replace the loop (prediction 1 confirmed).** OPEN reactors: liveliness L = 0.000 and alive = 0.000 in every one of the 60 network x harshness cells (all K, all harshness). CLOSED, K = 0: L 0.941 / 0.902 / 0.793 (mild / medium / harsh), alive 1.00 / 1.00 / 0.93.
2. **Complexity hurt the closed loop (prediction 2 CONTRADICTED).** CLOSED L fell as K rose: mild 0.941 -> 0.832 (K 36; -0.109), medium 0.902 -> 0.664 (-0.238), harsh 0.793 -> 0.186 (-0.606). Alive at harsh: 0.93 (K 0) -> 0.53 (K 4) -> 0.29 (K 12) -> 0.25 (K 36). I predicted no clear change at mild and medium (|difference| < 0.10); it was larger than that at both.
3. **Network-to-network spread (prediction 3 confirmed).** OPEN range 0.000 everywhere; CLOSED range of L across the 5 networks up to 0.19 (mild), 0.33 (medium), 0.49 (harsh), so whether extra chemistry hurts depends a lot on which random network you get (e.g. harsh K 36: 0.055-0.540).
4. **Food throughput** is not the explanation for the open result: OPEN 2.0-3.8 vs CLOSED 3.6-3.8 food units per time; at mild the open reactors take in about as much food (3.3-3.8) as closed ones and still all die.
5. **Time step: no artifact.** dt 0.00625 vs 0.025 differed by at most 0.016 in L across all 24 checked cells (e.g. harsh K 12 closed 0.191 vs 0.179).

## Creature vs chemistry
Creatures (Tests 02, 15): extra machinery without closing the loop (scripted actions, models that run but do not update) did not keep creatures alive; the loop was what mattered. Chemistry agrees on that, and adds something the creature tests did not show: added undesigned complexity made the closed loop *worse*, most strongly in harsh worlds. **Match on the main point (complexity is not a substitute for the loop); a new, unpredicted cost of complexity.**

## Caveats
- Toy model; one way of building random networks (about 3 catalysts per species, support normalised so production is unchanged at the benign state). Other wiring rules could give different results.
- Why complexity hurts was not tested. Likely candidates: the extra species compete for food and add random, temperature-sensitive couplings that the single controller cannot correct. That is a guess, not a result.
- OPEN reactors die even in benign periods (as in Test 16), so "complexity cannot rescue the open loop" is a statement about this reactor near its Allee fold.
- The medium-harshness OPEN/CLOSED smoke test was seen before the pre-registration (disclosed in the README).

Files: README.md (pre-registration), results.md, stats22.json, analysis22.log, raw22_main.npz, raw22_fine.npz, run22*.log, charts/22_complexity.png, code/ (sim22.py, run22.py, analysis22.py, chemcore.py, smoke22.py).
