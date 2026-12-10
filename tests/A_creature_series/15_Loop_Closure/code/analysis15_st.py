#!/usr/bin/env python3
import json
from pathlib import Path
import numpy as np
src = open(Path(__file__).resolve().parent / "analysis15.py").read().split("rng = np.random.default_rng(15)")[0]
g = {"__file__": str(Path(__file__).resolve().parent / "analysis15.py")}; exec(src, g); globals().update(g)
S = np.load(H / "raw15_st.npz"); A15 = json.load(open(H / "stats15.json")); rng = np.random.default_rng(155)
LV = ["open", "mid", "full"]; OT = ["off", "on0", "on20", "on60", "on120", "on240"]; OUTS = ["live", "alive", "surv", "err", "rec"]
Lr = []
def PP(*a):
    s = " ".join(str(x) for x in a); print(s); Lr.append(s)
def cell(hn, lv, key, o): return S[f"{hn}/{lv}/{key}/{o}"].astype(float)
def call(res_rec, span):
    if span < 0.05: return "FLAT (no effect)"
    return classify(res_rec["dbic"], 0, res_rec["w_ci"][1], res_rec["w"])
def boot_fit(c, Y, B=200):
    se = se_of(Y); f = fit_all(c, Y.mean(1), se); n = Y.shape[1]; ws, c0s = [], []
    for _ in range(B):
        idx = rng.integers(0, n, n); fb = fit_all(c, Y[:, idx].mean(1), se); ws.append(fb["logi"]["w"]); c0s.append(fb["logi"]["c0"])
    span = abs(f["logi"]["par"][1] - f["logi"]["par"][0])
    rec = dict(c0=f["logi"]["c0"], w=f["logi"]["w"], dbic=f["lin"]["bic"] - f["logi"]["bic"], w_ci=[float(np.percentile(ws, 2.5)), float(np.percentile(ws, 97.5))], c0_ci=[float(np.percentile(c0s, 2.5)), float(np.percentile(c0s, 97.5))], span=float(span))
    rec["call"] = call(rec, span); return rec
PP("# Test 15 PART B results (auto-generated): self-tracking x loop, onset ages, tracking-strength dial\n")
PP("Loop levels: open g=0; mid g=3.7d (0.111/0.222/0.370); closed(full) g=0.5. Self-tracking = drift estimate used to anticipate; beta=1 'on'.\n")
st = {}
PP("## 1. The 2x2 factorial (loop x self-tracking from conception), per harshness. Cell means of L / alive / error / recovered")
PP("| harshness | open, off | open, tracking | closed, off | closed, tracking |"); PP("|---|---|---|---|---|")
for hn in HN:
    cells = {(lv, k): {o: cell(hn, lv, k, o) for o in OUTS} for lv in ("open", "full") for k in ("off", "on0")}
    row = []
    for lv in ("open", "full"):
        for k in ("off", "on0"):
            c = cells[(lv, k)]; row.append(f"L {c['live'].mean():.3f} / alive {c['alive'].mean():.2f} / E {c['err'].mean():.3f} / rec {c['rec'].mean():.2f}")
    PP(f"| {hn} | " + " | ".join(row) + " |")
PP("\n### Main effects and interaction (creature-level bootstrap 2000, same indices in all cells; effect 'present' if the CI excludes 0)")
PP("| harshness | outcome | loop main effect | tracking main effect | interaction (tracking effect closed - tracking effect open) |"); PP("|---|---|---|---|---|")
for hn in HN:
    for o in OUTS:
        cs = {(lv, k): cell(hn, lv, k, o) for lv in ("open", "full") for k in ("off", "on0")}
        def eff(idx):
            m = {kk: v[idx].mean() for kk, v in cs.items()}
            return (0.5 * ((m[("full", "off")] - m[("open", "off")]) + (m[("full", "on0")] - m[("open", "on0")])), 0.5 * ((m[("open", "on0")] - m[("open", "off")]) + (m[("full", "on0")] - m[("full", "off")])),
                    (m[("full", "on0")] - m[("full", "off")]) - (m[("open", "on0")] - m[("open", "off")]))
        pt = eff(np.arange(M)); bs = np.array([eff(rng.integers(0, M, M)) for _ in range(2000)])
        fmt = lambda i: f"{pt[i]:+.3f} [{np.percentile(bs[:, i], 2.5):+.3f}, {np.percentile(bs[:, i], 97.5):+.3f}]"
        PP(f"| {hn} | {o} | {fmt(0)} | {fmt(1)} | {fmt(2)} |"); st[f"{hn}/{o}"] = dict(loop=list(map(float, pt)))
