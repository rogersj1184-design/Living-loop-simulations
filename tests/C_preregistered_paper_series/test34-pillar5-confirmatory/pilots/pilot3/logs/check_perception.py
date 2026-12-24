"""Unit check: verify dedicated predator perception cleanly distinguishes raiders, nuts (HAZARD), and rock stacks (WALL)."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))
import t33_base as B
import t34p3_world as P
from t33_base import HAZARD, WALL, EMPTY

b1 = np.load(os.path.join(HERE, "..", "code", "B_1.npy"))
w0 = P.pad_b1_params(b1)
assert w0.shape == (4, 42), f"Expected (4,42), got {w0.shape}"
assert np.all(w0[:, 36:] == 0.0), "New predator weights must be zero-initialized"
B.set_params(w0)
B.P4 = True; B.BRAIN_TWO_PARENT = True

w = P.P3World(34399, "p5_on", gens=1)
rng = np.random.default_rng(1)
w.tiles, w.objs, w.nuts, w.food, w.slopes, starts = w.make_world(rng)
w.lean_now = False; w.lean_hidden = set(); w.cracked = set()
w.raiders = []
c = w.cls(B.NB.DIALS, np.random.default_rng(2))
c.reset_body((5, 5), "life")
w.everyone = [c]
c._p3_world = w
c.x, c.y = 5, 5
for dx in range(-3, 4):
    for dy in range(-3, 4):
        p = (5 + dx, 5 + dy)
        w.objs[p] = []
        w.nuts.discard(p); w.food.discard(p); w.cracked.discard(p)
        w.tiles[p[1], p[0]] = EMPTY

body = c.read()
# Case 1: uncracked nut to the East (6, 5)
w.objs[(6, 5)] = []; w.nuts.add((6, 5))
v_nut = w.view()
phi_nut = B.NB.phi_all(c, v_nut, body, None)
assert v_nut[5, 6] == HAZARD, f"Nut tile should be HAZARD, got {v_nut[5, 6]}"
assert np.all(phi_nut[:, 36:] == 0.0), "Nut must not trigger predator channels"

# Case 2: rock stack to the East (6, 5)
w.objs[(6, 5)] = ["rock", "rock"]; w.nuts.discard((6, 5))
v_wall = w.view()
phi_wall = B.NB.phi_all(c, v_wall, body, None)
assert v_wall[5, 6] == WALL, f"Rock stack should be WALL, got {v_wall[5, 6]}"
assert np.all(phi_wall[:, 36:] == 0.0), "Rock stack must not trigger predator channels"

# Case 3: live raider to the East (6, 5), empty terrain underneath
w.objs[(6, 5)] = []
w.raiders = [dict(x=6, y=5, hp=3, alive=True, id=0, slow=0, cool=0)]
v_raid = w.view()
phi_raid = B.NB.phi_all(c, v_raid, body, None)
assert v_raid[5, 6] == EMPTY, f"Raider tile must NOT be painted as HAZARD or WALL, got {v_raid[5, 6]}"
assert phi_raid[1, 36] == 1.0, "pred_vis should be 1.0"
assert phi_raid[1, 37] > 0.8, "pred_prox should be high at d=1"
assert phi_raid[1, 38] == 1.0, "East move pred_dest should be 1.0"
assert phi_raid[1, 39] == 1.0 and phi_raid[3, 39] == -1.0, "pred_closer should be +1 East, -1 West"
assert phi_raid[1, 40] == 1.0, "pred_adj should be 1.0 at d=1"
assert phi_raid[1, 41] == 0.0, "pred_hidden should be 0.0 when visible"

# Case 4: live raider behind opaque cover at (13, 10) with tall rock stack at (7, 5)
w.objs[(7, 5)] = ["rock", "rock", "rock"]
w.raiders = [dict(x=8, y=5, hp=3, alive=True, id=0, slow=0, cool=0)]
v_hid = w.view()
phi_hid = B.NB.phi_all(c, v_hid, body, None)
assert phi_hid[0, 36] == 0.0 and phi_hid[0, 41] == 1.0, "Hidden raider behind opaque stack should set pred_hidden=1, pred_vis=0"

print("PASS: Dedicated predator perception verified.")
print("  Nut   -> tile=", v_nut[5, 6], "(HAZARD), East phi[8,9,36..41]=", phi_nut[1, [8,9,36,37,38,39,40,41]].round(2).tolist())
print("  Stack -> tile=", v_wall[5, 6], "(WALL),   East phi[8,9,36..41]=", phi_wall[1, [8,9,36,37,38,39,40,41]].round(2).tolist())
print("  Raider-> tile=", v_raid[5, 6], "(EMPTY),  East phi[8,9,36..41]=", phi_raid[1, [8,9,36,37,38,39,40,41]].round(2).tolist())
print("  Hidden-> tile=", v_hid[5, 8], "(EMPTY),  North phi[36..41]=", phi_hid[0, [36,37,38,39,40,41]].round(2).tolist())
