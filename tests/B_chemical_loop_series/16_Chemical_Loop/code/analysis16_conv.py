import sys; sys.path.insert(0, '.')
import numpy as np, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
from fits_common import *
H = Path(__file__).resolve().parent.parent; D = np.load(H / "raw16.npz"); C = np.load(H / "raw16_conv.npz"); L = []
def P(s=""): print(s); L.append(s)
P("# Test 16 numerical-convergence check (dt 0.025 main run vs dt 0.00625; N=200 vs 400; every second dial level)\n")
P("Added after the main run, because FIXED-MAX controls showed absurd food-flux values (explicit-Euler instability when u is near its cap of 6). The main-run numbers are kept as pre-registered; this table shows which results survive a 4x finer time step.\n")
P("| harshness | axis | L main (dt .025) at every 4th level | L fine (dt .00625) at the same levels | logistic c0 main -> fine | width main -> fine | max |L diff| |"); P("|---" * 7 + "|")
rows = []
for hn in ("mild", "medium", "harsh"):
    for ax in ("gain", "reliability", "delay"):
        c = C[f"{hn}/{ax}/levels"]; ym = D[f"{hn}/{ax}/live"][::2].mean(1); Ym = D[f"{hn}/{ax}/live"][::2]; yf = C[f"{hn}/{ax}/live"].mean(1); Yf = C[f"{hn}/{ax}/live"]
        fm = fit_all(c, ym, se_of(Ym, 400))["logi"]; ff = fit_all(c, yf, se_of(Yf, 200))["logi"]
        P(f"| {hn} | {ax} | " + " ".join(f"{v:.2f}" for v in ym[::2]) + " | " + " ".join(f"{v:.2f}" for v in yf[::2]) + f" | {fm['c0']:.3f} -> {ff['c0']:.3f} | {fm['w']:.3f} -> {ff['w']:.3f} | {np.abs(ym-yf).max():.2f} |")
P("\n## Controls with constant high activity (400 reactors)")
P("| harshness | condition | L main | alive main | food flux main | L fine | alive fine | food flux fine |"); P("|---" * 8 + "|")
for hn in ("mild", "medium", "harsh"):
    for nm in ("fixed3", "fixed_max"):
        g = lambda A, o: float(np.median(A[f"{hn}/ctrl_{nm}/{o}"])) if o == "flux" else float(A[f"{hn}/ctrl_{nm}/{o}"].mean())
        P(f"| {hn} | {nm} | {g(D,'live'):.3f} | {g(D,'alive'):.3f} | {g(D,'flux'):.3g} (median) | {g(C,'live'):.3f} | {g(C,'alive'):.3f} | {g(C,'flux'):.3g} (median) |")
P("\n## Gain-axis tail (does high gain hurt?): L at g = 6, 9, 12")
for hn in ("mild", "medium", "harsh"):
    c = C[f"{hn}/gain/levels"]; i = [int(np.argmin(abs(c - x))) for x in (0.5, 0.75, 1.0)]
    P(f"- {hn}: main " + ", ".join(f"{D[f'{hn}/gain/live'][::2].mean(1)[j]:.2f}" for j in i) + " | fine " + ", ".join(f"{C[f'{hn}/gain/live'].mean(1)[j]:.2f}" for j in i) + " | mean food flux fine at g=12: %.2f" % np.median(C[f"{hn}/gain/flux"][-1]))
(H / "results_convergence.md").write_text("\n".join(L))
