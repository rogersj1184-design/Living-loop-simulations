# Test 22 - Loop vs complexity: can a bigger, busier reaction network keep itself going without a designed feedback loop? (PRE-REGISTRATION, written before the main run)

Mirrors the "complexity alone does not explain it" controls of Tests 02 and 15 (and the open-loop controls of Test 16), now with structural complexity instead of action complexity. Code: code/sim22.py, run22.py, analysis22.py (+ chemcore.py).

## Model
Test 16/17 reactor (3 maintained species, same world, harshness, viability rule, liveliness L). Add K extra species Y_k (K = 0, 4, 12, 36) forming a **random catalytic network**: each Y_k is made from food, catalysed by a random sparse mix (about 3 catalysts each) of the maintained species and other Y's, and decays by dilution plus temperature-dependent damage. Random catalysis means the network contains incidental cycles: undesigned feedback. The maintained species get random extra catalytic support from the Y's (normalised so production is unchanged at the benign state). Two controller settings: OPEN (g = 0) and CLOSED (g = 6, Test 16 nominal). 5 random networks per K (each also a different world draw) x 3 harshness levels x 400 reactors. A 4x-finer time-step check (dt 0.00625, 2 networks, N=400) is run on all conditions.

## Predictions (fixed now)
1. Complexity does not rescue the open loop: at every K and harshness, OPEN L < 0.5 x CLOSED (K=0) L; expected OPEN alive ~0 at all K.
2. Complexity neither clearly helps nor clearly hurts the closed loop: |L(CLOSED, K=36) - L(CLOSED, K=0)| < 0.10 at mild and medium; at harsh, complexity may hurt (it competes for food).
3. Network-to-network spread is small for OPEN (all near zero), larger for CLOSED at harsh.
Food throughput is reported for every condition; OPEN networks are not throughput-matched (in a smoke test, medium, K=0/12, 100 reactors: OPEN alive 0.00 at both, CLOSED 1.00 at both, food flux OPEN 2.2-2.3 vs CLOSED 3.6-3.8). That smoke test was seen before this README, so prediction 1 at medium is not independent.
