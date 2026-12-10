"""Post-hoc supplementary check (not pre-registered): do open-loop controls survive a world with NO perturbation events (only chronic damage, noise, +-20% food modulation)? dt=0.0125, N=400."""
import sys; sys.path.insert(0, '.')
import numpy as np, sim16 as S
from pathlib import Path
H = Path(__file__).resolve().parent.parent; D = np.load(H / "raw16.npz"); S.DT = 0.0125; S.ACTIVE = set(); L = ["# Post-hoc: no perturbation events (chronic damage + noise + food modulation only); dt=0.0125, N=400 (NOT pre-registered)\n", "| harshness | condition | alive | persistence (time/95) | L |", "|---|---|---|---|---|"]
for hi, (hn, h) in enumerate(S.HARSH.items()):
    for nm, kw in (("closed_loop_nominal", dict()), ("open_none (u=1)", dict(mode="fixed", ufix=np.full(3, 1.0))), ("fixed_mean (same mean u as closed loop)", dict(mode="fixed", ufix=D[f"{hn}/ctrl_ubar"])), ("fixed3 (u=3)", dict(mode="fixed", ufix=np.full(3, 3.0)))):
        g = np.full(400, 6.0 if nm.startswith("closed") else 0.0)
        r = S.simulate(400, g, np.ones(400), np.zeros(400), np.ones((400, 3), bool), h, 18000 + hi, 400, **kw)
        L.append(f"| {hn} | {nm} | {r['alive'].mean():.3f} | {r['surv'].mean():.3f} | {r['live'].mean():.3f} |")
print("\n".join(L)); (H / "results_posthoc_noevents.md").write_text("\n".join(L))
