# Test 33 design - discovery world (DRAFT, not locked)

Credits: James Earl Rogers IV (author, idea); Nori (AI research partner), design, implementation, pilot.

**Status.** Draft design and one exploratory pilot (Dec 14, 2026). Nothing is hashed or locked. No PLAN.md yet.
James's idea (Dec 14, 2026): give creatures the ability and resources to manipulate their surroundings, never teach
or reward any specific use, and see whether they discover tool use or building on their own. Additions from James the
same day: a childhood phase, copy-then-refine imitation, a heritable tinkering trait, and tinkering that is socially
contagious.

## Question
When creatures can pick up, carry, drop and push objects, and some combinations of objects have hidden benefits,
do they discover those combinations on their own? Do natural accidents, watching others, curiosity, childhood and
tinkering change whether discoveries happen, spread and persist?

## World
- Shared 12x12 grid (10x10 interior), 8 offspring per generation, 400 life steps per generation. core_plus_three
  brains (brain B, TDLinear) started from B_1, built on the Test 30b/31 code copied unchanged into code/.
- Ordinary food: 10 permanent food tiles (as in the base world). Uncracked nuts: 8, shown as hazard-like tiles and
  inedible. 6 rocks, 14 sticks, 12 slope tiles, 2 heat and 2 cold tiles.
- Wind: the last 8 steps of every 50 are wind; each wind step costs 0.015 battery unless sheltered.
- Contents reset each generation.

## Primitives only (no action is labelled as tool use)
The 7 existing actions get physical meanings:
- **LOOK = hands.** Not carrying: pick up the portable object (rock, stick or nut) on the current tile, else the
  nearest one on an adjacent tile. Carrying: drop the carried object on the current tile if that tile can hold it.
- **Move = walk or push.** Into an empty tile: walk (creatures may stand on objects). Into a tile with a rock, stick
  or nut: push it one tile onward if that tile is free, and step into its place.
- **EAT** eats food on the current tile, including a cracked nut (+0.40 battery, vs +0.34 for ordinary food).
- **REST** rests.
- Carry limit 1.

## Hidden combination physics (never shown as rules)
1. **Rock + nut.** A rock dropped on or pushed onto an uncracked nut cracks it into food.
2. **Stick pile.** A tile with 3 or more sticks is a windbreak: creatures on or next to it lose no battery in wind.
3. **Nut on sticks (my choice, logged here).** An uncracked nut dropped on or pushed onto a tile with 2 or more
   sticks cracks open the same way as with a rock.

## Natural accidental events
- Rock slip: a rock on a slope slips one tile downhill with probability 0.02 per step, and cracks a nut if one is
  there. At world creation up to 2 rocks are placed on slopes with a nut just downhill, so demonstrations can occur.
- Wind: during wind, a loose stick is blown one tile downwind with probability 0.08 per wind step, and may add to a
  pile.
- Natural events enter the same witnessed-event list as creature actions, so they can be observed and imitated.

## Observational learning (generic)
- An object movement or drop (by nature or a creature) is a witnessed event. If a creature eats within 10 steps
  next to where it happened, each other offspring within 3 tiles witnesses it.
- A witness imitates with probability 0.5: it replays the last 3 actions of the actor (for nature, the direction of
  the motion). Nothing refers to rocks, nuts or sticks.
- **Copy then refine.** A copied sequence is mutated with the creature's own tinkering probability (one action
  replaced at random). The battery change from the start of the replay to 10 steps after it ends is its payoff. If it
  beats the creature's stored routines, it is kept (top 3). A creature sometimes (0.02 per step) replays its best
  kept routine.

## Childhood (James's addition)
- In generations after 0, the previous generation's adults stay alive for the first 25% of life (100 steps), then
  leave. Each offspring's childhood parent is its first genetic parent.
- During childhood, a child farther than 1 tile from its parent moves toward it on half of its moves.
- During childhood, imitation probability is 0.8 when the witnessed actor is the child's own parent, 0.25 when it is
  another adult, and 0.5 otherwise. After childhood, anyone observed is imitated at 0.5.

