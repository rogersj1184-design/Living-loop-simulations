import numpy as np, t33_world as W, sys, time
from multiprocessing import Pool
W.set_params(np.load('../models/B_1.npy'))
import os
SEEDS = tuple(range(33301, 33307)); GENS = int(os.environ.get("GENS", 8))
def job(a):
    lab, kw, cond, seed = a
    W.P4 = False; W.BRAIN_TWO_PARENT = False; W.PF_LO, W.PF_HI, W.PF_CLIP = 0.30, 0.90, (0.02, 0.98)
    for k, v in kw.items(): setattr(W, k, v)
    w = W.World(seed, cond, gens=GENS); w.run()
    return lab, cond, w.records, w.lineage
if __name__ == '__main__':
    cfgs = eval(sys.argv[1]); conds = eval(sys.argv[2]) if len(sys.argv) > 2 else ['full']
    t0 = time.time()
    with Pool(7) as p: res = p.map(job, [(l, k, c, s) for l, k in cfgs for c in conds for s in SEEDS])
    print('wall', round(time.time()-t0, 1))
    for lab, _ in cfgs:
      for c in conds:
        rr = [x for x in res if x[0] == lab and x[1] == c]
        G = [r for x in rr for r in x[2]]; L = [r for x in rr for r in x[3]]
        Gl = [g for g in G if g['gen'] > 0]
        sv = np.mean([r['death'] == 'survived' for r in L])
        lc = sum(g['lean_crack_val'] for g in G); lf = sum(g['lean_food_val'] for g in G)
        sh = sum(g['sheltered'] for g in G); wh = sum(g['wind_hits'] for g in G)
        cs_ = sum(g['ch_steps'] for g in Gl) or 1
        cp = sum(g['ch_choice_parent'] for g in Gl); co = sum(g['ch_choice_other'] for g in Gl); cw = sum(g['ch_choice_own'] for g in Gl)
        kp = sum(g['ch_copy_parent'] for g in Gl); ko = sum(g['ch_copy_other_adult'] for g in Gl); ke = sum(g['ch_copy_peer'] for g in Gl)
        print(f"{lab:22s} {c:12s} surv {sv:.3f} disc {sum(int(r['discoverer']) for r in L)}/{len(L)} strict {sum(int(r['cracks_made'])>=5 for r in L)} lean cracked {lc/max(1e-9,lc+lf):.3f} shelter {sh/max(1,sh+wh):.3f}"
              f" | childhood near parent {sum(g['ch_near_par'] for g in Gl)/cs_:.3f} near other adult {sum(g['ch_near_adult'] for g in Gl)/cs_:.3f} near peer {sum(g['ch_near_peer'] for g in Gl)/cs_:.3f}"
              f" | choices parent {cp} other {co} own {cw} | copies parent {kp} other adult {ko} peer {ke}"
              f" | p_follow {G[0]['p_follow_par_mean']:.2f}->{G[-1]['p_follow_par_mean']:.2f} p_learn {G[0]['p_learn_par_mean']:.2f}->{G[-1]['p_learn_par_mean']:.2f} tinker {G[0]['tinker_base_mean']:.3f}->{G[-1]['tinker_base_mean']:.3f}")
