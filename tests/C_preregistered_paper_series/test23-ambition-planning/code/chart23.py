import json, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
S = json.load(open("../results/stats_test23.json"))["conditions"]
C = ["FULL", "NO_PLANNER", "NO_SELF", "NO_FEEL", "NO_DAMAGE_SENSE", "NO_AMBITION", "FULL_NOBUILD", "REACTIVE", "OPEN", "NO_MEMORY", "NO_ENERGY_SENSE"]
lab = {"FULL": "FULL\n(ambition +\nplanner)", "NO_AMBITION": "no ambition\n(T22 utility)", "NO_PLANNER": "planner off", "NO_SELF": "no projected\nself", "NO_FEEL": "no feelings",
       "NO_DAMAGE_SENSE": "no damage\nsense", "FULL_NOBUILD": "FULL, building\nimpossible", "REACTIVE": "reactive", "OPEN": "open loop",
       "NO_MEMORY": "no memory", "NO_ENERGY_SENSE": "no energy\nsense"}
col = {"FULL": "#1b7837", "FULL_NOBUILD": "#5aae61", "REACTIVE": "#888888"}
cc = [col.get(c, "#2166ac" if c in ("NO_PLANNER", "NO_SELF", "NO_FEEL", "NO_DAMAGE_SENSE", "NO_AMBITION") else "#b2182b") for c in C]
fig, ax = plt.subplots(1, 3, figsize=(18, 6.2), gridspec_kw=dict(width_ratios=[1.7, 0.8, 1]))
x = np.arange(len(C)); w = 0.38
for off, key, al, nm in ((-w/2, "survival", 1, "Survived 800 steps"), (w/2, "thriving", 0.5, "Thriving (comfortable ≥ half of life)")):
    v = [S[c][key]["pct"] for c in C]; e = [[S[c][key]["pct"] - S[c][key]["ci"][0] for c in C], [S[c][key]["ci"][1] - S[c][key]["pct"] for c in C]]
    ax[0].bar(x + off, v, w, color=cc, alpha=al, yerr=e, capsize=2, edgecolor="k", lw=0.4, label=nm)
ax[0].set_xticks(x); ax[0].set_xticklabels([lab[c] for c in C], fontsize=7, rotation=35, ha="right"); ax[0].set_ylabel("% of creatures (Wilson 95% CI)")
ax[0].set_ylim(0, 60); ax[0].legend(fontsize=9)
ax[0].set_title("No ablation differs significantly from the full loop (all primary Holm p >= 0.24);\nclosest: no projected self survives less (16% vs 27%, raw p = 0.02, Holm 0.24)", fontsize=10)
H = [10, 50, 100, 200]; HC = ["H10", "H50", "FULL", "H200"]
for key, mk, nm in (("survival", "o-", "survival"), ("thriving", "s--", "thriving")):
    v = np.array([S[c][key]["pct"] for c in HC]); lo = np.array([S[c][key]["ci"][0] for c in HC]); hi = np.array([S[c][key]["ci"][1] for c in HC])
    ax[1].plot(H, v, mk, color="#1b7837", label=nm); ax[1].fill_between(H, lo, hi, color="#1b7837", alpha=0.12)
ax[1].set_xscale("log"); ax[1].set_xticks(H); ax[1].set_xticklabels(H); ax[1].set_xlabel("planning horizon (steps)"); ax[1].set_ylim(0, 50)
ax[1].set_title("Horizon sweep: flat — neither dial nor cliff\n(trend p = 0.48 / 0.66)", fontsize=10); ax[1].legend(fontsize=9)
C3 = ["FULL", "NO_PLANNER", "NO_SELF", "NO_FEEL", "NO_DAMAGE_SENSE", "NO_AMBITION", "OPEN", "NO_MEMORY", "NO_ENERGY_SENSE"]; x3 = np.arange(len(C3))
bot = np.zeros(len(C3))
for k, colr, nm in (("shelters", "#8c510a", "shelter acts"), ("paths", "#d8b365", "path acts"), ("deposits", "#5ab4ac", "deposits"), ("withdrawals", "#01665e", "withdrawals")):
    v = np.array([S[c][k] for c in C3]); ax[2].bar(x3, v, bottom=bot, color=colr, label=nm, edgecolor="k", lw=0.3); bot += v
ax[2].set_xticks(x3); ax[2].set_xticklabels([lab[c] for c in C3], fontsize=7.5, rotation=30, ha="right"); ax[2].set_ylabel("acts per life (mean)")
a2 = ax[2].twinx(); a2.plot(x3, [100 * S[c]["frac_life_on_shelter"] for c in C3], "ko", label="% of life spent on a shelter"); a2.set_ylim(0, 40)
a2.set_ylabel("% of life on a shelter (S >= 0.25)"); ax[2].legend(fontsize=8, loc="upper right"); a2.legend(fontsize=8, loc="upper center")
ax[2].set_title("Planner changes behaviour (2x investing, 5x time sheltered)\nbut not survival or thriving", fontsize=10)
fig.suptitle("Test 23 — Ambition (valued surplus) + committed multi-step plans. 60 seeds × 3 temperaments, seeds 8001-8060, life 800 steps", fontsize=12, weight="bold")
fig.tight_layout(); fig.savefig("../results/test23_ambition_planning_chart.png", dpi=150); print("ok")
