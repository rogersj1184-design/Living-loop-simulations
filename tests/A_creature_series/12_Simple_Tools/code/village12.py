#!/usr/bin/env python3
"""Test 12 - Simple 2D tools in the Test 09 village (BODY+MIND inheritance, no stealing, no social actions).

New world objects: loose STICKs and STONEs (items), impassable FRUIT tiles (food you cannot walk into) and MOUND tiles
(buried food). New actions: PICKUP, DROP, COMBINE (carry one item; COMBINE merges the carried item with an item lying on the
same tile into a tool: stick+stone = REACH tool, stone+stone = DIGGER). A REACH tool lets EAT draw from an adjacent FRUIT tile,
a DIGGER lets EAT draw from the MOUND under the creature. Nothing tells a creature to use them: it must discover, through the
loop, that these actions in these contexts lead to energy. The loop = the predictor (one-step: action+context -> battery) plus a
small tabular TD value table over (carried item, item here, fruit adjacent, on mound, on food) x action, rewarded only by the
change in its own battery (homeostasis). The table is part of the inheritable mind; an inherited 'imitation' dial sets how much a
creature learns from watching neighbours do tool actions.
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
T_END = 3000; CHANGE_EVERY = 500; N_FOUNDERS = 12; POP_MAX = 60
PUSH_P = 0.02; APPRENTICE = 150
MATURE = 80; COOLDOWN = 100; B_ELIGIBLE = 0.55; REPRO_RATE = 0.30; REPRO_COST = 0.22; CHILD_ENERGY = 0.44; MATE_DIST = 2
EPI_KEEP = 30; DIAL_SD = 0.07; BODY_MUT_SD = 0.05; FRESH_WINDOW = 150; LOG_EVERY = 25
PATCH_STOCK = 10; REGROW = 20
# ---- tools world ----
FRUIT, MOUND = 6, 7
STICK, STONE, REACH, DIGGER = 1, 2, 3, 4
N_STICK, N_STONE = 8, 8; ITEM_CAP = 16; ITEM_EVERY = 25
N_FRUIT, N_MOUND = 4, 3; SRC_STOCK = 10
NA = 10; A_PICK, A_DROP, A_COMB = 7, 8, 9; OBJ_COST = 0.008
EXTRA = 10
NEW_IN = 20 + 4 + 3 + 4 + 1 + NA + EXTRA
LL.IN_DIM = NEW_IN                    # the predictor's input grows by the new actions + object features
# ---- learning layer ----
NCTX = 5 * 5 * 2 * 2 * 2
ALPHA = 0.2; GAMMA = 0.9; LAMBDA = 0.85; R_SCALE = 5.0; W_Q = 1.0; NAV_W = 0.7; INH_MIN = 0.2


def ctx_of(c, tiles):
    x, y = c.x, c.y
    hold = c.hold; item = c.objs.get((x, y), 0)
    adjf = int(any(tile_at(tiles, x + int(dx), y + int(dy)) == FRUIT for dx, dy in DIRS))
    mound = int(tile_at(tiles, x, y) == MOUND); food = int(tile_at(tiles, x, y) == FOOD)
    return (((hold * 5 + item) * 2 + adjf) * 2 + mound) * 2 + food


CTX_REACH_EAT = (((REACH * 5 + 0) * 2 + 1) * 2 + 0) * 2 + 0
CTX_DIG_EAT = (((DIGGER * 5 + 0) * 2 + 0) * 2 + 1) * 2 + 0


class TCreature(VCreature):
    def __init__(self, dials, rng, cid, mode, repro, body, boost=False, frozen=False, imit=0.5):
        super().__init__(dials, rng, cid, mode, repro, body, boost, frozen)
        self.imit = float(imit); self.hold = 0; self.objs = {}; self.stock = {}
        self.Q = np.zeros((NCTX, NA)); self.etr = deque(maxlen=15); self.last_eat_pos = None; self.tool_eat_now = None; self.last_tool_event = None
        self.n_pick = self.n_comb = self.n_reach_eat = self.n_dig_eat = self.n_drop = 0
        self.tool_first_t = None; self.origin = None; self.q0 = 0.0; self.imit_tool_credit = 0; self.imit_updates = 0

    def tool_value(self): return float(max(self.Q[CTX_REACH_EAT, 5], self.Q[CTX_DIG_EAT, 5]))

    # ---- inputs ----
    def features(self, tiles, action, x=None, y=None, bat=None, temp=None, dmg=None, skin=None, numb=None):
        base = Creature.features(self, tiles, 0, x, y, bat, temp, dmg, skin, numb)[:-N_ACT]
        act = np.zeros(NA); act[action] = 1.0
        xx = self.x if x is None else x; yy = self.y if y is None else y
        hold = np.zeros(4); item = np.zeros(4)
        if self.hold: hold[self.hold - 1] = 1.0
        it = self.objs.get((xx, yy), 0)
        if it: item[it - 1] = 1.0
        adjf = float(any(tile_at(tiles, xx + int(dx), yy + int(dy)) == FRUIT for dx, dy in DIRS))
        mound = float(tile_at(tiles, xx, yy) == MOUND)
        return np.concatenate([base, act, hold, item, [adjf, mound]])

    # ---- acting ----
    def tool_source(self, tiles):
        if self.hold == REACH:
            for dx, dy in DIRS:
                p = (self.x + int(dx), self.y + int(dy))
                if tile_at(tiles, p[0], p[1]) == FRUIT and self.stock.get(p, 0) > 0: return p, "reach"
        elif self.hold == DIGGER:
            p = (self.x, self.y)
            if tile_at(tiles, p[0], p[1]) == MOUND and self.stock.get(p, 0) > 0: return p, "dig"
        return None, None

    def apply_action(self, tiles, action, companion):
        self.last_eat_pos = None; self.tool_eat_now = None; self.last_tool_event_ok = False
        if action in MOVE_ACTS:
            dx, dy = DIRS[action]
            if tile_at(tiles, self.x + int(dx), self.y + int(dy)) == FRUIT:
                self.battery -= self.move_drain; self.temp += 0.008; return
            return Creature.apply_action(self, tiles, action, companion)
        if action == 5:
            if tile_at(tiles, self.x, self.y) == FOOD: return Creature.apply_action(self, tiles, action, companion)
            p, kind = self.tool_source(tiles)
            if p is not None:
                self.battery -= 0.010; self.battery = min(1.0, self.battery + self.eat_gain); self.eats += 1
                self.last_eat_pos = p; self.tool_eat_now = kind; self.last_tool_event_ok = True; return
            return Creature.apply_action(self, tiles, action, companion)
        if action < 7: return Creature.apply_action(self, tiles, action, companion)
        pos = (self.x, self.y); self.battery -= OBJ_COST
        if action == A_PICK:
            if self.hold == 0 and pos in self.objs: self.hold = self.objs.pop(pos); self.n_pick += 1; self.last_tool_event_ok = True
        elif action == A_DROP:
            if self.hold and pos not in self.objs: self.objs[pos] = self.hold; self.hold = 0; self.n_drop += 1; self.last_tool_event_ok = True
        elif action == A_COMB:
            it = self.objs.get(pos, 0)
            if self.hold in (STICK, STONE) and it in (STICK, STONE):
                rec = {frozenset((STICK, STONE)): REACH}.get(frozenset((self.hold, it)))
                if self.hold == STONE and it == STONE: rec = DIGGER
                if rec:
                    del self.objs[pos]; self.hold = rec; self.n_comb += 1; self.last_tool_event_ok = True
                    self.comb_now = rec

    def choose_action(self, tiles, companion):
        pain, _status, alarm = self.comfort_and_pain()
        food_pos = self._nearest(self._remembered(FOOD)) if self.dials.closed_loop else self._nearest(self._visible_food(tiles))
        reserve = 0.28 + 0.30 * self.dials.caution; hungry = self.battery < reserve
        scores = np.zeros(NA); ctx = ctx_of(self, tiles); here_t = tile_at(tiles, self.x, self.y)
        item_here = self.objs.get((self.x, self.y), 0)
        # knowledge-gated navigation: only a creature whose learned value for 'eat with this tool' is positive heads for the source
        nav_target = None; nav_w = 0.0
        if self.hold == REACH:
            v = self.Q[CTX_REACH_EAT, 5]
            if v > 0.3: nav_target = self._nearest(self._remembered(FRUIT)); nav_w = NAV_W * float(np.clip(v, 0, 2))
        elif self.hold == DIGGER:
            v = self.Q[CTX_DIG_EAT, 5]
            if v > 0.3: nav_target = self._nearest(self._remembered(MOUND)); nav_w = NAV_W * float(np.clip(v, 0, 2))
        for a in range(NA):
            pred, _ = self.predict(tiles, a)
            p_skin = np.clip(pred[:4], 0, 1); p_bat, p_temp, p_dmg = [float(np.clip(pred[k], 0, 1)) for k in (4, 5, 6)]
            via = viability(p_bat, p_temp, p_dmg)
            pred_pain = 0.0
            for s in p_skin:
                if s < 0.38: pred_pain += (0.38 - s) / 0.30
                elif s > 0.62: pred_pain += (s - 0.62) / 0.30
            pred_pain = float(np.clip(pred_pain / 4.0, 0, 1))
            novelty = 0.0
            if a in MOVE_ACTS:
                dx, dy = DIRS[a]; nx, ny = self.x + int(dx), self.y + int(dy)
                tt = tile_at(tiles, nx, ny)
                if in_bounds(nx, ny) and tt != WALL and tt != FRUIT:
                    novelty = float(self.uncertainty[ny, nx]) + 0.4 / (1.0 + self.visits[ny, nx])
                    if tt == HAZARD: scores[a] -= 1.2 * self.dials.caution
                    if tt == HEAT or tt == COLD: scores[a] -= 0.35 * self.dials.caution
                else:
                    scores[a] -= 2.0; continue
            cur_w = 0.7 * self.dials.curiosity; cau_w = 0.9 * self.dials.caution; soc_w = 0.8 * self.dials.sociability; via_w = 1.1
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
                elif self.tool_source(tiles)[0] is None: scores[a] -= 1.5
            if a == 6:
                if alarm: scores[a] += 2.2
                elif self.recent_pe > 0.12: scores[a] += 0.6 * self.dials.curiosity
                else: scores[a] -= 0.2
            if a == 4:
                if self.damage > 0.15 or abs(self.temp - 0.5) > 0.12: scores[a] += 0.7 + 0.5 * self.dials.caution
                if hungry: scores[a] -= 0.6
            if a == A_PICK and not (self.hold == 0 and item_here): scores[a] -= 1.5
            if a == A_DROP and not (self.hold and not item_here): scores[a] -= 1.5
            if a == A_COMB and not (self.hold in (STICK, STONE) and item_here in (STICK, STONE)): scores[a] -= 1.5
            if here_t == HAZARD:
                if a in MOVE_ACTS:
                    dx, dy = DIRS[a]; nxt = tile_at(tiles, self.x + int(dx), self.y + int(dy))
                    if nxt not in (WALL, HAZARD, FRUIT): scores[a] += 2.6
                    elif nxt == HAZARD: scores[a] -= 0.8
                else: scores[a] -= 2.0
            if self.praise_on:
                if hungry and a in MOVE_ACTS and food_pos is not None: scores[a] += 0.15 * max(0.0, self._step_closer(a, food_pos))
                if alarm and a == 6: scores[a] += 0.15
                if here_t == FOOD and a == 5: scores[a] += 0.15
            if (ctx >> 1) != 0: scores[a] += W_Q * float(np.clip(self.Q[ctx, a], 0.0, 2.0))   # learned values only matter where a tool-relevant thing is present
        temp = max(0.12, 0.35 - 0.18 * (self.arousal if self.dials.feelings else 0.2))
        z = scores - scores.max(); p = np.exp(z / temp); p = p / p.sum()
        return int(self.rng.choice(NA, p=p))

    def step(self, tiles, companion=None):
        self.comb_now = None
        ctx0 = ctx_of(self, tiles); b0 = self.battery; x0, y0 = self.x, self.y
        a = super().step(tiles, companion)
        if a is None: return a
        if tile_at(tiles, self.x, self.y) == FRUIT: self.x, self.y = x0, y0
        ctx1 = ctx_of(self, tiles); r = max(0.0, self.battery - b0) * R_SCALE      # reward = energy GAINED (no penalty for ordinary costs)
        if not self.frozen:
            v1 = 0.0 if (ctx1 >> 1) == 0 else self.Q[ctx1].max()
            delta = r + GAMMA * v1 - self.Q[ctx0, a]
            for e in self.etr: e[2] *= GAMMA * LAMBDA
            if (ctx0 >> 1) != 0: self.etr.append([ctx0, a, 1.0])
            for c_, a_, e_ in self.etr: self.Q[c_, a_] += ALPHA * delta * e_
        self.last_tool_event = (ctx0, a, r, ctx1) if (self.last_tool_event_ok and (a >= 7 or self.tool_eat_now)) else None
        return a


def push(c, tiles, rng, p=PUSH_P):
    if rng.random() >= p: return False
    order = [0, 1, 2, 3]; rng.shuffle(order)
    for a in order:
        dx, dy = DIRS[a]; nx, ny = c.x + int(dx), c.y + int(dy)
        if tile_at(tiles, nx, ny) not in (WALL, FRUIT): c.x, c.y = nx, ny; return True
    return False


def layout(seed, k, tools_on):
    rng = np.random.default_rng([seed, 99, k]); tiles, stock = build_layout(rng)
    r2 = np.random.default_rng([seed, 98, k, 1])
    empt = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY]; r2.shuffle(empt); i = 0
    for typ, n in ((FRUIT, N_FRUIT), (MOUND, N_MOUND)):
        for _ in range(n):
            x, y = empt[i]; i += 1; tiles[y, x] = typ; stock[(x, y)] = SRC_STOCK
    objs = {}
    if tools_on:
        for typ, n in ((STICK, N_STICK), (STONE, N_STONE)):
            for _ in range(n):
                x, y = empt[i]; i += 1; objs[(x, y)] = typ
    return tiles, stock, objs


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
        c = TCreature(mk_dials(*SCOUT), rng, i, "BM", float(reprod[i]), bodies[i], imit=imits[i])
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
        c.hold = 0; c.frozen = frozen; c.anc = np.zeros(N_FOUNDERS); c.anc[i] = 1.0
        c.Q[:] = 0.0                   # founders start with no tool knowledge (they never saw items); apprenticeship Q about eating is dropped
        c.n_pick = c.n_comb = c.n_reach_eat = c.n_dig_eat = c.n_drop = 0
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
    c = TCreature(dials, rng, cid, "BM", repro, body, boost=(not frozen), frozen=frozen, imit=mut((p1.imit + p2.imit) / 2))
    c.reset_body((lead.x, lead.y), "life"); c.praise_on = False; c.body_on = True
    c.battery = CHILD_ENERGY; c.birth_t = t; c.parents = (p1.cid, p2.cid); c.anc = (p1.anc + p2.anc) / 2
    s = OF.merge_seeds(OF.extract_seed(p1), OF.extract_seed(p2), rng, mutate=True, map_keep=1.0, with_map=True)
    m = c.model; m.W1, m.b1, m.W2, m.b2, m.alive = s["W1"], s["b1"], s["W2"], s["b2"], s["alive"]
    c.known[:] = s["known"]; c.memory = deque(list(p1.memory)[-EPI_KEEP:] + list(p2.memory)[-EPI_KEEP:], maxlen=EPISODE_CAP)
    if inherit_q: c.Q = (p1.Q + p2.Q) / 2.0
    c.q0 = c.tool_value()
    return c


CONDS = {"TOOL-LOOP": (True, False, True, True), "TOOL-OPEN": (True, True, True, True), "NOTOOL-LOOP": (False, False, True, True),
         "TOOL-LOOP-NOIMIT": (True, False, False, True), "TOOL-LOOP-NOINH": (True, False, True, False)}   # tools, frozen, imitation, inherit Q


def run_village(args):
    seed, cond = args; tools_on, frozen, imit_on, inh = CONDS[cond]; t0 = time.time()
    founders = make_founders(seed, frozen)
    vr = np.random.default_rng([seed, 2, 0]); tiles, stock, objs = layout(seed, 0, tools_on)
    ir = np.random.default_rng([seed, 97, 7])
    cells = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] != FRUIT]
    alive = []
    for c in founders: c.x, c.y = cells[int(vr.integers(len(cells)))]; c.battery = max(c.battery, 0.8); c.damage = 0.0; alive.append(c)
    everyone = list(founders); next_id = N_FOUNDERS; regrow = []
    pop_s, user_s, ever_s, tooleat_s, held_s = [], [], [], [], []; combos = []; teats = []; last_change = 0; n_eat_norm = 0; n_eat_tool = 0
    for t in range(T_END):
        if t > 0 and t % CHANGE_EVERY == 0:
            tiles, stock, objs = layout(seed, t // CHANGE_EVERY, tools_on); regrow = []; last_change = t
            for c in alive:
                if tile_at(tiles, c.x, c.y) == FRUIT:
                    e = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY]; c.x, c.y = e[int(vr.integers(len(e)))]
        if tools_on and t % ITEM_EVERY == 0 and len(objs) < ITEM_CAP:
            e = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY and (x, y) not in objs]
            if e: objs[e[int(ir.integers(len(e)))]] = STICK if ir.random() < 0.5 else STONE
        regrow = [(r - 1, ty) for r, ty in regrow]
        for r, ty in [x for x in regrow if x[0] <= 0]:
            e = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY and (x, y) not in objs and not any(abs(x - c.x) + abs(y - c.y) == 0 for c in alive if ty == FRUIT)]
            if e: x, y = e[int(vr.integers(len(e)))]; tiles[y, x] = ty; stock[(x, y)] = SRC_STOCK if ty != FOOD else PATCH_STOCK
        regrow = [x for x in regrow if x[0] > 0]
        order = list(alive); vr.shuffle(order)
        for c in order:
            if not c.alive: continue
            c.objs = objs; c.stock = stock; e0 = c.eats
            c.step(tiles, None)
            if c.alive and push(c, tiles, vr): c.pushes += 1; soak_after_push(c, tiles)
            if c.eats > e0:
                pos = c.last_eat_pos if c.last_eat_pos is not None else (c.x, c.y)
                if c.tool_eat_now:
                    n_eat_tool += 1; teats.append((t, c.cid, c.tool_eat_now))
                    if c.tool_eat_now == "reach": c.n_reach_eat += 1
                    else: c.n_dig_eat += 1
                    if c.tool_first_t is None:
                        c.tool_first_t = t; c.origin = "inherited" if c.q0 > INH_MIN else ("imitated" if c.imit_tool_credit > 0 else "self")
                else: n_eat_norm += 1
                if pos in stock:
                    stock[pos] -= 1
                    if stock[pos] <= 0:
                        del stock[pos]; ty = int(tiles[pos[1], pos[0]]); tiles[pos[1], pos[0]] = EMPTY; regrow.append((REGROW, ty))
            if c.comb_now: combos.append((t, c.cid, c.comb_now))
            ev = c.last_tool_event
            if ev is not None and imit_on:       # neighbours within 3 tiles watch tool actions and learn from the transition
                ctx0, a, r, ctx1 = ev; tool_eat = c.tool_eat_now is not None
                for o in alive:
                    if o is c or o.frozen or not o.alive or abs(o.x - c.x) + abs(o.y - c.y) > 3: continue
                    rate = ALPHA * o.imit
                    v1 = 0.0 if (ctx1 >> 1) == 0 else o.Q[ctx1].max()
                    o.Q[ctx0, a] += rate * (r + GAMMA * v1 - o.Q[ctx0, a]); o.imit_updates += 1
                    if tool_eat: o.imit_tool_credit += 1
        still = []
        for c in alive:
            if c.alive: still.append(c)
            else:
                c.death_t = t
                if c.hold and (c.x, c.y) not in objs and tools_on: objs[(c.x, c.y)] = c.hold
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
                        child = make_child(seed, next_id, lead, other, t, frozen, inh); child.fresh_birth = (t - last_change) < FRESH_WINDOW
                        next_id += 1; alive.append(child); everyone.append(child); break
        if t % LOG_EVERY == 0:
            pop_s.append(len(alive)); user_s.append(sum(1 for c in alive if c.tool_first_t is not None)); held_s.append(sum(1 for c in alive if c.hold in (REACH, DIGGER)))
            ever_s.append(len(combos)); tooleat_s.append(n_eat_tool)
        if not alive: break
    for c in alive: c.death_t = None
    recs = [dict(cid=c.cid, birth_t=c.birth_t, death_t=c.death_t, age=int((c.death_t if c.death_t is not None else T_END) - c.birth_t), n_off=c.n_off, founder=c.cid < N_FOUNDERS,
                 fresh=bool(c.fresh_birth), mature=bool(c.life_steps >= MATURE), n_pick=c.n_pick, n_comb=c.n_comb, n_reach=c.n_reach_eat, n_dig=c.n_dig_eat, tool_first_t=c.tool_first_t,
                 origin=c.origin, imit=c.imit, imit_updates=c.imit_updates, q0=round(c.q0, 3), parents=[p for p in c.parents if p is not None]) for c in everyone]
    return dict(seed=seed, cond=cond, pop=pop_s, users=user_s, held=held_s, combos=combos, teats=teats, n_eat_tool=n_eat_tool, n_eat_norm=n_eat_norm, recs=recs,
                end_pop=len(alive), extinct_at=(None if alive else t), secs=time.time() - t0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=15); ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--conds", default=",".join(CONDS)); ap.add_argument("--out", default=str(ROOT / "raw_tools.json")); ap.add_argument("--tend", type=int, default=T_END)
    a = ap.parse_args(); T_END = a.tend
    seeds = [6001 + 43 * i for i in range(a.n)] if not a.pilot else [9501 + 47 * i for i in range(a.n)]
    jobs = [(s, c) for s in seeds for c in a.conds.split(",")]; t0 = time.time()
    with Pool(8) as p: res = p.map(run_village, jobs, chunksize=1)
    cfg = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, (int, float))}; cfg.update(seeds=seeds, pilot=a.pilot)
    Path(a.out).write_text(json.dumps(dict(config=cfg, runs=res)))
    print(f"done {time.time()-t0:.0f}s, {len(res)} villages, mean secs {np.mean([r['secs'] for r in res]):.1f}")
