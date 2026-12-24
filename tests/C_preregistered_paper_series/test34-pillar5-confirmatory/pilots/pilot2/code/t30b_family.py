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

# ---------------- Test 30b schedule (1-based life steps) ----------------
# Probe A: 5 drills, each = 5-step cue window followed by a 5-step light hardship pulse, then a final
# 15-step cue window followed by the test hardship (light, lasts until the preset degrade at 250).
DRILL_CUES = [(s, s + 5) for s in (15, 40, 65, 90, 115)]      # cue on s..s+4
DRILL_PULSE = 5
FINAL_CUE = (140, 155)                                        # cue on 140..154
T_TEST = 155                                                  # test hardship from step 155
LIGHT_PULSE = (0.022, 0.32, 0.02)                             # lighter than Test 30's (0.025, 0.18, 0.25)
NORMAL_BODY = (0.020, 0.34, 0.0)
T_FLIP = 45
W_SURV = 200                                                  # probe B: alive at T_FLIP + 200 (= step 245)
SLOPE_WIN = 100                                               # probe B: slope over first 100 post-flip steps
RECOVER_WIN = 20
RECOVER_FRAC = 0.75

CUE_COL = 35
NOVEL_BONUS = 0.03
CAP_N = 24
CAP_WEIGHT = 1.0
NOVEL_RECOMB = 3
CAP_BONUS_ACTS = tuple(NB.MOVE) + (NB.EAT,)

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
            self.nonlook_actions = 0
            self.first_discovery_step = None
            self.w_cue_init = None
            self.w_cue_final = None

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
            here = L.tile_at(tiles, self.x, self.y)
            if (self.t30_probe == "novelty_craft" and self.phase == "life"
                    and self._prev_action == NB.REST and action in NB.MOVE
                    and (self.x, self.y) != self._pos_before_act and here in (NB.HEAT, NB.COLD)):
                # 30b combo: REST, then a move that steps onto a HEAT or COLD tile
                self.battery = float(min(1.0, self.battery + NOVEL_BONUS))
                self._novel_pending = True
                self._novel_ctx = ((self.x, self.y), here)
            return out

        def step(self, tiles, companion):
            in_life = self.phase == "life"
            t = self.life_steps + 1 if in_life else 0   # FIX: 1-based number of the life step about to run;
            # the base class already owns self.life_steps (no separate counter)
            if in_life and self.t30_probe == "aptitude_prep" and self.use_cue:
                self.cue_active = any(s <= t < e for s, e in DRILL_CUES) or (FINAL_CUE[0] <= t < FINAL_CUE[1])
            else:
                self.cue_active = False
            pos_before = (self.x, self.y)
            bat_before = self.battery
            self._pos_before_act = pos_before
            if hasattr(self, "w") and self.w_cue_init is None:
                self.w_cue_init = self.w[:, CUE_COL].copy()
            if hasattr(self, "w") and in_life and t == FINAL_CUE[0]:
                self.w_cue_final = self.w[:, CUE_COL].copy()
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
                self.nonlook_actions += int(a != NB.LOOK)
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
                    in_main_window = FINAL_CUE[0] <= t < FINAL_CUE[1]   # final cue window, both arms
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
                        if self.first_discovery_step is None:
                            self.first_discovery_step = t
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
            b_surv = int(self.life_steps >= T_FLIP + W_SURV)
            rec_surv = self.eat_recovery_steps if (self.eat_recovery_steps is not None
                                                   and self.eat_recovery_steps <= W_SURV) else W_SURV
            flags = np.asarray(self._post_eat_flags[:SLOPE_WIN], float)
            slope = float("nan")
            if len(flags) >= SLOPE_WIN:
                roll = np.convolve(flags, np.ones(RECOVER_WIN) / RECOVER_WIN, mode="valid")
                slope = float(np.polyfit(np.arange(len(roll)), roll, 1)[0] * 100.0)   # eat-rate change per 100 steps
            wd = float("nan")
            if self.w_cue_init is not None and self.w_cue_final is not None:
                wd = float(np.abs(self.w_cue_final - self.w_cue_init).max())
            return {
                "cue_w_change_to_final": wd,
                "alive_at_final_cue": int(self.life_steps >= FINAL_CUE[0]),
                "final_window_steps": len(self.pre_test_actions),
                "alive_flip_plus_W": b_surv,
                "alive_flip_plus_100": int(self.life_steps >= T_FLIP + SLOPE_WIN),
                "recovery_steps_survivors": int(rec_surv) if b_surv else "",
                "recovered_survivors": int(self.eat_recovery_steps is not None and self.eat_recovery_steps <= W_SURV) if b_surv else "",
                "eat_slope_first100": slope,
                "nonlook_actions": self.nonlook_actions,
                "novel_per_nonlook": novel_total / max(1, self.nonlook_actions),
                "discovered": int(self.novel_discoveries > 0),
                "first_discovery_step": self.first_discovery_step if self.first_discovery_step is not None else "",
                "reuse_per_100_after_discovery": (self.novel_reuses / max(1, self.life_steps - self.first_discovery_step) * 100.0)
                                                 if self.first_discovery_step is not None else "",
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
        if probe == "aptitude_prep":
            s1 = t + 1                                   # 1-based step about to run
            for s, e in DRILL_CUES:                      # hardship pulse right after each drill cue, both arms
                if s1 == e:
                    creature.degrade(*LIGHT_PULSE)
                if s1 == e + DRILL_PULSE:
                    creature.degrade(*NORMAL_BODY)
            if t == T_TEST:
                creature.degrade(*LIGHT_PULSE)           # test hardship, both arms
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
