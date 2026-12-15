# Test 33 design - discovery world (DRAFT, not locked)

Credits: James Earl Rogers IV (author, idea); Nori (AI research partner), design, implementation, pilot.

**Status.** Draft design, exploratory pilots 1, 2 and 3 (Dec 14, 2026). Nothing is hashed or locked. No PLAN.md yet.
The sections below describe the current rules (pilot 3). Changes from earlier pilots are marked.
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
- Ordinary food: 10 permanent food tiles (as in the base world). Uncracked nuts: 24 (pilot 3; pilots 1-2: 8), shown
  as hazard-like tiles and inedible. 6 rocks, 24 sticks (pilot 3; pilots 1-2: 14), 12 slope tiles, 2 heat and 2 cold
  tiles.
- Wind: the last 16 steps of every 50 are wind; each wind step costs 0.03 battery unless sheltered. Pilot 1 used
  8 wind steps and 0.015 battery.
- Cold snaps (pilot 3): every wind period is a cold snap. During a snap, an unsheltered creature loses 0.008
  temperature per wind step and its temperature drifts toward 0 (drift rate 0.08 per step); temperature at or below
  0.05 is death. Sheltered creatures are protected from both. (Pilot 2 had the drift but no temperature loss per step.)
- Lean seasons (pilot 3): the last 25 steps of every 100 are lean (4 lean phases per life, 25% of steps). In a lean
  phase every ordinary food tile is still edible but gives only +0.02 battery (rich phase +0.34), and uncracked nuts
  regrow faster (every 10 steps instead of 40), up to 24. Lean food tiles look the same as rich ones.
- Contents reset each generation.

## Primitives only (no action is labelled as tool use)
The 7 existing actions get physical meanings:
- **LOOK = hands.** Not carrying: pick up the portable object (rock, stick or nut) on the current tile, else the
  nearest one on an adjacent tile. Carrying: drop the carried object on the current tile if that tile can hold it.
- **Move = walk or push.** Into an empty tile: walk (creatures may stand on objects). Into a tile with a rock, stick
  or nut: push it one tile onward if that tile is free, and step into its place. If the object cannot be pushed
  (pilot 2), the creature steps onto it and stands on it instead of being blocked (pilot 1: blocked).
- **EAT** eats food on the current tile, including a cracked nut (+0.68 battery; pilot 2 onward, twice the +0.34 of ordinary food in rich phases and 34 times
  the +0.02 of ordinary food in lean phases; pilot 1 used +0.40).
- **REST** rests.
- Carry limit 1.

## Hidden combination physics (never shown as rules)
1. **Rock + nut.** A rock dropped on or pushed onto an uncracked nut cracks it into food.
2. **Stick pile.** A tile with 3 or more sticks is a windbreak: creatures within 4 tiles (Manhattan distance) of it
   lose no battery and no temperature in wind and cold snaps (pilot 3; pilots 1-2: on or next to it, distance 1).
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
- Strict discoverer (pilot 3): a creature that makes >= 5 cracks in its life.
- Lean vs rich food (pilot 3): share of food value from cracked nuts during lean phases and during rich phases.
- Reproduction (pilot 3): offspring slots = number of times a creature is drawn as a genetic parent of the next
  generation; tinkerers (baseline above the lineage-generation median) vs non-tinkerers.
- Shelter control (pilot 3): the same seeds rerun with stick piles giving no shelter, to test whether shelter
  raises survival.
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


## Pilot 3: lean seasons and cold snaps (Dec 14, 2026, exploratory, not locked)
Goal: make discovery matter to fitness. Pilot 2 left cracked nuts at about 1% of food and windbreaks almost unused,
so neither cracking nor building was selected. Kept from pilot 2: stepping onto unpushable objects, baseline-only
tinkering inheritance, the neutral control, the five conditions.

### Interrupted start
The first pilot 3 attempt was interrupted. It left modified code (lean seasons, cold-snap switch, shelter radius,
per-phase food counters, parent ids) in a non-git working copy, plus tuning scripts and outputs in /workspace/t33-p2
(tuning seeds 33151-33156). That work was reused: code copied into this repo, tuning files kept in pilot3/tuning/.
Its tuning had found a lean setting where cracked nuts give 15-18% of food value in lean phases, but its cold
settings barely killed by temperature, and its shelter comparison (creatures sheltered more vs less) was confounded:
creatures that die early have fewer chances to be sheltered.

