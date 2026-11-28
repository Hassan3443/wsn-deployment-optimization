"""Memetic algorithm (member 4): the GA plus a local optimisation phase.

On every LS_EVERY-th offspring the MA inspects the network and repairs it
directly:
  * coverage holes: an uncovered cell is chosen at random and the nearest
    active sensor is nudged a few grid units towards it (or an inactive sensor
    is switched on at the hole if no active sensor is within 3 * rs);
  * isolated subgraphs: the sensor that is closest to the base component (or
    to the base station when no sensor is in its component) is nudged towards
    it, to restore a communication route.
A candidate repair costs one fitness evaluation, is kept only when it improves
the fitness (first improvement), and a kept repair is written back into the
individual (Lamarckian evolution: the repaired coordinates are inherited).
Repairs are counted against the same evaluation budget as the GA.
With guided=False the repair targets are random cells instead (ablation).
"""
import numpy as np
from wsn import config as C


class MA:  # mixed into GA by make_ma_class()
    ls_rounds = C.LS_ROUNDS
    guided = True

    def local_search(self, ind, score):
        rng = self.rng
        best_f = score[0]
        for _ in range(self.ls_rounds):
            cand = ind.copy()
            if rng.random() < 0.5:
                self._repair_coverage(cand)
            else:
                self._repair_connectivity(cand)
            s = self.evaluate(cand)          # raises BudgetExhausted when spent
            if s[0] > best_f:
                ind, best_f, score = cand, s[0], s
        return ind, score

    def _repair_coverage(self, ind):
        model = self.model
        pts = model.active_positions(ind)
        ok = model.reachable(pts)
        model.coverage_of([p for p, k in zip(pts, ok) if k])   # fills model._scratch
        if self.guided:
            holes = np.where(model._coverable & ~model._scratch)[0]
        else:
            holes = np.where(model._coverable)[0]      # ablation: any free cell
        if len(holes) == 0:
            return
        hole = holes[self.rng.integers(len(holes))]
        hx, hy = int(hole % model.terrain.size), int(hole // model.terrain.size)
        active_idx = np.where(ind.active)[0]
        if len(active_idx) == 0:
            return
        d = np.hypot(ind.pos[active_idx, 0] - hx, ind.pos[active_idx, 1] - hy)
        if d.min() > 3 * model.rs:
            inactive = np.where(~ind.active)[0]
            if len(inactive) > 0:
                j = inactive[self.rng.integers(len(inactive))]
                ind.pos[j] = (hx, hy)
                ind.active[j] = True
                return
        self._nudge(ind, active_idx[int(np.argmin(d))], (hx, hy))

    def _repair_connectivity(self, ind):
        model = self.model
        comps, base_comp, pts = model.components(ind)
        if len(comps) <= 1:
            return
        active_idx = np.where(ind.active)[0]
        n = len(pts)
        base_members = [m for m in comps[base_comp] if m < n]
        targets = [pts[b] for b in base_members] or [model.terrain.base]
        isolated = [c for i, c in enumerate(comps) if i != base_comp]
        comp = isolated[self.rng.integers(len(isolated))]
        sensors = [m for m in comp if m < n]
        if not sensors:
            return
        best = None
        for m in sensors:
            for tg in targets:
                dd = model.terrain.dist(pts[m], tg)
                if best is None or dd < best[0]:
                    best = (dd, m, tg)
        _, m, tg = best
        self._nudge(ind, active_idx[m], tg)

    def _nudge(self, ind, k, target, max_step=4):
        """Move sensor k 2..max_step grid units towards target; if that cell is
        inside an obstacle try shorter steps, else leave it where it is."""
        model = self.model
        x, y = int(ind.pos[k, 0]), int(ind.pos[k, 1])
        vx, vy = int(target[0]) - x, int(target[1]) - y
        norm = max(1.0, float(np.hypot(vx, vy)))
        step = int(self.rng.integers(2, max_step + 1))
        for s in range(step, 0, -1):
            nx = int(np.clip(round(x + s * vx / norm), 0, model.terrain.size - 1))
            ny = int(np.clip(round(y + s * vy / norm), 0, model.terrain.size - 1))
            if not model.terrain.in_obstacle(nx, ny):
                ind.pos[k] = (nx, ny)
                return


def make_ma_class(guided=True):
    from wsn.ga import GA

    class MemeticAlgorithm(MA, GA):
        pass
    MemeticAlgorithm.guided = guided
    return MemeticAlgorithm
