"""Test 26 - two new controller architectures ("brains") for the SAME body and world as Tests 16-17.

World, body physics, womb (180 steps), life (800 steps), the 'survivable' changing world, companion and pushes
all come unchanged from living_loop_t17.py via L.run_one(..., agent_cls=...). Only the controller is replaced.

Brain A  "EvoRNN": a small Elman recurrent neural network (10 hidden units) whose weights are EVOLVED by a
         genetic algorithm. No hand-written action scoring; no weight learning during a life.
Brain B  "TDLinear": a reinforcement learner. Linear Q-function over action-relative features, trained by
         Q-learning (temporal-difference) from a reward = change in felt body viability (-10 at death).
         Learns across many training lives ("species") and keeps learning during each test life.

The nine pillars (same names and switches as Tests 16-17); see PILLARS.md for the mapping in each brain.
"""
from __future__ import annotations
import numpy as np
import living_loop_t17 as L
from self_model import SelfModel

EMPTY, FOOD, HEAT, COLD, HAZARD, WALL = range(6)
DIRS = L.DIRS
MOVE = (0, 1, 2, 3)
REST, EAT, LOOK = 4, 5, 6
N_ACT = 7
PILLARS = ["loop", "energy", "memory", "damage", "predict", "self", "feel", "replay", "repair"]
COND = {  # condition name -> pillar switched off (same names as Tests 16-17)
    "FULL": None, "OPEN": "loop", "NO_ENERGY_SENSE": "energy", "NO_MEMORY": "memory",
    "NO_DAMAGE_SENSE": "damage", "NO_PREDICT": "predict", "NO_SELF": "self", "NO_FEEL": "feel",
    "NO_REPLAY": "replay", "NO_REPAIR": "repair",
}


def pillars_for(cond):
    p = {k: True for k in PILLARS}
    off = COND[cond]
    if off:
        p[off] = False
    return p


def via(b, t, d):
    """Same formula as living_loop_t17.viability, scalar pure-python (faster)."""
    bat_ok = min(1.0, max(0.0, b / 0.45))
    temp_ok = 1.0 - min(1.0, max(0.0, (abs(t - 0.5) - 0.06) / 0.35))
    dmg_ok = 1.0 - min(1.0, max(0.0, d))
    return 0.5 * bat_ok + 0.25 * temp_ok + 0.25 * dmg_ok


def via_vec(b, t, d):
    bat_ok = np.clip(b / 0.45, 0, 1)
    temp_ok = 1.0 - np.clip((np.abs(t - 0.5) - 0.06) / 0.35, 0, 1)
    dmg_ok = 1.0 - np.clip(d, 0, 1)
    return 0.5 * bat_ok + 0.25 * temp_ok + 0.25 * dmg_ok


CLS7 = np.array([0, 0, 0, 0, 1, 2, 3])


def act_class(a):
    return 0 if a in MOVE else a - 3  # move, rest, eat, look -> 0..3


