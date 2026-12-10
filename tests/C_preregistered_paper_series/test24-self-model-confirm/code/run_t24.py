"""Test 24 runner: FULL vs NO_SELF only, using Test 23 code unchanged (run_t23.run / living_loop_t23)."""
import csv, json, sys, time
from multiprocessing import Pool
sys.argv = [sys.argv[0], "main", "1"]   # run_t23 reads argv at import; irrelevant here
import run_t23 as R
SEEDS = list(range(9001, 9121))          # 120 seeds, disjoint from Test 23 (8001-8060, 9971-9972)
ARMS = ["FULL", "NO_SELF"]
if __name__ == "__main__":
    J = [(a, p, s) for p in R.PROFILES for a in ARMS for s in SEEDS]
    t = time.time()
    with Pool(6) as pool: out = pool.map(R.run, J, chunksize=4)
    with open("../data/raw_trials.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    json.dump({"seeds": SEEDS, "arms": {a: R.ABL[a] for a in ARMS}, "profiles": R.PROFILES, "elapsed_s": round(time.time() - t)}, open("../data/seeds.json", "w"), indent=1)
    print(len(out), "trials in", round(time.time() - t), "s")
