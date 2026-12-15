"""Test 33 - discovery world (draft, exploratory). Built on the Test 30b/31 stack copied unchanged into code/.

Primitives only: the 7 existing actions are given physical meanings, none labelled as a tool use.
  LOOK            hands: if not carrying and standing on a portable object (rock / stick / nut) -> PICK UP (carry 1).
                  if carrying and the tile is free of objects -> DROP the carried object on the current tile.
  move (N E S W)  into an empty tile -> walk. Into a tile holding a rock / stick / nut -> PUSH it one tile onward
                  (if that tile is free) and step into its place. Otherwise blocked.
  EAT             eat food on the current tile (ordinary food, or a nut that has been cracked open).
  REST            rest.
Hidden combination physics (never shown to creatures as rules):
  1 rock + nut    a rock that is dropped on or pushed onto an uncracked nut cracks it: the nut becomes edible food
                  (+NUT_GAIN battery, larger than ordinary food). Uncracked nuts cannot be eaten.
  2 stick pile    a tile holding >= 3 sticks is a windbreak: creatures on or next to it lose no battery in wind.
  3 nut on sticks (my choice, logged in DESIGN.md) an uncracked nut dropped on or pushed onto a tile holding >= 2
                  sticks cracks open the same way.
Natural events (low rate): rock slips downhill on a slope and may crack a nut; wind gusts may blow a loose stick
  one tile downwind and may pile sticks.
"""
import numpy as np
import living_loop_t17 as L
import t26_brains as NB
import t30b_family as T30
import t31_family as F   # reused unchanged for the shared-module imports (no leisure layer used)

EMPTY, FOOD, HEAT, COLD, HAZARD, WALL = range(6)
NUT, CRACKED = 8, 9
SIZE = L.SIZE
GROUP = 8
GEN_STEPS = 400

# world contents (interior 10x10)
N_FOOD, N_NUT, N_ROCK, N_STICK, N_HEAT, N_COLD, N_SLOPE = 10, 8, 6, 24, 2, 2, 12   # pilot 3: 24 sticks (pilot 2: 14)
FOOD_REGROW, NUT_REGROW = 20, 40
NUT_LOOKS_LIKE_FOOD = False
STEP_ONTO_BLOCKED = True   # pilot 2: see _physics_inner
OBJ_LOOK = WALL   # how loose rocks/sticks appear to the senses
NUT_GAIN = 0.68            # pilot 2: twice ordinary food (eat_gain 0.34)
PILE_WINDBREAK = 3
STICKS_CRACK = 2

# wind
WIND_EVERY, WIND_LEN, WIND_DRAIN = 50, 16, 0.03   # pilot 2: longer, stronger wind
WIND_COLD = 0.008          # pilot 3 tuned: temperature lost per unsheltered wind step (pilot 2: 0); applies in every wind
COLD_SEASON = True         # pilot 2: during wind, unsheltered creatures drift toward COLD_TARGET
COLD_TARGET = 0.0
# pilot 3: lean seasons and cold snaps
LEAN = True                # pilot 3: lean seasons on (False reproduces pilot 2)
LEAN_EVERY, LEAN_LEN = 100, 25     # pilot 3 tuned: last 25 of every 100 steps are lean
LEAN_FOOD_TILES = 10       # pilot 3 tuned: all ordinary food tiles stay edible in lean phases...
LEAN_FOOD_GAIN = 0.02      # pilot 3 tuned: ...but each gives only +0.02 (rich phase +0.34)
LEAN_NUT_REGROW = 10       # uncracked nuts regrow faster
N_NUT_P3 = 24              # pilot 3 tuned: uncracked nuts in the world (pilot 2: 8)
COLD_SNAP_EVERY = 1        # pilot 3: every Nth wind period is a cold snap
SHELTER_R = 4              # pilot 3 tuned: shelter radius (Manhattan) around a pile (pilot 2: 1)
SNAP_DRAIN = 0.0           # extra battery lost per unsheltered wind step (cold snap)            # pilot 2: temperature lost per unsheltered wind step

# natural events
P_ROCK_SLIP = 0.02        # per rock on a slope per step
P_STICK_BLOW = 0.08        # per loose stick per wind step

# observational learning
OBS_R = 3
WITNESS_WIN = 10           # battery gain must follow the event within this many steps
GAIN_MIN = 0.08            # battery gain that counts (eating)
P_IMITATE = 0.5
IMIT_LEN = 3

# curiosity trait (heritable, two parents, as the Test 32 learning rate)
CUR_LO, CUR_HI = 0.001, 0.30
CUR_MUT_SD = 0.10
CUR_CLIP = (0.0003, 1.0)
CURIO_K = 3.0              # intrinsic reward = curiosity * min(CURIO_K * forward-model error, 1)

# imitation bonus / copying
COPY_ALPHA = 0.75
COPY_SD_W = 0.05

CONDITIONS = {
    "full":          dict(natural=True,  obs=True,  curiosity=True),
    "no_natural":    dict(natural=False, obs=True,  curiosity=True),
    "no_obs":        dict(natural=True,  obs=False, curiosity=True),
    "curiosity_0":   dict(natural=True,  obs=True,  curiosity=False),
    "no_childhood":  dict(natural=True,  obs=True,  curiosity=True, childhood=False),
}
for _c in CONDITIONS.values():
    _c.setdefault("childhood", True)

# childhood (James's addition): for the first CHILDHOOD_FRAC of life, offspring stay near one genetic parent
CHILDHOOD_FRAC = 0.25
P_FOLLOW = 0.5             # chance per step that a child in childhood moves toward its parent when farther than 1
P_IMITATE_PARENT = 0.8     # imitation probability toward the parent during childhood
CHILD_OBS_R = 3
# copy then refine
P_MUTATE_SEQ = 0.3         # chance a copied sequence is mutated (one action replaced)
REFINE_WIN = 10
# tinkering trait (James's addition): per-creature heritable probability of mutating a copied sequence
TINK_LO, TINK_HI = 0.01, 0.60
TINK_MUT_SD = 0.10
TINK_CLIP = (0.001, 0.95)
TINK_CONTAGION = 0.05      # tinkering rises by this when a creature witnesses a successful refinement by another
TINK_LIFE_CAP = 0.30       # max rise above the inherited baseline within one life
           # steps after the copied sequence ends over which payoff (battery change) is measured


PARAMS = None

# ---- pilot 4: free-will childhood and two-parent brain inheritance (off = pilot 3 rules) ----
P4 = False                 # pilot 4 childhood: parent bias is a preference the child acts on by its own choice
BRAIN_TWO_PARENT = False   # pilot 4: brain inherited from the two genetic parents (know-how still learned, not inherited)
BRAIN_MIX_NOISE = 0.05
PF_LO, PF_HI = 0.30, 0.90  # heritable parent-following preference, gen 0 range
PF_MUT_SD = 0.08
PF_CLIP = (0.02, 0.98)
PL_LO, PL_HI = 0.40, 0.90  # heritable parent-learning preference, gen 0 range
PL_MUT_SD = 0.08
PL_CLIP = (0.05, 0.95)
P_COPY_OTHER_YOUNG = 0.5   # young creature's chance to copy a witnessed non-parent (adult or peer), fixed
NEAR = 2                   # "near" = Manhattan distance <= 2

