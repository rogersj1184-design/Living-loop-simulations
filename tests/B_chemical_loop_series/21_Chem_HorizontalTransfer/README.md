# Test 21 - Social learning analogue: does a useful new enzyme spread by inheritance, by horizontal transfer ("watching"), or both? (PRE-REGISTRATION, written before the main run)

Chemical analogue of Test 12 (discover a tool, does it spread by inheritance vs by watching) and the spread questions of Test 13 (imitation was the biggest route). Horizontal gene transfer between neighbours plays the part of watching others.
## Shared population model (code/popcore.py, runner code/runpop.py)
"Villages" = shared flow-through reactors (dilution 0.2, food influx 20, waste and secreted enzyme washed out), each holding up to 512 protocells (60 founders). Each protocell carries one maintained catalyst species m made by cooperative autocatalysis from the shared food (Allee effect: it collapses and the cell dies if m < 0.1), grows in proportion to its own production, divides at biomass 2 (daughter takes a free slot), and washes out at rate 0.1. Chemical Langevin noise on m. Temperature acts through Arrhenius factors as in Test 16 (production E/R 4000 K, damage 9000 K); poison inhibits production and adds damage. **Loop** = per-cell feedback u = clip(1 + g*dep + beta*Z, 0, 6) on catalytic activity (dep = shortfall of m below 2; Z = Test 17 memory species); OPEN = g = 0 and beta = 0 (fixed activity, the cell still lives in benign conditions). Heritable traits (mutation at division): kp (catalytic speed; raises damage), kr (damage resistance; slows production) = "body"; s (private shield: damage x exp(-4s), costs a fraction s of production); q (secreted public enzyme that turns waste back into food for the whole village, costs a fraction q of production); X (allele for using a second substrate S2, 3% production cost). Explicit Euler dt = 0.05; time-step check at dt = 0.0125. Food uptake is capped at 90% of the stock per step (mass conservation under explicit Euler).

## The innovation and the world
Allele X lets a cell use a second substrate S2 (it eats whichever of F or S2 is richer) at a 3% production cost. X arises only by mutation (p 0.001 per birth). World: mild temperature cycle (+-4 K, period 300); at the **switch** (t = 500 +- 50, per village index) the main food F drops to 15% and S2 appears at full strength, until t = 1500. Before the switch X is a pure cost; after it, X is how a cell eats.
**Transmission**: vertical (daughter inherits X) and/or horizontal (each non-carrier acquires X at rate h x carrier fraction in its village). 3 world draws x 15 villages per condition.

## Conditions
| code | loop | vertical | horizontal rate h |
|---|---|---|---|
| BOTH-h0.3 | g 6 | yes | 0.3 |
| BOTH-h0.03 | g 6 | yes | 0.03 |
| VERT | g 6 | yes | 0 |
| HGT-h0.3 | g 6 | no | 0.3 |
| HGT-h0.03 | g 6 | no | 0.03 |
| NEITHER | g 6 | no | 0 (only fresh mutation) |
| BOTH-NOLOOP-h0.03 | g 0 | yes | 0.03 |

## Measures and tests
Carrier fraction of X before the switch (t 400-450) and after; time from the switch until X reaches 50% of living cells (censored at 1000); population dip after the switch (minimum in 200 time units after / mean in 100 before); extinction by the end; mean population after the switch. Paired Wilcoxon over village index (45 pairs), Holm within family: time to 50% and dip, BOTH-h0.03 vs VERT, VERT vs HGT-h0.03, BOTH-h0.3 vs VERT, VERT vs NEITHER, BOTH-h0.03 vs BOTH-NOLOOP-h0.03 (population).

## Predictions (fixed now)
1. Before the switch, horizontal transfer at h 0.3 keeps the costly X common (> 50% carriers) even though it is useless (spread is not tied to benefit), while VERT purges it (< 5%).
2. After the switch X spreads fastest with BOTH, then VERT; HGT-only at h 0.03 spreads slowly or not at all (without vertical inheritance, carriers' daughters lose it).
3. NEITHER: X never becomes common; most NEITHER villages go extinct or shrink to a remnant.
4. With the loop open (BOTH-NOLOOP-h0.03) spread is similar but the post-switch population is lower.
5. Whichever condition has X already common at the switch (BOTH-h0.3, HGT-h0.3) shows the smallest dip: "useless habits" carried by horizontal spread pay off when the world changes.

## Honest-reporting notes
A 2-village smoke test (seed 21009; conditions BOTH h 0.3, VERT, HGT h 0.3, NEITHER, BOTH-NOLOOP h 0.3) was seen before this README: X reached 100% before the switch under BOTH h 0.3 (in 2 of 2 villages and in the NOLOOP variant), stayed around 65% under HGT-only h 0.3, and was purged under VERT. That is why the low-rate h 0.03 conditions were added; predictions 1 and 5 are informed by it.

## ADDENDUM (Dec 1 2026, ~10:40 PM PT) - shared model flaw fixed; written BEFORE the main run
The first launch of this test was stopped after Test 20 (same population core) revealed a design error in popcore.py: production scaled as kp/sqrt(kr) and damage as kp/kr, so raising both body traits together raised production at no cost and the traits ran away without limit. Fixed (v2): damage scales as kp^2/kr, so damage = production^2 x constant for every body. Founders are unchanged. Two v1 draws of Test 19 had finished and were not analysed (kept in v1_flawed/). A 3-village v2 smoke run on a separate draw (90) was seen before this addendum; it showed the test is not at a floor or ceiling (populations persist; traits stay within about +-1 in log). The world, conditions, measures and predictions above are unchanged.
Smoke (draw 90, v2) seen: carriers at t ~400: BOTH-h0.3 1.00, HGT-h0.3 0.65-0.70, BOTH-h0.03 0.67, VERT 0.28, HGT-h0.03 and NEITHER 0.00; after the switch HGT-h0.03 and NEITHER fell to about 20 cells while the others stayed at 110-170.
