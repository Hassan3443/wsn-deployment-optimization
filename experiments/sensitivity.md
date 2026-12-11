# Parameter sensitivity (terrain A, 5 seeds per arm, 6000 fitness evaluations per run)

Every arm changes one factor away from the configuration in `wsn/config.py`; the
baseline arm is that configuration at the same reduced budget, so arms are comparable
with each other. The full-budget numbers are in `results.json`.

## GA

| arm | factor | fitness | coverage % | sensors | feasible | generations | vs baseline (fitness) | paired p | Cliff's d |
|---|---|---|---|---|---|---|---|---|---|
| baseline | baseline | 17202 +/- 180 | 96.96 +/- 1.02 | 64.8 +/- 2.6 | 0/5 | 214 | - | - | - |
| tournament 2 | parent selection | 16470 +/- 725 | 92.83 +/- 4.08 | 61.8 +/- 2.3 | 0/5 | 214 | -732 | 0.188 | -0.60 |
| tournament 5 | parent selection | 17454 +/- 98 | 98.38 +/- 0.55 | 65.2 +/- 1.6 | 0/5 | 214 | +252 | 0.125 | +0.92 |
| crossover 0.5 | crossover | 17333 +/- 162 | 97.69 +/- 0.92 | 64.2 +/- 2.4 | 0/5 | 214 | +131 | 0.188 | +0.52 |
| crossover 1.0 | crossover | 17143 +/- 239 | 96.64 +/- 1.35 | 66.2 +/- 3.7 | 0/5 | 214 | -59 | 1 | -0.04 |
| mutation pos 0.05 | mutation | 17436 +/- 283 | 98.28 +/- 1.59 | 64.8 +/- 1.9 | 0/5 | 214 | +234 | 0.312 | +0.68 |
| mutation pos 0.30 | mutation | 16806 +/- 236 | 94.74 +/- 1.33 | 64.4 +/- 2.1 | 0/5 | 214 | -396 | 0.125 | -0.76 |
| mutation toggle 0.01 | mutation | 17407 +/- 167 | 98.11 +/- 0.95 | 64.6 +/- 3.6 | 0/5 | 214 | +205 | 0.312 | +0.56 |
| mutation toggle 0.08 | mutation | 15788 +/- 524 | 88.99 +/- 2.95 | 59.0 +/- 3.1 | 0/5 | 214 | -1414 | 0.0625 | -1.00 |
| population 12 | population | 17543 +/- 120 | 98.88 +/- 0.68 | 65.6 +/- 2.9 | 0/5 | 599 | +341 | 0.0625 | +1.00 |
| population 60 | population | 16819 +/- 216 | 94.80 +/- 1.21 | 64.0 +/- 2.3 | 0/5 | 103 | -383 | 0.125 | -0.76 |
| elitism 0 | survivors | 15766 +/- 287 | 88.87 +/- 1.62 | 60.8 +/- 2.2 | 0/5 | 200 | -1436 | 0.0625 | -1.00 |
| elitism 5 | survivors | 17473 +/- 138 | 98.49 +/- 0.78 | 66.2 +/- 3.3 | 0/5 | 239 | +271 | 0.188 | +0.84 |
| steady-state survivors | survivors | 17623 +/- 92 | 99.34 +/- 0.53 | 68.0 +/- 2.6 | 0/5 | 2986 | +421 | 0.0625 | +1.00 |

## MA

