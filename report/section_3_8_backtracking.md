## 3.8 An exact relay search, and where backtracking belongs

The report argues in section 1.6 that backtracking does not fit the deployment
problem as a whole, and that argument stands: the search space is about
10^197 states, there is no fixed order in which to decide anything, and a
depth-first walk with a bound has nothing to bound. That is a statement about
the whole problem, not about every part of it. One part of the deployment
problem is finite, combinatorial and ordered, and backtracking is the right
tool there:

> given a fixed set of active sensors, what is the smallest number of relay
> cells that connects all of them to the base station?

This is the problem an operator faces when the sensors are already installed
and the only freedom left is where to put relays, and it is the subproblem the
memetic algorithm answers approximately, by nudging sensors until the graph is
connected (section 3.5). The rest of this section builds an exact solver for
it, measures how far it scales, and states plainly where it stops being
useful.

### 3.8.1 Formulation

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

### 3.8.2 The search and its three prunes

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

### 3.8.3 Is the search actually exact?

A prune is only admissible if it never removes the optimum, so the solver was
checked against exhaustive enumeration on five instances small enough to
enumerate: grids of side 16, 20 and 24, two and three sensors, with and
without a wall. On all five the backtracking answer equals the brute-force
minimum (0, 1, 1, 1 and 1 relays). The check is in the module
(`brute_force_min`) and runs in a fraction of a second, so it can be repeated
whenever the solver changes.

### 3.8.4 How far it scales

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

The real deployment is the honest end of the scale. A genetic-algorithm run on
terrain B (50 active sensors, 31 of them connected, seed 0, 1,500 evaluations)
leaves 19 sensors isolated. The distance bound at the root says at least 4
relays are needed; the greedy construction connects everything with 42. The
exact search explored 44,276 nodes in 45 seconds without either finding a
better solution than the greedy one or proving that none exists. On a
100 × 100 grid the frontier at each depth is on the order of a thousand cells,
so a single node of the search costs tens of milliseconds and the tree is far
too wide to close.

Figure 11 plots nodes against instance size on a logarithmic axis, with the
stopped runs marked separately. The curve is the whole argument of this
section: exact and cheap while the instance is small, and past a certain size
the search does not finish at all.

### 3.8.5 What it costs against the repair it replaces

On the side-40 two-sensor instance, where both methods can be run to
completion, the exact search returns 2 relays after 47 nodes and 0.30 seconds.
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

### 3.8.6 When backtracking is the right tool

Backtracking earns its place here, and only here, for four reasons that are
worth naming because they are exactly the reasons it fails on the larger
problem.

The decision is finite and ordered. A state is a set of relay cells, each
decision adds one cell, and the depth of the search is the number of relays,
which is small. The deployment problem has none of that: there is no natural
order in which to decide the position of the next sensor, and the depth would
be the number of sensors.

A bound exists and is cheap. The distance bound takes one minimum per group
and cuts whole subtrees; the deployment problem has no bound that can be
computed without solving a large part of it, which is why the report's
argument in section 1.6 rests on the absence of a bound rather than on the
size of the space alone.

The objective is a count of decisions. Minimum cardinality is what
iterative deepening proves; a fitness function with coverage weights and a
per-sensor penalty has no such clean monotone structure, so a depth bound
means nothing to it.

The answer is worth the exactness. Relay count is a purchase, and being one
relay over the minimum is a real cost, whereas the deployment search is
satisfying under a budget and a small fitness difference is not worth an
exponential proof.

Past a few relays, none of this survives. The walled side-40 instance and the
terrain B deployment show the transition: the same code that proves a minimum
in 47 nodes on one instance explores 44,276 nodes on another and gives up. The
honest conclusion is the one the report already draws for the deployment
problem, now with a boundary on it: backtracking is the right tool for the
relay subproblem at the scale where an operator would actually ask the
question, a handful of relays on a fixed sensor set, and the wrong tool as
soon as the instance is a full terrain. Between those two ends the search
still answers, but its cost is set by geometry rather than by the size of the
answer, and a run that has to be bounded is no longer an exact method in
practice.
