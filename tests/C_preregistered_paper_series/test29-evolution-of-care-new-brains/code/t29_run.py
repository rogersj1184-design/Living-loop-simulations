"""Test 29 run: Wright-Fisher evolution of the kin stake K (Test 20 model) for Brain A and Brain B.
usage: t29_run.py <alloc.json> <seed_base> <outdir>
 alloc.json: {"A": {"EVOLVE": reps, ...}, "B": {...}}
 Family seed = (seed_base + rep) * 100000 + gen * 100 + slot  (common random numbers across conditions and brains);
 evolution rng = default_rng([seed_base + rep, 999, condition index, brain index]).
All populations of a generation run together in one Pool(6) map."""
import csv, json, sys, time
import numpy as np
from multiprocessing import Pool
import t29_evo as E


def main(alloc, base, outdir):
    t0 = time.time()
    pops = {}
    for bi, b in enumerate("AB"):
        for c, reps in alloc.get(b, {}).items():
            for r in range(reps):
                pops[(b, c, r)] = dict(K=np.zeros(E.N), alive=True,
                                       rng=np.random.default_rng([base + r, 999, E.CONDS.index(c), bi]))
    rows = []
    with Pool(6) as pool:
        for g in range(E.GENS):
            jobs, meta = [], []
            for (b, c, r), P in pops.items():
                if not P["alive"]:
                    continue
                K, rng = P["K"], P["rng"]
                gp = E.deranged(rng, E.N) if c == "NONKIN" else np.arange(E.N)   # genetic parent of child raised by j
                childK = np.abs(K[gp] + rng.normal(0, E.SIGMA, E.N))
                for j in range(E.N):
                    kin = 0.0 if c == "DRIFT" else float(K[j])
                    s = 1.0 if c == "S1" else E.S_WEAK
                    jobs.append((b, E.fam_seed(base, r, g, j), kin, s)); meta.append((b, c, r, j, float(childK[j])))
            res = pool.map(E.family_job, jobs, chunksize=6)
            by = {}
            for (b, c, r, j, ck), o in zip(meta, res):
                by.setdefault((b, c, r), []).append((j, ck, o))
            for key, lst in by.items():
                b, c, r = key
                P = pops[key]; K = P["K"]
                surv = [K[j] for j, ck, o in lst if o["parent"]] + [ck for j, ck, o in lst if o["infant"]]
                rows.append(dict(brain=b, cond=c, rep=r, gen=g, meanK=round(float(K.mean()), 5), sdK=round(float(K.std()), 5),
                                 infant_mature=sum(o["infant"] for _, _, o in lst),
                                 parent_survived=sum(o["parent"] for _, _, o in lst), n_families=len(lst),
                                 survivors=len(surv), survK=(round(float(np.mean(surv)), 5) if surv else ""), gives=sum(o["gives"] for _, _, o in lst),
                                 needy_gives=sum(o["needy"] for _, _, o in lst),
                                 failed_gives=sum(o["failed"] for _, _, o in lst),
                                 energy_given=round(sum(o["given"] for _, _, o in lst), 3)))
                if not surv:
                    P["alive"] = False; P["K"] = np.array([]); continue
                P["K"] = np.array(surv)[P["rng"].integers(0, len(surv), E.N)]
            print(f"gen {g} done, {len(jobs)} families, {round(time.time() - t0)} s", flush=True)
    final = [dict(brain=b, cond=c, rep=r, extinct=int(not P["alive"]), finalK=(float(P["K"].mean()) if P["alive"] else ""),
                  finalK_list=(" ".join(f"{k:.4f}" for k in P["K"]) if P["alive"] else ""))
             for (b, c, r), P in pops.items()]
    with open(f"{outdir}/generations_raw.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(f"{outdir}/final_populations.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(final[0])); w.writeheader(); w.writerows(final)
    print("total", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main(json.load(open(sys.argv[1])), int(sys.argv[2]), sys.argv[3])
