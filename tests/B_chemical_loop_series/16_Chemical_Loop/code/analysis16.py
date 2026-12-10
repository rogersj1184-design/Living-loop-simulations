#!/usr/bin/env python3
import json, warnings, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fits_common import *
H = Path(__file__).resolve().parent.parent
D = np.load(H / "raw16.npz"); B = 300; M = 400
HN = ["mild", "medium", "harsh"]; AX = ["gain", "reliability", "delay"]; OUT = ["live", "alive", "surv", "err", "rec"]
L = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); L.append(s)
rng = np.random.default_rng(16); summ = {}; boot = {}
for hn in HN:
    for ax in AX:
        c = D[f"{hn}/{ax}/levels"].astype(float)
        for o in OUT:
            Y = D[f"{hn}/{ax}/{o}"].astype(float); y = Y.mean(1); se = se_of(Y, M); f = fit_all(c, y, se)
            rec = dict(c0=f["logi"]["c0"], w=f["logi"]["w"], step_c0=f["step"]["c0"], dbic_lin_logi=f["lin"]["bic"] - f["logi"]["bic"], dbic_step_logi=f["step"]["bic"] - f["logi"]["bic"],
                       lo=float(f["logi"]["par"][0]), hi=float(f["logi"]["par"][1]), span=float(abs(f["logi"]["par"][1] - f["logi"]["par"][0])))
            if o in ("live", "alive"):
                c0s, ws, sc = [], [], []
                for b in range(B):
                    idx = rng.integers(0, M, M); fb = fit_all(c, Y[:, idx].mean(1), se); c0s.append(fb["logi"]["c0"]); ws.append(fb["logi"]["w"]); sc.append(fb["step"]["c0"])
                rec.update(c0_ci=[float(np.percentile(c0s, 2.5)), float(np.percentile(c0s, 97.5))], w_ci=[float(np.percentile(ws, 2.5)), float(np.percentile(ws, 97.5))], step_ci=[float(np.percentile(sc, 2.5)), float(np.percentile(sc, 97.5))])
                boot[(hn, ax, o)] = np.array(c0s)
                rec["call"] = classify(rec["dbic_lin_logi"], rec["w_ci"][0], rec["w_ci"][1], rec["w"])
            summ[f"{hn}/{ax}/{o}"] = rec
    print("fit", hn, flush=True)
# coverage
cov = {}
for hn in HN:
    c = D[f"{hn}/coverage/levels"]; subs = D[f"{hn}/coverage/subsets"]; Ly = D[f"{hn}/coverage/live"].mean(1); Al = D[f"{hn}/coverage/alive"].mean(1)
    n = subs.sum(1); L0 = Ly[n == 0].mean(); L3 = Ly[n == 3].mean(); best2 = Ly[n == 2].max()
    jump = (L3 - best2) / max(L3 - L0, 1e-9)
    cov[hn] = dict(call="CLIFF" if jump >= 0.5 else "GRADED", jump_share=float(jump), L_by_subset={str(tuple(int(x) for x in s)): float(v) for s, v in zip(subs, Ly)}, alive_by_subset={str(tuple(int(x) for x in s)): float(v) for s, v in zip(subs, Al)})
json.dump(dict(summ=summ, cov=cov), open(H / "stats16.json", "w"), indent=1)
P("# Test 16 results (auto-generated)\n")
for o, nm in (("live", "LIVELINESS INDEX (primary)"), ("alive", "FRACTION ALIVE AT END (second)")):
    P(f"## {nm}: transition fits per axis and harshness")
    P("| harshness | axis | call | logistic c0 [95% CI] | 10-90% width w [95% CI] | step c0 [CI] | dBIC lin-logistic | dBIC step-logistic (>0: logistic better) | rise (hi-lo) |"); P("|---" * 9 + "|")
    for hn in HN:
        for ax in AX:
            r = summ[f"{hn}/{ax}/{o}"]
            P(f"| {hn} | {ax} | {r['call']} | {r['c0']:.3f} [{r['c0_ci'][0]:.3f}, {r['c0_ci'][1]:.3f}] | {r['w']:.3f} [{r['w_ci'][0]:.3f}, {r['w_ci'][1]:.3f}] | {r['step_c0']:.3f} [{r['step_ci'][0]:.3f}, {r['step_ci'][1]:.3f}] | {r['dbic_lin_logi']:.0f} | {r['dbic_step_logi']:.0f} | {r['span']:.2f} |")
    P("")
