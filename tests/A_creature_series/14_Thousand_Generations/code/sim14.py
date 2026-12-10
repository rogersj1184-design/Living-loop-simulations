#!/usr/bin/env python3
"""Test 14 - a thousand generations of 'faint hunch' inheritance, in a stripped-down non-spatial world (vectorised numpy).

World: each step an agent meets one of O objects and picks one of A actions. ONE hidden pair (o*, a*) pays R, delayed by D steps
(like planting), with prob P_PAY. Nothing else pays. R drifts slowly; every ~200-350 generations the hidden pair is replaced.
Agent: learns Q[o,a] within its life (delayed, blurred credit) and acts by softmax(BETA*(Q + H)), where H is an inherited hunch (bias).
Q always starts at zero in a newborn; only H is inherited. Conditions differ only in how H is built.
"""
import argparse, json, time
from pathlib import Path
import numpy as np

O = A = 6; L = 60; D = 3; N = 64; G = 1200
BETA = 2.5; ALPHA = 0.4; P_PAY = 0.8; R0 = 1.0; R_SD = 0.02; R_LO, R_HI = 0.6, 1.4
LAGW = {1: 0.25, 2: 0.25, 3: 1.0, 4: 0.25}              # credit weights for the action k steps before a reward arrives
ETA = 0.08; DELTA = 0.06; HMAX = 3.0; NOISE = 0.02; N0 = 3.0   # hunch transmission
MUT_P = 0.05; MUT_SD = 0.4                               # genetic control
SEL_FLOOR = 0.05
FIRST_CHANGE = 300; GAP_LO, GAP_HI = 200, 350
CONDS = ["USE", "PLAIN", "NONE", "GENETIC", "SHUFFLED", "USE-NOSEL"]
ROOT = Path(__file__).resolve().parent.parent


def schedule(i, g_total, seed0):
    rng = np.random.default_rng([seed0, 1, i]); pairs = []; times = []
    cur = (int(rng.integers(O)), int(rng.integers(A))); pairs.append(cur); times.append(0)
    t = FIRST_CHANGE
    while t < g_total:
        while True:
            new = (int(rng.integers(O)), int(rng.integers(A)))
            if new != cur: break
        cur = new; pairs.append(cur); times.append(t); t += int(rng.integers(GAP_LO, GAP_HI + 1))
    Rw = np.clip(R0 + np.cumsum(rng.normal(0, R_SD, g_total)), R_LO, R_HI)
    return times, pairs, Rw


