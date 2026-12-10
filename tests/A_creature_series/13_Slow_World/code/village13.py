#!/usr/bin/env python3
"""Test 13 - Slow world: farming and shelter are possible but never named (builds on Test 12's loop + TD learning stack).

Primitive actions (no scripting of what they are for): PICKUP, DROP, DIG (+ the old move/eat/rest/look). Loose SEEDs and BLOCKs lie
around. DIG turns an empty tile into tilled soil. A SEED dropped on tilled soil becomes a sprout that grows into a food CROP after a
delay. Any BLOCKs lying within one tile of a creature reduce its weather energy loss (more blocks = more cover). The world changes
slowly: seasons (weather loss and natural-food regrowth cycle), a slow decline of natural food, slowly drifting heat/cold/hazard
tiles, and rare shocks (cold snap + natural food regrows 3x slower).
"""
from __future__ import annotations
import argparse, json, sys, time
from collections import deque
from multiprocessing import Pool
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import living_loop as LL
from living_loop import (Creature, move_companion, soak_after_push, FOOD, HAZARD, HEAT, COLD, WALL, EMPTY, SIZE, GESTATION_STEPS, EPISODE_CAP,
                         OUT_DIM, HIDDEN_START, make_world, DIRS, in_bounds, tile_at, N_ACT, MOVE_ACTS, viability)
import offspring as OF
import village09 as V9
from village09 import VCreature, build_layout, mk_dials, TRAITS, SCOUT

ROOT = Path(__file__).resolve().parent.parent
T_END = 4000; N_FOUNDERS = 12; POP_MAX = 40
PUSH_P = 0.02; APPRENTICE = 150
MATURE = 80; COOLDOWN = 100; B_ELIGIBLE = 0.55; REPRO_RATE = 0.30; REPRO_COST = 0.22; CHILD_ENERGY = 0.44; MATE_DIST = 2
EPI_KEEP = 30; DIAL_SD = 0.07; BODY_MUT_SD = 0.05; LOG_EVERY = 25
# ---- slow world ----
TILLED, SPROUT, CROP = 6, 7, 8; TILL_LIFE = 150      # untouched tilled soil settles back to plain ground
SEED, BLOCK = 1, 2
N_SEED0, N_BLOCK0 = 6, 10; BLOCK_CAP = 14; SEED_CAP = 12; SEED_FROM_WILD = 0.15; SEED_FROM_CROP = 0.5
GROW = 40; CROP_STOCK = 4
SEASON = 1000                      # one season cycle
W_BASE, W_AMP = 0.002, 0.004       # weather energy loss per tick: base + amp * season
SHOCK_MULT = 2.0; SHOCK_LEN = 100
SHELTER_PER_BLOCK, SHELTER_MAX = 0.15, 0.75
PATCH0, REGROW0 = 10, 10; DECL_STOCK, DECL_REGROW, SEAS_REGROW = 2, 15, 0.5; V9.N_FOOD_PATCH = 12           # 12 natural patches; stock 10 -> 8 and regrowth delay 10 -> 25 ticks (x1..1.5 by season) over the run
DRIFT_EVERY = 100
NA = 10; A_PICK, A_DROP, A_DIG = 7, 8, 9; OBJ_COST = 0.008
EXTRA = 2 + 2 + 3 + 1
LL.IN_DIM = 20 + 4 + 3 + 4 + 1 + NA + EXTRA
# ---- learning layer (as Test 12) ----
NCTX = 3 * 3 * 4 * 2
ALPHA = 0.2; GAMMA = 0.9; LAMBDA = 0.85; R_SCALE = 5.0; W_Q = 1.0; NAV_W = 0.7; INH_MIN = 0.2
HUNCH_W = 0.10; HUNCH_KEEP = 0.5; HUNCH_NOISE = 0.02
DELAY_CREDIT = True                # a planter that later eats its own crop credits the actions that planted it (set by README after pilot)


def shelter_at(objs, x, y):
    n = 0
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if objs.get((x + dx, y + dy)) == BLOCK: n += 1
    return min(SHELTER_MAX, SHELTER_PER_BLOCK * n), n


