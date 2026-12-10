#!/usr/bin/env python3
import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from pathlib import Path
from analyze import sig
R = Path(__file__).resolve().parent.parent / "results"
V = json.load(open(R / "validation_results.json")); S = np.load(R / "validation_scores.npz"); Tr = json.load(open(R / "train_metrics_EXPLORATORY.json"))
L = S["LCI"]; y = S["alive"]
fig, ax = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw=dict(width_ratios=[1.6, 1]))
edges = np.linspace(0, 1, 41); mid = (edges[:-1] + edges[1:]) / 2; idx = np.clip(np.digitize(L, edges) - 1, 0, 39)
for b in range(40):
    s = idx == b; n = s.sum()
    if n < 20: continue
    k = y[s].sum(); ph = k / n; z = 1.96; den = 1 + z * z / n; c = (ph + z * z / (2 * n)) / den; h = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    ax[0].errorbar(mid[b], ph, yerr=[[max(0.0, ph - (c - h))], [max(0.0, (c + h) - ph)]], fmt="o", color="#1f5f8b", ms=np.clip(np.sqrt(n) / 6, 3, 11), capsize=2, alpha=0.9)
kn = V["knee"]; ci = V["CI95"]; xx = np.linspace(0, 0.72, 400)
ax[0].plot(xx, kn["lo"] + (kn["hi"] - kn["lo"]) * sig((xx - kn["LCI50"]) / (kn["width10_90"] / (2 * np.log(9)))), color="#c0392b", lw=2, label="fitted curve (validation)")
tk = Tr["knee"]; ax[0].plot(xx, tk["lo"] + (tk["hi"] - tk["lo"]) * sig((xx - tk["LCI50"]) / (tk["width10_90"] / (2 * np.log(9)))), color="gray", lw=1.2, ls="--", label="fitting-data curve (exploratory)")
ax[0].axvspan(ci["LCI50"][0], ci["LCI50"][1], color="#c0392b", alpha=0.15)
ax[0].axvline(kn["LCI50"], color="#c0392b", ls=":", lw=1.5)
ax[0].annotate(f"knee LCI50 = {kn['LCI50']:.2f}\n95% CI {ci['LCI50'][0]:.2f}-{ci['LCI50'][1]:.2f}\n10-90% rise: {kn['LCI10']:.2f} to {kn['LCI90']:.2f}",
               xy=(kn["LCI50"], 0.5), xytext=(kn["LCI50"] + 0.06, 0.18), arrowprops=dict(arrowstyle="->", color="#c0392b"), fontsize=9.5, color="#7b241c")
ax[0].set_xlabel("Loop Closure Index (LCI), measured from behaviour"); ax[0].set_ylabel("fraction surviving all 400 ticks")
ax[0].set_title(f"Fresh seeds + held-out loop settings: {V['n_creatures']:,} creatures, {V['n_configs']} configurations\nAUC {V['AUC']['LCI']:.3f}  |  config Spearman {V['spearman_config_meanLCI_vs_survrate']:.2f}", fontsize=10.5)
ax[0].set_xlim(-0.02, 0.72); ax[0].set_ylim(-0.03, 1.03); ax[0].legend(loc="upper left", fontsize=9); ax[0].grid(alpha=0.25)
names = ["LCI", "Strength", "Coverage", "Timeliness", "InfoFlow_MI", "raw_gain", "raw_duty", "raw_neg_latency"]
lab = ["LCI (all three)", "strength only", "coverage only", "timeliness only", "info flow (MI)", "raw gain", "raw duty", "raw latency"]
vals = [V["AUC"][n] for n in names]; cols = ["#c0392b"] + ["#5d6d7e"] * 4 + ["#aab7b8"] * 3
ax[1].barh(range(len(names))[::-1], vals, color=cols)
for i, v in enumerate(vals): ax[1].text(v + 0.01, len(names) - 1 - i, f"{v:.2f}", va="center", fontsize=9)
ax[1].set_yticks(range(len(names))[::-1]); ax[1].set_yticklabels(lab); ax[1].axvline(0.5, color="k", lw=0.8, ls=":")
ax[1].set_xlim(0, 1.08); ax[1].set_xlabel("AUC for survival (0.5 = coin flip)"); ax[1].set_title("One number vs single parts (validation)", fontsize=10.5)
fig.suptitle(f"Loop meter: survival vs Loop Closure Index  -  verdict: {V['verdict']}", fontsize=12.5, fontweight="bold")
fig.tight_layout(); fig.savefig(R / "loop_meter_chart.png", dpi=150); print("saved")
