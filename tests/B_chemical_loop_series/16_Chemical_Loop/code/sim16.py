#!/usr/bin/env python3
"""Test 16 - chemistry-model replication of the Test 15 loop tipping-point test.
Flow-through reactor (CSTR), 3 maintained species M1..M3 forming a cyclically coupled autocatalytic set
(quadratic/cooperative autocatalysis -> Allee effect -> a real extinction basin), food F, poison P.
Stochastic kinetics: chemical Langevin equation (Euler-Maruyama of the Gillespie CME at system size OMEGA), vectorised numpy.
Controller: senses (delayed, Erlang-cascade lag) depletion of each covered species and up-regulates the catalytic
activity u_i (repair/uptake capacity) with gain g; link availability follows a two-state Markov chain (reliability p).
Open-loop controls: same reactions, u_i fixed or replayed (feedback cut)."""
import numpy as np

# ---- fixed parameters (frozen before the main run; see README) ----
D = 0.5; K = 1.0; KH = 0.3; KAP = 0.3; YLD = 1.0; KP = 3.0; U0 = 1.0; UMAX = 6.0
KD0 = 0.15; KPOIS = 0.15; KI = 1.0; FIN = 8.0; OMEGA = 300.0
T0 = 300.0; EP = 4000.0; ED = 9000.0         # Arrhenius activation temps (E/R, K): damage more T-sensitive than production
TAU_C = 1.0                                   # mean link-outage duration scale (time units)
NCASC = 6                                     # Erlang stages of the sensing lag
DT = 0.025; TEND = 95.0; THETA = 0.2          # death = any species < THETA * M_set (absorbing)
EVENTS = dict(heat=(15, 30), starve=(38, 44), poison=(52, 62), cold=(70, 85))
PHASES = ["pre", "heat", "starve", "poison", "cold", "post"]
HARSH = {"mild": 0.5, "medium": 0.9, "harsh": 1.2}   # world harshness multiplier h
NOMINAL = dict(g=6.0, p=1.0, tau=0.0, cov=(1, 1, 1))
GMAX = 12.0; TAUMAX = 8.0

def arr(E, T): return np.exp(E * (1 / T0 - 1 / T))

ACTIVE = {"heat", "starve", "poison", "cold"}
def world(t, h):
    """scalars: temperature, influx multiplier, poison influx at time t for harshness h"""
    T = T0; fm = 1.0; pin = 0.0
    if "heat" in ACTIVE and EVENTS["heat"][0] <= t < EVENTS["heat"][1]: T = T0 + 8 * h
    if "cold" in ACTIVE and EVENTS["cold"][0] <= t < EVENTS["cold"][1]: T = T0 - 8 * h
    if "starve" in ACTIVE and EVENTS["starve"][0] <= t < EVENTS["starve"][1]: fm = max(0.0, 1 - 0.5 * h)
    if "poison" in ACTIVE and EVENTS["poison"][0] <= t < EVENTS["poison"][1]: pin = 3.0 * h
    fm *= 1 + 0.2 * np.sin(2 * np.pi * t / 25)
    return T, fm, pin

def rhs_det(M, F, P, u, kp=1.0, kd=1.0, Tp=1.0, Td=1.0, h=1.0):
    A = (1 - KAP) * M + KAP * np.roll(M, 1, axis=-1)
    v = u * KP * kp * Tp * (F / (K + F))[..., None] / (1 + P / KI)[..., None] * M * A / (KH + A)
    loss = D + KD0 * h * kd * Td + KPOIS * P[..., None]
    return v, loss * M, v

def benign_steady():
    M = np.ones(3); F = np.array(FIN); P = np.array(0.0)
    for _ in range(400000):
        v, l, _ = rhs_det(M, F, P, U0)
        M = M + 0.01 * (v - l); F = F + 0.01 * (D * (FIN - F) - YLD * v.sum())
    return float(M[0]), float(F)
MSET, FSS = benign_steady()

