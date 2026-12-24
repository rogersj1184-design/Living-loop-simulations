"""Test 34 Pilot 3 - PILOT / EXPLORATORY.
Complete Whole-Life Autobiographical Memory (Pillar 5 v2) + Dedicated Predator Perception.

Built on code/t34_world.py (verbatim copy of Test 34 Pilot 1, sha256 67c7d4bb...). Physics and raiders unchanged.
Addition 1 (all arms): Dedicated Predator Sensory Channel.
  - Live raiders are NOT painted onto the tile view as HAZARD (nuts) or WALL (stacks).
  - Brain B's action-relative sensory vector Phi is extended from 36 to 42 columns with 6 dedicated predator
    features (cols 36..41): pred_vis, pred_prox, pred_dest, pred_closer, pred_adj, pred_hidden.
  - New weights are zero-initialized identically across all 3 arms; zero hard-coded flee/hide/fort recipes.
Addition 2: Complete Whole-Life Autobiographical Memory (p5_on) and exact-distribution scrambled placebo (p5_placebo).
  - Records EVERY step of the 400-step life (BUF_CAP=400, no eviction within life, cleared at birth).
  - Domain-separated outcomes: Threat/safety domain (pure damage/LOS/survival, zero eating noise) and
    Foraging/energy domain (battery/eating/shelter), with importance/salience weighting.
  - Context-matched recall + interruptible 3-step lived-sequence replay.
"""
import numpy as np
import living_loop_t17 as L
import t33_base as B
from t33_base import HAZARD, WALL, FOOD, SIZE
import t34_world as T
from t34_world import RAID_STARTS, RAID_LEN, OPAQUE_AT

CREATURE_SIGHT = 6
THREAT_RANGE = 8
WINDOW = 10            # delayed outcome window (steps)
SEQ_LEN = 3            # 3-step action sequence recorded & replayable
K_RECALL = 7
GAIN_THREAT = 1.5
GAIN_FORAGE = 0.6
BIAS_CLIP = 1.5
SEQ_BONUS_THREAT = 1.0
SEQ_BONUS_FORAGE = 0.5
MIN_MATCH = 3
RECENT_STRUCK = 12
BUF_CAP = 400          # full 400-step life
MATCH_MAX_DIST = 0.40
NF_PRED = 6            # dedicated predator sensory columns appended to Brain B Phi (36 -> 42)

ARMS = {
    "p5_off":     dict(raiders=True, curiosity=True, memory="off"),
    "p5_on":      dict(raiders=True, curiosity=True, memory="on"),
    "p5_placebo": dict(raiders=True, curiosity=True, memory="placebo"),
}
T.ARMS.update(ARMS)

DIRS = [(int(d[0]), int(d[1])) for d in L.DIRS]   # N E S W
NF_CTX = 19

# Domain-specific feature weights for context matching (sums normalized in RMS)
W_THREAT = np.array([
    2.0, 2.5, 2.0, 1.5, 2.0, 1.5,   # threat: present, vis, dist, bearing, hidden, recent_struck
    1.5, 1.0, 0.5, 0.5, 1.0,         # cover/materials: adj_opaque, height, wind_sh, carry, adj_mat
    0.2, 0.2, 0.2, 0.5, 1.5, 0.2,   # forage/body: food_known, food_dist, on_food, bat, dmg, in_wind
    0.8, 0.8                          # site: x, y
], dtype=np.float32)
W_THREAT /= W_THREAT.mean()

W_FORAGE = np.array([
    0.0, 0.0, 0.0, 0.0, 0.0, 0.2,   # threat ignored in calm foraging domain
    0.6, 0.6, 1.2, 0.8, 0.8,         # cover/materials
    2.0, 2.0, 2.5, 2.0, 0.6, 1.5,   # forage/body: food_known, food_dist, on_food, bat, dmg, in_wind
    1.0, 1.0                          # site: x, y
], dtype=np.float32)
W_FORAGE /= W_FORAGE.mean()


