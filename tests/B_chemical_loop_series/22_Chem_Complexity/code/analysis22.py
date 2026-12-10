import numpy as np, json
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent.parent; D = np.load(H / "raw22_main.npz"); KS = (0, 4, 12, 36); HN = ("mild", "medium", "harsh"); L = []; ST = {}
def P(s=""): print(s); L.append(s)
P("# Test 22 results (auto-generated). 5 random networks per K (each with its own world draw) x 400 reactors; mean [min-max over networks]\n")
P("| harshness | K extra species | OPEN L | OPEN alive | CLOSED L | CLOSED alive | food flux OPEN / CLOSED |"); P("|---" * 7 + "|")
for hn in HN:
    for K in KS:
        g = lambda k, i: np.array([D[f"{hn}/{K}/{d}/{k}"][i].mean() for d in range(5)])
        oL, oA, cL, cA = g("live", 0), g("alive", 0), g("live", 1), g("alive", 1); fo, fc = g("flux", 0), g("flux", 1)
        P(f"| {hn} | {K} | {oL.mean():.3f} [{oL.min():.3f}-{oL.max():.3f}] | {oA.mean():.3f} | {cL.mean():.3f} [{cL.min():.3f}-{cL.max():.3f}] | {cA.mean():.3f} | {fo.mean():.2f} / {fc.mean():.2f} |")
        ST[f"{hn}/{K}"] = dict(openL=oL.tolist(), openA=oA.tolist(), closedL=cL.tolist(), closedA=cA.tolist(), flux=[fo.mean(), fc.mean()])
P("\n## Predictions")
c0 = {hn: np.mean(ST[f"{hn}/0"]["closedL"]) for hn in HN}
P("1. OPEN L < 0.5 x CLOSED(K=0) L at every K and harshness: " + ("yes" if all(np.mean(ST[f"{hn}/{K}"]["openL"]) < 0.5 * c0[hn] for hn in HN for K in KS) else "NO") + "; max OPEN alive over all cells: %.3f" % max(max(ST[f"{hn}/{K}"]["openA"]) for hn in HN for K in KS))
for hn in HN:
    d = np.mean(ST[f"{hn}/36"]["closedL"]) - c0[hn]; P(f"2. {hn}: CLOSED L(K=36) - L(K=0) = {d:+.3f}" + ("" if hn == "harsh" else (" (within 0.10: yes)" if abs(d) < 0.10 else " (within 0.10: NO)")))
for hn in HN:
    so = max(np.ptp(ST[f"{hn}/{K}"]["openL"]) for K in KS); sc = max(np.ptp(ST[f"{hn}/{K}"]["closedL"]) for K in KS); P(f"3. {hn}: largest network-to-network range of L, OPEN {so:.3f}, CLOSED {sc:.3f}")
F = H / "raw22_fine.npz"
if F.exists():
    Fd = np.load(F); P("\n## Time-step check (dt 0.00625 vs 0.025; networks 0-1; L OPEN / CLOSED)"); mx = 0
    for hn in HN:
        for K in KS:
            a = [np.mean([D[f"{hn}/{K}/{d}/live"][i].mean() for d in range(2)]) for i in (0, 1)]; b = [np.mean([Fd[f"{hn}/{K}/{d}/live"][i].mean() for d in range(2)]) for i in (0, 1)]
            mx = max(mx, abs(a[0] - b[0]), abs(a[1] - b[1])); P(f"- {hn} K={K}: main {a[0]:.3f} / {a[1]:.3f}, fine {b[0]:.3f} / {b[1]:.3f}")
    P(f"Largest difference {mx:.3f}"); ST["dt_maxdiff"] = mx
(H / "results.md").write_text("\n".join(L)); json.dump(ST, open(H / "stats22.json", "w"), indent=1, default=float)
fig, ax = plt.subplots(1, 3, figsize=(14, 4))
for j, hn in enumerate(HN):
    for key, lab in (("openL", "open loop"), ("closedL", "closed loop")):
        m = [np.mean(ST[f"{hn}/{K}"][key]) for K in KS]; lo = [np.min(ST[f"{hn}/{K}"][key]) for K in KS]; hi = [np.max(ST[f"{hn}/{K}"][key]) for K in KS]
        ax[j].errorbar(range(4), m, yerr=[np.subtract(m, lo), np.subtract(hi, m)], marker="o", capsize=3, label=lab)
    ax[j].set_xticks(range(4)); ax[j].set_xticklabels([str(k) for k in KS]); ax[j].set_xlabel("extra species in random network (K)"); ax[j].set_ylim(-0.02, 1); ax[j].set_title(f"{hn}: liveliness L (range over 5 networks)", fontsize=9)
ax[0].legend(); plt.tight_layout(); plt.savefig(H / "charts/22_complexity.png", dpi=110)