class NewBrain(L.Creature):
    """Shared sense/module plumbing. Subclasses implement policy(ctx) and learn(...)."""
    REPLAY_N = 24

    def __init__(self, dials, rng, params=None, pillars=None):
        super().__init__(dials, rng)
        self.P = pillars or {k: True for k in PILLARS}
        self.params = params
        # Pillar 2 forward model: forecast of body change (d battery, d temp, d damage) per (act class, tile)
        self.F = np.zeros((4, 6, 3))
        # Pillar 3 self-model (the original Tests 16-17 module, reused as a body/agency model)
        self.sm = SelfModel(rng)
        self.buf = []            # experience log for sleep replay
        self._end_pos = None
        self.pushed = False
        self.fe_err = 0.05       # running forecast error (surprise), feeds arousal like the original PE
        self.prev_via = 0.8
        self.valence = 0.0; self.arousal = 0.2

    # ---------- what the controller can read about its own body (Pillar 1 masks, as in Tests 16-17)
    def read(self):
        b = self.battery if self.P["energy"] else 0.88
        d = self.damage if self.P["damage"] else 0.0
        return b, self.temp, d

    def leave_womb(self):  # no pruning (no predictive net here); place memory is reset at birth by reset_body
        self.praise_on = False

    # ---------- place memory (Pillar 5b) is UPDATE: only written in a closed loop
    def write_map(self, tiles):
        if self.P["loop"] and self.P["memory"]:
            kf = getattr(self, "_known_food", None)
            t0 = L.tile_at(tiles, self.x, self.y)
            self.known[self.y, self.x] = t0
            if kf is not None:
                if t0 == FOOD: kf.add((self.x, self.y))
                else: kf.discard((self.x, self.y))
            for dx, dy in DIRS:
                nx, ny = self.x + dx, self.y + dy
                if L.in_bounds(nx, ny):
                    tn = L.tile_at(tiles, nx, ny)
                    self.known[ny, nx] = tn
                    if kf is not None:
                        if tn == FOOD: kf.add((nx, ny))
                        else: kf.discard((nx, ny))
            self.visits[self.y, self.x] += 1

    def food_target(self, tiles):
        if self.P["loop"] and self.P["memory"]:
            pos = self._remembered(FOOD)
        else:
            pos = self._visible_food(tiles)
        return self._nearest(pos)

    def dest_tile(self, tiles, a):
        if a in MOVE:
            return L.tile_at(tiles, self.x + DIRS[a][0], self.y + DIRS[a][1])
        return L.tile_at(tiles, self.x, self.y)

    # ---------- Pillar 4 feelings (valence/arousal as in the original feel(), from controller readings)
    def feel_now(self, tiles, body):
        b, t, d = body
        v = via(b, t, d)
        here = L.tile_at(tiles, self.x, self.y)
        pain = 1.0 if here == HAZARD else (0.5 if here in (HEAT, COLD) else 0.0)
        self.valence = float(np.clip(0.6 * (v - 0.55) + 0.8 * (v - self.prev_via) - 0.3 * pain, -1, 1))
        stake = (max(0.0, 0.4 - b) / 0.4) + max(0.0, abs(t - 0.5) - 0.15) / 0.35 + d
        self.arousal = float(np.clip(0.6 * min(1.0, stake) + 0.4 * min(1.0, self.fe_err / 0.05), 0, 1))
        self.prev_via = v

    # ---------- Pillar 2 forecast of viability change for each action
    def forecast(self, tiles, body, dest=None):
        if not self.P["predict"]:
            return np.zeros(N_ACT)  # 'nothing changes' forecast, identical for all actions
        b, t, d = body
        if dest is None:
            dest = np.array([self.dest_tile(tiles, a) for a in range(N_ACT)])
        D = self.F[CLS7, dest]
        return via_vec(np.clip(b + D[:, 0], 0, 1), np.clip(t + D[:, 1], 0, 1), np.clip(d + D[:, 2], 0, 1)) - via(b, t, d)

    def self_inputs(self, body, food_pos):
        if not (self.P["self"] and self.P["loop"]):
            return np.zeros(3)
        rng_steps = self.sm.range_steps(body[0])
        dist = 0 if food_pos is None else abs(food_pos[0] - self.x) + abs(food_pos[1] - self.y)
        margin = float(np.clip((rng_steps - dist - 8) / 30.0, -1, 1))
        world = 1.0 if (self.sm.last_tag == "world" or self.pushed) else 0.0
        return np.array([margin, float(np.mean(self.sm.move_success)) - 0.5, world])

    def repair_on(self, body):
        return self.P["repair"] and (body[2] > 0.15 or abs(body[1] - 0.5) > 0.12)

    # ---------- one SENSE -> (PREDICT, FEEL) -> ACT -> UPDATE cycle
    def step(self, tiles, companion):
        if not self.alive:
            return
        self.pushed = self._end_pos is not None and (self.x, self.y) != self._end_pos
        if self.pushed and self.P["self"] and self.P["loop"]:
            self.sm.note_external()
        self.write_map(tiles)
        if self.phase == "life":
            self.unique_life.add((self.x, self.y))
        body = self.read()
        self.feel_now(tiles, body)   # feelings are always computed (as in the original); P4 gates their USE
        food_pos = self.food_target(tiles)
        ctx = self.context(tiles, body, food_pos)
        a = self.policy(ctx)
        # self-model predicts its own consequence (closed loop only)
        x0, y0, b0, t0 = self.x, self.y, body[0], body[1]
        key = (act_class(a), self.dest_tile(tiles, a))
        if self.P["self"] and self.P["loop"]:
            blocked = a in MOVE and key[1] == WALL
            self.sm.predict(a, self.x, self.y, b0, t0, key[1], blocked)
        self.apply_action(tiles, a, companion)
        self.check_alive()
        body2 = self.read()
        dobs = np.array(body2) - np.array(body)
        err = float(np.mean((self.F[key] - dobs) ** 2))
        self.fe_err = 0.85 * self.fe_err + 0.15 * err * 100
        if (not self.P["loop"]) and getattr(self, "log_open", False):
            self.learn(ctx, a, tiles, body, body2, companion)   # log only; learning happens between lives
        if self.P["loop"]:
            # UPDATE: forecast table, self-model, and (brain-specific) learning
            self.F[key] += 0.15 * (dobs - self.F[key])
            if self.P["self"]:
                blocked = a in MOVE and key[1] == WALL
                self.sm.observe(a, x0, y0, b0, t0, self.x, self.y, body2[0], body2[1],
                                L.tile_at(tiles, self.x, self.y), blocked)
            item = self.learn(ctx, a, tiles, body, body2, companion)
            self.buf.append((key, dobs, item))
            if len(self.buf) > L.EPISODE_CAP:
                self.buf.pop(0)
            self.sleep_check()
        self._end_pos = (self.x, self.y)
        self.steps += 1
        if self.phase == "life":
            self.life_steps += 1
            tr = self.trace
            tr.battery.append(self.battery); tr.temp.append(self.temp); tr.damage.append(self.damage)
            tr.valence.append(self.valence); tr.arousal.append(self.arousal); tr.pe.append(self.fe_err)
        return a

    def sleep_check(self):
        """Pillar 5a: every 40 steps, if calm, replay stored experience (slower learning rate)."""
        if not self.P["replay"]:
            return
        tired = (self.steps + 1) % L.SLEEP_EVERY == 0
        calm = self.arousal < 0.5 and self.read()[0] > 0.28
        if not (tired and calm and len(self.buf) >= 8):
            return
        self.sleeps += 1
        idx = self.rng.choice(len(self.buf), size=min(self.REPLAY_N, len(self.buf)), replace=True)
        for i in idx:
            key, dobs, item = self.buf[i]
            self.F[key] += 0.09 * (dobs - self.F[key])
            self.replay_item(item)

    # subclass hooks
    def context(self, tiles, body, food_pos): raise NotImplementedError
    def policy(self, ctx): raise NotImplementedError
    def learn(self, ctx, a, tiles, body, body2, companion): return None
    def replay_item(self, item): pass


