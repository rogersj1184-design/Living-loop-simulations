# exploratory extras (not pre-specified)
import json, numpy as np
from pathlib import Path
from scipy.stats import spearmanr, wilcoxon
H = Path(__file__).resolve().parent
D = json.load(open(H / "raw_social.json")); runs = [r for r in D["runs"] if r["cond"] == "SOC-LOOP"]
ex = {}
# 1. dial -> realised behaviour (sanity: are types the dials?)
gd, gr, pd_, pr, cf, kb, kinshare = [], [], [], [], [], [], []
for r in runs:
    ev = r["events"]
    for x in r["recs"]:
        if x["age"] < 300: continue
        gd.append(x["soc"][0]); gr.append(x["G"] * 100 / x["age"]); pd_.append(x["soc"][3]); pr.append(x["P"] * 100 / x["age"])
        mine = [e for e in ev if e[1] == x["cid"] and e[3] == 1]
        if len(mine) >= 8: kb.append(x["soc"][2]); kinshare.append(np.mean([(e[5] or e[6]) for e in mine]))
ex["spearman_generosity_vs_gives_rate"] = [float(v) for v in spearmanr(gd, gr)]
ex["spearman_punitiveness_vs_punish_rate"] = [float(v) for v in spearmanr(pd_, pr)]
ex["spearman_kinbias_vs_kin_share_of_gives"] = [float(v) for v in spearmanr(kb, kinshare)] + [len(kb)]
ex["n_creatures"] = len(gd)
gr = np.array(gr); pr = np.array(pr)
ex["gives_per_100_ticks_quantiles"] = [float(np.quantile(gr, q)) for q in (.1, .25, .5, .75, .9)]
ex["punishes_per_100_ticks_quantiles"] = [float(np.quantile(pr, q)) for q in (.1, .25, .5, .75, .9)]
ex["share_never_punish"] = float(np.mean(pr == 0)); ex["share_never_give"] = float(np.mean(gr == 0))
# 2. one-sidedness of giving by relation (partner / kin / stranger) in SOC-LOOP
def onesided(rel):
    n = o = 0
    for r in runs:
        d = {}
        for e in r["events"]:
            if e[3] != 1: continue
            kind = "partner" if e[6] else ("kin" if e[5] else "stranger")
            if kind != rel: continue
            k = tuple(sorted((e[1], e[2]))); d.setdefault(k, {e[1]: 0.0, e[2]: 0.0}); d[k][e[1]] += e[4]
        for k, v in d.items():
            a, b = k; ga, gb = v[a], v[b]
            if ga + gb >= 0.1:
                n += 1; o += (min(ga, gb) <= 0.02 or max(ga, gb) >= 3 * min(ga, gb))
    return n, o, (o / n if n else None)
ex["one_sided_by_relation"] = {rel: onesided(rel) for rel in ("partner", "kin", "stranger")}
# 3. who gets punished: is the punished creature poorer / is the punisher richer? use standing & generosity-of-target by whether actor had positive standing
ps = [e for r in runs for e in r["events"] if e[3] == 2]
ex["punish_on_kin_or_partner"] = float(np.mean([(e[5] or e[6]) for e in ps]))
gv = [e for r in runs for e in r["events"] if e[3] == 1]
ex["give_on_kin_or_partner"] = float(np.mean([(e[5] or e[6]) for e in gv]))
# 4. net energy: mean gave / received per creature, correlation of gave and recv
g = np.array([x["gave"] for r in runs for x in r["recs"] if x["age"] >= 300]); rc = np.array([x["recv"] for r in runs for x in r["recs"] if x["age"] >= 300])
ex["spearman_gave_vs_recv"] = [float(v) for v in spearmanr(g, rc)]
ex["top10pct_givers_share_of_gifts"] = float(np.sort(g)[::-1][:max(1, len(g) // 10)].sum() / g.sum())
# 5. does giving help the giver survive? age at death vs gave among those that died
dd = [(x["gave"] / x["age"] * 100, x["age"]) for r in runs for x in r["recs"] if x["age"] >= 100 and x["birth_t"] > 0]
ex["spearman_giving_rate_vs_lifespan"] = [float(v) for v in spearmanr([a for a, b in dd], [b for a, b in dd])]
# 6. per-village giving rate vs population (do generous villages thrive?)
gv_rate = [len([e for e in r["events"] if e[3] == 1]) for r in runs]; mp = [np.mean(r["pop"]) for r in runs]
ex["spearman_village_gives_vs_meanpop"] = [float(v) for v in spearmanr(gv_rate, mp)]
json.dump(ex, open(H / "stats_extra.json", "w"), indent=1)
print(json.dumps(ex, indent=1))
