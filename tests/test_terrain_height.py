"""
tests/test_terrain_height.py — the ground under everything in the 3D scene.

`terrainHeightAt` (html/scene3d/02-plants.js) answers "how high is the ground
here?" for plants, flowers, wildlife, GLB structures, walk-mode footing, the bee
camera and the inspect card. One function, six callers, so a fault in it shows up
as six unrelated-looking bugs.

It had one: the cell indices were clamped to the grid but the interpolation
FRACTIONS were not, so a point outside the terrain bbox turned the bilinear blend
into a linear extrapolation and the ground climbed away into the sky. A tester
reported it as "some plants are flying in the air rather than being on the
ground" (V2.38).

Inside the grid it is ported to Python rather than driven through a browser, the
same way tests/test_pattern_placement.py ports the map's pattern geometry, with a
source guard below so the port cannot quietly drift from the JS it mirrors. Past
the grid the viewer's own function answers, under Node (V5.26, F563).
"""

import json
import os
import pathlib
import random
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import run_node, skip_without_node  # noqa: E402

_JS = (pathlib.Path(__file__).resolve().parent.parent
       / "html" / "scene3d" / "02-plants.js")


def terrain_height_at(scene_x, scene_y, t):
    """Port of the JS inside the grid. Keep behaviourally identical."""
    if not t or t["rows"] < 2 or t["cols"] < 2:
        return 0
    col = (scene_x - t["min_x"]) / (t["max_x"] - t["min_x"]) * (t["cols"] - 1)
    row = (t["max_y"] - scene_y) / (t["max_y"] - t["min_y"]) * (t["rows"] - 1)
    c0 = max(0, min(t["cols"] - 2, int(col // 1)))
    r0 = max(0, min(t["rows"] - 2, int(row // 1)))
    fc = min(1.0, max(0.0, col - c0))
    fr = min(1.0, max(0.0, row - r0))
    h = t["heights"]
    h00, h01 = h[r0][c0], h[r0][c0 + 1]
    h10, h11 = h[r0 + 1][c0], h[r0 + 1][c0 + 1]
    return (h00 * (1 - fc) + h01 * fc) * (1 - fr) + (h10 * (1 - fc) + h11 * fc) * fr


# A gentle north-facing slope: 2 m of fall over 100 m. Nothing exotic — this is
# an ordinary yard, which is the point.
_SLOPE = {"rows": 3, "cols": 3, "min_x": -50, "max_x": 50,
          "min_y": -50, "max_y": 50,
          "heights": [[2, 2, 2], [1, 1, 1], [0, 0, 0]]}


class TestInsideTheGrid(unittest.TestCase):
    def test_centre_interpolates(self):
        self.assertAlmostEqual(terrain_height_at(0, 0, _SLOPE), 1.0, places=6)

    def test_corners_are_exact(self):
        self.assertAlmostEqual(terrain_height_at(-50, 50, _SLOPE), 2.0, places=6)
        self.assertAlmostEqual(terrain_height_at(50, -50, _SLOPE), 0.0, places=6)

    def test_it_still_interpolates_between_samples(self):
        """The clamp must not flatten the terrain it exists to follow."""
        quarter = terrain_height_at(0, 25, _SLOPE)
        self.assertGreater(quarter, 1.0)
        self.assertLess(quarter, 2.0)


_STEEP = dict(_SLOPE, heights=[[40, 40, 40], [20, 20, 20], [0, 0, 0]])


def _lip(rows=33, cols=31, cell=3.0, seed=11):
    """A lot at the top of a bank, as the City's heights have it: 0 to 9 m of
    fall from west to east, and a hand's breadth or two of bumps everywhere."""
    rng = random.Random(seed)
    half_x, half_y = cell * (cols - 1) / 2, cell * (rows - 1) / 2
    return {"rows": rows, "cols": cols, "min_x": -half_x, "max_x": half_x,
            "min_y": -half_y, "max_y": half_y,
            "heights": [[round(-0.3 * c + rng.uniform(-0.25, 0.25), 2)
                         for c in range(cols)] for _ in range(rows)]}


_LIP = _lip()


def _from_the_viewer(asked):
    """``[(x, y, terrain name)]`` answered by the viewer's own landHeightAt."""
    src = _JS.read_text(encoding="utf-8")
    parts = [re.search(rf"^const {n}\b.*?;", src, re.S | re.M).group(0)
             for n in ("_GROUND_CELL_M", "_EDGES")]
    parts += [re.search(rf"^function {n}\(.*?^\}}", src, re.S | re.M).group(0)
              for n in ("_groundFiner", "landHeightAt", "_edgesOf", "_edgeMean",
                        "_linesRound", "heightPast")]
    grids = {"slope": _SLOPE, "steep": _STEEP, "lip": _LIP, "none": None,
             "one": {"rows": 1, "cols": 1}}
    return run_node("\n".join(parts) + f"""
const G = {json.dumps(grids)}, A = {json.dumps(asked)};
console.log(JSON.stringify(A.map(([x, y, g]) => landHeightAt(x, y, G[g]))));
""")


@skip_without_node
class TestOutsideTheGrid(unittest.TestCase):
    """The bug. Outside the bbox the height must settle to the nearest edge, not
    keep climbing along the last known slope."""

    def ask(self, *asked):
        return _from_the_viewer([list(a) for a in asked])

    def test_far_outside_does_not_fly(self):
        far = (10, 50, 200, 1000, 10_000)
        for metres, h in zip(far, self.ask(*((0, 50 + m, "slope") for m in far))):
            with self.subTest(metres=metres):
                self.assertAlmostEqual(
                    h, 2.0, places=6,
                    msg=f"{metres} m outside the grid returned {h:.1f} m — "
                        f"the ground is extrapolating again")

    def test_the_other_three_sides_too(self):
        south, west, east = self.ask((0, -1000, "slope"), (-1000, 0, "slope"),
                                     (1000, 0, "slope"))
        self.assertAlmostEqual(south, 0.0, places=6)
        self.assertAlmostEqual(west, 1.0, places=6)
        self.assertAlmostEqual(east, 1.0, places=6)

    def test_past_a_corner_it_is_the_corners_height(self):
        ne, sw = self.ask((9e3, 9e3, "slope"), (-9e3, -9e3, "slope"))
        self.assertAlmostEqual(ne, 2.0, places=6)
        self.assertAlmostEqual(sw, 0.0, places=6)

    def test_a_steeper_grid_still_settles(self):
        """The failure scaled with slope, so a steep grid is the harder case."""
        self.assertAlmostEqual(self.ask((0, 5000, "steep"))[0], 40.0, places=6)

    def test_no_terrain_is_ground_level(self):
        self.assertEqual(self.ask((0, 0, "none"), (0, 0, "one")), [0, 0])

    def test_it_never_leaves_the_edges_own_heights(self):
        """Nothing is invented out there: no higher than the edge's highest
        place and no lower than its lowest (P9)."""
        h, m = _LIP["heights"], _LIP["max_x"]
        edge = h[0] + h[-1] + [r[0] for r in h] + [r[-1] for r in h]
        out = self.ask(*((d * m, e * m, "lip") for d in (-30, -4, -1.2, 1.1, 2, 9)
                         for e in (-20, -3, -1.3, -0.5, 0, 0.7, 1.4, 6)))
        self.assertGreaterEqual(min(out), min(edge) - 1e-6)
        self.assertLessEqual(max(out), max(edge) + 1e-6)

    def test_nothing_jumps_at_the_edge(self):
        m, n = _LIP["max_x"], _LIP["max_y"]
        for d in (0.001, 0.3):
            pairs = [((m, y), (m + d, y)) for y in range(-45, 46, 7)]
            pairs += [((x, n), (x, n + d)) for x in range(-42, 43, 7)]
            got = self.ask(*((x, y, "lip") for p in pairs for x, y in p))
            for (at, _), a, b in zip(pairs, got[::2], got[1::2]):
                with self.subTest(at=at, past=d):
                    self.assertLess(abs(a - b), 0.03 if d > 0.1 else 1e-3)

    def test_the_bumps_of_the_edge_are_no_furrows_to_the_horizon(self):
        """F563: carried straight out, every bump of a bank's lip was a furrow a
        kilometre and a half long, and the trees behind a park stood before a
        fan of them. The far ground keeps the edge's broad lie, not its bumps."""
        def bends(past):
            """How sharply the ground bends from one metre to the next, along
            a line that far past the east edge."""
            x = _LIP["max_x"] + past
            h = self.ask(*((x, y, "lip") for y in range(-46, 47)))
            return sum(abs(a - 2 * b + c) for a, b, c in zip(h, h[1:], h[2:]))
        at_the_edge = bends(0)
        self.assertGreater(at_the_edge, 1, "these heights have no bumps to carry")
        self.assertLess(bends(8), 0.35 * at_the_edge)
        self.assertLess(bends(45), 0.08 * at_the_edge)
        self.assertLess(bends(600), 0.02 * at_the_edge)


class TestPortMatchesTheJs(unittest.TestCase):
    """Source guard: this file is only worth anything while it mirrors the JS."""

    @classmethod
    def setUpClass(cls):
        src = _JS.read_text(encoding="utf-8")
        # The bilinear sample is landHeightAt since V5.12; groundHeightAt adds
        # the yard's own dips and rises to it (02n-lie.js, siteShapeAt) and
        # terrainHeightAt a raised bed's soil (02d-kinds.js, siteRiseAt).
        start = src.index("function landHeightAt(")
        cls.fn = src[start:src.index("\n}", start)]

    def test_both_fractions_are_clamped(self):
        for name in ("fc", "fr"):
            m = re.search(rf"const {name} = (.+?);", self.fn)
            self.assertIsNotNone(m, f"{name} not found — did the JS change shape?")
            expr = m.group(1)
            self.assertIn("Math.min(1", expr.replace(" ", ""),
                          f"{name} is no longer clamped: {expr!r}")
            self.assertIn("Math.max(0", expr.replace(" ", ""),
                          f"{name} is no longer clamped: {expr!r}")

    def test_the_cell_indices_are_still_clamped(self):
        self.assertIn("Math.min(t.cols - 2", self.fn)
        self.assertIn("Math.min(t.rows - 2", self.fn)

    def test_every_caller_goes_through_this_one_function(self):
        """Six surfaces depend on it; a hand-rolled second copy would drift."""
        base = _JS.parent
        callers = [p.name for p in sorted(base.glob("*.js"))
                   if "terrainHeightAt(" in p.read_text(encoding="utf-8")]
        self.assertGreaterEqual(len(callers), 5, callers)
        for fn in ("terrainHeightAt", "groundHeightAt", "landHeightAt"):
            defs = [p.name for p in sorted(base.glob("*.js"))
                    if f"function {fn}(" in p.read_text(encoding="utf-8")]
            self.assertEqual(defs, ["02-plants.js"],
                             f"{fn} is defined in more than one place: {defs}")


if __name__ == "__main__":
    unittest.main()
