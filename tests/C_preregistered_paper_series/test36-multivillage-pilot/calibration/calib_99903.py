"""Calibration for Living Loop Test 36 Pilot on throwaway seed 99903 (p5_off ONLY)."""
import os, sys, time, json
import numpy as np

sys.path.insert(0, "/workspace/test36-multivillage-pilot/code")
import t33_base as B
import t36_world as P


def run_cfg(label, home_food, bounty_food, wild_food, gens=5, gen_steps=500, ring_r=17.0, v_rad=4.0, b_rad=5.0):
    import math
    P.HOME_FOOD_PER_VILLAGE = home_food
    P.BOUNTY_FOOD = bounty_food
    P.WILD_FOOD = wild_food
    P.VILLAGE_RING_R = ring_r
    P.VILLAGE_RADIUS = v_rad
    P.BOUNTY_RADIUS = b_rad
    P.VILLAGE_CENTERS = [
        (
            int(round(P.CENTER[0] + ring_r * math.cos(2.0 * math.pi * k / P.N_VILLAGES))),
            int(round(P.CENTER[1] + ring_r * math.sin(2.0 * math.pi * k / P.N_VILLAGES))),
        )
        for k in range(P.N_VILLAGES)
    ]
    B.GEN_STEPS = gen_steps
    P.BUF_CAP = gen_steps

    b1 = np.load("/workspace/test36-multivillage-pilot/code/B_1.npy")
    B.set_params(P.pad_b1_params(b1))
    B.P4 = True
    B.BRAIN_TWO_PARENT = True

    t0 = time.time()
    w = P.T36World(99903, "p5_off", gens=gens)
    recs = w.run()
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
    out = dict(
        label=label, wall_s=round(dt, 2), s_per_gen=round(dt / gens, 2),
        n=n, surv_pct=round(100*surv/n, 2), life=round(life, 1),
        d_bat_pct=round(100*d_bat/n, 2), d_dmg_pct=round(100*d_dmg/n, 2), d_tmp_pct=round(100*d_tmp/n, 2),
        bounty_vis_pct=round(100*bvis/n, 2), other_v_vis_pct=round(100*ovis/n, 2),
        bounty_food_pct=round(100*bfood/tot_food, 2), home_food_pct=round(100*hfood/tot_food, 2),
        wild_food_pct=round(100*wfood/tot_food, 2), other_v_food_pct=round(100*ofood/tot_food, 2),
        sight_outsider_pct=round(100*so/max(1, sv+so), 2),
        contacts_villager=cv, contacts_outsider=co,
        kills_villager=kv, kills_outsider=ko,
        mixed_pct=round(100*mix/n, 2), adj_frac=round(adj, 3),
    )
    print(json.dumps(out))
    return out


if __name__ == "__main__":
    run_cfg("R1_14_45_35_r17", 14, 45, 35, gens=4, gen_steps=500, ring_r=17.0, v_rad=4.0, b_rad=5.0)
