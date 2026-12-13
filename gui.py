"""Basic GUI for the WSN deployment optimisation project (GA and MA)."""

import queue
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont

import numpy as np
import matplotlib

matplotlib.use("TkAgg")
from matplotlib.colors import ListedColormap
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Circle
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from wsn.run_single import DEFAULTS, run_one, validate

C = dict(
    bg="#F3F4F6",
    surface="#FFFFFF",
    surface2="#F9FAFB",
    text="#111827",
    text2="#6B7280",
    text3="#9CA3AF",
    border="#E5E7EB",
    border2="#D1D5DB",
    accent="#2563EB",
    accent_h="#1D4ED8",
    accent_p="#1E40AF",
    accent_dis="#93C5FD",
    ok="#15803D",
    ok_bg="#DCFCE7",
    warn="#B45309",
    warn_bg="#FEF3C7",
    plot_cov="#BBE5C8",
    plot_unc="#F9FAFB",
    plot_obs="#4B5563",
    plot_link="#94A3B8",
    plot_base="#DC2626",
)

LABELS = {
    "seed": "Random seed",
    "pop_size": "Population size",
    "budget": "Evaluation budget",
    "tournament": "Tournament size",
    "cx_rate": "Crossover rate (0-1)",
    "elite": "Elitism (kept unchanged)",
    "mut_pos": "Coordinate jitter rate",
    "mut_toggle": "Add/remove sensor rate",
    "rs": "Sensing range rs",
    "rc": "Communication range rc",
    "n_max": "Sensor pool size",
    "n_start": "Initial grid sensors",
    "ls_every": "Search every N offspring",
    "ls_rounds": "Repairs per call",
    "terrain": "Terrain",
    "method": "Method",
    "survivor": "Survivor selection",
}
ENTRY_KEYS = [
    "seed",
    "pop_size",
    "budget",
    "tournament",
    "cx_rate",
    "elite",
    "mut_pos",
    "mut_toggle",
    "rs",
    "rc",
    "n_max",
    "n_start",
    "ls_every",
    "ls_rounds",
]
SECTIONS = [
    ("Setup", ["terrain", "method", "seed"]),
    ("Evolution", ["pop_size", "budget", "tournament", "cx_rate", "survivor", "elite"]),
    ("Mutation", ["mut_pos", "mut_toggle"]),
    ("Network", ["rs", "rc", "n_max", "n_start"]),
    ("Memetic", ["ls_every", "ls_rounds"]),
]
MEMETIC_KEYS = ["ls_every", "ls_rounds"]


