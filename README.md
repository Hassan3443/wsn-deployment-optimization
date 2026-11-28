# Wireless Sensor Network Deployment Optimisation (GA + Memetic Algorithm)

AI310/CS361 Artificial Intelligence course project (idea 21), team of 6.
Place the minimum number of sensors in a 2D terrain with obstacles so that the
area is fully covered (every free cell is within sensing range of at least one
sensor) and every sensor can route data back to the base station. Obstacles
block both sensing and communication line-of-sight (LoS).

## The model

- Terrain A: 100 x 100 grid, origin at the lower left, 4 rectangular obstacles
  given as (x0, y0, x1, y1), upper bound exclusive: (30,20,45,40), (60,55,80,75),
  (10,60,22,78), (55,10,70,22); 8,904 free cells. Base station at (5, 5).
  Terrains B (corridors) and C (scattered blocks) are in `wsn/terrain.py`.
- Sensing range rs = 10, communication range rc = 15 (rc < 2 rs, so full
  coverage does not imply connectivity: connectivity is a real constraint).
  Binary disk model with hard LoS blocking. No sensing decay, no energy model.
- LoS (`Terrain.los`): the segment is sampled 4 times per cell and the test
  fails if a sample falls in an obstacle cell. Endpoints are ordered first, so
  `los(p, q) == los(q, p)` (tested in `tests/`).
- Every free cell covers itself, so every free cell is coverable and 100%
  coverage is reachable in principle (the greedy baseline reaches it).
- An individual is a pool of 60 candidate sensors (x, y, active flag).
- Fitness (`wsn/model.py`), higher is better:

  `fitness = 2 * (cells covered by base-connected sensors) - (active sensors) - 3 * (active sensors that cannot reach the base)`

  Only sensors that can reach the base station through the multi-hop graph
  earn coverage credit. One covered cell (2 points) is worth more than one
  extra sensor (1 point), so closing a coverage hole is always worth a sensor
  that closes it. A solution is feasible when coverage is 100% and all active
  sensors are connected.

## Algorithms and parameters (all in `wsn/config.py`)

| parameter | value |
|---|---|
| budget | 40,000 fitness evaluations per run, identical for every algorithm (counted in code; elite scores are reused) |
| population | 30, elitism 2, tournament size 3 |
| crossover | uniform per slot, probability 0.9 |
| mutation | per slot: coordinate jitter of up to +-3 cells with p = 0.15, add/remove flip with p = 0.03 |
| repair | a sensor inside an obstacle moves to the nearest free cell (ring search on all four sides) |
| initial population | 45 sensors on a jittered grid (heuristic, disclosed); `init="random"` variants use uniformly random cells |
| MA local search | on every 5th offspring: up to 8 candidate repairs, each costs one evaluation and is kept only if fitness improves (first improvement, Lamarckian: the repaired individual replaces the offspring) |
| MA repairs | coverage: pick an uncovered cell, nudge the nearest active sensor 2 to 4 cells towards it (or switch on a spare sensor there if none is within 3 rs). Connectivity: pick a component cut off from the base and nudge its sensor closest to the base component (or to the base station if no sensor is in that component) |

Known limits: index-wise uniform crossover has the "competing conventions"
problem, because slot i has no fixed meaning. It works here only because the
grid start aligns the slots spatially; the random-init runs show what happens
without that.

## Baselines

- Random search: independent random jittered-grid individuals (45 to 60
  sensors), same evaluation budget.
- Greedy set cover (`wsn/baselines.py`): repeatedly place a sensor at the free
  cell, linked to the base network by range and LoS, that covers the most
  uncovered cells. Deterministic.
- Ablations: GA and MA with random initial population; MA with unguided local
  search (random target cells instead of coverage holes).

## Experiments

```bash
pip install -r requirements.txt
python -m unittest discover tests      # sanity tests
python main.py [seed]                  # one GA and one MA run
python experiments/run_experiments.py  # all runs (resumable, about 1.5 h on one core)
python experiments/analyze.py          # tables (experiments/summary.md) and plots
```

Terrain A: 30 seeds for GA, MA, GA/MA with random init and unguided MA, 20 seeds
for random search. Terrains B and C: 5 seeds for GA and MA. GA and MA share
seeds (same initial population); the tests treat samples as independent.
Statistics: mean +/- std with ddof = 1, two-sided Mann-Whitney U, Cliff's
delta, bootstrap 95% CI of the mean difference. Raw data:
`experiments/results.json` (with the configuration it was produced with).
Seconds per run were measured on one shared core and are only indicative.

