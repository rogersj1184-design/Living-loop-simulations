"""Test 34 Pilot 1 - PILOT / EXPLORATORY. General material physics + periodic raiders on the Test 33 Discovery World.

Built on t33_base.py (verbatim copy of /workspace/t33-p2/t33_world_p5pre.py).
Removed: all three Test 33 hidden combination rules (rock+nut crack, nut on >=2 sticks crack, >=3 sticks windbreak)
and the Test 33 type-specific stacking permissions. Replaced by general material properties:
  mass, volume, hardness, toughness, wind porosity, opacity.
Objects on a tile form a stack (bottom..top). Rules are the same for every material and for creatures and raiders:
  * Pushing moves the TOP object of a stack one tile on, if the pusher's PUSH_STRENGTH >= its mass.
  * Entering a tile: stack height 0..CLIMB_FREE walk; up to MAX_CLIMB climb at extra battery cost per level; above
    MAX_CLIMB the stack BLOCKS (nobody steps over it).
  * Impact: an object that is dropped, pushed or lands on a tile hits what is there with E = mass * hardness.
    A loose nut breaks open (becomes edible) if E >= its toughness. A raider on the tile takes damage E*HIT_K and
    is driven off. A creature hit by an object moved by someone else takes E*HIT_K*CREATURE_HIT damage.
  * Wind: wind drains battery; the drain is multiplied by the product of porosities of the objects stacked on the
    creature's tile and the neighbouring tile upwind (cover emerges from stacked volume; no pile threshold).
  * Sight: a stack whose opacity reaches OPAQUE_AT blocks line of sight.
Raiders: periodic waves enter from a random edge, hunt the nearest creature they can see (line of sight), strike
adjacent creatures (damage), eat food / cracked nuts they stand on, and leave after RAID_LEN steps.
Free will: creatures choose every action from their own Test 33 loop/policy. Nothing scripts building, fleeing,
hiding or carrying. Raiders are part of the environment, not creatures.
"""
import numpy as np
import living_loop_t17 as L
import t33_base as B
from t33_base import EMPTY, FOOD, HEAT, COLD, HAZARD, WALL, SIZE

# ---------------- general material properties ----------------
MAT = {
    #            mass  vol  hardness  toughness  porosity  opacity
    "rock":    dict(mass=3.0, vol=2, hardness=1.0, toughness=99.0, porosity=0.15, opacity=1.0),
    "stick":   dict(mass=1.0, vol=1, hardness=0.4, toughness=99.0, porosity=0.60, opacity=0.35),
    "nut":     dict(mass=0.5, vol=1, hardness=0.3, toughness=2.0,  porosity=0.90, opacity=0.10),
    "cracked": dict(mass=0.5, vol=1, hardness=0.3, toughness=99.0, porosity=0.90, opacity=0.10),
}
PUSH_STRENGTH = 3.0      # can push a top object of mass <= 3 (a rock, sticks, nuts)
CARRY_STRENGTH = 3.0     # can pick up mass <= 3
CARRY_DRAIN = 0.003      # extra battery per step per unit of carried mass
CLIMB_FREE = 1           # stack height that can be walked on freely
MAX_CLIMB = 2            # taller stacks block
CLIMB_COST = 0.012       # battery per level above CLIMB_FREE
STACK_CAP = 6            # max stack height on a tile
HIT_K = 0.25             # raider damage per unit impact energy
CREATURE_HIT = 0.5       # creatures are hurt less than raiders by moving objects
OPAQUE_AT = 1.0

# ---------------- raiders ----------------
RAID_STARTS = (60, 150, 240, 330)
RAID_LEN = 24
N_RAIDERS = 1
RAIDER_DMG = 0.25        # damage per strike on an adjacent creature (smoke-tuned: pressure without a wipe)
RAIDER_SIGHT = 6
RAIDER_HP = 1.0
RAIDER_STEP_EVERY = 1    # raiders act every step
STRIKE_COOLDOWN = 3      # after a strike a raider pauses this many steps (eating), so one raid is pressure, not a wipe

ARMS = {
    "base_curio":   dict(raiders=False, curiosity=True),
    "base_nocurio": dict(raiders=False, curiosity=False),
    "raid_curio":   dict(raiders=True,  curiosity=True),
    "raid_nocurio": dict(raiders=True,  curiosity=False),
}


