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
    model.coverage(ind)   # fills model._scratch from the base-connected sensors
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
    ok = model.reachable(pts)      # connected to the base station
    for p, k in zip(pts, ok):
        if k:                      # disconnected sensors give no coverage: no circle
            ax.add_patch(Circle(p, model.rs, color="#22c55e", alpha=0.10, zorder=3))
    xs = [p[0] for p, k in zip(pts, ok) if k]
    ys = [p[1] for p, k in zip(pts, ok) if k]
    ax.scatter(xs, ys, s=28, c="#16a34a", zorder=4, label="sensor (connected)")
    if not all(ok):
        ax.scatter([p[0] for p, k in zip(pts, ok) if not k], [p[1] for p, k in zip(pts, ok) if not k],
                   s=28, c="#f59e0b", zorder=4, label="sensor (disconnected)")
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


def plot_convergence(curves, labels, path, budget):
    """Mean best fitness so far against fitness evaluations, all algorithms on
    one axis, +/- 1 std band (ddof=1). curves: name -> array (runs, points)."""
    colors = {"GA": "#2563eb", "MA": "#dc2626", "GA-rand": "#60a5fa",
              "MA-rand": "#f87171", "MA-unguided": "#f59e0b", "RS": "#6b7280"}
    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=130)
    for name, arr in curves.items():
        n = min(len(r) for r in arr)
        arr = np.array([r[:n] for r in arr])
        x = (np.arange(n) + 1) * 50
        m, sd = arr.mean(axis=0), arr.std(axis=0, ddof=1)
        ax.plot(x, m, color=colors.get(name), lw=1.8, label=labels[name])
        ax.fill_between(x, m - sd, m + sd, color=colors.get(name), alpha=0.12)
    ax.set_xlabel("fitness evaluations")
    ax.set_ylabel("best fitness so far")
    ax.set_title(f"Convergence on terrain A, mean +/- 1 std (GA, MA 20 seeds; variants 6 to 8)", fontsize=10)
    ax.set_ylim(bottom=ax.get_ylim()[0])
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
