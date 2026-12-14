# Pilot 3 shelter control: same pilot 3 seeds, full condition, but stick piles give no shelter.
import sys, numpy as np
sys.path.insert(0, '.')
import t33_world as W
from multiprocessing import Pool
def init():
    W.set_params(np.load('../models/B_1.npy')); W.PILE_WINDBREAK = 99
def job(seed):
    w = W.World(seed, 'full', gens=15); w.run(); return w.records, w.lineage
if __name__ == '__main__':
    import t33_run
    with Pool(7, initializer=init) as p: res = p.map(job, list(range(33201, 33209)))
    t33_run.write('../pilot3/shelter_control/noshelter_generations.csv', [r for a, _ in res for r in a])
    t33_run.write('../pilot3/shelter_control/noshelter_creatures.csv', [r for _, b in res for r in b])
