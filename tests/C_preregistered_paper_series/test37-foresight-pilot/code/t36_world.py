"""Living Loop Test 36 Pilot - PILOT / EXPLORATORY.
Multi-Village First Contact + Central Bounty Oasis + Neutral Heritable Village Tag
(Zero Scripted Raiders, Zero Scripted Social/Tribal Rules) + Whole-Life Pillar 5 v2 Memory.

Strict "no sparking anything" design:
- ZERO scripted raiders, ZERO hard-coded predators/defenders, ZERO scripted tribal/friend-or-foe rules.
- 5 villages (16 offspring each = 80 offspring per generation, plus surviving parents during childhood)
  arranged symmetrically around a 48x48 interior (SIZE=50) arena.
- Each village has a home food patch calibrated to be almost enough to sustain it, separated by sparse
  wilderness from a rich Central Bounty Oasis at the center of the map.
- Every creature carries a neutral heritable 2D unit-circle village tag (vtag), initialized distinctly
  per founding village and inherited from its two parents with small angular mutation. The tag has ZERO
  hardcoded effect on physics, energy, damage, or fitness.
- Brain B's other-creature sensory channel (cols 36..43, NF_OTHER=8) adds nearest visible creature's
  tag difference and tag_diff * closer (initialized to weight 0.0). Pillar 5 social context (NF_CTX=20)
  includes tag difference (col 19) so lifetime memory can distinguish villagers from outsiders if useful.
- Fast spatial cell-bucket grid (CELL=6) and O(active-objects) cached view() for 80-160 active creatures.
"""
import math
from collections import defaultdict
import numpy as np
import living_loop_t17 as L
import t33_base as B
from t33_base import EMPTY, HAZARD, WALL, FOOD, HEAT, COLD, SIZE
import t34_world as T
from t34_world import (
    MAT, PUSH_STRENGTH, CARRY_STRENGTH, CARRY_DRAIN,
    CLIMB_FREE, MAX_CLIMB, CLIMB_COST, STACK_CAP, HIT_K, CREATURE_HIT, OPAQUE_AT
)

