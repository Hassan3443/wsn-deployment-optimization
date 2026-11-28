"""WSN model: sensor individual, coverage, connectivity, fitness (member 2).

An individual is a fixed pool of N_MAX candidate sensors on integer grid
cells, each with an active flag. Fitness balances the three goals from the
project spec: full area coverage, full connectivity to the base station, and
as few active sensors as possible.
"""
import numpy as np
from collections import deque


class Individual:
    __slots__ = ("pos", "active")

    def __init__(self, pos, active):
        self.pos = pos        # int array (N_MAX, 2)
        self.active = active  # bool array (N_MAX,)

    def copy(self):
        return Individual(self.pos.copy(), self.active.copy())


class WSNModel:
    def __init__(self, terrain, rs=10, rc=15, n_max=40,
                 w_cov=100.0, w_conn=100.0, w_count=1.0):
        self.terrain = terrain
        self.rs = rs            # sensing range
        self.rc = rc            # communication range
        self.n_max = n_max
        self.w_cov = w_cov
        self.w_conn = w_conn
        self.w_count = w_count
        self._scratch = np.zeros(terrain.size * terrain.size, dtype=bool)
        # cells coverable at all (union over every free position): the honest
        # denominator for the coverage fraction
        coverable = np.zeros(terrain.size * terrain.size, dtype=bool)
        for cells in terrain._cov_lists.values():
            coverable[cells] = True
        self._coverable = coverable
        self.n_coverable = int(coverable.sum())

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

    def coverage(self, ind):
        """(number of covered coverable cells, coverage fraction)."""
        self._scratch[:] = False
        for p, a in zip(ind.pos, ind.active):
            if a:
                self._scratch[self.terrain.coverage_list(p)] = True
        cov = int((self._scratch & self._coverable).sum())
        return cov, cov / self.n_coverable

    def connectivity(self, ind):
        """(connected active sensors, fraction of active sensors).

        Graph over active sensors plus the base station; an edge exists when
        the pair is within communication range rc and has LoS. A sensor is
        connected when the base reaches it.
        """
        pts = self.active_positions(ind)
        n = len(pts)
        if n == 0:
            return 0, 1.0
        nodes = pts + [self.terrain.base]
        base_idx = n
        adj = [[] for _ in range(n + 1)]
        for i in range(n + 1):
            for j in range(i + 1, n + 1):
                if (self.terrain.dist(nodes[i], nodes[j]) <= self.rc
                        and self.terrain.los(nodes[i], nodes[j])):
                    adj[i].append(j)
                    adj[j].append(i)
        seen = [False] * (n + 1)
        seen[base_idx] = True
        dq = deque([base_idx])
        while dq:
            u = dq.popleft()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    dq.append(v)
        conn = sum(seen[:n])
        return conn, conn / n

    def components(self, ind):
        """List of components (sets of sensor indices into the active list);
        the component containing the base is marked separately."""
        pts = self.active_positions(ind)
        n = len(pts)
        nodes = pts + [self.terrain.base]
        adj = [[] for _ in range(n + 1)]
        for i in range(n + 1):
            for j in range(i + 1, n + 1):
                if (self.terrain.dist(nodes[i], nodes[j]) <= self.rc
                        and self.terrain.los(nodes[i], nodes[j])):
                    adj[i].append(j)
                    adj[j].append(i)
        comp_id = [-1] * (n + 1)
        comps = []
        base_comp = -1
        for s in range(n + 1):
            if comp_id[s] != -1:
                continue
            cid = len(comps)
            stack = [s]
            comp_id[s] = cid
            members = []
            while stack:
                u = stack.pop()
                members.append(u)
                for v in adj[u]:
                    if comp_id[v] == -1:
                        comp_id[v] = cid
                        stack.append(v)
            if s == n or n in members:
                base_comp = cid
            comps.append(members)
        return comps, base_comp, pts

    def fitness(self, ind):
        """Higher is better. Coverage and connectivity dominate; the sensor
        count breaks ties, so a fully covered, fully connected network with
        fewer sensors always wins."""
        _, cov_frac = self.coverage(ind)
        _, conn_frac = self.connectivity(ind)
        n_active = int(ind.active.sum())
        f = (self.w_cov * cov_frac + self.w_conn * conn_frac
             - self.w_count * n_active)
        return f, cov_frac, conn_frac, n_active
