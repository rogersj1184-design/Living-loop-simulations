"""Post-hoc diagnostic (not pre-registered): why does open loop die even with no events? separate noise from heterogeneity. mild/medium, no events, dt=0.0125, N=200, u fixed 1 or 3."""
import sys; sys.path.insert(0, '.')
import numpy as np, sim16 as S
from pathlib import Path
H = Path(__file__).resolve().parent.parent; S.DT = 0.0125; S.ACTIVE = set(); L = ["# Post-hoc diagnostic: open loop, NO events. noise (Omega=300 vs none) x heterogeneity (sd 0.12/0.18 vs none); dt=0.0125, N=200 (NOT pre-registered)\n", "| harshness | u fixed | noise | heterogeneity | alive | persistence (time/95) |", "|---|---|---|---|---|---|"]
for hn in ("mild", "medium"):
    h = S.HARSH[hn]
    for uf in (1.0, 3.0):
        for om, ntxt in ((300.0, "on"), (1e14, "off")):
            for het, htxt in ((0.12, "on"), (0.0, "off")):
                S.OMEGA = om; r = S.simulate(200, np.zeros(200), np.ones(200), np.zeros(200), np.ones((200, 3), bool), h, 19000, 200, mode="fixed", ufix=np.full(3, uf), het=het)
                L.append(f"| {hn} | {uf:.0f} | {ntxt} | {htxt} | {r['alive'].mean():.2f} | {r['surv'].mean():.3f} |")
print("\n".join(L)); (H / "results_posthoc_diagnostic.md").write_text("\n".join(L))
