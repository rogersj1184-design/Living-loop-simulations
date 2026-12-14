# Test 33 design - discovery world (DRAFT, not locked)

Credits: James Earl Rogers IV (author, idea); Nori (AI research partner), design, implementation, pilot.

**Status.** Draft design, exploratory pilot 1 and pilot 2 (Dec 14, 2026). Nothing is hashed or locked. No PLAN.md yet.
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
- Wind (pilot 2): the last 16 steps of every 50 are wind (cold season); each wind step costs 0.03 battery unless
  sheltered, and an unsheltered creature's temperature drifts toward 0 during wind. Pilot 1 used 8 wind steps, 0.015
  battery, no cold.
- Contents reset each generation.

## Primitives only (no action is labelled as tool use)
The 7 existing actions get physical meanings:
- **LOOK = hands.** Not carrying: pick up the portable object (rock, stick or nut) on the current tile, else the
  nearest one on an adjacent tile. Carrying: drop the carried object on the current tile if that tile can hold it.
- **Move = walk or push.** Into an empty tile: walk (creatures may stand on objects). Into a tile with a rock, stick
  or nut: push it one tile onward if that tile is free, and step into its place. If the object cannot be pushed
  (pilot 2), the creature steps onto it and stands on it instead of being blocked (pilot 1: blocked).
- **EAT** eats food on the current tile, including a cracked nut (+0.68 battery in pilot 2, twice the +0.34 of ordinary food; pilot 1 used +0.40).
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
- Pilot 2 discovery definition: a creature is a discoverer only if it makes >= 3 cracks in its life, or reproduces
  the same 3-action sequence ending in a crack at least twice. Creatures with 1-2 cracks that do not repeat a
  sequence are reported separately as accidental crackers.
- Neutral-trait control (pilot 2): an inert heritable trait with the same Gen 0 draw, two-parent inheritance,
  mutation and clipping as tinkering, which affects nothing. Trait changes are compared with it.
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

## Pilot 2 pre-PLAN fixes (Dec 14, 2026)
1. **Survival diagnosis.** In pilot 1 most deaths were battery deaths (1,388 battery vs 187 temperature of 2,400
   lives). Childhood overlap was not the cause: no_childhood survived about as badly, and turning off brain copying
   did not help. The cause was objects acting as walls. A creature that pushed a rock, stick or nut whose far side
   was blocked (most often a nut lying against the outer wall) was stopped but still paid the move cost. With
   objects, 21% of moves were blocked, against 0.3% with no objects; blocked attempts to push nuts were the largest
   group (about 1,000 in 3 generation-0 runs), and about 63% of those were nuts with the wall behind them. Removing
   all objects gave 32/32 survivors in generation 0. **Fix:** an object that cannot be pushed is stepped onto
   (stood on) rather than blocking. Generation-0 survival on the diagnostic seeds went from 15/32 to 32/32.
2. **Cracked nuts richer.** Cracked nut +0.68, twice ordinary food (+0.34).
3. **Discovery redefined** as repeated use (see Measures); accidental crackers reported separately.
4. **Windbreaks.** Wind lengthened to 16 of every 50 steps, drain 0.03, and a cold season: during wind, unsheltered
   creatures drift toward temperature 0. Stronger settings were tried but pushed survival below the 75% target
   (for example 24 wind steps: 0.69-0.77).
5. **Neutral-trait control** added, with 8 lineages per condition.
6. **Bug found and fixed: tinkering inheritance passed the socially raised level.** Offspring inherited from the
   parents' end-of-life tinkering, which includes contagion rises, not from their inherited baseline. This broke
   "only the inherited baseline passes genetically" and inflated tinkering across generations. Pilot 2 was first run
   with this bug (kept in pilot2_pre_baselinefix/), then rerun on the same seeds after the fix. The fixed rerun is
   the pilot 2 reported below.

## Exploratory pilot 2 (seeds 33101-33108, 8 lineages per condition, 15 generations, about 157 s wall)
Full output: pilot2/pilot2_summary.txt.

| condition | share reaching step 400 | creature cracks/gen | natural cracks/gen | creature piles/gen | cracked-nut share of food | any-crack share of lives | discoverers (lives) | accidental-only crackers (lives) | lineages with a discoverer |
|---|---|---|---|---|---|---|---|---|---|
| full | 0.886 | 2.94 | 0.63 | 0.65 | 0.010 | 0.267 | 9 / 960 | 247 | 5/8 |
| no_natural | 0.866 | 2.87 | 0.00 | 0.56 | 0.009 | 0.249 | 7 / 960 | 232 | 5/8 |
| no_obs | 0.897 | 2.91 | 0.68 | 0.72 | 0.010 | 0.260 | 6 / 960 | 244 | 5/8 |
| curiosity_0 | 0.890 | 2.88 | 0.58 | 0.64 | 0.010 | 0.260 | 6 / 960 | 244 | 4/8 |
| no_childhood | 0.949 | 2.05 | 0.87 | 0.52 | 0.011 | 0.220 | 4 / 960 | 207 | 4/8 |

Deaths in full: 851 survived, 109 battery, 0 temperature (of 960 lives).

