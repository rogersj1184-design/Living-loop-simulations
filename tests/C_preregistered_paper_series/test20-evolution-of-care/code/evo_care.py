"""Test 20 - evolution of care. Uses parent_infant.run_family (Test 19) unchanged except: the parent's kin
stake K is now a heritable gene (passed per family), and a generation is one rearing period of M = 300 life steps.

Population: N adults per replicate. Each generation every adult j raises one newborn (birth self-regulation s)
in its own copy of the changing world (an independent Test 19 family trial with KIN = K_j).
 - The newborn's gene: K_child = |K_geneticparent + Normal(0, SIGMA)| (reflected at 0).
 - Survivors = adults alive at step 300 (keep their own K) + newborns alive at maturity (step 300).
 - Next generation: N adults drawn uniformly with replacement from the survivors (Wright-Fisher). No survivors =
   extinction. Fitness therefore comes ONLY from surviving and from offspring surviving; nothing rewards helping.
 - Learning is not inherited: every individual gestates and learns from scratch; only K is inherited.
Conditions:
 EVOLVE  : s = 2/7, adult j raises its own child, sim uses KIN = K_j.
 S1      : as EVOLVE but newborns fully self-regulating (s = 1).
 NONKIN  : s = 2/7, adult j raises the child of a random other adult (relatedness scrambled by a random
           derangement each generation); sim uses KIN = K_j (the caregiver's gene); the child carries its genetic
           parent's (mutated) gene.
 DRIFT   : s = 2/7, own child, but the sim uses KIN = 0 for everyone (K has no effect on behaviour): null.
"""
import numpy as np
import parent_infant as T
import living_loop_t17 as L

N, GENS, SIGMA, M, S_WEAK = 12, 30, 0.05, 300, 2 / 7
CONDS = ["EVOLVE", "S1", "NONKIN", "DRIFT"]

def family_job(args):
    cond, seed, kin, s = args
    L.LIFE_STEPS = M                      # one rearing period; run_family reads L.LIFE_STEPS at call time
    T.COND["_EVO"] = (True, True, "live", True, kin)
    r = T.run_family("_EVO", "Guardian" if seed % 3 == 0 else ("Scout" if seed % 3 == 1 else "Buddy"), seed, s, M)
    return dict(infant=int(r["infant_mature"]), parent=int(r["parent_alive_800"]), gives=int(r["gives"]),
                needy=int(r["needy_gives"]), failed=int(r["failed_gives"]), given=float(r["parent_energy_given"]))

def fam_seed(rep, gen, slot):
    return (5001 + rep) * 100000 + gen * 100 + slot

def deranged(rng, n):
    while True:
        p = rng.permutation(n)
        if not np.any(p == np.arange(n)):
            return p
