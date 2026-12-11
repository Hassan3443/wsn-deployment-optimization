"""Report diagrams: system block diagram, GA flowchart, MA local-search
flowchart, use-case diagram and the state/action representation.

Drawn with matplotlib so they match the figures: same palette, same font,
300 dpi PNG. Nothing here imports the project, so the diagrams can be rebuilt
on any machine with matplotlib.

Usage: python experiments/make_diagrams.py
Writes images/diagram_*.png
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon, Ellipse, Circle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "images")

INK = "#111827"
INK2 = "#4B5563"
MUTED = "#6B7280"
ACCENT = "#2563EB"
ACCENT_BG = "#EFF6FF"
GREY_BG = "#F3F4F6"
BORDER = "#9CA3AF"
WARM = "#B45309"
WARM_BG = "#FEF3C7"
OK = "#15803D"
OK_BG = "#DCFCE7"

matplotlib.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "text.color": INK,
    "figure.facecolor": "white", "savefig.facecolor": "white",
})


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100 * h / w)
    ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1)
    return fig, ax


def box(ax, x, y, w, h, text, fc="white", ec=BORDER, fs=8.2, bold=False,
        rounded=0.9, lw=1.0, tc=INK):
    """Box given in canvas units, centred on (x, y)."""
    p = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                       boxstyle=f"round,pad=0,rounding_size={rounded}",
                       fc=fc, ec=ec, lw=lw, zorder=2)
    ax.add_patch(p)
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=tc,
            fontweight="bold" if bold else "normal", zorder=3, linespacing=1.35)
    return (x, y, w, h)


def diamond(ax, x, y, w, h, text, fs=8.0):
    pts = [(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)]
    ax.add_patch(Polygon(pts, closed=True, fc=WARM_BG, ec=WARM, lw=1.0, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=3,
            linespacing=1.3)
    return (x, y, w, h)


def arrow(ax, p1, p2, label=None, rad=0.0, color=INK2, ls="-", lw=1.1,
          lx=0.0, ly=0.0, fs=7.4, tc=MUTED):
    a = FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=9,
                        connectionstyle=f"arc3,rad={rad}", color=color, lw=lw,
                        linestyle=ls, shrinkA=2, shrinkB=2, zorder=1)
    ax.add_patch(a)
    if label:
        mx, my = (p1[0] + p2[0]) / 2 + lx, (p1[1] + p2[1]) / 2 + ly
        ax.text(mx, my, label, fontsize=fs, color=tc, ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=1.2), zorder=4)


def edge(b, side, dx=0.0, dy=0.0):
    """Point on the edge of a box returned by box()."""
    x, y, w, h = b
    return {"r": (x + w / 2 + dx, y + dy), "l": (x - w / 2 - dx, y + dy),
            "t": (x + dx, y + h / 2 + dy), "b": (x + dx, y - h / 2 - dy)}[side]


def sq(ax, x, y, on):
    ax.add_patch(FancyBboxPatch((x, y), 5.4, 5.4, boxstyle="round,pad=0,rounding_size=0.5",
                                fc=ACCENT if on else "white",
                                ec=ACCENT if on else BORDER, lw=0.9, zorder=3))


CAPTIONS = os.environ.get("WSN_DIAGRAM_CAPTIONS", "1") != "0"


def caption(ax, text, y=2.2, fs=8.0):
    """Caption strip drawn inside the image. Set WSN_DIAGRAM_CAPTIONS=0 to
    suppress it, for when the caption is typeset under the figure instead."""
    if not CAPTIONS:
        return
    ax.text(50, y, text, ha="center", va="center", fontsize=fs, color=MUTED)


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=300, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    print("wrote", os.path.relpath(path, ROOT))



# ---------------------------------------------------------------- fig 1: system
def diagram_system():
    fig, ax = canvas(10, 5.0)
    y1, y2 = 34, 10
    b_in = box(ax, 10, y1, 17, 13, "Inputs\nterrain A / B / C,\nseed, parameters", fc=GREY_BG)
    b_t = box(ax, 29.5, y1, 19, 13, "Terrain model\n100 x 100 grid, obstacles,\nbase station,\nprecomputed coverage", fc=GREY_BG, fs=7.8)
    b_e = box(ax, 50, y1, 18, 13, "Encoding\n80 candidate slots:\nposition + active flag", fc=ACCENT_BG, ec=ACCENT)
    b_f = box(ax, 70, y1, 18, 13, "Fitness\n2 x covered cells\n- active sensors\n- 3 x disconnected", fc=ACCENT_BG, ec=ACCENT)
    b_g = box(ax, 89.5, y1, 19, 13, "GA loop\nselection, crossover,\nmutation, repair,\nsurvivors", fc=ACCENT_BG, ec=ACCENT)
    b_m = box(ax, 66, y2, 26, 13, "MA local search\n(every 5th offspring)\ncoverage-hole repair,\ncomponent repair", fc=OK_BG, ec=OK, fs=7.8)
    b_r = box(ax, 90, y2, 18, 13, "Results\ndeployment map,\nfitness curve, metrics", fc=GREY_BG, fs=7.8)

    arrow(ax, edge(b_in, "r"), edge(b_t, "l"))
    arrow(ax, edge(b_t, "r"), edge(b_e, "l"))
    arrow(ax, edge(b_e, "r"), edge(b_f, "l"))
    arrow(ax, edge(b_f, "r"), edge(b_g, "l"))
    arrow(ax, (89.5, 27.5), (90, 16.5))
    arrow(ax, (85, 27.5), (78, 16.5), label="offspring", lx=1.6, ly=1.4, fs=7.0)
    arrow(ax, (66, 16.5), (66, 27.5), label="repaired\nindividual", lx=-5.6, ly=0.4, fs=7.0)
    a = FancyArrowPatch((88, 40.5), (71, 40.5), arrowstyle="-|>", mutation_scale=9,
                        connectionstyle="arc3,rad=0.55", color=INK2, lw=1.1, zorder=4)
    ax.add_patch(a)
    ax.text(79.5, 46.2, "evaluate each new individual", fontsize=7.2, color=MUTED,
            ha="center")
    caption(ax, "System block diagram. Fitness evaluation is the only way into the search; the MA branch "
                "is the GA loop plus a local search that hands repaired offspring back.", 1.6, fs=7.6)
    save(fig, "diagram_system.png")


# ------------------------------------------------------------- fig 2: GA flowchart
def diagram_ga():
    fig, ax = canvas(7.4, 10.0)
    x = 33
    b0 = box(ax, x, 122, 38, 8, "Start\nparameters read from the GUI", fc=GREY_BG)
    b1 = box(ax, x, 109, 44, 10, "Initialise population\n30 individuals, 45 of 80 slots active,\njittered grid, obstacles repaired")
    b2 = box(ax, x, 95, 42, 8.5, "Evaluate population\n(each evaluation counts toward the budget)", fc=ACCENT_BG, ec=ACCENT)
    d1 = diamond(ax, x, 81, 40, 12, "evaluation budget\nleft?")
    b3 = box(ax, x, 64, 40, 8.5, "Elitism: copy the 2 best\ninto the next generation")
    b4 = box(ax, x, 51, 40, 8.5, "Tournament selection\n2 parents, k = 3")
    b5 = box(ax, x, 38, 40, 8.5, "Uniform crossover\np = 0.9, per slot")
    b6 = box(ax, x, 25, 44, 10, "Mutation\njitter p = 0.15 (+-3 cells per slot)\nadd/remove p = 0.03 per slot")
    b7 = box(ax, x, 11, 44, 10, "Repair\nsensors inside obstacles move to\nthe nearest free cell")
    b8 = box(ax, 83, 81, 28, 9, "Return the best\nindividual seen", fc=WARM_BG, ec=WARM)
    b9 = box(ax, 83, 68, 28, 7.5, "Stop", fc=GREY_BG)

    for a, b in ((b0, b1), (b1, b2), (b2, d1), (d1, b3), (b3, b4), (b4, b5), (b5, b6), (b6, b7)):
        arrow(ax, edge(a, "b"), edge(b, "t"))
    arrow(ax, edge(d1, "r"), edge(b8, "l"), label="no", ly=1.6)
    arrow(ax, edge(b8, "b"), edge(b9, "t"))
    arrow(ax, edge(d1, "b"), edge(b3, "t"), label="yes", lx=3.2)
    # generation loop back to the evaluation
    poly(ax, [(11, 11), (5, 11), (5, 95)])
    arrow(ax, (5, 95), (12, 95))
    ax.text(3.2, 52, "next generation", fontsize=7.4, color=MUTED, rotation=90,
            ha="center", va="center")
    # the MA hook sits between the mutation/repair step and the evaluation
    box(ax, 83, 11, 28, 11, "MA only: local search\non every 5th offspring,\nthen back to the\nevaluation (Fig. 3)",
        fc=OK_BG, ec=OK, fs=7.2)
    arrow(ax, (55, 11), (69, 11), ls=(0, (3, 2)), color=OK)
    caption(ax, "GA flowchart. Survivors are elitist truncation: two unchanged elites plus the offspring "
                "that filled the rest of the population.", 1.4, fs=7.6)
    save(fig, "diagram_ga_flow.png")


def poly(ax, pts, color=INK2, lw=1.1):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw,
            zorder=1, solid_capstyle="round")


# ------------------------------------------------------ fig 3: MA local search
def diagram_ma():
    fig, ax = canvas(7.4, 10.6)
    x = 30
    b0 = box(ax, x, 134, 48, 9, "Enter from the GA: one offspring\nand its fitness", fc=GREY_BG)
    b1 = box(ax, x, 121, 44, 8, "8 repair rounds per call (LS_ROUNDS)")
    d1 = diamond(ax, x, 107, 40, 12, "random draw\n< 0.5 ?")
    b2 = box(ax, 28, 90, 40, 14, "Coverage repair\npick an uncovered free cell, then\neither switch a spare sensor on at\nthe hole, or nudge the nearest\nsensor 2-4 cells towards it", fs=7.0)
    b3 = box(ax, 78, 90, 38, 14, "Connectivity repair\nfind the components, pick an\nisolated one, nudge its sensor\nclosest to the base component\ntowards it", fs=7.0)
    d2 = diamond(ax, x, 70, 40, 12, "did the repair\nchange anything?")
    b4 = box(ax, 78, 70, 38, 9, "skip: no evaluation spent", fs=7.4)
    b5 = box(ax, x, 54, 44, 9, "Evaluate the candidate\n(one evaluation from the budget)", fc=ACCENT_BG, ec=ACCENT, fs=7.8)
    b6 = box(ax, x, 40, 46, 11, "Keep it only if the fitness improves. A kept\nrepair is written back into the individual,\nso the new coordinates are inherited.", fs=7.0)
    d3 = diamond(ax, x, 24, 38, 11, "8 rounds done?")
    b7 = box(ax, x, 10, 48, 8, "Return the improved individual to the GA", fc=OK_BG, ec=OK, fs=7.8)

    arrow(ax, edge(b0, "b"), edge(b1, "t"))
    arrow(ax, edge(b1, "b"), edge(d1, "t"))
    poly(ax, [(x, 101), (x, 98.5)])
    poly(ax, [(28, 98.5), (78, 98.5)])
    arrow(ax, (28, 98.5), (28, 97))
    arrow(ax, (78, 98.5), (78, 97))
    ax.text(24.5, 100.2, "50%", fontsize=6.8, color=MUTED, ha="center")
    ax.text(81.5, 100.2, "50%", fontsize=6.8, color=MUTED, ha="center")
    poly(ax, [(28, 83), (28, 80.5), (78, 80.5), (78, 83)])
    arrow(ax, (x, 80.5), (x, 76))
    arrow(ax, edge(d2, "r"), edge(b4, "l"), label="no", ly=1.6)
    arrow(ax, edge(d2, "b"), edge(b5, "t"), label="yes", lx=3.2)
    arrow(ax, edge(b5, "b"), edge(b6, "t"))
    arrow(ax, edge(b6, "b"), edge(d3, "t"))
    arrow(ax, edge(d3, "b"), edge(b7, "t"), label="yes", lx=3.2)
    arrow(ax, edge(d3, "l"), (3, 24))
    poly(ax, [(3, 24), (3, 107)])
    arrow(ax, (3, 107), (10, 107))
    ax.text(1.4, 64, "next round", fontsize=7.2, color=MUTED, rotation=90,
            ha="center", va="center")
    # the skip path also moves on to the next round
    poly(ax, [(78, 65.5), (78, 24)])
    arrow(ax, (78, 24), (49, 24))
    ax.text(80.5, 45, "next round", fontsize=6.8, color=MUTED, ha="left")
    caption(ax, "MA local-search flowchart. Every repair is one candidate change to one individual, priced "
                "in the same fitness evaluations the GA spends.", 2.0, fs=7.6)
    save(fig, "diagram_ma_flow.png")


# ------------------------------------------------------------- fig 4: use case
def diagram_usecase():
    fig, ax = canvas(9.0, 6.4)
    ax.add_patch(FancyBboxPatch((24, 4), 68, 60, boxstyle="round,pad=0,rounding_size=1.2",
                                fc="#FCFCFD", ec=BORDER, lw=1.0))
    ax.text(58, 60.5, "WSN Deployment Optimiser (gui.py)", ha="center", fontsize=8.4,
            color=INK2)
    cases = [("Choose terrain (A / B / C)", 54), ("Set search parameters", 45),
             ("Run the GA", 36), ("Run the MA", 27), ("View the deployment map", 18),
             ("View the fitness curve and metrics", 9)]
    axa = 10
    ax.add_patch(Circle((axa, 38), 2.3, fc="white", ec=INK2, lw=1.1, zorder=2))
    ax.plot([axa, axa], [35.7, 27.5], color=INK2, lw=1.1)
    ax.plot([axa - 4.2, axa + 4.2], [32.5, 32.5], color=INK2, lw=1.1)
    ax.plot([axa, axa - 3.8], [27.5, 21], color=INK2, lw=1.1)
    ax.plot([axa, axa + 3.8], [27.5, 21], color=INK2, lw=1.1)
    ax.text(axa, 18, "Student\n(marker)", ha="center", va="top", fontsize=7.8, color=INK2)
    for text, y in cases:
        ax.add_patch(Ellipse((58, y), 42, 7.0, fc=ACCENT_BG, ec=ACCENT, lw=0.9, zorder=2))
        ax.text(58, y, text, ha="center", va="center", fontsize=7.4, zorder=3)
        ax.plot([axa + 4.3, 37], [32.5, y], color=INK2, lw=0.9, zorder=1)
    caption(ax, "Use-case diagram: what the user can do with the tool, from the user's side.", 1.4, fs=7.6)
    save(fig, "diagram_usecase.png")


# ------------------------------------------- fig 5: state / action representation
def diagram_encoding():
    fig, ax = canvas(10, 6.4)
    ax.text(2, 61, "One individual: a fixed pool of 80 candidate slots", fontsize=9.5,
            color=INK, fontweight="bold", va="center")
    x0, y0, s, gap = 4, 46, 5.0, 1.6
    pattern = [1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 1, 0]
    for i, on in enumerate(pattern):
        x = x0 + i * (s + gap)
        ax.add_patch(FancyBboxPatch((x, y0), s, s, boxstyle="round,pad=0,rounding_size=0.5",
                                    fc=ACCENT if on else "white",
                                    ec=ACCENT if on else BORDER, lw=0.9, zorder=2))
        ax.text(x + s / 2, y0 - 2.8, str(i), fontsize=5.8, color=MUTED, ha="center")
    ax.text(x0 + len(pattern) * (s + gap) + 0.5, y0 + s / 2, "...  slots 12-79  ...",
            fontsize=7.2, color=MUTED, va="center")
    ax.text(2, 38, "slot k stores  pos[k] = (x, y), an integer cell on the 100 x 100 grid,  and  "
                   "active[k] in {0, 1}.", fontsize=7.6, color=INK2, va="center")
    ax.text(2, 33, "Filled slot = sensor switched on. The pool size is fixed at 80, so crossover never "
                   "has to match variable-length strings;", fontsize=7.6, color=INK2, va="center")
    ax.text(2, 29, "the number of active sensors is free, which is what the count term in the fitness "
                   "pays for.", fontsize=7.6, color=INK2, va="center")

    ax.text(6, 21, "add", fontsize=8.8, color=INK, fontweight="bold", va="center")
    ax.text(38, 21, "remove", fontsize=8.8, color=INK, fontweight="bold", va="center")
    ax.text(70, 21, "move", fontsize=8.8, color=INK, fontweight="bold", va="center")
    # add: off -> on
    sq(ax, 8, 10, False); sq(ax, 18, 10, True)
    arrow(ax, (14, 12.5), (17.2, 12.5))
    ax.text(13, 3.4, "an inactive slot is switched\non at a free cell\n(add/remove p = 0.03)",
            fontsize=6.4, color=MUTED, ha="center", va="center", linespacing=1.3)
    # remove: on -> off
    sq(ax, 40, 10, True); sq(ax, 50, 10, False)
    arrow(ax, (46, 12.5), (49.2, 12.5))
    ax.text(45, 3.4, "an active slot is switched off\n(add/remove p = 0.03)",
            fontsize=6.4, color=MUTED, ha="center", va="center", linespacing=1.3)
    # move: jitter by up to three cells
    ax.add_patch(FancyBboxPatch((71, 10), 5.4, 5.4, boxstyle="round,pad=0,rounding_size=0.5",
                                fc="white", ec=ACCENT, lw=0.8, ls=(0, (2, 2)), zorder=2))
    sq(ax, 80.5, 12.2, True)
    arrow(ax, (77.2, 12.7), (80.0, 13.6), rad=-0.2)
    ax.text(76.5, 3.4, "the cell is jittered by up to\n3 cells per axis (p = 0.15)",
            fontsize=6.4, color=MUTED, ha="center", va="center", linespacing=1.3)
    caption(ax, "State and action representation: the three moves the search can apply to one individual. "
                "Dashed outline = where the sensor was.", 0.4, fs=7.4)
    save(fig, "diagram_encoding.png")


if __name__ == "__main__":
    diagram_system()
    diagram_ga()
    diagram_ma()
    diagram_usecase()
    diagram_encoding()
