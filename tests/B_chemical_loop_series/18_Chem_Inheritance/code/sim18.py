#!/usr/bin/env python3
"""Test 18 - protocell lineages with use-it-or-lose-it inherited regulator marks ('hunch'), 1000+ generations (chemical analogue of Test 14).
Each protocell lives L=60 time units in a switching substrate environment: every time unit one of 6 substrates is present (random).
It expresses 6 enzymes; which enzyme it makes for the substrate present is set by competitive regulator binding (Boltzmann/softmax of
binding strengths BETA*(Q + H)). ONE (substrate a*, enzyme b*) pair feeds a 3-step pathway (mean delay 3, 20% leak) whose product is
biomass (yield R, drifting). In-life 'learning loop' = product-stabilised regulatory links: dQ = ALPHA_Q*phi*Elig*(R - Q), where Elig is a
decaying record (tau 3) of which links were recently expressed. H = inherited, long-lived regulatory marks (epigenetic); Q is never
passed on directly. Asexual division: one parent per daughter, chosen in proportion to biomass (+floor) or uniformly (NOSEL).
Integrated with explicit Euler, dt=0.25 (checked at 0.0625)."""
import argparse, json, time
from pathlib import Path
import numpy as np
O = A = 6; L = 60.0; N = 64; G = 1200
BETA = 2.5; ALPHA_Q = 3.0; KCAT = 1.0; TAU = 1.0; LEAK_KEEP = 0.8; TAU_E = 3.0; PTHR = 0.5
R0 = 1.0; R_SD = 0.02; R_LO, R_HI = 0.6, 1.4
ETA = 0.08; DELTA = 0.06; HMAX = 3.0; NOISE = 0.02; N0 = 1.0
MUT_P = 0.05; MUT_SD = 0.4; SEL_FLOOR = 0.05
FIRST_CHANGE = 300; GAP_LO, GAP_HI = 200, 350
ALL = ["USE", "PLAIN", "NONE", "GENETIC", "SHUFFLED", "USE-NOSEL", "USE-NOLOOP", "GENETIC-NOLOOP"]

def schedule(i, g_total, seed0):
    rng = np.random.default_rng([seed0, 1, i]); pairs = []; times = []
    cur = (int(rng.integers(O)), int(rng.integers(A))); pairs.append(cur); times.append(0); t = FIRST_CHANGE
    while t < g_total:
        while True:
            new = (int(rng.integers(O)), int(rng.integers(A)))
            if new != cur: break
        cur = new; pairs.append(cur); times.append(t); t += int(rng.integers(GAP_LO, GAP_HI + 1))
    Rw = np.clip(R0 + np.cumsum(rng.normal(0, R_SD, g_total)), R_LO, R_HI)
    return times, pairs, Rw

def softmax(x):
    x = x - x.max(-1, keepdims=True); e = np.exp(x); return e / e.sum(-1, keepdims=True)

