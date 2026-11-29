"""Experiments (member 5). Resumable: every finished run is stored in
experiments/results.json (with the configuration it ran under), so the script
can be stopped and restarted; it only runs what is missing.

Terrain A (main): GA and MA (20 seeds each), GA with random init, MA with random
init, MA with unguided coverage repair and random search (10 seeds each), plus the
deterministic greedy placement and greedy followed by redundancy pruning.  Terrains B and C: GA and MA,
5 seeds each, plus greedy.
GA, MA and random search get the same budget of fitness evaluations
(wsn/config.py); greedy is a deterministic constructive method with no budget.

Usage:  python experiments/run_experiments.py      then   python experiments/analyze.py
"""
import sys, os, json, pickle, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from wsn import config as C
from wsn.terrain import TERRAINS
from wsn.model import WSNModel
from wsn.ga import GA
from wsn.ma import make_ma_class
from wsn.baselines import RandomSearch, greedy_placement, prune

OUT = os.path.join(HERE, "results.json")
BEST = os.path.join(HERE, "best.pkl")
CONFIG = {k: getattr(C, k) for k in dir(C) if k.isupper()}

# seeds per algorithm. One run takes about a minute on one CPU core (60+ active
# sensors), so the plan is sized to finish in a couple of hours.
PLAN = {
    "A": {"GA": 20, "MA": 20, "GA-rand": 6, "MA-rand": 6, "MA-unguided": 6, "RS": 6},
    "B": {"GA": 5, "MA": 5},
    "C": {"GA": 5, "MA": 5},
}


def make(name, model, seed):
    kw = dict(budget=C.BUDGET, seed=seed)
    if name == "GA":
        return GA(model, **kw)
    if name == "MA":
        return make_ma_class(True)(model, **kw)
    if name == "GA-rand":
        return GA(model, init="random", **kw)
    if name == "MA-rand":
        return make_ma_class(True)(model, init="random", **kw)
    if name == "MA-unguided":
        return make_ma_class(False)(model, **kw)
    return RandomSearch(model, **kw)


def main():
    data = json.load(open(OUT)) if os.path.exists(OUT) else {"config": CONFIG, "runs": {}}
    if data["config"] != CONFIG:
        sys.exit("results.json was produced with a different configuration; "
                 "delete it (and best.pkl) to start over.")
    best = pickle.load(open(BEST, "rb")) if os.path.exists(BEST) else {}
    for tkey, counts in PLAN.items():
        model = None
        todo = [(a, s) for a, n in counts.items() for s in range(n) if f"{tkey}/{a}/{s}" not in data["runs"]]
        for g in ("greedy", "greedy-pruned"):
            if f"{tkey}/{g}/0" not in data["runs"]:
                todo.append((g, 0))
        for a, s in todo:
            if model is None:
                t = TERRAINS[tkey]()
                t.precompute_coverage(C.RS)
                model = WSNModel(t)
            key = f"{tkey}/{a}/{s}"
            if a in ("greedy", "greedy-pruned"):
                t0 = time.time()
                ind = greedy_placement(model)
                if a == "greedy-pruned":
                    ind = prune(model, ind)
                sc = model.fitness(ind)
                rec = dict(fitness=sc[0], coverage=sc[1], connectivity=sc[2], sensors=sc[3],
                           evals=0, seconds=time.time() - t0, trace=[], init_best=None)
            else:
                algo = make(a, model, s)
                ind, sc = algo.run()
                rec = dict(fitness=sc[0], coverage=sc[1], connectivity=sc[2], sensors=sc[3],
                           evals=algo.evals, seconds=algo.seconds, trace=algo.trace,
                           init_best=algo.init_best, generations=algo.generations)
            data["runs"][key] = rec
            best[key] = (ind.pos[ind.active].tolist(), sc)
            json.dump(data, open(OUT + ".tmp", "w")); os.replace(OUT + ".tmp", OUT)
            pickle.dump(best, open(BEST + ".tmp", "wb")); os.replace(BEST + ".tmp", BEST)
            print(f"{key}: fitness {sc[0]:.0f} cov {sc[1]*100:.2f}% conn {sc[2]*100:.1f}% "
                  f"sensors {sc[3]} ({rec['seconds']:.1f}s)", flush=True)
    print("all runs done")


if __name__ == "__main__":
    main()
