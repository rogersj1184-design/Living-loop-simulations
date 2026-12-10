import sys, time, numpy as np; sys.path.insert(0,'.'); import popcore as PC
V=8; S=512
def world(t):
    T=300.0+(10 if 50<=t<80 else 0); fin=0.2 if 140<=t<150 else 1.0; pin=2.0 if 100<=t<120 else 0.0
    return dict(T=T, fin=fin, pin=pin)
cfg=dict(g=np.array([0,0,0,0,6,6,6,6],float), beta=np.zeros(V), inherit_body=np.ones(V,bool), inherit_mind=np.zeros(V,bool), inherit_sq=np.full(V,2), sq_fixed=np.zeros(V,bool), xvert=np.ones(V,bool), xhgt=np.zeros(V))
t0=time.time(); r=PC.run(V,S,200,world,cfg,1)
print("%.0fs"%(time.time()-t0)); print("pop t=0,25,..", r["pop"][::5].astype(int).T); print("u", np.round(r["u"][::5].mean(1),2)); print("nbsurv",np.round(r["nb_surv"],2))
