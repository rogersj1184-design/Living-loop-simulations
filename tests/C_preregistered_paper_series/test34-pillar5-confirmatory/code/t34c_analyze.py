"""Test 34 Whole-Life Pillar 5 v2 CONFIRMATORY analysis (per PLAN.md)."""
import csv, os, json, math
from collections import Counter
import numpy as np
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
ARMS = ["p5_off", "p5_placebo", "p5_on"]
SEEDS = [str(s) for s in range(34401, 34413)]

def rd(p): return list(csv.DictReader(open(p)))
G = rd(os.path.join(RES, "confirmatory_generations.csv"))
C = rd(os.path.join(RES, "confirmatory_creatures.csv"))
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

# ---------- per-seed metrics ----------
def seed_metrics(arm, s):
    c = [r for r in C if r["arm"] == arm and r["seed"] == s]
    g = [r for r in G if r["arm"] == arm and r["seed"] == s]
    n = len(c)
    both = [r for r in c if int(f(r, "w1_alive_start")) and int(f(r, "w4_alive_start"))]
    hid = lambda w: sum(f(r, f"w{w}_hidden") for r in both) / max(sum(f(r, f"w{w}_steps") for r in both), 1)
    awy = lambda w: sum(f(r, f"w{w}_away") for r in both) / max(sum(f(r, f"w{w}_moves") for r in both), 1)
    afs = sum(f(r, "after_first_strike_steps") for r in g)
    tot_act = sum(sum(f(r, "act_" + a) for a in "NESW") + f(r, "act_REST") + f(r, "act_EAT") + f(r, "act_LOOK") for r in g)
    return dict(
        n=n, surv=sum(int(r["alive"]) for r in c), dmg=sum(1 for r in c if r["death"] == "damage"),
        battery=sum(1 for r in c if r["death"] == "battery"),
        hide_w1=hid(1), hide_w4=hid(4), hide_change=hid(4) - hid(1),
        away_w1=awy(1), away_w4=awy(4), away_change=awy(4) - awy(1), n_both=len(both),
        food=sum(f(r, "food_eaten") for r in c) / n,
        strike_avoid=1 - sum(f(r, "near_strike_site_steps") for r in g) / max(afs, 1),
        look=sum(f(r, "act_LOOK") for r in g) / n, look_frac=sum(f(r, "act_LOOK") for r in g) / max(tot_act, 1),
        pushes=sum(f(r, "pushes") for r in g) / n, stacks=sum(f(r, "stack3_by_creature") for r in g) / n,
        strikes=sum(f(r, "strikes") for r in g) / n, life=sum(f(r, "life_steps") for r in c) / n,
        episodes=sum(f(r, "episodes_stored") for r in g) / n, recalls=sum(f(r, "recall_steps") for r in g) / n,
        changed=sum(f(r, "recall_changed_action") for r in g) / n, seq=sum(f(r, "seq_replays") for r in g) / n,
    )

M = {arm: {s: seed_metrics(arm, s) for s in SEEDS} for arm in ARMS}
mean = lambda arm, k: float(np.mean([M[arm][s][k] for s in SEEDS]))

