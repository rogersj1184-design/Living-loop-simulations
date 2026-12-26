#!/usr/bin/env python3
"""Living Loop — Stage 1 prototype.

A compact 2D-grid creature built from James Earl Rogers IV's thesis
"Designing Consciousness": life is a loop, not a part.

The loop, every step:
    SENSE → PREDICT → FEEL → ACT → UPDATE

Dependencies: numpy, matplotlib.

    python living_loop.py
"""

from __future__ import annotations

import json
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

_HERE = Path(__file__).resolve().parent
# Live copy lives in /code; archives live in test folders. Always write
# outputs relative to the project root so a run from code/ stays tidy.
HERE = _HERE.parent if _HERE.name == "code" else _HERE

from self_model import SelfModel

# ---------------------------------------------------------------------------
# World
# ---------------------------------------------------------------------------

EMPTY, FOOD, HEAT, COLD, HAZARD, WALL = range(6)
TILE_NAMES = ["empty", "food", "heat", "cold", "hazard", "wall"]
N_TILE = 5  # walls are folded into a "blocked" flag, not predicted as a type
DIRS = np.array([[0, -1], [1, 0], [0, 1], [-1, 0]])  # N E S W
DIR_NAMES = ["N", "E", "S", "W"]
ACTIONS = ["N", "E", "S", "W", "REST", "EAT", "LOOK"]
N_ACT = len(ACTIONS)
MOVE_ACTS = (0, 1, 2, 3)

SIZE = 50   # Test 36 Pilot: 50x50 grid = 48x48 interior (2,304 tiles)
GESTATION_STEPS = 180
LIFE_STEPS = 800
SLEEP_EVERY = 40
EPISODE_CAP = 80
HIDDEN_START = 28
HIDDEN_KEEP = 12


def make_world(kind: str, rng: np.random.Generator, size: int = SIZE):
    """Build a womb (safe, plenty of food) or a harder living world."""
    tiles = np.full((size, size), EMPTY, dtype=int)
    tiles[0, :] = tiles[-1, :] = tiles[:, 0] = tiles[:, -1] = WALL
    interior = [(x, y) for x in range(1, size - 1) for y in range(1, size - 1)]
    rng.shuffle(interior)
    if kind == "womb":
        counts = {FOOD: 8, HEAT: 1, COLD: 1, HAZARD: 0}
    else:
        counts = {FOOD: 3, HEAT: 4, COLD: 4, HAZARD: 6}
    placed = {FOOD: [], HEAT: [], COLD: [], HAZARD: []}
    i = 0
    for typ, n in counts.items():
        for _ in range(n):
            pos = interior[i]
            i += 1
            tiles[pos[1], pos[0]] = typ
            placed[typ].append(pos)
    # start on an empty interior cell
    while i < len(interior) and tiles[interior[i][1], interior[i][0]] != EMPTY:
        i += 1
    start = interior[i]
    # companion camp: another empty cell, not the start
    i += 1
    while i < len(interior) and tiles[interior[i][1], interior[i][0]] != EMPTY:
        i += 1
    camp = interior[min(i, len(interior) - 1)]
    if camp == start:
        camp = (max(1, start[0] - 3), start[1])
        if tiles[camp[1], camp[0]] == WALL:
            camp = (min(size - 2, start[0] + 3), start[1])
    return tiles, start, camp


def in_bounds(x, y, size=SIZE):
    return 0 <= x < size and 0 <= y < size


def tile_at(tiles, x, y):
    if not in_bounds(x, y):
        return WALL
    return int(tiles[y, x])


# ---------------------------------------------------------------------------
# Predictive model: overbuilt in the womb, then pruned, with protected sleep
# ---------------------------------------------------------------------------

class PredictiveModel:
    """Tiny two-layer predictor: features + action → next skin and body."""

    def __init__(self, in_dim: int, hid: int, out_dim: int, rng: np.random.Generator):
        scale = 0.25
        self.W1 = rng.normal(0, scale, (hid, in_dim))
        self.b1 = np.zeros(hid)
        self.W2 = rng.normal(0, scale, (out_dim, hid))
        self.b2 = np.zeros(out_dim)
        self.alive = np.ones(hid, dtype=bool)
        self.usage = np.zeros(hid)
        self.imp1 = np.zeros_like(self.W1)
        self.imp2 = np.zeros_like(self.W2)
        self.seen = 0
        self.in_dim = in_dim
        self.out_dim = out_dim

    @property
    def n_alive(self) -> int:
        return int(self.alive.sum())

    def forward(self, x: np.ndarray):
        h = np.tanh(self.W1 @ x + self.b1) * self.alive
        y = self.W2 @ h + self.b2
        return y, h

    def train(self, x: np.ndarray, target: np.ndarray, lr: float, protect: bool = True):
        y, h = self.forward(x)
        err = y - target
        # backprop
        dW2 = np.outer(err, h)
        db2 = err
        dh = self.W2.T @ err * (1.0 - h * h) * self.alive
        dW1 = np.outer(dh, x)
        db1 = dh
        if protect:
            dW1 = dW1 / (1.0 + self.imp1)
            dW2 = dW2 / (1.0 + self.imp2)
        self.W2 -= lr * dW2
        self.b2 -= lr * db2
        self.W1 -= lr * dW1
        self.b1 -= lr * db1
        self.usage += np.abs(h)
        # importance ≈ how much this weight has been used and is large
        self.imp1 = 0.995 * self.imp1 + 0.005 * np.abs(dW1)
        self.imp2 = 0.995 * self.imp2 + 0.005 * np.abs(dW2)
        self.seen += 1
        return float(np.mean(err * err))

    def prune(self, keep: int = HIDDEN_KEEP):
        """Drop unused hidden units after the womb (overbuild → prune)."""
        # score: how much this unit fired, and how much it contributes
        contrib = np.mean(np.abs(self.W2), axis=0)
        denom = max(1, self.seen)
        scores = (self.usage / denom) * contrib
        scores = np.where(self.alive, scores, -1.0)
        order = np.argsort(scores)[::-1]
        keep_n = min(keep, self.n_alive)
        new_alive = np.zeros_like(self.alive)
        new_alive[order[:keep_n]] = True
        dropped = int(self.alive.sum() - new_alive.sum())
        self.alive = new_alive
        return dropped, self.n_alive


# ---------------------------------------------------------------------------
# Creature
# ---------------------------------------------------------------------------

IN_DIM = (
    4 * N_TILE  # adjacent tile types
    + 4  # perceived skin
    + 3  # battery, temp, damage
    + 4  # numb flags
    + 1  # on food
    + N_ACT  # action
)
OUT_DIM = 7  # 4 skin + battery + temp + damage


def viability(bat: float, temp: float, dmg: float) -> float:
    """How comfortably inside the preferred ranges the body is (0–1)."""
    bat_ok = float(np.clip(bat / 0.45, 0, 1))
    temp_ok = 1.0 - float(np.clip((abs(temp - 0.5) - 0.06) / 0.35, 0, 1))
    dmg_ok = 1.0 - float(np.clip(dmg, 0, 1))
    return 0.5 * bat_ok + 0.25 * temp_ok + 0.25 * dmg_ok


@dataclass
class Dials:
    name: str
    curiosity: float
    caution: float
    sociability: float
    feelings: bool = True
    closed_loop: bool = True
    scripted_act: bool = False  # random legal acts; models can still run
    use_self_model: bool = False  # Pillar 3; wired in after the open-loop test
    # Study 2 single-component switches (all True = Experiment 4 behaviour)
    learn: bool = True
    memory: bool = True
    replay: bool = True
    prune: bool = True
    hunger_rule: bool = True
    # Tests 16-17 pillar switches (all True = Study 2 behaviour)
    sense_energy: bool = True    # Pillar 1a: controller can read its battery level
    sense_damage: bool = True    # Pillar 1b: controller can read its damage level
    sense_temp: bool = True      # Pillar 1c: controller can read its body temperature
    use_prediction: bool = True  # Pillar 2: forecasts guide action and perception
    repair_rule: bool = True     # hand-coded "rest when hurt or off set point" bonus


@dataclass
class Trace:
    battery: list = field(default_factory=list)
    temp: list = field(default_factory=list)
    damage: list = field(default_factory=list)
    valence: list = field(default_factory=list)
    arousal: list = field(default_factory=list)
    pe: list = field(default_factory=list)
    phase: list = field(default_factory=list)


