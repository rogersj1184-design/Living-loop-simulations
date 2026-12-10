#!/usr/bin/env python3
"""Confirmatory analysis per PLAN.md (primary on all 300 validation configurations) + labelled secondaries."""
import json, numpy as np
from pathlib import Path
from fit_lci import load
import analyze
R = Path(__file__).resolve().parent.parent / "results"; D = Path(__file__).resolve().parent.parent / "data"
m = load(["validate.npz"]); cells = json.load(open(D / "validate_cells.json"))
out, sc, p = analyze.analyze(m, B=1000)
P = {}
P["P1_AUC>=0.85_and_CIlow>=0.80"] = bool(out["AUC"]["LCI"] >= 0.85 and out["CI95"]["AUC_LCI"][0] >= 0.80)
P["P2a_config_spearman>=0.70"] = bool(out["spearman_config_meanLCI_vs_survrate"] >= 0.70)
P["P2b_creature_spearman>=0.50"] = bool(out["spearman_creature_LCI_vs_survtime"] >= 0.50)
P["P3_ECE<=0.05_and_slope_in_0.8-1.25"] = bool(out["calibration"]["ECE"] <= 0.05 and 0.8 <= out["calibration"]["cal_slope"] <= 1.25)
P["P4_beats_all_four_components"] = bool(all(v["CI95"][0] > 0 and v["p_holm"] < 0.05 for v in out["beats_components"].values()))
P["P5_LCI50_in_0.34-0.54"] = bool(0.34 <= out["knee"]["LCI50"] <= 0.54)
w = out["knee"]["width10_90"]; P["P5_shape"] = "knee (switch-like)" if w <= 0.25 else ("ramp (dial-like)" if w > 0.5 else "steep dial")
if P["P1_AUC>=0.85_and_CIlow>=0.80"] and P["P2a_config_spearman>=0.70"] and P["P2b_creature_spearman>=0.50"] and P["P4_beats_all_four_components"]: v = "CONFIRMED"
elif P["P1_AUC>=0.85_and_CIlow>=0.80"]: v = "PARTLY CONFIRMED"
else: v = "NOT CONFIRMED"
out["predictions"] = P; out["verdict"] = v
# secondary: per world
dv = np.array([cells[int(c)]["d"] for c in m["cell"]]); sec = {}
for d in (0.03, 0.06, 0.045):
    s = dv == d; sub = {k: v2[s] for k, v2 in m.items()}
    o, _, _ = analyze.analyze(sub, B=300)
    sec[f"world_d={d}"] = dict(n=o["n_creatures"], survival=o["survival_rate"], AUC=o["AUC"], AUC_CI=o["CI95"]["AUC_LCI"], spearman_config=o["spearman_config_meanLCI_vs_survrate"],
                               knee=o["knee"], knee_CI=o["CI95"]["LCI50"], ECE=o["calibration"]["ECE"], cal_slope=o["calibration"]["cal_slope"])
out["secondary_per_world"] = sec
mc = load(["validate_controls.npz"]); cc = json.load(open(D / "validate_controls_cells.json")); scc = analyze.scores(mc)
out["secondary_controls"] = {f'{cc[i]["tag"]}_d={cc[i]["d"]}': dict(median_LCI=float(np.median(scc["LCI"][mc["cell"] == i])), max_LCI=float(np.max(scc["LCI"][mc["cell"] == i])),
                             survival=float(mc["alive"][mc["cell"] == i].mean())) for i in range(len(cc))}
json.dump(out, open(R / "validation_results.json", "w"), indent=1, default=float)
np.savez_compressed(R / "validation_scores.npz", **{k: v2.astype(np.float32) for k, v2 in sc.items()}, p=p.astype(np.float32), alive=m["alive"].astype(np.float32), cell=m["cell"].astype(np.int32))
print(v); print(json.dumps(P, indent=0))
