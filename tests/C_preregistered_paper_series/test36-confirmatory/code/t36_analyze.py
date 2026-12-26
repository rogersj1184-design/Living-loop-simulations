"""Analysis for Living Loop Confirmatory Test 36 (CONFIRMATORY).
Multi-Village First Contact + Central Bounty Oasis + Neutral Heritable Village Tag.
Computes Wilson 95% CIs, 2-sided Fisher exact tests with Holm-Bonferroni correction,
paired seed-level permutation/Wilcoxon tests, central-bounty metrics, first-contact
(outsider vs villager & high-tag vs low-tag) metrics, village mixing, and Pillar 5 balance.
"""
import csv, json, math, os, sys
import numpy as np
from scipy.stats import fisher_exact, mannwhitneyu, wilcoxon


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


def perm_paired(diffs, n_perm=10000, seed=36001):
    diffs = np.asarray(diffs, dtype=float)
    obs = abs(diffs.mean())
    if len(diffs) == 0 or obs == 0:
        return 1.0
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(n_perm, len(diffs)))
    perm_means = np.abs((signs * diffs).mean(axis=1))
    return float((np.sum(perm_means >= obs - 1e-12) + 1) / (n_perm + 1))


def safe_wilcoxon(x, y):
    d = np.asarray(x, float) - np.asarray(y, float)
    if np.all(np.abs(d) < 1e-12):
        return 1.0
    try:
        return float(wilcoxon(d, zero_method="wilcox", alternative="two-sided").pvalue)
    except Exception:
        return 1.0


