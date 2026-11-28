"""Statistics and plots from experiments/results.json (members 5 and 6).

Reports mean +/- std (ddof=1), median, feasibility rate (100% coverage AND
100% of sensors connected), two-sided Mann-Whitney U tests, Cliff's delta and a
bootstrap 95% CI of the mean difference. Writes experiments/summary.md and the
images/ plots. GA and MA use the same seeds (same initial population), but the
tests treat the samples as independent, which is the conservative choice.
"""
import sys, os, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import numpy as np
from scipy.stats import mannwhitneyu

from wsn import config as C
from wsn.terrain import TERRAINS
from wsn.model import WSNModel, Individual
from wsn.plots import plot_deployment, plot_convergence

data = json.load(open(os.path.join(HERE, "results.json")))
runs = data["runs"]
rng = np.random.default_rng(12345)


def col(t, a, field):
    return np.array([r[field] for k, r in runs.items() if k.startswith(f"{t}/{a}/")], float)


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
for t, (name, algos) in {"A": ("Terrain A (main, 30 seeds; random search 20)", ["GA", "MA", "GA-rand", "MA-rand", "MA-unguided", "RS"]),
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
    g = runs.get(f"{t}/greedy/0")
    if g:
        out.append(f"| Greedy set cover (deterministic) | 1 | {g['fitness']:.0f} | {g['coverage']*100:.2f} | "
                   f"{g['sensors']} | {int(g['coverage']>=1-1e-12 and g['connectivity']>=1-1e-12)}/1 | {g['seconds']:.1f} |")
    out.append("")
    pairs = [("MA", "GA")] + ([("GA-rand", "GA"), ("MA", "MA-unguided"), ("MA-rand", "GA-rand"), ("GA", "RS")] if t == "A" else [])
    out.append("| comparison | metric | mean difference | 95% bootstrap CI | Mann-Whitney p | Cliff's delta |")
    out.append("|---|---|---|---|---|---|")
    for a, b in pairs:
        for field, nm in [("fitness", "fitness"), ("coverage", "coverage")]:
            x, y = col(t, a, field), col(t, b, field)
            if len(x) < 3 or len(y) < 3:
                continue
            p = mannwhitneyu(x, y, alternative="two-sided").pvalue
            lo, hi = boot_ci(x, y)
            sc = 100 if field == "coverage" else 1
            out.append(f"| {LABEL[a]} vs {LABEL[b]} | {nm} | {(x.mean()-y.mean())*sc:+.2f} | "
                       f"[{lo*sc:+.2f}, {hi*sc:+.2f}] | {p:.2g} | {cliffs(x,y):+.2f} |")
    out.append("")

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
          ["GA", "MA", "GA-rand", "MA-rand", "RS"] if any(k.startswith(f"A/{a}/") for k in runs)}
plot_convergence(curves, LABEL, os.path.join(ROOT, "images", "convergence.png"), C.BUDGET)
best = pickle.load(open(os.path.join(HERE, "best.pkl"), "rb")) if os.path.exists(os.path.join(HERE, "best.pkl")) else None
if best is None:
    print("best.pkl missing: deployment maps skipped")
else:
    for tk in ("A", "B", "C"):
        if not any(k.startswith(f"{tk}/") for k in runs):
            continue
        terr = TERRAINS[tk](); terr.precompute_coverage(C.RS); model = WSNModel(terr)
        names = ["GA", "MA", "greedy"] if tk == "A" else ["GA", "MA"]
        for a in names:
            keys = [k for k in runs if k.startswith(f"{tk}/{a}/")]
            if not keys:
                continue
            k = max(keys, key=lambda k: runs[k]["fitness"])
            pos, sc = best[k]
            pos = np.array(pos); ind = Individual(pos, np.ones(len(pos), bool))
            tag = "greedy" if a == "greedy" else f"best {a} run"
            plot_deployment(model, ind, os.path.join(ROOT, "images", f"deployment_{a.lower()}_{tk}.png"),
                            f"Terrain {tk}: {tag} ({k.split('/')[-1] if a!='greedy' else 'deterministic'})")
