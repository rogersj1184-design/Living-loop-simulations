"""Test 27 - Test 18's we-loop coupling ported to the Test 26 brains (A = evolved RNN, B = TD learner).

The coupling layer is copied from test18-weloop/code/weloop.py with the SAME constants and rules:
partner-state sense (live / delayed 40 steps / scrambled), the physical shared place-memory channel
(within 2 cells), V_share (moving average of the creature's OWN energy gained from partner-sourced food) and the
hand-designed help decision (GIVE 0.10 battery, partner receives 0.08; or approach the sensed partner).
Differences forced by the new brains (stated plainly):
 - 'reserve' (not hungry) = 0.28 + 0.30 * caution with caution = 0.5 (the new brains have no temperaments) = 0.43.
 - move-cost estimate = the self-model's learned cost if the self-model pillar is on, else 0.020 (as in Test 18).
 - the new brains have no sociability term and no skin; the partner is just another body in the world.
 - pairs are two copies of the same trained individual (the 3 individuals stand in for the 3 temperaments).
 - self-model off = the Test 26 NO_SELF lesion (not updated, inputs 0).
"""
from collections import deque
import numpy as np
import living_loop_t17 as L
import t26_brains as NB

LOW, HORIZON, GIVE_COST, GIVE_EFF = 0.25, 100, 0.10, 0.8
V_RATE, MAP_RANGE, DELAY = 0.01, 2, 40
RESERVE = 0.28 + 0.30 * 0.5


class WeMixin:
    def _we_init(self, includes, mode):
        self.includes, self.mode = includes, mode
        self._forced = None
        self.V_share = 0.0
        self.st = dict(gives=0, needy_gives=0, failed_gives=0, help_moves=0, help_moves_closer=0,
                       imports=0, partner_food_eats=0, partner_food_gain=0.0, help_decisions=0)

    def reset_body(self, start, phase):
        super().reset_body(start, phase)
        self.known_t = np.full((L.SIZE, L.SIZE), -1, dtype=int)
        self.from_partner = np.zeros((L.SIZE, L.SIZE), dtype=bool)

    def write_map(self, tiles):
        super().write_map(tiles)
        if self.P["loop"] and self.P["memory"]:
            now = self.life_steps if self.phase == "life" else 0
            self.known_t[self.y, self.x] = now
            for dx, dy in L.DIRS:
                nx, ny = self.x + dx, self.y + dy
                if L.in_bounds(nx, ny):
                    self.known_t[ny, nx] = now
                    if self.known[ny, nx] != L.FOOD:
                        self.from_partner[ny, nx] = False

    def policy(self, ctx):
        if self._forced is not None:
            a, self._forced = self._forced, None
            return a
        return super().policy(ctx)

    def step(self, tiles, companion):
        x, y = self.x, self.y
        on_food = L.tile_at(tiles, x, y) == L.FOOD
        b0 = self.battery
        a = super().step(tiles, companion)
        credit = 0.0
        if self.phase == "life" and a == 5 and on_food and self.from_partner[y, x] and self.battery > b0:
            credit = self.battery - b0 + 0.010
            self.from_partner[y, x] = False
            self.st["partner_food_eats"] += 1; self.st["partner_food_gain"] += credit
        if self.phase == "life":
            self.V_share = (1 - V_RATE) * self.V_share + V_RATE * credit
        return a

    def import_map(self, other):
        newer = other.known_t > self.known_t
        if not newer.any():
            return
        newfood = newer & (other.known == L.FOOD) & (self.known != L.FOOD)
        self.known[newer] = other.known[newer]
        self.known_t[newer] = other.known_t[newer]
        self.from_partner[newfood] = True
        self.from_partner[newer & (other.known != L.FOOD)] = False
        self.st["imports"] += int(newer.sum())

    def decide_help(self, tiles, obs):
        if not self.includes or not obs[2]:
            return None
        gauge, (px, py), _ = obs
        p_loss = float(np.clip((LOW - gauge) / LOW, 0, 1))
        if self.V_share * HORIZON * p_loss <= GIVE_COST:
            return None
        if self.battery < RESERVE:
            return None
        cm = self.sm.cost_move if self.P["self"] else 0.020
        ys, xs = np.where(self.known == L.FOOD)
        if len(xs):
            d = int(np.min(np.abs(xs - self.x) + np.abs(ys - self.y)))
            if (self.battery - GIVE_COST) / max(cm, 1e-4) < d + 8:
                return None
        elif self.battery - GIVE_COST < RESERVE:
            return None
        self.st["help_decisions"] += 1
        dist = abs(px - self.x) + abs(py - self.y)
        if dist <= 1:
            return ("give",)
        best, bd = None, dist
        for a in L.MOVE_ACTS:
            nx, ny = self.x + L.DIRS[a][0], self.y + L.DIRS[a][1]
            t = L.tile_at(tiles, nx, ny)
            if t in (L.WALL, L.HAZARD):
                continue
            nd = abs(px - nx) + abs(py - ny)
            if nd < bd:
                best, bd = a, nd
        return None if best is None else ("move", best)


class WeA(WeMixin, NB.EvoRNN):
    def __init__(self, dials, rng, params, pillars, includes, mode):
        NB.EvoRNN.__init__(self, dials, rng, params=params, pillars=pillars); self._we_init(includes, mode)


class WeB(WeMixin, NB.TDLinear):
    def __init__(self, dials, rng, params, pillars, includes, mode, alpha=None):
        NB.TDLinear.__init__(self, dials, rng, params=params, pillars=pillars, alpha=alpha); self._we_init(includes, mode)


