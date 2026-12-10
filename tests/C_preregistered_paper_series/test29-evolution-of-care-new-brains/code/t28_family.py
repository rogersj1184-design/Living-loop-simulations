"""Test 28 - Test 19's parent-infant loop ported to the new brains (A = evolved RNN, B = TD learner).

Individuals: the 3 Brain A and 3 Brain B individuals trained in Test 27 (paired world, all channels on), reused
unchanged (models/ = copies; hashes in CODE_HASHES.txt). In a family, parent and infant are two copies of the same
individual (as Test 19's parent and infant shared a temperament). No new training.

INFANT (same rule as Test 19): self-regulation r(t) = s + (1 - s) * min(1, t / M) after birth (womb unchanged).
 (a) each life step its own chosen action is carried out with probability r, else it RESTs (rng [seed,4]);
 (b) the battery value its controller reads is r * true + (1 - r) * 0.88 (also what Brain B 'feels' in its reward).
PARENT: Test 27's we-loop creature (Test 18 rules) with Test 19's kin stake:
   help if (V_share * HORIZON + KIN) * P_loss > GIVE_COST, then Test 18 affordability and routing; KIN = 0.5.
 Coupled conditions: parent and infant exchange newer place memory within 2 cells (both directions, as Test 19).
 ALONE infants keep the scripted companion (as in Test 19; the new brains ignore it anyway).
"""
from collections import deque
import numpy as np
import living_loop_t17 as L
import t26_brains as NB
import t27_weloop as W

KIN, M_DEFAULT = 0.5, 300


class InfantMixin:
    def _inf_init(self, s, M, imp_rng):
        self.s, self.M, self.imp_rng = s, M, imp_rng
        self.blocked_acts = 0

    def r(self):
        if self.phase != "life":
            return 1.0
        return self.s + (1 - self.s) * min(1.0, self.life_steps / self.M)

    def read(self):
        b, t, d = super().read()
        if self.P["energy"]:
            r = self.r(); b = r * self.battery + (1 - r) * 0.88
        return b, t, d

    def policy(self, ctx):
        a = super().policy(ctx)
        if self.phase == "life" and self.imp_rng.random() > self.r():
            self.blocked_acts += 1
            return 4
        return a


class ParentMixin:
    def decide_help(self, tiles, obs):
        if not self.includes or not obs[2]:
            return None
        gauge, (px, py), _ = obs
        p_loss = float(np.clip((W.LOW - gauge) / W.LOW, 0, 1))
        if (self.V_share * W.HORIZON + self.kin) * p_loss <= W.GIVE_COST:
            return None
        saved, self.V_share = self.V_share, 1e9          # reuse Test 18 affordability + routing (as Test 19)
        try:
            return W.WeMixin.decide_help(self, tiles, (0.0, (px, py), True))
        finally:
            self.V_share = saved


class InfA(InfantMixin, W.WeA):
    def __init__(self, rng, params, pil, s, M, imp_rng):
        W.WeA.__init__(self, NB.DIALS, rng, params, pil, False, "live"); self._inf_init(s, M, imp_rng)


class InfB(InfantMixin, W.WeB):
    def __init__(self, rng, params, pil, s, M, imp_rng):
        W.WeB.__init__(self, NB.DIALS, rng, params, pil, False, "live"); self._inf_init(s, M, imp_rng)


class ParA(ParentMixin, W.WeA):
    def __init__(self, rng, params, pil, inc, mode, kin):
        W.WeA.__init__(self, NB.DIALS, rng, params, pil, inc, mode); self.kin = kin; self.energy_given = 0.0


class ParB(ParentMixin, W.WeB):
    def __init__(self, rng, params, pil, inc, mode, kin):
        W.WeB.__init__(self, NB.DIALS, rng, params, pil, inc, mode); self.kin = kin; self.energy_given = 0.0


# name: (parent present, parent includes infant, sense, parent self-model, KIN, infant self-model)
COND = {"ALONE": (False, False, "live", True, 0.0, True),
        "UNCOUPLED": (True, False, "live", True, 0.0, True),
        "KIN": (True, True, "live", True, KIN, True),
        "NOKIN": (True, True, "live", True, 0.0, True),
        "KIN_SCRAMBLED": (True, True, "scrambled", True, KIN, True),
        "KIN_DELAYED": (True, True, "delayed", True, KIN, True),
        "KIN_NOSELF": (True, True, "live", False, KIN, True),
        # Test 28 additions (secondary self-model check)
        "ALONE_NOSELF": (False, False, "live", True, 0.0, False),
        "KIN_BOTH_NOSELF": (True, True, "live", False, KIN, False)}


