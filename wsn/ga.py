"""Genetic algorithm (member 3).

Evolves the coordinates of the sensor nodes. Representation: a fixed pool of
N_MAX candidate positions with active flags (variable effective length without
variable-length crossover). Operators: tournament selection, uniform
crossover per slot, coordinate-jitter mutation, add/remove (toggle) mutation,
elitism, and a repair step that moves sensors out of obstacles.

Every run is limited by a budget of fitness evaluations (the same number for
every algorithm), not by a number of generations. Elite scores are reused, so
elites cost no evaluation. The returned solution is the best individual seen.

Survivors: by default the best `elite` individuals survive unchanged into the
next generation (elitist truncation). With survivor="steady" each accepted
offspring replaces the worst individual of the population (steady state), so
there are no generations of fixed length; one generation is one pair of parents.

Note on crossover: slot i of two parents has no fixed meaning in general
("competing conventions"). With the jittered-grid start the slots begin
spatially aligned, which is why index-wise crossover works at all; the
random-initialisation variant (init="random") measures what happens without it.
"""
import time
import numpy as np
from wsn import config as C
from wsn.model import Individual


class BudgetExhausted(Exception):
    pass


def nearest_free(terrain, x, y):
    """Close free cell to (x, y): scan growing square rings and take the Euclidean
    nearest inside the first ring that has a free cell (a diagonal cell of a later
    ring is rarely nearer, so this is an approximation of the exact nearest)."""
    size = terrain.size
    for rad in range(1, size):
        best, bd = None, None
        for dx in range(-rad, rad + 1):
            for dy in range(-rad, rad + 1):
                if max(abs(dx), abs(dy)) != rad:
                    continue
                xx, yy = x + dx, y + dy
                if 0 <= xx < size and 0 <= yy < size and not terrain.in_obstacle(xx, yy):
                    d = dx * dx + dy * dy
                    if bd is None or d < bd:
                        best, bd = (xx, yy), d
        if best is not None:
            return best
    return None


def repair(model, ind, rng):
    """Sensors must not sit inside obstacles: move them to the nearest free cell."""
    for k in range(model.n_max):
        x, y = int(ind.pos[k, 0]), int(ind.pos[k, 1])
        if model.terrain.in_obstacle(x, y):
            found = nearest_free(model.terrain, x, y)
            if found is None:
                free = model.terrain.free_cells()
                found = free[rng.integers(len(free))]
            ind.pos[k] = found


