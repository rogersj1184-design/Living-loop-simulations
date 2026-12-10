import sys, os, time; os.environ["OMP_NUM_THREADS"] = "1"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chemcore as C, sim22 as S
from multiprocessing import Pool
from pathlib import Path
H = Path(__file__).resolve().parent.parent; KS = (0, 4, 12, 36); NNET = 5; N = 400
DT = float(sys.argv[1]) if len(sys.argv) > 1 else 0.025; TAG = sys.argv[2] if len(sys.argv) > 2 else "main"; NN = int(sys.argv[3]) if len(sys.argv) > 3 else NNET
def job(a):
    hn, K, d = a; h = C.HARSH[hn]; wd = C.world_draw(22000 + 31 * d + 7 * list(C.HARSH).index(hn)); net = S.network(K, 1000 + d)
    gl = np.repeat([0.0, 6.0], N)
    r = S.simulate(N, 2, gl, h, 220000 + 100 * d + K, net, wd=wd, dt=DT)
    return a, {k: v.reshape(2, N) for k, v in r.items()}
if __name__ == "__main__":
    jobs = [(hn, K, d) for hn in C.HARSH for K in KS for d in range(NN)]; t0 = time.time(); res = {}
    with Pool(int(os.environ.get("NPROC", "6"))) as p:
        for a, o in p.imap_unordered(job, jobs):
            for k, v in o.items(): res["/".join(map(str, a)) + "/" + k] = v
            print(a, "%.0fs" % (time.time() - t0), flush=True)
    np.savez_compressed(H / f"raw22_{TAG}.npz", **res); print("total %.0fs" % (time.time() - t0))
