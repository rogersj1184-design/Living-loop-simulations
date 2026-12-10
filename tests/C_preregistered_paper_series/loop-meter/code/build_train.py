#!/usr/bin/env python3
"""EXPLORATORY / FITTING data (used to choose and fit the LCI; never used for validation).
Part 1: exact rerun of Test 15's single-axis sweeps (world seed 15001, mild d=0.03 and medium d=0.06, M=500), now with behaviour recorded.
Part 2: 40 exploratory mixed configurations per world (world seed 26001, M=300), sampled with rng seed 26002."""
import numpy as np, sys
from pathlib import Path
from lm_sim import TAUMAX, K, GMAX, G0
from lm_run import run_cells
D = Path(__file__).resolve().parent.parent / "data"
cells = []
for d in (0.03, 0.06):
    for c in np.linspace(0, 1, 41): cells.append(dict(world_seed=15001, d=d, g=GMAX * c, p=1.0, tau=0, ncov=K, tag="t15_gain"))
    for c in np.linspace(0, 1, 41): cells.append(dict(world_seed=15001, d=d, g=G0, p=float(c), tau=0, ncov=K, tag="t15_reliability"))
    for j in range(TAUMAX, -1, -1): cells.append(dict(world_seed=15001, d=d, g=G0, p=1.0, tau=j, ncov=K, tag="t15_delay"))
    for n in range(K + 1): cells.append(dict(world_seed=15001, d=d, g=G0, p=1.0, tau=0, ncov=n, tag="t15_coverage"))
run_cells(cells, 500, D / "train_t15.npz")
r = np.random.default_rng(26002); cells = []
for d in (0.03, 0.06):
    for i in range(40):
        cells.append(dict(world_seed=26001, d=d, g=float(r.uniform(0, 1)), p=float(r.uniform(0.3, 1)), tau=int(r.integers(0, 7)),
                          ncov=int(K if r.random() < 0.6 else r.integers(14, 20)), tag="explore_mix"))
run_cells(cells, 300, D / "train_mix.npz")
