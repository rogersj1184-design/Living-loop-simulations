"""Analysis for the new-brains replications. Fisher exact (two-sided), Holm within each pre-registered family,
Wilson 95% CIs, Newcombe risk-difference CIs, Mann-Whitney U for secondary continuous outcomes."""
import csv, json
import numpy as np
from collections import defaultdict
from scipy.stats import fisher_exact, mannwhitneyu, norm
from statsmodels_free import wilson, holm
from world_cfg import CFG

TEST = CFG["test"]
rows = list(csv.DictReader(open("../data/raw_trials.csv")))
for r in rows:
    for k in ("survived", "thriving", "life_steps", "builds", "deposits", "withdrawals", "invest_acts", "individual", "seed"):
        r[k] = int(r[k])
    for k in ("comfort_frac", "mean_banked", "frac_life_on_shelter", "mean_battery", "energy_deposited", "energy_withdrawn"):
        r[k] = float(r[k])

def sel(b, cond, world=None):
    return [r for r in rows if r["brain"] == b and r["cond"] == cond and (world is None or r["world"] == world)]

def cnt(rs, key):
    return sum(r[key] for r in rs), len(rs)

def fisher(a, b, key):
    ka, na = cnt(a, key); kb, nb = cnt(b, key)
    return float(fisher_exact([[ka, na - ka], [kb, nb - kb]])[1])

def newcombe(k1, n1, k2, n2):
    l1, u1 = wilson(k1, n1); l2, u2 = wilson(k2, n2)
    p1, p2 = k1 / n1, k2 / n2; d = p1 - p2
    lo = d - np.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2); hi = d + np.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return d, lo, hi

def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{100*k/n:.1f}% ({k}/{n}) [{100*lo:.1f}-{100*hi:.1f}]"

def mwu(a, b, key):
    x = [r[key] for r in a]; y = [r[key] for r in b]
    try:
        return float(mannwhitneyu(x, y, alternative="two-sided")[1])
    except ValueError:
        return 1.0

def fp(p):
    return f"{p:.3g}" if p >= 1e-4 else f"{p:.1e}"

lines = []; stats = {}

def holm_family(tests):
    adj = holm([t["p"] for t in tests])
    for t, a in zip(tests, adj):
        t["holm"] = float(a)
    return tests

def verdict(orig_sig, orig_dir, new_sig, new_dir):
    # orig_dir/new_dir: -1 ablation worse than FULL, +1 ablation better, 0 n.s.
    if orig_sig and new_sig:
        return "replicated" if orig_dir == new_dir else "not replicated (opposite direction)"
    if orig_sig and not new_sig:
        return "not replicated"
    if (not orig_sig) and new_sig:
        return "NEW: significant"
    return "replicated (both n.s.)"

