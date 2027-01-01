"""
tests/test_scene_roofs.py: the roof over a house that is more than one
rectangle (V5.13, F465; src/scene_roofs.py).

Every house with its garage in front stood in the 3D under a flat roof. What is
held here: an outline as the map or the City gives it is squared up, or refused;
a hipped roof is the exact one; there is no hole in any roof, and two faces that
meet share whole edges (the caps, the boards and the snow's rim are found by
them); every eave says which way is out; a gable stands on its wall; and the
viewer reads the faces as Python does.
"""

from __future__ import annotations

import json
import math
import os
import random
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import scene_roofs as R, scene_site as S          # noqa: E402
from src.geometry import in_ring, signed_area              # noqa: E402
from tests._support import run_node, skip_without_node     # noqa: E402

_SITE = (Path(__file__).resolve().parents[1] / "html" / "scene3d"
         / "02c-site.js")

#: Houses as they stand in Edmonton, against the clock, metres.
HOUSES = {
    "a box": [[0, 0], [12, 0], [12, 8], [0, 8]],
    "an L": [[0, -5], [5, -5], [5, 0], [12, 0], [12, 8], [0, 8]],
    "a garage in front": [[1, -6], [7, -6], [7, 0], [11, 0], [11, 9], [0, 9],
                          [0, 0], [1, 0]],
    "a T": [[0, 0], [4, 0], [4, -5], [9, -5], [9, 0], [14, 0], [14, 8],
            [0, 8]],
    "a Z": [[0, 0], [8, 0], [8, 4], [12, 4], [12, 12], [4, 12], [4, 8],
            [0, 8]],
    "a U": [[0, 0], [14, 0], [14, 12], [10, 12], [10, 6], [4, 6], [4, 12],
            [0, 12]],
    "a garage in line": [[0, 0], [12, 0], [12, 1], [18, 1], [18, 7], [12, 7],
                         [12, 8], [0, 8]],
    "twelve corners": [[0, 0], [3, 0], [3, -1.2], [7, -1.2], [7, 0], [13, 0],
                       [13, 5], [15, 5], [15, 10], [6, 10], [6, 12], [0, 12]],
}


def _turned(ring, deg, dx=3.0, dy=-2.0):
    a = math.radians(deg)
    return [[x * math.cos(a) - y * math.sin(a) + dx,
             x * math.sin(a) + y * math.cos(a) + dy] for x, y in ring]


def _own(ring, x, y):
    """A point in the house's own axes."""
    turn, _corners = R.squared(ring)
    c, s = math.cos(turn), math.sin(turn)
    return x * c + y * s, -x * s + y * c


def _off_the_walls(corners, u, v):
    """How far a point in a squared outline is from its nearest wall, along
    either axis: the exact hipped roof is its pitch times this."""
    return min(max(max(min(au, bu) - u, u - max(au, bu), 0.0),
                   max(min(av, bv) - v, v - max(av, bv), 0.0))
               for (au, av), (bu, bv) in zip(corners,
                                             corners[1:] + corners[:1]))


def _points_in(ring, n, seed=4):
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    rnd, out = random.Random(seed), []
    while len(out) < n:
        x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
        if in_ring(x, y, ring):
            out.append((x, y))
    return out