summary = {}
for arm in ARMS:
    c = [r for r in C if r["arm"] == arm]; g = [r for r in G if r["arm"] == arm]
    n = len(c); k = sum(int(r["alive"]) for r in c); dc = Counter(r["death"] for r in c)
    both = [r for r in c if int(f(r, "w1_alive_start")) and int(f(r, "w4_alive_start"))]
    hid = lambda w: sum(f(r, f"w{w}_hidden") for r in both) / max(sum(f(r, f"w{w}_steps") for r in both), 1)
    awy = lambda w: sum(f(r, f"w{w}_away") for r in both) / max(sum(f(r, f"w{w}_moves") for r in both), 1)
    surv_rows = [r for r in c if int(r["alive"]) == 1]
    lo, hi = wilson(k, n)
    blocks = []
    for a_, b_ in ((0, 5), (5, 10), (10, 15), (15, 20), (20, 25)):
        dd = [r for r in c if a_ <= int(r["gen"]) < b_]
        blocks.append(round(sum(int(r["alive"]) for r in dd) / len(dd), 4))
    waves = []
    for w in range(1, 5):
        st = sum(f(r, f"w{w}_alive_start") for r in g)
        waves.append(dict(alive_start=st, unharmed=sum(f(r, f"w{w}_unharmed") for r in g)/max(st,1),
                          strikes=sum(f(r, f"w{w}_strikes") for r in g)/max(st,1),
                          hidden=sum(f(r, f"w{w}_hidden") for r in g)/max(sum(f(r, f"w{w}_steps") for r in g),1),
                          away=sum(f(r, f"w{w}_away") for r in g)/max(sum(f(r, f"w{w}_moves") for r in g),1)))
    summary[arm] = dict(
        n=n, surv=k, surv_rate=k/n, surv_wilson=[lo, hi], dmg=dc.get("damage", 0), battery=dc.get("battery", 0),
        temperature=dc.get("temperature", 0), deaths=dict(dc), n_both=len(both),
        hide_w1=hid(1), hide_w4=hid(4), away_w1=awy(1), away_w4=awy(4),
        food=mean(arm, "food"), strike_avoid=mean(arm, "strike_avoid"), look=mean(arm, "look"), look_frac=mean(arm, "look_frac"),
        pushes=mean(arm, "pushes"), stacks=mean(arm, "stacks"), strikes=mean(arm, "strikes"), life=mean(arm, "life"),
        pickups=sum(f(r, "pickups") for r in g)/n, pick_rock=sum(f(r, "pick_rock") for r in g)/n,
        obj_hits=sum(f(r, "object_hits_on_raiders_by_creature") for r in g)/n,
        episodes=mean(arm, "episodes"), episodes_surv=sum(f(r, "episodes_stored") for r in surv_rows)/max(len(surv_rows),1),
        recalls=mean(arm, "recalls"), changed=mean(arm, "changed"), seq=mean(arm, "seq"),
        blocks=blocks, waves=waves,
    )

# ---------- primary ----------
prim = []
for metric, better, lab in (("surv", "higher", "survival"), ("dmg", "lower", "damage deaths")):
    for comp in ("p5_off", "p5_placebo"):
        ka = sum(M["p5_on"][s][metric] for s in SEEDS); kb = sum(M[comp][s][metric] for s in SEEDS)
        na = sum(M["p5_on"][s]["n"] for s in SEEDS); nb = sum(M[comp][s]["n"] for s in SEEDS)
        p = fisher(ka, na - ka, kb, nb - kb)
        d, lo, hi = rd_ci(ka, na, kb, nb)
        pr = paired([M["p5_on"][s][metric] / M["p5_on"][s]["n"] for s in SEEDS], [M[comp][s][metric] / M[comp][s]["n"] for s in SEEDS], better)
        prim.append(dict(endpoint=lab, comp=comp, on_k=ka, on_n=na, c_k=kb, c_n=nb, fisher_p=p, rd=d, rd_lo=lo, rd_hi=hi, **pr))
for e, h in zip(prim, holm([e["fisher_p"] for e in prim])):
    e["holm_p"] = h

# ---------- secondary ----------
sec = []
for key, name, better in (("hide_change", "S1 cover-hiding change W1->W4", "higher"), ("away_change", "S2 evasion (away-move) change W1->W4", "higher"),
                          ("food", "S3 food eaten per life", "higher"), ("strike_avoid", "S4 past-strike-spot avoidance", "higher"),
                          ("look", "S5 LOOK actions per life", "higher"), ("pushes", "S5 pushes per life", "higher"), ("stacks", "S5 tall stacks per life", "higher")):
    for comp in ("p5_off", "p5_placebo"):
        x = [M["p5_on"][s][key] for s in SEEDS]; y = [M[comp][s][key] for s in SEEDS]
        sec.append(dict(endpoint=name, key=key, comp=comp, on_mean=float(np.mean(x)), c_mean=float(np.mean(y)), **paired(x, y, better)))
