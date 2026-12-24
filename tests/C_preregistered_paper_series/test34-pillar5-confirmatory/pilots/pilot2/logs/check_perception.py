# PILOT check: confirm raiders are painted as WALL (not HAZARD) and nuts remain HAZARD; compare p5_off behaviour
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))
import numpy as np, t33_base as B, t34p2_world as P, t34_world as T
from t33_base import HAZARD, WALL
B.set_params(np.load(os.path.join(os.path.dirname(__file__), "..", "code", "B_1.npy")))
B.P4 = True; B.BRAIN_TWO_PARENT = True
w = P.P2World(34201, "p5_off", gens=1)
orig = P.P2World._raiders_act
cnt = dict(raider_tiles_WALL=0, raider_tiles_HAZARD=0, raider_tiles_other=0, checks=0)
def act(self, t):
    v = self.view()
    for r in self.raiders:
        if r["alive"]:
            x = int(v[r["y"], r["x"]]); cnt["checks"] += 1
            cnt["raider_tiles_WALL" if x == WALL else "raider_tiles_HAZARD" if x == HAZARD else "raider_tiles_other"] += 1
    return orig(self, t)
P.P2World._raiders_act = act
w.run()
print(cnt)