def ts_of(tiles, x, y):
    t = tile_at(tiles, x, y); return {TILLED: 1, SPROUT: 2, CROP: 3}.get(t, 0)


def ctx_of(c, tiles):
    x, y = c.x, c.y; item = c.objs.get((x, y), 0)
    sh = 1 if shelter_at(c.objs, x, y)[1] >= 2 else 0
    return ((c.hold * 3 + item) * 4 + ts_of(tiles, x, y)) * 2 + sh


CTX_PLANT = ((SEED * 3 + 0) * 4 + 1) * 2 + 0       # carrying a seed on tilled soil
CTX_CROP = ((0 * 3 + 0) * 4 + 3) * 2 + 0           # on a ripe crop
def ctx_idx(hold, item, ts, sh): return ((hold * 3 + item) * 4 + ts) * 2 + sh


class TCreature(VCreature):
    def __init__(self, dials, rng, cid, mode, repro, body, boost=False, frozen=False, imit=0.5):
        super().__init__(dials, rng, cid, mode, repro, body, boost, frozen)
        self.imit = float(imit); self.hold = 0; self.objs = {}; self.crops = {}; self.tilled = {}; self.acts_on = True; self.wx = 0.0; self.gen = 0
        self.Q = np.zeros((NCTX, NA)); self.etr = deque(maxlen=15); self.last_event_ok = False; self.last_event = None; self.eat_info = None
        self.n_pick = self.n_drop = self.n_dig = self.n_plant = self.n_block = self.n_cropbite = 0
        self.saved = 0.0; self.shel_ticks = 0; self.ticks = 0
        self.first_plant_t = None; self.plant_origin = None; self.first_crop_t = None; self.crop_origin = None; self.first_shelter_t = None; self.shelter_origin = None
        self.q0_plant = 0.0; self.q0_crop = 0.0; self.q0_block = 0.0; self.imit_plant = 0; self.imit_crop = 0; self.imit_block = 0; self.imit_updates = 0
        self.plant_chain = []; self.q0norm = 0.0

    def vals(self):
        return (float(self.Q[CTX_PLANT, A_DROP]), float(self.Q[CTX_CROP, 5]), float(max(self.Q[ctx_idx(BLOCK, 0, 0, s), A_DROP] for s in (0, 1))))

    def features(self, tiles, action, x=None, y=None, bat=None, temp=None, dmg=None, skin=None, numb=None):
        base = Creature.features(self, tiles, 0, x, y, bat, temp, dmg, skin, numb)[:-N_ACT]
        act = np.zeros(NA); act[action] = 1.0
        xx = self.x if x is None else x; yy = self.y if y is None else y
        hold = np.zeros(2); item = np.zeros(2); ts = np.zeros(3)
        if self.hold: hold[self.hold - 1] = 1.0
        it = self.objs.get((xx, yy), 0)
        if it: item[it - 1] = 1.0
        k = ts_of(tiles, xx, yy)
        if k: ts[k - 1] = 1.0
        return np.concatenate([base, act, hold, item, ts, [shelter_at(self.objs, xx, yy)[0]]])

    def apply_action(self, tiles, action, companion):
        self.last_event_ok = False; self.eat_info = None; self.dropped_block = False; self.planted = None
        if action == 5:
            if tile_at(tiles, self.x, self.y) == CROP and (self.x, self.y) in self.crops:
                self.battery -= 0.010; self.battery = min(1.0, self.battery + self.eat_gain); self.eats += 1
                self.eat_info = ("crop", (self.x, self.y)); self.last_event_ok = True; return
            return Creature.apply_action(self, tiles, action, companion)
        if action < 7: return Creature.apply_action(self, tiles, action, companion)
        pos = (self.x, self.y); self.battery -= OBJ_COST
        if not self.acts_on: return
        if action == A_PICK:
            if self.hold == 0 and pos in self.objs: self.hold = self.objs.pop(pos); self.n_pick += 1; self.last_event_ok = True
        elif action == A_DROP:
            if self.hold and pos not in self.objs:
                if self.hold == SEED and tile_at(tiles, *pos) == TILLED:
                    tiles[pos[1], pos[0]] = SPROUT; self.crops[pos] = dict(planter=self.cid, t=self.now, stock=CROP_STOCK, ripe=False); self.hold = 0
                    self.n_plant += 1; self.planted = pos
                else:
                    self.objs[pos] = self.hold
                    if self.hold == BLOCK: self.dropped_block = True; self.n_block += 1
                    self.hold = 0
                self.n_drop += 1; self.last_event_ok = True
        elif action == A_DIG:
            if tile_at(tiles, *pos) == EMPTY and pos not in self.objs:
                tiles[pos[1], pos[0]] = TILLED; self.tilled[pos] = self.now; self.n_dig += 1; self.last_event_ok = True

    def choose_action(self, tiles, companion):
        pain, _status, alarm = self.comfort_and_pain()
        reserve = 0.28 + 0.30 * self.dials.caution; hungry = self.battery < reserve
        ctx = ctx_of(self, tiles); here_t = tile_at(tiles, self.x, self.y); item_here = self.objs.get((self.x, self.y), 0)
        food_pos = self._nearest(self._remembered(FOOD)) if self.dials.closed_loop else self._nearest(self._visible_food(tiles))
        nav_target = None; nav_w = 0.0; vp, vc, vb = self.vals()
        if self.hold == SEED and vp > 0.3:
            nav_target = self._nearest(self._remembered(TILLED)); nav_w = NAV_W * float(np.clip(vp, 0, 2))
        elif self.hold == 0 and vc > 0.3 and hungry:
            crop = self._nearest(self._remembered(CROP))
            if crop is not None and (food_pos is None or abs(crop[0] - self.x) + abs(crop[1] - self.y) < abs(food_pos[0] - self.x) + abs(food_pos[1] - self.y)): food_pos = crop
        scores = np.zeros(NA)
        for a in range(NA):
            pred, _ = self.predict(tiles, a)
            p_skin = np.clip(pred[:4], 0, 1); p_bat, p_temp, p_dmg = [float(np.clip(pred[k], 0, 1)) for k in (4, 5, 6)]
            via = viability(p_bat, p_temp, p_dmg); pred_pain = 0.0
            for s in p_skin:
                if s < 0.38: pred_pain += (0.38 - s) / 0.30
                elif s > 0.62: pred_pain += (s - 0.62) / 0.30
            pred_pain = float(np.clip(pred_pain / 4.0, 0, 1)); novelty = 0.0
            if a in MOVE_ACTS:
                dx, dy = DIRS[a]; nx, ny = self.x + int(dx), self.y + int(dy); tt = tile_at(tiles, nx, ny)
                if in_bounds(nx, ny) and tt != WALL:
                    novelty = float(self.uncertainty[ny, nx]) + 0.4 / (1.0 + self.visits[ny, nx])
                    if tt == HAZARD: scores[a] -= 1.2 * self.dials.caution
                    if tt == HEAT or tt == COLD: scores[a] -= 0.35 * self.dials.caution
                else: scores[a] -= 2.0; continue
            cur_w = 0.7 * self.dials.curiosity; cau_w = 0.9 * self.dials.caution; via_w = 1.1
            if self.dials.feelings:
                if self.valence < -0.15 and self.arousal > 0.45:
                    cur_w *= 1.0 - 0.85 * self.arousal; via_w *= 1.0 + 1.8 * self.arousal; cau_w *= 1.0 + 0.6 * self.arousal
                elif self.valence > 0.15 and self.arousal < 0.35: cur_w *= 1.25
            scores[a] += via_w * via + cur_w * novelty - cau_w * (pred_pain + 0.8 * p_dmg + 0.5 * abs(p_temp - 0.5))
            if a in MOVE_ACTS:
                if hungry and food_pos is not None: scores[a] += (1.4 + 0.8 * self.dials.caution) * self._step_closer(a, food_pos)
                elif hungry and food_pos is None: scores[a] += (0.9 + 0.5 * self.dials.caution) * novelty
                if nav_target is not None: scores[a] += nav_w * self._step_closer(a, nav_target)
            if a == 5:
                if here_t == FOOD: scores[a] += 1.6 + (0.8 if hungry else 0.0)
                elif here_t != CROP: scores[a] -= 1.5
            if a == 6:
                if alarm: scores[a] += 2.2
                elif self.recent_pe > 0.12: scores[a] += 0.6 * self.dials.curiosity
                else: scores[a] -= 0.2
            if a == 4:
                if self.damage > 0.15 or abs(self.temp - 0.5) > 0.12: scores[a] += 0.7 + 0.5 * self.dials.caution
                if hungry: scores[a] -= 0.6
            if a == A_PICK and not (self.hold == 0 and item_here): scores[a] -= 1.5
            if a == A_DROP and not (self.hold and not item_here): scores[a] -= 1.5
            if a == A_DIG and not (here_t == EMPTY and not item_here): scores[a] -= 1.5
            if here_t == HAZARD:
                if a in MOVE_ACTS:
                    dx, dy = DIRS[a]; nxt = tile_at(tiles, self.x + int(dx), self.y + int(dy))
                    if nxt not in (WALL, HAZARD): scores[a] += 2.6
                    elif nxt == HAZARD: scores[a] -= 0.8
                else: scores[a] -= 2.0
            if self.praise_on:
                if hungry and a in MOVE_ACTS and food_pos is not None: scores[a] += 0.15 * max(0.0, self._step_closer(a, food_pos))
                if alarm and a == 6: scores[a] += 0.15
                if here_t == FOOD and a == 5: scores[a] += 0.15
            if ctx != 0: scores[a] += W_Q * float(np.clip(self.Q[ctx, a], 0.0, 2.0))
        temp = max(0.12, 0.35 - 0.18 * (self.arousal if self.dials.feelings else 0.2))
        z = scores - scores.max(); p = np.exp(z / temp); p = p / p.sum()
        return int(self.rng.choice(NA, p=p))

    def step(self, tiles, companion=None):
        ctx0 = ctx_of(self, tiles); b0 = self.battery; x0, y0 = self.x, self.y; self.now = self.now_t
        a = super().step(tiles, companion)
        if a is None: return a
        gain = max(0.0, self.battery - b0)
        sh, nb = shelter_at(self.objs, self.x, self.y)
        loss = self.wx * (1.0 - sh); self.battery -= loss; self.saved = self.wx * sh
        self.ticks += 1; self.shel_ticks += int(nb >= 2)
        if self.battery <= 0 and self.alive: self.alive = False; self.death = "battery"
        ctx1 = ctx_of(self, tiles); r = (gain + self.saved) * R_SCALE
        if not self.frozen:
            v1 = 0.0 if ctx1 == 0 else self.Q[ctx1].max()
            delta = r + GAMMA * v1 - self.Q[ctx0, a]
            for e in self.etr: e[2] *= GAMMA * LAMBDA
            if ctx0 != 0: self.etr.append([ctx0, a, 1.0])
            for c_, a_, e_ in self.etr: self.Q[c_, a_] += ALPHA * delta * e_
        self.last_event = (ctx0, a, r, ctx1) if (self.last_event_ok and (a >= 7 or self.eat_info)) else None
        return a


