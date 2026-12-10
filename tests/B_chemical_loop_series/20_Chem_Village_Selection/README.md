# Test 20 - Protocell village: natural selection, inherited "body" vs "mind", loop vs open (PRE-REGISTRATION, written before the main run)

Chemical analogue of Tests 08 (village, inheritance level x loop) and 09 (inherited body traits), with the transfer question of Tests 06/07 read through newborn survival and recovery.
## Shared population model (code/popcore.py, runner code/runpop.py)
"Villages" = shared flow-through reactors (dilution 0.2, food influx 20, waste and secreted enzyme washed out), each holding up to 512 protocells (60 founders). Each protocell carries one maintained catalyst species m made by cooperative autocatalysis from the shared food (Allee effect: it collapses and the cell dies if m < 0.1), grows in proportion to its own production, divides at biomass 2 (daughter takes a free slot), and washes out at rate 0.1. Chemical Langevin noise on m. Temperature acts through Arrhenius factors as in Test 16 (production E/R 4000 K, damage 9000 K); poison inhibits production and adds damage. **Loop** = per-cell feedback u = clip(1 + g*dep + beta*Z, 0, 6) on catalytic activity (dep = shortfall of m below 2; Z = Test 17 memory species); OPEN = g = 0 and beta = 0 (fixed activity, the cell still lives in benign conditions). Heritable traits (mutation at division): kp (catalytic speed; raises damage), kr (damage resistance; slows production) = "body"; s (private shield: damage x exp(-4s), costs a fraction s of production); q (secreted public enzyme that turns waste back into food for the whole village, costs a fraction q of production); X (allele for using a second substrate S2, 3% production cost). Explicit Euler dt = 0.05; time-step check at dt = 0.0125. Food uptake is capped at 90% of the stock per step (mass conservation under explicit Euler).

## World
A regime-switching world: every 250 time units the village enters one of four regimes (each used once per 1000, order random per world draw): BENIGN; HOT (+8 x sev K); POISON (background poison influx 1 x sev); COLD-LEAN (-8 x sev K and food influx x 0.6). sev = 2.5 x U(0.85, 1.15) per village index (same for every condition). Run length 2000 time units (8 regimes; roughly 150-300 cell generations). 3 independent world draws (regime orders, severities, noise) x 15 villages per condition = 45 villages per condition.

## Conditions
| code | loop | body traits (kp, kr) at birth | "mind" (memory Z) at birth |
|---|---|---|---|
| LOOP-FULL | g 6, beta 0.3 | parent's + mutation (sd 0.05 log) | parent's |
| LOOP-BODY | g 6, beta 0.3 | parent's + mutation | 0 |
| LOOP-MIND | g 6, beta 0.3 | fresh random (founder spread, sd 0.2 log) | parent's |
| LOOP-NONE | g 6, beta 0.3 | fresh random | 0 |
| OPEN-BODY | g 0, beta 0 | parent's + mutation | (unused) |
| OPEN-NONE | g 0, beta 0 | fresh random | (unused) |
(OPEN-FULL and OPEN-MIND would be identical to OPEN-BODY and OPEN-NONE because the memory is not used with the loop open; not run.)

## Measures
Extinction (village population 0 at the end; time of extinction), mean population, recovery after each regime change (minimum population in the 50 time units after the change / mean population in the 50 before), newborn survival to age 10 (washout alone would give about 0.37), body traits over time (mean log kp, log kr by regime), deaths by catalyst collapse. Paired Wilcoxon over village index within draw (n = 45 pairs), Holm within family:
- F1 loop: LOOP-BODY vs OPEN-BODY and LOOP-NONE vs OPEN-NONE on mean population and recovery; extinction counts (Fisher exact).
- F2 inheritance: LOOP-FULL vs LOOP-NONE, LOOP-BODY vs LOOP-NONE, LOOP-MIND vs LOOP-NONE, LOOP-FULL vs LOOP-BODY on mean population, recovery, newborn survival.
- F3 body adaptation: within LOOP-BODY / LOOP-FULL, mean log kr in HOT+POISON regimes minus BENIGN regimes (last 100 time units of each regime), vs the same in LOOP-NONE.

## Predictions (fixed now)
1. Loop villages do better than open villages (higher mean population and recovery; fewer extinctions) under both inheritance designs. Weaker than the creature result (where every open village died): I expect some but not all open villages to go extinct.
2. Inherited body (BODY/FULL) beats fresh-random bodies (NONE) on recovery and mean population, because selection can accumulate damage resistance; body traits track the regimes (more resistance kr in HOT/POISON) only with body inheritance.
3. Inherited "mind" (memory Z) gives no detectable benefit: MIND ~ NONE and FULL ~ BODY (creature analogue: the inherited brain did not transfer; Tests 07/08).
4. Newborn survival differs little between inheritance designs (creature Test 08: no detectable difference).

## Honest-reporting notes
Calibration before this README (seed 7, 12 villages, 1000 time units, FULL body inheritance, loop g 6 vs open, a fixed regime order) chose sev = 2.5: at sev 1-2 open and loop villages did equally well and none went extinct; at 2.5, 1/6 open villages went extinct, 0/6 loop villages, minimum populations in the POISON/COLD regimes 0 (open) vs about 35 (loop). So the world was tuned until it is hard enough that a loop can matter but the loop villages survive (as for Test 16); prediction 1 is partly informed by that. The feedback constants (g 6, beta 0.3) and all trait costs were fixed before calibration.

## ADDENDUM (Dec 1 2026, ~10:35 PM PT) - model flaw found, fixed, recalibrated; written BEFORE the v2 main run
- **What went wrong in v1.** The first full run (3 draws x 15 villages, sev 2.5; kept in v1_flawed/) showed the inherited body traits running away without limit (mean log kp and log kr both climbing to about 10-13 by t = 2000, i.e. rates ~10^5 times the founders'). Cause: a design error in popcore.py. Production scaled as kp/sqrt(kr) and damage as kp/kr, so raising kp and kr together raised production with no extra damage: there was no real trade-off. Results from v1 are not interpretable and are not used for the verdicts. (They are summarised in REPORT.md for completeness.)
- **Fix (v2).** Damage now scales as kp^2/kr, so damage = (production)^2 x constant for any body: faster catalysis always means more fragility. Founders (kp = kr = 1) are unchanged. A 2-village smoke run (draw 9) confirmed traits stay within about +-1 in log.
- **Recalibration (separate calibration draws 90 and 91, 4 villages, 2000 time units, sev 1.0/1.5/2.0/2.5)**, seen before this addendum: at every severity the loop villages did no better and often worse than open villages; e.g. sev 1.0: extinct LOOP-NONE 4/8, OPEN-NONE 0/8; sev 1.5: LOOP-NONE 8/8, OPEN-NONE 1/8; sev >= 2.0 nearly everything went extinct. So prediction 1 (loop beats open) is already in doubt; it is kept unchanged and will be scored as registered.
- **v2 main run.** Severity becomes a dial: sev 1.0, 1.5 and 2.0 (x U(0.85, 1.15) per village), each 3 world draws x 15 villages x 2000 time units; dt check at dt 0.0125 for draw 0 (5 villages) at sev 1.0 and 1.5. All tests are run per severity; Holm within family within severity.
