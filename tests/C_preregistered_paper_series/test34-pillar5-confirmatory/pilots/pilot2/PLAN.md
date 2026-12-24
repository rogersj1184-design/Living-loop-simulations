# Test 34 Pilot 2 - PLAN (PILOT / EXPLORATORY, not confirmatory, not pre-registered)
Written before any Test 34 Pilot 2 run. Date: Dec 23, 2026 (PT). Author: Nori (James's AI research partner).

## Question
In the Test 34 Pilot 1 world (general material physics + periodic raiders, no pre-coded fort/wall/flee/hide recipes,
full free will), does adding Pillar 5 autobiographical memory (a personal store of lived episodes: context, action,
delayed outcome) change survival or defensive / material behaviour, and does any change come from genuine
lived-experience lookup rather than from action-bias noise (placebo)?

## Base (unchanged physics and raiders)
code/t34_world.py copied verbatim from ../test34-pilot1/code/t34_world.py
(sha256 67c7d4bb5a307bd026713ffc718e0ec4504918ffb6087e48ffc1f99e6eb7e649). Pilot 2 subclasses it; Pilot 1 files are not edited.
Unchanged: material properties (mass, volume, hardness, toughness, wind porosity, opacity), stacks >= 3 block movement,
opacity >= 1 blocks line of sight, impact = mass * hardness, 1 raider per wave, 4 waves/life starting at steps
60, 150, 240, 330, 24 steps each, strike damage 0.25, 3-step cooldown after a strike, raider sight 6.
Brains: Test 33 Discovery World brains (Brain B linear TD, B_1.npy), P4 free-will childhood, two-parent brains, curiosity ON.

## Addition 1: distinct raider perception (identical in every Pilot 2 arm)
- Raiders are no longer painted onto the tile view as HAZARD (uncracked nuts stay HAZARD).
- Instead each creature gets a separate raider sense: for the nearest live raider, whether it is visible
  (within creature sight 6 and clear line of sight under the same opacity rule), its distance, and its direction.
  This sense feeds the controller through the creature's existing destination/standing tile-type inputs by a
  separate "raider" reading (implemented without changing any physics), so the creature can tell a raider from a nut.
  The exact wiring is recorded in the report.
- Because Pilot 1 raiders looked like HAZARD tiles, Pilot 2 p5_off is the clean baseline for Pillar 5, and a
  comparison with Pilot 1 raid_curio also shows the effect of the perception split alone (descriptive only).

## Addition 2: Pillar 5 autobiographical memory (no recipes)
- Each creature has a personal episodic buffer (cleared at birth; not inherited).
- Every step, before acting, if the situation is salient (a live raider is visible or within 6 tiles, or the creature
  was struck within the last 12 steps), it opens an episode:
  context = [raider sensed, raider visible, raider distance, raider direction relative to self (egocentric, 4 bins),
  out of raider line of sight, adjacent opaque stack / cover, stack on own tile, carrying, damage, energy,
  location zone]; action = the action it freely chose, stored egocentrically relative to the raider when a raider
  is sensed (toward / away / side-left / side-right / rest / eat / look), else absolute.
- Outcome over the next 12 steps (delayed window): outcome = (energy at end - energy at start) - 3 * (damage taken
  in window) - 2 if the creature died in the window. Episodes still open at death are closed with the death penalty.
- Recall: when the current context is salient, find the k = 5 stored episodes with the most similar context
  (only episodes whose outcome window has closed). For each candidate action, bias = GAIN * (mean outcome of
  recalled episodes that took that action - mean outcome of all recalled episodes), added to the controller's
  action scores before its usual softmax/argmax choice. Actions never taken in recalled episodes get 0.
  GAIN fixed at 3.0 for all memory arms. No rule links raiders to stacking, fleeing, hiding or anything else;
  every bias comes only from that creature's own recorded outcomes.
- Placebo: identical mechanism, capacity, gain and recall, but the stored outcomes are randomly permuted across
  that creature's own episodes, so outcomes are unlinked from the context and action that produced them.

## Arms (all raiders ON, distinct raider perception ON, curiosity ON)
1. p5_off     : Pillar 5 OFF (baseline)
2. p5_on      : Pillar 5 ON (genuine lived outcomes)
3. p5_placebo : Pillar 5 mechanism ON, outcomes shuffled
Optional 4th arm only if runtime allows: p5_on_noraid (Pillar 5 ON, no raiders).

## Pilot seeds / size
PILOT seeds 34201, 34202, 34203 (pilot-only; never reused as confirmatory seeds; distinct from Pilot 1 seeds 34101-34103).
8 creatures x 25 generations = 600 creature-lives per arm (20 generations if slower than expected).

## Outcomes
Survival, deaths by cause (damage, battery, temperature), strikes, food stolen, raid-wave survival (alive at wave end
among creatures alive at wave start; unharmed-through-wave rate).
Behaviour during raids and overall: out-of-LOS (hidden) steps, near-cover steps, moves away vs toward raiders,
rest during raids, pushes, tall stacks (>= 3) by creatures, rock pickups, object hits on raiders, action mix.
Within-life learning: wave 1 vs wave 4 of the same life (strikes per creature alive at wave start, unharmed rate,
away/toward, hidden). Across generations: early (0-4) vs late generations.
Site habits: returns to places where the creature was struck.
Memory use: episodes stored, recall steps, steps where recall changed the chosen action.
Stats: Fisher exact with Holm correction and Wilson intervals as rough pilot guides only.

## Prediction (exploratory)
If autobiographical memory helps, p5_on should beat p5_off and p5_placebo on survival / strikes, and improve from
wave 1 to wave 4 within a life more than the controls. A null result is reported as null.

## Stop rule
Stop after Pilot 2. No confirmatory run.
