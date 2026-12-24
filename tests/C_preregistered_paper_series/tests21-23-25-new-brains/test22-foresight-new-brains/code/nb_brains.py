"""New-brains port of the building worlds (Tests 21, 22, 23, 25) for Brain A (evolved recurrent network)
and Brain B (linear TD learner) from Test 26.

Controller code: Test 26 t26_brains.py (unchanged file, copied). The subclass below adds ONLY:
  * the building-world actions and physics of the original test (constants copied from the original simulators);
  * structure senses (shelter / path / store levels) and one action-class feature per new action;
  * Test 23/25 'ambition' comfort signal (where the original test had it), used by feelings and Brain B's reward;
  * Test 25 hardships (changing bodies, lagging hunger, seasons) and the Test 25 self-model lag estimator.
NOT ported (they are parts of the original hand-designed controller, not of the world): the Test 21 foresight term,
the Test 22 per-step planner, the Test 23/25 committed planner and HOLD plans, the Test 25 seasonal forecast.
The new brains must find any use of building / storing themselves, by evolution (A) or reward learning (B).
"""
from __future__ import annotations
import numpy as np
import living_loop_t17 as L
import t26_brains as TB
from world_cfg import CFG

EMPTY, FOOD, HEAT, COLD, HAZARD, WALL = range(6)
DIRS = L.DIRS
MOVE = (0, 1, 2, 3)
REST, EAT, LOOK = 4, 5, 6
KIND = CFG["kind"]                 # "t21" or "t22"
LIFE = CFG["life"]
AMB_DEFAULT = CFG["ambition"]
HARD = CFG.get("hard", False)

# ---- structure physics (copied from living_loop_t21.py / t22.py; pre-registered there, never tuned) ----
BUILD_COST, BUILD_ADD = 0.030, 0.25
SHELTER_DECAY, SHELTER_SAVE, SHELTER_HEAL, SHELTER_COOL, SHELTER_SHIELD = 0.002, 0.60, 0.010, 0.15, 0.70
PATH_DECAY, PATH_SAVE, REFUND_CAP = 0.001, 0.80, 0.90
DEP_AMT, DEP_EFF, WD_AMT, STORE_CAP, STORE_KEEP, OTHER_COST = 0.20, 0.95, 0.30, 3.0, 0.9995, 0.010
RESERVE_BETA = 0.5
if KIND == "t21":
    BUILD = 7
    INVEST = (BUILD,)
    N_ACT = 8
    CLS = np.array([0, 0, 0, 0, 1, 2, 3, 4])
else:
    SHELTER, PATH, DEPOSIT, WITHDRAW = 7, 8, 9, 10
    INVEST = (SHELTER, PATH, DEPOSIT, WITHDRAW)
    N_ACT = 11
    CLS = np.array([0, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7])
N_CLS = int(CLS.max()) + 1

NF0 = TB.NF                        # 36 (Test 26 features, unchanged)
if KIND == "t21":
    NF = NF0 + 2 + 1               # shelter here, shelter at destination, BUILD class
else:
    NF = NF0 + 7 + 4 + (1 if HARD else 0)   # shelter/path/store here + at destination, banked total, 4 class one-hots, winter-now cue
N_C = N_ACT

PILLARS = TB.PILLARS

def u_amb(E):
    E = min(max(E, 0.0), 1.5)
    return (1.0 - np.exp(-E / 0.35)) / (1.0 - np.exp(-1.0 / 0.35))


