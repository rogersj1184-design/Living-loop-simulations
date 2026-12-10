import sys, time; sys.path.insert(0, '.')
import numpy as np, itertools, sim16 as S
from pathlib import Path
H = Path(__file__).resolve().parent.parent; N = 400; NL = 33
out = {}; T0 = time.time()
def put(key, r, shape=None):
    for o in ("live", "alive", "surv", "err", "rec", "uavg", "flux", "phase"):
        a = r[o]; a = a.mean(1) if a.ndim == 2 else a; out[f"{key}/{o}"] = a.reshape(shape) if shape else a
def batch(h, seed, g=None, p=None, tau=None, cov=None, Lv=None, **kw):
    R = Lv * N
    rep = lambda x, d: np.repeat(np.asarray(x, float), N) if x is not None else np.full(R, d)
    covA = np.repeat(np.asarray(cov, bool), N, axis=0) if cov is not None else np.ones((R, 3), bool)
    return S.simulate(R, rep(g, 6.0), rep(p, 1.0), rep(tau, 0.0), covA, h, seed, N, **kw)
cs = np.linspace(0, 1, NL)
for hi, (hn, h) in enumerate(S.HARSH.items()):
    sd = 16000 + 100 * hi
    for ax in ("gain", "reliability", "delay"):
        kw = dict(gain=dict(g=12 * cs), reliability=dict(p=cs), delay=dict(tau=8 * (1 - cs)))[ax]
        r = batch(h, sd, Lv=NL, **kw); put(f"{hn}/{ax}", r, (NL, N)); out[f"{hn}/{ax}/levels"] = cs
        print(hn, ax, "done %.0fs" % (time.time() - T0), flush=True)
    subs = list(itertools.product([0, 1], repeat=3)); r = batch(h, sd, cov=subs, Lv=8); put(f"{hn}/coverage", r, (8, N))
    out[f"{hn}/coverage/subsets"] = np.array(subs); out[f"{hn}/coverage/levels"] = np.array([sum(s) / 3 for s in subs])
    print(hn, "coverage done %.0fs" % (time.time() - T0), flush=True)
    # controls
    ref = batch(h, sd + 1, Lv=1, record_u=True); put(f"{hn}/ctrl_closed_ref", ref)
    ucs = ref.pop("ucs"); umean = ref["umean_t"]; ubar = ucs.mean((0, 1))
    def ctrl(name, **kw):
        r = batch(h, sd + 2, Lv=1, g=[0.0], **kw); put(f"{hn}/ctrl_{name}", r); print(hn, name, "L %.3f alive %.3f" % (r["live"].mean(), r["alive"].mean()), flush=True)
    ctrl("yoked", mode="seq", useq=ucs)
    ctrl("fixed_mean", mode="fixed", ufix=ubar)
    ctrl("ff_schedule", mode="seq", useq=ucs.mean(1))
    ctrl("fixed3", mode="fixed", ufix=np.full(3, 3.0))
    ctrl("fixed_max", mode="fixed", ufix=np.full(3, 6.0))
    ctrl("open_none", mode="fixed", ufix=np.full(3, 1.0))
    out[f"{hn}/ctrl_ubar"] = ubar
    print(hn, "controls done %.0fs" % (time.time() - T0), flush=True)
# Part C: single perturbation types, gain axis, medium
hn, h = "medium", S.HARSH["medium"]
N_save = N; N = 200
for ev in ("heat", "starve", "poison", "cold"):
    S.ACTIVE = {ev}; r = batch(h, 16500, g=12 * cs, Lv=NL); put(f"partC/{ev}", r, (NL, N)); print("partC", ev, "%.0fs" % (time.time() - T0), flush=True)
S.ACTIVE = {"heat", "starve", "poison", "cold"}
np.savez_compressed(H / "raw16.npz", **out)
print("total %.0fs" % (time.time() - T0))