class GA:
    def __init__(self, model, pop_size=C.POP, budget=C.BUDGET, tournament=C.TOURNAMENT,
                 cx_rate=C.CX_RATE, mut_pos=C.MUT_POS, mut_toggle=C.MUT_TOGGLE,
                 elite=C.ELITE, n_start=C.N_START, init="grid", seed=0,
                 survivor="generational", ls_every=C.LS_EVERY):
        self.model = model
        self.pop_size, self.budget = pop_size, budget
        self.tournament, self.cx_rate = tournament, cx_rate
        self.mut_pos, self.mut_toggle = mut_pos, mut_toggle
        self.elite, self.n_start, self.init = elite, n_start, init
        self.survivor = survivor   # "generational" (elitist truncation) or "steady" (replace worst)
        self.ls_every = ls_every   # MA hook: local search on every ls_every-th offspring
        self.rng = np.random.default_rng(seed)
        self.evals = 0
        self.best = None          # (Individual, score tuple) best seen so far
        self.trace = []           # best fitness so far, every 50 evaluations
        self.gen_trace = []       # best fitness so far after each generation (index 0 = initial population)
        self.init_best = None     # best fitness in the initial population
        self.generations = 0

    # ----------------------------------------------------------- bookkeeping
    def evaluate(self, ind):
        if self.evals >= self.budget:
            raise BudgetExhausted
        self.evals += 1
        s = self.model.fitness(ind)
        if self.best is None or s[0] > self.best[1][0]:
            self.best = (ind.copy(), s)
        if self.evals % 50 == 0:
            self.trace.append(self.best[1][0])
        return s

    # ------------------------------------------------------------- operators
    def _select(self, pop, fits):
        cand = self.rng.integers(0, len(pop), size=self.tournament)
        return pop[cand[int(np.argmax([fits[c] for c in cand]))]]

    def _crossover(self, a, b):
        if self.rng.random() > self.cx_rate:
            return a.copy(), b.copy()
        mask = self.rng.random(self.model.n_max) < 0.5
        c1 = Individual(np.where(mask[:, None], a.pos, b.pos), np.where(mask, a.active, b.active))
        c2 = Individual(np.where(mask[:, None], b.pos, a.pos), np.where(mask, b.active, a.active))
        return c1, c2

    def _mutate(self, ind):
        rng = self.rng
        size = self.model.terrain.size
        for k in range(self.model.n_max):
            if rng.random() < self.mut_pos:
                step = rng.integers(-3, 4, size=2)
                ind.pos[k] = (int(np.clip(ind.pos[k, 0] + step[0], 0, size - 1)),
                              int(np.clip(ind.pos[k, 1] + step[1], 0, size - 1)))
            if rng.random() < self.mut_toggle:
                ind.active[k] = ~ind.active[k]
        repair(self.model, ind, rng)
        if ind.active.sum() == 0:
            ind.active[rng.integers(self.model.n_max)] = True

    # -------------------------------------------------------- initialisation
    def jittered_grid_individual(self, n_start=None):
        n_start = n_start or self.n_start
        ind = self.model.random_individual(self.rng, n_start)
        ind.active[:] = False          # only the n_start grid sensors are on
        for k, pt in enumerate(self._jittered_grid(n_start)):
            ind.pos[k] = pt
            ind.active[k] = True
        repair(self.model, ind, self.rng)
        return ind

    def initial_population(self):
        pop = []
        for _ in range(self.pop_size):
            if self.init == "grid":
                ind = self.jittered_grid_individual()
            else:   # "random": n_start sensors at uniformly random free cells
                ind = self.model.random_individual(self.rng, self.n_start)
            pop.append(ind)
        return pop

    def _jittered_grid(self, n):
        """About n points on a jittered square grid. The grid has side*side >= n
        points; the surplus points are dropped at random so that no region of the
        map is systematically left without a sensor."""
        size = self.model.terrain.size
        side = int(np.ceil(np.sqrt(n)))
        pts = []
        for i in range(side):
            for j in range(side):
                x = (i + 0.5) * size / side + self.rng.normal(0, size / side * 0.25)
                y = (j + 0.5) * size / side + self.rng.normal(0, size / side * 0.25)
                pts.append((int(np.clip(x, 0, size - 1)), int(np.clip(y, 0, size - 1))))
        keep = self.rng.permutation(len(pts))[:n]
        return [pts[i] for i in keep]

    def _close_trace(self):
        """Record the best fitness seen when the run ends, so the per-generation
        curve always ends on the returned solution even when the evaluation
        budget stops the last generation halfway."""
        if self.best is not None:
            self.gen_trace.append(self.best[1][0])

    def local_search(self, ind, score):
        """Hook the Memetic Algorithm overrides. The GA does nothing."""
        return ind, score

    # ------------------------------------------------------------------- run
    def run(self):
        if self.survivor == "steady":
            return self._run_steady()
        t0 = time.time()
        try:
            pop = self.initial_population()
            scored = [self.evaluate(ind) for ind in pop]
            self.init_best = max(s[0] for s in scored)
            self.gen_trace.append(self.best[1][0])      # generation 0: initial population
            while True:
                self.generations += 1
                fits = [s[0] for s in scored]
                order = np.argsort(fits)[::-1]
                new_pop = [pop[i].copy() for i in order[:self.elite]]
                new_sc = [scored[i] for i in order[:self.elite]]
                n_off = 0
                while len(new_pop) < self.pop_size:
                    p1 = self._select(pop, fits)
                    p2 = self._select(pop, fits)
                    for c in self._crossover(p1, p2):
                        if len(new_pop) >= self.pop_size:
                            break
                        self._mutate(c)
                        s = self.evaluate(c)
                        if n_off % self.ls_every == 0:
                            c, s = self.local_search(c, s)
                        n_off += 1
                        new_pop.append(c)
                        new_sc.append(s)
                pop, scored = new_pop, new_sc
                self.gen_trace.append(self.best[1][0])  # best so far at the end of this generation
        except BudgetExhausted:
            pass
        self._close_trace()          # the budget can stop a generation halfway
        best, score = self.best
        self.seconds = time.time() - t0
        return best, score

    def _run_steady(self):
        """Steady-state survivors: one pair of parents per generation, each
        accepted offspring replaces the worst individual (if it is better)."""
        t0 = time.time()
        n_off = 0
        try:
            pop = self.initial_population()
            scored = [self.evaluate(ind) for ind in pop]
            self.init_best = max(s[0] for s in scored)
            self.gen_trace.append(self.best[1][0])
            while True:
                self.generations += 1
                fits = [s[0] for s in scored]
                p1 = self._select(pop, fits)
                p2 = self._select(pop, fits)
                for c in self._crossover(p1, p2):
                    self._mutate(c)
                    s = self.evaluate(c)
                    if n_off % self.ls_every == 0:
                        c, s = self.local_search(c, s)
                    n_off += 1
                    worst = int(np.argmin(fits))
                    if s[0] > fits[worst]:
                        pop[worst], scored[worst], fits[worst] = c, s, s[0]
                self.gen_trace.append(self.best[1][0])
        except BudgetExhausted:
            pass
        self._close_trace()          # the budget can stop a generation halfway
        best, score = self.best
        self.seconds = time.time() - t0
        return best, score
