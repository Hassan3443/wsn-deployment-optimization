# Report outline — WSN Deployment Optimization (AI310/CS361, project 21)

Built from the doctor's template in `إجابات_عن_أسئلة_بخصوص_مشاريع_المادة_ونموذج_مبسط_لتقرير_المشروع-f6ba2cd7.pdf`
("نموذج يمكن إتباعه عند كتابة الـ report") and the 35-mark sheet. Section order follows
the template exactly. Every section below says what goes in it and which file, figure or
table already supplies the material.

---

## 0. Title page
Course, project number and title, team member names and IDs, section/level, date.
*Supplied by:* nothing yet — `README.md` and the old PDF still carry `_name_` placeholders.
Hassan owes the names and IDs.

## 1. Introduction and Overview

**1.1 Project idea and overview** (about 1 page)
The problem: choose where to place sensors on a 100 x 100 grid with rectangular obstacles so
that as many free cells as possible are covered, every active sensor can reach the base
station over multi-hop links, and as few sensors as possible are used. Two search methods
are built and compared: a genetic algorithm and a memetic algorithm (GA + local search),
with greedy set cover as a reference point.
*Supplied by:* `README.md`, `wsn/config.py` (all constants), `wsn/model.py` docstring (fitness
and its rationale), Figure 1 (system block diagram).

**1.2 Similar applications and how they work**
Three or four comparable tools with their features and, where documented, how they place or
simulate nodes: WSN simulators (NS-3, OMNeT++, Castalia/TOSSIM family) and sensor-placement
studies that ship a deployment optimiser. For each: what it does, whether it optimises
placement or only simulates a given placement, and what our tool does differently (a small
optimiser with a visible GA/MA comparison, not a network stack simulator).
*Supplied by:* nothing yet. The tools must be looked up and their feature lists read from
their own documentation before this is written — do not write it from memory.

**1.3 Literature review (at least 5 academic sources)**
One short paragraph per source: the problem it solves, the method, the result, and how it
relates to this project. Search axes: GA for WSN coverage, memetic algorithms, joint
coverage-and-connectivity deployment, sensor placement heuristics, multi-objective WSN
deployment, and the classic coverage/connectivity formulation.
*Supplied by:* nothing yet. Every citation must be opened and verified (authors, year,
venue, DOI) before it goes in. This is the largest outstanding piece of writing.

## 2. Proposed Solution and Dataset

**2.1 Main features from the user's point of view** (about 1 page)
What the user can do: pick a terrain, set every search parameter, run the GA or the MA, and
read the deployment map, the fitness curve, and the headline metrics (fitness, coverage,
connected fraction, sensor count, feasibility). Say plainly that the tool is a desktop
Python application with a Tk GUI and that every parameter in the GUI maps to a constant in
`wsn/config.py`.
*Supplied by:* Figure 4 (use-case diagram), the two GUI screenshots, `gui.py`, `wsn/run_single.py`.

**2.2 Dataset**
No dataset is used and the template's dataset item does not apply: the instances are
generated. Say what an instance is: a terrain (100 x 100 grid, axis-aligned rectangular
obstacles, a base station) plus a seed. The three terrains are defined in code (A four
blocks, B corridors, C scattered), and 8904 of the 10000 cells are free on all three.
*Supplied by:* `wsn/terrain.py`, `README.md`, the deployment maps.

## 3. Applied Algorithms

**3.1 Representation of the state, the actions and the state space** (marking item, 3 marks)
State: one individual = a fixed pool of 80 slots, each holding an integer cell and an active
flag. Actions: add (switch an inactive slot on at a free cell), remove, move (jitter the cell
by up to 3 units per axis). State space: 80 slots over 8904 free cells with 2^80 activity
patterns — astronomically large, which is why the search is heuristic and why the budget is
counted in evaluations rather than in generations.
*Supplied by:* Figure 5 (representation and the three moves), `wsn/model.py` (`Individual`),
`wsn/ga.py` (`_mutate`, `repair`).

**3.2 Design of the encoding and the fitness function** (marking item, 3 marks)
Fixed-length encoding: why fixed length (crossover never has to align variable-length
strings), why a jittered grid start (slot i keeps a spatial meaning, so index-wise crossover
is not pure noise — this is what the `init="random"` variant measures). Fitness:
`2 x (cells covered by base-connected sensors) - (active sensors) - 3 x (active sensors that
cannot reach the base)`. Justify each term: the weight 2 makes one newly covered cell worth
more than one extra sensor so full coverage is reachable and preferred; the 3 x disconnection
penalty makes an unreachable sensor strictly worse than no sensor; coverage is credited only
from sensors that can reach the base, so coverage and connectivity cannot be gamed apart.
*Supplied by:* `wsn/model.py` (`fitness`, `coverage`, `connectivity`), `wsn/config.py`
(W_COV, W_DISC), Figure 5.

