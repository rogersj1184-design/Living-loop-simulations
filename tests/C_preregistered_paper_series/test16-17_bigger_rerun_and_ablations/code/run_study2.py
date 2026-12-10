import json, sys, time
from multiprocessing import Pool
import living_loop_v2 as L
from baselines import Reactive, QLearn
SEEDS = list(range(1001, 1061))
PROFILES = {"Scout": (0.90, 0.20, 0.25), "Guardian": (0.20, 0.90, 0.25), "Buddy": (0.40, 0.40, 0.90)}
ABL = {"FULL": {}, "OPEN": {"closed_loop": False}, "NO_LEARN": {"learn": False}, "NO_MEMORY": {"memory": False},
       "NO_REPLAY": {"replay": False}, "NO_PRUNE": {"prune": False}, "NO_FEEL": {"feelings": False},
       "NO_SELF": {"use_self_model": False}, "NO_HUNGER": {"hunger_rule": False}}
def jobs():
    J = []
    for prof in PROFILES:
        for code in ABL:
            J += [("survivable", code, prof, s) for s in SEEDS]
        for code in ("FULL", "OPEN"):
            J += [("hard", code, prof, s) for s in SEEDS]
    for b in ("RANDOM", "REACTIVE", "QLEARN"):
        J += [("survivable", b, "-", s) for s in SEEDS]
    return J
def run(job):
    world, code, prof, seed = job
    cls = None
    if prof == "-":
        d = L.Dials(code, 0.5, 0.5, 0.5, feelings=False, closed_loop=False, use_self_model=False,
                    scripted_act=(code == "RANDOM"))
        cls = {"REACTIVE": Reactive, "QLEARN": QLearn}.get(code)
    else:
        cu, ca, so = PROFILES[prof]
        kw = dict(feelings=True, use_self_model=True); kw.update(ABL[code])
        d = L.Dials(prof, cu, ca, so, **kw)
    r = L.run_one(d, seed, world, agent_cls=cls)
    return dict(world=world, cond=code, profile=prof, seed=seed, survived=bool(r["survived_life"]),
                life_steps=r["life_steps"], death=r["death"], womb_survived=r["womb_survived"],
                unique_cells=r["unique_cells"], mean_battery=r["mean_battery"])
if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        d = L.Dials("Scout", 0.9, 0.2, 0.25, feelings=True, use_self_model=True)
        r = L.run_one(d, 7, "survivable"); print("repro check seed 7:", r["life_steps"], r["death"])
        import json as j; ref = {x["name"]: x for x in j.load(open("/workspace/living-loop/05_SurvivableWorld_Relearn/survivable_raw.json"))}
        print("Exp4 Scout seed-7 life steps:", ref["Scout"]["life_steps_all"][0]); sys.exit()
    t = time.time(); J = jobs()
    with Pool(6) as p: out = p.map(run, J, chunksize=8)
    json.dump(out, open("study2_raw.json", "w"))
    print(len(out), "trials in", round(time.time() - t), "s")
