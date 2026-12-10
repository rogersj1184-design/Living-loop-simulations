# Test 13 - START SMALL: the Slow World (PRE-REGISTRATION, written before the main run)

Question: in a slowly changing world, with only open-ended primitive actions, do creatures stumble into **farming** and **shelter**, how does it spread, and does inheritance (full snapshot or a faint hunch) speed it up across generations? Nothing says what farming or shelter is.

## World (12x12 grid village, Test 09/12 body + mind, homeostasis-only objective, optional breeding)
- Actions (10): move x4, rest, eat, look (as before) + **PICKUP** (1 item carried), **DROP**, **DIG** (empty tile -> tilled soil; settles back to plain ground after 150 ticks if unused).
- Objects: loose **SEEDs** and **BLOCKs**. A SEED dropped on tilled soil becomes a sprout; after 40 ticks it is a ripe **CROP** (4 bites, eat gives the normal food gain; on emptying, the soil stays tilled and a seed drops with p=0.5). Wild food bites drop a seed with p=0.15 (cap 12 seeds). Any other drop just leaves the item lying there.
- **Shelter** (never named to creatures): weather energy loss per tick is reduced by 15% per BLOCK lying in the 3x3 around the creature (cap 75%). Blocks start scattered at random (10, one new per 100 ticks up to 14), so some incidental cover exists everywhere; only creatures can move/stack them.
- **Slow change**: weather loss = 0.002 + 0.004 * season (season cycle 1000 ticks); natural food: 12 patches regrowing in place, stock 10 -> 8 and regrowth delay 10 -> 25 ticks over the 4000 ticks (x1..1.5 by season); one heat/cold/hazard tile moves every 100 ticks. **Rare shocks**: in each of the windows 1000-2000, 2000-3000, 3000-4000, with p=0.6, a 100-tick cold snap (weather loss x2, natural regrowth 3x slower). Same shocks in every condition for the same seed.
- 12 founders, up to 40 creatures, 4000 ticks, ~8 generations. No social/steal actions. No GIVE action: sharing is only possible because crops are public (a deliberate KISS omission; reported as a limitation).
- Learning stack = Test 12: predictor loop + tabular Q with TD(lambda=0.85), gains-only reward (now plus weather energy *saved* by cover), imitation dial (observers within 3 tiles replay seen pickup/drop/dig/crop-eat transitions). Q context = (held item, item here, tile state: plain/tilled/sprout/crop, covered). Founders start with zero Q. The Q only matters in situations that involve an object, tilled soil, crop, or cover.
- Extension found necessary in piloting: **delayed credit** - when a planter later eats a crop it planted itself, it credits the actions that planted it (a 40-tick delay is beyond TD traces). One condition turns this off.

## Conditions (12 villages each, same 12 seeds, paired)
| name | loop | actions | what newborns get |
|---|---|---|---|
| LOOP-FULL | yes | on | full snapshot: average of both parents' Q + predictor/map as in Test 09/12 |
| LOOP-HUNCH | yes | on | **faint hunch**: Q = 10% of parents' average Q, only for a random half of situations, + noise (sd 0.02); learning overrides it; it accumulates because parents' Q already contain their own hunch+learning. Predictor weights and map inherit as in Test 09 in all conditions. |
| LOOP-NOINH | yes | on | Q starts at zero (predictor/map still inherit; only the learned Q table is not passed on) |
| NOLOOP | no (Q frozen, zero) | on | nothing learned. **This is the chance baseline**: random pickup/drop/dig shows how much planting/stacking happens by accident. |
| LOOP-NOACT | yes | pick/drop/dig disabled | surplus/population baseline without the new actions (blocks still lie around) |
| LOOP-NODELAY | yes | on | like LOOP-FULL but without delayed credit |

## Definitions (fixed now)
- **Farming event** = a crop is eaten (a bite) by its planter or by the planter's kin (parent/child/sibling) - "planted, then harvested by planter or kin". **Farming emerges** in a village if >= 3 such bites; **sustained** if >= 10. Time = tick of the first such bite. Chance baseline = NOLOOP.
- **One feeds many**: crop bites produced (4 per ripened crop) vs bites eaten by the planter / kin / others; per planter, number of distinct non-self eaters; "feeder" = planter whose crops were eaten by >= 2 other creatures.
- **Shelter built** = a creature drops a BLOCK so that >= 3 blocks lie in its 3x3 (a cover cell). Also: share of creature-ticks with >= 2 blocks nearby and weather energy saved per creature per 100 ticks.
- **Origin of first farming/shelter act per creature**: inherited (its Q value for that act at birth > 0.2), imitated (it watched >= 1 such transition and wasn't inherited), else self-discovered.
- **By generation** (founders = 0, child = max(parent gens)+1): per generation, share of creatures that planted at least once, median age at first planting, and share that built cover; time-to-first-farming/shelter per village by the generation of the creature doing it.
- **Hunch strength** = mean |Q| over the non-zero cells of the Q table at birth, by generation (LOOP-HUNCH vs LOOP-FULL).
- Population: mean living population (ticks 0-4000, extinct = 0 after extinction), extinction share, newborn survival (>= 100 ticks), surplus = ripe crop bites standing + total bites produced minus eaten.

## Pre-specified tests (paired by seed, Wilcoxon signed-rank; Fisher exact for shares; Holm within each family)
- F1 (farming emergence, chance baseline): share of villages with farming (>=3) and sustained (>=10), LOOP-FULL vs NOLOOP, LOOP-HUNCH vs NOLOOP, LOOP-NOINH vs NOLOOP; also mean farming bites per 1000 creature-ticks (paired Wilcoxon). Holm over 3 comparisons for each measure.
- F2 (does inheritance speed it up): (a) share of generation>=2 creatures that planted at least once: LOOP-FULL vs LOOP-NOINH, LOOP-HUNCH vs LOOP-NOINH, LOOP-FULL vs LOOP-HUNCH; (b) median age at first planting among generation>=2 creatures that planted (paired by village where both exist). Holm over 3 for (a) and (b).
- F3 (does the hunch strengthen over generations): within LOOP-HUNCH, Spearman correlation of generation with hunch strength (pooled creatures) and of generation with planting-by-age-300 share; compared with LOOP-FULL.
- S1 (shelter): share of creature-ticks covered and energy saved per creature, LOOP-FULL vs NOLOOP and LOOP-FULL vs LOOP-NOACT (the latter is incidental cover only). Also cover cells built per creature-tick per condition. Holm over the 2.
- P1 (population): mean population LOOP-FULL vs LOOP-NOACT, vs LOOP-NOINH, vs NOLOOP, LOOP-HUNCH vs LOOP-FULL; extinction share. Holm over 5.
- D1 (delayed credit): LOOP-FULL vs LOOP-NODELAY farming bites per 1000 creature-ticks (single test).
- Everything else (feeders, origin classification, per-generation curves, timing, hunch curves) is EXPLORATORY and labelled so.

## Honest-reporting notes
Pilot tuning (before this README; all NOACT / LOOP-FULL pilots on separate seeds 9301+59i): fixed food regrowth (patches regrow in place), capped seeds, made tilled soil settle, gentled weather and the decline of food so the no-action baseline mostly survives, and removed natural-food total stop during shocks (it killed founders in the pilot). Pilot showed planting also happens by chance in NOLOOP, which is why NOLOOP is the main baseline. Main seeds 7001+53i are untouched by tuning. Code: code/village13.py, analysis: code/analysis13.py.
