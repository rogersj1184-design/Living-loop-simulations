# consistency check: chemcore with beta=0, nominal world == sim16 statistics
import sys, numpy as np; sys.path.insert(0,'.'); sys.path.insert(0,'../16_Chemical_Loop/code')
import chemcore as C, sim16 as S
N=400
for hn in ("medium","harsh"):
    a=C.simulate(N,1,np.full(N,6.0),np.zeros(N),np.zeros(N),C.HARSH[hn],5)
    b=S.simulate(N,np.full(N,6.0),np.ones(N),np.zeros(N),np.ones((N,3),bool),S.HARSH[hn],5,N)
    print(hn,"core alive %.3f L %.3f | sim16 alive %.3f L %.3f"%(a['alive'].mean(),a['live'].mean(),b['alive'].mean(),b['live'].mean()))
