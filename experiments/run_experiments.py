"""Full experiment (member 5): GA vs Memetic over 10 independent seeds.

Resumable: every finished (algorithm, seed) run is appended to
experiments/results.json, so the script can be stopped and restarted; it only
runs the pairs that are still missing. When all 20 runs exist it prints the
stats table and writes the plots.

Settings: population 30, 150 generations, same terrain and budget for both.
"""
import sys, os, json, pickle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from main import build
from wsn.ga import GA
from wsn.ma import make_ma_class
from wsn.plots import plot_deployment, plot_convergence

SEEDS = list(range(10))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
BEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "best.pkl")


def load():
    if os.path.exists(OUT):
        return json.load(open(OUT))
    return {}


def main():
    done = load()
    model = None
    MA = make_ma_class()
    for name, cls in [("GA", GA), ("MA", MA)]:
        for seed in SEEDS:
            key = f"{name}-{seed}"
            if key in done:
                continue
            if model is None:
                model = build()
            algo = cls(model, pop_size=30, generations=150, seed=seed)
            best, score, history = algo.run()
            done[key] = {"fitness": score[0], "coverage": score[1],
                         "connectivity": score[2], "sensors": score[3],
                         "history": [h[0] for h in history]}
            json.dump(done, open(OUT, "w"))
            pk = {}
            if os.path.exists(BEST):
                pk = pickle.load(open(BEST, "rb"))
            if key not in pk or score[0] > 0:   # keep latest best per key; best-per-algo picked below
                pk[key] = (best, score)
                pickle.dump(pk, open(BEST, "wb"))
            print(f"{key}: fitness {score[0]:.2f} cov {score[1]*100:.2f}% "
                  f"conn {score[2]*100:.1f}% sensors {score[3]}", flush=True)
    if len(done) < 2 * len(SEEDS):
        print(f"partial: {len(done)}/20 runs done")
        return
    if model is None:
        model = build()
    print("\n=== Results over 10 runs (mean +/- std) ===")
    print(f"{'algo':4} {'fitness':>18} {'coverage %':>18} {'connected %':>18} {'sensors':>16}")
    for name in ("GA", "MA"):
        rows = np.array([[done[f"{name}-{s}"]["fitness"], done[f"{name}-{s}"]["coverage"],
                          done[f"{name}-{s}"]["connectivity"], done[f"{name}-{s}"]["sensors"]]
                         for s in SEEDS])
        m, s = rows.mean(axis=0), rows.std(axis=0)
        print(f"{name:4} {m[0]:8.2f} +/- {s[0]:6.2f} {m[1]*100:8.2f} +/- {s[1]*100:6.2f} "
              f"{m[2]*100:8.2f} +/- {s[2]*100:6.2f} {m[3]:6.1f} +/- {s[3]:5.1f}")
    hist_ga = [[(v, 0, 0, 0) for v in done[f"GA-{s}"]["history"]] for s in SEEDS]
    hist_ma = [[(v, 0, 0, 0) for v in done[f"MA-{s}"]["history"]] for s in SEEDS]
    plot_convergence(hist_ga, hist_ma, "images/convergence.png")
    pk = pickle.load(open(BEST, "rb"))
    for name in ("GA", "MA"):
        best_key = max((f"{name}-{s}" for s in SEEDS), key=lambda k: done[k]["fitness"])
        best, score = pk[best_key]
        plot_deployment(model, best, f"images/deployment_{name.lower()}.png",
                        f"Best {name} deployment ({best_key})")
        print(f"best {name}: {best_key} fitness {score[0]:.2f} cov {score[1]*100:.2f}% "
              f"conn {score[2]*100:.1f}% sensors {score[3]}")
    print("plots: images/convergence.png, images/deployment_ga.png, images/deployment_ma.png")


if __name__ == "__main__":
    main()