if TEST in ("t21", "t22", "t23"):
    # Original results (from each original README / results table): comparison -> (orig significant?, direction of ablation vs FULL)
    if TEST == "t21":
        six = ["NO_SELF", "NO_PREDICT", "NO_FEEL", "NO_DAMAGE_SENSE", "NO_REPLAY", "NO_REPAIR"]
        prim_conds = six + ["FULL_NOBUILD"]
        orig = {(c, m): (False, 0) for c in prim_conds for m in ("survived", "thriving")}
        ref = ["OPEN", "NO_MEMORY", "NO_ENERGY_SENSE", "NO_BODY_SENSE"]
        label = {"NO_PREDICT": "prediction unused"}
    elif TEST == "t22":
        prim_conds = ["NO_PREDICT", "NO_SELF", "NO_FEEL", "NO_DAMAGE_SENSE", "FULL_NOBUILD"]
        orig = {(c, m): (False, 0) for c in prim_conds for m in ("survived", "thriving")}
        ref = ["OPEN", "NO_MEMORY", "NO_ENERGY_SENSE"]
        label = {"NO_PREDICT": "planner off (prediction unused)"}
    else:
        prim_conds = ["NO_PREDICT", "NO_SELF", "NO_FEEL", "NO_DAMAGE_SENSE", "FULL_NOBUILD", "NO_AMBITION"]
        orig = {(c, m): (False, 0) for c in prim_conds for m in ("survived", "thriving")}
        ref = ["OPEN", "NO_MEMORY", "NO_ENERGY_SENSE"]
        label = {"NO_PREDICT": "planner off (prediction unused)"}
    conds = []
    for r in rows:
        if r["cond"] not in conds: conds.append(r["cond"])
    for b in "AB":
        lines.append(f"\n===== Brain {b} =====")
        lines.append("condition | survival | thriving | mean comfort | builds/life | deposits | withdrawals | % life on shelter | mean banked")
        stats[b] = {"conditions": {}}
        for c in conds:
            rs = sel(b, c)
            ks, n = cnt(rs, "survived"); kt, _ = cnt(rs, "thriving")
            d = dict(n=n, surv=ks, thr=kt, comfort=float(np.mean([r["comfort_frac"] for r in rs])),
                     builds=float(np.mean([r["builds"] for r in rs])), deposits=float(np.mean([r["deposits"] for r in rs])),
                     withdrawals=float(np.mean([r["withdrawals"] for r in rs])),
                     on_shelter=float(np.mean([r["frac_life_on_shelter"] for r in rs])),
                     banked=float(np.mean([r["mean_banked"] for r in rs])),
                     life=float(np.mean([r["life_steps"] for r in rs])),
                     by_individual={str(k): cnt([r for r in rs if r["individual"] == k], "survived")[0] for k in (1, 2, 3)})
            stats[b]["conditions"][c] = d
            lines.append(f"{c} ({label.get(c, c)}) | {pct(ks, n)} | {pct(kt, n)} | {d['comfort']:.3f} | {d['builds']:.1f} | {d['deposits']:.1f} | {d['withdrawals']:.1f} | {100*d['on_shelter']:.1f}% | {d['banked']:.2f}   [surv by individual {d['by_individual']}]")
        F = sel(b, "FULL")
        prim = []
        for c in prim_conds:
            for m in ("survived", "thriving"):
                prim.append(dict(cond=c, measure=m, p=fisher(F, sel(b, c), m)))
        holm_family(prim)
        lines.append(f"PRIMARY family (Holm over {len(prim)}): FULL vs ...")
        kf, nf = cnt(F, "survived")
        for t in prim:
            c = t["cond"]; m = t["measure"]
            kc, nc = cnt(sel(b, c), m); kfm, _ = cnt(F, m)
            dd = kc / nc - kfm / nf   # ablation minus FULL
            t["ablation_minus_full_pts"] = 100 * dd
            osig, odir = orig[(c, m)]
            nsig = t["holm"] < 0.05
            t["verdict"] = verdict(osig, odir, nsig, int(np.sign(dd)) if nsig else 0)
            lines.append(f"  {c} {m}: ablation-FULL = {100*dd:+.1f} pts, raw p={fp(t['p'])}, Holm p={fp(t['holm'])} -> {t['verdict']}")
        stats[b]["primary"] = prim
        sec = []
        for c in prim_conds:
            sec.append(dict(cond=c, measure="comfort_frac MWU", p=mwu(F, sel(b, c), "comfort_frac")))
        if TEST == "t21":
            for c in six:
                sec.append(dict(cond=c, measure="builds MWU", p=mwu(F, sel(b, c), "builds")))
        else:
            for c in ("NO_PREDICT", "NO_SELF"):
                sec.append(dict(cond=c, measure="invest_acts MWU", p=mwu(F, sel(b, c), "invest_acts")))
                sec.append(dict(cond=c, measure="mean_banked MWU", p=mwu(F, sel(b, c), "mean_banked")))
        holm_family(sec)
        lines.append(f"SECONDARY family (Holm over {len(sec)}):")
        for t in sec:
            lines.append(f"  {t['cond']} {t['measure']}: raw p={fp(t['p'])}, Holm p={fp(t['holm'])}")
        stats[b]["secondary"] = sec
        rf = []
        for c in ref:
            rf.append(dict(cond=c, measure="survived", p=fisher(F, sel(b, c), "survived")))
        holm_family(rf)
        lines.append(f"REFERENCE essentials (Holm over {len(rf)}), survival:")
        for t in rf:
            kc, nc = cnt(sel(b, t["cond"]), "survived")
            lines.append(f"  {t['cond']}: {pct(kc, nc)} vs FULL {pct(kf, nf)}, raw p={fp(t['p'])}, Holm p={fp(t['holm'])}")
        stats[b]["reference"] = rf
        fb = stats[b]["conditions"]["FULL"]
        lines.append(f"Building used? FULL median builds = {np.median([r['builds'] for r in F]):.0f}, mean % life on shelter = {100*fb['on_shelter']:.1f}%")

