"""Test 34b Pillar 5 v2 domain dissection analysis (per PLAN.md, locked before the run)."""
import csv, os, json, math
from collections import Counter
import numpy as np
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
BR, FR, TR, BS = "both_real", "forage_real_threat_scram", "threat_real_forage_scram", "both_scram"
ARMS = [BR, FR, TR, BS]
SEEDS = [str(s) for s in range(34501, 34513)]

def rd(p): return list(csv.DictReader(open(p)))
G = rd(os.path.join(RES, "dissection_generations.csv"))
C = rd(os.path.join(RES, "dissection_creatures.csv"))
f = lambda r, k: float(r[k]) if r.get(k, "") != "" else 0.0

def fisher(a, b, c, d):
    return float(stats.fisher_exact([[a, b], [c, d]], alternative="two-sided")[1])

def wilson(k, n, z=1.96):
    ph = k / n; d = 1 + z*z/n
    ctr = (ph + z*z/(2*n)) / d; h = z*math.sqrt(ph*(1-ph)/n + z*z/(4*n*n)) / d
    return ctr - h, ctr + h

def rd_ci(k1, n1, k2, n2, z=1.96):
    p1, p2 = k1/n1, k2/n2; d = p1 - p2
    se = math.sqrt(p1*(1-p1)/n1 + p2*(1-p2)/n2)
    return d, d - z*se, d + z*se

def holm(ps):
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); adj = [0.0]*m; run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[i])); adj[i] = run
    return adj

def paired(x, y, better="higher"):
    x = np.asarray(x, float); y = np.asarray(y, float); d = x - y
    wins = int(np.sum(d > 1e-12)) if better == "higher" else int(np.sum(d < -1e-12))
    losses = int(np.sum(d < -1e-12)) if better == "higher" else int(np.sum(d > 1e-12))
    ties = len(d) - wins - losses
    if np.all(np.abs(d) < 1e-12):
        wp = 1.0
    else:
        wp = float(stats.wilcoxon(x, y, zero_method="wilcox", alternative="two-sided").pvalue)
    sp = float(stats.binomtest(wins, wins + losses, 0.5, alternative="two-sided").pvalue) if wins + losses > 0 else 1.0
    return dict(wins=wins, losses=losses, ties=ties, wilcoxon_p=wp, sign_p=sp)

def seed_metrics(arm, s):
    c = [r for r in C if r["arm"] == arm and r["seed"] == s]
    g = [r for r in G if r["arm"] == arm and r["seed"] == s]
    n = len(c)
    both = [r for r in c if int(f(r, "w1_alive_start")) and int(f(r, "w4_alive_start"))]
    hid = lambda w: sum(f(r, f"w{w}_hidden") for r in both) / max(sum(f(r, f"w{w}_steps") for r in both), 1)
    awy = lambda w: sum(f(r, f"w{w}_away") for r in both) / max(sum(f(r, f"w{w}_moves") for r in both), 1)
    afs = sum(f(r, "after_first_strike_steps") for r in g)
    return dict(
        n=n, surv=sum(int(r["alive"]) for r in c), dmg=sum(1 for r in c if r["death"] == "damage"),
        battery=sum(1 for r in c if r["death"] == "battery"), temp=sum(1 for r in c if r["death"] == "temperature"),
        hide_w1=hid(1), hide_w4=hid(4), hide_change=hid(4) - hid(1),
        away_w1=awy(1), away_w4=awy(4), away_change=awy(4) - awy(1), n_both=len(both),
        food=sum(f(r, "food_eaten") for r in c) / n,
        strike_avoid=1 - sum(f(r, "near_strike_site_steps") for r in g) / max(afs, 1),
        life=sum(f(r, "life_steps") for r in c) / n,
        recalls=sum(f(r, "recall_steps") for r in g) / n,
        recall_threat=sum(f(r, "recall_threat") for r in g) / n, recall_forage=sum(f(r, "recall_forage") for r in g) / n,
        seq_threat=sum(f(r, "seq_replays_threat") for r in g) / n, seq_forage=sum(f(r, "seq_replays_forage") for r in g) / n,
    )

