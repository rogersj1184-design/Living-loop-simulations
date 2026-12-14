
import numpy as np, t33_world as W, sys
from collections import Counter
W.set_params(np.load('../models/B_1.npy'))
def run(label, cond='full', gens=6, seeds=(33151,33152,33153,33154), **kw):
    old={k:getattr(W,k) for k in kw}
    for k,v in kw.items(): setattr(W,k,v)
    S=[];D=Counter();lf=lc=rf=rc=0;disc=0;st=0;lives=0;sh=wh=0;cp=0;cc=0
    for seed in seeds:
        w=W.World(seed,cond,gens=gens); w.run()
        for r in w.records:
            S.append(r['survived']); lf+=r['lean_food_val']; lc+=r['lean_crack_val']; rf+=r['rich_food_val']; rc+=r['rich_crack_val']
            sh+=r['sheltered']; wh+=r['wind_hits']; cp+=r['creature_piles']; cc+=r['creature_cracks']
        for c in w.lineage:
            D[c['death']]+=1; lives+=1; disc+=int(c['discoverer']); st+=int(c['strict_discoverer'])
    for k,v in old.items(): setattr(W,k,v)
    n=len(S)
    print(f"{label}: surv {np.mean(S)/8:.3f} {dict(D)} | lean cracked share {lc/max(1e-9,lc+lf):.3f} | rich cracked share {rc/max(1e-9,rc+rf):.3f} | overall {((lc+rc)/max(1e-9,lc+rc+lf+rf)):.3f} | cracks/gen {cc/n:.2f} piles/gen {cp/n:.2f} shelter use {sh/max(1,sh+wh):.4f} | discoverers {disc}/{lives} strict {st}")
if __name__=='__main__':
    exec(sys.argv[1])