def wave_of(t):
    for i, s0 in enumerate(RAID_STARTS):
        if s0 <= t < s0 + RAID_LEN:
            return i
    return None


# ---------------- Dedicated Predator Sensory Channel hook on Brain B ----------------
if not hasattr(B.NB, "_p3_orig_phi_all"):
    B.NB._p3_orig_phi_all = B.NB.phi_all


def phi_all_pred(c, tiles, body, food_pos):
    P0 = B.NB._p3_orig_phi_all(c, tiles, body, food_pos)
    PP = np.zeros((7, NF_PRED), dtype=P0.dtype)
    w = getattr(c, "_p3_world", None)
    if w is not None:
        s = w.raider_sense(c)
        live_pos = {(r["x"], r["y"]) for r in w.raiders if r["alive"]}
        if s is not None:
            vis = float(s["vis"])
            prox = (1.0 - min(s["d"], CREATURE_SIGHT) / float(CREATURE_SIGHT)) if s["vis"] else 0.0
            PP[:, 0] = vis                                         # col 36: pred_vis
            PP[:, 1] = prox                                        # col 37: pred_prox
            for a in L.MOVE_ACTS:
                nx, ny = c.x + DIRS[a][0], c.y + DIRS[a][1]
                if (nx, ny) in live_pos:
                    PP[a, 2] = 1.0                                 # col 38: pred_dest is live raider
                if s["vis"]:
                    d0 = abs(s["x"] - c.x) + abs(s["y"] - c.y)
                    d1 = abs(s["x"] - nx) + abs(s["y"] - ny)
                    PP[a, 3] = 1.0 if d1 < d0 else (-1.0 if d1 > d0 else 0.0)  # col 39: pred_closer
            PP[:, 4] = 1.0 if s["d"] <= 1 else 0.0                 # col 40: pred_adj
            PP[:, 5] = 1.0 if (s["d"] <= CREATURE_SIGHT and not s["vis"]) else 0.0  # col 41: pred_hidden
    return np.concatenate([P0, PP], axis=1)


B.NB.phi_all = phi_all_pred


def pad_b1_params(b1):
    """Pad Brain B (4, 36) weight matrix with 6 zero columns for dedicated predator features."""
    if b1.shape[1] == 36 + NF_PRED:
        return b1.copy()
    return np.concatenate([b1, np.zeros((b1.shape[0], NF_PRED), dtype=b1.dtype)], axis=1)


