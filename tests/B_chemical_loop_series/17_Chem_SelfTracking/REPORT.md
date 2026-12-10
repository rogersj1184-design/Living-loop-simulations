# Test 17 - Chemical "sense of self": loop x self-tracking, onset, relearning after a body change. Report (real results; toy model; ~2 min of compute on 6 cores for the main run, plus a 4x-finer time-step check)

Setup (pre-registered in README.md): the Test 16 reactor plus a slow memory species Z per maintained species, a leaky running record of the network's own shortfall, added to the controller (u = 1 + g*dep + beta*Z). Loop open / mid (Test 16 threshold gain) / closed x tracking off / on, two worlds (Test 16 gauntlet; gauntlet + permanent 25% catalyst loss from t=45), three harshness levels, 5 independent world draws x 400 reactors per cell. 95% CIs = hierarchical bootstrap (draws, then reactors).

## Plain answer
In chemistry, a self-record is a double-edged thing. It fully rescues an open-loop network in a gentle world and is a big help to a weak loop. But it **hurts a strong loop in medium and harsh worlds**: liveliness falls from 0.90 to 0.64 (medium) and from 0.71 to 0.06 (harsh). This does not match the creature result (Test 15), where self-tracking added about +0.10 on top of a closed loop at medium. The likely reason is "windup": the memory keeps pushing activity up after a crisis has passed, and the overshoot starves the network of food. I did not test the mechanism directly, but a late switch-on (after the early crises) removes most of the harm (see 5).

## Key findings (numbers are means over 5 world draws)
1. **The loop matters most, as in every earlier test.** Loop main effect on L (closed minus open): gauntlet +0.62 / +0.67 / +0.38 (mild / medium / harsh), body-change world +0.63 / +0.66 / +0.23; all CIs exclude 0.
2. **Self-tracking alone (open loop + memory) rescues a lot in a gentle world, little in a medium one, nothing in a harsh one.** L / alive: mild 0.65 / 100% (vs 0.94 / 100% for the closed loop; only 42% are back near setpoint at the end), medium 0.20 / 36%, harsh 0.00 / 0%. Creature Test 15 found the same direction (mild L 0.30, 66% alive; medium 0.00); the chemical rescue is stronger.
3. **Self-tracking makes a weak (mid) loop much better at mild and medium.** At mid loop, tracking adds +0.59 [0.54, 0.64] (mild) and +0.52 [0.39, 0.65] (medium) to L, and +0.81 / +0.69 in the body-change world. At harsh it adds nothing (gauntlet -0.05 [-0.16, +0.04]; body +0.05).
4. **On a strong (closed) loop, tracking is neutral at mild and harmful at medium and harsh.** Effect on L: mild +0.007 [0.004, 0.011]; medium -0.26 [-0.41, -0.14]; harsh -0.65 [-0.70, -0.60]; body world +0.005 / -0.31 / -0.36. Its error E is higher with tracking at medium and harsh (for example medium gauntlet 0.265 vs 0.146). The interaction is negative in all 6 world x harshness cells.
5. **No critical period; timing matters through survival and windup.** Open loop (mild gauntlet), L by tracking onset at 0 / 5 / 15 / 30 / 60% of the run: 0.64 / 0.59 / 0.29 / 0.05 / 0.00. Open reactors without help die early (Test 16: on average by about t=13-18), so a late onset comes too late; this is not a learning window. Mid loop (mild): 0.91 / 0.91 / 0.88 / 0.81 / 0.60 vs 0.33 never, a gradual decline. Closed loop (harsh gauntlet): 0.06 / 0.06 / 0.06 / 0.09 / 0.63 vs 0.70 never: switching the memory on only after the early crises removes most of the harm.

## Pre-registered predictions: scorecard
| # | Prediction | Result |
|---|---|---|
| 1 | Loop main effect positive everywhere | Yes (6/6). |
| 2 | Open+tracking partly rescues at every harshness, most at mild | Mostly. Mild: yes (L 0.65, alive 100%). Medium: yes (0.20). Harsh: no rescue (0.001). |
| 3 | Tracking main effect positive in BODY world; neutral or slightly harmful on the closed loop in GAUNTLET | Body world: positive only at mild (+0.32); negative at medium (-0.08 [-0.16, -0.01]) and harsh (-0.18). Closed loop in the gauntlet: neutral at mild, but strongly harmful at medium and harsh, not "slightly". Mostly wrong. |
| 4 | Interaction negative everywhere | Yes (6/6). |
| 5 | READ-ONLY identical to open/off | Yes (max per-reactor difference 0.0000). |
| 6 | Body world, closed loop: tracking lowers error E | Only at mild (0.082 vs 0.090); at medium and harsh E is higher with tracking. Wrong at 2 of 3. |
| 7 | No critical period; apparent sharp onset at open loop from death before switch-on | Yes in substance. The open-loop decline is gradual over 5-30% (0.59 -> 0.29 -> 0.05) rather than a cliff at 15%. |
| 8 | Tracking dial: open STEEP/SHARP, mid SMOOTH, closed flat/declining | Open: STEEP (mild), SHARP (medium) and flat (harsh), but medium is a narrow peak at beta about 1 that falls again (0.17 at beta 1, 0.04 at beta 3). Mid: SHARP or STEEP, not SMOOTH (wrong). Closed: flat (mild), declining (medium, harsh), right. |

Time-step check (4x finer dt, 2 draws): largest difference in any cell's L is 0.049 (harsh body, mid loop + tracking 0.054 vs 0.037); all other cells differ by 0.03 or less. No conclusion changes.

## Creature (Test 15B) vs chemistry (Test 17)
- Same: loop dominates; tracking alone helps only in a gentle world; the read-only self-model does nothing; no critical period; the open-loop onset effect is produced by early death.
- Different: in creatures, tracking was a small help on top of a closed loop (+0.10 at medium). In chemistry it is a large harm at medium and harsh. Chemistry also shows a big benefit at the mid loop that Test 15 had only weakly.
- Caveat on the comparison: the trackers are not equivalent. The creature's tracker estimated the outside push from its own state change and an efference copy of its own actions (a disturbance observer). The chemical one is a leaky integral of its own shortfall, with no anti-windup and no separation of its own actions from the world. A tracker that did separate them might not wind up; that was not tested.

## Caveats
Toy model, idealised memory, constants (gain 1, leak 0.02, beta 1) fixed before the run and not tuned. One smoke test at medium was seen before the README (open+tracking 41% alive; closed+tracking 94%), so medium in predictions 2-3 was not an independent test. The mid-loop gain is the Test 16 threshold, where outcomes are most sensitive. 5 world draws vary event timing and size, not the kind of events.

## Files
README.md (pre-registration), REPORT.md, results.md, stats17.json, raw17.npz, run17.log, charts/17_factorial.png, 17_onset.png, 17_tracking_dial.png, code/ (chemcore.py, run17.py, analysis17.py, fits_common.py).
