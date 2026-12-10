import numpy as np
def logi(c, lo, hi, c0, k): return lo + (hi - lo) / (1 + np.exp(-np.clip(k * (c - c0), -50, 50)))
KG = np.exp(np.linspace(np.log(2), np.log(2000), 60)); C0G = np.linspace(-0.05, 1.05, 89)
def fit_logi_grid(c, y, w):
    w2 = w ** 2; best = (np.inf, None)
    S = 1 / (1 + np.exp(-np.clip(KG[:, None, None] * (c[None, None, :] - C0G[None, :, None]), -50, 50)))      # [k, c0, n]
    a1 = (w2 * (1 - S) ** 2).sum(-1); a2 = (w2 * (1 - S) * S).sum(-1); a3 = (w2 * S ** 2).sum(-1)
    b1 = (w2 * (1 - S) * y).sum(-1); b2 = (w2 * S * y).sum(-1); det = a1 * a3 - a2 ** 2 + 1e-12
    lo = (b1 * a3 - b2 * a2) / det; hi = (a1 * b2 - a2 * b1) / det
    fit = lo[..., None] * (1 - S) + hi[..., None] * S; chi = (w2 * (y - fit) ** 2).sum(-1)
    ik, ic = np.unravel_index(np.argmin(chi), chi.shape)
    return (float(chi[ik, ic]), np.array([lo[ik, ic], hi[ik, ic], C0G[ic], KG[ik]]))
def fit_all(c, y, se):
    n = len(c); w = 1 / se; res = {}
    A = np.vstack([np.ones(n), c]).T * w[:, None]; coef = np.linalg.lstsq(A, y * w, rcond=None)[0]
    chi_lin = float((((y - (coef[0] + coef[1] * c)) * w) ** 2).sum()); res["lin"] = dict(chi=chi_lin, k=2, par=coef)
    best = None
    for j in range(1, n):
        a = np.average(y[:j], weights=w[:j] ** 2); b = np.average(y[j:], weights=w[j:] ** 2)
        chi = float((((y - np.where(np.arange(n) < j, a, b)) * w) ** 2).sum())
        if best is None or chi < best[0]: best = (chi, 0.5 * (c[j - 1] + c[j]), a, b)
    res["step"] = dict(chi=best[0], k=3, c0=best[1], par=best[2:])
    bl = fit_logi_grid(c, y, w)
    res["logi"] = dict(chi=bl[0], k=4, par=bl[1], c0=float(bl[1][2]), kk=float(bl[1][3]), w=float(4.394 / bl[1][3]))
    for m in res.values(): m["bic"] = m["chi"] + m["k"] * np.log(n); m["aic"] = m["chi"] + 2 * m["k"]
    return res

def se_of(y2, M): return np.maximum(y2.std(1) / np.sqrt(M), 0.002)
def classify(dbic, wlo, whi, w):
    if dbic >= 10 and whi <= 0.10: return "SHARP"
    if dbic >= 10 and w <= 0.35: return "STEEP-CONTINUOUS"
    return "SMOOTH"