def run(n_lin, g_total, seed0, conds, dt=0.25, eta=ETA, delta=DELTA):
    rng = np.random.default_rng([seed0, 7, sum(ord(ch) for ch in ",".join(conds)) % 10007]); C = len(conds); R = C * n_lin
    cond_of = np.repeat(np.arange(C), n_lin); lin_of = np.tile(np.arange(n_lin), C); cname = [conds[c] for c in cond_of]
    sched = [schedule(i, g_total, seed0) for i in range(n_lin)]
    donor = np.arange(R)
    if "SHUFFLED" in conds:
        assert "USE" in conds; ur = conds.index("USE") * n_lin
        for r in range(R):
            if cname[r] == "SHUFFLED": donor[r] = ur + (lin_of[r] + 1) % n_lin
    sel = np.array([not c.endswith("NOSEL") for c in cname]); kind = np.array([c.split("-")[0] if c != "USE-NOSEL" else "USE" for c in cname])
    learn = np.array([0.0 if c.endswith("NOLOOP") else ALPHA_Q for c in cname])[:, None, None, None]
    H = np.zeros((R, N, O, A)); ri = np.arange(R)[:, None]
    keys = ("P", "S", "Pold", "Sold", "tfirst", "frac", "fit", "absH_other")
    out = {k: np.full((g_total, R), np.nan, np.float32) for k in keys}; epoch = np.zeros((g_total, n_lin), int)
    nst = int(round(L / dt)); spu = int(round(1 / dt)); Rr = np.arange(R)
    for g in range(g_total):
        ep = np.array([max(k for k, t in enumerate(sched[i][0]) if t <= g) for i in range(n_lin)]); epoch[g] = ep
        os_ = np.array([sched[i][1][ep[i]][0] for i in range(n_lin)])[lin_of]; as_ = np.array([sched[i][1][ep[i]][1] for i in range(n_lin)])[lin_of]
        Rw = np.array([sched[i][2][g] for i in range(n_lin)])[lin_of]
        has_old = (ep > 0)[lin_of]
        po = np.array([sched[i][1][max(ep[i] - 1, 0)][0] for i in range(n_lin)])[lin_of]; pa = np.array([sched[i][1][max(ep[i] - 1, 0)][1] for i in range(n_lin)])[lin_of]
        def PS(o, a):
            Ho = H[Rr, :, o, :]; pr = softmax(BETA * Ho); P = pr[Rr, :, a].mean(1)
            m = np.ones((R, A), bool); m[Rr, a] = False; S = (Ho[Rr, :, a] - (Ho * m[:, None, :]).sum(-1) / (A - 1)).mean(1); return P, S
        out["P"][g], out["S"][g] = PS(os_, as_); Po, So = PS(po, pa); Po[~has_old] = np.nan; So[~has_old] = np.nan; out["Pold"][g] = Po; out["Sold"][g] = So
        flat = H.reshape(R, N, -1); keep = np.ones((R, O * A), bool); keep[Rr, os_ * A + as_] = False
        out["absH_other"][g] = (np.abs(flat) * keep[:, None, :]).sum((1, 2)) / (N * (O * A - 1))
        # ---- life (continuous kinetics) ----
        Q = np.zeros((R, N, O, A)); El = np.zeros((R, N, O, A)); cnt = np.zeros((R, N, O, A)); e = np.zeros((R, N, A))
        p1 = np.zeros((R, N)); p2 = np.zeros((R, N)); p3 = np.zeros((R, N)); B = np.zeros((R, N)); cum = np.zeros((R, N)); tfirst = np.full((R, N), L)
        bsel = as_[:, None]
        for i in range(nst):
            if i % spu == 0: k = rng.integers(0, O, (R, N)); oh = np.zeros((R, N, O)); np.put_along_axis(oh, k[..., None], 1.0, 2); match = (k == os_[:, None])
            sig = softmax(BETA * (np.take_along_axis(Q, k[..., None, None], 2)[:, :, 0] + np.take_along_axis(H, k[..., None, None], 2)[:, :, 0]))
            e += (sig - e) * dt
            v = KCAT * np.take_along_axis(e, bsel[..., None].repeat(N, 1), 2)[..., 0] * match
            p1 += (v - p1 / TAU) * dt; p2 += (p1 - p2) / TAU * dt; p3 += (p2 - p3) / TAU * dt
            phi = LEAK_KEEP * p3 / TAU; B += Rw[:, None] * phi * dt; cum += phi * dt
            tfirst = np.where((cum >= PTHR) & (tfirst >= L), (i + 1) * dt, tfirst)
            act = oh[..., None] * sig[:, :, None, :]
            El += (act - El / TAU_E) * dt; cnt += act * dt
            Q += learn * (phi[..., None, None] * El * (Rw[:, None, None, None] - Q)) * dt
        out["tfirst"][g] = tfirst.mean(1); out["frac"][g] = (tfirst < L).mean(1); out["fit"][g] = B.mean(1)
        # ---- division / inheritance ----
        w = np.where(sel[:, None], B + SEL_FLOOR, 1.0); cdf = np.cumsum(w, 1); cdf /= cdf[:, -1:]
        par = np.minimum((rng.random((R, N, 1)) > cdf[:, None, :]).sum(-1), N - 1)
        Hp = H.reshape(R, N, -1); Qf = Q.reshape(R, N, -1); use = np.tanh(np.maximum(Qf, 0)) * np.minimum(1.0, cnt.reshape(R, N, -1) / N0)
        X_use = (1 - delta * (1 - use)) * Hp + eta * use * Qf; X_plain = (1 - delta) * Hp + eta * Qf
        nz = rng.normal(0, NOISE, (R, N, O * A))
        Hn_use = np.clip(X_use[ri, par] + nz, -HMAX, HMAX); Hn_plain = np.clip(X_plain[ri, par] + nz, -HMAX, HMAX)
        mut = rng.random((R, N, O * A)) < MUT_P; Hg = np.clip(Hp[ri, par] + mut * rng.normal(0, MUT_SD, (R, N, O * A)), -HMAX, HMAX)
        Hn = np.zeros_like(Hp)
        Hn = np.where((kind == "USE")[:, None, None], Hn_use, Hn); Hn = np.where((kind == "PLAIN")[:, None, None], Hn_plain, Hn)
        Hn = np.where((kind == "GENETIC")[:, None, None], Hg, Hn)
        if "SHUFFLED" in conds: Hn = np.where((kind == "SHUFFLED")[:, None, None], Hn_use[donor], Hn)
        H = Hn.reshape(R, N, O, A)
    return dict(out=out, cond_of=cond_of, lin_of=lin_of, conds=conds, epoch=epoch, sched=[(s[0], s[1]) for s in sched])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=20); ap.add_argument("--g", type=int, default=G); ap.add_argument("--seed", type=int, default=18001)
    ap.add_argument("--eta", type=float, default=ETA); ap.add_argument("--delta", type=float, default=DELTA); ap.add_argument("--dt", type=float, default=0.25)
    ap.add_argument("--conds", default="USE,SHUFFLED"); ap.add_argument("--out", required=True); a = ap.parse_args(); t0 = time.time()
    res = run(a.n, a.g, a.seed, a.conds.split(","), dt=a.dt, eta=a.eta, delta=a.delta)
    np.savez_compressed(a.out, cond_of=res["cond_of"], lin_of=res["lin_of"], epoch=res["epoch"], conds=np.array(res["conds"]), sched=json.dumps(res["sched"]), **res["out"])
    print(f"done {time.time()-t0:.0f}s")
