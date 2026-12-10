#!/usr/bin/env python3
"""CONFIRMATORY data (run only after PLAN.md was written and hashed).
Fresh world seed 27001 (never used in fitting) at mild d=0.03, medium d=0.06 and a HELD-OUT world d=0.045 (no fitting data at this harshness).
100 new mixed configurations per world, sampled with rng seed 27002; each must differ from the default loop (g=0.5,p=1,tau=0,ncov=20) on >= 2 settings
(so none is a Test 15 single-axis configuration). M=300 creatures per configuration.
Secondary sanity cells (not in the primary analysis): open loop (no action), yoked replay, random actions, per world."""
import numpy as np
from pathlib import Path
from lm_sim import K
from lm_run import run_cells
D = Path(__file__).resolve().parent.parent / "data"
r = np.random.default_rng(27002); cells = []
for d in (0.03, 0.06, 0.045):
    n = 0
    while n < 100:
        c = dict(world_seed=27001, d=d, g=float(r.uniform(0, 1)), p=float(r.uniform(0.3, 1)), tau=int(r.integers(0, 7)),
                 ncov=int(K if r.random() < 0.6 else r.integers(14, 20)), tag="validate_mix")
        off = (abs(c["g"] - 0.5) > 1e-9) + (c["p"] < 1) + (c["tau"] != 0) + (c["ncov"] != K)
        if off >= 2: cells.append(c); n += 1
run_cells(cells, 300, D / "validate.npz")
ctrl = [dict(world_seed=27001, d=d, g=0, p=1, tau=0, ncov=K, mode=mo, tag="ctrl_" + mo) for d in (0.03, 0.06, 0.045) for mo in ("none", "yoked", "random")]
run_cells(ctrl, 300, D / "validate_controls.npz")