def load_rows(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def prop_diff_ci(k1, n1, k2, n2, z=1.959963984540054):
    p1 = k1 / max(1, n1)
    p2 = k2 / max(1, n2)
    diff = p1 - p2
    se = math.sqrt(p1 * (1 - p1) / max(1, n1) + p2 * (1 - p2) / max(1, n2))
    return diff, diff - z * se, diff + z * se


def main(resdir):
    rows = load_rows(os.path.join(resdir, "confirmatory_creatures.csv"))
    arms = ["p5_off", "p5_placebo", "p5_on"]
    by_arm = {a: [r for r in rows if r["arm"] == a] for a in arms}
    seeds = sorted({int(r["seed"]) for r in rows})
    by_arm_seed = {(a, s): [r for r in by_arm[a] if int(r["seed"]) == s] for a in arms for s in seeds}

    out = {"seeds": seeds, "n_per_arm": {a: len(by_arm[a]) for a in arms}, "arms": {}}

    for a in arms:
        rr = by_arm[a]
        n = len(rr)
        surv = sum(int(r["alive"]) for r in rr)
        wlo, whi = wilson(surv, n)
        d_bat = sum(1 for r in rr if r["death"] == "battery")
        d_dmg = sum(1 for r in rr if r["death"] == "damage")
        d_tmp = sum(1 for r in rr if r["death"] in ("temp", "temperature"))
        d_oth = sum(1 for r in rr if int(r["alive"]) == 0 and r["death"] not in ("battery", "damage", "temp", "temperature"))

        # Central bounty metrics
        bv = [r for r in rr if int(r["visited_bounty"]) == 1]
        nb = [r for r in rr if int(r["visited_bounty"]) == 0]
        bv_surv = sum(int(r["alive"]) for r in bv)
        nb_surv = sum(int(r["alive"]) for r in nb)
        _, bv_p = fisher_exact([[bv_surv, len(bv) - bv_surv], [nb_surv, len(nb) - nb_surv]]) if bv and nb else (1.0, 1.0)
        bfood = sum(int(r["bounty_food_eaten"]) for r in rr)
        hfood = sum(int(r["home_food_eaten"]) for r in rr)
        wfood = sum(int(r["wild_food_eaten"]) for r in rr)
        ofood = sum(int(r["other_village_food_eaten"]) for r in rr)
        tfood = max(1, bfood + hfood + wfood + ofood)
        first_bt = [int(r["first_bounty_t"]) for r in bv if int(r["first_bounty_t"]) >= 0]

        # First-contact metrics: by birth_village (villager vs outsider)
        sv = sum(int(r["sight_villager_steps"]) for r in rr)
        so = sum(int(r["sight_outsider_steps"]) for r in rr)
        mv_v = sum(int(r["moves_vis_villager"]) for r in rr)
        aw_v = sum(int(r["away_vis_villager"]) for r in rr)
        tw_v = sum(int(r["toward_vis_villager"]) for r in rr)
        mv_o = sum(int(r["moves_vis_outsider"]) for r in rr)
        aw_o = sum(int(r["away_vis_outsider"]) for r in rr)
        tw_o = sum(int(r["toward_vis_outsider"]) for r in rr)
        _, away_vo_p = fisher_exact([[aw_o, mv_o - aw_o], [aw_v, mv_v - aw_v]]) if (mv_o and mv_v) else (1.0, 1.0)

        ci_v = sum(int(r["contacts_init_villager"]) for r in rr)
        ci_o = sum(int(r["contacts_init_outsider"]) for r in rr)
        kl_v = sum(int(r["kills_villager"]) for r in rr)
        kl_o = sum(int(r["kills_outsider"]) for r in rr)
        # Contact rate per 100 sight-steps (normalizes for exposure!)
        ci_v_per100 = 100.0 * ci_v / max(1, sv)
        ci_o_per100 = 100.0 * ci_o / max(1, so)
        kl_v_per100c = 100.0 * kl_v / max(1, ci_v)
        kl_o_per100c = 100.0 * kl_o / max(1, ci_o)
        b_ci = sum(int(r["bounty_contacts_init"]) for r in rr)
        b_ci_o = sum(int(r["bounty_contacts_init_outsider"]) for r in rr)

        # First-contact metrics: by neutral tag_diff (<0.25 vs >=0.25)
        mv_lt = sum(int(r["moves_vis_lowtag"]) for r in rr)
        aw_lt = sum(int(r["away_vis_lowtag"]) for r in rr)
        mv_ht = sum(int(r["moves_vis_hightag"]) for r in rr)
        aw_ht = sum(int(r["away_vis_hightag"]) for r in rr)
        _, away_tag_p = fisher_exact([[aw_ht, mv_ht - aw_ht], [aw_lt, mv_lt - aw_lt]]) if (mv_ht and mv_lt) else (1.0, 1.0)
        ci_lt = sum(int(r["contacts_init_lowtag"]) for r in rr)
        ci_ht = sum(int(r["contacts_init_hightag"]) for r in rr)
        kl_lt = sum(int(r["kills_lowtag"]) for r in rr)
        kl_ht = sum(int(r["kills_hightag"]) for r in rr)

        # Village mixing & territoriality
        mix = sum(int(r["mixed_lineage"]) for r in rr)
        stay_home_end = sum(1 for r in rr if int(r["end_village"]) == int(r["birth_village"]))
        ovis = sum(int(r["visited_other_village"]) for r in rr)
        # Tag divergence across villages in final generation (gen == max_gen)
        max_gen = max(int(r["gen"]) for r in rr)
        gen0_rows = [r for r in rr if int(r["gen"]) == 0]
        gen_last_rows = [r for r in rr if int(r["gen"]) == max_gen]
        def _within_between_tag(sub):
            # mean pairwise tag_diff within same birth_village vs between different birth_villages (per seed)
            w_diffs, b_diffs = [], []
            for s in seeds:
                sr = [r for r in sub if int(r["seed"]) == s]
                if len(sr) < 2:
                    continue
                tags = np.array([[float(r["tag_x"]), float(r["tag_y"])] for r in sr])
                vs = np.array([int(r["birth_village"]) for r in sr])
                dots = np.clip(tags @ tags.T, -1.0, 1.0)
                td = 0.5 * (1.0 - dots)
                iu = np.triu_indices(len(sr), k=1)
                same = vs[iu[0]] == vs[iu[1]]
                if np.any(same): w_diffs.append(float(td[iu][same].mean()))
                if np.any(~same): b_diffs.append(float(td[iu][~same].mean()))
            return (float(np.mean(w_diffs)) if w_diffs else 0.0, float(np.mean(b_diffs)) if b_diffs else 0.0)
        tag_w0, tag_b0 = _within_between_tag(gen0_rows)
        tag_wL, tag_bL = _within_between_tag(gen_last_rows)

        # Pillar 5 balance
        ep_s = float(np.mean([int(r["ep_stored_social"]) for r in rr]))
        ep_f = float(np.mean([int(r["ep_stored_forage"]) for r in rr]))
        rc_s = float(np.mean([int(r["ep_recall_social"]) for r in rr]))
        rc_f = float(np.mean([int(r["ep_recall_forage"]) for r in rr]))
        chg = float(np.mean([int(r["ep_changed"]) for r in rr]))
        seq_r = float(np.mean([int(r["ep_seq_replays"]) for r in rr]))

        # Spacing & contacts
        surv_rows = [r for r in rr if int(r["alive"]) == 1]
        dead_rows = [r for r in rr if int(r["alive"]) == 0]
        nn_surv = float(np.mean([float(r["nn_dist_mean"]) for r in surv_rows])) if surv_rows else float("nan")
        nn_dead = float(np.mean([float(r["nn_dist_mean"]) for r in dead_rows])) if dead_rows else float("nan")

        out["arms"][a] = dict(
            n=n, surv=surv, surv_pct=round(100.0 * surv / n, 2),
            wilson_95=[round(100.0 * wlo, 2), round(100.0 * whi, 2)],
            life_mean=round(float(np.mean([int(r["life_steps"]) for r in rr])), 2),
            d_battery=d_bat, d_battery_pct=round(100.0 * d_bat / n, 2),
            d_damage=d_dmg, d_damage_pct=round(100.0 * d_dmg / n, 2),
            d_temp=d_tmp, d_temp_pct=round(100.0 * d_tmp / n, 2),
            d_other=d_oth,
            adj_frac=round(float(np.mean([float(r["adj_frac"]) for r in rr])), 4),
            nn_mean=round(float(np.mean([float(r["nn_dist_mean"]) for r in rr])), 3),
            nn_surv=round(nn_surv, 3), nn_dead=round(nn_dead, 3),
            food_eaten_mean=round(float(np.mean([int(r["food_eaten"]) for r in rr])), 2),
            food_contests_total=sum(int(r["food_contests"]) for r in rr),
            contacts_init_total=sum(int(r["contacts_initiated"]) for r in rr),
            contact_kills_total=sum(int(r["contact_kills"]) for r in rr),
            # Bounty
            bounty_visitors=len(bv), bounty_vis_pct=round(100.0 * len(bv) / n, 2),
            bounty_surv_pct=round(100.0 * bv_surv / max(1, len(bv)), 2),
            nonbounty_surv_pct=round(100.0 * nb_surv / max(1, len(nb)), 2),
            bounty_surv_fisher_p=float(bv_p),
            first_bounty_t_mean=round(float(np.mean(first_bt)), 1) if first_bt else -1.0,
            bounty_food_pct=round(100.0 * bfood / tfood, 2),
            home_food_pct=round(100.0 * hfood / tfood, 2),
            wild_food_pct=round(100.0 * wfood / tfood, 2),
            other_village_food_pct=round(100.0 * ofood / tfood, 2),
            # First contact (birth_village)
            sight_villager_steps=sv, sight_outsider_steps=so,
            sight_outsider_pct=round(100.0 * so / max(1, sv + so), 2),
            away_villager_pct=round(100.0 * aw_v / max(1, mv_v), 2),
            away_outsider_pct=round(100.0 * aw_o / max(1, mv_o), 2),
            toward_villager_pct=round(100.0 * tw_v / max(1, mv_v), 2),
            toward_outsider_pct=round(100.0 * tw_o / max(1, mv_o), 2),
            away_vo_fisher_p=float(away_vo_p),
            contacts_init_villager=ci_v, contacts_init_outsider=ci_o,
            ci_villager_per100_sight=round(ci_v_per100, 2),
            ci_outsider_per100_sight=round(ci_o_per100, 2),
            kills_villager=kl_v, kills_outsider=kl_o,
            kills_villager_per100c=round(kl_v_per100c, 3),
            kills_outsider_per100c=round(kl_o_per100c, 3),
            bounty_contacts_init=b_ci, bounty_contacts_init_outsider=b_ci_o,
            bounty_contacts_outsider_pct=round(100.0 * b_ci_o / max(1, b_ci), 2),
            # First contact (tag_diff)
            away_lowtag_pct=round(100.0 * aw_lt / max(1, mv_lt), 2),
            away_hightag_pct=round(100.0 * aw_ht / max(1, mv_ht), 2),
            away_tag_fisher_p=float(away_tag_p),
            contacts_init_lowtag=ci_lt, contacts_init_hightag=ci_ht,
            kills_lowtag=kl_lt, kills_hightag=kl_ht,
            # Village mixing & tag structure
            mixed_lineage_pct=round(100.0 * mix / n, 2),
            end_in_home_village_pct=round(100.0 * stay_home_end / n, 2),
            visited_other_village_pct=round(100.0 * ovis / n, 2),
            tag_within_gen0=round(tag_w0, 4), tag_between_gen0=round(tag_b0, 4),
            tag_within_genLast=round(tag_wL, 4), tag_between_genLast=round(tag_bL, 4),
            # Pillar 5
            ep_stored_social=round(ep_s, 2), ep_stored_forage=round(ep_f, 2),
            ep_forage_share_pct=round(100.0 * ep_f / max(1e-9, ep_s + ep_f), 2),
            ep_recall_social=round(rc_s, 2), ep_recall_forage=round(rc_f, 2),
            rc_forage_share_pct=round(100.0 * rc_f / max(1e-9, rc_s + rc_f), 2),
            ep_changed_mean=round(chg, 2), ep_seq_replays_mean=round(seq_r, 2),
        )

    # Primary comparisons (4 tests, Holm-Bonferroni corrected):
    # P1a: survival p5_on vs p5_off
    # P1b: survival p5_on vs p5_placebo
    # P2a: damage death p5_on vs p5_off
    # P2b: damage death p5_on vs p5_placebo
    def _cmp(a1, a2, key_fn, higher_is_better=True):
        r1, r2 = by_arm[a1], by_arm[a2]
        k1 = sum(key_fn(r) for r in r1); n1 = len(r1)
        k2 = sum(key_fn(r) for r in r2); n2 = len(r2)
        diff, lo, hi = prop_diff_ci(k1, n1, k2, n2)
        _, fp = fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])
        s1 = [sum(key_fn(r) for r in by_arm_seed[(a1, s)]) / len(by_arm_seed[(a1, s)]) for s in seeds]
        s2 = [sum(key_fn(r) for r in by_arm_seed[(a2, s)]) / len(by_arm_seed[(a2, s)]) for s in seeds]
        diffs = [x - y for x, y in zip(s1, s2)]
        if higher_is_better:
            wins = sum(1 for d in diffs if d > 1e-12)
            losses = sum(1 for d in diffs if d < -1e-12)
        else:
            wins = sum(1 for d in diffs if d < -1e-12)
            losses = sum(1 for d in diffs if d > 1e-12)
        ties = len(diffs) - wins - losses
        return dict(
            a1=a1, a2=a2, k1=k1, n1=n1, k2=k2, n2=n2,
            diff_pts=round(100.0 * diff, 2),
            ci95_pts=[round(100.0 * lo, 2), round(100.0 * hi, 2)],
            fisher_p=float(fp),
            seed_wlt=[wins, losses, ties],
            seed_perm_p=round(perm_paired(diffs), 5),
            seed_wilcoxon_p=round(safe_wilcoxon(s1, s2), 5),
            per_seed_diffs_pts=[round(100.0 * d, 2) for d in diffs],
        )

    c_p1a = _cmp("p5_on", "p5_off", lambda r: int(r["alive"]), True)
    c_p1b = _cmp("p5_on", "p5_placebo", lambda r: int(r["alive"]), True)
    c_p2a = _cmp("p5_on", "p5_off", lambda r: 1 if r["death"] == "damage" else 0, False)
    c_p2b = _cmp("p5_on", "p5_placebo", lambda r: 1 if r["death"] == "damage" else 0, False)
    raw_ps = [c_p1a["fisher_p"], c_p1b["fisher_p"], c_p2a["fisher_p"], c_p2b["fisher_p"]]
    holm_ps = holm(raw_ps)
    for c, hp in zip([c_p1a, c_p1b, c_p2a, c_p2b], holm_ps):
        c["holm_p"] = float(hp)

    seed_thresh = math.ceil(2.0 * len(seeds) / 3.0)  # 8/12 for 12-seed confirmatory
    pass_p1a = (c_p1a["diff_pts"] > 0) and (c_p1a["holm_p"] < 0.05) and (c_p1a["seed_wlt"][0] >= seed_thresh)
    pass_p1b = (c_p1b["diff_pts"] > 0) and (c_p1b["holm_p"] < 0.05) and (c_p1b["seed_wlt"][0] >= seed_thresh)
    if pass_p1a and pass_p1b:
        verdict = "CONFIRMED WIN"
    elif pass_p1a or pass_p1b:
        verdict = "MIXED"
    else:
        verdict = "NULL"

    c_pl_off_surv = _cmp("p5_placebo", "p5_off", lambda r: int(r["alive"]), True)
    c_pl_off_dmg = _cmp("p5_placebo", "p5_off", lambda r: 1 if r["death"] == "damage" else 0, False)
    out["primary"] = dict(P1a_surv_on_vs_off=c_p1a, P1b_surv_on_vs_placebo=c_p1b,
                          P2a_dmg_on_vs_off=c_p2a, P2b_dmg_on_vs_placebo=c_p2b)
    out["secondary_decomposition"] = dict(placebo_vs_off_surv=c_pl_off_surv, placebo_vs_off_dmg=c_pl_off_dmg)
    out["seed_thresh"] = seed_thresh
    out["verdict"] = verdict
    out["pass_P1a"] = pass_p1a
    out["pass_P1b"] = pass_p1b

    # Per-seed survival table
    out["per_seed_surv_pct"] = {
        str(s): {a: round(100.0 * sum(int(r["alive"]) for r in by_arm_seed[(a, s)]) / len(by_arm_seed[(a, s)]), 2) for a in arms}
        for s in seeds
    }

    jpath = os.path.join(resdir, "confirmatory_analysis.json")
    tpath = os.path.join(resdir, "confirmatory_analysis.txt")
    json.dump(out, open(jpath, "w"), indent=2)

    lines = []
    lines.append(f"=== LIVING LOOP CONFIRMATORY TEST 36 ANALYSIS ===")
    lines.append(f"Verdict (pre-registered survival rule): {verdict} (pass_P1a={pass_p1a}, pass_P1b={pass_p1b})")
    lines.append("")
    lines.append("ARM-BY-ARM SURVIVAL & DEATHS:")
    for a in arms:
        d = out["arms"][a]
        lines.append(
            f"  {a:10s}: surv={d['surv_pct']:5.2f}% ({d['surv']}/{d['n']}, CI {d['wilson_95'][0]}-{d['wilson_95'][1]}%) "
            f"| life={d['life_mean']:5.1f} | bat={d['d_battery_pct']:4.1f}% dmg={d['d_damage_pct']:4.1f}% tmp={d['d_temp_pct']:4.1f}% oth={d['d_other']}"
        )
    lines.append("")
    lines.append("PRIMARY HOLM-CORRECTED COMPARISONS:")
    for name, c in out["primary"].items():
        lines.append(
            f"  {name:24s}: diff={c['diff_pts']:+6.2f} pts [{c['ci95_pts'][0]:+.2f}, {c['ci95_pts'][1]:+.2f}] "
            f"| Fisher p={c['fisher_p']:.3e} | Holm p={c['holm_p']:.3e} | seeds W/L/T={c['seed_wlt']} | perm p={c['seed_perm_p']} | wilcox p={c['seed_wilcoxon_p']}"
        )
    lines.append("")
    lines.append("SECONDARY DECOMPOSITION (LOOP-BREAKING: p5_placebo vs p5_off):")
    for name, c in out["secondary_decomposition"].items():
        lines.append(
            f"  {name:24s}: diff={c['diff_pts']:+6.2f} pts [{c['ci95_pts'][0]:+.2f}, {c['ci95_pts'][1]:+.2f}] "
            f"| Fisher p={c['fisher_p']:.3e} | seeds W/L/T={c['seed_wlt']} | perm p={c['seed_perm_p']} | wilcox p={c['seed_wilcoxon_p']}"
        )
    lines.append("")
    lines.append("CENTRAL BOUNTY:")
    for a in arms:
        d = out["arms"][a]
        lines.append(
            f"  {a:10s}: vis={d['bounty_vis_pct']:5.2f}% (1st t={d['first_bounty_t_mean']}) | "
            f"visitor surv={d['bounty_surv_pct']:5.2f}% vs non-vis={d['nonbounty_surv_pct']:5.2f}% (p={d['bounty_surv_fisher_p']:.2e}) | "
            f"food: bounty={d['bounty_food_pct']}% home={d['home_food_pct']}% wild={d['wild_food_pct']}% otherV={d['other_village_food_pct']}%"
        )
    lines.append("")
    lines.append("FIRST CONTACT (VILLAGER vs OUTSIDER & LOW-TAG vs HIGH-TAG):")
    for a in arms:
        d = out["arms"][a]
        lines.append(
            f"  {a:10s}: outsider_sight={d['sight_outsider_pct']}% | away(V/O)={d['away_villager_pct']}%/{d['away_outsider_pct']}% (p={d['away_vo_fisher_p']:.2e}) | "
            f"away(lowTag/highTag)={d['away_lowtag_pct']}%/{d['away_hightag_pct']}% (p={d['away_tag_fisher_p']:.2e}) | "
            f"contacts/100sight(V/O)={d['ci_villager_per100_sight']}/{d['ci_outsider_per100_sight']} | "
            f"kills(V/O)={d['kills_villager']}/{d['kills_outsider']} | bounty_contacts_outsider={d['bounty_contacts_outsider_pct']}%"
        )
    lines.append("")
    lines.append("VILLAGE MIXING & TAG STRUCTURE:")
    for a in arms:
        d = out["arms"][a]
        lines.append(
            f"  {a:10s}: mixed={d['mixed_lineage_pct']}% | end_home={d['end_in_home_village_pct']}% | vis_otherV={d['visited_other_village_pct']}% | "
            f"tag_diff(within/between) gen0={d['tag_within_gen0']}/{d['tag_between_gen0']} -> genLast={d['tag_within_genLast']}/{d['tag_between_genLast']}"
        )
    lines.append("")
    lines.append("PILLAR 5 MEMORY BALANCE:")
    for a in arms:
        d = out["arms"][a]
        lines.append(
            f"  {a:10s}: ep(F/S)={d['ep_stored_forage']}/{d['ep_stored_social']} (F={d['ep_forage_share_pct']}%) | "
            f"recall(F/S)={d['ep_recall_forage']}/{d['ep_recall_social']} (F={d['rc_forage_share_pct']}%) | "
            f"changed={d['ep_changed_mean']} | seq_replays={d['ep_seq_replays_mean']}"
        )
    txt = "\n".join(lines) + "\n"
    open(tpath, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1])