ro = np.abs(cell("medium", "open", "readonly", "live") - cell("medium", "open", "off", "live")).max()
PP(f"\nRead-only check (model exists but is not wired to action): max abs difference in L from open/off = {ro:.4f} (identical by construction).")
PP("\n## 2. Onset (critical period). Mean L [alive at end / recovered] by onset age; 'cohort' = creatures alive at tick 240 in the no-tracking cell of the same loop level (behaving identically until 240 in every onset condition)")
for hn in HN:
    PP(f"\n### {hn}")
    PP("| loop level | onset: off | from conception (0) | 5% (t20) | 15% (t60) | 30% (t120) | 60% (t240) |"); PP("|---|---|---|---|---|---|---|")
    for lv in LV:
        PP(f"| {lv} (all creatures) | " + " | ".join(f"{cell(hn,lv,o,'live').mean():.3f} [{cell(hn,lv,o,'alive').mean():.2f}/{cell(hn,lv,o,'rec').mean():.2f}]" for o in OT) + " |")
        co = cell(hn, lv, "off", "alive240") > 0.5
        if co.sum() >= 20: PP(f"| {lv} (cohort alive at 240, n={co.sum()}) | " + " | ".join(f"{cell(hn,lv,o,'live')[co].mean():.3f} [{cell(hn,lv,o,'alive')[co].mean():.2f}/{cell(hn,lv,o,'rec')[co].mean():.2f}]" for o in OT) + " |")
        else: PP(f"| {lv} (cohort alive at 240) | n={co.sum()}: too few survivors |")
PP("\n## 3. Sharpness of each factor alone (L; same rule; width w in units of the whole dial range; FLAT = rise < 0.05, no transition exists)")
PP("| harshness | what is varied | loop context | call | c0 [CI] | width w [95% CI] | dBIC lin-logistic | rise |"); PP("|---|---|---|---|---|---|---|---|")
calls_st = {}
for hn in HN:
    r = A15[f"{hn}/gain/live"]
    PP(f"| {hn} | LOOP GAIN alone (Part A, tracking off) | n/a | {r['call'] if r['span']>=0.05 else 'FLAT (no effect)'} | {r['c0']:.3f} [{r['c0_ci'][0]:.3f},{r['c0_ci'][1]:.3f}] | {r['w']:.3f} [{r['w_ci'][0]:.3f},{r['w_ci'][1]:.3f}] | {r['dbic_lin_logi']:.0f} | {r['span']:.2f} |")
    for lv in LV:
        c = S["betas"].astype(float); rec = boot_fit(c, cell(hn, lv, "beta", "live")); calls_st[(hn, "beta", lv)] = rec
        PP(f"| {hn} | SELF-TRACKING STRENGTH beta alone | {lv} | {rec['call']} | {rec['c0']:.3f} [{rec['c0_ci'][0]:.3f},{rec['c0_ci'][1]:.3f}] | {rec['w']:.3f} [{rec['w_ci'][0]:.3f},{rec['w_ci'][1]:.3f}] | {rec['dbic']:.0f} | {rec['span']:.2f} |")
    for lv in LV:
        c = S["sweep_ticks"].astype(float) / 400; rec = boot_fit(c, cell(hn, lv, "sweep", "live")); calls_st[(hn, "onset", lv)] = rec
        PP(f"| {hn} | ONSET AGE (t_on/400) | {lv} | {rec['call']} | {rec['c0']:.3f} [{rec['c0_ci'][0]:.3f},{rec['c0_ci'][1]:.3f}] | {rec['w']:.3f} [{rec['w_ci'][0]:.3f},{rec['w_ci'][1]:.3f}] | {rec['dbic']:.0f} | {rec['span']:.2f} |")
