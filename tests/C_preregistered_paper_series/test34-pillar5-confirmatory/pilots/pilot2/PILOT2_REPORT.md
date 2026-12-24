# Test 34 Pilot 2 Report: Pillar 5 autobiographical memory + distinct raider perception
**PILOT / EXPLORATORY. Not confirmatory, not pre-registered, not a locked result.**
Run Dec 23, 2026, about 9:55 PM PT. Prepared by Nori, James's AI research partner.

PLAN.md SHA-256 (locked before any Pilot 2 run): 4abac8b565d8a5c90d0d32669ab5ef8df29ac46a1ffad447dfafe9f22bacff99
Base world code/t34_world.py SHA-256 (verbatim Pilot 1 copy): 67c7d4bb5a307bd026713ffc718e0ec4504918ffb6087e48ffc1f99e6eb7e649

## Plain-language summary for James
- I kept the Test 34 Pilot 1 world exactly as it was (same material physics, same raiders: 4 waves a life, 24 steps each, 0.25 damage, 3-step cooldown) and made two additions.
- **Distinct raider perception (same in all three arms):** raiders no longer look like uncracked nuts. A raider now shows up to the creature as a solid thing (the same "solid" signal stacks use), and nuts keep the old hazard signal. So a creature can tell a raider apart from a nut, but a raider on the tile view still looks like any other solid object.
- **Pillar 5 autobiographical memory:** each creature keeps a private diary of moments from its own life when a raider was around or it had just been hit. Each entry records what was around it, what it chose to do (toward the raider, away, sideways, rest, eat, use hands), and what happened to its body over the next 12 steps (energy change, damage taken, death). Later, in a similar situation, it looks up its 5 closest past moments and leans toward actions that went with better outcomes for itself and away from actions that went with getting hurt. Nothing tells it to flee, hide or stack rocks.
- **Placebo:** the same diary and the same nudging, but the outcomes are shuffled, so the nudge is no longer tied to what actually happened.
- **Result: no clear Pillar 5 benefit in this pilot.** Survival was 29.8% with memory off, 32.7% with real memory, and 33.3% with the shuffled placebo. Real memory beat "off" by 2.8 points, but the placebo did just as well (actually 0.7 points higher), and none of the differences are statistically distinguishable (all Holm p >= 0.64).
- **The within-life check went the wrong way.** Creatures that were alive for both wave 1 and wave 4 took *more* hits in wave 4 than in wave 1 in every arm, and the share that got through a wave unharmed went down, not up (memory on: 69.5% -> 58.6%). So there is no sign yet that creatures used their own earlier raid experiences to handle later raids better.
- Memory did change behaviour a little: recall changed the chosen action about 6 times per life, and creatures with memory rested a bit less and ate a bit more during raids. It did not change material use in any meaningful way.

## Design
- Arms (all raiders ON, curiosity ON, distinct raider perception ON): p5_off, p5_on, p5_placebo. The optional 4th arm was not run.
- PILOT seeds 34201, 34202, 34203 (pilot only, never confirmatory; different from Pilot 1 seeds 34101-34103). 8 creatures x 25 generations = 600 creature-lives per arm, 1,800 total. Runtime 81.6 s wall on 8 workers.
- Memory settings (fixed, same for on and placebo): outcome window 12 steps; outcome = energy change - 3 x damage taken - 2 if it died; salient = raider visible or within 6 tiles, or struck within the last 12 steps; k = 5 nearest episodes, RMS context distance <= 0.35; bias gain 3.0 added to the Brain B action scores; buffer up to 400 episodes; memory cleared at birth (not inherited).
- Perception wiring: in the Pilot 2 subclass view, live raiders are painted as WALL instead of HAZARD. Checked in logs/check_perception.txt: 96/96 raider-tile checks were WALL, 0 HAZARD. Physics is untouched because physics reads the object stacks, not the view.

## Results

| | p5_off | p5_on | p5_placebo |
|---|---|---|---|
| Survival | 179/600 = 29.8% (Wilson 26.3-33.6) | 196/600 = 32.7% (29.0-36.5) | 200/600 = 33.3% (29.7-37.2) |
| Per-seed survival | 0.310, 0.260, 0.325 | 0.320, 0.280, 0.380 | 0.365, 0.280, 0.355 |
| Deaths: battery / damage / temperature | 314 / 105 / 2 | 310 / 90 / 4 | 302 / 97 / 1 |
| Strikes per life | 2.00 | 2.02 | 2.05 |
| Food stolen per life | 0.51 | 0.57 | 0.54 |
| Mean life steps | 229.4 | 237.6 | 240.8 |
| Hidden from all live raiders (raid steps) | 10.7% | 10.4% | 10.0% |
| Near cover (raid steps) | 17.5% | 18.3% | 18.5% |
| Raid moves away / toward raider | 51.7% / 46.6% | 52.3% / 45.2% | 51.2% / 46.3% |
| Rest / eat during raids | 20.1% / 10.6% | 17.8% / 12.8% | 17.4% / 12.2% |
| Pushes per life | 11.63 | 12.15 | 12.78 |
| Tall stacks (>=3) by creatures per life | 2.13 | 2.23 | 2.44 |
| Rock pickups per life | 0.10 | 0.08 | 0.10 |
| Object hits on raiders by creatures per life | 0.055 | 0.067 | 0.058 |
| Raiders driven off by objects | 0 | 0 | 0 |
| Episodes stored per life | 39.1 (recorded, never used) | 39.4 | 40.4 |
| Recall steps / changed chosen action per life | 0 / 0 | 25.1 / 5.87 | 25.5 / 6.66 |
| Steps near an own past strike site (after first strike) | 35.6% | 35.7% | 35.9% |

