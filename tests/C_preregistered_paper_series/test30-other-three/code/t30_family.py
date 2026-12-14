"""Test 30 - "the other three" pillars/capacities (aptitude prep, dream recombination, novelty crafting).

Adapted from Gem's revised t30_family.py. Changes versus her draft are marked "# FIX:" and listed in FIXES.md.

3 conditions x 3 probes:
  core_only         self/feel/memory/replay OFF
  capacity_control  self/feel/replay OFF, memory ON, plus a bounded 24-item (pos, action -> mean reward) store
                    that is added into action scores
  core_plus_three   everything ON
  aptitude_prep     warning cue in life steps 35-49 (bias feature column 35 = 2.0 instead of 1.0), harsher body
                    regime (degrade) from life step 50
  dream_recombine   FOOD<->HEAT tile swap at life step 45; core_plus_three adds recombined replay items at each sleep
  novelty_craft     LOOK immediately followed by EAT on a non-FOOD tile gives +0.03 battery, applied inside the
                    step so the learner's reward sees it; counts first discoveries vs reuses

The womb + life loop mirrors L.run_one exactly (same worlds, starts, companion, preset events, pushes), with the
probe events inserted before each life step.
"""
import numpy as np
import living_loop_t17 as L
import t26_brains as NB
from self_model import SelfModel  # noqa: F401  (kept as in Gem's draft)

CONDITIONS = ("core_only", "capacity_control", "core_plus_three")
PROBES = ("aptitude_prep", "dream_recombine", "novelty_craft")

T_WARN = 35
T_TEST = 50
T_FLIP = 45

# v3 (Gem): early cue drill before the main cue. Cue on life steps 12-16 (1-based), mild hardship pulse on
# steps 17-20, then the body is restored. The drill pulse happens in BOTH arms; only the cue differs.
EARLY_CUE_START, EARLY_CUE_END = 12, 17     # cue when EARLY_CUE_START <= t < EARLY_CUE_END
EARLY_HARD_END = 21                        # pulse while EARLY_CUE_END <= t < EARLY_HARD_END (steps 17-20)
EARLY_PULSE = (0.024, 0.30, 0.05)           # same mild values as the survivable preset degrade
NORMAL_BODY = (0.020, 0.34, 0.0)            # reset_body defaults
RECOVER_WIN = 20                           # probe B rolling window (steps) for eat rate
RECOVER_FRAC = 0.75
CAP_BONUS_ACTS = tuple(NB.MOVE) + (NB.EAT,)  # v3: capacity bonus only for movement + foraging (not LOOK/REST)

CUE_COL = 35          # FIX: bias column of phi (always 1.0); cue sets it to 2.0 so the cue is sensed
NOVEL_BONUS = 0.03
CAP_N = 24            # capacity_control store size (= REPLAY_N)
CAP_WEIGHT = 1.0      # weight of remembered mean reward added to action scores
NOVEL_RECOMB = 3      # recombined items added per sleep (probe B, core_plus_three)

BASE_DIALS = NB.DIALS  # same values Gem wrote out by hand


def pillars_for_t30(condition: str) -> dict:
    p = {k: True for k in NB.PILLARS}
    if condition == "core_only":
        for k in ("self", "feel", "memory", "replay"):
            p[k] = False
    elif condition == "capacity_control":
        p["self"] = False
        p["feel"] = False
        p["replay"] = False
        p["memory"] = True
    elif condition == "core_plus_three":
        pass
    else:
        raise ValueError(f"Unknown condition: {condition}")
    return p


def _flip_food_and_heat(tiles):
    food_mask = tiles == NB.FOOD
    heat_mask = tiles == NB.HEAT
    tiles[food_mask] = NB.HEAT
    tiles[heat_mask] = NB.FOOD