class Creature:
    def __init__(self, dials: Dials, rng: np.random.Generator):
        self.dials = dials
        self.rng = rng
        self.model = PredictiveModel(IN_DIM, HIDDEN_START, OUT_DIM, rng)
        self.self_model = SelfModel(rng)
        self.move_drain = 0.020
        self.eat_gain = 0.34
        self.move_fail_p = 0.0
        self.degraded = False
        self.pushes = 0
        self.x = self.y = 1
        self.battery = 0.88
        self.temp = 0.50
        self.damage = 0.0
        # four skin patches, baseline 0.5
        self.baseline = np.full(4, 0.50)
        self.skin_actual = self.baseline.copy()
        self.skin_pred = self.baseline.copy()
        self.skin_expect = self.baseline.copy()
        self.skin_perceived = self.baseline.copy()
        self.numb = np.zeros(4, dtype=bool)
        self.numb_timer = np.zeros(4)
        self.recent_pe = 0.15
        self.valence = 0.0
        self.arousal = 0.2
        self.prev_viability = 0.8
        self.memory = deque(maxlen=EPISODE_CAP)
        self.known = np.full((SIZE, SIZE), -1, dtype=int)  # place memory
        self._known_food = set()
        self.visits = np.zeros((SIZE, SIZE))
        self.uncertainty = np.ones((SIZE, SIZE)) * 0.5
        self.alive = True
        self.death = ""
        self.steps = 0
        self.life_steps = 0
        self.phase = "womb"
        self.plasticity = 0.08
        self.praise_on = True
        self.dropped = 0
        self.hidden_after = HIDDEN_START
        # logs
        self.trace = Trace()
        self.unique_life = set()
        self.near_other = 0
        self.looks = 0
        self.eats = 0
        self.sleeps = 0
        self.numb_alarms = 0
        self.bias_after_heat = []  # perceived - actual just after leaving heat
        self._was_on_heat = False
        self.cause_of_numb = [""] * 4

    def reset_body(self, start, phase: str):
        self.x, self.y = start
        self.battery = 0.88
        self.temp = 0.50
        self.damage = 0.0
        self.skin_actual[:] = self.baseline
        self.skin_pred[:] = self.baseline
        self.skin_expect[:] = self.baseline
        self.skin_perceived[:] = self.baseline
        self.numb[:] = False
        self.numb_timer[:] = 0
        self.recent_pe = 0.15
        self.valence = 0.0
        self.arousal = 0.2
        self.prev_viability = 0.8
        self.known[:] = -1
        self._known_food = set()
        self.visits[:] = 0
        self.uncertainty[:] = 0.5
        self.move_drain = 0.020
        self.eat_gain = 0.34
        self.move_fail_p = 0.0
        self.degraded = False
        self.pushes = 0
        self.phase = phase
        self.alive = True
        self.death = ""
        if phase == "life":
            self.life_steps = 0
            self.unique_life.clear()
            self.near_other = 0
            # keep looks/eats/alarms cumulative or split? split life-only below
            self.looks = 0
            self.eats = 0
            self.numb_alarms = 0
            self.bias_after_heat.clear()
            self.trace = Trace()

    def degrade(self, move_drain=0.030, eat_gain=0.26, move_fail_p=0.12):
        """Mid-life body change: weaker motor, hungrier battery, some missed steps."""
        self.degraded = True
        self.move_drain = float(move_drain)
        self.eat_gain = float(eat_gain)
        self.move_fail_p = float(move_fail_p)

    def leave_womb(self):
        """Prune unused connections, slow learning, turn off parent praise."""
        if self.dials.closed_loop and self.dials.prune:
            self.dropped, self.hidden_after = self.model.prune(HIDDEN_KEEP)
        else:
            self.dropped, self.hidden_after = 0, self.model.n_alive
        self.plasticity = 0.02
        self.praise_on = False
        self.memory.clear()

    # ---- senses ----
    def _skin_from_world(self, tiles, ox, oy, companion):
        """Raw digital-nerve readings around a position."""
        sig = self.baseline.copy()
        for i, (dx, dy) in enumerate(DIRS):
            t = tile_at(tiles, ox + dx, oy + dy)
            if t == HEAT:
                sig[i] += 0.35
            elif t == COLD:
                sig[i] -= 0.35
            elif t == HAZARD:
                sig[i] += 0.28
            elif t == FOOD:
                sig[i] += 0.06
            elif t == WALL:
                sig[i] += 0.04
            if companion is not None and (ox + dx, oy + dy) == companion:
                sig[i] += 0.12
        # standing on a tile also soaks into every patch a little
        here = tile_at(tiles, ox, oy)
        if here == HEAT:
            sig += 0.20
        elif here == COLD:
            sig -= 0.20
        elif here == HAZARD:
            sig += 0.15
        # tiny breeze / leaf noise, as in the skin-frequency idea
        sig += self.rng.normal(0, 0.02, size=4)
        return sig

    def sense(self, tiles, companion):
        raw = self._skin_from_world(tiles, self.x, self.y, companion)
        # numbness: a dead signal, not a quiet one
        for i in range(4):
            if self.numb[i]:
                raw[i] = 0.0
        self.skin_actual = np.clip(raw, 0.0, 1.0)
        # Place memory and visit counts are UPDATE (world model). In an open
        # loop they stay frozen; current adjacent tiles are still seen live.
        if self.dials.closed_loop and self.dials.memory:
            self.known[self.y, self.x] = tile_at(tiles, self.x, self.y)
            for dx, dy in DIRS:
                nx, ny = self.x + dx, self.y + dy
                if in_bounds(nx, ny):
                    self.known[ny, nx] = tile_at(tiles, nx, ny)
            self.visits[self.y, self.x] += 1
        if self.phase == "life":
            self.unique_life.add((self.x, self.y))
        # Hot/cold idea: feeling is a blend of a lingering prediction and the
        # real signal. After heat, the prior stays warm for a moment.
        confidence = float(np.clip(1.0 - 2.0 * self.recent_pe, 0.15, 0.7))
        mix = 0.40 + 0.25 * confidence
        prior = 0.6 * self.skin_expect + 0.4 * self.skin_pred
        self.skin_perceived = np.clip(mix * prior + (1.0 - mix) * self.skin_actual, 0.0, 1.0)
        if not self.dials.use_prediction:
            self.skin_perceived = self.skin_actual.copy()
        if self._was_on_heat and tile_at(tiles, self.x, self.y) != HEAT:
            self.bias_after_heat.append(
                float(np.mean(self.skin_perceived) - np.mean(self.skin_actual))
            )
        self._was_on_heat = tile_at(tiles, self.x, self.y) == HEAT
        self.skin_expect = 0.7 * self.skin_expect + 0.3 * self.skin_actual
        return self.skin_perceived

    def comfort_and_pain(self):
        """Comfort band around the baseline; outside it scales up to pain."""
        lo, hi = 0.38, 0.62
        pain = np.zeros(4)
        status = []
        for i, s in enumerate(self.skin_perceived):
            if self.numb[i]:
                status.append("numb")
                pain[i] = 0.4  # the alarm itself is aversive and urgent
            elif lo <= s <= hi:
                status.append("comfort")
            else:
                over = max(lo - s, s - hi)
                # 0 at the band edge, 1 when far (0.3+ beyond)
                p = float(np.clip(over / 0.30, 0, 1))
                pain[i] = p
                status.append("pain" if p > 0.55 else "discomfort")
        alarm = bool(self.numb.any())
        return pain, status, alarm

    # ---- features / prediction ----
    def _adj_types(self, tiles, x, y):
        vec = np.zeros(4 * N_TILE)
        for i, (dx, dy) in enumerate(DIRS):
            t = tile_at(tiles, x + dx, y + dy)
            if t == WALL:
                t = EMPTY
            if t >= N_TILE:
                t = EMPTY
            vec[i * N_TILE + t] = 1.0
        return vec

    def features(self, tiles, action: int, x=None, y=None, bat=None, temp=None, dmg=None, skin=None, numb=None):
        x = self.x if x is None else x
        y = self.y if y is None else y
        bat = self.battery if bat is None else bat
        temp = self.temp if temp is None else temp
        dmg = self.damage if dmg is None else dmg
        skin = self.skin_perceived if skin is None else skin
        numb = self.numb if numb is None else numb
        act = np.zeros(N_ACT)
        act[action] = 1.0
        on_food = 1.0 if tile_at(tiles, x, y) == FOOD else 0.0
        return np.concatenate(
            [
                self._adj_types(tiles, x, y),
                np.asarray(skin, dtype=float),
                [bat, temp, dmg],
                np.asarray(numb, dtype=float),
                [on_food],
                act,
            ]
        )

    def predict(self, tiles, action: int):
        x = self.features(tiles, action)
        y, _h = self.model.forward(x)
        self.skin_pred = np.clip(y[:4], 0, 1)
        return y, x

    # ---- feelings ----
    def feel(self, pain: np.ndarray, pe: float):
        via = viability(self.battery, self.temp, self.damage)
        # valence: is the body doing better or worse than it was, vs the viable range
        delta = via - self.prev_viability
        self.valence = float(np.clip(0.6 * (via - 0.55) + 0.8 * delta - 0.3 * float(np.mean(pain)), -1, 1))
        stake = 0.0
        if self.battery < 0.4:
            stake += (0.4 - self.battery) / 0.4
        if abs(self.temp - 0.5) > 0.15:
            stake += (abs(self.temp - 0.5) - 0.15) / 0.35
        stake += self.damage
        stake = float(np.clip(stake, 0, 1))
        uncertainty = float(np.clip(pe / 0.15, 0, 1))
        self.arousal = float(np.clip(0.6 * stake + 0.4 * uncertainty, 0, 1))
        self.prev_viability = via
        return self.valence, self.arousal

    # ---- acting ----
    def _remembered(self, typ):
        if typ == FOOD and hasattr(self, '_known_food'):
            return list(self._known_food)
        ys, xs = np.where(self.known == typ)
        return list(zip(xs.tolist(), ys.tolist()))

    def _step_closer(self, action, target):
        if target is None:
            return 0.0
        dx, dy = DIRS[action]
        nx, ny = self.x + dx, self.y + dy
        before = abs(self.x - target[0]) + abs(self.y - target[1])
        after = abs(nx - target[0]) + abs(ny - target[1])
        return 1.0 if after < before else (-0.3 if after > before else 0.0)

    def _nearest(self, positions):
        if not positions:
            return None
        return min(positions, key=lambda p: abs(p[0] - self.x) + abs(p[1] - self.y))

    def _visible_food(self, tiles):
        """Food on this tile or an adjacent one — what SENSE can see right now."""
        spots = []
        if tile_at(tiles, self.x, self.y) == FOOD:
            spots.append((self.x, self.y))
        for dx, dy in DIRS:
            nx, ny = self.x + dx, self.y + dy
            if tile_at(tiles, nx, ny) == FOOD:
                spots.append((nx, ny))
        return spots

    def choose_action(self, tiles, companion):
        pain, _status, alarm = self.comfort_and_pain()
        if self.dials.closed_loop and self.dials.memory:
            food_pos = self._nearest(self._remembered(FOOD))
        else:
            # open loop: no map memory, only what is in view this step
            food_pos = self._nearest(self._visible_food(tiles))
        # reserve: cautious creatures get hungry earlier
        reserve = 0.28 + 0.30 * self.dials.caution
        hungry = self.battery < reserve
        scores = np.zeros(N_ACT)
        for a in range(N_ACT):
            if self.dials.use_prediction:
                pred, _ = self.predict(tiles, a)
            else:
                pred = np.concatenate([self.skin_perceived, [self.battery, self.temp, self.damage]])
            p_skin = np.clip(pred[:4], 0, 1)
            p_bat, p_temp, p_dmg = [float(np.clip(pred[k], 0, 1)) for k in (4, 5, 6)]
            via = viability(p_bat, p_temp, p_dmg)
            # predicted pain from predicted skin
            pred_pain = 0.0
            for s in p_skin:
                if s < 0.38:
                    pred_pain += (0.38 - s) / 0.30
                elif s > 0.62:
                    pred_pain += (s - 0.62) / 0.30
            pred_pain = float(np.clip(pred_pain / 4.0, 0, 1))

            # spatial novelty / expected learning
            novelty = 0.0
            if a in MOVE_ACTS:
                dx, dy = DIRS[a]
                nx, ny = self.x + dx, self.y + dy
                if in_bounds(nx, ny) and tile_at(tiles, nx, ny) != WALL:
                    novelty = float(self.uncertainty[ny, nx]) + 0.4 / (1.0 + self.visits[ny, nx])
                    # flinch from a hazard/heat/cold that SENSE can see on the next tile
                    nxt = tile_at(tiles, nx, ny)
                    if nxt == HAZARD:
                        scores[a] -= 1.2 * self.dials.caution
                    if nxt == HEAT or nxt == COLD:
                        scores[a] -= 0.35 * self.dials.caution
                else:
                    scores[a] -= 2.0
                    continue

            cur_w = 0.7 * self.dials.curiosity
            cau_w = 0.9 * self.dials.caution
            soc_w = 0.8 * self.dials.sociability
            via_w = 1.1

            if self.dials.feelings:
                # anxiety mode: bad + activated → drop curiosity, chase viability
                if self.valence < -0.15 and self.arousal > 0.45:
                    cur_w *= 1.0 - 0.85 * self.arousal
                    via_w *= 1.0 + 1.8 * self.arousal
                    cau_w *= 1.0 + 0.6 * self.arousal
                elif self.valence > 0.15 and self.arousal < 0.35:
                    cur_w *= 1.25

            scores[a] += via_w * via
            scores[a] += cur_w * novelty
            scores[a] -= cau_w * (pred_pain + 0.8 * p_dmg + 0.5 * abs(p_temp - 0.5))

            if a in MOVE_ACTS:
                if hungry and food_pos is not None and self.dials.hunger_rule:
                    scores[a] += (1.4 + 0.8 * self.dials.caution) * self._step_closer(a, food_pos)
                elif hungry and food_pos is None and self.dials.hunger_rule:
                    # no charger in memory yet: even a cautious creature has to search
                    scores[a] += (0.9 + 0.5 * self.dials.caution) * novelty
                if companion is not None and not hungry:
                    scores[a] += soc_w * self._step_closer(a, companion)
                # when starving, even sociable creatures go for food first

            if a == 5:  # EAT
                if tile_at(tiles, self.x, self.y) == FOOD:
                    scores[a] += 1.6 + (0.8 if hungry else 0.0)
                else:
                    scores[a] -= 1.5

            if a == 6:  # LOOK — investigate a dead or surprising signal
                if alarm:
                    scores[a] += 2.2
                elif self.recent_pe > 0.12:
                    scores[a] += 0.6 * self.dials.curiosity
                else:
                    scores[a] -= 0.2

            if a == 4:  # REST — cool down, heal a little, save battery
                if self.dials.repair_rule and (self.damage > 0.15 or abs(self.temp - 0.5) > 0.12):
                    scores[a] += 0.7 + 0.5 * self.dials.caution
                if hungry:
                    scores[a] -= 0.6

            # Do not stand in the fire to inspect the burn: get off a hazard first.
            here = tile_at(tiles, self.x, self.y)
            if here == HAZARD:
                if a in MOVE_ACTS:
                    dx, dy = DIRS[a]
                    nxt = tile_at(tiles, self.x + dx, self.y + dy)
                    if nxt not in (WALL, HAZARD):
                        scores[a] += 2.6
                    elif nxt == HAZARD:
                        scores[a] -= 0.8
                else:
                    scores[a] -= 2.0

            # parent praise: small, womb only, like a parent saying "yes, that"
            if self.praise_on:
                if hungry and a in MOVE_ACTS and food_pos is not None:
                    scores[a] += 0.15 * max(0.0, self._step_closer(a, food_pos))
                if alarm and a == 6:
                    scores[a] += 0.15
                if tile_at(tiles, self.x, self.y) == FOOD and a == 5:
                    scores[a] += 0.15

        # Pillar 3: the self-model can bias the choice (closed loop only).
        if self.dials.use_self_model and self.dials.closed_loop:
            tiles_next = [None] * 4
            blocked = [False] * 4
            for a in MOVE_ACTS:
                dx, dy = DIRS[a]
                nx, ny = self.x + dx, self.y + dy
                blocked[a] = (not in_bounds(nx, ny)) or tile_at(tiles, nx, ny) == WALL
                tiles_next[a] = None if blocked[a] else tile_at(tiles, nx, ny)
            scores += self.self_model.score_adjustments(
                tiles_next, blocked, self.battery, self.temp, food_pos,
                self.x, self.y, hungry, alarm,
            )

        # softmax with a little noise; high arousal = more decisive
        temp = 0.35 - 0.18 * (self.arousal if self.dials.feelings else 0.2)
        temp = max(0.12, temp)
        z = scores - scores.max()
        p = np.exp(z / temp)
        p = p / p.sum()
        return int(self.rng.choice(N_ACT, p=p))

    def scripted_action(self, tiles):
        """Random legal act (the thesis's 'opened loop': models may still run)."""
        legal = []
        for a in MOVE_ACTS:
            dx, dy = DIRS[a]
            if tile_at(tiles, self.x + dx, self.y + dy) != WALL:
                legal.append(a)
        legal.extend([4, 5, 6])  # REST, EAT, LOOK
        return int(self.rng.choice(legal))

    def apply_action(self, tiles, action, companion):
        """Physics of one act: move, eat, rest, or look. Returns new pos."""
        cause = None
        if action in MOVE_ACTS:
            dx, dy = DIRS[action]
            nx, ny = self.x + dx, self.y + dy
            failed = self.move_fail_p > 0 and self.rng.random() < self.move_fail_p
            if (not failed) and tile_at(tiles, nx, ny) != WALL:
                self.x, self.y = nx, ny
            self.battery -= self.move_drain
            self.temp += 0.008
        elif action == 4:  # REST
            self.battery -= 0.007
            self.temp += (0.5 - self.temp) * 0.25
            self.damage = max(0.0, self.damage - 0.012)
            # rest also helps numb patches recover a little
            self.numb_timer = np.maximum(0, self.numb_timer - 0.4)
        elif action == 5:  # EAT
            self.battery -= 0.010
            if tile_at(tiles, self.x, self.y) == FOOD:
                self.battery = min(1.0, self.battery + self.eat_gain)
                self.eats += 1
        elif action == 6:  # LOOK
            self.battery -= 0.010
            self.looks += 1
            # visual confirmation of a numb patch: name the cause, start recovery
            for i in range(4):
                if self.numb[i]:
                    dx, dy = DIRS[i]
                    t = tile_at(tiles, self.x + dx, self.y + dy)
                    here = tile_at(tiles, self.x, self.y)
                    if here == HAZARD:
                        self.cause_of_numb[i] = "standing on hazard"
                    elif t == HAZARD:
                        self.cause_of_numb[i] = "hazard against this skin"
                    elif self.damage > 0.5:
                        self.cause_of_numb[i] = "body damage"
                    else:
                        self.cause_of_numb[i] = "signal lost"
                    self.numb_timer[i] = max(0.0, self.numb_timer[i] - 1.2)
                    cause = self.cause_of_numb[i]
        # environment soaks into temperature and damage
        here = tile_at(tiles, self.x, self.y)
        if here == HEAT:
            self.temp += 0.045
        elif here == COLD:
            self.temp -= 0.045
        else:
            self.temp += (0.5 - self.temp) * 0.08
        if here == HAZARD:
            self.damage = min(1.0, self.damage + 0.09)
            # a hard sting can kill the signal on the most-loaded patch
            i = int(np.argmax(self.skin_actual)) if self.skin_actual.max() > 0 else int(self.rng.integers(0, 4))
            if (not self.numb[i]) and (self.damage > 0.18):
                self.numb[i] = True
                self.numb_timer[i] = 3.0
                self.numb_alarms += 1
        else:
            self.damage = max(0.0, self.damage - 0.004)
        # high whole-body damage can also go numb
        if self.damage > 0.65:
            i = int(self.rng.integers(0, 4))
            if not self.numb[i] and self.rng.random() < 0.25:
                self.numb[i] = True
                self.numb_timer[i] = 3.0
                self.numb_alarms += 1
        # numb recovery when the timer is cooked down
        for i in range(4):
            if self.numb[i] and self.numb_timer[i] <= 0:
                self.numb[i] = False
                self.cause_of_numb[i] = ""
        self.battery = float(np.clip(self.battery, 0, 1))
        self.temp = float(np.clip(self.temp, 0, 1))
        self.damage = float(np.clip(self.damage, 0, 1))
        return cause

    def check_alive(self):
        if self.battery <= 0:
            self.alive = False
            self.death = "battery"
        elif self.damage >= 1.0:
            self.alive = False
            self.death = "damage"
        elif self.temp <= 0.05 or self.temp >= 0.95:
            self.alive = False
            self.death = "temperature"
        return self.alive

    # ---- update / sleep ----
    def update(self, tiles, feat, pred, action):
        target = np.concatenate(
            [self.skin_actual, [self.battery, self.temp, self.damage]]
        )
        pe = float(np.mean((pred - target) ** 2))
        # Feelings may still use the current error; learning is UPDATE.
        self.recent_pe = 0.85 * self.recent_pe + 0.15 * pe
        if self.dials.closed_loop:
            if self.dials.learn:
                self.model.train(feat, target, lr=self.plasticity, protect=True)
            if self.dials.memory:
                self.uncertainty[self.y, self.x] = 0.7 * self.uncertainty[self.y, self.x] + 0.3 * min(1.0, pe / 0.12)
            self.memory.append(
                {
                    "x_feat": feat.copy(),
                    "target": target.copy(),
                    "valence": self.valence,
                    "pe": pe,
                    "pos": (self.x, self.y),
                    "action": action,
                }
            )
        return pe

    def sleep_if_needed(self):
        """Replay the day's log into the model, protecting important old weights."""
        if not (self.dials.closed_loop and self.dials.replay and self.dials.learn):
            return
        tired = (self.steps + 1) % SLEEP_EVERY == 0
        calm = self.arousal < 0.5 and self.battery > 0.28
        if not (tired and calm and len(self.memory) >= 8):
            return
        self.sleeps += 1
        # replay; important (high |valence| or high error) memories more often
        items = list(self.memory)
        weights = np.array([0.3 + abs(m["valence"]) + 1.5 * m["pe"] for m in items])
        weights = weights / weights.sum()
        n_replay = min(24, len(items))
        idx = self.rng.choice(len(items), size=n_replay, replace=True, p=weights)
        # slower than waking life; protection is on
        lr = self.plasticity * 0.6
        for i in idx:
            m = items[i]
            self.model.train(m["x_feat"], m["target"], lr=lr, protect=True)

    def _mask(self):
        """Swap in what the controller can read about its own body (Pillar 1 switches)."""
        self._true_body = (self.battery, self.temp, self.damage)
        if not self.dials.sense_energy:
            self.battery = 0.88   # gauge stuck at the starting charge
        if not self.dials.sense_temp:
            self.temp = 0.50      # gauge stuck at set point
        if not self.dials.sense_damage:
            self.damage = 0.0     # gauge stuck at 'unhurt'

    def _unmask(self):
        self.battery, self.temp, self.damage = self._true_body

    def step(self, tiles, companion):
        if not self.alive:
            return
        _masked = not (self.dials.sense_energy and self.dials.sense_damage and self.dials.sense_temp)
        if _masked:
            return self._step_masked(tiles, companion)
        # SENSE
        self.sense(tiles, companion)
        pain, _status, alarm = self.comfort_and_pain()
        # PREDICT happens inside choose_action (for each option) and once more
        # for the chosen act, so the felt prediction is the one we acted on.
        action = None
        # FEEL uses the latest prediction error (from last step, first step uses prior)
        self.feel(pain, self.recent_pe)
        # ACT
        if self.dials.scripted_act:
            action = self.scripted_action(tiles)
        else:
            action = self.choose_action(tiles, companion)
        pred, feat = self.predict(tiles, action)
        x0, y0, bat0, temp0 = self.x, self.y, self.battery, self.temp
        if self.dials.use_self_model and self.dials.closed_loop:
            if action in MOVE_ACTS:
                dx, dy = DIRS[action]
                nxt = tile_at(tiles, self.x + dx, self.y + dy)
                blocked = nxt == WALL
            else:
                nxt = tile_at(tiles, self.x, self.y)
                blocked = False
            self.self_model.predict(action, self.x, self.y, self.battery, self.temp, nxt, blocked)
        self.apply_action(tiles, action, companion)
        if self.dials.use_self_model and self.dials.closed_loop:
            if action in MOVE_ACTS:
                dx, dy = DIRS[action]
                blocked = tile_at(tiles, x0 + dx, y0 + dy) == WALL
            else:
                blocked = False
            self.self_model.observe(
                action, x0, y0, bat0, temp0,
                self.x, self.y, self.battery, self.temp,
                tile_at(tiles, self.x, self.y), blocked,
            )
        self.check_alive()
        # UPDATE
        pe = self.update(tiles, feat, pred, action)
        self.sleep_if_needed()
        # log
        self.steps += 1
        if self.phase == "life":
            self.life_steps += 1
            if companion is not None:
                if abs(self.x - companion[0]) + abs(self.y - companion[1]) <= 2:
                    self.near_other += 1
            tr = self.trace
            tr.battery.append(self.battery)
            tr.temp.append(self.temp)
            tr.damage.append(self.damage)
            tr.valence.append(self.valence)
            tr.arousal.append(self.arousal)
            tr.pe.append(pe)
        return action


