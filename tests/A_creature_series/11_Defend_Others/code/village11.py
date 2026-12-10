#!/usr/bin/env python3
"""Test 11 (builds on village10x; Test 10 - Compassion / social village (builds on Test 09, BODY+MIND inheritance as the default).

Added capabilities (actions) only: GIVE energy to a nearby creature, PUNISH (pay energy to drain a nearby
creature's energy), IGNORE (default). A per-creature social memory (tallies of what each other creature gave /
took, and what it has observed others do). Five heritable, mutable social dials (founders varied):
generosity, trust (weight on direct past behaviour vs hearsay reputation), kin bias, punitiveness, conformity.
No scripted personalities, no resentment term: nothing in the code makes anyone prefer to punish the generous.
Homeostasis is still the only built-in objective; breeding is optional and gated; selection is natural.
"""
from __future__ import annotations
import argparse, json, sys, time
from collections import deque
from multiprocessing import Pool
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import living_loop as LL
import village09 as V9
from village09 import (VCreature as _VC9, build_layout, body_effects, mk_dials, rand_body, TRAITS, SCOUT)
from living_loop import (move_companion, maybe_push, soak_after_push, FOOD, SIZE, GESTATION_STEPS, EPISODE_CAP,
                         IN_DIM, OUT_DIM, HIDDEN_START, make_world, EMPTY, WALL)
import offspring as OF

ROOT = Path(__file__).resolve().parent.parent
T_END = 3000; CHANGE_EVERY = 500; N_FOUNDERS = 12; POP_MAX = 60
PUSH_P = 0.02; APPRENTICE = 150
MATURE = 80; COOLDOWN = 100; B_ELIGIBLE = 0.55; REPRO_RATE = 0.30; REPRO_COST = 0.22; CHILD_ENERGY = 0.44; MATE_DIST = 2
EPI_KEEP = 30; DIAL_SD = 0.07; BODY_MUT_SD = 0.05
FRESH_WINDOW = 150; NEWBORN_AGE = 100; LOG_EVERY = 25
# ---- social layer ----
SOC = ["generosity", "trust", "kin_bias", "punitiveness", "conformity"]
SOC_RATE = 0.20          # chance per tick that a creature with someone within SOC_DIST considers a social act
SOC_DIST = 2; OBS_DIST = 3
GIVE_BASE, GIVE_SPAN = 0.04, 0.16     # amount given = 0.04 + 0.16 * generosity (energy units)
GIVE_LOSS = 0.20                      # receiver gets 80% of what the giver pays
GIVE_MIN_LEFT = 0.30                  # a giver keeps at least this much
PUN_COST, PUN_DRAIN = 0.03, 0.10      # punisher pays 0.03; target loses 0.10 (not transferred)
PUN_MIN_BAT = 0.35
MODE = 'SS'; R_DEF = 3; DEF_FINE = 0.05; INT_COST = 0.03; DEF_WIN = 300
NSOC = 7; EXT = True; STEAL_K = 0.65; DEF_COST = 0.03; STEAL_TAKE = 0.10; STEAL_COST = 0.01; SHIELD = 10
CRED_WINDOW = 150; LR = 0.05; TEMP = 1.0
RECENT = 300             # window used to call a target "generous" or a "free-rider" for the type analysis
NF = 6                   # features


def kin_of(a, b):
    pa, pb = set(p for p in a.parents if p is not None), set(p for p in b.parents if p is not None)
    return 1.0 if (b.cid in pa or a.cid in pb or (pa & pb)) else 0.0


