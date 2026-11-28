"""WSN model: sensor individual, coverage, connectivity, fitness (member 2).

An individual is a fixed pool of N_MAX candidate sensors on integer grid
cells, each with an active flag.

Fitness (higher is better):
    W_COV * (cells covered by base-connected sensors)
      - (number of active sensors)
      - W_DISC * (active sensors that cannot reach the base)
A sensor that cannot reach the base station through the multi-hop graph earns
no coverage credit. With W_COV = 2 one newly covered cell is worth more than
one extra sensor, so full coverage is reachable and preferred; among fully
covered, fully connected networks fewer sensors win.
"""
import numpy as np
from collections import deque
from wsn import config as C


class Individual:
    __slots__ = ("pos", "active")

    def __init__(self, pos, active):
        self.pos = pos        # int array (N_MAX, 2)
        self.active = active  # bool array (N_MAX,)

    def copy(self):
        return Individual(self.pos.copy(), self.active.copy())


class WSNModel:
    def __init__(self, terrain, rs=C.RS, rc=C.RC, n_max=C.N_MAX,
                 w_cov=C.W_COV, w_disc=C.W_DISC, w_count=1.0):
        self.terrain = terrain
        self.rs, self.rc, self.n_max = rs, rc, n_max
        self.w_cov, self.w_disc, self.w_count = w_cov, w_disc, w_count
        n = terrain.size * terrain.size
        self._scratch = np.zeros(n, dtype=bool)
        # every free cell covers itself, so the coverable set is all free cells
        self._coverable = ~terrain._blocked.reshape(-1)
        self.n_coverable = int(self._coverable.sum())

    def random_individual(self, rng, n_start=25):
        free = self.terrain.free_cells()
        idx = rng.choice(len(free), size=self.n_max, replace=True)
        pos = np.array([free[i] for i in idx], dtype=np.int64)
        active = np.zeros(self.n_max, dtype=bool)
        active[:n_start] = True
        rng.shuffle(active)
        return Individual(pos, active)

    def active_positions(self, ind):
        return [tuple(p) for p, a in zip(ind.pos, ind.active) if a]

    def _graph(self, pts):
        """Adjacency lists over the sensors plus the base station (last node)."""
        t = self.terrain
        nodes = pts + [t.base]
        n = len(nodes)
        arr = np.array(nodes, dtype=float)
        d = np.hypot(arr[:, None, 0] - arr[None, :, 0], arr[:, None, 1] - arr[None, :, 1])
        adj = [[] for _ in range(n)]
        ii, jj = np.where(np.triu(d <= self.rc, k=1))
        for i, j in zip(ii.tolist(), jj.tolist()):
            if t.los(nodes[i], nodes[j]):
                adj[i].append(j)
                adj[j].append(i)
        return adj

    def reachable(self, pts):
        """Boolean list: which of the sensors can reach the base station."""
        n = len(pts)
        adj = self._graph(pts)
        seen = [False] * (n + 1)
        seen[n] = True
        dq = deque([n])
        while dq:
            u = dq.popleft()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    dq.append(v)
        return seen[:n]

    def coverage_of(self, pts):
        self._scratch[:] = False
        for p in pts:
            self._scratch[self.terrain.coverage_list(p)] = True
        return int(self._scratch.sum())

    def coverage(self, ind, connected_only=True):
        """(covered cells, fraction). By default only base-connected sensors count."""
        pts = self.active_positions(ind)
        if connected_only:
            ok = self.reachable(pts)
            pts = [p for p, k in zip(pts, ok) if k]
        c = self.coverage_of(pts)
        return c, c / self.n_coverable

    def connectivity(self, ind):
        """(connected active sensors, fraction of active sensors)."""
        pts = self.active_positions(ind)
        if not pts:
            return 0, 1.0
        c = sum(self.reachable(pts))
        return c, c / len(pts)

    def components(self, ind):
        """Connected components over the active sensors plus the base station
        (node index len(pts)). Returns (components, base component id, pts)."""
        pts = self.active_positions(ind)
        n = len(pts)
        adj = self._graph(pts)
        comp_id = [-1] * (n + 1)
        comps = []
        for s in range(n + 1):
            if comp_id[s] != -1:
                continue
            cid = len(comps)
            stack, members = [s], []
            comp_id[s] = cid
            while stack:
                u = stack.pop()
                members.append(u)
                for v in adj[u]:
                    if comp_id[v] == -1:
                        comp_id[v] = cid
                        stack.append(v)
            comps.append(members)
        return comps, comp_id[n], pts

    def fitness(self, ind):
        """Returns (fitness, coverage fraction from connected sensors,
        connected fraction of active sensors, number of active sensors)."""
        pts = self.active_positions(ind)
        n = len(pts)
        if n == 0:
            return 0.0, 0.0, 1.0, 0
        ok = self.reachable(pts)
        cov = self.coverage_of([p for p, k in zip(pts, ok) if k])
        n_conn = sum(ok)
        f = self.w_cov * cov - self.w_count * n - self.w_disc * (n - n_conn)
        return f, cov / self.n_coverable, n_conn / n, n