| arm | factor | fitness | coverage % | sensors | feasible | generations | vs baseline (fitness) | paired p | Cliff's d |
|---|---|---|---|---|---|---|---|---|---|
| baseline | baseline | 17734 +/- 2 | 100.00 +/- 0.01 | 73.2 +/- 1.9 | 4/5 | 96 | - | - | - |
| tournament 2 | parent selection | 17595 +/- 182 | 99.23 +/- 1.04 | 74.6 +/- 3.6 | 0/5 | 86 | -139 | 0.0625 | -1.00 |
| tournament 5 | parent selection | 17736 +/- 2 | 100.00 +/- 0.00 | 72.2 +/- 1.6 | 5/5 | 101 | +1 | 0.375 | +0.32 |
| crossover 0.5 | crossover | 17733 +/- 3 | 100.00 +/- 0.00 | 75.0 +/- 2.5 | 5/5 | 96 | -1 | 0.375 | -0.36 |
| crossover 1.0 | crossover | 17730 +/- 2 | 100.00 +/- 0.01 | 77.4 +/- 2.7 | 4/5 | 94 | -4 | 0.125 | -0.76 |
| mutation pos 0.05 | mutation | 17739 +/- 1 | 100.00 +/- 0.00 | 68.8 +/- 0.8 | 5/5 | 101 | +5 | 0.0625 | +1.00 |
| mutation pos 0.30 | mutation | 17705 +/- 12 | 99.86 +/- 0.07 | 78.6 +/- 1.5 | 0/5 | 89 | -30 | 0.0625 | -1.00 |
| mutation toggle 0.01 | mutation | 17733 +/- 2 | 100.00 +/- 0.00 | 75.2 +/- 2.2 | 5/5 | 102 | -2 | 0.375 | -0.32 |
| mutation toggle 0.08 | mutation | 17332 +/- 187 | 97.71 +/- 1.07 | 67.2 +/- 5.5 | 0/5 | 83 | -402 | 0.0625 | -1.00 |
| population 12 | population | 17737 +/- 2 | 100.00 +/- 0.00 | 70.6 +/- 1.9 | 5/5 | 296 | +3 | 0.0625 | +0.68 |
| population 60 | population | 17551 +/- 116 | 98.97 +/- 0.67 | 73.2 +/- 3.6 | 0/5 | 42 | -183 | 0.0625 | -1.00 |
| elitism 0 | survivors | 17374 +/- 99 | 97.95 +/- 0.56 | 69.2 +/- 3.7 | 0/5 | 82 | -360 | 0.0625 | -1.00 |
| elitism 5 | survivors | 17733 +/- 1 | 100.00 +/- 0.00 | 75.4 +/- 0.5 | 5/5 | 112 | -2 | 0.25 | -0.36 |
| steady-state survivors | survivors | 17735 +/- 1 | 100.00 +/- 0.01 | 72.6 +/- 0.5 | 4/5 | 1475 | +1 | 1 | +0.12 |
| LS 1/2 | local search | 17700 +/- 28 | 99.81 +/- 0.16 | 74.0 +/- 1.6 | 0/5 | 79 | -34 | 0.0625 | -1.00 |
| LS 1/8 | local search | 17730 +/- 1 | 100.00 +/- 0.00 | 78.2 +/- 1.5 | 5/5 | 30 | -5 | 0.125 | -0.92 |
| LS 1/16 | local search | 17726 +/- 9 | 99.98 +/- 0.05 | 78.2 +/- 1.5 | 4/5 | 16 | -8 | 0.0625 | -0.92 |
| LS 5/2 | local search | 17589 +/- 33 | 99.16 +/- 0.20 | 69.2 +/- 3.3 | 0/5 | 155 | -145 | 0.0625 | -1.00 |
| LS 5/8 | local search | 17734 +/- 2 | 100.00 +/- 0.01 | 73.2 +/- 1.9 | 4/5 | 96 | +0 | 1 | +0.00 |
| LS 5/16 | local search | 17733 +/- 3 | 100.00 +/- 0.00 | 75.4 +/- 3.0 | 5/5 | 64 | -2 | 0.625 | -0.40 |
| LS 20/2 | local search | 17441 +/- 105 | 98.32 +/- 0.60 | 68.6 +/- 3.1 | 0/5 | 190 | -294 | 0.0625 | -1.00 |
| LS 20/8 | local search | 17726 +/- 7 | 99.97 +/- 0.05 | 76.4 +/- 2.3 | 3/5 | 150 | -8 | 0.0625 | -0.92 |
| LS 20/16 | local search | 17734 +/- 3 | 100.00 +/- 0.00 | 74.4 +/- 3.0 | 5/5 | 124 | -1 | 0.812 | -0.12 |

