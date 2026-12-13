"""Tests for the per-generation trace, the steady-state survivor mode and the GUI's headless core."""

import os, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from wsn.terrain import Terrain
from wsn.model import WSNModel
from wsn.ga import GA
from wsn.ma import make_ma_class
from wsn import run_single


def small():
    t = Terrain(size=30, obstacles=[(10, 10, 16, 20)], base=(2, 2))
    t.precompute_coverage(6)

    return WSNModel(t, rs=6, rc=9, n_max=20)


class TraceTests(unittest.TestCase):
    def test_generation_trace_is_one_point_per_generation(self):
        m = small()

        for cls in (GA, make_ma_class()):
            a = cls(m, pop_size=8, budget=400, n_start=10, seed=1)
            a.run()
            self.assertEqual(len(a.gen_trace), a.generations + 1)
            self.assertTrue(all(isinstance(v, float) for v in a.gen_trace))

    def test_generation_trace_is_non_decreasing_and_ends_at_the_best(self):
        m = small()
        a = GA(m, pop_size=8, budget=600, n_start=10, seed=2)
        best, sc = a.run()
        self.assertEqual(a.gen_trace[-1], sc[0])
        self.assertTrue(all(b >= a for a, b in zip(a.gen_trace, a.gen_trace[1:])))
        self.assertGreaterEqual(a.gen_trace[-1], a.gen_trace[0])

    def test_steady_state_survivors_run_and_respect_the_budget(self):
        m = small()

        for cls in (GA, make_ma_class()):
            a = cls(m, pop_size=8, budget=300, n_start=10, seed=4, survivor="steady")
            best, sc = a.run()
            self.assertEqual(a.evals, 300)
            self.assertEqual(len(a.gen_trace), a.generations + 1)
            self.assertEqual(a.gen_trace[-1], sc[0])

    def test_ls_every_is_configurable(self):
        m = small()
        base = make_ma_class()(m, pop_size=8, budget=400, n_start=10, seed=5)
        base.run()
        often = make_ma_class()(m, pop_size=8, budget=400, n_start=10, seed=5, ls_every=1)
        often.run()

        self.assertLess(often.generations, base.generations)


class RunSingleTests(unittest.TestCase):
    def test_validate_rejects_bad_input(self):
        self.assertTrue(run_single.validate({"terrain": "Z"}))
        self.assertTrue(run_single.validate({"elite": 30}))
        self.assertTrue(run_single.validate({"budget": 5, "pop_size": 30}))
        self.assertTrue(run_single.validate({"cx_rate": 2.0}))
        self.assertTrue(run_single.validate({"method": "PSO"}))
        self.assertEqual(run_single.validate({}), [])

    def test_run_one_returns_the_metrics_the_gui_shows(self):
        res = run_single.run_one(terrain="A", method="GA", budget=400, pop_size=10, seed=0)

        for key in (
            "fitness",
            "coverage",
            "connectivity",
            "sensors",
            "generations",
            "seconds",
            "gen_trace",
            "model",
            "individual",
        ):
            self.assertIn(key, res)
        self.assertEqual(len(res["gen_trace"]), res["generations"] + 1)
        text = run_single.format_summary(res)

        for token in ("fitness", "coverage", "connected", "sensors", "generations", "wall time"):
            self.assertIn(token, text)

    def test_run_one_accepts_a_non_default_instance(self):
        a = run_single.run_one(
            terrain="C",
            method="MA",
            budget=400,
            pop_size=10,
            seed=0,
            rs=12,
            rc=14,
            ls_every=2,
            ls_rounds=3,
        )
        b = run_single.run_one(
            terrain="C",
            method="MA",
            budget=400,
            pop_size=10,
            seed=0,
            rs=8,
            rc=20,
            ls_every=2,
            ls_rounds=3,
        )
        self.assertNotEqual(a["fitness"], b["fitness"])


if __name__ == "__main__":
    unittest.main()
