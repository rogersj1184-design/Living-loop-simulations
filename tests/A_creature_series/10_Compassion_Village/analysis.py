#!/usr/bin/env python3
import json, sys
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

H = Path(__file__).resolve().parent
D = json.load(open(H / "raw_social.json")); T_END = 3000; NP = 120
runs = D["runs"]; CONDS = ["SOC-LOOP", "SOC-OPEN", "OFF-LOOP", "OFF-OPEN", "GIVE-LOOP"]
by = {c: {r["seed"]: r for r in runs if r["cond"] == c} for c in CONDS}
seeds = D["config"]["seeds"]
SOC = ["generosity", "trust", "kin_bias", "punitiveness", "conformity"]
out = {}; lines = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); lines.append(s)

def popser(r): p = list(r["pop"]) + [0] * (NP - len(r["pop"])); return np.array(p, float)
def mean_pop(r): return popser(r).mean()
def thirds(r):
    p = popser(r); a = p[:40].mean(); return p[80:].mean() / a if a > 0 else np.nan
def newborn(r):
    rec = [x for x in r["recs"] if x["birth_t"] > 0 and x["birth_t"] <= T_END - 100]
    if not rec: return np.nan
    return np.mean([(x["death_t"] is None) or (x["death_t"] - x["birth_t"] >= 100) for x in rec])
def recovery(r):
    p = popser(r); v = []
    for k in range(1, 6):
        i = k * 20
        if p[i] > 0: v.append(p[i + 8] / p[i])
    return np.mean(v) if v else np.nan

def paired(metric, ca, cb, sub=None):
    a, b = [], []
    for s in seeds:
        x, y = metric(by[ca][s]), metric(by[cb][s])
        if np.isnan(x) or np.isnan(y): continue
        a.append(x); b.append(y)
    a, b = np.array(a), np.array(b)
    if len(a) < 5 or np.allclose(a, b): p = 1.0
    else: p = wilcoxon(a, b).pvalue
    return dict(a=float(a.mean()) if len(a) else None, b=float(b.mean()) if len(b) else None, n=len(a), p=float(p))
def vs0(vals, ref=0.0):
    v = np.array([x for x in vals if x is not None and not np.isnan(x)], float) - ref
    if len(v) < 5 or np.allclose(v, 0): return dict(m=float(v.mean()) if len(v) else None, n=len(v), p=1.0)
    return dict(m=float(v.mean()), n=len(v), p=float(wilcoxon(v).pvalue))
def holm(tests):
    ps = np.array([t["p"] for t in tests]); o = np.argsort(ps); m = len(ps); adj = np.zeros(m); run = 0
    for rank, i in enumerate(o): run = max(run, (m - rank) * ps[i]); adj[i] = min(1.0, run)
    for t, a in zip(tests, adj): t["holm"] = float(a)
    return tests

# ---------------- Family A/B ----------------
A = []
for nm, f in [("mean population", mean_pop), ("newborn survival to 100", newborn), ("pop last third / first third", thirds)]:
    for c in ["SOC-LOOP", "GIVE-LOOP"]:
        t = paired(f, c, "OFF-LOOP"); t.update(name=f"A: {c} vs OFF-LOOP, {nm}"); A.append(t)
t = paired(mean_pop, "SOC-LOOP", "GIVE-LOOP"); t.update(name="A: SOC-LOOP vs GIVE-LOOP, mean population"); A.append(t)
holm(A)
B = []
for nm, f in [("mean population", mean_pop), ("newborn survival to 100", newborn), ("recovery +200/at change", recovery)]:
    for c1, c2 in [("SOC-LOOP", "SOC-OPEN"), ("OFF-LOOP", "OFF-OPEN")]:
        t = paired(f, c1, c2); t.update(name=f"B: {c1} vs {c2}, {nm}"); B.append(t)
holm(B)

