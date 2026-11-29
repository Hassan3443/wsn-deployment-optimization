"""Single source of truth for every parameter (used by main.py and the experiments)."""
RS = 10          # sensing range (grid units)
RC = 15          # communication range (grid units)
N_MAX = 80       # size of the candidate sensor pool (greedy needs 63 to 72 sensors, so 80 leaves room)
POP = 30         # population size
BUDGET = 40000   # fitness evaluations per run, identical for every algorithm
N_START = 45     # sensors switched on in the heuristic initial population
TOURNAMENT = 3
CX_RATE = 0.9    # uniform crossover probability
MUT_POS = 0.15   # per-slot probability of a coordinate jitter (+-3 cells)
MUT_TOGGLE = 0.03  # per-slot probability of an add/remove flip
ELITE = 2
LS_EVERY = 5     # MA: local search on every 5th offspring
LS_ROUNDS = 8    # MA: candidate repairs per local-search call
W_COV = 2.0      # fitness points per covered cell (covered by a base-connected sensor)
W_DISC = 3.0     # extra penalty per active sensor that cannot reach the base
SEEDS = 30
