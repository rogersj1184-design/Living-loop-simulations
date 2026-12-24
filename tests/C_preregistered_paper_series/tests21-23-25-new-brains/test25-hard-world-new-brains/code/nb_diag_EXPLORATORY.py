# EXPLORATORY diagnostic (pilot seeds only): why did Brain B fail to learn in the hard world?
import sys, numpy as np, nb_brains as NB, nb_runner as R, t26_brains as TB
import nb_train as T
world = sys.argv[1]; n = int(sys.argv[2])
FULL = TB.pillars_for('FULL')
w = np.zeros((NB.N_CLS, NB.NF)); surv = []; eats = []
for i in range(n):
    seed = 6_000_000 + 250000 + 900 * 10_000 + i
    alpha = 0.02 if i < int(n * 0.7) else 0.01
    holder = {}
    cls = NB.make_cls('B', w, FULL, alpha=alpha)
    class _K(cls):
        def __init__(self, d, rng):
            super().__init__(d, rng); holder['c'] = self
    orig = NB.make_cls; NB.make_cls = lambda *a, **k: _K
    try:
        r = R.run_trial('B', w, FULL, seed, hard_world=world)
    finally:
        NB.make_cls = orig
    w = holder['c'].w; surv.append(r['survived']); eats.append(r['eats'])
    if i % 50 == 49: print(world, i + 1, 'surv last50', np.mean(surv[-50:]), 'eats last50', np.mean(eats[-50:]), flush=True)
np.save(f'../pilot/diagB_{world}_EXPLORATORY.npy', w)
ev = [R.run_trial('B', w, FULL, s, hard_world=world) for s in range(95501, 95541)]
print(world, 'eval surv', sum(e['survived'] for e in ev), '/40')