def make_t30_cls(kind: str = "B", params=None, pillars=None, condition: str = "core_plus_three",
                 probe: str = "aptitude_prep", use_cue: bool = True):
    BaseAgent = NB.make_cls(kind, params, pillars)

    class T30Creature(BaseAgent):
        def __init__(self, dials, rng, *args, **kwargs):
            super().__init__(dials, rng, *args, **kwargs)
            self.t30_condition = condition
            self.t30_probe = probe
            self.cue_active = False
            self.use_cue = use_cue
            self.rule_flipped = False
            self.look_count = 0
            self.pre_flip_eats = 0
            self.pre_flip_steps = 0
            self._post_eat_flags = []
            self.eat_recovery_steps = None
            self.reached_flip = 0
            self.cue_sensed_steps = 0

            self.pre_test_arousal, self.pre_test_valence, self.pre_test_actions = [], [], []
            self.base_arousal, self.base_actions = [], []      # life steps 20-34, before the cue
            self.post_test_actions = []                          # life steps 50-64
            self.post_test_battery = []

            self.post_flip_steps = 0
            self.post_flip_positive_steps = 0
            self.post_flip_eats = 0
            self.synthetic_replay_count = 0

            self._prev_action = None
            self.last_action = None
            self.novel_discoveries = 0
            self.novel_reuses = 0
            self._novel_seen_contexts = set()
            self._novel_pending = False

            self.cap_store = []        # list of [pos, action, reward]
            self.cap_hits = 0
            self.cap_overrides = 0

        # ---------------- Probe A cue in the sensory features
        def context(self, tiles, body, food_pos):
            ctx = super().context(tiles, body, food_pos)
            if self.cue_active:
                ctx["Phi"][:, CUE_COL] = 2.0   # FIX: cue now reaches the controller's input
                self.cue_sensed_steps += 1
            return ctx

        # ---------------- capacity control: remembered mean reward added to action scores
        def _cap_bonus(self):
            bonus = np.zeros(NB.N_ACT)
            if not self.cap_store:
                return bonus
            here = (self.x, self.y)
            hit = False
            for a in CAP_BONUS_ACTS:          # v3: no bonus for LOOK (or REST)
                rs = [r for (p, act, r) in self.cap_store if p == here and act == a]
                if rs:
                    bonus[a] = CAP_WEIGHT * float(np.mean(rs))
                    hit = True
            if hit:
                self.cap_hits += 1
            return bonus

        def policy(self, ctx):
            if self.t30_condition != "capacity_control":
                return super().policy(ctx)
            bonus = self._cap_bonus()
            if isinstance(self, NB.TDLinear):
                qv = self.q(ctx["Phi"]) + bonus
                if self.repair_on(ctx["body"]):
                    qv[NB.REST] += 0.5
                eps = (0.08 - 0.07 * self.arousal) if self.P["feel"] else 0.066
                if self.rng.random() < eps:
                    return int(self.rng.integers(0, NB.N_ACT))
                best = np.flatnonzero(qv >= qv.max() - 1e-12)
                a_plain = int(np.flatnonzero(self.q(ctx["Phi"]) >= self.q(ctx["Phi"]).max() - 1e-12)[0])
                a = int(self.rng.choice(best))
                self.cap_overrides += int(a != a_plain)
                return a
            # Brain A: add the bonus to the network scores (same softmax rule as EvoRNN.policy)
            W1, U, b1, v, cskip, R, Wc, bh = self.W
            Phi = ctx["Phi"]
            h_prev = self.h if self.P["loop"] else np.zeros(NB.HR)
            Z = np.tanh(Phi @ W1 + h_prev @ U + b1)
            z = Z @ v + Phi @ cskip + bonus
            if self.repair_on(ctx["body"]):
                z[NB.REST] += 1.0
            T = 0.35 - 0.18 * (self.arousal if self.P["feel"] else 0.2)
            z = (z - z.max()) * (0.35 / max(0.12, T)) * 3.0
            p = np.exp(z); p /= p.sum()
            a = int(self.rng.choice(NB.N_ACT, p=p))
            if self.P["loop"]:
                self.h = np.tanh(h_prev @ R + Phi[a] @ Wc + bh)
            return a

        # ---------------- Probe C bonus inside the step, so body2 and the TD reward include it
        def apply_action(self, tiles, action, companion):
            out = super().apply_action(tiles, action, companion)
            self._novel_pending = False
            if (self.t30_probe == "novelty_craft" and self.phase == "life"
                    and self._prev_action == NB.LOOK and action == NB.EAT
                    and L.tile_at(tiles, self.x, self.y) != NB.FOOD):
                self.battery = float(min(1.0, self.battery + NOVEL_BONUS))
                self._novel_pending = True
                self._novel_ctx = ((self.x, self.y), L.tile_at(tiles, self.x, self.y))
            return out

        def step(self, tiles, companion):
            in_life = self.phase == "life"
            t = self.life_steps + 1 if in_life else 0   # FIX: 1-based number of the life step about to run;
            # the base class already owns self.life_steps (no separate counter)
            if in_life and self.t30_probe == "aptitude_prep" and self.use_cue:
                self.cue_active = (EARLY_CUE_START <= t < EARLY_CUE_END) or (T_WARN <= t < T_TEST)
            else:
                self.cue_active = False
            pos_before = (self.x, self.y)
            bat_before = self.battery
            a = super().step(tiles, companion)
            if a is None:
                return a
            a = int(a)
            self.last_action = a          # FIX: base step returns the action but stores no last_action

            if self.t30_condition == "capacity_control":
                from_pos_reward = float(self.battery - bat_before)
                self.cap_store.append([pos_before, a, from_pos_reward])
                if len(self.cap_store) > CAP_N:
                    self.cap_store.pop(0)

            if in_life:
                self.look_count += int(a == NB.LOOK)
                if self.t30_probe == "dream_recombine":
                    ate = int(a == NB.EAT and self.battery > bat_before)   # successful eat
                    if not self.rule_flipped:
                        self.pre_flip_steps += 1
                        self.pre_flip_eats += ate
                    else:
                        self._post_eat_flags.append(ate)
                        if self.eat_recovery_steps is None and len(self._post_eat_flags) >= RECOVER_WIN:
                            roll = float(np.mean(self._post_eat_flags[-RECOVER_WIN:]))
                            base = self.pre_flip_eats / max(1, self.pre_flip_steps)
                            if base > 0 and roll >= RECOVER_FRAC * base:
                                self.eat_recovery_steps = len(self._post_eat_flags)
                if self.t30_probe == "aptitude_prep":
                    in_main_window = T_WARN <= t < T_TEST   # recorded in both arms (cued and uncued)
                    if 20 <= t < T_WARN:
                        self.base_arousal.append(float(self.arousal)); self.base_actions.append(a)
                    if in_main_window:
                        self.pre_test_arousal.append(float(self.arousal))
                        self.pre_test_valence.append(float(self.valence))
                        self.pre_test_actions.append(a)
                    if T_TEST <= t < T_TEST + 15:
                        self.post_test_actions.append(a); self.post_test_battery.append(float(self.battery))
                if self.t30_probe == "dream_recombine" and self.rule_flipped:
                    self.post_flip_steps += 1
                    self.post_flip_positive_steps += int(self.battery >= bat_before)
                    self.post_flip_eats += int(a == NB.EAT and self.battery > bat_before)
                if self.t30_probe == "novelty_craft":
                    if self._novel_pending:
                        if self._novel_ctx not in self._novel_seen_contexts:
                            self._novel_seen_contexts.add(self._novel_ctx)
                            self.novel_discoveries += 1
                        else:
                            self.novel_reuses += 1
                    self._prev_action = a
            return a

        # ---------------- Probe B recombined replay items, only when a sleep actually happens
        def sleep_check(self):
            if (self.t30_probe == "dream_recombine" and self.t30_condition == "core_plus_three"
                    and self.P["replay"] and self.phase == "life"):
                tired = (self.steps + 1) % L.SLEEP_EVERY == 0
                calm = self.arousal < 0.5 and self.read()[0] > 0.28
                if tired and calm and len(self.buf) >= 8:
                    for _ in range(NOVEL_RECOMB):
                        i1 = int(self.rng.integers(0, len(self.buf)))
                        i2 = int(self.rng.integers(0, len(self.buf)))
                        key1, dobs1, item1 = self.buf[i1]
                        key2, dobs2, item2 = self.buf[i2]
                        mixed_dobs = 0.5 * np.asarray(dobs1, float) + 0.5 * np.asarray(dobs2, float)
                        item = item1
                        if item1 is not None and item2 is not None and len(item1) == 5:
                            # TDLinear item = (phi_sa, act class, reward, Phi2, done): blend features + reward
                            phi = 0.5 * item1[0] + 0.5 * item2[0]
                            r = 0.5 * item1[2] + 0.5 * item2[2]
                            item = (phi, item1[1], r, item1[3], item1[4])
                        self.buf.append((key1, mixed_dobs, item))
                        if len(self.buf) > L.EPISODE_CAP:
                            self.buf.pop(0)
                        self.synthetic_replay_count += 1
            return super().sleep_check()

        def t30_summary(self) -> dict:
            def m(x, d=0.0):
                return float(np.mean(x)) if len(x) else d
            rest_share = lambda acts: float(np.mean([a == NB.REST for a in acts])) if acts else 0.0
            move_share = lambda acts: float(np.mean([a in NB.MOVE for a in acts])) if acts else 0.0
            n = max(1, self.post_flip_steps)
            life = max(1, int(self.life_steps))
            per100 = lambda c: float(c) / life * 100.0
            cap_rec = L.LIFE_STEPS - T_FLIP
            if not self.reached_flip:
                rec = cap_rec            # died before the flip: never recovered
            elif self.eat_recovery_steps is None:
                rec = cap_rec            # never recovered: capped
            else:
                rec = self.eat_recovery_steps
            novel_total = self.novel_discoveries + self.novel_reuses
            return {
                "use_cue": int(bool(self.use_cue)),
                "look_count": self.look_count,
                "looks_per_100": per100(self.look_count),
                "eats_per_100": per100(self.eats),
                "cap_hits_per_100": per100(self.cap_hits),
                # probe B recovery
                "reached_flip": self.reached_flip,
                "pre_flip_eat_rate": self.pre_flip_eats / max(1, self.pre_flip_steps),
                "post_flip_eat_rate": (sum(self._post_eat_flags) / len(self._post_eat_flags)) if self._post_eat_flags else 0.0,
                "eat_recovery_steps": int(rec),
                "eat_recovered": int(self.eat_recovery_steps is not None),
                "post_flip_eats_per_100": float(sum(self._post_eat_flags)) / n * 100.0 if self.post_flip_steps else 0.0,
                # probe C normalized
                "novel_per_100": per100(novel_total),
                "novel_discoveries_per_100": per100(self.novel_discoveries),
                "novel_reuses_per_100": per100(self.novel_reuses),
                "novel_per_look": novel_total / max(1, self.look_count),
                "life_steps_recorded": int(self.life_steps),
                "cue_sensed_steps": self.cue_sensed_steps,
                # probe A
                "base_arousal": m(self.base_arousal),
                "mean_pre_test_arousal": m(self.pre_test_arousal),
                "arousal_shift_cue": m(self.pre_test_arousal) - m(self.base_arousal),
                "mean_pre_test_valence": m(self.pre_test_valence),
                "pre_test_action_entropy": _discrete_entropy(self.pre_test_actions),
                "rest_share_base": rest_share(self.base_actions),
                "rest_share_cue": rest_share(self.pre_test_actions),
                "move_share_cue": move_share(self.pre_test_actions),
                "action_shift_cue": abs(rest_share(self.pre_test_actions) - rest_share(self.base_actions))
                                    + abs(move_share(self.pre_test_actions) - move_share(self.base_actions)),
                "post_test_mean_battery": m(self.post_test_battery),
                "alive_after_test": int(self.alive or self.life_steps > T_TEST + 15),
                # probe B
                "post_flip_steps": self.post_flip_steps,
                "post_flip_positive_frac": self.post_flip_positive_steps / n if self.post_flip_steps else 0.0,
                "post_flip_eats": self.post_flip_eats,
                "synthetic_replay_count": self.synthetic_replay_count,
                # probe C
                "novel_discoveries": self.novel_discoveries,
                "novel_reuses": self.novel_reuses,
                "novel_total_uses": self.novel_discoveries + self.novel_reuses,
                # self-model / capacity
                "self_hits": int(self.sm.self_hits),
                "world_hits": int(self.sm.world_hits),
                "self_ratio": float(self.sm.self_ratio),
                "cap_hits": self.cap_hits,
                "cap_overrides": self.cap_overrides,
            }

    return T30Creature


