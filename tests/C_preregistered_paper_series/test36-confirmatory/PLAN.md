# Living Loop Confirmatory Test 36 — Multi-Village First Contact + Central Bounty Oasis + Neutral Heritable Village Tag
**Pre-Registered Plan (CONFIRMATORY)**
Written Dec 24, 2026 (PT), BEFORE any confirmatory seed was run. Prepared by Nori (AI research partner) for James Earl Rogers IV.

## Label
**CONFIRMATORY** — pre-registered before execution with zero parameter changes from Test 36 Pilot (`/workspace/test36-multivillage-pilot/code/`). Manuscript v5, PhilArchive, and GitHub remain untouched during this run.

## Research Question & Motivation
In Test 36 Pilot (6 fresh seeds `36101–36106`, 8,640 creature-lives), Pillar 5 whole-life autobiographical memory (`p5_on`) achieved a clean 4/4 Holm-corrected WIN:
- `p5_on` survived at **43.68%** vs `p5_off` **27.53%** (+16.15 pts, Holm `p = 4.36e-37`, 6/6 seeds) and vs `p5_placebo` **37.40%** (+6.28 pts, Holm `p = 2.70e-06`, 6/6 seeds).
- `p5_on` cut contact/object damage deaths to **22.64%** vs `p5_off` **39.20%** (−16.56 pts, Holm `p = 9.65e-42`, 6/6 seeds) and vs `p5_placebo` **26.32%** (−3.68 pts, Holm `p = 1.28e-03`, 5/1/0 seeds).

Confirmatory Test 36 tests whether this exact multi-village Central Bounty + neutral heritable village tag result replicates at **2× sample size (12 completely fresh seeds, 17,280 creature-lives)** with **zero code or parameter drift** from the locked Pilot world.

## Concrete Pre-Registered Predictions
1. **Primary survival (`P1a`, `P1b`):** `p5_on` will survive at a significantly higher rate than both `p5_off` and `p5_placebo` (Holm `p < 0.05` and winning at least `8/12` seeds on each).
2. **Primary damage deaths (`P2a`, `P2b`):** `p5_on` will suffer significantly fewer contact/object damage deaths than both `p5_off` and `p5_placebo` (Holm `p < 0.05`).
3. **Honest null/mixed reporting:** If either primary survival comparison fails the Holm `p < 0.05` or `>= 8/12` seed-consistency bar, the verdict will be reported plainly as **MIXED** or **NULL** with zero caveats and zero hype.

## World & Agent Parameters (Exact Zero-Drift Lock from Test 36 Pilot)
Copied verbatim from `/workspace/test36-multivillage-pilot/code/` (`t36_world.py`, `t33_base.py`, `living_loop_t17.py`, `t26_brains.py`, `B_1.npy` byte-for-byte identical):
- **Grid:** `SIZE = 50` (50x50 grid, **48x48 interior = 2,304 tiles**), center at `(24, 24)`.
- **Villages & Central Bounty:**
  - `N_VILLAGES = 5`, `PER_VILLAGE = 16`, `GROUP = 80` offspring per generation (+ up to 80 surviving parents during childhood `t < 125`).
  - Village centers on a regular pentagon ring `VILLAGE_RING_R = 17.0` around `(24, 24)`: `(41, 24)`, `(29, 40)`, `(10, 34)`, `(10, 14)`, `(29, 8)`.
  - `VILLAGE_RADIUS = 6.5` (~133 tiles per home zone), `BOUNTY_RADIUS = 6.5` (~133 tiles in central oasis).
- **Food & Objects (uniform tile physics, zero magic rules):**
  - `HOME_FOOD_PER_VILLAGE = 55` (275 home tiles total), `BOUNTY_FOOD = 95` (dense central oasis), `WILD_FOOD = 70` (sparse wilderness) -> `N_FOOD = 440`, `LEAN_FOOD_TILES = 440`.
  - `FOOD_CHARGES = 5`, `FOOD_COOLDOWN = 2`.
  - `N_NUT_P3 = 100` (25 central bounty, 10 per village, 25 wilderness), `N_ROCK = 50`, `N_STICK = 150`, `N_HEAT = 12`, `N_COLD = 12`, `N_SLOPE = 60`.
- **Physics & Lifespan:**
  - Zero scripted raiders (`raiders = False`), zero scripted social/tribal rules.
  - `GEN_STEPS = 500`, `BUF_CAP = 500`, `EARLY_END = 175`, `LATE_START = 325`.
  - `CONTACT_DMG = 0.025`, `CONTACT_COST = 0.002`, `WIND_DRAIN = 0.020`.