# ---------------- Family C ----------------
C = []
for c, dials in [("SOC-LOOP", range(5)), ("GIVE-LOOP", [0, 1, 2, 4])]:
    for k in dials:
        v = [r["dials"][-1][k] for r in by[c].values() if len(r["pop"]) == NP and r["dials"][-1] is not None]
        t = vs0(v, 0.5); t.update(name=f"C: {c} {SOC[k]} at end vs 0.5", mean=None if t["m"] is None else t["m"] + 0.5); C.append(t)
holm(C)

# ---------------- types ----------------
TYPES = ["Anti-social punisher", "Punisher of cheaters", "Other punisher", "Free-rider", "Reciprocator", "Kin-only giver", "Stranger-giver", "Unconditional/mixed giver", "Loner"]
SNAP = list(range(500, 3001, 250))
def classify_village(r):
    ev = r["events"]; recs = {x["cid"]: x for x in r["recs"]}; res = {}
    for t in SNAP:
        w = [e for e in ev if t - 500 < e[0] <= t]
        alive = [x for x in r["recs"] if x["birth_t"] <= t - 50 and (x["death_t"] is None or x["death_t"] > t)]
        cnt = {k: 0 for k in TYPES}
        ga, pa, gr, rc = {}, {}, {}, {}
        for e in w:
            if e[3] == 1: ga.setdefault(e[1], []).append(e); rc[e[2]] = rc.get(e[2], 0) + e[4]; gr[e[1]] = gr.get(e[1], 0) + e[4]
            else: pa.setdefault(e[1], []).append(e)
        for x in alive:
            c = x["cid"]; ps = pa.get(c, []); gs = ga.get(c, [])
            typ = None
            if len(ps) >= 3:
                sg = np.mean([e[7] for e in ps]); bg = np.mean([e[11] / max(e[10], 1) for e in ps])
                sc = np.mean([e[8] for e in ps]); bc = np.mean([e[12] / max(e[10], 1) for e in ps])
                eg, ec = sg - bg, sc - bc
                a_ok = sg >= 0.5 and eg >= 0.15; c_ok = sc >= 0.25 and ec >= 0.15
                if a_ok and (not c_ok or eg >= ec): typ = TYPES[0]
                elif c_ok: typ = TYPES[1]
                else: typ = TYPES[2]
            elif rc.get(c, 0) >= 0.15 and gr.get(c, 0) <= 0.02: typ = TYPES[3]
            elif len(gs) >= 4:
                fr = np.mean([e[9] > 0.05 for e in gs]); fk = np.mean([(e[5] or e[6]) for e in gs])
                typ = TYPES[4] if fr >= 0.5 else TYPES[5] if fk >= 0.7 else TYPES[6] if fk <= 0.3 else TYPES[7]
            else: typ = TYPES[8]
            cnt[typ] += 1
        res[t] = cnt
    return res
shares = {}
for c in CONDS:
    if c.startswith("OFF"): continue
    tot = {t: {k: 0 for k in TYPES} for t in SNAP}; vcls = {}
    for s, r in by[c].items():
        cl = classify_village(r); vcls[s] = cl
        for t in SNAP:
            for k in TYPES: tot[t][k] += cl[t][k]
    shares[c] = (tot, vcls)
out["types"] = {c: {str(t): shares[c][0][t] for t in SNAP} for c in shares}
P("## Type shares (pooled over villages; counts of living creatures)")
for c in shares:
    P(c)
    for t in SNAP:
        n = sum(shares[c][0][t].values())
        P(f"  t={t} n={n} " + ", ".join(f"{k.split()[0][:12]}:{shares[c][0][t][k]/n:.2f}" for k in TYPES) if n else f"  t={t} n=0")
# first appearance of anti-social punishers (SOC-LOOP)
first = []
for s, cl in shares["SOC-LOOP"][1].items():
    f = next((t for t in SNAP if cl[t][TYPES[0]] > 0), None); first.append(f)
