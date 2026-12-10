#!/usr/bin/env python3
import json
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon, fisher_exact, spearmanr
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
H = Path(__file__).resolve().parent.parent
R = json.load(open(H / "raw_slow.json")); seeds = R["config"]["seeds"]; T = 4000; NP = T // 25
CO = ["LOOP-FULL", "LOOP-HUNCH", "LOOP-NOINH", "NOLOOP", "LOOP-NOACT", "LOOP-NODELAY"]
COL = dict(zip(CO, ["#1b9e77", "#d95f02", "#7570b3", "#999999", "#e7298a", "#66a61e"]))
by = {c: {r["seed"]: r for r in R["runs"] if r["cond"] == c} for c in CO}
L = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); L.append(s)
def popser(r): return np.array(list(r["pop"]) + [0] * (NP - len(r["pop"])), float)
def mean_pop(r): return popser(r).mean()
def ticks(r): return max(1, sum(x["ticks"] for x in r["recs"]))
def fbites(r): return [b for b in r["bites"] if b[3] in ("self", "kin")]
def farm_rate(r): return len(fbites(r)) * 1000.0 / ticks(r)
def newborn(r):
    rec = [x for x in r["recs"] if x["birth_t"] > 0 and x["birth_t"] <= T - 100]
    return np.mean([(x["death_t"] is None) or (x["death_t"] - x["birth_t"] >= 100) for x in rec]) if rec else np.nan
def covered(r): return sum(x["shel_ticks"] for x in r["recs"]) / ticks(r)
def cover_cells(r): return sum(1 for b in r["blocks"] if b[2] >= 3)
def cover_rate(r): return cover_cells(r) * 1000.0 / ticks(r)
def g2_planted(r):
    g = [x for x in r["recs"] if x["gen"] >= 2]; return np.mean([x["n_plant"] > 0 for x in g]) if g else np.nan
def g2_age(r):
    a = [x["first_plant_t"] - x["birth_t"] for x in r["recs"] if x["gen"] >= 2 and x["first_plant_t"] is not None]; return float(np.median(a)) if a else np.nan
def wp(a, b):
    a, b = np.array(a, float), np.array(b, float); k = ~(np.isnan(a) | np.isnan(b)); a, b = a[k], b[k]
    return (float(wilcoxon(a, b).pvalue) if len(a) >= 5 and not np.allclose(a, b) else 1.0), int(k.sum()), float(a.mean()) if len(a) else np.nan, float(b.mean()) if len(b) else np.nan
def paired(name, f, ca, cb):
    p, n, a, b = wp([f(by[ca][s]) for s in seeds], [f(by[cb][s]) for s in seeds]); return dict(name=name, a=a, b=b, n=n, p=p)
def holm(ts):
    ps = np.array([t["p"] for t in ts]); o = np.argsort(ps); m = len(ps); run = 0
    for rank, i in enumerate(o): run = max(run, (m - rank) * ps[i]); ts[i]["holm"] = float(min(1, run))
    return ts
def fisher(name, f, ca, cb):
    n = len(seeds); a = sum(1 for r in by[ca].values() if f(r)); b = sum(1 for r in by[cb].values() if f(r))
    return dict(name=name, a=a, b=b, n=n, p=float(fisher_exact([[a, n - a], [b, n - b]])[1]))
farm3 = lambda r: len(fbites(r)) >= 3; farm10 = lambda r: len(fbites(r)) >= 10
def show(ts, fmt="{:.2f}"):
    for t in ts: P(f"- {t['name']}: {fmt.format(t['a'])} vs {fmt.format(t['b'])} (n={t['n']}), p={t['p']:.3f}, Holm p={t['holm']:.3f}")

P("# Test 13 results (auto-generated)\n")
P("## Basic numbers per condition (mean over villages)")
P("| cond | mean pop | extinct | plants/1000 creature-ticks | farming bites (self/kin)/1000 | all crop bites/1000 | farm>=3 | farm>=10 | cover cells built/1000 | covered share |")
P("|---|---|---|---|---|---|---|---|---|---|")
for c in CO:
    rs = list(by[c].values())
    P(f"| {c} | {np.mean([mean_pop(r) for r in rs]):.1f} | {sum(1 for r in rs if r['extinct_at'] is not None)}/{len(rs)} | {np.mean([len(r['plants'])*1000/ticks(r) for r in rs]):.2f} | {np.mean([farm_rate(r) for r in rs]):.2f} | {np.mean([len(r['bites'])*1000/ticks(r) for r in rs]):.2f} | {sum(farm3(r) for r in rs)}/{len(rs)} | {sum(farm10(r) for r in rs)}/{len(rs)} | {np.mean([cover_rate(r) for r in rs]):.2f} | {np.mean([covered(r) for r in rs]):.2f} |")

