"""The memetic algorithm with the GA's tuned settings, at the full budget.

Section 4.3 tunes the GA with steady-state survivors, a population of 12 and a
tournament of 5, and section 5.1 argues that the same three changes do almost
nothing for the MA on the strength of single-factor arms at a reduced budget.
This runs the combination for the MA on terrain A with the same 20 seeds, so the
comparison is between two methods treated the same way.

Each seed is written to experiments/tuned_ma.json as it finishes, so the script
can be restarted and picks up where it stopped.

The same configuration is run on terrains B and C with the five seeds the
tuned GA uses there, so the tuned comparison is symmetric across all three
terrains; those runs are written to experiments/tuned_ma_bc.json.

Usage: python experiments/run_tuned_ma.py [--start 0] [--count 20]
                                         [--terrain A] [--out experiments/tuned_ma.json]
"""
import argparse, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from wsn import config as C
from wsn.terrain import TERRAINS
from wsn.model import WSNModel
from wsn.ma import make_ma_class

PATH = os.path.join(HERE, "tuned_ma.json")
CONFIG = dict(pop_size=12, tournament=5, survivor="steady", elite=C.ELITE,
              ls_every=C.LS_EVERY, ls_rounds=C.LS_ROUNDS, budget=C.BUDGET)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--count", type=int, default=20)
    ap.add_argument("--terrain", default="A", choices=sorted(TERRAINS))
    ap.add_argument("--out", default=PATH)
    a = ap.parse_args()
    path = a.out if os.path.isabs(a.out) else os.path.join(os.path.dirname(HERE), a.out)

    data = json.load(open(path)) if os.path.exists(path) else {"config": CONFIG, "runs": []}
    terrain = TERRAINS[a.terrain]()
    terrain.precompute_coverage(C.RS)
    model = WSNModel(terrain, rs=C.RS, rc=C.RC, n_max=C.N_MAX)
    cls = make_ma_class(True)
    cls.ls_rounds = C.LS_ROUNDS

    for seed in range(a.start, a.start + a.count):
        if any(r["seed"] == seed and r.get("terrain", "A") == a.terrain
               for r in data["runs"]):
            continue
        t0 = time.time()
        algo = cls(model, pop_size=12, budget=C.BUDGET, tournament=5,
                   cx_rate=C.CX_RATE, mut_pos=C.MUT_POS, mut_toggle=C.MUT_TOGGLE,
                   elite=C.ELITE, n_start=C.N_START, seed=seed, survivor="steady",
                   ls_every=C.LS_EVERY)
        ind, score = algo.run()
        rec = dict(terrain=a.terrain, seed=seed, fitness=float(score[0]), coverage=float(score[1]),
                   connectivity=float(score[2]), sensors=int(score[3]),
                   generations=int(algo.generations), evaluations=int(algo.evals),
                   seconds=round(time.time() - t0, 1))
        data["runs"].append(rec)
        data["runs"].sort(key=lambda r: r["seed"])
        json.dump(data, open(path, "w"), indent=1)
        print(seed, rec, flush=True)


if __name__ == "__main__":
    main()