# ---------------- Multi-village geography & neutral tag constants ----------------
N_VILLAGES = 5
PER_VILLAGE = 16
CENTER = (SIZE // 2 - 1, SIZE // 2 - 1)   # (24, 24) in 1..48 interior
VILLAGE_RING_R = 17.0
VILLAGE_CENTERS = [
    (
        int(round(CENTER[0] + VILLAGE_RING_R * math.cos(2.0 * math.pi * k / N_VILLAGES))),
        int(round(CENTER[1] + VILLAGE_RING_R * math.sin(2.0 * math.pi * k / N_VILLAGES))),
    )
    for k in range(N_VILLAGES)
]
VILLAGE_RADIUS = 6.5       # home patch radius (~49 tiles per village)
BOUNTY_RADIUS = 6.5        # central bounty oasis radius (~81 tiles)

# Food layout (calibrated on throwaway seed 99903, p5_off ONLY, before locking PLAN.md)
HOME_FOOD_PER_VILLAGE = 55
BOUNTY_FOOD = 95
WILD_FOOD = 70

# Neutral heritable tag & purely geographic local mating
TAG_INIT_SD = 0.05
TAG_MUT_SD = 0.04
TAG_OUTSIDER_THRESH = 0.25  # analysis threshold (adjacent founding villages have tag_diff = 0.345)
MATE_SCALE = 3.0            # geographic mating kernel length scale (tiles)

# ---------------- Pillar 5 v2 & shared-world physics constants ----------------
CREATURE_SIGHT = 6
CELL_SIZE = CREATURE_SIGHT
SOCIAL_RANGE = 2
WINDOW = 10
SEQ_LEN = 3
K_RECALL = 7
GAIN_SOCIAL = 1.5
GAIN_FORAGE = 0.6
BIAS_CLIP = 1.5
SEQ_BONUS_SOCIAL = 1.0
SEQ_BONUS_FORAGE = 0.5
MIN_MATCH = 3
RECENT_STRUCK = 12
BUF_CAP = 500              # full 500-step life
MATCH_MAX_DIST = 0.40
NF_OTHER = 8               # 6 Test 35 features + 2 neutral tag features (cols 36..43)
NF_CTX = 20                # 19 Test 35 context features + 1 neutral tag_diff (col 19)

FOOD_CHARGES = 5
FOOD_COOLDOWN = 2
CONTACT_DMG = 0.025
CONTACT_COST = 0.002

EARLY_END = 175
LATE_START = 325

ARMS = {
    "p5_off":     dict(raiders=False, curiosity=True, memory="off"),
    "p5_on":      dict(raiders=False, curiosity=True, memory="on"),
    "p5_placebo": dict(raiders=False, curiosity=True, memory="placebo"),
}
T.ARMS.update(ARMS)

DIRS = [(int(d[0]), int(d[1])) for d in L.DIRS]   # N E S W

W_SOCIAL = np.array([
    2.0, 2.5, 2.0, 1.5, 2.0, 1.5,   # social/contact: present, vis, dist, bearing, hidden, recent_struck
    1.5, 1.0, 0.5, 0.5, 1.0,        # cover/materials: adj_opaque, height, wind_sh, carry, adj_mat
    0.2, 0.2, 0.2, 0.5, 1.5, 0.2,   # forage/body: food_known, food_dist, on_food, bat, dmg, in_wind
    0.8, 0.8,                        # site: x, y
    1.8,                             # neutral tag_diff of nearest visible creature
], dtype=np.float32)
W_SOCIAL /= W_SOCIAL.mean()

W_FORAGE = np.array([
    0.0, 0.0, 0.0, 0.0, 0.0, 0.2,   # social ignored in calm foraging domain
    0.6, 0.6, 1.2, 0.8, 0.8,        # cover/materials
    2.0, 2.0, 2.5, 2.0, 0.6, 1.5,   # forage/body
    1.0, 1.0,                        # site: x, y
    0.0,                             # tag ignored in calm foraging domain
], dtype=np.float32)
W_FORAGE /= W_FORAGE.mean()


def tag_diff(a, b):
    ta = getattr(a, "vtag", None)
    tb = getattr(b, "vtag", None)
    if ta is None or tb is None:
        return 0.0
    dot = float(ta[0] * tb[0] + ta[1] * tb[1])
    if dot > 1.0:
        dot = 1.0
    elif dot < -1.0:
        dot = -1.0
    return 0.5 * (1.0 - dot)


def _norm_tag(x, y):
    n = math.hypot(x, y)
    if n < 1e-9:
        return np.array([1.0, 0.0], dtype=np.float32)
    return np.array([x / n, y / n], dtype=np.float32)


def _rotate_tag(tag, dtheta):
    c, s = math.cos(dtheta), math.sin(dtheta)
    return _norm_tag(float(tag[0]) * c - float(tag[1]) * s, float(tag[0]) * s + float(tag[1]) * c)


def zone_of(x, y):
    if (x - CENTER[0]) ** 2 + (y - CENTER[1]) ** 2 <= BOUNTY_RADIUS ** 2:
        return ("bounty", -1)
    r2 = VILLAGE_RADIUS ** 2
    for v, (vx, vy) in enumerate(VILLAGE_CENTERS):
        if (x - vx) ** 2 + (y - vy) ** 2 <= r2:
            return ("village", v)
    return ("wild", -1)


def nearest_village(x, y):
    best_v = 0
    best_d2 = 1e18
    for v, (vx, vy) in enumerate(VILLAGE_CENTERS):
        d2 = (x - vx) ** 2 + (y - vy) ** 2
        if d2 < best_d2:
            best_d2 = d2
            best_v = v
    return best_v, math.sqrt(best_d2)


# ---------------- Dedicated Other-Creature Sensory Channel hook on Brain B ----------------
if not hasattr(B.NB, "_t36_orig_phi_all"):
    B.NB._t36_orig_phi_all = B.NB.phi_all


def phi_all_other(c, tiles, body, food_pos):
    P0 = B.NB._t36_orig_phi_all(c, tiles, body, food_pos)
    PP = np.zeros((7, NF_OTHER), dtype=P0.dtype)
    w = getattr(c, "_t36_world", None)
    if w is not None:
        s = getattr(c, "_step_s", None)
        if s is None:
            s = w.other_sense(c)
        occ = w._occ
        if s is not None:
            vis = float(s["vis"])
            prox = (1.0 - min(s["d"], CREATURE_SIGHT) / float(CREATURE_SIGHT)) if s["vis"] else 0.0
            td = float(s["tag_diff"]) if s["vis"] else 0.0
            PP[:, 0] = vis                                         # col 36: other_vis
            PP[:, 1] = prox                                        # col 37: other_prox
            for a in range(4):
                dx, dy = DIRS[a]
                nx, ny = c.x + dx, c.y + dy
                lst = occ.get((nx, ny))
                PP[a, 2] = 1.0 if (lst and any(o is not c for o in lst)) else 0.0  # col 38: other_dest
                if s["vis"]:
                    d0 = abs(s["x"] - c.x) + abs(s["y"] - c.y)
                    d1 = abs(s["x"] - nx) + abs(s["y"] - ny)
                    cl = 1.0 if d1 < d0 else (-1.0 if d1 > d0 else 0.0)
                    PP[a, 3] = cl                                  # col 39: other_closer
                    PP[a, 7] = td * cl                             # col 43: other_tag_diff_closer
            PP[:, 4] = 1.0 if s["d"] <= 1 else 0.0                 # col 40: other_adj
            PP[:, 5] = 1.0 if (s["d"] <= CREATURE_SIGHT and not s["vis"]) else 0.0  # col 41: other_hidden
            PP[:, 6] = td                                          # col 42: other_tag_diff
    return np.concatenate([P0, PP], axis=1)


B.NB.phi_all = phi_all_other


def pad_b1_params(b1):
    """Pad Brain B (4, 36) weight matrix with NF_OTHER=8 zero columns."""
    if b1.shape[1] == 36 + NF_OTHER:
        return b1.copy()
    return np.concatenate([b1, np.zeros((b1.shape[0], NF_OTHER), dtype=b1.dtype)], axis=1)


class T36World(T.T34World):
    def __init__(self, seed, arm, gens=10):
        B.N_FOOD = N_VILLAGES * HOME_FOOD_PER_VILLAGE + BOUNTY_FOOD + WILD_FOOD
        B.LEAN_FOOD_TILES = B.N_FOOD
        self._occ = {}
        self._grid = defaultdict(list)
        self._live = []
        self._step_view = None
        super().__init__(seed, arm, gens=gens)
        self.mem_mode = ARMS[arm]["memory"]
        self._gen_cur = -1
        self._fcool = {}
        self._fch = {}

    # ---------------- founding & geographic local mating ----------------
    def _found(self):
        tag_rng = np.random.default_rng([self.seed, 0, 36001])
        for i in range(self.group):
            v = i // PER_VILLAGE
            c = self._new(i, np.random.default_rng([self.seed, 0, i]))
            self._gestate(c)
            c.birth_w = c.w.copy()
            c.curiosity = B.draw_curiosity(self.seed, i) if self.cfg["curiosity"] else 0.0
            c.tinker = B.draw_tinker(self.seed, i)
            c.tinker_base = c.tinker
            c.neutral = B.draw_neutral(self.seed, i)
            c.p_follow_par = B.draw_pref(self.seed, i, 33041, B.PF_LO, B.PF_HI)
            c.p_learn_par = B.draw_pref(self.seed, i, 33042, B.PL_LO, B.PL_HI)
            theta = 2.0 * math.pi * v / N_VILLAGES + float(tag_rng.normal(0.0, TAG_INIT_SD))
            c.vtag = _norm_tag(math.cos(theta), math.sin(theta))
            c.birth_village = v
            c.p1_village = v
            c.p2_village = v
            c.mixed_lineage = 0
            self.everyone.append(c)
        self.prev_adults = None

    def _transmit(self, gen):
        old = self.everyone
        base_fit = np.array([c.food_value + 0.01 for c in old], float)
        gp_rng = np.random.default_rng([self.seed, gen, 36035])
        tag_rng = np.random.default_rng([self.seed, gen, 36077])
        new = []
        for i in range(self.group):
            v = i // PER_VILLAGE
            vx, vy = VILLAGE_CENTERS[v]
            # Purely geographic local mating kernel: fitness weighted by proximity to village v at end of life
            dists = np.array([math.hypot(o.x - vx, o.y - vy) for o in old], float)
            w_loc = base_fit * np.exp(-dists / MATE_SCALE)
            if w_loc.sum() <= 1e-12:
                w_loc = base_fit
            p1_idx = int(gp_rng.choice(len(old), p=w_loc / w_loc.sum()))
            p1 = old[p1_idx]
            q = w_loc.copy()
            q[p1_idx] = 0.0
            if q.sum() <= 1e-12:
                q = w_loc
            p2_idx = int(gp_rng.choice(len(old), p=q / q.sum()))
            p2 = old[p2_idx]

            c = self._new(i, np.random.default_rng([self.seed, gen, i, 7]))
            self._gestate(c)
            if B.BRAIN_TWO_PARENT:
                mid = 0.5 * (p1.birth_w + p2.birth_w)
                c.w = B.PARAMS + B.COPY_ALPHA * (mid - B.PARAMS) + self.rng.normal(0, B.BRAIN_MIX_NOISE, mid.shape)
            else:
                c.w = B.PARAMS + B.COPY_ALPHA * (p1.w - B.PARAMS) + self.rng.normal(0, B.COPY_SD_W, p1.w.shape)
            c.birth_w = c.w.copy()
            c.p_follow_par = B.inherit_pref(self.seed, gen, i, [p1, p2], "p_follow_par", 33041, B.PF_MUT_SD, B.PF_CLIP)
            c.p_learn_par = B.inherit_pref(self.seed, gen, i, [p1, p2], "p_learn_par", 33042, B.PL_MUT_SD, B.PL_CLIP)
            if self.cfg["curiosity"]:
                c.curiosity = B.inherit_curiosity(self.seed, gen, i, [p1, p2])
            c.parent_cid = p1.cid
            c.parent2_cid = p2.cid
            c.tinker = B.inherit_tinker(self.seed, gen, i, [p1, p2])
            c.tinker_base = c.tinker
            c.neutral = B.inherit_neutral(self.seed, gen, i, [p1, p2])

            # Neutral heritable tag inheritance (circular mean + small angular mutation)
            sx = float(p1.vtag[0] + p2.vtag[0])
            sy = float(p1.vtag[1] + p2.vtag[1])
            base_tag = _norm_tag(sx, sy) if math.hypot(sx, sy) > 1e-6 else p1.vtag.copy()
            c.vtag = _rotate_tag(base_tag, float(tag_rng.normal(0.0, TAG_MUT_SD)))
            c.birth_village = v
            c.p1_village = int(getattr(p1, "birth_village", v))
            c.p2_village = int(getattr(p2, "birth_village", v))
            c.mixed_lineage = int(c.p1_village != c.p2_village or c.p1_village != v)
            new.append(c)
        self.prev_adults = [self._clone_adult(o) for o in old]
        self.everyone = new

    def _clone_adult(self, o):
        a = super()._clone_adult(o)
        a.vtag = o.vtag.copy()
        a.birth_village = int(getattr(o, "birth_village", o.cid // PER_VILLAGE))
        return a

    # ---------------- Multi-village + central bounty world builder ----------------
    def make_world(self, rng):
        tiles = np.full((SIZE, SIZE), EMPTY, int)
        tiles[0, :] = tiles[-1, :] = tiles[:, 0] = tiles[:, -1] = WALL
        bounty_tiles = []
        village_tiles = [[] for _ in range(N_VILLAGES)]
        wild_tiles = []
        for x in range(1, SIZE - 1):
            for y in range(1, SIZE - 1):
                z, vid = zone_of(x, y)
                if z == "bounty":
                    bounty_tiles.append((x, y))
                elif z == "village":
                    village_tiles[vid].append((x, y))
                else:
                    wild_tiles.append((x, y))
        rng.shuffle(bounty_tiles)
        for vt in village_tiles:
            rng.shuffle(vt)
        rng.shuffle(wild_tiles)

        used = set()
        food = set()
        nuts = set()
        objs = {}
        slopes = set()

        def _take(pool, n):
            picked = []
            for p in pool:
                if p not in used:
                    used.add(p)
                    picked.append(p)
                    if len(picked) >= n:
                        break
            return picked

        # 1. Central Bounty Oasis food & nuts
        for p in _take(bounty_tiles, BOUNTY_FOOD):
            food.add(p)
        for p in _take(bounty_tiles, 25):
            nuts.add(p)

        # 2. Home Village food patches & nuts + spawn starts
        starts = []
        for v in range(N_VILLAGES):
            for p in _take(village_tiles[v], HOME_FOOD_PER_VILLAGE):
                food.add(p)
            for p in _take(village_tiles[v], 10):
                nuts.add(p)
            # Offspring spawn on free tiles inside their home village
            v_free = [p for p in village_tiles[v] if p not in used]
            if len(v_free) < PER_VILLAGE:
                # fallback to tiles inside village not occupied by objects
                v_free = [p for p in village_tiles[v] if p not in objs]
            for p in v_free[:PER_VILLAGE]:
                starts.append(p)
                used.add(p)

        # 3. Sparse wilderness food & remaining nuts/objects/hazards
        for p in _take(wild_tiles, WILD_FOOD):
            food.add(p)
        rem_nuts = max(0, (B.N_NUT_P3 if B.N_NUT_P3 else B.N_NUT) - len(nuts))
        for p in _take(wild_tiles, rem_nuts):
            nuts.add(p)
        for p in _take(wild_tiles, B.N_HEAT):
            tiles[p[1], p[0]] = HEAT
        for p in _take(wild_tiles, B.N_COLD):
            tiles[p[1], p[0]] = COLD
        for p in _take(wild_tiles, B.N_ROCK):
            objs[p] = ["rock"]
        for p in _take(wild_tiles, B.N_STICK):
            objs[p] = ["stick"]
        for p in _take(wild_tiles, B.N_SLOPE):
            slopes.add(p)
        self.water = set()
        return tiles, objs, nuts, food, slopes, starts

    def _spawn(self, rng, target):
        # Fast random empty tile sampling (avoids O(SIZE^2) scan)
        for _ in range(80):
            x = int(rng.integers(1, SIZE - 1))
            y = int(rng.integers(1, SIZE - 1))
            p = (x, y)
            if self.tiles[y, x] == EMPTY and p not in self.objs and p not in self.nuts and p not in self.cracked and p not in self.food and p not in self._occ:
                target.add(p)
                return

    # ---------------- Fast spatial grid & view ----------------
    def _rebuild_spatial(self):
        occ = {}
        grid = defaultdict(list)
        live = []
        for c in self.everyone:
            if c.alive:
                live.append(c)
                p = (c.x, c.y)
                lst = occ.get(p)
                if lst is None:
                    occ[p] = [c]
                else:
                    lst.append(c)
                grid[(c.x // CELL_SIZE, c.y // CELL_SIZE)].append(c)
        self._occ = occ
        self._grid = grid
        self._live = live

    def _spatial_update(self, c, old_p, was_alive):
        new_p = (c.x, c.y)
        now_alive = c.alive
        if was_alive and (not now_alive or new_p != old_p):
            lst = self._occ.get(old_p)
            if lst:
                try:
                    lst.remove(c)
                except ValueError:
                    pass
                if not lst:
                    del self._occ[old_p]
            oc = (old_p[0] // CELL_SIZE, old_p[1] // CELL_SIZE)
            gl = self._grid.get(oc)
            if gl:
                try:
                    gl.remove(c)
                except ValueError:
                    pass
            if not now_alive:
                try:
                    self._live.remove(c)
                except ValueError:
                    pass
        if now_alive and (not was_alive or new_p != old_p):
            lst = self._occ.get(new_p)
            if lst is None:
                self._occ[new_p] = [c]
            elif c not in lst:
                lst.append(c)
            nc = (new_p[0] // CELL_SIZE, new_p[1] // CELL_SIZE)
            if c not in self._grid[nc]:
                self._grid[nc].append(c)
            if not was_alive and c not in self._live:
                self._live.append(c)

    def being_at(self, p, exclude=None):
        lst = self._occ.get(p)
        if not lst:
            return []
        return [c for c in lst if c.alive and c is not exclude]

    def view(self):
        if self._step_view is not None:
            return self._step_view
        v = self.tiles.copy()
        occ = self._occ
        for p, s in self.objs.items():
            if s and p not in occ:
                v[p[1], p[0]] = WALL
        for p in self.nuts:
            if p not in occ:
                if not self.objs.get(p):
                    v[p[1], p[0]] = HAZARD
                else:
                    v[p[1], p[0]] = WALL
        for p in self.cracked:
            if p not in occ:
                if not self.objs.get(p):
                    v[p[1], p[0]] = FOOD
                else:
                    v[p[1], p[0]] = WALL
        lh = self.lean_hidden if self.lean_now else None
        for p in self.food:
            if (lh is None or p not in lh) and not self.objs.get(p) and p not in self.nuts and p not in self.cracked:
                v[p[1], p[0]] = FOOD
        return v

    def other_sense(self, c):
        cx, cy = c.x, c.y
        gx, gy = cx // CELL_SIZE, cy // CELL_SIZE
        grid = self._grid
        best_o = None
        best_d = 999999
        # Fast 3x3 spatial cell lookup (guarantees exact nearest for all d <= CREATURE_SIGHT)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                bucket = grid.get((gx + dx, gy + dy))
                if not bucket:
                    continue
                for o in bucket:
                    if o is c or not o.alive:
                        continue
                    d = abs(o.x - cx) + abs(o.y - cy)
                    if d < best_d:
                        best_d = d
                        best_o = o
        # If no creature within CREATURE_SIGHT, find exact nearest in _live for accurate nn_dist_mean
        if best_o is None or best_d > CREATURE_SIGHT:
            for o in self._live:
                if o is c or not o.alive:
                    continue
                d = abs(o.x - cx) + abs(o.y - cy)
                if d < best_d:
                    best_d = d
                    best_o = o
        if best_o is None:
            return None
        vis = best_d <= CREATURE_SIGHT and self.los((best_o.x, best_o.y), (cx, cy))
        td = tag_diff(c, best_o)
        return dict(
            x=best_o.x, y=best_o.y, d=best_d, vis=vis,
            dx=best_o.x - cx, dy=best_o.y - cy, cid=best_o.cid,
            other=best_o, tag_diff=td,
            same_village=(getattr(best_o, "birth_village", -1) == getattr(c, "birth_village", -2)),
        )

    def ctx_vec(self, c, s, food_pos, v, t):
        p = (c.x, c.y)
        f = np.zeros(NF_CTX, dtype=np.float32)
        if s is not None and s["d"] <= CREATURE_SIGHT:
            f[0] = 1.0
            f[1] = float(s["vis"])
            f[2] = min(s["d"], 12) / 12.0
            if abs(s["dx"]) >= abs(s["dy"]):
                b = 1 if s["dx"] > 0 else 3
            else:
                b = 2 if s["dy"] > 0 else 0
            f[3] = b / 3.0
            f[4] = float(not s["vis"])
            if s["vis"]:
                f[19] = float(s["tag_diff"])
        f[5] = float(t - c.last_struck_t <= RECENT_STRUCK)
        f[6] = sum(1 for dx, dy in DIRS if self.opacity((p[0] + dx, p[1] + dy)) >= OPAQUE_AT) / 4.0
        f[7] = min(self.height(p), 6) / 6.0
        f[8] = float(self.wind_factor(p) <= 0.5)
        f[9] = float(c.carry is not None)
        f[10] = float(any(bool(self.stack((p[0] + dx, p[1] + dy))) for dx, dy in DIRS))
        if food_pos is not None:
            f[11] = 1.0
            fd = abs(food_pos[0] - c.x) + abs(food_pos[1] - c.y)
            f[12] = min(fd, 12) / 12.0
        f[13] = float(L.tile_at(v, c.x, c.y) == FOOD)
        f[14] = float(c.battery)
        f[15] = float(c.damage)
        f[16] = float(getattr(self, "in_wind_now", False))
        f[17] = c.x / float(SIZE)
        f[18] = c.y / float(SIZE)
        return f

    @staticmethod
    def ego_action_ref(a, dx, dy):
        if a not in L.MOVE_ACTS or (dx == 0 and dy == 0):
            return a
        mx, my = DIRS[a]
        dot = mx * dx + my * dy
        if dot > 0:
            return 0
        if dot < 0:
            return 1
        cross = mx * dy - my * dx
        return 2 if cross > 0 else 3

    @staticmethod
    def ego_to_abs_ref(dx, dy):
        m = {e: [] for e in range(7)}
        for a in range(7):
            m[T36World.ego_action_ref(a, dx, dy)].append(a)
        return m

    @staticmethod
    def _ref_delta(dom, c, s, food_pos):
        if dom == 1 and s is not None:
            return s["dx"], s["dy"]
        if dom == 0 and food_pos is not None:
            return food_pos[0] - c.x, food_pos[1] - c.y
        return 0, 0

    def _mem_init(self, c):
        c._t36_world = self
        c.ep_F = np.zeros((BUF_CAP, NF_CTX), dtype=np.float32)
        c.ep_dom = np.zeros(BUF_CAP, dtype=np.int8)
        c.ep_act = np.zeros(BUF_CAP, dtype=np.int8)
        c.ep_seq = np.full((BUF_CAP, SEQ_LEN), -1, dtype=np.int8)
        c.ep_seq_len = np.zeros(BUF_CAP, dtype=np.int8)
        c.ep_out = np.zeros(BUF_CAP, dtype=np.float32)
        c.ep_sal = np.zeros(BUF_CAP, dtype=np.float32)
        c.ep_plac_out = np.zeros(BUF_CAP, dtype=np.float32)
        c.ep_plac_sal = np.zeros(BUF_CAP, dtype=np.float32)
        c.ep_n = 0
        c.ep_dom_idx = [[], []]
        c.ep_open = []
        c.ep_stored = 0
        c.ep_stored_social = 0
        c.ep_stored_forage = 0
        c.ep_recall_steps = 0
        c.ep_recall_social = 0
        c.ep_recall_forage = 0
        c.ep_changed = 0
        c.ep_bias_steps = 0
        c.ep_seq_replays = 0
        c.ep_seq_replays_social = 0
        c.ep_seq_replays_forage = 0
        c.ep_replay_q = []
        c._replay_dom = None
        c._replay_hits0 = 0
        c.last_struck_t = -999
        c.food_eaten_t36 = 0
        c.food_depleted_hits = 0
        c.bat_sum = 0.0
        c.bat_steps = 0
        c.contacts_initiated = 0
        c.contacts_received = 0
        c.food_contests = 0
        c.obj_hits_received = 0
        c.contact_kills = 0
        c.nn_dist_sum = 0.0
        c.nn_steps = 0
        c.adj_steps = 0
        c.close_steps = 0
        c.sight_steps = 0
        c.other_moves = 0
        c.other_toward = 0
        c.other_away = 0
        # Test 36 multi-village & central bounty metrics
        c.visited_bounty = 0
        c.bounty_steps = 0
        c.first_bounty_t = -1
        c.home_steps = 0
        c.wild_steps = 0
        c.other_village_steps = 0
        c.visited_other_village = 0
        c.min_dist_to_center = 999.0
        c.bounty_food_eaten = 0
        c.home_food_eaten = 0
        c.wild_food_eaten = 0
        c.other_village_food_eaten = 0
        # First-contact metrics: by birth_village (villager vs outsider)
        c.sight_villager_steps = 0
        c.sight_outsider_steps = 0
        c.moves_vis_villager = 0
        c.away_vis_villager = 0
        c.toward_vis_villager = 0
        c.moves_vis_outsider = 0
        c.away_vis_outsider = 0
        c.toward_vis_outsider = 0
        c.contacts_init_villager = 0
        c.contacts_init_outsider = 0
        c.contacts_recv_villager = 0
        c.contacts_recv_outsider = 0
        c.kills_villager = 0
        c.kills_outsider = 0
        c.bounty_contacts_init = 0
        c.bounty_contacts_init_outsider = 0
        # First-contact metrics: by neutral tag_diff (< 0.25 lowtag vs >= 0.25 hightag)
        c.moves_vis_lowtag = 0
        c.away_vis_lowtag = 0
        c.moves_vis_hightag = 0
        c.away_vis_hightag = 0
        c.contacts_init_lowtag = 0
        c.contacts_init_hightag = 0
        c.kills_lowtag = 0
        c.kills_hightag = 0
        c.p5rng = np.random.default_rng([self.seed, int(getattr(c, "cid", 0)) + 17, 7373])

    def _close_episodes(self, c, t, s_now=None, dying=False):
        if not c.ep_open:
            return
        keep = []
        dead = (not c.alive) or dying
        for e in c.ep_open:
            if (t - e["t"] >= WINDOW) or dead:
                if c.ep_n >= BUF_CAP:
                    continue
                dom = e["dom"]
                dbat = float(c.battery) - e["bat"]
                ddmg = float(c.damage) - e["dmg"]
                ate = c.food_eaten_t36 > e["eaten0"]
                died_dmg = dead and (getattr(c, "death_cause", "") == "damage" or c.damage >= 1.0)
                died_bat = dead and (getattr(c, "death_cause", "") == "battery" or c.battery <= 0.0)
                if dom == 1:
                    escaped_los = 1.0 if (e["was_vis"] and (s_now is None or not s_now["vis"])) else 0.0
                    surv_unharmed = 1.0 if (not dead and ddmg <= 1e-9) else 0.0
                    out = -3.0 * ddmg - (2.0 if died_dmg else 0.0) + 0.35 * escaped_los + 0.15 * surv_unharmed
                    if ddmg > 1e-9 or died_dmg:
                        sal = 4.0
                    elif e["d0"] <= 2 and not dead:
                        sal = 3.0
                    else:
                        sal = 1.5
                else:
                    out = 2.0 * dbat + (0.5 if ate else 0.0) - (1.5 if died_bat else 0.0)
                    if died_bat:
                        sal = 4.0
                    elif dbat >= 0.15 or ate or e["bat"] < 0.25:
                        sal = 2.5
                    else:
                        sal = 1.0
                n = c.ep_n
                c.ep_F[n] = e["f"]
                c.ep_dom[n] = dom
                c.ep_act[n] = e["ego"]
                sl = min(len(e["seq"]), SEQ_LEN)
                c.ep_seq[n, :sl] = e["seq"][:sl]
                c.ep_seq_len[n] = sl
                c.ep_out[n] = out
                c.ep_sal[n] = sal
                c.ep_plac_out[n] = out
                c.ep_plac_sal[n] = sal
                dlist = c.ep_dom_idx[dom]
                dlist.append(n)
                if self.mem_mode == "placebo" and len(dlist) > 1:
                    j = int(c.p5rng.integers(0, len(dlist)))
                    ij = dlist[j]
                    c.ep_plac_out[n], c.ep_plac_out[ij] = c.ep_plac_out[ij], c.ep_plac_out[n]
                    c.ep_plac_sal[n], c.ep_plac_sal[ij] = c.ep_plac_sal[ij], c.ep_plac_sal[n]
                c.ep_n += 1
                c.ep_stored += 1
                if dom == 1:
                    c.ep_stored_social += 1
                else:
                    c.ep_stored_forage += 1
            else:
                keep.append(e)
        c.ep_open = keep

    def _recall_bias(self, c, f, dom, dx, dy):
        dlist = c.ep_dom_idx[dom]
        if len(dlist) < MIN_MATCH:
            return None, None
        idxs = np.asarray(dlist, dtype=np.int32)
        W = W_SOCIAL if dom == 1 else W_FORAGE
        diff = c.ep_F[idxs] - f
        dist = np.sqrt(((diff * diff) * W).mean(axis=1))
        if len(idxs) > K_RECALL:
            top_local = np.argpartition(dist, K_RECALL)[:K_RECALL]
            top_local = top_local[np.argsort(dist[top_local])]
        else:
            top_local = np.argsort(dist)
        top_local = [k for k in top_local if dist[k] <= MATCH_MAX_DIST]
        if len(top_local) < MIN_MATCH:
            return None, None
        sel = idxs[top_local]
        sel_dist = dist[top_local]
        if self.mem_mode == "placebo":
            outs = c.ep_plac_out[sel]
            sals = c.ep_plac_sal[sel]
        else:
            outs = c.ep_out[sel]
            sals = c.ep_sal[sel]
        egos = c.ep_act[sel]
        wts = sals / (sel_dist + 0.05)
        wsum = float(wts.sum())
        if wsum <= 1e-12:
            return None, None
        base = float((wts * outs).sum() / wsum)
        ebias = {}
        for e in np.unique(egos):
            mask = (egos == e)
            g = GAIN_SOCIAL if dom == 1 else GAIN_FORAGE
            ebias[int(e)] = float(np.clip(g * (float((wts[mask] * outs[mask]).sum() / wts[mask].sum()) - base), -BIAS_CLIP, BIAS_CLIP))
        m = self.ego_to_abs_ref(dx, dy)
        bias = np.zeros(7, dtype=np.float64)
        for e, aa in m.items():
            bval = ebias.get(e, 0.0)
            for a in aa:
                bias[a] = bval
        best_seq = None
        best_score = 0.0
        for idx_i, d_i, o_i, sal_i in zip(sel, sel_dist, outs, sals):
            if sal_i >= 1.5 and o_i > base + 0.05 and c.ep_seq_len[idx_i] >= 2:
                sc = float((o_i - base) * sal_i / (d_i + 0.05))
                if sc > best_score:
                    best_score = sc
                    sl = int(c.ep_seq_len[idx_i])
                    seq = [int(x) for x in c.ep_seq[idx_i, :sl]]
                    best_seq = (seq[0], seq[1:])
        c.ep_recall_steps += 1
        if dom == 1:
            c.ep_recall_social += 1
        else:
            c.ep_recall_forage += 1
        return bias, best_seq

    def _policy_with_bias(self, c, ctx, bias, chosen):
        q0 = c.q(ctx["Phi"])
        qv = q0 + bias
        if c.repair_on(ctx["body"]):
            qv = qv.copy(); qv[B.NB.REST] += 0.5
            q0 = q0.copy(); q0[B.NB.REST] += 0.5
        eps = (0.08 - 0.07 * c.arousal) if c.P["feel"] else 0.066
        c.ep_bias_steps += 1
        if c.rng.random() < eps:
            return int(c.rng.integers(0, 7))
        a = int(c.rng.choice(np.flatnonzero(qv >= qv.max() - 1e-12)))
        a0 = int(np.flatnonzero(q0 >= q0.max() - 1e-12)[0])
        c.ep_changed += int(a != a0)
        return a

    def land(self, obj, p, cause, t, actor=None, mover=None):
        before_dmg = {id(b): (b, float(b.damage), b.alive) for b in self.being_at(p, exclude=mover) if not isinstance(b, dict)}
        super().land(obj, p, cause, t, actor=actor, mover=mover)
        for bid, (b, d0, a0) in before_dmg.items():
            if float(b.damage) > d0 + 1e-9:
                if not hasattr(b, "obj_hits_received") or getattr(b, "_t36_gen", None) != self._gen_cur:
                    self._mem_init(b); b._t36_gen = self._gen_cur
                b.obj_hits_received += 1
                b.last_struck_t = t
            if a0 and not b.alive:
                self._spatial_update(b, (b.x, b.y), True)

    def _phys34(self, c, a, t, pending, stats):
        p = (c.x, c.y)
        if a == 5:   # EAT: finite regenerating food patches
            c.battery -= 0.010
            if p in self.food and not (self.lean_now and p in self.lean_hidden) and not self.objs_at(p):
                if t >= self._fcool.get(p, 0):
                    g = B.LEAN_FOOD_GAIN if self.lean_now else c.eat_gain
                    c.battery = min(1.0, c.battery + g)
                    rem = self._fch.get(p, FOOD_CHARGES) - 1
                    if rem <= 0:
                        self._fcool[p] = t + FOOD_COOLDOWN
                        self._fch[p] = FOOD_CHARGES
                    else:
                        self._fch[p] = rem
                    c.eats_food += 1
                    c.food_value += g
                    if self.lean_now:
                        c.lean_food_val += g
                    else:
                        c.rich_food_val += g
                else:
                    if hasattr(c, "food_depleted_hits"):
                        c.food_depleted_hits += 1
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

        if a in L.MOVE_ACTS:
            dx, dy = int(L.DIRS[a][0]), int(L.DIRS[a][1])
            q = (c.x + dx, c.y + dy)
            if self.in_bounds_in(q):
                occ = self.being_at(q, exclude=c)
                if occ:
                    target = occ[0]
                    if not hasattr(target, "contacts_received") or getattr(target, "_t36_gen", None) != self._gen_cur:
                        self._mem_init(target); target._t36_gen = self._gen_cur
                    c.battery = float(max(0.0, c.battery - CONTACT_COST))
                    target.damage = float(min(1.0, target.damage + CONTACT_DMG))
                    c.contacts_initiated += 1
                    same_v = (getattr(target, "birth_village", -1) == getattr(c, "birth_village", -2))
                    td = tag_diff(c, target)
                    is_hightag = td >= TAG_OUTSIDER_THRESH
                    if same_v:
                        c.contacts_init_villager += 1
                        target.contacts_recv_villager += 1
                    else:
                        c.contacts_init_outsider += 1
                        target.contacts_recv_outsider += 1
                    if is_hightag:
                        c.contacts_init_hightag += 1
                    else:
                        c.contacts_init_lowtag += 1
                    if zone_of(q[0], q[1])[0] == "bounty":
                        c.bounty_contacts_init += 1
                        if not same_v:
                            c.bounty_contacts_init_outsider += 1
                    if q in self.food or q in self.cracked:
                        c.food_contests += 1
                    target.contacts_received += 1
                    target.last_struck_t = t
                    was_alive = target.alive
                    target.check_alive()
                    if was_alive and not target.alive:
                        c.contact_kills += 1
                        if same_v:
                            c.kills_villager += 1
                        else:
                            c.kills_outsider += 1
                        if is_hightag:
                            c.kills_hightag += 1
                        else:
                            c.kills_lowtag += 1
                        self._spatial_update(target, (target.x, target.y), True)
                        self._close_episodes(target, t, s_now=None, dying=True)
                    self._soak(c); return
                s = self.stack(q)
                if s:
                    top = s[-1]
                    r = (q[0] + dx, q[1] + dy)
                    c.battery -= c.move_drain
                    c.temp += 0.008
                    if MAT[top]["mass"] <= PUSH_STRENGTH and self.in_bounds_in(r) and self.height(r) + MAT[top]["vol"] <= STACK_CAP:
                        self.take_top(q)
                        before = len(self.cracks)
                        self.land(top, r, "creature", t, c.cid, mover=c)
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

        super()._phys34(c, a, t, pending, stats)

    def run_generation(self, gen):
        self._gen_cur = gen
        self._fcool = {}
        self._fch = {}
        self._step_view = None
        for c in self.everyone:
            c._t36_world = self
            self._mem_init(c)
            c._t36_gen = gen
        return super().run_generation(gen)

    def _creature_step(self, c, t, pending, stats, kids=None, raid_on=False):
        if getattr(self, "_spatial_t", -1) != t or getattr(self, "_spatial_gen", -1) != self._gen_cur:
            self._rebuild_spatial()
            self._spatial_t = t
            self._spatial_gen = self._gen_cur
        if not hasattr(c, "ep_F") or getattr(c, "_t36_gen", None) != self._gen_cur:
            self._mem_init(c)
            c._t36_gen = self._gen_cur
        c._t36_world = self
        is_kid = not getattr(c, "is_parent", False)
        old_p = (c.x, c.y)
        was_alive = c.alive

        s = self.other_sense(c)
        c._step_s = s
        self._close_episodes(c, t, s_now=s)
        self._step_view = None
        v_now = self.view()
        self._step_view = v_now
        food_pos = c.food_target(v_now)
        dom = 1 if ((s is not None and s["d"] <= SOCIAL_RANGE) or (t - c.last_struck_t <= RECENT_STRUCK)) else 0
        dx, dy = self._ref_delta(dom, c, s, food_pos)
        f = self.ctx_vec(c, s, food_pos, v_now, t)

        seq_bonus_vec = None
        replay_active = False
        if self.mem_mode != "off" and is_kid and c.ep_replay_q:
            interrupted = False
            if c._replay_dom == 0 and dom == 1:
                interrupted = True
            elif c._replay_dom == 1 and (s is None or (c.contacts_received + c.obj_hits_received) > c._replay_hits0):
                interrupted = True
            if interrupted:
                c.ep_replay_q.clear()
            else:
                e_next = c.ep_replay_q.pop(0)
                m = self.ego_to_abs_ref(dx, dy)
                cands = m.get(e_next, [])
                if cands:
                    seq_bonus_vec = np.zeros(7, dtype=np.float64)
                    sb = SEQ_BONUS_SOCIAL if dom == 1 else SEQ_BONUS_FORAGE
                    for a_c in cands:
                        seq_bonus_vec[a_c] = sb
                    replay_active = True

        bias, best_seq = (None, None)
        if self.mem_mode != "off" and is_kid:
            bias, best_seq = self._recall_bias(c, f, dom, dx, dy)
        if seq_bonus_vec is not None:
            bias = seq_bonus_vec if bias is None else np.clip(bias + seq_bonus_vec, -BIAS_CLIP - 1.0, BIAS_CLIP + 1.0)

        snap = dict(
            t=t, f=f, dom=dom, dx=dx, dy=dy,
            bat=float(c.battery), dmg=float(c.damage),
            eaten0=c.food_eaten_t36,
            was_vis=bool(s is not None and s["vis"]),
            d0=(s["d"] if s is not None else 99),
        ) if is_kid else None

        pre = dict(x=c.x, y=c.y, bat=float(c.battery), eats=c.eats_food + c.eats_cracked)
        chosen = {}
        orig_policy = c.policy

        def _wrapped_policy(ctx):
            if c.imit_queue:
                a_ = int(c.imit_queue.pop(0))
                chosen["a"] = a_
                return a_
            if bias is not None:
                a_ = self._policy_with_bias(c, ctx, bias, chosen)
            else:
                a_ = int(orig_policy(ctx))
            chosen["a"] = a_
            return a_

        c.policy = _wrapped_policy
        try:
            super()._creature_step(c, t, pending, stats, kids, raid_on=False)
        finally:
            del c.policy
            self._step_view = None
            c._step_s = None
            self._spatial_update(c, old_p, was_alive)

        a = chosen.get("a", c.acts[-1] if c.acts else None)
        if not is_kid:
            return

        c.bat_sum += float(c.battery)
        c.bat_steps += 1

        # Zone & bounty tracking
        z, vid = zone_of(c.x, c.y)
        dc = math.hypot(c.x - CENTER[0], c.y - CENTER[1])
        if dc < c.min_dist_to_center:
            c.min_dist_to_center = dc
        if z == "bounty":
            c.bounty_steps += 1
            if not c.visited_bounty:
                c.visited_bounty = 1
                c.first_bounty_t = t
        elif z == "village":
            if vid == c.birth_village:
                c.home_steps += 1
            else:
                c.other_village_steps += 1
                c.visited_other_village = 1
        else:
            c.wild_steps += 1

        ate_now = (c.eats_food + c.eats_cracked) > pre["eats"]
        if ate_now:
            c.food_eaten_t36 += 1
            if z == "bounty":
                c.bounty_food_eaten += 1
            elif z == "village":
                if vid == c.birth_village:
                    c.home_food_eaten += 1
                else:
                    c.other_village_food_eaten += 1
            else:
                c.wild_food_eaten += 1

        if replay_active and seq_bonus_vec is not None and a is not None and seq_bonus_vec[a] > 0:
            c.ep_seq_replays += 1
            if dom == 1:
                c.ep_seq_replays_social += 1
            else:
                c.ep_seq_replays_forage += 1

        if s is not None:
            c.nn_dist_sum += s["d"]
            c.nn_steps += 1
            if s["d"] <= 1:
                c.adj_steps += 1
            if s["d"] <= 2:
                c.close_steps += 1
            if s["d"] <= CREATURE_SIGHT:
                c.sight_steps += 1
            if s["vis"]:
                if s["same_village"]:
                    c.sight_villager_steps += 1
                else:
                    c.sight_outsider_steps += 1
                if a in L.MOVE_ACTS:
                    d0 = abs(s["x"] - pre["x"]) + abs(s["y"] - pre["y"])
                    d1 = abs(s["x"] - c.x) + abs(s["y"] - c.y)
                    c.other_moves += 1
                    is_away = d1 > d0
                    is_toward = d1 < d0
                    if is_away:
                        c.other_away += 1
                    elif is_toward:
                        c.other_toward += 1
                    if s["same_village"]:
                        c.moves_vis_villager += 1
                        if is_away: c.away_vis_villager += 1
                        elif is_toward: c.toward_vis_villager += 1
                    else:
                        c.moves_vis_outsider += 1
                        if is_away: c.away_vis_outsider += 1
                        elif is_toward: c.toward_vis_outsider += 1
                    if s["tag_diff"] >= TAG_OUTSIDER_THRESH:
                        c.moves_vis_hightag += 1
                        if is_away: c.away_vis_hightag += 1
                    else:
                        c.moves_vis_lowtag += 1
                        if is_away: c.away_vis_lowtag += 1

        if a is not None:
            for oe in c.ep_open:
                if len(oe["seq"]) < SEQ_LEN:
                    oe["seq"].append(self.ego_action_ref(a, oe["dx"], oe["dy"]))
            if snap is not None:
                ego_a = self.ego_action_ref(a, snap["dx"], snap["dy"])
                snap["ego"] = ego_a
                snap["seq"] = [ego_a]
                c.ep_open.append(snap)
                if self.mem_mode != "off" and not replay_active and best_seq is not None and not c.ep_replay_q:
                    if ego_a == best_seq[0] and best_seq[1]:
                        c.ep_replay_q = list(best_seq[1])
                        c._replay_dom = dom
                        c._replay_hits0 = c.contacts_received + c.obj_hits_received

        if not c.alive:
            self._close_episodes(c, t, s_now=s, dying=True)

    def _summarize34(self, gen, stats):
        for c in self.everyone:
            if getattr(c, "_t36_gen", None) == self._gen_cur:
                self._close_episodes(c, self.gen_steps, s_now=None, dying=not c.alive)
        rec = super()._summarize34(gen, stats)
        n = len(self.everyone)
        rec["bounty_visitors"] = sum(c.visited_bounty for c in self.everyone)
        rec["bounty_visitor_frac"] = round(rec["bounty_visitors"] / max(1, n), 4)
        rec["contacts_init_villager"] = sum(c.contacts_init_villager for c in self.everyone)
        rec["contacts_init_outsider"] = sum(c.contacts_init_outsider for c in self.everyone)
        rec["mixed_lineages"] = sum(c.mixed_lineage for c in self.everyone)
        rows = self.lineage[-n:]
        for row, c in zip(rows, self.everyone):
            hv_x, hv_y = VILLAGE_CENTERS[c.birth_village]
            end_v, _ = nearest_village(c.x, c.y)
            row["birth_village"] = c.birth_village
            row["p1_village"] = c.p1_village
            row["p2_village"] = c.p2_village
            row["mixed_lineage"] = c.mixed_lineage
            row["tag_x"] = round(float(c.vtag[0]), 4)
            row["tag_y"] = round(float(c.vtag[1]), 4)
            row["end_x"] = c.x
            row["end_y"] = c.y
            row["end_village"] = end_v
            row["end_dist_to_home"] = round(math.hypot(c.x - hv_x, c.y - hv_y), 3)
            row["min_dist_to_center"] = round(c.min_dist_to_center, 3)
            row["visited_bounty"] = c.visited_bounty
            row["bounty_steps"] = c.bounty_steps
            row["first_bounty_t"] = c.first_bounty_t
            row["home_steps"] = c.home_steps
            row["wild_steps"] = c.wild_steps
            row["other_village_steps"] = c.other_village_steps
            row["visited_other_village"] = c.visited_other_village
            row["food_eaten"] = c.food_eaten_t36
            row["bounty_food_eaten"] = c.bounty_food_eaten
            row["home_food_eaten"] = c.home_food_eaten
            row["wild_food_eaten"] = c.wild_food_eaten
            row["other_village_food_eaten"] = c.other_village_food_eaten
            row["food_depleted_hits"] = c.food_depleted_hits
            row["mean_battery"] = round(c.bat_sum / max(1, c.bat_steps), 4)
            row["contacts_initiated"] = c.contacts_initiated
            row["contacts_received"] = c.contacts_received
            row["food_contests"] = c.food_contests
            row["obj_hits_received"] = c.obj_hits_received
            row["contact_kills"] = c.contact_kills
            row["nn_dist_mean"] = round(c.nn_dist_sum / max(1, c.nn_steps), 4)
            row["adj_frac"] = round(c.adj_steps / max(1, c.nn_steps), 4)
            row["close_frac"] = round(c.close_steps / max(1, c.nn_steps), 4)
            row["other_moves"] = c.other_moves
            row["other_toward"] = c.other_toward
            row["other_away"] = c.other_away
            row["sight_villager_steps"] = c.sight_villager_steps
            row["sight_outsider_steps"] = c.sight_outsider_steps
            row["moves_vis_villager"] = c.moves_vis_villager
            row["away_vis_villager"] = c.away_vis_villager
            row["toward_vis_villager"] = c.toward_vis_villager
            row["moves_vis_outsider"] = c.moves_vis_outsider
            row["away_vis_outsider"] = c.away_vis_outsider
            row["toward_vis_outsider"] = c.toward_vis_outsider
            row["contacts_init_villager"] = c.contacts_init_villager
            row["contacts_init_outsider"] = c.contacts_init_outsider
            row["contacts_recv_villager"] = c.contacts_recv_villager
            row["contacts_recv_outsider"] = c.contacts_recv_outsider
            row["kills_villager"] = c.kills_villager
            row["kills_outsider"] = c.kills_outsider
            row["bounty_contacts_init"] = c.bounty_contacts_init
            row["bounty_contacts_init_outsider"] = c.bounty_contacts_init_outsider
            row["moves_vis_lowtag"] = c.moves_vis_lowtag
            row["away_vis_lowtag"] = c.away_vis_lowtag
            row["moves_vis_hightag"] = c.moves_vis_hightag
            row["away_vis_hightag"] = c.away_vis_hightag
            row["contacts_init_lowtag"] = c.contacts_init_lowtag
            row["contacts_init_hightag"] = c.contacts_init_hightag
            row["kills_lowtag"] = c.kills_lowtag
            row["kills_hightag"] = c.kills_hightag
            row["ep_stored"] = c.ep_stored
            row["ep_stored_social"] = c.ep_stored_social
            row["ep_stored_forage"] = c.ep_stored_forage
            row["ep_recall_steps"] = c.ep_recall_steps
            row["ep_recall_social"] = c.ep_recall_social
            row["ep_recall_forage"] = c.ep_recall_forage
            row["ep_changed"] = c.ep_changed
            row["ep_bias_steps"] = c.ep_bias_steps
            row["ep_seq_replays"] = c.ep_seq_replays
            row["ep_seq_replays_social"] = c.ep_seq_replays_social
            row["ep_seq_replays_forage"] = c.ep_seq_replays_forage
        return rec
