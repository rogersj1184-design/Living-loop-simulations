# POST-HOC (not pre-registered): is the width of the gain-axis transition set by population heterogeneity in how much loop each creature needs?
import numpy as np, sim15 as S
from pathlib import Path
src = open(Path(__file__).resolve().parent / "analysis15.py").read().split("rng = np.random.default_rng(15)")[0]
g = {"__file__": str(Path(__file__).resolve().parent / "analysis15.py")}; exec(src, g)
fit_all, se_of = g["fit_all"], g["se_of"]
lines = ["\n## POST-HOC (not pre-registered): gain-axis width vs population heterogeneity (medium harshness d=0.06; lognormal sd of per-variable drift multipliers)"]
lines.append("| drift heterogeneity sd | fraction alive: c0 | width w (alive) | liveliness c0 | width w (L) |"); lines.append("|---|---|---|---|---|")
for sd in (0.0, 0.1, 0.25, 0.5):
    r = np.random.default_rng([15001, 1])
    W = S.world(15001, 0.06)
    r2 = np.random.default_rng([15001, 1]); dk = 0.06 * np.exp(r2.normal(0, sd, (S.M, S.K))) * r2.choice([-1.0, 1.0], (S.M, S.K)); W["dk"] = dk
    c = np.linspace(0, 1, 41); cu = S.curve("gain", c, W); res = {}
    for o in ("alive", "live"):
        Y = cu[o].astype(float); f = fit_all(c, Y.mean(1), se_of(Y)); res[o] = (f["logi"]["c0"], f["logi"]["w"])
    lines.append(f"| {sd} | {res['alive'][0]:.3f} | {res['alive'][1]:.3f} | {res['live'][0]:.3f} | {res['live'][1]:.3f} |")
print("\n".join(lines)); open(Path(__file__).resolve().parent.parent / "results_posthoc_het.md", "w").write("\n".join(lines))