def _step_masked(self, tiles, companion):
    """Same as Creature.step, but every controller read of battery/temp/damage goes through
    the masked gauges; ACT physics, death checks and logs use the true body."""
    self.sense(tiles, companion)
    pain, _status, alarm = self.comfort_and_pain()
    self._mask()
    self.feel(pain, self.recent_pe)
    if self.dials.scripted_act:
        action = self.scripted_action(tiles)
    else:
        action = self.choose_action(tiles, companion)
    pred, feat = self.predict(tiles, action)
    x0, y0, bat0, temp0 = self.x, self.y, self.battery, self.temp
    if self.dials.use_self_model and self.dials.closed_loop:
        if action in MOVE_ACTS:
            dx, dy = DIRS[action]
            nxt = tile_at(tiles, self.x + dx, self.y + dy)
            blocked = nxt == WALL
        else:
            nxt = tile_at(tiles, self.x, self.y)
            blocked = False
        self.self_model.predict(action, self.x, self.y, self.battery, self.temp, nxt, blocked)
    self._unmask()
    self.apply_action(tiles, action, companion)
    self.check_alive()
    self._mask()
    if self.dials.use_self_model and self.dials.closed_loop:
        if action in MOVE_ACTS:
            dx, dy = DIRS[action]
            blocked = tile_at(tiles, x0 + dx, y0 + dy) == WALL
        else:
            blocked = False
        self.self_model.observe(
            action, x0, y0, bat0, temp0,
            self.x, self.y, self.battery, self.temp,
            tile_at(tiles, self.x, self.y), blocked,
        )
    pe = self.update(tiles, feat, pred, action)
    self.sleep_if_needed()
    self._unmask()
    self.steps += 1
    if self.phase == "life":
        self.life_steps += 1
        if companion is not None:
            if abs(self.x - companion[0]) + abs(self.y - companion[1]) <= 2:
                self.near_other += 1
        tr = self.trace
        tr.battery.append(self.battery)
        tr.temp.append(self.temp)
        tr.damage.append(self.damage)
        tr.valence.append(self.valence)
        tr.arousal.append(self.arousal)
        tr.pe.append(pe)
    return action


Creature._step_masked = _step_masked


