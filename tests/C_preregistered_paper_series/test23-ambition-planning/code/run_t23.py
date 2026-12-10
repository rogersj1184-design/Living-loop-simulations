"""Test 23 runner.  python run_t22.py smoke | main [n_seeds]"""
import csv, json, sys, time
from multiprocessing import Pool
import numpy as np
import living_loop_t23 as L
import baselines as B

N_SEEDS = int(sys.argv[2]) if len(sys.argv) > 2 else 60
SEEDS = list(range(8001, 8001 + N_SEEDS))
SMOKE_SEEDS = [9971, 9972]   # EXPLORATORY timing/crash check only; never analysed
PROFILES = {"Scout": (0.90, 0.20, 0.25), "Guardian": (0.20, 0.90, 0.25), "Buddy": (0.40, 0.40, 0.90)}
ABL = {
    "FULL": {},                                   # full loop + ambition + committed planner (H=100)
    "NO_PLANNER": {"use_prediction": False},      # prediction unused -> Test 17/21 behaviour (ambition kept)
    "NO_SELF": {"use_self_model": False},         # no projected self
    "NO_FEEL": {"feelings": False},
    "NO_DAMAGE_SENSE": {"sense_damage": False},
    "FULL_NOBUILD": {"build_world": False},
    "NO_AMBITION": {"ambition": False},           # Test 22 utility, committed planner kept
    # essentials (reference)
    "OPEN": {"closed_loop": False}, "NO_MEMORY": {"memory": False}, "NO_ENERGY_SENSE": {"sense_energy": False},
    # horizon sweep (FULL is H=100)
    "H10": {"horizon": 10}, "H50": {"horizon": 50}, "H200": {"horizon": 200},
}
WORLD = "survivable"

class Reactive23(L.Creature):
    choose_action = B.Reactive.choose_action   # Tests 16-17 fixed policy; never builds or stores

def comfortable(b, t, d):
    return b >= 0.5 and d < 0.2 and abs(t - 0.5) <= 0.12

def run_trial(dials, seed, agent_cls=None):
    """Same event order as living_loop_t17.run_one, plus structure/comfort logging."""
    rng = np.random.default_rng(seed)
    c = (agent_cls or L.Creature)(dials, rng)
    wt, ws, wc = L.make_world("womb", rng); comp = wc
    c.reset_body(ws, "womb")
    for _ in range(L.GESTATION_STEPS):
        if not c.alive: break
        comp = L.move_companion(wc, comp, wt, rng); c.step(wt, comp)
    womb_ok = c.alive and c.steps >= L.GESTATION_STEPS * 0.9
    c.leave_womb()
    ht, hs, hc = L.make_world("hard", rng); comp = hc
    c.reset_body(hs, "life")
    cfg = L.WORLD_PRESETS[WORLD]
    banked, on_sh = [], 0
    for _ in range(L.LIFE_STEPS):
        if not c.alive: break
        reserved = {(c.x, c.y), hc, comp}
        if c.life_steps == cfg["degrade_at"]:
            c.degrade(cfg["move_drain"], cfg["eat_gain"], cfg["move_fail_p"])
        if c.life_steps > 0 and c.life_steps % cfg["food_every"] == 0:
            L.relocate_type(ht, L.FOOD, rng, set(reserved))
        if c.life_steps > 0 and c.life_steps % cfg["climate_every"] == 0:
            r2 = {(c.x, c.y), hc, comp}
            L.relocate_type(ht, L.HEAT, rng, r2); L.relocate_type(ht, L.COLD, rng, r2)
        comp = L.move_companion(hc, comp, ht, rng)
        c.step(ht, comp)
        if c.alive and L.maybe_push(c, ht, rng, p=cfg["push_p"]):
            c.pushes += 1; L.soak_after_push(c, ht)
            if c.dials.use_self_model and c.dials.closed_loop:
                c.self_model.note_external()
        banked.append(float(c.store.sum()))
        if c.shelter[c.y, c.x] >= 0.25: on_sh += 1
    tr = c.trace
    comf = sum(comfortable(b, t, d) for b, t, d in zip(tr.battery, tr.temp, tr.damage))
    life = max(1, c.life_steps); iv = c.inv
    return dict(survived=int(c.alive), life_steps=c.life_steps, death=c.death or "survived", womb_survived=int(womb_ok),
                comfort_frac=round(comf / L.LIFE_STEPS, 4), thriving=int(comf / L.LIFE_STEPS >= 0.5),
                mean_battery=round(float(np.mean(tr.battery)) if tr.battery else 0.0, 4),
                shelters=iv["shelter"], paths=iv["path"], deposits=iv["deposit"], withdrawals=iv["withdraw"],
                builds=iv["shelter"] + iv["path"], invest_acts=iv["shelter"] + iv["path"] + iv["deposit"],
                energy_deposited=round(iv["dep_e"], 4), energy_withdrawn=round(iv["wd_e"], 4),
                mean_banked=round(float(np.mean(banked)) if banked else 0.0, 4), end_banked=round(float(c.store.sum()), 4),
                frac_life_on_shelter=round(on_sh / life, 4),
                frac_moves_on_path=round(iv["path_moves"] / max(1, iv["moves"]), 4),
                eats=c.eats, sleeps=c.sleeps, unique_cells=len(c.unique_life),
                plans_adopted=sum(c.pstats["adopted"].values()), plans_completed=sum(c.pstats["completed"].values()),
                plan_acts=c.pstats["plan_acts"], plan_invest=c.pstats["plan_invest"],
                **{f"adopt_{k}": v for k, v in c.pstats["adopted"].items()},
                **{f"done_{k}": v for k, v in c.pstats["completed"].items()},
                **{f"abort_{k}": v for k, v in c.pstats["aborted"].items()})

def run(job):
    code, prof, seed = job
    if code == "REACTIVE":
        d = L.Dials(code, 0.5, 0.5, 0.5, feelings=False, closed_loop=False, use_self_model=False)
        r = run_trial(d, seed, Reactive23)
    else:
        cu, ca, so = PROFILES[prof]
        kw = dict(feelings=True, use_self_model=True); kw.update(ABL[code])
        r = run_trial(L.Dials(prof, cu, ca, so, **kw), seed)
    return dict(cond=code, profile=prof, seed=seed, **r)

def jobs(seeds):
    J = [(code, prof, s) for prof in PROFILES for code in ABL for s in seeds]
    return J + [("REACTIVE", "-", s) for s in seeds]

if __name__ == "__main__":
    smoke = sys.argv[1] == "smoke"
    J = jobs(SMOKE_SEEDS if smoke else SEEDS)
    J.sort(key=lambda j: -L.Dials("x", 0, 0, 0, **ABL.get(j[0], {})).horizon if j[0] in ABL else 0)  # long jobs first
    t = time.time()
    with Pool(6) as p: out = p.map(run, J, chunksize=2)
    el = time.time() - t
    name = "smoke_EXPLORATORY.csv" if smoke else "raw_trials.csv"
    with open("../data/" + name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    if not smoke:
        json.dump({"seeds": SEEDS, "profiles": PROFILES, "conditions": ABL, "baseline": "REACTIVE (seeds x1, no temperament)",
                   "world": WORLD, "life_steps": L.LIFE_STEPS, "elapsed_s": round(el)}, open("../data/seeds.json", "w"), indent=1)
    print(len(out), "trials in", round(el, 1), "s; per trial", round(el / len(out), 3))
