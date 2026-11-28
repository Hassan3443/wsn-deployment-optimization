"""Run one GA and one Memetic run on the default terrain and save the plots.

Usage: python main.py [seed]
For the full experiment (10 seeds, stats table) run experiments/run_experiments.py.
"""
import sys
from wsn.terrain import default_terrain
from wsn.model import WSNModel
from wsn.ga import GA
from wsn.ma import make_ma_class
from wsn.plots import plot_deployment

RS, RC, N_MAX = 10, 15, 60


def build():
    terrain = default_terrain()
    terrain.precompute_coverage(RS)
    return WSNModel(terrain, rs=RS, rc=RC, n_max=N_MAX, w_cov=1000.0)


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    model = build()
    MA = make_ma_class()
    ga = GA(model, seed=seed)
    best_ga, score_ga, _ = ga.run()
    print(f"GA   (seed {seed}): fitness {score_ga[0]:.2f}, coverage "
          f"{score_ga[1]*100:.2f}%, connected {score_ga[2]*100:.1f}%, "
          f"sensors {score_ga[3]}")
    plot_deployment(model, best_ga, "images/deployment_ga.png",
                    "GA deployment")
    ma = MA(model, seed=seed)
    best_ma, score_ma, _ = ma.run()
    print(f"MA   (seed {seed}): fitness {score_ma[0]:.2f}, coverage "
          f"{score_ma[1]*100:.2f}%, connected {score_ma[2]*100:.1f}%, "
          f"sensors {score_ma[3]}")
    plot_deployment(model, best_ma, "images/deployment_ma.png",
                    "Memetic deployment")


if __name__ == "__main__":
    main()