class TheOutline(unittest.TestCase):

    def test_an_outline_off_a_map_is_squared_up(self):
        """Corners a hand's breadth out, a wall in two pieces, a jog of 30 cm."""
        rough = [[0.06, -5.0], [5.0, -4.93], [5.05, 0.04], [9.0, 0.0],
                 [9.02, 0.3], [12.0, 0.27], [11.95, 8.0], [6.0, 8.06],
                 [0.0, 7.98]]
        for deg in (0, 17, -38, 90):
            turn, corners = R.squared(_turned(rough, deg))
            self.assertEqual(len(corners), 6, deg)
            for (au, av), (bu, bv) in zip(corners, corners[1:] + corners[:1]):
                self.assertTrue(abs(au - bu) < 1e-9 or abs(av - bv) < 1e-9)
            self.assertAlmostEqual(signed_area(corners), 121.0, delta=4.0)

    def test_the_way_round_and_the_closing_corner_do_not_matter(self):
        ring = _turned(HOUSES["a garage in front"], 23)
        there = R.squared(ring)[1]
        for other in (ring[::-1], ring + [ring[0]]):
            self.assertAlmostEqual(signed_area(R.squared(other)[1]),
                                   signed_area(there))
            self.assertEqual(len(R.squared(other)[1]), 8)

    def test_a_cut_corner_and_a_bay(self):
        cut = [[0, 0], [11, 0], [12, 1], [12, 8], [0, 8]]
        self.assertEqual(len(R.squared(cut)[1]), 4, "the walls run on and meet")
        bay = [[0, 0], [4, 0], [5, -1], [8, -1], [9, 0], [12, 0], [12, 8],
               [0, 8]]
        _turn, corners = R.squared(bay)
        self.assertEqual(len(corners), 8, "its slanting sides are square steps")
        self.assertAlmostEqual(signed_area(corners), 100.0, delta=0.2)

    def test_what_is_no_house_is_refused(self):
        round_ = [[6 * math.cos(a / 8 * math.pi), 6 * math.sin(a / 8 * math.pi)]
                  for a in range(16)]
        for name, ring in {
                "round": round_, "six-sided": round_[::3][:6],
                "a kite": [[0, 0], [10, 1], [11, 9], [-2, 7]],
                "a triangle": [[0, 0], [8, 0], [4, 7]],
                "a sail": [[0, 0], [12, 0], [12, 3], [0, 11]],
                "nothing": [], "a line": [[0, 0], [5, 0], [10, 0], [2, 0]],
        }.items():
            self.assertIsNone(R.over(ring, form="hip", pitch=0.5), name)

    def test_a_building_too_wide_for_a_house_is_refused(self):
        hall = [[0, 0], [40, 0], [40, 22], [20, 22], [20, 30], [0, 30]]
        self.assertIsNone(R.over(hall, form="gable", pitch=0.42))


