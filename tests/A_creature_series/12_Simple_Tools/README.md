# Test 12 — Simple 2D tools (protocol, written BEFORE the main run)

Question: can creatures *discover* tool making and use through the learning loop, does it spread (by inheritance vs by watching), and does it change the village? Same 12×12 grid village as Test 09 (homeostasis-only objective, optional breeding, depleting food, layout change every 500 ticks, BODY+MIND inheritance, 12 founders, 3,000 ticks). **No social actions, no stealing.** Code: `code/village12.py`.

## World additions
* **Loose items** on empty tiles: STICK and STONE (8 of each at start of every layout; one new random item every 25 ticks while fewer than 16 lie around; creatures can drop items; a dead creature's carried item is dropped where it died).
* **FRUIT tiles** (4 per layout): impassable food, 10 bites each, regrow elsewhere after 20 ticks. **MOUND tiles** (3 per layout): walkable ground with buried food, 10 bites each, same regrowth. Both exist in *every* condition, including the no-tools baseline (there they can't be exploited).
* **Actions** (3 new, cost 0.008 energy each, illegal ones are masked like EAT-off-food already is): **PICKUP** (hands empty, item on this tile), **DROP** (carrying, tile free), **COMBINE** (carrying a stick/stone and an item lies on the same tile: both consumed, tool in hand; **stick + stone = REACH**, **stone + stone = DIGGER**, stick + stick does nothing). One item carried at a time (a tool counts as the item).
* **Benefit (physics only):** EAT while carrying REACH next to a FRUIT tile eats from it; EAT while carrying a DIGGER on a MOUND tile eats from it. Normal food is unchanged. Nothing tells a creature to pick up, combine, carry to a source or eat.

## How a creature can discover it (the loop)
* The one-step predictor (action + context → next battery …) now sees the new actions and object features (carried item, item underfoot, fruit adjacent, on a mound).
* **Value table:** a small tabular TD(λ) table over contexts (carried item × item underfoot × fruit adjacent × on mound × on food) × 10 actions, rewarded only by *energy gained* (homeostasis), α = 0.2, γ = 0.9, λ = 0.85 with a 15-step trace. It adds to the action score only in contexts where something tool-relevant is present (carrying, item underfoot, fruit adjacent, on a mound); in other contexts behaviour is exactly the old Test 09 rules. A creature carrying a tool heads for the nearest remembered source only if its own learned value for "eat with this tool" is positive (> 0.3). Nothing else guides it toward items or tools — they are found by wandering and noise.
* **No-loop** creatures (frozen after birth): the predictor, table and place memory are frozen; they run on what they inherited.
* **Transfer routes (both optional, both ablated):** (1) *inheritance* — the value table is part of the inheritable mind (child = mean of parents' tables, with the Test 09 mind seed); (2) *imitation* — an inherited, mutable dial (founders 0.03–0.97). When a creature makes a successful tool action (pickup, drop, combine, or a tool meal) every loop creature within 3 tiles replays that transition through its own table at α × its imitation dial.

## Calibration before the main run (documented because it changed the design)
A first draft rewarded the table with signed battery change and scored it in every context. In a 6-seed pilot (seeds 9501 + 47 i) the no-tools baseline fell from ~6.9 to ~3.2 mean population because the table dominated ordinary foraging (and fruit/mound clutter cost ~1 more). I changed to gains-only reward, TD(λ) traces and scoring only in tool-relevant contexts; the pilot then showed baseline behaviour intact and tool use appearing in loop villages. Nothing was tuned after that; the main run uses different seeds (6001 + 43 i).

## Conditions (15 villages each, same 15 seeds across conditions)
| code | tools | loop | imitation | table inherited |
|---|---|---|---|---|
| TOOL-LOOP | yes | closed | on | yes |
| TOOL-OPEN | yes | no-loop | on (inert, frozen) | yes |
| NOTOOL-LOOP | no loose items (baseline) | closed | – | – |
| TOOL-LOOP-NOIMIT | yes | closed | off | yes |
| TOOL-LOOP-NOINH | yes | closed | on | no (children start with an empty table) |
75 villages.

## Measures
* **Emergence:** share of villages with ≥ 1 tool made (COMBINE success), ≥ 1 tool meal (a creature eats via a tool), and sustained use (≥ 20 tool meals); **when** (tick of first tool made / first tool meal; cumulative share of villages by tick).
* **Spread:** per village, number of distinct creatures that ever ate with a tool, and fraction of the living who have; **origin** of each tool user at its first tool meal: *inherited* (its table already valued tool-eating, q0 > 0.2 at birth), *imitated* (it had replayed an observed tool meal before its first own), else *self-discovered*. Inheritance vs imitation is also read from the two ablations.
* **Effect on the village:** mean population, newborn survival to age 100, population last third ÷ first third; share of all meals taken with a tool.

## Pre-specified tests (unit = village; paired by seed, Wilcoxon; Fisher exact for shares; Holm within family; all else exploratory and labelled)
* **A — does having tools change the village:** TOOL-LOOP vs NOTOOL-LOOP on mean population, newborn survival, last/first-third; TOOL-LOOP vs TOOL-OPEN on mean population and newborn survival = 5 tests.
* **B — emergence needs the loop:** Fisher exact TOOL-LOOP vs TOOL-OPEN on share of villages with ≥ 1 tool meal; and on share with sustained use (≥ 20 tool meals) = 2 tests.
* **C — spread routes:** tool meals per living creature per 100 ticks, TOOL-LOOP vs TOOL-LOOP-NOIMIT and vs TOOL-LOOP-NOINH; mean population, same two contrasts = 4 tests.
* **D — selection on imitation:** mean imitation dial of the living at tick 3000 vs 0.5 in TOOL-LOOP (1 test).
* **Exploratory:** timing, origin shares, tool-meal energy share, who the users are, any other contrast.

## Limitations stated up front
Tool-relevant scoring rule, recipes, densities, TD settings and the "q0 > 0.2 = inherited" origin rule are my choices; ~8-creature villages, so counts of users are small; the baseline population is much more variable than Test 09's (obstacles + larger action set); imitation copies transitions, not intentions; I did not test other recipes or densities.
