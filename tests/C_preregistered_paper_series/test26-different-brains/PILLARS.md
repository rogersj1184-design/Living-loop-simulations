# Test 26 - how each pillar is built and removed in each brain

Body, world, womb (180 steps), life (800 steps in the "survivable" changing world: food moves every 200 steps,
heat/cold every 160, body weakens at step 250, 2% chance per step of being shoved), death rules and the companion
are the unchanged Tests 16-17 code (`living_loop_t17.run_one`). Only the controller ("brain") is swapped.

## The three brains
| | Original (Tests 16-17) | Brain A: evolved recurrent network | Brain B: reinforcement (TD) learner |
|---|---|---|---|
| How it chooses | Hand-written weighted score per action (viability, curiosity, caution, hunger rule...) + a learned neural forecaster, softmax | A small neural network with a 6-unit recurrent memory scores every action (shared weights for all actions); softmax | Linear Q-value per action class (move/rest/eat/look) over action features; epsilon-greedy |
| Where its know-how comes from | Designed by hand; predictor learns in the womb and life | Genetic algorithm: 40 generations x 32 genomes x 3 worlds, fitness = time alive + survival. No weight learning during a life | Q-learning (reward = 10 x change in felt viability, +0.3/(1+visits) curiosity for entering a cell, -10 at death, gamma 0.99) over 300 training lives, then keeps learning in each test life (step size 0.01) |
| Number of individuals | 3 temperaments | 3 independently evolved champions (primary) | 3 independently trained learners (primary) |

## Pillar mapping
Each brain reads the same "senses" table phi(s, a) for each of the 7 actions (`t26_brains.phi_all`). Each column
belongs to exteroception (always on) or to exactly one pillar.

| Pillar (condition) | Original implementation and lesion | Brains A and B: implementation | Lesion (same as original) |
|---|---|---|---|
| Closed loop (OPEN) | Loop opened at UPDATE: no learning, no map writes, no self-model, no replay | UPDATE step: map writes, forecast-table learning, self-model learning, replay, plus A's recurrent state carried forward and B's in-life Q-learning | None of that happens: A's recurrent state is reset each step; B's weights are frozen; map not written; forecast and self-model not updated; no replay. The creature still senses and acts |
| Energy sense (NO_ENERGY_SENSE) | Battery gauge read by the controller stuck at 0.88 | Hunger = 1 - battery reading, and its products with food/approach/novelty; also feeds feelings, self-model range and B's felt reward | Battery reading stuck at 0.88 everywhere the controller looks (body physics and death use the true battery) |
| Place memory (NO_MEMORY) | Food/visit map never written; food target = only food in view | Within-life map of seen tiles: direction to nearest remembered food, visit-count novelty per move, "food known" flag | Map never written; food target falls back to food in view this step; novelty flat |
| Damage sense (NO_DAMAGE_SENSE) | Damage gauge stuck at 0 | Damage reading and its products with hazard / rest | Reading stuck at 0 |
| Prediction (NO_PREDICT) | Forecasts not used ("nothing changes"); predictor still trains | Forecast table of body change per (action class, tile), learned online; feeds "forecast change in viability" for each action | Forecast input = 0 for every action ("nothing changes"); the table still learns in the background and its error still drives arousal |
| Self-model (NO_SELF) | Self-model neither updated nor used | The original SelfModel module (learned move cost, move success, agency "self vs world" tags) -> range margin to remembered food, range x approach, learned success of each move, "the world did that" flag | Not updated, inputs 0 |
| Feelings (NO_FEEL) | Valence/arousal don't modulate action | Valence/arousal computed as in the original; used as inputs; arousal sets decisiveness (A: softmax temperature, same rule as original; B: exploration rate) | Still computed (they gate sleep, as in the original), but inputs 0 and decisiveness fixed |
| Sleep replay (NO_REPLAY) | No sleep replay of stored experience | Every 40 steps, if calm, replay 24 stored experiences: forecast table (both) and Q-learning updates (B) | No replay |
| Repair rule (NO_REPAIR) | Hand-coded "rest when damaged or off temperature set point" bonus removed | Same hand-wired rule: +1.0 to REST (A) / +0.5 to REST's value (B) when damage > 0.15 or abs(temp - 0.5) > 0.12 | Bonus removed (rest still heals) |

Temperature sense stays on (it was not one of the nine in Test 17).

Honest caveats on "different":
- Brain A is the most different: evolved, nonlinear, recurrent, no hand-set action weights.
- Brain B shares the original's general form (adding up action features) but its weights are learned from reward
  rather than set by hand, and it has no neural forecaster.
- Both new brains read the same feature table, so the pillar *modules* (map, forecast table, self-model, feelings)
  are shared between A and B; the brains differ in how they turn them into actions.
