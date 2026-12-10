import json
S = json.load(open("stats.json"))
def f(p): return "nan" if p is None or p != p else (f"{p:.2g}" if p >= 1e-3 else f"{p:.1e}")
def tab(ts, holm=True):
    o = ["| Test | Mean 1 | Mean 2 | n | raw p | " + ("**Holm p** |" if holm else ""), "|---|---|---|---|---|" + ("---|" if holm else "")]
    for t in ts: o.append(f"| {t['label']} | {f(t['mean_1'])} | {f(t['mean_2'])} | {t['n']} | {f(t['p_raw'])} |" + (f" **{f(t.get('p_holm'))}** |" if holm else ""))
    return "\n".join(o)
d = S["descriptive"]
o = ["| Design | mean pop | pop 1st third → last third | extinct | median extinct tick | births/village | newborn surv→100 (settled / fresh) | recovery | never reproduced (mature) |", "|---|---|---|---|---|---|---|---|---|"]
g = lambda x, n=2: "–" if x is None else f"{x:.{n}f}"
for k, v in d.items():
    o.append(f"| {k} | {v['mean_pop']:.2f} | {v['pop_first']:.1f} → {v['pop_last']:.1f} | {v['extinct']}/15 | {g(v['median_extinct'],0)} | {v['births']:.1f} | {g(v['nb_settled'])} / {g(v['nb_fresh'])} | {g(v['recovery'])} | {v['never'][0]}/{v['never'][1]} ({v['never'][0]/v['never'][1]:.2f}) |")
t = open("RESULTS_template.md").read()
for k in ("Q1", "Q2a", "Q2b", "Q2c", "Q3", "Q4"): t = t.replace("{{%s}}" % k, tab(S[k]))
t = t.replace("{{EX}}", tab(S["exploratory"], False)).replace("{{DESC}}", "\n".join(o))
open("RESULTS.md", "w").write(t)
