"""Exact relay placement by backtracking (optional addition for the marking sheet).

The deployment problem the report solves is not a backtracking problem: the
search space is 10^197 and there is no fixed order in which to branch. One
subproblem inside it is finite and combinatorial, and that is where
backtracking belongs:

    given a fixed set of active sensors, find the smallest number of relay
    cells that connects every sensor to the base station.

The graph is the project's own: nodes are grid cells, an edge exists when the
Euclidean distance is at most RC (15) *and* the terrain reports line of sight
between the two cells. Sensors and the base station are free nodes; a relay is
a free cell that is not already a sensor and costs one unit of the objective.

The search is depth-first with iterative deepening on the relay count, so the
first solution found is minimum. Pruning:

  1. Depth bound.  In the iteration for budget k, a branch is cut as soon as
     `used == k` and sensors remain. The iteration starts at the root lower
     bound and stops at the first k that yields a solution, so the answer is
     exact.
  2. Distance lower bound.  For every unconnected sensor s, a path from the
     connected region R to s with m relays has m+1 edges of length at most RC,
     so m >= ceil(dist(s, R) / RC) - 1. The bound takes the maximum over the
     unconnected sensors and cuts the branch when used + bound > k. It ignores
     obstacles, which only makes it smaller, so it is admissible.
  3. Candidate reach.  A relay placed at cell c with r relays still to spend
     can reach at most r * RC further, so c is only worth trying when some
     unconnected sensor is within r * RC of it. Same argument, applied one
     level down; also admissible.

Usage:
    python experiments/backtracking_relays.py            # full study
    python experiments/backtracking_relays.py --quick    # smaller caps

Writes experiments/backtracking.json and images/backtracking_nodes.png.
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from wsn import config as C
from wsn.ga import GA
from wsn.ma import make_ma_class
from wsn.model import Individual, WSNModel
from wsn.terrain import Terrain, default_terrain, corridor_terrain

ROOT = os.path.dirname(HERE)


def d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class RelaySearch:
    """Depth-first branch-and-bound for the minimum relay set."""

    def __init__(self, terrain, sensors, rc=C.RC, node_cap=2_000_000, time_cap=120.0):
        self.t = terrain
        self.rc = rc
        self.base = (int(terrain.base[0]), int(terrain.base[1]))
        seen, sens = set(), []
        for s in sensors:
            s = (int(s[0]), int(s[1]))
            if s == self.base or s in seen or terrain.in_obstacle(*s):
                continue
            seen.add(s)
            sens.append(s)
        self.sensors = sens
        self.sensor_set = seen
        self.node_cap = node_cap
        self.time_cap = time_cap
        self.nodes = 0
        self.candidates_tried = 0
        self.aborted = False
        self._adj = {}
        self._deadline = None
        # bucket index over free cells, for radius queries
        self.bs = max(1, int(math.ceil(rc)))
        self.bucket = {}
        for (x, y) in terrain.free_cells():
            self.bucket.setdefault((x // self.bs, y // self.bs), []).append((x, y))

    # ---- graph primitives -------------------------------------------------
    def adjacent(self, a, b):
        if a == b:
            return False
        key = (a, b) if a <= b else (b, a)
        hit = self._adj.get(key)
        if hit is not None:
            return hit
        ok = False
        if d(a, b) <= self.rc:
            ok = bool(self.t.los(a, b))
        self._adj[key] = ok
        return ok

    def near(self, p):
        """Free cells within rc of p by distance only (LoS is checked separately)."""
        bx, by = p[0] // self.bs, p[1] // self.bs
        out = []
        r = self.rc
        for ix in (bx - 1, bx, bx + 1):
            for iy in (by - 1, by, by + 1):
                for c in self.bucket.get((ix, iy), ()):
                    if abs(c[0] - p[0]) <= r and abs(c[1] - p[1]) <= r and d(p, c) <= r:
                        out.append(c)
        return out

    # ---- state operations -------------------------------------------------
    def expand(self, R, new_cells, frontier):
        """Grow R by every sensor that becomes reachable from the new cells, and
        keep the frontier of relay candidates up to date. Returns the sensors added."""
        added_sensors = []
        stack = list(new_cells)
        while stack:
            u = stack.pop()
            for c in self.near(u):
                if c in R:
                    continue
                if c in self.sensor_set:
                    if self.adjacent(u, c):
                        R.add(c)
                        added_sensors.append(c)
                        frontier.discard(c)
                        stack.append(c)
                elif self.adjacent(u, c):
                    frontier.add(c)
        return added_sensors

    def sensor_groups(self, unconnected):
        """Unconnected sensors grouped into what one relay chain can serve: two
        sensors in the same group can reach each other directly, so once a chain
        reaches one of them the rest of the group is free."""
        rest = list(unconnected)
        groups = []
        while rest:
            seed = rest.pop()
            group, stack = [seed], [seed]
            while stack:
                u = stack.pop()
                for v in list(rest):
                    if self.adjacent(u, v):
                        rest.remove(v)
                        group.append(v)
                        stack.append(v)
            groups.append(group)
        return groups

    def lower_bound(self, R, unconnected):
        """Admissible number of relays still needed, from pure distance: a chain
        of j relays spans at most (j+1)*rc, and one chain serves a whole group."""
        if not unconnected:
            return 0
        rc = self.rc
        best = 0
        for group in self.sensor_groups(unconnected):
            m = min(d(s, r) for s in group for r in R)
            need = max(0, int(math.ceil(m / rc - 1e-9)) - 1)
            if need > best:
                best = need
        return best

    # ---- search -----------------------------------------------------------
    def _dfs(self, R, frontier, used, k, trail):
        self.nodes += 1
        if self.nodes > self.node_cap:
            self.aborted = True
            return False
        if (self.nodes & 31) == 0 and time.monotonic() > self._deadline:
            self.aborted = True
            return False
        unconn = [s for s in self.sensors if s not in R]
        if not unconn:
            return True
        if used == k:
            return False
        if used + self.lower_bound(R, unconn) > k:
            return False
        remaining = k - used
        reach = remaining * self.rc
        cands = []
        for c in frontier:
            md = min(d(c, s) for s in unconn)
            if md > reach:
                continue          # prune 3: cannot reach any sensor with the budget left
            cands.append((md, c))
        cands.sort()
        for _, c in cands:
            self.candidates_tried += 1
            R2 = set(R)
            R2.add(c)
            f2 = set(frontier)
            f2.discard(c)
            self.expand(R2, [c], f2)
            trail.append(c)
            if self._dfs(R2, f2, used + 1, k, trail):
                return True
            trail.pop()
        return False

    def greedy(self):
        """Chain relays towards the nearest unconnected sensor: an upper bound."""
        R = {self.base}
        frontier = set()
        self.expand(R, [self.base], frontier)
        relays = []
        guard = 0
        while True:
            unconn = [s for s in self.sensors if s not in R]
            if not unconn:
                return relays
            if not frontier or guard > len(self.sensors) * 8 + 8:
                return None
            guard += 1
            c = min(frontier, key=lambda x: min(d(x, s) for s in unconn))
            frontier.discard(c)
            R.add(c)
            relays.append(c)
            self.expand(R, [c], frontier)

    def solve(self):
        t0 = time.monotonic()
        self._deadline = t0 + self.time_cap
        R = {self.base}
        frontier = set()
        self.expand(R, [self.base], frontier)
        unconn = [s for s in self.sensors if s not in R]
        root_lb = self.lower_bound(R, unconn)
        ub_relays = self.greedy()
        ub = len(ub_relays) if ub_relays is not None else None
        best, best_nodes = None, 0
        for k in range(root_lb, (ub if ub is not None else root_lb + 6) + 1):
            R0 = {self.base}
            f0 = set()
            self.expand(R0, [self.base], f0)
            trail = []
            if self._dfs(R0, f0, 0, k, trail):
                best = list(trail)
                break
            if self.aborted:
                break
        return {
            "sensors": len(self.sensors),
            "connected_at_root": len(self.sensors) - len(unconn),
            "root_lower_bound": root_lb,
            "greedy_upper_bound": ub,
            "relays": None if best is None else len(best),
            "relay_cells": best,
            "nodes": self.nodes,
            "candidates_tried": self.candidates_tried,
            "aborted": self.aborted,
            "exact": (best is not None) and not self.aborted,
            "seconds": round(time.monotonic() - t0, 3),
        }


def brute_force_min(terrain, sensors, rc=C.RC, max_k=3):
    """Exhaustive minimum for tiny instances, used to check the search."""
    import itertools
    free = [c for c in terrain.free_cells()
            if c != tuple(terrain.base) and c not in set(sensors)]
    base = tuple(terrain.base)
    sens = [tuple(x) for x in sensors]

    def adj(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1]) <= rc and terrain.los(a, b)

    def connected(relays):
        nodes = [base] + sens + list(relays)
        seen = {0}
        stack = [0]
        while stack:
            u = stack.pop()
            for v in range(len(nodes)):
                if v not in seen and adj(nodes[u], nodes[v]):
                    seen.add(v)
                    stack.append(v)
        return all(i in seen for i in range(1, len(sens) + 1))

    for k in range(0, max_k + 1):
        for combo in itertools.combinations(free, k):
            if connected(combo):
                return k
    return None


# ---- instances ------------------------------------------------------------
def arc_instance(size, n_sensors, wall=False, dist_factor=0.88, seed=0, span_deg=74.0):
    """Base at (2,2); n sensors spread on an arc at roughly dist_factor * size
    from the base, so the distance to the base grows with the grid. With
    wall=True a vertical wall with a single gap sits between the base and the
    sensors, so line of sight rather than distance forces the detour."""
    obstacles = []
    if wall:
        gap_y0 = size // 2 - 1
        xw = size // 2
        obstacles = [(xw, 0, xw + 2, gap_y0), (xw, gap_y0 + 3, xw + 2, size)]
    t = Terrain(size=size, obstacles=obstacles, base=(2, 2), name=f"reduced-{size}")
    rng = np.random.default_rng(seed)
    radius = dist_factor * size
    span = math.radians(span_deg)
    start = math.radians(8.0)
    want = []
    for i in range(n_sensors):
        a = start + span * (i + 0.5) / n_sensors
        x = 2 + radius * math.cos(a)
        y = 2 + radius * math.sin(a)
        x = int(round(min(max(x, 0), size - 1)))
        y = int(round(min(max(y, 0), size - 1)))
        want.append((x, y))
    # push any sensor that landed in a wall or on a duplicate to a nearby free cell
    used, sens = set(), []
    free = set(t.free_cells())
    for (x, y) in want:
        if (x, y) in free and (x, y) not in used:
            used.add((x, y))
            sens.append((x, y))
            continue
        best, bd = None, None
        for (fx, fy) in t.free_cells():
            dd = (fx - x) ** 2 + (fy - y) ** 2
            if (fx, fy) in used:
                continue
            if bd is None or dd < bd:
                best, bd = (fx, fy), dd
        used.add(best)
        sens.append(best)
    return t, sens


def ga_deployment(terrain, seed=7, budget=6000):
    """A real GA run on the real terrain: the active sensor set of the best
    individual, which on terrain B is usually disconnected."""
    terrain.precompute_coverage(C.RS)
    model = WSNModel(terrain)
    ga = GA(model, budget=budget, seed=seed)
    best, score = ga.run()
    return model, best, score


def _load():
    path = os.path.join(ROOT, "experiments", "backtracking.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f), path
    return {"config": {"rc": C.RC}, "size_series": [], "sensor_series": [],
            "wall_series": [], "real": {}, "ma_compare": {}, "verify": []}, path


def _save(out, path):
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", os.path.relpath(path, ROOT), flush=True)


def stage_size(node_cap, time_cap):
    out, path = _load()
    out["config"].update({"node_cap": node_cap, "time_cap": time_cap})
    out["size_series"] = []
    for S in (24, 28, 32, 36, 40, 48, 56, 64, 80):
        t, sens = arc_instance(S, 2, wall=False)
        r = RelaySearch(t, sens, node_cap=node_cap, time_cap=time_cap).solve()
        r["size"] = S
        out["size_series"].append(r)
        print(f"S={S:3d} LB={r['root_lower_bound']} UB={r['greedy_upper_bound']} k={r['relays']} "
              f"nodes={r['nodes']:>8,} exact={r['exact']} t={r['seconds']:.2f}", flush=True)
        _save(out, path)


def stage_sensor(node_cap, time_cap):
    out, path = _load()
    out["sensor_series"] = []
    for n in (1, 2, 3, 4):
        t, sens = arc_instance(40, n, wall=False)
        r = RelaySearch(t, sens, node_cap=node_cap, time_cap=time_cap).solve()
        r["size"] = 40
        r["n_sensors"] = len(sens)
        out["sensor_series"].append(r)
        print(f"S=40 n={len(sens)} LB={r['root_lower_bound']} k={r['relays']} nodes={r['nodes']:>8,} "
              f"exact={r['exact']} t={r['seconds']:.2f}", flush=True)
        _save(out, path)


def stage_wall(node_cap, time_cap):
    out, path = _load()
    out["wall_series"] = []
    for S in (28, 32, 40, 48):
        t, sens = arc_instance(S, 2, wall=True)
        r = RelaySearch(t, sens, node_cap=node_cap, time_cap=time_cap).solve()
        r["size"] = S
        out["wall_series"].append(r)
        print(f"wall S={S} LB={r['root_lower_bound']} UB={r['greedy_upper_bound']} k={r['relays']} "
              f"nodes={r['nodes']:>8,} exact={r['exact']} t={r['seconds']:.2f}", flush=True)
        _save(out, path)


def stage_verify():
    out, path = _load()
    out["verify"] = []
    for (S, n, wall) in ((16, 2, False), (20, 2, False), (16, 2, True), (20, 3, True), (24, 2, True)):
        t, sens = arc_instance(S, n, wall=wall)
        r = RelaySearch(t, sens, node_cap=200000, time_cap=20).solve()
        bf = brute_force_min(t, sens, max_k=4)
        rec = {"size": S, "n": n, "wall": wall, "search": r["relays"], "brute_force": bf,
               "nodes": r["nodes"], "agree": r["relays"] == bf}
        out["verify"].append(rec)
        print(f"verify S={S} n={n} wall={wall} search={r['relays']} brute={bf} agree={rec['agree']}", flush=True)
    _save(out, path)


def stage_real(node_cap, time_cap):
    out, path = _load()
    tb = corridor_terrain()
    terrain_ok = False
    for seed in range(8):
        model, ind, score = ga_deployment(tb, seed=seed, budget=1500)
        pts = model.active_positions(ind)
        conn = sum(model.reachable(pts))
        if conn < len(pts):
            terrain_ok = True
            break
    r = RelaySearch(tb, pts, node_cap=node_cap, time_cap=time_cap).solve()
    r.update({"terrain": "B", "ga_seed": seed, "ga_budget": 1500,
              "active_sensors": len(pts), "connected_sensors": int(conn),
              "disconnected": bool(terrain_ok)})
    out["real"]["B"] = r
    print(f"terrain B seed {seed}: {len(pts)} sensors, {conn} connected, LB={r['root_lower_bound']} "
          f"UB={r['greedy_upper_bound']} k={r['relays']} nodes={r['nodes']:,} aborted={r['aborted']} "
          f"t={r['seconds']:.2f}", flush=True)
    _save(out, path)


def stage_ma(node_cap, time_cap):
    out, path = _load()
    S, n = 40, 2
    t, sens = arc_instance(S, n, wall=False)
    t.precompute_coverage(C.RS)
    m = WSNModel(t)
    ind = Individual(np.zeros((C.N_MAX, 2), dtype=np.int64), np.zeros(C.N_MAX, dtype=bool))
    for i, p in enumerate(sens):
        ind.pos[i] = p
        ind.active[i] = True
    MAclass = make_ma_class(guided=True)
    alg = MAclass(m, seed=11)
    comps, base_comp, pts = m.components(ind)
    before = m.coverage_of(pts)
    start = ind.pos.copy()
    t0 = time.monotonic()
    calls = 0
    while len(comps) > 1 and calls < 400:
        alg._repair_connectivity(ind)
        calls += 1
        comps, base_comp, pts = m.components(ind)
    elapsed = time.monotonic() - t0
    after = m.coverage_of(pts)
    moved = int((start != ind.pos).any(axis=1).sum())
    r2 = RelaySearch(t, sens, node_cap=node_cap, time_cap=time_cap).solve()
    out["ma_compare"] = {
        "size": S, "sensors": len(sens), "exact_relays": r2["relays"],
        "exact_nodes": r2["nodes"], "exact_seconds": r2["seconds"], "exact_exact": r2["exact"],
        "ma_repair_calls": calls, "ma_seconds": round(elapsed, 5),
        "ma_components_left": len(comps), "ma_sensors_moved": moved,
        "coverage_before": before, "coverage_after": after,
        "coverage_after_all_sensors": m.coverage_of([tuple(p) for p in ind.pos[ind.active]]),
    }
    print(json.dumps(out["ma_compare"], indent=1), flush=True)
    _save(out, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all",
                    choices=["all", "size", "sensor", "wall", "real", "ma", "verify"])
    ap.add_argument("--nodes", type=int, default=400_000)
    ap.add_argument("--seconds", type=float, default=6.0)
    a = ap.parse_args()
    if a.stage in ("all", "verify"):
        stage_verify()
    if a.stage in ("all", "size"):
        stage_size(a.nodes, a.seconds)
    if a.stage in ("all", "sensor"):
        stage_sensor(a.nodes, a.seconds)
    if a.stage in ("all", "wall"):
        stage_wall(a.nodes, a.seconds)
    if a.stage in ("all", "real"):
        stage_real(a.nodes, a.seconds)
    if a.stage in ("all", "ma"):
        stage_ma(a.nodes, a.seconds)


if __name__ == "__main__":
    main()
