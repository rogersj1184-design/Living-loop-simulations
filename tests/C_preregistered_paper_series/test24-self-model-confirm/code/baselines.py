"""Study 2 baseline agents (pre-registered). Same body, world and physics as the creature."""
import numpy as np
import living_loop_v2 as L

def _legal_moves(c, tiles):
    return [a for a in L.MOVE_ACTS if L.tile_at(tiles, c.x + L.DIRS[a][0], c.y + L.DIRS[a][1]) != L.WALL]

def _adj_food_dir(c, tiles):
    for a in L.MOVE_ACTS:
        if L.tile_at(tiles, c.x + L.DIRS[a][0], c.y + L.DIRS[a][1]) == L.FOOD:
            return a
    return 4

class Reactive(L.Creature):
    """No learning, no memory: eat, step onto visible food, rest if hurt, else safe random move."""
    def choose_action(self, tiles, companion):
        if L.tile_at(tiles, self.x, self.y) == L.FOOD and self.battery < 0.95:
            return 5
        a = _adj_food_dir(self, tiles)
        if a < 4:
            return a
        if self.damage > 0.3:
            return 4
        moves = []
        for a in _legal_moves(self, tiles):
            t = L.tile_at(tiles, self.x + L.DIRS[a][0], self.y + L.DIRS[a][1])
            if t == L.HAZARD:
                continue
            if t == L.HEAT and self.temp > 0.56:
                continue
            if t == L.COLD and self.temp < 0.44:
                continue
            moves.append(a)
        if not moves:
            moves = _legal_moves(self, tiles) or [4]
        return int(self.rng.choice(moves))

class QLearn(L.Creature):
    """Tabular Q-learning forager, online through gestation and life."""
    ALPHA, GAMMA, EPS = 0.1, 0.9, 0.1
    def __init__(self, dials, rng):
        super().__init__(dials, rng)
        self.Q = {}
        self._s = None; self._a = None; self._via = None
    def _state(self, tiles):
        on_food = int(L.tile_at(tiles, self.x, self.y) == L.FOOD)
        fd = _adj_food_dir(self, tiles)
        bb = min(4, int(self.battery * 5))
        tb = 0 if self.temp < 0.42 else (2 if self.temp > 0.58 else 1)
        hz = int(any(L.tile_at(tiles, self.x + d[0], self.y + d[1]) == L.HAZARD for d in L.DIRS))
        return (on_food, fd, bb, tb, hz)
    def _q(self, s):
        if s not in self.Q:
            self.Q[s] = np.zeros(L.N_ACT)
        return self.Q[s]
    def choose_action(self, tiles, companion):
        s = self._state(tiles)
        if self.rng.random() < self.EPS:
            a = int(self.rng.integers(0, L.N_ACT))
        else:
            q = self._q(s); best = np.flatnonzero(q == q.max())
            a = int(self.rng.choice(best))
        self._s, self._a = s, a
        self._via = L.viability(self.battery, self.temp, self.damage)
        self._tiles = tiles
        return a
    def update(self, tiles, feat, pred, action):
        if self._s is not None:
            via = L.viability(self.battery, self.temp, self.damage)
            r = 10.0 * (via - self._via)
            q = self._q(self._s)
            if not self.alive:
                target = r - 10.0
            else:
                target = r + self.GAMMA * self._q(self._state(tiles)).max()
            q[self._a] += self.ALPHA * (target - q[self._a])
        return 0.0
    def sleep_if_needed(self):
        return
