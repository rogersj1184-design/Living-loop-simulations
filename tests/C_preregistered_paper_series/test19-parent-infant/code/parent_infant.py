"""Test 19 - parent-infant ('staircase') loop. Built on weloop.py (Test 18) and living_loop_t17.py, unchanged.

INFANT (InfantCreature): a normal full-loop creature (gestation unchanged) whose self-regulation after birth is
   r(t) = s + (1 - s) * min(1, t / M)      t = life step, s = self-regulation at birth (the dial), M = maturation
 r scales the infant's own self-correction in two places only:
  (a) acting: each life step the infant's own chosen action is carried out with probability r; otherwise it
      only RESTs (it cannot forage, eat, move or look on its own that step);
  (b) energy sense: the battery value its controller reads is r * true + (1 - r) * 0.88 (a gauge that is
      mostly stuck at 'full' when r is low). Body physics, death and logs use the true battery.
 At r = 1 it is exactly the Tests 16-18 creature.
PARENT (ParentCreature): a normal full-loop creature (r = 1 always) using the Test 18 we-loop machinery:
 it senses the infant's gauge/position (live, scrambled or 40-step delayed) and decides to GIVE energy
 (pays 0.10, infant gets 0.08, only if really adjacent) or APPROACH using
   benefit = (V_share * HORIZON + KIN) * P_loss,   P_loss = clip((0.25 - sensed_gauge) / 0.25, 0, 1)
 and helps only if benefit > GIVE_COST, it is not hungry and it can afford it (Test 18 rule).
 V_share is the Test 18 learned value of own energy gained from the partner's map.
 KIN is an EXPLICIT HAND-DESIGNED ASSUMPTION (a stand-in for kin selection / shared genes): the parent's own
 loop counts the infant's continued existence as worth KIN = 0.5 battery-units to itself. It is not a welfare
 term for the infant's comfort; it is a fixed stake the parent holds in the infant's survival. Condition
 NOKIN sets KIN = 0 (pure Test 18 rule) to show whether the stand-in is needed.
 Coupled conditions also let the infant copy the parent's newer place memory when within 2 cells.
"""
import numpy as np
import living_loop_t17 as L
import weloop as W

KIN, M_DEFAULT = 0.5, 300

class InfantCreature(W.WeCreature):
    def __init__(self, dials, rng, s, M, imp_rng):
        dials.sense_energy = False          # route every controller read through _mask below
        super().__init__(dials, rng, includes=False, mode="live")
        self.s, self.M, self.imp_rng = s, M, imp_rng
        self.blocked_acts = 0
    def r(self):
        if self.phase != "life":
            return 1.0
        return self.s + (1 - self.s) * min(1.0, self.life_steps / self.M)
    def _mask(self):
        self._true_body = (self.battery, self.temp, self.damage)
        r = self.r()
        self.battery = r * self.battery + (1 - r) * 0.88
    def choose_action(self, tiles, companion):
        a = super().choose_action(tiles, companion)
        if self.phase == "life" and self.imp_rng.random() > self.r():
            self.blocked_acts += 1
            return 4
        return a

class ParentCreature(W.WeCreature):
    def __init__(self, dials, rng, includes, mode, kin):
        super().__init__(dials, rng, includes=includes, mode=mode)
        self.kin = kin
        self.energy_given = 0.0
    def decide_help(self, tiles, obs):
        if not self.includes or not obs[2]:
            return None
        gauge, (px, py), _ = obs
        p_loss = float(np.clip((W.LOW - gauge) / W.LOW, 0, 1))
        if (self.V_share * W.HORIZON + self.kin) * p_loss <= W.GIVE_COST:
            return None
        saved, self.V_share, self.includes = self.V_share, 1e9, True   # reuse Test 18 affordability + routing
        try:
            dec = W.WeCreature.decide_help(self, tiles, (0.0, (px, py), True))
        finally:
            self.V_share = saved
        return dec

# name: (parent present, parent includes infant, sense mode, parent self-model, kin)
COND = {"ALONE": (False, False, "live", True, 0.0),
        "UNCOUPLED": (True, False, "live", True, 0.0),
        "KIN": (True, True, "live", True, KIN),
        "NOKIN": (True, True, "live", True, 0.0),
        "KIN_SCRAMBLED": (True, True, "scrambled", True, KIN),
        "KIN_DELAYED": (True, True, "delayed", True, KIN),
        "KIN_NOSELF": (True, True, "live", False, KIN)}
PROFILES = W.PROFILES

def run_family(cond, prof, seed, s, M=M_DEFAULT, world="survivable"):
    present, inc, mode, selfm, kin = COND[cond]
    cu, ca, so = PROFILES[prof]
    D = lambda sm: L.Dials(prof, cu, ca, so, feelings=True, use_self_model=sm)
    I = InfantCreature(D(True), np.random.default_rng([seed, 2]), s, M, np.random.default_rng([seed, 4]))
    P = ParentCreature(D(selfm), np.random.default_rng([seed, 1]), inc, mode, kin) if present else None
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
    from collections import deque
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
    row = dict(world=world, cond=cond, profile=prof, seed=seed, s=round(s, 4), M=M,
               infant_mature=int(alive_at_M), infant_alive_800=int(I.alive), infant_life=I.life_steps,
               infant_death=I.death or "survived", infant_blocked_acts=I.blocked_acts,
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