COND = {  # name: (A includes, B includes, sense mode, self-model on) - identical to Test 18
    "SOLO": (False, False, "live", True),
    "SOLO_NOSELF": (False, False, "live", False),
    "ONE_WAY": (True, False, "live", True),
    "TWO_WAY": (True, True, "live", True),
    "TWO_WAY_NOSELF": (True, True, "live", False),
    "TWO_WAY_SCRAMBLED": (True, True, "scrambled", True),
    "TWO_WAY_DELAYED": (True, True, "delayed", True),
}


def _gestate(c):
    wt, ws, wc = L.make_world("womb", c.rng)
    comp = wc; c.reset_body(ws, "womb")
    for _ in range(L.GESTATION_STEPS):
        if not c.alive:
            break
        comp = L.move_companion(wc, comp, wt, c.rng)
        c.step(wt, comp)
    ok = c.alive and c.steps >= L.GESTATION_STEPS * 0.9
    c.leave_womb()
    return ok


def run_pair(brain, params, cond, seed, world, alpha=None, return_creatures=False):
    ia, ib, mode, selfm = COND[cond]
    pil = NB.pillars_for("FULL" if selfm else "NO_SELF")
    def mk(inc, k):
        rng = np.random.default_rng([seed, k])
        if brain == "A":
            return WeA(NB.DIALS, rng, params, pil, inc, mode)
        return WeB(NB.DIALS, rng, params, pil, inc, mode, alpha=alpha)
    A, B = mk(ia, 1), mk(ib, 2)
    wrng, srng = np.random.default_rng(seed), np.random.default_rng([seed, 3])
    womb = [_gestate(A), _gestate(B)]
    tiles, start, camp = L.make_world("hard", wrng)
    A.reset_body(start, "life"); B.reset_body(camp if camp != start else (start[0], start[1]), "life")
    cfg = L.WORLD_PRESETS.get(world)
    hist = {id(A): deque(maxlen=DELAY + 1), id(B): deque(maxlen=DELAY + 1)}
    interior = [(x, y) for x in range(1, L.SIZE - 1) for y in range(1, L.SIZE - 1)]
    for t in range(L.LIFE_STEPS):
        if not (A.alive or B.alive):
            break
        if cfg:
            res = {(A.x, A.y), (B.x, B.y), camp}
            if t == cfg["degrade_at"]:
                for c in (A, B):
                    if c.alive:
                        c.degrade(cfg["move_drain"], cfg["eat_gain"], cfg["move_fail_p"])
            if t > 0 and t % cfg["food_every"] == 0:
                L.relocate_type(tiles, L.FOOD, wrng, set(res))
            if t > 0 and t % cfg["climate_every"] == 0:
                L.relocate_type(tiles, L.HEAT, wrng, set(res)); L.relocate_type(tiles, L.COLD, wrng, set(res))
        for c in (A, B):
            hist[id(c)].append((c.battery if c.alive else 0.0, (c.x, c.y), c.alive))
        order = (A, B) if t % 2 == 0 else (B, A)
        for X in order:
            Y = B if X is A else A
            if not X.alive:
                continue
            if X.mode == "live":
                obs = (Y.battery if Y.alive else 0.0, (Y.x, Y.y), Y.alive)
            elif X.mode == "delayed":
                obs = hist[id(Y)][0]
            else:
                obs = (float(srng.uniform()), interior[int(srng.integers(len(interior)))], Y.alive)
            dec = X.decide_help(tiles, obs)
            if dec is not None:
                if dec[0] == "give":
                    X._forced = 6
                else:
                    X._forced = dec[1]
                    d0 = abs(X.x - Y.x) + abs(X.y - Y.y)
            X.step(tiles, (Y.x, Y.y) if Y.alive else None)
            if dec is not None and X.alive:
                if dec[0] == "give":
                    X.battery = float(max(0.0, X.battery - GIVE_COST)); X.check_alive()
                    if Y.alive and abs(X.x - Y.x) + abs(X.y - Y.y) <= 1:
                        if Y.battery < LOW:
                            X.st["needy_gives"] += 1
                        Y.battery = float(min(1.0, Y.battery + GIVE_COST * GIVE_EFF)); X.st["gives"] += 1
                    else:
                        X.st["failed_gives"] += 1
                else:
                    X.st["help_moves"] += 1
                    X.st["help_moves_closer"] += int(abs(X.x - Y.x) + abs(X.y - Y.y) < d0)
            if cfg and X.alive and L.maybe_push(X, tiles, wrng, p=cfg["push_p"]):
                L.soak_after_push(X, tiles)
        for X, Y in ((A, B), (B, A)):
            if X.includes and X.alive and Y.alive and abs(X.x - Y.x) + abs(X.y - Y.y) <= MAP_RANGE:
                X.import_map(Y)
    row = dict(world=world, cond=cond, seed=seed)
    for tag, c, w in (("A", A, womb[0]), ("B", B, womb[1])):
        row.update({f"{tag}_includes": int(c.includes), f"{tag}_survived": int(c.alive),
                    f"{tag}_life_steps": c.life_steps, f"{tag}_steps": c.steps, f"{tag}_death": c.death or "survived",
                    f"{tag}_womb_ok": int(w), f"{tag}_V_share": round(c.V_share, 5), f"{tag}_eats": c.eats})
        row.update({f"{tag}_{k}": (round(v, 4) if isinstance(v, float) else v) for k, v in c.st.items()})
    row["pair_survived"] = int(A.alive and B.alive)
    if return_creatures:
        return row, A, B
    return row
