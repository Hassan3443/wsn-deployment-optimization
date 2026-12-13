# Wireless Sensor Network Deployment Optimisation (GA + Memetic Algorithm)

AI310/CS361 Artificial Intelligence course project (idea 21), team of 6.
Place the minimum number of sensors in a 2D terrain with obstacles so that the
area is fully covered (every free cell is within sensing range of at least one
sensor) and every sensor can route data back to the base station. Obstacles
block both sensing and communication line-of-sight (LoS).

## What is in this repository

- The two search methods (`wsn/ga.py`, `wsn/ma.py`) and the reference methods
  (`wsn/baselines.py`), on the terrain and model described below.
- A desktop interface (`gui.py`) over a headless run core (`wsn/run_single.py`).
- The report: `WSN-Deployment-Report.pdf` at the root, with its source in
  `report/report_draft.md` and the builder that produces the PDF in
  `report/build/build_pdf.py`. The figures it uses are in `images/`.
- The experiment and analysis scripts in `experiments/`, and the tests in `tests/`.

## The interface

```bash
python gui.py
```

Inputs: the terrain (A, B or C), the method (GA or MA), the seed, and every
search parameter, each one defaulting to the value in `wsn/config.py`.
Outputs: fitness, coverage %, the connected fraction and the number of active
sensors, then generations, evaluations, wall time and a feasibility flag,
beside the deployment map and the fitness curve of that same run. The map sits
next to the numbers because a single fitness value hides the difference between
a small hole far from the base and a large one close to it.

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
- An individual is a pool of 80 candidate sensors (N_MAX; greedy needs 63 to 72 sensors, so the pool must be larger than 60) (x, y, active flag).
- Fitness (`wsn/model.py`), higher is better:

  `fitness = 2 * (cells covered by base-connected sensors) - (active sensors) - 3 * (active sensors that cannot reach the base)`

  Only sensors that can reach the base station through the multi-hop graph
  earn coverage credit. One covered cell (2 points) is worth more than one
  extra sensor (1 point), so a sensor that closes a hole and can be linked to the network directly
  pays for itself (a hole far from the network may need relay sensors, which cost more). A solution is feasible when coverage is 100% and all active
  sensors are connected.

## Algorithms and parameters (all in `wsn/config.py`)

| parameter | value |
|---|---|
| budget | 40,000 fitness evaluations per run, identical for every algorithm (counted in code; elite scores are reused) |
| population | 30, elitism 2, tournament size 3 |
| crossover | uniform per slot, probability 0.9 |
| mutation | per slot: coordinate jitter of up to +-3 cells with p = 0.15, add/remove flip with p = 0.03 |
| repair | a sensor inside an obstacle moves to the nearest free cell (ring search on all four sides) |
| initial population | exactly 45 sensors on a jittered grid (7 x 7 grid, surplus points dropped at random; heuristic, disclosed; a test checks the count); `init="random"` variants use uniformly random cells |
| MA local search | on every 5th offspring: up to 8 candidate repairs, each costs one evaluation and is kept only if fitness improves (Lamarckian: the repaired individual replaces the offspring); a repair that changes nothing is skipped and costs no evaluation |
| MA repairs | coverage: pick an uncovered cell, in half of the calls switch on a spare sensor at the hole (rc - 1 from the nearest sensor if the hole is farther than rc), otherwise nudge the nearest active sensor 2 to 4 cells towards it. Connectivity: pick a component cut off from the base and nudge its sensor closest to the base component (or to the base station if no sensor is in that component) |

Known limits: index-wise uniform crossover has the "competing conventions"
problem, because slot i has no fixed meaning. It works here only because the
grid start aligns the slots spatially; the random-init runs show what happens
without that.

## Baselines

- Random search: independent random jittered-grid individuals (45 to 80
  sensors, surplus grid points dropped at random), same evaluation budget.
- Greedy set cover (`wsn/baselines.py`): repeatedly place a sensor at the free
  cell, linked to the base network by range and LoS, that covers the most
  uncovered cells. Deterministic, no evaluation budget, capped at the same pool size (80).