# ============================================================================ shared action-relative senses
# phi(s, a): what the creature can sense about doing action a now. Each column belongs to exteroception (always on)
# or to exactly one pillar; an ablated pillar's columns carry the same "switched off" values used in Tests 16-17.
NF = 36
COLS = {
    "class one-hot (move/rest/eat/look) + bias": [0, 1, 2, 3, 35],
    "exteroception: destination tile type (empty/food/heat/cold/hazard/wall), standing on hazard": [4, 5, 6, 7, 8, 9, 33, 34],
    "temperature sense (not ablated, as in Test 17)": [10, 11, 12],
    "P1a energy sense (hunger = 1 - battery reading)": [13, 14, 15, 16, 21, 23],
    "P1b damage sense": [17, 18, 19],
    "P5b place memory (remembered food direction, visit novelty, food known)": [20, 21, 22, 23, 24],
    "P2 prediction (forecast change in viability for this act)": [25],
    "P3 self-model (range margin, range x approach, this move's learned success, 'world did it' flag)": [26, 27, 28, 29],
    "P4 feelings (valence, arousal, arousal x approach)": [30, 31, 32],
}


def phi_all(c, tiles, body, food_pos):
    b, t, d = body
    x, y = c.x, c.y
    here = L.tile_at(tiles, x, y)
    dest = np.array([L.tile_at(tiles, x + DIRS[a][0], y + DIRS[a][1]) for a in MOVE] + [here] * 3)
    cls = np.array([0, 0, 0, 0, 1, 2, 3])
    P = np.zeros((N_ACT, NF))
    P[np.arange(7), cls] = 1.0
    P[np.arange(7), 4 + dest] = 1.0
    P[:, 35] = 1.0
    P[:, 10] = abs(t - 0.5) * 4
    P[:, 11] = (t - 0.5) * 4 * (dest == HEAT)
    P[:, 12] = (t - 0.5) * 4 * (dest == COLD)
    hunger = 1.0 - b
    P[:, 13] = hunger
    P[:, 14] = hunger * (dest == FOOD)
    P[5, 15] = hunger            # eat when hungry
    P[4, 16] = hunger            # rest when hungry
    P[:, 17] = d * 2
    P[:, 18] = d * 2 * (dest == HAZARD)
    P[4, 19] = d * 2
    closer = np.zeros(7); nov = np.zeros(7)
    for a in MOVE:
        nx, ny = x + DIRS[a][0], y + DIRS[a][1]
        if food_pos is not None:
            closer[a] = c._step_closer(a, food_pos)
        if L.in_bounds(nx, ny) and dest[a] != WALL:
            nov[a] = 1.0 / (1.0 + c.visits[ny, nx])
    P[:, 20] = closer
    P[:, 21] = hunger * closer * 2
    P[:, 22] = nov
    P[:, 23] = hunger * nov * 2
    P[:, 24] = float(food_pos is not None)
    P[:, 25] = c.forecast(tiles, body, dest) * 5.0
    si = c.self_inputs(body, food_pos)
    if c.P["self"] and c.P["loop"]:
        P[:, 26] = si[0]
        P[:, 27] = si[0] * closer
        P[:4, 28] = c.sm.move_success - 0.5
        P[6, 29] = si[2]
    if c.P["feel"]:
        P[:, 30] = c.valence; P[:, 31] = c.arousal; P[:, 32] = c.arousal * closer
    P[:, 33] = float(here == HAZARD)
    P[:4, 34] = float(here == HAZARD)
    return P