class BuildBrain(TB.NewBrain):
    REPLAY_N = 24

    def __init__(self, dials, rng, params=None, pillars=None, build=True, ambition=None, hard_lag=False, seasons=False):
        super().__init__(dials, rng, params, pillars)
        self.build = build
        self.ambition = AMB_DEFAULT if ambition is None else ambition
        self.sense_temp = True
        S = L.SIZE
        self.shelter = np.zeros((S, S))
        self.path = np.zeros((S, S))
        self.store = np.zeros((S, S))
        self.inv = dict(build=0, shelter=0, path=0, deposit=0, withdraw=0, dep_e=0.0, wd_e=0.0, moves=0, path_moves=0)
        self.on_shelter_steps = 0
        self.banked_sum = 0.0
        self.banked_n = 0
        self.F = np.zeros((N_CLS, 6, 3))
        # Test 25 lag estimator state (self-model)
        self.hard_lag = hard_lag
        self.seasons = seasons
        self.winter = False
        self._hist = [0.88]
        self._next_reading = 0.88
        self._ctrl_battery = 0.88
        self.est_acts, self.est_reads = [], []
        self.sm.act_dbat = {a: -0.03 for a in INVEST}
        self.sm.cost_other_nb = 0.010
        self.sm.gain_w, self.sm.n_w = 0.0, 0

    # ---------------- body resets: structures belong to the current world ----------------
    def reset_body(self, start, phase):
        super().reset_body(start, phase)
        self.shelter[:] = 0.0; self.path[:] = 0.0; self.store[:] = 0.0
        for k in self.inv: self.inv[k] = 0 if not k.endswith("_e") else 0.0
        self.on_shelter_steps = 0; self.banked_sum = 0.0; self.banked_n = 0
        self.winter = False
        self._hist = [self.battery]; self._next_reading = self.battery; self._ctrl_battery = self.battery
        self.est_acts, self.est_reads = [], [float(self.battery)]

    # ---------------- what the controller reads about its body ----------------
    def _lag_active(self):
        return bool(self.hard_lag and self.phase == "life")

    def read(self):
        if self._lag_active():
            b = self._ctrl_battery
        else:
            b = self.battery
        if not self.P["energy"]:
            b = 0.88
        d = self.damage if self.P["damage"] else 0.0
        t = self.temp if self.sense_temp else 0.5
        return b, t, d

    def _prep_reading(self):
        if not self._lag_active():
            return
        if self.P["self"] and self.P["loop"]:
            self._ctrl_battery = float(np.clip(self._estimate(), 0.0, 1.0))
        else:
            self._ctrl_battery = float(np.clip(self._next_reading, 0.0, 1.0))

    # Test 25 delay-aware estimator (SelfModel25.estimate / push_gauge), ported
    def _delta(self, e):
        a, on_food, w = e
        sm = self.sm
        if a in MOVE:
            return -sm.cost_move
        if a == 4:
            return -sm.cost_rest
        if a == 5:
            if on_food:
                g = (sm.gain_w if sm.n_w >= 2 else sm.gain_eat * 0.5) if w else sm.gain_eat
                return g - sm.cost_other
            return -sm.cost_other
        if a >= 7:
            return sm.act_dbat[a]
        return -sm.cost_other

    def _estimate(self):
        if not self.est_reads:
            return 0.88
        out = []
        for j in range(min(4, len(self.est_reads))):
            b = self.est_reads[-1 - j]; n = LAG + j
            for e in (self.est_acts[-n:] if n > 0 else []):
                b = float(np.clip(b + self._delta(e), 0.0, 1.0))
            out.append(b)
        return float(np.mean(out))

    def _post_lag(self, action, on_food):
        if not self._lag_active():
            return
        self._hist.append(float(self.battery))
        r = self._hist[max(0, len(self._hist) - 1 - LAG)] + float(self.rng.normal(0.0, 0.02))
        self._next_reading = float(np.clip(r, 0.0, 1.0))
        if self.P["self"] and self.P["loop"]:
            sm = self.sm
            self.est_acts.append((int(action), bool(on_food), bool(self.winter)))
            prev = self.est_reads[-1] if self.est_reads else self._next_reading
            self.est_reads.append(float(self._next_reading))
            self.est_reads = self.est_reads[-32:]
            if len(self.est_acts) < LAG + 1:
                return
            a, on_food_a, w_a = self.est_acts[-(LAG + 1)]
            d = float(self._next_reading - prev)
            al = 0.05
            if a in MOVE:
                sm.cost_move = (1 - al) * sm.cost_move + al * (-d)
            elif a == 4:
                sm.cost_rest = (1 - al) * sm.cost_rest + al * (-d)
            elif a == 5:
                if on_food_a and (w_a or prev < 0.85):
                    gross = d + sm.cost_other
                    if w_a:
                        sm.gain_w = gross if sm.n_w == 0 else 0.9 * sm.gain_w + 0.1 * gross
                        sm.n_w += 1
                    else:
                        sm.gain_eat = 0.9 * sm.gain_eat + 0.1 * gross
                elif not on_food_a:
                    sm.cost_other = (1 - al) * sm.cost_other + al * (-d)
            elif a >= 7:
                sm.act_dbat[a] = 0.92 * sm.act_dbat[a] + 0.08 * d
            else:
                sm.cost_other = (1 - al) * sm.cost_other + al * (-d)

    # ---------------- comfort signal (feelings + Brain B reward) ----------------
    def comfort(self, b, t, d):
        if not self.ambition:
            return TB.via(b, t, d)
        R = float(self.store.sum())
        temp_ok = 1.0 - min(1.0, max(0.0, (abs(t - 0.5) - 0.06) / 0.35))
        dmg_ok = 1.0 - min(1.0, max(0.0, d))
        return 0.5 * float(u_amb(b + RESERVE_BETA * R)) + 0.25 * temp_ok + 0.25 * dmg_ok

    def feel_now(self, tiles, body):
        b, t, d = body
        v = self.comfort(b, t, d)
        here = L.tile_at(tiles, self.x, self.y)
        pain = 1.0 if here == HAZARD else (0.5 if here in (HEAT, COLD) else 0.0)
        self.valence = float(np.clip(0.6 * (v - 0.55) + 0.8 * (v - self.prev_via) - 0.3 * pain, -1, 1))
        stake = (max(0.0, 0.4 - b) / 0.4) + max(0.0, abs(t - 0.5) - 0.15) / 0.35 + d
        self.arousal = float(np.clip(0.6 * min(1.0, stake) + 0.4 * min(1.0, self.fe_err / 0.05), 0, 1))
        self.prev_via = v

    # ---------------- forecast (Pillar 2), extended to the new action classes ----------------
    def dest_tile(self, tiles, a):
        if a in MOVE:
            return L.tile_at(tiles, self.x + DIRS[a][0], self.y + DIRS[a][1])
        return L.tile_at(tiles, self.x, self.y)

    def forecast(self, tiles, body):
        if not self.P["predict"]:
            return np.zeros(N_ACT)
        b, t, d = body
        dest = np.array([self.dest_tile(tiles, a) for a in range(N_ACT)])
        D = self.F[CLS, dest]
        vb = np.array([self.comfort(np.clip(b + D[i, 0], 0, 1), np.clip(t + D[i, 1], 0, 1), np.clip(d + D[i, 2], 0, 1))
                       for i in range(N_ACT)])
        return vb - self.comfort(b, t, d)

    # ---------------- senses ----------------
    def phi(self, tiles, body, food_pos):
        b, t, d = body
        x, y = self.x, self.y
        here = L.tile_at(tiles, x, y)
        dest = np.array([L.tile_at(tiles, x + DIRS[a][0], y + DIRS[a][1]) for a in MOVE] + [here] * (N_ACT - 4))
        P = np.zeros((N_ACT, NF))
        base_cls = np.minimum(CLS, 3)
        P[np.arange(N_ACT), base_cls] = 1.0          # move/rest/eat/look one-hot; new classes get their own column below
        P[CLS >= 4, :4] = 0.0
        P[np.arange(N_ACT), 4 + dest] = 1.0
        P[:, 35] = 1.0
        tt = t if self.sense_temp else 0.5
        P[:, 10] = abs(tt - 0.5) * 4
        P[:, 11] = (tt - 0.5) * 4 * (dest == HEAT)
        P[:, 12] = (tt - 0.5) * 4 * (dest == COLD)
        hunger = 1.0 - b
        P[:, 13] = hunger
        P[:, 14] = hunger * (dest == FOOD)
        P[5, 15] = hunger
        P[4, 16] = hunger
        P[:, 17] = d * 2
        P[:, 18] = d * 2 * (dest == HAZARD)
        P[4, 19] = d * 2
        closer = np.zeros(N_ACT); nov = np.zeros(N_ACT)
        for a in MOVE:
            nx, ny = x + DIRS[a][0], y + DIRS[a][1]
            if food_pos is not None:
                closer[a] = self._step_closer(a, food_pos)
            if L.in_bounds(nx, ny) and dest[a] != WALL:
                nov[a] = 1.0 / (1.0 + self.visits[ny, nx])
        P[:, 20] = closer
        P[:, 21] = hunger * closer * 2
        P[:, 22] = nov
        P[:, 23] = hunger * nov * 2
        P[:, 24] = float(food_pos is not None)
        P[:, 25] = self.forecast(tiles, body) * 5.0
        si = self.self_inputs(body, food_pos)
        if self.P["self"] and self.P["loop"]:
            P[:, 26] = si[0]
            P[:, 27] = si[0] * closer
            P[:4, 28] = self.sm.move_success - 0.5
            P[6, 29] = si[2]
        if self.P["feel"]:
            P[:, 30] = self.valence; P[:, 31] = self.arousal; P[:, 32] = self.arousal * closer
        P[:, 33] = float(here == HAZARD)
        P[:4, 34] = float(here == HAZARD)
        # ---- structure senses (exteroception: the creature sees what is built on its tile and on neighbouring tiles)
        def lvl(arr, a):
            if a in MOVE:
                nx, ny = x + DIRS[a][0], y + DIRS[a][1]
                return float(arr[ny, nx]) if L.in_bounds(nx, ny) else 0.0
            return float(arr[y, x])
        c0 = NF0
        P[:, c0] = float(self.shelter[y, x])
        P[:, c0 + 1] = [lvl(self.shelter, a) for a in range(N_ACT)]
        if KIND == "t21":
            P[CLS == 4, c0 + 2] = 1.0
        else:
            P[:, c0 + 2] = float(self.path[y, x])
            P[:, c0 + 3] = [lvl(self.path, a) for a in range(N_ACT)]
            P[:, c0 + 4] = float(self.store[y, x]) / STORE_CAP
            P[:, c0 + 5] = [lvl(self.store, a) / STORE_CAP for a in range(N_ACT)]
            P[:, c0 + 6] = min(1.0, float(self.store.sum()) / 3.0)
            for k in range(4):
                P[CLS == 4 + k, c0 + 7 + k] = 1.0
            if HARD:
                P[:, c0 + 11] = float(self.winter and self.phase == "life")
        return P

    def context(self, tiles, body, food_pos):
        return dict(Phi=self.phi(tiles, body, food_pos), body=body, pos=(self.x, self.y))

    # ---------------- physics ----------------
    def apply_action(self, tiles, action, companion):
        cause = None
        tile_at = L.tile_at
        if KIND == "t21":
            paid = {4: 0.007, 5: 0.010, 6: 0.010, BUILD: BUILD_COST}.get(action, self.move_drain)
        else:
            paid = {4: 0.007, 5: 0.010, 6: 0.010, SHELTER: BUILD_COST, PATH: BUILD_COST,
                    DEPOSIT: OTHER_COST, WITHDRAW: OTHER_COST}.get(action, self.move_drain)
        if action in INVEST:
            self.battery -= paid
            if KIND == "t21" or action in (SHELTER, PATH):
                self.temp += 0.008
            if self.build and KIND == "t21":
                self.shelter[self.y, self.x] = min(1.0, self.shelter[self.y, self.x] + BUILD_ADD)
                self.inv["build"] += 1
            elif self.build and action == SHELTER:
                self.shelter[self.y, self.x] = min(1.0, self.shelter[self.y, self.x] + BUILD_ADD)
                self.inv["shelter"] += 1
            elif self.build and action == PATH:
                self.path[self.y, self.x] = min(1.0, self.path[self.y, self.x] + BUILD_ADD)
                self.inv["path"] += 1
            elif self.build and action == DEPOSIT:
                D = min(DEP_AMT, max(0.0, self.battery - 0.10), (STORE_CAP - self.store[self.y, self.x]) / DEP_EFF)
                if D > 0:
                    self.battery -= D
                    self.store[self.y, self.x] += DEP_EFF * D
                    self.inv["deposit"] += 1; self.inv["dep_e"] += D
            elif self.build and action == WITHDRAW:
                W = min(WD_AMT, self.store[self.y, self.x], 1.0 - self.battery)
                if W > 0:
                    self.battery += W
                    self.store[self.y, self.x] -= W
                    self.inv["withdraw"] += 1; self.inv["wd_e"] += W
        elif action in MOVE:
            dx, dy = DIRS[action]
            nx, ny = self.x + dx, self.y + dy
            failed = self.move_fail_p > 0 and self.rng.random() < self.move_fail_p
            if (not failed) and tile_at(tiles, nx, ny) != WALL:
                self.x, self.y = nx, ny
            self.battery -= self.move_drain
            self.temp += 0.008
        elif action == 4:
            self.battery -= 0.007
            self.temp += (0.5 - self.temp) * 0.25
            self.damage = max(0.0, self.damage - 0.012)
            self.numb_timer = np.maximum(0, self.numb_timer - 0.4)
        elif action == 5:
            self.battery -= 0.010
            if tile_at(tiles, self.x, self.y) == FOOD:
                self.battery = min(1.0, self.battery + self.eat_gain)
                self.eats += 1
        elif action == 6:
            self.battery -= 0.010
            self.looks += 1
            for i in range(4):
                if self.numb[i]:
                    dx, dy = DIRS[i]
                    t = tile_at(tiles, self.x + dx, self.y + dy)
                    here0 = tile_at(tiles, self.x, self.y)
                    if here0 == HAZARD:
                        self.cause_of_numb[i] = "standing on hazard"
                    elif t == HAZARD:
                        self.cause_of_numb[i] = "hazard against this skin"
                    elif self.damage > 0.5:
                        self.cause_of_numb[i] = "body damage"
                    else:
                        self.cause_of_numb[i] = "signal lost"
                    self.numb_timer[i] = max(0.0, self.numb_timer[i] - 1.2)
                    cause = self.cause_of_numb[i]
        S = float(self.shelter[self.y, self.x])
        if KIND == "t21":
            if S > 0:
                self.battery += SHELTER_SAVE * S * paid
                self.damage = max(0.0, self.damage - SHELTER_HEAL * S)
                self.temp += (0.5 - self.temp) * SHELTER_COOL * S
        else:
            Pp = float(self.path[self.y, self.x])
            refund = SHELTER_SAVE * S
            if action in MOVE:
                self.inv["moves"] += 1
                refund += PATH_SAVE * Pp
                if Pp >= 0.25:
                    self.inv["path_moves"] += 1
            if refund > 0:
                self.battery += min(REFUND_CAP, refund) * paid
            if S > 0:
                self.damage = max(0.0, self.damage - SHELTER_HEAL * S)
                self.temp += (0.5 - self.temp) * SHELTER_COOL * S
        here = tile_at(tiles, self.x, self.y)
        if here == HEAT:
            self.temp += 0.045
        elif here == COLD:
            self.temp -= 0.045
        else:
            self.temp += (0.5 - self.temp) * 0.08
        if here == HAZARD:
            self.damage = min(1.0, self.damage + 0.09 * (1.0 - SHELTER_SHIELD * S))
            i = int(np.argmax(self.skin_actual)) if self.skin_actual.max() > 0 else int(self.rng.integers(0, 4))
            if (not self.numb[i]) and (self.damage > 0.18):
                self.numb[i] = True
                self.numb_timer[i] = 3.0
                self.numb_alarms += 1
        else:
            self.damage = max(0.0, self.damage - 0.004)
        if self.damage > 0.65:
            i = int(self.rng.integers(0, 4))
            if not self.numb[i] and self.rng.random() < 0.25:
                self.numb[i] = True
                self.numb_timer[i] = 3.0
                self.numb_alarms += 1
        for i in range(4):
            if self.numb[i] and self.numb_timer[i] <= 0:
                self.numb[i] = False
                self.cause_of_numb[i] = ""
        np.subtract(self.shelter, SHELTER_DECAY, out=self.shelter); np.clip(self.shelter, 0.0, 1.0, out=self.shelter)
        if KIND != "t21":
            np.subtract(self.path, PATH_DECAY, out=self.path); np.clip(self.path, 0, 1, out=self.path)
            self.store *= STORE_KEEP
        self.battery = float(np.clip(self.battery, 0, 1))
        self.temp = float(np.clip(self.temp, 0, 1))
        self.damage = float(np.clip(self.damage, 0, 1))
        if self.phase == "life":
            if self.shelter[self.y, self.x] >= 0.25:
                self.on_shelter_steps += 1
            self.banked_sum += float(self.store.sum()); self.banked_n += 1
        return cause

    # ---------------- one cycle (Test 26 step, with new-action keys and the lag hooks) ----------------
    def step(self, tiles, companion):
        if not self.alive:
            return
        self._prep_reading()
        self.pushed = self._end_pos is not None and (self.x, self.y) != self._end_pos
        if self.pushed and self.P["self"] and self.P["loop"]:
            self.sm.note_external()
        self.write_map(tiles)
        if self.phase == "life":
            self.unique_life.add((self.x, self.y))
        body = self.read()
        self.feel_now(tiles, body)
        food_pos = self.food_target(tiles)
        ctx = self.context(tiles, body, food_pos)
        a = self.policy(ctx)
        x0, y0, b0, t0 = self.x, self.y, body[0], body[1]
        key = (int(CLS[a]), self.dest_tile(tiles, a))
        if self.P["self"] and self.P["loop"]:
            blocked = a in MOVE and key[1] == WALL
            self.sm.predict(a if a < 7 else 6, self.x, self.y, b0, t0, key[1], blocked)
        on_food_here = L.tile_at(tiles, x0, y0) == FOOD
        self.apply_action(tiles, a, companion)
        self.check_alive()
        body2 = self.read()
        dobs = np.array(body2) - np.array(body)
        err = float(np.mean((self.F[key] - dobs) ** 2))
        self.fe_err = 0.85 * self.fe_err + 0.15 * err * 100
        if (not self.P["loop"]) and getattr(self, "log_open", False):
            self.learn(ctx, a, tiles, body, body2, companion)
        if self.P["loop"]:
            self.F[key] += 0.15 * (dobs - self.F[key])
            if self.P["self"]:
                blocked = a in MOVE and key[1] == WALL
                self.sm.observe(a, x0, y0, b0, t0, self.x, self.y, body2[0], body2[1],
                                L.tile_at(tiles, self.x, self.y), blocked)
                if a in INVEST:
                    self.sm.act_dbat[a] = 0.88 * self.sm.act_dbat[a] + 0.12 * (self.battery - b0) if not self._lag_active() else self.sm.act_dbat[a]
            item = self.learn(ctx, a, tiles, body, body2, companion)
            self.buf.append((key, dobs, item))
            if len(self.buf) > L.EPISODE_CAP:
                self.buf.pop(0)
            self.sleep_check()
        self._post_lag(a, on_food_here)
        self._end_pos = (self.x, self.y)
        self.steps += 1
        if self.phase == "life":
            self.life_steps += 1
            tr = self.trace
            tr.battery.append(self.battery); tr.temp.append(self.temp); tr.damage.append(self.damage)
            tr.valence.append(self.valence); tr.arousal.append(self.arousal); tr.pe.append(self.fe_err)
        return a