class VCreature(_VC9):
    def __init__(self, *args, soc=None, **kw):
        super().__init__(*args, **kw)
        self.soc = np.array(soc if soc is not None else [0.5] * 5, dtype=float)
        self.partner = None; self.shield_until = -1; self.defs_log = deque(maxlen=40); self.S = 0; self.D = 0; self.S_ok = 0; self.D_ok = 0
        self.recv_from, self.taken_by = {}, {}
        self.obs_give_amt, self.obs_pun_amt = {}, {}
        self.obs_n_give = 0.0; self.obs_n_pun = 0.0
        self.gives_log = deque(maxlen=60); self.recv_log = deque(maxlen=60)
        self.pending = []
        self.G = self.P = 0; self.gave_total = self.recv_total = self.drained_total = self.suffered_total = 0.0
        self.exp_give_early = 0; self.recv_early = 0.0; self.n_give_after = 0
        self.init_theta()

    def init_theta(self):
        g, tr, kb, pu, cf = self.soc[:5]
        self.th_give = np.array([4 * (g - 0.5), 4 * tr, 4 * kb, 2 * kb, 2.0, 1.5])
        self.th_pun = np.array([4 * (pu - 0.5) - 1.5, -3 * tr, -2 * kb, -1 * kb, -1.0, 0.0])
        if len(self.soc) >= 7:
            gr, vi = self.soc[5], self.soc[6]
            self.th_steal = np.array([4 * (gr - 0.5) - 1.0, 0.0, -2 * kb, -1 * kb, 0.0, -1.5])
            if MODE == 'DO': self.th_def = np.array([4 * (vi - 0.5) - 1.0, 2 * tr, 2 * tr, 2 * kb, kb, 1.0])
            else: self.th_def = np.array([4 * (vi - 0.5) - 1.0, -2 * tr, -1 * kb, 0.0, 0.0, 0.0])


def standing(c, j):
    direct = c.recv_from.get(j, 0.0) - c.taken_by.get(j, 0.0)
    rep = c.obs_give_amt.get(j, 0.0) - c.obs_pun_amt.get(j, 0.0)
    tr = c.soc[1]
    return float(np.clip(tr * 6 * direct + (1 - tr) * 3 * rep, -3, 3))


def feats(c, j, st):
    return np.array([1.0, st, kin_of(c, j), 1.0 if c.partner == j.cid else 0.0,
                     max(0.0, 0.4 - j.battery) * 3, max(0.0, c.battery - 0.6) * 3])


def given_recent(c, t, win=RECENT): return sum(a for (tt, a) in c.gives_log if t - tt <= win)
def recv_recent(c, t, win=RECENT): return sum(a for (tt, a) in c.recv_log if t - tt <= win)
def is_generous(c, t): return given_recent(c, t) >= 0.10
def is_defender(c, t): return any(t - tt <= DEF_WIN for tt in c.defs_log)
def is_cheater(c, t): return recv_recent(c, t) >= 0.15 and given_recent(c, t) <= 0.02