out["asp_first"] = first
P("SOC-LOOP villages with any anti-social punisher at a snapshot:", sum(f is not None for f in first), "of", len(first), "first ticks:", sorted([f for f in first if f]))
anyAny = {c: sum(1 for s, cl in shares[c][1].items() if any(cl[t][TYPES[0]] > 0 for t in SNAP)) for c in shares}
P("villages with any ASP by condition:", anyAny)

# ---------------- Family D ----------------
def punish_excess(r):
    ps = [e for e in r["events"] if e[3] == 2]
    if len(ps) < 5: return None, None, len(ps)
    og = np.mean([e[7] for e in ps]); bg = np.mean([e[11] / max(e[10], 1) for e in ps])
    oc = np.mean([e[8] for e in ps]); bc = np.mean([e[12] / max(e[10], 1) for e in ps])
    return og - bg, oc - bc, len(ps)
ex = [punish_excess(r) for r in by["SOC-LOOP"].values()]
Dg = vs0([e[0] for e in ex]); Dg.update(name="D: SOC-LOOP share of punishes on generous minus neighbour baseline")
Dc = vs0([e[1] for e in ex]); Dc.update(name="D: SOC-LOOP share of punishes on cheaters minus neighbour baseline")
D_ = holm([Dg, Dc])
ex_o = [punish_excess(r) for r in by["SOC-OPEN"].values()]
# raw shares descriptive
allp = [e for r in by["SOC-LOOP"].values() for e in r["events"] if e[3] == 2]
allg = [e for r in by["SOC-LOOP"].values() for e in r["events"] if e[3] == 1]
out["D_desc"] = dict(n_pun=len(allp), n_give=len(allg), pun_on_generous=float(np.mean([e[7] for e in allp])), baseline_generous=float(np.mean([e[11] / max(e[10], 1) for e in allp])),
                     pun_on_cheater=float(np.mean([e[8] for e in allp])), baseline_cheater=float(np.mean([e[12] / max(e[10], 1) for e in allp])))
# by 500-tick period (exploratory), pooled
per = []
for lo in range(0, 3000, 500):
    q = [e for e in allp if lo <= e[0] < lo + 500]
    if len(q) >= 10: per.append((lo, len(q), float(np.mean([e[7] for e in q]) - np.mean([e[11] / max(e[10], 1) for e in q])), float(np.mean([e[8] for e in q]) - np.mean([e[12] / max(e[10], 1) for e in q]))))
out["D_period"] = per
# retaliation: punish where the target had punished the actor within the previous 300 ticks
ret = []
for r in by["SOC-LOOP"].values():
    ps = [e for e in r["events"] if e[3] == 2]
    for e in ps:
        ret.append(any(f[3] == 2 and f[1] == e[2] and f[2] == e[1] and 0 < e[0] - f[0] <= 300 for f in ps))
out["retaliation_share"] = float(np.mean(ret)) if ret else None
# punishment of givers by whether actor had been *given to by target* (positive direct standing)
pos = [e[9] > 0.05 for e in allp]; neg = [e[9] < -0.05 for e in allp]
out["pun_standing"] = dict(pos=float(np.mean(pos)), neg=float(np.mean(neg)), zero=float(1 - np.mean(pos) - np.mean(neg)))
P("D:", out["D_desc"], "per period:", per, "retaliation", out["retaliation_share"], out["pun_standing"])

# ---------------- Family E ----------------
def conv(r):
    xs = [x for x in r["recs"] if x["age"] >= 400]
    if len(xs) < 10: return None
    y = np.array([x["n_give_after"] * 100.0 / (x["age"] - 200) for x in xs])
    g = np.array([x["soc"][0] for x in xs]); cf = np.array([x["soc"][4] for x in xs])
    ex_ = np.array([x["exp_give_early"] for x in xs], float); rc = np.array([x["recv_early"] for x in xs])
    z = lambda v: (v - v.mean()) / (v.std() if v.std() > 0 else 1)
    X = np.column_stack([np.ones(len(xs)), z(g), z(ex_), z(rc), z(ex_) * (cf - 0.5) * 2])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    return b
