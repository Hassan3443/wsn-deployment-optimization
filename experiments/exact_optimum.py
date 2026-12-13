"""Exact minimum-sensor deployment on a reduced instance of the real problem."""

import argparse, json, math, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

from wsn.terrain import Terrain
from wsn.model import WSNModel
from wsn.ga import GA
from wsn.ma import make_ma_class
from wsn.baselines import greedy_placement, prune

SIZE = 20
OBSTACLES = [(8, 5, 12, 11), (14, 13, 17, 16)]
BASE = (2, 2)


def build(rs, rc, size=None, obstacles=None, base=None):
    size = size or SIZE
    obstacles = OBSTACLES if obstacles is None else obstacles
    base = base or BASE
    t = Terrain(size=size, obstacles=list(obstacles), base=base, name=f"R ({size}x{size})")
    t.precompute_coverage(rs)
    model = WSNModel(t, rs=rs, rc=rc, n_max=80)

    return t, model


def exact_min_sensors(t, rs, rc, time_limit=240.0, verbose=True, k_ub=None):
    """MILP: the fewest sensors that cover every free cell and stay connected."""
    free = t.free_cells()
    idx = {p: i for i, p in enumerate(free)}
    n = len(free)
    base = n

    flat = {y * t.size + x: i for i, (x, y) in enumerate(free)}
    cover = [[] for _ in range(n)]

    for i, p in enumerate(free):
        for cell in t.coverage_list(p):
            cover[flat[int(cell)]].append(i)

    nodes = free + [t.base]
    arcs = []

    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            a, b = nodes[i], nodes[j]
            if math.hypot(a[0] - b[0], a[1] - b[1]) <= rc and t.los(a, b):
                arcs.append((i, j))
                arcs.append((j, i))
    nv = n + len(arcs)
    rows = n + n + 2 * len(arcs) + 1
    A = lil_matrix((rows, nv))
    lb = np.full(rows, -np.inf)
    ub = np.full(rows, np.inf)
    r = 0

    for c in range(n):
        for i in cover[c]:
            A[r, i] = 1.0
        lb[r] = 1.0
        r += 1

    inflow = [[] for _ in range(n)]
    outflow = [[] for _ in range(n)]

    for k, (u, v) in enumerate(arcs):
        if u < n:
            outflow[u].append(k)
        if v < n:
            inflow[v].append(k)

    for p in range(n):
        for k in inflow[p]:
            A[r, n + k] += 1.0
        for k in outflow[p]:
            A[r, n + k] -= 1.0
        A[r, p] -= 1.0
        lb[r] = ub[r] = 0.0
        r += 1

    big = float(k_ub if k_ub else n)

    if k_ub:
        for i in range(n):
            A[r, i] = 1.0
        ub[r] = float(k_ub)
        r += 1

    for k, (u, v) in enumerate(arcs):
        if u < n:
            A[r, n + k] = 1.0
            A[r, u] = -big
            ub[r] = 0.0
            r += 1
        if v < n:
            A[r, n + k] = 1.0
            A[r, v] = -big
            ub[r] = 0.0
            r += 1
    A = A[:r]
    lb, ub = lb[:r], ub[:r]
    c = np.zeros(nv)
    c[:n] = 1.0
    integrality = np.zeros(nv)
    integrality[:n] = 1
    t0 = time.time()
    res = milp(
        c,
        constraints=LinearConstraint(A.tocsr(), lb, ub),
        integrality=integrality,
        bounds=Bounds(0, np.r_[np.ones(n), np.full(len(arcs), big)]),
        options={"time_limit": time_limit, "disp": False, "mip_rel_gap": 0.0},
    )
    wall = time.time() - t0
    out = dict(
        status=int(res.status),
        message=str(res.message),
        seconds=round(wall, 1),
        candidates=n,
        arcs=len(arcs),
        constraints=int(r),
    )

    if res.x is not None:
        chosen = [free[i] for i in range(n) if res.x[i] > 0.5]
        out["sensors"] = len(chosen)
        out["chosen"] = chosen

    if res.x is not None:

        from wsn.model import Individual

        pos = np.zeros((80, 2), dtype=np.int64)
        act = np.zeros(80, dtype=bool)
        for k, p in enumerate(chosen):
            pos[k] = p
            act[k] = True
        ind = Individual(pos, act)
        m = WSNModel(t, rs=rs, rc=rc, n_max=80)
        f = m.fitness(ind)
        out["check"] = dict(
            sensors=int(ind.active.sum()),
            fitness=float(f[0]),
            coverage=float(m.coverage(ind)[1]),
            connectivity=float(m.connectivity(ind)[1]),
        )

    if getattr(res, "mip_gap", None) is not None:
        out["mip_gap"] = float(res.mip_gap)

    if getattr(res, "mip_dual_bound", None) is not None:
        out["dual_bound"] = float(res.mip_dual_bound)
    out["fun"] = None if res.fun is None else float(res.fun)

    if verbose:
        print(json.dumps({k: v for k, v in out.items() if k != "chosen"}, indent=1), flush=True)

    return out