### Tuning (fresh seeds 33161-33168, not 33001-33004 or 33101+)
- Lean seasons: kept the interrupted attempt's setting (all 10 ordinary food tiles edible but worth +0.02 in lean
  phases, 24 nuts, lean = last 25 of every 100 steps). Lean cracked-nut share of food value 14-19% on tuning seeds.
- Cold: shelter was tested causally by rerunning the same seeds with stick piles giving no shelter.
  - With shelter radius 1-2, cold strong enough to matter killed most creatures (survival far below 75%), and mild
    cold left little shelter benefit, because piles covered only about 10% of wind exposure.
  - Extra battery drain in snaps (0.005-0.10 per unsheltered step) starved creatures: survival 0.00-0.54.
  - Wider shelter radius let milder cold help sheltered creatures without wiping out the rest.
- Chosen: every wind is a cold snap, 0.008 temperature per unsheltered wind step, shelter radius 4, 24 sticks.
  Tuning seeds, full, 10 generations: survival 0.802 with shelter vs 0.669 without (radius 3, same cold: 0.777 vs
  0.669). Radius 4 was chosen for the larger survival margin.
- Defaults in code/t33_world.py reproduce the chosen setting (checked: pilot3/tuning/c7_defaults.out).

### Exploratory pilot 3 (seeds 33201-33208, 8 lineages per condition, 15 generations, 151.4 s wall)
Full output: pilot3/pilot3_summary.txt.

| condition | share reaching step 400 | creature cracks/gen | creature piles/gen | cracked share of eats | cracked share of food value, lean | same, rich | any-crack share | discoverers / 960 | accidental-only crackers | strict (>=5 cracks) / 960 | windbreak use |
|---|---|---|---|---|---|---|---|---|---|---|---|
| full | 0.777 | 12.51 | 4.40 | 0.019 | 0.163 | 0.089 | 0.657 | 147 | 484 | 14 | 0.275 |
| no_natural | 0.762 | 11.42 | 3.66 | 0.016 | 0.137 | 0.075 | 0.647 | 122 | 499 | 12 | 0.160 |
| no_obs | 0.880 | 12.57 | 3.78 | 0.018 | 0.150 | 0.086 | 0.701 | 133 | 540 | 10 | 0.279 |
| curiosity_0 | 0.775 | 13.33 | 4.38 | 0.021 | 0.163 | 0.099 | 0.702 | 164 | 510 | 19 | 0.262 |
| no_childhood | 0.907 | 11.62 | 3.52 | 0.022 | 0.206 | 0.098 | 0.729 | 192 | 508 | 26 | 0.257 |

Deaths in full: 746 survived, 206 battery, 8 temperature (of 960). Pilot 2 full: survival 0.886, discoverers 9,
windbreak use 0.007.

Shelter control (full, seeds 33201-33208, piles give no shelter): survival 0.676 (649 survived, 303 battery,
8 temperature) vs 0.777 with shelter. Shelter raises survival by about 10 points; without it survival is below 75%.
The difference is almost entirely battery deaths (206 vs 303); temperature deaths are 8 in both, so the
shelter benefit comes from the wind battery cost that shelter blocks, not from cold itself.

Discoverers appear in generation 0 in almost every lineage. Discoverer share of lives, gen 0-4 vs gen 10-14:
full 0.159 vs 0.156; no_natural 0.134 vs 0.116; no_obs 0.150 vs 0.131; curiosity_0 0.191 vs 0.156;
no_childhood 0.194 vs 0.206. Survival of discoverers is 0.97-0.99, of accidental-only crackers 0.81-0.95, of
creatures that never cracked 0.57-0.78, so part of "discoverer" status reflects living long enough to crack often.

