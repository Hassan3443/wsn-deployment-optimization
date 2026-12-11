"""Tables and plots for experiments/sensitivity.json.

Writes experiments/sensitivity.md and images/sensitivity_{ga,ma}.png. Every arm
is compared with the baseline arm on the same seeds (paired Wilcoxon signed-rank,
Cliff's delta); with 5 paired seeds the smallest possible two-sided p is 0.0625,
so a "not significant" verdict here means "not detectable with 5 seeds", not
"no effect".
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import numpy as np
from scipy.stats import wilcoxon
from wsn.plots import plot_sensitivity

data = json.load(open(os.path.join(HERE, "sensitivity.json")))
runs = data["runs"]
ARMS = data["arms"]
SEEDS = data["seeds"]
METHODS = ("GA", "MA")


def slug(label):
    return label.replace(" ", "-").replace(".", "_")


def col(method, label, field):
    return np.array([runs[f"{method}/{slug(label)}/{s}"][field]
                     for s in range(SEEDS) if f"{method}/{slug(label)}/{s}" in runs], float)


def cliffs(a, b):
    return float(np.mean([int(x > y) - int(x < y) for x in a for y in b]))


def pval(a, b):
    d = a - b
    if np.all(d == 0):
        return 1.0
    return float(wilcoxon(a, b, alternative="two-sided").pvalue)


out = ["# Parameter sensitivity (terrain A, %d seeds per arm, %d fitness evaluations per run)"
       % (SEEDS, data["budget"]),
       "",
       "Every arm changes one factor away from the configuration in `wsn/config.py`; the",
       "baseline arm is that configuration at the same reduced budget, so arms are comparable",
       "with each other. The full-budget numbers are in `results.json`.",
       ""]
for m in METHODS:
    if not any(k.startswith(m + "/") for k in runs):
        continue
    base = col(m, "baseline", "fitness")
    out.append(f"## {m}")
    out.append("")
    out.append("| arm | factor | fitness | coverage % | sensors | feasible | generations | vs baseline (fitness) | paired p | Cliff's d |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    arms_for_plot = []
    for arm in ARMS:
        label = arm["label"]
        f = col(m, label, "fitness")
        if len(f) == 0:
            continue
        cv, sn = col(m, label, "coverage"), col(m, label, "sensors")
        cn = col(m, label, "connectivity")
        gn = col(m, label, "generations")
        feas = int(((cv >= 1 - 1e-12) & (cn >= 1 - 1e-12)).sum())
        if label == "baseline":
            delta, p, d = "-", "-", "-"
        else:
            delta = f"{f.mean() - base.mean():+.0f}"
            p = f"{pval(f, base):.3g}"
            d = f"{cliffs(f, base):+.2f}"
        out.append(f"| {label} | {arm['factor']} | {f.mean():.0f} +/- {f.std(ddof=1):.0f} | "
                   f"{cv.mean()*100:.2f} +/- {cv.std(ddof=1)*100:.2f} | {sn.mean():.1f} +/- {sn.std(ddof=1):.1f} | "
                   f"{feas}/{len(f)} | {gn.mean():.0f} | {delta} | {p} | {d} |")
        if arm["factor"] == "local search":
            continue                     # the LS grid is reported as a table, not in the figure
        arms_for_plot.append((label, {
            "fitness": (float(f.mean()), float(f.std(ddof=1))),
            "coverage": (float(cv.mean()), float(cv.std(ddof=1))),
            "sensors": (float(sn.mean()), float(sn.std(ddof=1)))}))
    out.append("")
    plot_sensitivity(arms_for_plot, m, os.path.join(ROOT, "images", f"sensitivity_{m.lower()}.png"),
                     f"{m}: one factor at a time")
    print(f"wrote images/sensitivity_{m.lower()}.png")

open(os.path.join(HERE, "sensitivity.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
