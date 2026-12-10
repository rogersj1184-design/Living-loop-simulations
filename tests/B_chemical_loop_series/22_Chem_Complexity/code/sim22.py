"""Test 22 - loop vs complexity. Test 16 reactor plus K extra 'complexity' species Y_k forming a random catalytic network.
Y_k is made from food (consumes food 1:1), catalysed by a random sparse mix of the maintained species M and other Y's (so the network
contains incidental cycles, i.e. undesigned feedback), and decays (dilution + damage, Arrhenius). The maintained species get extra
random catalytic support from the Y's: production x (1 + sum_k W_ik Y_k / (1 + sum_k Y_k)) * 1/(1+0.5) normalisation so that at
steady benign state total maintained-species production is unchanged. Controller and world exactly as chemcore (Test 16/17)."""
import numpy as np, chemcore as C

def network(K, seed):
    r = np.random.default_rng([seed, 22, K])
    if K == 0: return None
    cat = (r.random((3 + K, K)) < min(1.0, 3.0 / (3 + K))) * r.uniform(0.2, 1.0, (3 + K, K))   # who catalyses Y_k (rows: M1..M3, Y1..YK)
    for k in range(K):
        if cat[:, k].sum() == 0: cat[r.integers(0, 3 + K), k] = 0.6
    Wm = (r.random((3, K)) < min(1.0, 3.0 / K)) * r.uniform(0.0, 1.0, (3, K))
    a = r.uniform(0.5, 1.5, K)
    return dict(cat=cat, Wm=Wm, a=a)

def simulate(N, Lv, g, h, seed, net, wd=None, dt=0.025, het=0.12):
    wd = wd or C.world_draw(None); R = Lv * N; rng = np.random.default_rng(seed)
    kp = np.tile(np.exp(rng.normal(0, het, (N, 3))), (Lv, 1)); kd = np.tile(np.exp(rng.normal(0, 1.5 * het, (N, 3))), (Lv, 1))
    M = np.full((R, 3), C.MSET); F = np.full(R, C.FSS); P = np.zeros(R)
    K = 0 if net is None else net["a"].size; Y = np.full((R, K), 0.5); tdead = np.full(R, np.inf); E = np.zeros(R); flux = np.zeros(R)
    nst = int(round(C.TEND / dt)); sdt = np.sqrt(dt); g2 = g[:, None]
    for i in range(nst):
        t = i * dt; T, fm, pin = C.world(t, h, wd, ("heat", "starve", "poison", "cold")); Tp = C.arr(C.EP, T); Td = C.arr(C.ED, T)
        z = np.tile(rng.standard_normal((N, 6 + 2 * K)), (Lv, 1))
        dep = (C.MSET - M) / C.MSET; u = np.clip(C.U0 * (1 + g2 * dep), 0, C.UMAX)
        A = (1 - C.KAP) * M + C.KAP * np.roll(M, 1, axis=1); inh = 1 / (1 + P / C.KI); fF = (F / (C.K + F) * inh)[:, None]
        sup = 1.0
        if K:
            sY = Y.sum(1, keepdims=True); sup = (1 + (Y @ net["Wm"].T) / (1 + sY)) / 1.5
            cat = np.concatenate([M, Y], 1) @ net["cat"]
            vY = net["a"] * C.KP * Tp * fF * cat / (1 + cat) * 0.3
            lY = (C.D + C.KD0 * h * Td) * Y
            Y = np.maximum(Y + (vY - lY) * dt + np.sqrt(vY / C.OMEGA) * sdt * z[:, 6:6 + K] - np.sqrt(lY / C.OMEGA) * sdt * z[:, 6 + K:], 0)
        v = u * C.KP * kp * Tp * fF * M * A / (C.KH + A) * sup
        l = (C.D + C.KD0 * h * kd * Td + C.KPOIS * P[:, None]) * M
        M = np.maximum(M + (v - l) * dt + np.sqrt(v / C.OMEGA) * sdt * z[:, :3] - np.sqrt(l / C.OMEGA) * sdt * z[:, 3:6], 0)
        tot = v.sum(1) + (vY.sum(1) if K else 0.0); flux += tot
        F = np.maximum(F + (C.D * (C.FIN * fm - F) - C.YLD * tot) * dt, 0); P = np.maximum(P + C.D * (pin - P) * dt, 0)
        newd = (M < C.THETA * C.MSET).any(1) & ~np.isfinite(tdead); tdead[newd] = t + dt; alive = ~np.isfinite(tdead)
        E += np.where(alive, np.sqrt((np.minimum(1, np.abs(M - C.MSET) / C.MSET) ** 2).mean(1)), 1.0)
    alive = ~np.isfinite(tdead); rec = alive & (M >= 0.7 * C.MSET).all(1); Em = E / nst
    Lm = (alive.astype(float) + rec + (1 - np.minimum(1, Em / 0.5))) / 3
    return dict(alive=alive.astype(np.float32), live=Lm.astype(np.float32), surv=(np.minimum(tdead, C.TEND) / C.TEND).astype(np.float32), err=Em.astype(np.float32), flux=(flux / nst).astype(np.float32))
