"""Round 2 calibration sweep on seed 99903 (p5_off ONLY)."""
import os, sys, time, json, math
from multiprocessing import Pool
import numpy as np

sys.path.insert(0, "/workspace/test36-multivillage-pilot/code")
import t33_base as B
import t36_world as P


def run_one(cfg):
    label, home_food, bounty_food, wild_food, ring_r, v_rad, b_rad, mate_scale, gens = cfg
    P.HOME_FOOD_PER_VILLAGE = home_food
    P.BOUNTY_FOOD = bounty_food
    P.WILD_FOOD = wild_food
    P.VILLAGE_RING_R = ring_r
    P.VILLAGE_RADIUS = v_rad
    P.BOUNTY_RADIUS = b_rad
    P.MATE_SCALE = mate_scale
    P.VILLAGE_CENTERS = [
        (
            int(round(P.CENTER[0] + ring_r * math.cos(2.0 * math.pi * k / P.N_VILLAGES))),
            int(round(P.CENTER[1] + ring_r * math.sin(2.0 * math.pi * k / P.N_VILLAGES))),
        )
        for k in range(P.N_VILLAGES)
    ]
    B.GEN_STEPS = 500
    P.BUF_CAP = 500

    b1 = np.load("/workspace/test36-multivillage-pilot/code/B_1.npy")
    B.set_params(P.pad_b1_params(b1))
    B.P4 = True
    B.BRAIN_TWO_PARENT = True

    t0 = time.time()
    w = P.T36World(99903, "p5_off", gens=gens)
    w.run()
    dt = time.time() - t0
    rows = w.lineage
    n = len(rows)
    surv = sum(int(r["alive"]) for r in rows)
    bvis = sum(int(r["visited_bounty"]) for r in rows)
    ovis = sum(int(r["visited_other_village"]) for r in rows)
    bfood = sum(int(r["bounty_food_eaten"]) for r in rows)
    hfood = sum(int(r["home_food_eaten"]) for r in rows)
    wfood = sum(int(r["wild_food_eaten"]) for r in rows)
    ofood = sum(int(r["other_village_food_eaten"]) for r in rows)
    tot_food = max(1, bfood + hfood + wfood + ofood)
    sv = sum(int(r["sight_villager_steps"]) for r in rows)
    so = sum(int(r["sight_outsider_steps"]) for r in rows)
    cv = sum(int(r["contacts_init_villager"]) for r in rows)
    co = sum(int(r["contacts_init_outsider"]) for r in rows)
    kv = sum(int(r["kills_villager"]) for r in rows)
    ko = sum(int(r["kills_outsider"]) for r in rows)
    mix = sum(int(r["mixed_lineage"]) for r in rows)
    adj = float(np.mean([float(r["adj_frac"]) for r in rows]))
    life = float(np.mean([int(r["life_steps"]) for r in rows]))
    d_bat = sum(1 for r in rows if r["death"] == "battery")
    d_dmg = sum(1 for r in rows if r["death"] == "damage")
    d_tmp = sum(1 for r in rows if r["death"] in ("temp", "temperature"))
    # Survival of bounty visitors vs non-visitors
    bv_rows = [r for r in rows if int(r["visited_bounty"]) == 1]
    nb_rows = [r for r in rows if int(r["visited_bounty"]) == 0]
    bv_surv = round(100 * sum(int(r["alive"]) for r in bv_rows) / max(1, len(bv_rows)), 1)
    nb_surv = round(100 * sum(int(r["alive"]) for r in nb_rows) / max(1, len(nb_rows)), 1)
    return dict(
        label=label, wall_s=round(dt, 1), s_per_gen=round(dt / gens, 2),
        surv_pct=round(100*surv/n, 2), life=round(life, 1),
        d_bat=round(100*d_bat/n, 1), d_dmg=round(100*d_dmg/n, 1), d_tmp=round(100*d_tmp/n, 1),
        bvis_pct=round(100*bvis/n, 1), ovis_pct=round(100*ovis/n, 1),
        bv_surv=bv_surv, nb_surv=nb_surv,
        bfood_pct=round(100*bfood/tot_food, 1), hfood_pct=round(100*hfood/tot_food, 1),
        wfood_pct=round(100*wfood/tot_food, 1),
        so_pct=round(100*so/max(1, sv+so), 1),
        cv=cv, co=co, kv=kv, ko=ko,
        mix_pct=round(100*mix/n, 1), adj=round(adj, 3),
    )


if __name__ == "__main__":
    cfgs = [
        ("C1_h24_b60_w40_r16_v6.5_b6.5", 24, 60, 40, 16.0, 6.5, 6.5, 4.0, 5),
        ("C2_h30_b70_w55_r16_v6.5_b6.5", 30, 70, 55, 16.0, 6.5, 6.5, 4.0, 5),
        ("C3_h36_b80_w70_r16_v6.5_b6.5", 36, 80, 70, 16.0, 6.5, 6.5, 4.0, 5),
        ("C4_h28_b75_w50_r15_v6.0_b6.5", 28, 75, 50, 15.0, 6.0, 6.5, 4.0, 5),
    ]
    with Pool(4) as pool:
        res = pool.map(run_one, cfgs)
    for r in res:
        print(json.dumps(r))
    open("/workspace/test36-multivillage-pilot/calibration/round2.json", "w").write(json.dumps(res, indent=2))