Trait means gen 0 -> gen 14, and mean log change gen 1 -> gen 14 vs neutral control:
| condition | neutral | tinkering baseline | curiosity | tinkering vs neutral | curiosity vs neutral |
|---|---|---|---|---|---|
| full | 0.124 -> 0.075 | 0.114 -> 0.098 | 0.052 -> 0.041 | -0.233 vs -0.291, above in 5/8 (p 0.64) | -0.420, above in 2/8 (p 0.31) |
| no_natural | 0.124 -> 0.081 | 0.114 -> 0.089 | 0.052 -> 0.037 | -0.266 vs -0.270, above in 5/8 (p 0.84) | -0.540, above in 2/8 (p 0.20) |
| no_obs | 0.124 -> 0.091 | 0.114 -> 0.087 | 0.052 -> 0.031 | -0.211 vs -0.087, above in 4/8 (p 0.64) | -0.506, above in 1/8 (p 0.078) |
| curiosity_0 | 0.124 -> 0.066 | 0.114 -> 0.113 | 0 | -0.210 vs -0.406, above in 4/8 (p 0.64) | - |
| no_childhood | 0.124 -> 0.087 | 0.114 -> 0.107 | 0.052 -> 0.034 | -0.138 vs -0.136, above in 5/8 (p 0.84) | -0.473, above in 3/8 (p 0.25) |

Reproduction (offspring slots, generations 0-13): tinkerers vs non-tinkerers, per-lineage difference:
full 1.975 vs 2.024 (-0.049, tinkerers higher in 3/8, p 0.48); no_natural -0.049 (4/8, p 0.77);
no_obs +0.085 (5/8, p 0.26); curiosity_0 -0.013 (5/8, p 0.88); no_childhood -0.027 (3/8, p 0.80).
Spearman tinkering vs offspring slots -0.01 to +0.03, all p > 0.4. Discoverers vs others: full 2.59 vs 1.89,
no_natural 2.44 vs 1.94, curiosity_0 2.24 vs 1.95, no_obs 2.06 vs 1.99, no_childhood 2.00 vs 2.00; among survivors
only, full 2.63 vs 2.39 and the other conditions about equal or reversed. Discoverers' mean tinkering baseline is
not higher than other creatures' (full 0.096 vs 0.105 accidental-only vs 0.100 never cracked).

Ratchet slopes per generation: cracked food per step -0.00002 to +0.00002; cracked share -0.0001 to +0.0001;
windbreak use -0.0015 to +0.0053; lean cracked share -0.0020 to +0.0016; time to first creature crack -0.75 to
-0.26 steps/gen. Tinkering vs ratchet of cracked share: Spearman -0.223 (mean) and -0.180 (max), n 40, p 0.17 and 0.27.

Contagion: full 161 successful refinements, 279 contagion events; after the first refinement on average 2.87 of the
other 7 offspring had tinkering raised, span 75.0 steps, mean end-of-life rise +0.0145. no_natural 2.72,
curiosity_0 3.28, no_childhood 2.85; no_obs none.

Findings:
- **Lean seasons worked:** cracked nuts give 13.7-20.6% of food value in lean phases (target 10-20%), 7.5-9.9% in
  rich phases.
- **Shelter now matters:** windbreak use 0.16-0.28 (pilot 2: 0.003-0.008), and removing shelter lowers full survival
  from 0.777 to 0.676. Full survival 0.777 meets the >= 75% target, but the margin is thin, and two full lineages
  were at 0.67.
- **Repeated crackers are much more common:** discoverers 122-192 of 960 lives (pilot 2: 4-9), in 8/8 lineages.
  Most crackers are still accidental-only (484-540), and strict discoverers are 10-26 of 960. Discoverers show up
  from generation 0 and do not become more common over generations.
- **Conditions still differ little.** no_obs and no_childhood survive better; no_childhood has the most discoverers.
- **Tinkering is still not selected:** it drifts down like the neutral control in every condition, and tinkerers do
  not out-reproduce non-tinkerers. Curiosity still falls.
- **No ratchet** in efficiency measures.
- Discoverers have more offspring in full, but mostly because they survive more; discoverer status is tied to
  tinkering baseline only weakly if at all.

