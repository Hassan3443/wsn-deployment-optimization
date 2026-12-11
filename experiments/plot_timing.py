"""Figure: wall time per run by algorithm across the three terrains.

Reads the stored runs only (results.json and tuned_ga.json), so the bars are the
same means the tables report. Random search ran on terrain A only and is left
out of the chart; the caption says so.
"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R = json.load(open(os.path.join(HERE, "results.json")))["runs"]
T = json.load(open(os.path.join(HERE, "tuned_ga.json")))["runs"]

SERIES = [("GA", "#2563eb"), ("MA", "#dc2626"), ("GA tuned", "#1d4ed8"),
          ("greedy", "#9ca3af"), ("greedy-pruned", "#6b7280")]


def mean_seconds(terrain, alg):
    if alg == "GA tuned":
        v = [r["seconds"] for r in T if r.get("terrain", "A") == terrain]
    else:
        v = [r["seconds"] for k, r in R.items() if k.startswith(f"{terrain}/{alg}/")]
    return float(np.mean(v)) if v else float("nan")


def main():
    terrains = ["A", "B", "C"]
    x = np.arange(len(terrains))
    w = 0.16
    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=150)
    for i, (name, colour) in enumerate(SERIES):
        vals = [mean_seconds(t, name) for t in terrains]
        bars = ax.bar(x + (i - 2) * w, vals, w, label=name, color=colour)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.6, f"{v:.1f}", ha="center",
                    va="bottom", fontsize=7, color="#374151")
    ax.set_xticks(x)
    ax.set_xticklabels([f"terrain {t}" for t in terrains])
    ax.set_ylabel("seconds per run")
    ax.set_title("Wall time per run, one shared core, mean over the runs of Table 2", fontsize=9.5)
    ax.legend(fontsize=7.5, ncol=3, frameon=False, loc="upper left")
    ax.grid(alpha=0.25, axis="y")
    ax.set_ylim(0, max(mean_seconds(t, n) for t in terrains for n, _ in SERIES) * 1.28)
    fig.tight_layout()
    out = os.path.join(ROOT, "images", "timing_by_algorithm.png")
    fig.savefig(out)
    print("wrote", out)
    for t in terrains:
        print(t, {n: round(mean_seconds(t, n), 1) for n, _ in SERIES})


if __name__ == "__main__":
    main()