P("\n## F1 farming emergence vs chance (NOLOOP)")
F1a = holm([fisher(f"share of villages with farming (>=3 bites) {c} vs NOLOOP", farm3, c, "NOLOOP") for c in ("LOOP-FULL", "LOOP-HUNCH", "LOOP-NOINH")]); show(F1a, "{:.0f}")
F1b = holm([fisher(f"share of villages with sustained farming (>=10) {c} vs NOLOOP", farm10, c, "NOLOOP") for c in ("LOOP-FULL", "LOOP-HUNCH", "LOOP-NOINH")]); show(F1b, "{:.0f}")
F1c = holm([paired(f"farming bites per 1000 creature-ticks {c} vs NOLOOP", farm_rate, c, "NOLOOP") for c in ("LOOP-FULL", "LOOP-HUNCH", "LOOP-NOINH")]); show(F1c)

P("\n## F2 does inheritance speed it up")
F2a = holm([paired(f"share of gen>=2 creatures that ever planted {a} vs {b}", g2_planted, a, b) for a, b in (("LOOP-FULL", "LOOP-NOINH"), ("LOOP-HUNCH", "LOOP-NOINH"), ("LOOP-FULL", "LOOP-HUNCH"))]); show(F2a)
F2b = holm([paired(f"median age at first planting, gen>=2 planters {a} vs {b}", g2_age, a, b) for a, b in (("LOOP-FULL", "LOOP-NOINH"), ("LOOP-HUNCH", "LOOP-NOINH"), ("LOOP-FULL", "LOOP-HUNCH"))]); show(F2b, "{:.0f}")

P("\n## F3 hunch strength and planting by generation (pooled creatures)")
def bygen(c, f, gmax=7):
    out = []
    for g in range(gmax + 1):
        v = [f(x) for r in by[c].values() for x in r["recs"] if x["gen"] == g]; out.append((len(v), float(np.mean(v)) if v else np.nan))
    return out
F3 = {}
for c in ("LOOP-HUNCH", "LOOP-FULL", "LOOP-NOINH", "NOLOOP"):
    xs = [(x["gen"], x["q0norm"], int(x["n_plant"] > 0)) for r in by[c].values() for x in r["recs"] if x["gen"] >= 1]
    g = np.array([a for a, _, _ in xs]); q = np.array([b for _, b, _ in xs]); pl = np.array([d for _, _, d in xs])
    rq = spearmanr(g, q) if q.std() > 0 else None; rp = spearmanr(g, pl) if pl.std() > 0 else None
    F3[c] = dict(n=len(xs), rho_strength=None if rq is None else [float(rq[0]), float(rq[1])], rho_plant=None if rp is None else [float(rp[0]), float(rp[1])])
    P(f"- {c}: n={len(xs)}; gen vs birth hunch strength rho={'n/a' if rq is None else f'{rq[0]:+.2f} (p={rq[1]:.3g})'}; gen vs ever-planted rho={'n/a' if rp is None else f'{rp[0]:+.2f} (p={rp[1]:.3g})'}")
P("  mean birth hunch strength by generation (gen:n,mean):")
for c in ("LOOP-HUNCH", "LOOP-FULL"): P(f"  {c}: " + ", ".join(f"{g}:{n},{m:.3f}" for g, (n, m) in enumerate(bygen(c, lambda x: x['q0norm'])) if g >= 1 and n))
P("  share that ever planted, by generation (gen:n,share):")
for c in ("LOOP-FULL", "LOOP-HUNCH", "LOOP-NOINH", "NOLOOP"): P(f"  {c}: " + ", ".join(f"{g}:{n},{m:.2f}" for g, (n, m) in enumerate(bygen(c, lambda x: x['n_plant'] > 0)) if n))

