import sys, os, time, itertools; os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chemcore as C
from multiprocessing import Pool
from pathlib import Path
H = Path(__file__).resolve().parent.parent
MIDG = {"mild": 0.3, "medium": 1.8, "harsh": 1.0 * 3.3}
HN = list(C.HARSH); WORLDS = ("gauntlet", "body"); NDRAW = 5
def job(a):
    part, hn, wn, d, dt, N = a; h = C.HARSH[hn]; wd = C.world_draw(17000 + 97 * d + 13 * HN.index(hn)); seed = 170000 + 1000 * d + 10 * HN.index(hn) + (wn == "body")
    G = {"open": 0.0, "mid": MIDG[hn], "closed": 6.0}
    if part in ("A", "Afine"):
        lv = [(G[l], b, "closed") for l in ("open", "mid", "closed") for b in (0.0, 1.0)]
        out = {}
        g = np.repeat([x[0] for x in lv], N); b = np.repeat([x[1] for x in lv], N)
        r = C.simulate(N, len(lv), g, b, np.zeros(len(lv) * N), h, seed, wd=wd, body=(wn == "body"), dt=dt)
        ro = C.simulate(N, 1, np.zeros(N), np.ones(N), np.zeros(N), h, seed, wd=wd, body=(wn == "body"), dt=dt, mode="readonly")
        for k in ("live", "alive", "surv", "err", "rec", "tdead", "uavg"):
            out[k] = np.concatenate([r[k].reshape(len(lv), N), ro[k].reshape(1, N)])
        return a, out
    if part == "B":
        ons = [0, 4.75, 14.25, 28.5, 57.0, 1e9]; lv = [(G[l], o) for l in ("open", "mid", "closed") for o in ons]
        g = np.repeat([x[0] for x in lv], N); on = np.repeat([x[1] for x in lv], N)
        r = C.simulate(N, len(lv), g, np.ones(len(lv) * N), on, h, seed + 500, wd=wd, body=(wn == "body"), dt=dt)
        return a, {k: r[k].reshape(len(lv), N) for k in ("live", "alive", "surv", "err", "rec", "tdead")}
    if part == "C":
        bs = np.linspace(0, 3, 31); lv = [(G[l], b) for l in ("open", "mid", "closed") for b in bs]
        g = np.repeat([x[0] for x in lv], N); b = np.repeat([x[1] for x in lv], N)
        r = C.simulate(N, len(lv), g, b, np.zeros(len(lv) * N), h, seed + 900, wd=wd, body=(wn == "body"), dt=dt)
        return a, {k: r[k].reshape(len(lv), N) for k in ("live", "alive", "err")}
if __name__ == "__main__":
    jobs = [("A", hn, wn, d, 0.025, 400) for hn in HN for wn in WORLDS for d in range(NDRAW)]
    jobs += [("B", hn, wn, d, 0.025, 400) for hn in HN for wn in WORLDS for d in range(NDRAW)]
    jobs += [("C", hn, wn, d, 0.025, 300) for hn in HN for wn in WORLDS for d in range(3)]
    jobs += [("Afine", hn, wn, d, 0.00625, 200) for hn in HN for wn in WORLDS for d in range(2)]
    jobs.sort(key=lambda j: {"C": 0, "B": 1, "Afine": 2, "A": 3}[j[0]])
    t0 = time.time(); res = {}
    with Pool(6) as pool:
        for a, out in pool.imap_unordered(job, jobs):
            for k, v in out.items(): res["/".join(map(str, a[:4])) + "/" + k] = v
            print(a[:4], "%.0fs" % (time.time() - t0), flush=True)
    np.savez_compressed(H / "raw17.npz", **res); print("total %.0fs" % (time.time() - t0))
