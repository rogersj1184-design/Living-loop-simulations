#!/usr/bin/env python3
"""Test 07 - Harder, changing world: offspring and seed code.

Does a seed (parents' learned predictor weights + drive settings + lossy place
memory) TRANSFER functionality to offspring, and does it IMPROVE functionality
across generations?  See ../README.md for the protocol.

Reuses the living-loop creature and world (living_loop.py, frozen copy of the
test-05 code).  Run:  python offspring.py [--pilot] [--ep N]
"""
from __future__ import annotations
import argparse, json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import living_loop as LL
from living_loop import (Creature, Dials, make_world, move_companion, maybe_push,
                         soak_after_push, relocate_type, FOOD, HAZARD, SIZE,
                         GESTATION_STEPS, HIDDEN_KEEP, IN_DIM, OUT_DIM, HIDDEN_START)

ROOT = Path(__file__).resolve().parent.parent

# ---- protocol constants ----
N_GEN = 12             # generations 1..12 (gen 0 = founders who are the first parents)
POP = 8
N_PARENTS = 2
SHIFT_EVERY = 2        # a brand-new random layout every 2 generations (gens 1-2 | 3-4 | 5-6 ...)
EP_LEN = 500           # episode length in life steps (shrunk from 800 in test 05)
MUT_SD = 0.07          # Gaussian mutation sd as a fraction of each array's scale
DIAL_SD = 0.07         # mutation sd on the 3 drive dials (absolute, dials live in 0..1)
MAP_KEEP = 0.8         # lossy ("compressed") place memory: each remembered cell kept w.p. 0.8
CP_FRAC = 0.12         # critical period = first 12% of life
CP_LR = 0.08           # critical-period learning rate (= womb rate)
NORMAL_LR = 0.02       # normal post-womb rate in the existing code
PUSH_P = 0.02          # external shove probability per step
COMPETENT_EATS = 3
CONDS = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]   # F,G,H = open-loop (frozen after birth) twins of C,E,B; D is the twin of A
COND_NAMES = {"A": "Seeded", "B": "Blank", "C": "Clone", "D": "Seeded-open-loop",
              "E": "Seeded, no map (exploratory)"}
SCOUT = dict(curiosity=0.90, caution=0.20, sociability=0.25)
LINEAGE_SEEDS = [2003 + 19 * i for i in range(15)]


def scout_dials(**kw):
    d = dict(SCOUT); d.update(kw)
    return Dials("Scout", d["curiosity"], d["caution"], d["sociability"],
                 feelings=True, closed_loop=True, use_self_model=False)


class OffCreature(Creature):
    """Creature with an optional critical period and an optional 'frozen' (no learning) mode."""
    def __init__(self, dials, rng, boost=False, frozen=False):
        super().__init__(dials, rng)
        self.boost, self.frozen = boost, frozen

    def step(self, tiles, companion):
        if self.phase == "life":
            if self.frozen:
                self.plasticity = 0.0
            elif self.boost and self.life_steps < CP_FRAC * EP_LEN:
                self.plasticity = CP_LR
            else:
                self.plasticity = NORMAL_LR
        if self.frozen:
            k, v, u = self.known.copy(), self.visits.copy(), self.uncertainty.copy()
            a = super().step(tiles, companion)
            self.known, self.visits, self.uncertainty = k, v, u   # nothing is remembered
            return a
        return super().step(tiles, companion)


# ---- seeds ----
def extract_seed(c: Creature):
    m = c.model
    return dict(W1=m.W1.copy(), b1=m.b1.copy(), W2=m.W2.copy(), b2=m.b2.copy(),
                alive=m.alive.copy(),
                dials=np.array([c.dials.curiosity, c.dials.caution, c.dials.sociability]),
                known=c.known.copy())


def apply_seed(c: Creature, s, with_map=True):
    m = c.model
    m.W1, m.b1, m.W2, m.b2 = s["W1"].copy(), s["b1"].copy(), s["W2"].copy(), s["b2"].copy()
    m.alive = s["alive"].copy()
    c._seed_known = s["known"].copy() if with_map else None