First generation with a discoverer, per lineage: full 0 - - 1 2 10 2 -; no_natural 7 - 8 - 2 - 3 11;
no_obs 6 - - - 1 0 3 10; curiosity_0 - 4 - 13 - 14 2 -; no_childhood 0 - - - 1 - 8 12.
By the old "any creature crack" definition, the first crack is still in generation 0 in almost every lineage.

Trait means by generation (gen 0 -> gen 14):
| condition | neutral control | tinkering baseline | curiosity |
|---|---|---|---|
| full | 0.153 -> 0.108 | 0.178 -> 0.131 | 0.047 -> 0.020 |
| no_natural | 0.153 -> 0.120 | 0.178 -> 0.152 | 0.047 -> 0.022 |
| no_obs | 0.153 -> 0.096 | 0.178 -> 0.163 | 0.047 -> 0.028 |
| curiosity_0 | 0.153 -> 0.105 | 0.178 -> 0.140 | 0 |
| no_childhood | 0.153 -> 0.097 | 0.178 -> 0.144 | 0.047 -> 0.023 |

Mean log change gen 1 -> gen 14 per lineage, and lineages where the trait ended above the neutral control:
full tinkering -0.258 vs neutral -0.175 (4/8, p 0.64), curiosity -0.788 (2/8, p 0.11);
no_natural tinkering -0.209 vs -0.141 (2/8, p 0.46), curiosity -0.703 (1/8, p 0.023);
no_obs tinkering -0.187 vs -0.308 (3/8, p 0.84), curiosity -0.612 (3/8, p 0.25);
curiosity_0 tinkering -0.247 vs -0.197 (3/8, p 0.74);
no_childhood tinkering -0.166 vs -0.257 (4/8, p 0.46), curiosity -0.616 (2/8, p 0.20).

Before the inheritance fix (pilot2_pre_baselinefix), tinkering rose strongly: full 0.178 -> 0.613, curiosity_0
0.178 -> 0.700. That rise was the bug, not selection.

Ratchet (slope per generation): cracked food per step between -0.00004 and +0.00002; cracked share between -0.0005
and +0.0003; windbreak use between -0.0002 and +0.0004. Time to first creature crack: full -1.13, no_natural -2.81,
no_obs -3.64, curiosity_0 -5.06, no_childhood +3.48 steps/gen. Tinkering vs ratchet slope of cracked share:
Spearman -0.123 (mean) and -0.046 (max), n = 40 lineages, p 0.45 and 0.78.

Contagion (after the fix): full 212 successful refinements, 370 contagion events; after the first successful
refinement, on average 3.28 of the other 7 offspring had tinkering raised, span 85.7 steps, mean end-of-life rise
+0.019. no_natural 3.43 of 7, curiosity_0 3.31, no_childhood 3.21; no_obs none (no imitation).

Windbreaks: in full, sheltered 6.81 vs unsheltered wind hits 922 per generation, windbreak use 0.0073; creature
piles 0.65 per generation, natural piles 0.72. Other conditions 0.003-0.008 use.

Findings:
- **Survival fixed:** 86.6-94.9% of creature-lives reach step 400 (target >= 75%).
- **Discovery vs accident:** about a quarter of creature-lives crack at least one nut, but almost all of those crack
  only once or twice. Discoverers by the repeated-use rule are rare: 4-9 of 960 lives per condition, in 4-5 of 8
  lineages. Conditions differ little, and no condition stands out.
- **Cracked nuts are twice as rich but still give about 1% of food** (about 2.1-2.9 cracked eats vs 235-254 ordinary
  eats per generation), so discovery barely affects fitness or selection.
- **Tinkering rise was an artifact** of inheriting contagion-raised values. After the fix, tinkering drifts down
  like the neutral control; no evidence of selection for tinkering.
- **Curiosity still falls**, faster than the neutral control, clearly so only in no_natural (p 0.023). It is not
  selected upward anywhere.
- **Windbreaks are still ignored.** Even with stronger, longer, cold wind, piles are rare and creatures seldom stand
  near them. Likely reasons: nothing links shelter to reward except avoided costs, piles form mostly by accident,
  and creatures have no reason to stay beside one; survival is high without shelter.
- **No ratchet** in any efficiency measure.

## Caveats (pilot 2)
- 8 lineages per condition, exploratory, tuning done on pilot 1 seeds; not confirmatory.
- The repeated-sequence rule uses the last 3 actions, so identical short sequences can recur by chance.
- "Discoverer" counts are small, so condition comparisons are weak.
- The neutral trait drifts downward itself (log-space inheritance and clipping), so it is a drift baseline, not a
  flat line.

## Before writing a PLAN
- Make cracked nuts matter to fitness: fewer or poorer ordinary food, or nuts that are the main food, while keeping
  survival >= 75%. Otherwise discovery cannot be selected.
- Decide whether stepping onto unpushable objects is acceptable as a primitive (it changes pilot 1 physics).
- Windbreaks: consider a direct need (for example shelter required to survive the cold season) or drop piles from
  the primary measures.
- Keep the baseline-only tinkering inheritance and the neutral control.