- **Neutral Heritable Village Tag & Purely Geographic Local Mating:**
  - Continuous 2D unit-circle tag `vtag = (tx, ty)` initialized per founding village at `2*pi*v/5 + Normal(0, 0.05)` (`TAG_INIT_SD = 0.05`), inherited as circular mean of two parents + `Normal(0, 0.04)` (`TAG_MUT_SD = 0.04`). Completely neutral in physics, energy, damage, and fitness.
  - Brain B other-creature sensory channel `NF_OTHER = 8` (cols 36..43: Test 35's 6 features + `other_tag_diff` and `other_tag_diff * other_closer`, padded with initial weight `0.0`).
  - Pillar 5 v2 context `NF_CTX = 20` (Test 35's 19 features + col 19 `tag_diff` when nearest other is visible; `W_SOCIAL[19] = 1.8`, `W_FORAGE[19] = 0.0`).
  - Unchanged Pillar 5 v2 parameters: `CREATURE_SIGHT = 6`, `SOCIAL_RANGE = 2`, `WINDOW = 10`, `SEQ_LEN = 3`, `K_RECALL = 7`, `MIN_MATCH = 3`, `MATCH_MAX_DIST = 0.40`, `RECENT_STRUCK = 12`, `GAIN_SOCIAL = 1.5`, `GAIN_FORAGE = 0.6`, `BIAS_CLIP = 1.5`, `SEQ_BONUS_SOCIAL = 1.0`, `SEQ_BONUS_FORAGE = 0.5`.
  - Exact spatial cell-bucket lookup (`CELL_SIZE = 6`) and O(active-objects) cached `view()`.

## Fresh Confirmatory Seeds, Sample Size & Arms (Locked)
- **Seeds:** `36201, 36202, 36203, 36204, 36205, 36206, 36207, 36208, 36209, 36210, 36211, 36212` (12 completely fresh seeds, never used in calibration or Pilot).
- **Arms:** `p5_off` (no Pillar 5 memory), `p5_on` (whole-life Pillar 5 v2 memory), `p5_placebo` (incremental Fisher-Yates scrambled outcomes/salience).
- **Generations:** `gens = 6` per lineage -> `80 * 6 = 480` offspring per seed per arm -> **5,760 creature-lives per arm (17,280 creature-lives total)**.

## Primary Endpoints & Pass/Fail Rule (Locked)
Four primary 2-sided Fisher exact tests with **Holm-Bonferroni** correction across the 4 tests (`alpha = 0.05`):
- **P1a:** Survival `p5_on` vs `p5_off`
- **P1b:** Survival `p5_on` vs `p5_placebo`
- **P2a:** Contact/object damage deaths `p5_on` vs `p5_off`
- **P2b:** Contact/object damage deaths `p5_on` vs `p5_placebo`

**Pre-registered confirmatory survival verdict rule:**
- `P1a` passes iff `p5_on > p5_off`, Holm `p < 0.05`, AND `p5_on` wins at least `8/12` seeds (same 2/3 majority as `4/6` in Pilot).
- `P1b` passes iff `p5_on > p5_placebo`, Holm `p < 0.05`, AND `p5_on` wins at least `8/12` seeds.
- **CONFIRMED WIN:** both `P1a` and `P1b` pass.
- **MIXED:** exactly one of `P1a` or `P1b` passes.
- **NULL:** neither passes.

## Secondary & Exploratory Metrics (Locked)
- **Loop-Breaking vs True Memory Decomposition:** `p5_placebo` vs `p5_off` (loop-breaking dispersal gain) alongside `p5_on` vs `p5_placebo` (true autobiographical memory content gain), paired with mean changed actions and sequence-replay rates.
- **Central Bounty:** % visiting bounty, mean first-visit tick, survival of bounty visitors vs non-visitors (Fisher exact), share of food eaten in bounty vs home vs wilderness vs other villages.
- **First Contact (Villagers vs Outsiders & Low-Tag vs High-Tag):** outsider share of visible encounters, line-of-sight away-movement rate for villagers vs outsiders and for `tag_diff < 0.25` vs `tag_diff >= 0.25`, contacts initiated per 100 sight-steps, lethal kills, and share of bounty contacts involving outsiders across all three arms.
- **Village Mixing & Tag Structure:** % mixed-lineage offspring, % ending life nearest home village, % visiting another village, within- vs between-village pairwise `tag_diff` at Gen 0 vs final Gen 5.
- **Pillar 5 Balance:** foraging vs social episode and recall shares, mean actions changed by memory, mean sequence replays.
