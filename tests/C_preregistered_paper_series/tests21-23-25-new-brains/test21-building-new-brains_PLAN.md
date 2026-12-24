# Test 21-nb: the building world (Test 21) with different brains - PRE-REGISTERED PLAN (written Dec 23, 2026, ~7:10 PM PT, BEFORE any confirmatory training or trial)

SHA-256 of this file goes in PLAN.sha256 immediately after writing; SHA-256 of every code file goes in CODE_HASHES.txt
at the same time. Nothing below is changed after the hash.

## Question
Test 21 (original brain) put creatures in a world where BUILD adds shelter that pays off later. None of the six pillars
that were quiet in Test 17 (self-model, prediction, feelings, damage sense, sleep replay, repair) changed survival or
thriving, being able to build did not help, and the essentials stayed essential. Does this hold for Brain A and Brain B?

## Brains (Test 26, same architectures)
- Brain A: evolved recurrent neural network (genetic algorithm; no weight learning during a life).
- Brain B: linear temporal-difference (Q-learning) learner; keeps learning during each test life (step 0.01).
- Pillar lesions are the Test 26 lesions (PILLARS.md of test26-different-brains), applied at test time to individuals
  trained with all pillars on. "NO_PLANNER" of the original = prediction unused = Test 26 NO_PREDICT lesion.
  FULL_NOBUILD = the same full-loop individual, investment actions cannot be chosen (and have no effect).
  NO_BODY_SENSE (Test 21 only) = energy reading stuck at 0.88, damage reading stuck at 0, temperature reading stuck at 0.5.

## Port (code/nb_brains.py, code/nb_runner.py)
- World, body, womb (180 steps), life, changing "survivable" world, companion, pushes: frozen Tests 16-17 code.
- Building physics copied from living_loop_t21.py (constants unchanged). Checked before this plan: with identical action sequences
  the port reproduces the original simulator's battery, temperature, damage, position, alive flag and structure levels
  exactly (0 mismatches).
- Actions: the original 7 plus this world's investment actions, each with its own action-class feature. Structure senses
  (levels on the current tile and on each neighbouring tile) are exteroception, always on.
- NOT ported, because they are parts of the original hand-designed controller rather than of the world: the Test 21
  foresight term, the Test 22 per-step planner, the Test 23/25 committed planner and HOLD plans, the Test 25 seasonal
  forecast. The new brains must discover any use of building or storing themselves, through evolution (A) or reward
  learning (B). So "prediction off" here removes the Test 26 forecast input; it does not remove a planner.
- Test 21 world: BUILD action only (8 actions), shelter layer only.

## Training (fixed now)
- 3 independent Brain A evolution runs (ids 1-3; 40 generations, pop 32, 3 worlds per genome, elitism 8, uniform
  crossover, Gaussian mutation sd 0.08; champion = best of final top 8 on 12 extra training worlds) and 3 independent
  Brain B learners (chains 1-3; 300 training lives, step 0.02 then 0.01 for the last 30%). All pillars on.
- Training seeds: A 5,000,000 + OFF + run*100,000 + gen*100 + k (champion pick +90,000); B 6,000,000 + OFF + chain*10,000 + i.

## Pilot (done, exploratory, never reused)
Seeds 92101-92140. One pilot Brain A (id 900) and one pilot Brain B (chain 900), trained as above in this world.
FULL survival: A 28/40, B 17/40. FULL_NOBUILD: A 28/40, B 9/40. Mean BUILD acts per life: A 11.5, B 23.9.
Nothing was changed after the pilot.

## Confirmatory trials
- Life 800 steps. Fresh seeds 51101-51340 (n = 240 per condition per brain). Seed index i is run by individual 1 + i mod 3,
  the same in every condition. 2 brains x 12 conditions x 240 = 5,760 trials.
- Seeds are disjoint from all earlier tests (7-71, 1001-1060, 2001-2060, 3001-3060, 4001-4060, 6001-6060, 7001-7060,
  8001-8060, 9001-9120, 9201-9224, 9301-9430, 99xx, 10000-10150, 20000-20059, 26xxx-29xxx, 30xxx-33xxx, 42000-42019)
  and from training seeds (>= 5,000,000).
Conditions per brain: FULL, NO_SELF, NO_PREDICT, NO_FEEL, NO_DAMAGE_SENSE, NO_REPLAY, NO_REPAIR, OPEN, NO_MEMORY, NO_ENERGY_SENSE, NO_BODY_SENSE, FULL_NOBUILD.
No trials excluded; no conditions added or re-run after results. Bug fixes, if any, are documented and the full run repeated.

## Measures
Survival = alive at the end of life. Thriving = comfort fraction >= 0.50, comfort fraction = life steps with battery >= 0.50
AND damage < 0.20 AND |temp - 0.5| <= 0.12, divided by the life length (steps after death count as not comfortable).

## Analysis (per brain)
- PRIMARY family (Holm over 14): Fisher exact two-sided, FULL vs each of the six ablations on survival and on thriving (12), plus FULL vs FULL_NOBUILD on survival and on thriving (2).
- SECONDARY family (Holm over 13): Mann-Whitney U, FULL vs each of the six ablations and FULL_NOBUILD on comfort fraction (7); FULL vs each of the six ablations on life BUILD count (6).
- REFERENCE family (Holm over 4): Fisher survival, FULL vs OPEN, NO_MEMORY, NO_ENERGY_SENSE, NO_BODY_SENSE (the original also compared REACTIVE, which has no new-brain counterpart).
- Wilson 95% CIs on every proportion. Descriptive: builds, deposits, withdrawals, % life on shelter, mean banked, life steps,
  per-individual survival counts.

## Replication rule (fixed now)
Original Test 21 primary family: all 14 Holm p = 1 (smallest raw p 0.091). Reference: OPEN, NO_MEMORY, NO_ENERGY_SENSE,
NO_BODY_SENSE all survived worse than FULL (Holm <= 0.005).
Per primary comparison: original significant (Holm < 0.05) and new significant in the same direction -> "replicated";
original significant but new not -> "not replicated"; original n.s. and new significant -> "NEW: significant";
both n.s. -> "replicated (both n.s.)". A significant result in the opposite direction to a significant original is
"not replicated (opposite direction)". Report plainly whatever happens.
