#!/usr/bin/env python3
"""Run a list of loop configurations and save per-creature outcomes + behavioural measures."""
import sys, json, time
import numpy as np
from lm_sim import world, simulate, probe_world, K, G0
from lm_measures import measure


def run_cells(cells, M, out_path):
    """cells: list of dicts(world_seed, d, g, p, tau, ncov, mode, tag). Worlds are cached per (seed,d)."""
    rows = {k: [] for k in ["cell", "alive", "surv", "tau_hat", "g_hat", "duty", "C", "D_mean", "D_max", "MI", "nalive"]}
    meta = []; Wc = {}; t0 = time.time()
    for ci, c in enumerate(cells):
        key = (c["world_seed"], c["d"])
        if key not in Wc: Wc = {key: (world(c["world_seed"], c["d"], M), probe_world(c["world_seed"], M))}
        W, Wp = Wc[key]
        mode = c.get("mode", "loop")
        if mode in ("yoked", "random"):
            W2 = world(c["world_seed"] + 1, c["d"], M); _, _, U2 = simulate(W2, g=G0)
            kw = dict(mode="yoked", replay=U2) if mode == "yoked" else dict(mode="random", rms=float(np.sqrt((U2 ** 2).mean())))
        else:
            kw = dict(g=c["g"], p=c["p"], tau=int(c["tau"]), ncov=int(c["ncov"]), mode=mode)
        out, Xw, Uw = simulate(W, **kw)                       # real life: outcome
        _, Xp, Up = simulate(Wp, xd=1e9, **kw)                 # probe: measurement
        m = measure(Xp, Up, Wp["x0"], np.full(M, 400.0), out["dtime"], Xw, Uw, W["x0"])
        rows["cell"].append(np.full(M, ci)); rows["alive"].append(out["alive"]); rows["surv"].append(out["surv"])
        for k in m: rows[k].append(m[k])
        meta.append(c)
        if ci % 20 == 0: print(ci, len(cells), f"{time.time()-t0:.0f}s", flush=True)
    np.savez_compressed(out_path, **{k: np.concatenate(v).astype(np.float32) for k, v in rows.items()})
    json.dump(meta, open(str(out_path).replace(".npz", "_cells.json"), "w"), indent=0)
    print("done", out_path, f"{time.time()-t0:.0f}s")