### Terrain A (main, 30 seeds; random search 20)

| algorithm | runs | fitness | coverage % | sensors | feasible (100% cov, all connected) | seconds/run |
|---|---|---|---|---|---|---|
| GA | 30 | 17328 +/- 133 | 97.62 +/- 0.76 | 55.3 +/- 2.1 | 0/30 | 17.9 |
| MA | 30 | 17415 +/- 161 | 98.10 +/- 0.91 | 54.3 +/- 1.9 | 0/30 | 17.2 |
| GA, random init | 30 | 16970 +/- 260 | 95.59 +/- 1.46 | 53.6 +/- 1.8 | 0/30 | 17.7 |
| MA, random init | 30 | 17049 +/- 244 | 96.04 +/- 1.37 | 53.0 +/- 2.4 | 0/30 | 16.7 |
| MA, unguided local search | 30 | 17214 +/- 229 | 96.97 +/- 1.29 | 54.3 +/- 2.0 | 0/30 | 25.5 |
| Random search (grid starts) | 20 | 16983 +/- 69 | 95.70 +/- 0.39 | 59.6 +/- 0.9 | 0/20 | 64.2 |
| Greedy set cover (deterministic) | 1 | 17745 | 100.00 | 63 | 1/1 | 2.2 |

| comparison | metric | mean difference | 95% bootstrap CI | Mann-Whitney p | Cliff's delta |
|---|---|---|---|---|---|
| MA vs GA | fitness | +86.60 | [+10.36, +159.44] | 0.019 | +0.35 |
| MA vs GA | coverage | +0.48 | [+0.06, +0.88] | 0.021 | +0.35 |
| GA, random init vs GA | fitness | -358.80 | [-464.80, -251.86] | 2.3e-07 | -0.78 |
| GA, random init vs GA | coverage | -2.02 | [-2.62, -1.46] | 2.5e-07 | -0.78 |
| MA vs MA, unguided local search | fitness | +201.50 | [+101.60, +298.44] | 0.00043 | +0.53 |
| MA vs MA, unguided local search | coverage | +1.13 | [+0.59, +1.69] | 0.00048 | +0.53 |
| MA, random init vs GA, random init | fitness | +79.60 | [-42.93, +201.94] | 0.37 | +0.14 |
| MA, random init vs GA, random init | coverage | +0.44 | [-0.25, +1.14] | 0.37 | +0.14 |
| GA vs Random search (grid starts) | fitness | +345.45 | [+289.52, +401.52] | 3.8e-09 | +0.99 |
| GA vs Random search (grid starts) | coverage | +1.92 | [+1.60, +2.23] | 3.8e-09 | +0.99 |


### Terrain B (corridors, 5 seeds)

| algorithm | runs | fitness | coverage % | sensors | feasible (100% cov, all connected) | seconds/run |
|---|---|---|---|---|---|---|
| GA | 5 | 16102 +/- 1261 | 90.27 +/- 7.02 | 53.0 +/- 1.7 | 0/5 | 27.2 |
| MA | 5 | 15716 +/- 996 | 88.12 +/- 5.51 | 51.4 +/- 3.0 | 0/5 | 23.9 |
| Greedy set cover (deterministic) | 1 | 17828 | 100.00 | 72 | 1/1 | 2.6 |

| comparison | metric | mean difference | 95% bootstrap CI | Mann-Whitney p | Cliff's delta |
|---|---|---|---|---|---|
| MA vs GA | fitness | -385.20 | [-1617.60, +884.80] | 0.55 | -0.28 |
| MA vs GA | coverage | -2.15 | [-8.73, +4.93] | 0.55 | -0.28 |


### Terrain C (scattered, 5 seeds)

| algorithm | runs | fitness | coverage % | sensors | feasible (100% cov, all connected) | seconds/run |
|---|---|---|---|---|---|---|
| GA | 5 | 17580 +/- 189 | 96.94 +/- 1.04 | 56.2 +/- 1.6 | 0/5 | 28.5 |
| MA | 5 | 17561 +/- 307 | 96.84 +/- 1.69 | 55.6 +/- 0.9 | 0/5 | 27.0 |
| Greedy set cover (deterministic) | 1 | 18128 | 100.00 | 64 | 1/1 | 2.2 |

