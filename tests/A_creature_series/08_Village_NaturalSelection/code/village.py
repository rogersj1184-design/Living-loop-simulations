#!/usr/bin/env python3
"""Test 08 - the Village: natural selection, optional reproduction, inheritance level x loop.

One shared 12x12 world, ~12 founders, NO experimenter-chosen parents and NO fitness function.
The only built-in objective of a creature is homeostasis (energy, integrity, temperature):
its existing loop (sense -> predict -> feel -> act -> update). Reproduction is only a possible
behaviour gated by maturity, energy, cooldown, a nearby willing mate and an inherited drive dial.
Who persists is decided by who stays alive and who chooses to breed.
"""
from __future__ import annotations
import argparse, json, sys, time
from collections import deque
from multiprocessing import Pool
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import living_loop as LL
from living_loop import (Creature, Dials, move_companion, maybe_push, soak_after_push, relocate_type,
                         FOOD, HAZARD, HEAT, COLD, WALL, EMPTY, SIZE, GESTATION_STEPS, EPISODE_CAP,
                         IN_DIM, OUT_DIM, HIDDEN_START, make_world)
import offspring as OF   # merge_seeds / extract_seed from Test 06/07

ROOT = Path(__file__).resolve().parent.parent
# ---- constants ----
T_END = 3000; CHANGE_EVERY = 500
N_FOUNDERS = 12; POP_MAX = 60
N_FOOD_PATCH = 8; PATCH_STOCK = 10; REGROW = 20
N_HEAT, N_COLD, N_HAZ = 4, 4, 4
PUSH_P = 0.02
APPRENTICE = 150
MATURE = 80; COOLDOWN = 100; B_ELIGIBLE = 0.55; REPRO_RATE = 0.30; REPRO_COST = 0.22; CHILD_ENERGY = 0.44
MATE_DIST = 2
CP_STEPS = 60; CP_LR = 0.08; NORMAL_LR = 0.02
MUT_SD = 0.07; DIAL_SD = 0.07; EPI_KEEP = 30
FRESH_WINDOW = 150; NEWBORN_AGE = 100
LOG_EVERY = 25
SCOUT = (0.90, 0.20, 0.25)


def build_layout(rng):
    tiles = np.full((SIZE, SIZE), EMPTY, dtype=int)
    tiles[0, :] = tiles[-1, :] = tiles[:, 0] = tiles[:, -1] = WALL
    cells = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1)]
    rng.shuffle(cells); i = 0
    stock = {}
    for typ, n in ((FOOD, N_FOOD_PATCH), (HEAT, N_HEAT), (COLD, N_COLD), (HAZARD, N_HAZ)):
        for _ in range(n):
            x, y = cells[i]; i += 1; tiles[y, x] = typ
            if typ == FOOD: stock[(x, y)] = PATCH_STOCK
    return tiles, stock


class VCreature(Creature):
    def __init__(self, dials, rng, cid, mode, repro, boost=False, frozen=False):
        super().__init__(dials, rng)
        self.cid, self.mode, self.repro, self.boost, self.frozen = cid, mode, repro, boost, frozen
        self.birth_t = 0; self.death_t = None; self.n_off = 0; self.last_birth = -10**9
        self.anc = None; self.ttc_age = None; self.parents = (None, None); self.fresh_birth = False
        self.rng_b = rng

    def step(self, tiles, companion=None):
        if self.frozen: self.plasticity = 0.0
        elif self.boost and self.life_steps < CP_STEPS: self.plasticity = CP_LR
        else: self.plasticity = NORMAL_LR
        if self.frozen:
            k, v, u = self.known.copy(), self.visits.copy(), self.uncertainty.copy()
            a = super().step(tiles, companion)
            self.known, self.visits, self.uncertainty = k, v, u
            return a
        return super().step(tiles, companion)


def mk_dials(c, cu, ca, so):
    return Dials("Scout", float(cu), float(ca), float(so), feelings=True, closed_loop=True, use_self_model=False)