M = {arm: {s: seed_metrics(arm, s) for s in SEEDS} for arm in ARMS}
mean = lambda arm, k: float(np.mean([M[arm][s][k] for s in SEEDS]))
tot = lambda arm, k: sum(M[arm][s][k] for s in SEEDS)

summary = {}
for arm in ARMS:
    c = [r for r in C if r["arm"] == arm]; g = [r for r in G if r["arm"] == arm]
    n = len(c); k = sum(int(r["alive"]) for r in c); dc = Counter(r["death"] for r in c)
    both = [r for r in c if int(f(r, "w1_alive_start")) and int(f(r, "w4_alive_start"))]
    hid = lambda w: sum(f(r, f"w{w}_hidden") for r in both) / max(sum(f(r, f"w{w}_steps") for r in both), 1)
    awy = lambda w: sum(f(r, f"w{w}_away") for r in both) / max(sum(f(r, f"w{w}_moves") for r in both), 1)
    lo, hi = wilson(k, n)
    blocks = []
    for a_, b_ in ((0, 5), (5, 10), (10, 15), (15, 20), (20, 25)):
        dd = [r for r in c if a_ <= int(r["gen"]) < b_]
        blocks.append(round(sum(int(r["alive"]) for r in dd) / len(dd), 4) if dd else None)
    summary[arm] = dict(
        n=n, surv=k, surv_rate=k/n, surv_wilson=[lo, hi], dmg=dc.get("damage", 0), battery=dc.get("battery", 0),
        temperature=dc.get("temperature", 0), deaths=dict(dc), n_both=len(both),
        hide_w1=hid(1), hide_w4=hid(4), away_w1=awy(1), away_w4=awy(4),
        food=mean(arm, "food"), strike_avoid=mean(arm, "strike_avoid"), life=mean(arm, "life"),
        recalls=mean(arm, "recalls"), recall_threat=mean(arm, "recall_threat"), recall_forage=mean(arm, "recall_forage"),
        seq_threat=mean(arm, "seq_threat"), seq_forage=mean(arm, "seq_forage"), blocks=blocks,
        seeds_present=sorted(set(r["seed"] for r in c)),
    )

# 4 primary-style contrasts: (label, arm with domain REAL, arm with domain SCRAMBLED)
CONTRASTS = [
    ("F1", "foraging effect (threat real)", BR, TR),
    ("F2", "foraging effect (threat scrambled)", FR, BS),
    ("T1", "threat effect (foraging real)", BR, FR),
    ("T2", "threat effect (foraging scrambled)", TR, BS),
]

def prop_contrasts(metric, better):
    out = []
    for cid, lab, a, b in CONTRASTS:
        ka, kb = tot(a, metric), tot(b, metric); na, nb = tot(a, "n"), tot(b, "n")
        p = fisher(ka, na - ka, kb, nb - kb)
        d, lo, hi = rd_ci(ka, na, kb, nb)
        pr = paired([M[a][s][metric] / M[a][s]["n"] for s in SEEDS], [M[b][s][metric] / M[b][s]["n"] for s in SEEDS], better)
        out.append(dict(id=cid, label=lab, real_arm=a, scram_arm=b, metric=metric, better=better,
                        a_k=ka, a_n=na, b_k=kb, b_n=nb, fisher_p=p, rd=d, rd_lo=lo, rd_hi=hi, **pr))
    for e, hp in zip(out, holm([e["fisher_p"] for e in out])):
        e["holm_p"] = hp
        e["passes"] = bool(hp < 0.05 and ((e["rd"] > 0) if better == "higher" else (e["rd"] < 0)))
        e["sig_opposite"] = bool(hp < 0.05 and not e["passes"])
    return out

primary = prop_contrasts("surv", "higher")
coprim_starv = prop_contrasts("battery", "lower")
coprim_dmg = prop_contrasts("dmg", "lower")

