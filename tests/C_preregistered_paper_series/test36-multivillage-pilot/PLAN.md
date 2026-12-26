# Living Loop Test 36 Pilot — Multi-Village First Contact + Central Bounty Oasis + Neutral Heritable Village Tag
**Pre-Registered Plan (PILOT / EXPLORATORY)**
Written Dec 24, 2026 (PT), BEFORE any pilot seed was run. Prepared by Nori (AI research partner) for James Earl Rogers IV.

## Label
**PILOT / EXPLORATORY** — pre-registered before execution. Any signal found here requires a fresh-seed confirmatory run before being added to the thesis manuscript or PhilArchive. Manuscript v5, PhilArchive, and GitHub remain untouched.

## Research Question
In Test 35 Pilot 1 (10x10 interior) and Pilot 2 (16x16 interior), uniform random food maps gave Pillar 5 whole-life autobiographical memory (`p5_on`) a clear edge over scrambled false memory (`p5_placebo`), but no survival advantage over reactive no-memory (`p5_off`).

Test 36 Pilot asks: in a **structured 48x48 interior multi-village arena** with **5 perimeter villages**, a **rich Central Bounty Oasis**, **sparse wilderness**, a **neutral heritable 2D village tag**, and **zero scripted raiders or social/tribal rules** ("no sparking anything, everything needs to come about on its own"):
1. Does whole-life Pillar 5 memory (`p5_on`) improve survival and/or reduce contact/object damage deaths relative to both no memory (`p5_off`) and scrambled false memory (`p5_placebo`)?
2. What unscripted central-bounty and first-contact (villager vs outsider) behaviors emerge on their own?

## Concrete Predictions
1. **Primary survival (`P1a`, `P1b`):** `p5_on` will survive at a higher rate than both `p5_off` and `p5_placebo` now that geography is structured (remembering where the central bounty is and which encounters hurt has a real payoff).
2. **Primary damage deaths (`P2a`, `P2b`):** `p5_on` will suffer fewer contact/object damage deaths than both `p5_off` and `p5_placebo`.
3. **Honest null possibility:** If Pillar 5 does not beat `p5_off` or `p5_placebo`, or if villager-vs-outsider differences reflect map geometry rather than tag-based discrimination, the data will be reported plainly with zero hype and zero caveats.

## World & Agent Parameters (Locked)
Built on the Test 35 Pilot 2 codebase in `/workspace/test36-multivillage-pilot/code/`:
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
  - Purely geographic local mating: village `v` recruits two parents per offspring slot weighted by `(food_value + 0.01) * exp(-dist(end_pos, village_v_center) / MATE_SCALE)` with `MATE_SCALE = 3.0`.
  - Tag distance `tag_diff = 0.5 * (1 - dot(vtag_a, vtag_b))` in `[0, 1]`; analysis threshold `TAG_OUTSIDER_THRESH = 0.25`.