class P3World(T.T34World):
    def __init__(self, seed, arm, gens=25):
        super().__init__(seed, arm, gens=gens)
        self.mem_mode = ARMS[arm]["memory"]
        self._wave_closed = [False] * len(RAID_STARTS)

    # ---------------- Addition 1: clean tile view (no raider masquerading as HAZARD or WALL) ----------------
    def view(self):
        v = self.tiles.copy()
        standing = {(c.x, c.y) for c in self.everyone if c.alive}
        for x in range(SIZE):
            for y in range(SIZE):
                p = (x, y)
                s = self.stack(p)
                if not s or p in standing:
                    continue
                if p in self.cracked and len(s) == 1:
                    v[y, x] = FOOD
                elif p in self.nuts and len(s) == 1:
                    v[y, x] = HAZARD
                else:
                    v[y, x] = WALL
        for (x, y) in self.food:
            if not (self.lean_now and (x, y) in self.lean_hidden) and not self.stack((x, y)):
                v[y, x] = FOOD
        # Live raiders are NOT painted onto v; they are perceived via dedicated predator cols 36..41.
        return v

    def raider_sense(self, c):
        live = [r for r in self.raiders if r["alive"]]
        if not live:
            return None
        r = min(live, key=lambda r: abs(r["x"] - c.x) + abs(r["y"] - c.y))
        d = abs(r["x"] - c.x) + abs(r["y"] - c.y)
        vis = d <= CREATURE_SIGHT and self.los((r["x"], r["y"]), (c.x, c.y))
        return dict(x=r["x"], y=r["y"], d=d, vis=vis, dx=r["x"] - c.x, dy=r["y"] - c.y)

    # ---------------- Whole-life episodic context ----------------
    def ctx_vec(self, c, s, food_pos, v, t):
        p = (c.x, c.y)
        f = np.zeros(NF_CTX, dtype=np.float32)
        if s is not None and s["d"] <= THREAT_RANGE:
            f[0] = 1.0
            f[1] = float(s["vis"])
            f[2] = min(s["d"], 12) / 12.0
            if abs(s["dx"]) >= abs(s["dy"]):
                b = 1 if s["dx"] > 0 else 3
            else:
                b = 2 if s["dy"] > 0 else 0
            f[3] = b / 3.0
            f[4] = float(not s["vis"])
        f[5] = float(t - c.last_struck_t <= RECENT_STRUCK)
        f[6] = sum(1 for dx, dy in DIRS if self.opacity((p[0] + dx, p[1] + dy)) >= OPAQUE_AT) / 4.0
        f[7] = min(self.height(p), 6) / 6.0
        f[8] = float(self.wind_factor(p) <= 0.5)
        f[9] = float(c.carry is not None)
        f[10] = float(any(bool(self.stack((p[0] + dx, p[1] + dy))) for dx, dy in DIRS))
        if food_pos is not None:
            f[11] = 1.0
            fd = abs(food_pos[0] - c.x) + abs(food_pos[1] - c.y)
            f[12] = min(fd, 12) / 12.0
        f[13] = float(L.tile_at(v, c.x, c.y) == FOOD)
        f[14] = float(c.battery)
        f[15] = float(c.damage)
        f[16] = float(getattr(self, "in_wind_now", False))
        f[17] = c.x / float(SIZE)
        f[18] = c.y / float(SIZE)
        return f

    @staticmethod
    def ego_action_ref(a, dx, dy):
        if a not in L.MOVE_ACTS or (dx == 0 and dy == 0):
            return a
        mx, my = DIRS[a]
        dot = mx * dx + my * dy
        if dot > 0:
            return 0   # toward ref
        if dot < 0:
            return 1   # away from ref
        cross = mx * dy - my * dx
        return 2 if cross > 0 else 3   # side

    @staticmethod
    def ego_to_abs_ref(dx, dy):
        m = {e: [] for e in range(7)}
        for a in range(7):
            m[P3World.ego_action_ref(a, dx, dy)].append(a)
        return m

    @staticmethod
    def _ref_delta(dom, c, s, food_pos):
        if dom == 1 and s is not None:
            return s["dx"], s["dy"]
        if dom == 0 and food_pos is not None:
            return food_pos[0] - c.x, food_pos[1] - c.y
        return 0, 0

    def _mem_init(self, c):
        c._p3_world = self
        c.ep_F = np.zeros((BUF_CAP, NF_CTX), dtype=np.float32)
        c.ep_dom = np.zeros(BUF_CAP, dtype=np.int8)
        c.ep_act = np.zeros(BUF_CAP, dtype=np.int8)
        c.ep_seq = np.full((BUF_CAP, SEQ_LEN), -1, dtype=np.int8)
        c.ep_seq_len = np.zeros(BUF_CAP, dtype=np.int8)
        c.ep_out = np.zeros(BUF_CAP, dtype=np.float32)
        c.ep_sal = np.zeros(BUF_CAP, dtype=np.float32)
        c.ep_plac_out = np.zeros(BUF_CAP, dtype=np.float32)
        c.ep_plac_sal = np.zeros(BUF_CAP, dtype=np.float32)
        c.ep_n = 0
        c.ep_dom_idx = [[], []]   # 0=forage, 1=threat
        c.ep_open = []
        c.ep_stored = 0
        c.ep_stored_threat = 0
        c.ep_stored_forage = 0
        c.ep_recall_steps = 0
        c.ep_recall_threat = 0
        c.ep_recall_forage = 0
        c.ep_changed = 0
        c.ep_bias_steps = 0
        c.ep_seq_replays = 0
        c.ep_seq_replays_threat = 0
        c.ep_seq_replays_forage = 0
        c.ep_replay_q = []
        c._replay_dom = None
        c._replay_strikes0 = 0
        c.last_struck_t = -999
        c.strike_sites = []
        c.near_strike_site_steps = 0
        c.after_first_strike_steps = 0
        c.food_sites = []
        c.near_food_site_steps = 0
        c.after_first_food_steps = 0
        c.food_eaten_p3 = 0
        c.p3rng = np.random.default_rng([self.seed, int(getattr(c, "cid", 0)) + 17, 7373])
        c.wv = [dict(alive_start=0, alive_end=0, strikes=0, unharmed=0, steps=0, hidden=0, covered=0,
                     toward=0, away=0, moves=0, rest=0, pushes=0, pickups=0) for _ in range(len(RAID_STARTS))]

    def _close_episodes(self, c, t, s_now=None, dying=False):
        keep = []
        for e in c.ep_open:
            if dying or t - e["t"] >= WINDOW or not c.alive:
                if c.ep_n >= BUF_CAP:
                    continue
                dead = (not c.alive) or dying
                dbat = float(c.battery) - e["bat"]
                ddmg = float(c.damage) - e["dmg"]
                died_dmg = dead and float(c.damage) >= 1.0 - 1e-9
                died_bat = dead and float(c.battery) <= 1e-9 and not died_dmg
                ate = (c.food_eaten_p3 - e["eaten0"]) > 0
                dom = e["dom"]
                if dom == 1:
                    escaped_los = float((not dead) and ddmg <= 1e-9 and e["was_vis"] and (s_now is None or not s_now["vis"]))
                    surv_unharmed = float((not dead) and ddmg <= 1e-9 and e["d0"] <= 6)
                    out = -3.0 * ddmg - (2.0 if died_dmg else 0.0) + 0.35 * escaped_los + 0.15 * surv_unharmed
                    if ddmg > 1e-9 or died_dmg:
                        sal = 4.0
                    elif e["d0"] <= 3 and not dead:
                        sal = 3.0
                    else:
                        sal = 1.5
                else:
                    out = 2.0 * dbat + (0.5 if ate else 0.0) - (1.5 if died_bat else 0.0)
                    if died_bat:
                        sal = 4.0
                    elif dbat >= 0.15 or ate or e["bat"] < 0.25:
                        sal = 2.5
                    else:
                        sal = 1.0
                n = c.ep_n
                c.ep_F[n] = e["f"]
                c.ep_dom[n] = dom
                c.ep_act[n] = e["ego"]
                sl = min(len(e["seq"]), SEQ_LEN)
                c.ep_seq[n, :sl] = e["seq"][:sl]
                c.ep_seq_len[n] = sl
                c.ep_out[n] = out
                c.ep_sal[n] = sal
                c.ep_plac_out[n] = out
                c.ep_plac_sal[n] = sal
                dlist = c.ep_dom_idx[dom]
                dlist.append(n)
                if self.mem_mode == "placebo" and len(dlist) > 1:
                    j = int(c.p3rng.integers(0, len(dlist)))
                    ij = dlist[j]
                    c.ep_plac_out[n], c.ep_plac_out[ij] = c.ep_plac_out[ij], c.ep_plac_out[n]
                    c.ep_plac_sal[n], c.ep_plac_sal[ij] = c.ep_plac_sal[ij], c.ep_plac_sal[n]
                c.ep_n += 1
                c.ep_stored += 1
                if dom == 1:
                    c.ep_stored_threat += 1
                else:
                    c.ep_stored_forage += 1
            else:
                keep.append(e)
        c.ep_open = keep

    def _recall_bias(self, c, f, dom, dx, dy):
        dlist = c.ep_dom_idx[dom]
        if len(dlist) < MIN_MATCH:
            return None, None
        idxs = np.asarray(dlist, dtype=np.int32)
        W = W_THREAT if dom == 1 else W_FORAGE
        diff = c.ep_F[idxs] - f
        dist = np.sqrt(((diff * diff) * W).mean(axis=1))
        if len(idxs) > K_RECALL:
            top_local = np.argpartition(dist, K_RECALL)[:K_RECALL]
            top_local = top_local[np.argsort(dist[top_local])]
        else:
            top_local = np.argsort(dist)
        top_local = [k for k in top_local if dist[k] <= MATCH_MAX_DIST]
        if len(top_local) < MIN_MATCH:
            return None, None
        sel = idxs[top_local]
        sel_dist = dist[top_local]
        if self.mem_mode == "placebo":
            outs = c.ep_plac_out[sel]
            sals = c.ep_plac_sal[sel]
        else:
            outs = c.ep_out[sel]
            sals = c.ep_sal[sel]
        egos = c.ep_act[sel]
        wts = sals / (sel_dist + 0.05)
        wsum = float(wts.sum())
        if wsum <= 1e-12:
            return None, None
        base = float((wts * outs).sum() / wsum)
        ebias = {}
        for e in np.unique(egos):
            mask = (egos == e)
            g = GAIN_THREAT if dom == 1 else GAIN_FORAGE
            ebias[int(e)] = float(np.clip(g * (float((wts[mask] * outs[mask]).sum() / wts[mask].sum()) - base), -BIAS_CLIP, BIAS_CLIP))
        m = self.ego_to_abs_ref(dx, dy)
        bias = np.zeros(7, dtype=np.float64)
        for e, aa in m.items():
            bval = ebias.get(e, 0.0)
            for a in aa:
                bias[a] = bval
        # Best positive lived sequence candidate (interruptible multi-step replay)
        best_seq = None
        best_score = 0.0
        for idx_i, d_i, o_i, sal_i in zip(sel, sel_dist, outs, sals):
            if sal_i >= 1.5 and o_i > base + 0.05 and c.ep_seq_len[idx_i] >= 2:
                sc = float((o_i - base) * sal_i / (d_i + 0.05))
                if sc > best_score:
                    best_score = sc
                    sl = int(c.ep_seq_len[idx_i])
                    seq = [int(x) for x in c.ep_seq[idx_i, :sl]]
                    best_seq = (seq[0], seq[1:])
        c.ep_recall_steps += 1
        if dom == 1:
            c.ep_recall_threat += 1
        else:
            c.ep_recall_forage += 1
        return bias, best_seq

    # ---------------- generation & hooks ----------------
    def run_generation(self, gen):
        self._gen_cur = gen
        for c in self.everyone:
            c._p3_world = self
        return super().run_generation(gen)

    def _raiders_act(self, t):
        before = {id(c): c.strikes_taken for c in self.kids}
        super()._raiders_act(t)
        for c in self.kids:
            if c.strikes_taken > before.get(id(c), c.strikes_taken):
                if hasattr(c, "strike_sites"):
                    c.strike_sites.append((c.x, c.y))
                    c.last_struck_t = t

    def _creature_step(self, c, t, pending, stats, kids=None, raid_on=False):
        if not hasattr(c, "ep_F") or getattr(c, "_p3_gen", None) != self._gen_cur:
            self._mem_init(c)
            c._p3_gen = self._gen_cur
        c._p3_world = self
        is_kid = not getattr(c, "is_parent", False)
        self._wave_end_check(t)
        s = self.raider_sense(c)
        self._close_episodes(c, t, s_now=s)
        v_now = self.view()
        food_pos = c.food_target(v_now)
        dom = 1 if ((s is not None and s["d"] <= THREAT_RANGE) or (t - c.last_struck_t <= RECENT_STRUCK)) else 0
        dx, dy = self._ref_delta(dom, c, s, food_pos)
        f = self.ctx_vec(c, s, food_pos, v_now, t)

        # Soft interruptible lived-sequence replay (adds a Q-bonus rather than blindly overriding Brain B)
        seq_bonus_vec = None
        replay_active = False
        if self.mem_mode != "off" and is_kid and c.ep_replay_q:
            interrupted = False
            if c._replay_dom == 0 and dom == 1:
                interrupted = True
            elif c._replay_dom == 1 and (s is None or c.strikes_taken > c._replay_strikes0):
                interrupted = True
            if interrupted:
                c.ep_replay_q.clear()
            else:
                e_next = c.ep_replay_q.pop(0)
                m = self.ego_to_abs_ref(dx, dy)
                cands = m.get(e_next, [])
                if cands:
                    seq_bonus_vec = np.zeros(7, dtype=np.float64)
                    sb = SEQ_BONUS_THREAT if dom == 1 else SEQ_BONUS_FORAGE
                    for a_c in cands:
                        seq_bonus_vec[a_c] = sb
                    replay_active = True

        bias, best_seq = (None, None)
        if self.mem_mode != "off" and is_kid:
            bias, best_seq = self._recall_bias(c, f, dom, dx, dy)
        if seq_bonus_vec is not None:
            bias = seq_bonus_vec if bias is None else np.clip(bias + seq_bonus_vec, -BIAS_CLIP - 1.0, BIAS_CLIP + 1.0)

        snap = dict(
            t=t, f=f, dom=dom, dx=dx, dy=dy,
            bat=float(c.battery), dmg=float(c.damage),
            eaten0=c.food_eaten_p3,
            was_vis=bool(s is not None and s["vis"]),
            d0=(s["d"] if s is not None else 99),
            wave=wave_of(t),
        ) if is_kid else None

        pre = dict(x=c.x, y=c.y, pushes=c.pushes, pickups=c.pickups, bat=float(c.battery))
        w = wave_of(t)
        chosen = {}
        orig_policy = c.policy

        def _wrapped_policy(ctx):
            if c.imit_queue:
                a_ = int(c.imit_queue.pop(0))
                chosen["a"] = a_
                return a_
            # (soft sequence bonus already folded into bias)
            if bias is not None:
                a_ = self._policy_with_bias(c, ctx, bias, chosen)
            else:
                a_ = int(orig_policy(ctx))
            chosen["a"] = a_
            return a_

        c.policy = _wrapped_policy
        try:
            super()._creature_step(c, t, pending, stats, kids, raid_on)
        finally:
            del c.policy

        a = chosen.get("a", c.acts[-1] if c.acts else None)
        # Track food eaten & food sites
        if is_kid and float(c.battery) - pre["bat"] >= 0.10:
            c.food_eaten_p3 += 1
            c.food_sites.append((c.x, c.y))

        # Count executed soft sequence replay if chosen action matched the queued replay step
        if is_kid and replay_active and seq_bonus_vec is not None and a is not None and seq_bonus_vec[a] > 0:
            c.ep_seq_replays += 1
            if dom == 1:
                c.ep_seq_replays_threat += 1
            else:
                c.ep_seq_replays_forage += 1

        # Trigger sequence replay if chosen action started the best winning lived sequence
        if is_kid and not replay_active and not c.ep_replay_q and best_seq is not None and a is not None and not c.imit_queue:
            ego_chosen = self.ego_action_ref(a, dx, dy)
            if ego_chosen == best_seq[0] and best_seq[1]:
                c.ep_replay_q = list(best_seq[1])
                c._replay_dom = dom
                c._replay_strikes0 = c.strikes_taken

        # Append action to open episodes' sequences (up to SEQ_LEN) and open new episode for THIS step
        if is_kid and a is not None:
            for oe in c.ep_open:
                if len(oe["seq"]) < SEQ_LEN:
                    odx, ody = self._ref_delta(oe["dom"], c, s, food_pos)
                    oe["seq"].append(self.ego_action_ref(a, odx, ody))
            ego_a = self.ego_action_ref(a, dx, dy)
            snap["ego"] = ego_a
            snap["seq"] = [ego_a]
            c.ep_open.append(snap)
            if not c.alive:
                self._close_episodes(c, t, s_now=s, dying=True)

        if not is_kid:
            return

        # Wave & site-specific memory logging
        if w is not None:
            wv = c.wv[w]
            wv["steps"] += 1
            if a == 4:
                wv["rest"] += 1
            wv["pushes"] += c.pushes - pre["pushes"]
            wv["pickups"] += c.pickups - pre["pickups"]
            live = [r for r in self.raiders if r["alive"]]
            if live and all(not self.los((r["x"], r["y"]), (pre["x"], pre["y"])) for r in live):
                wv["hidden"] += 1
            if self.wind_factor((pre["x"], pre["y"])) <= 0.5 or self.height((pre["x"], pre["y"])) >= 2 or                     any(self.opacity((pre["x"] + ddx, pre["y"] + ddy)) >= OPAQUE_AT for ddx, ddy in DIRS):
                wv["covered"] += 1
            if a in L.MOVE_ACTS and live:
                d0 = min(abs(r["x"] - pre["x"]) + abs(r["y"] - pre["y"]) for r in live)
                d1 = min(abs(r["x"] - c.x) + abs(r["y"] - c.y) for r in live)
                wv["moves"] += 1
                wv["toward"] += int(d1 < d0)
                wv["away"] += int(d1 > d0)
        if c.strike_sites:
            c.after_first_strike_steps += 1
            if any(abs(sx - c.x) + abs(sy - c.y) <= 2 for sx, sy in c.strike_sites):
                c.near_strike_site_steps += 1
        if c.food_sites:
            c.after_first_food_steps += 1
            if any(abs(fx - c.x) + abs(fy - c.y) <= 2 for fx, fy in c.food_sites):
                c.near_food_site_steps += 1

    def _policy_with_bias(self, c, ctx, bias, chosen):
        q0 = c.q(ctx["Phi"])
        qv = q0 + bias
        if c.repair_on(ctx["body"]):
            qv = qv.copy(); qv[B.NB.REST] += 0.5
            q0 = q0.copy(); q0[B.NB.REST] += 0.5
        eps = (0.08 - 0.07 * c.arousal) if c.P["feel"] else 0.066
        c.ep_bias_steps += 1
        if c.rng.random() < eps:
            return int(c.rng.integers(0, 7))
        a = int(c.rng.choice(np.flatnonzero(qv >= qv.max() - 1e-12)))
        a0 = int(np.flatnonzero(q0 >= q0.max() - 1e-12)[0])
        c.ep_changed += int(a != a0)
        return a

    # ---------------- wave tracking ----------------
    def _spawn_raiders(self, t):
        super()._spawn_raiders(t)
        w = wave_of(t)
        if w == 0:
            self._wave_closed = [False] * len(RAID_STARTS)
        for c in self.kids:
            if not hasattr(c, "wv") or getattr(c, "_p3_gen", None) != self._gen_cur:
                self._mem_init(c); c._p3_gen = self._gen_cur
            c.wv[w]["alive_start"] = int(c.alive)
            c.wv[w]["_strikes0"] = c.strikes_taken
            c.wv[w]["_dmg0"] = float(c.damage)

    def _wave_end_check(self, t):
        for w, s0 in enumerate(RAID_STARTS):
            if t >= s0 + RAID_LEN and not self._wave_closed[w]:
                self._wave_closed[w] = True
                for c in self.kids:
                    if hasattr(c, "wv") and getattr(c, "_p3_gen", None) == self._gen_cur:
                        c.wv[w]["alive_end"] = int(c.alive)
                        c.wv[w]["strikes"] = c.strikes_taken - c.wv[w].get("_strikes0", 0)
                        c.wv[w]["unharmed"] = int(c.alive and c.strikes_taken == c.wv[w].get("_strikes0", 0))

    def _summarize34(self, gen, stats):
        for c in self.kids:
            if hasattr(c, "ep_open"):
                self._close_episodes(c, 10 ** 6, s_now=None)
        self._wave_end_check(10 ** 6)
        rec = super()._summarize34(gen, stats)
        kids = self.kids
        for w in range(len(RAID_STARTS)):
            rows = [c.wv[w] for c in kids if hasattr(c, "wv")]
            st = [r for r in rows if r["alive_start"]]
            pre = "w%d_" % (w + 1)
            rec[pre + "alive_start"] = len(st)
            rec[pre + "alive_end"] = sum(r["alive_end"] for r in st)
            rec[pre + "unharmed"] = sum(r.get("unharmed", 0) for r in st)
            rec[pre + "strikes"] = sum(r["strikes"] for r in st)
            rec[pre + "steps"] = sum(r["steps"] for r in st)
            rec[pre + "hidden"] = sum(r["hidden"] for r in st)
            rec[pre + "covered"] = sum(r["covered"] for r in st)
            rec[pre + "moves"] = sum(r["moves"] for r in st)
            rec[pre + "away"] = sum(r["away"] for r in st)
            rec[pre + "toward"] = sum(r["toward"] for r in st)
            rec[pre + "rest"] = sum(r["rest"] for r in st)
            rec[pre + "pushes"] = sum(r["pushes"] for r in st)
            rec[pre + "pickups"] = sum(r["pickups"] for r in st)
        rec["episodes_stored"] = sum(getattr(c, "ep_stored", 0) for c in kids)
        rec["episodes_threat"] = sum(getattr(c, "ep_stored_threat", 0) for c in kids)
        rec["episodes_forage"] = sum(getattr(c, "ep_stored_forage", 0) for c in kids)
        rec["recall_steps"] = sum(getattr(c, "ep_recall_steps", 0) for c in kids)
        rec["recall_threat"] = sum(getattr(c, "ep_recall_threat", 0) for c in kids)
        rec["recall_forage"] = sum(getattr(c, "ep_recall_forage", 0) for c in kids)
        rec["bias_steps"] = sum(getattr(c, "ep_bias_steps", 0) for c in kids)
        rec["recall_changed_action"] = sum(getattr(c, "ep_changed", 0) for c in kids)
        rec["seq_replays"] = sum(getattr(c, "ep_seq_replays", 0) for c in kids)
        rec["seq_replays_threat"] = sum(getattr(c, "ep_seq_replays_threat", 0) for c in kids)
        rec["seq_replays_forage"] = sum(getattr(c, "ep_seq_replays_forage", 0) for c in kids)
        rec["food_eaten"] = sum(getattr(c, "food_eaten_p3", 0) for c in kids)
        rec["near_strike_site_steps"] = sum(getattr(c, "near_strike_site_steps", 0) for c in kids)
        rec["after_first_strike_steps"] = sum(getattr(c, "after_first_strike_steps", 0) for c in kids)
        rec["near_food_site_steps"] = sum(getattr(c, "near_food_site_steps", 0) for c in kids)
        rec["after_first_food_steps"] = sum(getattr(c, "after_first_food_steps", 0) for c in kids)

        # attach per-creature wave + memory + site columns to lineage rows just appended
        n_kids = len(kids)
        for row, c in zip(self.lineage[-n_kids:], kids):
            row["episodes_stored"] = getattr(c, "ep_stored", 0)
            row["episodes_threat"] = getattr(c, "ep_stored_threat", 0)
            row["episodes_forage"] = getattr(c, "ep_stored_forage", 0)
            row["recall_steps"] = getattr(c, "ep_recall_steps", 0)
            row["recall_changed_action"] = getattr(c, "ep_changed", 0)
            row["seq_replays"] = getattr(c, "ep_seq_replays", 0)
            row["food_eaten"] = getattr(c, "food_eaten_p3", 0)
            row["near_strike_site_steps"] = getattr(c, "near_strike_site_steps", 0)
            row["after_first_strike_steps"] = getattr(c, "after_first_strike_steps", 0)
            row["near_food_site_steps"] = getattr(c, "near_food_site_steps", 0)
            row["after_first_food_steps"] = getattr(c, "after_first_food_steps", 0)
            for w in range(len(RAID_STARTS)):
                wv = c.wv[w] if hasattr(c, "wv") else {}
                pre = "w%d_" % (w + 1)
                for k in ("alive_start", "alive_end", "unharmed", "strikes", "steps", "hidden", "covered", "moves", "away", "toward", "rest"):
                    row[pre + k] = wv.get(k, 0)
        return rec