def _discrete_entropy(values) -> float:
    if not values:
        return 0.0
    _uniq, counts = np.unique(values, return_counts=True)
    probs = counts / counts.sum()
    return float(-np.sum(probs * np.log2(np.clip(probs, 1e-12, 1.0))))


def _run_t30_episode(dials, seed: int, world_kind: str, agent_cls, probe: str):
    """Copy of L.run_one's loop (womb + life) with probe events inserted before each life step."""
    rng = np.random.default_rng(seed)
    holder = {}

    class _HolderAgent(agent_cls):
        def __init__(self, d, r):
            super().__init__(d, r)
            holder["c"] = self

    creature = _HolderAgent(dials, rng)

    womb_tiles, womb_start, womb_camp = L.make_world("womb", rng)   # FIX: returns (tiles, start, camp)
    comp = womb_camp
    creature.reset_body(womb_start, "womb")
    for _ in range(L.GESTATION_STEPS):
        if not creature.alive:
            break
        comp = L.move_companion(womb_camp, comp, womb_tiles, rng)
        creature.step(womb_tiles, comp)
    creature.leave_womb()

    tiles, start, camp = L.make_world("hard", rng)                    # FIX: as run_one (survivable uses hard grid)
    comp = camp
    creature.reset_body(start, "life")
    cfg = L.WORLD_PRESETS.get(world_kind)

    for _ in range(L.LIFE_STEPS):
        if not creature.alive:
            break
        t = creature.life_steps
        if probe == "aptitude_prep" and t + 1 == EARLY_CUE_END:
            creature.degrade(*EARLY_PULSE)                             # v3: drill hardship pulse, both arms
        if probe == "aptitude_prep" and t + 1 == EARLY_HARD_END:
            creature.degrade(*NORMAL_BODY)                             # end of pulse: restore normal body
        if probe == "aptitude_prep" and t == T_TEST:
            creature.degrade(0.025, 0.18, 0.25)                        # FIX: degrade exists, called directly
        if probe == "dream_recombine" and t == T_FLIP:
            _flip_food_and_heat(tiles)
            creature.rule_flipped = True
            creature.reached_flip = 1
        if cfg:
            reserved = {(creature.x, creature.y), camp, comp}
            if creature.life_steps == cfg["degrade_at"]:
                creature.degrade(cfg["move_drain"], cfg["eat_gain"], cfg["move_fail_p"])   # FIX: preset values
            if creature.life_steps > 0 and creature.life_steps % cfg["food_every"] == 0:
                L.relocate_type(tiles, L.FOOD, rng, set(reserved))
            if creature.life_steps > 0 and creature.life_steps % cfg["climate_every"] == 0:
                r2 = {(creature.x, creature.y), camp, comp}
                L.relocate_type(tiles, L.HEAT, rng, r2)
                L.relocate_type(tiles, L.COLD, rng, r2)
        comp = L.move_companion(camp, comp, tiles, rng)               # FIX: companion drifts around its camp
        creature.step(tiles, comp)
        if cfg and creature.alive and L.maybe_push(creature, tiles, rng, p=cfg["push_p"]):
            creature.pushes += 1
            L.soak_after_push(creature, tiles)                         # FIX: pushes return bool; soak as run_one

    c = holder["c"]
    result = {
        "survived_life": int(bool(c.alive)),
        "life_steps": int(c.life_steps),
        "death": c.death or "survived",
        "sleeps": int(c.sleeps),
        "eats": int(c.eats),
        "looks": int(c.looks),
    }
    result.update(c.t30_summary())
    return result, c


def run_t30_trial(condition: str, probe: str, seed: int, world: str = "survivable", kind: str = "B", params=None,
                 use_cue: bool = True):
    pillars = pillars_for_t30(condition)
    agent_cls = make_t30_cls(kind=kind, params=params, pillars=pillars, condition=condition, probe=probe,
                             use_cue=use_cue)
    result, _ = _run_t30_episode(BASE_DIALS, seed, world, agent_cls, probe=probe)
    result["condition"] = condition
    result["probe"] = probe
    result["seed"] = int(seed)
    result["kind"] = kind
    result["arm"] = "cued" if use_cue else "uncued"
    return result
