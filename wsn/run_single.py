"""Run one GA or one MA with every parameter passed in explicitly.

This is the headless core behind gui.py: no file is read or written, no global
configuration is modified, and the result comes back as a dict. Parameters not
supplied fall back to wsn/config.py, so the GUI's defaults are the project's
defaults and the command-line scripts keep using config.py as before.
"""
import time
import numpy as np
from wsn import config as C
from wsn.terrain import TERRAINS
from wsn.model import WSNModel
from wsn.ga import GA
from wsn.ma import make_ma_class

DEFAULTS = dict(terrain="A", method="GA", rs=C.RS, rc=C.RC, pop_size=C.POP,
                budget=C.BUDGET, seed=0, tournament=C.TOURNAMENT, cx_rate=C.CX_RATE,
                mut_pos=C.MUT_POS, mut_toggle=C.MUT_TOGGLE, elite=C.ELITE,
                n_max=C.N_MAX, n_start=C.N_START, ls_every=C.LS_EVERY,
                ls_rounds=C.LS_ROUNDS, survivor="generational")

INT_FIELDS = ("pop_size", "budget", "seed", "tournament", "elite", "n_max",
              "n_start", "ls_every", "ls_rounds")


def validate(params):
    """Return a list of human-readable problems; empty means the parameters are usable."""
    p = dict(DEFAULTS); p.update(params)
    errs = []
    if p["terrain"] not in TERRAINS:
        errs.append(f"terrain must be one of {', '.join(sorted(TERRAINS))}")
    if p["method"] not in ("GA", "MA"):
        errs.append("method must be GA or MA")
    if p["survivor"] not in ("generational", "steady"):
        errs.append("survivor must be generational or steady")
    if not 1 <= p["rs"] <= 50:
        errs.append("sensing range rs must be between 1 and 50")
    if not 1 <= p["rc"] <= 100:
        errs.append("communication range rc must be between 1 and 100")
    if not 2 <= p["pop_size"] <= 500:
        errs.append("population must be between 2 and 500")
    if p["elite"] < 0 or p["elite"] >= p["pop_size"]:
        errs.append("elitism must be at least 0 and smaller than the population")
    if p["budget"] < p["pop_size"]:
        errs.append("budget must be at least the population size")
    if not 2 <= p["tournament"] <= p["pop_size"]:
        errs.append("tournament size must be between 2 and the population size")
    if not 0.0 <= p["cx_rate"] <= 1.0:
        errs.append("crossover rate must be between 0 and 1")
    for k in ("mut_pos", "mut_toggle"):
        if not 0.0 <= p[k] <= 1.0:
            errs.append(f"{k} must be between 0 and 1")
    if not 10 <= p["n_max"] <= 500:
        errs.append("pool size n_max must be between 10 and 500")
    if not 1 <= p["n_start"] <= p["n_max"]:
        errs.append("n_start must be between 1 and the pool size")
    if p["ls_every"] < 1 or p["ls_rounds"] < 1:
        errs.append("local-search settings must be at least 1")
    return errs


def run_one(**overrides):
    """Build the model and run one GA or MA. Returns a result dict."""
    p = dict(DEFAULTS)
    p.update({k: v for k, v in overrides.items() if v is not None})
    errs = validate(p)
    if errs:
        raise ValueError("; ".join(errs))
    for k in INT_FIELDS:
        p[k] = int(p[k])
    for k in ("rs", "rc", "cx_rate", "mut_pos", "mut_toggle"):
        p[k] = float(p[k])

    terrain = TERRAINS[p["terrain"]]()
    terrain.precompute_coverage(p["rs"])
    model = WSNModel(terrain, rs=p["rs"], rc=p["rc"], n_max=p["n_max"])
    kw = dict(pop_size=p["pop_size"], budget=p["budget"], tournament=p["tournament"],
              cx_rate=p["cx_rate"], mut_pos=p["mut_pos"], mut_toggle=p["mut_toggle"],
              elite=p["elite"], n_start=p["n_start"], seed=p["seed"],
              survivor=p["survivor"], ls_every=p["ls_every"])
    if p["method"] == "MA":
        cls = make_ma_class(True)
        cls.ls_rounds = p["ls_rounds"]
    else:
        cls = GA
    t0 = time.time()
    algo = cls(model, **kw)
    ind, score = algo.run()
    wall = time.time() - t0
    return dict(params=p, model=model, individual=ind,
                fitness=float(score[0]), coverage=float(score[1]),
                connectivity=float(score[2]), sensors=int(score[3]),
                evaluations=int(algo.evals), generations=int(algo.generations),
                seconds=float(wall), gen_trace=list(algo.gen_trace),
                trace=list(algo.trace), init_best=(None if algo.init_best is None
                                                   else float(algo.init_best)))


def format_summary(res):
    """The result lines the GUI shows (and the tests check)."""
    p = res["params"]
    feasible = res["coverage"] >= 1 - 1e-12 and res["connectivity"] >= 1 - 1e-12
    return "\n".join([
        f"{p['method']} on terrain {p['terrain']}, seed {p['seed']}",
        f"fitness            {res['fitness']:.0f}",
        f"coverage           {res['coverage']*100:.2f} %",
        f"connected          {res['connectivity']*100:.1f} % of active sensors",
        f"sensors            {res['sensors']}",
        f"feasible           {'yes' if feasible else 'no'} (needs 100% coverage and every sensor connected)",
        f"generations        {res['generations']}",
        f"fitness evals      {res['evaluations']}",
        f"wall time          {res['seconds']:.1f} s",
    ])