# ---- pilot 5 (exploratory) ----
MANDATORY_CHILD = False    # (a) hard stay-near rule during childhood; copying stays the child's own choice
REMOVE_INVENTOR = False    # (b) remove the first witnessed purposeful discoverer half a generation later
REMOVE_DELAY = 200
TECH_TREE = False          # (c) second-level hidden combinations built on earlier ones
N_LEAF, N_SHARP, N_WATER = 6, 3, 3
CUP_DRINK, CUP_DRINKS = 0.15, 3


def max_seq_repeat(c):
    from collections import Counter
    sq = getattr(c, "crack_seqs", [])
    return max(Counter(sq).values()) if sq else 0


def repeat_seq(c):
    return max_seq_repeat(c) >= 2


def is_discoverer(c):
    """Pilot 2 definition: >= 3 cracks in a life, or the same action sequence ending in a crack at least twice."""
    return c.cracks_made >= 3 or repeat_seq(c)


def set_params(p):
    global PARAMS
    PARAMS = p


def draw_curiosity(seed, cid):
    r = np.random.default_rng([int(seed), 0, int(cid), 33033])
    return float(np.exp(r.uniform(np.log(CUR_LO), np.log(CUR_HI))))


def inherit_curiosity(seed, gen, cid, parents):
    r = np.random.default_rng([int(seed), int(gen), int(cid), 33034])
    logs = [np.log(p.curiosity) for p in parents]
    base = r.uniform(min(logs), max(logs))
    return float(np.clip(np.exp(base + r.normal(0, CUR_MUT_SD)), *CUR_CLIP))


def draw_tinker(seed, cid):
    r = np.random.default_rng([int(seed), 0, int(cid), 33036])
    return float(np.exp(r.uniform(np.log(TINK_LO), np.log(TINK_HI))))


def inherit_tinker(seed, gen, cid, parents):
    r = np.random.default_rng([int(seed), int(gen), int(cid), 33037])
    logs = [np.log(p.tinker_base) for p in parents]   # pilot 2 fix: only the inherited baseline passes genetically
    base = r.uniform(min(logs), max(logs))
    return float(np.clip(np.exp(base + r.normal(0, TINK_MUT_SD)), *TINK_CLIP))


def draw_neutral(seed, cid):
    r = np.random.default_rng([int(seed), 0, int(cid), 33038])
    return float(np.exp(r.uniform(np.log(TINK_LO), np.log(TINK_HI))))


def inherit_neutral(seed, gen, cid, parents):
    r = np.random.default_rng([int(seed), int(gen), int(cid), 33039])
    logs = [np.log(p.neutral) for p in parents]
    base = r.uniform(min(logs), max(logs))
    return float(np.clip(np.exp(base + r.normal(0, TINK_MUT_SD)), *TINK_CLIP))


def draw_pref(seed, cid, tag, lo, hi):
    r = np.random.default_rng([int(seed), 0, int(cid), tag])
    return float(r.uniform(lo, hi))


def inherit_pref(seed, gen, cid, parents, attr, tag, sd, clip):
    r = np.random.default_rng([int(seed), int(gen), int(cid), tag])
    vals = [getattr(p, attr) for p in parents]
    return float(np.clip(r.uniform(min(vals), max(vals)) + r.normal(0, sd), *clip))


def make_cls(condition):
    Base = T30.make_t30_cls(kind="B", params=PARAMS, pillars=T30.pillars_for_t30(condition),
                            condition=condition, probe="none")

    class T33Creature(Base):
        def __init__(self, dials, rng, *a, **k):
            super().__init__(dials, rng, *a, **k)
            self.cid = -1
            self.carry = None
            self.curiosity = 0.0
            self.curio_total = 0.0
            self._last_err = 0.0
            self.imit_queue = []
            self.imitations = 0
            self.acts = []            # own action history this life
            self.birth_w = None
            self.parent_cid = -1
            self.tinker = 0.0
            self.tinker_base = 0.0
            self.inspired_by = None
            self.childhood = False
            self.routines = []        # refined routines: [seq, payoff]
            self.refine_track = None
            self.refined_used = 0

        def policy(self, ctx):
            if self.imit_queue:
                return int(self.imit_queue.pop(0))
            return super().policy(ctx)

        def _reward(self, body, body2, moved_to=None):
            r = super()._reward(body, body2, moved_to)
            c = self.curiosity * min(CURIO_K * self._last_err, 1.0)
            r += c
            self.curio_total += c
            return r

        def learn(self, ctx, a, tiles, body, body2, companion):
            key = (NB.act_class(a), L.tile_at(tiles, self.x, self.y))
            dobs = np.array(body2) - np.array(body)
            self._last_err = float(np.mean((self.F[key] - dobs) ** 2)) * 100.0
            return super().learn(ctx, a, tiles, body, body2, companion)

    return T33Creature