def merge_seeds(p1, p2, rng, mutate=True, map_keep=MAP_KEEP, with_map=True):
    """Average two parents' seeds, then add Gaussian mutation (sd = MUT_SD * array RMS)."""
    out = {}
    a1, a2 = p1["alive"], p2["alive"]
    out["alive"] = a1 | a2   # union of surviving hidden units
    w1 = a1.astype(float)[:, None]; w2 = a2.astype(float)[:, None]
    den = np.maximum(w1 + w2, 1.0)
    for k in ("W1", "W2", "b1", "b2"):
        x1, x2 = p1[k], p2[k]
        if k in ("W1", "b1"):      # hidden-unit rows: average over parents that kept the unit
            r1 = w1 if x1.ndim == 2 else w1[:, 0]; r2 = w2 if x2.ndim == 2 else w2[:, 0]
            d = den if x1.ndim == 2 else den[:, 0]
            out[k] = (x1 * r1 + x2 * r2) / d
        elif k == "W2":            # hidden-unit columns
            c1, c2 = a1.astype(float)[None, :], a2.astype(float)[None, :]
            out[k] = (x1 * c1 + x2 * c2) / np.maximum(c1 + c2, 1.0)
        else:
            out[k] = (x1 + x2) / 2
    out["dials"] = (p1["dials"] + p2["dials"]) / 2
    # place memory: agree -> keep; one parent knows -> take it; conflict -> pick one at random
    k1, k2 = p1["known"], p2["known"]
    km = np.where(k1 == k2, k1, np.where(k1 < 0, k2, np.where(k2 < 0, k1, np.where(rng.random(k1.shape) < .5, k1, k2))))
    if mutate:
        for k in ("W1", "W2", "b1", "b2"):
            scale = float(np.sqrt(np.mean(out[k] ** 2))) + 1e-3
            out[k] = out[k] + rng.normal(0, MUT_SD * scale, out[k].shape)
        out["dials"] = np.clip(out["dials"] + rng.normal(0, DIAL_SD, 3), 0.02, 0.98)
        km = np.where(rng.random(km.shape) < map_keep, km, -1)   # lossy compression
    out["known"] = km if with_map else np.full_like(km, -1)
    return out


# ---- one creature's life in the lineage world ----
def live(c: OffCreature, tiles, start, camp, rng, ep_len=EP_LEN):
    comp = camp
    c.reset_body(start, "life")
    if getattr(c, "_seed_known", None) is not None:
        c.known[:] = c._seed_known
    c.praise_on = False
    ttc = None
    for _ in range(ep_len):
        if not c.alive:
            break
        comp = move_companion(camp, comp, tiles, rng)
        c.step(tiles, comp)
        if c.alive and maybe_push(c, tiles, rng, p=PUSH_P):
            c.pushes += 1
            soak_after_push(c, tiles)
        if ttc is None and c.eats >= COMPETENT_EATS:
            ttc = c.life_steps
    return dict(survived=bool(c.alive), eats=int(c.eats), life_steps=int(c.life_steps),
                ttc=int(ttc) if ttc is not None else None,
                competent=ttc is not None,
                mean_battery=float(np.mean(c.trace.battery)) if c.trace.battery else 0.0)


def score(r):
    return 10.0 * r["survived"] + r["eats"] + r["life_steps"] / EP_LEN


N_FOOD = 1   # food tiles
N_HAZ = 10   # hazard tiles


def layout_idx(gen):
    """Gen 0 (founders) and gens 1-2 share layout 0; then a new layout every SHIFT_EVERY generations."""
    return 0 if gen <= 0 else (gen - 1) // SHIFT_EVERY


def make_lineage_world(rng):
    """Like living_loop.make_world('hard') but with configurable food / hazard counts."""
    size = SIZE
    tiles = np.full((size, size), LL.EMPTY, dtype=int)
    tiles[0, :] = tiles[-1, :] = tiles[:, 0] = tiles[:, -1] = LL.WALL
    interior = [(x, y) for x in range(1, size - 1) for y in range(1, size - 1)]
    rng.shuffle(interior)
    i = 0
    for typ, n in ((FOOD, N_FOOD), (LL.HEAT, 4), (LL.COLD, 4), (HAZARD, N_HAZ)):
        for _ in range(n):
            x, y = interior[i]; i += 1
            tiles[y, x] = typ
    start = interior[i]; camp = interior[i + 1]
    return tiles, start, camp


