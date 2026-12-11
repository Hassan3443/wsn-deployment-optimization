"""Statistics and plots from experiments/results.json (members 5 and 6).

Reports mean +/- std (ddof=1), median, feasibility rate (100% coverage AND
100% of sensors connected), Cliff's delta and a bootstrap 95% CI of the mean
difference. Tests (two-sided): runs that share seeds (GA/MA and their variants)
are compared with the paired Wilcoxon signed-rank test; GA vs random search
(different seeds) with Mann-Whitney U. Holm-Bonferroni adjusted p-values are
reported per terrain over all tests of that table. Writes experiments/summary.md
and the images/ plots.
"""
import sys, os, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import numpy as np
from scipy.stats import mannwhitneyu, wilcoxon

from wsn import config as C
from wsn.terrain import TERRAINS
from wsn.model import WSNModel, Individual
from wsn.plots import plot_deployment, plot_convergence, plot_convergence_generations

data = json.load(open(os.path.join(HERE, "results.json")))
runs = data["runs"]
rng = np.random.default_rng(12345)


def col(t, a, field):
    return np.array([r[field] for k, r in runs.items() if k.startswith(f"{t}/{a}/")], float)


def by_seed(t, a, field):
    return {int(k.split("/")[2]): r[field] for k, r in runs.items() if k.startswith(f"{t}/{a}/")}


def feas(t, a):
    cov, conn = col(t, a, "coverage"), col(t, a, "connectivity")
    return int(((cov >= 1 - 1e-12) & (conn >= 1 - 1e-12)).sum()), len(cov)


def cliffs(a, b):
    return float(np.mean([int(x > y) - int(x < y) for x in a for y in b]))


def boot_ci(a, b, n=5000):
    d = [rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(n)]
    return np.percentile(d, [2.5, 97.5])


def ms(x, scale=1.0, nd=2):
    return f"{x.mean()*scale:.{nd}f} +/- {x.std(ddof=1)*scale:.{nd}f}"


out = []
LABEL = {"GA": "GA", "MA": "MA", "GA-rand": "GA, random init", "MA-rand": "MA, random init",
         "MA-unguided": "MA, unguided local search", "RS": "Random search (grid starts)"}
for t, (name, algos) in {"A": ("Terrain A (main: GA and MA 20 seeds, other variants 6)", ["GA", "MA", "GA-rand", "MA-rand", "MA-unguided", "RS"]),
                         "B": ("Terrain B (corridors, 5 seeds)", ["GA", "MA"]),
                         "C": ("Terrain C (scattered, 5 seeds)", ["GA", "MA"])}.items():
    if not any(k.startswith(f"{t}/") for k in runs):
        continue
    out.append(f"\n### {name}\n")
    out.append("| algorithm | runs | fitness | coverage % | sensors | feasible (100% cov, all connected) | seconds/run |")
    out.append("|---|---|---|---|---|---|---|")
    for a in algos:
        if len(col(t, a, "fitness")) == 0:
            continue
        f, n = feas(t, a)
        out.append(f"| {LABEL[a]} | {n} | {ms(col(t,a,'fitness'),1,0)} | {ms(col(t,a,'coverage'),100)} | "
                   f"{ms(col(t,a,'sensors'),1,1)} | {f}/{n} | {col(t,a,'seconds').mean():.1f} |")
    for gk, gname in (("greedy", "Greedy set cover (deterministic)"), ("greedy-pruned", "Greedy + redundancy pruning")):
      g = runs.get(f"{t}/{gk}/0")
      if g:
        out.append(f"| {gname} | 1 | {g['fitness']:.0f} | {g['coverage']*100:.2f} | "
                   f"{g['sensors']} | {int(g['coverage']>=1-1e-12 and g['connectivity']>=1-1e-12)}/1 | {g['seconds']:.1f} |")
    out.append("")
    pairs = [("MA", "GA")] + ([("GA-rand", "GA"), ("MA", "MA-unguided"), ("MA-rand", "GA-rand"), ("GA", "RS")] if t == "A" else [])
    rows = []
    for a, b in pairs:
        for field, nm in [("fitness", "fitness"), ("coverage", "coverage")]:
            x, y = col(t, a, field), col(t, b, field)
            if len(x) < 3 or len(y) < 3:
                continue
            if a != "RS" and b != "RS":
                dx, dy = by_seed(t, a, field), by_seed(t, b, field)
                common = sorted(set(dx) & set(dy))      # same seeds = same initial population
                x, y = np.array([dx[i] for i in common]), np.array([dy[i] for i in common])
                test = f"Wilcoxon paired (n={len(common)})"
                d = x - y
                p = 1.0 if np.all(d == 0) else wilcoxon(x, y, alternative="two-sided").pvalue
            else:
                test = f"Mann-Whitney U ({len(x)} vs {len(y)})"
                p = mannwhitneyu(x, y, alternative="two-sided").pvalue
            lo, hi = boot_ci(x, y)
            sc = 100 if field == "coverage" else 1
            rows.append([f"{LABEL[a]} vs {LABEL[b]}", nm, f"{(x.mean()-y.mean())*sc:+.2f}",
                         f"[{lo*sc:+.2f}, {hi*sc:+.2f}]", test, p, f"{cliffs(x,y):+.2f}"])
    # Holm-Bonferroni over this table
    order = sorted(range(len(rows)), key=lambda i: rows[i][5])
    adj, run = {}, 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(rows) - rank) * rows[i][5]))
        adj[i] = run
    out.append("| comparison | metric | mean difference | 95% bootstrap CI | test | raw p | Holm-adjusted p | Cliff's delta |")
    out.append("|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(rows):
        out.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]:.2g} | {adj[i]:.2g} | {r[6]} |")
    out.append("")