def vol(lst):
    return sum(MAT[o]["vol"] for o in lst)


class T34World(B.World):
    def __init__(self, seed, arm, gens=15):
        self.arm = arm
        self.acfg = ARMS[arm]
        cond = "full" if self.acfg["curiosity"] else "curiosity_0"
        super().__init__(seed, cond, gens=gens)
        self.raid_log = []

    # ---------------- stacks ----------------
    def stack(self, p):
        s = list(self.objs.get(p, []))
        if p in self.nuts:
            s.append("nut")
        if p in self.cracked:
            s.append("cracked")
        return s

    def height(self, p):
        return vol(self.stack(p))

    def top(self, p):
        s = self.stack(p)
        return s[-1] if s else None

    def take_top(self, p):
        o = self.top(p)
        if o is None:
            return None
        if o == "nut":
            self.nuts.discard(p)
        elif o == "cracked":
            self.cracked.discard(p)
        else:
            self.remove_obj(p, o)
        return o

    def in_bounds_in(self, p):
        return 1 <= p[0] < SIZE - 1 and 1 <= p[1] < SIZE - 1

    def being_at(self, p, exclude=None):
        out = [c for c in self.everyone if c.alive and (c.x, c.y) == p and c is not exclude]
        out += [r for r in self.raiders if r["alive"] and (r["x"], r["y"]) == p]
        return out

    def land(self, obj, p, cause, t, actor=None, mover=None):
        """Place obj on top of the stack at p; apply impact physics to what is already there / who stands there."""
        st = self.mstats
        E = MAT[obj]["mass"] * MAT[obj]["hardness"]
        # impact on a loose nut lying in the stack (only if the nut is not the moving object)
        if obj != "nut" and p in self.nuts and E >= MAT["nut"]["toughness"]:
            self.nuts.discard(p)
            self.cracked.add(p)
            self.cracks.append(dict(t=t, pos=p, cause=cause, actor=actor, combo="impact"))
            st["impact_cracks"] += 1
            st["impact_cracks_creature"] += int(cause == "creature")
        # impact on beings standing on p
        for b in self.being_at(p, exclude=mover):
            if isinstance(b, dict):   # raider
                b["hp"] -= E * HIT_K
                st["object_hits_on_raiders"] += 1
                st["object_hits_on_raiders_by_creature"] += int(cause == "creature")
                if b["hp"] <= 0:
                    b["alive"] = False
                    st["raiders_driven_off_by_objects"] += 1
            else:
                if cause == "creature" and actor == b.cid:
                    continue
                b.damage = min(1.0, b.damage + E * HIT_K * CREATURE_HIT)
                st["object_hits_on_creatures"] += 1
                b.check_alive()
        if obj == "nut":
            self.nuts.add(p)
        elif obj == "cracked":
            self.cracked.add(p)
        else:
            self.objs.setdefault(p, []).append(obj)
        h = self.height(p)
        st["max_stack_height"] = max(st["max_stack_height"], h)
        if h >= 3:
            st["stack3_placements"] += 1
            st["stack3_by_creature"] += int(cause == "creature")

    # ---------------- wind cover from stacked material ----------------
    def wind_factor(self, p):
        f = 1.0
        for o in self.stack(p):
            f *= MAT[o]["porosity"]
        if self.wind_dir is not None:
            q = (p[0] - int(self.wind_dir[0]), p[1] - int(self.wind_dir[1]))
            for o in self.stack(q):
                f *= MAT[o]["porosity"]
        return f

    def _sheltered(self, p):   # used by Test 33 cold-season drift: sheltered = wind cut by at least half
        return self.wind_factor(p) <= 0.5

    # ---------------- sight ----------------
    def opacity(self, p):
        return sum(MAT[o]["opacity"] for o in self.stack(p))

    def los(self, a, b):
        n = max(abs(a[0] - b[0]), abs(a[1] - b[1]))
        for i in range(1, n):
            x = int(round(a[0] + (b[0] - a[0]) * i / n)); y = int(round(a[1] + (b[1] - a[1]) * i / n))
            if (x, y) not in (a, b) and self.opacity((x, y)) >= OPAQUE_AT:
                return False
        return True

    # ---------------- view ----------------
    def view(self):
        v = self.tiles.copy()
        standing = {(c.x, c.y) for c in self.everyone if c.alive}
        for x in range(SIZE):
            for y in range(SIZE):
                p = (x, y)
                s = self.stack(p)
                if not s or p in standing:
                    continue
                if p in self.cracked and len(s) == 1:
                    v[y, x] = FOOD
                elif p in self.nuts and len(s) == 1:
                    v[y, x] = HAZARD
                else:
                    v[y, x] = WALL     # solid things (as in Test 33)
        for (x, y) in self.food:
            if not (self.lean_now and (x, y) in self.lean_hidden) and not self.stack((x, y)):
                v[y, x] = FOOD
        for r in self.raiders:
            if r["alive"]:
                v[r["y"], r["x"]] = HAZARD
        return v

    # ---------------- generation ----------------
    def run_generation(self, gen):
        rng = np.random.default_rng([self.seed, gen, 123])
        self.rrng = np.random.default_rng([self.seed, gen, 34034])
        self.tiles, self.objs, self.nuts, self.food, self.slopes, starts = self.make_world(rng)
        self.lean_now = False
        self.lean_hidden = set()
        self.n_nut = B.N_NUT_P3 if B.N_NUT_P3 else B.N_NUT
        self.cracked = set()
        self.cups = {}
        self.inventions = []
        self.inventor = None
        self.remove_at = None
        self.removed = None
        kids = self.everyone
        parents = []
        if self.cfg["childhood"] and self.prev_adults is not None:
            parents = self.prev_adults
        cs = kids + parents
        self.everyone = cs
        pstarts = self._parent_starts(starts)
        for c, s in zip(parents, pstarts):
            c.reset_body(s, "life")
        for c in cs:
            c.carry = None
            c.food_value = 0.0
            c.eats_food = c.eats_cracked = 0
            c.pickups = c.drops = c.pushes = 0
            c.cracks_made = 0
            c.crack_seqs = []
            c.piles_made = 0
            c.imitations = 0
            c.acts = []
            c.imit_queue = []
            c.routines = []
            c.refine_track = None
            c.wind_hits = 0
            c.sheltered = 0
            c.lean_food_val = c.lean_crack_val = c.rich_food_val = c.rich_crack_val = 0.0
            c.lean_eats_cracked = 0
            # Test 34 counters
            c.strikes_taken = 0
            c.raid_steps = 0
            c.raid_covered = 0
            c.raid_moves = 0
            c.follow_steps = 0
            c.raid_toward = 0
            c.raid_away = 0
            c.calm_moves = 0
            c.carry_steps = 0
            c.carry_rock_steps = 0
            c.blocked_by_stack = 0
            c.climbs = 0
            c.pick_rock = c.pick_stick = c.pick_nut = 0
            c.act_counts = np.zeros(7, int)
            c.raid_act_counts = np.zeros(7, int)
        for c, s in zip(kids, starts):
            c.reset_body(s, "life")
        for c in kids:
            c.ch_steps = c.ch_near_par = c.ch_near_adult = c.ch_near_peer = 0
            c.ch_choice_parent = c.ch_choice_other = c.ch_choice_own = 0
            c.ch_copy_parent = c.ch_copy_other_adult = c.ch_copy_peer = c.ch_copy_nature = 0
            c.adult_steps = c.adult_near_par = 0
        self.cracks, self.piles = [], []
        self.refine_events, self.cascade = [], []
        pending = []
        stats = dict(natural_cracks=0, creature_cracks=0, natural_piles=0, creature_piles=0,
                     witnessed_events=0, imitations=0, imit_after_natural=0, disc_after_witness=0,
                     mutated_copies=0, imit_from_parent=0)
        self.mstats = dict(impact_cracks=0, impact_cracks_creature=0, object_hits_on_raiders=0,
                           object_hits_on_raiders_by_creature=0, raiders_driven_off_by_objects=0,
                           object_hits_on_creatures=0, max_stack_height=0, stack3_placements=0, stack3_by_creature=0,
                           strikes=0, strike_deaths=0, food_stolen=0, cracked_stolen=0, raids=0,
                           raid_creature_steps=0, raid_hidden_steps=0, raid_covered_steps=0)
        self.raiders = []
        self.wind_dir = None
        self.t_now = 0
        self._parents_gone = False
        self.kids = kids
        for t in range(self.gen_steps):
            self.t_now = t
            if not any(c.alive for c in kids):
                break
            in_wind = (t % B.WIND_EVERY) >= B.WIND_EVERY - B.WIND_LEN
            self.in_wind_now = in_wind
            self.cold_now = in_wind and ((t // B.WIND_EVERY) % B.COLD_SNAP_EVERY == B.COLD_SNAP_EVERY - 1)
            if in_wind and (t % B.WIND_EVERY) == B.WIND_EVERY - B.WIND_LEN:
                self.wind_dir = L.DIRS[int(rng.integers(0, 4))]
            if t > 0 and t % B.FOOD_REGROW == 0 and len(self.food) < B.N_FOOD:
                self._spawn(rng, self.food)
            lean = B.LEAN and (t % B.LEAN_EVERY) >= B.LEAN_EVERY - B.LEAN_LEN
            if lean != self.lean_now:
                self.lean_now = lean
                self._set_lean(lean, rng)
            if lean and t % B.LEAN_NUT_REGROW == 0 and len(self.nuts) + len(self.cracked) < self.n_nut:
                self._spawn(rng, self.nuts)
            if t > 0 and t % B.NUT_REGROW == 0 and len(self.nuts) + len(self.cracked) < (B.N_NUT_P3 if B.N_NUT_P3 else B.N_NUT):
                self._spawn(rng, self.nuts)
            if self.cfg["natural"]:
                self._natural(rng, t, in_wind, self.wind_dir, pending, stats)
            childhood_now = bool(parents) and t < int(B.CHILDHOOD_FRAC * self.gen_steps)
            if parents and not childhood_now and not self._parents_gone:
                for pc in parents:
                    pc.alive = False
                self._parents_gone = True
            # raiders
            raid_on = False
            if self.acfg["raiders"]:
                if t in RAID_STARTS:
                    self._spawn_raiders(t)
                if any(t - s0 >= RAID_LEN for s0 in RAID_STARTS if s0 <= t < s0 + RAID_LEN) or not any(
                        s0 <= t < s0 + RAID_LEN for s0 in RAID_STARTS):
                    for r in self.raiders:
                        r["alive"] = False
                raid_on = any(r["alive"] for r in self.raiders)
                if raid_on:
                    self._raiders_act(t)
            for c in cs:
                if c.alive and c.carry is not None:
                    c.battery = float(max(0.0, c.battery - CARRY_DRAIN * MAT[c.carry]["mass"]))
                    c.carry_steps += 1
                    c.carry_rock_steps += int(c.carry == "rock")
                    c.check_alive()
            for j in rng.permutation(len(cs)):
                c = cs[j]
                if not c.alive:
                    continue
                c.childhood = childhood_now and not getattr(c, "is_parent", False)
                self._creature_step(c, t, pending, stats, kids, raid_on)
            if in_wind:
                for c in cs:
                    if not c.alive:
                        continue
                    f = self.wind_factor((c.x, c.y))
                    if f <= 0.5:
                        c.sheltered += 1
                    c.battery = float(max(0.0, c.battery - B.WIND_DRAIN * f))
                    if B.WIND_COLD > 0 and f > 0.5:
                        c.temp = float(max(0.0, c.temp - B.WIND_COLD * f))
                    if f > 0.5:
                        c.wind_hits += 1
                    c.check_alive()
            self._resolve_witness(t, pending, stats, final=False)
        self._resolve_witness(self.gen_steps + B.WITNESS_WIN, pending, stats, final=True)
        self.everyone = kids
        return self._summarize34(gen, stats)

    # ---------------- raiders ----------------
    def _edge_tiles(self):
        e = []
        for k in range(1, SIZE - 1):
            e += [(k, 1), (k, SIZE - 2), (1, k), (SIZE - 2, k)]
        return sorted(set(e))

    def _spawn_raiders(self, t):
        self.mstats["raids"] += 1
        edges = self._edge_tiles()
        self.raiders = []
        for i in range(N_RAIDERS):
            p = edges[int(self.rrng.integers(0, len(edges)))]
            self.raiders.append(dict(x=p[0], y=p[1], hp=RAIDER_HP, alive=True, id=i, slow=0, cool=0))

    def _raiders_act(self, t):
        st = self.mstats
        for r in self.raiders:
            if not r["alive"]:
                continue
            rp = (r["x"], r["y"])
            # eat food it stands on
            if rp in self.food and not (self.lean_now and rp in self.lean_hidden):
                self.food.discard(rp); st["food_stolen"] += 1
            if rp in self.cracked:
                self.cracked.discard(rp); st["cracked_stolen"] += 1
            if r["cool"] > 0:
                r["cool"] -= 1
                continue
            prey = [c for c in self.kids if c.alive]
            adj = [c for c in prey if abs(c.x - r["x"]) + abs(c.y - r["y"]) <= 1]
            if adj:
                c = adj[int(self.rrng.integers(0, len(adj)))]
                c.damage = min(1.0, c.damage + RAIDER_DMG)
                c.strikes_taken += 1
                st["strikes"] += 1
                c.check_alive()
                if not c.alive:
                    st["strike_deaths"] += 1
                r["cool"] = STRIKE_COOLDOWN
                continue
            if r["slow"] > 0:
                r["slow"] -= 1
                continue
            vis = [c for c in prey if abs(c.x - r["x"]) + abs(c.y - r["y"]) <= RAIDER_SIGHT and self.los(rp, (c.x, c.y))]
            if vis:
                tgt = min(vis, key=lambda c: abs(c.x - r["x"]) + abs(c.y - r["y"]))
                tp = (tgt.x, tgt.y)
            else:
                foods = [p for p in self.food] + [p for p in self.cracked]
                if foods:
                    tp = min(foods, key=lambda p: abs(p[0] - r["x"]) + abs(p[1] - r["y"]))
                else:
                    continue
            dx, dy = tp[0] - r["x"], tp[1] - r["y"]
            opts = []
            if abs(dx) >= abs(dy):
                opts = [(int(np.sign(dx)), 0), (0, int(np.sign(dy)))]
            else:
                opts = [(0, int(np.sign(dy))), (int(np.sign(dx)), 0)]
            for d in opts:
                if d == (0, 0):
                    continue
                if self._raider_move(r, d, t):
                    break

    def _raider_move(self, r, d, t):
        q = (r["x"] + d[0], r["y"] + d[1])
        if not self.in_bounds_in(q):
            return False
        if any(c.alive and (c.x, c.y) == q for c in self.everyone):
            return False
        s = self.stack(q)
        if s:
            top = s[-1]
            rr = (q[0] + d[0], q[1] + d[1])
            if MAT[top]["mass"] <= PUSH_STRENGTH and self.in_bounds_in(rr) and self.height(rr) + MAT[top]["vol"] <= STACK_CAP \
                    and not any(o["alive"] and (o["x"], o["y"]) == rr for o in self.raiders if o is not r):
                self.take_top(q)
                self.land(top, rr, "raider", t, None, mover=r)
            if self.height(q) > MAX_CLIMB:
                return False
            if self.height(q) > CLIMB_FREE:
                r["slow"] = self.height(q) - CLIMB_FREE   # climbing a stack costs the raider steps
        r["x"], r["y"] = q
        return True

    # ---------------- creatures ----------------
    def _creature_step(self, c, t, pending, stats, kids=None, raid_on=False):
        v = self.view()
        comp = None
        best = 1e9
        for o in self.everyone:
            if o is not c and o.alive:
                dd = abs(o.x - c.x) + abs(o.y - c.y)
                if dd < best:
                    best, comp = dd, (o.x, o.y)
        c.write_map(v)
        body = c.read()
        c.feel_now(v, body)
        ctx = c.context(v, body, c.food_target(v))
        if not c.imit_queue and c.routines and (B.P4 or not getattr(c, "is_parent", False)) and c.rng.random() < 0.02:
            bestr = max(c.routines, key=lambda r_: r_[1])
            if bestr[1] > 0:
                c.imit_queue = list(bestr[0]); c.refined_used += 1
        imitating = bool(c.imit_queue)
        a = int(c.policy(ctx))
        if B.P4 and getattr(c, "childhood", False) and not imitating and a in L.MOVE_ACTS:
            self._child_choice(c)
            a = c._chosen_action if c._chosen_action is not None else a
        c.acts.append(a)
        c.act_counts[a] += 1
        if not getattr(c, "is_parent", False):
            self._proximity(c)
        if imitating and c.refine_track is not None:
            c.refine_track["left"] -= 1
        live_r = [r for r in self.raiders if r["alive"]]
        d0 = min([abs(r["x"] - c.x) + abs(r["y"] - c.y) for r in live_r], default=None)
        if raid_on and not getattr(c, "is_parent", False):
            c.raid_steps += 1
            c.raid_act_counts[a] += 1
            self.mstats["raid_creature_steps"] += 1
            if live_r and all(not self.los((r["x"], r["y"]), (c.x, c.y)) for r in live_r):
                self.mstats["raid_hidden_steps"] += 1
            if self.wind_factor((c.x, c.y)) <= 0.5 or self.height((c.x, c.y)) >= 2 or \
                    any(self.opacity((c.x + dx, c.y + dy)) >= OPAQUE_AT for dx, dy in L.DIRS):
                c.raid_covered += 1
                self.mstats["raid_covered_steps"] += 1
        bat0 = c.battery
        self._phys34(c, a, t, pending, stats)
        c.check_alive()
        if a in L.MOVE_ACTS and d0 is not None and not getattr(c, "is_parent", False):
            d1 = min([abs(r["x"] - c.x) + abs(r["y"] - c.y) for r in live_r], default=None)
            if d1 is not None:
                if raid_on:
                    c.raid_moves += 1
                    c.raid_toward += int(d1 < d0); c.raid_away += int(d1 > d0)
        body2 = c.read()
        key = (B.NB.act_class(a), L.tile_at(v, c.x, c.y))
        dobs = np.array(body2) - np.array(body)
        c.F[key] += 0.15 * (dobs - c.F[key])
        item = c.learn(ctx, a, v, body, body2, comp)
        c.buf.append((key, dobs, item))
        self._refine_update(c)
        if len(c.buf) > L.EPISODE_CAP:
            c.buf.pop(0)
        c.sleep_check()
        c.steps += 1
        c.life_steps += 1
        c.trace.battery.append(c.battery)
        if c.battery - bat0 >= B.GAIN_MIN:
            self.gains.append((t, c.cid, (c.x, c.y)))

    def _phys34(self, c, a, t, pending, stats):
        p = (c.x, c.y)
        if a in L.MOVE_ACTS:
            dx, dy = L.DIRS[a]
            dx, dy = int(dx), int(dy)
            q = (c.x + dx, c.y + dy)
            c.battery -= c.move_drain
            c.temp += 0.008
            if not self.in_bounds_in(q):
                self._soak(c); return
            s = self.stack(q)
            if s:
                top = s[-1]
                r = (q[0] + dx, q[1] + dy)
                pushed = False
                if MAT[top]["mass"] <= PUSH_STRENGTH and self.in_bounds_in(r) and \
                        self.height(r) + MAT[top]["vol"] <= STACK_CAP and \
                        not any(o.alive and (o.x, o.y) == r for o in self.everyone if o is not c):
                    self.take_top(q)
                    before = len(self.cracks)
                    self.land(top, r, "creature", t, c.cid, mover=c)
                    pushed = True
                    c.pushes += 1
                    pending.append(dict(t=t, pos=r, actor=c.cid, seq=c.acts[-B.IMIT_LEN:], cause="creature",
                                        kind=top + "_move", actor_parent=getattr(c, "is_parent", False)))
                    self._count_creature_combo(c, before, len(self.piles), stats, t)
                h = self.height(q)
                if h > MAX_CLIMB:
                    c.blocked_by_stack += 1
                    self._soak(c); return
                if h > CLIMB_FREE:
                    c.battery = float(max(0.0, c.battery - CLIMB_COST * (h - CLIMB_FREE)))
                    c.climbs += 1
            c.x, c.y = q
            self._soak(c); return
        if a == 6:   # LOOK = hands
            c.battery -= 0.010
            if c.carry is None:
                spot = None
                if self.stack(p):
                    spot = p
                else:
                    for ddx, ddy in L.DIRS:
                        qq = (p[0] + int(ddx), p[1] + int(ddy))
                        if self.in_bounds_in(qq) and self.stack(qq) and not any(
                                o.alive and (o.x, o.y) == qq for o in self.everyone):
                            spot = qq
                            break
                if spot is None:
                    self._soak(c); return
                if MAT[self.top(spot)]["mass"] > CARRY_STRENGTH:
                    self._soak(c); return
                obj = self.take_top(spot)
                c.carry = obj
                c.pickups += 1
                setattr(c, "pick_" + obj.replace("cracked", "nut"), getattr(c, "pick_" + obj.replace("cracked", "nut")) + 1)
                self._soak(c); return
            if self.height(p) + MAT[c.carry]["vol"] > STACK_CAP or p in self.food:
                self._soak(c); return
            obj = c.carry
            c.carry = None
            c.drops += 1
            before = len(self.cracks)
            self.land(obj, p, "creature", t, c.cid, mover=c)
            pending.append(dict(t=t, pos=p, actor=c.cid, seq=c.acts[-B.IMIT_LEN:], cause="creature", kind=obj + "_drop",
                                actor_parent=getattr(c, "is_parent", False)))
            self._count_creature_combo(c, before, len(self.piles), stats, t)
            self._soak(c); return
        if a == 5:   # EAT
            c.battery -= 0.010
            if p in self.food and not (self.lean_now and p in self.lean_hidden) and not self.objs_at(p):
                g = B.LEAN_FOOD_GAIN if self.lean_now else c.eat_gain
                c.battery = min(1.0, c.battery + g)
                c.eats_food += 1
                c.food_value += g
                if self.lean_now:
                    c.lean_food_val += g
                else:
                    c.rich_food_val += g
            elif p in self.cracked:
                c.battery = min(1.0, c.battery + B.NUT_GAIN)
                self.cracked.discard(p)
                c.eats_cracked += 1
                c.food_value += B.NUT_GAIN
                if self.lean_now:
                    c.lean_crack_val += B.NUT_GAIN; c.lean_eats_cracked += 1
                else:
                    c.rich_crack_val += B.NUT_GAIN
            self._soak(c); return
        if a == 4:   # REST
            c.battery -= 0.007
            c.temp += (0.5 - c.temp) * 0.25
        self._soak(c)

    def _soak(self, c):
        # same as Test 33, except the cold-season shelter test uses general wind cover (via _sheltered)
        super()._soak(c)

    # ---------------- natural events with general physics ----------------
    def _natural(self, rng, t, in_wind, wind_dir, pending, stats):
        for p, lst in list(self.objs.items()):
            if "rock" in lst and self.top(p) == "rock" and p in self.slopes and rng.random() < B.P_ROCK_SLIP:
                q = (p[0], p[1] + 1)
                if self.in_bounds_in(q) and self.height(q) + 2 <= STACK_CAP:
                    self.remove_obj(p, "rock")
                    before = len(self.cracks)
                    self.land("rock", q, "nature", t)
                    pending.append(dict(t=t, pos=q, actor=None, seq=[2], cause="nature", kind="rock_move"))
                    stats["witnessed_events"] += 1
                    if len(self.cracks) > before:
                        stats["natural_cracks"] += 1
        if in_wind and wind_dir is not None:
            for p in list(self.objs.keys()):
                if self.top(p) == "stick" and rng.random() < B.P_STICK_BLOW:
                    q = (p[0] + int(wind_dir[0]), p[1] + int(wind_dir[1]))
                    if not self.in_bounds_in(q) or self.height(q) + 1 > STACK_CAP:
                        continue
                    if any(c.alive and (c.x, c.y) == q for c in self.everyone):
                        continue
                    self.remove_obj(p, "stick")
                    self.land("stick", q, "nature", t)
                    d = [tuple(d_) for d_ in L.DIRS].index(tuple(int(v) for v in wind_dir))
                    pending.append(dict(t=t, pos=q, actor=None, seq=[d], cause="nature", kind="stick_move"))

    def _count_creature_combo(self, c, before_c, before_p, stats, t):
        for k in self.cracks[before_c:]:
            stats["creature_cracks"] += 1
            c.cracks_made += 1
            c.crack_seqs.append(tuple(c.acts[-B.IMIT_LEN:]))
            if self._recent_witness(c, t):
                stats["disc_after_witness"] += 1

    # ---------------- summary ----------------
    def _summarize34(self, gen, stats):
        cs = self.kids
        m = self.mstats
        eats_c = sum(c.eats_cracked for c in cs); eats_f = sum(c.eats_food for c in cs)
        deaths = {}
        for c in cs:
            k = "survived" if c.alive else (c.death or "unknown")
            deaths[k] = deaths.get(k, 0) + 1
        rm = sum(c.raid_moves for c in cs)
        rec = dict(seed=self.seed, arm=self.arm, gen=gen,
                   survived=sum(1 for c in cs if c.alive),
                   deaths_battery=deaths.get("battery", 0), deaths_damage=deaths.get("damage", 0),
                   deaths_temperature=deaths.get("temperature", 0),
                   mean_life_steps=float(np.mean([c.life_steps for c in cs])),
                   eats_food=eats_f, eats_cracked=eats_c,
                   creature_cracks=stats["creature_cracks"], natural_cracks=stats["natural_cracks"],
                   impact_cracks=m["impact_cracks"],
                   pickups=sum(c.pickups for c in cs), drops=sum(c.drops for c in cs), pushes=sum(c.pushes for c in cs),
                   pick_rock=sum(c.pick_rock for c in cs), pick_stick=sum(c.pick_stick for c in cs),
                   pick_nut=sum(c.pick_nut for c in cs),
                   carry_steps=sum(c.carry_steps for c in cs), carry_rock_steps=sum(c.carry_rock_steps for c in cs),
                   blocked_by_stack=sum(c.blocked_by_stack for c in cs), climbs=sum(c.climbs for c in cs),
                   max_stack_height=m["max_stack_height"], stack3_placements=m["stack3_placements"],
                   stack3_by_creature=m["stack3_by_creature"],
                   end_stacks_h3plus=sum(1 for x in range(SIZE) for y in range(SIZE) if self.height((x, y)) >= 3),
                   sheltered_steps=sum(c.sheltered for c in cs),
                   raids=m["raids"], strikes=m["strikes"], strike_deaths=m["strike_deaths"],
                   food_stolen=m["food_stolen"], cracked_stolen=m["cracked_stolen"],
                   object_hits_on_raiders=m["object_hits_on_raiders"],
                   object_hits_on_raiders_by_creature=m["object_hits_on_raiders_by_creature"],
                   raiders_driven_off_by_objects=m["raiders_driven_off_by_objects"],
                   object_hits_on_creatures=m["object_hits_on_creatures"],
                   raid_creature_steps=m["raid_creature_steps"], raid_hidden_steps=m["raid_hidden_steps"],
                   raid_covered_steps=m["raid_covered_steps"],
                   raid_moves=rm, raid_toward=sum(c.raid_toward for c in cs), raid_away=sum(c.raid_away for c in cs),
                   imitations=stats["imitations"],
                   curiosity_mean=float(np.mean([c.curiosity for c in cs])),
                   tinker_mean=float(np.mean([c.tinker for c in cs])),
                   discoverers=sum(1 for c in cs if B.is_discoverer(c)))
        for i, nm in enumerate(["N", "E", "S", "W", "REST", "EAT", "LOOK"]):
            rec["act_" + nm] = int(sum(c.act_counts[i] for c in cs))
            rec["raidact_" + nm] = int(sum(c.raid_act_counts[i] for c in cs))
        self.records.append(rec)
        for c in cs:
            self.lineage.append(dict(seed=self.seed, arm=self.arm, gen=gen, cid=c.cid, alive=int(c.alive),
                                     death=("survived" if c.alive else (c.death or "unknown")), life_steps=c.life_steps,
                                     curiosity=round(float(c.curiosity), 5), tinker=round(float(c.tinker), 5),
                                     strikes_taken=c.strikes_taken, raid_steps=c.raid_steps, raid_covered=c.raid_covered,
                                     pickups=c.pickups, drops=c.drops, pushes=c.pushes, pick_rock=c.pick_rock,
                                     pick_stick=c.pick_stick, pick_nut=c.pick_nut, carry_rock_steps=c.carry_rock_steps,
                                     cracks_made=c.cracks_made, food_value=round(c.food_value, 3),
                                     blocked_by_stack=c.blocked_by_stack, climbs=c.climbs,
                                     raid_moves=c.raid_moves, raid_toward=c.raid_toward, raid_away=c.raid_away))
        return rec
