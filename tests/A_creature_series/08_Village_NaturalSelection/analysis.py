#!/usr/bin/env python3
"""Stats + charts for Test 08 (village). Reads raw_village.json."""
import json
from pathlib import Path
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
D = json.load(open(ROOT / "raw_village.json")); C = D["config"]; RUNS = D["runs"]
T_END = C["T_END"]; NS = T_END // C["LOG_EVERY"]; LOGE = C["LOG_EVERY"]; NAGE = C["NEWBORN_AGE"]; NF = C["N_FOUNDERS"]
LEVELS = ["FULL", "TRAITS", "NONE", "MIX"]; LOOPS = ["LOOP", "OPEN"]
SEEDS = C["seeds"]
R = {(r["level"], r["loop"], r["seed"]): r for r in RUNS}

def popfull(r): return np.array(r["pop"] + [0] * (NS - len(r["pop"])), dtype=float)
def meanpop(r): return float(popfull(r).mean())
def newborn_surv(r, fresh=None):
    v = []
    for x in r["recs"]:
        if x["founder"] or x["birth_t"] > T_END - NAGE: continue
        if fresh is not None and x["fresh"] != fresh: continue
        v.append(1.0 if x["age"] >= NAGE else 0.0)
    return (float(np.mean(v)), len(v)) if v else (np.nan, 0)
def recovery(r):
    p = popfull(r); out = []
    for tc in r["changes"]:
        i0, i1 = tc // LOGE, (tc + 200) // LOGE
        if p[i0] > 0 and i1 < NS: out.append(p[i1] / p[i0])
    return float(np.mean(out)) if out else np.nan
def never_repro(r, founders=None):
    m = [x for x in r["recs"] if x["mature"] and (founders is None or x["founder"] == founders)]
    return (float(np.mean([x["n_off"] == 0 for x in m])), len(m)) if m else (np.nan, 0)
def end_drive(r):
    d = [v for v in r["drive"] if v is not None]
    return float(r["drive"][-1]) if r["end_pop"] > 0 and r["drive"][-1] is not None else np.nan
def anc_low_high(r):
    if r["anc_alive"] is None: return (np.nan, np.nan)
    fr = np.array(r["founder_repro"]); o = np.argsort(fr)
    a = np.array(r["anc_alive"]); return float(a[o[:4]].sum()), float(a[o[-4:]].sum())
def mix_share(r, m):
    if r["end_pop"] == 0: return np.nan
    s = r["modes"][-1]; tot = sum(s.values())
    return s[m] / tot if tot else np.nan
def vals(level, loop, f):
    return np.array([f(R[(level, loop, s)]) for s in SEEDS], dtype=float)
def mw(x, y):
    x, y = x[~np.isnan(x)], y[~np.isnan(y)]
    if len(x) < 3 or len(y) < 3: return np.nan, len(x), len(y)
    try: return float(stats.mannwhitneyu(x, y, alternative="two-sided").pvalue), len(x), len(y)
    except ValueError: return 1.0, len(x), len(y)
def wil(x, y):
    ok = ~(np.isnan(x) | np.isnan(y)); d = (x - y)[ok]
    if len(d) < 3: return np.nan, int(ok.sum())
    if np.all(d == 0): return 1.0, int(ok.sum())
    try: return float(stats.wilcoxon(x[ok], y[ok]).pvalue), int(ok.sum())
    except ValueError: return 1.0, int(ok.sum())
def holm(ts):
    idx = [i for i, t in enumerate(ts) if not np.isnan(t["p_raw"])]
    o = sorted(idx, key=lambda i: ts[i]["p_raw"]); m = len(idx); run = 0.0
    for k, i in enumerate(o):
        run = max(run, min(1.0, (m - k) * ts[i]["p_raw"])); ts[i]["p_holm"] = run
    for i, t in enumerate(ts):
        if i not in idx: t["p_holm"] = np.nan
