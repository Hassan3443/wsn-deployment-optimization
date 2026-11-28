"""Baselines (member 5): random search over jittered grids and a greedy
set-cover placement."""
import numpy as np
from wsn import config as C
from wsn.ga import GA, BudgetExhausted
from wsn.model import Individual


class RandomSearch(GA):
    """Evaluate independent random jittered-grid individuals (45..60 sensors)
    until the evaluation budget is spent; keep the best."""
    def run(self):
        import time
        t0 = time.time()
        try:
            while True:
                n = int(self.rng.integers(self.n_start, self.model.n_max + 1))
                self.evaluate(self.jittered_grid_individual(n))
                self.generations += 1
        except BudgetExhausted:
            pass
        self.init_best = self.best[1][0]
        self.seconds = time.time() - t0
        return self.best


def greedy_placement(model):
    """Greedy set cover with connectivity: repeatedly activate the free cell,
    reachable from the base network (within rc and with LoS of the base or an
    already placed sensor), that covers the most still-uncovered cells."""
    t = model.terrain
    covered = np.zeros(t.size * t.size, dtype=bool)
    placed = []
    free = t.free_cells()
    free_arr = np.array(free)
    nodes = [t.base]
    while covered[model._coverable].sum() < model.n_coverable and len(placed) < 150:
        # candidates: free cells within rc of any node and with LoS to it
        node_arr = np.array(nodes, dtype=float)
        d = np.hypot(free_arr[:, None, 0] - node_arr[None, :, 0],
                     free_arr[:, None, 1] - node_arr[None, :, 1])
        near = np.where((d <= model.rc).any(axis=1))[0]
        best, best_gain = None, 0
        for i in near.tolist():
            p = free[i]
            gain = int((~covered[t.coverage_list(p)]).sum())
            if gain <= best_gain:
                continue
            ok = any(d[i, j] <= model.rc and t.los(p, nodes[j]) for j in range(len(nodes)))
            if ok:
                best, best_gain = p, gain
        if best is None:
            break
        placed.append(best)
        nodes.append(best)
        covered[t.coverage_list(best)] = True
    size = max(model.n_max, len(placed))
    pos = np.zeros((size, 2), dtype=np.int64)
    act = np.zeros(size, dtype=bool)
    for k, p in enumerate(placed):
        pos[k], act[k] = p, True
    return Individual(pos, act)