def run(n_lin, g_total, seed0, conds=CONDS):
    rng = np.random.default_rng([seed0, 7]); C = len(conds); R = C * n_lin
    cond_of = np.repeat(np.arange(C), n_lin); lin_of = np.tile(np.arange(n_lin), C)
    cname = [conds[c] for c in cond_of]
    sched = [schedule(i, g_total, seed0) for i in range(n_lin)]
    use_row = {i: conds.index("USE") * n_lin + i for i in range(n_lin)}
    donor = np.arange(R)
    for r in range(R):
        if cname[r] == "SHUFFLED": donor[r] = use_row[(lin_of[r] + 1) % n_lin]
    selects = np.array([c != "USE-NOSEL" for c in cname]); is_ = lambda nm: np.array([c == nm for c in cname])
    m_use, m_plain, m_none, m_gen, m_shuf = (is_(x)[:, None, None, None] for x in ("USE", "PLAIN", "NONE", "GENETIC", "SHUFFLED"))
    m_use |= is_("USE-NOSEL")[:, None, None, None]
    H = np.zeros((R, N, O, A)); ri = np.arange(R)[:, None]; ni = np.arange(N)[None, :]
    out = {k: np.full((g_total, R), np.nan) for k in ("P", "S", "Pold", "Sold", "tfirst", "frac", "fit", "absH_other", "Hrule")}
    epoch = np.zeros((g_total, n_lin), int)
    for g in range(g_total):
        # world for this generation (lineage i) -> per row
        ep = np.array([max(k for k, t in enumerate(sched[i][0]) if t <= g) for i in range(n_lin)]); epoch[g] = ep
        os_ = np.array([sched[i][1][ep[i]][0] for i in range(n_lin)])[lin_of]; as_ = np.array([sched[i][1][ep[i]][1] for i in range(n_lin)])[lin_of]
        Rw = np.array([sched[i][2][g] for i in range(n_lin)])[lin_of]
        if np.any(ep > 0):
            po = np.array([sched[i][1][max(ep[i] - 1, 0)][0] for i in range(n_lin)])[lin_of]; pa = np.array([sched[i][1][max(ep[i] - 1, 0)][1] for i in range(n_lin)])[lin_of]
            has_old = (ep > 0)[lin_of]
        else: has_old = np.zeros(R, bool); po = os_; pa = as_
        # --- first moments: before any learning ---
        Ho = H[np.arange(R), :, os_, :]                      # [R,N,A] hunch row for the rewarded object
        z = BETA * Ho; z -= z.max(-1, keepdims=True); pr = np.exp(z); pr /= pr.sum(-1, keepdims=True)
        P = pr[np.arange(R), :, as_]; out["P"][g] = P.mean(1)
        out["Hrule"][g] = Ho[np.arange(R), :, as_].mean(1)
        mask = np.ones((R, A), bool); mask[np.arange(R), as_] = False
        out["S"][g] = (Ho[np.arange(R), :, as_] - (Ho * mask[:, None, :]).sum(-1) / (A - 1)).mean(1)
        Hold = H[np.arange(R), :, po, :]; z2 = BETA * Hold; z2 -= z2.max(-1, keepdims=True); p2 = np.exp(z2); p2 /= p2.sum(-1, keepdims=True)
        Pold = p2[np.arange(R), :, pa].mean(1); Pold[~has_old] = np.nan; out["Pold"][g] = Pold
        mo = np.ones((R, A), bool); mo[np.arange(R), pa] = False
        Sold = (Hold[np.arange(R), :, pa] - (Hold * mo[:, None, :]).sum(-1) / (A - 1)).mean(1); Sold[~has_old] = np.nan; out["Sold"][g] = Sold
        flat = H.reshape(R, N, -1); keep = np.ones((R, O * A), bool); keep[np.arange(R), os_ * A + as_] = False
        out["absH_other"][g] = (np.abs(flat) * keep[:, None, :]).sum((1, 2)) / (N * (O * A - 1))
        # --- life ---
        Q = np.zeros((R, N, O * A)); cnt = np.zeros((R, N, O * A)); hist = np.zeros((L, R, N), int)
        pend = np.zeros((L + D + 1, R, N)); fit = np.zeros((R, N)); tfirst = np.full((R, N), float(L))
        Hflat = H.reshape(R, N, O, A)
        for t in range(L):
            o = rng.integers(0, O, (R, N))
            logits = BETA * (np.take_along_axis(Q.reshape(R, N, O, A), o[..., None, None], 2)[:, :, 0, :] + np.take_along_axis(Hflat, o[..., None, None], 2)[:, :, 0, :])
            logits -= logits.max(-1, keepdims=True); p = np.exp(logits); cdf = np.cumsum(p, -1); cdf /= cdf[..., -1:]
            a = (rng.random((R, N, 1)) > cdf).sum(-1); a = np.minimum(a, A - 1)
            fl = o * A + a; hist[t] = fl
            np.put_along_axis(cnt, fl[..., None], np.take_along_axis(cnt, fl[..., None], 2) + 1, 2)
            hit = (o == os_[:, None]) & (a == as_[:, None]) & (rng.random((R, N)) < P_PAY)
            pend[t + D] += hit * Rw[:, None]
            rew = pend[t]
            if rew.any():
                got = rew > 0; fit += rew; tfirst = np.where(got & (tfirst >= L), t, tfirst)
                for k, w in LAGW.items():
                    if t - k < 0: continue
                    f2 = hist[t - k][..., None]; q = np.take_along_axis(Q, f2, 2)
                    np.put_along_axis(Q, f2, q + (ALPHA * w * (rew[..., None] - q)) * got[..., None], 2)
        out["tfirst"][g] = tfirst.mean(1); out["frac"][g] = (tfirst < L).mean(1); out["fit"][g] = fit.mean(1)
        # --- reproduction ---
        w = np.where(selects[:, None], fit + SEL_FLOOR, 1.0); cdf = np.cumsum(w, 1); cdf /= cdf[:, -1:]
        u = rng.random((R, N, 2)); par = np.minimum((u[..., None] > cdf[:, None, None, :]).sum(-1), N - 1)
        Hp = H.reshape(R, N, -1); Qf = Q; use = np.tanh(np.maximum(Qf, 0)) * np.minimum(1.0, cnt / N0)
        X_use = (1 - DELTA * (1 - use)) * Hp + ETA * use * Qf
        X_plain = (1 - DELTA) * Hp + ETA * Qf
        def blend(X): return 0.5 * (X[ri, par[..., 0]] + X[ri, par[..., 1]])
        Hn_use = np.clip(blend(X_use) + rng.normal(0, NOISE, (R, N, O * A)), -HMAX, HMAX)
        Hn_plain = np.clip(blend(X_plain) + rng.normal(0, NOISE, (R, N, O * A)), -HMAX, HMAX)
        cm = rng.random((R, N, O * A)) < 0.5; Hg = np.where(cm, Hp[ri, par[..., 0]], Hp[ri, par[..., 1]])
        mut = rng.random((R, N, O * A)) < MUT_P; Hg = np.clip(Hg + mut * rng.normal(0, MUT_SD, (R, N, O * A)), -HMAX, HMAX)
        Hn_shuf = Hn_use[donor]
        Hnew = np.zeros_like(Hp)
        Hnew = np.where(m_use.reshape(R, 1, 1), Hn_use, Hnew); Hnew = np.where(m_plain.reshape(R, 1, 1), Hn_plain, Hnew)
        Hnew = np.where(m_gen.reshape(R, 1, 1), Hg, Hnew); Hnew = np.where(m_shuf.reshape(R, 1, 1), Hn_shuf, Hnew)
        H = Hnew.reshape(R, N, O, A)
    return dict(out=out, cond_of=cond_of, lin_of=lin_of, conds=conds, epoch=epoch, sched=[(s[0], s[1]) for s in sched])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=20); ap.add_argument("--g", type=int, default=G); ap.add_argument("--seed", type=int, default=14001)
    ap.add_argument("--eta", type=float, default=ETA); ap.add_argument("--delta", type=float, default=DELTA)
    ap.add_argument("--out", default=str(ROOT / "raw14.npz")); a = ap.parse_args(); ETA = a.eta; DELTA = a.delta; t0 = time.time()
    res = run(a.n, a.g, a.seed)
    np.savez_compressed(a.out, cond_of=res["cond_of"], lin_of=res["lin_of"], epoch=res["epoch"], conds=np.array(res["conds"]), sched=json.dumps(res["sched"]), **{k: v for k, v in res["out"].items()})
    print(f"done {time.time()-t0:.0f}s")
