"""Chart only: K trajectories per brain (Test 20 chart style). usage: t29_chart.py <resultsdir>"""
import json, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = sys.argv[1] if len(sys.argv) > 1 else "../results"
S = json.load(open(f"{R}/stats_test29.json"))
STY = {"EVOLVE": ("#2A9D8F", "Weak newborns, own child (EVOLVE)"), "S1": ("#E9C46A", "Newborns fully self-regulating (S1)"),
       "NONKIN": ("#E76F51", "Care goes to a non-kin child (NONKIN)"), "DRIFT": ("#8D99AE", "Neutral drift (DRIFT)")}
NAME = {"A": "Brain A (evolved recurrent net)", "B": "Brain B (TD reinforcement learner)"}
fig, axes = plt.subplots(1, 2, figsize=(16, 6.8), sharey=True)
g = np.arange(31)
for ax, b in zip(axes, "AB"):
    O = S[b]
    for c, (col, lab) in STY.items():
        M = np.array(O["trajectories"][c], float)
        for row in M:
            ax.plot(g, row, color=col, alpha=0.12, lw=0.7)
        med = np.nanmedian(M, 0); lo, hi = np.nanpercentile(M, [10, 90], 0)
        ax.fill_between(g, lo, hi, color=col, alpha=0.12)
        e = O[c]["established"]
        ax.plot(g, med, color=col, lw=2.5, label=f"{lab}: median K {O[c]['median']:.2f}, established {e['k']}/{e['n']}")
    ax.axhline(O["threshold"], color="black", ls="--", lw=1)
    ax.text(0.3, O["threshold"] + 0.01, f"'care established' K = {O['threshold']:.2f}", fontsize=8)
    ax.axhline(0.5, color="#2A9D8F", ls=":", lw=1); ax.text(0.3, 0.51, "hand-set K = 0.5 (Tests 19, 28)", fontsize=8, color="#2A9D8F")
    p = {x["test"]: x["p_holm"] for x in O["primary"]}
    ax.set_title(f"{NAME[b]}\nEVOLVE vs DRIFT final K: Holm p = {p['final K EVOLVE vs DRIFT (Mann-Whitney)']:.2g}; "
                 f"vs NONKIN: {p['final K EVOLVE vs NONKIN (Mann-Whitney)']:.2g}", fontsize=10)
    ax.set_xlabel("Generation"); ax.set_xlim(0, 30); ax.legend(fontsize=8, loc="upper left")
axes[0].set_ylabel("Population mean kin stake K (inherited; starts at 0)"); axes[0].set_ylim(bottom=0)
fig.suptitle("Test 29 - does care evolve with the new brains? (thin = replicate populations, thick = median, band = 10-90%)", fontsize=12)
fig.tight_layout(); fig.savefig(f"{R}/test29_evolution_of_care_new_brains_chart.png", dpi=150); print("saved")