def push(c, tiles, rng, p=PUSH_P):
    if rng.random() >= p: return False
    order = [0, 1, 2, 3]; rng.shuffle(order)
    for a in order:
        dx, dy = DIRS[a]; nx, ny = c.x + int(dx), c.y + int(dy)
        if tile_at(tiles, nx, ny) != WALL: c.x, c.y = nx, ny; return True
    return False


def make_founders(seed, frozen):
    tiles0, _ = build_layout(np.random.default_rng([seed, 99, 0]))
    init_rng = np.random.default_rng([seed, 98])
    init = dict(W1=init_rng.normal(0, .25, (HIDDEN_START, LL.IN_DIM)), b1=np.zeros(HIDDEN_START), W2=init_rng.normal(0, .25, (OUT_DIM, HIDDEN_START)), b2=np.zeros(OUT_DIM))
    reprod = np.linspace(0.03, 0.97, N_FOUNDERS); np.random.default_rng([seed, 97]).shuffle(reprod)
    bodies = np.zeros((N_FOUNDERS, len(TRAITS))); imits = np.linspace(0.03, 0.97, N_FOUNDERS); np.random.default_rng([seed, 93]).shuffle(imits)
    for j in range(len(TRAITS)):
        col = np.linspace(V9.G_LO, V9.G_HI, N_FOUNDERS); np.random.default_rng([seed, 95, j]).shuffle(col); bodies[:, j] = col
    F = []
    for i in range(N_FOUNDERS):
        rng = np.random.default_rng([seed, 1, i])
        c = TCreature(mk_dials(*SCOUT), rng, i, "BM", float(reprod[i]), bodies[i], imit=imits[i]); c.now_t = 0
        c.model.W1, c.model.b1, c.model.W2, c.model.b2 = (init[k].copy() for k in ("W1", "b1", "W2", "b2"))
        wt, ws, wc = make_world("womb", rng); comp = wc; c.reset_body(ws, "womb")
        for _ in range(GESTATION_STEPS):
            if not c.alive: break
            comp = move_companion(wc, comp, wt, rng); c.step(wt, comp)
        c.leave_womb()
        cells = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles0[y, x] == EMPTY]
        c.reset_body(cells[int(rng.integers(len(cells)))], "life"); c.praise_on = False; c.body_on = True
        for _ in range(APPRENTICE):
            if not c.alive: break
            c.step(tiles0.copy(), None)
        if not c.alive: c.alive = True; c.death = ""; c.battery = 0.7; c.damage = 0.0; c.temp = 0.5
        c.hold = 0; c.frozen = frozen; c.anc = np.zeros(N_FOUNDERS); c.anc[i] = 1.0; c.Q[:] = 0.0; c.etr.clear()
        c.n_pick = c.n_drop = c.n_dig = c.n_plant = c.n_block = c.n_cropbite = 0; c.ticks = c.shel_ticks = 0; c.gen = 0
        F.append(c)
    return F