P("\n## Time to first farming / cover (exploratory; ticks, extinct or none = censored at 4000)")
def first_farm(r): f = fbites(r); return float(min(b[0] for b in f)) if len(f) >= 3 else float(T)
def first_farm_gen(r):
    f = sorted(fbites(r)); gm = {x["cid"]: x["gen"] for x in r["recs"]}
    return gm.get(f[2][2]) if len(f) >= 3 else None
def first_cover(r):
    t = [x["first_shelter_t"] for x in r["recs"] if x["first_shelter_t"] is not None]; return float(min(t)) if t else float(T)
for c in CO[:4]:
    rs = [by[c][s] for s in seeds]; ff = [first_farm(r) for r in rs]; fc = [first_cover(r) for r in rs]; gs = [first_farm_gen(r) for r in rs if first_farm_gen(r) is not None]
    P(f"- {c}: median first farming {np.median(ff):.0f} (farming in {sum(f < T for f in ff)}/{len(rs)}); gen of the planter behind the 3rd farming bite: {sorted(gs)}; median first cover cell {np.median(fc):.0f} (in {sum(f < T for f in fc)}/{len(rs)})")

P("\n## F1/F2 spread: origin of each creature's first plant / first crop meal / first cover (exploratory)")
for c in CO[:4]:
    for key, nm in (("plant_origin", "first plant"), ("crop_origin", "first crop meal"), ("shelter_origin", "first cover cell")):
        cnt = {"self": 0, "imitated": 0, "inherited": 0}
        for r in by[c].values():
            for x in r["recs"]:
                if x[key]: cnt[x[key]] += 1
        P(f"- {c} {nm}: {cnt}")

P("\n## One creature feeds many (exploratory; pooled over villages)")
for c in CO[:4]:
    produced = sum(r["produced"] for r in by[c].values()); bites = [b for r in by[c].values() for b in r["bites"]]
    cat = {k: sum(1 for b in bites if b[3] == k) for k in ("self", "kin", "other")}
    feeders = 0; planters = 0
    for r in by[c].values():
        d = {}
        for b in r["bites"]:
            if b[3] != "self": d.setdefault(b[2], set()).add(b[1])
        pl = {p[1] for p in r["plants"]}; planters += len(pl); feeders += sum(1 for p in pl if len(d.get(p, ())) >= 2)
    tot = max(1, len(bites))
    P(f"- {c}: crop bites produced {produced}; eaten {len(bites)}; of eaten: self {cat['self']/tot:.0%}, kin {cat['kin']/tot:.0%}, others {cat['other']/tot:.0%}; planters {planters}, of which feeders (>=2 other eaters) {feeders}")

P("\n## S1 shelter")
S1 = holm([paired(f"covered share of creature-ticks LOOP-FULL vs {b}", covered, "LOOP-FULL", b) for b in ("NOLOOP", "LOOP-NOACT")]); show(S1, "{:.3f}")
S1b = holm([paired(f"cover cells built per 1000 creature-ticks LOOP-FULL vs NOLOOP", cover_rate, "LOOP-FULL", "NOLOOP")]); show(S1b)
S1c = holm([paired(f"cover cells built per 1000 creature-ticks {a} vs NOLOOP", cover_rate, a, "NOLOOP") for a in ("LOOP-HUNCH", "LOOP-NOINH")]); show(S1c)

P("\n## P1 population / surplus")
P1 = holm([paired(f"mean population {a} vs {b}", mean_pop, a, b) for a, b in (("LOOP-FULL", "LOOP-NOACT"), ("LOOP-FULL", "LOOP-NOINH"), ("LOOP-FULL", "NOLOOP"), ("LOOP-HUNCH", "LOOP-FULL"), ("LOOP-HUNCH", "LOOP-NOACT"))]); show(P1, "{:.1f}")
for c in CO: P(f"- newborn survival {c}: {np.nanmean([newborn(r) for r in by[c].values()]):.2f}")
P("\n## D1 delayed credit")
D1 = holm([paired("farming bites per 1000 creature-ticks LOOP-FULL vs LOOP-NODELAY", farm_rate, "LOOP-FULL", "LOOP-NODELAY")]); show(D1)

