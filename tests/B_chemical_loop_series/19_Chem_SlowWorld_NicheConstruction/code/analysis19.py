import numpy as np, json, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent)); import popstats as PS
import os; H = Path(os.environ.get("AH", Path(__file__).resolve().parent.parent)); L = []; ST = {}
def P(s=""): print(s); L.append(s)
def measures(e, metas, RE=5.0):
    pop = e["pop"]; out = {}; alive = pop > 0
    out["s_end"] = np.nanmean(np.where(alive[-40:], e["s"][-40:], np.nan), 0); out["q_end"] = np.nanmean(np.where(alive[-40:], e["q"][-40:], np.nan), 0)
    out["mpop"] = pop.mean(0); out["ext"] = (pop[-1] == 0).astype(float)
    own = np.where(alive & (e["q"] > 0.005), e["ownshare"], np.nan); out["others"] = np.nanmean(own, 0)
    sh = []; col = 0
    for nv, meta in metas:
        for v in range(nv):
            vals = []
            for a, b, k in meta["shocks"][v]:
                i0, i1 = int(a / RE), int(b / RE) + 1; pre = pop[max(i0 - 10, 0):i0, col + v].mean()
                if pre > 0: vals.append(pop[i0:i1, col + v].min() / pre)
            sh.append(np.mean(vals) if vals else np.nan)
        col += nv
    out["shock"] = np.array(sh); return out
files = sorted(H.glob("raw19_d*.npz")); A, metas = PS.load(files); M = {c: measures(e, metas) for c, e in A.items()}; C = list(A); n = len(M[C[0]]["mpop"])
P(f"# Test 19 results (auto-generated). {len(files)} world draws x {n // len(files)} villages = {n} per condition, 2000 time units\n")
P("| condition | shield s at end (mean) | villages with s > 0.05 | public enzyme q at end | villages with q > 0.05 | share of enzyme benefit to other cells | mean population | extinct | shock survival (min during / mean before) |"); P("|---" * 9 + "|")
for c in C:
    m = M[c]; P(f"| {c} | {np.nanmean(m['s_end']):.4f} | {(m['s_end'] > 0.05).sum()}/{n} | {np.nanmean(m['q_end']):.4f} | {(m['q_end'] > 0.05).sum()}/{n} | {np.nanmean(m['others']):.3f} | {m['mpop'].mean():.1f} | {int(m['ext'].sum())}/{n} | {np.nanmean(m['shock']):.3f} (n={np.isfinite(m['shock']).sum()}) |")
    ST[c] = {k: float(np.nanmean(v)) for k, v in m.items()}; ST[c]["s_emerged"] = int((m["s_end"] > 0.05).sum()); ST[c]["q_emerged"] = int((m["q_end"] > 0.05).sum())
PS.family(P, ST, "a. emergence of shield (s) and public enzyme (q)", M, [(a, b, k) for k in ("s_end", "q_end") for a, b in (("FULL", "NOINH"), ("HUNCH", "NOINH"), ("FULL", "HUNCH"), ("NOLOOP", "FULL"))])
PS.family(P, ST, "b. population", M, [("FULL", "NOACT", "mpop"), ("NOLOOP", "FULL", "mpop")])
PS.family(P, ST, "c. shock survival", M, [("FULL", "NOACT", "shock")])
F = H / "raw19_fine.npz"
if F.exists():
    Af, mf = PS.load([F]); Mf = {c: measures(e, mf) for c, e in Af.items()}; A0, m0 = PS.load([files[0]]); M0 = {c: measures(e, m0) for c, e in A0.items()}
    P("\n## Time-step check (draw 0, villages 0-4: dt 0.05 vs dt 0.0125)")
    for c in C:
        a, b = M0[c], Mf[c]; P(f"- {c}: s end {np.nanmean(a['s_end'][:5]):.3f} vs {np.nanmean(b['s_end']):.3f}; q end {np.nanmean(a['q_end'][:5]):.4f} vs {np.nanmean(b['q_end']):.4f}; mean pop {a['mpop'][:5].mean():.1f} vs {b['mpop'].mean():.1f}")
        ST["fine:" + c] = dict(s=float(np.nanmean(b["s_end"])), q=float(np.nanmean(b["q_end"])), mpop=float(b["mpop"].mean()), s_main=float(np.nanmean(a["s_end"][:5])), mpop_main=float(a["mpop"][:5].mean()))
(H / "results.md").write_text("\n".join(L)); json.dump(ST, open(H / "stats19.json", "w"), indent=1, default=float)
t = np.arange(A[C[0]]["pop"].shape[0]) * 5.0; fig, ax = plt.subplots(1, 3, figsize=(15, 4))
for c in C:
    al = A[c]["pop"] > 0
    ax[0].plot(t, np.nanmean(np.where(al, A[c]["s"], np.nan), 1), label=c); ax[1].plot(t, np.nanmean(np.where(al, A[c]["q"], np.nan), 1), label=c); ax[2].plot(t, A[c]["pop"].mean(1), label=c)
for a, ti in zip(ax, ("private shield s (shelter analogue)", "public enzyme q (farming analogue)", "mean population")): a.set_title(ti); a.set_xlabel("time")
ax[0].legend(fontsize=7); plt.tight_layout(); plt.savefig(H / "charts/19_emergence.png", dpi=110)
