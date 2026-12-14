import numpy as np, t33_world as W, sys
W.set_params(np.load('../models/B_1.npy'))
for lab, kw in eval(sys.argv[1]):
    for k,v in kw.items(): setattr(W,k,v)
    rows=[]
    for seed in (33151,33152,33153,33154,33155,33156):
        w=W.World(seed,'full',gens=8); w.run(); rows+=w.lineage
    sv=np.array([r['death']=='survived' for r in rows]); sh=np.array([r['sheltered'] for r in rows])
    temp=np.mean([r['death']=='temperature' for r in rows])
    rate=sh/np.maximum(1,sh+np.array([r['wind_hits_c'] for r in rows])); hi=rate>=np.median(rate)
    print(lab, 'n', len(rows), 'surv', round(sv.mean(),3), 'temp deaths', round(temp,3), '| above-median shelter rate: share', round(hi.mean(),3), 'surv', round(sv[hi].mean(),3) if hi.any() else None, '| below-median: surv', round(sv[~hi].mean(),3), '| never sheltered: surv', round(sv[sh==0].mean(),3), 'share never', round((sh==0).mean(),3))
