"""Tests 16-17 runner. Usage: python run_t16_t17.py  -> ../data/raw_trials.csv + seeds.json"""
import csv, json, sys, time
from multiprocessing import Pool
import living_loop_t17 as L
import baselines as B  # baselines subclass living_loop_v2.Creature (identical to t17 with defaults)

SEEDS = list(range(2001, 2061))
PROFILES = {"Scout": (0.90, 0.20, 0.25), "Guardian": (0.20, 0.90, 0.25), "Buddy": (0.40, 0.40, 0.90)}
ABL = {
    "FULL": {}, "OPEN": {"closed_loop": False}, "NO_FEEL": {"feelings": False}, "NO_SELF": {"use_self_model": False},
    "NO_BODY_SENSE": {"sense_energy": False, "sense_damage": False, "sense_temp": False},
    "NO_ENERGY_SENSE": {"sense_energy": False}, "NO_DAMAGE_SENSE": {"sense_damage": False},
    "NO_PREDICT": {"use_prediction": False}, "NO_REPLAY": {"replay": False}, "NO_MEMORY": {"memory": False},
    "NO_REPAIR": {"repair_rule": False},
}
def jobs():
    J = []
    for prof in PROFILES:
        for code in ABL:
            J += [("survivable", code, prof, s) for s in SEEDS]
        for code in ("FULL", "OPEN"):
            J += [("hard", code, prof, s) for s in SEEDS]
    for world in ("survivable", "hard"):
        for b in ("RANDOM", "REACTIVE"):
            J += [(world, b, "-", s) for s in SEEDS]
    return J
def run(job):
    world, code, prof, seed = job
    if prof == "-":
        import living_loop_v2 as L2
        d = L2.Dials(code, 0.5, 0.5, 0.5, feelings=False, closed_loop=False, use_self_model=False,
                     scripted_act=(code == "RANDOM"))
        r = L2.run_one(d, seed, world, agent_cls={"REACTIVE": B.Reactive}.get(code))
    else:
        cu, ca, so = PROFILES[prof]
        kw = dict(feelings=True, use_self_model=True); kw.update(ABL[code])
        r = L.run_one(L.Dials(prof, cu, ca, so, **kw), seed, world)
    return dict(world=world, cond=code, profile=prof, seed=seed, survived=int(bool(r["survived_life"])),
                life_steps=r["life_steps"], death=r["death"], womb_survived=int(r["womb_survived"]),
                unique_cells=r["unique_cells"], mean_battery=round(r["mean_battery"], 4), eats=r["eats"],
                sleeps=r["sleeps"])
if __name__ == "__main__":
    t = time.time(); J = jobs()
    json.dump({"seeds": SEEDS, "profiles": PROFILES, "conditions": ABL, "baselines": ["RANDOM", "REACTIVE"],
               "worlds": {"survivable": "all conditions", "hard": ["FULL", "OPEN", "RANDOM", "REACTIVE"]},
               "note": "each seed fixes womb world, life world and all later randomness (numpy default_rng(seed))"},
              open("../data/seeds.json", "w"), indent=1)
    with Pool(6) as p: out = p.map(run, J, chunksize=6)
    with open("../data/raw_trials.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(len(out), "trials in", round(time.time() - t), "s")
