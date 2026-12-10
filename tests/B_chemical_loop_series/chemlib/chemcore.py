"""Shared chemistry core for Tests 17+ (extends the frozen Test 16 reactor, sim16.py, without changing its kinetics).
Adds: self-tracking memory species Z (leaky integral record of the network's own shortfall), tracking strength beta and onset time,
a permanent mid-run 'body change' (catalyst efficiency drop), per-batch WORLD DRAWS (jittered event timing/magnitude/phase), dt argument."""
import numpy as np
D = 0.5; K = 1.0; KH = 0.3; KAP = 0.3; YLD = 1.0; KP = 3.0; U0 = 1.0; UMAX = 6.0
KD0 = 0.15; KPOIS = 0.15; KI = 1.0; FIN = 8.0; OMEGA = 300.0
T0 = 300.0; EP = 4000.0; ED = 9000.0; TAU_C = 1.0; THETA = 0.2; TEND = 95.0
EVENTS = dict(heat=(15, 30), starve=(38, 44), poison=(52, 62), cold=(70, 85))
HARSH = {"mild": 0.5, "medium": 0.9, "harsh": 1.2}
ZKI = 1.0; ZLAM = 0.02; ZMIN, ZMAX = -3.0, 20.0        # self-tracking memory: dZ/dt = ZKI*(dep - ZLAM*Z)
BODY_T = 45.0; BODY_F = 0.75                           # body change: catalyst efficiency x0.75 from t=45 on
def arr(E, T): return np.exp(E * (1 / T0 - 1 / T))
def benign_steady():
    M = np.ones(3); F = FIN
    for _ in range(400000):
        A = (1 - KAP) * M + KAP * np.roll(M, 1); v = U0 * KP * F / (K + F) * M * A / (KH + A)
        M = M + 0.01 * (v - (D + KD0) * M); F = F + 0.01 * (D * (FIN - F) - YLD * v.sum())
    return float(M[0]), float(F)
MSET, FSS = benign_steady()

def world_draw(seed):
    """seed None -> the Test 16 nominal world. Otherwise jittered: each event window shifted U(-3,3), magnitude x U(0.85,1.15), food-sinusoid phase random."""
    if seed is None: return dict(ev={k: v for k, v in EVENTS.items()}, mag={k: 1.0 for k in EVENTS}, phase=0.0)
    r = np.random.default_rng([seed, 991]); ev = {}; mag = {}
    for k, (a, b) in EVENTS.items():
        s = r.uniform(-3, 3); ev[k] = (a + s, b + s); mag[k] = r.uniform(0.85, 1.15)
    return dict(ev=ev, mag=mag, phase=r.uniform(0, 2 * np.pi))

def world(t, h, wd, active):
    T = T0; fm = 1.0; pin = 0.0; ev = wd["ev"]; mg = wd["mag"]
    if "heat" in active and ev["heat"][0] <= t < ev["heat"][1]: T = T0 + 8 * h * mg["heat"]
    if "cold" in active and ev["cold"][0] <= t < ev["cold"][1]: T = T0 - 8 * h * mg["cold"]
    if "starve" in active and ev["starve"][0] <= t < ev["starve"][1]: fm = max(0.0, 1 - 0.5 * h * mg["starve"])
    if "poison" in active and ev["poison"][0] <= t < ev["poison"][1]: pin = 3.0 * h * mg["poison"]
    fm *= 1 + 0.2 * np.sin(2 * np.pi * t / 25 + wd["phase"])
    return T, fm, pin

