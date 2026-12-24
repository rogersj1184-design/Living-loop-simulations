# Living Loop: Rundown & Modding Packet for Josh

*From James Rogers, with Nori (AI research partner). Dec 23, 2026. Source of truth: the locked Test 34b code in `code/` (all 23 lock entries re-verified OK for this packet) and the locked reports for Tests 21–23/25 (new brains), Test 34 and Test 34b.*

---

## 1. The Goal & Ground Rules

**What Living Loop is.** Living Loop tests whether a *minimal closed-loop synthetic life* (sense → predict → feel → act → update, with memory, energy sense, damage sense, prediction and a self-model) survives and does interesting things under real survival pressure, and *which* parts of that loop are necessary. Creatures live on a 12×12 grid, burn battery every step, eat, face wind/cold, carry and push objects, and die from starvation, damage or temperature. Nothing is labelled as a "tool" or "shelter" to the creature.

**James's core design rule: "no sparking anything."** Zero scripted behaviours and zero pre-coded fort/tool recipes. Every behaviour must emerge from general physics plus survival pressure. Concretely, in the current code:
- Test 33's hidden type-specific combination rules (rock + nut cracks, ≥3 sticks = windbreak) were **removed** in Test 34 and replaced by general material properties (`t34_world.MAT`: mass, volume, hardness, toughness, wind porosity, opacity) with the same rules for every material.
- The 6 dedicated predator sensor columns were added with **zero-initialised** weights, identical across arms, with "zero hard-coded flee/hide/fort recipes".
- **Known compromise, stated plainly:** Tests 34/34b still use *scripted raiders* as a controlled threat (waves at steps 60, 150, 240, 330, 24 steps each). James would rather have had raiding emerge. Removing that is the point of Test 35 (Section 2.4).

**Scientific hygiene (applies to every confirmatory run).**
1. `PLAN.md` written *before* any confirmatory seed runs: question, seeds, arms, endpoints, tests, locked verdict/classification rule.
2. `PLAN.md` and every code file hashed into `LOCK_SHA256.txt`, with the time in `LOCK_TIME.txt`.
3. Fresh seeds, never reused; each seed run exactly once; no seed dropped or re-run except to recover from a crash (reported).
4. After the run: `sha256sum -c LOCK_SHA256.txt` and the result logged in the report.
5. One Holm-Bonferroni family per endpoint group; decision test is two-sided Fisher exact on pooled lives plus Holm; seed-level paired Wilcoxon/sign tests reported for consistency.
6. Null and non-replicated results are reported as plainly as wins.

---

## 2. Where We Are & What's Verified

### 2.1 Highlight Reel of Verified Findings

**1. The core loop holds across completely different brains.**
Tests 21, 22, 23 and 25 were re-run with two independent brain architectures: **Brain A**, an evolved recurrent network, and **Brain B**, a linear Q-learning learner (**25,680 lives** total). The essentials (closed perception–action loop, memory, energy sense) stayed essential for both new brains, and the "quiet pillars don't matter" results of Tests 21–23 largely replicated: e.g. in Test 22-nb all 10 primary comparisons were non-significant for both brains, and in Test 21-nb all 14 were non-significant for Brain A. The loop's essentials are not an artefact of one hand-built controller.

**2. The honest surprise: self-model effects are architecture- and world-dependent.**
- Test 25 (hard world), original brain: removing the self-model dropped hard-world survival from 7.8% to 0.2%. New brains: **not confirmed**. Brain A 16.7% vs 13.6% (p = 0.23); Brain B 13.3% vs 14.4% (p = 0.70).
- Brain B's self-model mattered a lot in the *easy* world instead (+21.6 pts, Holm p = 2.5e-13).
- Test 21-nb, new finding: Brain B creatures *without* a self-model thrived **more** (79.2% vs 64.2%, Holm p = 0.005), building about 5× as much.
- Body sense was essential for the original brain in Test 21 but for neither new brain.

**3. Test 34: whole-life memory is a confirmed survival advantage.**
Complete 400-step whole-life episodic memory (Pillar 5 v2) + dedicated 6-feature predator channel; 12 fresh seeds, 7,200 lives, pre-registered.

| Arm | Survival | Raider damage deaths | Starvation deaths | Food / life |
|---|---|---|---|---|
| `p5_on` real whole-life memory | **33.0%** (791/2400) | 383 | 1,217 | 15.33 |
| `p5_off` no memory | 26.9% (646/2400) | 477 | 1,264 | 13.88 |
| `p5_placebo` scrambled memory | 24.2% (580/2400) | 353 | 1,458 | 13.62 |

