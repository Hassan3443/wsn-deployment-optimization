"""Plots and the console summary (member 6, with main.py)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle


def plot_deployment(model, ind, path, title):
    t = model.terrain
    fig, ax = plt.subplots(figsize=(7, 7), dpi=130)
    grid = np.ones((t.size, t.size, 3)) * 0.96   # uncovered free cells: light grey
    model.coverage(ind)
    cov = (model._scratch & model._coverable).reshape(t.size, t.size)
    grid[cov] = (0.83, 0.93, 0.83)               # covered: light green
    grid[t._blocked] = (0.25, 0.25, 0.30)        # obstacles: dark
    ax.imshow(grid, origin="lower", interpolation="nearest")
    pts = model.active_positions(ind)
    # communication links
    nodes = pts + [t.base]
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if (t.dist(nodes[i], nodes[j]) <= model.rc
                    and t.los(nodes[i], nodes[j])):
                ax.plot([nodes[i][0], nodes[j][0]], [nodes[i][1], nodes[j][1]],
                        color="#94a3b8", lw=0.6, zorder=2)
    for p in pts:
        ax.add_patch(Circle(p, model.rs, color="#22c55e", alpha=0.10, zorder=3))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.scatter(xs, ys, s=28, c="#16a34a", zorder=4, label="sensor")
    ax.scatter([t.base[0]], [t.base[1]], marker="*", s=260, c="#dc2626",
               zorder=5, label="base station")
    _, cov_frac = model.coverage(ind)
    _, conn_frac = model.connectivity(ind)
    ax.set_title(f"{title}\n{len(pts)} sensors | coverage {cov_frac*100:.2f}% | "
                 f"connected {conn_frac*100:.1f}%", fontsize=10)
    ax.set_xlim(-1, t.size); ax.set_ylim(-1, t.size)
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def plot_convergence(histories_ga, histories_ma, path):
    """Mean best-fitness curve over the runs, with a +/-1 std band."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), dpi=130)
    for ax, (hist, name, color) in zip(axes, [
            (histories_ga, "GA", "#2563eb"),
            (histories_ma, "Memetic (GA + local search)", "#dc2626")]):
        arr = np.array([[h[0] for h in run] for run in hist])
        mean = arr.mean(axis=0)
        std = arr.std(axis=0)
        gens = np.arange(arr.shape[1])
        ax.plot(gens, mean, color=color, lw=1.8, label="mean best fitness")
        ax.fill_between(gens, mean - std, mean + std, color=color, alpha=0.15,
                        label="+/- 1 std")
        ax.set_title(name, fontsize=10)
        ax.set_xlabel("generation", fontsize=9)
        ax.set_ylabel("best fitness", fontsize=9)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
    fig.suptitle("Convergence over 10 independent runs (same terrain and budget)",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