**3.3 The genetic algorithm** (part of the 6-mark "both GA and MA" item)
One page of prose plus the flowchart: initialisation, evaluation, elitism (2 kept unchanged),
tournament selection (k = 3), uniform crossover (p = 0.9), mutation (coordinate jitter
p = 0.15 per slot by +-3 cells; add/remove p = 0.03 per slot), obstacle repair, survivor
selection (elitist truncation by default, steady-state replace-worst as the alternative),
termination on the 40,000-evaluation budget. Give the reason for each value in a table
column, not just the value.
*Supplied by:* Figure 1 (block diagram) and Figure 2 (flowchart), `wsn/ga.py`, the parameter
table in `experiments/summary.md` / `wsn/config.py`.

**3.4 Design of the local search** (marking item, 3 marks)
The MA runs a local search on every 5th offspring, 8 candidate repairs per call, and each
repair is one of two targeted moves: coverage repair (find an uncovered cell, then either
switch a spare sensor on at the hole or nudge the nearest sensor 2-4 cells towards it) and
connectivity repair (find the connected components, take an isolated one, nudge the sensor
closest to the base component towards it). Say why these two and not a generic hill climb:
they are exactly the two failure modes the fitness punishes. Explain the acceptance rule
(a repair costs one evaluation, is kept only if fitness improves) and that a kept repair is
written back into the individual (Lamarckian), and that a repair that changes nothing costs
no evaluation.
*Supplied by:* Figure 3 (flowchart), `wsn/ma.py`, the ablation `guided=False` in
`experiments/`.

**3.5 Reference baselines**
Greedy set cover and greedy set cover with redundancy pruning, both deterministic and both
far faster, to show what the search buys over a constructive heuristic.
*Supplied by:* `wsn/baselines.py`, the results table.

**Note on the marking sheet's "Application of the Backtracking Algorithm" (3 marks).**
This project contains no backtracking algorithm; the sheet line is generic across the
project list. Either it does not apply to project 21 or the doctor expects a short
justification of why backtracking is unsuitable here (exponential in the number of slots,
no pruning bound available, the state space is 2^80). **Ask before writing either version.**

## 4. Experiments and Results

**4.1 Experimental setup**
Three terrains; 5 paired seeds per terrain and method on B and C, 20 seeds on A; identical
40,000-evaluation budget for every algorithm; same seeds across methods so the comparison is
paired. State the machine and the wall-clock per run.
*Supplied by:* `experiments/run_experiments.py`, `experiments/results.json`, `summary.md`.

**4.2 Convergence across the generations** (explicit requirement of the 6-mark item)
One figure per terrain with GA and MA as separate curves, mean +- 1 std over the 5 runs, plus
the zoom panel on the first 150 generations. Describe the shape with measured numbers (mean
curve first reaching within 1% of its own final value): MA at generation 42 / 62 / 159 on
A / C / B, GA at 404 / 558 / 898. State the honest unit: the same 40,000-evaluation budget is
575-643 generations for MA and 1428-1429 for GA, so the equal-budget comparison is the
evaluation count, not the generation index. MA is still ahead per evaluation.
*Supplied by:* `images/convergence_generations_{A,B,C}.png`, `images/convergence.png`,
`experiments/gen_traces.json`.

**4.3 Results tables**
Fitness, coverage, sensors, feasibility rate and time per method and terrain; the greedy
baselines; the paired comparison with bootstrap CI, Wilcoxon p and Cliff's delta. State the
honest caveat: with 5 paired seeds the smallest attainable Wilcoxon p is 0.0625, so the
difference is reported as directional, not significant at 0.05.
*Supplied by:* `experiments/summary.md` (all tables), `experiments/analyze.py`.

**4.4 Parameter sensitivity**
One-at-a-time arms around the default (population size, tournament size, crossover rate,
mutation rates, elitism, survivor rule, ls_every, ls_rounds), 5 seeds per arm, 140 runs.
Read them as directional for the same reason.
*Supplied by:* `experiments/sensitivity.json`, `experiments/sensitivity.md`,
`images/sensitivity_ga.png`, `images/sensitivity_ma.png`.

**4.5 Sample outputs**
Deployment maps for each method and terrain, the GUI screenshots, and one table of a single
run's numbers.
*Supplied by:* `images/deployment_*.png`, the GUI screenshots, `images/single_run_*.png`.

**4.6 How the solution was tested**
Unit tests over coverage, connectivity, fitness accounting and the operators; the determinism
check (same seed reproduces the committed numbers exactly, which is what `gen_traces.json`
verifies run by run); the budget check (evaluations never exceed 40,000).
*Supplied by:* `tests/test_extra.py`, the "Budget check" block in `summary.md`,
`experiments/add_generation_traces.py` (zero mismatches).