def T(fam, label, x, y, kind):
    if kind == "mw":
        p, n1, n2 = mw(x, y); n = f"{n1}/{n2}"
    else:
        p, n1 = wil(x, y); n = str(n1)
    return dict(fam=fam, label=label, mean_1=float(np.nanmean(x)) if np.any(~np.isnan(x)) else np.nan,
                mean_2=float(np.nanmean(y)) if np.any(~np.isnan(y)) else np.nan, p_raw=p, n=n)

fam = {}
L = "LOOP"
f1 = []
pairs = [("FULL", "NONE"), ("FULL", "TRAITS"), ("TRAITS", "NONE")]
for a, b in pairs: f1.append(T("V1", f"AT BIRTH (settled periods) newborn survival to age {NAGE}: {a} vs {b}", vals(a, L, lambda r: newborn_surv(r, False)[0]), vals(b, L, lambda r: newborn_surv(r, False)[0]), "mw"))
for a, b in pairs: f1.append(T("V1", f"AFTER WORLD CHANGE (fresh periods, stale map) newborn survival to age {NAGE}: {a} vs {b}", vals(a, L, lambda r: newborn_surv(r, True)[0]), vals(b, L, lambda r: newborn_surv(r, True)[0]), "mw"))
for a, b in pairs: f1.append(T("V1", f"POPULATION mean size over run: {a} vs {b}", vals(a, L, meanpop), vals(b, L, meanpop), "mw"))
holm(f1)
f2 = []
for lp in LOOPS:
    for m in ("FULL", "NONE"):
        x = vals("MIX", lp, lambda r: mix_share(r, m)); p, n = wil(x, np.full(len(x), 1 / 3))
        f2.append(dict(fam="V2", label=f"MIX-{lp}: end share of {m}-level creatures vs 1/3", mean_1=float(np.nanmean(x)) if np.any(~np.isnan(x)) else np.nan, mean_2=1 / 3, p_raw=p, n=str(n)))
holm(f2)
f3 = []
for lv in LEVELS:
    f3.append(T("V3", f"{lv}: LOOP vs OPEN, mean population", vals(lv, "LOOP", meanpop), vals(lv, "OPEN", meanpop), "mw"))
    f3.append(T("V3", f"{lv}: LOOP vs OPEN, newborn survival to {NAGE}", vals(lv, "LOOP", lambda r: newborn_surv(r)[0]), vals(lv, "OPEN", lambda r: newborn_surv(r)[0]), "mw"))
    f3.append(T("V3", f"{lv}: LOOP vs OPEN, recovery ratio (pop at +200 / pop at change)", vals(lv, "LOOP", recovery), vals(lv, "OPEN", recovery), "mw"))
holm(f3)
f4 = []
for lv in ("FULL", "TRAITS"):
    for lp in LOOPS:
        x = vals(lv, lp, end_drive); y = vals(lv, lp, lambda r: float(np.mean(r["founder_repro"])))
        f4.append(T("V4", f"{lv}-{lp}: reproductive drive of the living at end vs founders' mean", x, y, "wil"))
for lv in ("FULL", "TRAITS", "NONE"):
    for lp in LOOPS:
        lo = vals(lv, lp, lambda r: anc_low_high(r)[0]); hi = vals(lv, lp, lambda r: anc_low_high(r)[1])
        f4.append(T("V4", f"{lv}-{lp}: ancestry share at end, LOW-drive founders (4) vs HIGH-drive founders (4)", lo, hi, "wil"))
holm(f4)