# ---- charts ----
out = H / "charts"; out.mkdir(exist_ok=True)
fig, ax = plt.subplots(1, 2, figsize=(12, 4))
for c in CO[:4]:
    rs = [by[c][s] for s in seeds]; xs = np.arange(0, T + 1, 100)
    ax[0].plot(xs, [np.mean([first_farm(r) <= x and first_farm(r) < T for r in rs]) for x in xs], label=c, color=COL[c])
    ax[1].plot(xs, [np.mean([first_cover(r) <= x and first_cover(r) < T for r in rs]) for x in xs], label=c, color=COL[c])
ax[0].set_title("share of villages with farming (>=3 planter/kin harvests)"); ax[1].set_title("share of villages with a built cover cell (>=3 blocks near a drop)")
for a in ax: a.set_xlabel("tick"); a.set_ylim(0, 1.02); a.legend(fontsize=7)
plt.tight_layout(); plt.savefig(out / "13_emergence.png", dpi=120); plt.close()
fig, ax = plt.subplots(figsize=(7, 4))
for c in CO[:5]:
    M = np.array([popser(by[c][s]) for s in seeds]); ax.plot(np.arange(NP) * 25, M.mean(0), label=c, color=COL[c])
ax.set_title("mean living population (extinct = 0)"); ax.set_xlabel("tick"); ax.legend(fontsize=7); plt.tight_layout(); plt.savefig(out / "13_population.png", dpi=120); plt.close()
fig, ax = plt.subplots(1, 3, figsize=(15, 4))
for c in ("LOOP-FULL", "LOOP-HUNCH", "LOOP-NOINH", "NOLOOP"):
    b = bygen(c, lambda x: x["n_plant"] > 0); ax[0].plot([g for g, (n, m) in enumerate(b) if n >= 8], [m for g, (n, m) in enumerate(b) if n >= 8], marker="o", label=c, color=COL[c])
    ag = []
    for g in range(8):
        v = [x["first_plant_t"] - x["birth_t"] for r in by[c].values() for x in r["recs"] if x["gen"] == g and x["first_plant_t"] is not None]; ag.append(np.median(v) if len(v) >= 5 else np.nan)
    ax[1].plot(range(8), ag, marker="o", label=c, color=COL[c])
for c in ("LOOP-HUNCH", "LOOP-FULL"):
    b = bygen(c, lambda x: x["q0norm"]); ax[2].plot([g for g, (n, m) in enumerate(b) if g >= 1 and n >= 8], [m for g, (n, m) in enumerate(b) if g >= 1 and n >= 8], marker="o", label=c, color=COL[c])
ax[0].set_title("share of creatures that ever planted, by generation"); ax[1].set_title("median age at first planting (ticks), by generation"); ax[2].set_title("hunch strength at birth (mean |Q|), by generation")
for a in ax: a.set_xlabel("generation"); a.legend(fontsize=7)
plt.tight_layout(); plt.savefig(out / "13_generations.png", dpi=120); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(11, 4)); w = 0.2
for i, c in enumerate(CO[:4]):
    rs = [by[c][s] for s in seeds]
    ax[0].bar(np.arange(3) + i * w, [np.mean([farm_rate(r) for r in rs]), np.mean([len(r['bites']) * 1000 / ticks(r) for r in rs]), np.mean([len(r['plants']) * 1000 / ticks(r) for r in rs])], w, label=c, color=COL[c])
    ax[1].bar([i], [np.mean([covered(r) for r in rs])], color=COL[c])
ax[0].set_xticks(np.arange(3) + 1.5 * w); ax[0].set_xticklabels(["planter/kin\nharvests", "all crop\nbites", "plantings"]); ax[0].set_title("per 1000 creature-ticks"); ax[0].legend(fontsize=7)
ax[1].set_xticks(range(4)); ax[1].set_xticklabels(CO[:4], fontsize=7); ax[1].set_title("share of creature-ticks with cover (>=2 blocks)")
plt.tight_layout(); plt.savefig(out / "13_farming_cover.png", dpi=120); plt.close()
(H / "results.md").write_text("\n".join(L)); json.dump(dict(F1a=F1a, F1b=F1b, F1c=F1c, F2a=F2a, F2b=F2b, F3=F3, S1=S1, S1b=S1b, S1c=S1c, P1=P1, D1=D1), open(H / "stats13.json", "w"), indent=1)
