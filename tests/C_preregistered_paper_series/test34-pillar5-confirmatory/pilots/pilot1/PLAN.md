# Test 34 Pilot 1 - PLAN (PILOT / EXPLORATORY, not confirmatory, not pre-registered)
Written before any Test 34 run. Date: Dec 23, 2026 (PT). Author: Nori (James's AI research partner).

## Question
With Test 33's three hard-coded combination rules replaced by general material physics, and with periodic raiders
added as pressure, do Living Loop creatures (Test 33 Discovery World brains, primitive hands, heritable curiosity)
start to use materials in emergent ways (stacking, blocking, carrying, hitting, hiding, caching), and does
curiosity change that? This pilot only looks for a behavioural signal before Pillar 5 autobiographical memory or
any confirmatory run.

## Prediction (exploratory, no pass/fail claim)
Raiders lower survival. Creatures may move/stack heavy objects more under raiders, but because the Test 33 brain
has no memory of specific past events beyond place memory and short imitation queues, we expect little deliberate
defence; the gap would motivate Pillar 5.

## Base
/workspace/t33-p2/t33_world_p5pre.py copied unchanged as code/t33_base.py; Test 33 pilot 4/5 settings
(P4 free-will childhood, BRAIN_TWO_PARENT, model B_1.npy), condition "full". All three Test 33 hidden combination rules are REMOVED and replaced by general
material physics (mass, volume/stacking, blocking by stack height, impact = moved mass x hardness, wind cover from
stacked volume, line-of-sight opacity). Wind, lean seasons and cold weather stay as in Test 33. No fort, wall,
shelter, weapon or tool recipe exists anywhere in the code.

## Arms (2 x 2)
- base_curio   : no raiders, curiosity on (heritable, CURIO_K = 3.0)
- base_nocurio : no raiders, curiosity off
- raid_curio   : periodic raiders, curiosity on
- raid_nocurio : periodic raiders, curiosity off

## Pilot seeds / size
PILOT seeds 34101, 34102, 34103 (pilot-only; never reused as confirmatory seeds). 8 creatures, 15 generations,
400 steps per generation. 4 arms x 3 seeds = 12 lineages, run in parallel.

## Outcomes recorded
Survival, deaths by cause (battery, damage, temperature), raider attacks/kills, food stolen, object handling
(pickups, drops, pushes, carries by material), stack heights, time behind cover during raids, hits on raiders by
moved objects, creature action mix vs raider distance, curiosity trait over generations.

## Analysis
Descriptive pilot comparison of arms (means over 3 pilot seeds). Fisher exact / Wilson intervals only as rough
guides; no confirmatory claims. Everything labelled PILOT / EXPLORATORY.

## Amendment before the pilot run (Dec 23, 2026, ~21:35 PT), after smoke tests on PILOT seed 34101/34102 only
Smoke tests (3-10 generations, pilot seeds only) showed the first raider settings (2 raiders, 0.25 damage, no pause)
wiped every creature, and very weak settings (0.15 damage) caused almost no damage deaths. Locked pilot settings:
1 raider per wave, waves start at steps 60, 150, 240, 330 and last 24 steps, strike damage 0.25, raider pauses 3 steps
after each strike. Smoke outputs are kept in logs/smoke*.txt. No pilot arm comparison had been run before this amendment.
