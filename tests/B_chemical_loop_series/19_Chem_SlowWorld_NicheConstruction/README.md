# Test 19 - Slow world: do protocells "discover" protective chemistry (shelter) and food-regenerating chemistry (farming), and does inheritance speed it up? (PRE-REGISTRATION, written before the main run)

Chemical analogue of Test 13 (slow world: farming and shelter emerge by stumbling, not by design; does inheritance speed it up?) and of the giving question of Test 10 (a public good that benefits others).
## Shared population model (code/popcore.py, runner code/runpop.py)
"Villages" = shared flow-through reactors (dilution 0.2, food influx 20, waste and secreted enzyme washed out), each holding up to 512 protocells (60 founders). Each protocell carries one maintained catalyst species m made by cooperative autocatalysis from the shared food (Allee effect: it collapses and the cell dies if m < 0.1), grows in proportion to its own production, divides at biomass 2 (daughter takes a free slot), and washes out at rate 0.1. Chemical Langevin noise on m. Temperature acts through Arrhenius factors as in Test 16 (production E/R 4000 K, damage 9000 K); poison inhibits production and adds damage. **Loop** = per-cell feedback u = clip(1 + g*dep + beta*Z, 0, 6) on catalytic activity (dep = shortfall of m below 2; Z = Test 17 memory species); OPEN = g = 0 and beta = 0 (fixed activity, the cell still lives in benign conditions). Heritable traits (mutation at division): kp (catalytic speed; raises damage), kr (damage resistance; slows production) = "body"; s (private shield: damage x exp(-4s), costs a fraction s of production); q (secreted public enzyme that turns waste back into food for the whole village, costs a fraction q of production); X (allele for using a second substrate S2, 3% production cost). Explicit Euler dt = 0.05; time-step check at dt = 0.0125. Food uptake is capped at 90% of the stock per step (mass conservation under explicit Euler).

## The two "inventions" (never named to the cells; both start at exactly 0 in every founder and appear only by mutation: p 0.1 per birth, N(0, 0.03), clipped 0-0.5)
- **Shelter analogue = private shield s**: lowers the cell's own damage (x exp(-4s)), costs a fraction s of its production.
- **Farming analogue = public enzyme q**: secreted into the shared reactor, turns waste back into food for everyone, costs a fraction q of production. Like Test 13's crops, the benefit is public.

## World (slow change + rare shocks; 2000 time units)
Seasonal temperature 300 +- 6 K (period 500), food influx slowly declining to 70% over the run with a +-15% seasonal swing, and rare shocks: in each of the windows 500-1000, 1000-1500, 1500-2000, with p 0.6 (per village index, same in every condition), a 40-time-unit HEAT snap (+14 K) or LEAN snap (food influx x 0.4). 3 world draws x 15 villages per condition.

## Conditions
| code | loop | how a daughter's s, q are set |
|---|---|---|
| FULL | g 6 | parent's + mutation |
| HUNCH | g 6 | 10% of parent's + mutation (faint inheritance) |
| NOINH | g 6 | 0 + mutation (no inheritance: the chance/mutation-only baseline) |
| NOLOOP | g 0 | parent's + mutation |
| NOACT | g 6 | fixed 0 (cannot make shield or enzyme) |
Body traits evolve the same way in all conditions (founders identical, kp = kr = 1).

## Measures and tests
Village mean s and q over time; "emerged" = village mean > 0.05 over the last 200 time units; mean population; shock survival (minimum population during a shock / mean before); for the public enzyme, the share of its benefit going to cells other than the producer (1 - sum over cells of output share x consumption share). Paired Wilcoxon over village index (45 pairs), Holm within family: (a) s and q at end: FULL vs NOINH, HUNCH vs NOINH, FULL vs HUNCH, NOLOOP vs FULL; (b) mean population: FULL vs NOACT, NOLOOP vs FULL; (c) shock survival FULL vs NOACT.

## Predictions (fixed now)
1. The private shield emerges above the mutation-only baseline under FULL inheritance (s FULL > NOINH), and more strongly without a loop (s NOLOOP > FULL: an unregulated cell needs passive protection more).
2. The public enzyme does NOT rise above the mutation-only baseline in any condition (q FULL ~ NOINH): a well-mixed public good is not paid back to the payer; nearly all its benefit (> 90%) goes to other cells.
3. Faint inheritance (HUNCH, 10%) is too weak to keep the shield: s HUNCH ~ NOINH, both far below FULL.
4. Shelter helps the village a little: mean population and shock survival FULL >= NOACT (small).
5. Loop beats no loop on population (FULL > NOLOOP).

## Honest-reporting notes
A 2-village smoke test per condition (seed 19009, 600 time units, an earlier and shorter version of this world) was seen before this README: s rose to about 0.1-0.3 in FULL and NOLOOP villages, stayed near 0.001-0.002 in HUNCH and NOINH, and q stayed at about 0.01 everywhere. So predictions 1-3 are informed by it, not independent. Costs and benefits (exp(-4s), regeneration rate 0.5, mutation size) were fixed before that smoke test.

## ADDENDUM (Dec 1 2026, ~10:40 PM PT) - shared model flaw fixed; written BEFORE the main run
The first launch of this test was stopped after Test 20 (same population core) revealed a design error in popcore.py: production scaled as kp/sqrt(kr) and damage as kp/kr, so raising both body traits together raised production at no cost and the traits ran away without limit. Fixed (v2): damage scales as kp^2/kr, so damage = production^2 x constant for every body. Founders are unchanged. Two v1 draws of Test 19 had finished and were not analysed (kept in v1_flawed/). A 3-village v2 smoke run on a separate draw (90) was seen before this addendum; it showed the test is not at a floor or ceiling (populations persist; traits stay within about +-1 in log). The world, conditions, measures and predictions above are unchanged.
Smoke (draw 90, v2) end values seen: shield s about 0.40 in FULL and NOLOOP, 0.001-0.002 in HUNCH/NOINH; q 0.001-0.008 everywhere.
