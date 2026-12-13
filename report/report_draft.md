# Wireless Sensor Network Deployment Optimisation
### Genetic Algorithm and Memetic Algorithm. AI310/CS361, project idea 21

Draft of sections 1 to 6 with appendices A to C. The figures are referenced by number and file name and are not yet embedded.

---

## 1. Introduction and Overview

### 1.1 The problem this project solves

A wireless sensor network is a set of small, battery-powered devices that report measurements to a base station, usually over several hops rather than direct links. Before anything is deployed, two questions have to be answered: where do the sensors go, and how many are needed. Both are decided here for a 100 x 100 grid with rectangular obstacles. A placement is scored by the weighted objective the program actually maximises: 2 points for every free cell covered by a sensor that can reach the base station, minus 1 point for every sensor that is switched on, and minus 3 more for every switched-on sensor that cannot reach the base station through the multi-hop communication graph. A placement is called feasible when it covers every free cell and every switched-on sensor is connected. The weights make a covered cell worth more than the sensor that covers it, so the search is pulled towards full coverage and a connected network, but they price feasibility rather than enforce it: a smaller deployment with a hole can outscore a complete one, and section 5.6 works out the arithmetic. The aim is a feasible placement that uses as few sensors as possible, and the report uses "feasible" for exactly that 100 percent case.

The three requirements pull against each other. Spreading sensors out covers more area but breaks links between them; clustering them keeps the network connected but leaves holes; adding sensors fixes both but costs more. Obstacles make this harder because they block line of sight, so a sensor behind a block covers nothing of what lies beyond it, and two sensors on opposite sides of a wall cannot hear each other however close they are in straight-line distance.

The project solves this placement problem twice, with a genetic algorithm (GA) and with a memetic algorithm (MA) that adds a local repair phase to the GA, and compares the two under an identical budget of 40,000 fitness evaluations. A random search and two greedy constructive heuristics are run as reference points, so that the evolutionary results can be read against methods that need no tuning.

Heuristics are necessary rather than convenient here. The greedy baseline needs between 63 and 72 sensors on the three terrains, and choosing 61 sensor positions out of the 8,904 free cells of the main terrain has on the order of 10^157 combinations before the connectivity constraint removes any of them. No exact method is practical at that size, which is why the project studies heuristics and why the evaluation budget, not the number of generations, is what every method is given.

### 1.2 Why it matters

Coverage and connectivity are the two properties that decide whether a sensor network is useful at all, and both are treated as quality-of-service indices in the literature [1]. A deployment that leaves cells unobserved cannot report what happens there, and a sensor that cannot reach the base station is a sensor whose measurements are lost, whatever it covers. The third quantity, the number of sensors, is the deployment cost: it is the hardware bill and it is also the maintenance burden, since every extra node is another battery to replace.

The same decision appears in practice under different names. Monitoring a building, a field, or an industrial site with a fixed budget of nodes, planning where gateways or access points go, and deciding how many nodes a coverage requirement needs are all the same placement problem with different radio models. What changes between them is the propagation model and the cost function, not the structure of the search. That is why the results here are about the search methods as much as about the three terrains they were run on.

### 1.3 Main functionalities

The program is a Python application with a desktop GUI. From the user's side it does the following.

- **Choose an instance.** Three terrains are available: A (four rectangular blocks), B (three long walls with gaps) and C (ten small scattered blocks). All three are 100 x 100 with the base station at (5, 5).
- **Set the search parameters the window exposes.** Terrain, method (GA or MA), random seed, population size, evaluation budget, tournament size, crossover rate, survivor selection (generational or steady-state), elitism, the coordinate jitter rate, the add/remove rate, the sensing and communication ranges, the size of the sensor pool, the number of sensors in the initial grid layout, and, for the MA, how often the local search runs and how many repairs it tries each time. The GUI's defaults are the project's defaults, and every field maps to a named constant in `wsn/config.py`. Four settings are not fields: the two fitness weights, the initialisation mode (grid or random) and the base station, which stay in the configuration file for the experiments in section 4.
- **Run one search and read the result.** The window reports fitness, coverage, the connected fraction and the number of active sensors as headline numbers, with generations used, fitness evaluations spent, wall time and a feasibility indicator underneath. It draws the resulting deployment (sensors, coverage, obstacles, links to the base station) next to the fitness curve of that same run, so the number and the picture are always the same run.
- **Reproduce a run.** The same seed and parameters give the same result, which is what makes the reported numbers checkable.
- **Run the full experiment from the command line.** `python main.py` runs one GA and one MA, `experiments/run_experiments.py` produces every run behind the report (resumable, about 1.5 hours on one core), and `experiments/analyze.py` rebuilds the tables and plots. The test suite runs with `python -m unittest discover tests`.

### 1.4 Similar applications

No off-the-shelf product was found that solves this exact problem, which is the minimum-sensor placement problem with both coverage and connectivity as constraints and a search method as the solver. The tools below are the nearest categories, each described from its own documentation. Two of them plan deployments, three of them simulate a deployment that is already given.

