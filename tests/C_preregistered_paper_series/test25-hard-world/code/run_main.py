"""Test 25 confirmatory runner: python run_main.py [smoke]"""
import csv, json, sys, time
from multiprocessing import Pool
import run_t25 as R
SMOKE = len(sys.argv) > 1 and sys.argv[1] == "smoke"
SEEDS = [9901, 9902] if SMOKE else list(range(10001, 10151))     # 150 seeds x 3 temperaments = 450 lives per arm
WORLDS = ["easy", "hard", "hard_severe", "hard_nobody", "hard_nolag", "hard_noseason"]
if __name__ == "__main__":
    J = [(w, a, p, s) for w in WORLDS for a in R.ARMS for p in R.PROFILES for s in SEEDS]
    J.sort(key=lambda j: j[3])        # interleave so the pool stays balanced
    t = time.time()
    with Pool(6) as pool: out = pool.map(R.run, J, chunksize=8)
    el = time.time() - t
    name = "smoke_EXPLORATORY.csv" if SMOKE else "raw_trials.csv"
    with open("../data/" + name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    if not SMOKE:
        json.dump(dict(seeds=[SEEDS[0], SEEDS[-1]], worlds=WORLDS, arms=list(R.ARMS), params=R.PARAMS, severe=R.WORLDPAR, elapsed_s=round(el)), open("../data/seeds.json", "w"), indent=1)
    print(len(out), "trials in", round(el), "s")
