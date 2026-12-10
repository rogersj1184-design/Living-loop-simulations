"""Numerical-convergence check (added AFTER the main run, after noticing absurd food-flux values for FIXED-MAX: explicit-Euler instability at dt=0.025
when u is near 6). Re-runs a subset of the main experiment at dt=0.00625 (4x finer), N=200, every second dial level."""
import sys, time; sys.path.insert(0, '.')
import numpy as np, sim16 as S
from pathlib import Path
H = Path(__file__).resolve().parent.parent; S.DT = 0.00625; N = 200; cs = np.linspace(0, 1, 33)[::2]; NL = len(cs); out = {}; T0 = time.time()
def run(h, seed, **kw):
    R = NL * N; rep = lambda x, d: np.repeat(np.asarray(x, float), N) if x is not None else np.full(R, d)
    return S.simulate(R, rep(kw.get("g"), 6.0), rep(kw.get("p"), 1.0), rep(kw.get("tau"), 0.0), np.ones((R, 3), bool), h, seed, N)
for hi, (hn, h) in enumerate(S.HARSH.items()):
    for ax in ("gain", "reliability", "delay"):
        kw = dict(gain=dict(g=12 * cs), reliability=dict(p=cs), delay=dict(tau=8 * (1 - cs)))[ax]
        r = run(h, 17000 + 100 * hi, **kw)
        for o in ("live", "alive", "uavg", "flux"): a = r[o]; a = a.mean(1) if a.ndim == 2 else a; out[f"{hn}/{ax}/{o}"] = a.reshape(NL, N)
        out[f"{hn}/{ax}/levels"] = cs; print(hn, ax, "%.0fs" % (time.time() - T0), flush=True)
    for nm, uf in (("fixed_max", 6.0), ("fixed3", 3.0)):
        r = S.simulate(400, np.zeros(400), np.ones(400), np.zeros(400), np.ones((400, 3), bool), h, 17050 + 100 * hi, 400, mode="fixed", ufix=np.full(3, uf))
        for o in ("live", "alive", "uavg", "flux"): a = r[o]; out[f"{hn}/ctrl_{nm}/{o}"] = a.mean(1) if a.ndim == 2 else a
        print(hn, nm, "L %.3f alive %.3f flux %.3f" % (r["live"].mean(), r["alive"].mean(), r["flux"].mean()), flush=True)
np.savez_compressed(H / "raw16_conv.npz", **out); print("total %.0fs" % (time.time() - T0))
