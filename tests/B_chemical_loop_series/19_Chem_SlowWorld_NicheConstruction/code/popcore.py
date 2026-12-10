"""Population chemistry core for Tests 19-21: protocell 'villages' in shared flow-through reactors (vectorised over villages x cell slots).
Each protocell holds one maintained catalyst species m (cooperative autocatalysis -> Allee extinction below ~0.1), grows from the shared
food F, divides at biomass 2, washes out (rate DCELL), dies if m < THETA. Optional per-cell feedback loop u = clip(1 + g*dep + beta*Z, 0, UMAX).
Heritable traits: kp (catalytic speed; costs fragility), kr (damage resistance; costs speed), s (private shield; costs production),
q (secreted public enzyme that regenerates food from waste; costs production), X (allele that lets the cell use a 2nd substrate S2).
Chemical Langevin noise on m (cell size OMEGA_C). Explicit Euler, dt default 0.05."""
import numpy as np
T0 = 300.0; EP = 4000.0; ED = 9000.0
P = dict(D=0.2, DCELL=0.1, FIN=20.0, K=1.0, KH=0.3, KP=3.0, KD0=0.15, GAM=0.25, CF=0.05, THETA=0.1, MSET=2.0, UMAX=6.0, OMEGA_C=200.0,
         KC=0.5, CE=0.02, SH=4.0, XCOST=0.03, KPOIS=0.3, HGT=0.0, MUT_BODY=0.05, MUT_SQ=0.03, PMUT_SQ=0.1, PX=1e-3, SMAX=0.5)