hw = holm([e["wilcoxon_p"] for e in sec])
for e, h in zip(sec, hw): e["holm_wilcoxon_p"] = h

# ---------- verdict ----------
P1a = next(e for e in prim if e["endpoint"] == "survival" and e["comp"] == "p5_off")
P1b = next(e for e in prim if e["endpoint"] == "survival" and e["comp"] == "p5_placebo")
pass_a = P1a["holm_p"] < 0.05 and P1a["rd"] > 0
pass_b = P1b["holm_p"] < 0.05 and P1b["rd"] > 0
verdict = "CONFIRMED" if (pass_a and pass_b) else ("PARTIAL" if pass_a else "NULL")

out = dict(verdict=verdict, pass_vs_off=pass_a, pass_vs_placebo=pass_b, summary=summary, primary=prim, secondary=sec, per_seed=M, seeds=SEEDS)
json.dump(out, open(os.path.join(RES, "confirmatory_analysis.json"), "w"), indent=1)

L = []
P = L.append
P(f"VERDICT: {verdict} (P1a pass={pass_a}, P1b pass={pass_b})")
for arm in ARMS:
    s = summary[arm]
    P(f"{arm}: n={s['n']} surv {s['surv']} ({s['surv_rate']:.4f}) dmg {s['dmg']} battery {s['battery']} temp {s['temperature']} food {s['food']:.3f} "
      f"hide {s['hide_w1']:.4f}->{s['hide_w4']:.4f} away {s['away_w1']:.4f}->{s['away_w4']:.4f} strike_avoid {s['strike_avoid']:.4f} "
      f"LOOK/life {s['look']:.2f} ({s['look_frac']:.4f}) pushes {s['pushes']:.2f} stacks {s['stacks']:.2f} strikes {s['strikes']:.2f} life {s['life']:.1f} "
      f"episodes {s['episodes']:.1f} (surv {s['episodes_surv']:.1f}) recalls {s['recalls']:.1f} changed {s['changed']:.2f} seq {s['seq']:.2f} both {s['n_both']} blocks {s['blocks']}")
    for i, w in enumerate(s["waves"]):
        P(f"   wave {i+1}: alive_start {w['alive_start']:.0f} unharmed {w['unharmed']:.3f} strikes {w['strikes']:.3f} hidden {w['hidden']:.3f} away {w['away']:.3f}")
P("PRIMARY:")
for e in prim:
    P(f"  {e['endpoint']} p5_on vs {e['comp']}: {e['on_k']}/{e['on_n']} vs {e['c_k']}/{e['c_n']}; RD {100*e['rd']:+.2f} pts [{100*e['rd_lo']:+.2f}, {100*e['rd_hi']:+.2f}]; Fisher p {e['fisher_p']:.3g}; Holm {e['holm_p']:.3g}; seed wins {e['wins']}/{e['losses']}/{e['ties']} (W/L/T); Wilcoxon p {e['wilcoxon_p']:.4g}; sign p {e['sign_p']:.4g}")
P("SECONDARY:")
for e in sec:
    P(f"  {e['endpoint']} p5_on vs {e['comp']}: {e['on_mean']:.4f} vs {e['c_mean']:.4f}; wins {e['wins']}/{e['losses']}/{e['ties']}; Wilcoxon p {e['wilcoxon_p']:.4g} Holm {e['holm_wilcoxon_p']:.4g}; sign p {e['sign_p']:.4g}")
P("PER-SEED:")
for s in SEEDS:
    P("  " + s + " | " + " | ".join(f"{a}: surv {M[a][s]['surv']}/{M[a][s]['n']} dmg {M[a][s]['dmg']} hide {M[a][s]['hide_w1']:.3f}->{M[a][s]['hide_w4']:.3f} away {M[a][s]['away_w1']:.3f}->{M[a][s]['away_w4']:.3f} food {M[a][s]['food']:.2f}" for a in ARMS))
txt = "\n".join(L)
open(os.path.join(RES, "confirmatory_analysis.txt"), "w").write(txt + "\n")
print(txt)
