# Test 34 Pilot 3 Report: Complete Whole-Life Autobiographical Memory (Pillar 5 v2) + Dedicated Predator Perception
**PILOT / EXPLORATORY. Not confirmatory, not pre-registered, not a locked result.**
Run Dec 23, 2026, ~10:15 PM PT. Prepared by Nori, James's AI research partner.

PLAN.md SHA-256 (locked before running Pilot 3): `4352ce0e0c99cb455fc0f452947c19f39d946811452e7eb99278524f1e74846f`
Base world `code/t34_world.py` SHA-256 (verbatim Pilot 1 copy): `67c7d4bb5a307bd026713ffc718e0ec4504918ffb6087e48ffc1f99e6eb7e649`

## Plain-language summary for James
- Based on your feedback after Pilot 2, I rebuilt Pillar 5 from a tiny ~39-snippet diary into **complete whole-life autobiographical memory** and fixed the predator sensory bottleneck, while keeping the exact same general material physics, periodic raiders (4 waves/life, 24 steps, 0.25 damage, 3-step cooldown), zero pre-coded recipes, and full free will:
  1. **Dedicated predator sensory channel (same in all 3 arms):** Raiders no longer masquerade as nuts (`HAZARD`) or rock stacks (`WALL`). Every creature's brain now gets 6 dedicated predator inputs (raider visible, proximity, raider on destination tile, moving closer vs. away, raider adjacent, and raider nearby-but-hidden behind opaque cover), starting at zero weight so all 3 arms begin identically.
  2. **Complete whole-life memory (`p5_on`):** Every creature records **every single step** of its 400-step life (survivors store all **400/400** steps—zero forgetting), cleanly split into **threat/safety** memories (scored purely on damage, survival, and breaking line of sight, with zero eating noise) and **foraging/energy** memories (scored on food eaten, battery, and wind shelter), weighted by importance/salience so a huge battle never erases how to eat or where food is. Creatures can also replay 2–3 step winning lived sequences as a soft, interruptible nudge.
  3. **Whole-life scrambled placebo (`p5_placebo`):** Exact same 400-step diary, salience distribution, and soft sequence replay, except outcomes are randomly shuffled within each domain (false memories).
- **Result: an encouraging directional signal—clearly stronger than Pilot 2—but NOT yet statistically significant against the placebo at 3 pilot seeds.**
  - **Survival:** `p5_on` led at **30.7%** (184/600) vs **28.0%** placebo (168/600) and **25.5%** memory-off (153/600). Real memory beat memory-off by **+5.2 points** (raw Fisher `p = 0.0539`, Holm `p = 0.1617`) and beat memory-off in **all 3 seeds**, while beating the placebo by **+2.7 points** (Holm `p = 0.683`, 2 of 3 seeds).
  - **Damage deaths dropped:** `p5_on` had **93** damage deaths vs **105** in placebo and **116** in memory-off (**−23** vs off, raw `p = 0.0939`).
  - **Battles did NOT erase foraging:** `p5_on` actually ate slightly *more* food per life (**14.57** vs **13.59** off and **14.39** placebo) and had slightly fewer battery deaths (**320** vs **329** off).
  - **Real within-life behavioral shift by Wave 4 (the most interesting clue):** Although all arms still took more hits in Wave 4 than Wave 1 as creatures wore down late in life, **`p5_on` was the ONLY arm that progressively hid more behind opaque cover across waves** (8.9% -> 11.5% -> 13.1% -> **13.5%**) and **shifted toward moving away from raiders by Wave 4** (50.6% -> **54.5%** away, while `p5_off` slipped 52.7% -> 51.0% and `p5_placebo` stayed flat 51.1% -> 50.9%). It also had the lowest Wave 4 strikes (**1.154** vs 1.229 placebo and 1.355 off), highest Wave 4 unharmed rate (**59.8%** vs 56.8% placebo and 54.4% off), lowest time lingering near past hurt spots (**37.9%** vs 39.7% off / 40.1% placebo), and highest time revisiting past food spots (**69.9%** vs 67.5% off).
  - **What did NOT emerge yet:** Active defensive material engineering (pushing/stacking rocks into forts or hitting raiders with objects) remained flat across all 3 arms.

