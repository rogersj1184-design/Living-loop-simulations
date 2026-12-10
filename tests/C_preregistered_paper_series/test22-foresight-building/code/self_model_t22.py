"""Pillar 3 — a small learned model of the creature itself.

Capabilities (updated from experience):
  - battery cost of moving / resting, charge gained by eating
  - how temperature changes on heat and cold (heat tolerance)
  - whether a chosen move actually succeeds

Agency (comparator):
  - before an act, predict the sensory/body consequences the creature itself should cause
  - after, tag a match as "self" and a mismatch as "world"

These summaries can bias action choice: don't wander farther than remaining
range, avoid a tile that would overheat this body, prefer moves that usually
work, and LOOK when something just happened that the self didn't cause.
"""

from __future__ import annotations

import numpy as np

# Keep tile codes local so this module does not import the simulator.
EMPTY, FOOD, HEAT, COLD, HAZARD, WALL = range(6)
MOVE_ACTS = (0, 1, 2, 3)
N_ACT = 11  # Test 22: SHELTER, PATH, DEPOSIT, WITHDRAW
DIRS = np.array([[0, -1], [1, 0], [0, 1], [-1, 0]])


class SelfModel:
    def __init__(self, rng: np.random.Generator | None = None):
        self.cost_move = 0.020
        self.cost_rest = 0.007
        self.cost_other = 0.010
        self.gain_eat = 0.34
        self.dtemp_heat = 0.045
        self.dtemp_cold = -0.045
        self.move_success = np.full(4, 0.9, dtype=float)
        self.safe_temp_high = 0.85
        self.safe_temp_low = 0.15
        self.self_hits = 0
        self.world_hits = 0
        self.last_tag = "self"
        self.last_error = 0.0
        self._pred = None  # (x, y, bat, temp)
        # Test 22: projected model of its own future needs
        self.act_dbat = {7: -0.03, 8: -0.03, 9: -0.11, 10: 0.0}  # learned battery change of new acts
        self.cost_step = 0.020   # learned battery cost per ordinary step
        self.meal_m = 30.0       # learned steps between eating bouts
        self.meal_g = 0.50       # learned battery gained per eating bout
        self.t = 0
        self.last_eat_t = -99
        self.last_bout_t = None
        self.cur_bout = 0.0

    def project(self, b0: float, H: int):
        """Projected battery trajectory over H steps (sawtooth: drain per step, refill per bout).
        Returns (trajectory, steps until the next expected meal)."""
        since = (self.t - self.last_bout_t) if self.last_bout_t is not None else 0
        nxt = max(1.0, self.meal_m - since)
        first = int(np.ceil(nxt))
        b = b0
        out = np.empty(H)
        for k in range(1, H + 1):
            b -= self.cost_step
            if k >= nxt:
                b = min(1.0, b + self.meal_g)
                nxt += max(1.0, self.meal_m)
            out[k - 1] = max(0.0, b)
        return out, first

    @property
    def self_ratio(self) -> float:
        tot = self.self_hits + self.world_hits
        return (self.self_hits / tot) if tot else 0.5

    def range_steps(self, battery: float) -> float:
        return float(battery / max(self.cost_move, 1e-4))

    def predict(self, action: int, x: int, y: int, bat: float, temp: float, next_tile: int, blocked: bool):
        """Predict the self-caused next position, battery, and temperature."""
        nx, ny = x, y
        nbat = bat
        ntemp = temp
        if action in MOVE_ACTS:
            nbat = max(0.0, bat - self.cost_move)
            if not blocked:
                dx, dy = DIRS[action]
                nx, ny = x + int(dx), y + int(dy)
            ntemp = temp + 0.008
        elif action == 4:  # REST
            nbat = max(0.0, bat - self.cost_rest)
            ntemp = temp + (0.5 - temp) * 0.25
        elif action == 5:  # EAT
            nbat = max(0.0, bat - self.cost_other)
            if next_tile == FOOD:
                nbat = min(1.0, nbat + self.gain_eat)
        elif action >= 7:  # Test 22 investment acts: learned battery change
            nbat = float(np.clip(bat + self.act_dbat[action], 0, 1))
        else:  # LOOK
            nbat = max(0.0, bat - self.cost_other)
        if next_tile == HEAT:
            ntemp = ntemp + self.dtemp_heat
        elif next_tile == COLD:
            ntemp = ntemp + self.dtemp_cold
        else:
            ntemp = ntemp + (0.5 - ntemp) * 0.08
        ntemp = float(np.clip(ntemp, 0, 1))
        nbat = float(np.clip(nbat, 0, 1))
        self._pred = (nx, ny, nbat, ntemp)
        return self._pred

    def observe(
        self,
        action: int,
        x0: int, y0: int, bat0: float, temp0: float,
        x1: int, y1: int, bat1: float, temp1: float,
        tile_now: int,
        blocked: bool,
    ):
        """Update capabilities and tag the change as self or world."""
        alpha = 0.12
        # Test 22: learn the quantities the projection needs
        self.t += 1
        dbat = bat1 - bat0
        if action >= 7:
            self.act_dbat[action] = (1 - alpha) * self.act_dbat[action] + alpha * dbat
        elif action != 5:
            self.cost_step = 0.95 * self.cost_step + 0.05 * max(0.0, -dbat)
        elif dbat > 0:
            if self.t - self.last_eat_t > 3:
                if self.last_bout_t is not None:
                    self.meal_m = 0.85 * self.meal_m + 0.15 * (self.t - self.last_bout_t)
                    self.meal_g = 0.85 * self.meal_g + 0.15 * self.cur_bout
                self.cur_bout = 0.0
                self.last_bout_t = self.t
            self.cur_bout += dbat
            self.last_eat_t = self.t
        if action in MOVE_ACTS:
            observed = max(0.0, bat0 - bat1)
            # Relearn faster when the body is suddenly more expensive than we thought
            # (mid-life weakening). Otherwise keep the usual slow average.
            a_cost = 0.28 if observed > self.cost_move * 1.15 else alpha
            self.cost_move = (1 - a_cost) * self.cost_move + a_cost * observed
            succeeded = (x1, y1) != (x0, y0)
            # If the way was blocked we should not have moved — that is still "I know my body."
            expected_success = not blocked
            i = action
            self.move_success[i] = (1 - alpha) * self.move_success[i] + alpha * (1.0 if succeeded == expected_success else 0.0)
        elif action == 4:
            self.cost_rest = (1 - alpha) * self.cost_rest + alpha * max(0.0, bat0 - bat1)
        elif action == 5 and tile_now == FOOD and bat1 > bat0:
            self.gain_eat = (1 - alpha) * self.gain_eat + alpha * (bat1 - bat0)

        dtemp = temp1 - temp0
        if tile_now == HEAT:
            self.dtemp_heat = (1 - alpha) * self.dtemp_heat + alpha * dtemp
            if 0.35 < temp1 < 0.9:
                self.safe_temp_high = max(self.safe_temp_high * 0.99, temp1)
        elif tile_now == COLD:
            self.dtemp_cold = (1 - alpha) * self.dtemp_cold + alpha * dtemp
            if 0.1 < temp1 < 0.65:
                self.safe_temp_low = min(self.safe_temp_low * 1.01 + 0.0, temp1)

        if self._pred is None:
            return "world"
        px, py, pbat, ptemp = self._pred
        pos_ok = (px, py) == (x1, y1)
        body_err = abs(pbat - bat1) + abs(ptemp - temp1)
        self.last_error = float(body_err)
        # tight match on "I moved where I meant and my body changed as I expected"
        if pos_ok and body_err < 0.08:
            self.self_hits += 1
            self.last_tag = "self"
        else:
            self.world_hits += 1
            self.last_tag = "world"
        self._pred = None
        return self.last_tag

    def score_adjustments(
        self,
        tiles_next,  # length 4, tile type of each neighbor, or None
        blocked,     # length 4
        battery: float,
        temp: float,
        food_pos,
        x: int,
        y: int,
        hungry: bool,
        alarm: bool,
    ) -> np.ndarray:
        """Action-score additives from the self-model, or zeros if unused."""
        adj = np.zeros(N_ACT)
        remaining = self.range_steps(battery)

        # Heat/cold tolerance: don't step onto a tile this body predicts will push it out of range.
        for a in MOVE_ACTS:
            if tiles_next[a] is None:
                continue
            t = tiles_next[a]
            if t == HEAT and temp + self.dtemp_heat > self.safe_temp_high:
                adj[a] -= 0.9
            if t == COLD and temp + self.dtemp_cold < self.safe_temp_low:
                adj[a] -= 0.9
            # Prefer moves this body usually completes.
            adj[a] += 0.35 * (self.move_success[a] - 0.5)

        # Range: use the *relearned* step cost to decide when to head for a
        # charger — not only after the old "hungry" reserve has already tripped,
        # and not only when the charger is already almost out of reach.
        dist = None
        if food_pos is not None:
            dist = abs(food_pos[0] - x) + abs(food_pos[1] - y)
            margin = 8  # arrive with a little charge left
            must_go = remaining <= (dist + margin)
            if must_go or (hungry and remaining <= dist * 1.4):
                urgency = 1.2 if must_go else 0.8
                for a in MOVE_ACTS:
                    if tiles_next[a] is None:
                        continue
                    dx, dy = DIRS[a]
                    after = abs(food_pos[0] - (x + int(dx))) + abs(food_pos[1] - (y + int(dy)))
                    if after < dist:
                        adj[a] += urgency
                    elif after > dist:
                        adj[a] -= 0.5 * urgency
                adj[4] -= 0.5  # don't rest when the tank may not get you there
                adj[6] -= 0.15  # walking to the charger beats inspecting

        # Agency: if the last change was not self-caused, reorient.
        # When range is tight and a charger is known, go there; otherwise LOOK.
        if self.last_tag == "world" and self.last_error > 0.08:
            tight = dist is not None and remaining <= (dist + 8)
            if tight:
                adj[6] += 0.15
            else:
                adj[6] += 0.55  # LOOK
            adj[4] -= 0.35  # don't rest after a shove
        return adj

    def note_external(self):
        """A change the creature did not command (a push, a surprise). Tag it world."""
        self.world_hits += 1
        self.last_tag = "world"
        self.last_error = 0.4
        self._pred = None


def tile_at_safe(tiles, x, y, wall=WALL):
    h, w = tiles.shape[0], tiles.shape[1]
    if not (0 <= x < w and 0 <= y < h):
        return wall
    return int(tiles[y, x])