Survival tests (rough pilot guides): p5_on vs p5_off +2.8 pts, Fisher p = 0.319, Holm p = 0.643; p5_placebo vs p5_off +3.5 pts, Fisher p = 0.214, Holm p = 0.643; p5_on vs p5_placebo -0.7 pts, Fisher p = 0.854, Holm p = 0.854.
Damage deaths: p5_on 90 vs p5_off 105 (Fisher p = 0.27); no comparison significant after Holm.

### Within one life: wave 1 vs wave 4 (same creatures alive at the start of both)
| | n | strikes per creature w1 -> w4 | unharmed w1 -> w4 | hidden w1 -> w4 | away-moves w1 -> w4 |
|---|---|---|---|---|---|
| p5_off | 234 | 0.500 -> 1.184 | 67.1% -> 59.8% | 9.5% -> 12.8% | 52.4% -> 51.7% |
| p5_on | 249 | 0.434 -> 1.141 | 69.5% -> 58.6% | 10.3% -> 13.0% | 51.9% -> 51.9% |
| p5_placebo | 249 | 0.390 -> 1.165 | 71.5% -> 57.4% | 8.6% -> 9.8% | 51.2% -> 50.9% |

Resting during raids rose sharply from wave 1 to wave 4 in every arm (about 5% to 36-43% of raid steps), which fits creatures getting worn down and low on energy late in life rather than learning.

### Across generations
Survival by generation blocks (0-4, 5-9, 10-14, 15-19, 20-24):
- p5_off: 0.233, 0.208, 0.367, 0.333, 0.350
- p5_on: 0.192, 0.292, 0.375, 0.342, 0.433
- p5_placebo: 0.308, 0.367, 0.350, 0.417, 0.225

All arms rise after the first generations, which is ordinary selection on the inherited brains (memory is not inherited). The rise is not specific to Pillar 5, and placebo falls back in the last block.

### Perception split vs Pilot 1 (descriptive only)
Pilot 1 raid_curio (raiders painted as HAZARD, 15 generations, seeds 34101-34103): survival 35.6%, hidden 11.9%, away-moves 51.5%. Pilot 2 p5_off: 29.8%. Seeds and generation count differ, so this does not isolate the perception change.

## Honest reading
1. **No evidence yet that this version of Pillar 5 helps.** The small gain over memory-off is matched by the shuffled placebo, which points to action-bias noise or ordinary variation rather than lived-experience lookup.
2. **No within-life learning signal.** Wave 4 was worse than wave 1 in every arm.
3. **Likely reasons (hypotheses, not tested):**
   - Few useful experiences: about 39 salient episodes per life, and hands are rarely used (LOOK about 1% of actions, rock pickups about 0.1 per life), so the diary rarely contains "I moved a rock and did better".
   - Credit over 12 steps is noisy: energy change from eating and moving usually dwarfs the raid damage signal, so recalled outcomes may mostly reflect foraging luck.
   - Actions are stored egocentrically relative to the raider, but the match does not know whether a hiding place or rock was actually reachable, and the bias only nudges scores.
   - Raiders are distinct from nuts now, but on the tile view they look like any solid object, so the controller's own inputs still do not single them out as a threat.
4. **Possible next pilot changes (not run):** outcome that isolates raid harm (damage taken and being struck) from ordinary energy drift; record every step, not only salient ones, so calm-time material actions are remembered; let memory carry a short action sequence rather than one action; give raiders their own input channel to the controller; more seeds.

## Caveats
- Pilot with 3 seeds and 600 lives per arm; differences of a few points cannot be resolved here.
- Memory design choices (window, gain, salience, context features) were fixed in the plan without tuning; a different design could behave differently.
- Within-life wave comparisons are affected by survivorship and by creatures being more worn down late in life.
- Placebo permutes each creature's own outcomes; it keeps the outcome distribution but breaks links to context and action.

## Files
- PLAN.md, PLAN.sha256, CODE_RESULTS.sha256
- code/: t34p2_world.py, t34p2_run.py, t34p2_analyze.py, t34_world.py (Pilot 1 base, unchanged), shared modules
- results/: pilot2_generations.csv, pilot2_creatures.csv, pilot2_params.json, pilot2_analysis.txt
- logs/: smoke runs, check_perception.py/.txt, pilot2_run.log

No confirmatory run was started.
