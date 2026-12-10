#!/usr/bin/env python3
import json
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon, spearmanr
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent
R = json.load(open(H / "raw_t11.json")); M = json.load(open(H / "../10_Compassion_Village/raw_social.json"))
seeds = R["config"]["seeds"]; NP = 120; T = 3000
by = {}
for r in R["runs"]: by.setdefault(r["cond"], {})[r["seed"]] = r
for c in ("OFF-LOOP", "SOC-LOOP"): by[c] = {r["seed"]: r for r in M["runs"] if r["cond"] == c and r["seed"] in seeds}
DIALS = ["generosity", "trust", "kin_bias", "punitiveness", "conformity", "greed", "protectiveness/vigilance"]
out = {}; L = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); L.append(s)
def popser(r): return np.array(list(r["pop"]) + [0] * (NP - len(r["pop"])), float)
def mean_pop(r): return popser(r).mean()
def newborn(r):
    rec = [x for x in r["recs"] if x["birth_t"] > 0 and x["birth_t"] <= T - 100]
    return np.mean([(x["death_t"] is None) or (x["death_t"] - x["birth_t"] >= 100) for x in rec]) if rec else np.nan
def thirds(r):
    p = popser(r); a = p[:40].mean(); return p[80:].mean() / a if a > 0 else np.nan
