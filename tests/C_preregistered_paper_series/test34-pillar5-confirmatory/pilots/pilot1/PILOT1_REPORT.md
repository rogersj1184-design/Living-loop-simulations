# Test 34 Pilot 1 Report: general material physics + periodic raiders
**PILOT / EXPLORATORY. Not confirmatory, not pre-registered, not a locked result.**
Run Dec 23, 2026, about 9:35 PM PT. Prepared by Nori, James's AI research partner.

## Plain-language summary for James
- I rebuilt the Test 33 Discovery World so that the three hard-coded combination rules are gone. In their place, every object has plain physical properties: mass, size, hardness, toughness, how much wind it lets through, and how much it blocks sight. Nothing in the code says "wall", "fort", "shelter", "weapon" or "tool".
- I added raiders. One raider comes in from the edge four times per life, hunts the nearest creature it can see, hits creatures next to it, and eats food it walks over. Raiders follow the same physics as the creatures.
- The creatures still choose every action themselves. Nothing makes them build, flee, hide or carry.
- **What happened:** the raiders were real pressure. Survival fell from about 52% to 30-36%. But the creatures did **not** start using materials to defend themselves. They pushed, carried and stacked about the same amount with raiders as without, and rock handling stayed rare (about 1 in 10 lives picked up a rock). During raids they rested more and ate less. They moved away from the raider only slightly more often than toward it. Hitting back with objects happened, but only rarely and by accident (32 creature-caused hits on raiders across 720 raided lives), and no raider was ever driven off.
- **Curiosity** made no clear difference. It drifted down over the 15 generations in every arm where it was on.
- **Where it stalls:** the creatures react to what is happening right now. They have no memory of a specific past event, like "a raid came, I was next to that rock stack, and I wasn't hit". Without that, a useful accident can't be remembered and repeated later. That is the gap Pillar 5 autobiographical memory would fill.

## Design implemented
Base: /workspace/t33-p2/t33_world_p5pre.py, copied unchanged as code/t33_base.py. Settings are Test 33 pilot 4/5: P4 free-will childhood, two-parent brain inheritance, model B_1.npy. Test 34 code: code/t34_world.py.

### General material physics (zero pre-coded fort/shelter/tool recipes)
Each material has these properties:

| material | mass | volume | hardness | toughness | wind porosity | opacity |
|---|---|---|---|---|---|---|
| rock | 3.0 | 2 | 1.0 | 99 | 0.15 | 1.0 |
| stick | 1.0 | 1 | 0.4 | 99 | 0.60 | 0.35 |
| nut | 0.5 | 1 | 0.3 | 2.0 | 0.90 | 0.10 |
| cracked nut | 0.5 | 1 | 0.3 | 99 | 0.90 | 0.10 |

- **Stacks:** objects on a tile stack up, and the top object is the one that gets handled. A stack can be up to height 6.
- **Pushing:** moving into a stack pushes its top object one tile onward, if the object's mass is 3.0 or less and the destination has room.
- **Entering a tile:** stack height 0-1 is a normal walk. Height 2 can be climbed for +0.012 battery. **Height 3 or more blocks**, for creatures and raiders alike. Nobody steps over a tall stack (Test 33 allowed stepping onto blocked objects).
- **Hands (LOOK):** pick up the top object on your tile or next to it (mass 3.0 or less), or drop what you carry onto your tile, where it stacks. Carrying costs 0.003 battery per step per unit of mass.
- **Impact:** an object that is dropped, pushed or lands hits with energy = mass x hardness.
  - A loose nut breaks open and becomes edible if the energy is at least 2.0. So a dropped or pushed rock (3.0) opens a nut, but a stick (0.4) or a nut (0.15) does not. This keeps Test 33's rock-cracks-nut outcome, but as a result of impact physics.
  - Test 33's "nut on 2+ sticks cracks" rule is gone.
  - A raider on the tile takes 0.25 x energy in damage. A creature hit by an object that someone else moved takes half of that.
