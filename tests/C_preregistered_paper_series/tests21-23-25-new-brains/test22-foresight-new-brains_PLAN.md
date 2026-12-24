# Test 22-nb: the foresight building world (Test 22) with different brains - PRE-REGISTERED PLAN (written Dec 23, 2026, ~7:10 PM PT, BEFORE any confirmatory training or trial)

SHA-256 of this file goes in PLAN.sha256 immediately after writing; SHA-256 of every code file goes in CODE_HASHES.txt
at the same time. Nothing below is changed after the hash.

## Question
Test 22 (original brain) added paths and food stores plus a 100-step planner and a projected self. Neither planner-off nor
self-model-off did worse than the full loop; the world with building possible was slightly worse than with building
impossible (raw p 0.015, Holm 0.15); horizon made no difference. Does this hold for Brain A and Brain B?

## Brains (Test 26, same architectures)
- Brain A: evolved recurrent neural network (genetic algorithm; no weight learning during a life).
- Brain B: linear temporal-difference (Q-learning) learner; keeps learning during each test life (step 0.01).
- Pillar lesions are the Test 26 lesions (PILLARS.md of test26-different-brains), applied at test time to individuals
  trained with all pillars on. "NO_PLANNER" of the original = prediction unused = Test 26 NO_PREDICT lesion.
  FULL_NOBUILD = the same full-loop individual, investment actions cannot be chosen (and have no effect).
  NO_BODY_SENSE (Test 21 only) = energy reading stuck at 0.88, damage reading stuck at 0, temperature reading stuck at 0.5.

## Port (code/nb_brains.py, code/nb_runner.py)
- World, body, womb (180 steps), life, changing "survivable" world, companion, pushes: frozen Tests 16-17 code.
- Building physics copied from living_loop_t22.py (constants unchanged). Checked before this plan: with identical action sequences
  the port reproduces the original simulator's battery, temperature, damage, position, alive flag and structure levels
  exactly (0 mismatches).
- Actions: the original 7 plus this world's investment actions, each with its own action-class feature. Structure senses
  (levels on the current tile and on each neighbouring tile) are exteroception, always on.
- NOT ported, because they are parts of the original hand-designed controller rather than of the world: the Test 21
  foresight term, the Test 22 per-step planner, the Test 23/25 committed planner and HOLD plans, the Test 25 seasonal
  forecast. The new brains must discover any use of building or storing themselves, through evolution (A) or reward
  learning (B). So "prediction off" here removes the Test 26 forecast input; it does not remove a planner.
- Test 22 world: SHELTER, PATH, DEPOSIT, WITHDRAW (11 actions); shelter, path and store layers. No ambition (Test 17-22 viability).

## Training (fixed now)
- 3 independent Brain A evolution runs (ids 1-3; 40 generations, pop 32, 3 worlds per genome, elitism 8, uniform
  crossover, Gaussian mutation sd 0.08; champion = best of final top 8 on 12 extra training worlds) and 3 independent
  Brain B learners (chains 1-3; 300 training lives, step 0.02 then 0.01 for the last 30%). All pillars on.
- Training seeds: A 5,000,000 + OFF + run*100,000 + gen*100 + k (champion pick +90,000); B 6,000,000 + OFF + chain*10,000 + i.

## Pilot (done, exploratory, never reused)
Seeds 92201-92240. One pilot Brain A (id 900) and one pilot Brain B (chain 900), trained as above in this world.
FULL survival: A 12/40, B 5/40. FULL_NOBUILD: A 12/40, B 6/40. Mean builds/deposits per life: A 83.7/9.2, B 33.7/5.0.
Nothing was changed after the pilot.

## Confirmatory trials
- Life 1,200 steps (as Test 22). Fresh seeds 52101-52340 (n = 240 per condition per brain). Seed index i is run by
  individual 1 + i mod 3, the same in every condition. 2 brains x 9 conditions x 240 = 4,320 trials.
- Seeds are disjoint from all earlier tests and from training seeds (>= 5,000,000).
Conditions per brain: FULL, NO_PREDICT (= original NO_PLANNER), NO_SELF, NO_FEEL, NO_DAMAGE_SENSE, FULL_NOBUILD, OPEN, NO_MEMORY, NO_ENERGY_SENSE.
No trials excluded; no conditions added or re-run after results. Bug fixes, if any, are documented and the full run repeated.

## Measures
Survival = alive at the end of life. Thriving = comfort fraction >= 0.50, comfort fraction = life steps with battery >= 0.50
AND damage < 0.20 AND |temp - 0.5| <= 0.12, divided by the life length (steps after death count as not comfortable).

## Analysis (per brain)
- PRIMARY family (Holm over 10): Fisher exact, FULL vs NO_PREDICT, NO_SELF, NO_FEEL, NO_DAMAGE_SENSE, FULL_NOBUILD, on survival and on thriving.
- SECONDARY family (Holm over 9): Mann-Whitney comfort fraction FULL vs the same five (5); investment acts (shelter+path+deposit) FULL vs NO_PREDICT and vs NO_SELF (2); mean energy banked FULL vs NO_PREDICT and vs NO_SELF (2).
- REFERENCE family (Holm over 3): Fisher survival, FULL vs OPEN, NO_MEMORY, NO_ENERGY_SENSE. The original horizon sweep has no new-brain counterpart (no planner horizon) and is not run.
- Wilson 95% CIs on every proportion. Descriptive: builds, deposits, withdrawals, % life on shelter, mean banked, life steps,
  per-individual survival counts.

## Replication rule (fixed now)
Original Test 22 primary family: all 10 Holm p >= 0.15; no ablation worse than FULL. Reference essentials all 0% survival.
Per primary comparison: original significant (Holm < 0.05) and new significant in the same direction -> "replicated";
original significant but new not -> "not replicated"; original n.s. and new significant -> "NEW: significant";
both n.s. -> "replicated (both n.s.)". A significant result in the opposite direction to a significant original is
"not replicated (opposite direction)". Report plainly whatever happens.
