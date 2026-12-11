"""Recompute the GA and MA runs of the main experiment and store their
best-fitness-per-generation curves in experiments/gen_traces.json.

Nothing in results.json changes: every recomputed run is checked against the
stored record (fitness, coverage, connectivity, sensors, generations) and a run
is only stored when it reproduces the committed numbers exactly. The search is
deterministic, so this is a consistency check and a data addition at once.

Why a separate file: results.json is the committed raw data of the experiment
and its "config" block is what run_experiments.py checks before resuming, so it
is left untouched.

Usage: python experiments/add_generation_traces.py [--seconds 100]
       (resumable: rerun until it prints "all traces done")
"""
import sys, os, json, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from wsn import config as C
from wsn.terrain import TERRAINS
from wsn.model import WSNModel
from wsn.ga import GA
from wsn.ma import make_ma_class

OUT = os.path.join(HERE, "gen_traces.json")
RESULTS = os.path.join(HERE, "results.json")

# seeds taken from the runs already in results.json: the first 5 of the 20 on
# terrain A, all 5 on B and C
PLAN = [("A", "GA", 5), ("A", "MA", 5), ("B", "GA", 5), ("B", "MA", 5),
        ("C", "GA", 5), ("C", "MA", 5)]
FIELDS = ("fitness", "coverage", "connectivity", "sensors", "generations")


def load():
    data = json.load(open(OUT)) if os.path.exists(OUT) else {"traces": {}, "mismatches": []}
    return data


def save(data):
    tmp = OUT + ".tmp"
    json.dump(data, open(tmp, "w"))
    os.replace(tmp, OUT)


def pending(data, results):
    todo = []
    for tkey, algo, n in PLAN:
        for seed in range(n):
            key = f"{tkey}/{algo}/{seed}"
            if key in data["traces"] or key not in results["runs"]:
                continue
            todo.append((tkey, algo, seed, key))
    return todo


def run_task(tkey, algo, seed):
    t = TERRAINS[tkey]()
    t.precompute_coverage(C.RS)
    model = WSNModel(t)
    cls = GA if algo == "GA" else make_ma_class(True)
    a = cls(model, budget=C.BUDGET, seed=seed)
    a.run()
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=100.0)
    args = ap.parse_args()
    t0 = time.time()
    data = load()
    results = json.load(open(RESULTS))
    todo = pending(data, results)
    print(f"{len(todo)} runs pending, {len(data['traces'])} already stored", flush=True)
    done = 0
    for tkey, algo, seed, key in todo:
        if time.time() - t0 > args.seconds:
            break
        a = run_task(tkey, algo, seed)
        best, sc = a.best
        rec = results["runs"][key]
        new = dict(fitness=float(sc[0]), coverage=float(sc[1]),
                   connectivity=float(sc[2]), sensors=float(sc[3]),
                   generations=float(a.generations))
        diff = {f: (round(new[f], 6), round(float(rec[f]), 6))
                for f in FIELDS if abs(new[f] - float(rec[f])) > 1e-9}
        if diff:
            data["mismatches"].append({"key": key, "diff": diff})
            print(f"{key}: MISMATCH {diff}", flush=True)
        else:
            data["traces"][key] = [float(v) for v in a.gen_trace]
            print(f"{key}: ok, {len(a.gen_trace)} generations, final fitness {sc[0]:.0f}", flush=True)
        save(data)
        done += 1
    left = len(pending(data, results))
    print(f"this pass: {done} runs, {left} still pending")
    if left == 0:
        print("all traces done")


if __name__ == "__main__":
    main()
