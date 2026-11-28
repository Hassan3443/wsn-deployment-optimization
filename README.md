# Wireless Sensor Network Deployment Optimisation (GA + Memetic Algorithm)

AI310/CS361 Artificial Intelligence course project (idea 21), team of 6.
Place the minimum number of sensors in a 2D terrain with obstacles so that the
area is fully covered (every point is within sensing range of at least one
node) and every sensor can route data back to the base station. Obstacles
block both sensing and communication line-of-sight.

## The model

- Terrain: 100 x 100 grid with 4 rectangular obstacles (`wsn/terrain.py`).
  Line-of-sight between two cells is checked by walking the segment between
  them; a link exists only within range and with clear LoS.
- Sensors: sensing range rs = 10, communication range rc = 15, on integer
  grid cells. Base station at (5, 5).
- An individual is a pool of 60 candidate sensor positions with active flags
  (`wsn/model.py`). Fitness:
  `fitness = 1000 * coverage + 100 * connectivity - active sensors`
  so full coverage and full connectivity dominate, and the sensor count
  decides between equally good networks.
- Coverage is measured against the cells that are coverable at all (every
  free cell here). Connectivity is the fraction of active sensors reachable
  from the base station (graph BFS).

## Algorithms

- GA (`wsn/ga.py`): tournament selection (3), uniform crossover per slot,
  coordinate-jitter mutation (a few grid units), small add/remove mutation,
  elitism (2), and a repair step that moves sensors out of obstacles.
  Initialisation starts 45 sensors on a jittered grid (a disclosed heuristic;
  the rest of the pool is random).
- Memetic Algorithm (`wsn/ma.py`): the same GA plus a local search phase after
  each evolutionary cycle. The local search inspects the network and
  - finds an uncovered cell and nudges the nearest active sensor a few grid
    units towards it (or switches on an inactive sensor at the hole when
    nothing is near);
  - finds components disconnected from the base station and nudges the
    isolated sensor closest to the base component towards it.
  A candidate repair is kept only when it improves the fitness (Lamarckian).

## Experiments

GA vs MA, 10 independent seeds each, same terrain and budget
(population 30, 150 generations). Run:

```bash
pip install -r requirements.txt
python main.py                        # one GA and one MA run + deployment maps
python experiments/run_experiments.py # the full 20-run experiment (resumable)
```

Results (mean +/- std over the 10 runs, all actually executed with the code in
this repo; the raw numbers are in `experiments/results.json`):

| algorithm | fitness | coverage | connected | sensors |
|---|---|---|---|---|
| GA  | 1008.44 +/- 8.45 | 96.56% +/- 0.80 | 97.19% +/- 3.09 | 54.3 +/- 1.8 |
| MA  | 1028.55 +/- 6.64 | 98.15% +/- 0.58 | 99.24% +/- 1.25 | 52.2 +/- 1.8 |

The MA beats the GA on every metric on average, with fewer sensors and lower
variance. Best run: MA seed 7, 51 sensors, 99.02% coverage, 100% connected.

Honest limitation: neither algorithm reaches exactly 100% coverage within 150
generations. The uncovered cells (light grey on the maps) sit mostly at the
LoS shadow edges of obstacles; closing the last percent would need more
generations or a stronger local search.

## Plots

`images/convergence.png`: mean best fitness over the 10 runs, GA vs MA.
`images/deployment_ga.png`, `images/deployment_ma.png`: best deployment of
each algorithm (green = covered cells, grey = uncovered, dark = obstacles,
lines = communication links, star = base station).

![convergence](images/convergence.png)
![GA deployment](images/deployment_ga.png)
![MA deployment](images/deployment_ma.png)

## Project structure and team split

| # | File | What it does | Owner |
|---|------|--------------|-------|
| 1 | `wsn/terrain.py` | grid, obstacles, line-of-sight, distances, coverage precomputation | _name_ |
| 2 | `wsn/model.py` | individual, coverage, connectivity (BFS), fitness | _name_ |
| 3 | `wsn/ga.py` | the genetic algorithm | _name_ |
| 4 | `wsn/ma.py` | the memetic local search | _name_ |
| 5 | `experiments/run_experiments.py` | the 20-run experiment and stats | _name_ |
| 6 | `wsn/plots.py`, `main.py` | plots and the runner | _name_ |

```
main.py
wsn/terrain.py, wsn/model.py, wsn/ga.py, wsn/ma.py, wsn/plots.py
experiments/run_experiments.py, experiments/results.json
images/
requirements.txt
```

## Development platform

Python 3.10, numpy 2.2.6, matplotlib 3.10.9 (see `requirements.txt`; pinned to
the versions the results were produced with). No other dependencies. The full
20-run experiment takes about 20 minutes on one core.

## Dataset

No external dataset: the terrain is synthetic (defined in
`wsn/terrain.py::default_terrain`), which the project idea allows; the problem
is the placement optimisation, not data fitting.
