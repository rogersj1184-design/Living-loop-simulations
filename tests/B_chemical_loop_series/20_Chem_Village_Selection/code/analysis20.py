import numpy as np, json, sys
from pathlib import Path
from scipy.stats import wilcoxon, fisher_exact
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent.parent; L = []; ST = {}
def P(s=""): print(s); L.append(s)
def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); out = np.empty_like(ps); m = len(ps); run = 0
    for i, j in enumerate(o): run = max(run, min(1, (m - i) * ps[j])); out[j] = run
    return out
def load(files):
    A = {}
    for f in files:
        d = np.load(f, allow_pickle=True); C = list(d["conds"]); nv = int(d["nv"]); meta = json.loads(str(d["meta"]))
        for i, c in enumerate(C):
            sl = slice(i * nv, (i + 1) * nv); e = A.setdefault(c, {k: [] for k in ("pop", "kr", "kp", "nb", "bir", "dm", "order", "F", "u")})
            e["pop"].append(d["pop"][:, sl]); e["kr"].append(d["kr"][:, sl]); e["kp"].append(d["kp"][:, sl]); e["nb"].append(d["nb_surv"][sl]); e["F"].append(d["F"][:, sl]); e["u"].append(d["u"][:, sl])
            e["bir"].append(d["births"][:, sl]); e["dm"].append(d["deaths_m"][:, sl]); e["order"].append(np.repeat([meta["order"]], nv, 0))
    return {c: {k: np.concatenate(v, axis=-1 if k != "order" else 0) for k, v in e.items()} for c, e in A.items()}
