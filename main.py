"""Run one GA and one Memetic run on terrain A with the shared configuration
(wsn/config.py) and save the plots next to the experiment results as
images/single_run_*.png (the experiment's images are never overwritten).

Usage: python main.py [seed]
Full experiment: python experiments/run_experiments.py, then experiments/analyze.py
"""
import os, sys
from wsn import config as C
from wsn.terrain import default_terrain
from wsn.model import WSNModel
from wsn.ga import GA
from wsn.ma import make_ma_class
from wsn.plots import plot_deployment


def build(terrain=None):
    terrain = terrain or default_terrain()
    terrain.precompute_coverage(C.RS)
    return WSNModel(terrain)


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    os.makedirs("images", exist_ok=True)
    model = build()
    for name, cls in (("GA", GA), ("MA", make_ma_class())):
        algo = cls(model, seed=seed)
        best, sc = algo.run()
        print(f"{name} (seed {seed}, {algo.evals} evaluations): fitness {sc[0]:.0f}, "
              f"coverage {sc[1]*100:.2f}%, connected {sc[2]*100:.1f}%, sensors {sc[3]}")
        plot_deployment(model, best, f"images/single_run_{name.lower()}.png",
                        f"{name}, seed {seed}")


if __name__ == "__main__":
    main()
