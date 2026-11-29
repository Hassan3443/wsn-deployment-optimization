"""Quick sanity tests: python -m unittest discover tests"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from wsn.terrain import Terrain
from wsn.model import WSNModel, Individual
from wsn.ga import GA, nearest_free
from wsn.ma import make_ma_class
from wsn.baselines import greedy_placement, prune, RandomSearch


def small():
    t = Terrain(size=30, obstacles=[(10, 10, 16, 20)], base=(2, 2))
    t.precompute_coverage(6)
    return WSNModel(t, rs=6, rc=9, n_max=20)


class Tests(unittest.TestCase):
    def test_los_symmetric_and_blocked(self):
        m = small(); t = m.terrain
        rng = np.random.default_rng(0)
        free = t.free_cells()
        for _ in range(300):
            p, q = free[rng.integers(len(free))], free[rng.integers(len(free))]
            self.assertEqual(t.los(p, q), t.los(q, p))
        self.assertFalse(t.los((5, 15), (22, 15)))   # straight through the block
        self.assertTrue(t.los((5, 5), (22, 5)))

    def test_nearest_free_checks_all_sides(self):
        m = small(); t = m.terrain
        x, y = nearest_free(t, 10, 15)          # left edge of the block, middle
        self.assertEqual((x, y), (9, 15))

    def test_disconnected_sensor_earns_no_coverage(self):
        m = small()
        pos = np.array([[2, 3], [27, 27]])
        c_conn, _ = m.coverage(Individual(pos, np.array([True, True])))
        c_one, _ = m.coverage(Individual(pos, np.array([True, False])))
        self.assertEqual(c_conn, c_one)

    def test_budget_is_respected(self):
        m = small()
        for cls in (GA, make_ma_class()):
            a = cls(m, pop_size=10, budget=300, n_start=10, seed=1)
            a.run()
            self.assertEqual(a.evals, 300)

    def test_initial_individual_has_exactly_n_start_active(self):
        m = small()
        g = GA(m, pop_size=5, budget=10, n_start=12, seed=3)
        for _ in range(20):
            self.assertEqual(int(g.jittered_grid_individual().active.sum()), 12)
        self.assertEqual(int(g.jittered_grid_individual(15).active.sum()), 15)

    def test_multi_hop_connectivity_and_rc_limit(self):
        m = small()                       # rc = 9, base at (2, 2)
        chain = Individual(np.array([[8, 2], [14, 2], [20, 2]]), np.ones(3, bool))
        self.assertEqual(m.connectivity(chain)[1], 1.0)     # 6-unit hops reach the base
        gap = Individual(np.array([[8, 2], [26, 2]]), np.ones(2, bool))
        self.assertEqual(m.connectivity(gap)[1], 0.5)       # second sensor is 18 away

    def test_fitness_formula(self):
        m = small()
        ind = Individual(np.array([[5, 5], [28, 28]]), np.array([True, True]))
        f, cov, conn, n = m.fitness(ind)
        covered = round(cov * m.n_coverable)
        self.assertAlmostEqual(f, 2.0 * covered - 2 - 3.0 * 1, places=6)

    def test_greedy_is_feasible_and_pruning_keeps_feasibility(self):
        m = small()
        g = greedy_placement(m)
        _, cov, conn, n = m.fitness(g)
        self.assertEqual((cov, conn), (1.0, 1.0))
        _, cov2, conn2, n2 = m.fitness(prune(m, g))
        self.assertEqual((cov2, conn2), (1.0, 1.0))
        self.assertLessEqual(n2, n)


if __name__ == "__main__":
    unittest.main()