def rate(r, lo, hi, act=3):
    ct = popser(r)[lo // 25:hi // 25].sum() * 25
    n = sum(1 for e in r["events"] if e[3] == act and lo <= e[0] < hi and (act != 4 or True))
    return n * 100.0 / ct if ct > 0 else np.nan
def wp(a, b):
    a, b = np.array(a, float), np.array(b, float); k = ~(np.isnan(a) | np.isnan(b)); a, b = a[k], b[k]
    return (float(wilcoxon(a, b).pvalue) if len(a) >= 5 and not np.allclose(a, b) else 1.0), int(k.sum()), float(a.mean()) if len(a) else None, float(b.mean()) if len(b) else None
def vs0(v, ref=0.0):
    v = np.array([x for x in v if x is not None and not np.isnan(x)], float) - ref
    return (float(wilcoxon(v).pvalue) if len(v) >= 5 and not np.allclose(v, 0) else 1.0), len(v), float(v.mean()) if len(v) else None
def holm(ts):
    ps = np.array([t["p"] for t in ts]); o = np.argsort(ps); m = len(ps); run = 0
    for rank, i in enumerate(o): run = max(run, (m - rank) * ps[i]); ts[i]["holm"] = float(min(1, run))
    return ts
def paired(name, f, ca, cb):
    p, n, a, b = wp([f(by[ca][s]) for s in seeds], [f(by[cb][s]) for s in seeds]); return dict(name=name, a=a, b=b, n=n, p=p)
A = [paired(f"A: {x} vs {y}, {nm}", f, x, y) for nm, f in (("mean population", mean_pop), ("newborn survival", newborn)) for x, y in (("DO-LOOP", "SO-LOOP"), ("DO-LOOP", "SS-LOOP"), ("SS-LOOP", "SO-LOOP"))]
holm(A)
B = holm([paired("B: DO-LOOP vs DO-OPEN, mean population", mean_pop, "DO-LOOP", "DO-OPEN"), paired("B: DO-LOOP vs DO-OPEN, newborn survival", newborn, "DO-LOOP", "DO-OPEN")])
C = [paired("C: steal attempts/creature/100t (1500-3000) DO vs SO", lambda r: rate(r, 1500, 3000), "DO-LOOP", "SO-LOOP"),
     paired("C: same, DO vs SS", lambda r: rate(r, 1500, 3000), "DO-LOOP", "SS-LOOP")]
p, n, a, b = wp([rate(by["DO-LOOP"][s], 2000, 3000) for s in seeds], [rate(by["DO-LOOP"][s], 500, 1500) for s in seeds]); C.append(dict(name="C: DO-LOOP steal rate late(2000-3000) vs early(500-1500)", a=a, b=b, n=n, p=p))
holm(C)
D = []
for k in range(7):
    v = [r["dials"][-1][k] for r in by["DO-LOOP"].values() if len(r["pop"]) == NP and r["dials"][-1] is not None]
    p, n, m = vs0(v, 0.5); D.append(dict(name=f"D: DO-LOOP {DIALS[k]} at end vs 0.5", mean=None if m is None else m + 0.5, n=n, p=p))
holm(D)
# E
E = []
def village_rho(r, key, out_):
    xs = [x for x in r["recs"] if x["age"] >= 200]
    if len(xs) < 10: return None
    d = [x["soc"][key] for x in xs]; y = [x["n_off"] if out_ == "off" else x["age"] for x in xs]
    if np.std(y) == 0 or np.std(d) == 0: return None
    return float(spearmanr(d, y)[0])
for nm, key in (("protectiveness", 6), ("generosity", 0), ("greed", 5)):
    for out_, on in (("off", "offspring"), ("age", "lifespan")):
        v = [village_rho(r, key, out_) for r in by["DO-LOOP"].values()]; v = [x for x in v if x is not None]
        p, n, m = vs0(v); E.append(dict(name=f"E: DO-LOOP {nm} dial vs {on} (per-village Spearman)", mean=m, n=n, p=p))
holm(E)
# F targeting
def tgt(r, act, which):
    ev = [e for e in r["events"] if e[3] == act]
    if len(ev) < 5: return None
    if which == "gen": return np.mean([e[7] for e in ev]) - np.mean([e[11] / max(e[10], 1) for e in ev])
    return np.mean([e[16] for e in ev]) - np.mean([e[17] / max(e[10], 1) for e in ev])
F = []
for act, an in ((3, "steals"), (2, "punishes")):
    for w, wn in (("gen", "generous"), ("def", "recent defenders")):
        v = [tgt(r, act, w) for r in by["DO-LOOP"].values()]; p, n, m = vs0(v); F.append(dict(name=f"F: DO-LOOP share of {an} on {wn} minus baseline", mean=m, n=n, p=p))
holm(F)
out.update(A=A, B=B, C=C, D=D, E=E, F=F)
for fam in (A, B, C, D, E, F):
    for t in fam: P(t["name"] + ": " + ", ".join(f"{k}={v:.4g}" if isinstance(v, float) else f"{k}={v}" for k, v in t.items() if k != "name"))
# table
tab = {}
for c in ("DO-LOOP", "SS-LOOP", "SO-LOOP", "DO-OPEN", "OFF-LOOP", "SOC-LOOP"):
    rs = [by[c][s] for s in seeds]
    tab[c] = dict(mean_pop=float(np.mean([mean_pop(r) for r in rs])), extinct=sum(r["extinct_at"] is not None for r in rs), newborn=float(np.nanmean([newborn(r) for r in rs])),
                  thirds=float(np.nanmean([thirds(r) for r in rs])), births=float(np.mean([sum(1 for x in r["recs"] if x["birth_t"] > 0) for r in rs])),
                  steal_rate_early=float(np.nanmean([rate(r, 500, 1500) for r in rs])), steal_rate_late=float(np.nanmean([rate(r, 1500, 3000) for r in rs])))
    st = [e for r in rs for e in r["events"] if e[3] == 3]
    tab[c]["steals_per_village"] = len(st) / len(rs)
    tab[c]["steal_success_share"] = float(np.mean([e[4] > 0 for e in st])) if st else None
    tab[c]["defends_per_village"] = sum(1 for r in rs for e in r["events"] if e[3] == 4) / len(rs)
out["table"] = tab; P(json.dumps(tab, indent=1))
# coalition descriptives (DO-LOOP and DO-OPEN)
co = {}
for c in ("DO-LOOP", "DO-OPEN"):
    st = [e for r in by[c].values() for e in r["events"] if e[3] == 3]
    nd = np.array([e[13] for e in st]) if st else np.array([0])
    bl = np.array([e[14] for e in st]) if st else np.array([0])
    co[c] = dict(steal_attempts=len(st), any_defender=float(np.mean(nd >= 1)), coalition_ge2=float(np.mean(nd >= 2)), ge3=float(np.mean(nd >= 3)),
                 blocked=float(np.mean(bl)), blocked_by_n={str(k): (float(np.mean(bl[nd == k])) if (nd == k).sum() else None) for k in range(0, 5)},
                 n_by={str(k): int((nd == k).sum()) for k in range(0, 5)})
    iv = [e for r in by[c].values() for e in r["events"] if e[3] == 4]
    co[c].update(interventions=len(iv), kin_or_partner_share=float(np.mean([(e[5] or e[6]) for e in iv])) if iv else None, victim_pos_standing=float(np.mean([e[9] > 0.05 for e in iv])) if iv else None)
out["coalitions"] = co; P(json.dumps(co, indent=1))
# time course
wins = [(lo, lo + 500) for lo in range(0, 3000, 500)]
tc = {c: [float(np.nanmean([rate(by[c][s], lo, hi) for s in seeds])) for lo, hi in wins] for c in ("DO-LOOP", "SS-LOOP", "SO-LOOP", "DO-OPEN")}
coal_tc = []
for lo, hi in wins:
    st = [e for r in by["DO-LOOP"].values() for e in r["events"] if e[3] == 3 and lo <= e[0] < hi]
    coal_tc.append(dict(n=len(st), any=float(np.mean([e[13] >= 1 for e in st])) if st else None, coal=float(np.mean([e[13] >= 2 for e in st])) if st else None, blocked=float(np.mean([e[14] for e in st])) if st else None))
out["steal_rate_tc"] = tc; out["coal_tc"] = coal_tc; P("steal rate per 500t", json.dumps(tc)); P("coalition tc", json.dumps(coal_tc))
# does it pay: behavioural groups (exploratory)
grp = {}
for c in ("DO-LOOP", "SS-LOOP", "SO-LOOP"):
    rows = {"thief(S>=5)": [], "protector(D>=5)": [], "both": [], "neither": []}
    for r in by[c].values():
        for x in r["recs"]:
            if x["age"] < 200: continue
            th = x["S"] >= 5; pr = x["D"] >= 5
            k = "both" if th and pr else "thief(S>=5)" if th else "protector(D>=5)" if pr else "neither"
            rows[k].append((x["n_off"], x["age"], x["n_off"] * 100.0 / x["age"]))
    grp[c] = {k: dict(n=len(v), offspring=float(np.mean([a for a, b, c_ in v])) if v else None, age=float(np.mean([b for a, b, c_ in v])) if v else None, off_per_100t=float(np.mean([c_ for a, b, c_ in v])) if v else None) for k, v in rows.items()}
out["groups"] = grp; P(json.dumps(grp, indent=1))
# retaliation (DO-LOOP): fined thieves vs their fining defenders (exploratory)
tot = hit = 0; exp = 0.0
for r in by["DO-LOOP"].values():
    ev = r["events"]; fines = {}
    for e in ev:
        if e[3] == 4 and e[14] == 1: fines.setdefault(e[15], []).append((e[0], e[1]))
    for e in ev:
        if e[3] in (2, 3) and e[1] in fines:
            ds = {d for (tt, d) in fines[e[1]] if 0 < e[0] - tt <= 300}
            if ds:
                tot += 1; hit += int(e[2] in ds); exp += min(1.0, len(ds) / max(e[10], 1))
out["retaliation"] = dict(post_fine_harm_acts=tot, aimed_at_fining_defender=hit, share=(hit / tot if tot else None), rough_chance=(exp / tot if tot else None)); P("retaliation", out["retaliation"])
# types
TY = ["Exploiter", "Occasional thief", "Defender", "Punisher", "Giver", "Loner"]; SNAP = list(range(500, 3001, 250))
def classify(r):
    res = {}
    for t in SNAP:
        cnt = np.zeros(6); S, Dd, Pn, Gv = {}, {}, {}, {}
        for e in r["events"]:
            if not (t - 500 < e[0] <= t): continue
            d = {3: S, 4: Dd, 2: Pn, 1: Gv}[e[3]]; d[e[1]] = d.get(e[1], 0) + 1
        for x in r["recs"]:
            if not (x["birth_t"] <= t - 50 and (x["death_t"] is None or x["death_t"] > t)): continue
            c = x["cid"]; s, dd, pn, gv = S.get(c, 0), Dd.get(c, 0), Pn.get(c, 0), Gv.get(c, 0)
            if s >= 3: cnt[0 if s >= gv else 1] += 1
            elif dd >= 3: cnt[2] += 1
            elif pn >= 3: cnt[3] += 1
            elif gv >= 4: cnt[4] += 1
            else: cnt[5] += 1
        res[t] = cnt
    return res
shares = {}
for c in ("DO-LOOP", "SS-LOOP", "SO-LOOP", "DO-OPEN"):
    tot_ = {t: np.zeros(6) for t in SNAP}
    for r in by[c].values():
        cl = classify(r)
        for t in SNAP: tot_[t] += cl[t]
    shares[c] = tot_
out["types"] = {c: {str(t): v.tolist() for t, v in d.items()} for c, d in shares.items()}
for c in ("DO-LOOP", "SS-LOOP", "SO-LOOP"):
    for t in (500, 1500, 2500, 3000):
        v = shares[c][t]; P(c, t, int(v.sum()), ", ".join(f"{n}:{x:.2f}" for n, x in zip(TY, v / max(v.sum(), 1))))
# dial drift all conds
dd = {}
for c in ("DO-LOOP", "SS-LOOP", "SO-LOOP"):
    dd[c] = [float(np.nanmean([r["dials"][-1][k] for r in by[c].values() if len(r["pop"]) == NP and r["dials"][-1]])) for k in range(7)]
out["dials_end"] = dd; P("dials end", json.dumps(dd))
json.dump(out, open(H / "stats.json", "w"), indent=1, default=float); (H / "analysis_out.txt").write_text("\n".join(L))
# charts
cols = plt.cm.tab10(np.linspace(0, 1, 6))
fig, axes = plt.subplots(1, 3, figsize=(15, 4.3), sharey=True)
for ax, c in zip(axes, ("DO-LOOP", "SS-LOOP", "SO-LOOP")):
    Mx = np.array([shares[c][t] for t in SNAP]); Mx = Mx / np.maximum(Mx.sum(1, keepdims=True), 1)
    ax.stackplot(SNAP, Mx.T, colors=cols, labels=TY); ax.set_title(c); ax.set_xlabel("tick"); ax.set_ylim(0, 1)
axes[0].set_ylabel("share of living"); axes[2].legend(fontsize=7, loc="upper left", bbox_to_anchor=(1, 1)); plt.tight_layout(); plt.savefig(H / "chart_types.png", dpi=140); plt.close()
fig, ax = plt.subplots(figsize=(8.5, 4.8)); xs = np.arange(NP) * 25
for c, col in zip(("DO-LOOP", "SS-LOOP", "SO-LOOP", "DO-OPEN", "OFF-LOOP", "SOC-LOOP"), ("C3", "C1", "C4", "C9", "C0", "C2")):
    Mx = np.array([popser(by[c][s]) for s in seeds]); m = Mx.mean(0); se = Mx.std(0, ddof=1) / np.sqrt(len(Mx))
    ax.plot(xs, m, color=col, label=c, ls="--" if "OPEN" in c else ("-" if c.split("-")[0] in ("DO", "SS", "SO") else ":")); ax.fill_between(xs, m - se, m + se, color=col, alpha=.12)
ax.set_xlabel("tick"); ax.set_ylabel("living (mean ± SE, 12 villages)"); ax.set_title("Population by condition (dotted = Test 10 references)"); ax.legend(fontsize=8); plt.tight_layout(); plt.savefig(H / "chart_population.png", dpi=140); plt.close()
fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
for c, col in zip(("DO-LOOP", "SS-LOOP", "SO-LOOP", "DO-OPEN"), ("C3", "C1", "C4", "C9")): axes[0].plot([lo + 250 for lo, _ in wins], tc[c], marker="o", color=col, label=c)
axes[0].set_xlabel("tick"); axes[0].set_ylabel("steal attempts per living creature per 100 ticks"); axes[0].legend(fontsize=8); axes[0].set_title("Is stealing suppressed over time?")
xm = [lo + 250 for lo, _ in wins]
axes[1].plot(xm, [d["any"] if d["any"] is not None else np.nan for d in coal_tc], marker="o", label="≥1 defender"); axes[1].plot(xm, [d["coal"] if d["coal"] is not None else np.nan for d in coal_tc], marker="o", label="coalition (≥2)"); axes[1].plot(xm, [d["blocked"] if d["blocked"] is not None else np.nan for d in coal_tc], marker="o", label="blocked")
axes[1].set_title("DO-LOOP: share of steal attempts"); axes[1].set_xlabel("tick"); axes[1].legend(fontsize=8); plt.tight_layout(); plt.savefig(H / "chart_stealing.png", dpi=140); plt.close()
xs = np.arange(NP) * 25; fig, axes = plt.subplots(1, 7, figsize=(21, 3.4), sharey=True)
for k, ax in enumerate(axes):
    for c, col in zip(("DO-LOOP", "SS-LOOP", "SO-LOOP", "DO-OPEN"), ("C3", "C1", "C4", "C9")):
        Mx = np.full((len(seeds), NP), np.nan)
        for i, s in enumerate(seeds):
            for j, d in enumerate(by[c][s]["dials"]):
                if d is not None: Mx[i, j] = d[k]
        m = np.nanmean(Mx, 0); m[np.sum(~np.isnan(Mx), 0) < 3] = np.nan; ax.plot(xs, m, color=col, label=c, ls="--" if "OPEN" in c else "-")
    ax.axhline(.5, color="gray", lw=.6); ax.set_title(DIALS[k], fontsize=9); ax.set_xlabel("tick")
axes[0].legend(fontsize=7); axes[0].set_ylabel("mean dial of living"); plt.tight_layout(); plt.savefig(H / "chart_dials.png", dpi=130); plt.close()
