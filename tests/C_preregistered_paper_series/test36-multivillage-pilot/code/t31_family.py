"""Test 31 - the leisure world. Built on the Test 30b code (t30b_family), which is left untouched.

Reuses from Test 30b: conditions core_only / capacity_control / core_plus_three (pillars_for_t30),
the capacity_control memory store and policy, the womb + life loop, brain B with trained B_1 weights.

New here:
  abundance dial A0..A3 (A0 = the current survivable world, A3 = plentiful)
  leisure layer: BERRY tiles (food that is picked up, LOOK = pick up), carried berries (max 3),
                 CACHE = a built store: LOOK on an empty tile while carrying a berry builds a cache there;
                 EAT at a cache that holds berries gives a stored berry (+CACHE_BONUS over a plain eat).
                 Berries grow back on empty tiles every REGROW steps, up to the level's berry count.
  reward modes: external (TD reward for picking up, building, eating from a cache)
                curiosity (no external leisure reward; intrinsic reward for the forward model's prediction error)
  survival needs always on; nothing forces any action.
"""
import numpy as np
import living_loop_t17 as L
import t26_brains as NB
import t30b_family as T30

BERRY, CACHE = 6, 7          # new tile codes (never produced by the base worlds)
CONDITIONS = T30.CONDITIONS
MODES = ("external", "curiosity")
LEVELS = ("A0", "A1", "A2", "A3")

# abundance dial. A0 = survivable preset of Tests 5-30 (hard grid: 3 food, 4 heat, 4 cold, 6 hazard).
ABUNDANCE = {
    "A0": dict(food=3,  berry=2,  heat=4, cold=4, hazard=6, food_every=200,  climate_every=160, degrade_at=250,
               push_p=0.02, regrow=100, preset=True),
    "A1": dict(food=6,  berry=4,  heat=3, cold=3, hazard=3, food_every=400,  climate_every=320, degrade_at=None,
               push_p=0.01, regrow=60, preset=False),
    "A2": dict(food=10, berry=8,  heat=2, cold=2, hazard=1, food_every=None, climate_every=None, degrade_at=None,
               push_p=0.0,  regrow=40, preset=False),
    "A3": dict(food=14, berry=12, heat=2, cold=2, hazard=0, food_every=None, climate_every=None, degrade_at=None,
               push_p=0.0,  regrow=25, preset=False),
}

CARRY_MAX = 3
CACHE_CAP = 5
CACHE_BONUS = 0.10           # extra battery from eating a stored berry vs a plain eat
LOOK_COST_BASE = 0.010
R_PICKUP, R_BUILD, R_CACHE_EAT = 0.3, 0.6, 0.4     # external leisure rewards (TD reward units)
CURIO_K = 3.0                # curiosity: TD reward += CURIO_K * forward-model squared error (clipped)
HUNGRY = 0.5                 # battery below this = hungry, for the leisure-time measure
INTERIOR = (L.SIZE - 2) ** 2


def make_leisure_world(level, rng):
    cfg = ABUNDANCE[level]
    tiles, start, camp = L.make_world("hard", rng)
    if level == "A0":
        return tiles, start, camp
    # rebuild the interior with this level's counts
    tiles[1:-1, 1:-1] = L.EMPTY
    interior = [(x, y) for x in range(1, L.SIZE - 1) for y in range(1, L.SIZE - 1)]
    rng.shuffle(interior)
    i = 0
    for typ, n in ((L.FOOD, cfg["food"]), (BERRY, cfg["berry"]), (L.HEAT, cfg["heat"]),
                   (L.COLD, cfg["cold"]), (L.HAZARD, cfg["hazard"])):
        for _ in range(n):
            x, y = interior[i]; i += 1
            tiles[y, x] = typ
    start = interior[i]; i += 1
    camp = interior[i]
    return tiles, start, camp


def _install_tile_patch():
    """Let the base physics and senses treat BERRY as FOOD and CACHE as EMPTY (its stored-food bonus is
    applied by the Test 31 creature). Done once, locally, by wrapping L.tile_at."""
    if getattr(L, "_t31_patched", False):
        return
    orig = L.tile_at

    def tile_at31(tiles, x, y):
        t = orig(tiles, x, y)
        if t == BERRY or t == CACHE:
            return L.FOOD          # berries and caches look like food to the senses
        return t
    L.tile_at = tile_at31
    L._t31_patched = True


_install_tile_patch()