LAG = 8

# ---------------- Brain A ----------------
HID, HR = TB.HID, TB.HR
SHAPES_A = [(NF, HID), (HR, HID), (HID,), (HID,), (NF,), (HR, HR), (NF, HR), (HR,)]
GENOME_LEN = int(sum(np.prod(s) for s in SHAPES_A))


def unpack(g):
    out, i = [], 0
    for s in SHAPES_A:
        n = int(np.prod(s)); out.append(g[i:i + n].reshape(s)); i += n
    return out


class EvoRNN(BuildBrain):
    def __init__(self, dials, rng, params=None, pillars=None, **kw):
        super().__init__(dials, rng, params, pillars, **kw)
        self.W = unpack(params)
        self.h = np.zeros(HR)

    def policy(self, ctx):
        W1, U, b1, v, cskip, R, Wc, bh = self.W
        Phi = ctx["Phi"]
        h_prev = self.h if self.P["loop"] else np.zeros(HR)
        Z = np.tanh(Phi @ W1 + h_prev @ U + b1)
        z = Z @ v + Phi @ cskip
        if self.repair_on(ctx["body"]):
            z[REST] += 1.0
        if not self.build:
            z[list(INVEST)] = -1e9
        T = 0.35 - 0.18 * (self.arousal if self.P["feel"] else 0.2)
        z = (z - z.max()) * (0.35 / max(0.12, T)) * 3.0
        p = np.exp(z - z.max()); p /= p.sum()
        a = int(self.rng.choice(N_ACT, p=p))
        if self.P["loop"]:
            self.h = np.tanh(h_prev @ R + Phi[a] @ Wc + bh)
        return a


