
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
- MA: feasible runs 20/20 (one-sided 95% upper bound on the feasibility rate: 13.9%); uncovered free cells 0 on average; best run by fitness: seed 1, coverage 100.00% max, fitness 17743

### Budget check (terrain A)

- GA: evaluations 40000 to 40000 (limit 40000), generations 1428 on average
- MA: evaluations 40000 to 40000 (limit 40000), generations 651 on average
- Best fitness inside the initial grid population (before any evolution): 7229 +/- 1970; final GA fitness 17689 +/- 43
