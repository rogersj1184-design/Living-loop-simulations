import numpy as np, t33_world as W, sys
from multiprocessing import Pool
W.set_params(np.load('../models/B_1.npy'))
BASE=dict(LEAN=True, LEAN_FOOD_TILES=10, LEAN_FOOD_GAIN=0.02, N_NUT=24, LEAN_LEN=25, N_STICK=24, SHELTER_R=2)
def job(a):
    lab,kw,seed=a
    for k,v in dict(BASE,**kw).items(): setattr(W,k,v)
    w=W.World(seed,'full',gens=6); w.run()
    return lab,w.lineage
if __name__=='__main__':
    cfgs=eval(sys.argv[1])
    with Pool(7) as p: res=p.map(job,[(l,k,s) for l,k in cfgs for s in (33161,33162,33163,33164)])
    for lab,_ in cfgs:
        L=[r for l,lin in res if l==lab for r in lin]
        life=np.array([r['life_steps'] for r in L]); sv=np.array([r['death']=='survived' for r in L])
        sh=np.array([r['sheltered'] for r in L]); wh=np.array([r['wind_hits_c'] for r in L])
        expo=sh+wh
        rate=sh/np.maximum(1,expo)
        full=life>=380
        # among long-lived, shelter rate vs survival
        out=f"{lab}: surv {sv.mean():.3f} temp {np.mean([r['death']=='temperature' for r in L]):.3f} | use {sh.sum()/max(1,expo.sum()):.3f}"
        q=np.quantile(rate,[.25,.5,.75])
        for i,(lo,hi) in enumerate([(-1,q[0]),(q[0],q[1]),(q[1],q[2]),(q[2],2)]):
            m=(rate>lo)&(rate<=hi)
            out+=f" | Q{i+1} rate {rate[m].mean():.3f} surv {sv[m].mean():.3f} life {life[m].mean():.0f}"
        # correlation of shelter rate with survival controlling for life length: among those with life>=300
        m=life>=300
        if m.sum()>10:
            hi=rate[m]>=np.median(rate[m])
            out+=f" | life>=300: n {m.sum()} hi-shelter surv {sv[m][hi].mean():.3f} lo-shelter surv {sv[m][~hi].mean():.3f}"
        print(out)