def make_t31_cls(params, condition, level, mode):
    Base = T30.make_t30_cls(kind="B", params=params, pillars=T30.pillars_for_t30(condition),
                            condition=condition, probe="none")

    class T31Creature(Base):
        def __init__(self, dials, rng, *a, **k):
            super().__init__(dials, rng, *a, **k)
            self.level = level
            self.mode = mode
            self.raw = None                 # raw tile grid (with BERRY / CACHE codes)
            self.carry = 0
            self.cache_stock = {}           # (x, y) -> berries stored
            self.planted = set()            # caches this creature built
            self.pickups = self.builds = self.cache_eats = 0
            self.deposits = 0
            self.max_stock = 0
            self.leisure_bonus_total = 0.0
            self.curio_total = 0.0
            self._leisure_r = 0.0
            self._pos_before = None
            self._last_err = 0.0
            self.log = []                   # (action, battery_before, pos_before, leisure_event)

        # raw tile helpers
        def _raw_at(self, x, y):
            if not L.in_bounds(x, y):
                return L.WALL
            return int(self.raw[y, x])

        def apply_action(self, tiles, action, companion):
            self._pos_before = (self.x, self.y)
            self._leisure_r = 0.0
            self._event = ""
            before_raw = self._raw_at(self.x, self.y)
            out = super().apply_action(tiles, action, companion)
            here = (self.x, self.y)
            if action == NB.LOOK if hasattr(NB, "LOOK") else action == 6:
                raw_here = self._raw_at(*here)
                if raw_here == BERRY and self.carry < CARRY_MAX:
                    self.raw[here[1], here[0]] = L.EMPTY
                    self.carry += 1
                    self.pickups += 1
                    self._event = "pickup"
                    if self.mode == "external":
                        self._leisure_r += R_PICKUP
                elif raw_here == CACHE and self.carry > 0 and self.cache_stock.get(here, 0) < CACHE_CAP:
                    self.cache_stock[here] = self.cache_stock.get(here, 0) + 1
                    self.carry -= 1
                    self.deposits += 1
                    self.max_stock = max(self.max_stock, self.cache_stock[here])
                    self._event = "deposit"
                    if self.mode == "external":
                        self._leisure_r += R_PICKUP
                elif raw_here == L.EMPTY and self.carry > 0 and here not in self.cache_stock:
                    self.raw[here[1], here[0]] = CACHE
                    self.carry -= 1
                    self.cache_stock[here] = 1
                    self.planted.add(here)
                    self.builds += 1
                    self._event = "build"
                    if self.mode == "external":
                        self._leisure_r += R_BUILD
            elif action == 5:  # EAT
                if before_raw == CACHE and self.cache_stock.get(here, 0) > 0 and self._pos_before == here:
                    self.cache_stock[here] -= 1
                    # cache looks like FOOD, so the base EAT already added eat_gain and counted the eat
                    self.battery = float(min(1.0, self.battery + CACHE_BONUS))
                    self.cache_eats += 1
                    self._event = "cache_eat"
                    if self.mode == "external":
                        self._leisure_r += R_CACHE_EAT
                    if self.cache_stock[here] <= 0:
                        self.raw[here[1], here[0]] = L.EMPTY
                        self.cache_stock.pop(here, None)
            self.leisure_bonus_total += self._leisure_r
            return out

        def _reward(self, body, body2, moved_to=None):
            r = super()._reward(body, body2, moved_to)
            r += self._leisure_r
            if self.mode == "curiosity":
                c = min(CURIO_K * self._last_err, 1.0)
                r += c
                self.curio_total += c
            return r

        def step(self, tiles, companion):
            bat0 = self.battery
            pos0 = (self.x, self.y)
            in_life = self.phase == "life"
            a = super().step(tiles, companion)
            if a is None:
                return a
            if in_life:
                self.log.append((int(a), bat0, pos0, self._event, float(self.battery)))
            return a

        def learn(self, ctx, a, tiles, body, body2, companion):
            # forward-model error for this transition (same quantity the base step uses for fe_err)
            key = (NB.act_class(a), L.tile_at(tiles, self.x, self.y))
            dobs = np.array(body2) - np.array(body)
            self._last_err = float(np.mean((self.F[key] - dobs) ** 2)) * 100.0
            return super().learn(ctx, a, tiles, body, body2, companion)

    return T31Creature


def _regrow(c, rng, reserved):
    cfg = ABUNDANCE[c.level]
    n_berry = int((c.raw == BERRY).sum())
    if n_berry >= cfg["berry"]:
        return
    empties = [(x, y) for y in range(1, L.SIZE - 1) for x in range(1, L.SIZE - 1)
               if c.raw[y, x] == L.EMPTY and (x, y) not in reserved]
    if empties:
        x, y = empties[int(rng.integers(0, len(empties)))]
        c.raw[y, x] = BERRY


def _entropy(vals, k=None):
    if len(vals) == 0:
        return 0.0
    _, cnt = np.unique(vals, return_counts=True)
    p = cnt / cnt.sum()
    return float(-(p * np.log2(p)).sum())