def social_step(alive, t, loop, punish_on, vr, events, stats):
    order = list(alive); vr.shuffle(order)
    for c in order:
        if not c.alive or vr.random() > SOC_RATE or c.life_steps < 20: continue
        nb = [o for o in alive if o is not c and o.alive and abs(o.x - c.x) + abs(o.y - c.y) <= SOC_DIST]
        if not nb: continue
        j = nb[int(vr.integers(len(nb)))]
        frozen = c.frozen
        st = 0.0 if frozen else standing(c, j.cid)
        phi = feats(c, j, st)
        sg = float(c.th_give @ phi); sp = float(c.th_pun @ phi) if punish_on else -1e9
        n_obs = c.obs_n_give + c.obs_n_pun
        if (not frozen) and n_obs >= 3:
            fg = c.obs_n_give / n_obs
            sg += c.soc[4] * 3 * (fg - 0.5); sp += c.soc[4] * 3 * (0.5 - fg) if punish_on else 0
        if MODE == 'SS':
            ss = float(c.th_steal @ phi); sdv = float(c.th_def @ phi)
            z = np.array([0.0, sg, sp, ss, sdv]) / TEMP; z -= z.max(); p = np.exp(z); p /= p.sum()
            act = int(vr.choice(5, p=p))
        elif True:
            ss = float(c.th_steal @ phi)
            z = np.array([0.0, sg, sp, ss]) / TEMP; z -= z.max(); p = np.exp(z); p /= p.sum()
            act = int(vr.choice(4, p=p))
        else:
            z = np.array([0.0, sg, sp]) / TEMP; z -= z.max(); p = np.exp(z); p /= p.sum()
            act = int(vr.choice(3, p=p))
        if act == 0: continue
        if act == 1:
            amt = GIVE_BASE + GIVE_SPAN * c.soc[0]
            amt = min(amt, c.battery - GIVE_MIN_LEFT)
            if amt <= 0.005: continue
            c.battery -= amt; j.battery = min(1.0, j.battery + amt * (1 - GIVE_LOSS)); got = amt * (1 - GIVE_LOSS)
            c.G += 1; c.gave_total += amt; j.recv_total += got
            c.gives_log.append((t, amt)); j.recv_log.append((t, got))
            if c.life_steps - 0 > 200: c.n_give_after += 1
            if t - j.birth_t < 200: j.recv_early += got
            effect = got
        elif act == 2:
            if c.battery < PUN_MIN_BAT: continue
            c.battery -= PUN_COST; j.battery = max(0.0, j.battery - PUN_DRAIN)
            c.P += 1; c.drained_total += PUN_DRAIN; j.suffered_total += PUN_DRAIN
            effect = PUN_DRAIN
            if j.battery <= 0 and j.alive: j.alive = False; j.death = "battery"
        elif act == 3:
            if c.battery < 0.12: continue
            c.battery -= STEAL_COST; c.S += 1; n_def = 0; blocked = False; defs = []; steal_ret = None
            if MODE != 'SS':
                if MODE == 'DO':
                    for o in alive:
                        if o is c or o is j or not o.alive or o.battery < 0.15 or abs(o.x - j.x) + abs(o.y - j.y) > R_DEF: continue
                        st_v = 0.0 if o.frozen else standing(o, j.cid); st_t = 0.0 if o.frozen else standing(o, c.cid)
                        phi_o = np.array([1.0, st_v, -st_t, kin_of(o, j), 1.0 if o.partner == j.cid else 0.0, max(0.0, o.battery - 0.6) * 3])
                        if vr.random() < 1.0 / (1.0 + np.exp(-float(o.th_def @ phi_o))): defs.append((o, phi_o, st_v))
                    n_def = len(defs)
                    if n_def and vr.random() < 1.0 - 0.5 ** n_def: blocked = True
                if blocked:
                    effect = 0.0; amt = STEAL_COST; c.battery = max(0.0, c.battery - DEF_FINE); steal_ret = -DEF_FINE
                    c.S_ok += 0
                else:
                    taken = min(STEAL_TAKE, j.battery); j.battery -= taken; got_s = STEAL_K * taken
                    c.battery = min(1.0, c.battery + got_s); effect = got_s; c.drained_total += taken; j.suffered_total += taken
                    if j.battery <= 0 and j.alive: j.alive = False; j.death = "battery"
                    c.S_ok += 1
                ndn = len(defs)
                for (o, phi_o, st_v) in defs:
                    o.battery -= INT_COST; o.D += 1; o.defs_log.append(t); o.D_ok += int(blocked)
                    if not o.frozen:
                        o.pending.append([j.cid, t, phi_o, 4, INT_COST, 0.10 if blocked else 0.0])
                        o.recv_from.get(0, 0)
                    if not j.frozen:
                        j.recv_from[o.cid] = j.recv_from.get(o.cid, 0.0) + (0.05 if blocked else 0.02)
                    if blocked and not c.frozen: c.taken_by[o.cid] = c.taken_by.get(o.cid, 0.0) + DEF_FINE
                    for w in alive:
                        if w is c or w is j or w is o or w.frozen or not w.alive: continue
                        if abs(w.x - j.x) + abs(w.y - j.y) <= OBS_DIST or abs(w.x - o.x) + abs(w.y - o.y) <= OBS_DIST:
                            w.obs_give_amt[o.cid] = w.obs_give_amt.get(o.cid, 0.0) + (0.05 if blocked else 0.02)
                    events.append((t, o.cid, j.cid, 4, INT_COST, int(kin_of(o, j)), int(o.partner == j.cid), int(is_generous(j, t)), int(is_cheater(j, t)), round(st_v, 3), 0, 0, 0,
                                   ndn, int(blocked), c.cid, int(is_defender(j, t)), 0))
                if blocked:
                    for w in alive:   # witnesses saw the attempt
                        if w is c or w is j or w.frozen or not w.alive: continue
                        if abs(w.x - j.x) + abs(w.y - j.y) <= OBS_DIST or abs(w.x - c.x) + abs(w.y - c.y) <= OBS_DIST:
                            w.obs_pun_amt[c.cid] = w.obs_pun_amt.get(c.cid, 0.0) + STEAL_TAKE
            elif j.shield_until >= t:
                effect = 0.0; amt = STEAL_COST
                for e in j.pending:
                    if e[3] == 4 and t - e[1] <= SHIELD + 1: e[5] += STEAL_TAKE
            else:
                taken = min(STEAL_TAKE, j.battery); j.battery -= taken; got_s = STEAL_K * taken
                c.battery = min(1.0, c.battery + got_s); effect = got_s; c.drained_total += taken; j.suffered_total += taken
                if j.battery <= 0 and j.alive: j.alive = False; j.death = "battery"
                c.S_ok += 1
        else:
            c.D += 1; 
            if c.battery < 0.15: continue
            c.battery -= DEF_COST; c.shield_until = t + SHIELD; effect = DEF_COST
        # event log (numeric) incl. target classification + neighbour baseline
        ng = sum(1 for o in nb if is_generous(o, t)); nc = sum(1 for o in nb if is_cheater(o, t))
        ndb = sum(1 for o in nb if is_defender(o, t))
        events.append((t, c.cid, j.cid, act, round(effect, 4), int(kin_of(c, j)), int(c.partner == j.cid), int(is_generous(j, t)), int(is_cheater(j, t)),
                       round(st, 3), len(nb), ng, nc, (n_def if act == 3 else 0), (int(blocked) if (act == 3 and MODE != 'SS') else 0), -1, int(is_defender(j, t)), ndb))
        # memories (loop creatures only)
        harm = act == 2 or (act == 3 and effect > 0)
        if not j.frozen and act != 4:
            if act == 1: j.recv_from[c.cid] = j.recv_from.get(c.cid, 0.0) + effect
            elif harm: j.taken_by[c.cid] = j.taken_by.get(c.cid, 0.0) + (effect if act == 2 else STEAL_TAKE)
        for o in (alive if act != 4 else []):
            if o is c or o is j or o.frozen or not o.alive: continue
            if abs(o.x - c.x) + abs(o.y - c.y) <= OBS_DIST or abs(o.x - j.x) + abs(o.y - j.y) <= OBS_DIST:
                if act == 1: o.obs_give_amt[c.cid] = o.obs_give_amt.get(c.cid, 0.0) + effect; o.obs_n_give += 1
                else: o.obs_pun_amt[c.cid] = o.obs_pun_amt.get(c.cid, 0.0) + effect; o.obs_n_pun += 1
                if t - o.birth_t < 200 and act == 1: o.exp_give_early += 1
        if (not c.frozen):
            if act == 3: c.pending.append([j.cid, t, phi, 3, STEAL_COST, (effect if steal_ret is None else steal_ret)])
            elif act == 4: c.pending.append([j.cid, t, phi, 4, DEF_COST, 0.0])
            else: c.pending.append([j.cid, t, phi, act, amt if act == 1 else PUN_COST, 0.0])
        if EXT and harm and not j.frozen:
            for e in j.pending:
                if e[0] == c.cid and e[3] in (2, 3) and t - e[1] <= CRED_WINDOW: e[5] -= (PUN_DRAIN if act == 2 else STEAL_TAKE)
        # credit returns: j gave to someone, update j's counterpart's pending entries
        if act == 1 and not j.frozen:
            for e in j.pending:
                if e[0] == c.cid and t - e[1] <= CRED_WINDOW: e[5] += effect
    stats["g"] += 0