P("## Coverage axis (all 8 subsets of regulated species; L / fraction alive)")
P("| harshness | call | share of rise in last step (2 -> 3 covered) | " + " | ".join(cov["mild"]["L_by_subset"].keys()) + " |"); P("|---" * (3 + 8) + "|")
for hn in HN:
    P(f"| {hn} | {cov[hn]['call']} | {cov[hn]['jump_share']:.2f} | " + " | ".join(f"{cov[hn]['L_by_subset'][k]:.2f} / {cov[hn]['alive_by_subset'][k]:.2f}" for k in cov[hn]["L_by_subset"]) + " |")
P("(subset order = (M1,M2,M3) regulated: 1 yes, 0 no)")
P("\n## Other outcomes (point fits only)")
P("| harshness | axis | outcome | c0 | w | dBIC lin-logistic |"); P("|---" * 6 + "|")
for hn in HN:
    for ax in AX:
        for o in ("surv", "err", "rec"):
            r = summ[f"{hn}/{ax}/{o}"]; P(f"| {hn} | {ax} | {o} | {r['c0']:.3f} | {r['w']:.3f} | {r['dbic_lin_logi']:.0f} |")
calls = {(hn, ax): summ[f"{hn}/{ax}/live"]["call"] for hn in HN for ax in AX}
for hn in HN: calls[(hn, "coverage")] = "SHARP" if cov[hn]["call"] == "CLIFF" else "SMOOTH"
AX4 = AX + ["coverage"]
sharp_med = sum(calls[("medium", ax)] == "SHARP" for ax in AX4); sharp_all = sum(v == "SHARP" for v in calls.values()); steep_all = sum(v in ("SHARP", "STEEP-CONTINUOUS") for v in calls.values())
verdict = "SUPPORTED" if (sharp_med >= 3 and sharp_all >= 8) else ("PARTLY" if steep_all >= 8 else "REJECTED")
P(f"\n## Pre-registered verdict rule on L: SHARP on {sharp_med}/4 axes at medium harshness, {sharp_all}/12 overall, SHARP-or-STEEP {steep_all}/12 -> claim {verdict}")
P("Calls on L: " + "; ".join(f"{hn}/{ax}: {calls[(hn, ax)]}" for hn in HN for ax in AX4))
sk = json.load(open(H / "prediction_skeleton16.json")); G = {"mild": 0.0, "medium": 0.125, "harsh": 0.25}
P("\n## Predictions vs observed (L logistic c0)")
P("| harshness | axis | predicted range | observed c0 [CI] | step c0 | as predicted? |"); P("|---" * 6 + "|")
for hn in HN:
    g = G[hn]; rr = g / 6 * 12 / 12  # reliability mean-field p* = g*/6, g* = 12*Gc
    for ax, lo, hi in (("gain", g, g + 0.2), ("reliability", 2 * g, 2 * g + 0.30), ("delay", 0.70, 0.90)):
        r = summ[f"{hn}/{ax}/live"]; ok = lo <= r["c0"] <= hi
        P(f"| {hn} | {ax} | [{lo:.2f}, {hi:.2f}] | {r['c0']:.3f} [{r['c0_ci'][0]:.3f}, {r['c0_ci'][1]:.3f}] | {r['step_c0']:.3f} | {'yes' if ok else 'NO'} |")
P("(reliability mean-field p* = g*/6 -> c* = 2 x gain-dial c*)")
P("\n## Does the threshold move with harshness? (L; bootstrap c0(harsh) - c0(mild))")
for ax in AX:
    dd = boot[("harsh", ax, "live")] - boot[("mild", ax, "live")]; P(f"- {ax}: c0 mild {summ[f'mild/{ax}/live']['c0']:.3f}, medium {summ[f'medium/{ax}/live']['c0']:.3f}, harsh {summ[f'harsh/{ax}/live']['c0']:.3f}; diff harsh-mild {np.mean(dd):+.3f} [{np.percentile(dd,2.5):+.3f}, {np.percentile(dd,97.5):+.3f}]")