### Caveats (pilot 3)
- Exploratory; 8 lineages per condition; tuning and pilot seeds differ.
- Shelter radius 4 is wide: a pile protects a large part of the grid, so much of the shelter benefit may come from
  being in the general area of a pile rather than building or seeking one. Creature piles rose to about 4 per
  generation, but many piles are accidental.
- Lean food is poorer, not scarcer; tiles look the same, so creatures get no lean cue other than lower gain.
- Discoverer counts depend on lifespan (more steps, more chances to crack).

## Before writing a PLAN (after pilot 3)
- Not ready to lock. The world now makes cracking and shelter matter for survival, but there is still no selection
  for tinkering, no growth in discovery across generations, and no ratchet.
- Decide whether radius-4 shelter is acceptable, or whether shelter should protect a smaller area but be easier to
  build or find.
- Consider measuring discovery as a rate per step alive, to separate skill from lifespan.
- Next design steps already planned (two-parent reproduction of the whole brain plus childhood, meaningless signals,
  composable actions, combinable objects) may matter more than further pressure tuning.


## Pilot 4: free-will childhood and two-parent brain inheritance (Dec 14, 2026, exploratory, not locked)
James's direction (Dec 14, evening): free will and choice come first. Young creatures should tend to spend most of
their time near their parents and learn from them, but must be able to choose to follow or learn from anyone. The
parent bias must be a preference the creature acts on through its own choices, never a hard lock. Genes and know-how
stay separate.

### Rules changed from pilot 3 (switches P4 and BRAIN_TWO_PARENT in code/t33_world.py; off = pilot 3)
- **Childhood movement is the child's own choice.** Pilot 3 overrode a child's move: during childhood, a child farther
  than 1 tile from its first genetic parent was turned toward that parent on half of its moves. Pilot 4 removes the
  override. When a young creature chooses to move, it picks among options: head toward the nearer of its two genetic
  parents (weight = its parent-following preference), head toward the nearest other creature (weight = half of the
  remaining preference), or do what its own policy chose (the rest). Nothing is forced; every option stays possible.
- **Learning from anyone, by the child's own preference.** Pilot 3 set imitation chances during childhood (0.8 from
  own parent, 0.25 from other adults, 0.5 otherwise). In pilot 4 a young creature copies a witnessed parent (either
  genetic parent) with its heritable parent-learning preference, and copies any other witnessed actor (other adult,
  peer, or nature) with chance 0.5. After childhood, anyone is copied at 0.5.
- **Two heritable preference traits:** parent-following preference (gen 0 uniform 0.30-0.90) and parent-learning
  preference (gen 0 uniform 0.40-0.90). Two genetic parents, child = uniform between parents + N(0, 0.08), clipped to
  [0.02, 0.98] and [0.05, 0.95]. They are never 0 or 1, so no preference is a lock.
- **Two-parent brain inheritance.** The offspring brain is the average of its two genetic parents' inherited (birth)
  brains, pulled toward B_1 with alpha 0.75, plus noise SD 0.05. Pilot 3 copied the end-of-life brain of one of the
  top 2 adults. Using birth brains keeps what a parent learned during its life out of the inheritance, so know-how
  passes only by observation. Routines learned during life are not inherited. Returning adults keep the routines they
  learned and can replay them during the offspring's childhood, so parents can demonstrate.
- Kept: pilot 3 world (lean seasons, cold snaps, shelter radius 4), baseline-only tinkering inheritance, neutral control.

### Runs
- Tuning on seeds 33301-33306: the default parent-following range gave full survival about 0.62-0.69 over 15
  generations; weaker ranges kept survival higher but cut time near parents. The default range was kept because it
  matches the "tend to stay near parents" aim; the survival cost is reported.
- Pilot 4: seeds 33401-33408, 8 lineages per condition, 15 generations, 139.4 s wall.
- Matched baseline: pilot 3 rules on the same seeds 33401-33408, 145.8 s wall (pilot4/pilot3rules_same_seeds/).
- Output: pilot4/pilot4_summary.txt.