PP("\n## Is self-tracking a sharper on/off than loop closure? (tracking-alone = beta dial at OPEN loop; compare width CIs with the loop gain-axis curve at the same harshness)")
for hn in HN:
    a = A15[f"{hn}/gain/live"]; b = calls_st[(hn, "beta", "open")]
    if a["span"] < 0.05 or b["span"] < 0.05: PP(f"- {hn}: not comparable (flat curve: loop rise {a['span']:.2f}, tracking rise {b['span']:.2f})"); continue
    PP(f"- {hn}: loop w {a['w']:.3f} [{a['w_ci'][0]:.3f},{a['w_ci'][1]:.3f}] vs tracking w {b['w']:.3f} [{b['w_ci'][0]:.3f},{b['w_ci'][1]:.3f}] -> " + ("tracking sharper" if b["w_ci"][1] < a["w_ci"][0] else ("loop sharper" if a["w_ci"][1] < b["w_ci"][0] else "no clear difference in sharpness"))
       + f"; tracking-alone full-beta L {cell(hn,'open','beta','live')[-1].mean():.3f} vs loop alone (g=0.5) {cell(hn,'full','off','live').mean():.3f}")
# post-hoc extra harshness
import os
if (H / "raw15_extra.npz").exists():
    E = np.load(H / "raw15_extra.npz"); c = D["mild/gain/levels"].astype(float)
    PP("\n## POST-HOC (not pre-registered): gain-axis threshold at five drift levels (d = 0.03, 0.045, 0.06, 0.08 and 0.10)")
    PP("| d | predicted Gamma* = 3.7 d | logistic c0 (L) [95% CI] | width w | rise |"); PP("|---|---|---|---|---|")
    pts = []
    for d, key in ((0.03, "mild"), (0.045, "0.045"), (0.06, "medium"), (0.08, "0.08"), (0.10, "harsh")):
        Y = (D[f"{key}/gain/live"] if key in HN else E[f"{key}/live"]).astype(float); rec = boot_fit(c, Y, 100); pts.append((d, rec["c0"], rec["span"]))
        PP(f"| {d} | {3.7*d:.3f} | {rec['c0']:.3f} [{rec['c0_ci'][0]:.3f}, {rec['c0_ci'][1]:.3f}] | {rec['w']:.3f} | {rec['span']:.2f} |")
    ok = [(d, c0) for d, c0, sp in pts if sp >= 0.05]
    if len(ok) >= 3: sl = np.polyfit([a for a, b in ok], [b for a, b in ok], 1); PP(f"Linear fit of c0 on d over the livable levels: c0 = {sl[0]:.2f} d + {sl[1]:+.3f} (theory: 3.7 d)")
(H / "results_partB.md").write_text("\n".join(Lr))
# charts
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 3, figsize=(16, 8))
for j, hn in enumerate(HN):
    a = ax[0, j]; xs = [0, 1]
    for lv, col in (("open", "tab:red"), ("full", "tab:green")):
        a.plot(xs, [cell(hn, lv, "off", "live").mean(), cell(hn, lv, "on0", "live").mean()], marker="o", color=col, label=f"{'open' if lv=='open' else 'closed'} loop")
    a.set_xticks(xs); a.set_xticklabels(["tracking off", "tracking on"]); a.set_title(f"2x2 interaction: {hn}"); a.set_ylim(-0.02, 1.02); a.legend(fontsize=7)
    a = ax[1, j]
    for lv, col in zip(LV, ["tab:red", "tab:orange", "tab:green"]):
        a.plot(S["betas"], cell(hn, lv, "beta", "live").mean(1), color=col, label=f"beta dial, {lv} loop")
        a.plot(S["sweep_ticks"] / 400, cell(hn, lv, "sweep", "live").mean(1), color=col, ls="--", label=f"onset sweep (x = t_on/400), {lv}")
    a.set_title(f"self-tracking: strength dial (solid) and onset age (dashed): {hn}", fontsize=8); a.set_ylim(-0.02, 1.02); a.set_xlabel("beta  or  onset fraction")
    if j == 0: a.legend(fontsize=6)
plt.tight_layout(); plt.savefig(H / "charts" / "15B_selftracking.png", dpi=110)
