import sys, numpy as np, t26_brains as B
from multiprocessing import Pool
def chain(args):
    alpha, gamma, n = args
    B.TDLinear.GAMMA = gamma
    w = np.zeros((4, B.NF)); surv=[]; steps=[]
    for i in range(n):
        r, c = B.run_trial("B", w, B.pillars_for("FULL"), 3_900_000 + i, alpha=alpha)
        w = c.w; surv.append(int(bool(r["survived_life"]))); steps.append(r["life_steps"])
    out=[(round(np.mean(surv[j:j+50]),2), int(np.mean(steps[j:j+50]))) for j in range(0,n,50)]
    np.save(f"../pilot/tuneB_{alpha}_{gamma}.npy", w)
    return (alpha, gamma, out)
if __name__=="__main__":
    with Pool(4) as p:
        for r in p.imap_unordered(chain, [(0.02,0.97,400),(0.05,0.97,400),(0.02,0.99,400),(0.05,0.99,400)]):
            print(r, flush=True)
