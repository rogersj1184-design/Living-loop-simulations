"""Test 29 - Test 20's evolution of care ported to the new brains (A = evolved RNN, B = TD learner).

Uses t28_family.run_family (Test 28's port of Test 19, unchanged) with KIN = the caregiver's heritable gene K.
Controller weights are FIXED: the 3 Test 27 individuals per brain (models/ = copies of Test 28's copies). Which of
the 3 individuals plays a family rotates with the family seed (individual = 1 + seed % 3), like Test 20's
temperament rotation: it is not heritable. Parent and infant are copies of that individual (as Test 28).
Learning (Brain B's online TD updates) is never inherited: each life starts from the frozen weights.

Population model = Test 20 exactly:
 N = 12 adults per replicate population, GENS generations; a generation = one rearing period of M = 300 life steps
 (L.LIFE_STEPS = 300) in the changing world; each adult raises one newborn (birth self-regulation s) in its own
 independent copy of the world.
 Child gene = |K_geneticparent + Normal(0, 0.05)| (reflected at 0). K starts at 0 in everyone.
 Survivors = adults alive at step 300 (keep their K) + newborns alive at step 300 (carry their gene).
 Next generation = N draws with replacement from the survivors (Wright-Fisher); none -> extinction.
 Nothing rewards helping directly.
Conditions: EVOLVE (s = 2/7, own child), S1 (s = 1), NONKIN (s = 2/7, adult raises the child of a random other adult,
fresh derangement each generation; child carries its genetic parent's gene), DRIFT (s = 2/7, sim uses KIN = 0 for
everyone: K has no effect, neutral null).
"""
import numpy as np
import living_loop_t17 as L
import t28_family as F

N, GENS, SIGMA, M, S_WEAK = 12, 30, 0.05, 300, 2 / 7
CONDS = ["EVOLVE", "S1", "NONKIN", "DRIFT"]
_MODELS = {}


def model(b, k):
    if (b, k) not in _MODELS:
        _MODELS[(b, k)] = np.load(f"../models/{b}_{k}.npy")
    return _MODELS[(b, k)]


def family_job(args):
    brain, seed, kin, s = args
    L.LIFE_STEPS = M                      # one rearing period; run_family reads L.LIFE_STEPS at call time
    F.COND["_EVO"] = (True, True, "live", True, float(kin), True)
    k = 1 + seed % 3
    r = F.run_family(brain, model(brain, k), "_EVO", seed, s, M)
    return dict(infant=int(r["infant_mature"]), parent=int(r["parent_alive_800"]), gives=int(r["gives"]),
                needy=int(r["needy_gives"]), failed=int(r["failed_gives"]), given=float(r["parent_energy_given"]))


def fam_seed(base, rep, gen, slot):
    return (base + rep) * 100000 + gen * 100 + slot


def deranged(rng, n):
    while True:
        p = rng.permutation(n)
        if not np.any(p == np.arange(n)):
            return p
