import re

# 1. living_loop_t17.py
p = "/workspace/test36-multivillage-pilot/code/living_loop_t17.py"
s = open(p).read()
s = re.sub(r"SIZE = 18[^\n]*", "SIZE = 50   # Test 36 Pilot: 50x50 grid = 48x48 interior (2,304 tiles)", s, count=1)
s = s.replace(
    "self.known = np.full((SIZE, SIZE), -1, dtype=int)  # place memory",
    "self.known = np.full((SIZE, SIZE), -1, dtype=int)  # place memory\n        self._known_food = set()",
    1,
)
s = s.replace(
    "self.known[:] = -1",
    "self.known[:] = -1\n        self._known_food = set()",
    1,
)
old_rem = "    def _remembered(self, typ):\n        ys, xs = np.where(self.known == typ)\n        return list(zip(xs.tolist(), ys.tolist()))"
new_rem = "    def _remembered(self, typ):\n        if typ == FOOD and hasattr(self, '_known_food'):\n            return list(self._known_food)\n        ys, xs = np.where(self.known == typ)\n        return list(zip(xs.tolist(), ys.tolist()))"
assert old_rem in s, "old_rem not found"
s = s.replace(old_rem, new_rem, 1)
open(p, "w").write(s)

# 2. t26_brains.py
p2 = "/workspace/test36-multivillage-pilot/code/t26_brains.py"
s2 = open(p2).read()
old_wm = """    def write_map(self, tiles):
        if self.P["loop"] and self.P["memory"]:
            self.known[self.y, self.x] = L.tile_at(tiles, self.x, self.y)
            for dx, dy in DIRS:
                nx, ny = self.x + dx, self.y + dy
                if L.in_bounds(nx, ny):
                    self.known[ny, nx] = L.tile_at(tiles, nx, ny)
            self.visits[self.y, self.x] += 1"""
new_wm = """    def write_map(self, tiles):
        if self.P["loop"] and self.P["memory"]:
            kf = getattr(self, "_known_food", None)
            t0 = L.tile_at(tiles, self.x, self.y)
            self.known[self.y, self.x] = t0
            if kf is not None:
                if t0 == FOOD: kf.add((self.x, self.y))
                else: kf.discard((self.x, self.y))
            for dx, dy in DIRS:
                nx, ny = self.x + dx, self.y + dy
                if L.in_bounds(nx, ny):
                    tn = L.tile_at(tiles, nx, ny)
                    self.known[ny, nx] = tn
                    if kf is not None:
                        if tn == FOOD: kf.add((nx, ny))
                        else: kf.discard((nx, ny))
            self.visits[self.y, self.x] += 1"""
assert old_wm in s2, "old_wm not found"
open(p2, "w").write(s2.replace(old_wm, new_wm, 1))

# 3. t33_base.py
p3 = "/workspace/test36-multivillage-pilot/code/t33_base.py"
s3 = open(p3).read()
s3 = s3.replace("GROUP = 8", "GROUP = 80   # Test 36 Pilot: 5 villages x 16 offspring", 1)
s3 = s3.replace("GEN_STEPS = 400", "GEN_STEPS = 500   # Test 36 Pilot: 500 steps", 1)
s3 = re.sub(
    r"N_FOOD, N_NUT, N_ROCK, N_STICK, N_HEAT, N_COLD, N_SLOPE = [^\n]*",
    "N_FOOD, N_NUT, N_ROCK, N_STICK, N_HEAT, N_COLD, N_SLOPE = 150, 8, 50, 150, 12, 12, 60",
    s3,
    count=1,
)
s3 = re.sub(r"N_NUT_P3 = \d+", "N_NUT_P3 = 100", s3, count=1)
s3 = re.sub(r"LEAN_FOOD_TILES = \d+", "LEAN_FOOD_TILES = 150", s3, count=1)
open(p3, "w").write(s3)
print("Patched cleanly!")