def measures(e, TEND=2000, RE=5.0):
    pop = e["pop"]; nV = pop.shape[1]; R = int(TEND // 250); out = {}
    out["ext"] = pop[-1] == 0; out["mpop"] = pop.mean(0)
    rec = []
    for k in range(1, R):
        i = int(250 * k / RE); pre = pop[i - 10:i].mean(0); post = pop[i:i + 10].min(0); rec.append(np.where(pre > 0, post / np.maximum(pre, 1e-9), np.nan))
    out["rec"] = np.nanmean(np.array(rec), 0); out["nb"] = e["nb"]
    # kr in stress (HOT=1, POISON=2) minus BENIGN (0) regimes, last 100 time units of each regime
    d = []
    for v in range(nV):
        a = {0: [], 1: []}
        for k in range(R):
            reg = e["order"][v][k]; i1 = int(250 * (k + 1) / RE); seg = e["kr"][i1 - 20:i1, v]; seg = seg[np.isfinite(seg) & (e["pop"][i1 - 20:i1, v] > 0)]
            if len(seg) and reg in (0, 1, 2): a[0 if reg == 0 else 1].append(seg.mean())
        d.append(np.mean(a[1]) - np.mean(a[0]) if a[0] and a[1] else np.nan)
    out["krshift"] = np.array(d); return out
P("# Test 20 results (auto-generated, v2 model). Severity dial; 2000 time units")
AA = {}
for SEV in ("1.0", "1.5", "2.0"):
    files = sorted(H.glob(f"raw20_s{SEV}_d*.npz")); A = load(files); M = {c: measures(e) for c, e in A.items()}
    C = list(A); n = len(M[C[0]]["mpop"])
    P(f"\n# Severity {SEV}: {len(files)} world draws x {n // len(files)} villages = {n} villages per condition, 2000 time units\n")
    P("| condition | extinct | mean population | recovery after regime change (min after / mean before) | newborn survival to age 10 | collapse deaths / births | log kr shift (stress - benign) |"); P("|---" * 7 + "|")
    for c in C:
        m = M[c]; e = A[c]; dm = e["dm"].sum(0); bi = e["bir"].sum(0)
        P(f"| {c} | {m['ext'].sum()}/{n} | {m['mpop'].mean():.1f} | {np.nanmean(m['rec']):.3f} (n={np.isfinite(m['rec']).sum()}) | {m['nb'].mean():.3f} | {dm.sum() / max(bi.sum(), 1):.3f} | {np.nanmean(m['krshift']):+.3f} |")
        ST[f"{SEV}:{c}"] = dict(ext=int(m["ext"].sum()), mpop=float(m["mpop"].mean()), rec=float(np.nanmean(m["rec"])), nb=float(m["nb"].mean()), krshift=float(np.nanmean(m["krshift"])))
    def test(a, b, key):
        x, y = M[a][key], M[b][key]; ok = np.isfinite(x) & np.isfinite(y)
        if ok.sum() < 6 or np.allclose(x[ok], y[ok]): return np.nan, ok.sum(), np.nanmean(x), np.nanmean(y)
        return wilcoxon(x[ok], y[ok]).pvalue, ok.sum(), np.nanmean(x[ok]), np.nanmean(y[ok])
    def family(name, rows):
        P(f"\n## {name}"); P("| contrast | measure | A | B | n pairs | raw p | Holm p |"); P("|---" * 7 + "|"); res = [(a, b, k) + test(a, b, k) for a, b, k in rows]
        ps = [r[3] for r in res]; fin = [i for i, p in enumerate(ps) if np.isfinite(p)]; hp = np.full(len(ps), np.nan); hp[fin] = holm([ps[i] for i in fin])
        for r, h in zip(res, hp): P(f"| {r[0]} vs {r[1]} | {r[2]} | {r[5]:.3f} | {r[6]:.3f} | {r[4]} | {r[3]:.2g} | {h:.2g} |"); ST[f"{name}:{r[0]}-{r[1]}:{r[2]}"] = dict(A=float(r[5]), B=float(r[6]), p=float(r[3]), holm=float(h))
    family(f"sev {SEV} F1 loop", [(a, b, k) for a, b in (("LOOP-BODY", "OPEN-BODY"), ("LOOP-NONE", "OPEN-NONE")) for k in ("mpop", "rec")])
    for a, b in (("LOOP-BODY", "OPEN-BODY"), ("LOOP-NONE", "OPEN-NONE")):
        x, y = M[a]["ext"].sum(), M[b]["ext"].sum(); p = fisher_exact([[x, n - x], [y, n - y]]).pvalue; P(f"- extinctions {a} {x}/{n} vs {b} {y}/{n}: Fisher p = {p:.2g}")
    family(f"sev {SEV} F2 inheritance", [(a, b, k) for a, b in (("LOOP-FULL", "LOOP-NONE"), ("LOOP-BODY", "LOOP-NONE"), ("LOOP-MIND", "LOOP-NONE"), ("LOOP-FULL", "LOOP-BODY")) for k in ("mpop", "rec", "nb")])
    family(f"sev {SEV} F3 body tracks regimes", [("LOOP-BODY", "LOOP-NONE", "krshift"), ("LOOP-FULL", "LOOP-NONE", "krshift")])
    P("\nExploratory mechanism check: mean food stock F and mean catalytic activity u of living cells in the first 50 time units of each regime type (villages alive at the regime start)")
    for c in ("LOOP-BODY", "LOOP-NONE", "OPEN-BODY", "OPEN-NONE"):
        e = A[c]; out = []
        for reg, nm in ((0, "benign"), (1, "hot"), (2, "poison"), (3, "cold-lean")):
            Fv, uv = [], []
            for v in range(e["pop"].shape[1]):
                for k in range(8):
                    if e["order"][v][k] != reg: continue
                    i = int(250 * k / 5); sl = slice(i, i + 10)
                    if e["pop"][i, v] > 0: Fv.append(e["F"][sl, v].mean()); uv.append(np.nanmean(np.where(e["pop"][sl, v] > 0, e["u"][sl, v], np.nan)))
            out.append(f"{nm} F {np.mean(Fv) if Fv else np.nan:.2f} u {np.nanmean(uv) if uv else np.nan:.2f} (n {len(Fv)})")
        P(f"- {c}: " + "; ".join(out))
    F = H / f"raw20_s{SEV}_fine.npz"
    if F.exists():
        Af = load([F]); Mf = {c: measures(e) for c, e in Af.items()}; Ad = load([files[0]]); Md = {c: measures(e) for c, e in Ad.items()}
        P("\n## Time-step check (draw 0: dt 0.05 with 15 villages vs dt 0.0125 with 5 villages; different per-village severities, so compare roughly)")
        for c in C: P(f"- {c}: extinct {Md[c]['ext'].mean():.2f} vs {Mf[c]['ext'].mean():.2f}; mean pop {Md[c]['mpop'].mean():.1f} vs {Mf[c]['mpop'].mean():.1f}; recovery {np.nanmean(Md[c]['rec']):.3f} vs {np.nanmean(Mf[c]['rec']):.3f}")
        ST[f"{SEV}:fine"] = {c: dict(ext=float(Mf[c]["ext"].mean()), mpop=float(Mf[c]["mpop"].mean()), rec=float(np.nanmean(Mf[c]["rec"]))) for c in C}

    AA[SEV] = A
(H / "results.md").write_text("\n".join(L)); json.dump(ST, open(H / "stats20.json", "w"), indent=1, default=float)
A = AA["1.5"]; C = list(A); t = np.arange(A[C[0]]["pop"].shape[0]) * 5.0; fig, ax = plt.subplots(1, 2, figsize=(13, 4))
for c in C:
    ax[0].plot(t, A[c]["pop"].mean(1), label=c); kr = np.where(A[c]["pop"] > 0, A[c]["kr"], np.nan); ax[1].plot(t, np.nanmean(kr, 1), label=c)
for k in range(1, 8): [a.axvline(250 * k, color="k", lw=0.4, alpha=0.4) for a in ax]
ax[0].set_title("sev 1.5: mean village population (all draws)"); ax[1].set_title("mean log damage-resistance kr of living cells"); ax[0].legend(fontsize=7); ax[0].set_xlabel("time"); ax[1].set_xlabel("time")
plt.tight_layout(); plt.savefig(H / "charts/20_population_traits.png", dpi=110)
