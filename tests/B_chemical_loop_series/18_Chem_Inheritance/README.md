# Test 18 - Protocell lineages: 1000+ generations of use-it-or-lose-it inherited regulator marks vs plain selection vs nothing (PRE-REGISTRATION, written before the main runs)

Chemical analogue of Test 14 (and of the seed-code / transfer questions of Tests 06-07). Code: code/sim18.py, analysis18.py.

## Model
- **Protocell life** (L = 60 time units, continuous kinetics, explicit Euler dt = 0.25): every time unit one of 6 substrates is present (random). The cell makes 6 enzymes; which enzyme it makes for the substrate present is set by **competitive regulator binding** (Boltzmann weights = softmax of 2.5 x (Q + H)), enzyme level relaxes to that expression with time constant 1. ONE hidden (substrate a*, enzyme b*) pair feeds a 3-step pathway (mean delay 3 time units, 20% of intermediate lost) whose product becomes biomass with yield R (R drifts slowly, sd 0.02 per generation, 0.6-1.4). Nothing else feeds growth.
- **In-life loop (learning)**: product-stabilised regulatory links: dQ/dt = 3 x product flux x Elig x (R - Q), where Elig is a decaying record (time constant 3) of which substrate->enzyme links were recently expressed (chemically: regulator-promoter complexes that persist for a while and are stabilised by the product). Q starts at 0 in every newborn and is never passed on.
- **Inheritance**: H = long-lived regulatory marks (epigenetic-like), passed at division. **Asexual**: each daughter has one parent, chosen in proportion to the parent's biomass (+0.05 floor) - i.e. selection - except NOSEL (uniform). 64 cells per lineage per generation, discrete generations.
- **Rule change**: the hidden pair changes at generation 300 and then every 200-350 generations (about 4 changes in 1200); same schedule for the same lineage index in every condition (paired design).

## Conditions (20 lineages each)
| code | daughter marks H |
|---|---|
| USE | use-it-or-lose-it: per link u = tanh(max(Q_end,0)) x min(1, expression-time/1); X = (1 - 0.06(1-u)) H + 0.08 u Q_end; + noise N(0,0.02), clip +-3 |
| PLAIN | X = 0.94 H + 0.08 Q_end for every link (no use gating) |
| NONE | H = 0 (learning only) |
| GENETIC | H copied from the parent + mutation (p 0.05 per link, N(0,0.4)); no experience input (plain selection) |
| SHUFFLED | built as USE but taken from an unrelated lineage (USE lineage index+1, different rule history) |
| USE-NOSEL | USE with uniform parent choice (no selection) |
| USE-NOLOOP | USE but the in-life loop is cut (Q never changes) |
| GENETIC-NOLOOP | GENETIC with the in-life loop cut |
Differences from Test 14 (deliberate, chemistry-driven): one parent instead of two; continuous expression (all enzymes are always made a little) instead of one discrete action per step, so credit is blurrier; product-gated learning instead of a delta rule; two NOLOOP conditions added.

## Runs
- MAIN: seed 18001, 20 lineages x 8 conditions, 1200 generations.
- REPLICATE WORLD SET: seed 18002 (different rule schedules and draws), same design.
- SLOW TRANSMISSION: eta 0.02, delta 0.015, 2000 generations, conditions USE, PLAIN, NONE, GENETIC, USE-NOSEL (seed 18003).
- TIME-STEP CHECK: dt 0.0625 (4x finer), seed 18001, 600 generations, conditions USE, NONE, GENETIC, USE-NOLOOP, compared with MAIN over the same generations.

## Measures and tests (as Test 14)
Born-knowing P (newborn's chance of making b* when a* is present, before any learning; chance 0.167), hunch strength S, P/S on the previous rule after a change, time for cumulative product to reach 0.5 ("time to first reward"; 60 if never), share of cells reaching it, lifetime biomass, clutter (mean |H| off the rule link). Pre-specified tests, paired Wilcoxon by lineage, Holm within family, on MAIN (replicate set reported the same way):
A. P over generations 200-299: USE vs NONE, PLAIN, GENETIC, SHUFFLED, USE-NOSEL, USE-NOLOOP; GENETIC vs NONE; GENETIC-NOLOOP vs NONE (8).
B. Time to first reward over 200-299: same 8 comparisons.
C. Whole-run lifetime biomass: USE vs NONE, SHUFFLED, GENETIC, PLAIN (4).
D. First rule change: fade time and rebuild time (Test 14 definitions, censored at 150), USE vs PLAIN and USE vs GENETIC.
F. Slope of S over generations 100-299 vs 0 for USE, PLAIN, GENETIC.

## Predictions (fixed now)
1. USE builds a born-knowing hunch: P(200-299) far above NONE and SHUFFLED; faster time to first reward.
2. It does not need 1000 generations: USE P > 0.9 within 100 generations (main); slower (>= 150 generations) in the slow set.
3. USE > PLAIN on P (use gating keeps the used link).
4. USE-NOSEL ~ USE (works without selection), both far above NONE.
5. GENETIC ~ USE in the stable phase; GENETIC carries at least as much clutter as USE.
6. SHUFFLED gives no benefit over NONE in lifetime biomass (equal or worse).
7. After the first change: USE fades slower than PLAIN; GENETIC fades slowest; GENETIC rebuilds at least as fast as USE.
8. USE-NOLOOP builds no hunch (P stays near 0.167): experience-driven inheritance needs the in-life loop. GENETIC-NOLOOP still builds one by selection (P >> NONE).
9. After the build-up, USE strength stops growing (slope ~ 0); GENETIC keeps rising.

## Honest-reporting notes
A pilot on separate seeds (99018; 4 lineages, 150 generations; USE, SHUFFLED, NONE, GENETIC) was run before this README to check the code and timing: USE P 0.70 at gen 25 and 0.96 at gen 50, GENETIC 0.76 / 0.89, NONE 0.167, SHUFFLED anywhere from ~0 to ~1 per lineage; clutter (mean |H| off the rule link) was already 0.4-0.5 in USE, much higher than in Test 14 (0.03), because continuous expression spreads credit. Predictions 1, 2 and 5 are therefore informed by the pilot. Parameters were set before the pilot and not changed. Lamarckian transmission is a rule of the model (marks are written from in-life experience), so USE "working" only shows the rule is coherent; the informative parts are the comparisons with selection, SHUFFLED, NOLOOP and the rule-change dynamics.