def run(V, S, Tend, world, cfg, seed, dt=0.05, rec_every=5.0):
    """world(t) -> dict(T=temp, fin=food influx mult, fin2=S2 influx, pin=poison influx) (same for all villages; per-village arrays allowed).
    cfg: dict of per-village arrays: g, beta, inherit_body, inherit_mind, inherit_sq ('full'|'hunch'|'none'), sel_sq_fixed (bool: s,q forced 0),
    xvert (bool), xhgt (float rate), het_body (founder sd)."""
    p = dict(P); rng = np.random.default_rng(seed)
    g = cfg["g"][:, None]; beta = cfg["beta"][:, None]
    alive = np.zeros((V, S), bool); n0 = 60; alive[:, :n0] = True
    b = np.where(alive, rng.uniform(1, 2, (V, S)), 0.0); m = np.where(alive, p["MSET"], 0.0); Z = np.zeros((V, S))
    hb = cfg.get("het_body", np.full(V, 0.2))[:, None]
    kp = np.exp(rng.normal(0, 1, (V, S)) * hb); kr = np.exp(rng.normal(0, 1, (V, S)) * hb)
    s = np.zeros((V, S)); q = np.zeros((V, S)); X = np.zeros((V, S), bool); age = np.zeros((V, S))
    F = np.full(V, 5.0); W = np.zeros(V); Ep = np.zeros(V); Po = np.zeros(V); S2 = np.zeros(V)
    nst = int(round(Tend / dt)); rk = int(round(rec_every / dt)); nrec = (nst - 1) // rk + 1; sdt = np.sqrt(dt)
    rec = {k: np.zeros((nrec, V), np.float32) for k in ("pop", "kp", "kr", "s", "q", "X", "F", "u", "births", "deaths_m", "ownshare")}
    births = np.zeros(V); deaths = np.zeros(V); born_t = np.full((V, S), np.nan); newborn = []  # newborn survival bookkeeping
    nb_tot = np.zeros(V); nb_surv = np.zeros(V)   # newborns that reached age 10
    vi = np.arange(V)[:, None]
    for i in range(nst):
        t = i * dt; w = world(t); Tp = np.exp(EP * (1 / T0 - 1 / w["T"])); Td = np.exp(ED * (1 / T0 - 1 / w["T"]))
        Tp = np.broadcast_to(Tp, (V,))[:, None]; Td = np.broadcast_to(Td, (V,))[:, None]
        dep = (p["MSET"] - m) / p["MSET"]
        Z = np.where(alive, np.clip(Z + (dep - 0.02 * Z) * dt, -3, 20), 0.0)
        u = np.where(alive, np.clip(1 + g * dep + beta * Z, 0, p["UMAX"]), 0.0)
        fF = (F / (p["K"] + F))[:, None]; fS = (S2 / (p["K"] + S2))[:, None]
        food = np.where(X, np.maximum(fF, fS) * (1 - p["XCOST"]), fF)          # X lets the cell use whichever substrate is richer
        inh = (1 / (1 + Po))[:, None]
        vtot = u * p["KP"] * kp / np.sqrt(kr) * Tp * food * inh * m * m / (p["KH"] + m)
        # food-availability limiter (keeps explicit Euler mass-conserving when demand exceeds stock): scale fluxes per village
        useS2 = X & (fS >= fF); cons = vtot * b * p["CF"]
        dF_ = np.where(alive & ~useS2, cons, 0).sum(1) * dt; dS_ = np.where(alive & useS2, cons, 0).sum(1) * dt
        lf = np.minimum(1, 0.9 * F / np.maximum(dF_, 1e-12)); ls = np.minimum(1, 0.9 * S2 / np.maximum(dS_, 1e-12))
        vtot = vtot * np.where(useS2, ls[:, None], lf[:, None])
        vself = vtot * (1 - s - q)
        dmg = (p["KD0"] * kp * kp / kr * Td * np.exp(-p["SH"] * s) + p["KPOIS"] * Po[:, None] * np.exp(-p["SH"] * s))
        mu = p["GAM"] * vself
        z = rng.standard_normal((V, S, 2))
        m = np.where(alive, np.maximum(m + (vself * (1 - p["GAM"] * m) - dmg * m) * dt + np.sqrt(np.maximum(vself, 0) / p["OMEGA_C"]) * sdt * z[..., 0]
                                       - np.sqrt(dmg * m / p["OMEGA_C"]) * sdt * z[..., 1], 0), 0.0)
        b = np.where(alive, np.minimum(b * (1 + mu * dt), 2.5), 0.0); age += dt
        # food bookkeeping: production draws substrate in proportion to biomass
        cons = vtot * b * p["CF"]
        cF = np.where(alive & ~useS2, cons, 0).sum(1); cS = np.where(alive & useS2, cons, 0).sum(1)
        sec = np.where(alive, q * vtot * b * p["CE"], 0).sum(1)
        regen = p["KC"] * Ep * W
        F = np.maximum(F + (p["D"] * (p["FIN"] * w["fin"] - F) - cF + regen) * dt, 0)
        S2 = np.maximum(S2 + (p["D"] * (p["FIN"] * w.get("fin2", 0.0) - S2) - cS) * dt, 0)
        W = np.maximum(W + (cF + cS - p["D"] * W - regen) * dt, 0); Ep = np.maximum(Ep + (sec - p["D"] * Ep) * dt, 0)
        Po = np.maximum(Po + p["D"] * (w.get("pin", 0.0) - Po) * dt, 0)
        # HGT of allele X (per cell rate xhgt * carrier fraction in its village)
        if (cfg["xhgt"] > 0).any():
            nalive = np.maximum(alive.sum(1), 1); cf = (X & alive).sum(1) / nalive
            gain = alive & ~X & (rng.random((V, S)) < (cfg["xhgt"] * cf)[:, None] * dt); X = X | gain
        # deaths: catalyst collapse or washout
        die_m = alive & (m < p["THETA"]); wash = alive & (rng.random((V, S)) < p["DCELL"] * dt)
        young = ~np.isnan(born_t); nbdead = (die_m | wash) & young & (age < 10)
        nb_tot += nbdead.sum(1)          # newborn ended before age 10 (counted as total; survivors counted at age 10)
        reach = alive & young & (age >= 10) & ~(die_m | wash); nb_surv += reach.sum(1); nb_tot += reach.sum(1); born_t[reach] = np.nan
        dead = die_m | wash; deaths += die_m.sum(1); alive &= ~dead; born_t[dead] = np.nan
        # division (every 4 steps)
        if i % 4 == 0:
            div = alive & (b >= 2.0); free = ~alive
            if div.any():
                drank = np.cumsum(div, 1) - 1; nfree = free.sum(1)
                order = np.argsort(~free, axis=1, kind="stable")          # free slot indices first
                ok = div & (drank < nfree[:, None])
                tgt = np.take_along_axis(order, np.minimum(drank, S - 1), 1)
                pv, ps = np.nonzero(ok); ts = tgt[pv, ps]
                b[pv, ps] = 1.0; b[pv, ts] = 1.0; alive[pv, ts] = True; age[pv, ts] = 0; born_t[pv, ts] = t
                m[pv, ts] = m[pv, ps]
                nb = len(pv); births += np.bincount(pv, minlength=V)
                ib = cfg["inherit_body"][pv]; im = cfg["inherit_mind"][pv]; isq = cfg["inherit_sq"][pv]
                hbv = hb[pv, 0]
                kp[pv, ts] = np.where(ib, kp[pv, ps] * np.exp(rng.normal(0, p["MUT_BODY"], nb)), np.exp(rng.normal(0, 1, nb) * hbv))
                kr[pv, ts] = np.where(ib, kr[pv, ps] * np.exp(rng.normal(0, p["MUT_BODY"], nb)), np.exp(rng.normal(0, 1, nb) * hbv))
                Z[pv, ts] = np.where(im, Z[pv, ps], 0.0)
                for arrq in (s, q):
                    base = np.where(isq == 2, arrq[pv, ps], np.where(isq == 1, 0.1 * arrq[pv, ps], 0.0))
                    mut = rng.random(nb) < p["PMUT_SQ"]; val = np.clip(base + mut * rng.normal(0, p["MUT_SQ"], nb), 0, p["SMAX"])
                    val = np.where(cfg["sq_fixed"][pv], 0.0, val); arrq[pv, ts] = val
                over = (s[pv, ts] + q[pv, ts]) > 0.9; s[pv[over], ts[over]] *= 0.9 / (s[pv[over], ts[over]] + q[pv[over], ts[over]])
                xv = np.where(cfg["xvert"][pv], X[pv, ps], False); X[pv, ts] = xv | (rng.random(nb) < p["PX"])
        if i % rk == 0:
            j = i // rk; na = alive.sum(1); den = np.maximum(na, 1)
            rec["pop"][j] = na
            for k, arrv in (("kp", np.log(kp)), ("kr", np.log(kr)), ("s", s), ("q", q), ("X", X.astype(float)), ("u", u)):
                rec[k][j] = np.where(alive, arrv, 0).sum(1) / den
            rec["F"][j] = F; rec["births"][j] = births; rec["deaths_m"][j] = deaths
            tot = np.where(alive, cons, 0).sum(1); prod = np.where(alive, q * vtot * b, 0)
            # share of public-enzyme output's benefit going to cells other than the producer = 1 - sum_i (sec_i/sec_tot)*(cons_i/cons_tot)
            sec_i = prod / np.maximum(prod.sum(1, keepdims=True), 1e-12); con_i = np.where(alive, cons, 0) / np.maximum(tot[:, None], 1e-12)
            rec["ownshare"][j] = 1 - (sec_i * con_i).sum(1)
    rec["nb_surv"] = (nb_surv / np.maximum(nb_tot, 1)).astype(np.float32)
    return rec
