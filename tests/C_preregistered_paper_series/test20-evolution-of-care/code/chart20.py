import json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
S = json.load(open("../results/stats_test20.json"))
fig, ax = plt.subplots(figsize=(12, 6.5))
STY = {"EVOLVE": ("#2A9D8F", "Weak newborns, own child (EVOLVE)"), "S1": ("#E9C46A", "Newborns fully self-regulating (s = 1)"),
       "NONKIN": ("#E76F51", "Care goes to a random non-kin child"), "DRIFT": ("#8D99AE", "Neutral drift (K has no effect)")}
g = np.arange(31)
for c, (col, lab) in STY.items():
    M = np.array(S["trajectories"][c], float)
    for row in M:
        ax.plot(g, row, color=col, alpha=0.18, lw=0.8)
    med = np.nanmedian(M, 0); lo, hi = np.nanpercentile(M, [10, 90], 0)
    ax.fill_between(g, lo, hi, color=col, alpha=0.15)
    e = S[c]["established"]
    ax.plot(g, med, color=col, lw=2.5, label=f"{lab}: final median K {S[c]['median']:.2f}, established {e['k']}/{e['n']}")
ax.axhline(S["threshold"], color="black", ls="--", lw=1)
ax.text(0.3, S["threshold"] + 0.01, f"'care established' threshold K = {S['threshold']:.2f} (pre-registered rule)", fontsize=8)
ax.axhline(0.5, color="#2A9D8F", ls=":", lw=1); ax.text(0.3, 0.51, "Test 19 hand-set K = 0.5", fontsize=8, color="#2A9D8F")
ax.set_xlabel("Generation"); ax.set_ylabel("Population mean kin stake K (inherited gene; starts at 0)")
ax.set_title("Test 20 - does care evolve? (12 replicate populations per condition, N = 12, changing world)\n"
             "thin lines = replicates, thick = median, band = 10-90%", fontsize=11)
ax.legend(fontsize=9, loc="upper left"); ax.set_xlim(0, 30); ax.set_ylim(bottom=0)
fig.tight_layout(); fig.savefig("../results/test20_evolution_of_care_chart.png", dpi=160); print("saved")
