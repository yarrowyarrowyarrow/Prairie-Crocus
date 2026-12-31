"""
tests/test_geometry.py — the one point-in-polygon test and the one ring area
(V3.93, C6 of the V3.90 plan), and the one way pieces of a line are joined
(V4.43, F387).

Until V3.93 thirteen modules carried a ray-casting test of their own and six a
shoelace sum. This holds what the shared ones promise (either axis order, open
or closed rings, holes, the sign of an area), and that no new copy of the
point-in-polygon loop grows back in ``src/``.
"""

import ast
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.geometry import (  # noqa: E402
    in_ring, join_lines, point_in_polygon, point_in_ring, ring_within,
    signed_area)

_SRC = Path(__file__).resolve().parent.parent / "src"

# An L, so a ray from some inside points crosses the boundary three times.
_L = [(0, 0), (4, 0), (4, 1), (1, 1), (1, 3), (0, 3)]
_INSIDE = [(0.5, 0.5), (3.5, 0.5), (0.5, 2.5)]
_OUTSIDE = [(2, 2), (5, 0.5), (-1, 1), (0.5, 3.5), (3, 1.5)]


class TheOneTest(unittest.TestCase):

    def test_inside_and_outside_an_l(self):
        for p in _INSIDE:
            self.assertTrue(in_ring(*p, _L), p)
        for p in _OUTSIDE:
            self.assertFalse(in_ring(*p, _L), p)

    def test_either_axis_order_so_long_as_they_agree(self):
        """Swap both the point and the ring, and the answer is the same: one
        function serves (x, y), (lat, lng) and (lng, lat)."""
        swapped = [(b, a) for a, b in _L]
        for a, b in _INSIDE + _OUTSIDE:
            self.assertEqual(in_ring(a, b, _L), in_ring(b, a, swapped))

    def test_open_or_closed_and_either_winding(self):
        closed = _L + [_L[0]]
        for ring in (closed, _L[::-1], closed[::-1]):
            for p in _INSIDE:
                self.assertTrue(in_ring(*p, ring), (p, ring))
            for p in _OUTSIDE:
                self.assertFalse(in_ring(*p, ring), (p, ring))

    def test_a_height_in_a_pair_is_ignored(self):
        self.assertTrue(in_ring(0.5, 0.5, [(x, y, 9.0) for x, y in _L]))

    def test_too_few_points_hold_nothing(self):
        for ring in ([], [(0, 0)], [(0, 0), (1, 1)]):
            self.assertFalse(in_ring(0, 0, ring))

    def test_geojson_order_and_holes(self):
        """GeoJSON rings are [lng, lat]; the point is (lat, lng)."""
        outer = [[-113.50, 53.54], [-113.48, 53.54], [-113.48, 53.56],
                 [-113.50, 53.56], [-113.50, 53.54]]
        hole = [[-113.495, 53.545], [-113.485, 53.545], [-113.485, 53.555],
                [-113.495, 53.555], [-113.495, 53.545]]
        self.assertTrue(point_in_ring(53.542, -113.499, outer))
        self.assertFalse(point_in_ring(-113.499, 53.542, outer))
        self.assertTrue(point_in_polygon(53.542, -113.499, [outer, hole]))
        self.assertFalse(point_in_polygon(53.55, -113.49, [outer, hole]))
        self.assertTrue(point_in_polygon(53.55, -113.49, [outer]))


class TheOneArea(unittest.TestCase):

    def test_an_l_and_its_sign(self):
        self.assertEqual(signed_area(_L), 6.0)
        self.assertEqual(signed_area(_L[::-1]), -6.0)
        self.assertEqual(signed_area(_L + [_L[0]]), 6.0)

    def test_a_generator_and_nothing(self):
        self.assertEqual(signed_area((x, y) for x, y in _L), 6.0)
        self.assertEqual(signed_area([]), 0.0)


def _toggles(loop: ast.AST) -> bool:
    """A ``name = not name`` anywhere in the loop."""
    for n in ast.walk(loop):
        if (isinstance(n, ast.Assign) and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name)
                and isinstance(n.value, ast.UnaryOp)
                and isinstance(n.value.op, ast.Not)
                and isinstance(n.value.operand, ast.Name)
                and n.value.operand.id == n.targets[0].id):
            return True
    return False


def _straddles(loop: ast.AST) -> bool:
    """``(a > b) != (c > d)``: an edge's ends on either side of a line."""
    for n in ast.walk(loop):
        if (isinstance(n, ast.Compare) and len(n.ops) == 1
                and isinstance(n.ops[0], ast.NotEq)
                and all(isinstance(s, ast.Compare)
                        for s in (n.left, n.comparators[0]))):
            return True
    return False


