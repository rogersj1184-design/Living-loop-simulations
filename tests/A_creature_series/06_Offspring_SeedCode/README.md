# 06 — Offspring and seed code (Test 06)

**Question (James).** Does *seed code* passed to offspring **transfer** functionality, and does it **improve** functionality across generations?

Status: protocol written BEFORE the final run (see RESULTS.md for outcomes). Code: `code/offspring.py` (reuses the frozen test-05 creature/world in `code/living_loop.py`, `code/self_model.py`).

## What a seed is
Everything a parent hands down, taken at the end of its life:
- the **predictor weights** (W1, b1, W2, b2, plus which hidden units survived pruning),
- the **drive/value dials** (curiosity, caution, sociability; all creatures start as "Scout" 0.90 / 0.20 / 0.25),
- a **lossy place memory** (the parent's known-tiles map; each remembered cell survives with p = 0.8 — the "compression").

Two parents → child seed = **average** of the two parents' seeds (hidden units kept by only one parent are copied from that parent; the child keeps the union of surviving units), then **Gaussian mutation** with sd = 7% of each array's RMS scale (dials: sd 0.07, clipped to 0.02–0.98). Place memory merge: agreeing cells kept, a cell known to only one parent taken, conflicts resolved at random.

After birth, inherited drives/values are **low-plasticity** (the dials are fixed for life). Predictor and place memory have a **critical period**: learning rate 0.08 for the first 12% of life (36 of 300 steps), then the normal post-womb rate 0.02 (rates from the existing code).

## Conditions (all Scout)
| | Name | Rule |
|---|---|---|
| A | Seeded | merged 2-parent seed + mutation + critical period |
| B | Blank | random predictor init, no inheritance (default Scout dials, empty map), same learning incl. critical period |
| C | Clone | exact copy of the best parent's seed, no mutation, **no** critical-period boost (normal rate) |
| D | Seeded-open-loop | seed exactly as A, but **no learning after birth**: predictor frozen (rate 0), no sleep replay, place memory and visit counts not updated (the creature uses the inherited map plus what it sees this step) |
| E | *exploratory extra* | as A but **without** the place memory — to separate "map handed down" from "brain handed down". Not one of the pre-specified tests. |

## Design
- **Generation 0 = founders** (8 creatures per lineage; same for every condition within a lineage). They are grown from one shared ancestor network (so averaging two parents' weights is meaningful), get the existing womb (180 steps, overbuild→prune), then one life in the lineage world. The top 2 become the parents of **generation 1**. Offspring skip the womb (they are born straight into the world, so what they know is what the seed gave them).
- **Generations 1–8**, **8 creatures per generation**. Parents = top 2 of the previous generation by score = 10·survived + food eaten + life-steps/episode length.
- **World:** each lineage has its own fixed 12×12 layout (food tiles, 4 heat, 4 cold, 6 hazards, a companion camp), the same layout for every creature in every condition of that lineage, so a handed-down map is meaningful. Mild external shoves (2%/step, as in test 05). **World shift at the start of generation 5:** all food tiles and all hazard tiles are relocated (same new layout for all conditions in a lineage).
- **15 independent lineages** (seeds 101, 114, …, 283) per condition → 15 × 5 conditions × 8 generations × 8 creatures = 4,800 offspring + 120 founders.

### Deliberate departures from test 05 (stated up front)
- **Episode = 300 life steps** (test 05: 800), no in-life relocation or body-degradation, so one life is short and a lineage map stays valid within a layout. Compute: ~1.5M creature-steps on 8 cores, a few minutes. Test 05 was ~0.18M steps (but with 12 designs and no generations); this test has far more creatures, so it is larger in CPU and still small in wall-clock.
- **Food tiles = 2** (test 05: 3). In a pilot on *different* lineage seeds (9001+17k), 3 food tiles put blank survival at ~91–97% (a ceiling) and 1–2 tiles put it at ~45–80%; I chose 2 to leave headroom. This was set from blank/seeded pilot data only, not from the final seeds.
- **Self-model off** for Test 06 (it is not part of the seed, and it would be un-inherited, un-frozen learning in condition D). Feelings stay on.
- Foods never deplete in this simulator (as in earlier tests): once a creature finds food it can camp on it. So survival ≈ "find food before the battery runs out and don't die on hazards", and time-to-competence is the sharper measure.

## Metrics
- **Survival** = alive at end of the 300-step episode.
- **Food** = successful EAT count.
- **Time-to-competence (TTC)** = life step of the 3rd successful food find; **capped at 300** if never reached (so dead/unlucky creatures count as 300). Also reported: fraction competent.
- **Trait diversity** per generation: SD of the three drive dials across the 8 newborns, and mean pairwise RMS distance between newborns' predictor weights.

## Statistics
Unit of replication = the **lineage** (n = 15). Creatures in one lineage share a world and ancestors, so I test on per-lineage means, not on 120 pooled creatures.
- Between-condition (A vs B, A vs C, A vs D): Mann–Whitney U on per-lineage means (conservative, unpaired). A paired Wilcoxon signed-rank (same founders and same world in each lineage) is reported as a sensitivity check.
- Within A (gen 4 vs gen 1; offspring vs parents): paired Wilcoxon signed-rank on per-lineage values.
- Creature-level Fisher exact on survival counts is shown as descriptive only (it treats creatures as independent, which they are not).
- **Holm correction across the 12 pre-specified tests** (survival and TTC for each):
  - TRANSFER: A vs B, generations 1–2 pooled (2 tests)
  - IMPROVEMENT: A gen 4 vs gen 1 (2); A offspring (gens 1–4) vs their parents, i.e. the top-2 of the previous generation (2); A vs C at generations 5–6, after the shift (2)
  - A vs D: gens 1–4 and gens 5–6 (4)
- Condition E and all other cuts are exploratory (uncorrected, labelled as such).

## Files
`code/` (frozen code) · `raw_results.json` (every creature) · `analysis.py` · `stats.json` · `RESULTS.md` · `chart_main.png` (survival + TTC by generation, shift marked) · `chart_lineage.png` (drive drift and diversity)

Rerun: `python code/offspring.py --food 2 && python analysis.py`
