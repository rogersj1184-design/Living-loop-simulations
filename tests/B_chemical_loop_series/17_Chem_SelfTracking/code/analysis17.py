import sys, json, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from fits_common import *
H = Path(__file__).resolve().parent.parent; D = np.load(H / "raw17.npz"); HN = ["mild", "medium", "harsh"]; WN = ["gauntlet", "body"]; ND = 5
rng = np.random.default_rng(17); L = []; ST = {}
def P(s=""): print(s); L.append(s)
def get(part, hn, wn, k, nd=ND): return np.stack([D[f"{part}/{hn}/{wn}/{d}/{k}"] for d in range(nd)])   # [draw, level, N]
def hboot(fn, X, B=2000):
    """X [draw, level, N]; fn maps level-means (level,) -> scalar. hierarchical bootstrap: draws, then reactors."""
    nd, nl, n = X.shape; pt = fn(X.mean((0, 2))); bs = []
    for _ in range(B):
        di = rng.integers(0, nd, nd); ri = rng.integers(0, n, (nd, n))
        Xb = np.stack([X[d][:, ri[j]] for j, d in enumerate(di)]); bs.append(fn(Xb.mean((0, 2))))
    return pt, np.percentile(bs, 2.5), np.percentile(bs, 97.5)
f = lambda x: f"{x[0]:+.3f} [{x[1]:+.3f}, {x[2]:+.3f}]"
P("# Test 17 results (auto-generated). Cells: rows = loop open/mid/closed x tracking off/on, + READ-ONLY. 5 world draws x 400 reactors per cell.\n")
P("## Part A: cell means (L / alive / error E / recovered), mean over 5 draws")
P("| world | harshness | open/off | open/ON | mid/off | mid/ON | closed/off | closed/ON | READ-ONLY |"); P("|---" * 9 + "|")
for wn in WN:
    for hn in HN:
        Lx = get("A", hn, wn, "live").mean((0, 2)); Ax = get("A", hn, wn, "alive").mean((0, 2)); Ex = get("A", hn, wn, "err").mean((0, 2)); Rx = get("A", hn, wn, "rec").mean((0, 2))
        P(f"| {wn} | {hn} | " + " | ".join(f"{Lx[i]:.3f} / {Ax[i]:.2f} / {Ex[i]:.3f} / {Rx[i]:.2f}" for i in range(7)) + " |")
        ST[f"A/{wn}/{hn}/cells"] = dict(L=Lx.tolist(), alive=Ax.tolist(), err=Ex.tolist(), rec=Rx.tolist())
P("\n## Part A: factorial effects on L (open vs closed; 95% hierarchical-bootstrap CI) and on alive and error E")
P("| world | harshness | outcome | loop main effect | tracking main effect | interaction | tracking effect at mid loop | tracking effect at closed loop |"); P("|---" * 8 + "|")
for wn in WN:
    for hn in HN:
        for k in ("live", "alive", "err"):
            X = get("A", hn, wn, k)
            le = hboot(lambda m: 0.5 * ((m[4] - m[0]) + (m[5] - m[1])), X); te = hboot(lambda m: 0.5 * ((m[1] - m[0]) + (m[5] - m[4])), X)
            ix = hboot(lambda m: (m[5] - m[4]) - (m[1] - m[0]), X); tm = hboot(lambda m: m[3] - m[2], X); tc = hboot(lambda m: m[5] - m[4], X)
            P(f"| {wn} | {hn} | {k} | {f(le)} | {f(te)} | {f(ix)} | {f(tm)} | {f(tc)} |"); ST[f"A/{wn}/{hn}/{k}/effects"] = dict(loop=le, track=te, inter=ix, track_mid=tm, track_closed=tc)
        ro = get("A", hn, wn, "live")[:, 6] - get("A", hn, wn, "live")[:, 0]; P(f"| {wn} | {hn} | READ-ONLY minus open/off (L, max abs per reactor) | {np.abs(ro).max():.4f} | | | | |")
P("\n## Part B: onset of self-tracking (L; all reactors | cohort alive at t=57)")
ons = ["0", "5%", "15%", "30%", "60%", "never"]
P("| world | harshness | loop | " + " | ".join(ons) + " | cohort: " + " | ".join(ons) + " |"); P("|---" * 15 + "|")
for wn in WN:
    for hn in HN:
        Lv = get("B", hn, wn, "live"); td = get("B", hn, wn, "tdead")
        for li, ln in enumerate(("open", "mid", "closed")):
            rows = range(li * 6, li * 6 + 6); allm = [Lv[:, r].mean() for r in rows]
            coh = (td[:, li * 6 + 5] > 57)       # alive at t=57 in the NEVER condition (same reactors, identical until onset for later onsets)
            cm = [Lv[:, r][coh].mean() if coh.any() else np.nan for r in rows]
            P(f"| {wn} | {hn} | {ln} | " + " | ".join(f"{x:.3f}" for x in allm) + " | " + " | ".join(f"{x:.3f}" for x in cm) + f" (n={coh.sum()}) |")
            ST[f"B/{wn}/{hn}/{ln}"] = dict(all=allm, cohort=cm, ncoh=int(coh.sum()))