class TheRoof(unittest.TestCase):

    def _each(self):
        for name, ring in HOUSES.items():
            for deg in (0, 23):
                yield name, deg, _turned(ring, deg)

    def test_a_hipped_roof_is_the_exact_one(self):
        """Everywhere as high as its pitch times how far in from the nearest
        wall it is: every side falls, and the valleys come where they must."""
        for name, deg, ring in self._each():
            roof = R.over(ring, form="hip", pitch=0.5)
            _turn, corners = R.squared(ring)
            for x, y in _points_in(ring, 150):
                u, v = _own(ring, x, y)
                self.assertAlmostEqual(
                    R.height_at(roof, x, y),
                    0.5 * _off_the_walls(corners, u, v), delta=0.002,
                    msg=(name, deg, x, y))

    def test_no_roof_has_a_hole_and_none_is_under_its_walls(self):
        for name, deg, ring in self._each():
            for form in ("hip", "gable"):
                roof = R.over(ring, form=form, pitch=0.42)
                self.assertEqual(roof["form"], form)
                highest = 0.0
                for x, y in _points_in(ring, 200, 9):
                    h = R.height_at(roof, x, y)
                    self.assertIsNotNone(h, (name, form, deg, x, y))
                    self.assertGreater(h, -0.002, (name, form, deg))
                    highest = max(highest, h)
                self.assertLessEqual(highest, roof["rise_m"] + 0.006)
                self.assertAlmostEqual(
                    max(p[2] for f in roof["faces"] for p in f),
                    roof["rise_m"], delta=0.006)

    def test_two_faces_that_meet_share_whole_edges(self):
        """An edge of one face alone is the roof's rim: an eave, or up a
        gable. Were half an edge shared, a cap or the snow's lip would run
        along the other half in the middle of the roof. (Three meet only where
        a gable's wall comes down on another part's roof.)"""
        for name, deg, ring in self._each():
            for form in ("hip", "gable"):
                roof = R.over(ring, form=form, pitch=0.5)
                seen = Counter()
                for face in roof["faces"]:
                    self.assertGreater(signed_area(face), 0, (name, form))
                    for p, q in zip(face, face[1:] + face[:1]):
                        seen[tuple(sorted((tuple(p), tuple(q))))] += 1
                self.assertLessEqual(max(seen.values()),
                                     3 if form == "gable" else 2, name)
                for (p, q), n in seen.items():
                    if n == 2:
                        continue
                    level = abs(p[2] - roof["eave_m"]) < 0.004 \
                        and abs(q[2] - roof["eave_m"]) < 0.004
                    if n == 1 and level:
                        continue
                    self.assertEqual(form, "gable", (name, deg, p, q))
                    self.assertTrue(self._up_a_gable(roof, p, q),
                                    (name, deg, p, q))

    @staticmethod
    def _up_a_gable(roof, p, q) -> bool:
        """Whether an edge is of what stands out past a gable's wall: along
        it, the overhang out, or the end of it, where that wall rises out of
        another part's roof."""
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        for a, b, _top in roof["ends"]:
            run = math.hypot(b[0] - a[0], b[1] - a[1])
            off = abs((mx - a[0]) * (b[1] - a[1])
                      - (my - a[1]) * (b[0] - a[0])) / run
            if off < R.OVERHANG_M + 0.01:
                return True
        return False

    def test_an_eave_is_level_and_says_which_way_is_out(self):
        for name, deg, ring in self._each():
            for form in ("hip", "gable"):
                roof = R.over(ring, form=form, pitch=0.5)
                self.assertGreaterEqual(len(roof["eaves"]), 2)
                for ax, ay, bx, by, nx, ny in roof["eaves"]:
                    mx, my = (ax + bx) / 2, (ay + by) / 2
                    self.assertAlmostEqual(math.hypot(nx, ny), 1.0, 3)
                    self.assertIsNone(
                        R.height_at(roof, mx + 0.05 * nx, my + 0.05 * ny),
                        (name, form, deg))
                    self.assertAlmostEqual(
                        R.height_at(roof, mx - 0.01 * nx, my - 0.01 * ny),
                        roof["eave_m"], delta=0.012)
                    # And the wall is the overhang in from it.
                    self.assertFalse(in_ring(mx - 0.3 * nx, my - 0.3 * ny, ring))
                    self.assertTrue(in_ring(mx - 0.6 * nx, my - 0.6 * ny, ring),
                                    (name, form, deg))

    def test_a_hipped_roof_has_an_eave_along_every_wall(self):
        ring = HOUSES["a garage in front"]
        roof = R.over(ring, form="hip", pitch=0.5)
        self.assertEqual(roof["ends"], [])
        self.assertEqual(len(roof["eaves"]), len(ring))

    def test_a_gable_stands_on_its_wall_and_reaches_its_ridge(self):
        ring = HOUSES["a garage in front"]
        roof = R.over(ring, form="gable", pitch=0.5)
        # The house is 11 by 9, its garage 6 wide: two ends of its own and the
        # garage's one, which is lower.
        self.assertEqual(len(roof["ends"]), 3)
        tops = sorted(top[2] for _a, _b, top in roof["ends"])
        self.assertEqual(tops, [1.5, 2.25, 2.25])
        for a, b, top in roof["ends"]:
            self.assertEqual((a[2], b[2]), (0.0, 0.0))
            for x, y, _h in (a, b):
                self.assertTrue(any(math.hypot(x - c[0], y - c[1]) < 0.01
                                    for c in ring), "from corner to corner")
            self.assertAlmostEqual(top[2], R.height_at(
                roof, *(top[k] * 0.98 + 0.02 * [5.5, 4.5][k] for k in (0, 1))),
                delta=0.08)

    def test_a_gables_wall_faces_out_even_from_another_parts_roof(self):
        """A Z has two houses side by side, half past each other: the end of
        each stands half over the other's roof. Wound the wrong way it was
        not drawn, and the sky was seen through it (V5.13)."""
        for name, deg, ring in self._each():
            roof = R.over(ring, form="gable", pitch=0.5)
            for a, b, top in roof["ends"]:
                run = math.hypot(b[0] - a[0], b[1] - a[1])
                nx, ny = (b[1] - a[1]) / run, -(b[0] - a[0]) / run
                self.assertAlmostEqual(R.height_at(
                    roof, top[0] - 0.7 * nx, top[1] - 0.7 * ny), top[2],
                    delta=0.36, msg=(name, deg))
                past = R.height_at(roof, top[0] + 0.7 * nx, top[1] + 0.7 * ny)
                self.assertTrue(past is None or past < top[2] - 0.3,
                                (name, deg, past, top))
        self.assertEqual(len(R.over(HOUSES["a Z"], form="gable",
                                    pitch=0.5)["ends"]), 4)

    def test_a_gable_within_a_wider_one_is_no_second_wall(self):
        """The strip through a house and its garage ends where the house's
        own, wider gable stands."""
        roof = R.over(HOUSES["a garage in line"], form="gable", pitch=0.5)
        west = [top[2] for _a, _b, top in roof["ends"] if top[0] == 0.0]
        self.assertEqual(west, [2.0])

    def test_a_wing_has_a_lower_ridge(self):
        ring = HOUSES["a garage in front"]
        for form in ("hip", "gable"):
            roof = R.over(ring, form=form, pitch=0.5)
            house = max(R.height_at(roof, x, 4.5) for x in (3.0, 5.5, 8.0))
            garage = R.height_at(roof, 4.0, -2.9)
            self.assertAlmostEqual(house, 2.25, delta=0.01)
            self.assertAlmostEqual(garage, 1.5, delta=0.06)

    def test_the_ridge_runs_as_the_survey_saw_it(self):
        """Told only where the main part is near enough square that it could
        run either way; a long house keeps its ridge the long way."""
        ring = HOUSES["a garage in front"]
        east = R.over(ring, form="gable", pitch=0.5, ridge_deg=90.0)
        north = R.over(ring, form="gable", pitch=0.5, ridge_deg=0.0)
        self.assertAlmostEqual(R.height_at(east, 1.0, 4.5), 2.25, delta=0.01)
        self.assertLess(R.height_at(north, 1.0, 4.5), 0.6)
        long = [[0, 0], [16, 0], [16, 7], [3, 7], [3, 8.5], [0, 8.5]]
        roof = R.over(long, form="gable", pitch=0.5, ridge_deg=0.0)
        self.assertAlmostEqual(R.height_at(roof, 12.0, 3.5), 1.75, delta=0.01)

    def test_a_bearing_turns_with_the_house(self):
        ring = HOUSES["a garage in front"]
        for deg in (0, 30, 75):
            turned = _turned(ring, deg, 0, 0)
            # Turned against the clock, a ridge running east bears less.
            roof = R.over(turned, form="gable", pitch=0.5,
                          ridge_deg=(90.0 - deg) % 180)
            x, y = _turned([[1.0, 4.5]], deg, 0, 0)[0]
            self.assertAlmostEqual(R.height_at(roof, x, y), 2.25, delta=0.01)

    def test_its_rise_is_what_was_measured_and_no_more_than_may_be(self):
        ring = HOUSES["an L"]
        self.assertEqual(R.over(ring, form="hip", rise_m=1.6)["rise_m"], 1.6)
        self.assertEqual(R.over(ring, form="hip", rise_m=1.6,
                                most_rise_m=1.1)["rise_m"], 1.1)
        self.assertIsNone(R.over(ring, form="hip", rise_m=1.6,
                                 most_rise_m=0.2), "that is a flat one")
        self.assertIsNone(R.over(ring, form="hip"), "nothing said how steep")

    def test_it_is_worked_out_once(self):
        ring = _turned(HOUSES["an L"], 11)
        self.assertIs(R.over(ring, form="hip", rise_m=1.6),
                      R.over([list(p) for p in ring], form="hip", rise_m=1.6))
        self.assertTrue(json.dumps(R.over(ring, form="hip", rise_m=1.6)))


