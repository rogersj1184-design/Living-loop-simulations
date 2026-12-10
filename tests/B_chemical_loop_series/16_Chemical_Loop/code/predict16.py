"""Deterministic-skeleton predictions (OMEGA -> inf, no heterogeneity, one run). Computed from the model equations BEFORE the main run.
Alive = never below THETA*MSET through the whole gauntlet."""
import sys; sys.path.insert(0,'.')
import numpy as np, sim16 as S, json
S.OMEGA=1e14
def run(h,g=6.0,p=1.0,tau=0.0,cov=(1,1,1)):
    r=S.simulate(1,np.array([g]),np.array([p]),np.array([tau]),np.array([cov],bool),h,0,1,het=0.0)
    return bool(r['alive'][0]), float(r['live'][0])
out={}
for hn,h in S.HARSH.items():
    gs=np.arange(0,12.01,0.25); al=[run(h,g=g)[0] for g in gs]; lo=[g for g,a in zip(gs,al) if a]
    gstar=lo[0] if lo else None; gtop=lo[-1] if lo else None
    taus=np.arange(0,8.01,0.25); at=[run(h,tau=t)[0] for t in taus]; okt=[t for t,a in zip(taus,at) if a]
    covres={str(c):run(h,cov=c)[0] for c in [(1,1,1),(1,1,0),(1,0,1),(0,1,1),(1,0,0),(0,1,0),(0,0,1),(0,0,0)]}
    out[hn]=dict(g_star=gstar,g_top=gtop,tau_max_ok=okt[-1] if okt else None,tau_all_ok=[float(x) for x in okt][:3],cov=covres,
                 alive_g=[bool(a) for a in al])
    print(hn,"g* =",gstar,"g alive up to",gtop,"| max tau alive",okt[-1] if okt else None, "| tau ok set size",len(okt),"| cov",covres,flush=True)
json.dump(out,open('../prediction_skeleton16.json','w'),indent=1)