def pick_family(root):
    """First font of the preferred list that this OS actually has."""
    have = set(tkfont.families(root))

    for f in ("Segoe UI", "Helvetica Neue", "Inter", "Ubuntu", "Noto Sans", "DejaVu Sans"):
        if f in have:
            return f

    return tkfont.nametofont("TkDefaultFont").actual("family")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("WSN deployment optimisation - GA and Memetic Algorithm")
        self.geometry("1280x840")
        self.minsize(1180, 760)
        self.configure(background=C["bg"])

        self.FAM = pick_family(self)
        self.F = dict(
            title=(self.FAM, -20, "bold"),
            sub=(self.FAM, -12),
            section=(self.FAM, -11, "bold"),
            label=(self.FAM, -13),
            value=(self.FAM, -13),
            metric=(self.FAM, -32, "bold"),
            unit=(self.FAM, -13),
            cap=(self.FAM, -11),
            sec_val=(self.FAM, -13, "bold"),
            button=(self.FAM, -13, "bold"),
        )
        self._init_plot_style()

        self.entries, self.vars, self.widgets = {}, {}, {}
        self.q = queue.Queue()
        self.last_result = None
        self._t0 = None

        self._init_style()
        self._build()
        self.after(100, self._poll)

    def _init_plot_style(self):
        matplotlib.rcParams.update(
            {
                "font.family": [self.FAM, "DejaVu Sans"],
                "font.size": 9,
                "figure.dpi": 100,
                "figure.facecolor": C["surface"],
                "figure.constrained_layout.use": True,
                "axes.facecolor": C["surface"],
                "axes.edgecolor": C["border2"],
                "axes.linewidth": 0.8,
                "axes.spines.top": False,
                "axes.spines.right": False,
                "axes.labelcolor": C["text2"],
                "axes.labelsize": 9,
                "axes.labelpad": 6,
                "axes.grid": True,
                "axes.grid.axis": "y",
                "axes.axisbelow": True,
                "grid.color": "#EEF0F3",
                "grid.linewidth": 0.8,
                "xtick.color": C["text2"],
                "ytick.color": C["text2"],
                "xtick.labelsize": 8,
                "ytick.labelsize": 8,
                "xtick.major.size": 3,
                "ytick.major.size": 0,
                "xtick.major.width": 0.8,
                "text.color": C["text"],
                "lines.linewidth": 1.8,
                "lines.markersize": 5,
                "legend.frameon": False,
                "legend.fontsize": 8,
            }
        )

    def _init_style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        self.option_add("*TCombobox*Listbox.font", self.F["value"])
        self.option_add("*TCombobox*Listbox.background", C["surface"])
        self.option_add("*TCombobox*Listbox.selectBackground", C["accent"])
        self.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")

        s.configure(
            ".",
            font=self.F["label"],
            background=C["bg"],
            foreground=C["text"],
            bordercolor=C["border"],
            focuscolor=C["bg"],
        )
        s.configure("TFrame", background=C["bg"])
        s.configure("TSeparator", background=C["border"])
        s.configure("Title.TLabel", background=C["surface"], font=self.F["title"])
        s.configure(
            "Sub.TLabel", background=C["surface"], font=self.F["sub"], foreground=C["text2"]
        )
        s.configure("Card.TLabel", background=C["surface"], font=self.F["label"])
        s.configure(
            "Section.TLabel", background=C["surface"], font=self.F["section"], foreground=C["text2"]
        )
        s.configure(
            "Cap.TLabel", background=C["surface"], font=self.F["cap"], foreground=C["text2"]
        )

        for name in ("Field.TEntry", "Field.TCombobox"):
            s.configure(
                name,
                fieldbackground=C["surface"],
                foreground=C["text"],
                bordercolor=C["border2"],
                lightcolor=C["border2"],
                darkcolor=C["border2"],
                padding=(8, 2),
                relief="flat",
            )
            s.map(
                name,
                bordercolor=[("focus", C["accent"])],
                lightcolor=[("focus", C["accent"])],
                darkcolor=[("focus", C["accent"])],
                fieldbackground=[("disabled", C["surface2"])],
                foreground=[("disabled", C["text3"])],
            )
        s.configure(
            "Field.TCombobox", arrowsize=14, arrowcolor=C["text2"], background=C["surface2"]
        )
        s.map(
            "Field.TCombobox",
            fieldbackground=[("readonly", C["surface"]), ("disabled", C["surface2"])],
            selectbackground=[("readonly", C["surface"])],
            selectforeground=[("readonly", C["text"])],
            arrowcolor=[("disabled", C["text3"])],
        )

        s.layout(
            "Seg.TRadiobutton",
            [
                (
                    "Radiobutton.padding",
                    {"sticky": "nswe", "children": [("Radiobutton.label", {"sticky": "nswe"})]},
                )
            ],
        )
        s.configure(
            "Seg.TRadiobutton",
            background=C["surface2"],
            foreground=C["text"],
            font=self.F["label"],
            bordercolor=C["border2"],
            padding=(0, 4),
            anchor="center",
            relief="flat",
        )
        s.map(
            "Seg.TRadiobutton",
            background=[
                ("selected", C["accent"]),
                ("active", C["border"]),
                ("disabled", C["surface2"]),
            ],
            foreground=[("selected", "#FFFFFF"), ("disabled", C["text3"])],
        )

        s.configure(
            "Accent.TButton",
            background=C["accent"],
            foreground="#FFFFFF",
            font=self.F["button"],
            padding=(16, 8),
            borderwidth=0,
            relief="flat",
        )
        s.map(
            "Accent.TButton",
            background=[
                ("disabled", C["accent_dis"]),
                ("pressed", C["accent_p"]),
                ("active", C["accent_h"]),
            ],
            foreground=[("disabled", "#FFFFFF")],
        )
        s.configure(
            "Quiet.TButton",
            background=C["surface"],
            foreground=C["text"],
            font=self.F["button"],
            padding=(16, 8),
            bordercolor=C["border2"],
            relief="flat",
        )
        s.map(
            "Quiet.TButton",
            background=[("active", C["surface2"])],
            foreground=[("disabled", C["text3"])],
        )

    def _card(self, parent):
        """ttk.Frame cannot draw a reliable 1px border in clam: use tk.Frame."""

        return tk.Frame(
            parent,
            bg=C["surface"],
            highlightthickness=1,
            highlightbackground=C["border"],
            highlightcolor=C["border"],
        )

    def _build(self):
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._build_header()

        body = tk.Frame(self, bg=C["bg"])
        body.grid(row=2, column=0, sticky="nsew", padx=16, pady=16)
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, minsize=372, weight=0)
        body.grid_columnconfigure(1, weight=1)

        sidebar = self._card(body)
        sidebar.grid(row=0, column=0, sticky="nsew")
        self._build_sidebar(sidebar)

        right = tk.Frame(body, bg=C["bg"])
        right.grid(row=0, column=1, sticky="nsew", padx=(16, 0))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        results = self._card(right)
        results.grid(row=0, column=0, sticky="ew")
        self._build_results(results)

        canvases = self._card(right)
        canvases.grid(row=1, column=0, sticky="nsew", pady=(16, 0))
        self._build_canvases(canvases)

    def _build_header(self):
        header = tk.Frame(self, bg=C["surface"], height=56)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)

        left = tk.Frame(header, bg=C["surface"])
        left.grid(row=0, column=0, sticky="w", padx=24, pady=8)
        ttk.Label(left, text="WSN Deployment Optimiser", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            left, text="Genetic Algorithm and Memetic Algorithm - AI310/CS361", style="Sub.TLabel"
        ).pack(anchor="w")

        actions = tk.Frame(header, bg=C["surface"])
        actions.grid(row=0, column=2, sticky="e", padx=24)
        self.run_button = ttk.Button(
            actions, text="Run optimisation", style="Accent.TButton", command=self.run
        )
        self.run_button.pack(side="left")
        self.reset_button = ttk.Button(
            actions, text="Reset", style="Quiet.TButton", width=8, command=self.reset
        )
        self.reset_button.pack(side="left", padx=(8, 0))

        self.status_var = tk.StringVar(value="Ready")
        self.chip = tk.Label(
            actions,
            textvariable=self.status_var,
            bg=C["surface2"],
            fg=C["text2"],
            font=self.F["cap"],
            padx=10,
            pady=4,
        )
        self.chip.pack(side="left", padx=(16, 0))

        tk.Frame(self, bg=C["border"], height=1).grid(row=1, column=0, sticky="ew")

    def _section_header(self, parent, row, text):
        holder = tk.Frame(parent, bg=C["surface"])
        holder.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(5, 3))
        holder.grid_columnconfigure(1, weight=1)
        ttk.Label(holder, text=text.upper(), style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Separator(holder, orient="horizontal").grid(row=0, column=1, sticky="ew", padx=(12, 0))

    def _build_sidebar(self, card):
        inner = tk.Frame(card, bg=C["surface"])
        inner.pack(fill="both", expand=True, padx=16, pady=(14, 10))
        inner.grid_columnconfigure(0, weight=1)
        inner.grid_columnconfigure(1, minsize=142)

        r = 0

        for title, keys in SECTIONS:
            self._section_header(inner, r, title)
            r += 1
            for key in keys:
                self._make_widget(inner, key)
                ttk.Label(inner, text=LABELS[key], style="Card.TLabel").grid(
                    row=r, column=0, sticky="w", pady=1
                )
                self.widgets[key].grid(row=r, column=1, sticky="ew", pady=1, padx=(12, 0))
                r += 1

        ttk.Label(
            card,
            text="Budget is per run and shared by both methods.",
            style="Cap.TLabel",
            wraplength=330,
            justify="left",
        ).pack(fill="x", padx=16, pady=(0, 12))
        self._sync_memetic()

    def _make_widget(self, parent, key):
        if key == "terrain":
            var = tk.StringVar(value=DEFAULTS["terrain"])
            self.vars[key] = var
            w = ttk.Combobox(
                parent,
                textvariable=var,
                values=["A", "B", "C"],
                width=1,
                state="readonly",
                takefocus=0,
                style="Field.TCombobox",
            )
        elif key == "survivor":
            var = tk.StringVar(value=DEFAULTS["survivor"])
            self.vars[key] = var
            w = ttk.Combobox(
                parent,
                textvariable=var,
                values=["generational", "steady"],
                width=1,
                state="readonly",
                takefocus=0,
                style="Field.TCombobox",
            )
        elif key == "method":
            var = tk.StringVar(value=DEFAULTS["method"])
            self.vars[key] = var
            holder = tk.Frame(
                parent, bg=C["surface2"], highlightthickness=1, highlightbackground=C["border2"]
            )
            holder.grid_columnconfigure(0, weight=1)
            holder.grid_columnconfigure(1, weight=1)
            for i, txt in enumerate(("GA", "MA")):
                ttk.Radiobutton(
                    holder, text=txt, value=txt, variable=var, style="Seg.TRadiobutton"
                ).grid(row=0, column=i, sticky="ew")
            var.trace_add("write", lambda *_: self._sync_memetic())
            w = holder
        else:
            w = ttk.Entry(parent, width=1, style="Field.TEntry")
            w.insert(0, str(DEFAULTS[key]))
            self.entries[key] = w
        self.widgets[key] = w

        return w

    def _auto_wrap(self, label):
        """Keep a wrapped caption inside the card when the window shrinks."""
        holder = label.master

        def _resize(event):
            w = max(240, event.width - 2)

            if label.cget("wraplength") != w:
                label.configure(wraplength=w)

        holder.bind("<Configure>", _resize, add="+")

    def _sync_memetic(self):
        """The two local-search fields only mean something for the MA."""

        if "method" not in self.vars or not hasattr(self, "widgets"):
            return
        state = "normal" if self.vars["method"].get() == "MA" else "disabled"

        for key in MEMETIC_KEYS:
            w = self.widgets.get(key)
            if w is not None:
                w.configure(state=state)

    def _build_results(self, card):
        inner = tk.Frame(card, bg=C["surface"])
        inner.pack(fill="both", expand=True, padx=16, pady=(14, 10))
        inner.grid_columnconfigure(0, weight=1)

        top = tk.Frame(inner, bg=C["surface"])
        top.grid(row=0, column=0, sticky="ew")
        top.grid_columnconfigure(0, weight=1)
        self.context_var = tk.StringVar(value="No run yet")
        ttk.Label(top, textvariable=self.context_var, style="Cap.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.pill = tk.Label(
            top, text="", bg=C["surface2"], fg=C["text2"], font=self.F["cap"], padx=8, pady=2
        )
        self.pill.grid(row=0, column=1, sticky="e")
        self.pill.grid_remove()

        tiles = tk.Frame(inner, bg=C["surface"])
        tiles.grid(row=1, column=0, sticky="ew", pady=(8, 8))
        self.tiles = {}
        specs = [
            ("fitness", "FITNESS", C["accent"]),
            ("coverage", "COVERAGE", C["text"]),
            ("connected", "CONNECTED", C["text"]),
            ("sensors", "SENSORS", C["text"]),
        ]

        for i, (key, caption, colour) in enumerate(specs):
            tiles.grid_columnconfigure(i, weight=1, uniform="m")
            tile = tk.Frame(
                tiles,
                bg=C["surface2"],
                height=80,
                highlightthickness=1,
                highlightbackground=C["border"],
            )
            tile.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 12, 0))
            tile.grid_propagate(False)
            tk.Label(tile, text=caption, bg=C["surface2"], fg=C["text2"], font=self.F["cap"]).pack(
                anchor="w", padx=16, pady=(12, 0)
            )
            line = tk.Frame(tile, bg=C["surface2"])
            line.pack(anchor="w", padx=16)
            value = tk.Label(line, text="-", bg=C["surface2"], fg=colour, font=self.F["metric"])
            value.pack(side="left", anchor="s")
            unit = tk.Label(line, text="", bg=C["surface2"], fg=C["text2"], font=self.F["unit"])
            unit.pack(side="left", anchor="s", pady=(0, 5), padx=(2, 0))
            self.tiles[key] = (value, unit)

        strip = tk.Frame(inner, bg=C["surface"])
        strip.grid(row=2, column=0, sticky="ew", pady=(4, 4))
        self.secondary = {}

        for i, (key, caption) in enumerate(
            [
                ("generations", "GENERATIONS"),
                ("evals", "FITNESS EVALS"),
                ("wall", "WALL TIME"),
                ("feasible", "FEASIBLE"),
            ]
        ):
            strip.grid_columnconfigure(i, weight=1, uniform="s")
            cell = tk.Frame(strip, bg=C["surface"])
            cell.grid(row=0, column=i, sticky="w", padx=(0 if i == 0 else 12, 0))
            tk.Label(cell, text=caption, bg=C["surface"], fg=C["text2"], font=self.F["cap"]).pack(
                anchor="w"
            )
            line = tk.Frame(cell, bg=C["surface"])
            line.pack(anchor="w")
            dot = tk.Label(line, text="\u25cf", bg=C["surface"], fg=C["text3"], font=self.F["cap"])
            if key == "feasible":
                dot.pack(side="left", padx=(0, 4))
            value = tk.Label(line, text="-", bg=C["surface"], fg=C["text"], font=self.F["sec_val"])
            value.pack(side="left")
            self.secondary[key] = (value, dot)

        self.params_var = tk.StringVar(value="")
        self.params_label = ttk.Label(
            inner, textvariable=self.params_var, style="Cap.TLabel", wraplength=832, justify="left"
        )
        self.params_label.grid(row=3, column=0, sticky="w", pady=(8, 0))
        self._auto_wrap(self.params_label)

    def _build_canvases(self, card):
        inner = tk.Frame(card, bg=C["surface"])
        inner.pack(fill="both", expand=True, padx=16, pady=(14, 10))
        inner.grid_columnconfigure(0, weight=1, uniform="fig")
        inner.grid_columnconfigure(2, weight=1, uniform="fig")
        inner.grid_rowconfigure(1, weight=1)

        for col, title, caption in (
            (0, "Deployment", "Sensors, links and coverage"),
            (2, "Fitness", "Best fitness per generation"),
        ):
            head = tk.Frame(inner, bg=C["surface"])
            head.grid(row=0, column=col, sticky="w", pady=(0, 8))
            tk.Label(
                head, text=title, bg=C["surface"], fg=C["text"], font=(self.FAM, -13, "bold")
            ).pack(side="left")
            tk.Label(
                head, text="  " + caption, bg=C["surface"], fg=C["text2"], font=self.F["cap"]
            ).pack(side="left")

        ttk.Separator(inner, orient="vertical").grid(row=1, column=1, sticky="ns", padx=16)

        self.fig_map = Figure(figsize=(4.15, 4.25), dpi=100)
        self.ax_map = self.fig_map.add_subplot(111)
        self.canvas_map = FigureCanvasTkAgg(self.fig_map, master=inner)
        self.canvas_map.get_tk_widget().configure(bg=C["surface"], highlightthickness=0, bd=0)
        self.canvas_map.get_tk_widget().grid(row=1, column=0, sticky="nsew")

        self.fig_curve = Figure(figsize=(4.15, 4.25), dpi=100)
        self.ax_curve = self.fig_curve.add_subplot(111)
        self.canvas_curve = FigureCanvasTkAgg(self.fig_curve, master=inner)
        self.canvas_curve.get_tk_widget().configure(bg=C["surface"], highlightthickness=0, bd=0)
        self.canvas_curve.get_tk_widget().grid(row=1, column=2, sticky="nsew")

        for fig, canvas in ((self.fig_map, self.canvas_map), (self.fig_curve, self.canvas_curve)):
            canvas.get_tk_widget().bind(
                "<Configure>", lambda e, fig=fig, canvas=canvas: self._fit_figure(fig, canvas, e)
            )

        self.footnote_var = tk.StringVar(
            value="Coverage counts only sensors that reach the base station. A solution is "
            "feasible when coverage is 100% and every active sensor is connected."
        )
        self.footnote_label = ttk.Label(
            inner,
            textvariable=self.footnote_var,
            style="Cap.TLabel",
            wraplength=832,
            justify="left",
        )
        self.footnote_label.grid(row=2, column=0, columnspan=3, sticky="w", pady=(12, 0))
        self._auto_wrap(self.footnote_label)
        self._draw_empty()

    def _fit_figure(self, fig, canvas, event):
        w, h = max(220, event.width), max(200, event.height)
        cur_w, cur_h = fig.get_size_inches()

        if abs(cur_w * fig.dpi - w) > 2 or abs(cur_h * fig.dpi - h) > 2:
            fig.set_size_inches(w / fig.dpi, h / fig.dpi)
            if fig is self.fig_map:
                self._build_map_legend()
            canvas.draw_idle()

    def _build_map_legend(self):
        handles = getattr(self, "_map_handles", None)

        if not handles:
            return
        self._drop_map_legend()
        width_px = self.fig_map.get_size_inches()[0] * self.fig_map.dpi
        ncol = 5 if width_px >= 370 else 3
        self._leg_map = self.fig_map.legend(
            handles=handles,
            loc="outside lower center",
            ncol=ncol,
            borderaxespad=0,
            handletextpad=0.4,
            columnspacing=1.2,
        )

    def _drop_map_legend(self):
        leg = getattr(self, "_leg_map", None)

        if leg is not None:
            leg.remove()
            self._leg_map = None

    def _draw_empty(self):
        self._drop_map_legend()

        for ax, msg in (
            (self.ax_map, "Run the search to see the deployment"),
            (self.ax_curve, "Run the search to see the fitness curve"),
        ):
            ax.clear()
            ax.grid(False)
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_visible(False)
            ax.text(0.5, 0.5, msg, ha="center", va="center", color=C["text3"], fontsize=9)
        self.canvas_map.draw_idle()
        self.canvas_curve.draw_idle()

    def _draw_map(self, model, ind):
        ax = self.ax_map
        self._drop_map_legend()
        ax.clear()
        ax.grid(False)
        t = model.terrain
        model.coverage(ind)
        cov = (model._scratch & model._coverable).reshape(t.size, t.size)
        grid = np.zeros((t.size, t.size), dtype=int)
        grid[t._blocked] = 2
        grid[cov] = 1
        ax.imshow(
            grid,
            origin="lower",
            interpolation="nearest",
            vmin=0,
            vmax=2,
            cmap=ListedColormap([C["plot_unc"], C["plot_cov"], C["plot_obs"]]),
        )

        pts = model.active_positions(ind)
        nodes = pts + [t.base]

        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                if t.dist(nodes[i], nodes[j]) <= model.rc and t.los(nodes[i], nodes[j]):
                    ax.plot(
                        [nodes[i][0], nodes[j][0]],
                        [nodes[i][1], nodes[j][1]],
                        color=C["plot_link"],
                        lw=0.7,
                        zorder=2,
                    )
        ok = model.reachable(pts)
        xs = [p[0] for p, k in zip(pts, ok) if k]
        ys = [p[1] for p, k in zip(pts, ok) if k]
        ax.scatter(xs, ys, s=22, c=C["accent"], edgecolors="#FFFFFF", linewidths=0.8, zorder=4)
        bad = [(p[0], p[1]) for p, k in zip(pts, ok) if not k]

        if bad:
            ax.scatter(
                [b[0] for b in bad],
                [b[1] for b in bad],
                s=22,
                c=C["warn"],
                edgecolors="#FFFFFF",
                linewidths=0.8,
                zorder=4,
            )
        ax.scatter(
            [t.base[0]],
            [t.base[1]],
            marker="*",
            s=170,
            c=C["plot_base"],
            edgecolors="#FFFFFF",
            linewidths=1,
            zorder=5,
        )

        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])

        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_color(C["border2"])
            spine.set_linewidth(0.8)
        handles = [
            Patch(facecolor=C["plot_cov"], label="covered"),
            Patch(facecolor=C["plot_obs"], label="obstacle"),
            Line2D([], [], marker="o", ls="", ms=5, mfc=C["accent"], mec="#FFFFFF", label="sensor"),
            Line2D([], [], color=C["plot_link"], lw=1, label="link"),
            Line2D(
                [], [], marker="*", ls="", ms=9, mfc=C["plot_base"], mec="#FFFFFF", label="base"
            ),
        ]
        self._map_handles = handles
        self._build_map_legend()
        self.canvas_map.draw_idle()

    def _draw_curve(self, trace, method):
        ax = self.ax_curve
        ax.clear()
        y = np.asarray(trace, dtype=float)
        x = np.arange(len(y))
        ax.plot(x, y, color=C["accent"], lw=1.8)
        ax.fill_between(x, y.min(), y, color=C["accent"], alpha=0.08)
        ax.scatter(
            [x[-1]],
            [y[-1]],
            s=22,
            color=C["accent"],
            edgecolors="#FFFFFF",
            linewidths=0.8,
            zorder=4,
        )
        ax.annotate(
            f"{y[-1]:.0f}",
            (x[-1], y[-1]),
            textcoords="offset points",
            xytext=(-6, 6),
            ha="right",
            fontsize=8,
            color=C["text"],
        )
        ax.set_xlabel("Generation")
        ax.set_ylabel("Fitness")
        ax.grid(axis="y")
        ax.set_xlim(left=0)
        self.canvas_curve.draw_idle()

    def reset(self):
        for key in ENTRY_KEYS:
            self.entries[key].delete(0, "end")
            self.entries[key].insert(0, str(DEFAULTS[key]))
        self.vars["terrain"].set(DEFAULTS["terrain"])
        self.vars["method"].set(DEFAULTS["method"])
        self.vars["survivor"].set(DEFAULTS["survivor"])
        self._sync_memetic()
        self._clear_results()
        self.status_var.set("Ready")
        self.chip.configure(bg=C["surface2"], fg=C["text2"])
        self._draw_empty()

    def _clear_results(self):
        self.context_var.set("No run yet")
        self.pill.configure(text="", bg=C["surface2"], fg=C["text2"])
        self.pill.grid_remove()

        for key, colour in (
            ("fitness", C["accent"]),
            ("coverage", C["text"]),
            ("connected", C["text"]),
            ("sensors", C["text"]),
        ):
            value, unit = self.tiles[key]
            value.configure(text="-", fg=colour)
            unit.configure(text="")

        for key, (value, dot) in self.secondary.items():
            value.configure(text="-")
            dot.configure(fg=C["text3"])
        self.params_var.set("")

    def _collect(self):
        p = {
            "terrain": self.vars["terrain"].get(),
            "method": self.vars["method"].get(),
            "survivor": self.vars["survivor"].get(),
        }

        for key in ENTRY_KEYS:
            raw = self.entries[key].get().strip()
            try:
                p[key] = float(raw) if "." in raw else int(raw)
            except ValueError:
                raise ValueError(f"{LABELS[key]}: '{raw}' is not a number")

        return p

    def run(self):
        if str(self.run_button["state"]) == "disabled":
            return

        try:
            params = self._collect()
        except ValueError as exc:
            messagebox.showerror("Input error", str(exc))
            return
        errs = validate(params)

        if errs:
            messagebox.showerror("Input error", "\n".join(errs))
            return
        self._t0 = time.perf_counter()
        self.run_button.configure(state="disabled", text="Running...")
        self._set_inputs_state("disabled")
        self._clear_results()
        self.context_var.set("Running...")
        self.chip.configure(bg=C["surface2"], fg=C["text2"])
        threading.Thread(target=self._worker, args=(params,), daemon=True).start()

    def _worker(self, params):
        try:
            self.q.put(("done", run_one(**params)))
        except Exception as exc:
            self.q.put(("error", exc))

    def _poll(self):
        try:
            kind, payload = self.q.get_nowait()
        except queue.Empty:
            if self._t0 is not None and str(self.run_button["state"]) == "disabled":
                self.status_var.set(f"Running \u00b7 {time.perf_counter() - self._t0:.1f} s")
            self.after(100, self._poll)
            return
        self._t0 = None
        self.run_button.configure(state="normal", text="Run optimisation")
        self._set_inputs_state("normal")

        if kind == "error":
            self.status_var.set("Failed")
            self.chip.configure(bg=C["warn_bg"], fg=C["warn"])
            messagebox.showerror("Run failed", str(payload))
        else:
            self.show(payload)
        self.after(100, self._poll)

    def _set_inputs_state(self, state):
        for key, w in self.widgets.items():
            if key in MEMETIC_KEYS and self.vars["method"].get() != "MA":
                continue
            if key == "terrain" or key == "survivor":
                w.configure(state="readonly" if state == "normal" else "disabled")
            elif key == "method":
                for child in w.winfo_children():
                    child.configure(state=state)
            else:
                w.configure(state=state)
        self.reset_button.configure(state=state)

    def show(self, res):
        self.last_result = res
        p = res["params"]
        feasible = res["coverage"] >= 1 - 1e-12 and res["connectivity"] >= 1 - 1e-12

        self.context_var.set(f"{p['method']} \u00b7 Terrain {p['terrain']} \u00b7 seed {p['seed']}")
        self.pill.grid()
        self.pill.configure(
            text="Feasible" if feasible else "Not feasible",
            bg=C["ok_bg"] if feasible else C["warn_bg"],
            fg=C["ok"] if feasible else C["warn"],
        )

        value, unit = self.tiles["fitness"]
        value.configure(text=f"{res['fitness']:.0f}", fg=C["accent"])
        unit.configure(text="")
        value, unit = self.tiles["coverage"]
        value.configure(text=f"{res['coverage'] * 100:.1f}", fg=C["text"])
        unit.configure(text="%")
        value, unit = self.tiles["connected"]
        value.configure(text=f"{res['connectivity'] * 100:.0f}", fg=C["text"])
        unit.configure(text="%")
        value, unit = self.tiles["sensors"]
        value.configure(text=f"{res['sensors']}", fg=C["text"])
        unit.configure(text=f"/ {p['n_max']}")

        self.secondary["generations"][0].configure(text=f"{res['generations']}")
        self.secondary["evals"][0].configure(text=f"{res['evaluations']}")
        self.secondary["wall"][0].configure(text=f"{res['seconds']:.1f} s")
        self.secondary["feasible"][0].configure(text="Yes" if feasible else "No")
        self.secondary["feasible"][1].configure(fg=C["ok"] if feasible else C["warn"])

        shown = {k: v for k, v in p.items() if k not in ("method", "terrain", "survivor")}
        self.params_var.set(
            "Parameters: "
            + "   ".join(f"{k}={v}" for k, v in shown.items())
            + f"   survivor={p['survivor']}"
        )

        self._draw_map(res["model"], res["individual"])
        self._draw_curve(res["gen_trace"], p["method"])
        self.status_var.set(f"Done \u00b7 {res['seconds']:.2f} s")
        self.chip.configure(bg=C["ok_bg"], fg=C["ok"])


def main():
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    sys.setswitchinterval(0.002)
    App().mainloop()


if __name__ == "__main__":
    main()