class TheRoofOfALowPart(unittest.TestCase):
    """A garage or a porch lower in the wall than its house (V5.36, F579)."""

    BOX = (1.0, -7.0, 6.0, -1.0)

    def _each(self):
        for falls in (("v0",), ("u0", "u1"), ("v0", "u1"), ("u0", "u1", "v0"),
                      ("u1", "v0", "v1")):
            # How far it goes on past each side: an eave's width, and at the
            # back, where the house is, in under the house's own roof.
            back = 0.4 if "v1" in falls else -0.5
            yield falls, R.of_part(self.BOX, 0.4, falls, 1.6,
                                   (0.4, 0.4, 0.4, back))

    def _high(self, falls, u, v):
        u0, v0, u1, v1 = self.BOX
        off = {"u0": u - u0, "u1": u1 - u, "v0": v - v0, "v1": v1 - v}
        in_m = R.reach_in(u1 - u0, v1 - v0, falls)
        return min(off[s] for s in falls) * 1.6 / in_m

    def _at(self, u, v):
        return (u * math.cos(0.4) - v * math.sin(0.4),
                u * math.sin(0.4) + v * math.cos(0.4))

    def test_it_rises_from_the_sides_it_falls_to_and_has_no_hole(self):
        for falls, roof in self._each():
            highest = 0.0
            for i in range(41):
                for k in range(41):
                    u, v = 0.65 + 5.7 * i / 40, -7.35 + 6.7 * k / 40
                    up = R.height_at(roof, *self._at(u, v))
                    self.assertIsNotNone(up, (falls, u, v))
                    self.assertAlmostEqual(up, self._high(falls, u, v), 2)
                    if 1 <= u <= 6 and -7 <= v <= -1:
                        highest = max(highest, up)
            self.assertAlmostEqual(highest, roof["rise_m"], delta=0.15)
            self.assertLessEqual(highest, roof["rise_m"] + 1e-6)

    def test_a_wall_goes_up_to_it_where_it_does_not_fall(self):
        """Of three corners or four; and none at the back, in the house."""
        sides = {"u0": (1, None), "u1": (6, None), "v0": (None, -7)}
        corners = {}
        for falls, roof in self._each():
            want = [s for s in ("u0", "u1", "v0") if s not in falls]
            self.assertEqual(len(roof["ends"]), len(want), falls)
            for side, end in zip(want, roof["ends"]):
                corners[falls, side] = len(end)
                own = [(x * math.cos(0.4) + y * math.sin(0.4),
                        -x * math.sin(0.4) + y * math.cos(0.4), h)
                       for x, y, h in end]
                at, other = sides[side]
                for u, v, h in own:
                    self.assertAlmostEqual(u if at is not None else v,
                                           at if at is not None else other, 3)
                    if h > 0.01:
                        self.assertAlmostEqual(h, self._high(falls, u, v), 2)
                # Against the clock as one stands before it.
                out = {"u0": (-1, 0), "u1": (1, 0), "v0": (0, -1)}[side]
                flat = [(u * -out[1] + v * out[0], h) for u, v, h in own]
                self.assertGreater(signed_area(flat), 0.3, (falls, side))
        self.assertEqual(corners, {
            (("v0",), "u0"): 3, (("v0",), "u1"): 3,
            (("u0", "u1"), "v0"): 3, (("v0", "u1"), "u0"): 4,
            (("u1", "v0", "v1"), "u0"): 3})

    def test_it_has_an_eave_along_each_side_it_falls_to(self):
        for falls, roof in self._each():
            self.assertEqual(len(roof["eaves"]), len(falls), falls)
            for ax, ay, bx, by, nx, ny in roof["eaves"]:
                mid = ((ax + bx) / 2 + nx * 0.1, (ay + by) / 2 + ny * 0.1)
                self.assertIsNone(R.height_at(roof, *mid), falls)
            self.assertLess(roof["eave_m"], 0)

    def test_where_another_is_the_higher_it_ends(self):
        """Two that lie over each other: one of them everywhere, and where they
        meet both are as high."""
        ours, theirs = ((0, -4, 6, 0), ("v0",), 1.5), ((-5, -8, 2, 0),
                                                       ("u0", "u1"), 1.5)
        past = (0.4, 0.4, 0.4, -0.3)
        plan = lambda b: (b[0] - .4, b[1] - .4, b[2] + .4, b[3] + .3)  # noqa: E731
        one = R.of_part(ours[0], 0.0, ours[1], ours[2], past,
                        ((plan(theirs[0]), R.slopes(*theirs)),))
        two = R.of_part(theirs[0], 0.0, theirs[1], theirs[2], past,
                        ((plan(ours[0]), R.slopes(*ours)),))
        both = 0
        for i in range(81):
            for k in range(41):
                x, y = -0.35 + 2.7 * i / 80, -4.35 + 4.3 * k / 40
                up = [R.height_at(r, x, y) for r in (one, two)]
                self.assertTrue(any(u is not None for u in up), (x, y))
                if None not in up:
                    both += 1
                    self.assertAlmostEqual(*up, delta=0.03)
        self.assertLess(both, 81 * 41 * 0.04)

    def test_a_flat_one_is_flat(self):
        for box, rise in (((0, 0, 0.6, 4), 1.0), (self.BOX, 0.1)):
            self.assertEqual(R.of_part(box, 0.0, ("u0", "u1"), rise,
                                       (0.4,) * 4), {"form": "flat"})
            self.assertEqual(R.slopes(box, ("u0", "u1"), rise), ())