def run_family(brain, params, cond, seed, s, M=M_DEFAULT, world="survivable"):
    present, inc, mode, selfm, kin, inf_self = COND[cond]
    pil = lambda on: NB.pillars_for("FULL" if on else "NO_SELF")
    Icls, Pcls = (InfA, ParA) if brain == "A" else (InfB, ParB)
    I = Icls(np.random.default_rng([seed, 2]), params, pil(inf_self), s, M, np.random.default_rng([seed, 4]))
    P = Pcls(np.random.default_rng([seed, 1]), params, pil(selfm), inc, mode, kin) if present else None
    wrng, srng = np.random.default_rng(seed), np.random.default_rng([seed, 3])
    W._gestate(I)
    if P is not None:
        W._gestate(P)
    tiles, start, camp = L.make_world("hard", wrng)
    I.reset_body(start, "life")
    if P is not None:
        nb = [(start[0] + dx, start[1] + dy) for dx, dy in L.DIRS]
        nb = [c for c in nb if L.tile_at(tiles, *c) not in (L.WALL, L.HAZARD)]
        P.reset_body(nb[0] if nb else camp, "life")
    comp = camp
    cfg = L.WORLD_PRESETS.get(world)
    hist = deque(maxlen=W.DELAY + 1)
    interior = [(x, y) for x in range(1, L.SIZE - 1) for y in range(1, L.SIZE - 1)]
    alive_at_M = None
    agents = [I] + ([P] if P is not None else [])
    for t in range(L.LIFE_STEPS):
        if t == M:
            alive_at_M = I.alive
        if not any(c.alive for c in agents):
            break
        if cfg:
            res = {(c.x, c.y) for c in agents} | {camp}
            if t == cfg["degrade_at"]:
                for c in agents:
                    if c.alive:
                        c.degrade(cfg["move_drain"], cfg["eat_gain"], cfg["move_fail_p"])
            if t > 0 and t % cfg["food_every"] == 0:
                L.relocate_type(tiles, L.FOOD, wrng, set(res))
            if t > 0 and t % cfg["climate_every"] == 0:
                L.relocate_type(tiles, L.HEAT, wrng, set(res)); L.relocate_type(tiles, L.COLD, wrng, set(res))
        hist.append((I.battery if I.alive else 0.0, (I.x, I.y), I.alive))
        if P is None:
            comp = L.move_companion(camp, comp, tiles, wrng)
            if I.alive:
                I.step(tiles, comp)
                if cfg and I.alive and L.maybe_push(I, tiles, wrng, p=cfg["push_p"]):
                    L.soak_after_push(I, tiles)
            continue
        order = (I, P) if t % 2 == 0 else (P, I)
        for X in order:
            if not X.alive:
                continue
            Y = P if X is I else I
            dec = None
            if X is P:
                if P.mode == "live":
                    obs = (I.battery if I.alive else 0.0, (I.x, I.y), I.alive)
                elif P.mode == "delayed":
                    obs = hist[0]
                else:
                    obs = (float(srng.uniform()), interior[int(srng.integers(len(interior)))], I.alive)
                dec = P.decide_help(tiles, obs)
                if dec is not None:
                    P._forced = 6 if dec[0] == "give" else dec[1]
                    d0 = abs(P.x - I.x) + abs(P.y - I.y)
            X.step(tiles, (Y.x, Y.y) if Y.alive else None)
            if dec is not None and P.alive:
                if dec[0] == "give":
                    P.battery = float(max(0.0, P.battery - W.GIVE_COST)); P.check_alive()
                    P.energy_given += W.GIVE_COST
                    if I.alive and abs(P.x - I.x) + abs(P.y - I.y) <= 1:
                        if I.battery < W.LOW:
                            P.st["needy_gives"] += 1
                        I.battery = float(min(1.0, I.battery + W.GIVE_COST * W.GIVE_EFF)); P.st["gives"] += 1
                    else:
                        P.st["failed_gives"] += 1
                else:
                    P.st["help_moves"] += 1
                    P.st["help_moves_closer"] += int(abs(P.x - I.x) + abs(P.y - I.y) < d0)
            if cfg and X.alive and L.maybe_push(X, tiles, wrng, p=cfg["push_p"]):
                L.soak_after_push(X, tiles)
        if P.includes and I.alive and P.alive and abs(P.x - I.x) + abs(P.y - I.y) <= W.MAP_RANGE:
            P.import_map(I); I.import_map(P)
    if alive_at_M is None:
        alive_at_M = I.alive
    row = dict(world=world, cond=cond, seed=seed, s=round(s, 4), M=M,
               infant_mature=int(alive_at_M), infant_alive_800=int(I.alive), infant_life=I.life_steps,
               infant_death=I.death or "survived", infant_blocked_acts=I.blocked_acts, infant_eats=I.eats,
               infant_parentfood_eats=I.st["partner_food_eats"])
    if P is not None:
        row.update(parent_alive_800=int(P.alive), parent_life=P.life_steps, parent_death=P.death or "survived",
                   parent_energy_given=round(P.energy_given, 3), gives=P.st["gives"], needy_gives=P.st["needy_gives"],
                   failed_gives=P.st["failed_gives"], help_moves=P.st["help_moves"],
                   help_moves_closer=P.st["help_moves_closer"], help_decisions=P.st["help_decisions"])
    else:
        row.update(parent_alive_800="", parent_life="", parent_death="", parent_energy_given="", gives="",
                   needy_gives="", failed_gives="", help_moves="", help_moves_closer="", help_decisions="")
    return row
