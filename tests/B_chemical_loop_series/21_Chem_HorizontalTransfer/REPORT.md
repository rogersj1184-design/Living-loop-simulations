# Test 21 - Social-learning analogue: does a useful new enzyme spread by inheritance, horizontal transfer, or both? Report (real results, toy model)

**Question (mirrors Test 12 tool spread and the imitation results of Test 13).** Allele X lets a cell eat a second food S2, at a 3% cost. It arises only by rare mutation. At t ~500 the main food drops to 15% and S2 appears. X can pass vertically (parent to daughter) and/or horizontally (neighbour to neighbour at rate h x carrier share: the "watching others" analogue).
**Setup.** 3 world draws x 15 villages x 7 conditions, 1500 time units, v2 population model. Time-step check at dt 0.0125 on 5 villages. Numbers from results.md.

## Scorecard vs predictions
| # | prediction | result | verdict |
|---|---|---|---|
| 1 | high-rate transfer keeps the costly, useless X common before the switch (> 50%); VERT purges it (< 5%) | carriers at t 400-450: BOTH-h0.3 0.99, HGT-h0.3 0.62; VERT 0.011 | confirmed |
| 2 | after the switch X spreads fastest with BOTH, then VERT; HGT-only at h 0.03 slowly or not at all | mean time to 50% carriers: BOTH-h0.03 113 vs VERT 340 (Holm p 0.002); HGT-h0.03 never (0/45 villages) | confirmed |
| 3 | NEITHER: X never common; villages extinct or a remnant | 0/45 reached 50%; population fell to a remnant of ~22 cells (0/45 extinct) | confirmed (remnant, no extinctions) |
| 4 | without the loop spread is similar but population lower | spread similar (44/45 reached 50%); post-switch population HIGHER without the loop: 150.2 vs 141.6 (Holm p 0.002) | spread confirmed; population **contradicted** |
| 5 | conditions with X already common at the switch dip least | population dip (min after / before): BOTH-h0.3 0.97, HGT-h0.3 0.98 vs BOTH-h0.03 0.80, VERT 0.34, HGT-h0.03 0.10, NEITHER 0.10 | confirmed |

## Plain verdicts
1. **Inheritance plus some horizontal transfer works best.** With both routes at a low rate, the new enzyme reached half the cells about 3x faster than inheritance alone (113 vs 340 time units), and the population dip was much smaller (0.80 vs 0.34).
2. **Horizontal transfer alone fails at a low rate.** At h 0.03 it never spread (0/45 villages), because carriers' daughters lose it. At h 0.3 it holds X at ~62% even when X is useless. Spread by transfer is not tied to benefit.
3. **A useless, costly habit kept by transfer paid off when the world changed.** Villages that carried X before it was needed barely dipped (0.97-0.98).
4. **Without the innovation** (NEITHER, or HGT at a low rate) villages shrank to ~22 cells from ~150 but did not die out in 1000 time units.
5. **The loop did not help here.** Villages without the loop had slightly more cells after the switch (150 vs 142).
6. **Time-step check:** robust for the clear-cut conditions (h 0.3, HGT-h0.03, NEITHER: carriers, timing and dips within ~0.05). For the low-rate h 0.03 conditions the 5-village check differed a lot (BOTH-NOLOOP carriers before the switch 0.56 vs 0.20; BOTH-h0.03 median t50 450 vs 0). Pre-switch carrier share at h 0.03 depends on when X happens to arise by mutation, so 5 villages are too few to separate a time-step effect from chance. Treat the h 0.03 numbers as +-0.3 on carrier share.

## Creature vs chemistry
| question | creatures (Tests 12-13) | chemistry (Test 21) | match? |
|---|---|---|---|
| innovation spreads by inheritance and by copying others | yes: tool users' knowledge inherited 64, imitated 20, self-discovered 23 (Test 12); imitation the biggest route for crop eating (Test 13) | yes: the fastest spread used both routes; transfer alone needed a high rate | yes |
| does the innovation change the village? | no (tools: population 7.3 vs 6.5, Holm p 0.99) | yes, hugely: ~150 cells with it vs ~22 without | **no** (world built so the innovation is essential) |
| loop matters | yes (tools: loop 7.3 vs open 1.3) | no (open 150 vs loop 142) | **no** |
**Overall: PARTLY.** The way the innovation spreads matches: inheritance plus copying. The village effect and the loop effect do not match.

## Caveats
- Toy model. The world was built so that X is essential after the switch, so the population effect is by construction. The informative parts are the spread routes and timing.
- Horizontal transfer is a fixed-rate rule, not learned imitation.
- The h 0.03 conditions were added after a smoke test showed h 0.3 fixed X before the switch (README); that smoke and a v2 smoke were seen before the main run.

Files: README.md (pre-registration + addendum), results.md, stats21.json, analysis21.log, raw21_d0-2.npz, raw21_fine.npz, charts/21_spread.png, code/ (popcore.py v2, runpop.py, popstats.py, analysis21.py).
