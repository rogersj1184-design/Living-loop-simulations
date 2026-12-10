import sys, numpy as np; sys.path.insert(0,'.'); import chemcore as C, sim22 as S
N=100
for K in (0,12):
    r=S.simulate(N,2,np.repeat([0.0,6.0],N),0.9,5,S.network(K,1000))
    print(K,"open alive %.2f closed alive %.2f | flux open %.2f closed %.2f"%(r['alive'][:N].mean(),r['alive'][N:].mean(),r['flux'][:N].mean(),r['flux'][N:].mean()))
