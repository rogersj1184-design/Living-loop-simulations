import csv, json, sys, time
import numpy as np
from multiprocessing import Pool
import evo_care as E
REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
def main():
    t0 = time.time()
    pops = {(c, r): dict(K=np.zeros(E.N), alive=True, rng=np.random.default_rng([5001 + r, 999, E.CONDS.index(c)]))
            for c in E.CONDS for r in range(REPS)}
    rows = []
    with Pool(6) as pool:
        for g in range(E.GENS):
            jobs, meta = [], []
            for (c, r), P in pops.items():
                if not P["alive"]:
                    continue
                K = P["K"]; rng = P["rng"]
                gp = E.deranged(rng, E.N) if c == "NONKIN" else np.arange(E.N)   # genetic parent of child raised by j
                childK = np.abs(K[gp] + rng.normal(0, E.SIGMA, E.N))
                for j in range(E.N):
                    kin = 0.0 if c == "DRIFT" else float(K[j])
                    s = 1.0 if c == "S1" else E.S_WEAK
                    jobs.append((c, E.fam_seed(r, g, j), kin, s)); meta.append((c, r, j, float(childK[j])))
            res = pool.map(E.family_job, jobs, chunksize=8)
            by = {}
            for (c, r, j, ck), o in zip(meta, res):
                by.setdefault((c, r), []).append((j, ck, o))
            for (c, r), lst in by.items():
                P = pops[(c, r)]; K = P["K"]
                surv = [K[j] for j, ck, o in lst if o["parent"]] + [ck for j, ck, o in lst if o["infant"]]
                rows.append(dict(cond=c, rep=r, gen=g, meanK=round(float(K.mean()), 5), sdK=round(float(K.std()), 5),
                                 infant_mature=sum(o["infant"] for _, _, o in lst), parent_survived=sum(o["parent"] for _, _, o in lst),
                                 n_families=len(lst), survivors=len(surv), gives=sum(o["gives"] for _, _, o in lst),
                                 needy_gives=sum(o["needy"] for _, _, o in lst), failed_gives=sum(o["failed"] for _, _, o in lst),
                                 energy_given=round(sum(o["given"] for _, _, o in lst), 3)))
                if not surv:
                    P["alive"] = False; P["K"] = np.array([]); continue
                P["K"] = np.array(surv)[P["rng"].integers(0, len(surv), E.N)]
            print(f"gen {g} done, {len(jobs)} families, {round(time.time() - t0)} s", flush=True)
    final = [dict(cond=c, rep=r, extinct=int(not P["alive"]), finalK=(float(P["K"].mean()) if P["alive"] else ""),
                  finalK_list=(" ".join(f"{k:.4f}" for k in P["K"]) if P["alive"] else "")) for (c, r), P in pops.items()]
    with open(f"../data/generations_raw.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(f"../data/final_populations.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(final[0])); w.writeheader(); w.writerows(final)
    print("total", round(time.time() - t0), "s")
if __name__ == "__main__":
    main()
