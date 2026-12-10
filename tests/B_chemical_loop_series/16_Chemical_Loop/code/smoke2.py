import sys; sys.path.insert(0,'.')
import numpy as np, sim16 as S
N=200
for h in [0.3,0.5,0.7,0.9,1.0,1.1,1.2,1.3]:
    row=[]
    for name,g in [("none",0),("nom",6)]:
        r=S.simulate(N,np.full(N,g,float),np.ones(N),np.zeros(N),np.ones((N,3),bool),h,2,N); row.append("%s alive %.2f L %.2f"%(name,r['alive'].mean(),r['live'].mean()))
    for uf in (2.0,3.0,6.0):
        r=S.simulate(N,np.zeros(N),np.ones(N),np.zeros(N),np.ones((N,3),bool),h,2,N,mode="fixed",ufix=np.full(3,uf)); row.append("fix%.0f alive %.2f L %.2f"%(uf,r['alive'].mean(),r['live'].mean()))
    print(h,"|".join(row),flush=True)
