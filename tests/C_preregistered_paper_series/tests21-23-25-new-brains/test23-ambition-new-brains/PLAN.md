# Test 23-nb: ambition and planning world (Test 23) with different brains - PRE-REGISTERED PLAN (written Dec 23, 2026, ~7:10 PM PT, BEFORE any confirmatory training or trial)

SHA-256 of this file goes in PLAN.sha256 immediately after writing; SHA-256 of every code file goes in CODE_HASHES.txt
at the same time. Nothing below is changed after the hash.

## Question
Test 23 (original brain) added ambition (surplus has value) and committed plans. The planner changed behaviour (about
twice the investment) but no ablation reached significance; the self-model lead (16.1% vs 26.7%, raw p 0.020, Holm 0.24)
failed confirmation in Test 24. Does this hold for Brain A and Brain B?

## Brains (Test 26, same architectures)
- Brain A: evolved recurrent neural network (genetic algorithm; no weight learning during a life).
- Brain B: linear temporal-difference (Q-learning) learner; keeps learning during each test life (step 0.01).
- Pillar lesions are the Test 26 lesions (PILLARS.md of test26-different-brains), applied at test time to individuals
  trained with all pillars on. "NO_PLANNER" of the original = prediction unused = Test 26 NO_PREDICT lesion.
  FULL_NOBUILD = the same full-loop individual, investment actions cannot be chosen (and have no effect).
  NO_BODY_SENSE (Test 21 only) = energy reading stuck at 0.88, damage reading stuck at 0, temperature reading stuck at 0.5.

## Port (code/nb_brains.py, code/nb_runner.py)
- World, body, womb (180 steps), life, changing "survivable" world, companion, pushes: frozen Tests 16-17 code.
- Building physics copied from living_loop_t23.py (constants unchanged). Checked before this plan: with identical action sequences
  the port reproduces the original simulator's battery, temperature, damage, position, alive flag and structure levels
  exactly (0 mismatches).
- Actions: the original 7 plus this world's investment actions, each with its own action-class feature. Structure senses
  (levels on the current tile and on each neighbouring tile) are exteroception, always on.
- NOT ported, because they are parts of the original hand-designed controller rather than of the world: the Test 21
  foresight term, the Test 22 per-step planner, the Test 23/25 committed planner and HOLD plans, the Test 25 seasonal
  forecast. The new brains must discover any use of building or storing themselves, through evolution (A) or reward
  learning (B). So "prediction off" here removes the Test 26 forecast input; it does not remove a planner.
- Test 23 world: SHELTER, PATH, DEPOSIT, WITHDRAW (11 actions). Ambition: the comfort signal's battery term is the Test 23
  concave utility u(E), E = battery + 0.5 x banked energy (checked identical to living_loop_t23.via). It drives feelings and
  Brain B's reward, and the forecast feature. NO_AMBITION = Test 22 utility.

## Training (fixed now)
- 3 independent Brain A evolution runs (ids 1-3; 40 generations, pop 32, 3 worlds per genome, elitism 8, uniform
  crossover, Gaussian mutation sd 0.08; champion = best of final top 8 on 12 extra training worlds) and 3 independent
  Brain B learners (chains 1-3; 300 training lives, step 0.02 then 0.01 for the last 30%). All pillars on.
- Training seeds: A 5,000,000 + OFF + run*100,000 + gen*100 + k (champion pick +90,000); B 6,000,000 + OFF + chain*10,000 + i.

## Pilot (done, exploratory, never reused)
Seeds 92301-92340. One pilot Brain A (id 900) and one pilot Brain B (chain 900), trained as above in this world.
FULL survival: A 21/40, B 17/40. FULL_NOBUILD: A 23/40, B 21/40. Mean builds per life: A 102.8, B 13.8.
Nothing was changed after the pilot.

## Confirmatory trials
- Life 800 steps. Fresh seeds 53101-53340 (n = 240 per condition per brain). Seed index i is run by individual 1 + i mod 3,
  the same in every condition. 2 brains x 10 conditions x 240 = 4,800 trials.
- Seeds are disjoint from all earlier tests and from training seeds (>= 5,000,000).
Conditions per brain: FULL, NO_PREDICT (= original NO_PLANNER), NO_SELF, NO_FEEL, NO_DAMAGE_SENSE, FULL_NOBUILD, NO_AMBITION, OPEN, NO_MEMORY, NO_ENERGY_SENSE.
No trials excluded; no conditions added or re-run after results. Bug fixes, if any, are documented and the full run repeated.

## Measures
Survival = alive at the end of life. Thriving = comfort fraction >= 0.50, comfort fraction = life steps with battery >= 0.50
AND damage < 0.20 AND |temp - 0.5| <= 0.12, divided by the life length (steps after death count as not comfortable).

## Analysis (per brain)
- PRIMARY family (Holm over 12): Fisher, FULL vs NO_PREDICT, NO_SELF, NO_FEEL, NO_DAMAGE_SENSE, FULL_NOBUILD, NO_AMBITION on survival and thriving.
- SECONDARY family (Holm over 10): MWU comfort fraction FULL vs the same six (6); investment acts FULL vs NO_PREDICT and NO_SELF (2); mean energy banked FULL vs NO_PREDICT and NO_SELF (2).
- REFERENCE family (Holm over 3): Fisher survival, FULL vs OPEN, NO_MEMORY, NO_ENERGY_SENSE. The original horizon sweep is not run (no planner horizon).
- Wilson 95% CIs on every proportion. Descriptive: builds, deposits, withdrawals, % life on shelter, mean banked, life steps,
  per-individual survival counts.

## Replication rule (fixed now)
Original Test 23 primary family: smallest Holm p = 0.24 (survival, no projected self); nothing significant.
Per primary comparison: original significant (Holm < 0.05) and new significant in the same direction -> "replicated";
original significant but new not -> "not replicated"; original n.s. and new significant -> "NEW: significant";
both n.s. -> "replicated (both n.s.)". A significant result in the opposite direction to a significant original is
"not replicated (opposite direction)". Report plainly whatever happens.
