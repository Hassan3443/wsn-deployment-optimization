"""Memetic algorithm (member 4): the GA plus a local optimisation phase.

After each evolutionary cycle the MA inspects the network and repairs it
directly:
  * coverage holes: an uncovered cell is found, and the nearest active sensor
    is nudged a few grid units towards it (or an inactive sensor is switched
    on at the hole if nothing is near);
  * isolated subgraphs: for every component that cannot reach the base
    station, the sensor closest to the base component is nudged towards it, a
    few grid units at a time, to restore a communication route.
Each candidate repair is kept only when it improves the fitness (Lamarckian
evolution: the repaired coordinates go back into the gene pool).
"""
import numpy as np


class MA:  # mixed in by subclassing GA in run scripts (see make_ma)
    ls_rounds = 8   # candidate repairs per local-search call

    def local_search(self, ind):
        model = self.model
        rng = self.rng
        best_f = model.fitness(ind)[0]
        for _ in range(self.ls_rounds):
            cand = ind.copy()
            kind = rng.random()
            if kind < 0.5:
                self._repair_coverage(cand)
            else:
                self._repair_connectivity(cand)
            f = model.fitness(cand)[0]
            if f > best_f:
                ind, best_f = cand, f
        return ind

    # ---------------------------------------------------------- coverage holes
    def _repair_coverage(self, ind):
        model = self.model
        model.coverage(ind)                       # fills model._scratch
        # cells that are coverable but not covered
        holes = np.where(model._coverable & ~model._scratch)[0]
        if len(holes) == 0:
            return
        hole = holes[self.rng.integers(len(holes))]
        hx, hy = int(hole % model.terrain.size), int(hole // model.terrain.size)
        active_idx = np.where(ind.active)[0]
        if len(active_idx) == 0:
            return
        d = np.hypot(ind.pos[active_idx, 0] - hx, ind.pos[active_idx, 1] - hy)
        k = active_idx[int(np.argmin(d))]
        if d.min() > 3 * model.rs:
            # nothing near: switch on an inactive sensor at the hole if possible
            inactive = np.where(~ind.active)[0]
            if len(inactive) > 0 and not model.terrain.in_obstacle(hx, hy):
                j = inactive[0]
                ind.pos[j] = (hx, hy)
                ind.active[j] = True
                return
        self._nudge(ind, k, (hx, hy))

    # ------------------------------------------------------ isolated subgraphs
    def _repair_connectivity(self, ind):
        model = self.model
        comps, base_comp, pts = model.components(ind)
        if len(comps) <= 1:
            return
        active_idx = np.where(ind.active)[0]
        base_members = [m for m in comps[base_comp] if m < len(pts)]
        for cid, members in enumerate(comps):
            if cid == base_comp:
                continue
            sensors = [m for m in members if m < len(pts)]
            if not sensors or not base_members:
                continue
            # pair (sensor in this component, sensor in base component) with
            # the smallest distance; nudge the isolated one towards the base one
            best = None
            for m in sensors:
                for b in base_members:
                    dd = model.terrain.dist(pts[m], pts[b])
                    if best is None or dd < best[0]:
                        best = (dd, m, b)
            _, m, b = best
            self._nudge(ind, active_idx[m], pts[b])
            break  # one component per local-search step

    # ------------------------------------------------------------------ helpers
    def _nudge(self, ind, k, target, max_step=4):
        """Move sensor k a few grid units towards target, staying free."""
        model = self.model
        x, y = int(ind.pos[k, 0]), int(ind.pos[k, 1])
        tx, ty = int(target[0]), int(target[1])
        vx, vy = tx - x, ty - y
        norm = max(1.0, float(np.hypot(vx, vy)))
        step = self.rng.integers(2, max_step + 1)
        nx = int(round(x + step * vx / norm))
        ny = int(round(y + step * vy / norm))
        nx = int(np.clip(nx, 0, model.terrain.size - 1))
        ny = int(np.clip(ny, 0, model.terrain.size - 1))
        if not model.terrain.in_obstacle(nx, ny):
            ind.pos[k] = (nx, ny)


def make_ma_class():
    from wsn.ga import GA
    class MemeticAlgorithm(MA, GA):
        pass
    return MemeticAlgorithm
