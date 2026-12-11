# Exact optimum on a reduced instance (experiments/exact_optimum.py)

The exact solver is a mixed-integer program over the project's own model: every
free cell must be covered by a selected sensor, and every selected sensor must
receive one unit of flow from the base station through arcs that exist only
between cells within `rc` with line of sight (the standard single-commodity flow
formulation of a connected subgraph). It is solved with HiGHS through
`scipy.optimize.milp`, so the answer is the true minimum number of sensors for a
deployment that is both complete and connected, not a relaxation of it.

The solver was checked against brute-force enumeration on a 5x5 instance with one
obstacle and rs = rc = 2: brute force returns 4 sensors and the MILP returns 4
with status Optimal.

## Attempts on the 20x20 instance

| instance | rs, rc | free cells | coverage-only lower bound | greedy | greedy + pruning | MILP |
|---|---|---|---|---|---|---|
| 20x20, two obstacles, base (2, 2) | 2, 3 | 367 | not computed | 51 | - | no primal solution in 90 s (k_ub = 51) |
| 20x20, two obstacles, base (2, 2) | 3, 4 | 367 | 16 | 29 | 28 | no primal solution in 90 s (k_ub = 28) |

Both 20x20 attempts are intractable for the flow formulation at this size: the
relaxation is weak (the objective bound at 14x14 below was 18 against a best
found of 26) and HiGHS did not even find a primal solution inside the time
limit. The coverage-only lower bound is 16 for the second instance, so the
connected optimum is somewhere in 16..28 and neither end is proven.

## A 14x14 instance

| instance | rs, rc | coverage-only lower bound | MILP at 60 s |
|---|---|---|---|
| 14x14, two obstacles, base (2, 2) | 2, 3 | 18 | 26 sensors found, dual bound 18, gap 31 percent |

## The proven optimum: 10x10

Instance: 10 x 10 grid, one obstacle (4, 2)-(6, 5), base station at (2, 2),
rs = 2, rc = 3, 94 free cells.

| quantity | value |
|---|---|
| coverage-only lower bound (ILP, 0.2 s) | 11 |
| greedy set cover | 15 |
| greedy + redundancy pruning | 15 |
| GA, 4 seeds, 40,000 evaluations | 15.25 +/- 0.5 (15 to 16), feasible 4/4, fitness 172.75 |
| MA, 4 seeds, 40,000 evaluations | 15.25 +/- 0.5 (15 to 16), feasible 4/4, fitness 172.75 |
| **exact optimum (MILP, proven, 80.9 s)** | **12** |

The coverage-only relaxation gives 11, and no connected deployment with 11
sensors exists, so the connected optimum is 12 and the search proves it
(status Optimal, MIP gap 0). The optimal deployment was re-checked with the
project's own model: 12 sensors, coverage 1.0, connectivity 1.0, fitness 176.

Every heuristic is about 27 percent above the optimum on this instance. Greedy
and greedy+pruning both use 15 sensors; the GA and the MA use 15.25 on average
over four seeds each and are feasible in every run, which is itself worth
noting: on a 10 x 10 grid the 45-sensor start already covers most of the map,
so the failure the GA shows on the 100 x 100 terrains does not appear here.

Four seeds per method is a small sample and is reported as such. One run at
40,000 evaluations costs about 22 s of wall time on this instance, because the
cost is per evaluation rather than per grid cell, so twenty seeds per method
would need about fifteen minutes of compute.

## How to reproduce

```bash
python experiments/exact_optimum.py --size 10 --rs 2 --rc 3 --time-limit 120   # proves 12
python experiments/exact_optimum.py --size 10 --rs 2 --rc 3 --optimum 12 --seeds 20 --budget 40000
```