def make_child(seed, cid, lead, other, t, frozen, inherit_q):
    rng = np.random.default_rng([seed, 5, cid]); p1, p2 = lead, other
    mut = lambda x, sd=DIAL_SD: float(np.clip(x + rng.normal(0, sd), 0.02, 0.98))
    dials = mk_dials(mut((p1.dials.curiosity + p2.dials.curiosity) / 2), mut((p1.dials.caution + p2.dials.caution) / 2), mut((p1.dials.sociability + p2.dials.sociability) / 2))
    repro = mut((p1.repro + p2.repro) / 2); body = np.zeros(len(TRAITS))
    for j in range(len(TRAITS)):
        g = (p1.body[j] + p2.body[j]) / 2 if rng.random() < 0.5 else (p1.body[j] if rng.random() < 0.5 else p2.body[j])
        body[j] = np.clip(g + rng.normal(0, BODY_MUT_SD), 0.0, 1.0)
    c = TCreature(dials, rng, cid, "BM", repro, body, boost=(not frozen), frozen=frozen, imit=mut((p1.imit + p2.imit) / 2)); c.now_t = t
    c.reset_body((lead.x, lead.y), "life"); c.praise_on = False; c.body_on = True
    c.battery = CHILD_ENERGY; c.birth_t = t; c.parents = (p1.cid, p2.cid); c.anc = (p1.anc + p2.anc) / 2; c.gen = max(p1.gen, p2.gen) + 1
    s = OF.merge_seeds(OF.extract_seed(p1), OF.extract_seed(p2), rng, mutate=True, map_keep=1.0, with_map=True)
    m = c.model; m.W1, m.b1, m.W2, m.b2, m.alive = s["W1"], s["b1"], s["W2"], s["b2"], s["alive"]
    c.known[:] = s["known"]; c.memory = deque(list(p1.memory)[-EPI_KEEP:] + list(p2.memory)[-EPI_KEEP:], maxlen=EPISODE_CAP)
    if inherit_q == "full": c.Q = (p1.Q + p2.Q) / 2.0
    elif inherit_q == "hunch":        # faint, lossy gut feeling: ~HUNCH_W of the parents' average values, only for a random half of the situations, plus noise
        keep = (rng.random(NCTX) < HUNCH_KEEP)[:, None]
        c.Q = HUNCH_W * keep * ((p1.Q + p2.Q) / 2.0 + rng.normal(0, HUNCH_NOISE, (NCTX, NA)))
    c.q0_plant, c.q0_crop, c.q0_block = c.vals(); c.q0norm = float(np.abs(c.Q).sum() / max(1, (c.Q != 0).sum()))
    return c


