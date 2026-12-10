"""PILOT (labelled pilot; seeds 9301-9320, never reused): calibrate difficulty on the FULL arm only (the arm contrast is not looked at).
Rule (fixed before running): among configs whose FULL survival is within [20%, 40%], take the largest WINTER_LEN, then the largest INJ_SCALE, then the largest AGE_SCALE;
if none is in range, take the config whose FULL survival is closest to 30%."""
import csv, itertools, json, time
from multiprocessing import Pool
import run_t25 as R
SEEDS = range(9401, 9431)  # round 3 (rounds 1-2 used 9301-9340; all far below range, so the grid was extended downward again and made 30 seeds)
GRID = [dict(WINTER_LEN=w, AGE_SCALE=a, INJ_SCALE=i) for w in (20, 40) for a, i in ((0.25, 0.25), (0.25, 0.5), (0.5, 0.5))]
def job(x):
    i, s, p = x; return i, R.run_trial("hard", "FULL", p, s, GRID[i])
if __name__ == "__main__":
    J = [(i, s, p) for i in range(len(GRID)) for s in SEEDS for p in R.PROFILES]
    t = time.time()
    with Pool(6) as pool: out = pool.map(job, J, chunksize=4)
    res = []
    for i, g in enumerate(GRID):
        rows = [r for j, r in out if j == i]; n = len(rows); k = sum(r["survived"] for r in rows)
        res.append(dict(g, n=n, survived=k, pct=round(100 * k / n, 1), mean_life=round(sum(r["life_steps"] for r in rows) / n, 1), mean_gauge_err=round(sum(r["gauge_err"] for r in rows) / n, 4)))
        print(res[-1])
    ok = [r for r in res if 20 <= r["pct"] <= 40]
    pick = max(ok, key=lambda r: (r["WINTER_LEN"], r["INJ_SCALE"], r["AGE_SCALE"])) if ok else min(res, key=lambda r: abs(r["pct"] - 30))
    print("PICK:", pick, "elapsed", round(time.time() - t))
    json.dump(dict(grid=res, pick=pick, seeds="9401-9430 x3 temperaments, FULL only, LAG=8"), open("../pilot/pilot_PILOT.json", "w"), indent=1)