class TheBuildings(unittest.TestCase):
    """What ``scene_site`` gives the viewer (``roof_for``)."""

    def test_a_house_of_several_parts_is_never_taller_than_recorded(self):
        for name, ring in HOUSES.items():
            for height in (3.4, 4.6, 6.5, 8.6):
                roof = S.roof_for(ring, height)
                self.assertEqual(roof["form"], "gable", (name, height))
                self.assertGreaterEqual(height - roof["rise_m"],
                                        S.GABLE_MIN_WALL_M - 0.01)
                self.assertLessEqual(roof["rise_m"],
                                     height * S.GABLE_MAX_SHARE + 0.01)
        self.assertEqual(S.roof_for(HOUSES["an L"], 2.4), {"form": "flat"})

    def test_what_the_survey_saw_comes_first(self):
        ring = HOUSES["a garage in front"]
        saw = {"roof_form": "hip", "roof_ridge_deg": 90.0, "roof_rise_m": 1.5}
        roof = S.roof_for(ring, 8.6, saw)
        self.assertEqual((roof["form"], roof["rise_m"]), ("hip", 1.5))
        self.assertEqual(S.roof_for(ring, 8.6, {"roof_form": "flat"}),
                         {"form": "flat"})
        unsure = S.roof_for(ring, 8.6, {"roof_form": "gable"})
        self.assertAlmostEqual(unsure["rise_m"], S.GABLE_PITCH * 4.5, 2)

    def test_what_a_person_called_a_shed_keeps_a_sheds_roof(self):
        self.assertEqual(S.roof_for(HOUSES["an L"], 3.4, shed=True),
                         {"form": "flat"})


