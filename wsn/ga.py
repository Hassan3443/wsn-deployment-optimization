"""Genetic algorithm (member 3).

Evolves the coordinates of the sensor nodes. Representation: a fixed pool of
N_MAX candidate positions with active flags (variable effective length without
variable-length crossover). Operators: tournament selection, uniform
crossover per slot, coordinate-jitter mutation, small add/remove (toggle)
mutation, elitism, and a repair step that moves sensors out of obstacles.
"""
import numpy as np
from wsn.model import Individual


def repair(model, ind, rng):
    """Sensors must not sit inside obstacles: relocate to a nearby free cell."""
    size = model.terrain.size
    free = model.terrain.free_cells()
    for k in range(model.n_max):
        x, y = int(ind.pos[k, 0]), int(ind.pos[k, 1])
        if model.terrain.in_obstacle(x, y):
            # nearest free cell by spiral search, else a random free cell
            found = None
            for rad in range(1, size):
                for dx in range(-rad, rad + 1):
                    for dy in (-rad, rad):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < size and 0 <= yy < size and not model.terrain.in_obstacle(xx, yy):
                            found = (xx, yy)
                            break
                    if found:
                        break
                    xx, yy = x + dx, y + rad
                    if 0 <= xx < size and 0 <= yy < size and not model.terrain.in_obstacle(xx, yy):
                        found = (xx, yy)
                        break
                    xx, yy = x + dx, y - rad
                    if 0 <= xx < size and 0 <= yy < size and not model.terrain.in_obstacle(xx, yy):
                        found = (xx, yy)
                        break
                if found:
                    break
            if found is None:
                found = free[rng.integers(len(free))]
            ind.pos[k] = found


class GA:
    def __init__(self, model, pop_size=40, generations=100, tournament=3,
                 cx_rate=0.9, mut_pos=0.15, mut_toggle=0.03, elite=2, seed=0):
        self.model = model
        self.pop_size = pop_size
        self.generations = generations
        self.tournament = tournament
        self.cx_rate = cx_rate
        self.mut_pos = mut_pos        # per-slot probability of a coordinate jitter
        self.mut_toggle = mut_toggle  # per-slot probability of an add/remove flip
        self.elite = elite
        self.rng = np.random.default_rng(seed)
        self.history = []  # per generation: (best fitness, coverage, connectivity, sensors)

    def _select(self, pop, fits):
        cand = self.rng.integers(0, len(pop), size=self.tournament)
        return pop[cand[np.argmax([fits[c] for c in cand])]]

    def _crossover(self, a, b):
        if self.rng.random() > self.cx_rate:
            return a.copy(), b.copy()
        mask = self.rng.random(self.model.n_max) < 0.5
        c1 = Individual(np.where(mask[:, None], a.pos, b.pos),
                        np.where(mask, a.active, b.active))
        c2 = Individual(np.where(mask[:, None], b.pos, a.pos),
                        np.where(mask, b.active, a.active))
        return c1, c2

    def _mutate(self, ind):
        rng = self.rng
        size = self.model.terrain.size
        for k in range(self.model.n_max):
            if rng.random() < self.mut_pos:
                step = rng.integers(-3, 4, size=2)  # a few grid units
                nx = int(np.clip(ind.pos[k, 0] + step[0], 0, size - 1))
                ny = int(np.clip(ind.pos[k, 1] + step[1], 0, size - 1))
                ind.pos[k] = (nx, ny)
            if rng.random() < self.mut_toggle:
                ind.active[k] = ~ind.active[k]
        repair(self.model, ind, rng)
        if ind.active.sum() == 0:      # never allow an empty network
            ind.active[rng.integers(self.model.n_max)] = True

    def initial_population(self, n_start=45):
        # heuristic start, disclosed in the README: n_start sensors begin on a
        # jittered grid spread over the terrain, the rest of the pool is random
        pop = []
        for _ in range(self.pop_size):
            ind = self.model.random_individual(self.rng, n_start)
            grid_pts = self._jittered_grid(n_start)
            for k, pt in enumerate(grid_pts):
                ind.pos[k] = pt
                ind.active[k] = True
            repair(self.model, ind, self.rng)
            pop.append(ind)
        return pop

    def _jittered_grid(self, n):
        size = self.model.terrain.size
        side = int(np.ceil(np.sqrt(n)))
        pts = []
        for i in range(side):
            for j in range(side):
                if len(pts) >= n:
                    break
                x = (i + 0.5) * size / side + self.rng.normal(0, size / side * 0.25)
                y = (j + 0.5) * size / side + self.rng.normal(0, size / side * 0.25)
                pts.append((int(np.clip(x, 0, size - 1)), int(np.clip(y, 0, size - 1))))
        return pts

    def local_search(self, ind):
        """Hook the Memetic Algorithm overrides. GA does nothing."""
        return ind

    def run(self):
        model = self.model
        pop = self.initial_population()
        scored = [model.fitness(ind) for ind in pop]
        for gen in range(self.generations):
            fits = [s[0] for s in scored]
            order = np.argsort(fits)[::-1]
            best = pop[order[0]]
            self.history.append(scored[order[0]])
            new_pop = [pop[i].copy() for i in order[:self.elite]]
            while len(new_pop) < self.pop_size:
                p1 = self._select(pop, fits)
                p2 = self._select(pop, fits)
                c1, c2 = self._crossover(p1, p2)
                self._mutate(c1)
                self._mutate(c2)
                new_pop.append(c1)
                if len(new_pop) < self.pop_size:
                    new_pop.append(c2)
            # memetic phase: local search on a few of the new individuals
            for i in range(self.elite, self.pop_size, 5):
                new_pop[i] = self.local_search(new_pop[i])
            pop = new_pop
            scored = [model.fitness(ind) for ind in pop]
        order = np.argsort([s[0] for s in scored])[::-1]
        best = pop[order[0]].copy()
        return best, scored[order[0]], self.history