def run_t31_trial(condition, level, mode, seed, params):
    rng = np.random.default_rng(seed)
    cls = make_t31_cls(params, condition, level, mode)
    holder = {}

    class H(cls):
        def __init__(self, d, r):
            super().__init__(d, r); holder["c"] = self
    c = H(T30.BASE_DIALS, rng)

    wt, ws, wc = L.make_world("womb", rng)
    comp = wc
    c.reset_body(ws, "womb")
    c.raw = wt
    for _ in range(L.GESTATION_STEPS):
        if not c.alive:
            break
        comp = L.move_companion(wc, comp, wt, rng)
        c.step(wt, comp)
    c.leave_womb()

    tiles, start, camp = make_leisure_world(level, rng)
    c.raw = tiles
    comp = camp
    c.reset_body(start, "life")
    cfg = ABUNDANCE[level]
    preset = L.WORLD_PRESETS["survivable"] if cfg["preset"] else None

    for _ in range(L.LIFE_STEPS):
        if not c.alive:
            break
        reserved = {(c.x, c.y), camp, comp}
        ls = c.life_steps
        if cfg["regrow"] and ls > 0 and ls % cfg["regrow"] == 0:
            _regrow(c, rng, reserved | set(c.cache_stock))
        if preset:
            if ls == preset["degrade_at"]:
                c.degrade(preset["move_drain"], preset["eat_gain"], preset["move_fail_p"])
            if ls > 0 and ls % preset["food_every"] == 0:
                L.relocate_type(tiles, L.FOOD, rng, set(reserved))
            if ls > 0 and ls % preset["climate_every"] == 0:
                L.relocate_type(tiles, L.HEAT, rng, set(reserved))
                L.relocate_type(tiles, L.COLD, rng, set(reserved))
        else:
            if cfg["food_every"] and ls > 0 and ls % cfg["food_every"] == 0:
                L.relocate_type(tiles, L.FOOD, rng, set(reserved))
            if cfg["climate_every"] and ls > 0 and ls % cfg["climate_every"] == 0:
                r2 = {(c.x, c.y), camp, comp}
                L.relocate_type(tiles, L.HEAT, rng, r2)
                L.relocate_type(tiles, L.COLD, rng, r2)
        comp = L.move_companion(camp, comp, tiles, rng)
        c.step(tiles, comp)
        pp = preset["push_p"] if preset else cfg["push_p"]
        if c.alive and pp > 0 and L.maybe_push(c, tiles, rng, p=pp):
            c.pushes += 1
            L.soak_after_push(c, tiles)

    return summarize(c, condition, level, mode, seed)


def summarize(c, condition, level, mode, seed):
    log = c.log
    n = max(1, len(log))
    acts = np.array([e[0] for e in log], int) if log else np.zeros(0, int)
    bats = np.array([e[1] for e in log], float) if log else np.zeros(0)
    events = [e[3] for e in log]
    # leisure time: share of steps with battery >= HUNGRY spent on non-survival actions
    # non-survival = LOOK that is not a repair look, i.e. LOOK, and REST when not in repair; plus any leisure event
    ok = bats >= HUNGRY
    leisure_mask = np.array([(a == 6 or ev in ("pickup", "build")) for a, ev in zip(acts, events)], bool) if log else np.zeros(0, bool)
    leisure_share = float(leisure_mask[ok].mean()) if ok.any() else 0.0
    not_hungry_share = float(ok.mean()) if log else 0.0
    # behavior diversity: entropy of action bigrams (normalized by log2 49)
    if len(acts) > 1:
        bg = acts[:-1] * 7 + acts[1:]
        bigram_H = _entropy(bg) / np.log2(49)
    else:
        bigram_H = 0.0
    act_H = _entropy(acts) / np.log2(7)
    coverage = len(c.unique_life) / INTERIOR
    look_share = float((acts == 6).mean()) if log else 0.0
    # self-care: eats (incl. cache eats) per 100 steps while hungry; min battery
    hungry_idx = np.flatnonzero(bats < HUNGRY)
    hungry_eats = sum(1 for i in hungry_idx if acts[i] == 5)
    selfcare = hungry_eats / max(1, len(hungry_idx))
    # cache complexity: caches built, biggest stock reached is not tracked; use cache eats and builds
    first_build = next((i + 1 for i, ev in enumerate(events) if ev == "build"), "")
    first_cache_eat = next((i + 1 for i, ev in enumerate(events) if ev == "cache_eat"), "")
    life = int(c.life_steps)
    death = c.death or "survived"
    bat_trace = np.array(c.trace.battery, float) if len(c.trace.battery) else np.array([c.battery])
    return dict(
        condition=condition, level=level, mode=mode, seed=int(seed),
        survived=int(bool(c.alive)), life_steps=life, death=death,
        forgot_death=int(death == "battery"),
        mean_battery=float(bat_trace.mean()), min_battery=float(bat_trace.min()),
        eats=int(c.eats), eats_per_100=100.0 * c.eats / n,
        hungry_eat_rate=selfcare, not_hungry_share=not_hungry_share,
        leisure_share=leisure_share, action_entropy=act_H, bigram_entropy=bigram_H,
        look_share=look_share, coverage=coverage,
        pickups=c.pickups, builds=c.builds, deposits=c.deposits, max_stock=c.max_stock, cache_eats=c.cache_eats,
        builds_per_100=100.0 * c.builds / n, pickups_per_100=100.0 * c.pickups / n,
        cache_eats_per_100=100.0 * c.cache_eats / n,
        discovered_cache_food=int(c.cache_eats > 0),
        first_build_step=first_build, first_cache_eat_step=first_cache_eat,
        complexity=c.builds + c.deposits,
    leisure_index=float(np.mean([bigram_H, coverage, min(1.0, 100.0 * (c.builds + c.deposits) / n / 2.0),
                                 min(1.0, 100.0 * c.cache_eats / n / 2.0)])),
    )
