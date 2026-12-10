# Test 19 - Slow world: protective chemistry (shelter analogue) and food-regenerating chemistry (farming analogue): report (real results, toy model)

**Question (mirrors Test 13, plus the giving question of Test 10).** In a slowly worsening world with rare shocks, do protocells evolve a private shield s ("shelter") or a secreted public enzyme q that regenerates food for everyone ("farming")? Both start at exactly 0 and appear only by mutation. Does inheritance (FULL), a faint 10% inheritance (HUNCH) or none (NOINH) matter, and does the loop matter (NOLOOP)? NOACT = cannot make either.
**Setup.** 3 world draws x 15 villages x 5 conditions, 2000 time units, v2 population model (see README addendum: a body-trait flaw found in Test 20 was fixed before this run). Time-step check at dt 0.0125 (4x finer) on 5 villages. Numbers from results.md.

## Scorecard vs predictions
| # | prediction | result | verdict |
|---|---|---|---|
| 1 | shield emerges above the mutation-only baseline with FULL inheritance; more without a loop | s at end FULL 0.378 (45/45 villages > 0.05) vs NOINH 0.0013 (0/45), Holm p < 1e-12; NOLOOP 0.401 vs FULL 0.378 (Holm p 0.14) | first part confirmed; "more without loop" not supported (same direction, not significant) |
| 2 | public enzyme does not rise above baseline; > 90% of its benefit goes to others | q never > 0.05 in any of 225 villages; FULL 0.0087 vs NOINH 0.0012 (significant but tiny drift); 98.9% of benefit goes to other cells | confirmed in substance |
| 3 | faint hunch too weak: HUNCH ~ NOINH, far below FULL | s 0.0014 vs 0.0013 (Holm p 0.11) vs FULL 0.378 | confirmed |
| 4 | shelter helps the village a little (FULL >= NOACT) | mean population 113.5 vs 114.3 (p 0.28); shock survival 0.436 vs 0.503 (FULL worse, Holm p 1e-7) | **contradicted**: selected, but no village benefit and deeper shock dips |
| 5 | loop beats no loop on population | FULL 113.5 vs NOLOOP 105.9 (Holm p 9e-5) | confirmed |
No village went extinct in any condition (0/225).

## Plain verdicts
1. **Private protection evolves, but only when it is inherited.** With full inheritance, every village evolved a strong shield (s ~0.38). With 10% or no inheritance it never appeared (s ~0.001).
2. **Public "farming" chemistry never evolved.** Almost all (98.9%) of the enzyme's benefit went to other cells, so producers paid the cost and others ate the gain.
3. **The shield helped each cell but not the village.** Population was unchanged and dips during shocks were deeper with the shield (0.44 vs 0.50 of pre-shock size): a selfish trait, not a village benefit.
4. **The loop still mattered for population** (114 vs 106).
5. **Time-step check:** at dt 0.0125, s at end changed by at most 0.06 (FULL 0.434 vs 0.377) and mean population by at most 10 cells (FULL 118 vs 108; others within 6). The direction of every result held.

## Creature vs chemistry
| question | creatures (Test 13) | chemistry (Test 19) | match? |
|---|---|---|---|
| does shelter emerge beyond chance? | no; cover was built, but not more than by the no-learning baseline | yes, strongly, with full inheritance (0.38 vs 0.001) | **no** |
| does inheritance speed it up? | no; full inheritance suppressed planting (0.02 vs 0.15) | yes, inheritance was required; faint (10%) inheritance did nothing | **no** |
| public good / who benefits | 76-83% of crop bites eaten by others | 98.9% of enzyme benefit to others; never evolved | yes (benefit goes to others) |
| does the new behaviour raise population? | no (11.6 vs NOACT 12.3) | no (113.5 vs 114.3) | yes |
| loop beats no loop | yes (11.6 vs 8.8) | yes (113.5 vs 105.9) | yes |
**Overall: PARTLY.** The public-good and population results match. Unlike the creatures, a private protective trait clearly evolved, and it needed inheritance.

## Caveats
- Toy model. A shield is a simple heritable number with a guaranteed private benefit, unlike shelter in Test 13 that had to be built by chance actions. So "emergence" here is natural selection on a cost/benefit trait, not discovery. That is a key difference from Test 13 and likely explains the mismatch.
- The well-mixed reactor makes the public enzyme a pure public good; with spatial structure it could evolve.
- A v2 smoke run on a separate draw was seen before the main run (README addendum); predictions 1-3 were informed by an earlier v1 smoke test.

Files: README.md (pre-registration + addendum), results.md, stats19.json, analysis19.log, raw19_d0-2.npz, raw19_fine.npz, charts/19_emergence.png, code/ (popcore.py v2, runpop.py, popstats.py, analysis19.py), v1_flawed/ (unanalysed v1 draws + v1 core).