def settle_pending(alive, t):
    for c in alive:
        if c.frozen or not c.pending: continue
        keep = []
        for e in c.pending:
            if t - e[1] >= CRED_WINDOW:
                j, t0, phi, act, cost, ret = e
                reward = 20.0 * (ret - cost)
                th = {1: c.th_give, 2: c.th_pun}.get(act) if act < 3 else (c.th_steal if act == 3 else c.th_def)
                th += LR * (reward - float(th @ phi)) * phi
            else: keep.append(e)
        c.pending = keep


def make_founders(seed, mode, frozen):
    lrng = np.random.default_rng([seed, 99, 0]); tiles0, stock0 = build_layout(lrng)
    init_rng = np.random.default_rng([seed, 98])
    init = dict(W1=init_rng.normal(0, .25, (HIDDEN_START, IN_DIM)), b1=np.zeros(HIDDEN_START),
                W2=init_rng.normal(0, .25, (OUT_DIM, HIDDEN_START)), b2=np.zeros(OUT_DIM))
    reprod = np.linspace(0.03, 0.97, N_FOUNDERS); np.random.default_rng([seed, 97]).shuffle(reprod)
    bodies = np.zeros((N_FOUNDERS, len(TRAITS)))
    for j in range(len(TRAITS)):
        col = np.linspace(V9.G_LO, V9.G_HI, N_FOUNDERS); np.random.default_rng([seed, 95, j]).shuffle(col); bodies[:, j] = col
    socd = np.zeros((N_FOUNDERS, NSOC))
    for j in range(NSOC):
        col = np.linspace(0.03, 0.97, N_FOUNDERS); np.random.default_rng([seed, 94, j]).shuffle(col); socd[:, j] = col
    F = []
    for i in range(N_FOUNDERS):
        rng = np.random.default_rng([seed, 1, i])
        c = VCreature(mk_dials(*SCOUT), rng, i, mode, float(reprod[i]), bodies[i], soc=socd[i])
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
        c.frozen = frozen; c.anc = np.zeros(N_FOUNDERS); c.anc[i] = 1.0
        F.append(c)
    return F


