import csv, collections, numpy as np, sys
rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'pilot/pilot_trials.csv')))
g=collections.defaultdict(list)
for r in rows: g[(r['level'],r['mode'],r['condition'])].append(r)
f=lambda v,k: np.mean([float(x[k]) for x in v])
print("level mode cond | surv forgot life | leisure nothungry look | H2 cov | pick build dep cacheEat disc | idx hungryEatRate")
for k in sorted(g):
    v=g[k]
    print(*k, "| %.2f %.2f %d"%(f(v,'survived'),f(v,'forgot_death'),f(v,'life_steps')),
      "| %.2f %.2f %.2f"%(f(v,'leisure_share'),f(v,'not_hungry_share'),f(v,'look_share')),
      "| %.2f %.2f"%(f(v,'bigram_entropy'),f(v,'coverage')),
      "| %.1f %.1f %.1f %.1f %.2f"%(f(v,'pickups'),f(v,'builds'),f(v,'deposits'),f(v,'cache_eats'),f(v,'discovered_cache_food')),
      "| %.3f %.2f"%(f(v,'leisure_index'),f(v,'hungry_eat_rate')))
print(collections.Counter(r['death'] for r in rows))