bs = [conv(r) for r in by["SOC-LOOP"].values()]; bs = [b for b in bs if b is not None]
E = []
for i, nm in [(2, "exposure (gives seen early) -> own giving [conformity route]"), (3, "received early -> own giving [reciprocity route]"), (4, "exposure x conformity dial")]:
    t = vs0([b[i] for b in bs]); t.update(name=f"E: SOC-LOOP {nm}"); E.append(t)
holm(E)
gcoef = vs0([b[1] for b in bs]); out["E_generosity_dial_coef"] = gcoef
bso = [conv(r) for r in by["SOC-OPEN"].values()]; bso = [b for b in bso if b is not None]
out["E_open_n"] = len(bso)

# ---------------- free-riding ----------------
def pairs(r):
    d = {}
    for e in r["events"]:
        if e[3] == 1 and e[6]:
            k = tuple(sorted((e[1], e[2]))); d.setdefault(k, {e[1]: 0.0, e[2]: 0.0}); d[k][e[1]] += e[4]
    return d
nP = oneS = 0; cr_fr = 0; cr_all = 0
for r in by["SOC-LOOP"].values():
    for k, v in pairs(r).items():
        a, b = k; ga, gb = v[a], v[b]; cnt_ev = None
        tot = ga + gb
        if tot >= 0.1:
            nP += 1
            if min(ga, gb) <= 0.02 or max(ga, gb) >= 3 * min(ga, gb): oneS += 1
        for x, y in [(ga, gb), (gb, ga)]:   # x = gave to partner, y = received from partner (for the other)
            pass
    # creature-level: received >=0.15 from partner but gave <=0.02 back
    for k, v in pairs(r).items():
        a, b = k
        for u, w in [(a, b), (b, a)]:
            if v[w] >= 0.15: cr_all += 1; cr_fr += (v[u] <= 0.02)
out["pairs"] = dict(n_pairs=nP, one_sided=oneS, share=(oneS / nP if nP else None), recv_partner_creatures=cr_all, free_riding_creatures=cr_fr)
# family flows
down = up = sib = 0.0; allv = 0.0
for r in by["SOC-LOOP"].values():
    par = {x["cid"]: set(x["parents"]) for x in r["recs"]}
    for e in r["events"]:
        if e[3] == 1:
            allv += e[4]
            if e[5]:
                if e[1] in par[e[2]]: down += e[4]
                elif e[2] in par[e[1]]: up += e[4]
                else: sib += e[4]
out["family_flows"] = dict(parent_to_child=down, child_to_parent=up, sibling=sib, all_gives=allv,
                           kin_share_of_gives=(down + up + sib) / allv if allv else None, partner_share=float(np.mean([e[6] for e in allg])))
P("pairs", out["pairs"], "family", out["family_flows"])
# reciprocity descriptives
for c in ["SOC-LOOP", "SOC-OPEN", "GIVE-LOOP"]:
    g = [e for r in by[c].values() for e in r["events"] if e[3] == 1]
    p_ = [e for r in by[c].values() for e in r["events"] if e[3] == 2]
    out.setdefault("desc", {})[c] = dict(gives=len(g), punishes=len(p_), gives_per_village=len(g) / 15, to_pos_standing=float(np.mean([e[9] > 0.05 for e in g])) if g else None,
                                          kin_or_partner=float(np.mean([(e[5] or e[6]) for e in g])) if g else None,
                                          mean_amount=float(np.mean([e[4] for e in g])) if g else None)
P(out["desc"])

# ---------------- summary table ----------------
tab = {}
for c in CONDS:
    rs = list(by[c].values())
    tab[c] = dict(mean_pop=float(np.mean([mean_pop(r) for r in rs])), extinct=sum(r["extinct_at"] is not None for r in rs),
                  median_ext=(float(np.median([r["extinct_at"] for r in rs if r["extinct_at"] is not None])) if any(r["extinct_at"] is not None for r in rs) else None),
                  newborn=float(np.nanmean([newborn(r) for r in rs])), thirds=float(np.nanmean([thirds(r) for r in rs])),
                  recovery=float(np.nanmean([recovery(r) for r in rs])), end_pop=float(np.mean([r["end_pop"] for r in rs])),
                  births=float(np.mean([sum(1 for x in r["recs"] if x["birth_t"] > 0) for r in rs])))
