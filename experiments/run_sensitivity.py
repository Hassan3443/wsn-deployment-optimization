"""Parameter sensitivity experiments for the discussion section.

One factor is varied at a time away from the configuration in wsn/config.py,
for the GA and for the MA, on terrain A, 5 seeds per arm, and a reduced
evaluation budget so that the whole study fits in one sitting. The reduced
budget is the same in every arm, including the baseline arm, so the arms are
comparable with each other; the full-budget numbers stay in results.json.

Resumable: every finished run is written to experiments/sensitivity.json
immediately, so the script can be stopped and restarted.

Usage: python experiments/run_sensitivity.py [--seconds 100]
       (rerun until it prints "all arms done"), then
       python experiments/analyze_sensitivity.py
"""
import sys, os, json, time, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from wsn import config as C
from wsn.terrain import default_terrain
from wsn.model import WSNModel
from wsn.ga import GA
from wsn.ma import make_ma_class

OUT = os.path.join(HERE, "sensitivity.json")
BUDGET = 6000        # reduced from C.BUDGET (40,000), identical in every arm
SEEDS = 5
TERRAIN = "A"

# (arm label, factor, keyword arguments passed to GA/MA)
ARMS = [
    ("baseline", "baseline", {}),
    ("tournament 2", "parent selection", dict(tournament=2)),
    ("tournament 5", "parent selection", dict(tournament=5)),
    ("crossover 0.5", "crossover", dict(cx_rate=0.5)),
    ("crossover 1.0", "crossover", dict(cx_rate=1.0)),
    ("mutation pos 0.05", "mutation", dict(mut_pos=0.05)),
    ("mutation pos 0.30", "mutation", dict(mut_pos=0.30)),
    ("mutation toggle 0.01", "mutation", dict(mut_toggle=0.01)),
    ("mutation toggle 0.08", "mutation", dict(mut_toggle=0.08)),
    ("population 12", "population", dict(pop_size=12)),
    ("population 60", "population", dict(pop_size=60)),
    ("elitism 0", "survivors", dict(elite=0)),
    ("elitism 5", "survivors", dict(elite=5)),
    ("steady-state survivors", "survivors", dict(survivor="steady")),
    # the memetic algorithm's own two settings, as a grid: the one axis the
    # one-factor-at-a-time sweep could not cover. Only the MA has a local search,
    # so these arms are run for the MA alone.
    ("LS 1/2", "local search", dict(ls_every=1, ls_rounds=2)),
    ("LS 1/8", "local search", dict(ls_every=1, ls_rounds=8)),
    ("LS 1/16", "local search", dict(ls_every=1, ls_rounds=16)),
    ("LS 5/2", "local search", dict(ls_every=5, ls_rounds=2)),
    ("LS 5/8", "local search", dict(ls_every=5, ls_rounds=8)),
    ("LS 5/16", "local search", dict(ls_every=5, ls_rounds=16)),
    ("LS 20/2", "local search", dict(ls_every=20, ls_rounds=2)),
    ("LS 20/8", "local search", dict(ls_every=20, ls_rounds=8)),
    ("LS 20/16", "local search", dict(ls_every=20, ls_rounds=16)),
]
METHODS = ("GA", "MA")


def slug(label):
    return label.replace(" ", "-").replace(".", "_")


def load():
    if os.path.exists(OUT):
        return json.load(open(OUT))
    return {"budget": BUDGET, "seeds": SEEDS, "terrain": TERRAIN,
            "arms": [{"label": a, "factor": f, "kwargs": k} for a, f, k in ARMS],
            "config": {k: getattr(C, k) for k in dir(C) if k.isupper()},
            "runs": {}}


def save(data):
    tmp = OUT + ".tmp"
    json.dump(data, open(tmp, "w"))
    os.replace(tmp, OUT)


def pending(data):
    out = []
    for m in METHODS:
        for label, factor, kwargs in ARMS:
            if factor == "local search" and m != "MA":
                continue
            for seed in range(SEEDS):
                if f"{m}/{slug(label)}/{seed}" not in data["runs"]:
                    out.append((m, label, kwargs, seed))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=100.0)
    args = ap.parse_args()
    t0 = time.time()
    data = load()
    if data["budget"] != BUDGET or data["seeds"] != SEEDS:
        sys.exit("sensitivity.json was produced with a different plan; delete it to start over")
    have = {a["label"] for a in data["arms"]}
    for label, factor, kwargs in ARMS:
        if label not in have:
            data["arms"].append({"label": label, "factor": factor, "kwargs": kwargs})
    save(data)
    todo = pending(data)
    print(f"{len(todo)} runs pending, {len(data['runs'])} already stored", flush=True)
    model = None
    for method, label, kwargs, seed in todo:
        if time.time() - t0 > args.seconds:
            break
        if model is None:
            t = default_terrain()
            t.precompute_coverage(C.RS)
            model = WSNModel(t)
        cls = GA if method == "GA" else make_ma_class(True)
        kw = dict(kwargs)
        # ls_rounds is a class attribute of the memetic mixin, not a constructor
        # argument, which is how run_single.py sets it too
        if "ls_rounds" in kw:
            cls.ls_rounds = kw.pop("ls_rounds")
        algo = cls(model, budget=BUDGET, seed=seed, **kw)
        ind, sc = algo.run()
        data["runs"][f"{method}/{slug(label)}/{seed}"] = dict(
            fitness=float(sc[0]), coverage=float(sc[1]), connectivity=float(sc[2]),
            sensors=int(sc[3]), evals=int(algo.evals), generations=int(algo.generations),
            seconds=float(algo.seconds))
        save(data)
        print(f"{method}/{label}/seed {seed}: fitness {sc[0]:.0f} coverage {sc[1]*100:.2f}% "
              f"sensors {sc[3]} ({algo.seconds:.1f}s)", flush=True)
    left = len(pending(data))
    print(f"{left} runs still pending")
    if left == 0:
        print("all arms done")


if __name__ == "__main__":
    main()