| comparison | metric | mean difference | 95% bootstrap CI | Mann-Whitney p | Cliff's delta |
|---|---|---|---|---|---|
| MA vs GA | fitness | -19.00 | [-313.23, +259.20] | 1 | -0.04 |
| MA vs GA | coverage | -0.11 | [-1.77, +1.39] | 1 | -0.04 |


### Budget check (terrain A)

- GA: evaluations 40000 to 40000 (limit 40000), generations 1428 on average
- MA: evaluations 40000 to 40000 (limit 40000), generations 526 on average
- Best fitness inside the initial grid population (before any evolution): 13077 +/- 1434; final GA fitness 17328 +/- 133

### What the results say

- **No evolutionary run reached a feasible solution** (100% coverage and all
  sensors connected): 0 of 30 for GA and MA on terrain A. Best MA run: 99.75%
  coverage with 57 sensors. The earlier explanation that the shortfall came from
  line-of-sight shadow edges was wrong (every free cell covers itself); the
  search budget is a possible limit, but we did not test larger budgets or
  other weights, so the cause is not established.
- **The greedy placement beats both algorithms on fitness**: it reaches 100%
  coverage with 63 sensors on terrain A (72 on B, 64 on C), i.e. more sensors
  than the evolutionary runs use, but with full coverage. The GA and MA find
  smaller networks with a few percent of the area uncovered. With the weights
  above that trade is worth less than the greedy full cover, so the
  evolutionary methods are not better than a simple greedy method here.
- **MA vs GA on terrain A**: MA is better by 86.6 fitness points on average
  (bootstrap 95% CI [+10, +159], Mann-Whitney p = 0.019, Cliff's delta 0.35, a small to
  medium effect). On B and C, with 5 seeds, there is no detectable difference
  (p = 0.55 and 1.0). With random initialisation MA vs GA is also not
  significant (p = 0.37).
- **The initial heuristic matters a lot**: random-init GA is 359 points worse
  than grid-init GA (p < 0.001). Inside the grid-initialised population the best fitness before any
  evolution is 13,077 +/- 1,434 and the GA ends at 17,328 +/- 133, so evolution
  adds a lot beyond the start. Random search with grid starts reaches 16,983
  (below GA, p < 0.001) but is much better than random-init evolution early on.
- **Guided local search matters**: MA beats MA with unguided local search by
  201 points (p < 0.001).
- Fairness: both algorithms used exactly 40,000 evaluations per run. The MA does
  fewer generations (526 vs 1,428 on average) because local search spends
  evaluations.
- Not tested: parameter sensitivity (rs, rc, weights, population), larger
  budgets, more than three terrains.

## Plots

`images/convergence.png`: mean best fitness so far against fitness evaluations,
all algorithms on one axis. `images/deployment_*_A.png` (and `_B`, `_C`): the
best run of each algorithm (green = covered, light grey = uncovered, dark =
obstacle, lines = links, star = base station). The best run is the one with the
highest fitness, which is a selection and not a typical run.

![convergence](images/convergence.png)
![MA deployment](images/deployment_ma_A.png)
![GA deployment](images/deployment_ga_A.png)
![greedy deployment](images/deployment_greedy_A.png)

## Project structure and team split

| # | File | What it does | Owner |
|---|------|--------------|-------|
| 1 | `wsn/terrain.py`, `wsn/config.py` | terrains, LoS, coverage precomputation, parameters | _name_ |
| 2 | `wsn/model.py` | individual, coverage, connectivity, fitness | _name_ |
| 3 | `wsn/ga.py` | the genetic algorithm | _name_ |
| 4 | `wsn/ma.py` | the memetic local search | _name_ |
| 5 | `wsn/baselines.py`, `experiments/` | baselines, experiments, statistics | _name_ |
| 6 | `wsn/plots.py`, `main.py`, `tests/`, report | plots, runner, tests, documentation | _name_ |

## Development platform

Python 3.10.12 on Linux, one CPU core, numpy 2.2.6, matplotlib 3.10.9,
scipy 1.15.3 (statistics only), checked with `pip list`.

## Dataset

No external dataset: the terrains are synthetic and defined in
`wsn/terrain.py`. The problem is placement optimisation, not data fitting.
Results hold for these three terrains only.