class TheOneJoin(unittest.TestCase):
    """``join_lines``: pieces ``((name, point), (name, point))`` into whole
    lines wherever their ends share a name, whichever way each runs."""

    @staticmethod
    def _chain(n, flip=()):
        """``n`` pieces along a line, point ``i`` named ``i``; the pieces
        whose index is in ``flip`` run backwards."""
        pieces = []
        for i in range(n):
            a, b = (i, (i, 0.0)), (i + 1, (i + 1, 0.0))
            pieces.append((b, a) if i in flip else (a, b))
        return pieces

    def test_pieces_end_to_start_make_one_line(self):
        lines = join_lines(self._chain(5))
        self.assertEqual(lines, [[(i, 0.0) for i in range(6)]])

    def test_pieces_running_either_way_still_make_one_line(self):
        lines = join_lines(self._chain(6, flip={1, 2, 4}))
        self.assertEqual(len(lines), 1)
        self.assertIn(lines[0], ([(i, 0.0) for i in range(7)],
                                 [(i, 0.0) for i in range(6, -1, -1)]))

    def test_a_ring_comes_back_with_its_first_point_last(self):
        corners = [(0, (0, 0)), (1, (1, 0)), (2, (1, 1)), (3, (0, 1))]
        pieces = [(corners[0], corners[1]), (corners[2], corners[1]),
                  (corners[2], corners[3]), (corners[0], corners[3])]
        lines = join_lines(pieces)
        self.assertEqual(len(lines), 1)
        self.assertEqual(len(lines[0]), 5)
        self.assertEqual(lines[0][0], lines[0][-1])

    def test_one_spot_under_two_names_stays_two_lines(self):
        """Two lines through one spot, each crossing it on its own edge: the
        name joins, never the point, so they neither fork nor merge."""
        spot = (5, 5)
        lines = join_lines([((0, (4, 4)), (1, spot)), ((1, spot), (2, (6, 6))),
                            ((3, (4, 6)), (4, spot)), ((4, spot), (5, (6, 4)))])
        self.assertEqual(sorted(len(l) for l in lines), [3, 3])

    def test_unrelated_pieces_stay_apart_and_nothing_is_nothing(self):
        self.assertEqual(len(join_lines([((0, (0, 0)), (1, (1, 1))),
                                         ((7, (9, 9)), (8, (10, 10)))])), 2)
        self.assertEqual(join_lines([]), [])


class NoCopyGrowsBack(unittest.TestCase):

    def test_one_ray_casting_loop_in_src(self):
        """A loop that asks whether an edge straddles a line and flips a flag
        when it does is a point-in-polygon test: ``src/geometry.py``'s.
        (A scanline fill or a segment-crossing test straddles but does not
        flip, so it passes.)"""
        found = []
        for path in sorted(_SRC.rglob("*.py")):
            if "__pycache__" in path.parts or path.name == "geometry.py":
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if (isinstance(node, (ast.For, ast.While))
                        and _straddles(node) and _toggles(node)):
                    found.append(f"{path.relative_to(_SRC.parent)}:"
                                 f"{node.lineno}")
        self.assertEqual(found, [], "use src.geometry.in_ring (any axis "
                                    "order) or point_in_ring (GeoJSON)")

    def test_the_guard_sees_a_copy(self):
        copy = ("def f(x, y, ring):\n"
                "    inside = False\n"
                "    for (x0, y0), (x1, y1) in zip(ring, ring[1:]):\n"
                "        if (y0 > y) != (y1 > y) and x < x0:\n"
                "            inside = not inside\n"
                "    return inside\n")
        loop = next(n for n in ast.walk(ast.parse(copy))
                    if isinstance(n, ast.For))
        self.assertTrue(_straddles(loop) and _toggles(loop))


class ThePartInAFrame(unittest.TestCase):
    """``ring_within`` (V5.11): the corner of a larger thing that a drawing's
    frame holds. The keyed plan named the house next door and put its number
    where the paper does not reach."""

    def test_all_of_it_some_of_it_none_of_it(self):
        square = [(1, 1), (3, 1), (3, 3), (1, 3), (1, 1)]
        self.assertAlmostEqual(abs(signed_area(ring_within(square, 9, 9))), 4)
        self.assertAlmostEqual(abs(signed_area(ring_within(square, 2, 9))), 2)
        self.assertAlmostEqual(abs(signed_area(ring_within(square, 2, 2))), 1)
        self.assertEqual(ring_within([(5, 5), (6, 5), (6, 6)], 4, 4), [])

    def test_a_ring_round_the_whole_frame_is_the_frame(self):
        around = [(-5, -5), (20, -5), (20, 20), (-5, 20)]
        inside = ring_within(around, 6, 4)
        self.assertAlmostEqual(abs(signed_area(inside)), 24)
        for x, y in inside:
            self.assertTrue(0 <= x <= 6 and 0 <= y <= 4)


if __name__ == "__main__":
    unittest.main()