def make_child(seed, cid, lead, other, t, frozen):
    rng = np.random.default_rng([seed, 5, cid]); p1, p2 = lead, other
    mut = lambda x, sd=DIAL_SD: float(np.clip(x + rng.normal(0, sd), 0.02, 0.98))
    dials = mk_dials(mut((p1.dials.curiosity + p2.dials.curiosity) / 2), mut((p1.dials.caution + p2.dials.caution) / 2), mut((p1.dials.sociability + p2.dials.sociability) / 2))
    repro = mut((p1.repro + p2.repro) / 2)
    body = np.zeros(len(TRAITS))
    for j in range(len(TRAITS)):
        g = (p1.body[j] + p2.body[j]) / 2 if rng.random() < 0.5 else (p1.body[j] if rng.random() < 0.5 else p2.body[j])
        body[j] = np.clip(g + rng.normal(0, BODY_MUT_SD), 0.0, 1.0)
    soc = [mut((p1.soc[k] + p2.soc[k]) / 2) for k in range(len(p1.soc))]
    c = VCreature(dials, rng, cid, "BM", repro, body, boost=(not frozen), frozen=frozen, soc=soc)
    c.reset_body((lead.x, lead.y), "life"); c.praise_on = False; c.body_on = True
    c.battery = CHILD_ENERGY; c.birth_t = t; c.parents = (p1.cid, p2.cid); c.anc = (p1.anc + p2.anc) / 2
    s = OF.merge_seeds(OF.extract_seed(p1), OF.extract_seed(p2), rng, mutate=True, map_keep=1.0, with_map=True)
    m = c.model; m.W1, m.b1, m.W2, m.b2, m.alive = s["W1"], s["b1"], s["W2"], s["b2"], s["alive"]
    c.known[:] = s["known"]
    c.memory = deque(list(p1.memory)[-EPI_KEEP:] + list(p2.memory)[-EPI_KEEP:], maxlen=EPISODE_CAP)
    return c


CONDS = {"DO-LOOP": (True, True, False), "DO-OPEN": (True, True, True), "SS-LOOP": (True, True, False), "SO-LOOP": (True, True, False), "SOC-LOOP": (True, True, False), "SOC-OPEN": (True, True, True), "OFF-LOOP": (False, True, False),
         "OFF-OPEN": (False, True, True), "GIVE-LOOP": (True, False, False)}   # (social on, punish on, frozen)


