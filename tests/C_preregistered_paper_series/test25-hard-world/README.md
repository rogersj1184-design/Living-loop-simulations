# Test 25 — The hard world (plain-language summary)

**Question.** Earlier tests found the self-model made little reliable difference to survival. James's idea: the worlds were too easy. Does the self-model pay off when body signals alone are not enough?

**What we added to the Test 24 world (the "hard world").** (1) Changing bodies: creatures slow, eat less efficiently and fail moves more as they age, and random injuries (40 steps) cut abilities. (2) Lagging hunger: the energy gauge shows the battery from 8 steps ago, with noise. (3) Harsh seasons: 20-step winters, food gives nothing, with a "winter now" cue.
**What the self-model does.** It learns its own costs and food income from its history, predicts its current battery from the delayed gauge by dead-reckoning (actions since each reading), learns the season rhythm, and projects its battery over the next 100 steps. The planner uses that projection to decide when to bank energy, shelter, or hold still through winter. The OFF arm reads the raw delayed gauge and assumes things stay as they are.
Everything was pre-registered (PLAN.md, SHA-256 `4e56c379730038ea454f4465296a5c173840b1816e5f163aedad747c117d9a00`) and hashed before the confirmatory run. 150 fresh seeds × 3 temperaments = 450 lives per arm, 12 arms.

## Result (survival to step 800)
| World | Full loop | Self-model OFF | Difference (95% CI) | Fisher p |
|---|---|---|---|---|
| Easy (Test 24 world) | 28.9% | 24.0% | +4.9 pts (−0.9, 10.6) | 0.11 (Holm 0.11) |
| **Hard (PRIMARY)** | **7.8%** (35/450) | **0.2%** (1/450) | **+7.6 pts (5.2, 10.4)** | **5.6e-10** |
| Hard, severe winters (60 steps) | 6.0% | 0.7% | +5.3 | 6e-6 (Holm 2e-5) |
| Hard without body changes | 14.0% | 1.8% | +12.2 | 2e-12 |
| Hard without lagging hunger | 13.1% | 7.6% | +5.6 | 0.008 (Holm 0.017) |
| Hard without winters | 10.9% | 0.7% | +10.2 | 3e-12 |

**Primary: CONFIRMED.** In the hard world the full loop survives far more than the self-model-off loop (7.8% vs 0.2%). It also lives longer (302 vs 166 steps on average), banks more energy, and thrives more (18.9% vs 3.8%).
**Interaction (self-model matters more in the hard world): significant on the pre-registered logistic test** (odds-ratio ratio 29, z = 3.29, p = 0.001), **but not on the plain scale**: the benefit in percentage points grows only from 4.9 to 7.6 (difference-in-differences +2.7 pts, 95% CI −3.6 to +8.9). The logistic result is mostly because the self-model-off arm hits the floor (1 survivor in 450). The study was underpowered for the absolute-scale interaction (about 28%).

## What is really driving it
The benefit comes from the lag estimator. With lagging hunger removed, the gap falls to 5.6 points, which is about the easy-world gap (exploratory interaction vs easy: OR 1.44, p = 0.19). Removing body changes or winters leaves the gap as large or larger (exploratory). So: **a self-model that predicts its own energy before it feels it is what is worth having when the body signal is delayed.** The seasonal forecast and the changing-body relearning did not show a separate benefit in this test.

## Honest limits
- **The hard world was harder than planned.** The pilot (round 3, FULL arm only, 90 lives) gave FULL 18.9% and the calibration target (20–40%) was never reached by any tested setting. The confirmatory FULL survival was **7.8%**, below the pilot — the pilot's pick was the best of six noisy estimates, and the same pilot seeds reproduce 17/90, while other fresh seed blocks give 8–13%. Disclosed in PLAN.md as far as the pilot went; the 7.8% is a post-hoc note.
- The winter is short (20 steps) and mild; stronger settings pushed FULL even lower. The primary's effect is mainly "the self-model keeps the creature alive when its gauge is stale".
- The OFF arm has a handicap by construction: it controls from a stale gauge. This makes a large OFF-vs-ON gap partly expected. The no-lag ablation shows the self-model's own contribution is smaller (+5.6 pts) and about the same as in the easy world.
- Floors: the OFF arm is nearly at 0% in the hard world, so ratios are inflated.
- Debug runs before the pilot used both arms on non-confirmatory seeds (LAG was lowered from 12 to 8 after the OFF creature died at step 29). Lives are treated as independent. One simulator, one family of designs.

## Suggested manuscript wording (draft; manuscript not edited)
"In a pre-registered test with changing bodies, delayed noisy hunger signals and seasonal famine (n = 450 lives per arm), removing the self-model reduced survival from 7.8% to 0.2% (Fisher p < 10⁻⁹; risk difference 7.6 points, 95% CI 5.2–10.4). Ablations showed the benefit depends on the self-model's ability to estimate its own current energy from a delayed gauge: without the lag the advantage fell to 5.6 points, similar to the non-significant 4.9-point advantage in the easy world. On the absolute scale the advantage was not significantly larger in the hard world (difference-in-differences +2.7 points, 95% CI −3.6 to 8.9), although a logistic interaction was significant (p = 0.001). We therefore claim that the self-model helps when internal signals are unreliable, not that it is generally important for survival."

## Files
PLAN.md / PLAN.sha256 / CODE_HASHES.txt (pre-registration); code/ (simulator, self-model, runner, analysis, chart); pilot/ (pilot outputs, labelled PILOT); data/raw_trials.csv (5,400 lives); results/ (results_table.txt, stats_test25.json, chart); test25_code_and_data.tar.gz.