def world_for(lin, gen):
    """Each (lineage, layout index) has its own random layout, identical across conditions."""
    rng = np.random.default_rng([lin, 7919, layout_idx(gen)])
    return make_lineage_world(rng)


def founder_init(lin):
    r = np.random.default_rng(lin * 104729 + 3)
    return dict(W1=r.normal(0, .25, (HIDDEN_START, IN_DIM)), b1=np.zeros(HIDDEN_START),
                W2=r.normal(0, .25, (OUT_DIM, HIDDEN_START)), b2=np.zeros(OUT_DIM))


def run_founders(lin, ep_len=EP_LEN):
    """Gen 0: POP creatures, all grown from ONE lineage ancestor net, each with a womb, then a life."""
    init = founder_init(lin)
    tiles0, start, camp = world_for(lin, 0)
    seeds, res = [], []
    for i in range(POP):
        rng = np.random.default_rng([lin, 0, 0, i])
        c = OffCreature(scout_dials(), rng)
        c.model.W1, c.model.b1, c.model.W2, c.model.b2 = (init[k].copy() for k in ("W1", "b1", "W2", "b2"))
        wt, ws, wc = make_world("womb", rng)
        comp = wc
        c.reset_body(ws, "womb")
        for _ in range(GESTATION_STEPS):
            if not c.alive: break
            comp = move_companion(wc, comp, wt, rng)
            c.step(wt, comp)
        c.leave_womb()
        c.boost = c.frozen = False
        r = live(c, tiles0.copy(), start, camp, rng, ep_len)
        r.update(gen=0, idx=i, lineage=lin, cond="F")
        seeds.append(extract_seed(c)); res.append(r)
    return seeds, res


def pick_parents(seeds, res):
    order = sorted(range(len(res)), key=lambda i: -score(res[i]))[:N_PARENTS]
    return [seeds[i] for i in order], [res[i] for i in order]


def seed_vec(s):
    m = s["alive"]
    return np.concatenate([s["W1"][m].ravel(), s["W2"][:, m].ravel(), s["b1"][m], s["b2"]])


def diversity(creature_seeds):
    """Trait diversity: sd of the three drive dials; mean pairwise distance of predictor weights
    (RMS per parameter, over the units both creatures keep... computed on full masked matrices)."""
    d = np.array([s["dials"] for s in creature_seeds])
    ws = []
    for s in creature_seeds:
        m = s["alive"].astype(float)
        ws.append(np.concatenate([(s["W1"] * m[:, None]).ravel(), (s["W2"] * m[None, :]).ravel()]))
    ws = np.array(ws)
    dist = [np.sqrt(np.mean((ws[i] - ws[j]) ** 2)) for i in range(len(ws)) for j in range(i + 1, len(ws))]
    return dict(dial_sd=float(np.mean(d.std(0))), weight_dist=float(np.mean(dist)),
                mean_curiosity=float(d[:, 0].mean()), mean_caution=float(d[:, 1].mean()),
                mean_sociability=float(d[:, 2].mean()))