# extra facts quoted in the report
def unc(r):
    return round((1 - r["coverage"]) * 8904)
out.append("\n### Extra facts (terrain A)\n")
for a in ["GA", "MA"]:
    f, n = feas("A", a)
    ub = f" (one-sided 95% upper bound on the feasibility rate: {100*(1-0.05**(1/n)):.1f}%)" if f == 0 else ""
    out.append(f"- {LABEL[a]}: feasible runs {f}/{n}{ub}; "
               f"uncovered free cells {np.mean([unc(runs[k]) for k in runs if k.startswith('A/'+a+'/')]):.0f} on average; "
               f"best run by fitness: seed {max((k for k in runs if k.startswith('A/'+a+'/')), key=lambda k: runs[k]['fitness']).split('/')[-1]}, "
               f"coverage {max(col('A',a,'coverage'))*100:.2f}% max, fitness {col('A',a,'fitness').max():.0f}")
# evaluation budget and generations
out.append("\n### Budget check (terrain A)\n")
for a in ["GA", "MA"]:
    ev = col("A", a, "evals"); gn = col("A", a, "generations")
    out.append(f"- {LABEL[a]}: evaluations {int(ev.min())} to {int(ev.max())} (limit {C.BUDGET}), "
               f"generations {gn.mean():.0f} on average")
init = col("A", "GA", "init_best")
out.append(f"- Best fitness inside the initial grid population (before any evolution): {ms(init,1,0)}; "
           f"final GA fitness {ms(col('A','GA','fitness'),1,0)}")
open(os.path.join(HERE, "summary.md"), "w").write("\n".join(out) + "\n")
print("\n".join(out))

# ---- plots
os.makedirs(os.path.join(ROOT, "images"), exist_ok=True)
curves = {a: np.array([r["trace"] for k, r in runs.items() if k.startswith(f"A/{a}/")]) for a in
          ["GA", "MA", "GA-rand", "MA-rand", "MA-unguided", "RS"] if any(k.startswith(f"A/{a}/") for k in runs)}
plot_convergence(curves, LABEL, os.path.join(ROOT, "images", "convergence.png"), C.BUDGET)
best = pickle.load(open(os.path.join(HERE, "best.pkl"), "rb")) if os.path.exists(os.path.join(HERE, "best.pkl")) else None
if best is None:
    print("best.pkl missing: deployment maps skipped")
else:
    for tk in ("A", "B", "C"):
        if not any(k.startswith(f"{tk}/") for k in runs):
            continue
        terr = TERRAINS[tk](); terr.precompute_coverage(C.RS); model = WSNModel(terr)
        names = ["GA", "MA", "greedy", "greedy-pruned"] if tk == "A" else ["GA", "MA"]
        for a in names:
            keys = [k for k in runs if k.startswith(f"{tk}/{a}/")]
            if not keys:
                continue
            k = max(keys, key=lambda k: runs[k]["fitness"])
            pos, sc = best[k]
            pos = np.array(pos); ind = Individual(pos, np.ones(len(pos), bool))
            tag = a if a.startswith("greedy") else f"best {a} run"
            plot_deployment(model, ind, os.path.join(ROOT, "images", f"deployment_{a.lower()}_{tk}.png"),
                            f"Terrain {tk}: {tag} ({k.split('/')[-1] if not a.startswith('greedy') else 'deterministic'})")

# ---- per-generation convergence plots: one figure per terrain, GA and MA drawn
# as separate curves, x axis in generations (from experiments/gen_traces.json)
gt_path = os.path.join(HERE, "gen_traces.json")
if os.path.exists(gt_path):
    gt = json.load(open(gt_path))["traces"]
    for tk, tname in (("A", "Terrain A (4 blocks)"), ("B", "Terrain B (corridors)"),
                      ("C", "Terrain C (scattered)")):
        curves = {a: [gt[k] for k in sorted(gt) if k.startswith(f"{tk}/{a}/")]
                  for a in ("GA", "MA")}
        curves = {a: v for a, v in curves.items() if v}
        if len(curves) < 2:
            continue
        plot_convergence_generations(
            curves, os.path.join(ROOT, "images", f"convergence_generations_{tk}.png"),
            f"{tname}: best fitness so far per generation\n"
            f"mean +/- 1 std over {len(curves['GA'])} GA and {len(curves['MA'])} MA runs, "
            f"40,000 evaluations each")
        print(f"wrote images/convergence_generations_{tk}.png")
else:
    print("gen_traces.json missing: per-generation plots skipped")