def coverage_lower_bound(t, time_limit=120.0):
    """Minimum number of sensors that covers every free cell, ignoring connectivity."""
    free = t.free_cells()
    n = len(free)
    flat = {y * t.size + x: i for i, (x, y) in enumerate(free)}
    cover = [[] for _ in range(n)]

    for i, p in enumerate(free):
        for cell in t.coverage_list(p):
            cover[flat[int(cell)]].append(i)
    A = lil_matrix((n, n))

    for c in range(n):
        for i in cover[c]:
            A[c, i] = 1.0
    t0 = time.time()
    res = milp(
        np.ones(n),
        constraints=LinearConstraint(A.tocsr(), np.ones(n), np.full(n, np.inf)),
        integrality=np.ones(n),
        bounds=Bounds(0, 1),
        options={"time_limit": time_limit, "disp": False},
    )
    out = dict(status=int(res.status), seconds=round(time.time() - t0, 1))

    if res.fun is not None:
        out["sensors"] = int(round(float(res.fun)))
        out["chosen"] = [free[i] for i in range(n) if res.x[i] > 0.5]

    return out


a_global = None


def run_methods(model, seeds, budget, only=None, store=None):
    rows = []
    greedy = greedy_placement(model)
    g = model.fitness(greedy)[0]
    rows.append(
        dict(
            method="greedy",
            runs=1,
            sensors=int(greedy.active.sum()),
            feasible=bool(
                model.coverage(greedy)[1] >= 1 - 1e-12
                and model.connectivity(greedy)[1] >= 1 - 1e-12
            ),
            fitness=float(g),
        )
    )
    gp = prune(model, greedy)
    rows.append(
        dict(
            method="greedy-pruned",
            runs=1,
            sensors=int(gp.active.sum()),
            feasible=bool(
                model.coverage(gp)[1] >= 1 - 1e-12 and model.connectivity(gp)[1] >= 1 - 1e-12
            ),
            fitness=float(model.fitness(gp)[0]),
        )
    )

    for name in (["GA", "MA"] if not only else [only]):
        done = {r["seed"]: r for r in (store or {}).get(name, [])}
        sensors, fit, feas, secs = [], [], 0, []
        for s in range(seeds):
            if s in done:
                sensors.append(done[s]["sensors"])
                fit.append(done[s]["fitness"])
                feas += int(done[s]["feasible"])
                secs.append(done[s]["seconds"])
                continue
            cls = make_ma_class(True) if name == "MA" else GA
            kw = dict(
                pop_size=30,
                budget=budget,
                tournament=3,
                cx_rate=0.9,
                mut_pos=0.15,
                mut_toggle=0.03,
                elite=2,
                n_start=45,
                seed=s,
                survivor="generational",
                ls_every=5,
            )
            if name == "MA":
                cls.ls_rounds = 8
            t0 = time.time()
            algo = cls(model, **kw)
            ind, score = algo.run()
            ok = bool(score[1] >= 1 - 1e-12 and score[2] >= 1 - 1e-12)
            sensors.append(int(score[3]))
            fit.append(float(score[0]))
            feas += int(ok)
            secs.append(time.time() - t0)
            if store is not None:
                store.setdefault(name, []).append(
                    dict(
                        seed=s,
                        sensors=int(score[3]),
                        fitness=float(score[0]),
                        coverage=float(score[1]),
                        connectivity=float(score[2]),
                        feasible=ok,
                        seconds=round(time.time() - t0, 1),
                    )
                )
                if a_global is not None:
                    a_global["per_seed"] = store
                    json.dump(a_global, open(os.path.join(HERE, "exact.json"), "w"), indent=1)
            print(f"  {name} seed {s}: {score[0]:.0f} sensors {score[3]} feasible {ok}", flush=True)
        rows.append(
            dict(
                method=name,
                runs=seeds,
                sensors=float(np.mean(sensors)),
                sensors_sd=float(np.std(sensors, ddof=1)) if seeds > 1 else 0.0,
                sensors_min=int(min(sensors)),
                sensors_max=int(max(sensors)),
                feasible=f"{feas}/{seeds}",
                fitness=float(np.mean(fit)),
                seconds=round(float(np.mean(secs)), 2),
            )
        )
        print(name, rows[-1], flush=True)

    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rs", type=float, default=2.0)
    ap.add_argument("--rc", type=float, default=3.0)
    ap.add_argument("--time-limit", type=float, default=240.0)
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--budget", type=int, default=40000)
    ap.add_argument("--skip-methods", action="store_true")
    ap.add_argument("--size", type=int, default=SIZE)
    ap.add_argument(
        "--only",
        choices=["GA", "MA"],
        default=None,
        help="run only one of the two searches (results are merged into exact.json)",
    )
    ap.add_argument(
        "--optimum",
        type=int,
        default=None,
        help="reuse an optimum already proven for this instance and skip the MILP",
    )
    a = ap.parse_args()
    obstacles = (
        OBSTACLES
        if a.size == 20
        else [(int(a.size * 0.4), int(a.size * 0.25), int(a.size * 0.6), int(a.size * 0.55))]
    )

    t, model = build(a.rs, a.rc, size=a.size, obstacles=obstacles)
    print(
        f"grid {a.size}x{a.size}, {t.n_free()} free cells, rs={a.rs}, rc={a.rc}, base={BASE}, "
        f"obstacles={obstacles}",
        flush=True,
    )
    greedy = greedy_placement(model)
    k_ub = int(greedy.active.sum())
    print(f"greedy upper bound: {k_ub} sensors", flush=True)
    lb = coverage_lower_bound(t)
    print("coverage-only lower bound:", {k: v for k, v in lb.items() if k != "chosen"}, flush=True)
    gp = prune(model, greedy)
    print("greedy+pruned sensors:", int(gp.active.sum()), flush=True)

    if a.optimum:
        ex = dict(
            status=0,
            message="reused from the previous run (proven optimal)",
            sensors=int(a.optimum),
            mip_gap=0.0,
        )
    else:
        ex = exact_min_sensors(t, a.rs, a.rc, a.time_limit, k_ub=k_ub)
    ex["coverage_lower_bound"] = lb.get("sensors")
    ex["greedy_pruned"] = int(gp.active.sum())
    out = dict(
        size=a.size,
        obstacles=obstacles,
        base=BASE,
        rs=a.rs,
        rc=a.rc,
        free_cells=t.n_free(),
        exact=ex,
    )
    path = os.path.join(HERE, "exact.json")

    if a.skip_methods and os.path.exists(path):
        out["methods"] = json.load(open(path)).get("methods", [])

    if not a.skip_methods:
        global a_global
        a_global = out
        prev = json.load(open(path)).get("per_seed", {}) if os.path.exists(path) else {}
        rows = run_methods(model, a.seeds, a.budget, only=a.only, store=prev)
        if a.only and os.path.exists(path):
            old_rows = json.load(open(path)).get("methods", [])
            keep = [r for r in old_rows if r["method"] != a.only]
            rows = keep + rows
        out["methods"] = rows
    json.dump(out, open(os.path.join(HERE, "exact.json"), "w"), indent=1)
    print("wrote experiments/exact.json")


if __name__ == "__main__":
    main()