### Results (pilot 4 vs pilot 3 rules, same seeds)
| condition | survival p4 | survival p3 rules | discoverers p4 | discoverers p3 rules | strict p4 | strict p3 rules | lean cracked share p4 | p3 rules | shelter use p4 | p3 rules |
|---|---|---|---|---|---|---|---|---|---|---|
| full | 0.652 | 0.792 | 131 | 134 | 12 | 18 | 0.195 | 0.165 | 0.294 | 0.280 |
| no_natural | 0.583 | 0.761 | 120 | 127 | 10 | 12 | 0.158 | 0.163 | 0.178 | 0.168 |
| no_obs | 0.714 | 0.872 | 119 | 131 | 6 | 11 | 0.163 | 0.148 | 0.264 | 0.263 |
| curiosity_0 | 0.632 | 0.749 | 139 | 137 | 15 | 21 | 0.194 | 0.168 | 0.265 | 0.299 |
| no_childhood | 0.880 | 0.874 | 168 | 189 | 14 | 19 | 0.195 | 0.223 | 0.245 | 0.273 |

Discoverers and strict discoverers are counts of 960 lives. Full survival by generation in pilot 4: 0.91 in
generation 0 (no parents yet), then 0.55-0.73 afterwards.

Childhood, generations 1-14, full condition:
| | near parents | near other adults | near peers | childhood copies from parents | from other adults | from peers | parent share of copies |
|---|---|---|---|---|---|---|---|
| pilot 4 | 0.522 | 0.679 | 0.807 | 763 | 1135 | 2067 | 0.192 |
| pilot 3 rules | 0.529 | 0.610 | 0.720 | 684 | 566 | 1829 | 0.222 |

Near = within 2 tiles; a step can be near more than one kind of creature. Pilot 4 move choices in childhood (full):
toward a parent 0.419, toward another creature 0.196, own policy 0.385.

Traits, full, mean log change gen 1 -> gen 14 vs neutral:
- pilot 4: neutral -0.213; tinkering -0.333 (above neutral 3/8, p 0.55); curiosity -0.478 (3/8, p 0.31);
  parent-following -0.196 (5/8, p 0.84); parent-learning -0.020 (4/8, p 0.38).
- pilot 3 rules: neutral -0.342; tinkering -0.299 (4/8, p 0.74); curiosity -0.732 (2/8, p 0.25).
Tinkerers vs non-tinkerers, offspring slots, full: pilot 4 +0.036 (tinkerers higher in 3/8); pilot 3 rules +0.098 (4/8).

Ratchet, full: cracked food per step -0.00001 (pilot 4) and -0.00002 (pilot 3 rules); discoverer share -0.0011 and
-0.0001 per generation. No ratchet.

Findings:
- **Free-will childhood did not change where kids spend time.** Time near parents stayed about 52-53% of childhood
  steps, similar to the pilot 3 override. Kids were near peers on about 81% of childhood steps and near other adults
  on 68%, so parents are not the main company of the young.
- **Kids copied peers most.** Only about 19% of childhood copies came from parents (22% under pilot 3 rules).
- **Survival fell** in every condition with childhood: full 0.652 vs 0.792. no_childhood was unchanged (0.880 vs
  0.874), so the cost comes from the childhood changes, most likely young creatures choosing to follow others
  instead of foraging. Tuning showed weaker following recovers survival.
- **Tinkering is still not selected.** It fell faster than the neutral control in full, and tinkerers did not
  clearly out-reproduce non-tinkerers.
- Discoverers, cracked-nut share and shelter use were similar to pilot 3. No ratchet.


## Long run: 4000 generations (Dec 14, 2026, exploratory, not locked)
Pilot 4 rules, full condition, seeds 33501-33504, 4000 generations each, run in parallel (about 113-115 min wall each).
Runner code/t33_longrun.py checkpoints every 250 generations (checkpoint.pkl) and resumes; resume was verified to match a straight run exactly, so each lineage can be extended. Analysis: code/t33_analyze_long.py, output longrun/longrun_summary.txt.