# ============================================================================ Brain A: evolved recurrent network
# Same small network scores every action (shared, egocentric weights, like a tiny convolution); a recurrent
# state h (6 units) carries information from step to step and feeds every action's hidden layer.
HID, HR = 8, 6
SHAPES_A = [(NF, HID), (HR, HID), (HID,), (HID,), (NF,), (HR, HR), (NF, HR), (HR,)]
GENOME_LEN = int(sum(np.prod(s) for s in SHAPES_A))


def unpack(g):
    out, i = [], 0
    for s in SHAPES_A:
        n = int(np.prod(s)); out.append(g[i:i + n].reshape(s)); i += n
    return out


class EvoRNN(NewBrain):
    def __init__(self, dials, rng, params=None, pillars=None):
        super().__init__(dials, rng, params, pillars)
        self.W = unpack(params)
        self.h = np.zeros(HR)

    def context(self, tiles, body, food_pos):
        return dict(Phi=phi_all(self, tiles, body, food_pos), body=body)

    def policy(self, ctx):
        W1, U, b1, v, cskip, R, Wc, bh = self.W
        Phi = ctx["Phi"]
        h_prev = self.h if self.P["loop"] else np.zeros(HR)  # open loop: internal state not carried over
        Z = np.tanh(Phi @ W1 + h_prev @ U + b1)
        z = Z @ v + Phi @ cskip
        if self.repair_on(ctx["body"]):
            z[REST] += 1.0                       # hand-wired repair reflex (same rule as the original)
        T = 0.35 - 0.18 * (self.arousal if self.P["feel"] else 0.2)  # same arousal->decisiveness rule
        z = (z - z.max()) * (0.35 / max(0.12, T)) * 3.0
        p = np.exp(z); p /= p.sum()
        a = int(self.rng.choice(N_ACT, p=p))
        if self.P["loop"]:
            self.h = np.tanh(h_prev @ R + Phi[a] @ Wc + bh)
        return a


