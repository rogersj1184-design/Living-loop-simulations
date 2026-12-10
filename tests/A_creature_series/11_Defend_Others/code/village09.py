#!/usr/bin/env python3
"""Test 09 - Inherited body traits in the village (builds on Test 08, same rules).

Each creature has a fixed BODY genome (5 traits in [0,1]) on top of its mind (predictor weights,
place memory, episodic buffer, dials). Homeostasis is still the only built-in objective; breeding is
optional and gated; selection is natural. Conditions cross MIND inheritance x BODY inheritance x loop.
"""
from __future__ import annotations
import argparse, json, sys, time
from collections import deque
from multiprocessing import Pool
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import living_loop as LL
from living_loop import (Creature, Dials, move_companion, maybe_push, soak_after_push,
                         FOOD, HAZARD, HEAT, COLD, WALL, EMPTY, SIZE, GESTATION_STEPS, EPISODE_CAP,
                         IN_DIM, OUT_DIM, HIDDEN_START, make_world, DIRS, in_bounds, tile_at)
import offspring as OF

ROOT = Path(__file__).resolve().parent.parent
# ---- village constants (identical to Test 08) ----
T_END = 3000; CHANGE_EVERY = 500
N_FOUNDERS = 12; POP_MAX = 60
N_FOOD_PATCH = 8; PATCH_STOCK = 10; REGROW = 20
N_HEAT, N_COLD, N_HAZ = 4, 4, 4
PUSH_P = 0.02; APPRENTICE = 150
MATURE = 80; COOLDOWN = 100; B_ELIGIBLE = 0.55; REPRO_RATE = 0.30; REPRO_COST = 0.22; CHILD_ENERGY = 0.44
MATE_DIST = 2
CP_STEPS = 60; CP_LR = 0.08; NORMAL_LR = 0.02
MUT_SD = 0.07; DIAL_SD = 0.07; EPI_KEEP = 30
FRESH_WINDOW = 150; NEWBORN_AGE = 100; LOG_EVERY = 25
SCOUT = (0.90, 0.20, 0.25)
# ---- body genome ----
TRAITS = ["metab", "reserve", "heart", "speed", "sense"]
BODY_MUT_SD = 0.05
G_LO, G_HI = 0.10, 0.90       # founders / random bodies are drawn from here (mean 0.5 = neutral body)
SPEED_EXTRA_P = 0.50          # speed gene 1.0 -> 50% chance of a second cell in the same tick
SPEED_EXTRA_COST = 0.03       # absolute energy for that extra cell (a normal move costs ~0.02)
SENSE_COST = 0.003            # absolute energy per step per ring of sensing beyond radius 1


def body_effects(g):
    """Map genes in [0,1] to physiology. Every benefit has a cost (README)."""
    m, r, h, s, q = g
    cap = 0.8 + 0.6 * r                       # reserve: effective tank size (0.8-1.4x)
    burn = (1.3 - 0.6 * m) * (0.85 + 0.3 * r) * (0.90 + 0.20 * h)   # efficiency lowers burn; big tank and tough heart cost energy
    gain = (1.15 - 0.30 * m)                  # efficient metabolism digests less per bite (0.85-1.15x)
    dmg_in = 1.4 - 0.8 * h                    # heart: damage taken (0.6-1.4x)
    dmg_out = 0.7 + 0.6 * h                   # heart: healing speed (0.7-1.3x)
    p_extra = SPEED_EXTRA_P * s
    radius = 1 + int(q * 2.999)               # sensing radius 1, 2 or 3 (Manhattan)
    return dict(cap=cap, burn=burn, gain=gain, dmg_in=dmg_in, dmg_out=dmg_out, p_extra=p_extra, radius=radius)


def build_layout(rng):
    tiles = np.full((SIZE, SIZE), EMPTY, dtype=int)
    tiles[0, :] = tiles[-1, :] = tiles[:, 0] = tiles[:, -1] = WALL
    cells = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1)]
    rng.shuffle(cells); i = 0; stock = {}
    for typ, n in ((FOOD, N_FOOD_PATCH), (HEAT, N_HEAT), (COLD, N_COLD), (HAZARD, N_HAZ)):
        for _ in range(n):
            x, y = cells[i]; i += 1; tiles[y, x] = typ
            if typ == FOOD: stock[(x, y)] = PATCH_STOCK
    return tiles, stock