**ns-3** (https://www.nsnam.org/about/). A discrete-event network simulator, in its own description "targeted primarily for research and educational use", with models for Wi-Fi, WiMAX and LTE, routing protocols such as OLSR and AODV, and a real-time scheduler for emulation. It answers the question "how do these protocols behave on this topology". The topology is written into the simulation script by the user, so the placement decision is outside the tool, and there is no coverage objective to optimise.

**OMNeT++** (https://omnetpp.org/intro/). An "extensible, modular, component-based C++ simulation library and framework, primarily for building network simulators", with sensor networks supported through separate model frameworks and the INET Framework as its standard protocol library. Like ns-3 it is a platform for simulating a network someone else has specified: models are written in NED and C++, and nothing in the framework chooses positions or scores a layout.

**Cooja, the Contiki-NG simulator** (https://docs.contiki-ng.org/en/master/doc/tutorials/Running-Contiki-NG-in-Cooja.html). The simulator shipped with Contiki-NG. A simulation is created, motes are added, and the network panel, mote output, timeline and radio messages show what real node firmware does on the layout the user made. Its subject is protocol and firmware behaviour, so it neither measures coverage of an area nor searches over placements.

**iBwave Design** (https://www.ibwave.com/products/ibwave-design). Commercial wireless network design software for indoor and outdoor environments. It predicts coverage, throughput and capacity in three dimensions from floor plans or CAD, using propagation models and a component database, and it advertises "AI-powered building modeling, automatic AP and small cell placement, cable alignment, and built-in error checking", with coverage maps, KPI compliance reports and a bill of materials as output. This is the closest commercial analogue, and the only tool here that places equipment automatically. The differences are the domain and the form: iBwave designs Wi-Fi, DAS, private LTE/5G and public safety systems for buildings and campuses with licensed RF propagation models and a hardware catalogue, while this project is an open implementation of the minimum-sensor coverage and connectivity problem with a GA and an MA compared under a fixed evaluation budget.

**NeoSensors Network Planner** (https://neosensors.com/network-planner). A free browser-based coverage planner for LoRaWAN, NB-IoT and 915 MHz mesh. The user clicks the map to drop a gateway or base station, chooses one of five propagation models (Okumura-Hata, COST-231 Hata, free space, log-distance, ITU indoor), sets terrain and device parameters, and reads the resulting coverage zone; an elevation profile checks line of sight, and projects export to JSON or PNG. Gateway placement is manual, one click per site. The tool predicts radio coverage for a chosen site list; it does not search over placements and has no sensor-count objective.

A sixth tool was read and is close enough to mention: Tetcos NetSim's IoT and WSN module (https://www.tetcos.com/netsim-iot.html) models a sensor network behind a 6LoWPAN gateway with 802.15.4 PHY and MAC, AODV and RPL routing and per-node energy, and offers a quick-placement utility for building large deployments. It places nodes for convenience and then simulates the stack, without optimising the layout.

### 1.5 Literature review

**Minimum-sensor deployment with connectivity.** Rebai, Le Berre, Snoussi, Hnaien and Khoukhi [2] solve the closest problem statement to this one: cover a sensing area with the minimum number of sensors while keeping the deployed sensors connected. They show the problem reduces to a two-dimensional critical coverage problem, which is NP-complete, and give three methods: an integer linear program solved exactly with CPLEX, a local search, and a genetic algorithm. On small and medium instances the exact model returns the optimum, and all three methods outperform regular deployment patterns such as the square grid, the hexagon and the triangular lattice. Their model is continuous with a distance-based link condition and no obstacles. The present project keeps their objective and their comparison between a local search and a GA, but works on a discrete grid with opaque obstacles, and adds a memetic algorithm and an evaluation budget that all methods share.

**Obstacles blocking both sensing and communication.** de Assis, Rodrigues, Galvao and Afonso [1] treat the same coverage and connectivity problem with a feature that matters here: opaque obstacles that impair both sensing and communication. They tessellate the free space with polygon operations, define CR-visibility to decide how much of a polygon one sensor covers, and formulate the minimum-sensor deployment as an integer linear program with two alternative sets of connectivity constraints, one necessary and sufficient and one only sufficient but with linearly growing size. They then solve an unconstrained version of the problem with a GA over integer variables. Two of their findings bear directly on this project. A GA started from random initialisation needs more sensors than the ILP solution, and seeding its initial population with that ILP solution lets it find a placement with fewer sensors. This is the same effect the grid-based initial population and the memetic repair phase are built around, reached here without an exact solver. Their work has no memetic local search and does not compare a GA and an MA under a matched budget.

**Memetic algorithms for coverage.** Yoon and Kim [3] derive upper and lower bounds on the coverage of a two-dimensional static deployment and use them to estimate coverage quickly under the assumption that sensor disks intersect only in pairs. The estimate is cheap enough to be called inside a local search, which is embedded in a memetic algorithm that deploys a given set of sensors for maximum coverage, and they report better speed and coverage than earlier methods. Their result supports the architecture used here, where the local search inside the MA is what makes coverage optimisation affordable, though the objective is inverted: they maximise coverage for a fixed number of sensors, while this project minimises sensors under a coverage and connectivity requirement. They also estimate coverage where this project computes it exactly on the grid.

Chen, Li and Yue [4] model coverage control as a multi-objective problem over network coverage, effective node utilisation and residual energy, and solve it with MOCADMA, a memetic algorithm with a dynamic local search and matrix-form chromosomes. It shows the memetic pattern applied to more than one objective, and it is the natural reference for the future step of replacing this project's single weighted objective with a Pareto formulation.

Chen, Mukhopadhyay, Chuang, Lin, Liao, Wang and Jiang [5] formulate permanent full coverage as a hybrid of disjoint set covers and dynamic coverage maintenance, and solve it with Hy-MFCO: a memetic algorithm whose dynamic chromosome structure builds disjoint sets, plus a heuristic recursive algorithm that wakes hibernating nodes when a set fails. It was validated on a real test-bed and in simulation. It belongs to the same metaheuristic family but decides something different, namely which sensors are awake over time rather than where they are placed, which makes it the citation for memetic algorithms in WSN coverage as a class and a contrast for the fact that this problem has no time dimension.

**The coverage and connectivity threshold.** Zhang and Hou [6] prove that if the radio range is at least twice the sensing range, complete coverage of a convex area implies connectivity among the working nodes, derive optimality conditions for choosing a working subset, and build the decentralised OGDC density control algorithm on them. This is the result the ranges in this project are chosen against. With a sensing range of 10 and a communication range of 15 the ratio is 1.5, below the threshold of 2, and the terrain is not convex, so coverage does not imply connectivity here and connectivity has to be a term in the objective rather than an assumption.

### 1.6 The gap this project addresses

Taken together, the six papers cover the objective [2], the obstacle model [1], the memetic architecture [3], [4], [5] and the theoretical condition that makes connectivity a separate constraint [6]. None of them compares a genetic algorithm and a memetic algorithm on the minimum-sensor coverage and connectivity problem with line-of-sight obstacles under an evaluation budget that both methods share. That comparison, on three terrains, with a random search and two greedy heuristics as reference points, is what this project adds. The claim is deliberately modest: no method from the literature was reimplemented or run, so the results here are not claimed to be better than any of them. The six entries are listed in section 6.3.


## 2. Proposed Solution and Dataset

### 2.1 The solution as the user sees it

The user describes the site once and then asks the program for a deployment. Describing the site means choosing one of the three built-in terrains, which fixes the grid, the obstacles and the base station. Asking for a deployment means pressing one button, having set the method and the parameters if the defaults are not wanted.

The answer is a placement: a set of grid cells where sensors stand, each either switched on or not, together with the consequences of that choice. The window shows the number that the search maximises (fitness), the two constraints that define a usable deployment (coverage of the free cells, and the fraction of active sensors that can reach the base station), and the quantity the user is trying to keep small (the number of active sensors). A deployment is marked feasible when coverage is 100 percent and every active sensor is connected, and only then does it satisfy the statement of the problem in section 1.1.

Alongside the numbers, the window draws the placement: obstacles, covered and uncovered cells, sensor positions, the links that make up the communication graph, the base station, and any sensor that is switched on but cut off from the network. The two views are of the same run, which matters because a single fitness value hides the difference between a deployment with a small hole far from the base and a deployment with a disconnected cluster.

Figure 1 is the window itself, captured after a run on terrain A with the memetic algorithm at the default settings, so the budget field reads 40,000 evaluations and the status chip reports the run feasible. The left column is the input side: terrain, method and seed, then the evolution, mutation, network and memetic parameters, each shown with the default it takes from `wsn/config.py`. The two fitness weights, the initialisation mode and the base station are not fields; they stay in the configuration file. The right side is the output side: the four headline numbers the search is judged by, the parameter set the run actually used, the deployment map with obstacles, covered cells, sensors, links and the base station, and the fitness curve for the same run. The status chip at the top right of the output panel says whether the run finished and whether the result is feasible.

*Figure 1. The window after a run on terrain A with the memetic algorithm at the default settings: the inputs column on the left, the metrics, deployment map and fitness curve on the right.*

### 2.2 The solution as the system sees it

Under the GUI the program is a small pipeline. A terrain object is built from a size, a list of obstacle rectangles and a base station, and it precomputes, once per sensing range, the list of cells that a sensor on each free cell would cover, taking both distance and line of sight into account. That precomputation is the main design decision behind the runtime: after it, evaluating a candidate costs one array union over the coverage lists of its active sensors instead of a fresh geometric test per sensor and cell. The line-of-sight test between two cells is cached for the same reason.

A candidate solution, called an individual, is a pool of 80 slots, each holding an integer grid cell and an active flag. The pool size is fixed so that crossover always pairs slots with slots and never has to align strings of different length; the number of sensors actually used is free, because the fitness pays one point per active sensor. The fitness adds 2 points for every free cell covered by a sensor that can reach the base station, subtracts 1 point per active sensor, and subtracts a further 3 points for every active sensor that cannot reach the base station. Only cells covered from the connected part of the network earn points, so a sensor that covers a lot but is cut off earns nothing for that coverage and is penalised for being on. The connectivity graph itself is built with a breadth-first search from the base station over sensor pairs within the communication range that also have line of sight.

On top of that the two searches run: the GA applies elitism, tournament selection, uniform crossover, mutation and an obstacle repair, and the MA adds a local search that tries a small number of targeted repairs on every fifth offspring and writes an improved repair back into the individual. Both stop when the evaluation budget of 40,000 fitness evaluations is spent, so neither is given an advantage in the number of candidate solutions it may score. The same individual, model and terrain objects are used by the GUI, by the command-line runner and by the experiment script, so what the user sees in the window is produced by exactly the code that produced the reported tables.

### 2.3 Inputs and outputs

**Inputs.** A terrain (A, B or C, which fixes the grid, the obstacles and the base station); a method (GA or MA); a random seed; the sensing range and the communication range; the size of the sensor pool; the number of sensors in the initial grid layout; the population size; the evaluation budget; the tournament size; the crossover rate; the survivor selection rule (generational or steady-state); the elitism count; the per-slot coordinate jitter rate and the per-slot add/remove rate; and, for the MA only, how often the local search runs and how many repairs it tries per call. The default values are the ones in `wsn/config.py`, and the GUI exposes each of them as one field except the two fitness weights and the initialisation mode, which are set in the configuration file.

**Outputs.** For a single run: fitness, coverage fraction, connected fraction, number of active sensors, generations used, fitness evaluations spent, wall time, and a feasibility flag, plus the deployment itself and the best-fitness-per-generation trace. For the full experiment: `experiments/results.json` holds one record per run with its configuration, `experiments/summary.md` holds the tables, and `images/` holds the convergence and deployment figures. Every run records the number of evaluations it actually spent, and a check in the report confirms that this number equals the budget for every GA, MA and random-search run.

### 2.4 The terrain model

The terrain is a square grid of 100 x 100 integer cells with the origin at the lower left, x to the right and y up. Obstacles are axis-aligned rectangles given as (x0, y0, x1, y1) with an inclusive lower and an exclusive upper bound, and a cell inside an obstacle is neither usable by a sensor nor coverable. A sensor may stand only on a free cell. Coverage and communication are both Euclidean with hard line of sight: a cell is covered by a sensor when its centre is within the sensing range of 10 and the straight segment between the two does not cross an obstacle, and two sensors can exchange data when they are within the communication range of 15 and that segment is clear. Obstacles therefore block sensing and communication alike, which is what makes the placement problem non-trivial: a wall casts a shadow in both.

The line-of-sight test samples the segment four times per cell of its length, rounds each sample to the nearest cell, and fails if any sample lands in an obstacle. The two endpoints are put in a fixed order before sampling, so the test is symmetric: if one sensor can see another, the other can see it back. This symmetry is checked by a unit test, because an asymmetric link would make the communication graph directed and the connectivity count meaningless.

The base station sits at (5, 5) on all three terrains and is never inside an obstacle; the constructor refuses to build a terrain where it would be. Connectivity is counted as the fraction of active sensors that have a multi-hop path to the base station.

The three terrains differ only in their obstacles. Terrain A, the main one, has four blocks: (30, 20, 45, 40), (60, 55, 80, 75), (10, 60, 22, 78) and (55, 10, 70, 22), leaving 8,904 free cells of the 10,000. Terrain B is three long walls with gaps, (25, 0, 30, 70), (50, 30, 55, 100) and (75, 0, 80, 70), which produce long shadows and narrow corridors, leaving 8,950 free cells. Terrain C has ten small blocks arranged in a rough grid, leaving 9,096 free cells. A is the terrain used for the main experiment; B and C exist to check that a conclusion drawn on one obstacle layout survives two very different ones.

### 2.5 The dataset question

There is no external dataset, and none would help. The task is placement optimisation, not data fitting: the input is a geometric instance, not a sample of observations, and a "training set" has no meaning here. The instances are therefore generated: three terrains defined in code, plus a fixed set of random seeds, 20 for the GA, 20 for the MA, 20 for the tuned GA, 20 for the steady-state arm and 20 for the tuned MA on terrain A, 6 to 8 for the ablation variants, and 5 for each method, including the tuned GA and the tuned MA, on B and C. Each seed produces one independent run, and the same seed list is used for the GA and the MA, so the two methods are compared on paired runs rather than on two unrelated samples.

That is appropriate here for two reasons. The instance is fully specified by the terrain, so anyone can regenerate it exactly and every reported number is reproducible from the repository. And the randomness that needs averaging over is the search's own, not the world's: different seeds are different starting populations and different random draws, which is exactly the variation a comparison between two stochastic methods has to account for.

The limitation is that the results hold for these three terrains only. Three obstacle layouts are not a sample of deployment sites, and terrains B and C exist because A alone would be one instance; their five seeds support a check of direction, not a significance test.

### 2.6 Use-case diagram

Figure 2 shows the use cases from the user's side: choose a terrain, set the search parameters, run the genetic algorithm, run the memetic algorithm, and view the run's results, which are the deployment map and the fitness curve of the same run. The actor is the user running the program and the system boundary contains the optimiser and the results view. Both run use cases carry an include relation to the results view, because a run always ends by drawing its own map and its own curve.

*Figure 2. Use cases: the user as the actor, and the two run use cases including the results view.*

---

## 3. Applied Algorithms

All the algorithms in this section run on the same model objects and the same fitness function, and all of them are limited by the same budget of 40,000 fitness evaluations. Figure 3 shows how the pieces fit: terrain and coverage precomputation feed the encoding, the encoding feeds the fitness, and the fitness drives the search loop, with the memetic repair phase attached to the loop rather than replacing it.

*Figure 3. How the pieces fit: terrain and coverage precomputation feed the encoding, the encoding feeds the fitness, the fitness drives the search loop, and the memetic repair phase hangs off the loop.*

### 3.1 State, actions and state space

**State.** A state is one candidate deployment, stored as an array of 80 slots. Slot k holds a grid cell pos[k] = (x, y) and a boolean active[k]. A slot with active[k] true is a sensor that is switched on; a slot with active[k] false is a position that is remembered but costs nothing. The state therefore says both which cells are occupied and how many of them are in use, and the number of sensors is read off as the number of active slots rather than being fixed by the representation.

**Actions.** The search has three ways to change a state, and they are the three moves any placement problem has:

- **add**: switch an inactive slot on, at a cell it already holds or at a cell chosen for it;
- **remove**: switch an active slot off;
- **move**: change the cell of a slot, either by a small random displacement or by a directed step towards a target.

In the genetic algorithm these three appear as mutations and as the obstacle repair: the coordinate jitter with probability 0.15 per slot is a move of up to 3 cells per axis, the toggle with probability 0.03 per slot is an add or a remove, and a sensor that lands inside an obstacle is moved to the nearest free cell. In the memetic algorithm the same three moves are chosen deliberately rather than at random, which is the subject of section 3.5.

**Size of the space.** With 80 slots, each able to stand on any of the 8,904 free cells of terrain A, and each either on or off, the number of labelled states is 8,904^80 times 2^80, which is about 10^340. That number overcounts, because permuting the slots gives a different array but the same deployment. Counting distinct sets of active sensors instead, the number of subsets of at most 80 cells is about 10^197, dominated by the subsets of size exactly 80, and the subsets of the size that matters, around 61 sensors, number about 10^157. Either way the space is far beyond enumeration, which is why the project measures cost in candidate evaluations rather than in states visited.

**Why backtracking is not usable on the whole problem.** Backtracking is not usable for the placement problem as a whole, and the reason is specific to the problem rather than a matter of choice. Backtracking needs three things: a way to extend a partial solution, a branching factor small enough to enumerate, and a bound that proves a partial solution cannot beat the best complete one. The first exists, since a partial placement can always be extended by switching on another sensor at a free cell, but feasibility is monotone only in one direction: adding a sensor that is within communication range of the network and has line of sight to a placed sensor preserves feasibility, while adding one outside that range does not, because it is switched on and cannot reach the base station. That asymmetry is exactly why the objective carries a disconnection penalty instead of a hard connectivity constraint. A bound does exist, and it is cheap: the number of uncovered cells divided by the largest number of cells one sensor can cover is an admissible lower bound on the sensors still needed, since no sensor can close more holes than that. It is also far too weak to prune anything at this size, because it ignores line-of-sight blocking and connectivity, so a partial placement with a thousand cells left scores a bound of a few dozen sensors no matter how unreachable those cells are. Without a usable bound, backtracking degenerates into enumerating the 10^157 candidate sets, and the branching factor of 8,904 choices per level makes even the first few levels of that enumeration unaffordable. Backtracking is a good fit for constraint satisfaction problems where the constraints prune early, such as the N-queens or the map-colouring problems; here the constraint that matters, connectivity, is cheap to check but tells you almost nothing about how much work remains. That is an argument about the whole placement problem, and it is not an argument against backtracking everywhere in it: section 3.8 takes the subproblem of placing relays for a fixed sensor set, which is finite, ordered and boundable, solves it exactly by depth-first search with three admissible prunes, and measures the instance size at which that search stops finishing.

### 3.2 Encoding

The encoding is the fixed pool of 80 slots described in section 3.1: two arrays, positions and active flags, with the pool size fixed by `N_MAX = 80` and the number of sensors free to be anything from 0 to 80. Figure 4 shows one individual as a strip of slots, with the three moves drawn underneath.

*Figure 4. One individual as a strip of 80 slots, with the three moves (add, remove, move) drawn underneath.*

**Why a fixed pool with a free count, and not a variable-length string.** A placement of unknown size is naturally a list whose length is itself a decision. Encoding it as a variable-length list would make crossover a matching problem: two parents of 61 and 74 sensors have no obvious pairing, and any pairing rule introduces a bias that is hard to justify. With a fixed pool every individual has the same shape, so slot i of one parent has a slot i in the other, and uniform crossover is a per-slot coin flip. The pool size of 80 was chosen from the data rather than guessed: the greedy baseline needs between 63 and 72 sensors on the three terrains, so a pool of 60 would have made the greedy solution unrepresentable and a much larger pool would have wasted search on slots that are never used.

**Consequence for crossover.** Crossover is uniform per slot: for each of the 80 slots a coin decides whether the child takes the position and the flag from parent A or from parent B, and it is applied with probability 0.9, so one pair of parents in ten produces two copies. Because the operation is index-wise, it only makes sense if slot i means something consistent across individuals, and in general it does not: this is the competing-conventions problem, and it is the main limitation of this encoding.

**What makes it work here, and where it stops working.** The initial population is built on a jittered 7 x 7 grid, which puts slot 0 near one corner and slot 48 near the opposite one, so the slots start spatially aligned and index-wise crossover mixes two spatially organised layouts rather than two arbitrary lists. Mutation then jitters positions, so the alignment decays over the run, and with uniformly random initialisation there is no alignment at all. The project measures this rather than assuming it: the `init="random"` variant exists exactly to show what index-wise crossover does without a spatially organised start. On terrain A the random-init GA averages 17,656 against the grid-start GA's 17,689, 33 fitness points worse over the whole set, and 17 points worse on the 8 seeds where both were recorded; that paired difference is well inside the noise (Wilcoxon, p = 0.64), so the alignment turns out to matter less than expected. The memetic algorithm with random initialisation still reaches a feasible deployment in 6 of 6 runs, which says that for this problem the local search, not the crossover alignment, is what carries the search.

**Why inactive slots keep a position.** Mutation jitters every slot, active or not, and add-mutation switches an inactive slot on wherever it currently sits. Inactive slots are therefore a reservoir of candidate positions that drift with the population, and switching one on is a cheap way to test a location the search has been carrying along. This is what makes the add move in section 3.5 possible without searching the whole grid for a free cell.

### 3.3 Fitness

The fitness of an individual is

```
fitness = 2.0 * C - 1.0 * n - 3.0 * (n - n_conn)
```

where C is the number of free cells covered by a sensor that can reach the base station, n is the number of active sensors, and n_conn is the number of active sensors that can reach the base station through the multi-hop graph. A deployment is feasible when C equals the number of free cells and n_conn equals n, that is when coverage is 100 percent and nothing is disconnected. The weights are `W_COV = 2.0` and `W_DISC = 3.0` in `wsn/config.py`, and the count weight is 1.0 by construction in the model.

**Why coverage counts only from base-connected sensors.** The first term is not "cells covered by any sensor" but "cells covered by a sensor that can deliver its data". If coverage were credited from disconnected sensors, a deployment could raise its score by switching on a sensor in a corner that no one can hear, and the objective would stop distinguishing a network that works from a set of devices that happen to be lying on the ground. Counting only from the connected part makes the two requirements a single objective rather than a constraint that has to be enforced from outside, and it is why the fitness can be a scalar at all.

**Why a disconnected sensor costs more than an idle one.** An inactive slot costs nothing: it contributes no coverage and no penalty. An active sensor that cannot reach the base station contributes 1 point of count and 3 points of disconnection penalty, so it costs 4 points and earns no coverage credit, which makes switching it off a strict improvement of 4. The weight of 3 is therefore not a tie-breaker; it makes a disconnected sensor the worst thing in the state, four times more expensive than an extra connected sensor. The reason for such a strong preference is that disconnection is the failure mode this problem has that pure coverage problems do not: a search that is indifferent between a connected and a disconnected network will spend its budget on coverage and never repair the topology. On terrain A the plain GA's mean score is reproduced exactly by the coverage and count terms alone, 2 x 0.9971 x 8904 - 67.2 = 17,689, which means its mean run leaves nothing disconnected and its deficit is coverage, not connectivity.

**Why the weights are these values.** The pair (2, 1) sets the exchange rate between a cell and a sensor. A sensor that covers one previously uncovered cell gains 2 points and costs 1, so it pays for itself only if it is connected; a sensor that cannot reach the base station costs 4 and earns nothing, so a hole that can only be closed by a disconnected sensor is not worth closing with one. Among networks that are already complete and connected, the coverage term saturates and the count term decides, so fewer sensors win. Those weights reward coverage but do not make the best-scoring placement a feasible one, and the difference matters for how the results are read. The weights are a preference, not a constraint: nothing in the code rejects an infeasible placement, it only scores it lower. That a feasible placement is reachable under these weights is not an assumption, it is measured: the greedy placement followed by pruning covers everything, connects everything and scores 17,747 on terrain A, which is above the memetic algorithm's 17,740 and well above the genetic algorithm's 17,689 (Table 2). Full coverage is therefore worth reaching on this objective, and a search that does not reach it has failed to find a placement that exists, rather than having been told not to bother. The weights themselves were not swept: W_COV and W_DISC do not appear in the sensitivity study, so the statements about what a weight of 1 or a weight of 10 would do are consequences of the formula and are not measured here.

### 3.4 The genetic algorithm

Figure 5 is the flowchart of the loop described here, and the memetic hook is drawn on it in dashed form so that the GA path can be read on its own.

*Figure 5. The genetic algorithm: initialisation, evaluation, the budget check, elitism, tournament selection, crossover, mutation, obstacle repair, the memetic hook (dashed), the survivor box that builds the next generation, and the loop back to the evaluation.*

**Initialisation.** Each of the 30 individuals starts from a jittered square grid. The grid side is the smallest square that holds `N_START = 45` points, so 7 x 7 = 49 points, each placed at the centre of its cell of the 7 x 7 partition of the map and then displaced by a normal perturbation with a standard deviation of a quarter of the cell width, about 3.6 grid units. The 4 surplus points are dropped at random, which keeps the number of sensors at exactly 45 while leaving which region loses a point to chance, so no corner is systematically empty. The 45 points are written into slots 0 to 44 and switched on; the remaining 35 slots stay inactive. A unit test checks that the initial population really contains 45 active sensors, because an earlier version of the code claimed 45 and produced about 56.

The grid start is a deliberate choice and not a convenience. A uniformly random 45-sensor layout leaves large holes and disconnected clusters, so the search would spend its first generations repairing the initial population rather than improving a deployment, and on a 40,000-evaluation budget that is a real cost. The `init="random"` variant is the control for this choice.

**Evaluation and the budget.** Every candidate solution is scored exactly once and the score is kept with the individual. Elite individuals are copied into the next generation together with their stored scores, so an elite costs no evaluation; this is what makes the accounting exact. The run stops when 40,000 evaluations have been spent, which can happen in the middle of a generation, and the best individual seen is returned whether or not the last generation was completed. Because a generation consumes 28 evaluations (30 individuals minus 2 elites), the budget allows 40,000 / 28 = 1,428 generations on terrain A, which is exactly the number the runs report.

**Selection.** Parents are chosen by tournament selection with size 3: three individuals are drawn with replacement, and the fittest of the three becomes a parent. Tournament selection was chosen over fitness-proportionate selection because the fitness scale here is large and unbounded below (a badly connected individual can score thousands of points below a good one), so proportional selection would have made the fittest individual dominate the population within a few generations. A tournament of 3 applies mild pressure, which suits a problem where the good solutions are clustered rather than rare. Two parents are drawn per offspring pair.

**Crossover.** Uniform crossover per slot with probability 0.9, as described in section 3.2, producing two children from each pair of parents. The rate 0.9 rather than 1.0 leaves one pair in ten unchanged, which keeps some individuals intact.

**Mutation.** Two operators run on every child, slot by slot over all 80 slots. The coordinate jitter fires with probability 0.15 per slot and displaces the cell by a step drawn uniformly from -3 to 3 on each axis, clipped to the grid; with 80 slots that is about 12 displaced slots per child. The add/remove toggle fires with probability 0.03 per slot, about 2.4 toggles per child, and flips the active flag. The jitter is small on purpose: a step of up to 3 cells on a 100 x 100 grid is a local adjustment that can close a small hole without destroying the rest of the layout, while larger steps would make the offspring indistinguishable from a random restart. The toggle rate is deliberately lower than the jitter rate, because changing which sensors are on is a much larger move than shifting one of them.

**Obstacle repair.** After mutation, any sensor standing inside an obstacle is moved to the nearest free cell. The nearest free cell is found by scanning square rings of increasing radius around the blocked cell and taking the Euclidean nearest free cell inside the first ring that contains one; a diagonal cell in a later ring could in principle be nearer than an edge cell in the current one, so this is an approximation of the exact nearest free cell, and it is documented as such in the code. It is also why a repaired sensor can end up a cell or two further from its target than strictly necessary, which the local search later corrects.

If mutation switches every sensor off, one slot is switched back on at random, so an individual is never empty and the fitness of an empty deployment (zero coverage, zero sensors, fitness 0) cannot be mistaken for a good score.

**Survivor selection and elitism.** The default is elitist truncation: the two fittest individuals pass into the next generation unchanged and the other 28 places are filled with the children. Elitism of 2 was chosen to guarantee that the best solution cannot be lost to a bad draw while keeping the rest of the population free to move; a larger elite would freeze more of the population and slow the search. A steady-state variant is also implemented, in which one pair of parents is drawn per generation and each accepted child replaces the worst individual if it is better, so a generation is one parent pair rather than a whole population; it is exposed in the GUI and was exercised in the parameter sensitivity experiment described in section 4. All the main results use the generational rule except the tuned GA of section 4.3, which uses the steady-state rule.

**Termination.** On the evaluation budget, never on a generation count and never on a fitness threshold. A threshold would stop the two methods at different times and make their results incomparable; a generation count would give the memetic algorithm, which spends evaluations on repairs, a smaller budget than the GA.

### 3.5 The memetic algorithm

The memetic algorithm is the same GA with a local search attached to the offspring. Figure 6 shows the repair loop on its own.

*Figure 6. The local search: up to eight repair attempts per call, an even choice between coverage repair and connectivity repair, the change test, acceptance and write-back.*

**When it fires.** On every fifth offspring, counted over the run as a whole rather than restarted at each generation, so one child in five receives a local search, in both the generational and the steady-state mode. The interval of 5 is the parameter `LS_EVERY`. Section 4.5 measures what it does: at the reduced budget it moves the result by only a few fitness points once the repair budget per call is large enough, so 5 is a convenience rather than a tuned value.

**What a call does.** One call makes up to `LS_ROUNDS = 8` attempts. Each attempt copies the current best individual of that call, applies one repair to the copy, scores it, and keeps it if its fitness is strictly higher; because the working individual is replaced when a repair is accepted, the later attempts of the same call build on the earlier successes. Half of the attempts are chosen for a coverage repair and half, on average, for a connectivity repair, by an even coin flip. The two repairs target the two ways a deployment can fail, and nothing else.

**The coverage repair.** The repair first computes which active sensors can reach the base station, marks the cells they cover, and collects the free cells that are not covered. If there are none, the attempt reports no change. Otherwise it picks one uncovered cell at random and takes the nearest active sensor to it. With probability one half, and only if an inactive slot is available, it switches a spare sensor on at the hole itself; otherwise it nudges that nearest active sensor 2 to 4 cells towards the hole. Switching a sensor on at the hole is the cheapest possible fix for one hole, and nudging an existing sensor is the cheapest possible fix that does not increase the sensor count, so the coin flip is a choice between the two ways of paying for the hole, in sensors or in movement.

The one place where the code goes beyond the literal statement of the method is worth stating plainly. If the hole is farther than the communication range from every active sensor, a spare sensor dropped exactly at the hole would be disconnected, which costs 4 points and fixes nothing, so the repair instead places it at rc - 1 units from the nearest active sensor along the line towards the hole. The sensor then covers part of the gap and can be heard by the network, and the next call can move it further in. The reason is the fitness function rather than convenience: a sensor placed out of range of everything scores 4 points worse than no sensor at all, so a repair that dropped one there would make the individual worse and would be rejected, and the attempt would be wasted. Pulling the placement inside the communication range gives the repair a chance of paying for itself. An earlier version of the local search wasted its evaluations on repairs that changed nothing, which is why a repair that changes nothing is now skipped before it is scored.

**The connectivity repair.** The repair computes the connected components of the graph formed by the active sensors and the base station. If there is only one component the network is already connected and the attempt reports no change. Otherwise it picks an isolated component at random, and among all pairs of one sensor of that component and one sensor of the base component, it takes the closest pair; if the base component contains no sensor at all, the target is the base station itself. It then nudges that sensor 2 to 4 cells towards its target. The repair is aimed at the one link that needs the smallest move to close, which is why it looks for the closest pair rather than the largest component.

**The nudge.** A nudge draws a step of 2, 3 or 4 cells uniformly, moves the sensor that many cells along the straight line to the target, and if the resulting cell is inside an obstacle it retries with shorter steps down to one cell. If no shorter step is free it leaves the sensor where it is and reports that nothing moved. The lower bound of 2 cells is there because a one-cell move is usually too small to change coverage or connectivity at all, and the upper bound of 4 keeps the move local.

**Acceptance and write-back.** A repair is kept only if it raises the fitness of the individual, and a kept repair is written back into the individual, so the improved coordinates are inherited by the children of that individual. This is Lamarckian rather than Baldwinian evolution: the search does not merely learn that a region is promising, it moves the sensors there. The alternative, keeping the improved fitness but not the coordinates, was not implemented, because the point of the memetic phase in a placement problem is that the repaired coordinates are themselves the answer.

**Why repairs are priced in the same evaluations.** Every repair candidate that the search scores is charged one evaluation against the same 40,000 budget as the GA, whether the repair is then accepted or not, because there is no way to know whether it improves the fitness without scoring it. A repair that changes nothing is not scored and costs nothing, because it produced no new candidate to judge. The pricing is what makes the comparison between the two methods meaningful: the memetic algorithm is not given free moves, it is given the same number of candidate evaluations and chooses to spend some of them on directed repairs instead of on random children. The visible consequence is that the MA uses far fewer generations for the same budget, 651 against 1,428 on terrain A on average.

**The ablation.** A second version of the memetic algorithm, `guided=False`, replaces the coverage target with a uniformly random free cell while keeping the connectivity repair guided, which isolates how much of the gain comes from aiming the repair at an actual hole. It is worse by 16.7 fitness points over 6 paired seeds (p = 0.031, Holm-adjusted 0.19), so the direction is clear but the sample is too small to survive the correction.

#### 3.5.1 The lecture's algorithm, step by step

The course notes give the memetic algorithm as pseudocode, and this implementation follows it except where the deviations below say otherwise. A reader with the notes open can tick each line and mark the ones that differ.

1. **Initialise and evaluate.** The notes generate N individuals and evaluate them. Here the 30 individuals come from the jittered grid of section 3.4 and each is scored once by the fitness of section 3.3, which is already in the maximisation form the notes assume.
2. **Main loop.** The notes loop for a fixed number of generations. Here the loop runs until the budget of 40,000 fitness evaluations is spent, which is the same stopping rule for every method in section 4 and can stop a generation part way through.
3. **Local search inside the loop, with probability p_ls.** The notes apply it to individuals in the current population before reproduction. This implementation does not do that step at all: it applies the local search to offspring only, at step 5, so one implemented mechanism covers the notes' second local-search line and not the first. That is the first deviation below.
4. **Selection, crossover, mutation.** The notes select two parents, cross them with probability p_c, mutate the children with p_m and evaluate them. Here: a tournament of 3, uniform crossover at 0.9, coordinate jitter and add/remove mutation, and one evaluation charged per child.
5. **Optional local search on the offspring.** The notes apply it to each child with probability p_ls. Here the same every-fifth-offspring rule fires, and one call makes up to `LS_ROUNDS` attempts, each attempt a scored candidate.
6. **Population replacement.** The notes form the next population from the offspring. Here the two fittest individuals pass through unchanged and the offspring fill the rest, or, in the steady-state variant, an accepted child replaces the worst individual.
7. **Return the best.** The notes return the best individual of the final population. Here the best individual seen anywhere in the run is returned, so a late bad generation cannot lose it.
8. **Acceptance.** The notes keep a locally improved solution only when its fitness is strictly greater. Here the test is the same strict inequality, and a repair that changes nothing is not scored at all.

**Where it differs, and why.** The deviations, each deliberate.

*The local search runs on offspring, not on the population before reproduction.* The repairs act on a complete candidate deployment, and a parent that is about to be replaced is a weaker place to spend an evaluation than a child that will be judged against the current population, though that argument is not tested here. The counter fires on one child in five over the run, which is p_ls = 0.2 on average and exactly 0.2 with a fixed interval, rather than a coin flip per child. Section 4.5 measures what the interval does.

*The local search is not a generic neighbourhood move.* A 2-opt swap has no meaning here: the variables are sensor positions, and swapping two of them leaves the covered set unchanged whenever the ranges are equal. The neighbourhood is the two directed repairs of this section, one for a coverage hole and one for a cut in the network, plus the nudge towards a target. The acceptance rule is the notes': strictly better, or discarded.

*The loop stops on the evaluation budget, not on a generation count.* The notes run a fixed `G_max` generations. Here every method stops when 40,000 candidates have been scored, because a generation count would give the MA, which spends evaluations on repairs, fewer of them than the GA. Section 3.4 explains the choice.

*The best individual seen is returned, not the best of the final population.* The notes return the best individual in `P` at the end. Here the best seen anywhere in the run is kept separately, so a late bad generation cannot lose it. A generation count and a budget make that possible; with a fixed horizon the two are the same.

*The local search is bounded, not run to a local optimum.* The notes describe a neighbourhood search that continues while it improves. Here one call makes at most `LS_ROUNDS` attempts, each a single repair, because every attempt costs a fitness evaluation from the same budget as the GA's children and an unbounded descent would eat the budget. Table 4 measures what that cap costs: two rounds per call is far worse than eight.

*Selection is a tournament, and replacement is generational with elitism.* The notes name roulette wheel or tournament selection, so the tournament is inside what they allow, and it was chosen because this fitness scale is large and unbounded below, which makes proportional selection degenerate. Replacement keeps two elites and fills the rest with offspring rather than replacing the population wholesale; the steady-state alternative is implemented and measured in section 4.5.

### 3.6 Baselines

Two reference methods are run beside the two search methods. The algorithms assessed in this report are the genetic algorithm of section 3.4 and the memetic algorithm of section 3.5, and they are the only two methods the project is judged on. The methods in this section are reference points that exist so the evolutionary results can be read against something simpler; neither of them is a substitute for either search method, and neither is used to produce a deployment that the report then presents as its answer.

**Random search.** Independent random individuals drawn from the same jittered-grid generator as the GA's initial population, with the number of sensors drawn uniformly between 45 and 80 for each individual, evaluated one after another until the 40,000-evaluation budget is spent, keeping the best seen. It has no memory and no operators: each candidate is unrelated to the last. It answers the question "how good is a plausible-looking layout with no search at all", which is a low bar that a genetic algorithm is expected to clear, and on terrain A the plain GA does not clear it.

**Greedy set cover.** A constructive heuristic: starting from the base station, repeatedly place a sensor at the free cell that is reachable from the already placed network (within the communication range and with clear line of sight to the base or to a placed sensor) and that covers the largest number of still uncovered cells. It is deterministic, so it produces one answer rather than a distribution, and it has no evaluation budget because it never evaluates a candidate solution. It is capped at the same pool size of 80 sensors, and on these terrains it finishes with 63 to 72. Greedy reaches 100 percent coverage by construction on all three terrains, which is useful: it proves that a fully covered and connected deployment exists for each terrain, so the coverage requirement is not vacuous.

**Greedy with redundancy pruning.** The greedy placement, then every sensor whose removal still raises the fitness is switched off, repeatedly, until no switch-off improves the result. The removal rule is the one thing the memetic local search does not have: the MA's repairs add a sensor at a hole or nudge one towards it, and neither of them ever switches a sensor off, which is part of why the MA finishes with more sensors than this placement. Applied exhaustively to a greedy placement, the rule is the strongest of the reference methods on terrain C, where it uses 62 sensors against the tuned GA's 63.0. On A and B the tuned GA uses fewer on average, 60.1 against 61 and 65.0 against 69, though it is feasible in 17 of 20 runs and 2 of 5 rather than in every run.

Neither baseline has a seed, so they appear once in each table, and neither is a stochastic method, so they are not included in the paired statistical comparisons.

### 3.7 One code base

Everything above is a single Python program, and Table 1 maps it. It needs NumPy, Matplotlib and the standard library's Tkinter to run, and SciPy only in the two scripts that are not part of the search: the statistics in the analysis script and the MILP in the exact-optimum script. The GUI and the search need nothing beyond those three, and the file boundaries follow the algorithm boundaries. The suite in `tests/` runs in about forty seconds and its fifteen tests pass (`python -m unittest discover -s tests`), covering coverage, connectivity, fitness accounting, the operators, line-of-sight symmetry and the initial-population count.

*Table 1. The code base: one file per responsibility.*

| File | What it holds |
|---|---|
| `wsn/config.py` | every parameter in this section, in one place: ranges, pool size, population, budget, tournament size, crossover rate, mutation rates, elitism, the local-search interval and repair count, and the two fitness weights |
| `wsn/terrain.py` | the grid, the obstacles, the line-of-sight test and its cache, the three terrains, and the per-cell coverage precomputation |
| `wsn/model.py` | the individual, the coverage and connectivity computations, the connected components, and the fitness function |
| `wsn/ga.py` | the genetic algorithm: initialisation, selection, crossover, mutation, obstacle repair, survivor selection, the budget accounting, and the hook the memetic algorithm overrides |
| `wsn/ma.py` | the local search: the coverage and connectivity repairs, the nudge, the acceptance rule, and the class factory that mixes the local search into the GA |
| `wsn/baselines.py` | random search, greedy set cover and redundancy pruning |
| `wsn/run_single.py` | the headless single-run core that the GUI calls, with every parameter passed in explicitly and no global state |
| `gui.py` | the desktop interface described in section 2.1 |
| `experiments/` | the experiment runner, the analysis that builds the tables and plots, the sensitivity study and the generation-trace recorder |
| `tests/` | the unit tests over coverage, connectivity, fitness accounting, the operators, the line-of-sight symmetry and the initial-population count |

The genetic algorithm and the memetic algorithm are not two programs. `make_ma_class()` builds a class from the GA and a mixin that overrides exactly one method, the local-search hook, which in the GA does nothing. That is why the two methods differ only where the memetic phase acts, and why a fix to the GA is automatically a fix to the MA.

Figure 7 draws the classes as they exist in the code rather than as they might be
designed: the model owns the terrain and creates the individuals, the GA holds a model and its own
parameters, the memetic class is the mixin and the GA together, and the module functions that drive a
run sit outside the classes. The mixin is drawn as a mixin, not as a superclass, because that is what
the code does.

*Figure 7. The classes as they exist in the code: composition where one object owns another, the MA mixin overriding the GA's local-search hook, and the module functions that drive a run.*

### 3.7.1 Development platform

Everything in this report was built and run on one machine, and the numbers depend on knowing which. The language is Python 3.10.12 on Ubuntu 22.04.5 LTS, on a single CPU core, with NumPy 2.2.6, Matplotlib 3.10.9 and SciPy 1.15.3 installed. Tkinter comes from the standard library and is used only by the GUI. SciPy is used by two scripts rather than by the search: the analysis script takes the paired Wilcoxon, Mann-Whitney and Fisher tests and the bootstrap intervals from its statistics module, and the exact-optimum script takes the MILP solver for the model of section 3.8.7 from its optimise module. The GUI and the two search methods therefore need NumPy and the standard library alone. Every wall time reported in section 4 was measured on that one core, in the sessions the runs were made in, which is why section 4.6 treats them as indicative rather than as a benchmark.

### 3.8 An exact relay search, and where backtracking belongs

The report argues in section 3.1 that backtracking does not fit the deployment
problem as a whole, and that argument stands: the search space is about
10^197 states, there is no fixed order in which to decide anything, and a
depth-first walk with a bound has nothing to bound. That is a statement about
the whole problem, not about every part of it. One part of the deployment
problem is finite, combinatorial and ordered, and backtracking is the right
tool there:

given a fixed set of active sensors, what is the smallest number of relay
cells that connects all of them to the base station?

This is the problem an operator faces when the sensors are already installed
and the only freedom left is where to put relays, and it is the subproblem the
memetic algorithm answers approximately, by nudging sensors until the graph is
connected (section 3.5). The rest of this section builds an exact solver for
it, measures how far it scales, and states plainly where it stops being
useful.

#### 3.8.1 Formulation

The graph is the project's own. Nodes are integer grid cells; an edge exists
between two cells when their Euclidean distance is at most `RC` = 15 and
`terrain.los` reports line of sight between them, so obstacles cut edges
exactly as they do in the fitness function. The base station and the active
sensors are free nodes: they are already placed and cost nothing. A relay is
any free cell that is not already a sensor, and each relay placed costs one
unit of the objective. The task is to choose a set of relay cells of minimum
size such that every active sensor is in the same connected component as the
base station.

Written as a decision problem: does there exist a set R of at most k relay
cells such that the graph induced on {base} ∪ sensors ∪ R connects every
sensor to the base? The solver below answers that question for k = 0, 1, 2, …
and returns the first k that is feasible, which makes the answer exact rather
than merely good.

#### 3.8.2 The search and its three prunes

The search is depth-first with iterative deepening. A state is the connected
region R grown so far: the base, every relay placed, and every sensor those
reach. Growing R is free once a relay is placed, because a sensor that becomes
reachable costs nothing, so each step of the search places exactly one relay
and then closes R under reachability. A branch succeeds when every sensor is
in R, and the first iteration k that produces a success is the minimum.

Three prunes do the work.

**Depth bound.** In the iteration for budget k, a branch is cut as soon as k
relays have been placed and sensors remain unconnected. Iterative deepening
means the depth bound is also the optimality argument: iteration k is only
entered after every branch of iteration k − 1 has failed, so the first success
is the minimum, not an upper bound on it. A greedy construction supplies an
initial upper bound so the deepening has somewhere to stop.

**Distance bound.** For an unconnected sensor s, any completion that reaches s
with m further relays uses m + 1 edges, each of length at most `RC`, so
m ≥ ⌈dist(s, R)/RC⌉ − 1. The bound is computed per group of unconnected
sensors that can already reach each other directly, because one chain that
reaches any member of such a group connects the whole group for free, and the
search takes the maximum over groups. Distance is Euclidean and ignores
obstacles, which can only make the bound smaller, so the bound never cuts a
branch that could have succeeded: it is admissible.

**Candidate reach.** The same argument applied one level down. With r relays
still to spend, a relay placed at cell c can reach at most r · `RC` further, so
c is only worth trying when some unconnected sensor lies within r · `RC` of
it. Cells that point away from every unconnected sensor are dropped before
they are expanded. This is what keeps the branching factor from being the
whole free grid.

Two smaller rules help. Candidates are ordered by their distance to the
nearest unconnected sensor, which finds a feasible completion early in each
iteration, and the search is bounded by a node cap and a wall-clock cap so a
run that will not finish reports what it did instead of running forever.

#### 3.8.3 Is the search actually exact?

A prune is only admissible if it never removes the optimum, so the solver was
checked against exhaustive enumeration on five instances small enough to
enumerate: grids of side 16, 20 and 24, two and three sensors, with and
without a wall. On all five the backtracking answer equals the brute-force
minimum (0, 1, 1, 1 and 1 relays). The check is in the module
(`brute_force_min`) and runs in a fraction of a second, so it can be repeated
whenever the solver changes.

#### 3.8.4 How far it scales

The measured runs report the exact answers on the reduced instances. Grid side runs
from 24 to 48 cells with two sensors on an arc away from the base, so the
number of relays needed grows with the grid, and the node count grows much
faster than the relay count: 2 nodes at side 24, 6 at 28, 32 at 32, 25 at 36,
47 at 40 and 114 at 48. The answer itself is small, 1 to 3 relays, and the
search cost is driven by the number of candidate cells adjacent to the
connected region at each depth, which grows with the area of the grid, not
with the answer.

Two instances show where this stops. With a wall between the base and the
sensors, side 40 exhausted 5,076 nodes in 4.8 seconds without proving a
minimum and was stopped; the same walled instance at side 48 finished in 82
nodes, because the gap in the wall happened to sit near the line the chain had
to take. That irregularity is worth stating rather than smoothing: the cost of
this search depends on the geometry of the instance, not only on its size.

The real deployment is the far end of the scale. A genetic-algorithm run on
terrain B (50 active sensors, 31 of them connected, seed 0, 1,500 evaluations)
leaves 19 sensors isolated. The distance bound at the root says at least 4
relays are needed; the greedy construction connects everything with 42. The
exact search explored 44,276 nodes in 46 seconds without either finding a
better solution than the greedy one or proving that none exists. On a
100 × 100 grid the frontier at each depth is on the order of a thousand cells,
so a single node of the search costs about a millisecond (46 seconds over 44,276 nodes) and the tree is far
too wide to close.

Figure 8 plots nodes against instance size on a
logarithmic axis, with the stopped runs marked separately. The curve is the whole argument of this
section: exact and cheap while the instance is small, and past a certain size
the search does not finish at all.

*Figure 8. Nodes explored by the exact relay search against instance size, on a logarithmic axis, with the runs that stopped without a proof marked separately.*

#### 3.8.5 What it costs against the repair it replaces

On the side-40 two-sensor instance, where both methods can be run to
completion, the exact search returns 2 relays after 47 nodes and 0.30 seconds, about 6 ms per node, a figure dominated by the fixed cost of building the instance rather than by the search itself, which is why it is higher than the millisecond per node of the 100 x 100 run.
The memetic algorithm's connectivity repair, run on the same sensor set,
reaches full connectivity in 13 repair calls, in about one millisecond, by
moving two sensors rather than placing relays; the covered area goes from 524
to 550 cells because the moved sensors end up closer to the base component.

That comparison is not a defeat for either method, because they solve
different problems. The repair is three hundred times faster and adds no
relays at all, but it buys that by changing the deployment: sensors move, and
a sensor that has been installed cannot move. The exact search leaves every
sensor where it is and answers a question the repair cannot answer, namely how
many relays are necessary. When the sensors are fixed and relays are the only
purchase, the backtracking answer is the one to use, and on instances of this
size it costs a fraction of a second.

#### 3.8.6 When backtracking is the right tool

Backtracking earns its place here, and only here, because the relay problem has the three properties the deployment problem lacks. The decision is finite and ordered: a state is a set of relay cells, each decision adds one, and the depth is the number of relays, which is small. A bound exists and is cheap: the distance bound takes one minimum per group of unconnected sensors and cuts whole subtrees, where the deployment problem has no bound that can be computed without solving a large part of it. And the objective is a count of decisions, so minimum cardinality is what iterative deepening proves, while a fitness with coverage weights and a per-sensor penalty has no monotone structure for a depth bound to work on. The answer is also worth the exactness: relay count is a purchase, and being one relay over the minimum is a real cost, whereas the deployment search is satisfying under a budget and a small fitness difference is not worth an exponential proof.

Past a few relays, none of this survives. The walled side-40 instance and the terrain B deployment show the transition: the same code that proves a minimum in 47 nodes on one instance explores 44,276 nodes on another and gives up. Backtracking is the right tool for the relay subproblem at the scale where an operator would actually ask the question, a handful of relays on a fixed sensor set, and the wrong tool as soon as the instance is a full terrain. Between those two ends the search still answers, but its cost is set by geometry rather than by the size of the answer, and a run that has to be bounded is no longer an exact method in practice.

#### 3.8.7 The whole problem, solved exactly on a small instance

The relay search above answers a subproblem of the deployment problem. The
deployment problem itself can be solved exactly on an instance small enough for
it, with a different exact method: where section 3.8 uses depth-first search with
three prunes, this is a mixed-integer program solved by HiGHS. It is what turns
this section from a side study into a benchmark.

The instance is a 10 x 10 grid with one rectangular obstacle at (4, 2) to
(6, 5), the base station at (2, 2), 94 free cells, and ranges of `RS` = 2 and
`RC` = 3. Those ranges are 20 and 30 percent of the side rather than the 10 and
15 percent of the 100 x 100 terrains, because a 1.5-cell communication range
would leave almost no grid to connect over. The solver is a mixed-integer
program over the project's own coverage lists and line-of-sight test: every free
cell must be covered by a selected sensor, and every selected sensor must
receive one unit of flow from the base station through arcs that exist only
between cells within `RC` with line of sight, which is the standard formulation
of a connected subgraph. HiGHS solves it. The solver was checked against
brute-force enumeration on a 5 x 5 instance with one obstacle and the base in
the corner, where both return 4 sensors; the check compares the two optima
including connectivity, and it does not separate the flow constraints from the
coverage constraints, so it validates the formulation as a whole rather than
each constraint on its own.

The answer is 12 sensors, proven optimal in 81 seconds with a MIP gap of zero.
The coverage-only relaxation of the same instance gives 11, so the connectivity
requirement costs exactly one sensor there. Against that optimum, greedy set
cover uses 15 sensors and greedy followed by pruning also 15, which is 25
percent above the minimum, while the GA and the MA, at the same
40,000-evaluation budget and 20 seeds each, use 15.20 +/- 0.70 and 15.65 +/-
0.75, 27 and 30 percent above it, and all four are feasible in every run. On a
grid with 94 free cells the 45-sensor start already covers most of the map, so
the coverage failure that drives the 100 x 100 results does not appear here. The
two search methods were run with the project's default parameters, including
that 45-sensor start and a nudge of 2 to 4 cells against a communication range
of 3, so they are not rescaled to the instance: what this measures is the default
configuration on a small grid, not a tuned method, and none of the four finds
the optimum: the greedy placements use 15, and over the 20 seeds the best single run is 14 for the GA and 15 for the MA, so no run of either method reaches 12.

Two limits are worth stating plainly. The instance is small. At 20 x 20 with the
ranges scaled in proportion (`RS` = 2, `RC` = 3) the same program found no
feasible point in 90 seconds even with the greedy bound added to the model, and
a 14 x 14 instance reached 26 sensors against a dual bound of 18 before its 60-second
time limit. The flow formulation that encodes connectivity is weak at that size; no
stronger formulation was tried here, so that is an observation about this model
rather than a claim about the problem. The gaps are
one instance's numbers, reported as such, and twenty seeds per method are the
sample behind them.

---

## 4. Experiments and Results

### 4.1 What was run

Three terrains, two methods, one budget. Every stochastic run, GA, MA, random search and the ablation variants alike, was allowed exactly 40,000 fitness evaluations, and every run that finished spent exactly that number; the greedy placements are deterministic and spend none. Terrain A is the main instance: the GA, the MA, the tuned GA, the steady-state arm and the tuned MA were run on 20 seeds each, and the four variants (GA with random initialisation, MA with random initialisation, MA with an unguided coverage repair, and random search) on 6 seeds each, with 8 runs recorded for the random-init GA. Terrains B and C are the generalisation check, with 5 seeds per method each for the GA, the tuned GA, the MA and the tuned MA.

There are two independent variables, the terrain and the algorithm, and one control: the seed. Every comparison between two stochastic methods uses the same seeds for both, so the pair of runs sharing a seed also shares its initial population, and the difference between them is a paired difference rather than a difference of two unrelated samples. The pairing is what allows the paired Wilcoxon signed-rank test on 5 or 20 pairs, and it is also why the sample sizes are small: one run of about 45 seconds on one core is the unit, so 20 pairs on the main terrain already means roughly 15 minutes per method.

All the numbers in this section come from `experiments/results.json` (one record per run, with the configuration it ran under) and from `experiments/summary.md` and `experiments/sensitivity.md`, which the analysis scripts generate from that file. Wall times were measured on one shared core and are indicative only, since they depend on what else the machine was doing.

### 4.2 Headline results

*Table 2. Headline results: mean and standard deviation over seeds, per algorithm and terrain.*

| terrain | algorithm | runs | fitness | coverage % | sensors | generations | seconds/run | feasible |
|---|---|---|---|---|---|---|---|---|
| A | GA | 20 | 17,689 +/- 43 | 99.71 +/- 0.25 | 67.2 +/- 2.8 | 1,428 +/- 0 | 24.9 | 0/20 |
| A | GA-tuned | 20 | 17,747 +/- 2 | 100.00 +/- 0.00 | 60.1 +/- 1.8 | 19,995 +/- 0 | 38.0 | 17/20 |
| A | GA-steady | 20 | 17,742 +/- 6 | 99.99 +/- 0.02 | 63.5 +/- 2.2 | 19,986 +/- 0 | 27.1 | 12/20 |
| A | MA | 20 | 17,740 +/- 2 | 100.00 +/- 0.00 | 67.7 +/- 1.9 | 651 +/- 12 | 44.3 | 20/20 |
| A | MA-tuned | 20 | 17,747 +/- 1 | 100.00 +/- 0.00 | 60.7 +/- 1.4 | 9,724 +/- 207 | 27.3 | 20/20 |
| A | GA-rand | 8 | 17,656 +/- 64 | 99.52 +/- 0.35 | 66.9 +/- 1.7 | 1,428 +/- 0 | 38.2 | 0/8 |
| A | MA-rand | 6 | 17,740 +/- 3 | 100.00 +/- 0.00 | 68.0 +/- 3.0 | 658 +/- 13 | 45.7 | 6/6 |
| A | MA-unguided | 6 | 17,724 +/- 6 | 99.92 +/- 0.04 | 70.0 +/- 3.3 | 632 +/- 15 | 42.9 | 0/6 |
| A | RS | 6 | 17,723 +/- 5 | 99.97 +/- 0.03 | 79.7 +/- 0.8 | 40,000 +/- 0 | 75.5 | 1/6 |
| A | greedy | 1 | 17,745 +/- 0 | 100.00 +/- 0.00 | 63.0 +/- 0.0 | n/a | 2.2 | 1/1 |
| A | greedy-pruned | 1 | 17,747 +/- 0 | 100.00 +/- 0.00 | 61.0 +/- 0.0 | n/a | 2.2 | 1/1 |
| B | GA | 5 | 17,104 +/- 754 | 95.91 +/- 4.22 | 63.2 +/- 2.7 | 1,428 +/- 0 | 39.2 | 0/5 |
| B | GA-tuned | 5 | 17,810 +/- 49 | 99.86 +/- 0.27 | 65.0 +/- 2.2 | 19,995 +/- 0 | 37.4 | 2/5 |
| B | MA | 5 | 17,824 +/- 2 | 100.00 +/- 0.00 | 75.6 +/- 2.2 | 595 +/- 13 | 40.9 | 5/5 |
| B | MA-tuned | 5 | 17,835 +/- 3 | 100.00 +/- 0.00 | 65.4 +/- 2.7 | 8,968 +/- 236 | 54.6 | 5/5 |
| B | greedy | 1 | 17,828 +/- 0 | 100.00 +/- 0.00 | 72.0 +/- 0.0 | n/a | 2.6 | 1/1 |
| B | greedy-pruned | 1 | 17,831 +/- 0 | 100.00 +/- 0.00 | 69.0 +/- 0.0 | n/a | 2.7 | 1/1 |
| C | GA | 5 | 17,998 +/- 59 | 99.30 +/- 0.33 | 66.4 +/- 2.1 | 1,428 +/- 0 | 41.1 | 0/5 |
| C | GA-tuned | 5 | 18,123 +/- 11 | 99.97 +/- 0.06 | 63.0 +/- 2.5 | 19,995 +/- 0 | 37.9 | 3/5 |
| C | MA | 5 | 18,118 +/- 1 | 100.00 +/- 0.00 | 74.2 +/- 1.3 | 651 +/- 9 | 49.6 | 5/5 |
| C | MA-tuned | 5 | 18,128 +/- 3 | 100.00 +/- 0.00 | 63.8 +/- 2.7 | 9,899 +/- 237 | 64.7 | 5/5 |
| C | greedy | 1 | 18,128 +/- 0 | 100.00 +/- 0.00 | 64.0 +/- 0.0 | n/a | 2.3 | 1/1 |
| C | greedy-pruned | 1 | 18,130 +/- 0 | 100.00 +/- 0.00 | 62.0 +/- 0.0 | n/a | 2.4 | 1/1 |

Table 2 reports means with standard deviations over the seeds, ddof = 1. The p-values in Table 3 are from SciPy's paired Wilcoxon test, which uses the normal approximation when there are ties; for 20 pairs that all move the same way the exact two-sided value would be about 1.9e-06, so the reported 8.8e-05 is the more conservative of the two. Fitness is the objective value described in section 3.3, coverage is the fraction of free cells covered by base-connected sensors, sensors is the number of active sensors in the returned deployment, and feasible means 100 percent coverage with every active sensor connected. The random search evaluates one independent individual per evaluation, so its generations column is the number of individuals tried; the greedy placements have no generations because they do not evolve anything. The GA-steady row is steady-state survivors alone, with everything else at the default; the GA-tuned rows are that plus a population of 12 and a tournament of 5, one configuration chosen from the sweep in section 4.5, run at the full budget on the same seeds. That choice was made on terrain A with the first five of those seeds, so the A row is in-sample at both terrain and seed level; B and C are the check on whether it carries, and section 4.3 reports both. The MA-tuned rows apply the same three settings to the memetic algorithm, with its own two local-search settings unchanged, at the full budget: twenty seeds on terrain A and the five seeds of the main comparison on B and C.

### 4.3 Paired comparisons

Table 3 reports the paired difference for each comparison, with a 95 percent bootstrap confidence interval, the paired Wilcoxon signed-rank test and Cliff's delta. Fitness and coverage rows are the values in `experiments/summary.md`; the sensor rows were computed here from `results.json` with the same paired procedure, because the analysis script compares only fitness and coverage.

*Table 3. Paired comparisons: mean difference per seed, 95 percent bootstrap confidence interval, paired test and Cliff's delta.*

| terrain | comparison | metric | mean difference | 95% bootstrap CI | test | raw p | Cliff's delta |
|---|---|---|---|---|---|---|---|
| A | MA vs GA | fitness | +51.00 | [+34.45, +72.00] | Wilcoxon paired (n=20) | 8.8e-05 | +1.00 |
| A | MA vs GA | coverage (points) | +0.29 | [+0.20, +0.41] | Wilcoxon paired (n=20) | 8.8e-05 | +1.00 |
| A | MA vs GA | sensors | +0.40 | [-1.05, +1.75] | Wilcoxon paired (n=20) | 0.52 | +0.12 |
| B | MA vs GA | fitness | +720.60 | [+284.20, +1409.00] | Wilcoxon paired (n=5) | 0.062 | +1.00 |
| B | MA vs GA | coverage (points) | +4.09 | [+1.66, +7.94] | Wilcoxon paired (n=5) | 0.062 | +1.00 |
| B | MA vs GA | sensors | +12.40 | [+10.00, +15.40] | Wilcoxon paired (n=5) | 0.062 | +1.00 |
| C | MA vs GA | fitness | +119.80 | [+74.40, +163.20] | Wilcoxon paired (n=5) | 0.062 | +1.00 |
| C | MA vs GA | coverage (points) | +0.70 | [+0.45, +0.95] | Wilcoxon paired (n=5) | 0.062 | +1.00 |
| C | MA vs GA | sensors | +7.80 | [+6.00, +9.80] | Wilcoxon paired (n=5) | 0.062 | +1.00 |
| A | GA-tuned vs GA | fitness | +57.90 | [+41.40, +78.75] | Wilcoxon paired (n=20) | 8.84e-05 | +1.00 |
| A | GA-tuned vs GA | sensors | -7.10 | [-8.40, -5.85] | Wilcoxon paired (n=20) | 8.6e-05 | -0.99 |
| A | GA-tuned vs MA | fitness | +6.90 | [+5.55, +8.35] | Wilcoxon paired (n=20) | 9.83e-05 | +0.98 |
| A | GA-tuned vs MA | sensors | -7.50 | [-8.80, -6.35] | Wilcoxon paired (n=20) | 8.38e-05 | -1.00 |
| A | MA-tuned vs MA | fitness | +6.95 | [+6.10, +7.80] | Wilcoxon paired (n=20) | 8.35e-05 | +1.00 |
| A | MA-tuned vs MA | sensors | -6.95 | [-7.80, -6.10] | Wilcoxon paired (n=20) | 8.35e-05 | -1.00 |
| A | MA-tuned vs GA-tuned | fitness | +0.05 | [-1.15, +1.40] | Wilcoxon paired (n=20) | 0.68 | -0.01 |
| A | MA-tuned vs GA-tuned | sensors | +0.55 | [-0.45, +1.55] | Wilcoxon paired (n=20) | 0.28 | +0.18 |
| A | GA vs random search | fitness | -33.32 | [-53.68, -17.13] | Mann-Whitney U (20 vs 6) | 0.0088 | -0.72 |
| A | GA vs random search | coverage (points) | -0.26 | [-0.37, -0.16] | Mann-Whitney U (20 vs 6) | 0.00052 | -0.96 |
| A | GA vs random search | sensors | -12.42 | n/a (unpaired) | Mann-Whitney U (20 vs 6) | 0.00026 | -1.00 |

The GA-tuned rows are the tuned configuration of section 4.5 against the other methods on the same 20 seeds, and the MA-tuned rows are the same three settings applied to the memetic algorithm, so rows 16 and 17, the tuned MA against the tuned GA, are the like-for-like comparison between two tuned methods; the p-values in this table are raw and the Holm correction is discussed below. A positive mean difference means the first method is higher. The GA versus random search comparison cannot be paired, because random search does not use the seed list of the evolutionary runs, so it is an unpaired Mann-Whitney U and has no paired confidence interval.

The MA beats the GA on fitness and coverage everywhere. On terrain A the difference is +51 fitness points and +0.29 coverage points, with a 95 percent interval that excludes zero and p = 8.8e-05 over 20 pairs, which is the strongest result in the study. On B and C the direction is the same and every one of the five pairs goes the same way (Cliff's delta +1.00), but with five pairs the smallest p the test can produce is 0.0625, so these two terrains cannot reach 0.05 whatever the data say; they are direction checks, not evidence of a sizeable effect.

Four results in this section argue against the comfortable version of the story, and they belong here rather than in a footnote.

**Greedy plus pruning beats the MA on B and C, and uses fewer sensors than it everywhere.** On terrain B the pruned greedy placement scores 17,831 against the MA's 17,824 and uses 69 sensors against 75.6. On terrain C it scores 18,130 against 18,118 and uses 62 against 74.2. On terrain A the MA scores 17,740 against 17,747, so the pruned greedy placement is ahead there as well, by 7 points, and it uses 61 sensors against 67.7. The comparison cannot be tested, because the greedy placement is a single deterministic value rather than a distribution, so it is descriptive. The tuned GA is the one method that keeps up with it, on 60.1 sensors on A against 61, and 65.0 and 63.0 on B and C against 69 and 62.

**The plain GA is worse than random search on terrain A.** The GA scores 17,689 against 17,723 for random search, with coverage 99.71 against 99.97 percent, and the difference is large in both. The test is a Mann-Whitney U over 20 GA runs against 6 random-search runs, unpaired because random search was not run on the same seeds: p = 0.0088 for fitness and p = 0.00052 for coverage. After the Holm correction used throughout Table 3 the coverage difference survives, at 0.0057, while the fitness difference rises to 0.088 and is no longer significant at 0.05. So the fitness gap is a directional result, reported with both values and read as such. It is not a small gap: the GA is 33 fitness points below a method with no memory and no operators, and random search uses 79.7 sensors against the GA's 67.2. The tuned GA clears that bar on the one terrain where random search ran, 17,747 against 17,723 on A.

**A tuned GA closes the gap against the default configuration, and then some.** The sweep in section 4.5 has seven GA arms that beat the baseline at the reduced budget. The configuration used here combines three of those seven: steady-state survivors (+421), a population of 12 (+341) and a tournament of 5 (+252). Elitism of 5 (+271) was left out because steady-state replacement already changes the survivor mechanism and the elite count only exists to protect a generational population, and because two elites is the value the main comparison uses. That is a judgement, not a test: no interaction between the arms was run, and section 4.3 reports the steady-state arm alone so the size of each part is visible. The sweep's five seeds are the first five of the twenty used here, so the overlap is at seed level as well as terrain level.

At the full 40,000 evaluations on those 20 seeds the configuration gives 17,747 +/- 2 with 60.1 +/- 1.8 sensors and 17 of 20 runs feasible. Against the untuned GA that is 57.9 fitness points more and 7.1 fewer sensors, with all 20 pairs in the same direction (Wilcoxon p = 8.8e-05). Against the default MA it is 6.9 fitness points more (p = 9.8e-05, 19 of 20 pairs) and 7.5 fewer sensors (p = 8.4e-05). Those p-values are raw, and the largest of the four, 9.83e-05, is larger than the two smallest in the table, 8.35e-05 for the tuned MA against the MA, which is the same comparison read from the other side. Over the twenty rows of that table the Holm correction leaves them significant several times over, at 0.0017 for the largest.

On terrains B and C, with the seeds of the main comparison, the same configuration gives 17,810 +/- 49 against the default MA's 17,824 on B, and 18,123 +/- 11 against 18,118 on C, with 10.6 and 11.2 fewer sensors and all five pairs in the same direction each time (p = 0.0625, the floor for five pairs). Those two sensor gaps are against the default MA. The tuned MA was run on the same five seeds of both terrains, so the tuned comparison is symmetric there as well: 17,835 +/- 3 with 65.4 +/- 2.7 sensors and 8,968 generations on B, and 18,128 +/- 3 with 63.8 +/- 2.7 and 9,899 on C, feasible in 5 of 5 runs on each. Against the tuned GA that is +24.8 fitness points and +0.4 sensors on B and +4.8 and +0.8 on C, with the five pairs split in direction on both terrains, so the two tuned configurations are within noise of each other on B and C as they are on A, and the tuned MA is feasible in 10 of 10 runs there against the tuned GA's 5 of 10. B and C share the base corner, the ranges and the obstacle family with A, and five seeds cannot separate two methods this close, so this is a check of direction rather than a confirmation out of sample. What it supports is that the configuration is not a terrain-A artefact, that tuning the GA reverses the ranking against the default MA on terrain A only, and that the MA stays ahead on reliability wherever it is measured.

The reliability difference is 17 of 20, 2 of 5 and 3 of 5 for the tuned GA against 20 of 20, 5 of 5 and 5 of 5 for the default MA and 20 of 20, 5 of 5 and 5 of 5 for the tuned MA. No single terrain separates those rates at these sample sizes; pooled it is 22 of 30 against 30 of 30, which a one-sided Fisher exact test puts at p = 0.0023. The terrain A third of that pool is in-sample for the tuned GA, so the pooled figure is a description of this study's runs rather than an out-of-sample estimate. The MA is therefore the more reliable method, though 30 of 30 is not a guarantee: its one-sided 95 percent lower bound is about 90 percent.

**The same three settings are worth 6.95 fitness points and 6.95 sensors to the MA.** Running the memetic algorithm with steady-state survivors, a population of 12 and a tournament of 5, with its own local-search settings unchanged, gives 17,747 +/- 1 with 60.7 +/- 1.4 sensors and 20 of 20 runs feasible, in 9,724 +/- 207 generations and 27.3 seconds per run against the default MA's 651 generations and 44.3 seconds. Against the default MA that is 6.95 fitness points more and 6.95 fewer sensors, every one of the twenty pairs moving the same way in both (Wilcoxon p = 8.4e-05, Cliff's delta +1.00 and -1.00). Those are the same sensor gains the GA makes, 7.1, but not the same fitness gains: the GA takes 57.9 fitness points from the same three settings and the MA takes 6.95, because the GA starts from 0 of 20 feasible runs and the MA starts from 20 of 20. The settings are worth as much to the MA in sensors and much less to it in fitness.

With the MA carrying the GA's three settings, the comparison on terrain A is between two configurations built from the same sweep, and it is a tie on the two numbers this study has been reporting. The three settings were selected from the GA's sweep, so this is the MA with the GA's settings rather than an MA tuned in its own right, and if the selection favours either method it favours the GA. The tuned MA is 0.05 fitness points above the tuned GA, with a 95 percent interval of -1.15 to +1.40 and p = 0.68, and 0.55 sensors above it, interval -0.45 to +1.55 and p = 0.28; neither difference is distinguishable from zero. What separates them is reliability and wall time. The tuned MA is feasible in 20 of 20 runs against the tuned GA's 17 of 20, which twenty seeds cannot resolve (one-sided Fisher exact p = 0.12), and it takes 27.3 seconds against 38.0, which is indicative rather than explained: both spend the same 40,000 evaluations, and the steady-state GA arm runs the same 19,986 cycles in 27.1 seconds where the tuned GA takes 38.0, so the spread between two arms doing identical work is as large as the gap between the methods (section 4.5). Against the untuned GA the tuned MA is 57.9 fitness points ahead with 6.6 fewer sensors, and the GA-tuning results in the rest of this section are against the default MA. Like the tuned GA, the tuned MA is in-sample for terrain A, since the three settings came from the sweep on that terrain.

**Which of the three settings does the work.** Running steady-state survivors alone, with the population at 30 and the tournament at 3, gives 17,742 +/- 6 with 63.5 +/- 2.2 sensors and 12 of 20 runs feasible. That is 53 of the 58 fitness points and all of the gain in feasibility, with the operators and the selection pressure untouched; adding the population of 12 and the tournament of 5 takes it to 17,747 +/- 2, 60.1 +/- 1.8 and 17 of 20, so those two are worth 5 fitness points, 3.4 sensors and five feasible runs between them. The survivor rule is what moves the GA, and the rest is a smaller refinement of it.

**The MA's extra sensors are not the price of coverage.** On terrain A the two methods use statistically the same number of sensors (+0.40, interval spanning zero, p = 0.52), and on B and C the MA uses 12.4 and 7.8 more than the GA. That is not what reaching full coverage costs, because greedy-pruned reaches it with 61 sensors and the tuned GA with 60.1, both below the MA's 67.7. The repairs add a sensor at a hole or nudge one towards a target and never switch one off, which section 3.6 gives as part of why the MA finishes with more sensors than a pruned greedy placement; the missing removal move is an inference from the code rather than a measurement, and the report does not run an MA with a final pruning pass.

### 4.4 Convergence

Figures 9, 10 and 11 plot the best fitness so far against the generation index, one figure per terrain and three panels in each: the GA plotted alone, the MA plotted alone, and the two together for comparison with a zoom on the first 150 generations. The GA and the MA each get their own axes and their own generation axis, because they do not finish at the same generation: the MA runs 651 generations where the GA runs 1,428, so a shared axis would hide most of the MA's curve. Each curve is the mean over 5 runs with a band of one standard deviation.

The curves can be summarised by the generation at which each mean curve first comes within 1 percent of its own final value: 42 for the MA on terrain A, 62 on C and 159 on B, against 404 for the GA on A, 558 on C and 898 on B. That threshold is coarse and should be read as a measure of when a curve stops moving rather than of when it becomes competitive, because 1 percent of about 17,700 is 177 points and the whole MA-against-GA gap is 51. Read that way, the MA's curve flattens 9.6 times sooner than the GA's on A, 5.6 times on B and 9.0 times on C. Generations flatter the MA, because one of its generations costs more evaluations: for the same 40,000 evaluations the MA runs only 651, 595 and 651 generations on A, B and C, against 1,428 for the GA on all three. Measured in evaluations the MA's curve still flattens earlier, but by a factor of two to four rather than five to ten: converting a generation index to evaluations with each method's own average (61 evaluations per generation for the MA, 28 for the GA) puts the MA's plateau at roughly 2,600, 3,800 and 10,700 evaluations on A, C and B, against 11,300, 15,600 and 25,100 for the GA. Those converted figures are approximate, because a generation's cost varies within a run.

Where the MA's extra evaluations go is visible from the same records. A generation of 28 offspring costs 28 evaluations; the MA's 651 generations on terrain A account for about 18,200 evaluations, so about 21,800 evaluations, 54 percent of its budget, went to scored local-search repair candidates, accepted or not. On terrain B the share is 58 percent, because the corridors leave more holes to repair. The GA spends none of its budget that way, since its local-search hook does nothing. That is what the memetic phase costs: more than half of the evaluation budget goes on directed repairs rather than on random children. It is not the only way to reach feasibility: steady-state survivors alone reach it in 12 of 20 runs with no local search and with the operators unchanged (section 4.3), which is consistent with the rule turning 40,000 evaluations into 19,986 selection-and-replacement cycles instead of 1,428 generations.

The GA's curves also explain the result in section 4.3. Its mean curve is still rising slowly at generation 1,428, which means it is budget-limited rather than converged, and it is exactly in that regime that a sensor-rich random layout can stay ahead of it.

### 4.5 Parameter sensitivity

The sensitivity study varies one factor at a time around the configuration in `wsn/config.py` on terrain A, with 5 seeds per arm and a reduced budget of 6,000 evaluations per run so that the whole study fits in a few hours. Every arm is compared with a baseline arm at the same reduced budget, which is why the baseline numbers differ from the full-budget table in section 4.2 (the baseline MA scores 17,734 at 6,000 evaluations and 17,740 at 40,000, and uses 73.2 sensors against 67.7). Thirteen arms were run for each method, each compared against a baseline arm at the same reduced budget, covering the tournament size (2 and 5), the crossover rate (0.5 and 1.0), the two mutation rates (0.05 and 0.30 for the jitter, 0.01 and 0.08 for the toggle), the population size (12 and 60), elitism (0 and 5) and steady-state survivors.

**What moved, for the GA.** Three factors dominate. Removing elitism is the worst change in the whole study, from 17,202 down to 15,766, a loss of 1,436 fitness points, which is the empirical justification for keeping two elites. Raising the add/remove rate to 0.08 costs 1,414, because the population then churns its sensor set faster than selection can exploit. A tournament of 2 costs 732, so the mild pressure of 3 is doing real work. On the other side, a tournament of 5 gains 252, steady-state survivors gain 421, a smaller population of 12 gains 341, and the lower mutation rates gain about 200 each. The crossover rate barely matters at all (0.5 gains 131, 1.0 loses 59), which is consistent with the competing-conventions discussion in section 3.2: if index-wise crossover is close to noise, its rate has little effect either way. Figure 12 draws every GA arm against the baseline arm.

**What moved, for the MA.** The MA is far steadier. Eight of its thirteen arms stay within 5 fitness points of the baseline, because the local search repairs whatever the operators produce, and the largest loss in the whole MA study is 402 points against the GA's 1,436. Five changes hurt: the toggle rate at 0.08 (-402), removing elitism (-360), a population of 60 (-183), a tournament of 2 (-139) and the jitter at 0.30 (-30), and every one of them leaves the method infeasible in all five runs. The interesting movements are in the sensors column rather than in fitness: lowering the jitter rate to 0.05 drops the sensor count from 73.2 to 68.8 with no loss in fitness, and raising it to 0.30 pushes the count to 78.6 and out of feasibility. For the MA, the mutation rate is a sensor-count dial more than a coverage dial. Figure 13 draws every MA arm the same way.

**The sixth factor, the local search.** The sweep contains no local-search arm, because removing or retuning the local search is not a one-factor change: the search it feeds is what the repairs act on. It is measured by the unguided ablation in Table 2, which is the closest the study comes to an arm on this axis. That ablation does not remove the local search; it aims the coverage repair at a random free cell instead of an uncovered one, and the connectivity repair stays guided. The true removal is the plain GA, which has no local search at all. The unguided MA scores 17,724 +/- 6 with 99.92 +/- 0.04 percent coverage, 70.0 +/- 3.3 sensors and 0 of 6 feasible, so removing the guidance costs 16 fitness points and all of the feasibility. The local search's own two settings are measured separately, as the grid of Table 4.

**What this means.** Two conclusions are worth carrying into the discussion. First, elitism and a moderate add/remove rate are load-bearing for both methods, and the GA is much more sensitive to its operator settings than the MA: the same changes move the GA by up to 1,436 points and the MA by up to 402. The measured version of that argument is the one in section 4.3: the GA gains 58 fitness points and 17 feasible runs from tuning, the MA gains 7 points and no feasible runs. Second, no single-factor arm changes the ordering of the two methods or makes the GA feasible; the combined configuration does both, and that is measured separately in section 4.3.

*Table 4. The memetic algorithm's own two settings: `LS_EVERY` against `LS_ROUNDS`, terrain A, 5 seeds per arm, 6,000 evaluations per run.*

| `LS_EVERY` | `LS_ROUNDS` | fitness | coverage % | sensors | feasible | generations | vs baseline |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 17,700 +/- 28 | 99.81 | 74.0 +/- 1.6 | 0/5 | 79 | -34 |
| 1 | 8 | 17,730 +/- 1 | 100.00 | 78.2 +/- 1.5 | 5/5 | 30 | -5 |
| 1 | 16 | 17,726 +/- 9 | 99.98 | 78.2 +/- 1.5 | 4/5 | 16 | -8 |
| 5 | 2 | 17,589 +/- 33 | 99.16 | 69.2 +/- 3.3 | 0/5 | 155 | -145 |
| 5 | 8 | 17,734 +/- 2 | 100.00 | 73.2 +/- 1.9 | 4/5 | 96 | +0 |
| 5 | 16 | 17,733 +/- 3 | 100.00 | 75.4 +/- 3.0 | 5/5 | 64 | -2 |
| 20 | 2 | 17,441 +/- 105 | 98.32 | 68.6 +/- 3.1 | 0/5 | 190 | -294 |
| 20 | 8 | 17,726 +/- 7 | 99.97 | 76.4 +/- 2.3 | 3/5 | 150 | -8 |
| 20 | 16 | 17,734 +/- 3 | 100.00 | 74.4 +/- 3.0 | 5/5 | 124 | -1 |

**The local search's own two settings.** The grid settles the axis the one-factor sweep could not cover, and the two settings are not equally important. `LS_ROUNDS` decides most of it: two attempts per call never reaches feasibility and costs 34, 145 or 294 fitness points depending on the interval. Eight and 16 rounds sit one to eight points below the baseline, which on arms with a standard deviation of 1 or 2 is a few standard errors rather than noise, but an order of magnitude smaller than the cost of two rounds. At eight rounds or more the fitness differences track the sensor counts: the interval moves the count from 73.2 to 78.2 at eight rounds and from 74.4 to 78.2 at sixteen, so these settings change what the search pays in sensors more than what it scores. Feasibility runs from 3 of 5 to 5 of 5 across the arms with eight rounds or more, and five seeds cannot separate those rates. No arm beats the baseline on fitness. The arm at (5, 8) reproduces the baseline exactly, which is the check that the grid is wired to the same configuration.

The practical reading is that the repair budget per call matters more than the interval, and that 5 is a convenience rather than a tuned value. The grid ran at 6,000 evaluations, so its conclusions are about short-budget behaviour and are not extrapolated to 40,000 here.

**What the methods cost in wall time.** Figure 14 puts the wall times of the default GA, the default MA, the tuned GA and the two greedy placements side by side; the steady-state arm and the tuned MA, whose times are quoted in the text, are not drawn, so the figure covers six of the eight stochastic arms. Per run the memetic algorithm costs 1.8 times the GA on terrain A, 44.3 seconds against 24.9, and 1.04 and 1.21 times on B and C; the tuned GA takes 38.0 seconds on A and 37.4 and 37.9 on B and C, which makes it the fastest of the three searches there, and both greedy placements finish in about two and a half seconds. The shared evaluation budget is therefore not a shared time budget: the local search spends evaluations that the GA spends on random children, and each costs about the same wall time within a run, so the MA buys its feasibility with roughly 1.8 times the compute on terrain A and parity on the other two. The 24.9 seconds for the default GA is the lowest of the GA-family times and sits well below the 38.2 and 38.0 seconds of the random-init GA and the tuned GA on the same budget; the runs were made in different sessions on a shared machine, so part of that gap is probably machine load, and the 1.8 figure is an upper estimate of the cost ratio.

All the p-values in this study are at best 0.0625, the floor for 5 pairs, so none of the individual arm comparisons is significant after correction; the arms are read as directional indications of which factors matter, and the largest effects (elitism 0, toggle 0.08, tournament 2) are large enough in fitness terms to be credible without a test.

### 4.6 Feasibility

The feasibility rate is the fraction of runs that ended with 100 percent coverage and every active sensor connected; Table 5 gives it.

*Table 5. Feasibility rate: runs ending with 100 percent coverage and every active sensor connected.*

| terrain | GA | GA-tuned | MA | MA-tuned | random search | greedy | greedy + pruning | MA, unguided |
|---|---|---|---|---|---|---|---|---|
| A | 0/20 | 17/20 | 20/20 | 20/20 | 1/6 | 1/1 | 1/1 | 0/6 |
| B | 0/5 | 2/5 | 5/5 | 5/5 | not run | 1/1 | 1/1 | not run |
| C | 0/5 | 3/5 | 5/5 | 5/5 | not run | 1/1 | 1/1 | not run |

The steady-state arm of section 4.3 is feasible in 12 of 20 runs on terrain A, against 0 of 20 for the default GA and 17 of 20 for the tuned GA. The MA with random initialisation is feasible in 6 of 6 runs on terrain A, and the GA with random initialisation in 0 of 8. The GA's failure is not marginal: on terrain A it leaves 26 free cells uncovered on average, and the one-sided 95 percent upper bound on its feasibility rate is 13.9 percent, so the true rate is unlikely to be much above zero.

The GA's failure is a search failure. The last 26 cells are not out of reach under these weights: each sensor costs 1 point and each newly covered cell earns 2, so a sensor that closes one new cell and can reach the base station pays for itself, and greedy followed by pruning reaches 100 percent coverage with 61 sensors and a fitness of 17,747, above the GA's 17,689 and the MA's 17,740. Full coverage is reachable and scores better, so a search that ends at 99.7 percent has not been priced out of it; it has not found it. What the default GA lacks, on this reading, is replacement cycles: 40,000 evaluations buy only 1,428 generations of 30 individuals, where steady-state replacement buys 19,986 rounds of selection and replacement. That arm reaches 100 percent coverage in 12 of 20 runs with the same operators, population and selection pressure (section 4.3), and the MA reaches it with directed repairs instead (section 5.3).

### 4.7 Threats to validity

Six things limit what the numbers in this section can support, and section 5.6 lists each with the fix it would need. The terrains come from one hand-written generator of axis-aligned rectangles, all 100 x 100 with the base station at (5, 5), so they are three case studies rather than a sample of deployment sites. The paired samples are 20 seeds on terrain A and 5 on B and C, and with five pairs the smallest attainable p-value is 0.0625, so those two terrains can only show direction. The greedy baselines are deterministic, so their comparison with the MA is descriptive rather than a test. The sensor pool of 80 nearly binds on terrain B, where the MA averages 75.6. The sensitivity study ran at 6,000 evaluations rather than 40,000, so it describes short-budget behaviour. The default hyperparameters were set by hand and examined, and the two tuned configurations in the report, the GA's and the MA's, are both selections from that sweep on terrain A, in-sample at both terrain and seed level; section 4.3 states what that costs the claim. No claim of optimality is made for the 100 x 100 terrains anywhere in this report.

---

## 5. Analysis, Discussion and Future Work

### 5.1 What the results mean for the project's question

The project asked whether a genetic algorithm and a memetic algorithm can decide where to put sensors so that an area is completely covered and every sensor can reach the base station, and the answer is yes. The memetic algorithm returned a feasible deployment in every run on all three terrains (Table 5). The genetic algorithm as configured in section 3.4 returned none. Section 4.3 shows that the second statement is about the configuration rather than about genetic algorithms: the same code, tuned to three settings the sensitivity study pointed at, is feasible in 17 of 20 runs on terrain A, 2 of 5 on B and 3 of 5 on C, scores 6.9 fitness points above the default MA with 7.5 fewer sensors on terrain A, is within noise of it on fitness on B and C with 10.6 and 11.2 fewer sensors there, and is feasible less often. Both configurations are in-sample for terrain A, since the settings came from a sweep on that terrain. The same three changes were also run on the MA, and they are worth 6.95 fitness points and 6.95 sensors to it: 17,747 +/- 1 with 60.7 +/- 1.4 sensors and 20 of 20 runs feasible, better than the default MA on both counts with all twenty pairs moving the same way (section 4.3). They are worth as much to the MA in sensors and much less in fitness, since the GA starts from 0 of 20 feasible runs and the MA from 20 of 20. With the MA carrying the GA's three settings, the differences between them on terrain A are 0.05 fitness points and 0.55 sensors, both with intervals spanning zero; what remains is that the tuned MA is feasible in 20 of 20 runs against the tuned GA's 17 of 20 and runs in 27.3 seconds against 38.0, and that the three settings came from the GA's sweep, so the tie is at worst for the MA. The comparison is therefore between two configurations built from the same sweep, and the configuration matters to both.

The headline is therefore a comparison of two methods as configured, and the configuration matters more than the family. Two further results cut against the comfortable version of it: no search method beats greedy set cover followed by pruning on sensor count on terrain C, and the default GA is worse than random search on terrain A. Section 5.2 and section 5.3 take those in turn.

### 5.2 The greedy result

Greedy set cover followed by redundancy pruning beat the default memetic algorithm on all three terrains, on fitness and on sensor count, and ran in about two and a half seconds against 40 to 50 (Table 2). The tuned MA of section 4.3 removes most of that gap: it matches the pruned greedy placement on terrain A, at 17,747 fitness and 60.7 sensors against 17,747 and 61, and on terrain B it is ahead of it, at 17,835 against 17,831 with 65.4 sensors against 69. On terrain C the pruned greedy placement is still ahead, at 18,130 against 18,128 and 62 sensors against 63.8. Those are means over five runs against one deterministic placement, so they are descriptive rather than tested. It no longer has the sensor count to itself: the tuned GA of section 4.3 averages 60.1 sensors on terrain A against its 61, and 65.0 and 63.0 on B and C against 69 and 62, though those are means over 20 runs on terrain A, 3 of which are infeasible, and over five runs each on B and C, 3 and 2 of which are, so 8 of 30 in all; and the tuned configuration is in-sample for terrain A.

The default memetic search is not paying for itself on this objective. Greedy is strong here because the problem, as posed, gives it every advantage: the instance is static and fully known before the search starts, there is a single scalar objective, coverage is a submodular quantity, so greedy set cover carries an O(ln n) approximation guarantee for the coverage part, and the connectivity requirement can be satisfied constructively by only ever placing a sensor that is reachable from the network already built. Under those conditions a deterministic construction followed by a pruning pass is very hard to beat, and a stochastic search that spends 40,000 evaluations to arrive at a slightly worse answer than a two-second construction is a bad trade on wall time as well as on sensor count. That is where the default MA sits; the tuned MA reaches the same fitness as the pruned greedy placement on terrain A with fewer sensors, at 27 seconds a run rather than two and a half.

The defence that is actually true is not that the memetic algorithm would win on a harder instance, because that has not been measured. It is that the framework was built for instances where the greedy heuristic's assumptions stop holding, and there are three specific ones. First, per-sensor heterogeneity: greedy assumes every sensor has the same range and the same cost, and the moment sensors differ in sensing range, in communication range or in price, the "most uncovered cells per sensor" rule stops being the right rule, while a fitness function with a per-sensor cost handles it without any change to the search. Second, connectivity as a hard constraint: greedy enforces it by construction, which works when the terrain lets you always step outward from the base, and stops working when obstacles cut the region into parts that can only be joined by relays placed for that purpose, which is the situation the memetic connectivity repair is written for. Third, dynamic redeployment: when sensors fail or the requirement changes, a search can restart from the previous deployment and improve it, whereas greedy rebuilds from nothing.

None of those three has been demonstrated in this report. They are reasons the framework is shaped the way it is, and turning any of them into evidence means running the comparison on an instance with heterogeneous sensors, or with a disconnected feasible region, or with a warm start. Until that is done, the correct statement is that on this objective, on these three terrains, greedy set cover followed by pruning is the cheapest method that is feasible every time, that the default memetic algorithm does not justify its cost on sensor count or wall time, and that the tuned one draws level with it on terrain A and beats it on B while still costing about ten times the wall time; the case for the search rests on generality that is argued rather than shown.

### 5.3 The genetic algorithm below random search

On terrain A the plain genetic algorithm finished below random search on fitness and on coverage, and only the coverage difference survives the Holm correction (section 4.3). A method with selection, crossover and mutation finishing below a method that throws away every candidate after scoring it needs an explanation, and the numbers point at one: inside a fixed evaluation budget the default GA takes far fewer independent draws than random search does.

The arithmetic is in the generation counts. A generation of 28 offspring costs 28 evaluations, so 40,000 evaluations buy 1,428 generations of a population of 30, and every one of the 40,000 candidates scored is a descendant of those 30. Random search scores 40,000 unrelated layouts, and on a 100 x 100 grid with a sensing range of 10 about eighty evenly spread sensors cover almost everything, so its sensor-rich draws are strong with no search at all. The default GA starts from 45 sensors and spends its budget trading sensors for coverage and back again.

The steady-state arm is the closest control available, and it is consistent with that reading without isolating it, because the rule changes the cycle count and the replace-worst pressure together. Changing only the survivor rule turns the same 40,000 evaluations into 19,986 rounds of selection and replacement, each a fresh pair of parents and two children, and the method moves from 17,689 with 0 of 20 feasible to 17,742 +/- 6 with 12 of 20, above random search's 17,723. Adding a population of 12 and a tournament of 5 on top takes it to 17,747 with 17 of 20 (section 4.3). The GA was never short of operators; it was short of decisions per evaluation, and the survivor rule is what buys them. The MA takes the other route: it keeps 651 generations and spends more than half its budget on directed repairs (section 4.4), and it is feasible in 20 of 20. Two different remedies work; the default configuration has neither, which is why it is the weakest of the three.

That reading also explains the two sensitivity arms that look like contradictions. Removing elitism costs 1,436 points, so elitism is not what freezes the search; and a smaller population of 12 gains 341, which is the opposite of what a diversity-loss story would predict, because a smaller population buys more generations per evaluation, and that arm was generational, so the gain is not a steady-state effect. Nothing here measures the diversity of the population over time, so the report does not claim the GA converges onto a dense cluster; what it claims is that 1,428 generations of 30 individuals is a narrow search for 40,000 evaluations, and that both ways of widening it are measured.

### 5.4 What the memetic algorithm's sensor counts show

The default memetic algorithm uses statistically the same number of sensors as the genetic algorithm on terrain A and more on B and C (section 4.3), and it uses more than greedy followed by pruning on all three; tuned, it uses 60.7 on A, 65.4 on B and 63.8 on C. That is not the price of coverage. Greedy-pruned reaches 100 percent coverage with 61 sensors on terrain A, the tuned GA with 60.1 and the tuned MA with 60.7, all three below the default MA's 67.7, so full coverage is reachable at a lower sensor count by two other methods and by a tuned version of the same one.

Part of the difference is a property of the repair neighbourhood. The coverage repair either switches a spare sensor on at a hole or nudges an existing one towards it, and the connectivity repair nudges a sensor towards the base component; neither ever switches a sensor off (section 3.6). A method that can only add sensors on the way to feasibility keeps the ones it added, while a method with a removal move sheds them afterwards, and the pruning pass is exactly that move, which the report does not give to the MA. How much of the gap that accounts for is not measured: the tuned MA never gets a removal move either and still finishes at 60.7 sensors, so the neighbourhood is not the whole story, and section 4.3 calls the mechanism an inference from the code rather than a measurement.

Whether the MA's count is a defect depends on the weights, and that part is unchanged: with a covered cell worth 2 points and a sensor costing 1, a search that reaches full coverage with a few extra sensors is doing what it was asked. But the comparison in this section is not about the weights, because two other methods reach the same coverage with fewer sensors under the same objective.

The configuration changes how much of the difference belongs to the neighbourhood and how much to the tuning. The default MA's 67.7 sensors and 651 generations say that it reaches feasibility early and then has few decisions left to spend the rest of its budget on; the tuned MA, with a population of 12 and a tournament of 5, gets 9,724 generations out of the same 40,000 evaluations and finishes at 60.7 sensors, below greedy-pruned's 61 and statistically level with the tuned GA's 60.1 (0.55, p = 0.28). So the missing removal move is a real asymmetry in the code, since the repair operators only ever add a sensor or nudge one, but it is not worth seven sensors on its own: the number of selection-and-replacement cycles the search gets is worth about as much again, and with the configuration the sweep points at, the memetic algorithm does not pay a sensor-count price on terrain A at all.

### 5.5 Parameter sensitivity as design guidance

Read as design guidance rather than as a significance test, the sensitivity study of section 4.5 separates the knobs that matter from the ones that do not.

**Load-bearing, for both methods:** elitism and a moderate add/remove rate. They are the two largest effects in the study for the GA and the two largest for the MA. For the MA they also cost feasibility, from 4 of 5 runs to none; the default GA has no feasibility to lose. Anyone reusing this code should leave those two alone.

**Load-bearing for the GA, and visible for the MA:** the tournament size and the population size. Both move the GA by hundreds of points in one direction or the other. They are also the MA's third and fourth largest losses, at 183 and 139 points, so the distinction is one of size rather than of kind.

**Slack:** the crossover rate, for both methods, which is what the competing-conventions problem in section 3.2 predicts. If index-wise crossover is close to a random recombination of spatially organised parents, its rate has little effect either way, and the search is carried by mutation and, in the MA, by the local search.

**Measured by ablation rather than by retuning: the local search itself.** Removing its guidance costs 16 fitness points on terrain A over 6 seeds and takes the method from 20 of 20 feasible runs to 0 of 6, while adding 2.3 sensors, 70.0 against 67.7. That is the largest effect in the whole study on the thing the project actually asks for, a deployment that is complete and connected, and it is the one axis on which the memetic algorithm is ahead of every other stochastic method here: no other search is feasible in every run. Its own two settings are the subject of Table 4.

**Worth knowing:** for the MA the jitter rate acts as a sensor-count dial, from 68.8 sensors at 0.05 to 78.6 at 0.30, with the higher setting also leaving the method infeasible. For a user who cares more about sensor count than about the last fraction of a coverage point, that is the knob to turn.

Two practical conclusions. The MA is steadier across its parameter arms, with eight of thirteen arms inside 5 fitness points of the baseline against the GA's spread of up to 1,436, and the measured cost of tuning is 58 fitness points and 17 feasible runs for the GA against 7 fitness points and no feasible runs for the MA, which starts from 20 of 20; the two gain about seven sensors each. And no single-factor arm in the study reverses the ordering of the two methods or makes the GA feasible; the survivor rule alone does most of it (53 of the 58 fitness points, section 4.3), which is why section 4.3 reports the steady-state arm beside the tuned one. The same three do almost nothing for the MA in single-factor arms (+3, about 0 and about 0), but run together at the full budget they are worth 6.95 fitness points and 6.95 sensors to the MA as well (section 4.3). The guidance in this section is therefore about both methods rather than about the GA: the survivor rule and the two selection-pressure settings are the levers for either, and arms that look inert one at a time interact when they are combined, which is also why the steadiness of the single-factor arms says nothing about the combined configuration.

### 5.6 Limitations

**Three terrains from one hand-written generator.** All three instances are axis-aligned rectangles on a 100 x 100 grid, so the study covers one family of obstacle shapes. The fix is an instance generator that varies obstacle shape, size, count and orientation, and a set of, say, twenty generated instances with the same budget each.

**The base station sits in the same corner on every terrain.** That makes the base station's position a constant rather than a variable, and it favours methods that grow outward from a corner, which is exactly what the greedy construction does. The fix is to vary the base station's position, including interior positions, and to report the results by position.

**Five paired seeds on terrains B and C.** With five pairs the smallest attainable p-value is 0.0625, so neither terrain can produce a significant result whatever the data show. The fix is twenty pairs on each terrain, which at about 45 seconds a run is roughly fifteen minutes per method per terrain and is the cheapest of all the improvements listed here.

**The sensor pool nearly binds.** The pool is 80, random search averages 79.7 on terrain A, and the memetic algorithm averages 75.6 on B, about four slots short of the ceiling. Any conclusion about sensor counts on B in particular could be affected by that limit. The fix is a larger pool, or a per-terrain check that the best solution uses fewer sensors than the pool size by a comfortable margin.

**The parameters were set by hand, and the two tuned configurations are in-sample.** The default values were examined in the sensitivity study rather than tuned, and that study used a reduced budget of 6,000 evaluations rather than the 40,000 of the main experiments. The tuned GA of section 4.3 and the tuned MA beside it are both selections from that sweep made on terrain A with the first five of the twenty seeds they are then scored on, so their advantage there is in-sample at both terrain and seed level; B and C are the check, and they are five seeds each for both tuned configurations, which is a check of direction rather than a confirmation. The fix is to tune on one terrain and score on others with twenty seeds, and to repeat the sweep at the full budget.

**The objective is a weighted sum, not a hard constraint.** Coverage and connectivity are priced, not enforced, so an infeasible placement can outscore a feasible one: a feasible 80-sensor layout on terrain A scores 17,808 - 80 = 17,728, while a 60-sensor layout that leaves one cell uncovered scores 17,806 - 60 = 17,746 and wins. The report's "feasible" is a name for the 100 percent case rather than a filter. A hard constraint or a two-stage objective would state the requirement as the problem statement does, and neither was implemented. The fix is to add the constraint, or to sweep W_COV and W_DISC, which the sensitivity study did not do.

**The objective is static and has no energy model.** There is no battery, no lifetime, no sensing decay and no failure over time, so a deployment is judged once and never again. The fix is to add an energy or lifetime term, which turns the problem into a multi-objective one and is discussed in section 5.7.

**No comparison against a published WSN-specific method.** The six papers in section 1.5 define the problem and supply the architecture, but none of their methods was reimplemented, so the report cannot say whether this GA or this MA is better or worse than the published ones. That is the largest gap in the study, and the fix is the first item in section 5.7.

**Timing is indicative.** Wall times were measured on one shared core, so they compare methods on the same machine in the same session but are not a benchmark. The fix is either a fixed machine or, better, to report the evaluation count only, which is machine-independent and is already the currency of every comparison in this report.

### 5.7 Future work

Ordered by how much each item would strengthen the report, not by how interesting it is.

1. **Run the published methods on the same instances.** Reimplement the local search and the GA of [2] and the ILP-seeded GA of [1] on these three terrains with the same 40,000-evaluation budget. This is the single change that would turn section 1.6's gap statement from a claim into a comparison.
2. **Twenty pairs on terrains B and C.** Cheap, mechanical, and it removes the 0.0625 floor that currently limits two of the three terrains to directional statements.
3. **Seed the population with the greedy solution.** Paper [1] reports that a GA from random starts needs more sensors than an ILP solution and that seeding the population with that solution lets the GA beat it. The same experiment is available here for free, since the greedy placement is already implemented and deterministic: put it in the initial population of both methods and re-run. This is the most likely route to closing the sensor-count gap in section 5.2.
4. **A generator of instances and base station positions.** Twenty generated terrains with the base station in varied positions would turn three case studies into a sample and would test the claim that greedy's advantage depends on growing outward from a corner.
5. **A lexicographic or two-stage objective.** Coverage as a constraint and sensor count as the objective, instead of the weighted sum of section 3.3. This would settle the trade in section 5.4 deliberately rather than leaving it to the weights, and it is a small change to the fitness function.
6. **A multi-objective version.** Coverage, sensor count and an energy or lifetime term as separate objectives, with a Pareto front rather than a single weighted sum, following [4]. This is where the project would stop being a placement exercise and start being a deployment study.
7. **Heterogeneous sensors.** Per-sensor sensing range, communication range and cost. This is the case in section 5.2 where the greedy rule stops being the right rule and where the memetic framework should earn its cost, and it is the experiment that would test the argument rather than assert it.
8. **Warm start and dynamic redeployment.** Fail a fraction of the sensors or change the coverage requirement, then restart the search from the previous deployment and compare with a cold start. This is the third of the three arguments in section 5.2 and the only one that needs a new experiment rather than a new parameter.

---

## 6. Conclusion and References

### 6.1 Conclusion

This project built a small, complete optimiser for one hard placement problem and used it to compare two search methods. The problem is to place sensors on a 100 x 100 grid with rectangular obstacles so that every free cell is covered, every sensor that is switched on can reach the base station over multi-hop links, and as few sensors as possible are used. The program encodes a deployment as a fixed pool of 80 candidate slots with an active flag, scores it with a weighted sum that credits coverage only from sensors that can reach the base station, and searches with either a genetic algorithm or a memetic algorithm that adds two targeted repairs, one for coverage holes and one for cuts in the network. Random search, greedy set cover and greedy followed by redundancy pruning are implemented beside them as reference points. The algorithms assessed in this report are the genetic algorithm and the memetic algorithm; the reference methods replace neither, and the exact relay search of section 3.8 solves a different and narrower problem. The whole thing runs from a desktop GUI, from a command line, or as a scripted experiment that produced the 172 runs analysed in section 4, and it is covered by a unit test suite and reproducible from a seed.

What was found is, first, that the memetic algorithm solves the problem and the genetic algorithm as configured in section 3.4 does not. The MA returned 100 percent coverage with every sensor connected in every run on all three terrains, 20 of 20 and 5 of 5 and 5 of 5, while the default GA returned a feasible deployment in none of them. On the main terrain the MA's advantage over the default GA is 51 fitness points and 0.29 coverage points with a 95 percent confidence interval that excludes zero and p = 8.8e-05 over 20 paired seeds. Second, that failure is a property of the configuration: tuned to three settings from the sensitivity study, the same code is feasible in 17 of 20 runs on terrain A and 2 of 5 and 3 of 5 on the other two, scores 6.9 fitness points above the default MA with 7.5 fewer sensors on terrain A, is within noise of it on fitness on the other two terrains with ten and eleven fewer sensors, and is feasible less often. Against the tuned MA, the tuned GA is level on all three terrains and feasible in 22 of 30 runs against 30 of 30. The same three settings applied to the memetic algorithm are worth 6.95 fitness points and 6.95 sensors to it, so on the main terrain the two configurations built from that sweep tie on fitness (0.05 points, p = 0.68) and on sensor count (0.55 sensors, p = 0.28), and the tuned MA is feasible in 20 of 20 runs against the tuned GA's 17 of 20. Pooled over the three terrains that is 22 of 30 runs against the MA's 30 of 30, a difference a one-sided Fisher test puts at p = 0.0023, though the terrain A half of that pool is in-sample for the GA and the caveat travels with the number. Third, neither search as first configured is the cheapest method that is feasible every time: greedy set cover followed by pruning reaches full coverage with 61 sensors on terrain A against the default MA's 67.7, while the tuned MA matches it at 60.7 and the tuned GA at 60.1, and on the one instance where a minimum is known, the two search methods are 27 and 30 percent above it and the two greedy heuristics 25 (section 3.8.7).

The one-sentence answer to the project's question is that a genetic algorithm with a targeted local search finds a complete and connected deployment on every terrain and seed tested here, that the same genetic algorithm without the local search reaches one in 12 of 20 runs on terrain A on its survivor rule alone and 17 of 20 with two further settings chosen on that terrain, which makes that number in-sample, and that neither comes close to the minimum sensor count on the one instance where the minimum is known.

What the work does not establish should be as clear as what it does. It does not show that either method beats greedy followed by pruning on sensor count on terrain C, where the default MA uses 74.2 sensors against 62 and the tuned MA 63.8; on terrain A the tuned MA draws level with it at 60.7 against 61, on the one terrain it was tuned on. It does not show that either method beats a published WSN-specific method, because none of the six papers reviewed was reimplemented. It does not show that the results generalise beyond three hand-written terrains with the base station in one corner, nor that the parameter set is optimal: it was chosen by hand and then examined in the sensitivity study, and the two tuned configurations were built from that study on one terrain, nor that the sensor pool of 80 is large enough to be irrelevant, nor anything at all about energy or lifetime, since the objective is static and has no energy model. It does not prove optimality for the 100 x 100 terrains: the one proven optimum here is the reduced instance of section 3.8.7, where the two search methods and the two greedy heuristics all finish a quarter above it. The value of the deliverable is that the comparison is reproducible, that its failures are reported alongside its successes, and that the framework is shaped for the instances where the greedy shortcut stops working, which the future work in section 5.7 describes how to demonstrate.

### 6.2 Team roles and contributions

Six people, one area each, following the study division the team wrote when the work was split.

**Basem Hesham Essam El-Din Mostafa (212400204)** was responsible for the terrain: the grid and its coordinate convention, the obstacle rectangles, the line-of-sight test and its cache, the three terrains and the per-cell coverage precomputation, and the configuration file that every other part reads its parameters from.

**Youssef Mohamed Abdel-Alim (212300551)** was responsible for the model: the individual and its fixed pool of slots, the coverage and connectivity computations, the connected components, and the fitness function the whole comparison rests on.

**Amr Ahmed Mohamed (212130620)** was responsible for the genetic algorithm: initialisation from the jittered grid, tournament selection, uniform crossover, the two mutation operators, the obstacle repair, survivor selection, and the evaluation accounting that keeps the budget honest.

**Hassan Ashraf Hassan Elsaadawy (212400301)** was responsible for the memetic algorithm: the coverage and connectivity repairs, the nudge, the acceptance and write-back rule, the mixin that attaches the local search to the GA, and the parameter grid that measures the two local-search settings.

**Anton Magdy Samy Gad (212400179)** was responsible for the baselines and the experiments: random search, greedy set cover and redundancy pruning, the experiment runner and its resumable store, the paired tests, the bootstrap intervals and the sensitivity study, and the exact relay search of section 3.8. The same area covers the two experiments added after the first draft: the mixed-integer model of section 3.8.7 and the branch-and-bound verification of its optimum on the reduced instance, and the tuned GA and tuned MA runs of section 4.3 with the sweep the three settings were selected from.

**Ahmed Hesham Mohamed Fathy (212231148)** was responsible for the delivery: the deployment and convergence plots, the diagrams, the GUI, the headless single-run core, the unit tests, and the assembly of this report.

The work met in one repository with one module per area, and every table in section 4 is regenerated from `experiments/results.json`, so a change in one area shows up in the numbers the others report rather than in a private copy.

### 6.3 References

[1] P. A. Q. de Assis, L. R. Rodrigues, R. K. H. Galvao and R. J. M. Afonso, "A genetic algorithm method for improving suboptimal sensor arrangements in coverage and connectivity problems," *Applied Soft Computing*, vol. 166, art. 112047, 2024, doi: 10.1016/j.asoc.2024.112047.

[2] M. Rebai, M. Le Berre, H. Snoussi, F. Hnaien and L. Khoukhi, "Sensor deployment optimization methods to achieve both coverage and connectivity in wireless sensor networks," *Computers & Operations Research*, vol. 59, pp. 11-21, 2015, doi: 10.1016/j.cor.2014.11.002.

[3] Y. Yoon and Y.-H. Kim, "Maximizing the coverage of sensor deployments using a memetic algorithm and fast coverage estimation," *IEEE Transactions on Cybernetics*, vol. 52, no. 7, pp. 6531-6542, 2022, doi: 10.1109/TCYB.2021.3075986.

[4] Z. Chen, S. Li and W. Yue, "Memetic algorithm-based multi-objective coverage optimization for wireless sensor networks," *Sensors*, vol. 14, no. 11, pp. 20500-20518, 2014, doi: 10.3390/s141120500.

[5] C.-P. Chen, S. C. Mukhopadhyay, C.-L. Chuang, T.-S. Lin, M.-S. Liao, Y.-C. Wang and J.-A. Jiang, "A hybrid memetic framework for coverage optimization in wireless sensor networks," *IEEE Transactions on Cybernetics*, vol. 45, no. 10, pp. 2309-2322, 2015, doi: 10.1109/TCYB.2014.2371139.

[6] H. Zhang and J. C. Hou, "Maintaining sensing coverage and connectivity in large sensor networks," *Ad Hoc & Sensor Wireless Networks*, vol. 1, no. 1-2, pp. 89-124, 2005, available: https://www.oldcitypublishing.com/journals/ahswn-home/ahswn-issue-contents/ahswn-volume-1-number-1-2-2005/ahswn-1-1-2-p-89-124/

Each of the six was checked against its DOI record or its publisher page in December 2026, and each was read in its own abstract or introduction. The numbering follows the order of first citation in the body: [1] is cited in section 1.2, [2] to [6] in section 1.5. No reference is listed that is not cited, and every citation in the body has an entry here.

---

## 7. Appendices

### Appendix A. Parameter set

Every value below is read from `wsn/config.py`, which is the single source of truth for the experiments, the command-line runner and the GUI defaults.

*Table 6. The parameter set, as defined in `wsn/config.py`.*

| parameter | value | meaning |
|---|---|---|
| `RS` | 10 | sensing range in grid units |
| `RC` | 15 | communication range in grid units |
| `N_MAX` | 80 | size of the candidate sensor pool (one slot each) |
| `POP` | 30 | population size |
| `BUDGET` | 40,000 | fitness evaluations per run, identical for every algorithm |
| `N_START` | 45 | sensors switched on in the initial jittered-grid individual |
| `TOURNAMENT` | 3 | tournament size for parent selection |
| `CX_RATE` | 0.9 | probability that a parent pair is recombined |
| `MUT_POS` | 0.15 | per-slot probability of a coordinate jitter |
| `MUT_TOGGLE` | 0.03 | per-slot probability of an add or remove |
| `ELITE` | 2 | individuals copied unchanged into the next generation |
| `LS_EVERY` | 5 | the MA runs its local search on every fifth offspring |
| `LS_ROUNDS` | 8 | candidate repairs attempted per local-search call |
| `W_COV` | 2.0 | fitness points per cell covered by a base-connected sensor |
| `W_DISC` | 3.0 | extra penalty per active sensor that cannot reach the base |

Values that are fixed in the code rather than in the configuration file: the grid is 100 x 100, the base station is at (5, 5), the jitter step is a uniform integer in -3 to 3 per axis, the crossover mask is a coin flip per slot, the nudge step is 2 to 4 cells, the fitness trace records the best value every 50 evaluations, and the count weight is 1.0 in `wsn/model.py`.

### Appendix B. How to reproduce a run

```bash
pip install -r requirements.txt        # numpy, matplotlib, scipy

python gui.py                          # the desktop application, the search parameters exposed
python main.py 7                       # one GA and one MA run on terrain A with seed 7

python -m unittest discover tests      # the unit tests
```

The experiment behind section 4:

```bash
python experiments/run_experiments.py  # all runs, resumable; writes experiments/results.json
python experiments/analyze.py          # tables and plots; writes experiments/summary.md
python experiments/add_generation_traces.py   # per-generation curves; writes experiments/gen_traces.json
python experiments/run_sensitivity.py         # the sensitivity study; writes experiments/sensitivity.json
python experiments/analyze_sensitivity.py     # writes experiments/sensitivity.md
python experiments/make_diagrams.py           # the six drawn diagrams; writes images/diagram_*.png
```

The runs and figures added after the main experiment, each of which writes its own store so that it can be resumed seed by seed:

```bash
python experiments/run_tuned_ga.py --terrain A --count 20    # the tuned GA of section 4.3; appends to experiments/tuned_ga.json
python experiments/run_tuned_ga.py --arm steady --count 20   # the steady-state-only arm; same file, arm recorded per run
python experiments/run_tuned_ga.py --terrain B --count 5     # and again with --terrain C
python experiments/run_tuned_ma.py --count 20                # the tuned MA of section 4.3; appends to experiments/tuned_ma.json
python experiments/run_tuned_ma.py --terrain B --count 5 --out experiments/tuned_ma_bc.json   # and again with --terrain C
python experiments/exact_optimum.py --seeds 20               # the reduced-instance optimum of section 3.8.7; writes experiments/exact.json and exact.md
python experiments/backtracking_relays.py                    # the relay-search comparison of section 3.8; writes experiments/backtracking.json
python experiments/plot_timing.py                            # the wall-time figure, from the stored runs only
python experiments/capture_gui.py                            # the GUI figure; needs a display, run it under xvfb-run
```

Every one of these reads and writes JSON under `experiments/` and none needs the GUI or a display except the last. The two tuned scripts take `--start` and `--count`, write each seed as it finishes and skip the seeds already stored, so a run interrupted after ten seeds is resumed with `--start 10`, and the same two flags reproduce one seed's record exactly.

`experiments/results.json` is the raw data: one record per run, keyed `terrain/algorithm/seed`, holding fitness, coverage, connectivity, sensors, evaluations spent, seconds, the fitness trace and the generation count, plus a `config` block with the parameter values the runs were made under. `run_experiments.py` checks that block before resuming and refuses to continue if the configuration has changed, so a resumed run cannot mix two parameter sets. Every table in section 4 is generated from that file by `analyze.py` and `analyze_sensitivity.py`, with one exception stated in section 4.3: the sensor rows of Table 3 are not produced by `analyze.py`, which compares only fitness and coverage, and were computed from `results.json` with the same paired procedure when the table was written. `add_generation_traces.py` re-runs the traced runs and stores them only when they reproduce the committed numbers exactly, so the determinism of the search is checked on every regeneration.

### Appendix C. File map

| path | one line |
|---|---|
| `wsn/config.py` | every parameter in one place |
| `wsn/terrain.py` | the grid, the obstacles, line of sight and its cache, the terrains, the coverage precomputation |
| `wsn/model.py` | the individual, coverage, connectivity, components and the fitness function |
| `wsn/ga.py` | the GA: operators, budget accounting, survivors, the local-search hook |
| `wsn/ma.py` | the local search: both repairs, the nudge, acceptance and write-back |
| `wsn/baselines.py` | random search, greedy set cover and redundancy pruning |
| `wsn/plots.py` | the deployment, convergence and per-generation figures |
| `wsn/run_single.py` | the headless single-run core behind the GUI |
| `main.py` | one GA and one MA run from the command line, saving the deployment plots |
| `gui.py` | the desktop interface |
| `experiments/run_experiments.py` | the main experiment, resumable, writing `results.json` |
| `experiments/analyze.py` | the statistics and plots behind section 4, writing `summary.md` |
| `experiments/add_generation_traces.py` | the traces, checked against the stored results |
| `experiments/replot_convergence.py` | redraws the figures from those traces |
| `experiments/run_sensitivity.py` | the one-factor-at-a-time sensitivity study |
| `experiments/analyze_sensitivity.py` | the sensitivity tables, writing `sensitivity.md` |
| `experiments/make_diagrams.py` | the six diagrams: system, the two flows, use cases, encoding, classes |
| `experiments/run_tuned_ga.py` | the tuned GA and the steady-state arm, resumable, writing `tuned_ga.json` |
| `experiments/run_tuned_ma.py` | the tuned MA, writing `tuned_ma.json` and `tuned_ma_bc.json` |
| `experiments/exact_optimum.py` | the MIP and the exact optimum, writing `exact.json` and `exact.md` |
| `experiments/backtracking_relays.py` | the exact relay placement, writing `backtracking.json` |
| `experiments/plot_timing.py` | the wall-time figure, drawn from the stored runs |
| `experiments/capture_gui.py` | the GUI figure of section 2.1 |
| `experiments/results.json` | the raw data of every run |
| `experiments/gen_traces.json` | the per-generation best-fitness curves |
| `experiments/tuned_ga.json`, `tuned_ma.json`, `tuned_ma_bc.json` | the tuned and steady-state runs of section 4.3 |
| `experiments/exact.json`, `exact.md` | the reduced-instance optimum and the comparison against it |
| `experiments/backtracking.json` | the relay-search comparison data |
| `experiments/sensitivity.json`, `sensitivity.md` | the sensitivity data and tables |
| `tests/test_basic.py` | coverage, connectivity, fitness, symmetry, the initial count, the budget |
| `tests/test_extra.py` | the traces, steady state, `ls_every`, validation, the GUI run |
| `images/` | every figure in the report |
