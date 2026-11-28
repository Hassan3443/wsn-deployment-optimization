"""Terrain: 2D grid, obstacles, line-of-sight, distances (member 1).

The terrain is a square grid. Obstacles are axis-aligned rectangles that block
both sensing and communication line-of-sight (LoS). Sensors sit on integer
grid cells. LoS between two cells is checked by walking the segment between
them and testing whether it crosses an obstacle.
"""
import math
import numpy as np


class Terrain:
    def __init__(self, size=100, obstacles=None, base=(5, 5)):
        self.size = size
        self.base = (int(base[0]), int(base[1]))
        # obstacles: list of (x0, y0, x1, y1), inclusive lower / exclusive upper
        self.obstacles = obstacles or []
        self._blocked = np.zeros((size, size), dtype=bool)
        for (x0, y0, x1, y1) in self.obstacles:
            self._blocked[y0:y1, x0:x1] = True
        if self.in_obstacle(*self.base):
            raise ValueError("base station inside an obstacle")
        # precomputed coverage: for every free cell, the flat indices of the
        # cells it covers with a sensor of range rs (filled by precompute_coverage)
        self._cov_lists = None
        self._rs = None

    def in_obstacle(self, x, y):
        x, y = int(x), int(y)
        if not (0 <= x < self.size and 0 <= y < self.size):
            return True
        return bool(self._blocked[y, x])

    def free_cells(self):
        return [ (x, y) for y in range(self.size) for x in range(self.size)
                 if not self._blocked[y, x] ]

    def n_free(self):
        return int((~self._blocked).sum())

    @staticmethod
    def dist(p, q):
        return math.hypot(p[0] - q[0], p[1] - q[1])

    def los(self, p, q):
        """True if the straight segment p-q crosses no obstacle."""
        steps = int(max(abs(q[0] - p[0]), abs(q[1] - p[1]))) * 2 + 1
        for i in range(steps + 1):
            t = i / steps
            x = p[0] + t * (q[0] - p[0])
            y = p[1] + t * (q[1] - p[1])
            xi, yi = int(round(x)), int(round(y))
            if self._blocked[yi, xi]:
                return False
        return True

    def precompute_coverage(self, rs):
        """For every free cell, the indices of cells a sensor there covers.

        A cell is covered when it is within rs and has LoS to the sensor.
        Stored as a dict (x, y) -> int32 array of flat cell indices, so the
        GA fitness evaluation is a fast union of precomputed lists.
        """
        self._rs = rs
        lists = {}
        r = int(math.ceil(rs))
        for (x, y) in self.free_cells():
            cells = []
            for yy in range(max(0, y - r), min(self.size, y + r + 1)):
                for xx in range(max(0, x - r), min(self.size, x + r + 1)):
                    if self._blocked[yy, xx]:
                        continue
                    if math.hypot(xx - x, yy - y) <= rs and self.los((x, y), (xx, yy)):
                        cells.append(yy * self.size + xx)
            lists[(x, y)] = np.array(cells, dtype=np.int32)
        self._cov_lists = lists

    def coverage_list(self, pos):
        return self._cov_lists[(int(pos[0]), int(pos[1]))]


def default_terrain():
    """The terrain used in all experiments: 100x100, 4 rectangular obstacles."""
    return Terrain(size=100, obstacles=[
        (30, 20, 45, 40),   # building block, upper middle-left
        (60, 55, 80, 75),   # large block, lower right
        (10, 60, 22, 78),   # wall, lower left
        (55, 10, 70, 22),   # small block, upper right
    ], base=(5, 5))