def make_founders(seed, mode_list, frozen):
    """Identical for every condition with the same seed: womb + 150-step solo apprenticeship in layout 0."""
    lrng = np.random.default_rng([seed, 99, 0])
    tiles0, stock0 = build_layout(lrng)
    init_rng = np.random.default_rng([seed, 98])
    init = dict(W1=init_rng.normal(0, .25, (HIDDEN_START, IN_DIM)), b1=np.zeros(HIDDEN_START),
                W2=init_rng.normal(0, .25, (OUT_DIM, HIDDEN_START)), b2=np.zeros(OUT_DIM))
    reprod = np.linspace(0.03, 0.97, N_FOUNDERS); np.random.default_rng([seed, 97]).shuffle(reprod)
    F = []
    for i in range(N_FOUNDERS):
        rng = np.random.default_rng([seed, 1, i])
        c = VCreature(mk_dials(None, *SCOUT), rng, i, mode_list[i], float(reprod[i]))
        c.model.W1, c.model.b1, c.model.W2, c.model.b2 = (init[k].copy() for k in ("W1", "b1", "W2", "b2"))
        wt, ws, wc = make_world("womb", rng)
        comp = wc; c.reset_body(ws, "womb")
        for _ in range(GESTATION_STEPS):
            if not c.alive: break
            comp = move_companion(wc, comp, wt, rng); c.step(wt, comp)
        c.leave_womb()
        t = tiles0.copy(); st = dict(stock0)
        cells = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if t[y, x] == EMPTY]
        c.reset_body(cells[int(rng.integers(len(cells)))], "life"); c.praise_on = False
        for _ in range(APPRENTICE):
            if not c.alive: break
            e0 = c.eats
            c.step(t, None)
            if c.alive and maybe_push(c, t, rng, p=PUSH_P): soak_after_push(c, t)
            if c.eats > e0 and (c.x, c.y) in st:   # solo apprenticeship: food does not run out
                pass
        # (apprenticeship food is non-depleting, as in tests 05-07)
        if not c.alive:   # a dead founder is replaced by a fresh-living clone state: restart as newborn-blank is unfair, so revive minimal
            c.alive = True; c.death = ""; c.battery = 0.7; c.damage = 0.0; c.temp = 0.5
        c.frozen = frozen
        c.anc = np.zeros(N_FOUNDERS); c.anc[i] = 1.0
        F.append(c)
    return F


def run_village(args):
    seed, level, loop, ttl = args   # level in FULL, TRAITS, NONE, MIX ; loop in LOOP, OPEN
    frozen = loop == "OPEN"
    t0 = time.time()
    if level == "MIX":
        mm = (["FULL"] * 4 + ["TRAITS"] * 4 + ["NONE"] * 4)
        np.random.default_rng([seed, 96]).shuffle(mm)
    else:
        mm = [level] * N_FOUNDERS
    founders = make_founders(seed, mm, frozen)
    vr = np.random.default_rng([seed, 2, 0])          # village world rng (same stream across conditions until behaviour diverges)
    wr = np.random.default_rng([seed, 99, 0])
    tiles, stock = build_layout(wr)                    # same layout 0 as apprenticeship
    layout_rngs = lambda k: np.random.default_rng([seed, 99, k])
    alive = []
    cells = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1)]
    for c in founders:
        c.birth_t = 0; c.x, c.y = cells[int(vr.integers(len(cells)))]
        c.battery = max(c.battery, 0.8); c.damage = 0.0
        alive.append(c)
    everyone = list(founders); next_id = N_FOUNDERS
    regrow = []   # timers
    pop_series, drive_series, mode_series, births_t = [], [], [], []
    last_change = 0; changes = []
    init_dials = np.array([c.repro for c in founders])
    for t in range(T_END):
        # world change
        if t > 0 and t % CHANGE_EVERY == 0:
            k = t // CHANGE_EVERY
            tiles, stock = build_layout(layout_rngs(k)); regrow = []
            last_change = t; changes.append(t)
        # regrow depleted patches
        regrow = [r - 1 for r in regrow]
        for _ in [r for r in regrow if r <= 0]:
            empt = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY]
            if empt:
                x, y = empt[int(vr.integers(len(empt)))]; tiles[y, x] = FOOD; stock[(x, y)] = PATCH_STOCK
        regrow = [r for r in regrow if r > 0]
        # act
        order = list(alive); vr.shuffle(order)
        for c in order:
            if not c.alive: continue
            e0 = c.eats
            c.step(tiles, None)
            if c.alive and maybe_push(c, tiles, vr, p=PUSH_P):
                c.pushes += 1; soak_after_push(c, tiles)
            if c.eats > e0 and c.ttc_age is None and c.eats >= 3: c.ttc_age = c.life_steps
            if c.eats > e0:
                pos = (c.x, c.y)
                if pos in stock:
                    stock[pos] -= 1
                    if stock[pos] <= 0:
                        del stock[pos]; tiles[pos[1], pos[0]] = EMPTY; regrow.append(REGROW)
        # deaths
        still = []
        for c in alive:
            if c.alive: still.append(c)
            else: c.death_t = t
        alive = still
        # reproduction (optional behaviour)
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
                        child = make_child(seed, next_id, lead, other, t, frozen, loop, vr)
                        child.fresh_birth = (t - last_change) < FRESH_WINDOW
                        next_id += 1; alive.append(child); everyone.append(child); births_t.append(t)
                        break
        if t % LOG_EVERY == 0:
            pop_series.append(len(alive))
            drive_series.append(float(np.mean([c.repro for c in alive])) if alive else None)
            mode_series.append({m: sum(1 for c in alive if c.mode == m) for m in ("FULL", "TRAITS", "NONE")})
        if not alive:
            break
    # finalize
    for c in alive: c.death_t = None
    recs = []
    for c in everyone:
        age = (c.death_t if c.death_t is not None else T_END) - c.birth_t
        recs.append(dict(cid=c.cid, mode=c.mode, birth_t=c.birth_t, death_t=c.death_t, age=int(age), mature=bool(c.life_steps >= MATURE),
                         n_off=c.n_off, repro=float(c.repro), eats=int(c.eats), ttc_age=c.ttc_age, fresh=bool(c.fresh_birth),
                         parents=[p for p in c.parents if p is not None], founder=c.cid < N_FOUNDERS))
    anc_alive = np.mean([c.anc for c in alive], axis=0).tolist() if alive else None
    return dict(seed=seed, level=level, loop=loop, pop=pop_series, drive=drive_series, modes=mode_series, recs=recs,
                changes=changes, anc_alive=anc_alive, founder_repro=init_dials.tolist(), founder_modes=mm,
                end_pop=len(alive), extinct_at=(None if alive else t), secs=time.time() - t0)


