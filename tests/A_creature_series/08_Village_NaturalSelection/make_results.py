import json
S = json.load(open("stats.json"))
def f(p): return "nan" if p is None or p != p else (f"{p:.2g}" if p >= 1e-3 else f"{p:.1e}")
def tab(ts):
    o = ["| Test | Mean 1 | Mean 2 | n | raw p | **Holm p** |", "|---|---|---|---|---|---|"]
    for t in ts: o.append(f"| {t['label']} | {f(t['mean_1'])} | {f(t['mean_2'])} | {t['n']} | {f(t['p_raw'])} | **{f(t['p_holm'])}** |")
    return "\n".join(o)
d = S["descriptive"]
o = ["| Design | mean pop (run) | pop at end | extinct villages | median extinct tick | births/village | newborn surv→100 (settled / fresh) | recovery ratio | never reproduced (mature) | mean drive of living at end |", "|---|---|---|---|---|---|---|---|---|---|"]
for k, v in d.items():
    g = lambda x, n=2: "–" if x is None else f"{x:.{n}f}"
    o.append(f"| {k} | {v['mean_pop']:.2f} | {v['end_pop']:.1f} | {v['extinct']}/15 | {g(v['median_extinct_tick'],0)} | {v['births']:.1f} | {g(v['newborn_surv_settled'])} / {g(v['newborn_surv_fresh'])} | {g(v['recovery'])} | {v['mature_never']}/{v['mature_total']} ({g(v['never_repro_all'])}) | {g(v['drive_end'])} |")
t = open("RESULTS_template.md").read()
for k, ts in (("V1", S["V1"]), ("V2", S["V2"]), ("V3", S["V3"]), ("V4", S["V4"])): t = t.replace("{{%s}}" % k, tab(ts))
t = t.replace("{{DESC}}", "\n".join(o))
open("RESULTS.md", "w").write(t)
