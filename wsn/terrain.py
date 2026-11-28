"""Terrain: 2D grid, obstacles, line-of-sight, distances (member 1).

The terrain is a square grid, origin at the lower left (x to the right, y up).
Obstacles are axis-aligned rectangles that block both sensing and
communication line-of-sight (LoS). Sensors sit on integer grid cells.
LoS between two cells is checked by sampling the segment between them
(4 samples per cell, rounded half up) and testing whether any sample lies in an
obstacle cell. The endpoints are put in a fixed order first, so los(p, q) is
always equal to los(q, p).
"""
import math
import numpy as np


class Terrain:
    def __init__(self, size=100, obstacles=None, base=(5, 5), name="default"):
        self.size = size
        self.name = name
        self.base = (int(base[0]), int(base[1]))
        # obstacles: list of (x0, y0, x1, y1), inclusive lower / exclusive upper
        self.obstacles = obstacles or []
        self._blocked = np.zeros((size, size), dtype=bool)
        for (x0, y0, x1, y1) in self.obstacles:
            self._blocked[y0:y1, x0:x1] = True
        if self.in_obstacle(*self.base):
            raise ValueError("base station inside an obstacle")
        self._cov_lists = None
        self._rs = None
        self._los_cache = {}
        self._free = None

    def in_obstacle(self, x, y):
        x, y = int(x), int(y)
        if not (0 <= x < self.size and 0 <= y < self.size):
            return True
        return bool(self._blocked[y, x])

    def free_cells(self):
        if self._free is None:
            self._free = [(x, y) for y in range(self.size) for x in range(self.size)
                          if not self._blocked[y, x]]
        return self._free

    def n_free(self):
        return int((~self._blocked).sum())

    @staticmethod
    def dist(p, q):
        return math.hypot(p[0] - q[0], p[1] - q[1])

    def los(self, p, q):
        """True if the straight segment p-q crosses no obstacle cell."""
        p = (int(p[0]), int(p[1]))
        q = (int(q[0]), int(q[1]))
        if p > q:
            p, q = q, p
        key = (p, q)
        hit = self._los_cache.get(key)
        if hit is not None:
            return hit
        steps = max(abs(q[0] - p[0]), abs(q[1] - p[1])) * 4 + 1
        t = np.arange(steps + 1) / steps
        xs = np.floor(p[0] + t * (q[0] - p[0]) + 0.5).astype(int)
        ys = np.floor(p[1] + t * (q[1] - p[1]) + 0.5).astype(int)
        ok = not bool(self._blocked[ys, xs].any())
        self._los_cache[key] = ok
        return ok

    def precompute_coverage(self, rs):
        """For every free cell, the indices of cells a sensor there covers.

        A cell is covered when it is within rs and has LoS to the sensor.
        Every free cell covers itself, so every free cell is coverable and
        100% coverage is always reachable in principle.
        """
        self._rs = rs
        lists = {}
        r = int(math.ceil(rs))
        free = self.free_cells()
        for (x, y) in free:
            cells = []
            for yy in range(max(0, y - r), min(self.size, y + r + 1)):
                for xx in range(max(0, x - r), min(self.size, x + r + 1)):
                    if self._blocked[yy, xx]:
                        continue
                    if math.hypot(xx - x, yy - y) <= rs and self.los((x, y), (xx, yy)):
                        cells.append(yy * self.size + xx)
            lists[(x, y)] = np.array(cells, dtype=np.int32)
        self._cov_lists = lists
        self._los_cache.clear()

    def coverage_list(self, pos):
        return self._cov_lists[(int(pos[0]), int(pos[1]))]


def default_terrain():
    """Terrain A, used for the main experiment: 100x100, 4 rectangular obstacles."""
    return Terrain(size=100, name="A (4 blocks)", obstacles=[
        (30, 20, 45, 40),   # block, lower middle-left
        (60, 55, 80, 75),   # large block, upper right
        (10, 60, 22, 78),   # wall, upper left
        (55, 10, 70, 22),   # small block, lower right
    ], base=(5, 5))


def corridor_terrain():
    """Terrain B: three long walls with gaps (corridor-like, strong shadows)."""
    return Terrain(size=100, name="B (corridors)", obstacles=[
        (25, 0, 30, 70),
        (50, 30, 55, 100),
        (75, 0, 80, 70),
    ], base=(5, 5))


def scattered_terrain():
    """Terrain C: ten small scattered blocks."""
    return Terrain(size=100, name="C (scattered)", obstacles=[
        (15, 15, 25, 25), (40, 10, 48, 18), (70, 15, 80, 25),
        (10, 45, 18, 55), (35, 40, 45, 50), (60, 45, 68, 55),
        (85, 45, 93, 55), (20, 75, 30, 85), (50, 75, 60, 85),
        (75, 78, 85, 88),
    ], base=(5, 5))


TERRAINS = {"A": default_terrain, "B": corridor_terrain, "C": scattered_terrain}