- Greedy + redundancy pruning: the greedy result, then every sensor whose removal
  keeps coverage and connectivity is switched off.
- Ablations: GA and MA with random initial population; MA with unguided coverage
  repair (random target cells instead of coverage holes; the connectivity repair stays guided).

## The exact relay search

`experiments/backtracking_relays.py` answers a smaller question exactly: given a
fixed set of active sensors, the minimum number of relay cells that connects all
of them to the base station. Depth-first search with iterative deepening and
three admissible prunes (a depth bound, a distance bound, and a candidate-reach
bound), on the same terrain and line-of-sight code as the rest of the project,
with a brute-force check on instances small enough to enumerate.

It is a reference method on that subproblem, not a method for the deployment
problem. The answer is exact and cheap while the instance is small (1 to 3 relays
in 2 to 114 nodes), and it does not finish on a full deployment: on terrain B with
50 active sensors and 19 of them isolated it explored 44,276 nodes in 45 s without
finding or disproving anything better than the greedy construction, which connects
the same instance with 42 relays. Section 3.8 of the report has the measurements.
Run it with `python experiments/backtracking_relays.py`, which writes
`experiments/backtracking.json`.

## Experiments

```bash
pip install -r requirements.txt
python -m unittest discover tests      # 15 tests
python gui.py                          # the desktop interface
python main.py [seed]                  # one GA and one MA run
python experiments/run_experiments.py  # all runs (resumable, about 1.5 h on one core, resumable)
python experiments/analyze.py          # tables (experiments/summary.md) and plots
python experiments/add_generation_traces.py   # per-generation curves (experiments/gen_traces.json)
python experiments/run_sensitivity.py         # one-factor-at-a-time study
python experiments/analyze_sensitivity.py     # its tables (experiments/sensitivity.md)
```

`requirements.txt` pins what the results in the report were produced with, on Python 3.10.12.
On a newer Python, 3.14 for example, those pinned versions have no wheels and pip tries to build
them from source, which stops at the Fortran compiler. The GUI, `main.py` and the search need only
NumPy and Matplotlib, so install current versions of those two unpinned and skip the file. SciPy is
needed only by `experiments/analyze.py`, `experiments/analyze_sensitivity.py` and
`experiments/exact_optimum.py`.

Terrain A: 20 seeds for GA and MA, 6 to 8 seeds for the variants (random-init GA/MA,
unguided MA, random search), because one run takes about a minute on one core.
Terrains B and C: 5 seeds for GA and MA. GA, MA and random search use exactly the same
budget; greedy is deterministic and has no budget. GA and MA share seeds, so they are
compared with the paired Wilcoxon signed-rank test (GA vs random search, which do not share
seeds, with Mann-Whitney U); Holm-Bonferroni adjusted p-values are given per table. With
5 pairs the smallest possible two-sided Wilcoxon p is 0.0625, so B and C cannot reach
p < 0.05 whatever the data. Also reported: mean +/- std (ddof = 1), Cliff's delta,
bootstrap 95% CI of the mean difference. Raw data: `experiments/results.json`.
Seconds per run were measured on one shared core and are only indicative.

### Terrain A (main: GA and MA 20 seeds, other variants 6)

| algorithm | runs | fitness | coverage % | sensors | feasible (100% cov, all connected) | seconds/run |
|---|---|---|---|---|---|---|
| GA | 20 | 17689 +/- 43 | 99.71 +/- 0.25 | 67.2 +/- 2.8 | 0/20 | 24.9 |
| MA | 20 | 17740 +/- 2 | 100.00 +/- 0.00 | 67.7 +/- 1.9 | 20/20 | 44.3 |
| GA, random init | 8 | 17656 +/- 64 | 99.52 +/- 0.35 | 66.9 +/- 1.7 | 0/8 | 38.2 |
| MA, random init | 6 | 17740 +/- 3 | 100.00 +/- 0.00 | 68.0 +/- 3.0 | 6/6 | 45.7 |
| MA, unguided local search | 6 | 17724 +/- 6 | 99.92 +/- 0.04 | 70.0 +/- 3.3 | 0/6 | 42.9 |
| Random search (grid starts) | 6 | 17723 +/- 5 | 99.97 +/- 0.03 | 79.7 +/- 0.8 | 1/6 | 75.5 |
| Greedy set cover (deterministic) | 1 | 17745 | 100.00 | 63 | 1/1 | 2.2 |
| Greedy + redundancy pruning | 1 | 17747 | 100.00 | 61 | 1/1 | 2.2 |