class VCreature(Creature):
    def __init__(self, dials, rng, cid, mode, repro, body, boost=False, frozen=False):
        super().__init__(dials, rng)
        self.cid, self.mode, self.repro, self.boost, self.frozen = cid, mode, repro, boost, frozen
        self.body = np.array(body, dtype=float); self.fx = body_effects(self.body); self.body_on = False
        self.birth_t = 0; self.death_t = None; self.n_off = 0; self.last_birth = -10**9
        self.anc = None; self.ttc_age = None; self.parents = (None, None); self.fresh_birth = False

    def sense(self, tiles, companion):
        out = super().sense(tiles, companion)
        R = self.fx["radius"] if self.body_on else 1
        if R > 1:   # longer-range sensing: also read tile types out to Manhattan distance R
            for dy in range(-R, R + 1):
                for dx in range(-R, R + 1):
                    if 1 < abs(dx) + abs(dy) <= R:
                        nx, ny = self.x + dx, self.y + dy
                        if in_bounds(nx, ny): self.known[ny, nx] = tile_at(tiles, nx, ny)
        return out

    def step(self, tiles, companion=None):
        if self.frozen: self.plasticity = 0.0
        elif self.boost and self.life_steps < CP_STEPS: self.plasticity = CP_LR
        else: self.plasticity = NORMAL_LR
        if self.frozen:
            k, v, u = self.known.copy(), self.visits.copy(), self.uncertainty.copy()
        b0, d0, x0, y0 = self.battery, self.damage, self.x, self.y
        a = Creature.step(self, tiles, companion)
        if self.frozen:
            self.known, self.visits, self.uncertainty = k, v, u
        if self.body_on and self.alive is not None:
            fx = self.fx
            db = self.battery - b0                      # net energy change this step
            db *= (fx["gain"] if db > 0 else fx["burn"]) / fx["cap"]
            dd = self.damage - d0
            dd *= (fx["dmg_in"] if dd > 0 else fx["dmg_out"])
            self.battery = float(np.clip(b0 + db, 0.0, 1.0)); self.damage = float(np.clip(d0 + dd, 0.0, 1.0))
            if a is not None and a in (0, 1, 2, 3) and (self.x, self.y) != (x0, y0) and self.alive and self.rng.random() < fx["p_extra"]:
                dx, dy = DIRS[a]; nx, ny = self.x + int(dx), self.y + int(dy)
                if tile_at(tiles, nx, ny) != WALL:
                    self.x, self.y = nx, ny
                    self.battery = max(0.0, self.battery - SPEED_EXTRA_COST)
            if fx["radius"] > 1: self.battery = max(0.0, self.battery - SENSE_COST * (fx["radius"] - 1))
            if self.alive: self.check_alive()
        return a


def mk_dials(cu, ca, so):
    return Dials("Scout", float(cu), float(ca), float(so), feelings=True, closed_loop=True, use_self_model=False)

MODES = {"BM": ("FULL", True), "BO": ("NONE", True), "MO": ("FULL", False), "NO": ("NONE", False)}   # mind level, body inherited?


def rand_body(rng): return rng.uniform(G_LO, G_HI, len(TRAITS))


def make_founders(seed, mode_list, frozen, body_override=None):
    lrng = np.random.default_rng([seed, 99, 0]); tiles0, stock0 = build_layout(lrng)
    init_rng = np.random.default_rng([seed, 98])
    init = dict(W1=init_rng.normal(0, .25, (HIDDEN_START, IN_DIM)), b1=np.zeros(HIDDEN_START),
                W2=init_rng.normal(0, .25, (OUT_DIM, HIDDEN_START)), b2=np.zeros(OUT_DIM))
    reprod = np.linspace(0.03, 0.97, N_FOUNDERS); np.random.default_rng([seed, 97]).shuffle(reprod)
    bodies = np.zeros((N_FOUNDERS, len(TRAITS)))        # varied founders: each trait evenly spread over [0.1, 0.9], shuffled
    for j in range(len(TRAITS)):
        col = np.linspace(G_LO, G_HI, N_FOUNDERS); np.random.default_rng([seed, 95, j]).shuffle(col); bodies[:, j] = col
    if body_override is not None: bodies[:] = body_override
    F = []
    for i in range(N_FOUNDERS):
        rng = np.random.default_rng([seed, 1, i])
        c = VCreature(mk_dials(*SCOUT), rng, i, mode_list[i], float(reprod[i]), bodies[i])
        c.model.W1, c.model.b1, c.model.W2, c.model.b2 = (init[k].copy() for k in ("W1", "b1", "W2", "b2"))
        wt, ws, wc = make_world("womb", rng); comp = wc; c.reset_body(ws, "womb")
        for _ in range(GESTATION_STEPS):
            if not c.alive: break
            comp = move_companion(wc, comp, wt, rng); c.step(wt, comp)
        c.leave_womb()
        t = tiles0.copy()
        cells = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if t[y, x] == EMPTY]
        c.reset_body(cells[int(rng.integers(len(cells)))], "life"); c.praise_on = False
        c.body_on = True
        for _ in range(APPRENTICE):
            if not c.alive: break
            c.step(t, None)
            if c.alive and maybe_push(c, t, rng, p=PUSH_P): soak_after_push(c, t)
        if not c.alive:
            c.alive = True; c.death = ""; c.battery = 0.7; c.damage = 0.0; c.temp = 0.5
        c.frozen = frozen
        c.anc = np.zeros(N_FOUNDERS); c.anc[i] = 1.0
        F.append(c)
    return F


