"""Test 34 Pilot 2 - PILOT / EXPLORATORY. Pillar 5 autobiographical memory + distinct raider perception.

Built on code/t34_world.py (verbatim copy of Test 34 Pilot 1, sha256 67c7d4bb...). Physics and raiders unchanged.
Addition 1 (all arms): raiders are split off the HAZARD tile channel. A live raider is painted on the view as WALL
  (the code the brain already reads for solid things such as stacks), never HAZARD; uncracked nuts stay HAZARD.
  Each creature also gets a distinct raider sense (nearest live raider: distance, direction, visible = within
  CREATURE_SIGHT and clear line of sight), used by the episodic memory context and by logging.
Addition 2: Pillar 5 autobiographical memory (p5_on) and a scrambled placebo (p5_placebo). No recipes.
"""
import numpy as np
import living_loop_t17 as L
import t33_base as B
from t33_base import HAZARD, WALL, SIZE
import t34_world as T
from t34_world import RAID_STARTS, RAID_LEN, OPAQUE_AT

CREATURE_SIGHT = 6
WINDOW = 12            # delayed outcome window (steps)
K_RECALL = 5
GAIN = 3.0
DMG_W = 3.0
DEATH_PEN = 2.0
RECENT_STRUCK = 12
BUF_CAP = 400
MATCH_MAX_DIST = 0.35  # recalled episodes must be at least this similar (RMS feature distance)

ARMS = {
    "p5_off":     dict(raiders=True, curiosity=True, memory="off"),
    "p5_on":      dict(raiders=True, curiosity=True, memory="on"),
    "p5_placebo": dict(raiders=True, curiosity=True, memory="placebo"),
}
T.ARMS.update(ARMS)

DIRS = [(int(d[0]), int(d[1])) for d in L.DIRS]   # N E S W
NF_CTX = 12


def wave_of(t):
    for i, s0 in enumerate(RAID_STARTS):
        if s0 <= t < s0 + RAID_LEN:
            return i
    return None


