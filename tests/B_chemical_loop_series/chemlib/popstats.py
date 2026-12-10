"""Shared helpers for analyses of Tests 19-21: load village records by condition, paired Wilcoxon + Holm tables."""
import numpy as np, json
from scipy.stats import wilcoxon
def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); out = np.empty_like(ps); m = len(ps); run = 0
    for i, j in enumerate(o): run = max(run, min(1, (m - i) * ps[j])); out[j] = run
    return out
def load(files, keys=("pop", "kp", "kr", "s", "q", "X", "F", "u", "births", "deaths_m", "ownshare")):
    A = {}; metas = []
    for f in files:
        d = np.load(f, allow_pickle=True); C = list(d["conds"]); nv = int(d["nv"]); meta = json.loads(str(d["meta"])); metas.append((nv, meta))
        for i, c in enumerate(C):
            sl = slice(i * nv, (i + 1) * nv); e = A.setdefault(c, {k: [] for k in keys + ("nb",)})
            for k in keys: e[k].append(d[k][:, sl])
            e["nb"].append(d["nb_surv"][sl])
    return {c: {k: np.concatenate(v, axis=-1) for k, v in e.items()} for c, e in A.items()}, metas
def paired(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 6 or np.allclose(x[ok], y[ok]): return np.nan, int(ok.sum()), float(np.nanmean(x)), float(np.nanmean(y))
    return float(wilcoxon(x[ok], y[ok]).pvalue), int(ok.sum()), float(np.mean(x[ok])), float(np.mean(y[ok]))
def family(P, ST, name, M, rows):
    P(f"\n## {name}"); P("| contrast | measure | A | B | n pairs | raw p | Holm p |"); P("|---" * 7 + "|")
    res = [(a, b, k) + paired(M[a][k], M[b][k]) for a, b, k in rows]; ps = [r[3] for r in res]
    fin = [i for i, p in enumerate(ps) if np.isfinite(p)]; hp = np.full(len(ps), np.nan)
    if fin: hp[fin] = holm([ps[i] for i in fin])
    for r, h in zip(res, hp):
        P(f"| {r[0]} vs {r[1]} | {r[2]} | {r[5]:.3f} | {r[6]:.3f} | {r[4]} | {r[3]:.2g} | {h:.2g} |"); ST[f"{name}|{r[0]} vs {r[1]}|{r[2]}"] = dict(A=r[5], B=r[6], n=r[4], p=r[3], holm=float(h))