## 5. Analysis, Discussion and Future Work

**5.1 What the results say** (marking item, 6 marks)
MA reaches 100% coverage with a fully connected network on every run; GA never does (0/20 on
terrain A, one-sided 95% upper bound 13.9%; 0/5 on B and C) and is far more seed-dependent on B
(17104 +/- 754). Explain why: the fitness credits only cells covered by base-connected sensors,
so the GA's blind jitter has to hit a hole and a route at once, while the local search attacks
those two failure modes directly. Say what the sensor counts show, because it cuts against the
usual framing: MA uses slightly MORE sensors than GA (A 67.7 vs 67.2, B 75.6 vs 63.2, C 74.2 vs
66.4). With W_COV = 2 above the unit count penalty, the optimiser buys coverage with sensors,
exactly as the fitness asks, and MA is the one that manages it.

Two results the report must not hide:
(a) greedy + redundancy pruning beats MA on fitness on B (17831 vs 17824) and C (18130 vs
18118), uses the fewest sensors everywhere (61 / 69 / 62), and runs in 2.3-2.7 s against
41-50 s. The search wins on feasibility robustness and on not needing hand-written rules, not
on raw fitness.
(b) on terrain A the plain GA is significantly WORSE than random search (fitness -33.3,
coverage -0.26 points, Mann-Whitney p = 0.0088). Argue why: random starts from jittered grid
points already spread over a 100 x 100 grid, the GA spends a large part of 40,000 evaluations
re-learning that spread, and the budget is not enough to overtake it.

Then walk the marking sheet's list one by one: parent selection, crossover, mutation,
population size, local search, survivor selection and elitism — each with the sensitivity
number and a sentence on the mechanism.

**5.2 Advantages and disadvantages**
GA: simple, no domain knowledge, but slow to become feasible and needs many evaluations.
MA: much faster to feasibility and stable, but each evaluation of a repaired individual is
still a full fitness evaluation, and the repair rules encode domain knowledge (they are
specific to coverage and connectivity).
Baselines: greedy is 20x faster but cannot trade coverage against count.

**5.3 Known limitations**
N_MAX = 80 nearly binds (random search averages 79.7 +/- 0.8 sensors on terrain A, MA 75.6 on
B), so the sensor pool is close to the ceiling; `SEEDS = 30` in config.py is unused; `analyze.py` hardcodes the
8904 free-cell count; 5 seeds limit significance; no energy or lifetime model.

**5.4 Future work**
Multi-objective formulation with a Pareto front (coverage vs count vs connectivity), adaptive
operator rates, larger and 3-D terrains, an energy/lifetime term, and a repair operator that
respects deployment constraints (walls, no-go zones) beyond line-of-sight blocking.

## 6. References
IEEE style, alphabetical. At least 5 academic sources (from 1.3) plus the libraries actually
used (NumPy, Matplotlib, Tkinter) and the tools named in 1.2. Every entry verified.
*Supplied by:* nothing yet — follows 1.2 and 1.3.

## 7. Appendices
A. Full parameter table with the reason for each default. B. Code map: file -> responsibility
(`terrain.py`, `model.py`, `ga.py`, `ma.py`, `baselines.py`, `run_single.py`, `gui.py`,
`experiments/`). C. How to run: `python main.py`, `python gui.py`, and the three experiment
scripts. D. Reproduction note: seeds and the determinism check.

---

## Marking sheet cross-reference

| Mark line | Marks | Where it is covered |
|---|---|---|
| Report: problem definition, literature review, references, diagrams | 3 | 1.1, 1.3, 6, Figures 1-5 |
| Representation of states, actions, state space | 3 | 3.1 + Figure 5 |
| Application of the backtracking algorithm | 3 | not applicable — see the note in 3.5 |
| Design of the encoding and the fitness function | 3 | 3.2 + Figure 5 |
| Design of the local search | 3 | 3.4 + Figure 3 |
| Both GA and MA, with separate per-generation plots | 6 | 3.3, 3.4, 4.2 + Figures 2, 3 and the three convergence figures |
| Discussion and analysis of the results | 6 | 5.1, 5.2 + 4.3, 4.4 |
| Implementation | 8 | the repository itself; 7B and 7C point at it |
| GUI (3 marks deducted without one) | — | `gui.py` + the screenshots in 2.1 |

## Still outstanding before the report can be written
1. Team names and IDs, and the section/level line on the title page.
2. The literature review: 5+ verified sources.
3. The similar-applications section: tools read from their own documentation.
4. A decision on the backtracking line.
5. The committed `WSN-Deployment-Report.pdf` is a stale 4-page build from 28 November and
   contradicts the current numbers; it must be replaced, not edited.
