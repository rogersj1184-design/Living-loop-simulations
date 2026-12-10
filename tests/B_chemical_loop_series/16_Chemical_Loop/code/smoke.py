import sys,time; sys.path.insert(0,'.')
import numpy as np, sim16 as S
print("Mset,Fss",S.MSET,S.FSS)
N=200
for hn,h in S.HARSH.items():
    for name,g,p,tau in [("none",0,1,0),("g1",1,1,0),("g3",3,1,0),("nominal",6,1,0),("g12",12,1,0),("tau4",6,1,4.0)]:
        t0=time.time()
        r=S.simulate(N,np.full(N,g,float),np.full(N,p,float),np.full(N,tau,float),np.ones((N,3),bool),h,1,N)
        print(hn,name,"alive %.2f L %.2f E %.2f uavg %.2f  %.1fs"%(r['alive'].mean(),r['live'].mean(),r['err'].mean(),r['uavg'].mean(),time.time()-t0),flush=True)
