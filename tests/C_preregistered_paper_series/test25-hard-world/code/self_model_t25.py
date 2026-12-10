"""Test 25 self-model: Test 22/23 SelfModel plus
  (1) a delay-aware energy estimator (dead reckoning): estimates its CURRENT battery from the delayed, noisy gauge plus the
      battery effect of the actions it took since the gauge reading (it knows its own gauge delay LAG);
  (2) learning of its own per-action energy costs/gains from the delayed gauge, aligned to the action that caused each change;
  (3) a seasonal forecast of its own future income: learns summer length S, winter length W and the winter/summer income ratio
      from experience (first winter taught, later winters forecast) and builds them into the energy projection the planner uses.
Everything here is learned from the creature's own history/actions; nothing is read from world internals except the
perceptual 'winter now' cue, which every creature receives."""
from collections import deque
import numpy as np
from self_model_t22 import SelfModel, MOVE_ACTS, FOOD, HEAT, COLD

M_AVG = 4          # number of recent gauge readings averaged by the estimator
R_W_PRIOR = 0.5    # assumed winter/summer income ratio before a winter meal has been observed
W_PRIOR = 100      # assumed winter length (steps) before one winter has been completed


class SelfModel25(SelfModel):
    def __init__(self, rng=None):
        super().__init__(rng)
        self.start_life(False, 0)

    def start_life(self, lag_mode, lag):
        self.lag_mode, self.lag = bool(lag_mode), int(lag)
        self.acts = deque(maxlen=96)     # (action, on_food, winter) most recent last
        self.reads = deque(maxlen=32)    # gauge readings, most recent last
        self.gain_w, self.n_w = 0.0, 0
        self.winter_now, self.prev_w, self.life_t = False, False, 0
        self.onsets, self.S, self.W, self.last_end = [], None, None, None
        self.t_al = 0
        self.last_eat_t_al, self.last_bout_t_al = -99, None

    # ---------------- season knowledge ----------------
    def note_season(self, life_t, winter):
        self.life_t, self.winter_now = life_t, bool(winter)
        if winter and not self.prev_w:
            if not self.onsets:
                self.S = float(life_t)                       # life began in summer: first summer length
            else:
                self.S = float(life_t - self.last_end)
            self.onsets.append(life_t)
        if (not winter) and self.prev_w:
            self.W = float(life_t - self.onsets[-1])
            self.last_end = life_t
        self.prev_w = bool(winter)

    def r_w(self):
        if self.n_w < 2:
            return R_W_PRIOR
        return float(np.clip(self.gain_w / max(self.gain_eat, 0.05), 0.0, 1.0))

    def income_factor(self, H):
        """f[k] for k = 1..H: expected income relative to summer at life time life_t + k."""
        f = np.ones(H); rw = self.r_w(); t0 = self.life_t
        if self.winter_now:
            rem = (self.onsets[-1] + self.W - t0) if self.W is not None else 10 ** 6
            f[: int(max(0, min(H, rem)))] = rw
            nxt = (t0 + max(0.0, rem)) + (self.S if self.S is not None else 10 ** 6)
        elif self.S is not None and self.W is not None and self.last_end is not None:
            nxt = self.last_end + self.S
            while nxt + self.W <= t0:
                nxt += self.S + self.W
        else:
            return f
        while self.W is not None and nxt < t0 + H:
            a = int(max(0, nxt - t0)); b = int(min(H, nxt + self.W - t0))
            f[a:b] = rw
            nxt += self.S + self.W
        return f

    def winter_remaining(self):
        """Expected steps of winter left (for the HOLD plan)."""
        if not self.winter_now:
            return 0.0
        if self.W is None:
            return float(W_PRIOR)
        return float(max(0.0, self.onsets[-1] + self.W - self.life_t))

    # ---------------- energy projection with seasons ----------------
    def project(self, b0, H):
        f = self.income_factor(H)
        since = (self.t - self.last_bout_t) if self.last_bout_t is not None else 0
        nxt = max(1.0, self.meal_m - since); first = int(np.ceil(nxt))
        b = b0; out = np.empty(H)
        for k in range(1, H + 1):
            b -= self.cost_step
            if k >= nxt:
                b = min(1.0, b + self.meal_g * f[k - 1]); nxt += max(1.0, self.meal_m)
            out[k - 1] = max(0.0, b)
        return out, first

    # ---------------- delay-aware estimator ----------------
    def _delta(self, e):
        a, on_food, w = e
        if a in MOVE_ACTS:
            return -self.cost_move
        if a == 4:
            return -self.cost_rest
        if a == 5:
            if on_food:
                g = (self.gain_w if self.n_w >= 2 else self.gain_eat * R_W_PRIOR) if w else self.gain_eat
                return g - self.cost_other
            return -self.cost_other
        if a >= 7:
            return self.act_dbat[a]
        return -self.cost_other

    def estimate(self):
        """Estimate of the CURRENT battery: average over the last M readings of (reading + modelled effect of the actions since)."""
        if not self.reads:
            return 0.88
        acts = list(self.acts); out = []
        for j in range(min(M_AVG, len(self.reads))):
            b = self.reads[-1 - j]; n = self.lag + j
            for e in (acts[-n:] if n > 0 else []):
                b = float(np.clip(b + self._delta(e), 0.0, 1.0))
            out.append(b)
        return float(np.mean(out))

    def push_gauge(self, action, on_food, winter, reading_next):
        """End of a step: record the action and the next gauge reading; learn from the reading change that this step's
        reading revealed (it was caused by the action taken `lag` steps ago)."""
        self.acts.append((int(action), bool(on_food), bool(winter)))
        prev = self.reads[-1] if self.reads else reading_next
        self.reads.append(float(reading_next))
        self.t_al += 1
        if len(self.acts) < self.lag + 1:
            return
        a, on_food_a, w_a = self.acts[-(self.lag + 1)]
        d = float(reading_next - prev)
        al = 0.05
        if a in MOVE_ACTS:
            self.cost_move = (1 - al) * self.cost_move + al * (-d)
            self.cost_step = 0.98 * self.cost_step + 0.02 * (-d)
        elif a == 4:
            self.cost_rest = (1 - al) * self.cost_rest + al * (-d)
            self.cost_step = 0.98 * self.cost_step + 0.02 * (-d)
        elif a == 5:
            if on_food_a and (w_a or prev < 0.85):
                gross = d + self.cost_other
                if w_a:
                    self.gain_w = gross if self.n_w == 0 else (1 - 0.1) * self.gain_w + 0.1 * gross
                    self.n_w += 1
                else:
                    self.gain_eat = (1 - 0.1) * self.gain_eat + 0.1 * gross
                    if gross > 0.05:                      # eating bout statistics (summer meals)
                        if self.t_al - self.last_eat_t_al > 3:
                            if self.last_bout_t_al is not None:
                                self.meal_m = 0.85 * self.meal_m + 0.15 * (self.t_al - self.last_bout_t_al)
                                self.meal_g = 0.85 * self.meal_g + 0.15 * self.cur_bout
                            self.cur_bout = 0.0; self.last_bout_t_al = self.t_al; self.last_bout_t = self.t
                        self.cur_bout += gross; self.last_eat_t_al = self.t_al
            elif not on_food_a:
                self.cost_other = (1 - al) * self.cost_other + al * (-d)
        elif a >= 7:
            self.act_dbat[a] = (1 - 0.08) * self.act_dbat[a] + 0.08 * d
        else:
            self.cost_other = (1 - al) * self.cost_other + al * (-d)

    # ---------------- observe ----------------
    def observe(self, action, x0, y0, bat0, temp0, x1, y1, bat1, temp1, tile_now, blocked):
        if not self.lag_mode:
            tag = super().observe(action, x0, y0, bat0, temp0, x1, y1, bat1, temp1, tile_now, blocked)
            if action == 5 and tile_now == FOOD and bat0 < 0.85 and self.winter_now:
                gross = (bat1 - bat0) + self.cost_other
                self.gain_w = gross if self.n_w == 0 else 0.9 * self.gain_w + 0.1 * gross
                self.n_w += 1
            return tag
        # lag mode: battery-based learning is done in push_gauge; here only position/temperature/agency
        alpha = 0.12
        self.t += 1
        if action in MOVE_ACTS:
            succeeded = (x1, y1) != (x0, y0)
            self.move_success[action] = (1 - alpha) * self.move_success[action] + alpha * (1.0 if succeeded == (not blocked) else 0.0)
        dtemp = temp1 - temp0
        if tile_now == HEAT:
            self.dtemp_heat = (1 - alpha) * self.dtemp_heat + alpha * dtemp
            if 0.35 < temp1 < 0.9:
                self.safe_temp_high = max(self.safe_temp_high * 0.99, temp1)
        elif tile_now == COLD:
            self.dtemp_cold = (1 - alpha) * self.dtemp_cold + alpha * dtemp
            if 0.1 < temp1 < 0.65:
                self.safe_temp_low = min(self.safe_temp_low * 1.01, temp1)
        if self._pred is None:
            return "world"
        px, py, _pb, ptemp = self._pred
        err = abs(ptemp - temp1); self.last_error = float(err)
        if (px, py) == (x1, y1) and err < 0.08:
            self.self_hits += 1; self.last_tag = "self"
        else:
            self.world_hits += 1; self.last_tag = "world"
        self._pred = None
        return self.last_tag
