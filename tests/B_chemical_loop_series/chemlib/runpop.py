"""Runner for population Tests 19-21. usage: runpop.py TEST DRAW DT NVILL TEND OUT"""
import sys, os, time, json; os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, popcore as PC
TEST, DRAW, DT, NV, TEND, OUT = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
r = np.random.default_rng([int(TEST), DRAW, 5])
if TEST == "20":
    CONDS = [("LOOP-FULL", 6, 0.3, 1, 1), ("LOOP-BODY", 6, 0.3, 1, 0), ("LOOP-MIND", 6, 0.3, 0, 1), ("LOOP-NONE", 6, 0.3, 0, 0), ("OPEN-BODY", 0, 0, 1, 0), ("OPEN-NONE", 0, 0, 0, 0)]
    SEV = float(os.environ.get("SEV", 2.5)); order = np.concatenate([r.permutation(4) for _ in range(int(TEND // 1000) + 1)]); sevv = r.uniform(0.85, 1.15, NV)
    C = len(CONDS); V = C * NV; sev = np.tile(sevv, C) * SEV
    def world(t):
        reg = order[int(t // 250)]
        T = 300.0 + (8 * sev if reg == 1 else (-8 * sev if reg == 3 else 0 * sev)); fin = np.full(V, 0.6) if reg == 3 else np.ones(V)
        pin = 1.0 * sev if reg == 2 else np.zeros(V); return dict(T=T, fin=fin, pin=pin)
    cfg = dict(g=np.repeat([c[1] for c in CONDS], NV).astype(float), beta=np.repeat([c[2] for c in CONDS], NV).astype(float),
               inherit_body=np.repeat([c[3] for c in CONDS], NV).astype(bool), inherit_mind=np.repeat([c[4] for c in CONDS], NV).astype(bool),
               inherit_sq=np.full(V, 2), sq_fixed=np.ones(V, bool), xvert=np.ones(V, bool), xhgt=np.zeros(V))
    meta = dict(order=order.tolist(), sev=sevv.tolist())
elif TEST == "19":
    CONDS = [("FULL", 6, 2, 0), ("HUNCH", 6, 1, 0), ("NOINH", 6, 0, 0), ("NOLOOP", 0, 2, 0), ("NOACT", 6, 2, 1)]
    C = len(CONDS); V = C * NV; ph = r.uniform(0, 2 * np.pi)
    shocks = []
    for v in range(NV):
        sv = []
        for w0 in (500, 1000, 1500):
            if r.random() < 0.6: a = r.uniform(w0, w0 + 460); sv.append((a, a + 40, "heat" if r.random() < 0.5 else "lean"))
        shocks.append(sv)
    heat = np.zeros((int(TEND) + 1, NV)); lean = np.zeros((int(TEND) + 1, NV))
    for v, sv in enumerate(shocks):
        for a, b2, k in sv: (heat if k == "heat" else lean)[int(a):int(b2), v] = 1
    heat = np.tile(heat, (1, C)); lean = np.tile(lean, (1, C))
    def world(t):
        ti = int(t); T = 300.0 + 6 * np.sin(2 * np.pi * t / 500 + ph) + 14 * heat[ti]
        fin = (1 - 0.3 * t / 2000) * (1 + 0.15 * np.sin(2 * np.pi * t / 500 + ph + 1)) * (1 - 0.6 * lean[ti]); return dict(T=T, fin=fin)
    cfg = dict(g=np.repeat([c[1] for c in CONDS], NV).astype(float), beta=np.zeros(V), inherit_body=np.ones(V, bool), inherit_mind=np.zeros(V, bool),
               inherit_sq=np.repeat([c[2] for c in CONDS], NV), sq_fixed=np.repeat([c[3] for c in CONDS], NV).astype(bool), xvert=np.ones(V, bool), xhgt=np.zeros(V),
               het_body=np.zeros(V))
    meta = dict(shocks=shocks)
elif TEST == "21":
    CONDS = [("BOTH-h0.3", 6, 1, 0.3), ("BOTH-h0.03", 6, 1, 0.03), ("VERT", 6, 1, 0.0), ("HGT-h0.3", 6, 0, 0.3), ("HGT-h0.03", 6, 0, 0.03), ("NEITHER", 6, 0, 0.0), ("BOTH-NOLOOP-h0.03", 0, 1, 0.03)]
    C = len(CONDS); V = C * NV; ph = r.uniform(0, 2 * np.pi); tsw = np.tile(500 + r.uniform(-50, 50, NV), C)
    def world(t):
        after = t >= tsw; T = 300.0 + 4 * np.sin(2 * np.pi * t / 300 + ph)
        return dict(T=np.broadcast_to(T, (V,)), fin=np.where(after, 0.15, 1.0), fin2=np.where(after, 1.0, 0.0))
    cfg = dict(g=np.repeat([c[1] for c in CONDS], NV).astype(float), beta=np.zeros(V), inherit_body=np.ones(V, bool), inherit_mind=np.zeros(V, bool),
               inherit_sq=np.full(V, 2), sq_fixed=np.ones(V, bool), xvert=np.repeat([c[2] for c in CONDS], NV).astype(bool), xhgt=np.repeat([c[3] for c in CONDS], NV).astype(float),
               het_body=np.zeros(V))
    meta = dict(tsw=tsw[:NV].tolist())
t0 = time.time(); rec = PC.run(V, 512, TEND, world, cfg, int(TEST) * 1000 + DRAW, dt=DT)
np.savez_compressed(OUT, conds=np.array([c[0] for c in CONDS]), nv=NV, meta=json.dumps(meta), **rec)
print(TEST, DRAW, DT, "done %.0fs" % (time.time() - t0), flush=True)