CONDS = {"LOOP-FULL": (True, False, "full", True), "LOOP-HUNCH": (True, False, "hunch", True), "LOOP-NOINH": (True, False, None, True), "NOLOOP": (True, True, "full", True), "LOOP-NOACT": (False, False, "full", True), "LOOP-NODELAY": (True, False, "full", False)}   # actions on, frozen, Q inheritance mode


def kin_rel(a_id, b_id, parents):
    if a_id == b_id: return "self"
    pa, pb = set(parents.get(a_id, ())), set(parents.get(b_id, ()))
    if a_id in pb or b_id in pa or (pa & pb): return "kin"
    return "other"


def run_village(args):
    seed, cond = args; acts_on, frozen, inh, delay_on = CONDS[cond]; t0 = time.time()
    founders = make_founders(seed, frozen)
    vr = np.random.default_rng([seed, 2, 0]); wr = np.random.default_rng([seed, 99, 0]); ir = np.random.default_rng([seed, 97, 7]); sr = np.random.default_rng([seed, 96, 3])
    tiles, stock = build_layout(wr)
    shocks = []
    for k in range(1000, T_END, 1000):
        if sr.random() < 0.6: shocks.append(int(k + sr.integers(100, 900)))
    objs = {}
    if acts_on:
        e = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY]; ir.shuffle(e)
        for i in range(N_SEED0): objs[e[i]] = SEED
    if True:
        e = e if acts_on else [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY]
        if not acts_on: ir.shuffle(e)
        for i in range(N_BLOCK0): objs[e[N_SEED0 + i]] = BLOCK
    crops = {}; tilled = {}; parents = {c.cid: () for c in founders}
    cells = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1)]
    alive = []
    for c in founders: c.x, c.y = cells[int(vr.integers(len(cells)))]; c.battery = max(c.battery, 0.8); c.damage = 0.0; alive.append(c)
    everyone = list(founders); next_id = N_FOUNDERS; regrow = []
    pop_s, shel_s, crop_s, food_s = [], [], [], []
    plant_ev, bite_ev, block_ev, produced = [], [], [], 0
    for t in range(T_END):
        season = 0.5 * (1 - np.cos(2 * np.pi * t / SEASON)); shock = any(s <= t < s + SHOCK_LEN for s in shocks)
        wx = (W_BASE + W_AMP * season) * (SHOCK_MULT if shock else 1.0); frac = t / T_END
        if t > 0 and t % DRIFT_EVERY == 0:      # slow drift: one danger tile moves
            sp = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] in (HEAT, COLD, HAZARD)]
            em = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY and (x, y) not in objs]
            if sp and em:
                a = sp[int(wr.integers(len(sp)))]; b = em[int(wr.integers(len(em)))]; tiles[b[1], b[0]] = tiles[a[1], a[0]]; tiles[a[1], a[0]] = EMPTY
        if acts_on and t % 100 == 0 and sum(1 for v in objs.values() if v == BLOCK) < BLOCK_CAP:
            em = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY and (x, y) not in objs]
            if em: objs[em[int(ir.integers(len(em)))]] = BLOCK
        if t % 10 == 0:
            for pos, t_ in list(tilled.items()):
                if tiles[pos[1], pos[0]] != TILLED: del tilled[pos]
                elif t - t_ >= TILL_LIFE: tiles[pos[1], pos[0]] = EMPTY; del tilled[pos]
        # crops grow
        for pos, cr in list(crops.items()):
            if not cr["ripe"] and t - cr["t"] >= GROW: cr["ripe"] = True; tiles[pos[1], pos[0]] = CROP; produced += cr["stock"]
        # natural food regrowth (slow decline, seasonal, halted in shocks)
        delay = int((REGROW0 + DECL_REGROW * frac) * (1 + SEAS_REGROW * season) * (3 if shock else 1))
        regrow = [(r - 1, p) for r, p in regrow]
        if True:
            for r_, p_ in [q for q in regrow if q[0] <= 0]:     # patches regrow where they were (vegetation), else somewhere free
                if tiles[p_[1], p_[0]] == EMPTY: x, y = p_
                else:
                    em = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY]
                    if not em: continue
                    x, y = em[int(vr.integers(len(em)))]
                tiles[y, x] = FOOD; stock[(x, y)] = max(3, int(round(PATCH0 - DECL_STOCK * frac)))
            regrow = [q for q in regrow if q[0] > 0]
        order = list(alive); vr.shuffle(order)
        for c in order:
            if not c.alive: continue
            c.objs = objs; c.crops = crops; c.tilled = tilled; c.acts_on = acts_on; c.wx = wx; c.now_t = t; e0 = c.eats; ts0 = (c.x, c.y)
            c.step(tiles, None); epos = (c.x, c.y)
            if c.alive and push(c, tiles, vr): c.pushes += 1; soak_after_push(c, tiles)
            if c.planted:
                plant_ev.append((t, c.cid, c.planted)); 
                if c.first_plant_t is None:
                    c.first_plant_t = t; v = c.q0_plant
                    c.plant_origin = "inherited" if v > INH_MIN else ("imitated" if c.imit_plant > 0 else "self")
                if delay_on: crops[c.planted]["chain"] = [list(e) for e in c.etr]
            if c.dropped_block:
                sh, nb = shelter_at(objs, c.x, c.y)
                block_ev.append((t, c.cid, nb))
                if nb >= 3 and c.first_shelter_t is None:
                    c.first_shelter_t = t; c.shelter_origin = "inherited" if c.q0_block > INH_MIN else ("imitated" if c.imit_block > 0 else "self")
            if c.eats > e0:
                if c.eat_info and c.eat_info[0] == "crop":
                    pos = c.eat_info[1]; cr = crops.get(pos)
                    if cr is not None:
                        rel = kin_rel(c.cid, cr["planter"], parents); bite_ev.append((t, c.cid, cr["planter"], rel)); c.n_cropbite += 1
                        if c.first_crop_t is None:
                            c.first_crop_t = t; c.crop_origin = "inherited" if c.q0_crop > INH_MIN else ("imitated" if c.imit_crop > 0 else "self")
                        if delay_on and cr["planter"] == c.cid and cr.get("chain") and not c.frozen:   # the planter eats its own crop: credit what it did to get here
                            for c_, a_, e_ in cr["chain"]: c.Q[c_, a_] += ALPHA * (1.7 - c.Q[c_, a_]) * e_ * 0.5
                        cr["stock"] -= 1
                        if cr["stock"] <= 0:
                            del crops[pos]; tiles[pos[1], pos[0]] = TILLED; tilled[pos] = t
                            if ir.random() < SEED_FROM_CROP and pos not in objs and sum(1 for v in objs.values() if v == SEED) < SEED_CAP: objs[pos] = SEED
                else:
                    pos = epos
                    if pos in stock:
                        stock[pos] -= 1
                        if acts_on and ir.random() < SEED_FROM_WILD and pos not in objs and sum(1 for v in objs.values() if v == SEED) < SEED_CAP: objs[pos] = SEED
                        if stock[pos] <= 0: del stock[pos]; tiles[pos[1], pos[0]] = EMPTY; regrow.append((delay, pos))
            ev = c.last_event
            if ev is not None and not frozen:
                ctx0, a, r, ctx1 = ev; crop_eat = c.eat_info is not None
                for o in alive:
                    if o is c or o.frozen or not o.alive or abs(o.x - c.x) + abs(o.y - c.y) > 3: continue
                    v1 = 0.0 if ctx1 == 0 else o.Q[ctx1].max()
                    o.Q[ctx0, a] += ALPHA * o.imit * (r + GAMMA * v1 - o.Q[ctx0, a]); o.imit_updates += 1
                    if a == A_DROP and ctx0 == CTX_PLANT: o.imit_plant += 1
                    if crop_eat: o.imit_crop += 1
                    if a == A_DROP and ctx0 // 8 == BLOCK * 1 and False: pass
                    if a == A_DROP and (ctx0 // 24) == BLOCK: o.imit_block += 1
        still = []
        for c in alive:
            if c.alive: still.append(c)
            else:
                c.death_t = t
                if c.hold and (c.x, c.y) not in objs and acts_on: objs[(c.x, c.y)] = c.hold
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
                        used.add(a.cid); used.add(b.cid); lead = a if vr.random() < 0.5 else b; other = b if lead is a else a
                        a.battery -= REPRO_COST; b.battery -= REPRO_COST; a.last_birth = b.last_birth = t; a.n_off += 1; b.n_off += 1
                        child = make_child(seed, next_id, lead, other, t, frozen, inh); parents[next_id] = (lead.cid, other.cid)
                        next_id += 1; alive.append(child); everyone.append(child); break
        if t % LOG_EVERY == 0:
            pop_s.append(len(alive)); shel_s.append(sum(1 for c in alive if shelter_at(objs, c.x, c.y)[1] >= 2)); crop_s.append(sum(1 for cr in crops.values() if cr["ripe"])); food_s.append(len(stock))
        if not alive: break
    for c in alive: c.death_t = None
    recs = [dict(cid=c.cid, death=c.death, gen=c.gen, birth_t=c.birth_t, death_t=c.death_t, age=int((c.death_t if c.death_t is not None else T_END) - c.birth_t), n_off=c.n_off, parents=list(parents.get(c.cid, ())),
                 n_plant=c.n_plant, n_dig=c.n_dig, n_block=c.n_block, n_cropbite=c.n_cropbite, n_pick=c.n_pick, first_plant_t=c.first_plant_t, plant_origin=c.plant_origin,
                 first_crop_t=c.first_crop_t, crop_origin=c.crop_origin, first_shelter_t=c.first_shelter_t, shelter_origin=c.shelter_origin, imit=c.imit,
                 ticks=c.ticks, shel_ticks=c.shel_ticks, q0=[round(c.q0_plant, 3), round(c.q0_crop, 3), round(c.q0_block, 3)], q0norm=round(c.q0norm, 4)) for c in everyone]
    return dict(seed=seed, cond=cond, pop=pop_s, sheltered=shel_s, ripe=crop_s, food=food_s, plants=plant_ev, bites=bite_ev, blocks=block_ev, produced=produced, shocks=shocks, recs=recs,
                end_pop=len(alive), extinct_at=(None if alive else t), secs=time.time() - t0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=12); ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--conds", default=",".join(CONDS)); ap.add_argument("--out", default=str(ROOT / "raw_slow.json")); ap.add_argument("--tend", type=int, default=T_END)
    a = ap.parse_args(); T_END = a.tend
    seeds = [7001 + 53 * i for i in range(a.n)] if not a.pilot else [9301 + 59 * i for i in range(a.n)]
    jobs = [(s, c) for s in seeds for c in a.conds.split(",")]; t0 = time.time()
    with Pool(8) as p: res = p.map(run_village, jobs, chunksize=1)
    cfg = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, (int, float))}; cfg.update(seeds=seeds, pilot=a.pilot)
    Path(a.out).write_text(json.dumps(dict(config=cfg, runs=res), default=lambda o: o.item() if hasattr(o, 'item') else list(o)))
    print(f"done {time.time()-t0:.0f}s, {len(res)} villages, mean secs {np.mean([r['secs'] for r in res]):.1f}")
