# POST-HOC (not pre-registered): two extra harshness levels on the gain axis to check how the threshold scales with drift, since d=0.10 turned out unlivable even for the nominal loop.
import numpy as np
from sim15 import *
out = {}
for d in (0.045, 0.08):
    W = world(15001, d); cu = curve("gain", levels_for("gain"), W)
    for k, v in cu.items(): out[f"{d}/{k}"] = v.astype(np.float32)
np.savez_compressed(ROOT / "raw15_extra.npz", **out); print("done")
