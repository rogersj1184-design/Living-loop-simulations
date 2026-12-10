import json
S = json.load(open("stats.json")); cap = S["config"]["EP_LEN"]
def f(p): return f"{p:.2g}" if p >= 1e-3 else f"{p:.1e}"
def tab(ts):
    o = ["| Test | Mean 1 | Mean 2 | raw p | **Holm p** | paired-Wilcoxon sensitivity p |", "|---|---|---|---|---|---|"]
    for t in ts:
        o.append(f"| {t['label']} | {t['mean_1']:.3f} | {t['mean_2']:.3f} | {f(t['p_raw'])} | **{f(t['p_holm'])}** | {f(t['p_sens_paired']) if 'p_sens_paired' in t else '(test is already paired)'} |")
    return "\n".join(o)
nm = {"A": "A Seeded", "B": "B Blank", "C": "C Clone", "D": "D Seeded open-loop", "E": "E Seeded no-map", "F": "F Clone open-loop", "G": "G No-map open-loop", "H": "H Blank open-loop", "I": "I Traits-only (post-hoc add-on)", "J": "J Traits-only open-loop (post-hoc add-on)"}
pg = S["per_gen"]; G = range(1, S["config"]["N_GEN"] + 1)
rows = ["| Cond | " + " | ".join(f"g{g}" for g in G) + " |", "|---|" + "---|" * len(G)]
for c in [c for c in "ABCDEFGHIJ" if c in pg]:
    rows.append(f"| {nm[c]} | " + " | ".join(f"{pg[c][str(g)]['surv']:.2f}/{pg[c][str(g)]['ttc']:.0f}" for g in G) + " |")
L = open("RESULTS_template.md").read()
L = L.replace("{{FAM1}}", tab(S["family1"])).replace("{{FAM2}}", tab(S["family2_loop"])).replace("{{PERGEN}}", "\n".join(rows))
L = L.replace("{{EXPL}}", "| Comparison | Mean 1 | Mean 2 | p (uncorrected) |\n|---|---|---|---|\n" + "\n".join(f"| {t['label']} | {t['mean_1']:.3f} | {t['mean_2']:.3f} | {f(t['p_raw'])} |" for t in S["exploratory"]))
L = L.replace("{{FOUNDERS}}", f"survival {S['founders']['surv']:.3f}, TTC {S['founders']['ttc']:.0f}")
open("RESULTS.md", "w").write(L)