# ---------------- Brain B ----------------
class TDLinear(BuildBrain):
    GAMMA = 0.99
    ALPHA_LIFE = 0.01
    CURIOSITY = 0.3

    def __init__(self, dials, rng, params=None, pillars=None, alpha=None, learn_now=True, **kw):
        super().__init__(dials, rng, params, pillars, **kw)
        self.w = params.copy() if params is not None else np.zeros((N_CLS, NF))
        self.alpha = self.ALPHA_LIFE if alpha is None else alpha
        self.learn_now = learn_now
        self.log_open = not learn_now
        self.offline = []

    def q(self, Phi):
        return np.einsum("ij,ij->i", self.w[CLS], Phi)

    def policy(self, ctx):
        qv = self.q(ctx["Phi"])
        if self.repair_on(ctx["body"]):
            qv[REST] += 0.5
        legal = np.arange(N_ACT) if self.build else np.arange(7)
        eps = (0.08 - 0.07 * self.arousal) if self.P["feel"] else 0.066
        if self.rng.random() < eps:
            return int(self.rng.choice(legal))
        ql = qv[legal]
        best = legal[np.flatnonzero(ql >= ql.max() - 1e-12)]
        return int(self.rng.choice(best))

    def _reward(self, body, body2, moved_to=None):
        r = 10.0 * (self.comfort(*body2) - self.comfort(*body))
        if moved_to is not None:
            r += self.CURIOSITY / (1.0 + self.visits[moved_to[1], moved_to[0]])
        return r - (10.0 if not self.alive else 0.0)

    def _td(self, phi_sa, ac, r, Phi2, done, lr):
        target = r if done else r + self.GAMMA * self._next_max(Phi2)
        err = target - self.w[ac] @ phi_sa
        self.w[ac] += lr * np.clip(err, -10, 10) * phi_sa / (1.0 + phi_sa @ phi_sa)

    def _next_max(self, Phi2):
        qv = self.q(Phi2)
        return float(qv.max() if self.build else qv[:7].max())

    def learn(self, ctx, a, tiles, body, body2, companion):
        moved = (self.x, self.y) if (a in MOVE and (self.x, self.y) != ctx["pos"]) else None
        r = self._reward(body, body2, moved)
        done = not self.alive
        Phi2 = None if done else self.phi(tiles, body2, self.food_target(tiles))
        item = (ctx["Phi"][a].copy(), int(CLS[a]), r, Phi2, done)
        if self.learn_now:
            self._td(*item, lr=self.alpha)
        else:
            self.offline.append(item)
        return item

    def replay_item(self, item):
        if self.learn_now:
            self._td(*item, lr=self.alpha * 0.6)


DIALS = TB.DIALS


def make_cls(kind, params, pillars, **kw):
    base = EvoRNN if kind == "A" else TDLinear

    class _C(base):
        def __init__(self, dials, rng):
            super().__init__(dials, rng, params=params, pillars=pillars, **kw)
    return _C


def comfortable(b, t, d):
    return b >= 0.5 and d < 0.2 and abs(t - 0.5) <= 0.12