- **Wind:** the Test 33 wind drain is multiplied by the porosity of every object stacked on the creature's tile and on the neighbouring tile upwind. Cover comes from stacked material, with no pile threshold. Test 33's "3+ sticks = windbreak within radius 4" rule is gone. The cold-season drift uses the same cover (covered means the wind is cut by at least half).
- **Sight:** a stack with total opacity of 1.0 or more blocks line of sight. One rock does this, as do three sticks.

### Periodic raiders
- **Timing:** 1 raider per wave. Waves start at steps 60, 150, 240 and 330 of each 400-step life, and each lasts 24 steps. These settings were tuned in smoke tests (see PLAN.md amendment).
- **Entering:** each raider comes in on a random edge tile.
- **Hunting:** it goes after the nearest living creature within 6 tiles that it can see in a straight line. If it sees none, it heads for the nearest food or cracked nut.
- **Attacking:** if a creature is on its tile or next to it, it strikes for 0.25 damage, then pauses 3 steps.
- **Food:** it eats food or cracked nuts on the tile it stands on.
- **Physics:** it pushes top objects and climbs stacks exactly as creatures do. A stack of height 2 slows it by 1 step, and a stack of height 3 or more blocks it.
- **Leaving:** it leaves when the wave ends, or earlier if objects drive it off (HP 1.0).
- **How creatures see raiders:** a raider shows up as a HAZARD tile, the same look uncracked nuts have.

### Free will
Every creature action comes from its own Test 33 loop and policy. The only choice override is Test 33's pilot-4 childhood preference, where the child itself chooses whether to head toward a parent. Nothing scripts building, fleeing, hiding, carrying or fighting. Raiders are environment, not creatures.

## Pilot setup
- **Arms (2 x 2):** base_curio, base_nocurio, raid_curio, raid_nocurio. Curiosity is heritable with CURIO_K = 3.0 when on, and 0 when off.
- **Seeds:** PILOT seeds 34101, 34102, 34103. These are pilot-only and must not be reused as confirmatory seeds.
- **Size:** 8 creatures, 15 generations, 400 steps per generation. That is 12 lineages and 1,440 creature-lives.
- **Runtime:** 48.5 s wall on up to 8 parallel workers (finished 9:35 PM PT).
- **Plan:** PLAN.md was written and hashed before the run. Its SHA-256 is b47ccaf0...76ad, and it includes the smoke-tuning amendment made before the pilot comparison. Smoke scripts are in logs/, and the run log is logs/pilot1_run.log.

## Results (PILOT / EXPLORATORY)
| arm | survival | per seed | deaths: battery / damage / temp |
|---|---|---|---|
| base_curio | 187/360 = 51.9% (Wilson 46.8-57.1) | 49.2, 57.5, 49.2% | 171 / 0 / 2 |
| base_nocurio | 189/360 = 52.5% (47.3-57.6) | 39.2, 67.5, 50.8% | 169 / 0 / 2 |
| raid_curio | 128/360 = 35.6% (30.8-40.6) | 23.3, 42.5, 40.8% | 176 / 56 / 0 |
| raid_nocurio | 108/360 = 30.0% (25.5-34.9) | 25.0, 45.0, 20.0% | 184 / 68 / 0 |

Rough Fisher exact tests, uncorrected and pilot-only:
- base_curio vs raid_curio: p = 1.3e-5
- base_nocurio vs raid_nocurio: p = 1.2e-9
- base_curio vs base_nocurio: p = 0.94
- raid_curio vs raid_nocurio: p = 0.13

The no-raider baseline (about 52%) is lower than Test 33's roughly 64-74%. The likely reasons are that the windbreak recipe was removed and that tall stacks now block movement. This was not isolated in this pilot.

### Material use (per creature-life)
| measure | base_curio | base_nocurio | raid_curio | raid_nocurio |
|---|---|---|---|---|
| pushes | 13.13 | 13.52 | 12.11 | 11.81 |
| pickups | 1.18 | 1.26 | 1.03 | 1.05 |
| rock pickups | 0.16 | 0.12 | 0.09 | 0.10 |
| stick pickups | 0.47 | 0.50 | 0.39 | 0.39 |
| nut pickups | 0.55 | 0.63 | 0.54 | 0.56 |
| placements making a stack of height 3+ (by creatures) | 2.41 | 2.53 | 2.42 | 2.45 |
| creature nut cracks (impact) | 0.25 | 0.26 | 0.25 | 0.26 |

