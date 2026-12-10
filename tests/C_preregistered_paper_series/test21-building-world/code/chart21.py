import json, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
S = json.load(open("../results/stats_test21.json"))["conditions"]
C = list(S); lab = [c.replace("_", " ").replace("NO ", "no ").replace("FULL NOBUILD", "FULL, no building") for c in C]
grp = {"FULL": "#1b7837", "FULL_NOBUILD": "#5aae61", "REACTIVE": "#888888"}
col = [grp.get(c, "#2166ac" if c in ("NO_SELF","NO_PREDICT","NO_FEEL","NO_DAMAGE_SENSE","NO_REPLAY","NO_REPAIR") else "#b2182b") for c in C]
fig, ax = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw=dict(width_ratios=[1.6, 1]))
x = np.arange(len(C)); w = 0.38
for off, key, alpha, name in ((-w/2, "survival", 1.0, "Survived 800 steps"), (w/2, "thriving", 0.5, "Thriving (comfortable ≥ half of life)")):
    v = [S[c][key]["pct"] for c in C]; lo = [S[c][key]["pct"] - S[c][key]["ci"][0] for c in C]; hi = [S[c][key]["ci"][1] - S[c][key]["pct"] for c in C]
    ax[0].bar(x + off, v, w, color=col, alpha=alpha, yerr=[lo, hi], capsize=2, label=name, edgecolor="k", linewidth=0.4)
ax[0].axhline(S["FULL"]["survival"]["pct"], color="#1b7837", ls=":", lw=1)
ax[0].set_xticks(x); ax[0].set_xticklabels(lab, rotation=40, ha="right", fontsize=9); ax[0].set_ylabel("% of creatures (Wilson 95% CI)")
ax[0].set_title("Survival and thriving: no ablation of the six 'quiet' pillars differs from the full loop\n(blue = Test 17 no-effect pillars, red = Test 17 essentials; all primary Holm p = 1)", fontsize=10)
ax[0].legend(fontsize=9, loc="upper right"); ax[0].set_ylim(0, 75)
C2 = [c for c in C if c not in ("FULL_NOBUILD", "REACTIVE")]; x2 = np.arange(len(C2))
ax[1].bar(x2, [S[c]["builds_mean"] for c in C2], color=[col[C.index(c)] for c in C2], edgecolor="k", linewidth=0.4)
ax[1].set_ylabel("BUILD acts per life (mean)")
a2 = ax[1].twinx(); a2.plot(x2, [100 * S[c]["frac_life_on_shelter"] for c in C2], "ko-", ms=4, label="% of life on a shelter")
a2.set_ylabel("% of life spent on a shelter (S ≥ 0.25)"); a2.set_ylim(0, 12); a2.legend(fontsize=9, loc="upper right")
ax[1].set_xticks(x2); ax[1].set_xticklabels([lab[C.index(c)] for c in C2], rotation=40, ha="right", fontsize=9)
ax[1].set_title("They do build and use shelters — but 'prediction unused'\nbuilds as much as the full loop (building is not foresight-driven)", fontsize=10)
fig.suptitle("Test 21 — Building (niche-construction) world: 60 seeds × 3 temperaments, seeds 6001-6060", fontsize=12, weight="bold")
fig.tight_layout(); fig.savefig("../results/test21_building_world_chart.png", dpi=150); print("ok")