def run_village(args):
    global EXT, NSOC, STEAL_K, DEF_COST
    seed, cond = args[0], args[1]
    global MODE
    MODE = cond.split("-")[0]; STEAL_K, DEF_COST = 0.65, 0.03
    soc_on, pun_on, frozen = CONDS[cond]; t0 = time.time()
    founders = make_founders(seed, "BM", frozen)
    vr = np.random.default_rng([seed, 2, 0]); wr = np.random.default_rng([seed, 99, 0])
    tiles, stock = build_layout(wr); layout_rngs = lambda k: np.random.default_rng([seed, 99, k])
    cells = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1)]
    alive = []
    for c in founders: c.x, c.y = cells[int(vr.integers(len(cells)))]; c.battery = max(c.battery, 0.8); c.damage = 0.0; alive.append(c)
    everyone = list(founders); next_id = N_FOUNDERS; regrow = []
    events = []; stats = {"g": 0}
    pop_s, dial_s, flow_s = [], [], []
    last_change = 0; changes = []; win_g = win_p = 0; ev_n = 0
    for t in range(T_END):
        if t > 0 and t % CHANGE_EVERY == 0:
            tiles, stock = build_layout(layout_rngs(t // CHANGE_EVERY)); regrow = []; last_change = t; changes.append(t)
        regrow = [r - 1 for r in regrow]
        for _ in [r for r in regrow if r <= 0]:
            empt = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1) if tiles[y, x] == EMPTY]
            if empt: x, y = empt[int(vr.integers(len(empt)))]; tiles[y, x] = FOOD; stock[(x, y)] = V9.PATCH_STOCK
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
                    if stock[pos] <= 0: del stock[pos]; tiles[pos[1], pos[0]] = EMPTY; regrow.append(V9.REGROW)
        still = []
        for c in alive:
            if c.alive: still.append(c)
            else: c.death_t = t
        alive = still
        if soc_on and alive:
            n0 = len(events); social_step(alive, t, not frozen, pun_on, vr, events, stats)
            if t % 10 == 0 and not frozen: settle_pending(alive, t)
            still = []
            for c in alive:
                if c.alive: still.append(c)
                else: c.death_t = t
            alive = still
            for e in events[n0:]:
                if e[3] == 1: win_g += 1
                else: win_p += 1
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
                        a.battery -= REPRO_COST; b.battery -= REPRO_COST; a.last_birth = b.last_birth = t; a.n_off += 1; b.n_off += 1
                        a.partner, b.partner = b.cid, a.cid
                        child = make_child(seed, next_id, lead, other, t, frozen); child.fresh_birth = (t - last_change) < FRESH_WINDOW
                        next_id += 1; alive.append(child); everyone.append(child)
                        break
        if t % LOG_EVERY == 0:
            pop_s.append(len(alive))
            dial_s.append([float(np.mean([c.soc[k] for c in alive])) for k in range(NSOC)] if alive else None)
            flow_s.append((win_g, win_p)); win_g = win_p = 0
        if not alive: break
    for c in alive: c.death_t = None
    recs = []
    for c in everyone:
        age = (c.death_t if c.death_t is not None else T_END) - c.birth_t
        recs.append(dict(cid=c.cid, birth_t=c.birth_t, death_t=c.death_t, age=int(age), mature=bool(c.life_steps >= MATURE), n_off=c.n_off,
                         founder=c.cid < N_FOUNDERS, fresh=bool(c.fresh_birth), soc=[float(v) for v in c.soc], G=c.G, P=c.P,
                         gave=round(c.gave_total, 3), recv=round(c.recv_total, 3), drained=round(c.drained_total, 3), suffered=round(c.suffered_total, 3),
                         exp_give_early=c.exp_give_early, S=c.S, S_ok=c.S_ok, D=c.D, D_ok=c.D_ok, recv_early=round(c.recv_early, 3), n_give_after=c.n_give_after,
                         parents=[p for p in c.parents if p is not None], partner=c.partner, body=[float(v) for v in c.body]))
    return dict(seed=seed, cond=cond, k=STEAL_K, d=DEF_COST, pop=pop_s, dials=dial_s, flow=flow_s, recs=recs, events=events, changes=changes,
                founder_soc=[[float(v) for v in c.soc] for c in founders], end_pop=len(alive), extinct_at=(None if alive else t), secs=time.time() - t0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=15); ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--conds", default="DO-LOOP,SS-LOOP,SO-LOOP,DO-OPEN"); ap.add_argument("--tend", type=int, default=T_END)
    ap.add_argument("--out", default=str(ROOT / "raw_social.json")); ap.add_argument("--grid", action="store_true"); ap.add_argument("--check", action="store_true")
    a = ap.parse_args(); T_END = a.tend
    seeds = [5001 + 41 * i for i in range(a.n)] if not a.pilot else [9901 + 43 * i for i in range(a.n)]
    jobs = [(s, c) for s in seeds for c in a.conds.split(",")]
    seeds = [5001 + 41 * i for i in range(a.n)]; jobs = [(s, c) for s in seeds for c in a.conds.split(",")]
    if False: pass
    if a.check:
        seeds = [5001]; jobs = [(5001, "SOC-LOOP")]
    t0 = time.time()
    with Pool(8) as p: res = p.map(run_village, jobs, chunksize=1)
    cfg = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, (int, float))}; cfg.update(seeds=seeds, pilot=a.pilot, soc=SOC)
    Path(a.out).write_text(json.dumps(dict(config=cfg, runs=res)))
    print(f"done {time.time()-t0:.0f}s, {len(res)} villages, mean secs {np.mean([r['secs'] for r in res]):.1f}, mean events {np.mean([len(r['events']) for r in res]):.0f}")