def run_village(args):
    seed, design, loop, body_override = args      # design in BM, BO, MO, NO, MIX
    frozen = loop == "OPEN"; t0 = time.time()
    if design == "MIX":
        mm = (["BM"] * 3 + ["BO"] * 3 + ["MO"] * 3 + ["NO"] * 3); np.random.default_rng([seed, 96]).shuffle(mm)
    else:
        mm = [design] * N_FOUNDERS
    founders = make_founders(seed, mm, frozen, body_override)
    vr = np.random.default_rng([seed, 2, 0]); wr = np.random.default_rng([seed, 99, 0])
    tiles, stock = build_layout(wr)
    layout_rngs = lambda k: np.random.default_rng([seed, 99, k])
    cells = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1)]
    alive = []
    for c in founders:
        c.x, c.y = cells[int(vr.integers(len(cells)))]; c.battery = max(c.battery, 0.8); c.damage = 0.0; alive.append(c)
    everyone = list(founders); next_id = N_FOUNDERS; regrow = []
    pop_series, drive_series, mode_series, trait_series = [], [], [], []
    last_change = 0; changes = []
    for t in range(T_END):
        if t > 0 and t % CHANGE_EVERY == 0:
            tiles, stock = build_layout(layout_rngs(t // CHANGE_EVERY)); regrow = []; last_change = t; changes.append(t)
        regrow = [r - 1 for r in regrow]
        for _ in [r for r in regrow if r <= 0]:
            empt = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY]
            if empt:
                x, y = empt[int(vr.integers(len(empt)))]; tiles[y, x] = FOOD; stock[(x, y)] = PATCH_STOCK
        regrow = [r for r in regrow if r > 0]
        order = list(alive); vr.shuffle(order)
        for c in order:
            if not c.alive: continue
            e0 = c.eats; c.step(tiles, None)
            if c.alive and maybe_push(c, tiles, vr, p=PUSH_P): c.pushes += 1; soak_after_push(c, tiles)
            if c.eats > e0 and c.ttc_age is None and c.eats >= 3: c.ttc_age = c.life_steps
            if c.eats > e0:
                pos = (c.x, c.y)
                if pos in stock:
                    stock[pos] -= 1
                    if stock[pos] <= 0: del stock[pos]; tiles[pos[1], pos[0]] = EMPTY; regrow.append(REGROW)
        still = []
        for c in alive:
            if c.alive: still.append(c)
            else: c.death_t = t
        alive = still
        if len(alive) < POP_MAX:
            willing = []
            for c in alive:
                if c.life_steps >= MATURE and (t - c.last_birth) >= COOLDOWN and c.battery >= B_ELIGIBLE:
                    p = REPRO_RATE * c.repro * float(np.clip((c.battery - 0.5) / 0.4, 0, 1)) * (1.0 - c.damage)
                    if vr.random() < p: willing.append(c)
            vr.shuffle(willing); used = set()
            for i, a in enumerate(willing):
                if a.cid in used: continue
                for b in willing[i + 1:]:
                    if b.cid in used: continue
                    if abs(a.x - b.x) + abs(a.y - b.y) <= MATE_DIST:
                        if len(alive) >= POP_MAX: break
                        used.add(a.cid); used.add(b.cid)
                        lead = a if vr.random() < 0.5 else b; other = b if lead is a else a
                        a.battery -= REPRO_COST; b.battery -= REPRO_COST
                        a.last_birth = b.last_birth = t; a.n_off += 1; b.n_off += 1
                        child = make_child(seed, next_id, lead, other, t, frozen)
                        child.fresh_birth = (t - last_change) < FRESH_WINDOW
                        next_id += 1; alive.append(child); everyone.append(child)
                        break
        if t % LOG_EVERY == 0:
            pop_series.append(len(alive))
            drive_series.append(float(np.mean([c.repro for c in alive])) if alive else None)
            mode_series.append({m: sum(1 for c in alive if c.mode == m) for m in MODES})
            trait_series.append([float(np.mean([c.body[j] for c in alive])) for j in range(len(TRAITS))] if alive else None)
        if not alive: break
    for c in alive: c.death_t = None
    recs = []
    for c in everyone:
        age = (c.death_t if c.death_t is not None else T_END) - c.birth_t
        recs.append(dict(cid=c.cid, mode=c.mode, birth_t=c.birth_t, death_t=c.death_t, age=int(age), mature=bool(c.life_steps >= MATURE),
                         n_off=c.n_off, repro=float(c.repro), eats=int(c.eats), ttc_age=c.ttc_age, fresh=bool(c.fresh_birth),
                         body=[float(v) for v in c.body], founder=c.cid < N_FOUNDERS))
    anc_alive = np.mean([c.anc for c in alive], axis=0).tolist() if alive else None
    return dict(seed=seed, design=design, loop=loop, pop=pop_series, drive=drive_series, modes=mode_series, traits=trait_series,
                recs=recs, changes=changes, anc_alive=anc_alive, founder_modes=mm,
                founder_body=[[float(v) for v in c.body] for c in founders],
                end_pop=len(alive), extinct_at=(None if alive else t), secs=time.time() - t0)


def make_child(seed, cid, lead, other, t, frozen):
    rng = np.random.default_rng([seed, 5, cid])
    mode = lead.mode; mind, inherit_body = MODES[mode]
    p1, p2 = lead, other
    mut = lambda x, sd=DIAL_SD: float(np.clip(x + rng.normal(0, sd), 0.02, 0.98))
    if mind == "NONE":
        dials = mk_dials(*SCOUT); repro = float(rng.uniform(0.03, 0.97))
    else:
        dials = mk_dials(mut((p1.dials.curiosity + p2.dials.curiosity) / 2), mut((p1.dials.caution + p2.dials.caution) / 2),
                         mut((p1.dials.sociability + p2.dials.sociability) / 2)); repro = mut((p1.repro + p2.repro) / 2)
    if inherit_body:   # per trait: 50% blend (mean of parents), 50% crossover (one parent's gene), then mutation
        body = np.zeros(len(TRAITS))
        for j in range(len(TRAITS)):
            if rng.random() < 0.5: g = (p1.body[j] + p2.body[j]) / 2
            else: g = p1.body[j] if rng.random() < 0.5 else p2.body[j]
            body[j] = np.clip(g + rng.normal(0, BODY_MUT_SD), 0.0, 1.0)
    else:
        body = rand_body(rng)
    c = VCreature(dials, rng, cid, mode, repro, body, boost=(not frozen), frozen=frozen)
    c.reset_body((lead.x, lead.y), "life"); c.praise_on = False; c.body_on = True
    c.battery = CHILD_ENERGY; c.birth_t = t; c.parents = (p1.cid, p2.cid); c.anc = (p1.anc + p2.anc) / 2
    if mind == "FULL":
        s = OF.merge_seeds(OF.extract_seed(p1), OF.extract_seed(p2), rng, mutate=True, map_keep=1.0, with_map=True)
        m = c.model; m.W1, m.b1, m.W2, m.b2, m.alive = s["W1"], s["b1"], s["W2"], s["b2"], s["alive"]
        c.known[:] = s["known"]
        c.memory = deque(list(p1.memory)[-EPI_KEEP:] + list(p2.memory)[-EPI_KEEP:], maxlen=EPISODE_CAP)
    return c


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=15); ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--designs", default="BM,BO,MO,NO,MIX"); ap.add_argument("--loops", default="LOOP,OPEN")
    ap.add_argument("--out", default=str(ROOT / "raw_body.json")); ap.add_argument("--tend", type=int, default=T_END)
    a = ap.parse_args(); T_END = a.tend
    seeds = [4001 + 31 * i for i in range(a.n)] if not a.pilot else [9801 + 37 * i for i in range(a.n)]
    jobs = [(s, d, lp, None) for s in seeds for d in a.designs.split(",") for lp in a.loops.split(",")]
    t0 = time.time()
    with Pool(8) as p: res = p.map(run_village, jobs, chunksize=1)
    cfg = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, (int, float))}
    cfg.update(seeds=seeds, pilot=a.pilot, traits=TRAITS)
    Path(a.out).write_text(json.dumps(dict(config=cfg, runs=res)))
    print(f"done {time.time()-t0:.0f}s, {len(res)} villages, mean secs {np.mean([r['secs'] for r in res]):.1f}")