- vs no memory: **+6.04 pts**, 11/12 seeds, Holm p = 1.7e-05.
- vs scrambled placebo: **+8.79 pts**, 11/12 seeds, Holm p = 7.3e-11.
- Open at that point: `p5_on` cut raider deaths vs no memory (383 vs 477, Holm p = 0.00092) but **not** vs the placebo (383 vs 353, Holm p = 0.245). The placebo starved most. So the win over false memory looked like it came largely through foraging.

**4. Test 34b: the win dissected, 2×2.**
12 fresh seeds, 9,600 lives, four arms crossing foraging memory (real/scrambled) × threat memory (real/scrambled). Pre-lock audit confirmed zero cross-domain leakage, and `both_real`/`both_scram` reproduced `p5_on`/`p5_placebo` exactly.

| Arm | Survival | Damage deaths | Starvation deaths | Food / life |
|---|---|---|---|---|
| `both_real` | **26.9%** (645) | 337 | 1,412 | 13.46 |
| `forage_real_threat_scram` | 23.7% (568) | 386 | 1,435 | 12.65 |
| `threat_real_forage_scram` | 21.3% (512) | 335 | 1,547 | 12.33 |
| `both_scram` | 20.1% (483) | 354 | 1,548 | 12.19 |

| Contrast | Survival diff | Holm p | Pass |
|---|---|---|---|
| F1 foraging effect, threat real | +5.54 pts | 3.3e-05 | YES |
| F2 foraging effect, threat scrambled | +3.54 pts | 0.010 | YES |
| T1 threat effect, foraging real | +3.21 pts | 0.023 | YES |
| T2 threat effect, foraging scrambled | +1.21 pts | 0.319 | NO |

**Locked verdict: MIXED.** Foraging memory is the foundation: it helped in both contexts and significantly cut starvation deaths (Holm p = 0.00028 and 0.0026). Threat memory added a smaller survival boost **only when foraging memory was intact**. No contrast significantly changed raider damage deaths after Holm; the interaction term was not significant (+2.00 pts, p = 0.24); and the seed-level Wilcoxon agreed on F1 (p = 0.025) but not on F2 (p = 0.17) or T1 (p = 0.30). **No defensive building has emerged in any arm.**

### 2.2 One-line status
Whole-life memory is confirmed to help survival, mainly by protecting foraging; threat-specific memory benefit and any defensive construction remain unproven.

### 2.3 Caveats to carry forward
- Survival levels differ between Test 34 (seeds 34401–34412; `p5_on` 33.0%) and Test 34b (seeds 34501–34512; `both_real` 26.9%) because the seeds differ; compare gaps within a run, not levels across runs.
- Everything so far is one creature lineage design on a small CPU box: 12×12 grid, 400-step lives, 8 creatures per generation, 25 generations.

