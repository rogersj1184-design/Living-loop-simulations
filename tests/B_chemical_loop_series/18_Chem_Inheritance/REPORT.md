# Test 18 - Use-it-or-lose-it chemical inheritance over 1200-2000 generations: report (real results, toy model)

**Question (mirrors Test 14).** Protocells carry heritable chemical marks H on regulatory links (epigenetic-style). In USE, a mark is strengthened when the link was used and paid off in that cell's life and fades otherwise, and daughters inherit the marks. Does such a "faint hunch" build, does it beat plain blending and plain selection, and what happens when the rule (which substrate/regulator pair pays off) changes midway?
**Setup.** 20 lineages per condition; main set (eta 0.08, delta 0.06) and a replicate world set, 1200 generations each; slow-transmission set (eta 0.02, delta 0.015) 2000 generations; first rule change at gen 300, later ones lineage-specific. Time-step check at dt 0.0625 (4x finer) on the main seed. Conditions: USE, PLAIN (constant-decay blend), GENETIC (selection + mutation only), NONE, SHUFFLED (inherits another lineage's marks), USE-NOSEL (random parents), USE-NOLOOP and GENETIC-NOLOOP (in-life regulation loop off). "Born-knowing P" = chance a newborn's first regulator choice is the paying one (chance 0.167). All numbers from results.md (main set, gens 200-299 unless stated).

## Scorecard vs the 9 pre-registered predictions
| # | prediction | result | verdict |
|---|---|---|---|
| 1 | USE builds a born-knowing hunch; faster first product | P 0.978 vs NONE 0.167, SHUFFLED 0.055; time to first product 11.4 vs 27.4 steps (Holm p < 0.0001); replicate 0.957 | confirmed |
| 2 | P > 0.9 within 100 gens (main); >= 150 gens in slow set | main: median 44 gens (19/20 lineages); slow: median 116 gens (19/20) | main confirmed; slow set faster than predicted (contradicted) |
| 3 | USE > PLAIN on P | 0.978 vs 0.742 (Holm p < 0.0001); replicate 0.957 vs 0.619 | confirmed |
| 4 | USE works without selection (USE-NOSEL ~ USE) | USE-NOSEL P 0.143 (below chance), first product 44.3 steps | **contradicted** |
| 5 | GENETIC ~ USE in stable phase; GENETIC at least as cluttered | P 0.946 vs 0.978 (Holm p 0.012; replicate 0.951 vs 0.957, p 0.20); clutter 1.04 vs 0.43 | confirmed (tiny gap) |
| 6 | SHUFFLED no better than NONE | lifetime product 0.58 vs 1.29; P 0.055 | confirmed (worse) |
| 7 | After the change: USE fades slower than PLAIN; GENETIC slowest; GENETIC rebuilds at least as fast as USE | median fade USE 75, PLAIN 93 gens (p 0.98); GENETIC 150 (censored; p 0.38 vs USE); rebuild USE 150 (censored) vs GENETIC 14 gens (p 0.054, Holm 0.11) | USE vs PLAIN **not supported**; GENETIC part confirmed in direction |
| 8 | USE-NOLOOP builds no hunch; GENETIC-NOLOOP does | USE-NOLOOP P 0.189; GENETIC-NOLOOP 0.973 | confirmed |
| 9 | USE strength plateaus; GENETIC keeps rising | slope of S per 100 gens: USE +0.063 (p 0.70), GENETIC +0.333 (Holm p 0.001) | confirmed (main); in the slow set USE is still rising (+0.50) |

## Plain verdicts
1. **A use-driven chemical hunch builds fast and makes newborns "born knowing"** (P 0.98 within ~44 generations), like Test 14 (USE 0.965 by gen ~50).
2. **But in chemistry it only works with selection.** Without selection (USE-NOSEL) P stayed at 0.14 and newborns were slower than NONE. In Test 14 USE-NOSEL matched USE (0.956). Likely reason (not tested separately): continuous chemistry spreads credit to many links (clutter 0.4-0.5 vs 0.03 in Test 14), so without selection the wrong marks are reinforced as often as the right one.
3. **It needs the in-life loop.** With the regulation loop off, USE built nothing (P 0.189) while plain selection still worked (GENETIC-NOLOOP 0.973). Same logic as the creatures: experience-driven inheritance needs experience.
4. **After the rule change, plain selection beats the hunch.** USE rarely rebuilt a strong new hunch within 150 generations (median censored at 150) and its later plateaus were only 0.30-0.48; GENETIC rebuilt in a median 14 gens and held 0.48-0.74. Whole-run lifetime product: GENETIC 4.21 > USE 3.17 > PLAIN 2.68 > NONE 1.23 (USE vs GENETIC Holm p 0.005). Slow set over gens 1000-1999: GENETIC P 0.58, PLAIN 0.46, USE 0.37. In Test 14 USE rebuilt in 16 gens and tied GENETIC over the run; here USE is clearly worse after changes.
5. **Use-it-or-lose-it did not make the old hunch fade slower than plain blending** (75 vs 93 gens, p 0.98); in Test 14 it did (32 vs 16, p 0.0002).
6. **Time-step check.** Stable phase unchanged at dt 0.0625 (USE P 0.978 vs 0.976; GENETIC 0.946 vs 0.943). After the change GENETIC moved noticeably (gens 300-599 P 0.542 vs 0.724; USE 0.226 vs 0.260). So post-change GENETIC numbers carry about +-0.2 time-step uncertainty; the direction (GENETIC > USE after changes) held at both time steps.

## Creature vs chemistry
| question | creatures (Test 14) | chemistry (Test 18) | match? |
|---|---|---|---|
| hunch builds, born knowing | yes, P 0.965 | yes, P 0.978 | yes |
| needs 1000 generations? | no (~50-100 gens) | no (~44 gens; 116 slow) | yes |
| USE beats PLAIN (stable) | yes (0.965 vs 0.814) | yes (0.978 vs 0.742) | yes |
| works without selection | yes (0.956) | no (0.143) | **no** |
| ties plain selection (stable) | yes | yes | yes |
| after rule change | USE fades slower than PLAIN, rebuilds in 16 gens | not slower; rarely rebuilds within 150 gens; selection far better | **no** |
| needs in-life loop | (implied) | yes, P 0.189 without it | yes |
**Overall: PARTLY.** The build-up matches; the claims that the hunch works without selection and adapts well to rule changes did not carry over to chemistry.

## Caveats
- Toy model; Lamarckian transmission is a rule here (marks are written from in-life experience), so USE "working" only shows the rule is coherent. One rule structure; eta/delta not swept beyond the two sets.
- Asexual protocells (Test 14 creatures had two parents).
- A pilot on separate seeds was seen before the pre-registration (disclosed in README); predictions 1, 2 and 5 are not independent of it.
- Rebuild and fade times are censored at 150 generations; medians of 150 mean "most lineages did not get there".

Files: README.md (pre-registration), results.md, analysis18.log, run18.log, stats files, raw18_*.npz, charts/ (timelines and rule-change plots for main, replicate, slow), code/ (sim18.py, analysis18.py, pilot18.py, jobs18.txt).