## Design & Verification
- **Arms (all raiders ON, curiosity ON, dedicated predator perception ON):** `p5_off`, `p5_on`, `p5_placebo`.
- **Seeds & Scale:** Fresh PILOT seeds `34301, 34302, 34303` (never confirmatory; distinct from Pilot 1 `34101-34103` and Pilot 2 `34201-34203`). 25 generations × 8 creatures = 600 creature-lives/arm (1,800 total). Runtime: **101.4 s wall** on 8 workers.
- **Perception unit check (`logs/check_perception.txt`):** PASS. Verified that an uncracked nut (`HAZARD`), a rock stack (`WALL`), a visible live raider (dedicated cols 36–40 active, tile view clean), and a raider hidden behind an opaque stack (col 41 `pred_hidden = 1`, col 36 `pred_vis = 0`) produce four completely distinct sensory vectors in `Phi`, with all 6 new weights initialized to 0.0.
- **Smoke test (`logs/smoke_test.txt`):** PASS (3 gens, ~5 s/arm). Verified 400.0 episodes/survivor, active recalls and soft sequence replays in both threat and foraging domains for `p5_on` and `p5_placebo`, and 0 recalls/replays for `p5_off`. Note: an initial hard-forced sequence replay test sabotaged foraging in the 3-gen smoke run, so sequence replay was converted to a **soft Q-value bonus** (`SEQ_BONUS_THREAT = 1.0`, `SEQ_BONUS_FORAGE = 0.5`) with calibrated domain gains (`GAIN_THREAT = 1.5`, `GAIN_FORAGE = 0.6`, clipped `[-1.5, +1.5]`, `MIN_MATCH = 3`), locked in `PLAN.md` before the Pilot 3 run.

## Technical Results

| Metric | `p5_off` | `p5_on` (Real Whole-Life) | `p5_placebo` (Scrambled) |
|---|---|---|---|
| **Survival** | 153/600 = **25.5%** (Wilson 22.2–29.1%) | 184/600 = **30.7%** (Wilson 27.1–34.5%) | 168/600 = **28.0%** (Wilson 24.6–31.7%) |
| Per-seed survival (34301, 34302, 34303) | 0.190, 0.210, 0.365 | 0.215, 0.330, 0.375 | 0.305, 0.180, 0.355 |
| Deaths: battery / **damage** / temp | 329 / **116** / 2 | 320 / **93** / 3 | 322 / **105** / 5 |
| Mean life steps | 220.9 | 229.8 | 232.4 |
| Strikes / life | 2.09 | 2.07 | 2.13 |
| Food eaten / life | 13.59 | **14.57** | 14.39 |
| Food stolen / life | 0.50 | 0.54 | 0.45 |
| Raid hidden (LOS broken) | 11.4% | 11.2% | 11.8% |
| Raid near cover | 19.0% | 17.8% | 17.3% |
| Raid moves away / toward | 51.3% / 46.7% | **51.8% / 45.5%** | 50.9% / 45.8% |
| Pushes / life | 12.10 | 12.51 | 12.59 |
| Tall stacks (>=3) by creatures / life | 2.19 | 2.26 | 2.29 |
| Rock pickups / life | 0.12 | 0.14 | 0.10 |
| Object hits on raiders / life | 0.052 | 0.050 | 0.057 |
| Raiders driven off by objects | 0 | 0 | 0 |
| Episodes stored / life (survivors) | 220.9 (400.0; never used) | **229.8 (400.0)** [47.2 T, 182.6 F] | 232.4 (400.0) [47.9 T, 184.4 F] |
| Recalls / life [threat, forage] | 0.0 | 194.5 [29.9 T, 164.6 F] | 197.0 [30.4 T, 166.6 F] |
| Recall changed chosen action / life | 0.00 | 35.78 | 41.49 |
| Soft sequence replays / life [T, F] | 0.00 | 32.45 [4.10 T, 28.35 F] | 35.28 [5.36 T, 29.92 F] |
| Site habit: near own past strike site (<=2) | 39.7% | **37.9%** | 40.1% |
| Site habit: near own past food site (<=2) | 67.5% | **69.9%** | 69.6% |

### Pairwise Fisher Exact Tests with Holm Correction (exploratory pilot guides)
- **Survival:**
  - `p5_on` (30.7%) vs `p5_off` (25.5%): **+5.2 pts**, Fisher `p = 0.0539`, Holm `p = 0.1617`
  - `p5_placebo` (28.0%) vs `p5_off` (25.5%): +2.5 pts, Fisher `p = 0.3613`, Holm `p = 0.6831`
  - `p5_on` (30.7%) vs `p5_placebo` (28.0%): +2.7 pts, Fisher `p = 0.3416`, Holm `p = 0.6831`
- **Damage deaths:**
  - `p5_on` (93/600) vs `p5_off` (116/600): **−23**, Fisher `p = 0.0939`, Holm `p = 0.2816`
  - `p5_placebo` (105/600) vs `p5_off` (116/600): −11, Fisher `p = 0.4565`, Holm `p = 0.7846`
  - `p5_on` (93/600) vs `p5_placebo` (105/600): −12, Fisher `p = 0.3923`, Holm `p = 0.7846`