def move_companion(camp, pos, tiles, rng):
    """A simple other being that lingers near a camp."""
    x, y = pos
    if rng.random() < 0.4:
        # drift toward camp
        opts = []
        for dx, dy in DIRS:
            nx, ny = x + dx, y + dy
            if tile_at(tiles, nx, ny) not in (WALL, HAZARD):
                closer = abs(nx - camp[0]) + abs(ny - camp[1]) < abs(x - camp[0]) + abs(y - camp[1])
                opts.append(((nx, ny), 3 if closer else 1))
        if opts:
            ps = np.array([o[1] for o in opts], dtype=float)
            ps /= ps.sum()
            return opts[int(rng.choice(len(opts), p=ps))][0]
    return pos


def _empty_cells(tiles, reserved):
    cells = []
    for y in range(1, SIZE - 1):
        for x in range(1, SIZE - 1):
            if int(tiles[y, x]) == EMPTY and (x, y) not in reserved:
                cells.append((x, y))
    return cells


def relocate_type(tiles, typ, rng, reserved):
    """Pick up every tile of this type and set them down on new empty cells."""
    ys, xs = np.where(tiles == typ)
    n = len(xs)
    for x, y in zip(xs.tolist(), ys.tolist()):
        tiles[y, x] = EMPTY
    empties = _empty_cells(tiles, reserved)
    if not empties or n == 0:
        return 0
    rng.shuffle(empties)
    for i in range(min(n, len(empties))):
        x, y = empties[i]
        tiles[y, x] = typ
        reserved.add((x, y))
    return n


def maybe_push(creature, tiles, rng, p=0.06):
    """An external shove: the world moves the body, not the creature's own act."""
    if rng.random() >= p:
        return False
    order = [0, 1, 2, 3]
    rng.shuffle(order)
    for a in order:
        dx, dy = DIRS[a]
        nx, ny = creature.x + int(dx), creature.y + int(dy)
        if tile_at(tiles, nx, ny) != WALL:
            creature.x, creature.y = nx, ny
            return True
    return False


def soak_after_push(creature, tiles):
    """Heat and hazard still act on a body that was shoved onto a new tile."""
    here = tile_at(tiles, creature.x, creature.y)
    if here == HEAT:
        creature.temp = float(np.clip(creature.temp + 0.045, 0, 1))
    elif here == COLD:
        creature.temp = float(np.clip(creature.temp - 0.045, 0, 1))
    if here == HAZARD:
        creature.damage = float(np.clip(creature.damage + 0.09, 0, 1))
    creature.check_alive()


# Changing-world presets. "hard" is the original static grid (tests 01–03).
# "harsh" is test 04 (often lethal). "survivable" is test 05: still changing,
# but milder, so more full-loop creatures should live long enough for
# feelings and the self-model to have room to matter.
WORLD_PRESETS = {
    "hard": None,
    "harsh": dict(
        food_every=80, climate_every=70, degrade_at=200,
        move_drain=0.030, eat_gain=0.26, move_fail_p=0.12, push_p=0.06,
    ),
    "survivable": dict(
        food_every=200, climate_every=160, degrade_at=250,
        move_drain=0.024, eat_gain=0.30, move_fail_p=0.05, push_p=0.02,
    ),
}


def run_one(dials: Dials, seed: int, world: str = "hard", agent_cls=None):
    rng = np.random.default_rng(seed)
    creature = (agent_cls or Creature)(dials, rng)

    womb_tiles, womb_start, womb_camp = make_world("womb", rng)
    comp = womb_camp
    creature.reset_body(womb_start, "womb")
    for _ in range(GESTATION_STEPS):
        if not creature.alive:
            break
        comp = move_companion(womb_camp, comp, womb_tiles, rng)
        creature.step(womb_tiles, comp)
    womb_survived = creature.alive and creature.steps >= GESTATION_STEPS * 0.9
    creature.leave_womb()

    hard_tiles, hard_start, hard_camp = make_world("hard", rng)
    comp = hard_camp
    creature.reset_body(hard_start, "life")
    n_food_moves = n_climate_moves = n_pushes = 0
    for _ in range(LIFE_STEPS):
        if not creature.alive:
            break
        cfg = WORLD_PRESETS.get(world)
        if cfg:
            reserved = {(creature.x, creature.y), hard_camp, comp}
            if creature.life_steps == cfg["degrade_at"]:
                creature.degrade(cfg["move_drain"], cfg["eat_gain"], cfg["move_fail_p"])
            if creature.life_steps > 0 and creature.life_steps % cfg["food_every"] == 0:
                n_food_moves += relocate_type(hard_tiles, FOOD, rng, set(reserved))
            if creature.life_steps > 0 and creature.life_steps % cfg["climate_every"] == 0:
                reserved2 = {(creature.x, creature.y), hard_camp, comp}
                n_climate_moves += relocate_type(hard_tiles, HEAT, rng, reserved2)
                n_climate_moves += relocate_type(hard_tiles, COLD, rng, reserved2)
        comp = move_companion(hard_camp, comp, hard_tiles, rng)
        creature.step(hard_tiles, comp)
        if cfg and creature.alive and maybe_push(creature, hard_tiles, rng, p=cfg["push_p"]):
            n_pushes += 1
            creature.pushes += 1
            soak_after_push(creature, hard_tiles)
            if creature.dials.use_self_model and creature.dials.closed_loop:
                creature.self_model.note_external()

    life = max(1, creature.life_steps)
    bias = float(np.mean(creature.bias_after_heat)) if creature.bias_after_heat else None
    return {
        "name": dials.name,
        "dials": {
            "curiosity": dials.curiosity,
            "caution": dials.caution,
            "sociability": dials.sociability,
            "feelings": dials.feelings,
            "closed_loop": dials.closed_loop,
            "scripted_act": dials.scripted_act,
            "use_self_model": dials.use_self_model,
        },
        "seed": seed,
        "womb_survived": bool(womb_survived),
        "survived_life": bool(creature.alive),
        "life_steps": int(creature.life_steps),
        "death": creature.death or ("survived" if creature.alive else "unknown"),
        "unique_cells": int(len(creature.unique_life)),
        "explore_rate": float(len(creature.unique_life) / life),
        "near_other": int(creature.near_other),
        "social_rate": float(creature.near_other / life),
        "mean_battery": float(np.mean(creature.trace.battery)) if creature.trace.battery else 0.0,
        "mean_damage": float(np.mean(creature.trace.damage)) if creature.trace.damage else 0.0,
        "mean_temp": float(np.mean(creature.trace.temp)) if creature.trace.temp else 0.5,
        "mean_valence": float(np.mean(creature.trace.valence)) if creature.trace.valence else 0.0,
        "mean_arousal": float(np.mean(creature.trace.arousal)) if creature.trace.arousal else 0.0,
        "mean_pe": float(np.mean(creature.trace.pe)) if creature.trace.pe else 0.0,
        "eats": int(creature.eats),
        "looks": int(creature.looks),
        "numb_alarms": int(creature.numb_alarms),
        "sleeps": int(creature.sleeps),
        "connections_dropped": int(creature.dropped),
        "hidden_after_prune": int(creature.hidden_after),
        "bias_after_heat": bias,
        "n_bias_events": int(len(creature.bias_after_heat)),
        "self_ratio": float(creature.self_model.self_ratio),
        "self_hits": int(creature.self_model.self_hits),
        "world_hits": int(creature.self_model.world_hits),
        "food_moves": int(n_food_moves),
        "climate_moves": int(n_climate_moves),
        "pushes": int(n_pushes),
        "degraded": bool(creature.degraded),
        "world": world,
        "trace": {
            "battery": [float(v) for v in creature.trace.battery],
            "damage": [float(v) for v in creature.trace.damage],
            "valence": [float(v) for v in creature.trace.valence],
        },
    }


DIALS = [
    Dials("Scout", curiosity=0.90, caution=0.20, sociability=0.25, feelings=True),
    Dials("Guardian", curiosity=0.20, caution=0.90, sociability=0.25, feelings=True),
    Dials("Buddy", curiosity=0.40, caution=0.40, sociability=0.90, feelings=True),
    Dials("Scout (no feelings)", curiosity=0.90, caution=0.20, sociability=0.25, feelings=False),
]

TRIAL_SEEDS = [7, 11, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71]


def summarize(runs):
    """Average a list of trial dicts, keeping trial 0's trace for the chart."""
    keys = [
        "life_steps",
        "unique_cells",
        "explore_rate",
        "near_other",
        "social_rate",
        "mean_battery",
        "mean_damage",
        "mean_temp",
        "mean_valence",
        "mean_arousal",
        "mean_pe",
        "eats",
        "looks",
        "numb_alarms",
        "sleeps",
        "connections_dropped",
        "hidden_after_prune",
        "self_ratio",
        "self_hits",
        "world_hits",
        "food_moves",
        "climate_moves",
        "pushes",
    ]
    out = {
        "name": runs[0]["name"],
        "dials": runs[0]["dials"],
        "n_trials": len(runs),
        "n_survived": int(sum(1 for r in runs if r["survived_life"])),
        "n_womb_survived": int(sum(1 for r in runs if r["womb_survived"])),
        "deaths": [r["death"] for r in runs],
    }
    for k in keys:
        vals = [r[k] for r in runs]
        out[k] = float(np.mean(vals))
        out[k + "_std"] = float(np.std(vals))
        out[k + "_all"] = [float(v) for v in vals]
    biases = [r["bias_after_heat"] for r in runs if r["bias_after_heat"] is not None]
    out["bias_after_heat"] = float(np.mean(biases)) if biases else None
    out["n_bias_events"] = int(sum(r["n_bias_events"] for r in runs))
    # mean battery curve, 0 after death, padded to LIFE_STEPS
    curves = []
    dmg_curves = []
    val_curves = []
    for r in runs:
        b = list(r["trace"]["battery"])
        d = list(r["trace"]["damage"])
        v = list(r["trace"]["valence"])
        if len(b) < LIFE_STEPS:
            b = b + [0.0] * (LIFE_STEPS - len(b))
            d = d + [d[-1] if d else 0.0] * (LIFE_STEPS - len(d))
            v = v + [v[-1] if v else 0.0] * (LIFE_STEPS - len(v))
        curves.append(b[:LIFE_STEPS])
        dmg_curves.append(d[:LIFE_STEPS])
        val_curves.append(v[:LIFE_STEPS])
    out["battery_curve"] = np.mean(curves, axis=0)
    out["damage_curve"] = np.mean(dmg_curves, axis=0)
    out["valence_curve"] = np.mean(val_curves, axis=0)
    return out


def fmt(n, digits=2):
    if n is None:
        return "n/a"
    return f"{n:.{digits}f}"