class P2World(T.T34World):
    def __init__(self, seed, arm, gens=25):
        super().__init__(seed, arm, gens=gens)
        self.mem_mode = ARMS[arm]["memory"]
        self.wave_rows = []

    # ---------------- Addition 1: distinct raider perception ----------------
    def view(self):
        v = super().view()
        for r in self.raiders:
            if r["alive"]:
                v[r["y"], r["x"]] = WALL     # solid-thing code, distinct from HAZARD (uncracked nuts)
        return v

    def raider_sense(self, c):
        live = [r for r in self.raiders if r["alive"]]
        if not live:
            return None
        r = min(live, key=lambda r: abs(r["x"] - c.x) + abs(r["y"] - c.y))
        d = abs(r["x"] - c.x) + abs(r["y"] - c.y)
        vis = d <= CREATURE_SIGHT and self.los((r["x"], r["y"]), (c.x, c.y))
        return dict(x=r["x"], y=r["y"], d=d, vis=vis, dx=r["x"] - c.x, dy=r["y"] - c.y)

    # ---------------- episodic context ----------------
    def ctx_vec(self, c, s):
        p = (c.x, c.y)
        f = np.zeros(NF_CTX)
        if s is not None:
            f[0] = 1.0
            f[1] = float(s["vis"])
            f[2] = min(s["d"], 12) / 12.0
            if abs(s["dx"]) >= abs(s["dy"]):
                b = 1 if s["dx"] > 0 else 3
            else:
                b = 2 if s["dy"] > 0 else 0
            f[3] = b / 3.0
            f[4] = float(not self.los((s["x"], s["y"]), p))
        f[5] = sum(1 for dx, dy in DIRS if self.opacity((p[0] + dx, p[1] + dy)) >= OPAQUE_AT) / 4.0
        f[6] = min(self.height(p), 6) / 6.0
        f[7] = float(c.carry is not None)
        f[8] = float(c.damage)
        f[9] = float(c.battery)
        f[10] = c.x / SIZE
        f[11] = c.y / SIZE
        return f

    @staticmethod
    def ego_action(a, s):
        if s is None or a not in L.MOVE_ACTS:
            return a
        mx, my = DIRS[a]
        dot = mx * s["dx"] + my * s["dy"]
        if dot > 0:
            return 0   # toward
        if dot < 0:
            return 1   # away
        cross = mx * s["dy"] - my * s["dx"]
        return 2 if cross > 0 else 3   # side

    def ego_to_abs(self, s):
        """map ego class -> list of absolute actions"""
        m = {e: [] for e in range(7)}
        for a in range(7):
            m[self.ego_action(a, s)].append(a)
        return m

    # ---------------- memory ----------------
    def _mem_init(self, c):
        c.ep_buf = []          # closed episodes: dict(f, ego, out, plac, t)
        c.ep_open = []
        c.ep_stored = 0
        c.ep_recall_steps = 0
        c.ep_changed = 0
        c.ep_bias_steps = 0
        c.last_struck_t = -999
        c.prev_strikes = 0
        c.strike_sites = []
        c.near_strike_site_steps = 0
        c.after_first_strike_steps = 0
        c.p2rng = np.random.default_rng([self.seed, int(getattr(c, "cid", 0)) + 7, 5150])
        c.wv = [dict(alive_start=0, alive_end=0, strikes=0, steps=0, hidden=0, covered=0, toward=0, away=0,
                     moves=0, rest=0, pushes=0, pickups=0) for _ in range(len(RAID_STARTS))]
        c._bias = None
        c._cur_ego_map = None

    def _close_episodes(self, c, t, dying=False):
        keep = []
        for e in c.ep_open:
            if dying or t - e["t"] >= WINDOW or not c.alive:
                dead = (not c.alive) or dying
                out = (float(c.battery) - e["bat"]) - DMG_W * (float(c.damage) - e["dmg"]) - (DEATH_PEN if dead else 0.0)
                c.ep_buf.append(dict(f=e["f"], ego=e["ego"], out=out, plac=out, t=e["t"], wave=e["wave"]))
                c.ep_stored += 1
                if len(c.ep_buf) > BUF_CAP:
                    c.ep_buf.pop(0)
                if self.mem_mode == "placebo":
                    outs = [x["out"] for x in c.ep_buf]
                    perm = c.p2rng.permutation(len(outs))
                    for x, j in zip(c.ep_buf, perm):
                        x["plac"] = outs[j]
            else:
                keep.append(e)
        c.ep_open = keep

    def _recall_bias(self, c, f, s):
        buf = c.ep_buf
        if len(buf) < 2:
            return None
        F = np.array([e["f"] for e in buf])
        dist = np.sqrt(((F - f) ** 2).mean(axis=1))
        idx = np.argsort(dist)[:K_RECALL]
        idx = [i for i in idx if dist[i] <= MATCH_MAX_DIST]
        if not idx:
            return None
        key = "plac" if self.mem_mode == "placebo" else "out"
        outs = np.array([buf[i][key] for i in idx])
        egos = [buf[i]["ego"] for i in idx]
        base = outs.mean()
        ebias = {}
        for e in set(egos):
            ebias[e] = GAIN * (outs[[k for k, g in enumerate(egos) if g == e]].mean() - base)
        m = self.ego_to_abs(s)
        bias = np.zeros(7)
        for e, aa in m.items():
            for a in aa:
                bias[a] = ebias.get(e, 0.0)
        c.ep_recall_steps += 1
        return bias

    # ---------------- generation ----------------
    def run_generation(self, gen):
        # wrap: identical to Pilot 1 except hooks; implemented by overriding _creature_step and raider strike record
        self._gen_cur = gen
        return super().run_generation(gen)

    def _spawn_raiders(self, t):
        super()._spawn_raiders(t)

    def _raiders_act(self, t):
        before = {id(c): c.strikes_taken for c in self.kids}
        super()._raiders_act(t)
        w = wave_of(t)
        for c in self.kids:
            if c.strikes_taken > before.get(id(c), c.strikes_taken):
                if hasattr(c, "strike_sites"):
                    c.strike_sites.append((c.x, c.y))
                    c.last_struck_t = t

    def _creature_step(self, c, t, pending, stats, kids=None, raid_on=False):
        if not hasattr(c, "ep_buf") or getattr(c, "_p2_gen", None) != self._gen_cur:
            self._mem_init(c)
            c._p2_gen = self._gen_cur
        is_kid = not getattr(c, "is_parent", False)
        self._wave_end_check(t)
        self._close_episodes(c, t)
        s = self.raider_sense(c)
        f = self.ctx_vec(c, s)
        salient = (s is not None and (s["vis"] or s["d"] <= 6)) or (t - c.last_struck_t <= RECENT_STRUCK)
        c._bias = None
        if self.mem_mode != "off" and salient and is_kid:
            c._bias = self._recall_bias(c, f, s)
        # snapshot for episode (context + body before acting)
        snap = dict(t=t, f=f, s=s, bat=float(c.battery), dmg=float(c.damage), wave=wave_of(t)) if (salient and is_kid) else None
        w = wave_of(t)
        pre = dict(x=c.x, y=c.y, pushes=c.pushes, pickups=c.pickups)
        # temporarily hook policy to capture chosen action and apply bias
        orig = c.policy
        chosen = {}
        bias = c._bias
        def pol(ctx, orig=orig, chosen=chosen, bias=bias, c=c):
            if c.imit_queue:
                a = int(orig(ctx)); chosen["a"] = a; chosen["imit"] = True; return a
            if bias is None or not np.any(bias):
                a = int(orig(ctx)); chosen["a"] = a; return a
            a = self._policy_with_bias(c, ctx, bias, chosen)
            chosen["a"] = a
            return a
        c.policy = pol
        try:
            super()._creature_step(c, t, pending, stats, kids, raid_on)
        finally:
            del c.policy
        a = chosen.get("a", c.acts[-1] if c.acts else None)
        if snap is not None and a is not None:
            c.ep_open.append(dict(t=snap["t"], f=snap["f"], ego=self.ego_action(a, snap["s"]),
                                  bat=snap["bat"], dmg=snap["dmg"], wave=snap["wave"]))
        if not is_kid:
            return
        # logging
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
            if self.wind_factor((pre["x"], pre["y"])) <= 0.5 or self.height((pre["x"], pre["y"])) >= 2 or \
                    any(self.opacity((pre["x"] + dx, pre["y"] + dy)) >= OPAQUE_AT for dx, dy in DIRS):
                wv["covered"] += 1
            if a in L.MOVE_ACTS and live:
                d0 = min(abs(r["x"] - pre["x"]) + abs(r["y"] - pre["y"]) for r in live)
                d1 = min(abs(r["x"] - c.x) + abs(r["y"] - c.y) for r in live)
                wv["moves"] += 1
                wv["toward"] += int(d1 < d0); wv["away"] += int(d1 > d0)
        if c.strike_sites:
            c.after_first_strike_steps += 1
            if any(abs(sx - c.x) + abs(sy - c.y) <= 2 for sx, sy in c.strike_sites):
                c.near_strike_site_steps += 1

    def _policy_with_bias(self, c, ctx, bias, chosen):
        # Brain B (TDLinear): same rule as TDLinear.policy with bias added to Q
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
            if not hasattr(c, "wv") or getattr(c, "_p2_gen", None) != self._gen_cur:
                self._mem_init(c); c._p2_gen = self._gen_cur
            c.wv[w]["alive_start"] = int(c.alive)
            c.wv[w]["_strikes0"] = c.strikes_taken
            c.wv[w]["_dmg0"] = float(c.damage)

    def _wave_end_check(self, t):
        for w, s0 in enumerate(RAID_STARTS):
            if t >= s0 + RAID_LEN and not self._wave_closed[w]:
                self._wave_closed[w] = True
                for c in self.kids:
                    if hasattr(c, "wv") and getattr(c, "_p2_gen", None) == self._gen_cur:
                        c.wv[w]["alive_end"] = int(c.alive)
                        c.wv[w]["strikes"] = c.strikes_taken - c.wv[w].get("_strikes0", 0)
                        c.wv[w]["unharmed"] = int(c.alive and c.strikes_taken == c.wv[w].get("_strikes0", 0))

    def _creature_step_wrapper_note(self):
        pass

    def _summarize34(self, gen, stats):
        for c in self.kids:
            self._close_episodes(c, 10 ** 6) if hasattr(c, "ep_buf") else None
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
            for k in ("steps", "hidden", "covered", "toward", "away", "moves", "rest", "pushes", "pickups"):
                rec[pre + k] = sum(r[k] for r in rows)
        rec["episodes_stored"] = sum(getattr(c, "ep_stored", 0) for c in kids)
        rec["recall_steps"] = sum(getattr(c, "ep_recall_steps", 0) for c in kids)
        rec["bias_steps"] = sum(getattr(c, "ep_bias_steps", 0) for c in kids)
        rec["recall_changed_action"] = sum(getattr(c, "ep_changed", 0) for c in kids)
        rec["after_first_strike_steps"] = sum(getattr(c, "after_first_strike_steps", 0) for c in kids)
        rec["near_strike_site_steps"] = sum(getattr(c, "near_strike_site_steps", 0) for c in kids)
        for c in kids:
            row = self.lineage[-len(kids) + kids.index(c)]
            row["episodes_stored"] = getattr(c, "ep_stored", 0)
            row["recall_steps"] = getattr(c, "ep_recall_steps", 0)
            row["recall_changed_action"] = getattr(c, "ep_changed", 0)
            row["near_strike_site_frac"] = (c.near_strike_site_steps / c.after_first_strike_steps) if getattr(c, "after_first_strike_steps", 0) else ""
            for w in range(len(RAID_STARTS)):
                wv = c.wv[w] if hasattr(c, "wv") else {}
                pre = "w%d_" % (w + 1)
                for k in ("alive_start", "alive_end", "unharmed", "strikes", "steps", "hidden", "toward", "away", "moves", "rest", "pushes", "pickups"):
                    row[pre + k] = wv.get(k, 0)
        return rec