# descriptive tables
desc = {}
for lv in LEVELS:
    for lp in LOOPS:
        rs = [R[(lv, lp, s)] for s in SEEDS]
        births = [sum(1 for x in r["recs"] if not x["founder"]) for r in rs]
        d = dict(mean_pop=float(np.mean([meanpop(r) for r in rs])), end_pop=float(np.mean([r["end_pop"] for r in rs])),
                 extinct=int(sum(r["extinct_at"] is not None for r in rs)),
                 median_extinct_tick=(float(np.median([r["extinct_at"] for r in rs if r["extinct_at"] is not None])) if any(r["extinct_at"] is not None for r in rs) else None),
                 births=float(np.mean(births)),
                 newborn_surv=float(np.nanmean([newborn_surv(r)[0] for r in rs])) if any(newborn_surv(r)[1] for r in rs) else None,
                 newborn_surv_settled=float(np.nanmean([newborn_surv(r, False)[0] for r in rs])) if any(newborn_surv(r, False)[1] for r in rs) else None,
                 newborn_surv_fresh=float(np.nanmean([newborn_surv(r, True)[0] for r in rs])) if any(newborn_surv(r, True)[1] for r in rs) else None,
                 recovery=float(np.nanmean([recovery(r) for r in rs])) if any(not np.isnan(recovery(r)) for r in rs) else None,
                 never_repro_all=None, never_repro_founders=None, drive_end=None, n_never=None)
        nr = []; nrf = []; tot = 0; never = 0
        for r in rs:
            v, n = never_repro(r)
            if n: nr.append(v); tot += n; never += round(v * n)
            v2, n2 = never_repro(r, True)
            if n2: nrf.append(v2)
        d["never_repro_all"] = float(np.mean(nr)) if nr else None; d["never_repro_founders"] = float(np.mean(nrf)) if nrf else None
        d["mature_total"] = tot; d["mature_never"] = never
        ed = [end_drive(r) for r in rs]; d["drive_end"] = float(np.nanmean(ed)) if np.any(~np.isnan(ed)) else None
        d["n_alive_at_end_villages"] = int(sum(r["end_pop"] > 0 for r in rs))
        # drive of high vs low among mature: mean offspring
        allm = [x for r in rs for x in r["recs"] if x["mature"]]
        lo = [x["n_off"] for x in allm if x["repro"] < 0.25]; hi = [x["n_off"] for x in allm if x["repro"] > 0.75]
        d["offspring_per_mature_lowdrive(<0.25)"] = float(np.mean(lo)) if lo else None
        d["offspring_per_mature_highdrive(>0.75)"] = float(np.mean(hi)) if hi else None
        d["n_lowdrive"], d["n_highdrive"] = len(lo), len(hi)
        d["founder_mean_drive"] = float(np.mean([np.mean(r["founder_repro"]) for r in rs]))
        d["mix_share_end"] = {m: float(np.nanmean([mix_share(r, m) for r in rs])) for m in ("FULL", "TRAITS", "NONE")} if lv == "MIX" and any(r["end_pop"] > 0 for r in rs) else None
        desc[f"{lv}-{lp}"] = d
json.dump(dict(V1=f1, V2=f2, V3=f3, V4=f4, descriptive=desc, config=C), open(ROOT / "stats.json", "w"), indent=1, default=lambda o: None if (isinstance(o, float) and np.isnan(o)) else float(o))

# charts
COLS = {"FULL": "#1b9e77", "TRAITS": "#e7298a", "NONE": "#7570b3", "MIX": "#444444"}
tt = np.arange(NS) * LOGE
def shade(a):
    for tc in range(C["CHANGE_EVERY"], T_END, C["CHANGE_EVERY"]): a.axvline(tc, color="red", ls=":", lw=1.2)
fig, ax = plt.subplots(2, 2, figsize=(13, 9))
for j, lp in enumerate(LOOPS):
    for lv in LEVELS:
        M = np.array([popfull(R[(lv, lp, s)]) for s in SEEDS]); mu = M.mean(0); se = M.std(0, ddof=1) / np.sqrt(len(SEEDS))
        ax[0, j].plot(tt, mu, color=COLS[lv], label=lv, lw=2); ax[0, j].fill_between(tt, mu - se, mu + se, color=COLS[lv], alpha=.12)
    shade(ax[0, j]); ax[0, j].set_title(f"Population over time - {lp} villages (extinct = 0)"); ax[0, j].set_xlabel("tick (red = new layout)"); ax[0, j].set_ylabel("living creatures"); ax[0, j].legend(); ax[0, j].grid(alpha=.25)
    for m in ("FULL", "TRAITS", "NONE"):
        M = np.array([[ (R[("MIX", lp, s)]["modes"][i][m] / max(1, sum(R[("MIX", lp, s)]["modes"][i].values()))) if i < len(R[("MIX", lp, s)]["modes"]) and sum(R[("MIX", lp, s)]["modes"][i].values()) > 0 else np.nan for i in range(NS)] for s in SEEDS])
        mu = np.where((~np.isnan(M)).sum(0) >= 3, np.nanmean(M, 0), np.nan); ax[1, j].plot(tt, mu, color=COLS[m], label=f"{m} level", lw=2)
    shade(ax[1, j]); ax[1, j].axhline(1 / 3, color="gray", ls="--"); ax[1, j].set_ylim(0, 1); ax[1, j].set_title(f"MIX {lp}: share by inheritance level\n(only ticks with >=3 villages alive)", fontsize=10); ax[1, j].set_xlabel("tick"); ax[1, j].legend(); ax[1, j].grid(alpha=.25)
