"""Plots and the console summary (member 6, with main.py)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.lines import Line2D


def draw_deployment(ax, model, ind, title):
    """Draw one deployment on an existing Axes (used by plot_deployment and the GUI)."""
    t = model.terrain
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


def plot_deployment(model, ind, path, title):
    fig, ax = plt.subplots(figsize=(7, 7), dpi=130)
    draw_deployment(ax, model, ind, title)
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


def draw_convergence_generations(ax, curves, title):
    """Draw mean best fitness so far against the generation index on an existing Axes.

    curves: name -> list of per-generation traces (one per run). Each algorithm
    keeps its own length: GA and MA finish at different generation counts because
    local search spends evaluations, and the budget, not the generation count,
    is what they share.
    """
    colors = {"GA": "#2563eb", "MA": "#dc2626", "GA-rand": "#60a5fa",
              "MA-rand": "#f87171", "MA-unguided": "#f59e0b", "RS": "#6b7280"}
    drawn = []
    for name, runs in curves.items():
        n = min(len(r) for r in runs)
        arr = np.array([r[:n] for r in runs], dtype=float)
        x = np.arange(n)
        m = arr.mean(axis=0)
        sd = arr.std(axis=0, ddof=1) if len(runs) > 1 else np.zeros(n)
        ax.plot(x, m, color=colors.get(name), lw=1.8, label=f"{name} ({len(runs)} runs)")
        ax.fill_between(x, m - sd, m + sd, color=colors.get(name), alpha=0.12)
        drawn.append((name, x, m, sd, colors.get(name)))
    ax.set_xlabel("generation")
    ax.set_ylabel("best fitness so far")
    ax.set_title(title, fontsize=9)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="lower right")

    # both methods are close to their final fitness within the first ~100
    # generations, so the whole-run axis hides the interesting part: add a
    # zoom on the opening generations when the run is much longer than that.
    longest = max((d[1][-1] for d in drawn if len(d[1])), default=0)
    zoom = 150
    if longest > 3 * zoom:
        ins = ax.inset_axes([0.42, 0.24, 0.55, 0.46])
        for name, x, m, sd, col in drawn:
            k = min(len(x), zoom + 1)
            ins.plot(x[:k], m[:k], color=col, lw=1.4)
            ins.fill_between(x[:k], m[:k] - sd[:k], m[:k] + sd[:k], color=col, alpha=0.12)
        ins.set_xlim(0, zoom)
        lo = min(d[2][0] for d in drawn)
        hi = max(d[2][:zoom + 1].max() for d in drawn)
        pad = (hi - lo) * 0.06
        ins.set_ylim(lo - pad, hi + pad)
        ins.tick_params(labelsize=7, length=2)
        ins.grid(alpha=0.25)
        ins.set_title(f"first {zoom} generations", fontsize=7.5)
        for side in ("top", "right"):
            ins.spines[side].set_visible(True)
            ins.spines[side].set_linewidth(0.7)


_SERIES_COLORS = {"GA": "#2563eb", "MA": "#dc2626", "GA-rand": "#60a5fa",
                  "MA-rand": "#f87171", "MA-unguided": "#f59e0b", "RS": "#6b7280"}


def draw_one_method(ax, name, runs, title):
    """Draw a single method's mean curve on its own Axes, one plot per method, so
    the GA and the MA are never read off the same set of axes."""
    color = _SERIES_COLORS.get(name, "#374151")
    n = min(len(r) for r in runs)
    arr = np.array([r[:n] for r in runs], dtype=float)
    x = np.arange(n)
    m = arr.mean(axis=0)
    sd = arr.std(axis=0, ddof=1) if len(runs) > 1 else np.zeros(n)
    ax.plot(x, m, color=color, lw=1.9, label=f"{name} ({len(runs)} runs)")
    ax.fill_between(x, m - sd, m + sd, color=color, alpha=0.14,
                    label="mean +/- 1 std")
    ax.set_xlabel("generation")
    ax.set_ylabel("best fitness so far")
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="lower right")


def plot_convergence_generations(curves, path, title):
    """One figure per terrain with the two methods as separate plots (GA panel,
    MA panel) plus a third panel that puts them together for comparison."""
    fig, axes = plt.subplots(1, 3, figsize=(13.4, 4.0), dpi=130,
                             gridspec_kw={"width_ratios": [1, 1, 1.2]})
    head = title.split("\n")[0]
    for ax, name in zip(axes[:2], ("GA", "MA")):
        if name in curves:
            draw_one_method(ax, name, curves[name], f"{name} alone")
        else:
            ax.axis("off")
    draw_convergence_generations(axes[2], curves, "GA and MA together")
    fig.suptitle(head, fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path)
    plt.close(fig)


def plot_sensitivity(arms, method, path, title):
    """Fitness on its own row, coverage and sensors underneath, all three on axes
    zoomed to the range of the arms (except the sensor count, which starts at
    zero), with a dotted line at the baseline mean so every arm reads directly as
    a difference from the baseline. A bar chart would need a truncated axis to
    show the differences; a dot plot does not.

    arms: list of (label, dict of metrics) in the order to draw, baseline first.
    """
    n = len(arms)
    y = np.arange(n)[::-1]
    labels = [a[0] for a in arms]
    fig = plt.figure(figsize=(8.6, 6.9), dpi=150)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.55, 1.0], hspace=0.34, wspace=0.10,
                          left=0.245, right=0.985, top=0.92, bottom=0.135)
    axf = fig.add_subplot(gs[0, :])
    axc = fig.add_subplot(gs[1, 0], sharey=axf)
    axs = fig.add_subplot(gs[1, 1], sharey=axf)
    panels = [(axf, "fitness", "fitness (axis zoomed to the arms)", 1.0, True),
              (axc, "coverage", "coverage % (axis zoomed)", 100.0, False),
              (axs, "sensors", "sensors", 1.0, False)]
    for ax, key, name, scale, show_labels in panels:
        m = np.array([a[1][key][0] * scale for a in arms])
        sd = np.array([a[1][key][1] * scale for a in arms])
        base = m[0]
        colors = ["#111827"] + ["#2563eb" if v > base else ("#dc2626" if v < base else "#6b7280")
                                for v in m[1:]]
        ax.axvline(base, color="#111827", lw=0.9, ls=(0, (3, 2)), zorder=1)
        ax.errorbar(m, y, xerr=sd, fmt="none", ecolor="#9ca3af", elinewidth=1.1,
                    capsize=2.5, zorder=2)
        ax.scatter(m, y, s=46, c=colors, zorder=3, linewidths=0)
        if key == "sensors":
            ax.set_xlim(0, float(np.max(m + sd)) * 1.10)
        else:
            lo, hi = float(np.min(m - sd)), float(np.max(m + sd))
            pad = (hi - lo) * 0.18
            ax.set_xlim(lo - pad, hi + pad * 1.7)
        if show_labels:
            ax.set_yticks(y)
            ax.set_yticklabels(labels, fontsize=8.5)
        else:
            ax.tick_params(labelleft=False)
        ax.set_xlabel(name, fontsize=9)
        ax.tick_params(axis="x", labelsize=8.5)
        ax.grid(alpha=0.25, axis="x")
        if key == "fitness":
            span = ax.get_xlim()[1] - ax.get_xlim()[0]
            for v, d, yy in zip(m[1:], sd[1:], y[1:]):
                if abs(v - base) < 2:
                    continue
                ax.annotate(f"{v - base:+.0f}", (v + d + 0.015 * span, yy),
                            ha="left", va="center", fontsize=7.5, color="#374151")
            ax.set_title(f"{title}: mean and 1 std over 5 seeds, dotted line = baseline",
                         fontsize=10)
    handles = [Line2D([], [], marker="o", ls="", color="#111827", label="baseline arm"),
               Line2D([], [], marker="o", ls="", color="#2563eb", label="better than the baseline"),
               Line2D([], [], marker="o", ls="", color="#dc2626", label="worse than the baseline"),
               Line2D([], [], marker="o", ls="", color="#6b7280", label="equal to the baseline")]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=8.5)
    fig.savefig(path)
    plt.close(fig)