def simulate(R, g, p, tau, cov, h, seed, N, mode="closed", ufix=None, useq=None, record_u=False, het=0.12):
    """R runs = L levels x N replicates. g,p,tau: (R,) ; cov: (R,3) bool ; common random numbers across levels
    (replicate j shares noise/heterogeneity at every level). mode: closed | fixed (ufix (3,)) | seq (useq (steps,3))"""
    rng = np.random.default_rng(seed); Lv = R // N
    kp = np.tile(np.exp(rng.normal(0, het, (N, 3))), (Lv, 1)); kd = np.tile(np.exp(rng.normal(0, 1.5 * het, (N, 3))), (Lv, 1))
    M = np.full((R, 3), MSET); F = np.full(R, FSS); P = np.zeros(R); S = np.tile(M[:, :, None], (1, 1, NCASC))
    rate = np.minimum(NCASC / np.maximum(tau, 1e-9), 40.0); nodelay = tau <= 0
    on = np.ones((R, 3), bool); tdead = np.full(R, np.inf); E = np.zeros(R); ph = np.zeros(R, int)
    uacc = np.zeros((R, 3)); vacc = np.zeros(R); nst = int(round(TEND / DT)); ucs = np.zeros((nst, R, 3), np.float32) if record_u else None
    umean_t = np.zeros((nst, 3)); sdt = np.sqrt(DT)
    for i in range(nst):
        t = i * DT; T, fm, pin = world(t, h); Tp = arr(EP, T); Td = arr(ED, T)
        z = np.tile(rng.standard_normal((N, 8)), (Lv, 1)); uu = np.tile(rng.random((N, 3)), (Lv, 1))
        # link availability Markov chain (stationary availability p, outage time scale TAU_C)
        pr = np.clip(p, 1e-6, 1.0)[:, None]
        off_to_on = np.minimum(pr / TAU_C * DT, 1.0); on_to_off = np.minimum((1 - pr) / TAU_C * DT, 1.0)
        on = np.where(on, uu >= on_to_off, uu < off_to_on)
        if mode == "closed":
            sens = np.where(nodelay[:, None], M, S[:, :, -1])
            dep = (MSET - sens) / MSET
            ucl = np.clip(U0 * (1 + g[:, None] * dep), 0, UMAX)
            u = np.where(cov & on, ucl, U0)
        elif mode == "fixed": u = np.broadcast_to(ufix, (R, 3))
        else: u = useq[i] if useq.ndim == 3 else np.broadcast_to(useq[i], (R, 3))
        A = (1 - KAP) * M + KAP * np.roll(M, 1, axis=1)
        inh = 1 / (1 + P / KI)
        v = u * KP * kp * Tp * (F / (K + F) * inh)[:, None] * M * A / (KH + A)
        lr = D + KD0 * h * kd * Td + KPOIS * P[:, None]; l = lr * M
        dM = (v - l) * DT + np.sqrt(v / OMEGA) * sdt * z[:, :3] - np.sqrt(l / OMEGA) * sdt * z[:, 3:6]
        dF = (D * (FIN * fm - F) - YLD * v.sum(1)) * DT
        dP = D * (pin - P) * DT
        if mode == "closed":
            Sn = S.copy(); Sn[:, :, 0] += rate[:, None] * (M - S[:, :, 0]) * DT
            for k in range(1, NCASC): Sn[:, :, k] += rate[:, None] * (S[:, :, k - 1] - S[:, :, k]) * DT
            S = Sn
        M = np.maximum(M + dM, 0); F = np.maximum(F + dF, 0); P = np.maximum(P + dP, 0)
        low = (M < THETA * MSET).any(1); newd = low & ~np.isfinite(tdead); tdead[newd] = t + DT
        if newd.any(): ph[newd] = 0 if t < 15 else 1 if t < 38 else 2 if t < 52 else 3 if t < 70 else 4
        alive = ~np.isfinite(tdead)
        e = np.sqrt((np.minimum(1, np.abs(M - MSET) / MSET) ** 2).mean(1)); E += np.where(alive, e, 1.0)
        uacc += u; vacc += v.sum(1)
        umean_t[i] = np.asarray(u).mean(0)
        if record_u: ucs[i] = u
    alive = ~np.isfinite(tdead)
    rec = alive & (M >= 0.7 * MSET).all(1)
    Em = E / nst; Lm = (alive.astype(float) + rec + (1 - np.minimum(1, Em / 0.5))) / 3
    return dict(alive=alive.astype(np.float32), surv=(np.minimum(tdead, TEND) / TEND).astype(np.float32), tdead=tdead.astype(np.float32),
                err=Em.astype(np.float32), rec=rec.astype(np.float32), live=Lm.astype(np.float32),
                uavg=(uacc / nst).astype(np.float32), phase=ph.astype(np.int8), ucs=ucs, flux=(vacc / nst).astype(np.float32), umean_t=umean_t)
