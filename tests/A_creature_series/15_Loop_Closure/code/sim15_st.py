#!/usr/bin/env python3
"""Test 15 Part B: self-tracking (running estimate of own drift, used to anticipate) x loop, onset ages, tracking-strength dial."""
import time
import numpy as np
from sim15 import *

ETA = 0.1


def simulate_st(W, g=0.0, beta=0.0, t_on=0, p=1.0, tau=0, ncov=K, readonly=False):
    x = W["x0"].copy(); dead = np.zeros(M, bool); dtime = np.full(M, float(T)); err = np.zeros(M)
    hist = [x.copy()] * (tau + 1); cov = np.zeros(K, bool); cov[:ncov] = True
    dhat = np.zeros((M, K)); xprev = x.copy(); uprev = np.zeros((M, K)); alive240 = None
    for t in range(T):
        sensed = hist[-(tau + 1)]; u = np.where((W["fire"][t] < p) & cov[None, :], -g * sensed, 0.0)
        if beta > 0 and t >= t_on:
            sample = xprev - x + uprev; dhat = dhat + ETA * (sample - dhat)
            if not readonly: u = u + beta * dhat * cov[None, :]
        u = np.clip(u, -UMAX, UMAX)
        xprev = x.copy(); uprev = u
        x = x - drift_t(W, t) + W["noise"][t] + u
        if t == PERT_T: x = x + W["pert"]
        newdead = (~dead) & (np.abs(x).max(1) > XD); dtime[newdead] = t; dead |= newdead
        x = np.where(dead[:, None], np.clip(x, -XD, XD), x)
        err += np.where(dead, 1.0, np.sqrt((x ** 2).mean(1)))
        hist.append(x.copy()); hist = hist[-(TAUMAX + 2):]
        if t == 239: alive240 = ~dead.copy()
        if t == REC_T: rec = (~dead) & (np.abs(x).max(1) < REC_BAND)
    alive = ~dead; E = err / T
    L = (alive.astype(float) + rec.astype(float) + (1 - np.minimum(1.0, E / 0.5))) / 3.0
    return dict(alive=alive.astype(np.float32), surv=(dtime / T).astype(np.float32), err=E.astype(np.float32), rec=rec.astype(np.float32), live=L.astype(np.float32), alive240=alive240.astype(np.float32))


if __name__ == "__main__":
    t0 = time.time(); out = {}; SEED = 15001
    ONS = [20, 60, 120, 240]; BETAS = np.linspace(0, 1, 41); SWEEP = np.arange(0, 401, 20)
    for hn, d in HARSH.items():
        W = world(SEED, d); lv = {"open": 0.0, "mid": 3.7 * d, "full": G0}
        for ln, g in lv.items():
            def put(key, r):
                for k, v in r.items(): out[f"{hn}/{ln}/{key}/{k}"] = v
            put("off", simulate_st(W, g=g)); put("on0", simulate_st(W, g=g, beta=1.0, t_on=0))
            for to in ONS: put(f"on{to}", simulate_st(W, g=g, beta=1.0, t_on=to))
            if ln == "open": put("readonly", simulate_st(W, g=0.0, beta=1.0, t_on=0, readonly=True))
            cu = [simulate_st(W, g=g, beta=b, t_on=0) for b in BETAS]
            for k in cu[0]: out[f"{hn}/{ln}/beta/{k}"] = np.stack([r[k] for r in cu])
            cu = [simulate_st(W, g=g, beta=1.0, t_on=int(to)) if to < 400 else simulate_st(W, g=g) for to in SWEEP]
            for k in cu[0]: out[f"{hn}/{ln}/sweep/{k}"] = np.stack([r[k] for r in cu])
        out[f"{hn}/gmid"] = np.array([3.7 * d]); print(hn, f"{time.time()-t0:.0f}s", flush=True)
    out["betas"] = BETAS; out["sweep_ticks"] = SWEEP
    np.savez_compressed(ROOT / "raw15_st.npz", **out); print(f"done {time.time()-t0:.0f}s")