- **Sensory & Pillar 5 v2 Memory:**
  - Brain B other-creature sensory channel `NF_OTHER = 8` (cols 36..43: Test 35's 6 features + `other_tag_diff` and `other_tag_diff * other_closer`, padded with initial weight `0.0`).
  - Pillar 5 v2 context `NF_CTX = 20` (Test 35's 19 features + col 19 `tag_diff` when nearest other is visible; `W_SOCIAL[19] = 1.8`, `W_FORAGE[19] = 0.0`).
  - Unchanged Pillar 5 v2 parameters: `CREATURE_SIGHT = 6`, `SOCIAL_RANGE = 2`, `WINDOW = 10`, `SEQ_LEN = 3`, `K_RECALL = 7`, `MIN_MATCH = 3`, `MATCH_MAX_DIST = 0.40`, `RECENT_STRUCK = 12`, `GAIN_SOCIAL = 1.5`, `GAIN_FORAGE = 0.6`, `BIAS_CLIP = 1.5`, `SEQ_BONUS_SOCIAL = 1.0`, `SEQ_BONUS_FORAGE = 0.5`.
  - Exact spatial cell-bucket lookup (`CELL_SIZE = 6`) and O(active-objects) cached `view()` (mathematically identical to brute-force scan).

### Calibration Note (Throwaway Seed `99903`, `p5_off` ONLY)
Calibrated exclusively on throwaway seed `99903` before locking:
- Round 1 (`v_rad=4.0, h=14, b=45, w=35, dmg=0.055`): 0.94% survival, 52.8% damage deaths (too cramped).
- Round 2 (`v_rad=6.5, h=24..36, b=60..80, w=40..70, dmg=0.055`): 1.0%–1.5% survival (still under-fed & high contact damage over 500 steps).
- Round 3 (`v_rad=7.5, h=40..65, b=85..95, w=55..75, dmg=0.025..0.055`): 3.0%–6.5% survival, 20%–29% bounty visitation.
- Round 4 (`R4a`, locked above): **32.25% survival** (inside 15%–40% target), 34.8% starvation / 32.8% damage / 0.2% temperature deaths, 24.0% bounty visitation (65.6% visitor vs 21.7% non-visitor survival), 45.4% outsider sight share, 0.472 adjacency, 20.3 s/gen.
- Throwaway seed `99903` is excluded from the pilot analysis.

## Fresh Pilot Seeds, Sample Size & Arms (Locked)
- **Seeds:** `36101, 36102, 36103, 36104, 36105, 36106` (6 fresh seeds, never run before lock).
- **Arms:** `p5_off` (no Pillar 5 memory), `p5_on` (whole-life Pillar 5 v2 memory), `p5_placebo` (incremental Fisher-Yates scrambled outcomes/salience).
- **Generations:** `gens = 6` per lineage -> `80 * 6 = 480` offspring per seed per arm -> **2,880 creature-lives per arm (8,640 creature-lives total)**.

## Primary Endpoints & Pass/Fail Rule (Locked)
Four primary 2-sided Fisher exact tests with **Holm-Bonferroni** correction across the 4 tests (`alpha = 0.05`):
- **P1a:** Survival `p5_on` vs `p5_off`
- **P1b:** Survival `p5_on` vs `p5_placebo`
- **P2a:** Contact/object damage deaths `p5_on` vs `p5_off`
- **P2b:** Contact/object damage deaths `p5_on` vs `p5_placebo`

**Pre-registered survival verdict rule:**
- `P1a` passes iff `p5_on > p5_off`, Holm `p < 0.05`, AND `p5_on` wins at least `4/6` seeds.
- `P1b` passes iff `p5_on > p5_placebo`, Holm `p < 0.05`, AND `p5_on` wins at least `4/6` seeds.
- **WIN:** both `P1a` and `P1b` pass.
- **MIXED:** exactly one of `P1a` or `P1b` passes.
- **NULL:** neither passes.

## Secondary & Exploratory Metrics (Locked)
- **Central Bounty:** % visiting bounty, mean first-visit tick, survival of bounty visitors vs non-visitors (Fisher exact), share of food eaten in bounty vs home vs wilderness vs other villages.
- **First Contact (Villagers vs Outsiders & Low-Tag vs High-Tag):** outsider share of visible encounters, line-of-sight away-movement rate for villagers vs outsiders and for `tag_diff < 0.25` vs `tag_diff >= 0.25`, contacts initiated per 100 sight-steps, lethal kills, and share of bounty contacts involving outsiders (comparing across `p5_on`, `p5_off`, and `p5_placebo` to separate geometry from memory/learning).
- **Village Mixing & Tag Structure:** % mixed-lineage offspring, % ending life nearest home village, % visiting another village, within- vs between-village pairwise `tag_diff` at Gen 0 vs final Gen 5.
- **Pillar 5 Balance:** foraging vs social episode and recall shares, mean actions changed by memory, mean sequence replays.