if TEST == "t25":
    worlds = ["easy", "hard", "hard_severe", "hard_nobody", "hard_nolag", "hard_noseason"]
    orig25 = {"hard": (True, -1)}
    for b in "AB":
        lines.append(f"\n===== Brain {b} =====")
        lines.append("world | FULL survival | NO_SELF survival | diff FULL-NO_SELF (Newcombe 95% CI) | Fisher p | FULL thriving | NO_SELF thriving | FULL life | NO_SELF life")
        stats[b] = {"worlds": {}}
        sec = []
        for w in worlds:
            F = sel(b, "FULL", w); N = sel(b, "NO_SELF", w)
            kf, nf = cnt(F, "survived"); kn, nn = cnt(N, "survived")
            p = fisher(F, N, "survived")
            d, lo, hi = newcombe(kf, nf, kn, nn)
            tf, _ = cnt(F, "thriving"); tn, _ = cnt(N, "thriving")
            byind = {str(k): [cnt([r for r in F if r["individual"] == k], "survived")[0], cnt([r for r in N if r["individual"] == k], "survived")[0]] for k in (1, 2, 3)}
            stats[b]["worlds"][w] = dict(full=kf, noself=kn, n=nf, p=p, diff=d, ci=[lo, hi], thr_full=tf, thr_noself=tn, by_individual_full_noself=byind,
                                        life_full=float(np.mean([r["life_steps"] for r in F])), life_noself=float(np.mean([r["life_steps"] for r in N])),
                                        comfort_full=float(np.mean([r["comfort_frac"] for r in F])), comfort_noself=float(np.mean([r["comfort_frac"] for r in N])),
                                        banked_full=float(np.mean([r["mean_banked"] for r in F])), banked_noself=float(np.mean([r["mean_banked"] for r in N])))
            lines.append(f"{w} | {pct(kf, nf)} | {pct(kn, nn)} | {100*d:+.1f} pts [{100*lo:+.1f}, {100*hi:+.1f}] | {fp(p)} | {pct(tf, nf)} | {pct(tn, nn)} | {stats[b]['worlds'][w]['life_full']:.0f} | {stats[b]['worlds'][w]['life_noself']:.0f}  [per individual FULL/NO_SELF survivors: {byind}]")
            if w != "hard":
                sec.append(dict(world=w, p=p))
        H = stats[b]["worlds"]["hard"]
        conf = H["p"] < 0.05 and H["full"] > H["noself"]
        rev = H["p"] < 0.05 and H["full"] < H["noself"]
        lines.append(f"PRIMARY (hard world, FULL vs NO_SELF survival, single test alpha 0.05): p={fp(H['p'])} -> " +
                     ("CONFIRMED (FULL higher, as original)" if conf else ("REVERSAL (NO_SELF higher)" if rev else "NOT CONFIRMED")))
        stats[b]["primary_confirmed"] = bool(conf)
        holm_family(sec)
        lines.append("SECONDARY worlds (Holm over 5):")
        for t in sec:
            lines.append(f"  {t['world']}: raw p={fp(t['p'])}, Holm p={fp(t['holm'])}")
        stats[b]["secondary"] = sec
        # interaction logistic: easy + hard
        data = [r for r in rows if r["brain"] == b and r["world"] in ("easy", "hard")]
        y = np.array([r["survived"] for r in data], float)
        son = np.array([1.0 if r["cond"] == "FULL" else 0.0 for r in data])
        hard = np.array([1.0 if r["world"] == "hard" else 0.0 for r in data])
        X = np.column_stack([np.ones(len(y)), son, hard, son * hard])
        beta = np.zeros(X.shape[1])
        for _ in range(100):   # Newton-Raphson (IRLS) logistic regression
            mu = 1 / (1 + np.exp(-X @ beta)); W = mu * (1 - mu)
            Hm = X.T @ (X * W[:, None]); step = np.linalg.solve(Hm, X.T @ (y - mu)); beta += step
            if np.abs(step).max() < 1e-10: break
        cov = np.linalg.inv(Hm)
        coef = float(beta[3]); z = float(beta[3] / np.sqrt(cov[3, 3])); pv = float(2 * norm.sf(abs(z)))
        E = stats[b]["worlds"]["easy"]
        did = H["diff"] - E["diff"]
        se = np.sqrt(sum(v * (1 - v) / n for v, n in ((H["full"] / H["n"], H["n"]), (H["noself"] / H["n"], H["n"]), (E["full"] / E["n"], E["n"]), (E["noself"] / E["n"], E["n"]))))
        lines.append(f"INTERACTION self_on x hard (logistic Wald, easy+hard): coef={coef:.3f}, z={z:.2f}, p={fp(pv)}; difference-in-differences {100*did:+.1f} pts, 95% CI [{100*(did-1.96*se):+.1f}, {100*(did+1.96*se):+.1f}]")
        stats[b]["interaction"] = dict(coef=coef, z=z, p=pv, did=did, did_ci=[did - 1.96 * se, did + 1.96 * se])
        # descriptives in hard
        F = sel(b, "FULL", "hard"); N = sel(b, "NO_SELF", "hard")
        lines.append("Descriptive secondaries in hard (uncorrected): " + "; ".join(
            f"{k}: FULL {np.mean([r[k] for r in F]):.3f} vs NO_SELF {np.mean([r[k] for r in N]):.3f}, MWU p={fp(mwu(F, N, k))}"
            for k in ("comfort_frac", "mean_banked", "frac_life_on_shelter", "invest_acts", "life_steps", "withdrawals")))
        lines.append(f"  thriving hard: Fisher p={fp(fisher(F, N, 'thriving'))}")

txt = "\n".join(lines)
open("../results/results_table.txt", "w").write(txt + "\n")
json.dump(stats, open(f"../results/stats_{TEST}_new_brains.json", "w"), indent=1, default=float)
print(txt)
