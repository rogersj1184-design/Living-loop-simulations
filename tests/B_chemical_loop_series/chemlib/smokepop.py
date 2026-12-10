import sys, time, numpy as np; sys.path.insert(0,'.'); import popcore as PC
V=8; S=512
def world(t): return dict(T=300.0, fin=1.0)
cfg=dict(g=np.array([0,0,3,3,6,6,0,6],float), beta=np.zeros(V), inherit_body=np.ones(V,bool), inherit_mind=np.zeros(V,bool), inherit_sq=np.full(V,2), sq_fixed=np.zeros(V,bool), xvert=np.ones(V,bool), xhgt=np.zeros(V))
t0=time.time(); r=PC.run(V,S,200,world,cfg,1)
print("%.0fs"%(time.time()-t0)); print("pop", r["pop"][::8].astype(int).T); print("F", np.round(r["F"][-1],2), "u", np.round(r["u"][-1],2))
