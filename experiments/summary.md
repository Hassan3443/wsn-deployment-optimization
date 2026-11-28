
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