def sec_contrasts(metric, better, tag):
    out = []
    for cid, lab, a, b in CONTRASTS:
        pr = paired([M[a][s][metric] for s in SEEDS], [M[b][s][metric] for s in SEEDS], better)
        out.append(dict(id=tag + "-" + cid, label=lab, metric=metric, real_arm=a, scram_arm=b, better=better,
                        a_mean=mean(a, metric), b_mean=mean(b, metric), diff=mean(a, metric) - mean(b, metric), **pr))
    return out

secondary = (sec_contrasts("food", "higher", "FOOD") + sec_contrasts("away_change", "higher", "AWAY")
             + sec_contrasts("hide_change", "higher", "HIDE") + sec_contrasts("strike_avoid", "higher", "STRIKE"))

# interaction on survival (pooled lives), additive-scale difference-in-differences
pv = {a: summary[a]["surv_rate"] for a in ARMS}
inter = pv[BR] - pv[FR] - pv[TR] + pv[BS]
se_i = math.sqrt(sum(pv[a] * (1 - pv[a]) / summary[a]["n"] for a in ARMS))
z_i = inter / se_i
p_i = float(2 * stats.norm.sf(abs(z_i)))
seed_inter = [M[BR][s]["surv"]/M[BR][s]["n"] - M[FR][s]["surv"]/M[FR][s]["n"] - M[TR][s]["surv"]/M[TR][s]["n"] + M[BS][s]["surv"]/M[BS][s]["n"] for s in SEEDS]
si = np.asarray(seed_inter)
wi_p = float(stats.wilcoxon(si, zero_method="wilcox", alternative="two-sided").pvalue) if np.any(np.abs(si) > 1e-12) else 1.0
interaction = dict(id="INTERACTION", metric="surv", value=inter, se=se_i, lo=inter - 1.96*se_i, hi=inter + 1.96*se_i, z=z_i, p=p_i,
                   additive_pred_both_real=pv[FR] + pv[TR] - pv[BS], both_real=pv[BR],
                   seed_mean=float(si.mean()), seed_pos=int((si > 1e-12).sum()), seed_neg=int((si < -1e-12).sum()), seed_wilcoxon_p=wi_p,
                   per_seed=seed_inter)
secondary.append(dict(id="INTERACTION", label="interaction (both_real vs additive prediction)", metric="surv", wilcoxon_p=p_i,
                      diff=inter))
for e, hp in zip(secondary, holm([e["wilcoxon_p"] for e in secondary])):
    e["holm_p"] = hp

P = {e["id"]: e for e in primary}
Fp = [P["F1"]["passes"], P["F2"]["passes"]]; Tp = [P["T1"]["passes"], P["T2"]["passes"]]
if all(Fp) and not any(Tp):
    verdict = "FORAGING_ONLY"
elif all(Tp) and not any(Fp):
    verdict = "THREAT_ONLY"
elif all(Fp) and all(Tp):
    verdict = "BOTH_ADDITIVE_OR_SYNERGISTIC"
elif not any(Fp) and not any(Tp):
    verdict = "NULL"
else:
    verdict = "MIXED"

# marginal (averaged) effects, descriptive
marg = dict(
    foraging=0.5 * ((pv[BR] - pv[TR]) + (pv[FR] - pv[BS])),
    threat=0.5 * ((pv[BR] - pv[FR]) + (pv[TR] - pv[BS])),
)

out = dict(verdict=verdict, summary=summary, primary=primary, coprimary_starvation=coprim_starv, coprimary_damage=coprim_dmg,
           secondary=secondary, interaction=interaction, marginal_effects=marg, per_seed=M, seeds=SEEDS)
json.dump(out, open(os.path.join(RES, "dissection_analysis.json"), "w"), indent=1, default=float)