fig.tight_layout(); fig.savefig(ROOT / "chart_population.png", dpi=140); plt.close(fig)

fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
for lv in ("FULL", "TRAITS", "NONE"):
    for lp, ls in (("LOOP", "-"), ("OPEN", "--")):
        M = np.array([[ (R[(lv, lp, s)]["drive"][i] if i < len(R[(lv, lp, s)]["drive"]) and R[(lv, lp, s)]["drive"][i] is not None else np.nan) for i in range(NS)] for s in SEEDS])
        with np.errstate(all="ignore"): mu = np.where((~np.isnan(M)).sum(0) >= 3, np.nanmean(M, 0), np.nan)
        ax[0].plot(tt, mu, ls, color=COLS[lv], label=f"{lv}-{lp}", lw=1.8)
shade(ax[0]); ax[0].axhline(0.5, color="gray", ls=":"); ax[0].set_title("Mean reproductive drive of the living\n(founders' mean 0.50; only ticks with >=3 villages alive)", fontsize=10); ax[0].set_xlabel("tick"); ax[0].legend(fontsize=7); ax[0].grid(alpha=.25)
names = [f"{lv}\n{lp}" for lv in ("FULL", "TRAITS", "NONE", "MIX") for lp in LOOPS]
nv = [desc[f"{lv}-{lp}"]["never_repro_all"] or 0 for lv in ("FULL", "TRAITS", "NONE", "MIX") for lp in LOOPS]
ax[1].bar(range(8), nv, color=[COLS[lv] for lv in ("FULL", "FULL", "TRAITS", "TRAITS", "NONE", "NONE", "MIX", "MIX")]); ax[1].set_xticks(range(8)); ax[1].set_xticklabels(names, fontsize=7)
ax[1].set_title("Mature creatures that never reproduced (fraction)"); ax[1].set_ylim(0, 1)
x = np.arange(6); w = .38; des = [(lv, lp) for lv in ("FULL", "TRAITS", "NONE") for lp in LOOPS]
lo = [np.nanmean(vals(lv, lp, lambda r: anc_low_high(r)[0])) for lv, lp in des]; hi = [np.nanmean(vals(lv, lp, lambda r: anc_low_high(r)[1])) for lv, lp in des]
ax[2].bar(x - w / 2, lo, w, label="LOW-drive founders (4)", color="#bbbbbb"); ax[2].bar(x + w / 2, hi, w, label="HIGH-drive founders (4)", color="#555555")
ax[2].set_xticks(x); ax[2].set_xticklabels([f"{a}\n{b}" for a, b in des], fontsize=7); ax[2].set_title("Ancestry share of the living at end (villages alive)"); ax[2].legend(fontsize=7)
fig.tight_layout(); fig.savefig(ROOT / "chart_drive.png", dpi=140); plt.close(fig)

def fm(p): return "nan" if p is None or (isinstance(p, float) and np.isnan(p)) else f"{p:.3g}"
for k, d in desc.items(): print(k, {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in d.items()})
for fam_, ts in (("V1", f1), ("V2", f2), ("V3", f3), ("V4", f4)):
    for t in ts: print(fam_, f"{t['label'][:100]:100s} {fm(t['mean_1'])} vs {fm(t['mean_2'])} n={t['n']} p={fm(t['p_raw'])} holm={fm(t['p_holm'])}")
