"""Analysis for Living Loop Test 37 Pilot v2 / Confirmatory (Global Self-Recall Homing).
Computes Wilson 95% CIs, Holm-Bonferroni corrected 2-sided Fisher exact tests across
the 4 pre-registered primary endpoints (P1a, P1b, P2a, P2b), paired seed win/loss/tie
counts, paired permutation p-values, Central Bounty breakdown, and mechanism telemetry.
"""
import csv, json, math, os, sys
import numpy as np
from scipy.stats import fisher_exact


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1.0 + z * z / n
    ctr = (p + z * z / (2.0 * n)) / den
    hw = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / den
    return (max(0.0, ctr - hw), min(1.0, ctr + hw))


def holm(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    prev = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, max(prev, pvals[idx] * (m - rank)))
        adj[idx] = val
        prev = val
    return adj


def perm_paired(diffs, n_perm=10000, seed=37201):
    diffs = np.asarray(diffs, dtype=float)
    obs = abs(diffs.mean())
    if len(diffs) == 0 or obs == 0:
        return 1.0
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(n_perm, len(diffs)))
    perm_means = np.abs((signs * diffs).mean(axis=1))
    return float((np.sum(perm_means >= obs - 1e-12) + 1) / (n_perm + 1))


def load_rows(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def main(resdir, prefix, min_seed_wins):
    rows = load_rows(os.path.join(resdir, f"{prefix}_creatures.csv"))
    arms = ["p5_on", "p5_foresight_placebo", "p5_foresight"]
    by_arm = {a: [r for r in rows if r["arm"] == a] for a in arms}
    seeds = sorted({int(r["seed"]) for r in rows})
    by_as = {(a, s): [r for r in by_arm[a] if int(r["seed"]) == s] for a in arms for s in seeds}

    out = {"prefix": prefix, "seeds": seeds, "min_seed_wins": min_seed_wins, "total_lives": len(rows), "arms": {}, "per_seed": {}, "primary": {}}

    for a in arms:
        rr = by_arm[a]
        n = len(rr)
        surv = sum(int(r["alive"]) for r in rr)
        slo, shi = wilson(surv, n)
        d_bat = sum(1 for r in rr if r["death"] == "battery")
        blo, bhi = wilson(d_bat, n)
        d_dmg = sum(1 for r in rr if r["death"] == "damage")
        dlo, dhi = wilson(d_dmg, n)
        d_tmp = sum(1 for r in rr if r["death"] in ("temp", "temperature"))
        d_oth = sum(1 for r in rr if int(r["alive"]) == 0 and r["death"] not in ("battery", "damage", "temp", "temperature"))

        life_vals = [float(r["life_steps"]) for r in rr]
        food_vals = [float(r["food_eaten"]) for r in rr]
        bat_vals = [float(r["mean_battery"]) for r in rr]
        warn_vals = [float(r["warn_steps"]) for r in rr]
        scan_vals = [float(r["homing_scans"]) for r in rr]
        hstep_vals = [float(r["homing_steps"]) for r in rr]
        hchg_vals = [float(r["homing_changed"]) for r in rr]
        hstl_vals = [float(r["homing_stale_clears"]) for r in rr]
        epchg_vals = [float(r["ep_changed"]) for r in rr]
        eprec_vals = [float(r["ep_recall_steps"]) for r in rr]

        bv = [r for r in rr if int(r["visited_bounty"]) == 1]
        nb = [r for r in rr if int(r["visited_bounty"]) == 0]
        bv_surv = sum(int(r["alive"]) for r in bv)
        nb_surv = sum(int(r["alive"]) for r in nb)
        kills = sum(int(r["contact_kills"]) for r in rr)

        out["arms"][a] = dict(
            n=n,
            surv_n=surv, surv_pct=round(100.0 * surv / n, 2),
            surv_ci=[round(100.0 * slo, 2), round(100.0 * shi, 2)],
            bat_death_n=d_bat, bat_death_pct=round(100.0 * d_bat / n, 2),
            bat_death_ci=[round(100.0 * blo, 2), round(100.0 * bhi, 2)],
            dmg_death_n=d_dmg, dmg_death_pct=round(100.0 * d_dmg / n, 2),
            dmg_death_ci=[round(100.0 * dlo, 2), round(100.0 * dhi, 2)],
            temp_death_n=d_tmp, other_death_n=d_oth,
            mean_life=round(float(np.mean(life_vals)), 2),
            sd_life=round(float(np.std(life_vals)), 2),
            food_per_life=round(float(np.mean(food_vals)), 3),
            mean_battery=round(float(np.mean(bat_vals)), 4),
            bounty_vis_n=len(bv), bounty_vis_pct=round(100.0 * len(bv) / n, 2),
            bounty_surv_pct=round(100.0 * bv_surv / max(1, len(bv)), 2),
            nonbounty_surv_pct=round(100.0 * nb_surv / max(1, len(nb)), 2),
            contact_kills=kills,
            warn_steps_mean=round(float(np.mean(warn_vals)), 2),
            warn_frac_of_life=round(100.0 * sum(warn_vals) / max(1.0, sum(life_vals)), 2),
            homing_scans_mean=round(float(np.mean(scan_vals)), 2),
            homing_steps_mean=round(float(np.mean(hstep_vals)), 2),
            homing_changed_mean=round(float(np.mean(hchg_vals)), 2),
            homing_stale_clears_mean=round(float(np.mean(hstl_vals)), 2),
            ep_recall_mean=round(float(np.mean(eprec_vals)), 2),
            ep_changed_mean=round(float(np.mean(epchg_vals)), 2),
        )

    for s in seeds:
        out["per_seed"][str(s)] = {}
        for a in arms:
            sr = by_as[(a, s)]
            sn = len(sr)
            ss = sum(int(r["alive"]) for r in sr)
            sb = sum(1 for r in sr if r["death"] == "battery")
            sd = sum(1 for r in sr if r["death"] == "damage")
            out["per_seed"][str(s)][a] = dict(
                n=sn,
                surv_pct=round(100.0 * ss / sn, 2),
                bat_death_pct=round(100.0 * sb / sn, 2),
                dmg_death_pct=round(100.0 * sd / sn, 2),
                mean_life=round(float(np.mean([float(r["life_steps"]) for r in sr])), 2),
                food_per_life=round(float(np.mean([float(r["food_eaten"]) for r in sr])), 3),
                warn_steps=round(float(np.mean([float(r["warn_steps"]) for r in sr])), 2),
                homing_steps=round(float(np.mean([float(r["homing_steps"]) for r in sr])), 2),
                homing_changed=round(float(np.mean([float(r["homing_changed"]) for r in sr])), 2),
                stale_clears=round(float(np.mean([float(r["homing_stale_clears"]) for r in sr])), 2),
            )

    specs = [
        ("P1a_bat_vs_p5_on", "bat", "p5_foresight", "p5_on", "less"),
        ("P1b_bat_vs_placebo", "bat", "p5_foresight", "p5_foresight_placebo", "less"),
        ("P2a_surv_vs_p5_on", "surv", "p5_foresight", "p5_on", "greater"),
        ("P2b_surv_vs_placebo", "surv", "p5_foresight", "p5_foresight_placebo", "greater"),
    ]
    raw_ps = []
    recs = []
    for name, metric, a1, a2, want in specs:
        k1 = out["arms"][a1]["bat_death_n"] if metric == "bat" else out["arms"][a1]["surv_n"]
        n1 = out["arms"][a1]["n"]
        k2 = out["arms"][a2]["bat_death_n"] if metric == "bat" else out["arms"][a2]["surv_n"]
        n2 = out["arms"][a2]["n"]
        _, pval = fisher_exact([[k1, n1 - k1], [k2, n2 - k2]], alternative="two-sided")
        diff_pp = 100.0 * (k1 / n1 - k2 / n2)
        dir_ok = (diff_pp < 0) if want == "less" else (diff_pp > 0)
        wins = losses = ties = 0
        sdiffs = []
        for s in seeds:
            v1 = out["per_seed"][str(s)][a1]["bat_death_pct" if metric == "bat" else "surv_pct"]
            v2 = out["per_seed"][str(s)][a2]["bat_death_pct" if metric == "bat" else "surv_pct"]
            sdiffs.append(v1 - v2)
            if want == "less":
                if v1 < v2: wins += 1
                elif v1 > v2: losses += 1
                else: ties += 1
            else:
                if v1 > v2: wins += 1
                elif v1 < v2: losses += 1
                else: ties += 1
        p_perm = perm_paired(sdiffs)
        raw_ps.append(float(pval))
        recs.append(dict(
            name=name, metric=metric, arm1=a1, arm2=a2, want=want,
            rate1_pct=round(100.0 * k1 / n1, 2),
            rate2_pct=round(100.0 * k2 / n2, 2),
            diff_pp=round(diff_pp, 2),
            dir_ok=dir_ok,
            fisher_p=float(pval),
            perm_p=round(p_perm, 4),
            seed_wlt=f"{wins}/{losses}/{ties}",
            seed_wins=wins,
        ))
    adj_ps = holm(raw_ps)
    passed_count = 0
    for rec, hp in zip(recs, adj_ps):
        rec["holm_p"] = float(hp)
        rec["passed"] = bool(rec["dir_ok"] and hp < 0.05 and rec["seed_wins"] >= min_seed_wins)
        if rec["passed"]:
            passed_count += 1
        out["primary"][rec["name"]] = rec

    if passed_count == 4:
        out["verdict"] = "PASS"
    elif passed_count >= 1:
        out["verdict"] = "MIXED"
    else:
        out["verdict"] = "FAIL / NULL"
    out["passed_primary_count"] = passed_count

    with open(os.path.join(resdir, f"{prefix}_analysis.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