# ============================================================================ Brain B: linear TD learner
class TDLinear(NewBrain):
    """Q(s,a) = w[class(a)] . phi(s,a). Q-learning, gamma 0.99. Reward = 10 x change in felt viability; -10 at death."""
    GAMMA = 0.99
    ALPHA_LIFE = 0.01

    def __init__(self, dials, rng, params=None, pillars=None, alpha=None, learn_now=True):
        super().__init__(dials, rng, params, pillars)
        self.w = params.copy() if params is not None else np.zeros((4, NF))
        self.alpha = self.ALPHA_LIFE if alpha is None else alpha
        self.learn_now = learn_now   # False = store transitions only (used for 'between-lives' training)
        self.log_open = not learn_now
        self.offline = []

    def q(self, Phi):
        return np.einsum("ij,ij->i", self.w[[0, 0, 0, 0, 1, 2, 3]], Phi)

    def context(self, tiles, body, food_pos):
        return dict(Phi=phi_all(self, tiles, body, food_pos), body=body, pos=(self.x, self.y))

    def policy(self, ctx):
        qv = self.q(ctx["Phi"])
        if self.repair_on(ctx["body"]):
            qv[REST] += 0.5                       # hand-wired repair bonus (same rule as the original)
        eps = (0.08 - 0.07 * self.arousal) if self.P["feel"] else 0.066   # feelings: arousal -> decisiveness
        if self.rng.random() < eps:
            return int(self.rng.integers(0, N_ACT))
        best = np.flatnonzero(qv >= qv.max() - 1e-12)
        return int(self.rng.choice(best))

    CURIOSITY = 0.3

    def _reward(self, body, body2, moved_to=None):
        r = 10.0 * (via(*body2) - via(*body))
        if moved_to is not None:   # intrinsic curiosity reward for entering a little-visited cell
            r += self.CURIOSITY / (1.0 + self.visits[moved_to[1], moved_to[0]])
        return r - (10.0 if not self.alive else 0.0)

    def _td(self, phi_sa, ac, r, Phi2, done, lr):
        target = r if done else r + self.GAMMA * self.q(Phi2).max()
        err = target - self.w[ac] @ phi_sa
        self.w[ac] += lr * np.clip(err, -10, 10) * phi_sa / (1.0 + phi_sa @ phi_sa)

    def learn(self, ctx, a, tiles, body, body2, companion):
        moved = (self.x, self.y) if (a in MOVE and (self.x, self.y) != ctx["pos"]) else None
        r = self._reward(body, body2, moved)
        done = not self.alive
        Phi2 = None if done else phi_all(self, tiles, body2, self.food_target(tiles))
        item = (ctx["Phi"][a].copy(), act_class(a), r, Phi2, done)
        if self.learn_now:
            self._td(*item, lr=self.alpha)
        else:
            self.offline.append(item)
        return item

    def replay_item(self, item):
        if self.learn_now:
            self._td(*item, lr=self.alpha * 0.6)


def make_cls(kind, params, pillars, **kw):
    base = EvoRNN if kind == "A" else TDLinear

    class _C(base):
        def __init__(self, dials, rng):
            super().__init__(dials, rng, params=params, pillars=pillars, **kw)
    return _C


DIALS = L.Dials("NewBrain", 0.5, 0.5, 0.5, feelings=False, closed_loop=False, use_self_model=False)


def run_trial(kind, params, pillars, seed, world="survivable", **kw):
    cls = make_cls(kind, params, pillars, **kw)
    holder = {}

    class _K(cls):
        def __init__(self, dials, rng):
            super().__init__(dials, rng); holder["c"] = self
    r = L.run_one(DIALS, seed, world, agent_cls=_K)
    return r, holder["c"]