class World:
    def __init__(self, seed, cond, arch="core_plus_three", gens=15, gen_steps=GEN_STEPS, group=GROUP):
        self.seed, self.cond, self.arch = seed, cond, arch
        self.cfg = CONDITIONS[cond]
        self.gens, self.gen_steps, self.group = gens, gen_steps, group
        self.rng = np.random.default_rng(seed)
        self.cls = make_cls(arch)
        self.creatures = []
        self.everyone = []
        self.records, self.lineage, self.events = [], [], []
        self.cascade_log = []

    # ------------------------------------------------------------- world building
    def make_world(self, rng):
        tiles = np.full((SIZE, SIZE), EMPTY, int)
        tiles[0, :] = tiles[-1, :] = tiles[:, 0] = tiles[:, -1] = WALL
        interior = [(x, y) for x in range(1, SIZE - 1) for y in range(1, SIZE - 1)]
        rng.shuffle(interior)
        i = 0
        objs = {}
        nuts = set()
        slopes = set()
        for _ in range(N_HEAT):
            x, y = interior[i]; i += 1; tiles[y, x] = HEAT
        for _ in range(N_COLD):
            x, y = interior[i]; i += 1; tiles[y, x] = COLD
        food = set()
        for _ in range(N_FOOD):
            food.add(interior[i]); i += 1
        for _ in range(N_NUT_P3 if N_NUT_P3 else N_NUT):   # pilot 3: more nuts
            nuts.add(interior[i]); i += 1
        for _ in range(N_ROCK):
            objs[interior[i]] = ["rock"]; i += 1
        for _ in range(N_STICK):
            objs[interior[i]] = ["stick"]; i += 1
        for _ in range(N_SLOPE):
            slopes.add(interior[i]); i += 1
        self.water = set()
        if TECH_TREE:
            for _ in range(N_LEAF):
                objs[interior[i]] = ["leaf"]; i += 1
            for _ in range(N_SHARP):
                objs[interior[i]] = ["sharp"]; i += 1
            for _ in range(N_WATER):
                self.water.add(interior[i]); i += 1
        starts = interior[i:i + self.group]
        # natural demonstrations need rocks that sit on slopes with a nut just downhill: seed up to 2 such pairs
        placed = 0
        for sp in sorted(slopes):
            if placed >= 2:
                break
            below = (sp[0], sp[1] + 1)
            if below[1] >= SIZE - 1 or below in objs or below in food or tiles[below[1], below[0]] != EMPTY:
                continue
            rocks = [p for p, l in objs.items() if l == ["rock"] and p not in slopes]
            if not rocks or not nuts:
                continue
            if sp in objs or sp in nuts or sp in food:
                continue
            del objs[rocks[0]]
            objs[sp] = ["rock"]
            nuts.discard(below) if below in nuts else nuts.remove(sorted(nuts)[0])
            nuts.add(below)
            placed += 1
        return tiles, objs, nuts, food, slopes, starts

    def view(self):
        """What the senses see: rocks and sticks look like walls when they lie on a tile the creature is not
        standing on (solid things), but a creature may stand on them; nuts and cracked nuts look like food."""

        v = self.tiles.copy()
        standing = {(c.x, c.y) for c in self.everyone if c.alive}
        for (x, y), lst in self.objs.items():
            if lst and (x, y) not in standing:
                v[y, x] = OBJ_LOOK
        for (x, y) in self.nuts:
            v[y, x] = HAZARD if not NUT_LOOKS_LIKE_FOOD else FOOD   # uncracked nuts: distinct, inedible
        for (x, y) in self.cracked:
            v[y, x] = FOOD
        for (x, y) in self.food:
            if not (self.lean_now and (x, y) in self.lean_hidden):
                v[y, x] = FOOD
        return v

    # ------------------------------------------------------------- creatures
    def _new(self, cid, rng):
        c = self.cls(T30.BASE_DIALS, rng)
        c.cid = cid
        return c

    def _gestate(self, c):
        wt, ws, wc = L.make_world("womb", c.rng)
        comp = wc
        c.reset_body(ws, "womb")
        for _ in range(L.GESTATION_STEPS):
            if not c.alive:
                break
            comp = L.move_companion(wc, comp, wt, rng=c.rng)
            c.step(wt, comp)
        c.leave_womb()

    def _found(self):
        for i in range(self.group):
            c = self._new(i, np.random.default_rng([self.seed, 0, i]))
            self._gestate(c)
            c.birth_w = c.w.copy()
            c.curiosity = draw_curiosity(self.seed, i) if self.cfg["curiosity"] else 0.0
            c.tinker = draw_tinker(self.seed, i)
            c.tinker_base = c.tinker
            c.neutral = draw_neutral(self.seed, i)
            c.p_follow_par = draw_pref(self.seed, i, 33041, PF_LO, PF_HI)
            c.p_learn_par = draw_pref(self.seed, i, 33042, PL_LO, PL_HI)
            self.everyone.append(c)
        self.prev_adults = None

    def _transmit(self, gen):
        old = self.everyone
        fit = np.array([c.food_value + 0.01 for c in old], float)   # food energy gained during life
        order = np.argsort(-fit, kind="stable")
        top = list(order[:2])
        gp_rng = np.random.default_rng([self.seed, gen, 33035])
        new = []
        for i in range(self.group):
            c = self._new(i, np.random.default_rng([self.seed, gen, i, 7]))
            self._gestate(c)
            p1 = old[int(gp_rng.choice(len(old), p=fit / fit.sum()))]
            q = fit.copy(); q[p1.cid] = 0.0
            if q.sum() <= 0:
                q = fit
            p2 = old[int(gp_rng.choice(len(old), p=q / q.sum()))]
            if BRAIN_TWO_PARENT:
                # pilot 4: brain from the two genetic parents (their inherited birth brains);
                # routines learned during life are not passed on
                mid = 0.5 * (p1.birth_w + p2.birth_w)
                c.w = PARAMS + COPY_ALPHA * (mid - PARAMS) + self.rng.normal(0, BRAIN_MIX_NOISE, mid.shape)
            else:
                src = old[int(self.rng.choice(top))]
                c.w = PARAMS + COPY_ALPHA * (src.w - PARAMS) + self.rng.normal(0, COPY_SD_W, src.w.shape)
            c.birth_w = c.w.copy()
            c.p_follow_par = inherit_pref(self.seed, gen, i, [p1, p2], "p_follow_par", 33041, PF_MUT_SD, PF_CLIP)
            c.p_learn_par = inherit_pref(self.seed, gen, i, [p1, p2], "p_learn_par", 33042, PL_MUT_SD, PL_CLIP)
            if self.cfg["curiosity"]:
                c.curiosity = inherit_curiosity(self.seed, gen, i, [p1, p2])
            c.parent_cid = p1.cid
            c.parent2_cid = p2.cid
            c.tinker = inherit_tinker(self.seed, gen, i, [p1, p2])
            c.tinker_base = c.tinker
            c.neutral = inherit_neutral(self.seed, gen, i, [p1, p2])
            new.append(c)
        if self.cfg["childhood"] and self.prev_adults is not None:
            pass
        self.prev_adults = [self._clone_adult(o) for o in old]
        self.everyone = new

    def _clone_adult(self, o):
        """A parent kept alive through the offspring's childhood: same brain, fresh body."""
        a = self._new(o.cid, np.random.default_rng([self.seed, 999, o.cid]))
        a.w = o.w.copy()
        a.curiosity = 0.0
        a.is_parent = True
        a.routines = list(getattr(o, "routines", []))   # pilot 4: adults keep the routines they learned in life
        return a

    # ------------------------------------------------------------- physics helpers
    def objs_at(self, p):
        return self.objs.get(p, [])

    def free_for_object(self, p):
        x, y = p
        if not (1 <= x < SIZE - 1 and 1 <= y < SIZE - 1):
            return False
        if self.objs_at(p):
            return False
        if p in self.nuts or p in self.cracked or p in self.food:
            return False
        if any(c.alive and (c.x, c.y) == p for c in self.everyone):
            return False
        return True

    def crack(self, p, cause, t, actor=None, combo="rock_nut"):
        self.nuts.discard(p)
        self.cracked.add(p)
        self.cracks.append(dict(t=t, pos=p, cause=cause, actor=actor, combo=combo))

    def drop_or_land(self, obj, p, cause, t, actor=None, came_from=None):
        """Place obj at p and apply hidden combinations."""
        if obj == "rock" and p in self.nuts:
            self.crack(p, cause, t, actor, "rock_nut")
            # rock ends on the cracked nut's tile
        if obj == "nut":
            if sum(1 for o in self.objs_at(p) if o == "stick") >= STICKS_CRACK:
                self.objs.setdefault(p, []).append("nut")
                self.crack(p, cause, t, actor, "nut_sticks")
                self.objs[p].remove("nut")
                return
            self.nuts.add(p)
            return
        if TECH_TREE:
            if obj == "shell" and p in getattr(self, "water", set()):
                self.cups[p] = CUP_DRINKS
                self.inventions.append(dict(t=t, kind="cup", actor=actor, cause=cause))
                return
            if (obj == "stick" and "sharp" in self.objs_at(p)) or (obj == "sharp" and "stick" in self.objs_at(p)):
                self.objs.setdefault(p, []).append(obj)
                self.objs[p].append("cracker")
                self.inventions.append(dict(t=t, kind="better_cracker", actor=actor, cause=cause))
                return
            if obj == "nut" and "cracker" in self.objs_at(p):
                self.objs.setdefault(p, []).append("nut")
                self.crack(p, cause, t, actor, "nut_cracker")
                self.objs[p].remove("nut")
                return
            if obj == "leaf" and sum(1 for o in self.objs_at(p) if o == "stick") >= PILE_WINDBREAK:
                self.objs.setdefault(p, []).append("leaf")
                self.inventions.append(dict(t=t, kind="roofed_shelter", actor=actor, cause=cause))
                return
        self.objs.setdefault(p, []).append(obj)
        if obj == "stick" and sum(1 for o in self.objs[p] if o == "stick") >= PILE_WINDBREAK:
            self.piles.append(dict(t=t, pos=p, cause=cause, actor=actor))

    def _pair_ok(self, carry, p):
        here = self.objs_at(p)
        if carry == "shell" and p in getattr(self, "water", set()):
            return True
        if carry == "stick" and "sharp" in here:
            return True
        if carry == "sharp" and "stick" in here:
            return True
        if carry == "leaf" and sum(1 for o in here if o == "stick") >= PILE_WINDBREAK:
            return True
        if carry == "nut" and "cracker" in here:
            return True
        return False

    def remove_obj(self, p, obj):
        self.objs[p].remove(obj)
        if not self.objs[p]:
            del self.objs[p]

    # ------------------------------------------------------------- generation
    def run_generation(self, gen):
        rng = np.random.default_rng([self.seed, gen, 123])
        self.tiles, self.objs, self.nuts, self.food, self.slopes, starts = self.make_world(rng)
        self.lean_now = False
        self.lean_hidden = set()
        self.n_nut = N_NUT_P3 if N_NUT_P3 else N_NUT
        self.cracked = set()
        self.cups = {}          # tile -> drinks left
        self.inventions = []    # dict(t, kind, actor, cause)
        self.inventor = None    # (cid, gen) of first witnessed purposeful discoverer
        self.remove_at = None
        self.removed = None
        # pilot 5b: a removal due after the end of a generation carries into the next one (the inventor returns as a parent)
        pend = getattr(self, "pending_removal", None)
        self.pending_removal = None
        if REMOVE_INVENTOR and pend is not None:
            pc = [o for o in (self.prev_adults or []) if o.cid == pend[0]]
            if pc:
                self.inventor = pc[0]
                self.remove_at = pend[1]
                self.carried_removal = True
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
            if not (P4 and getattr(c, "is_parent", False)):
                c.routines = []          # pilot 4: returning adults keep the routines they learned
            c.refine_track = None
            c.wind_hits = 0
            c.sheltered = 0
            c.lean_food_val = c.lean_crack_val = c.rich_food_val = c.rich_crack_val = 0.0
            c.lean_eats_cracked = 0
        for c, s in zip(kids, starts):
            c.reset_body(s, "life")
            c.carry = None
            c.imit_queue = []
            c.acts = []
            c.routines = []
            c.refine_track = None
            c.refined_used = 0
            c.follow_steps = 0
            c.food_value = 0.0
            c.eats_food = c.eats_cracked = 0
            c.pickups = c.drops = c.pushes = 0
            c.cracks_made = 0
            c.crack_seqs = []
            c.piles_made = 0
            c.imitations = 0
            c.wind_hits = 0
            c.sheltered = 0
            c.lean_food_val = c.lean_crack_val = c.rich_food_val = c.rich_crack_val = 0.0
            c.lean_eats_cracked = 0
        for c in kids:
            c.ch_steps = c.ch_near_par = c.ch_near_adult = c.ch_near_peer = 0
            c.ch_choice_parent = c.ch_choice_other = c.ch_choice_own = 0
            c.ch_copy_parent = c.ch_copy_other_adult = c.ch_copy_peer = c.ch_copy_nature = 0
            c.adult_steps = c.adult_near_par = 0
        self.cracks, self.piles = [], []
        self.refine_events, self.cascade = [], []
        pending = []       # witnessed events: dict(t, pos, actor, seq, cause)
        stats = dict(natural_cracks=0, creature_cracks=0, natural_piles=0, creature_piles=0,
                     witnessed_events=0, imitations=0, imit_after_natural=0, disc_after_witness=0,
                     mutated_copies=0, imit_from_parent=0)
        wind_dir = None
        self.t_now = 0
        self._parents_gone = False
        self.kids = kids
        for t in range(self.gen_steps):
            self.t_now = t
            if not any(c.alive for c in kids):
                break
            in_wind = (t % WIND_EVERY) >= WIND_EVERY - WIND_LEN
            self.in_wind_now = in_wind
            self.cold_now = in_wind and ((t // WIND_EVERY) % COLD_SNAP_EVERY == COLD_SNAP_EVERY - 1)
            if in_wind and (t % WIND_EVERY) == WIND_EVERY - WIND_LEN:
                wind_dir = L.DIRS[int(rng.integers(0, 4))]
            # regrowth
            if t > 0 and t % FOOD_REGROW == 0 and len(self.food) < N_FOOD:
                self._spawn(rng, self.food)
            lean = LEAN and (t % LEAN_EVERY) >= LEAN_EVERY - LEAN_LEN
            if lean != self.lean_now:
                self.lean_now = lean
                self._set_lean(lean, rng)
            if lean and t % LEAN_NUT_REGROW == 0 and len(self.nuts) + len(self.cracked) < self.n_nut:
                self._spawn(rng, self.nuts)
            if t > 0 and t % NUT_REGROW == 0 and len(self.nuts) + len(self.cracked) < (N_NUT_P3 if N_NUT_P3 else N_NUT):
                self._spawn(rng, self.nuts)
            # natural events
            if self.cfg["natural"]:
                self._natural(rng, t, in_wind, wind_dir, pending, stats)
            # parents leave when childhood ends
            childhood_now = bool(parents) and t < int(CHILDHOOD_FRAC * self.gen_steps)
            if parents and not childhood_now and not self._parents_gone:
                for pc in parents:
                    pc.alive = False
                self._parents_gone = True
            # creatures act
            for j in rng.permutation(len(cs)):
                c = cs[j]
                if not c.alive:
                    continue
                c.childhood = childhood_now and not getattr(c, "is_parent", False)
                self._creature_step(c, t, pending, stats, kids)
            # wind drain
            if in_wind:
                for c in cs:
                    if not c.alive:
                        continue
                    if self._sheltered((c.x, c.y)):
                        c.sheltered += 1
                    else:
                        c.battery = float(max(0.0, c.battery - WIND_DRAIN - (SNAP_DRAIN if getattr(self, "cold_now", False) else 0.0)))
                        if WIND_COLD > 0:
                            c.temp = float(max(0.0, c.temp - WIND_COLD))   # pilot 2: cold wind chills the unsheltered
                        c.wind_hits += 1
                        c.check_alive()
            if REMOVE_INVENTOR and self.remove_at is not None and self.removed is None and t >= self.remove_at:
                inv = self.inventor
                self.removed = dict(cid=inv.cid, t=t, alive_before=bool(inv.alive), carried=int(getattr(self, "carried_removal", False)))
                self.carried_removal = False
                if inv.alive:
                    inv.alive = False
                    inv.death = "removed"
            # observational learning: resolve witnessed events
            self._resolve_witness(t, pending, stats, final=False)
        self._resolve_witness(self.gen_steps + WITNESS_WIN, pending, stats, final=True)
        if REMOVE_INVENTOR and self.remove_at is not None and self.removed is None and self.inventor is not None:
            self.pending_removal = (self.inventor.cid, self.remove_at - self.gen_steps)
        self.everyone = kids
        return self._summarize(gen, stats)

    def _parent_starts(self, starts):
        occ = set(starts)
        out = []
        for s in starts:
            cand = [(s[0] + dx, s[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
            spot = s
            for q in cand:
                if 1 <= q[0] < SIZE - 1 and 1 <= q[1] < SIZE - 1 and q not in occ and not self.objs_at(q):
                    spot = q; break
            occ.add(spot); out.append(spot)
        return out

    def _spawn(self, rng, target):
        occ = set(self.objs) | self.nuts | self.cracked | self.food | {(c.x, c.y) for c in self.everyone}
        empties = [(x, y) for y in range(1, SIZE - 1) for x in range(1, SIZE - 1)
                   if (x, y) not in occ and self.tiles[y, x] == EMPTY]
        if empties:
            target.add(empties[int(rng.integers(0, len(empties)))])

    def _set_lean(self, lean, rng):
        if lean:
            fl = sorted(self.food)
            keep = set(fl[i] for i in rng.choice(len(fl), size=min(LEAN_FOOD_TILES, len(fl)), replace=False)) if fl else set()
            self.lean_hidden = set(fl) - keep
        else:
            self.lean_hidden = set()

    def _parents_of(self, c):
        ids = {getattr(c, "parent_cid", -1), getattr(c, "parent2_cid", -2)}
        return [pc for pc in (self.prev_adults or []) if pc.alive and pc.cid in ids]

    @staticmethod
    def _dist(a, b):
        return abs(a.x - b.x) + abs(a.y - b.y)

    def _step_toward(self, c, o):
        dx, dy = o.x - c.x, o.y - c.y
        if abs(dx) >= abs(dy):
            return 1 if dx > 0 else 3
        return 2 if dy > 0 else 0

    def _child_choice(self, c):
        """Pilot 4: a young creature picks among options with its own preferences. Nothing is forced."""
        c._chosen_action = None
        allp = self._parents_of(c)
        pars = [p for p in allp if self._dist(p, c) > 1]
        others = [o for o in self.everyone if o is not c and o.alive and o not in allp and self._dist(o, c) > 1]
        pf = c.p_follow_par
        opts, wts = ["own"], [1.0 - pf]
        if pars:
            opts.append("parent"); wts.append(pf)
        if others:
            opts.append("other"); wts.append(0.5 * (1.0 - pf) if pars else 0.5)
        wts = np.array(wts, float); wts = wts / wts.sum()
        pick = opts[int(c.rng.choice(len(opts), p=wts))]
        if pick == "parent":
            tgt = min(pars, key=lambda p: self._dist(p, c))
            c._chosen_action = self._step_toward(c, tgt); c.ch_choice_parent += 1; c.follow_steps += 1
        elif pick == "other":
            tgt = min(others, key=lambda o: self._dist(o, c))
            c._chosen_action = self._step_toward(c, tgt); c.ch_choice_other += 1
        else:
            c.ch_choice_own += 1

    def _proximity(self, c):
        pars = self._parents_of(c)
        if not pars and not self.prev_adults:
            return
        near_par = any(self._dist(p, c) <= NEAR for p in pars)
        if getattr(c, "childhood", False):
            c.ch_steps += 1
            c.ch_near_par += int(near_par)
            adults = [o for o in self.everyone if getattr(o, "is_parent", False) and o.alive and o not in pars]
            peers = [o for o in self.kids if o is not c and o.alive]
            c.ch_near_adult += int(any(self._dist(o, c) <= NEAR for o in adults))
            c.ch_near_peer += int(any(self._dist(o, c) <= NEAR for o in peers))
        elif pars:
            c.adult_steps += 1
            c.adult_near_par += int(near_par)

    def _sheltered(self, p):
        for (x, y), lst in self.objs.items():
            if sum(1 for o in lst if o == "stick") >= PILE_WINDBREAK and abs(x - p[0]) + abs(y - p[1]) <= SHELTER_R:
                return True
        return False

    def _natural(self, rng, t, in_wind, wind_dir, pending, stats):
        for p, lst in list(self.objs.items()):
            if "rock" in lst and p in self.slopes and rng.random() < P_ROCK_SLIP:
                q = (p[0], p[1] + 1)   # downhill = south
                if 1 <= q[1] < SIZE - 1 and (self.free_for_object(q) or (q in self.nuts and not self.objs_at(q)
                                                                        and not any(o.alive and (o.x, o.y) == q for o in self.everyone))):
                    self.remove_obj(p, "rock")
                    before = len(self.cracks)
                    self.drop_or_land("rock", q, "nature", t)
                    pending.append(dict(t=t, pos=q, actor=None, seq=[2], cause="nature", kind="rock_move"))
                    stats["witnessed_events"] += 1
                    if len(self.cracks) > before:
                        stats["natural_cracks"] += 1
        if in_wind:
            for p, lst in list(self.objs.items()):
                if lst == ["stick"] and rng.random() < P_STICK_BLOW:
                    q = (p[0] + int(wind_dir[0]), p[1] + int(wind_dir[1]))
                    if not (1 <= q[0] < SIZE - 1 and 1 <= q[1] < SIZE - 1):
                        continue
                    if q in self.nuts or q in self.cracked or q in self.food or any(o != "stick" for o in self.objs_at(q)):
                        continue
                    if any(c.alive and (c.x, c.y) == q for c in self.everyone):
                        continue
                    before = len(self.piles)
                    self.remove_obj(p, "stick")
                    self.drop_or_land("stick", q, "nature", t)
                    d = [tuple(d_) for d_ in L.DIRS].index(tuple(int(v) for v in wind_dir))
                    pending.append(dict(t=t, pos=q, actor=None, seq=[d], cause="nature", kind="stick_move"))
                    if len(self.piles) > before:
                        stats["natural_piles"] += 1

    def _creature_step(self, c, t, pending, stats, kids=None):
        v = self.view()
        comp = None
        best = 1e9
        for o in self.everyone:
            if o is not c and o.alive:
                dd = abs(o.x - c.x) + abs(o.y - c.y)
                if dd < best:
                    best, comp = dd, (o.x, o.y)
        # run the brain's decision and learning, but do physics ourselves
        c.write_map(v)
        body = c.read()
        c.feel_now(v, body)
        ctx = c.context(v, body, c.food_target(v))
        # refined routine replay (copy then refine): reuse own best kept routine occasionally
        if not c.imit_queue and c.routines and (P4 or not getattr(c, "is_parent", False)) and c.rng.random() < 0.02:
            best = max(c.routines, key=lambda r_: r_[1])
            if best[1] > 0:
                c.imit_queue = list(best[0]); c.refined_used += 1
        imitating = bool(c.imit_queue)
        a = int(c.policy(ctx))
        # pilot 5a: hard stay-near rule during childhood (movement only; copying stays the child's choice)
        if MANDATORY_CHILD and getattr(c, "childhood", False) and not imitating and a in L.MOVE_ACTS:
            pars = [q for q in self._parents_of(c)]
            if pars:
                tgt = min(pars, key=lambda q: self._dist(q, c))
                if self._dist(tgt, c) > NEAR:
                    a = self._step_toward(c, tgt); c.follow_steps += 1
        # pilot 4: the child itself chooses whether to head toward a parent, another creature, or follow its own policy
        elif P4 and getattr(c, "childhood", False) and not imitating and a in L.MOVE_ACTS:
            self._child_choice(c)
            a = c._chosen_action if c._chosen_action is not None else a
        # childhood (pilot 3 and earlier): follow the genetic parent when farther than 1 tile
        elif (not P4) and getattr(c, "childhood", False) and not imitating and a in L.MOVE_ACTS:
            par = self._parent_of(c)
            if par is not None and par.alive and abs(par.x - c.x) + abs(par.y - c.y) > 1 and c.rng.random() < P_FOLLOW:
                dx, dy = par.x - c.x, par.y - c.y
                if abs(dx) >= abs(dy):
                    a = 1 if dx > 0 else 3
                else:
                    a = 2 if dy > 0 else 0
                c.follow_steps += 1
        c.acts.append(a)
        if not getattr(c, "is_parent", False):
            self._proximity(c)
        if imitating and c.refine_track is not None:
            c.refine_track["left"] -= 1
        pos0 = (c.x, c.y)
        bat0 = c.battery
        ev = self._physics(c, a, t, pending, stats)
        c.check_alive()
        body2 = c.read()
        # learning as in NewBrain.step (loop on)
        key = (NB.act_class(a), L.tile_at(v, c.x, c.y))
        dobs = np.array(body2) - np.array(body)
        c.F[key] += 0.15 * (dobs - c.F[key])
        item = c.learn(ctx, a, v, body, body2, comp)
        # credit food energy
        c.buf.append((key, dobs, item))
        self._refine_update(c)
        if len(c.buf) > L.EPISODE_CAP:
            c.buf.pop(0)
        c.sleep_check()
        c.steps += 1
        c.life_steps += 1
        c.trace.battery.append(c.battery)
        if c.battery - bat0 >= GAIN_MIN:
            self.gains.append((t, c.cid, (c.x, c.y)))

    def _physics(self, c, a, t, pending, stats):
        ev = self._physics_inner(c, a, t, pending, stats)
        self._soak(c)
        return ev

    def _physics_inner(self, c, a, t, pending, stats):
        p = (c.x, c.y)
        if a in L.MOVE_ACTS:
            dx, dy = L.DIRS[a]
            q = (c.x + int(dx), c.y + int(dy))
            c.battery -= c.move_drain
            c.temp += 0.008
            if not (1 <= q[0] < SIZE - 1 and 1 <= q[1] < SIZE - 1):
                return ""
            here_objs = [o for o in self.objs_at(q)]
            nut_there = q in self.nuts
            if here_objs or nut_there:
                # push the object onward
                r = (q[0] + int(dx), q[1] + int(dy))
                if nut_there and not here_objs:
                    obj = "nut"
                else:
                    obj = here_objs[0]
                can = 1 <= r[0] < SIZE - 1 and 1 <= r[1] < SIZE - 1
                if obj == "stick":
                    dest_ok = can and r not in self.nuts and r not in self.food and r not in self.cracked and \
                        all(o == "stick" for o in self.objs_at(r)) and not any(o.alive and (o.x, o.y) == r for o in self.everyone)
                    if TECH_TREE and can and not dest_ok and "sharp" in self.objs_at(r) \
                            and not any(o.alive and (o.x, o.y) == r for o in self.everyone):
                        dest_ok = True      # pilot 5: a stick can be pushed onto a sharp stone
                elif obj == "nut":
                    dest_ok = can and (self.free_for_object(r) or (all(o == "stick" for o in self.objs_at(r)) and bool(self.objs_at(r))
                                       and r not in self.nuts and not any(o.alive and (o.x, o.y) == r for o in self.everyone)))
                    if TECH_TREE and can and not dest_ok and "cracker" in self.objs_at(r) \
                            and not any(o.alive and (o.x, o.y) == r for o in self.everyone):
                        dest_ok = True      # pilot 5: a nut can be pushed onto a better cracker
                else:  # rock (and, in pilot 5, leaf, sharp stone, shell, cracker)
                    dest_ok = can and (self.free_for_object(r) or (r in self.nuts and not self.objs_at(r)))
                    if TECH_TREE and can and not dest_ok and not any(o.alive and (o.x, o.y) == r for o in self.everyone):
                        if obj == "shell" and r in self.water:
                            dest_ok = True  # pilot 5: a shell can be pushed onto water
                        elif obj == "sharp" and "stick" in self.objs_at(r) and r not in self.nuts:
                            dest_ok = True  # pilot 5: a sharp stone can be pushed onto a stick
                        elif obj == "leaf" and sum(1 for o in self.objs_at(r) if o == "stick") >= PILE_WINDBREAK:
                            dest_ok = True  # pilot 5: a leaf can be pushed onto a windbreak pile
                if not dest_ok:
                    if STEP_ONTO_BLOCKED:
                        c.x, c.y = q      # pilot 2: object that cannot be pushed is stepped over (stood on), not a wall
                    return ""
                if obj == "nut":
                    self.nuts.discard(q)
                else:
                    self.remove_obj(q, obj)
                before_c, before_p = len(self.cracks), len(self.piles)
                self.drop_or_land(obj, r, "creature", t, c.cid)
                c.x, c.y = q
                c.pushes += 1
                pending.append(dict(t=t, pos=r, actor=c.cid, seq=c.acts[-IMIT_LEN:], cause="creature", kind=obj + "_move", actor_parent=getattr(c, "is_parent", False)))
                self._count_creature_combo(c, before_c, before_p, stats, t)
                return "push"
            c.x, c.y = q          # objects are pushed above; otherwise step onto the tile (objects can be stood on)
            return ""
        if a == 6:   # LOOK = hands
            c.battery -= 0.010
            if c.carry is None:
                # pick up: the object on the current tile, else the nearest object on an adjacent tile
                spot = None
                if self.objs_at(p) or p in self.nuts:
                    spot = p
                else:
                    for dx, dy in L.DIRS:
                        q = (p[0] + int(dx), p[1] + int(dy))
                        if 1 <= q[0] < SIZE - 1 and 1 <= q[1] < SIZE - 1 and (self.objs_at(q) or q in self.nuts)                                 and not any(o.alive and (o.x, o.y) == q for o in self.everyone):
                            spot = q
                            break
                if spot is None:
                    return ""
                if self.objs_at(spot):
                    obj = self.objs_at(spot)[0]
                    self.remove_obj(spot, obj)
                else:
                    self.nuts.discard(spot)
                    obj = "nut"
                c.carry = obj
                c.pickups += 1
                return "pickup"
            # drop
            if self.objs_at(p) and not (c.carry == "stick" and all(o == "stick" for o in self.objs_at(p))) \
                    and not (TECH_TREE and self._pair_ok(c.carry, p)):
                return ""
            if p in self.food or p in self.cracked:
                return ""
            if p in self.nuts and c.carry != "rock":
                return ""
            obj = c.carry
            c.carry = None
            c.drops += 1
            before_c, before_p = len(self.cracks), len(self.piles)
            self.drop_or_land(obj, p, "creature", t, c.cid)
            pending.append(dict(t=t, pos=p, actor=c.cid, seq=c.acts[-IMIT_LEN:], cause="creature", kind=obj + "_drop", actor_parent=getattr(c, "is_parent", False)))
            self._count_creature_combo(c, before_c, before_p, stats, t)
            return "drop"
        if a == 5:   # EAT
            c.battery -= 0.010
            if p in self.food and not (self.lean_now and p in self.lean_hidden):
                g = LEAN_FOOD_GAIN if self.lean_now else c.eat_gain
                c.battery = min(1.0, c.battery + g)
                c.eats_food += 1
                c.food_value += g
                if self.lean_now:
                    c.lean_food_val += g
                else:
                    c.rich_food_val += g
                return "eat"
            if p in self.cracked:
                c.battery = min(1.0, c.battery + NUT_GAIN)
                self.cracked.discard(p)
                c.eats_cracked += 1
                c.food_value += NUT_GAIN
                if self.lean_now:
                    c.lean_crack_val += NUT_GAIN; c.lean_eats_cracked += 1
                else:
                    c.rich_crack_val += NUT_GAIN
                if TECH_TREE:
                    self.objs.setdefault(p, []).append("shell")
                return "eat_cracked"
            if TECH_TREE and p in self.cups and self.cups[p] > 0:
                c.battery = min(1.0, c.battery + CUP_DRINK)
                c.food_value += CUP_DRINK
                self.cups[p] -= 1
                c.cup_drinks = getattr(c, "cup_drinks", 0) + 1
                return "drink"
            return ""
        if a == 4:   # REST
            c.battery -= 0.007
            c.temp += (0.5 - c.temp) * 0.25
        self._soak(c)
        return ""

    def _soak(self, c):
        here = int(self.tiles[c.y, c.x])
        if here == HEAT:
            c.temp += 0.045
        elif here == COLD:
            c.temp -= 0.045
        else:
            if COLD_SEASON and getattr(self, "cold_now", False) and not self._sheltered((c.x, c.y)):
                c.temp += (COLD_TARGET - c.temp) * 0.08    # pilot 2: cold season, unsheltered drift toward cold
            else:
                c.temp += (0.5 - c.temp) * 0.08
        c.damage = max(0.0, c.damage - 0.004)
        c.battery = float(np.clip(c.battery, 0, 1))
        c.temp = float(np.clip(c.temp, 0, 1))

    def _count_creature_combo(self, c, before_c, before_p, stats, t):
        new_c = self.cracks[before_c:]
        for k in new_c:
            stats["creature_cracks"] += 1
            c.cracks_made += 1
            c.crack_seqs.append(tuple(c.acts[-IMIT_LEN:]))
            if self._recent_witness(c, t):
                stats["disc_after_witness"] += 1
            if REMOVE_INVENTOR and self.inventor is None and is_discoverer(c) and not getattr(c, "is_parent", False):
                seen = any(o is not c and o.alive and abs(o.x - k["pos"][0]) + abs(o.y - k["pos"][1]) <= OBS_R for o in self.kids)
                if seen:
                    self.inventor = c
                    self.inventor_t = t
                    self.remove_at = t + REMOVE_DELAY
                    c.witnessed_inventor = True
        for k in self.piles[before_p:]:
            stats["creature_piles"] += 1
            c.piles_made += 1

    def _parent_of(self, c):
        for pc in (self.prev_adults or []):
            if pc.cid == c.parent_cid:
                return pc
        return None

    def _refine_update(self, c):
        rt = c.refine_track
        if rt is None:
            return
        if rt["left"] <= 0:
            rt["after"] -= 1
            if rt["after"] <= 0 or not c.alive:
                payoff = (c.battery - rt["b0"]) if c.alive else -1.0
                seq = rt["seq"]
                if not c.routines or payoff > max(r_[1] for r_ in c.routines):
                    c.routines.append([list(seq), payoff])
                    c.routines = sorted(c.routines, key=lambda r_: -r_[1])[:3]
                if rt.get("mutated") and payoff > 0 and c.alive:
                    self._contagion(c, payoff)
                c.refine_track = None

    def _contagion(self, c, payoff):
        """A successful refinement by c is witnessed by nearby creatures; their tinkering rises a little (capped)."""
        self.refine_events.append(dict(t=self.t_now, who=c.cid, payoff=round(float(payoff), 3)))
        for o in self.kids:
            if o is c or not o.alive:
                continue
            if abs(o.x - c.x) + abs(o.y - c.y) <= OBS_R:
                before = o.tinker
                o.tinker = min(o.tinker + TINK_CONTAGION, o.tinker_base + TINK_LIFE_CAP, TINK_CLIP[1])
                if o.tinker > before:
                    self.cascade.append(dict(t=self.t_now, source=c.cid, target=o.cid,
                                             before=round(before, 4), after=round(o.tinker, 4)))

    def _recent_witness(self, c, t):
        return any(t - tw <= 30 for tw in getattr(c, "witness_times", []))

    def _resolve_witness(self, t, pending, stats, final):
        keep = []
        for e in pending:
            if t < e["t"] + WITNESS_WIN and not final:
                keep.append(e); continue
            gains = [g for g in self.gains if e["t"] <= g[0] <= e["t"] + WITNESS_WIN
                     and abs(g[2][0] - e["pos"][0]) + abs(g[2][1] - e["pos"][1]) <= 1]
            if not gains or not self.cfg["obs"]:
                continue
            for o in self.kids:
                if not o.alive or (o.cid == e["actor"] and not e.get("actor_parent")):
                    continue
                if abs(o.x - e["pos"][0]) + abs(o.y - e["pos"][1]) <= OBS_R:
                    o.witness_times = getattr(o, "witness_times", []) + [t]
                    from_parent = bool(e.get("actor_parent")) and e["actor"] == o.parent_cid
                    p_im = P_IMITATE_PARENT if (getattr(o, "childhood", False) and from_parent) else P_IMITATE
                    if getattr(o, "childhood", False) and e.get("actor_parent") and not from_parent:
                        p_im = P_IMITATE * 0.5   # during childhood other adults are imitated less
                    is_par_actor = bool(e.get("actor_parent")) and e["actor"] in (o.parent_cid, getattr(o, "parent2_cid", -2))
                    if P4:
                        if getattr(o, "childhood", False):
                            p_im = o.p_learn_par if is_par_actor else P_COPY_OTHER_YOUNG
                        else:
                            p_im = P_IMITATE
                    if o.rng.random() < p_im and e["seq"]:
                        seq = list(e["seq"])
                        mutated = False
                        if o.rng.random() < o.tinker:     # copy then refine: mutate slightly
                            k = int(o.rng.integers(0, len(seq)))
                            seq[k] = int(o.rng.integers(0, 7))
                            stats["mutated_copies"] += 1
                            mutated = True
                        o.imit_queue = seq
                        o.refine_track = dict(seq=seq, left=len(seq), after=REFINE_WIN, b0=o.battery,
                                              mutated=mutated)
                        o.imitations += 1
                        stats["imitations"] += 1
                        stats["imit_from_parent"] += int(from_parent)
                        if getattr(o, "childhood", False):
                            if e["cause"] == "nature":
                                o.ch_copy_nature = getattr(o, "ch_copy_nature", 0) + 1
                            elif e.get("actor_parent") and e["actor"] in (o.parent_cid, getattr(o, "parent2_cid", -2)):
                                o.ch_copy_parent = getattr(o, "ch_copy_parent", 0) + 1
                            elif e.get("actor_parent"):
                                o.ch_copy_other_adult = getattr(o, "ch_copy_other_adult", 0) + 1
                            else:
                                o.ch_copy_peer = getattr(o, "ch_copy_peer", 0) + 1
                        stats["imit_after_natural"] += int(e["cause"] == "nature")
        pending[:] = keep

    def _summarize(self, gen, stats):
        cs = self.kids
        eats_c = sum(c.eats_cracked for c in cs)
        eats_f = sum(c.eats_food for c in cs)
        users_crack = sum(1 for c in cs if c.cracks_made > 0)
        rec = dict(seed=self.seed, cond=self.cond, gen=gen,
                   survived=sum(1 for c in cs if c.alive),
                   battery_deaths=sum(1 for c in cs if (c.death or "") == "battery"),
                   mean_life_steps=float(np.mean([c.life_steps for c in cs])),
                   mean_battery=float(np.mean([np.mean(c.trace.battery) if len(c.trace.battery) else c.battery for c in cs])),
                   eats_food=eats_f, eats_cracked=eats_c,
                   cracked_share=eats_c / max(1, eats_c + eats_f),
                   creature_cracks=stats["creature_cracks"], natural_cracks=stats["natural_cracks"],
                   creature_piles=stats["creature_piles"], natural_piles=stats["natural_piles"],
                   crack_users=users_crack, pile_makers=sum(1 for c in cs if c.piles_made > 0),
                   pickups=sum(c.pickups for c in cs), drops=sum(c.drops for c in cs), pushes=sum(c.pushes for c in cs),
                   imitations=stats["imitations"], imit_after_natural=stats["imit_after_natural"], imit_from_parent=stats["imit_from_parent"], mutated_copies=stats["mutated_copies"],
                   cracks_after_witness=stats["disc_after_witness"],
                   sheltered=sum(c.sheltered for c in cs), wind_hits=sum(c.wind_hits for c in cs),
                   curiosity_mean=float(np.mean([c.curiosity for c in cs])),
                   curiosity_sd=float(np.std([c.curiosity for c in cs])),
                   tinker_mean=float(np.mean([c.tinker for c in cs])),
                   tinker_max=float(np.max([c.tinker for c in cs])),
                   tinker_sd=float(np.std([c.tinker for c in cs])),
                   tinker_base_mean=float(np.mean([c.tinker_base for c in cs])),
                   tinker_end_mean=float(np.mean([c.tinker for c in cs])),
                   successful_refinements=len(self.refine_events),
                   contagion_events=len(self.cascade),
                   contagion_targets=len(set(e["target"] for e in self.cascade)),
                   neutral_mean=float(np.mean([c.neutral for c in cs])),
                   neutral_sd=float(np.std([c.neutral for c in cs])),
                   discoverers=sum(1 for c in cs if is_discoverer(c)),
                   strict_discoverers=sum(1 for c in cs if c.cracks_made >= 5),
                   p_follow_par_mean=float(np.mean([getattr(c, "p_follow_par", 0.0) for c in cs])),
                   p_learn_par_mean=float(np.mean([getattr(c, "p_learn_par", 0.0) for c in cs])),
                   ch_steps=sum(getattr(c, "ch_steps", 0) for c in cs), ch_near_par=sum(getattr(c, "ch_near_par", 0) for c in cs),
                   ch_near_adult=sum(getattr(c, "ch_near_adult", 0) for c in cs), ch_near_peer=sum(getattr(c, "ch_near_peer", 0) for c in cs),
                   ch_choice_parent=sum(getattr(c, "ch_choice_parent", 0) for c in cs), ch_choice_other=sum(getattr(c, "ch_choice_other", 0) for c in cs),
                   ch_choice_own=sum(getattr(c, "ch_choice_own", 0) for c in cs),
                   ch_copy_parent=sum(getattr(c, "ch_copy_parent", 0) for c in cs), ch_copy_other_adult=sum(getattr(c, "ch_copy_other_adult", 0) for c in cs),
                   ch_copy_peer=sum(getattr(c, "ch_copy_peer", 0) for c in cs),
                   inv_cup=sum(1 for e in self.inventions if e["kind"] == "cup" and e["cause"] == "creature"),
                   inv_cracker=sum(1 for e in self.inventions if e["kind"] == "better_cracker" and e["cause"] == "creature"),
                   inv_roof=sum(1 for e in self.inventions if e["kind"] == "roofed_shelter" and e["cause"] == "creature"),
                   inv_nature=sum(1 for e in self.inventions if e["cause"] != "creature"),
                   inventor_cid=(self.inventor.cid if self.inventor is not None else -1),
                   inventor_t=(getattr(self, "inventor_t", -1) if self.inventor is not None else -1),
                   removed_t=(self.removed["t"] if self.removed else -1),
                   removed_was_alive=(int(self.removed["alive_before"]) if self.removed else -1),
                   lean_food_val=round(sum(c.lean_food_val for c in cs), 3),
                   lean_crack_val=round(sum(c.lean_crack_val for c in cs), 3),
                   rich_food_val=round(sum(c.rich_food_val for c in cs), 3),
                   rich_crack_val=round(sum(c.rich_crack_val for c in cs), 3),
                   repeat_seq_discoverers=sum(1 for c in cs if repeat_seq(c)),
                   accidental_crackers=sum(1 for c in cs if c.cracks_made > 0 and not is_discoverer(c)),
                   curio_reward=float(np.mean([c.curio_total for c in cs])))
        for c in cs:
            self.lineage.append(dict(seed=self.seed, cond=self.cond, gen=gen, cid=c.cid, alive=int(c.alive),
                                     life_steps=c.life_steps, death=c.death or "survived",
                                     neutral=f"{c.neutral:.5f}", discoverer=int(is_discoverer(c)), repeat_seq=int(repeat_seq(c)),
                                     max_seq_repeat=max_seq_repeat(c), curiosity=f"{c.curiosity:.5f}", tinker=f"{c.tinker:.5f}", eats_food=c.eats_food, eats_cracked=c.eats_cracked,
                                     cracks_made=c.cracks_made, piles_made=c.piles_made, pickups=c.pickups,
                                     drops=c.drops, pushes=c.pushes, imitations=c.imitations,
                                     sheltered=c.sheltered, wind_hits_c=c.wind_hits, food_value=round(c.food_value, 3), parent1=getattr(c, "parent_cid", -1),
                                     parent2=getattr(c, "parent2_cid", -1), tinker_base=f"{c.tinker_base:.5f}",
                                     lean_food_val=round(c.lean_food_val, 3), lean_crack_val=round(c.lean_crack_val, 3),
                                     rich_food_val=round(c.rich_food_val, 3), rich_crack_val=round(c.rich_crack_val, 3),
                                     strict_discoverer=int(c.cracks_made >= 5),
                                     p_follow_par=f"{getattr(c, 'p_follow_par', 0.0):.5f}", p_learn_par=f"{getattr(c, 'p_learn_par', 0.0):.5f}",
                                     ch_steps=getattr(c, "ch_steps", 0), ch_near_par=getattr(c, "ch_near_par", 0),
                                     ch_near_adult=getattr(c, "ch_near_adult", 0), ch_near_peer=getattr(c, "ch_near_peer", 0),
                                     ch_choice_parent=getattr(c, "ch_choice_parent", 0), ch_choice_other=getattr(c, "ch_choice_other", 0),
                                     ch_choice_own=getattr(c, "ch_choice_own", 0), ch_copy_parent=getattr(c, "ch_copy_parent", 0),
                                     ch_copy_other_adult=getattr(c, "ch_copy_other_adult", 0), ch_copy_peer=getattr(c, "ch_copy_peer", 0),
                                     ch_copy_nature=getattr(c, "ch_copy_nature", 0),
                                     adult_steps=getattr(c, "adult_steps", 0), adult_near_par=getattr(c, "adult_near_par", 0),
                                     witnessed_inventor=int(getattr(c, "witnessed_inventor", False)),
                                     cup_drinks=getattr(c, "cup_drinks", 0),
                                     inv_kinds="|".join(sorted(set(e["kind"] for e in self.inventions if e["cause"] == "creature" and e["actor"] == c.cid and not getattr(c, "is_parent", False))))))
        for e in self.cascade:
            self.cascade_log.append(dict(seed=self.seed, cond=self.cond, gen=gen, **e))
        for e in self.refine_events:
            self.cascade_log.append(dict(seed=self.seed, cond=self.cond, gen=gen, t=e["t"], source=e["who"], target="",
                                         before="", after="", payoff=e["payoff"]))
        for k in self.cracks:
            self.events.append(dict(seed=self.seed, cond=self.cond, gen=gen, kind="crack", **{kk: (str(vv) if kk == "pos" else vv) for kk, vv in k.items()}))
        self.records.append(rec)
        return rec

    def run(self):
        self._found()
        for g in range(self.gens):
            if g > 0:
                self._transmit(g)
            self.gains = []
            self.run_generation(g)
        return self.records


def run_lineage(cond, seed, gens=15, arch="core_plus_three"):
    w = World(seed, cond, arch=arch, gens=gens)
    recs = w.run()
    return recs, w.lineage, w.events