P("Cohort = reactors alive at t=57 under 'never' (common random numbers: same reactors at every onset). Note: for onsets before 57 the cohort is selected on the never-condition, so onsets that kill or save reactors earlier shift its meaning; reported as in Test 15.")
P("\n## Part C: tracking-strength dial beta 0..3 (dial c = beta/3), L, 3 draws pooled, Test 15/16 rule (point fit; width CI by bootstrap of reactors, 200)")
P("| world | harshness | loop | L at beta 0 / 1 / 2 / 3 | logistic c0 | width w [95% CI] | dBIC lin-logistic | call |"); P("|---" * 8 + "|")
cs = np.linspace(0, 1, 31)
for wn in WN:
    for hn in HN:
        X = np.concatenate([D[f"C/{hn}/{wn}/{d}/live"] for d in range(3)], axis=1)
        for li, ln in enumerate(("open", "mid", "closed")):
            Y = X[li * 31:(li + 1) * 31]; y = Y.mean(1); se = se_of(Y, Y.shape[1]); fr = fit_all(cs, y, se); lg = fr["logi"]; dbic = fr["lin"]["bic"] - lg["bic"]
            ws = [fit_all(cs, Y[:, rng.integers(0, Y.shape[1], Y.shape[1])].mean(1), se)["logi"]["w"] for _ in range(200)]
            call = classify(dbic, np.percentile(ws, 2.5), np.percentile(ws, 97.5), lg["w"]); rise = y.max() - y.min()
            if rise < 0.05: call = "FLAT (rise < 0.05)"
            P(f"| {wn} | {hn} | {ln} | {y[0]:.3f} / {y[10]:.3f} / {y[20]:.3f} / {y[30]:.3f} | {lg['c0']:.3f} | {lg['w']:.3f} [{np.percentile(ws,2.5):.3f}, {np.percentile(ws,97.5):.3f}] | {dbic:.0f} | {call} |")
            ST[f"C/{wn}/{hn}/{ln}"] = dict(y=y.tolist(), c0=lg["c0"], w=lg["w"], call=call)
P("\n## Time-step check: Part A cell L at dt 0.025 (draws 0-1, N=400) vs dt 0.00625 (draws 0-1, N=200)")
P("| world | harshness | L main (6 cells + RO) | L fine | max abs diff |"); P("|---" * 5 + "|"); mx = 0
for wn in WN:
    for hn in HN:
        a = get("A", hn, wn, "live", 2).mean((0, 2)); b = get("Afine", hn, wn, "live", 2).mean((0, 2)); dd = np.abs(a - b).max(); mx = max(mx, dd)
        P(f"| {wn} | {hn} | " + " ".join(f"{x:.3f}" for x in a) + " | " + " ".join(f"{x:.3f}" for x in b) + f" | {dd:.3f} |")
P(f"Largest difference: {mx:.3f}"); ST["dt_maxdiff"] = float(mx)
(H / "results.md").write_text("\n".join(L)); json.dump(ST, open(H / "stats17.json", "w"), indent=1, default=float)
# charts
fig, ax = plt.subplots(2, 3, figsize=(15, 8))
for i, wn in enumerate(WN):
    for j, hn in enumerate(HN):
        m = np.array(ST[f"A/{wn}/{hn}/cells"]["L"]); a = ax[i, j]; x = np.arange(3)
        a.bar(x - 0.2, m[[0, 2, 4]], 0.4, label="tracking off"); a.bar(x + 0.2, m[[1, 3, 5]], 0.4, label="tracking ON")
        a.set_xticks(x); a.set_xticklabels(["open", "mid", "closed"]); a.set_ylim(0, 1); a.set_title(f"{wn} world, {hn}: liveliness L", fontsize=9)
ax[0, 0].legend(fontsize=8); plt.tight_layout(); plt.savefig(H / "charts/17_factorial.png", dpi=110); plt.close()
fig, ax = plt.subplots(2, 3, figsize=(15, 8))
for i, wn in enumerate(WN):
    for j, hn in enumerate(HN):
        a = ax[i, j]
        for ln in ("open", "mid", "closed"): a.plot(cs * 3, ST[f"C/{wn}/{hn}/{ln}"]["y"], "-o", ms=3, label=ln)
        a.set_ylim(0, 1); a.set_xlabel("tracking strength beta"); a.set_title(f"{wn}, {hn}: L vs tracking strength", fontsize=9)
ax[0, 0].legend(fontsize=8); plt.tight_layout(); plt.savefig(H / "charts/17_tracking_dial.png", dpi=110); plt.close()
fig, ax = plt.subplots(2, 3, figsize=(15, 8))
for i, wn in enumerate(WN):
    for j, hn in enumerate(HN):
        a = ax[i, j]
        for ln in ("open", "mid", "closed"): a.plot(range(6), ST[f"B/{wn}/{hn}/{ln}"]["all"], "-o", label=ln)
        a.set_xticks(range(6)); a.set_xticklabels(ons); a.set_ylim(0, 1); a.set_title(f"{wn}, {hn}: L by tracking onset", fontsize=9)
ax[0, 0].legend(fontsize=8); plt.tight_layout(); plt.savefig(H / "charts/17_onset.png", dpi=110); plt.close()
print("ok")