- **Battery deaths:** `p5_on` 320 vs `p5_off` 329 vs `p5_placebo` 322 (all Holm `p = 1.0`).

### Within-Life Learning: Wave 1 vs. Wave 4 (same creatures alive at start of both)

| Arm | n | Strikes (W1 -> W4) | Unharmed (W1 -> W4) | Hidden / LOS broken (W1 -> W4) | Away-moves (W1 -> W4) | Struck-in-W1 subset: W4 unharmed / strikes |
|---|---|---|---|---|---|---|
| `p5_off` | 217 | 0.438 -> 1.355 (+0.917) | 71.0% -> 54.4% (−16.6 pts) | 9.6% -> 10.7% (+1.1 pts) | 52.7% -> 51.0% (−1.7 pts) | 58.7% / 1.190 (n=63) |
| **`p5_on`** | **241** | **0.485 -> 1.154 (+0.669)** | **70.1% -> 59.8% (−10.3 pts)** | **11.0% -> 13.5% (+2.5 pts)** | **50.6% -> 54.5% (+3.9 pts)** | **61.1% / 1.069 (n=72)** |
| `p5_placebo` | 227 | 0.454 -> 1.229 (+0.775) | 68.3% -> 56.8% (−11.5 pts) | 11.4% -> 10.0% (−1.4 pts) | 51.1% -> 50.9% (−0.2 pts) | 59.7% / 1.278 (n=72) |

Wave-by-wave progression across all creatures alive at each wave start (`p5_on`):
- **Hidden (LOS broken):** Wave 1 `8.9%` -> Wave 2 `11.5%` -> Wave 3 `13.1%` -> Wave 4 **`13.5%`** (monotonic rise; neither `p5_off` nor `p5_placebo` showed this).
- **Away-moves:** Wave 1 `50.6%` -> Wave 2 `52.3%` -> Wave 3 `52.2%` -> Wave 4 **`54.5%`** (toward-moves dropped from `47.8%` to `41.2%`).

### Survival by Generation Block (0–4, 5–9, 10–14, 15–19, 20–24)
- `p5_off`: `[0.275, 0.242, 0.208, 0.292, 0.258]`
- `p5_on`: `[0.375, 0.200, 0.250, 0.325, 0.383]`
- `p5_placebo`: `[0.242, 0.300, 0.225, 0.342, 0.292]`

## Honest Reading & Caveats
1. **Clear step forward from Pilot 2, but still exploratory/inconclusive vs. placebo.** In Pilot 2, placebo actually edged out `p5_on` (33.3% vs 32.7%). In Pilot 3, every survival, damage-death, Wave 4 evasion/hiding, and site-memory metric leaned in favor of real whole-life memory over *both* `p5_off` and `p5_placebo`. However, with 3 seeds (600 lives/arm), the +2.7 pt survival edge over placebo is within sampling noise (Holm `p = 0.683`), and placebo still won 1 of the 3 seeds (`34301`).
2. **Why the Wave 4 evasion/hiding signal matters:** Unlike raw survival (which is noisy across 3 seeds and heavily driven by battery starvation—320–329 battery deaths vs 93–116 damage deaths), the Wave 4 behavioral shift in `p5_on` (+3.9 pts away-moves, monotonic LOS hiding rise to 13.5%, lowest Wave 4 strikes) is mechanistically aligned with lived threat memory and did *not* appear in the scrambled placebo.
3. **Why material defense still didn't appear:** Hands (`LOOK`) are still ~1.3% of actions, so creatures almost never experience a multi-step "carry rock -> stack rock -> hide behind it -> survive raid" episode to remember and replay.
4. **Recommended next step (not run):** Either (a) run a higher-powered pre-registered confirmatory test (e.g., 10–12 fresh seeds) of this exact whole-life Pillar 5 v2 design to decisively separate the ~3–5 pt survival & Wave 4 evasion signal from placebo noise, OR (b) test whether giving creatures a cleaner spatial/object memory cue (e.g., remembering specific obstacle/cover locations) unlocks active cover-building before locking a confirmatory run.

## Files
- `PLAN.md`, `PLAN.sha256`, `CODE_RESULTS.sha256`, `PILOT3_REPORT.md`
- `code/`: `t34p3_world.py`, `t34p3_run.py`, `t34p3_analyze.py`, `t34_world.py` (verbatim Pilot 1 base), shared modules
- `results/`: `pilot3_generations.csv`, `pilot3_creatures.csv`, `pilot3_params.json`, `pilot3_analysis.txt`
- `logs/`: `check_perception.py`, `check_perception.txt`, `smoke.py`, `smoke_test.txt`, `pilot3_run.log`

No confirmatory run was started.