class TheViewer(unittest.TestCase):

    def setUp(self):
        self.js = _SITE.read_text(encoding="utf-8")

    def _function(self, name):
        start = self.js.index("function %s(" % name)
        return self.js[start:self.js.index("\n}\n", start) + 3]

    def test_its_overhang_is_the_viewers(self):
        said = re.search(r"_ROOF_OVERHANG_M = ([0-9.]+)", self.js).group(1)
        self.assertEqual(float(said), R.OVERHANG_M)

    @skip_without_node
    def test_a_sheet_is_turned_only_when_that_brings_it_out(self):
        house = (_SITE.parent / "02q-house.js").read_text(encoding="utf-8")
        kinds = (_SITE.parent / "02d-kinds.js").read_text(encoding="utf-8")

        def cut(js, name):
            start = js.index("function %s(" % name)
            return js[start:js.index("\n}\n", start) + 3]
        roof = R.over(HOUSES["a Z"], form="gable", pitch=0.5)
        got = run_node(cut(kinds, "_inRing") + cut(house, "_hsFacesIn") + """
const ring = %s, at = ([x, y, h]) => ({ x, y: h, z: -y });
const out = [];
for (const end of %s) for (const way of [1, -1]) {
  const v = (way > 0 ? end : [...end].reverse()).map(at), a = v[0], b = v[1], c = v[2];
  const e = [b.x - a.x, b.y - a.y, b.z - a.z], f = [c.x - a.x, c.y - a.y, c.z - a.z];
  const n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], l = Math.hypot(...n);
  out.push(_hsFacesIn(v, { x: n[0] / l, y: n[1] / l, z: n[2] / l }, ring));
}
console.log(JSON.stringify(out));""" % (json.dumps(HOUSES["a Z"]),
                                        json.dumps(roof["ends"])))
        self.assertEqual(got[::2], [False] * 4, "as they are wound, they face out")
        self.assertIn(True, got[1::2], "one on the outside is turned back out")

    @skip_without_node
    def test_it_reads_the_faces_as_python_does(self):
        rnd = random.Random(2)
        roof = R.over(_turned(HOUSES["twelve corners"], 23), form="gable",
                      pitch=0.5)
        at = [(rnd.uniform(-6, 18), rnd.uniform(-6, 18)) for _ in range(300)]
        got = run_node(self._function("roofFacesAt") + "\nconst faces = %s;\n"
                       "console.log(JSON.stringify(%s.map(([x, y]) =>"
                       " roofFacesAt(faces, x, y))));"
                       % (json.dumps(roof["faces"]), json.dumps(at)))
        on = 0
        for (x, y), theirs in zip(at, got):
            ours = R.height_at(roof, x, y)
            self.assertEqual(ours is None, theirs is None, (x, y))
            if ours is not None:
                self.assertAlmostEqual(ours, theirs, 9)
                on += 1
        self.assertGreater(on, 80)

    @skip_without_node
    def test_it_draws_every_face_and_hangs_the_troughs_under_the_edge(self):
        ring = HOUSES["a garage in front"]
        roof = R.over(ring, form="hip", pitch=0.5)
        sizes = "".join(re.search(r"\b%s = [0-9.]+" % n, self.js).group(0) + ";"
                        for n in ("_ROOF_OVERHANG_M", "_TROUGH", "_DRIP"))
        got = run_node("let _EAVES = [], " + sizes.rstrip(";").replace(";", ", ")
                       + ";\nconst _faces = (t) => t, _trough = (ax, ay, bx, by, h)"
                       " => ({ ax, ay, bx, by, h });\n"
                       + self._function("_roofLaid") + """
const roofs = [], walls = [], troughs = [];
_roofLaid(%s, 4, walls, roofs, troughs);
console.log(JSON.stringify([roofs, walls, troughs, _EAVES]));"""
                       % json.dumps(roof))
        roofs, walls, troughs, eaves = got
        self.assertEqual((len(roofs), len(walls)), (1, 0))
        over = 0.0
        for a, b, c in roofs[0]:
            area = ((b[0] - a[0]) * (c[2] - a[2])
                    - (b[2] - a[2]) * (c[0] - a[0])) / 2
            over += abs(area)
        grown = 11 * 9 + 6 * 6 + 2 * R.OVERHANG_M * (11 + 15) \
            + 4 * R.OVERHANG_M ** 2
        self.assertAlmostEqual(over, grown, delta=0.02)
        tops = [p[1] for t in roofs[0] for p in t]
        self.assertAlmostEqual(max(tops), 4 + 2.25, 2)
        self.assertAlmostEqual(min(tops), 4 + roof["eave_m"], 3)
        self.assertEqual(len(troughs), len(ring))
        self.assertEqual(len(eaves), len(ring))
        for t, e in zip(troughs, eaves):
            self.assertAlmostEqual(t["h"], min(tops) - 0.06, 3)
            mid = ((e["ax"] + e["bx"]) / 2, (e["ay"] + e["by"]) / 2)
            self.assertFalse(in_ring(mid[0], mid[1], ring))


if __name__ == "__main__":
    unittest.main()