Results, all four lineages:
- Behaviour is flat across 4000 generations: survival about 0.71-0.81, discoverer share about 0.13-0.15, creature piles about 3.5-4 per generation, lean cracked share about 0.15-0.17, shelter use about 0.26-0.30, pile-maker share about 0.28. Nut-on-sticks vs rock-on-nut stays about 2:1.
- No ratchet: cracked food per step slopes per 1000 generations between -0.00003 and +0.00001, none significant.
- Traits wander like drift, differently in each lineage. Curiosity rose to 0.61 in 33501 but fell to 0.001 in 33502; the neutral control ended near 0.02 in 33501-33502 and near 0.39 in 33503-33504; tinkering ended between 0.009 and 0.12. No trait moved the same way in all lineages.
- Childhood: near parents about 0.35-0.42 of childhood steps; parent share of childhood copies about 0.08-0.17.
- Conclusion: no new behaviours, traditions, cooperation or ratchet emerged on their own over 4000 generations.

## Pilot 5: mandatory childhood, remove the inventor, tech tree (Dec 14, 2026, exploratory, not locked; last pilot for now)
James's additions: (a) a hard stay-near-parents rule for a fixed childhood, with copying still the child's own choice; (b) remove the first purposeful discoverer of a technique about half a generation after others witness it succeed, and see who keeps the technique alive; (c) deepen the hidden physics so discoveries build on earlier ones.
Switches in code/t33_world.py (default off): MANDATORY_CHILD, REMOVE_INVENTOR (REMOVE_DELAY 200), TECH_TREE (shell left by an eaten cracked nut + water tile = cup, 3 drinks of +0.15; stick + sharp stone = better cracker; windbreak pile + leaf = roofed shelter). Runner: code/t33_run_p5.py.
Fixes before the run: tech-tree pairs could only form by dropping while standing on the target, so they almost never formed (better cracker and roof never made). Pushes onto matching pairs are now allowed. A removal due after the end of a generation now carries into the next generation, where the inventor returns as a parent.
Pilot 4 still reproduces with the switches off.
Run: seeds 33601-33606, full condition, 6 lineages x 15 generations x 5 arms (p4base, mandatory, remove, techtree, all3), 99.6 s wall. Output: pilot5/pilot5_summary.txt.

| arm | survival | discoverers / 720 | near parents in childhood | parent share of childhood copies |
|---|---|---|---|---|
| p4base | 0.639 | 97 | 0.502 | 0.173 |
| mandatory | 0.744 | 111 | 0.605 | 0.215 |
| remove | 0.633 | 98 | 0.508 | 0.162 |
| techtree | 0.660 | 52 | 0.539 | 0.174 |
| all3 | 0.781 | 72 | 0.630 | 0.209 |

Findings:
- Mandatory childhood raised time near parents and survival (0.744 vs 0.639). Forcing proximity helped here; it did not cost survival.
- Remove inventor: the technique usually continued through others. After same-generation removals someone else cracked later in 65% (remove) and 45% (all3); after carried removals, in 100%. Cracking falls over the course of every generation anyway, so part of the rate drop is timing. Discoverer share overall unchanged (0.136 vs 0.135).
- Tech tree: better crackers were made often (413 and 451) but never used to crack a nut; cups 39 and 42, drunk 13 and 7 times; roofed shelters 17 and 10, with no benefit beyond a plain windbreak. Most inventing lives made only one kind (298 of 320 in techtree). Inventors were not more tinkering-prone. Inventions did not grow over generations. Discoverers halved, likely because new objects crowd the grid.
- Modified copies: creatures do alter copied routines (111-142 successful refinements per arm), many of them not natural tinkerers, but whether the change improved the original is not logged.
- Contagion: witnessing a refinement sometimes went with more later refinement by low-tinkering survivors, sometimes not (pilot 3 opposite direction). Targets are near refiners by definition, so this is not clear evidence of conversion.
- No ratchet in any arm.

## Before writing a PLAN (after pilot 5)
- Not ready to lock. Across pilots 1-5 and 4000 generations, discoveries happen but do not accumulate, tinkering is not selected, and nothing new emerges on its own.
- Candidate missing ingredients: objects or techniques that persist and are worth reusing (better cracker unused), know-how that survives a generation as an object or place, rewards for combining, and logs that record whether a modified copy beat the original.