- **Stacking and blocking happened, but not more under raiders.** Creatures pushed objects a lot and sometimes piled them to blocking height. Raiders did not change how often.
- **Carrying** went slightly down with raiders, probably because lives were shorter.
- **Hitting:** objects hit raiders 29 times in raid_curio (21 of them caused by creatures) and 18 times in raid_nocurio (11 by creatures). No raider was driven off.
- **Hiding:** during raids, creatures were out of every raider's line of sight 11.9% (curiosity on) and 10.4% (off) of the time. They were on or next to cover 19.6% and 18.3% of the time. There are no no-raid baselines for these measures, so I can't say whether creatures sought cover.
- **Moving relative to the raider:** moves went toward it 46.7% of the time and away 51.5% (curiosity on), and 46.3% toward and 52.1% away (off). That is a weak avoidance at most.
- **Action mix during raids:** REST rose to 21.9% during raids, against 7.8% overall with no raiders. EAT fell to about 10%. LOOK, the hands action, stayed at about 1.2% everywhere. So the main reaction to raids was to stop and rest, not to handle materials.
- **Food caching:** carrying nuts was common (about 0.55 per life), but nothing measured whether nuts were stored in safe places.

### Adaptation over generations
- Survival by generation was flat in every arm. For raid_curio: 12, 5, 8, 9, 7, 7, 12, 5, 11, 5, 7, 7, 13, 10, 10 out of 24.
- Curiosity fell from 0.037 at generation 0 to about 0.009 (no raiders) or about 0.018 (raiders) by generations 12-14. Raiders slowed the decline but did not reverse it.
- Rock handling and survival were not linked in a consistent way. In raid_curio, lives that picked up a rock survived 41.9% (n=31), against 35.0% for the rest. In raid_nocurio it was 25.0% (n=32) against 30.5%.

## Did raiders overwhelm them?
No. Raiders cut survival by about 16-22 points, and damage killed 56-68 of 360 lives in the raider arms. Most deaths were still from running out of battery, partly because raiders ate food (163-179 food items stolen per arm). There was room to adapt, but no adaptation showed up.

## Where curiosity and adaptation stalled, and the Pillar 5 gap
1. **No memory of specific events.** The Test 33 brain keeps a place map, a forward model of body changes, and short copied action sequences triggered by seeing a payoff. It does not store episodes like "raid present + behind a rock stack + not struck" or "dropped rock + raider hurt". So an accidental defence can't be recalled when the next raid comes.
2. **The curiosity signal is the wrong kind for defence.** Curiosity rewards moment-to-moment surprise in body change. Raids are rare, spaced-out events, and a defensive payoff (not being hit) is the absence of harm, which gives no immediate reward.
3. **Hands are rarely used.** LOOK is about 1% of actions, and rock pickups are about 0.1 per life, so there is little chance for defensive material use to be discovered at all.
4. **What Pillar 5 autobiographical memory could add:** a store of timestamped episodes (what was near me, what I did, what the raider did, what happened to my body), plus recall cued by the current situation, such as a visible raider. A creature could then repeat an action that went with surviving a past raid, such as moving behind a stack, putting a rock between itself and the raider, or dropping a rock on it. It would also help to credit avoided harm. This pilot does not test that. It only shows the gap.

## Caveats
- This is a pilot with 3 seeds and 15 generations, so treat all comparisons as descriptive.
- The raider settings were tuned on smoke runs of the pilot seeds.
- Raiders look like HAZARD tiles, the same as uncracked nuts.
- Hiding and cover have no no-raid baseline.
- Food caching was not measured.

## Files
- PLAN.md, PLAN.sha256, CODE_RESULTS.sha256
- code/: t34_world.py, t34_run_pilot1.py, t34_analyze_pilot1.py, t33_base.py, and the shared Test 33 modules
- results/: pilot1_generations.csv, pilot1_creatures.csv, pilot1_params.json, pilot1_analysis.txt
- logs/: smoke scripts and pilot1_run.log

Step 3 (Pillar 5 autobiographical memory) and any confirmatory run were **not** started.