L = []
Pr = L.append
Pr(f"VERDICT: {verdict}")
for arm in ARMS:
    s = summary[arm]
    Pr(f"{arm}: n={s['n']} surv {s['surv']} ({s['surv_rate']:.4f}) dmg {s['dmg']} battery {s['battery']} temp {s['temperature']} "
       f"food {s['food']:.3f} hide {s['hide_w1']:.4f}->{s['hide_w4']:.4f} away {s['away_w1']:.4f}->{s['away_w4']:.4f} "
       f"strike_avoid {s['strike_avoid']:.4f} life {s['life']:.1f} n_both {s['n_both']} blocks {s['blocks']}")
def pl(title, lst, prop=True):
    Pr(title)
    for e in lst:
        if prop:
            Pr(f"  {e['id']} {e['label']} [{e['metric']}]: {e['real_arm']} {e['a_k']}/{e['a_n']} vs {e['scram_arm']} {e['b_k']}/{e['b_n']}; "
               f"RD {100*e['rd']:+.2f} pts [{100*e['rd_lo']:+.2f}, {100*e['rd_hi']:+.2f}]; Fisher p {e['fisher_p']:.4g}; Holm p {e['holm_p']:.4g}; "
               f"seed W/L/T {e['wins']}/{e['losses']}/{e['ties']}; Wilcoxon p {e['wilcoxon_p']:.4g}; sign p {e['sign_p']:.4g}; passes {e['passes']}")
        else:
            Pr(f"  {e['id']} {e['label']} [{e['metric']}]: {e['real_arm']} {e['a_mean']:.4f} vs {e['scram_arm']} {e['b_mean']:.4f}; diff {e['diff']:+.4f}; "
               f"seed W/L/T {e['wins']}/{e['losses']}/{e['ties']}; Wilcoxon p {e['wilcoxon_p']:.4g}; Holm p {e['holm_p']:.4g}")
pl("PRIMARY (overall survival):", primary)
pl("CO-PRIMARY (starvation deaths):", coprim_starv)
pl("CO-PRIMARY (raider damage deaths):", coprim_dmg)
Pr("SECONDARY:")
for e in secondary:
    if e["id"] == "INTERACTION":
        continue
    Pr(f"  {e['id']} {e['label']} [{e['metric']}]: {e['real_arm']} {e['a_mean']:.4f} vs {e['scram_arm']} {e['b_mean']:.4f}; diff {e['diff']:+.4f}; "
       f"seed W/L/T {e['wins']}/{e['losses']}/{e['ties']}; Wilcoxon p {e['wilcoxon_p']:.4g}; Holm p {e['holm_p']:.4g}")
ih = [e for e in secondary if e["id"] == "INTERACTION"][0]["holm_p"]
Pr(f"  INTERACTION survival: I = BR - FR - TR + BS = {100*inter:+.2f} pts [{100*interaction['lo']:+.2f}, {100*interaction['hi']:+.2f}]; z {z_i:.3f}; p {p_i:.4g}; Holm p {ih:.4g}; "
   f"additive prediction for both_real {pv[FR]+pv[TR]-pv[BS]:.4f} vs observed {pv[BR]:.4f}; seed I>0 {interaction['seed_pos']}, I<0 {interaction['seed_neg']}; seed Wilcoxon p {wi_p:.4g}")
Pr(f"Marginal effects (descriptive): foraging {100*marg['foraging']:+.2f} pts; threat {100*marg['threat']:+.2f} pts")
Pr("PER-SEED:")
for s in SEEDS:
    Pr("  " + s + " | " + " | ".join(f"{a}: surv {M[a][s]['surv']}/{M[a][s]['n']} dmg {M[a][s]['dmg']} starv {M[a][s]['battery']} "
        f"hide {M[a][s]['hide_w1']:.3f}->{M[a][s]['hide_w4']:.3f} away {M[a][s]['away_w1']:.3f}->{M[a][s]['away_w4']:.3f} food {M[a][s]['food']:.2f}" for a in ARMS))
open(os.path.join(RES, "dissection_analysis.txt"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