P("\n## Cross-axis consistency in authority Gamma = g*p (gain axis Gamma0 = 12 c0; reliability axis Gamma0 = 6 c0)")
for hn in HN:
    g = 12 * summ[f"{hn}/gain/live"]["c0"]; r = 6 * summ[f"{hn}/reliability/live"]["c0"]
    P(f"- {hn}: Gamma0 gain {g:.2f}, reliability {r:.2f}, ratio {r/max(g,1e-3):.2f} (consistent if 0.75-1.33)")
# controls
P("\n## Open-loop controls (feedback cut) vs the nominal closed loop")
P("| harshness | condition | liveliness L | alive | persistence (time/95) | error E | mean u (activity) | mean food flux |"); P("|---" * 8 + "|")
names = ("closed_ref", "yoked", "fixed_mean", "ff_schedule", "fixed3", "fixed_max", "open_none")
for hn in HN:
    for nm in names:
        g = lambda o: float(D[f"{hn}/ctrl_{nm}/{o}"].mean())
        P(f"| {hn} | {nm} | {g('live'):.3f} | {g('alive'):.3f} | {g('surv'):.3f} | {g('err'):.3f} | {g('uavg'):.2f} | {g('flux'):.3f} |")
for hn in HN:
    ref = D[f"{hn}/ctrl_closed_ref/live"].mean()
    P(f"- {hn}: controls reaching life (L >= 0.5 x closed loop {ref:.2f}): " + (", ".join(nm for nm in names[1:] if D[f"{hn}/ctrl_{nm}/live"].mean() >= 0.5 * ref) or "none"))
# phase of death
P("\n## Which event kills? Share of deaths by phase (gain axis, gain dial levels c=0.1,0.2,0.3; phases: pre-event, heat(15-38), starve(38-52), poison(52-70), cold(70+))")
for hn in HN:
    for lev in (0.1, 0.2, 0.3):
        i = int(np.argmin(abs(D[f"{hn}/gain/levels"] - lev))); a = D[f"{hn}/gain/alive"][i]; ph = D[f"{hn}/gain/phase"][i][a == 0]
        P(f"- {hn}, g={12*D[f'{hn}/gain/levels'][i]:.1f}: alive {a.mean():.2f}; deaths by phase " + ", ".join(f"{n} {np.mean(ph==k):.2f}" for k, n in enumerate(["pre", "heat", "starve", "poison", "cold"])) if len(ph) else f"- {hn} g={12*D[f'{hn}/gain/levels'][i]:.1f}: no deaths")
# Part C
P("\n## Part C: single-perturbation worlds (medium harshness, gain axis, N=200): logistic fit on L")
Cs = D["medium/gain/levels"].astype(float); sumC = {}
for ev in ("heat", "starve", "poison", "cold"):
    Y = D[f"partC/{ev}/live"].astype(float); f = fit_all(Cs, Y.mean(1), se_of(Y, 200)); lg = f["logi"]
    sumC[ev] = dict(c0=lg["c0"], w=lg["w"], dbic=f["lin"]["bic"] - lg["bic"], L0=float(Y[0].mean()), L1=float(Y[-1].mean()), alive0=float(D[f"partC/{ev}/alive"][0].mean()))
    P(f"- {ev} only: c0 {lg['c0']:.3f}, w {lg['w']:.3f}, dBIC(lin-logistic) {sumC[ev]['dbic']:.0f}; L at g=0 {sumC[ev]['L0']:.2f}, at g=12 {sumC[ev]['L1']:.2f}; alive at g=0 {sumC[ev]['alive0']:.2f}")