## Curiosity (heritable)
- Intrinsic reward = curiosity x min(3 x forward-model prediction error, 1), added to the TD reward.
- Gen 0: log-uniform between 0.001 and 0.30. Offspring: two genetic parents, child log-value uniform between the
  parents' log-values + N(0, 0.10), clipped to [0.0003, 1.0]. Same scheme as the Test 32 learning rate.

## Tinkering (heritable, separate from curiosity; James's addition)
- Per-creature probability of mutating a copied sequence instead of copying it faithfully.
- Gen 0: log-uniform between 0.01 and 0.60. Offspring: two genetic parents, same scheme, clipped to [0.001, 0.95].
- **Social contagion (James's addition).** Each creature starts life at its inherited baseline. When a creature's
  mutated copy is followed by a battery gain (payoff > 0), each other offspring within 3 tiles raises its current
  tinkering by 0.05, capped at baseline + 0.30. Only the baseline is inherited.
- Every contagion event is logged as source -> target with time, so who-inspired-whom trees can be built.

## Transmission across generations
- Brains: social copying. Each offspring copies the end-of-life brain of one of the top 2 adults by food energy
  gained, blended toward B_1 with alpha 0.75, plus copying noise SD 0.05 (as Test 32).
- Genetic parents for curiosity and tinkering: two adults drawn proportional to food energy gained + 0.01, the
  second distinct from the first if possible.

## Conditions
| condition | natural events | observational learning | curiosity | childhood |
|---|---|---|---|---|
| full | yes | yes | heritable | yes |
| no_natural | no | yes | heritable | yes |
| no_obs | yes | no | heritable | yes |
| curiosity_0 | yes | yes | fixed at 0 | yes |
| no_childhood | yes | yes | heritable | no |

## Measures
- First generation of discovery for each combination (creature-made crack; creature-made stick pile).
- Share of food eaten that came from cracked nuts.
- Spread across individuals: share of creature-lives that made a crack or pile; most distinct crack-makers in one
  generation.
- Persistence: share of generations after the first discovery in which creature-made cracks happen again.
- Curiosity and tinkering trajectories across generations.
- Whether discoveries follow witnessing: creature cracks within 30 steps after the cracker witnessed a
  gain-followed event.
- Ratchet: slope across generations of cracked-nut food per creature-step, time to first creature crack in a
  generation, windbreak use (sheltered share of wind exposure), and cracked-nut food share.
- Tinkering vs ratchet: lineage mean and max tinkering vs lineage ratchet slope.
- Contagion: successful refinements, creatures reached after the first one, time span, end-of-life rise.
- Survival.

## Claim boundary
Behaviour and social dynamics only: what gets discovered, copied and kept. Not understanding or consciousness.

## Exploratory pilot (seeds 33001-33004, 4 lineages per condition, 15 generations, 64.0 s wall)
Full output: pilot/pilot_summary.txt.

| condition | survivors of 8 | creature cracks/gen | natural cracks/gen | creature piles/gen | cracked-nut share of food | crack-maker share | persistence |
|---|---|---|---|---|---|---|---|
| full | 2.92 | 2.33 | 0.63 | 0.47 | 0.013 | 0.202 | 0.91 |
| no_natural | 2.88 | 1.78 | 0.00 | 0.28 | 0.008 | 0.183 | 0.87 |
| no_obs | 2.80 | 2.00 | 0.67 | 0.22 | 0.012 | 0.183 | 0.86 |
| curiosity_0 | 2.33 | 2.23 | 0.72 | 0.28 | 0.013 | 0.188 | 0.87 |
| no_childhood | 2.82 | 1.22 | 1.05 | 0.17 | 0.016 | 0.140 | 0.67 |

First generation with a creature-made crack, per lineage: full 1 0 1 0; no_natural 0 0 2 0; no_obs 0 1 0 0;
curiosity_0 1 0 1 0; no_childhood 1 0 1 0. Stick piles came later and not in every lineage (no_natural one lineage
never; no_obs up to generation 11; no_childhood up to generation 13).

Findings:
- **Cracking was discovered in every condition, usually in generation 0 or 1.** Both crack routes occurred:
  rock-on-nut and nut-on-sticks. Because first cracks come almost immediately, many are probably accidental pushes,
  not learned skill. Cracked nuts gave only about 1% of food eaten.
- **Stick piles** were rarer (creature piles 0.17-0.47 per generation), and windbreak use was very low: sheltered
  share of wind exposure about 0.006 across the pilot.
- **Removing natural events** lowered creature cracks (1.78 vs 2.33 per generation) and cracked share (0.008 vs
  0.013). **Removing observational learning** changed little (2.00 cracks/gen). **No childhood** had fewer creature
  cracks (1.22) and lower persistence (0.67 vs 0.91). With 4 lineages per condition these differences are not
  established.
- **Discoveries after witnessing:** 32% of creature cracks in full happened within 30 steps after the cracker
  witnessed a gain-followed event; 24% no_natural, 25% curiosity_0, 21% no_childhood, 0% no_obs (no witnessing
  recorded there by definition).
- **Curiosity was selected downward.** Mean curiosity fell from 0.067 at generation 0 to about 0.013-0.022 by
  generation 14 in every condition where it could evolve.
- **Tinkering rose** in conditions with imitation: full 0.185 -> 0.441, curiosity_0 0.185 -> 0.438, no_childhood
  0.185 -> 0.410, no_natural 0.185 -> 0.293; no_obs stayed about 0.14. Within-creature correlation of tinkering with
  food gained was near zero (-0.04 to +0.10), so the cause of the rise is not established.
- **Ratchet:** slopes were near zero for cracked food per step and cracked share in all conditions. Time to first
  creature crack fell across generations in full (-7.37 steps/gen), no_natural (-6.78), no_obs (-3.47) and
  curiosity_0 (-9.68), and rose in no_childhood (+3.70). Generations with no crack are counted as 400, so survival
  and crack frequency both affect this measure.
- **Tinkering vs ratchet:** Spearman +0.235 (mean tinkering) and +0.230 (max tinkering), p about 0.32, n = 20
  lineages pooled over conditions. No clear relationship.
- **Contagion:** in full, 142 successful refinements and 241 contagion events; after the first successful refinement
  in a lineage-generation, on average 3.68 of the other 7 offspring had their tinkering raised, over a span of
  70.7 steps. no_childhood: 2.35 of 7, span 46.7. no_obs: no imitations, so no refinements.
- **Survival is poor:** about 2.3-2.9 of 8 survive to step 400. Deaths over all conditions: 1,388 battery, 187
  temperature, 825 survived, of 2,400 creature-lives.

## Degenerate issues and design problems found in the pilot
1. Ordinary food was first removed when eaten; creatures then starved (remembered food locations went stale). Now
   ordinary food is permanent, as in the base world.
2. Pick-up only worked when standing on an object, which almost never happened. Now LOOK also picks up from an
   adjacent tile.
3. Uncracked nuts first looked like food, drawing creatures to inedible tiles. Now they look different.
4. Natural rock slips almost never cracked nuts, because the slip required the tile below to be free. Fixed, and
   rock-above-nut pairs are seeded on slopes.
5. Survival is still low (about 3 of 8). Copied brains across generations may contribute; not yet diagnosed.
6. Cracking happens so early that "discovery" cannot be separated from accidental pushing. A discovery criterion
   should require repeated, deliberate use (for example the same creature cracking several nuts).

## Before writing a PLAN
- Diagnose and fix survival (target most creatures reaching step 400), so discovery is not cut short by death.
- Define discovery as repeated use by an individual, and separate accidental from repeated cracks.
- Make windbreaks matter more or measure them differently; current use is near zero.
- Check why tinkering rises while its correlation with food is near zero (drift from two-parent inheritance vs
  selection), with more lineages.
- Decide whether brains should be transmitted by social copying only, or add an inheritance comparison.
- Consider capacity_control as a second architecture.
