"""Tuned GA at the full budget on terrain A.

The sensitivity study found three GA settings that each beat the baseline at a
reduced budget: steady-state survivors (+421 fitness points), a population of 12
(+341) and a tournament of 5 (+252). Nobody has run them together at the full
40,000-evaluation budget, so the main comparison could be read as a straw man.
This script runs exactly that combined configuration on terrain A with the same
seeds as the main experiment, and appends each seed to experiments/tuned_ga.json
as it finishes, so a run that is cut short keeps what it measured.

The same configuration is then run on terrains B and C with the seeds of the
main comparison, because the three settings were chosen on terrain A: a result
that only holds on the terrain it was tuned on is a tuning artefact.

Usage:
  python experiments/run_tuned_ga.py --terrain A --start 0 --count 4
"""
import argparse, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from wsn import config as C
from wsn.terrain import TERRAINS
from wsn.model import WSNModel
from wsn.ga import GA

PATH = os.path.join(HERE, "tuned_ga.json")
CONFIG = dict(pop_size=12, tournament=5, survivor="steady", elite=C.ELITE,
              cx_rate=C.CX_RATE, mut_pos=C.MUT_POS, mut_toggle=C.MUT_TOGGLE,
              n_start=C.N_START, n_max=C.N_MAX, budget=C.BUDGET, rs=C.RS, rc=C.RC)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--terrain", default="A", choices=["A", "B", "C"])
    ap.add_argument("--arm", default="tuned", choices=["tuned", "steady"],
                    help="tuned = steady-state with population 12 and tournament 5; "
                         "steady = steady-state survivors only, everything else default")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--count", type=int, default=4)
    a = ap.parse_args()

    data = json.load(open(PATH)) if os.path.exists(PATH) else {"config": CONFIG, "runs": []}
    terrain = TERRAINS[a.terrain]()
    terrain.precompute_coverage(C.RS)
    model = WSNModel(terrain, rs=C.RS, rc=C.RC, n_max=C.N_MAX)

    for seed in range(a.start, a.start + a.count):
        if any(r["seed"] == seed and r.get("terrain", "A") == a.terrain
               and r.get("arm", "tuned") == a.arm for r in data["runs"]):
            continue
        t0 = time.time()
        if a.arm == "steady":
            kw = dict(pop_size=C.POP, tournament=C.TOURNAMENT, survivor="steady")
        else:
            kw = dict(pop_size=12, tournament=5, survivor="steady")
        algo = GA(model, budget=C.BUDGET, cx_rate=C.CX_RATE, mut_pos=C.MUT_POS,
                  mut_toggle=C.MUT_TOGGLE, elite=C.ELITE, n_start=C.N_START,
                  seed=seed, **kw)
        ind, score = algo.run()
        rec = dict(terrain=a.terrain, arm=a.arm, seed=seed, fitness=float(score[0]), coverage=float(score[1]),
                   connectivity=float(score[2]), sensors=int(score[3]),
                   generations=int(algo.generations), evaluations=int(algo.evals),
                   seconds=round(time.time() - t0, 1))
        data["runs"].append(rec)
        data["runs"].sort(key=lambda r: r["seed"])
        json.dump(data, open(PATH, "w"), indent=1)
        print(seed, rec, flush=True)


if __name__ == "__main__":
    main()