| comparison | metric | mean difference | 95% bootstrap CI | test | raw p | Holm-adjusted p | Cliff's delta |
|---|---|---|---|---|---|---|---|
| MA vs GA | fitness | +51.00 | [+34.45, +72.00] | Wilcoxon paired (n=20) | 8.8e-05 | 0.00088 | +1.00 |
| MA vs GA | coverage | +0.29 | [+0.20, +0.41] | Wilcoxon paired (n=20) | 8.8e-05 | 0.00088 | +1.00 |
| GA, random init vs GA | fitness | -17.00 | [-71.00, +43.38] | Wilcoxon paired (n=8) | 0.64 | 1 | -0.12 |
| GA, random init vs GA | coverage | -0.10 | [-0.42, +0.23] | Wilcoxon paired (n=8) | 0.64 | 1 | -0.17 |
| MA vs MA, unguided local search | fitness | +16.67 | [+12.17, +21.50] | Wilcoxon paired (n=6) | 0.031 | 0.19 | +1.00 |
| MA vs MA, unguided local search | coverage | +0.08 | [+0.05, +0.11] | Wilcoxon paired (n=6) | 0.031 | 0.19 | +1.00 |
| MA, random init vs GA, random init | fitness | +63.17 | [+27.83, +104.50] | Wilcoxon paired (n=6) | 0.031 | 0.19 | +1.00 |
| MA, random init vs GA, random init | coverage | +0.36 | [+0.17, +0.60] | Wilcoxon paired (n=6) | 0.031 | 0.19 | +1.00 |
| GA vs Random search (grid starts) | fitness | -33.32 | [-53.68, -17.13] | Mann-Whitney U (20 vs 6) | 0.0088 | 0.062 | -0.72 |
| GA vs Random search (grid starts) | coverage | -0.26 | [-0.37, -0.16] | Mann-Whitney U (20 vs 6) | 0.00052 | 0.0041 | -0.96 |


### Terrain B (corridors, 5 seeds)

| algorithm | runs | fitness | coverage % | sensors | feasible (100% cov, all connected) | seconds/run |
|---|---|---|---|---|---|---|
| GA | 5 | 17104 +/- 754 | 95.91 +/- 4.22 | 63.2 +/- 2.7 | 0/5 | 39.2 |
| MA | 5 | 17824 +/- 2 | 100.00 +/- 0.00 | 75.6 +/- 2.2 | 5/5 | 40.9 |
| Greedy set cover (deterministic) | 1 | 17828 | 100.00 | 72 | 1/1 | 2.6 |
| Greedy + redundancy pruning | 1 | 17831 | 100.00 | 69 | 1/1 | 2.7 |

| comparison | metric | mean difference | 95% bootstrap CI | test | raw p | Holm-adjusted p | Cliff's delta |
|---|---|---|---|---|---|---|---|
| MA vs GA | fitness | +720.60 | [+284.20, +1409.00] | Wilcoxon paired (n=5) | 0.062 | 0.12 | +1.00 |
| MA vs GA | coverage | +4.09 | [+1.66, +7.94] | Wilcoxon paired (n=5) | 0.062 | 0.12 | +1.00 |


### Terrain C (scattered, 5 seeds)

| algorithm | runs | fitness | coverage % | sensors | feasible (100% cov, all connected) | seconds/run |
|---|---|---|---|---|---|---|
| GA | 5 | 17998 +/- 59 | 99.30 +/- 0.33 | 66.4 +/- 2.1 | 0/5 | 41.1 |
| MA | 5 | 18118 +/- 1 | 100.00 +/- 0.00 | 74.2 +/- 1.3 | 5/5 | 49.6 |
| Greedy set cover (deterministic) | 1 | 18128 | 100.00 | 64 | 1/1 | 2.3 |
| Greedy + redundancy pruning | 1 | 18130 | 100.00 | 62 | 1/1 | 2.4 |

