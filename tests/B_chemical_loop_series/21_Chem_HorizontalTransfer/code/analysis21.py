import numpy as np, json, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent)); import popstats as PS
import os; H = Path(os.environ.get("AH", Path(__file__).resolve().parent.parent)); L = []; ST = {}
def P(s=""): print(s); L.append(s)
def measures(e, metas, RE=5.0):
    pop = e["pop"]; X = np.where(pop > 0, e["X"], np.nan); tsw = np.concatenate([m["tsw"] for nv, m in metas]); out = {}
    out["X_pre"] = np.nanmean(X[80:91], 0); t50 = []; dip = []; post = []
    for v in range(pop.shape[1]):
        i = int(np.ceil(tsw[v] / RE)); xs = X[i:, v]; hit = np.where(xs >= 0.5)[0]
        t50.append(hit[0] * RE if len(hit) else 1000.0)
        pre = pop[i - 20:i, v].mean(); dip.append(pop[i:i + 40, v].min() / pre if pre > 0 else np.nan); post.append(pop[i:, v].mean())
    out["t50"] = np.array(t50); out["dip"] = np.array(dip); out["mpop_post"] = np.array(post); out["ext"] = (pop[-1] == 0).astype(float)
    out["X_end"] = np.nanmean(X[-20:], 0); return out
files = sorted(H.glob("raw21_d*.npz")); A, metas = PS.load(files); M = {c: measures(e, metas) for c, e in A.items()}; C = list(A); n = len(M[C[0]]["t50"])
P(f"# Test 21 results (auto-generated). {len(files)} world draws x {n // len(files)} villages = {n} per condition, 1500 time units, switch at ~500\n")
P("| condition | carriers before switch (t 400-450) | villages reaching 50% carriers after switch | median time to 50% (censored 1000) | population dip (min 200 after / mean 100 before) | mean population after switch | carriers at end | extinct |"); P("|---" * 8 + "|")
for c in C:
    m = M[c]; P(f"| {c} | {np.nanmean(m['X_pre']):.3f} | {(m['t50'] < 1000).sum()}/{n} | {np.median(m['t50']):.0f} | {np.nanmean(m['dip']):.3f} | {m['mpop_post'].mean():.1f} | {np.nanmean(m['X_end']):.3f} | {int(m['ext'].sum())}/{n} |")
    ST[c] = {k: float(np.nanmean(v)) for k, v in m.items()}; ST[c]["t50_median"] = float(np.median(m["t50"])); ST[c]["reached"] = int((m["t50"] < 1000).sum())
rows = [(a, b, k) for a, b in (("BOTH-h0.03", "VERT"), ("VERT", "HGT-h0.03"), ("BOTH-h0.3", "VERT"), ("VERT", "NEITHER")) for k in ("t50", "dip")] + [("BOTH-h0.03", "BOTH-NOLOOP-h0.03", "mpop_post")]
PS.family(P, ST, "Pre-registered contrasts", M, rows)
PS.family(P, ST, "Exploratory: pre-switch carriers and dip for the high-rate conditions", M, [("HGT-h0.3", "VERT", "X_pre"), ("BOTH-h0.3", "BOTH-h0.03", "dip"), ("HGT-h0.3", "HGT-h0.03", "dip")])
F = H / "raw21_fine.npz"
if F.exists():
    Af, mf = PS.load([F]); Mf = {c: measures(e, mf) for c, e in Af.items()}; A0, m0 = PS.load([files[0]]); M0 = {c: measures(e, m0) for c, e in A0.items()}
    P("\n## Time-step check (draw 0, villages 0-4: dt 0.05 vs dt 0.0125)")
    for c in C:
        a, b = M0[c], Mf[c]; P(f"- {c}: carriers before {np.nanmean(a['X_pre'][:5]):.3f} vs {np.nanmean(b['X_pre']):.3f}; median t50 {np.median(a['t50'][:5]):.0f} vs {np.median(b['t50']):.0f}; dip {np.nanmean(a['dip'][:5]):.3f} vs {np.nanmean(b['dip']):.3f}; pop after {a['mpop_post'][:5].mean():.1f} vs {b['mpop_post'].mean():.1f}")
        ST["fine:" + c] = dict(X_pre=float(np.nanmean(b["X_pre"])), t50=float(np.median(b["t50"])), dip=float(np.nanmean(b["dip"])), mpop_post=float(b["mpop_post"].mean()))
(H / "results.md").write_text("\n".join(L)); json.dump(ST, open(H / "stats21.json", "w"), indent=1, default=float)
t = np.arange(A[C[0]]["pop"].shape[0]) * 5.0; fig, ax = plt.subplots(1, 2, figsize=(13, 4))
for c in C: ax[0].plot(t, np.nanmean(np.where(A[c]["pop"] > 0, A[c]["X"], np.nan), 1), label=c); ax[1].plot(t, A[c]["pop"].mean(1), label=c)
for a in ax: a.axvspan(450, 550, color="grey", alpha=0.2); a.set_xlabel("time (switch at 450-550)")
ax[0].set_title("share of living cells carrying the new enzyme X"); ax[1].set_title("mean population"); ax[0].legend(fontsize=7); plt.tight_layout(); plt.savefig(H / "charts/21_spread.png", dpi=110)