def simulate(N, Lv, g, beta, onset, h, seed, wd=None, body=False, dt=0.025, mode="closed", ufix=None, het=0.12,
             active=("heat", "starve", "poison", "cold"), p=None, record_t=False):
    """R = Lv*N reactors; g, beta, onset: arrays (R,). Common random numbers across the Lv levels. Returns per-reactor outcomes.
    mode 'closed' = controller u = clip(1 + g*dep + beta*Z, 0, 6) (Z only accumulates and acts after onset);
    'readonly' = Z is computed but not wired to action (u = clip(1 + g*dep)); 'fixed' = u = ufix."""
    wd = wd or world_draw(None); R = Lv * N; rng = np.random.default_rng(seed)
    kp = np.tile(np.exp(rng.normal(0, het, (N, 3))), (Lv, 1)); kd = np.tile(np.exp(rng.normal(0, 1.5 * het, (N, 3))), (Lv, 1))
    M = np.full((R, 3), MSET); F = np.full(R, FSS); P = np.zeros(R); Z = np.zeros((R, 3))
    p = np.ones(R) if p is None else p; on = np.ones((R, 3), bool)
    tdead = np.full(R, np.inf); E = np.zeros(R); uacc = np.zeros(R); nst = int(round(TEND / dt)); sdt = np.sqrt(dt)
    alive_t = np.zeros((nst // 40 + 1,)) if record_t else None
    g2 = g[:, None]; b2 = beta[:, None]; ons = onset[:, None]
    for i in range(nst):
        t = i * dt; T, fm, pin = world(t, h, wd, active); Tp = arr(EP, T); Td = arr(ED, T)
        z = np.tile(rng.standard_normal((N, 6)), (Lv, 1))
        if (p < 1).any():
            uu = np.tile(rng.random((N, 3)), (Lv, 1)); pr = np.clip(p, 1e-6, 1)[:, None]
            on = np.where(on, uu >= np.minimum((1 - pr) / TAU_C * dt, 1), uu < np.minimum(pr / TAU_C * dt, 1))
        dep = (MSET - M) / MSET; trk = (t >= ons)
        if mode == "fixed": u = np.broadcast_to(ufix, (R, 3))
        else:
            Z = np.where(trk, np.clip(Z + ZKI * (dep - ZLAM * Z) * dt, ZMIN, ZMAX), 0.0)
            ff = 0.0 if mode == "readonly" else b2 * Z
            u = np.where(on, np.clip(U0 * (1 + g2 * dep) + ff, 0, UMAX), U0)
        kpe = kp * (BODY_F if (body and t >= BODY_T) else 1.0)
        A = (1 - KAP) * M + KAP * np.roll(M, 1, axis=1); inh = 1 / (1 + P / KI)
        v = u * KP * kpe * Tp * (F / (K + F) * inh)[:, None] * M * A / (KH + A)
        l = (D + KD0 * h * kd * Td + KPOIS * P[:, None]) * M
        M = np.maximum(M + (v - l) * dt + np.sqrt(v / OMEGA) * sdt * z[:, :3] - np.sqrt(l / OMEGA) * sdt * z[:, 3:], 0)
        F = np.maximum(F + (D * (FIN * fm - F) - YLD * v.sum(1)) * dt, 0); P = np.maximum(P + D * (pin - P) * dt, 0)
        newd = (M < THETA * MSET).any(1) & ~np.isfinite(tdead); tdead[newd] = t + dt
        alive = ~np.isfinite(tdead)
        E += np.where(alive, np.sqrt((np.minimum(1, np.abs(M - MSET) / MSET) ** 2).mean(1)), 1.0); uacc += np.asarray(u).mean(1) if np.ndim(u) == 2 else u
        if record_t and i % 40 == 0: alive_t[i // 40] = alive.mean()
    alive = ~np.isfinite(tdead); rec = alive & (M >= 0.7 * MSET).all(1); Em = E / nst
    Lm = (alive.astype(float) + rec + (1 - np.minimum(1, Em / 0.5))) / 3
    return dict(alive=alive.astype(np.float32), surv=(np.minimum(tdead, TEND) / TEND).astype(np.float32), tdead=tdead.astype(np.float32),
                err=Em.astype(np.float32), rec=rec.astype(np.float32), live=Lm.astype(np.float32), uavg=(uacc / nst).astype(np.float32), alive_t=alive_t)
