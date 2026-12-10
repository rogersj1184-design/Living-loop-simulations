import sys, numpy as np; sys.path.insert(0,'.'); import chemcore as C
N=200
for hn in ("medium",):
  for g,b in ((0,1.0),(6,1.0)):
    r=C.simulate(N,1,np.full(N,float(g)),np.full(N,b),np.zeros(N),C.HARSH[hn],3)
    print(hn,g,b,"alive %.2f L %.2f u %.2f"%(r['alive'].mean(),r['live'].mean(),r['uavg'].mean()))
