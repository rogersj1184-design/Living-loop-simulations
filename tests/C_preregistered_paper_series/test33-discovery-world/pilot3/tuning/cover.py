import numpy as np, t33_world as W
W.set_params(np.load('../models/B_1.npy'))
for k,v in dict(LEAN=True, LEAN_FOOD_TILES=10, LEAN_FOOD_GAIN=0.02, N_NUT=24, LEAN_LEN=25, N_STICK=24, SHELTER_R=2).items(): setattr(W,k,v)
for seed in (33161,33162):
    w=W.World(seed,'full',gens=4)
    orig=w.run_generation
    cov=[]
    def rg(gen, w=w, orig=orig, cov=cov):
        r=orig(gen)
        piles=[(x,y) for (x,y),l in w.objs.items() if sum(1 for o in l if o=='stick')>=3]
        tiles=[(x,y) for y in range(1,W.SIZE-1) for x in range(1,W.SIZE-1)]
        for R in (1,2,3):
            cov.append((gen,len(piles),R,np.mean([any(abs(x-px)+abs(y-py)<=R for px,py in piles) for x,y in tiles])))
        return r
    w.run_generation=rg
    w.run()
    for g in range(4):
        print(seed, 'end gen', g, [(R, n, round(c,2)) for gg,n,R,c in cov if gg==g])
    L=w.lineage
    print(' surv', np.mean([r['death']=='survived' for r in L]))
