# pilot on separate seed (99018): 4 lineages, 150 generations, timing + viability
import sys, time; sys.path.insert(0,'.'); import numpy as np, sim18 as S
t0=time.time(); r=S.run(4,150,99018,["USE","SHUFFLED","NONE","GENETIC"]); o=r["out"]
for c,nm in enumerate(r["conds"]):
    m=r["cond_of"]==c
    for g in (0,25,50,100,149): print(nm,g,"P %.3f tfirst %.1f frac %.2f fit %.2f"%(o["P"][g,m].mean(),o["tfirst"][g,m].mean(),o["frac"][g,m].mean(),o["fit"][g,m].mean()))
print("%.0fs"%(time.time()-t0))