| comparison | metric | mean difference | 95% bootstrap CI | test | raw p | Holm-adjusted p | Cliff's delta |
|---|---|---|---|---|---|---|---|
| MA vs GA | fitness | +119.80 | [+74.40, +163.20] | Wilcoxon paired (n=5) | 0.062 | 0.12 | +1.00 |
| MA vs GA | coverage | +0.70 | [+0.45, +0.95] | Wilcoxon paired (n=5) | 0.062 | 0.12 | +1.00 |


### Extra facts (terrain A)

- GA: feasible runs 0/20 (one-sided 95% upper bound on the feasibility rate: 13.9%); uncovered free cells 26 on average; best run by fitness: seed 16, coverage 99.96% max, fitness 17730
- MA: feasible runs 20/20; uncovered free cells 0 on average; best run by fitness: seed 1, coverage 100.00% max, fitness 17743

### Budget check (terrain A)

- GA: evaluations 40000 to 40000 (limit 40000), generations 1428 on average
- MA: evaluations 40000 to 40000 (limit 40000), generations 651 on average
- Best fitness inside the initial grid population (before any evolution): 7229 +/- 1970; final GA fitness 17689 +/- 43

### What the results say

(Version history: v2 results were produced with four bugs found in a second review
and fixed in v3: the "45-sensor" start really switched on about 56 sensors, the jittered
grid always left one corner without sensors, the pool of 60 sensors was too small for the
greedy solution (63 to 72), and the MA wasted evaluations on repairs that changed nothing
and almost never added a sensor at a hole. Under v2, GA and MA reached 97.6% and 98.1%
coverage and never a feasible solution; those numbers were artefacts.)

- **MA finds feasible solutions, GA does not**: on terrain A, 20 of 20 MA runs reach 100%
  coverage with all sensors connected (67.7 +/- 1.9 sensors), against 0 of 20 for GA
  (99.71% coverage, 26 free cells uncovered on average). On B and C the MA is feasible in
  5 of 5 runs and the GA in 0 of 5. MA vs GA on A: +51 fitness (bootstrap 95% CI
  [+34, +72]), paired Wilcoxon p = 8.8e-5, Holm-adjusted 8.8e-4. The MA does fewer
  generations (651 vs 1,428) because local search spends evaluations.
- **Greedy is still the best method here**: greedy set cover needs 63 sensors (fitness
  17,745), greedy followed by pruning 61 (17,747), while the MA uses 67.7 on average
  (17,740). On B greedy 72 / pruned 69 vs MA 75.6, on C 64 / 62 vs 74.2. The evolutionary
  methods reach feasibility but do not beat a simple greedy heuristic on the number of
  sensors on these terrains.
- **The MA mechanism matters**: guided MA beats the MA with unguided coverage repair by
  +16.7 (6 paired seeds, p = 0.031, Holm 0.19). With random init, MA beats GA by +63 (6 seeds,
  p = 0.031, Holm 0.19), and MA with random init is also feasible 6 of 6 times. With only
  6 seeds none of these three comparisons survives the Holm correction.
- **Grid start vs random start for the GA**: -17 fitness for random init (8 seeds, p = 0.64),
  no detectable difference once the initial-population bug is fixed. The start now
  matters little because evolution (and for the MA, local search) fixes it.
- **Random search** (grid starts with 45 to 80 sensors, 6 seeds) reaches 99.97% coverage
  but always with about 80 sensors (fitness 17,723), and only 1 of 6 runs is feasible.
- **Terrains B and C**: only 5 seeds, so these are small-sample checks. Direction is the
  same as on A (MA better than GA in all 5 pairs on both), p = 0.0625 is the minimum
  possible with 5 pairs.
- Not tested: parameter sensitivity (rs, rc, weights, population, LS_EVERY, LS_ROUNDS),
  larger budgets, an exact lower bound (for example an integer program), more than three
  terrains. The hyperparameters were set by hand and not tuned.

