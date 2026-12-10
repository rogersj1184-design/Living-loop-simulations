import time, sys
from multiprocessing import Pool
import t29_evo as E
if __name__ == "__main__":
    for b in "AB":
        J = [(b, E.fam_seed(29900, 0, 0, j), kin, 2/7) for j in range(24) for kin in (0.0, 0.5)]
        t = time.time()
        with Pool(6) as p: out = p.map(E.family_job, J, chunksize=2)
        print(b, len(J), "families", round(time.time() - t, 1), "s wall;", "infant", sum(o["infant"] for o in out), "parent", sum(o["parent"] for o in out), "gives", sum(o["gives"] for o in out), flush=True)
