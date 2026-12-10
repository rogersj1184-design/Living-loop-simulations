import sys, time, numpy as np; sys.path.insert(0,'.'); import popcore as PC
V=12; S=512
for sev in (1.0,1.5,2.0,2.5):
    def world(t, sev=sev):
        reg=int(t//250)%4
        T=300.0+(8*sev if reg==1 else (-8*sev if reg==3 else 0)); fin=0.6 if reg==3 else 1.0; pin=1.0*sev if reg==2 else 0.0
        return dict(T=T, fin=fin, pin=pin)
    cfg=dict(g=np.array([0.0]*6+[6.0]*6), beta=np.zeros(V), inherit_body=np.ones(V,bool), inherit_mind=np.zeros(V,bool), inherit_sq=np.full(V,2), sq_fixed=np.ones(V,bool), xvert=np.ones(V,bool), xhgt=np.zeros(V))
    t0=time.time(); r=PC.run(V,S,1000,world,cfg,7); pop=r["pop"]
    ext=(pop[-1]==0); print("sev",sev,"%.0fs"%(time.time()-t0),"extinct open %d/6 closed %d/6"%(ext[:6].sum(),ext[6:].sum()),"mean pop open %.0f closed %.0f"%(pop[:,:6].mean(),pop[:,6:].mean()), "min pop per regime open", [int(pop[k*50:(k+1)*50,:6].min()) for k in range(4)], "closed",[int(pop[k*50:(k+1)*50,6:].min()) for k in range(4)], flush=True)