## Plots

`images/convergence.png`: mean best fitness so far against fitness evaluations,
GA, MA, their random-init variants, unguided MA and random search on one axis (greedy has no curve). `images/deployment_*_A.png` (and `_B`, `_C`): the
best run of each algorithm (green = covered, light grey = uncovered, dark =
obstacle, lines = links, star = base station, orange = disconnected sensor). The best run is the one with the
highest fitness, which is a selection and not a typical run.

![convergence](images/convergence.png)
![MA deployment](images/deployment_ma_A.png)
![GA deployment](images/deployment_ga_A.png)
![greedy deployment](images/deployment_greedy_A.png)
![greedy + pruning deployment](images/deployment_greedy-pruned_A.png)

## Project structure and team split

| # | File | What it does | Responsible |
|---|------|--------------|-------|
| 1 | `wsn/terrain.py`, `wsn/config.py` | terrains, LoS, coverage precomputation, parameters | Basem Hesham Essam El-Din Mostafa |
| 2 | `wsn/model.py` | individual, coverage, connectivity, fitness | Youssef Mohamed Abdel-Alim |
| 3 | `wsn/ga.py` | the genetic algorithm | Amr Ahmed Mohamed |
| 4 | `wsn/ma.py` | the memetic local search | Hassan Ashraf Hassan Elsaadawy |
| 5 | `wsn/baselines.py`, `experiments/` | baselines, experiments, statistics | Anton Magdy Samy Gad |
| 6 | `wsn/plots.py`, `main.py`, `tests/`, report | plots, runner, tests, documentation | Ahmed Hesham Mohamed Fathy |

Files added since the first version of this README:

| File | What it does |
|---|---|
| `gui.py` | the desktop interface: terrain, method and every parameter in, numbers and the deployment map out |
| `wsn/run_single.py` | the headless single-run core the GUI calls, every parameter passed in explicitly |
| `experiments/backtracking_relays.py` | the exact relay search of section 3.8, with `experiments/backtracking.json` as its output |
| `experiments/make_diagrams.py` | the five report diagrams; `WSN_DIAGRAM_CAPTIONS=0` drops the caption drawn inside the image |
| `experiments/add_generation_traces.py` | records the per-generation best-fitness curves |
| `experiments/run_sensitivity.py`, `analyze_sensitivity.py` | the one-factor-at-a-time study and its tables |
| `report/report_draft.md` | the report source, sections 1 to 7 |
| `report/build/build_pdf.py` | markdown to PDF, producing `WSN-Deployment-Report.pdf` |
| `tests/test_extra.py` | generation traces, steady-state survivors, input validation, the GUI run function |

## Development platform

Python 3.10.12 on Linux, one CPU core, numpy 2.2.6, matplotlib 3.10.9,
scipy 1.15.3 (statistics only), checked with `pip list`.

## Dataset

No external dataset: the terrains are synthetic and defined in
`wsn/terrain.py`. The problem is placement optimisation, not data fitting.
Results hold for these three terrains only.


## UML Class Diagram

The following diagram describes the core classes of the
WSN deployment model and their relationships.

```mermaid
classDiagram
    class Individual {
        +pos : ndarray
        +active : ndarray
        +copy()
    }

    class Terrain {
        +size : int
        +name : str
        +base : tuple
        +obstacles : list
        +in_obstacle(x, y)
        +free_cells()
        +n_free()
        +dist(p, q)
        +los(p, q)
        +precompute_coverage(rs)
        +coverage_list(pos)
    }

    class WSNModel {
        +terrain : Terrain
        +rs : int
        +rc : int
        +n_max : int
        +w_cov : float
        +w_disc : float
        +w_count : float
        +n_coverable : int
        +random_individual(rng, n_start)
        +active_positions(ind)
        -_graph(pts)
        +reachable(pts)
        +coverage_of(pts)
        +coverage(ind)
        +connectivity(ind)
        +components(ind)
        +fitness(ind)
    }

    WSNModel --> Terrain : uses
    WSNModel ..> Individual : creates and evaluates
```
