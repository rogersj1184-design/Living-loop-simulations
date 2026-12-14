import numpy as np, t33_world as W, sys, time
from multiprocessing import Pool
W.set_params(np.load('../models/B_1.npy'))
SEEDS=(33161,33162,33163,33164)
GENS=6
BASE=dict(LEAN=True, LEAN_FOOD_TILES=10, LEAN_FOOD_GAIN=0.02, N_NUT=24, LEAN_LEN=25, N_STICK=24, SHELTER_R=2)
def job(a):
    label, kw, noshelter, seed = a
    for k,v in dict(BASE, **kw).items(): setattr(W,k,v)
    W.PILE_WINDBREAK = 99 if noshelter else 3
    w=W.World(seed,'full',gens=GENS); w.run()
    return label, noshelter, w.lineage, w.records
if __name__=='__main__':
    cfgs = eval(sys.argv[1])
    tasks=[(lab,kw,ns,s) for lab,kw in cfgs for ns in (False,True) for s in SEEDS]
    t0=time.time()
    with Pool(7) as p: res=p.map(job,tasks)
    print('wall', round(time.time()-t0,1))
    for lab,_ in cfgs:
        out=[]
        for ns in (False,True):
            L=[r for l,n,lin,_ in res if l==lab and n==ns for r in lin]
            G=[r for l,n,_,recs in res if l==lab and n==ns for r in recs]
            sv=np.mean([r['death']=='survived' for r in L]); td=np.mean([r['death']=='temperature' for r in L]); bd=np.mean([r['death']=='battery' for r in L])
            lc=sum(g['lean_crack_val'] for g in G); lf=sum(g['lean_food_val'] for g in G)
            sh=sum(g['sheltered'] for g in G); wh=sum(g['wind_hits'] for g in G)
            disc=sum(int(r['discoverer']) for r in L)
            out.append(f"{'NO-SHELTER' if ns else 'shelter  '} surv {sv:.3f} temp {td:.3f} batt {bd:.3f} lean cracked share {lc/max(1e-9,lc+lf):.3f} windbreak use {sh/max(1,sh+wh):.3f} disc {disc}/{len(L)}")
        print(lab); [print('   ',o) for o in out]