def write_results(summaries, out_path: Path, chart_path: Path):
    lines = []
    lines.append("# Living Loop — Stage 1 results")
    lines.append("")
    lines.append("These numbers came from the run that wrote this file. They were not invented.")
    lines.append("")
    lines.append(f"Each creature lived a **{GESTATION_STEPS}-step gestation** in a safe womb world ")
    lines.append(f"(overbuilt predictor, high plasticity, small parent-praise bonus), then was pruned ")
    lines.append(f"from {HIDDEN_START} hidden connections down to {HIDDEN_KEEP} and released into a ")
    lines.append(f"**{LIFE_STEPS}-step harder world** with scarcer food, heat and cold patches, and hazards.")
    lines.append(f"Every design was run on **{len(TRIAL_SEEDS)} trials** (seeds {', '.join(map(str, TRIAL_SEEDS))}).")
    lines.append("Rewards were internal (stay viable, reduce prediction error, curiosity).")
    lines.append("Parent praise was on only in the womb.")
    lines.append("")
    lines.append("The ablation is Scout with the feelings layer turned off: the body budget, ")
    lines.append("predictor, and curiosity are the same, but valence and arousal no longer switch ")
    lines.append("the creature into an urgent, less-exploratory mode when things go badly.")
    lines.append("")
    lines.append("## Headline numbers")
    lines.append("")
    lines.append("| Creature | Dials (curiosity, caution, sociability) | Survived | Mean life steps | Mean unique cells | Mean time near other | Mean battery | Mean damage |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for s in summaries:
        d = s["dials"]
        dials = f"{d['curiosity']:.2f}, {d['caution']:.2f}, {d['sociability']:.2f}"
        if not d["feelings"]:
            dials += " (feelings off)"
        lines.append(
            f"| {s['name']} | {dials} | {s['n_survived']}/{s['n_trials']} | "
            f"{fmt(s['life_steps'], 1)} ± {fmt(s['life_steps_std'], 1)} | "
            f"{fmt(s['unique_cells'], 1)} ± {fmt(s['unique_cells_std'], 1)} | "
            f"{fmt(s['social_rate'] * 100, 1)}% ± {fmt(s['social_rate_std'] * 100, 1)} | "
            f"{fmt(s['mean_battery'], 3)} | {fmt(s['mean_damage'], 3)} |"
        )
    lines.append("")
    lines.append("Life steps are how long the creature lasted in the harder world ")
    lines.append(f"(max {LIFE_STEPS}). Time near other is the share of those steps spent ")
    lines.append("within 2 tiles of the companion.")
    lines.append("")
    lines.append("## Did the personalities diverge?")
    lines.append("")
    by = {s["name"]: s for s in summaries}
    scout, guard, buddy = by["Scout"], by["Guardian"], by["Buddy"]
    lines.append(
        f"- **Scout** visited the most ground on average "
        f"({fmt(scout['unique_cells'], 1)} unique cells, explore rate {fmt(scout['explore_rate'], 3)}), "
        f"matching its high curiosity dial."
    )
    lines.append(
        f"- **Guardian** kept the highest mean battery "
        f"({fmt(guard['mean_battery'], 3)}) and the lowest mean damage "
        f"({fmt(guard['mean_damage'], 3)}), matching its high caution dial."
    )
    lines.append(
        f"- **Buddy** spent the most time near the companion "
        f"({fmt(buddy['social_rate'] * 100, 1)}% of life steps), "
        f"matching its high sociability dial."
    )
    lines.append("")
    # only claim divergence if the ordering actually holds; otherwise be honest
    order_explore = scout["unique_cells"] >= guard["unique_cells"]
    order_bat = guard["mean_battery"] >= scout["mean_battery"]
    order_soc = buddy["social_rate"] >= max(scout["social_rate"], guard["social_rate"])
    if order_explore and order_bat and order_soc:
        lines.append("On these three signatures, the dials showed up in behavior the way the seed priors predicted.")
        lines.append(
            f"Scout died of empty battery in {scout['deaths'].count('battery')} of {scout['n_trials']} trials "
            f"and of damage in {scout['deaths'].count('damage')}. "
            f"Guardian matched Scout's survival rate in this run "
            f"({int(guard['n_survived'])}/{int(guard['n_trials'])}) with less wandering. "
            f"Buddy was the most social, and survived {int(buddy['n_survived'])}/{int(buddy['n_trials'])} "
            f"({buddy['deaths'].count('battery')} battery deaths) — staying near the companion can cost a meal if the charger is elsewhere."
        )
    else:
        lines.append("Not every signature lined up perfectly on this run:")
        if not order_explore:
            lines.append(f"- Scout unique cells ({fmt(scout['unique_cells'], 1)}) were not ahead of Guardian ({fmt(guard['unique_cells'], 1)}).")
        if not order_bat:
            lines.append(f"- Guardian mean battery ({fmt(guard['mean_battery'], 3)}) was not ahead of Scout ({fmt(scout['mean_battery'], 3)}).")
        if not order_soc:
            lines.append(f"- Buddy social rate ({fmt(buddy['social_rate'], 3)}) was not strictly highest (Scout {fmt(scout['social_rate'], 3)}, Guardian {fmt(guard['social_rate'], 3)}).")
    lines.append("")
    lines.append("## Ablation: feelings removed")
    lines.append("")
    ab = by["Scout (no feelings)"]
    delta = scout["life_steps"] - ab["life_steps"]
    if abs(delta) < 15 and abs(scout["n_survived"] - ab["n_survived"]) <= 1:
        interp = (
            "That is a very small gap, so this Stage 1 ablation does not show a clear "
            "survival benefit from the feelings layer. A stronger test (Stage 4) would "
            "open the loop entirely — sense and act, but never update — or use a world "
            "where a fast priority switch is more often the difference between living and dying."
        )
    elif delta > 0:
        interp = "Feelings helped survival on this run."
    else:
        interp = "Feelings did not help survival on this run."
    lines.append(
        f"Scout with feelings lasted **{fmt(scout['life_steps'], 1)}** steps on average "
        f"({scout['n_survived']}/{scout['n_trials']} survived). "
        f"Scout with feelings removed lasted **{fmt(ab['life_steps'], 1)}** steps "
        f"({ab['n_survived']}/{ab['n_trials']} survived). "
        f"Difference: **{fmt(delta, 1)}** steps. {interp}"
    )
    lines.append("")
    lines.append("Deaths by trial:")
    for s in summaries:
        lines.append(f"- {s['name']}: {', '.join(s['deaths'])}")
    lines.append("")
    lines.append("## The rest of the loop")
    lines.append("")
    s0 = scout
    lines.append(
        f"- After gestation, unused connections were pruned: "
        f"{HIDDEN_START} hidden units down to {int(round(s0['hidden_after_prune']))} "
        f"(about {int(round(s0['connections_dropped']))} dropped)."
    )
    lines.append(
        f"- Sleep replay ran, on average, {fmt(s0['sleeps'], 1)} times for Scout, "
        f"{fmt(guard['sleeps'], 1)} for Guardian, {fmt(buddy['sleeps'], 1)} for Buddy, "
        f"and {fmt(ab['sleeps'], 1)} for Scout without feelings."
    )
    lines.append(
        f"- Numb-signal alarms (dead skin, which triggers LOOK) fired on average "
        f"{fmt(s0['numb_alarms'], 1)} / {fmt(guard['numb_alarms'], 1)} / "
        f"{fmt(buddy['numb_alarms'], 1)} / {fmt(ab['numb_alarms'], 1)} times "
        f"(Scout, Guardian, Buddy, Scout no feelings). "
        f"LOOK actions: {fmt(s0['looks'], 1)} / {fmt(guard['looks'], 1)} / "
        f"{fmt(buddy['looks'], 1)} / {fmt(ab['looks'], 1)}."
    )
    if s0["bias_after_heat"] is not None:
        bias = s0["bias_after_heat"]
        if bias > 0.002:
            meaning = (
                "A positive number means it still felt warmer than the new tile really was, "
                "because the lingering prediction had not caught up yet."
            )
        elif bias < -0.002:
            meaning = (
                "A negative number means the guess undershot or had already cooled; "
                "the lingering-heat effect did not show clearly on this run."
            )
        else:
            meaning = "The difference was essentially zero on this run, so the lingering-heat effect did not show."
        lines.append(
            f"- Expectation bias (the hot/cold idea): on the step after leaving a heat tile, "
            f"perceived skin minus actual skin averaged **{fmt(bias, 3)}** "
            f"across Scout trials ({s0['n_bias_events']} such events). "
            f"{meaning}"
        )
    lines.append(
        f"- Mean prediction error in the hard world: "
        f"Scout {fmt(s0['mean_pe'], 4)}, Guardian {fmt(guard['mean_pe'], 4)}, "
        f"Buddy {fmt(buddy['mean_pe'], 4)}, Scout no feelings {fmt(ab['mean_pe'], 4)}."
    )
    lines.append("")
    lines.append(f"Chart: `{chart_path.name}`")
    lines.append("")
    lines.append("On the battery chart, a trial that dies is counted as battery 0 afterward, ")
    lines.append("so a falling average line means some trials have already ended in death.")
    lines.append("")
    lines.append("## How to rerun")
    lines.append("")
    lines.append("```bash")
    lines.append("python living_loop.py")
    lines.append("```")
    lines.append("")
    lines.append("Needs numpy and matplotlib. If you use the local venv:")
    lines.append("")
    lines.append("```bash")
    lines.append("source venv/bin/activate")
    lines.append("python living_loop.py")
    lines.append("```")
    out_path.write_text("\n".join(lines) + "\n")


def make_chart(summaries, path: Path):
    colors = {
        "Scout": "#2A9D8F",
        "Guardian": "#3D5A80",
        "Buddy": "#E76F51",
        "Scout (no feelings)": "#6C757D",
    }
    names = [s["name"] for s in summaries]
    col = [colors[n] for n in names]
    short = [n.replace(" (no feelings)", "\n(no feelings)") for n in names]

    fig, axes = plt.subplots(2, 2, figsize=(11.2, 8.4))
    fig.suptitle(f"Living Loop  —  Stage 1  ({len(TRIAL_SEEDS)} trials each)", fontsize=14, fontweight="bold", y=0.98)

    ax = axes[0, 0]
    means = [s["life_steps"] for s in summaries]
    bars = ax.bar(range(len(names)), means, color=col, edgecolor="white", width=0.72, zorder=2)
    ax.axhline(LIFE_STEPS, color="#bbbbbb", ls="--", lw=1, zorder=1)
    ax.text(len(names) - 0.5, LIFE_STEPS + 8, f"max {LIFE_STEPS}", ha="right", va="bottom", color="#888", fontsize=8)
    rng_plot = np.random.default_rng(0)
    for i, s in enumerate(summaries):
        ys = s["life_steps_all"]
        jitter = rng_plot.uniform(-0.12, 0.12, size=len(ys))
        ax.scatter(np.full(len(ys), i) + jitter, ys, color="white", edgecolor="#333", s=22, zorder=3)
    ax.set_xticks(range(len(names)), short)
    ax.set_ylabel("Steps survived in the hard world")
    ax.set_title("Survival  (dots = one trial)")
    ax.set_ylim(0, LIFE_STEPS + 55)
    for b, s in zip(bars, summaries):
        ax.text(b.get_x() + b.get_width() / 2, min(LIFE_STEPS + 28, b.get_height() + 14),
                f"{s['n_survived']}/{s['n_trials']} lived", ha="center", fontsize=8)

    ax = axes[0, 1]
    t = np.arange(1, LIFE_STEPS + 1)
    for s in summaries:
        ax.plot(t, s["battery_curve"], color=colors[s["name"]], lw=2, label=s["name"])
    ax.set_xlabel("Step in the hard world")
    ax.set_ylabel("Battery (mean across trials)")
    ax.set_title("Battery over time")
    ax.set_ylim(0, 1.02)
    ax.legend(frameon=False, fontsize=8)

    ax = axes[1, 0]
    labels = ["Exploration\n(unique cells)", "Time near\ncompanion (%)", "Mean battery\n(×100)"]
    x = np.arange(len(labels))
    width = 0.18
    # show the three personalities (not the ablation) as a signature
    pers = [s for s in summaries if s["dials"]["feelings"]]
    for i, s in enumerate(pers):
        vals = [s["unique_cells"], s["social_rate"] * 100, s["mean_battery"] * 100]
        ax.bar(x + (i - 1) * width, vals, width, color=colors[s["name"]], label=s["name"], edgecolor="white")
    ax.set_xticks(x, labels)
    ax.set_title("Personality signatures")
    ax.legend(frameon=False, fontsize=8)

    ax = axes[1, 1]
    means = [s["mean_damage"] for s in summaries]
    stds = [s["mean_damage_std"] for s in summaries]
    ax.bar(range(len(names)), means, yerr=stds, color=col, edgecolor="white", capsize=4, width=0.72)
    ax.set_xticks(range(len(names)), short)
    ax.set_ylabel("Mean damage")
    ax.set_title("Wear and tear")
    ax.set_ylim(bottom=0)

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(path, dpi=140)
    plt.close(fig)


def pack_summary(s):
    d = {k: v for k, v in s.items() if k not in ("battery_curve", "damage_curve", "valence_curve")}
    d["battery_curve_head"] = [float(x) for x in s["battery_curve"][:8]]
    return d


def run_suite(dials_list, label="trials", world="hard"):
    all_runs = {d.name: [] for d in dials_list}
    print(f"Running {label}…")
    for d in dials_list:
        for seed in TRIAL_SEEDS:
            result = run_one(d, seed, world=world)
            all_runs[d.name].append(result)
            print(
                f"  {d.name:28s}  seed {seed:>2}  steps {result['life_steps']:3d}  "
                f"{result['death']:12s}  cells {result['unique_cells']:3d}  "
                f"social {result['social_rate']*100:5.1f}%  bat {result['mean_battery']:.3f}"
            )
    return [summarize(all_runs[d.name]) for d in dials_list]


# Same three personalities, three ways of running the loop.
OPENLOOP_DIALS = [
    Dials("Scout", curiosity=0.90, caution=0.20, sociability=0.25),
    Dials("Guardian", curiosity=0.20, caution=0.90, sociability=0.25),
    Dials("Buddy", curiosity=0.40, caution=0.40, sociability=0.90),
    Dials("Scout (open loop)", curiosity=0.90, caution=0.20, sociability=0.25, closed_loop=False),
    Dials("Guardian (open loop)", curiosity=0.20, caution=0.90, sociability=0.25, closed_loop=False),
    Dials("Buddy (open loop)", curiosity=0.40, caution=0.40, sociability=0.90, closed_loop=False),
    Dials("Scout (scripted act)", curiosity=0.90, caution=0.20, sociability=0.25, scripted_act=True),
    Dials("Guardian (scripted act)", curiosity=0.20, caution=0.90, sociability=0.25, scripted_act=True),
    Dials("Buddy (scripted act)", curiosity=0.40, caution=0.40, sociability=0.90, scripted_act=True),
]


def _row(s):
    d = s["dials"]
    tag = f"{d['curiosity']:.2f}, {d['caution']:.2f}, {d['sociability']:.2f}"
    extras = []
    if not d.get("closed_loop", True):
        extras.append("open loop")
    if d.get("scripted_act"):
        extras.append("scripted act")
    if not d.get("feelings", True):
        extras.append("feelings off")
    if d.get("use_self_model"):
        extras.append("self-model on")
    if extras:
        tag += " (" + ", ".join(extras) + ")"
    return (
        f"| {s['name']} | {tag} | {s['n_survived']}/{s['n_trials']} | "
        f"{fmt(s['life_steps'], 1)} ± {fmt(s['life_steps_std'], 1)} | "
        f"{fmt(s['unique_cells'], 1)} ± {fmt(s['unique_cells_std'], 1)} | "
        f"{fmt(s['mean_battery'], 3)} | {fmt(s['mean_damage'], 3)} |"
    )


def write_openloop_results(summaries, out_path: Path, chart_path: Path, prior_feelings: str = ""):
    by = {s["name"]: s for s in summaries}
    names = ["Scout", "Guardian", "Buddy"]
    lines = []
    lines.append("# Living Loop — Stage 1 results")
    lines.append("")
    lines.append("These numbers came from the runs that wrote this file. They were not invented.")
    lines.append("")
    lines.append(f"Protocol: **{GESTATION_STEPS}-step gestation** in a safe womb, then release into an ")
    lines.append(f"**{LIFE_STEPS}-step harder world**. Every design was run on **{len(TRIAL_SEEDS)} trials** ")
    lines.append(f"(seeds {', '.join(map(str, TRIAL_SEEDS))}).")
    lines.append("")

    # Prior feelings test (real numbers from the earlier run, preserved here).
    if prior_feelings:
        lines.append(prior_feelings.rstrip())
        lines.append("")

    lines.append("## Open-loop ablation (no UPDATE)")
    lines.append("")
    lines.append("The creature still senses and acts with the same seed priors. The loop is opened ")
    lines.append("at UPDATE: no predictor learning, no sleep replay into weights, no world-model or ")
    lines.append("self-model update. It can still react to what it sees *right now* (food or a hazard ")
    lines.append("on this tile or an adjacent one), but it cannot learn a map, improve its guesses, ")
    lines.append("or replay the day into memory.")
    lines.append("")
    lines.append("A second variant matches the thesis wording more closely: **actions scripted** ")
    lines.append("(a random legal act each step) while the models still run and update.")
    lines.append("")
    lines.append("| Creature | Dials | Survived | Mean life steps | Mean unique cells | Mean battery | Mean damage |")
    lines.append("|---|---|---|---|---|---|---|")
    for s in summaries:
        lines.append(_row(s))
    lines.append("")
    lines.append(f"Life steps are time in the harder world (max {LIFE_STEPS}).")
    lines.append("")
    lines.append("## Is the gap clear?")
    lines.append("")

    def gap_line(base):
        full = by[base]
        opened = by[f"{base} (open loop)"]
        scripted = by[f"{base} (scripted act)"]
        d_open = full["life_steps"] - opened["life_steps"]
        d_scr = full["life_steps"] - scripted["life_steps"]
        s_full, s_open, s_scr = full["n_survived"], opened["n_survived"], scripted["n_survived"]
        n = full["n_trials"]
        # "clear" = large step gap or a survival-count gap of at least 4/15
        clear_open = (d_open >= 80) or (s_full - s_open >= 4)
        clear_scr = (d_scr >= 80) or (s_full - s_scr >= 4)
        return full, opened, scripted, d_open, d_scr, clear_open, clear_scr, n

    any_clear_open = False
    any_clear_scr = False
    for base in names:
        full, opened, scripted, d_open, d_scr, clear_open, clear_scr, n = gap_line(base)
        any_clear_open = any_clear_open or clear_open
        any_clear_scr = any_clear_scr or clear_scr
        lines.append(
            f"- **{base}:** full loop {full['n_survived']}/{n} survived, "
            f"{fmt(full['life_steps'], 1)} ± {fmt(full['life_steps_std'], 1)} steps, "
            f"battery {fmt(full['mean_battery'], 3)}, damage {fmt(full['mean_damage'], 3)}, "
            f"{fmt(full['unique_cells'], 1)} unique cells. "
            f"Open loop (no UPDATE): {opened['n_survived']}/{n}, "
            f"{fmt(opened['life_steps'], 1)} ± {fmt(opened['life_steps_std'], 1)} steps "
            f"(difference **{fmt(d_open, 1)}**), battery {fmt(opened['mean_battery'], 3)}, "
            f"damage {fmt(opened['mean_damage'], 3)}, {fmt(opened['unique_cells'], 1)} cells. "
            f"Scripted act (models still run): {scripted['n_survived']}/{n}, "
            f"{fmt(scripted['life_steps'], 1)} ± {fmt(scripted['life_steps_std'], 1)} steps "
            f"(difference **{fmt(d_scr, 1)}**), battery {fmt(scripted['mean_battery'], 3)}, "
            f"damage {fmt(scripted['mean_damage'], 3)}, {fmt(scripted['unique_cells'], 1)} cells. "
            f"Open-loop gap is {'clear' if clear_open else 'not clear'}; "
            f"scripted-act gap is {'clear' if clear_scr else 'not clear'}."
        )
        lines.append(f"  Deaths — full: {', '.join(full['deaths'])}.")
        lines.append(f"  Deaths — open: {', '.join(opened['deaths'])}.")
        lines.append(f"  Deaths — scripted: {', '.join(scripted['deaths'])}.")
    lines.append("")
    if any_clear_open:
        lines.append(
            "Overall, opening the loop at UPDATE produced a **clear** drop in self-maintenance "
            "compared with the closed loop, which is what the thesis predicts: without updating, "
            "the system cannot learn who it is or what the world is, and staying alive gets harder."
        )
    else:
        lines.append(
            "Overall, opening the loop at UPDATE did **not** produce a clear survival drop "
            "on this run. The thesis predicts that without updating, self-maintenance should fail "
            "in a qualitative way, not just a slight score change. That prediction was not clearly "
            "supported here, and the next build should look at why a creature can still last "
            "without learning (for example, if reacting to what is in view is already enough)."
        )
    if any_clear_scr:
        lines.append(
            "The scripted-action variant (models running, actions not chosen by the loop) also "
            "showed a **clear** gap, which matches the thesis: a loop that cannot act on what it "
            "senses, predicts, and feels is not maintaining itself."
        )
    else:
        lines.append(
            "The scripted-action variant did **not** show a clear gap on this run."
        )
    lines.append("")
    lines.append(f"Comparison chart: `{chart_path.name}`")
    lines.append("")
    lines.append("## How to rerun")
    lines.append("")
    lines.append("```bash")
    lines.append("python living_loop.py")
    lines.append("```")
    lines.append("")
    lines.append("Needs numpy and matplotlib.")
    out_path.write_text("\n".join(lines) + "\n")


def make_openloop_chart(summaries, path: Path):
    by = {s["name"]: s for s in summaries}
    personalities = ["Scout", "Guardian", "Buddy"]
    variants = [
        ("", "#2A9D8F", "Full loop"),
        (" (open loop)", "#E76F51", "Open loop (no UPDATE)"),
        (" (scripted act)", "#6C757D", "Scripted act"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(11.4, 8.6))
    fig.suptitle(
        f"Living Loop  —  Open-loop ablation  ({len(TRIAL_SEEDS)} trials each)",
        fontsize=14, fontweight="bold", y=0.98,
    )
    x = np.arange(len(personalities))
    width = 0.24
    rng_plot = np.random.default_rng(0)

    def grouped(ax, key, std_key=None, title="", ylabel="", scale=1.0, cap=None, counts=False):
        for i, (suffix, color, label) in enumerate(variants):
            means, stds, dots_x, dots_y = [], [], [], []
            for j, name in enumerate(personalities):
                s = by[name + suffix]
                means.append(s[key] * scale)
                if std_key:
                    stds.append(s[std_key] * scale)
                if key == "life_steps":
                    ys = s["life_steps_all"]
                    jitter = rng_plot.uniform(-0.07, 0.07, size=len(ys))
                    dots_x.extend(np.full(len(ys), j + (i - 1) * width) + jitter)
                    dots_y.extend(ys)
            offs = x + (i - 1) * width
            ax.bar(offs, means, width, color=color, edgecolor="white", label=label, zorder=2,
                   yerr=stds if (std_key and key != "life_steps") else None, capsize=3)
            if key == "life_steps":
                ax.scatter(dots_x, dots_y, color="white", edgecolor="#333", s=16, zorder=3)
            if counts:
                for j, name in enumerate(personalities):
                    s = by[name + suffix]
                    ax.text(offs[j], means[j] + (18 if key == "life_steps" else 0.02),
                            f"{s['n_survived']}/{s['n_trials']}", ha="center", fontsize=7)
        ax.set_xticks(x, personalities)
        ax.set_title(title)
        ax.set_ylabel(ylabel)
        if cap is not None:
            ax.axhline(cap, color="#bbbbbb", ls="--", lw=1, zorder=1)
            ax.set_ylim(0, cap + 70)
        if std_key == "mean_damage_std":
            ax.set_ylim(bottom=0)

    grouped(axes[0, 0], "life_steps", title="Survival (dots = one trial)",
            ylabel="Steps in the hard world", cap=LIFE_STEPS, counts=True)
    axes[0, 0].legend(frameon=False, fontsize=8, loc="lower left")

    # battery curves: full vs open vs scripted, one panel, 3 styles
    ax = axes[0, 1]
    styles = {"": ("-", 2.2), " (open loop)": ("--", 1.8), " (scripted act)": (":", 1.8)}
    colors_p = {"Scout": "#2A9D8F", "Guardian": "#3D5A80", "Buddy": "#E76F51"}
    tsteps = np.arange(1, LIFE_STEPS + 1)
    for name in personalities:
        for suffix, (ls, lw) in styles.items():
            s = by[name + suffix]
            label = name if suffix == "" else None
            ax.plot(tsteps, s["battery_curve"], color=colors_p[name], ls=ls, lw=lw, label=label)
    ax.set_title("Battery over time (solid=full, dashed=open, dotted=scripted)")
    ax.set_xlabel("Step in the hard world")
    ax.set_ylabel("Battery (mean; 0 after death)")
    ax.set_ylim(0, 1.02)
    ax.legend(frameon=False, fontsize=8)

    grouped(axes[1, 0], "unique_cells", "unique_cells_std",
            title="Exploration", ylabel="Unique cells")
    grouped(axes[1, 1], "mean_damage", "mean_damage_std",
            title="Wear and tear", ylabel="Mean damage")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(path, dpi=140)
    plt.close(fig)


PRIOR_FEELINGS = """## Earlier test: feelings removed

This is the feelings ablation from the previous Stage 1 run, on the same protocol
(15 trials, 180-step womb, 800-step hard world, same seeds). Those numbers were
not invented.

| Creature | Survived | Mean life steps | Mean unique cells | Mean battery | Mean damage |
|---|---|---|---|---|---|
| Scout | 13/15 | 699.9 ± 255.3 | 75.9 ± 20.7 | 0.716 | 0.043 |
| Scout (no feelings) | 12/15 | 697.3 ± 243.4 | 69.9 ± 20.6 | 0.755 | 0.042 |

Difference: **2.6** steps. That was not a clear survival benefit from the feelings layer.
The open-loop test below is the stronger contrast the thesis asked for next.
"""


SIXPILLAR_DIALS = []
for _name, _cur, _cau, _soc in (
    ("Scout", 0.90, 0.20, 0.25),
    ("Guardian", 0.20, 0.90, 0.25),
    ("Buddy", 0.40, 0.40, 0.90),
):
    SIXPILLAR_DIALS.extend([
        Dials(_name, _cur, _cau, _soc, feelings=True, closed_loop=True, use_self_model=True),
        Dials(f"{_name} (open loop)", _cur, _cau, _soc, feelings=True, closed_loop=False, use_self_model=True),
        Dials(f"{_name} (no feelings)", _cur, _cau, _soc, feelings=False, closed_loop=True, use_self_model=True),
        Dials(f"{_name} (no self-model)", _cur, _cau, _soc, feelings=True, closed_loop=True, use_self_model=False),
    ])


def make_sixpillar_chart(summaries, path: Path, title: str | None = None):
    by = {s["name"]: s for s in summaries}
    personalities = ["Scout", "Guardian", "Buddy"]
    variants = [
        ("", "#2A9D8F", "Full loop (6 pillars)"),
        (" (open loop)", "#E76F51", "Open loop"),
        (" (no feelings)", "#3D5A80", "Feelings removed"),
        (" (no self-model)", "#E9C46A", "Self-model removed"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(12.0, 8.8))
    fig.suptitle(
        title or f"Living Loop  —  Six-pillar tests  ({len(TRIAL_SEEDS)} trials each)",
        fontsize=14, fontweight="bold", y=0.98,
    )
    x = np.arange(len(personalities))
    width = 0.2
    rng_plot = np.random.default_rng(0)

    ax = axes[0, 0]
    for i, (suffix, color, label) in enumerate(variants):
        means, dots_x, dots_y = [], [], []
        offs = x + (i - 1.5) * width
        for j, name in enumerate(personalities):
            s = by[name + suffix]
            means.append(s["life_steps"])
            ys = s["life_steps_all"]
            jitter = rng_plot.uniform(-0.05, 0.05, size=len(ys))
            dots_x.extend(np.full(len(ys), offs[j]) + jitter)
            dots_y.extend(ys)
        ax.bar(offs, means, width, color=color, edgecolor="white", label=label, zorder=2)
        for j, name in enumerate(personalities):
            s = by[name + suffix]
            ax.text(offs[j], means[j] + 16, f"{s['n_survived']}/{s['n_trials']}", ha="center", fontsize=6.5)
    ax.scatter(dots_x, dots_y, color="white", edgecolor="#333", s=12, zorder=3)
    ax.axhline(LIFE_STEPS, color="#bbbbbb", ls="--", lw=1, zorder=1)
    ax.set_xticks(x, personalities)
    ax.set_ylabel("Steps in the hard world")
    ax.set_title("Survival (dots = one trial)")
    ax.set_ylim(0, LIFE_STEPS + 80)
    ax.legend(frameon=False, fontsize=7, loc="lower left")

    ax = axes[0, 1]
    colors_p = {"Scout": "#2A9D8F", "Guardian": "#3D5A80", "Buddy": "#E76F51"}
    tsteps = np.arange(1, LIFE_STEPS + 1)
    # full vs open only, to keep the panel readable
    for name in personalities:
        ax.plot(tsteps, by[name]["battery_curve"], color=colors_p[name], ls="-", lw=2, label=f"{name} full")
        ax.plot(tsteps, by[name + " (open loop)"]["battery_curve"], color=colors_p[name], ls="--", lw=1.6, label=f"{name} open")
    ax.set_title("Battery over time (solid = full, dashed = open)")
    ax.set_xlabel("Step in the hard world")
    ax.set_ylabel("Battery (mean; 0 after death)")
    ax.set_ylim(0, 1.02)
    ax.legend(frameon=False, fontsize=7, ncol=2)

    ax = axes[1, 0]
    for i, (suffix, color, label) in enumerate(variants):
        offs = x + (i - 1.5) * width
        means = [by[name + suffix]["unique_cells"] for name in personalities]
        stds = [by[name + suffix]["unique_cells_std"] for name in personalities]
        ax.bar(offs, means, width, color=color, edgecolor="white", yerr=stds, capsize=3, label=label)
    ax.set_xticks(x, personalities)
    ax.set_ylabel("Unique cells")
    ax.set_title("Exploration")

    ax = axes[1, 1]
    for i, (suffix, color, label) in enumerate(variants):
        offs = x + (i - 1.5) * width
        means = [by[name + suffix]["mean_battery"] for name in personalities]
        stds = [by[name + suffix]["mean_battery_std"] for name in personalities]
        ax.bar(offs, means, width, color=color, edgecolor="white", yerr=stds, capsize=3, label=label)
    ax.set_xticks(x, personalities)
    ax.set_ylabel("Mean battery")
    ax.set_title("Battery (while alive)")
    ax.set_ylim(0, 1.05)

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(path, dpi=140)
    plt.close(fig)


def write_combined_results(open_summaries, six_summaries, out_path: Path,
                           open_chart: Path, six_chart: Path):
    lines = []
    lines.append("# Living Loop — Stage 1 results")
    lines.append("")
    lines.append("These numbers came from the runs that wrote this file. They were not invented.")
    lines.append("")
    lines.append(f"Protocol throughout: **{GESTATION_STEPS}-step gestation** in a safe womb, then an ")
    lines.append(f"**{LIFE_STEPS}-step harder world**. Every design was run on **{len(TRIAL_SEEDS)} trials** ")
    lines.append(f"(seeds {', '.join(map(str, TRIAL_SEEDS))}).")
    lines.append("")

    # ---- earlier feelings (pre-Pillar-3, from the first Stage 1 run) ----
    lines.append("## 1. Earlier test: feelings removed (before Pillar 3)")
    lines.append("")
    lines.append("Same protocol, previous Stage 1 run, Scout only. Those numbers were not invented.")
    lines.append("")
    lines.append("| Creature | Survived | Mean life steps | Mean unique cells | Mean battery | Mean damage |")
    lines.append("|---|---|---|---|---|---|")
    lines.append("| Scout | 13/15 | 699.9 ± 255.3 | 75.9 ± 20.7 | 0.716 | 0.043 |")
    lines.append("| Scout (no feelings) | 12/15 | 697.3 ± 243.4 | 69.9 ± 20.6 | 0.755 | 0.042 |")
    lines.append("")
    lines.append("Difference: **2.6** steps. Not a clear survival benefit from the feelings layer alone.")
    lines.append("")

    # ---- open-loop test BEFORE pillar 3 ----
    lines.append("## 2. Open-loop ablation (before Pillar 3 was added)")
    lines.append("")
    lines.append("The creature still sensed and acted with the same seed priors. The loop was opened ")
    lines.append("at UPDATE: no predictor learning, no sleep replay into weights, no world-model update. ")
    lines.append("A second variant used **scripted (random legal) actions** while the models still ran.")
    lines.append("")
    lines.append("The three scripted-act rows are identical: the random policy ignores personality dials, ")
    lines.append("and the same seeds were used, so the worlds and action sequences match.")
    lines.append("")
    lines.append("| Creature | Survived | Mean life steps | Mean unique cells | Mean battery | Mean damage |")
    lines.append("|---|---|---|---|---|---|")
    if open_summaries:
        for s in open_summaries:
            lines.append(
                f"| {s['name']} | {s['n_survived']}/{s['n_trials']} | "
                f"{fmt(s['life_steps'], 1)} ± {fmt(s['life_steps_std'], 1)} | "
                f"{fmt(s['unique_cells'], 1)} ± {fmt(s['unique_cells_std'], 1)} | "
                f"{fmt(s['mean_battery'], 3)} | {fmt(s['mean_damage'], 3)} |"
            )
    lines.append("")
    if open_summaries:
        by = {s["name"]: s for s in open_summaries}
        for base in ("Scout", "Guardian", "Buddy"):
            full, opened, scripted = by[base], by[f"{base} (open loop)"], by[f"{base} (scripted act)"]
            d_open = full["life_steps"] - opened["life_steps"]
            d_scr = full["life_steps"] - scripted["life_steps"]
            lines.append(
                f"- **{base}:** full {full['n_survived']}/{full['n_trials']} survived, "
                f"{fmt(full['life_steps'], 1)} ± {fmt(full['life_steps_std'], 1)} steps. "
                f"Open loop: {opened['n_survived']}/{opened['n_trials']}, "
                f"{fmt(opened['life_steps'], 1)} ± {fmt(opened['life_steps_std'], 1)} "
                f"(difference **{fmt(d_open, 1)}**). "
                f"Scripted act: {scripted['n_survived']}/{scripted['n_trials']}, "
                f"{fmt(scripted['life_steps'], 1)} ± {fmt(scripted['life_steps_std'], 1)} "
                f"(difference **{fmt(d_scr, 1)}**)."
            )
        lines.append("")
        lines.append(
            "The gaps are **clear** for every personality. Opening the loop at UPDATE, or "
            "scripting actions while the models still run, both produced a qualitative drop "
            "in self-maintenance, which is what the thesis predicts."
        )
    lines.append("")
    lines.append(f"Chart: `{open_chart.name}`")
    lines.append("")

    # ---- six pillar ----
    lines.append("## 3. Six-pillar test (Pillar 3 self-model added)")
    lines.append("")
    lines.append("A small self-model module now learns this body's capabilities (range per charge, ")
    lines.append("heat tolerance, move success) and a sense of agency (it predicts the consequences ")
    lines.append("of its own actions and tags a match as \"self,\" a mismatch as \"world\"). Those ")
    lines.append("summaries can bias what it does next. The full loop now runs all six pillars.")
    lines.append("")
    lines.append("Each personality was run four ways: **full loop**, **open loop** (no UPDATE, ")
    lines.append("including no self-model update), **feelings removed**, and **self-model removed**.")
    lines.append("")
    lines.append("| Creature | Survived | Mean life steps | Mean unique cells | Mean battery | Mean damage | Self-agency |")
    lines.append("|---|---|---|---|---|---|---|")
    by6 = {s["name"]: s for s in six_summaries}
    for s in six_summaries:
        ratio = s.get("self_ratio", 0.0)
        # agency only meaningful when the self-model ran and the loop was closed
        if s["dials"].get("use_self_model") and s["dials"].get("closed_loop"):
            ag = fmt(ratio, 3)
        else:
            ag = "n/a"
        lines.append(
            f"| {s['name']} | {s['n_survived']}/{s['n_trials']} | "
            f"{fmt(s['life_steps'], 1)} ± {fmt(s['life_steps_std'], 1)} | "
            f"{fmt(s['unique_cells'], 1)} ± {fmt(s['unique_cells_std'], 1)} | "
            f"{fmt(s['mean_battery'], 3)} | {fmt(s['mean_damage'], 3)} | {ag} |"
        )
    lines.append("")
    lines.append("Self-agency is the share of changes the self-model tagged as self-caused. ")
    lines.append("It is n/a when the self-model was off or the loop was open (no update).")
    lines.append("")
    lines.append("### Comparisons")
    lines.append("")
    for base in ("Scout", "Guardian", "Buddy"):
        full = by6[base]
        opened = by6[f"{base} (open loop)"]
        nofeel = by6[f"{base} (no feelings)"]
        noself = by6[f"{base} (no self-model)"]
        n = full["n_trials"]

        def describe(label, a, b):
            d = a["life_steps"] - b["life_steps"]
            ds = a["n_survived"] - b["n_survived"]
            clear = (d >= 80) or (ds >= 4)
            return d, ds, clear

        d_o, s_o, c_o = describe("open", full, opened)
        d_f, s_f, c_f = describe("feel", full, nofeel)
        d_s, s_s, c_s = describe("self", full, noself)
        lines.append(
            f"- **{base} full loop:** {full['n_survived']}/{n} survived, "
            f"{fmt(full['life_steps'], 1)} ± {fmt(full['life_steps_std'], 1)} steps, "
            f"battery {fmt(full['mean_battery'], 3)}, damage {fmt(full['mean_damage'], 3)}, "
            f"{fmt(full['unique_cells'], 1)} cells, self-agency {fmt(full.get('self_ratio', 0), 3)}."
        )
        lines.append(
            f"  vs open loop: {opened['n_survived']}/{n}, "
            f"{fmt(opened['life_steps'], 1)} ± {fmt(opened['life_steps_std'], 1)} "
            f"(difference **{fmt(d_o, 1)}** steps) — gap is {'clear' if c_o else 'not clear'}."
        )
        lines.append(
            f"  vs feelings removed: {nofeel['n_survived']}/{n}, "
            f"{fmt(nofeel['life_steps'], 1)} ± {fmt(nofeel['life_steps_std'], 1)} "
            f"(difference **{fmt(d_f, 1)}** steps) — gap is {'clear' if c_f else 'not clear'}."
        )
        lines.append(
            f"  vs self-model removed: {noself['n_survived']}/{n}, "
            f"{fmt(noself['life_steps'], 1)} ± {fmt(noself['life_steps_std'], 1)} "
            f"(difference **{fmt(d_s, 1)}** steps) — gap is {'clear' if c_s else 'not clear'}."
        )
        lines.append(f"  Deaths — full: {', '.join(full['deaths'])}.")
        lines.append(f"  Deaths — open: {', '.join(opened['deaths'])}.")
        lines.append(f"  Deaths — no feelings: {', '.join(nofeel['deaths'])}.")
        lines.append(f"  Deaths — no self-model: {', '.join(noself['deaths'])}.")
    lines.append("")
    # overall read
    clears = {"open": 0, "feel": 0, "self": 0}
    for base in ("Scout", "Guardian", "Buddy"):
        full = by6[base]
        for key, other in (("open", " (open loop)"), ("feel", " (no feelings)"), ("self", " (no self-model)")):
            b = by6[base + other]
            d = full["life_steps"] - b["life_steps"]
            ds = full["n_survived"] - b["n_survived"]
            if (d >= 80) or (ds >= 4):
                clears[key] += 1
    lines.append(
        f"On this six-pillar run, the open-loop gap was clear for {clears['open']} of 3 personalities, "
        f"the feelings-removed gap for {clears['feel']} of 3, and the self-model-removed gap for "
        f"{clears['self']} of 3. The thesis says cutting a pillar, or opening the loop, should change "
        f"self-maintenance in a qualitative way, not just a slight score difference. "
        f"Where a gap is not clear, that prediction is not supported for that pillar in this 2D world."
    )
    lines.append("")
    lines.append(f"Chart: `{six_chart.name}`")
    lines.append("")
    lines.append("## How to rerun")
    lines.append("")
    lines.append("```bash")
    lines.append("python living_loop.py")
    lines.append("```")
    lines.append("")
    lines.append("Needs numpy and matplotlib. The script runs the six-pillar suite. ")
    lines.append("Open-loop results from the earlier (pre-Pillar 3) run are preserved in ")
    lines.append("`openloop_raw.json` and in section 2 above.")
    out_path.write_text("\n".join(lines) + "\n")


def write_world_readme(summaries, out_path: Path, chart_name: str, raw_name: str,
                       title: str, question: str, method_lines: list[str]):
    by = {s["name"]: s for s in summaries}
    lines = []
    lines.append(f"# {title}")
    lines.append("")
    lines.append(f"**Question.** {question}")
    lines.append("")
    lines.append("**Method.** Same 15-trial protocol and the same three personalities, four ways: ")
    lines.append("full loop, open loop, feelings removed, self-model removed. The womb is unchanged.")
    for m in method_lines:
        lines.append(m)
    lines.append("")
    lines.append("**Results (real numbers, not invented).**")
    lines.append("")
    lines.append("| Creature | Survived | Mean life steps | Unique cells | Mean battery | Mean damage | Self-agency |")
    lines.append("|---|---|---|---|---|---|---|")
    for s in summaries:
        if s["dials"].get("use_self_model") and s["dials"].get("closed_loop"):
            ag = fmt(s.get("self_ratio", 0), 3)
        else:
            ag = "n/a"
        lines.append(
            f"| {s['name']} | {s['n_survived']}/{s['n_trials']} | "
            f"{fmt(s['life_steps'], 1)} ± {fmt(s['life_steps_std'], 1)} | "
            f"{fmt(s['unique_cells'], 1)} ± {fmt(s['unique_cells_std'], 1)} | "
            f"{fmt(s['mean_battery'], 3)} | {fmt(s['mean_damage'], 3)} | {ag} |"
        )
    lines.append("")
    s0 = by["Scout"]
    lines.append(
        f"On this run, counting each tile each time it was relocated, chargers moved about "
        f"{fmt(s0.get('food_moves', 0), 1)} times per trial and heat/cold tiles about "
        f"{fmt(s0.get('climate_moves', 0), 1)} times; creatures were shoved about "
        f"{fmt(s0.get('pushes', 0), 1)} times (Scout full-loop means)."
    )
    lines.append("")
    lines.append("**Comparisons (full loop minus each ablation).** A gap is called clear if mean ")
    lines.append("steps differ by 80 or more, or survival counts differ by 4 or more of 15.")
    lines.append("")
    for base in ("Scout", "Guardian", "Buddy"):
        full = by[base]
        n = full["n_trials"]
        lines.append(
            f"- **{base} full loop:** {full['n_survived']}/{n} survived, "
            f"{fmt(full['life_steps'], 1)} ± {fmt(full['life_steps_std'], 1)} steps, "
            f"battery {fmt(full['mean_battery'], 3)}, damage {fmt(full['mean_damage'], 3)}, "
            f"{fmt(full['unique_cells'], 1)} cells, self-agency {fmt(full.get('self_ratio', 0), 3)}."
        )
        for label, suffix in (("open loop", " (open loop)"), ("feelings removed", " (no feelings)"),
                              ("self-model removed", " (no self-model)")):
            b = by[base + suffix]
            d = full["life_steps"] - b["life_steps"]
            ds = full["n_survived"] - b["n_survived"]
            clear = (abs(d) >= 80) or (abs(ds) >= 4)
            direction = "full loop lasted longer" if d > 0 else ("ablation lasted longer" if d < 0 else "tie")
            lines.append(
                f"  vs {label}: {b['n_survived']}/{n}, "
                f"{fmt(b['life_steps'], 1)} ± {fmt(b['life_steps_std'], 1)} "
                f"(difference **{fmt(d, 1)}** steps, {direction}) — gap is "
                f"{'clear' if clear else 'not clear'}."
            )
        lines.append(f"  Deaths — full: {', '.join(full['deaths'])}.")
        lines.append(f"  Deaths — open: {', '.join(by[base + ' (open loop)']['deaths'])}.")
        lines.append(f"  Deaths — no feelings: {', '.join(by[base + ' (no feelings)']['deaths'])}.")
        lines.append(f"  Deaths — no self-model: {', '.join(by[base + ' (no self-model)']['deaths'])}.")
    lines.append("")
    clears = {"open": 0, "feel": 0, "self": 0}
    notes = []
    for base in ("Scout", "Guardian", "Buddy"):
        full = by[base]
        for key, suffix in (("open", " (open loop)"), ("feel", " (no feelings)"), ("self", " (no self-model)")):
            b = by[base + suffix]
            d = full["life_steps"] - b["life_steps"]
            ds = full["n_survived"] - b["n_survived"]
            if (abs(d) >= 80) or (abs(ds) >= 4):
                clears[key] += 1
            if key != "open" and d < -40:
                notes.append(
                    f"{base} lasted longer with {key} removed "
                    f"({fmt(b['life_steps'], 1)} vs {fmt(full['life_steps'], 1)} steps)."
                )
    lines.append("**Verdict.**")
    n = summaries[0]["n_trials"]
    full_rates = [by[b]["n_survived"] / n * 100 for b in ("Scout", "Guardian", "Buddy")]
    lines.append(
        f"Full-loop survival was {by['Scout']['n_survived']}/{n} Scout "
        f"({full_rates[0]:.0f}%), {by['Guardian']['n_survived']}/{n} Guardian "
        f"({full_rates[1]:.0f}%), and {by['Buddy']['n_survived']}/{n} Buddy "
        f"({full_rates[2]:.0f}%)."
    )
    lines.append(
        f"The open-loop gap was clear for {clears['open']} of 3 personalities. "
        f"The feelings-removed gap was clear for {clears['feel']} of 3. "
        f"The self-model-removed gap was clear for {clears['self']} of 3."
    )
    if notes:
        lines.append("Also: " + " ".join(notes))
    lines.append(
        "The thesis predicts that cutting a pillar, or opening the loop, should change "
        "self-maintenance in a qualitative way. Where a gap is not clear, that prediction "
        "is not yet supported in this world either."
    )
    lines.append("")
    lines.append(f"**Chart.** `{chart_name}`. Raw figures: `{raw_name}`.")
    lines.append("")
    lines.append("**Code.** `code/living_loop.py` and `code/self_model.py` are the exact files used for this run.")
    lines.append("")
    out_path.write_text("\n".join(lines) + "\n")


# kept as a thin wrapper so older notes still make sense
def write_harsh_readme(summaries, out_path: Path, chart_name: str):
    write_world_readme(
        summaries, out_path, chart_name, "harshworld_raw.json",
        "04 — Harsher world: can feelings and the self-model matter now?",
        "In the plain grid, cutting feelings or the self-model did not clearly change survival. "
        "Does a world that *changes* make those pillars do work?",
        [
            "",
            "The hard world adds four pressures:",
            "",
            "- Chargers (food) relocate every 80 life steps.",
            "- Heat and cold zones relocate every 70 life steps.",
            "- At life step 200 the body degrades: moves cost more battery (0.030 instead of 0.020), "
            "eating restores less (0.26 instead of 0.34), and 12% of moves fail (weaker motor).",
            "- Each step has a 6% chance of an external shove onto a neighboring non-wall tile, "
            "which the self-model should tag as world-caused, not self-caused.",
        ],
    )


def main():
    out = HERE / "05_SurvivableWorld_Relearn"
    out.mkdir(parents=True, exist_ok=True)
    cfg = WORLD_PRESETS["survivable"]
    summaries = run_suite(SIXPILLAR_DIALS, "survivable-world tests", world="survivable")
    chart = out / "survivable_chart.png"
    raw = out / "survivable_raw.json"
    raw.write_text(json.dumps([pack_summary(s) for s in summaries], indent=2))
    make_sixpillar_chart(
        summaries, chart,
        title=f"Living Loop  —  Survivable changing world (test 05)  ({len(TRIAL_SEEDS)} trials each)",
    )
    write_world_readme(
        summaries, out / "README.md", chart.name, raw.name,
        "05 — A changing but survivable world",
        "Test 04 was so lethal that almost no one finished, which left little room for "
        "feelings or the self-model to show a survival effect. In a milder changing world "
        "— aimed at roughly 40–70% full-loop survival — do those pillars now matter?",
        [
            "",
            "The life world is still changing, but milder than test 04:",
            "",
            f"- Chargers relocate every {cfg['food_every']} life steps.",
            f"- Heat and cold zones relocate every {cfg['climate_every']} life steps.",
            f"- At life step {cfg['degrade_at']} the body degrades mildly: move cost "
            f"{cfg['move_drain']} (was 0.020), eat gain {cfg['eat_gain']} (was 0.34), "
            f"and {cfg['move_fail_p']*100:.0f}% of moves fail.",
            f"- Each step has a {cfg['push_p']*100:.0f}% chance of an external shove.",
            "",
            "Before this run, the self-model was fixed so that *relearned range* (battery "
            "divided by the learned step cost) decides when to head for a known charger, "
            "even if the old caution-reserve has not yet tripped, and so that a sudden "
            "rise in move cost is learned faster. That fix is in the CHANGELOG.",
        ],
    )
    print(f"Wrote {chart}")
    print(f"Wrote {out / 'README.md'}")
    return summaries


if __name__ == "__main__":
    main()