out["table"] = tab
P("TABLE", json.dumps(tab, indent=1))
for fam in (A, B, C, D_, E): 
    for t in fam: P(f"{t['name']}: " + ", ".join(f"{k}={v:.4g}" if isinstance(v, float) else f"{k}={v}" for k, v in t.items() if k != "name"))
out.update(A=A, B=B, C=C, D=D_, E=E)

# ---------------- charts ----------------
cols = plt.cm.tab10(np.linspace(0, 1, 10))
fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
for ax, c in zip(axes, ["SOC-LOOP", "GIVE-LOOP"]):
    tot = shares[c][0]; M = np.array([[tot[t][k] for k in TYPES] for t in SNAP], float); M = M / np.maximum(M.sum(1, keepdims=True), 1)
    ax.stackplot(SNAP, M.T, labels=TYPES, colors=cols[:len(TYPES)]); ax.set_title(f"{c}: type shares of the living (pooled)", fontsize=10); ax.set_xlabel("tick"); ax.set_ylim(0, 1)
axes[0].set_ylabel("share of living"); axes[1].legend(fontsize=7, loc="center left", bbox_to_anchor=(1.0, 0.5)); plt.tight_layout(); plt.savefig(H / "chart_types.png", dpi=140); plt.close()

fig, ax = plt.subplots(figsize=(8.5, 4.8)); xs = np.arange(NP) * 25
for c, col in zip(CONDS, ["C3", "C1", "C0", "C9", "C2"]):
    M = np.array([popser(r) for r in by[c].values()]); m = M.mean(0); se = M.std(0, ddof=1) / np.sqrt(len(M))
    ax.plot(xs, m, color=col, label=f"{c} (end mean {m[-1]:.1f})", ls="--" if "OPEN" in c else "-"); ax.fill_between(xs, m - se, m + se, color=col, alpha=.15)
for ch in range(500, 3000, 500): ax.axvline(ch, color="gray", lw=.5, ls=":")
ax.set_xlabel("tick"); ax.set_ylabel("living creatures (mean ± SE, 15 villages)"); ax.set_title("Population by condition (dotted = layout changes)"); ax.legend(fontsize=8); plt.tight_layout(); plt.savefig(H / "chart_population.png", dpi=140); plt.close()

fig, axes = plt.subplots(1, 5, figsize=(17, 3.6), sharey=True)
for k, ax in enumerate(axes):
    for c, col in zip(["SOC-LOOP", "GIVE-LOOP", "OFF-LOOP", "SOC-OPEN"], ["C3", "C2", "C0", "C1"]):
        rs = [r for r in by[c].values()]; M = np.full((len(rs), NP), np.nan)
        for i, r in enumerate(rs):
            for j, d in enumerate(r["dials"]):
                if d is not None: M[i, j] = d[k]
        n = np.sum(~np.isnan(M), 0); m = np.nanmean(M, 0); m[n < 3] = np.nan
        ax.plot(xs, m, color=col, label=c, ls="--" if "OPEN" in c else "-")
    ax.axhline(.5, color="gray", lw=.6); ax.set_title(SOC[k]); ax.set_xlabel("tick")
axes[0].set_ylabel("mean dial of the living"); axes[0].legend(fontsize=7); plt.suptitle("Social-dial drift (OFF-LOOP = neutral drift: dials exist but do nothing)", y=1.02); plt.tight_layout(); plt.savefig(H / "chart_dials.png", dpi=140, bbox_inches="tight"); plt.close()
json.dump(out, open(H / "stats.json", "w"), indent=1, default=float)
(H / "analysis_out.txt").write_text("\n".join(lines))