P("\n## Non-monotonicity check: L at gain dial c = 0.5 (g=6) vs c = 1.0 (g=12)")
for hn in HN:
    Y = D[f"{hn}/gain/live"]; i5 = int(np.argmin(abs(D[f'{hn}/gain/levels'] - 0.5)))
    P(f"- {hn}: L(g=6) {Y[i5].mean():.3f}, L(g=12) {Y[-1].mean():.3f}; max L over gain {Y.mean(1).max():.3f} at g={12*D[f'{hn}/gain/levels'][int(Y.mean(1).argmax())]:.1f}; mean u at g=12 {D[f'{hn}/gain/uavg'][-1].mean():.2f}")
(H / "results.md").write_text("\n".join(L))
# charts
out = H / "charts"; out.mkdir(exist_ok=True)
fig, axs = plt.subplots(3, 3, figsize=(15, 10))
for i, hn in enumerate(HN):
    for j, ax in enumerate(AX):
        a = axs[i, j]; c = D[f"{hn}/{ax}/levels"]
        for o, col in (("live", "k"), ("alive", "tab:green"), ("rec", "tab:orange"), ("err", "tab:red")): a.plot(c, D[f"{hn}/{ax}/{o}"].mean(1), "-o", ms=3, color=col, label=o)
        r = summ[f"{hn}/{ax}/live"]; a.axvline(r["c0"], color="gray", ls=":"); a.set_title(f"{hn} / {ax}: {r['call']} (c0={r['c0']:.2f})", fontsize=9); a.set_ylim(-0.02, 1.02)
        if i == 2: a.set_xlabel({"gain": "gain dial c (g=12c)", "reliability": "link availability p", "delay": "closure c (lag = 8(1-c))"}[ax])
axs[0, 0].legend(fontsize=7); plt.tight_layout(); plt.savefig(out / "16_curves.png", dpi=110); plt.close()
fig, axs = plt.subplots(1, 3, figsize=(15, 4.2))
cols = {"mild": "tab:blue", "medium": "tab:orange", "harsh": "tab:red"}
for j, ax in enumerate(AX):
    for hn in HN: axs[j].plot(D[f"{hn}/{ax}/levels"], D[f"{hn}/{ax}/live"].mean(1), "-o", ms=3, color=cols[hn], label=hn)
    axs[j].set_title(f"Liveliness vs {ax}: does threshold move with harshness?", fontsize=9); axs[j].set_ylim(-0.02, 1)
axs[0].legend(); plt.tight_layout(); plt.savefig(out / "16_harshness_shift.png", dpi=110); plt.close()
fig, axs = plt.subplots(1, 3, figsize=(15, 4.2))
for k, hn in enumerate(HN):
    v = [float(D[f"{hn}/ctrl_{nm}/live"].mean()) for nm in names]; axs[k].bar(range(len(names)), v, color=["k"] + ["tab:gray"] * 6); axs[k].set_xticks(range(len(names))); axs[k].set_xticklabels(names, rotation=40, ha="right", fontsize=8); axs[k].set_ylim(0, 1); axs[k].set_title(f"{hn}: closed loop vs feedback-cut controls (L)", fontsize=9)
plt.tight_layout(); plt.savefig(out / "16_controls.png", dpi=110); plt.close()
fig, axs = plt.subplots(1, 2, figsize=(11, 4))
for ev in ("heat", "starve", "poison", "cold"): axs[0].plot(Cs, D[f"partC/{ev}/live"].mean(1), "-o", ms=3, label=ev)
axs[0].set_title("Part C: single-perturbation worlds, L vs gain dial (medium)", fontsize=9); axs[0].legend(fontsize=8)
for hn in HN: axs[1].bar(hn, 0) 
axs[1].clear(); w = 0.25
for k, hn in enumerate(HN):
    Ly = [cov[hn]["L_by_subset"][s] for s in cov["mild"]["L_by_subset"]]; axs[1].bar(np.arange(8) + k * w, Ly, w, color=cols[hn], label=hn)
axs[1].set_xticks(np.arange(8) + w); axs[1].set_xticklabels([s.replace(", ", "") for s in cov["mild"]["L_by_subset"]], fontsize=7, rotation=40); axs[1].set_title("Coverage: L by which species are regulated (M1M2M3)", fontsize=9); axs[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig(out / "16_coverage_partC.png", dpi=110); plt.close()
print("charts done")
