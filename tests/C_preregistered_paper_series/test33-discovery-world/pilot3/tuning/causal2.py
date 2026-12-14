import numpy as np, t33_world as W, sys, time
from multiprocessing import Pool
W.set_params(np.load('../models/B_1.npy'))
SEEDS=tuple(range(33161,33169))
GENS=10
BASE=dict()
def job(a):
    label, kw, cond, noshelter, seed = a
    for k,v in dict(BASE, **kw).items(): setattr(W,k,v)
    W.PILE_WINDBREAK = 99 if noshelter else 3
    w=W.World(seed,cond,gens=GENS); w.run()
    return label, cond, noshelter, seed, w.lineage, w.records
if __name__=='__main__':
    cfgs = eval(sys.argv[1]); conds = eval(sys.argv[2]) if len(sys.argv)>2 else ['full']
    tasks=[(lab,kw,c,ns,s) for lab,kw in cfgs for c in conds for ns in ((False,True) if c=='full' else (False,)) for s in SEEDS]
    t0=time.time()
    with Pool(7) as p: res=p.map(job,tasks)
    print('wall', round(time.time()-t0,1), 'seeds', SEEDS, 'gens', GENS)
    for lab,_ in cfgs:
      for c in conds:
        out=[]
        for ns in ((False,True) if c=='full' else (False,)):
            rr=[x for x in res if x[0]==lab and x[1]==c and x[2]==ns]
            L=[r for x in rr for r in x[4]]; G=[r for x in rr for r in x[5]]
            ps=[np.mean([r['death']=='survived' for r in x[4]]) for x in rr]
            sv=np.mean([r['death']=='survived' for r in L]); td=np.mean([r['death']=='temperature' for r in L]); bd=np.mean([r['death']=='battery' for r in L])
            lc=sum(g['lean_crack_val'] for g in G); lf=sum(g['lean_food_val'] for g in G)
            rc=sum(g['rich_crack_val'] for g in G); rf=sum(g['rich_food_val'] for g in G)
            sh=sum(g['sheltered'] for g in G); wh=sum(g['wind_hits'] for g in G)
            disc=sum(int(r['discoverer']) for r in L)
            late=[r for r in L if r['gen']>=GENS//2]
            out.append(f"{'NO-SHELTER' if ns else 'shelter  '} surv {sv:.3f} (per-seed sd {np.std(ps):.3f}, 2nd half {np.mean([r['death']=='survived' for r in late]):.3f}) temp {td:.3f} batt {bd:.3f} lean cracked {lc/max(1e-9,lc+lf):.3f} rich cracked {rc/max(1e-9,rc+rf):.3f} use {sh/max(1,sh+wh):.3f} disc {disc}/{len(L)}")
        print(lab, c); [print('   ',o) for o in out]