### 2.4 Next frontier: Test 35
A **shared emergent multi-creature world**: multiple Living Loop creatures sharing scarce food and the same general physics, with **zero scripted raiders**, so competition, territory, stealing/raiding, or cooperation can only emerge on their own. Then scale lifespans, populations and generations on stronger hardware (your rig, if it's available). Not designed or run yet.

---

## 3. Core Code Structure & Compatibility Contract

### 3.1 Architecture

```
living_loop_t17.py   original Stage-1 loop: grid primitives, DIRS, ACTIONS, SIZE=12
self_model.py        Pillar 3 self-model
t26_brains.py        Brain A (EvoRNN) + Brain B (TDLinear); phi_all -> Phi (7 x 36); COLS map
t30b_family.py       T30 creature wrapper (cue/capacity probes)
t31_family.py        T31 family layer
t33_base.py          discovery-world base: World, generations, GROUP=8, GEN_STEPS=400, curiosity/imitation/inheritance
t33_world_p5pre.py   byte-identical copy of t33_base.py (same sha256)
t34_world.py         T34World(B.World): general material physics (MAT) + scripted raiders
t34p3_world.py       P3World(T34World): 6-col predator channel (Phi 36->42) + whole-life Pillar 5 v2 memory
t34b_world.py        BWorld(P3World): per-domain scramble flags (2x2 arms)
t34c_run.py          Test 34 confirmatory runner (3 arms)      t34c_analyze.py  its analysis
t34b_run.py          Test 34b runner (4 arms)                   t34b_analyze.py  its analysis
t34p3_analyze.py     Pilot 3 analysis
B_1.npy              trained Brain B weights, shape (4, 36); padded to (4, 42) at runtime
fits_common.py, statsmodels_free.py   curve-fit / stats helpers (no statsmodels dependency)
PILOT3_CODE_IDENTITY.txt              byte-identity record vs Pilot 3
```

Inheritance chain: `t33_base.World` → `t34_world.T34World` → `t34p3_world.P3World` → `t34b_world.BWorld`.
Call flow per lineage: runner loads `B_1.npy`, calls `B.set_params(P.pad_b1_params(b1))`, sets `B.P4 = True`, `B.BRAIN_TWO_PARENT = True`, constructs the world `(seed, arm, gens=…)`, calls `w.run()`, and collects generation records (`recs`) and per-creature rows (`w.lineage`).

### 3.2 File-by-file: what to touch
- **Stable core (don't edit; subclass or copy):** `living_loop_t17.py`, `self_model.py`, `t26_brains.py`, `t30b_family.py`, `t31_family.py`, `t33_base.py`, `t34_world.py`, `t34p3_world.py`.
- **Pattern to copy:** `t34b_world.py` adds behaviour by subclassing and registering new arms in `T.ARMS`/`P.ARMS`, leaving the base files byte-identical. Do the same for your mods so old results stay reproducible.

### 3.3 World & physics contract
- Grid: `SIZE = 12`. Tile ids: EMPTY 0, FOOD 1, HEAT 2, COLD 3, HAZARD 4, WALL 5. Directions `L.DIRS`: N, E, S, W.
- Life: `GEN_STEPS = 400` steps per life; `GROUP = 8` creatures per generation; runner default 25 generations.
- Objects per world: `N_FOOD = 10`, `N_NUT_P3 = 24` uncracked nuts, `N_ROCK = 6`, `N_STICK = 24`.
- Materials (`t34_world.MAT`):

| material | mass | vol | hardness | toughness | porosity | opacity |
|---|---|---|---|---|---|---|
| rock | 3.0 | 2 | 1.0 | 99.0 | 0.15 | 1.0 |
| stick | 1.0 | 1 | 0.4 | 99.0 | 0.60 | 0.35 |
| nut | 0.5 | 1 | 0.3 | 2.0 | 0.90 | 0.10 |
| cracked | 0.5 | 1 | 0.3 | 99.0 | 0.90 | 0.10 |

- Rules, identical for every material, creatures and raiders: push moves the top object of a stack if `PUSH_STRENGTH (3.0) >= mass`; carry if `CARRY_STRENGTH (3.0) >= mass`, costing `CARRY_DRAIN 0.003` battery/step/unit mass. Stack height (sum of volumes): ≤ `CLIMB_FREE 1` walkable, up to `MAX_CLIMB 2` climbable at `CLIMB_COST 0.012`/level, taller blocks; `STACK_CAP 6`. Impact energy `E = mass × hardness`; a loose nut cracks if `E >= toughness`; raider takes `E × HIT_K (0.25)`; creature hit by an object someone else moved takes `E × HIT_K × CREATURE_HIT (0.5)`. Wind drain is multiplied by the product of porosities of stacks on the creature's tile and the upwind neighbour. A stack with opacity ≥ `OPAQUE_AT 1.0` blocks line of sight (`los`).
- Scripted raiders (to be removed for Test 35): `RAID_STARTS (60,150,240,330)`, `RAID_LEN 24`, `N_RAIDERS 1`, `RAIDER_DMG 0.25`, `RAIDER_SIGHT 6`, `RAIDER_HP 1.0`, `STRIKE_COOLDOWN 3`.
- **Determinism:** all RNG streams derive from the seed (`np.random.default_rng(seed)` and seed-derived streams such as `[seed, gen, cid, tag]`; memory placebo uses `[seed, cid+17, 7373]`). Keep this so a seed reproduces exactly regardless of worker scheduling.

### 3.4 Observation / sensor contract
Brain B scores actions with `Q(s,a) = w[class(a)] · phi(s,a)`, classes: moves → row 0, REST → 1, EAT → 2, LOOK → 3 (`w[[0,0,0,0,1,2,3]]`). `Phi` has **one row per action (7 rows)**.

Base `Phi` = **36 columns** (`t26_brains.NF = 36`, `COLS`):

| cols | content |
|---|---|
| 0–3, 35 | action-class one-hot (move/rest/eat/look) + bias |
| 4–9, 33, 34 | destination tile type (empty/food/heat/cold/hazard/wall), standing on hazard |
| 10–12 | temperature sense |
| 13–16, 21, 23 | energy sense (hunger) |
| 17–19 | damage sense |
| 20–24 | place memory |
| 25 | prediction |
| 26–29 | self-model |
| 30–32 | feelings |

Test 34 adds `NF_PRED = 6` predator columns, giving **42**:

| col | feature |
|---|---|
| 36 | `pred_vis` |
| 37 | `pred_prox` |
| 38 | `pred_dest` (destination tile holds a live raider) |
| 39 | `pred_closer` (+1 closer / −1 farther / 0) |
| 40 | `pred_adj` |
| 41 | `pred_hidden` (within sight range but no line of sight) |

Implemented by monkey-patching `B.NB.phi_all = phi_all_pred` in `t34p3_world.py`, which calls the original and concatenates on axis 1; `pad_b1_params` appends 6 zero columns to the (4, 36) weights.

**Rule for new sensors:** append at the end (columns 42, 43, …), never insert or renumber 0–41, and pad the weight matrix with zeros for the new columns. Record the new width in params JSON.

Separate from `Phi`: the Pillar 5 memory context `ctx_vec` is `NF_CTX = 19` features (threat 0–5, cover/materials 6–10, forage/body 11–16, site x,y 17–18).

### 3.5 Action space contract
`L.ACTIONS = ["N", "E", "S", "W", "REST", "EAT", "LOOK"]`, IDs **0 N, 1 E, 2 S, 3 W, 4 REST, 5 EAT, 6 LOOK**; `L.MOVE_ACTS = (0,1,2,3)`. Physical meanings: move = walk, or push an object one tile and step in; LOOK = hands (pick up a portable object if empty-handed, else drop the carried object on a free tile); EAT = eat food or a cracked nut on the current tile; REST = rest. Keep IDs fixed; add new actions only by appending (ID 7+), which also requires extending `Phi` rows and the action-class mapping.

### 3.6 Brain / policy contract
- A creature exposes `context(tiles, body, food_pos) -> dict(Phi=..., body=...)`, `policy(ctx) -> action id`, `q(Phi)` (Brain B), and `learn(...)` / `replay_item(...)`.
- Pillar 5 does **not** replace the policy: `P3World._creature_step` temporarily wraps `c.policy`, and `_policy_with_bias` adds the memory bias to `c.q(ctx["Phi"])`, then applies the repair bonus and epsilon-greedy choice. So a new brain must provide `q(Phi) -> length-7 scores` if you want memory bias to apply, or the wrapper must be adapted.
- To swap in a bigger net / PyTorch / JAX / GPU model: keep `context` output shape `(7, F)` with F ≥ 42 and the same column meanings, return an int in 0..6 from `policy`, keep per-creature `rng`, and keep the runner's setup calls. Brain A (`EvoRNN`) is the existing example of an alternative architecture, but it uses the 36-column `phi_all` path and is not wired into the Test 34 predator channel.
- Brain inheritance: children get weights from parents (`BRAIN_TWO_PARENT`), with noise; know-how is learned, not inherited.

### 3.7 Pillar 5 whole-life memory contract
- Buffer `BUF_CAP = 400`: records every step of the 400-step life, no eviction within life, reset at birth (`_mem_init`). For longer lives raise `BUF_CAP` to at least the lifespan.
- Each step opens an episode; it closes after `WINDOW = 10` steps (or death), storing context, domain, ego-relative action, the next `SEQ_LEN = 3` actions, outcome and salience.
- **Domains:** 0 = foraging/energy, 1 = threat/safety. Domain is 1 when a live raider is within `THREAT_RANGE = 8` or the creature was struck within `RECENT_STRUCK = 12` steps. Outcomes are domain-separated (threat: damage/escape/survival; forage: battery/eating/starvation), salience 1.0–4.0.
- **Recall:** weighted context distance with `W_THREAT`/`W_FORAGE`; top `K_RECALL = 7` within `MATCH_MAX_DIST = 0.40`; needs `MIN_MATCH = 3`; salience-weighted bias per ego action, gain `GAIN_THREAT 1.5` / `GAIN_FORAGE 0.6`, clipped at `BIAS_CLIP 1.5`; best positive lived sequence can start an interruptible soft replay (`SEQ_BONUS_THREAT 1.0`, `SEQ_BONUS_FORAGE 0.5`).
- **Placebo switch:** incremental Fisher-Yates swap of (outcome, salience) within a domain, using the placebo arrays `ep_plac_out`/`ep_plac_sal`. `t34b_world.BWorld` generalises `mem_mode == "placebo"` to per-domain `self.scram[dom]`.
- Memory acts only on kids (not parents), and `mem_mode` is `"off"`, `"on"`, `"placebo"` or `"split"`.

### 3.8 Output & pre-registration contract
Runner CLI: `python code/<runner>.py <outdir> <gens> <seed> [seed ...]`. Writes:
- `<prefix>_generations.csv`: one row per (seed, arm, gen). Leading columns: `seed,arm,gen,survived,deaths_battery,deaths_damage,deaths_temperature,mean_life_steps,...` plus material/raid/action counts, per-wave `w1_`…`w4_` stats, and memory stats (`episodes_stored`, `recall_steps`, `seq_replays`, …).
- `<prefix>_creatures.csv`: one row per creature-life. Leading columns: `seed,arm,gen,cid,alive,death,life_steps,...`. `death` ∈ {`survived`, `battery`, `damage`, `temperature`}; survival = `alive == 1`.
- `<prefix>_params.json`: all uppercase constants, seeds, gens, arms, wall seconds, label, base-code sha256.
- Prefixes: `confirmatory_` (t34c), `dissection_` (t34b).

**Keep these column names and meanings** (append new columns at the end) so the existing `*_analyze.py` scripts and cross-run comparisons keep working.

**Seeds:** integers; each test uses its own fresh block (Test 34 confirmatory 34401–34412, Test 34b 34501–34512, discarded sanity dry-run 99901). Pick an unused block for a new test and list it in `PLAN.md`.

**Lock workflow:**
```
# before running any confirmatory seed
sha256sum PLAN.md code/* logs/*.py > LOCK_SHA256.txt
date '+%Y-%m-%d %H:%M:%S %Z' > LOCK_TIME.txt
# run, then verify
sha256sum -c LOCK_SHA256.txt | tee logs/post_run_sha256_check.txt
```

### 3.9 Quickstart

Requirements: Python 3 with **numpy** and **matplotlib** (`living_loop_t17.py` imports matplotlib). Our runs used `/workspace/ll-venv/bin/python` (Python 3.13, numpy 2.5.5); system `python3` here lacked matplotlib.

```
tar xzf living_loop_starter_for_josh.tar.gz
cd living_loop_starter_for_josh
python3 -m venv .venv && .venv/bin/pip install numpy matplotlib scipy
./smoke_test.sh                 # 1 seed (99901), 2 generations, 4 arms; a few seconds
# full 12-seed Test 34b reproduction (about 5-6 min on 8 cores):
.venv/bin/python code/t34b_run.py results_repro 25 34501 34502 34503 34504 34505 34506 34507 34508 34509 34510 34511 34512
.venv/bin/python code/t34b_analyze.py    # needs scipy; reads ../results relative to code/
```
The runner pools with `min(len(tasks), 8)` workers; raise the 8 in the runner to use more cores. Reproduction should match `reference_results/` exactly if the code is unchanged (deterministic per seed).

### 3.10 Safe places to mod
| Mod | Where | Keep compatible by |
|---|---|---|
| World size | `SIZE` in `living_loop_t17.py` (and ctx normalisation `/ SIZE`, distance caps `/ 12`) | changing via a subclass/config copy; re-check memory matching distances |
| Lifespan | `GEN_STEPS`, `BUF_CAP` | `BUF_CAP >= GEN_STEPS`; raid schedule if raiders stay |
| Population | `GROUP` | per-creature ids/RNG streams |
| GPU/bigger brain | creature class behind `context`/`policy`/`q` | Phi shape and column meanings, action ids |
| Multi-creature shared world (Test 35) | new `World` subclass | remove scripted raiders; predator columns can sense other creatures; keep output columns |
| Richer materials | add entries to `MAT` | general rules only, no type-specific recipes |

Anything that changes columns 0–41, action ids, or output column names breaks compatibility; if you must, bump a version note in `PLAN.md` and tell us.
