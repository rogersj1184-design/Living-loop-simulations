# Test 17 - Chemical "sense of self": loop x self-tracking 2x2, self-tracking onset, and relearning after a body change (PRE-REGISTRATION, written before the main run)

Mirrors Test 15 Part B (self-tracking 2x2 + onset + tracking-strength dial) and the self-model / relearning questions of Tests 03-05 (a self-model that tracks the body's own capability in a world where the body weakens mid-life). Built on the Test 16 reactor (same kinetics, same viability rule, same liveliness index L). Code: ../chemlib/chemcore.py (frozen copy in code/), run17.py, analysis17.py.

## What "self-tracking" is here
Each maintained species i gets a **memory species Z_i**: a slow, leaky running record of the network's own shortfall, dZ_i/dt = dep_i - 0.02 Z_i (dep_i = (M_set - M_i)/M_set; clipped to [-3, 20]; leak time 50 time units, about half the run). It is the chemical analogue of the Test 15 drift estimator: it accumulates how much the network has been running short and remembers it, i.e. an internal reference of "how hard I have had to work to stay myself". The controller compares against it and adds it to the catalytic activity: u_i = clip(1 + g*dep_i + beta*Z_i, 0, 6). Self-tracking ON = beta 1 (dial 0-3 in Part C); OFF = beta 0 and Z held at 0. **Loop** = the reactive proportional feedback g*dep: OPEN g=0; MID g = the Test 16 alive-threshold gain for that harshness (0.3 / 1.8 / 3.3); CLOSED g=6 (Test 16 nominal). Note (as in Test 15): Z is built from the network's own state sensing, so "open loop + tracking" is not feedback-free; it is a slow integral feedback with no fast reactive part. A READ-ONLY variant (Z computed, not wired to action) is run as a check; by construction it equals open/off.

## Worlds
- **GAUNTLET** = the Test 16 world (heat t15-30, starvation t38-44, poison t52-62, cold t70-85, food +-20% sinusoid), three harshness levels h = 0.5 / 0.9 / 1.2.
- **BODY** = GAUNTLET plus a permanent body change: catalytic efficiency x0.75 from t=45 to the end (the Tests 04/05 "body weakens mid-life").
- **World draws**: 5 independent draws per harshness and world (each event window shifted U(-3,+3), each event magnitude x U(0.85,1.15), random food-cycle phase, fresh reactor heterogeneity and noise). N = 400 reactors per cell per draw. CIs: hierarchical bootstrap (resample draws, then reactors within draws), 2000 resamples.

## Parts
- **A. 2x2 (+ mid loop)**: loop {open, mid, closed} x tracking {off, on (from t=0)} + READ-ONLY, each world x harshness x draw. Effects on L (primary), alive, error E, recovery, persistence: loop main effect = mean(closed - open) over tracking; tracking main effect = mean(on - off) over open & closed; interaction = (closed_on - closed_off) - (open_on - open_off). Present if 95% CI excludes 0.
- **B. Onset**: tracking switched on at 0, 5, 15, 30, 60% of the run (t = 0, 4.75, 14.25, 28.5, 57) or never, at each loop level; all reactors and the cohort alive at t=57 (identical to "never" until then except for onsets before 57).
- **C. Tracking-strength dial**: beta = 0..3 in 31 levels at each loop level, both worlds, 3 draws; Test 15/16 fitting rule (SHARP / STEEP / SMOOTH on L, on beta/3 as the dial).
- **Time-step check**: Part A re-run at dt 0.00625 (4x finer) on 2 draws, N=200; any |L difference| > 0.05 is reported.

## Predictions (fixed now)
1. Loop main effect strongly positive (L CI > 0) at every harshness in both worlds.
2. Open loop + tracking partly rescues: L clearly above open/off but well below closed/off at every harshness; rescue largest at mild, smallest at harsh.
3. Tracking main effect positive in the BODY world (memory re-learns the weaker catalyst). At the closed loop in the GAUNTLET world, tracking is neutral or slightly harmful (memory "windup": it keeps pushing after a crisis ends).
4. Interaction negative (sub-additive) at every harshness in both worlds.
5. READ-ONLY = open/off exactly.
6. In the BODY world with a closed loop, tracking lowers the error E (tighter return to setpoint after the change).
7. Onset: no critical period beyond survivorship: at mid/closed loops benefit (if any) declines gradually with later onset; at the open loop any onset after ~t=15 gives ~nothing because open reactors are already dead (they die at about t=14-19 in Test 16), an apparent sharp onset effect produced by death before switch-on.
8. Tracking dial at the open loop: STEEP or SHARP rise; at mid loop SMOOTH; at closed loop flat or declining.

## Honest-reporting notes
Before writing this README I ran one smoke test (medium harshness, nominal world, 200 reactors): open loop + tracking (beta 1) gave 41% alive (L 0.21); closed + tracking gave 94% alive (L 0.83), versus 100% / L 0.90 for the closed loop without tracking in Test 16. Predictions 2 and 3 at medium are therefore not independent tests. The memory constants (gain 1, leak 0.02, beta 1) were chosen before that smoke test and not tuned. Toy model; Z is an idealised integral memory, not evidence about awareness.
