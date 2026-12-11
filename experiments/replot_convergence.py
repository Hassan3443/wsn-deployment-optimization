"""Replot the per-generation convergence figures from the stored traces.

The traces are in experiments/gen_traces.json, recorded by
experiments/add_generation_traces.py, so nothing is re-run here: the figures
are redrawn from the same data the report's numbers come from.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from wsn.plots import plot_convergence_generations

gt = json.load(open(os.path.join(HERE, "gen_traces.json")))["traces"]
for tk, tname in (("A", "Terrain A (4 blocks)"), ("B", "Terrain B (corridors)"),
                  ("C", "Terrain C (scattered)")):
    curves = {a: [gt[k] for k in sorted(gt) if k.startswith(f"{tk}/{a}/")]
              for a in ("GA", "MA")}
    curves = {a: v for a, v in curves.items() if v}
    if len(curves) < 2:
        continue
    plot_convergence_generations(
        curves, os.path.join(ROOT, "images", f"convergence_generations_{tk}.png"),
        f"{tname}: best fitness so far per generation\n"
        f"mean +/- 1 std over {len(curves['GA'])} GA and {len(curves['MA'])} MA runs, "
        f"40,000 evaluations each")
    print("wrote", f"images/convergence_generations_{tk}.png")