def run_condition(args):
    lin, cond, parents0, par_res0, ep_len = args
    parents, par_res = parents0, par_res0
    recs, divs, par_log = [], [], []
    for gen in range(1, N_GEN + 1):
        tiles, start, camp = world_for(lin, gen)
        new_seeds, new_res, birth_seeds = [], [], []
        best = parents[0]
        for i in range(POP):
            rng = np.random.default_rng([lin, 1 + CONDS.index(cond), gen, i])
            if cond == "A":
                s = merge_seeds(parents[0], parents[1], rng); boost, frozen = True, False
            elif cond == "B":
                s = None; boost, frozen = True, False
            elif cond == "C":
                s = {k: (v.copy()) for k, v in best.items()}; boost, frozen = False, False
            elif cond == "D":
                s = merge_seeds(parents[0], parents[1], rng); boost, frozen = False, True
            elif cond == "E":
                s = merge_seeds(parents[0], parents[1], rng, with_map=False); boost, frozen = True, False
            elif cond == "F":   # open-loop twin of C: exact clone, frozen after birth
                s = {k: (v.copy()) for k, v in best.items()}; boost, frozen = False, True
            elif cond == "G":   # open-loop twin of E: seed without map, frozen after birth
                s = merge_seeds(parents[0], parents[1], rng, with_map=False); boost, frozen = False, True
            elif cond == "H":   # open-loop twin of B: blank random init, frozen after birth
                s = None; boost, frozen = False, True
            elif cond in ("I", "J"):   # TRAITS-ONLY: inherited (merged+mutated) dials; fresh random weights, empty map
                s = merge_seeds(parents[0], parents[1], rng, with_map=False); boost, frozen = True, cond == "J"
                if cond == "J": boost = False
            dials = scout_dials() if s is None else scout_dials(curiosity=float(s["dials"][0]),
                                  caution=float(s["dials"][1]), sociability=float(s["dials"][2]))
            c = OffCreature(dials, rng, boost=boost, frozen=frozen)
            if s is not None and cond not in ("I", "J"):
                apply_seed(c, s, with_map=True)
            c.praise_on = False
            c.plasticity = NORMAL_LR
            birth = s if s is not None else extract_seed(c)
            r = live(c, tiles.copy(), start, camp, rng, ep_len)
            r.update(gen=gen, idx=i, lineage=lin, cond=cond,
                     curiosity=float(dials.curiosity), caution=float(dials.caution),
                     sociability=float(dials.sociability))
            new_res.append(r); new_seeds.append(extract_seed(c)); birth_seeds.append(birth)
        recs.extend(new_res)
        dv = diversity(birth_seeds); dv.update(gen=gen, lineage=lin, cond=cond); divs.append(dv)
        # parents' own performance (the pair that produced this generation)
        par_log.append(dict(gen=gen, lineage=lin, cond=cond,
                            parent_survived=float(np.mean([p["survived"] for p in par_res])),
                            parent_ttc=[p["ttc"] for p in par_res],
                            parent_eats=float(np.mean([p["eats"] for p in par_res]))))
        parents, par_res = pick_parents(new_seeds, new_res)
    return recs, divs, par_log


def founders_job(a):
    lin, ep = a
    seeds, res = run_founders(lin, ep)
    parents, par_res = pick_parents(seeds, res)
    return lin, parents, par_res, res


def main():
    global EP_LEN, N_FOOD, N_HAZ, PUSH_P, N_GEN
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--ep", type=int, default=EP_LEN)
    ap.add_argument("--n", type=int, default=15)
    ap.add_argument("--out", default=str(ROOT / "raw_results.json"))
    ap.add_argument("--conds", default="ABCDEFGHIJ")
    ap.add_argument("--food", type=int, default=N_FOOD)
    ap.add_argument("--haz", type=int, default=N_HAZ)
    ap.add_argument("--push", type=float, default=PUSH_P)
    ap.add_argument("--gens", type=int, default=N_GEN)
    a = ap.parse_args()
    EP_LEN = a.ep
    N_FOOD = a.food; N_HAZ = a.haz; PUSH_P = a.push; N_GEN = a.gens
    lins = LINEAGE_SEEDS[:a.n]
    if a.pilot:
        lins = [9001 + 17 * i for i in range(a.n)]   # pilot seeds are disjoint from the final ones
    t0 = time.time()
    with Pool(8) as pool:
        fo = pool.map(founders_job, [(l, a.ep) for l in lins])
        print(f"founders done {time.time()-t0:.0f}s", flush=True)
        jobs = [(l, c, par, pres, a.ep) for (l, par, pres, _) in fo for c in a.conds]
        outs = pool.map(run_condition, jobs, chunksize=1)
    out = dict(config=dict(N_GEN=a.gens, POP=POP, SHIFT_EVERY=SHIFT_EVERY, N_HAZ=a.haz, EP_LEN=a.ep, MUT_SD=MUT_SD,
                           DIAL_SD=DIAL_SD, N_FOOD=a.food, MAP_KEEP=MAP_KEEP, CP_FRAC=CP_FRAC, CP_LR=CP_LR,
                           NORMAL_LR=NORMAL_LR, PUSH_P=PUSH_P, lineages=lins, pilot=a.pilot),
               founders=[r for (_, _, _, rs) in fo for r in rs],
               records=[r for o in outs for r in o[0]],
               diversity=[d for o in outs for d in o[1]],
               parents=[p for o in outs for p in o[2]])
    Path(a.out).write_text(json.dumps(out))
    print(f"done {time.time()-t0:.0f}s, {len(out['records'])} creatures -> {a.out}")


if __name__ == "__main__":
    main()