def make_child(seed, cid, lead, other, t, frozen, loop, vr):
    rng = np.random.default_rng([seed, 5, cid])
    mode = lead.mode
    p1, p2 = lead, other
    mut = lambda x, sd=DIAL_SD: float(np.clip(x + rng.normal(0, sd), 0.02, 0.98))
    if mode == "NONE":
        dials = mk_dials(None, *SCOUT); repro = float(rng.uniform(0.03, 0.97))
    else:
        cu = mut((p1.dials.curiosity + p2.dials.curiosity) / 2); ca = mut((p1.dials.caution + p2.dials.caution) / 2)
        so = mut((p1.dials.sociability + p2.dials.sociability) / 2)
        dials = mk_dials(None, cu, ca, so); repro = mut((p1.repro + p2.repro) / 2)
    c = VCreature(dials, rng, cid, mode, repro, boost=(not frozen), frozen=frozen)
    c.reset_body((lead.x, lead.y), "life"); c.praise_on = False
    c.battery = CHILD_ENERGY; c.birth_t = t; c.parents = (p1.cid, p2.cid)
    c.anc = (p1.anc + p2.anc) / 2
    if mode == "FULL":
        s = OF.merge_seeds(OF.extract_seed(p1), OF.extract_seed(p2), rng, mutate=True, map_keep=1.0, with_map=True)
        m = c.model
        m.W1, m.b1, m.W2, m.b2, m.alive = s["W1"], s["b1"], s["W2"], s["b2"], s["alive"]
        c.known[:] = s["known"]
        epi = list(p1.memory)[-EPI_KEEP:] + list(p2.memory)[-EPI_KEEP:]
        c.memory = deque(epi, maxlen=EPISODE_CAP)
    return c


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=15); ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--levels", default="FULL,TRAITS,NONE,MIX"); ap.add_argument("--loops", default="LOOP,OPEN")
    ap.add_argument("--out", default=str(ROOT / "raw_village.json")); ap.add_argument("--tend", type=int, default=T_END)
    a = ap.parse_args()
    T_END = a.tend
    seeds = [3001 + 23 * i for i in range(a.n)] if not a.pilot else [9501 + 29 * i for i in range(a.n)]
    jobs = [(s, lv, lp, 0) for s in seeds for lv in a.levels.split(",") for lp in a.loops.split(",")]
    t0 = time.time()
    with Pool(8) as p: res = p.map(run_village, jobs, chunksize=1)
    cfg = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, (int, float, tuple))}
    cfg.update(seeds=seeds, pilot=a.pilot)
    Path(a.out).write_text(json.dumps(dict(config=cfg, runs=res)))
    print(f"done {time.time()-t0:.0f}s, {len(res)} villages, mean secs {np.mean([r['secs'] for r in res]):.1f}")
