"""
tests/test_front_walk.py: the walk from a front door (V5.40, F586;
``src/front_walk.py``, ``docs/plans/V5.40-the-walk-to-the-front-door.md``).

Until V5.40 a front door in 3D stood at the end of a lawn, in the person's yard
and in every neighbour's. Where a walk runs is in no record, so it goes by a rule
that was laid over satellite pictures of eight blocks: along the garage's side
wall into the driveway, or straight out where a porch or an entry shows where the
door is. What is held here is that rule, what the scan offers a person by it, and
what the neighbours get by it in 3D. Along a plain wall there is none: a walk
worked out from there lay beside the real one more often than on it.

The yards are made up (``tests/_houses.py``), their street along the south. The
slabs are ``tests/test_drive_drawn.py``'s, the scan's row
``tests/test_features_scan.py``'s.
"""

import math
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from src import driveway, front_walk, scene_parts, yard_kinds  # noqa: E402
from tests import _houses as made  # noqa: E402

try:
    from shapely.affinity import rotate
    from shapely.geometry import LineString, Point, Polygon, box
    from shapely.ops import unary_union
    _HAVE_SHAPELY = True
except ImportError:                                         # pragma: no cover
    _HAVE_SHAPELY = False

#: The garage before ``made.FRONT`` without a porch beside it, and a house whose
#: entry stands out of its front.
NO_PORCH = made.part(made.GARAGE, 4.5, 2.8, 1, 3)
ENTRY = [(-6, -6), (-1.5, -6), (-1.5, -7.5), (1.5, -7.5), (1.5, -6), (6, -6),
         (6, 6), (-6, 6)]


def _metres(feature):
    return Polygon([made.metres(*p) for p in
                    feature["geometry"]["coordinates"][0]])


def _old_tree(x, y):
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": made.ll(x, y)},
            "properties": {"element_type": "existing_tree", "height_m": 9.0,
                           "canopy_radius_m": 2.0}}


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheRule(unittest.TestCase):
    """``way``: a door, what stands round it, its drive, what it comes to."""

    def setUp(self):
        self.house = unary_union([box(-6, -6, 6, 10), box(-6, -10, 0.2, -4)])
        self.drive = box(-5.7, -23, -0.2, -10)
        self.street = box(-60, -60, 60, -23)
        self.door = (1.13, -6, 0, -1)

    def way(self, shown=False, door=None, house=None, drive=None, street=None):
        pick = lambda a, b: b if a is None else a          # noqa: E731
        return front_walk.way(door or self.door, shown, pick(house, self.house),
                              pick(drive, self.drive),
                              pick(street, self.street))

    def laid(self, walk, *minus):
        got = front_walk.laid(walk, unary_union(
            minus or [self.drive, self.street]))
        self.assertIsNotNone(got)
        self.assertTrue(got.is_valid)
        return got

    def test_along_the_garage_and_into_the_drive(self):
        """Whether or not anything shows the door: with a garage in front, there
        is one way in."""
        for shown in (False, True):
            walk = self.way(shown)
            (x0, y0), (x1, y1), (x2, _y2) = walk.line
            self.assertEqual(y0, -6)
            self.assertAlmostEqual(x0, x1, places=6)        # square to the house
            self.assertLess(y1 + walk.width / 2, -10.0)     # past its front
            self.assertLess(x2, -0.2)                       # and into the drive
            ground = self.laid(walk)
            self.assertLess(ground.intersection(self.house).area, 1e-6)
            self.assertLess(ground.intersection(self.drive).area, 1e-6)
            self.assertLess(ground.distance(self.drive), 1e-6)
            # No sliver of grass between it and the wall it runs along, nor one
            # left before the door.
            beside = box(0.2, -10, walk.line[0][0], -6.05)
            self.assertGreater(ground.intersection(beside).area,
                               0.99 * beside.area)
            self.assertTrue(ground.contains(Point(1.13, -6.1)))

    def test_a_house_set_askew_has_the_same(self):
        for deg in (0, 33, 90, 200):
            turn = lambda g: rotate(g, deg, origin=(0, 0))  # noqa: E731
            c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            x, y = self.door[:2]
            walk = self.way(door=(x * c - y * s, x * s + y * c, s, -c),
                            house=turn(self.house), drive=turn(self.drive),
                            street=turn(self.street))
            straight = self.way()
            with self.subTest(deg=deg):
                self.assertAlmostEqual(walk.width, straight.width, places=2)
                self.assertAlmostEqual(
                    LineString(walk.line).length,
                    LineString(straight.line).length, delta=0.06)

    def test_it_follows_a_wall_that_is_not_quite_square(self):
        """A map's outline of a house seldom is. The walk kept its own way, and
        a wedge of grass was left along the wall."""
        askew = unary_union([box(-6, -6, 6, 10), Polygon(
            [(-6, -10), (0.9, -10), (0.2, -6), (0.2, -4), (-6, -4)])])
        walk = self.way(house=askew, door=(1.3, -6, 0, -1))
        ground = self.laid(walk)
        wedge = Polygon([(0.25, -6.3), (0.9, -10), (2.0, -10), (1.3, -6.3)])
        self.assertGreater(ground.intersection(wedge).area, 0.99 * wedge.area)
        # It goes in under the wall by a hand, no more, and nowhere is there
        # grass before the door.
        self.assertTrue(ground.intersection(askew.buffer(-0.3)).is_empty)
        self.assertGreater(ground.buffer(1e-6).intersection(LineString(
            [(0.3, -6), (1.9, -6)])).length, 1.55)

    def test_straight_out_where_the_house_shows_its_door(self):
        """Under a porch or in an entry; along a plain wall nobody can say."""
        plain, none = box(-6, -6, 6, 6), Polygon()
        door = (0, -6, 0, -1)
        self.assertIsNone(self.way(False, door, plain, none))
        walk = self.way(True, door, plain, none)
        self.assertEqual(walk.width, front_walk.WIDE_M)
        self.assertEqual(len(walk.line), 2)
        ground = self.laid(walk, self.street)
        self.assertAlmostEqual(ground.bounds[1], -23, places=3)
        self.assertAlmostEqual(ground.area, 17 * walk.width, delta=0.05)

    def test_a_drive_beside_the_door_is_nearer_than_the_street(self):
        """A garage set back: one steps down and across to the drive."""
        plain, beside = box(-6, -6, 6, 6), box(2, -23, 5, -6)
        walk = self.way(True, (0, -6, 0, -1), plain, beside)
        self.assertGreater(walk.line[-1][0], 2)
        self.assertGreater(walk.line[1][1], -6 - 3)
        self.assertIsNone(self.way(False, (0, -6, 0, -1), plain, beside))

    def test_none_where_nobody_walks(self):
        none = Polygon()
        for what, got in (
                ("shut in", self.way(True, house=unary_union(
                    [self.house, box(0, -7.5, 3, -6.05)]))),
                ("a wall across", self.way(house=unary_union(
                    [self.house, box(0, -12.5, 9, -9.0)]))),
                ("it opens on to the drive", self.way(
                    True, drive=box(0.2, -23, 5, -6))),
                ("the walk is at the door", self.way(
                    True, drive=none, street=box(-60, -60, 60, -6))),
                ("nothing it could come to", self.way(
                    True, drive=none, street=none)),
                ("too far", self.way(True, drive=none,
                                     street=box(-60, -60, 60, -40))),
                ("too narrow", self.way(house=unary_union(
                    [self.house, box(0.75, -12, 6, -6.3)]),
                    door=(0.47, -6, 0, -1)))):
            with self.subTest(what):
                self.assertIsNone(got)

    def test_what_is_left_of_it_has_no_slivers(self):
        """Cut by a drive's edge a little askew, a spike was left along it."""
        walk = self.way()
        askew = Polygon([(-5.7, -23), (-0.2, -23), (0.5, -10), (-5.7, -10)])
        ground = self.laid(walk, askew, self.street)
        self.assertFalse(ground.buffer(-0.12).is_empty)
        thin = ground.difference(ground.buffer(-0.12).buffer(
            0.125, join_style=2))
        self.assertLess(thin.area, 0.01)
        # And where hardly any is left, there is none.
        self.assertIsNone(front_walk.laid(walk, box(-60, -60, 60, -8)))

    def test_in_pieces_as_it_is_poured(self):
        """One a stretch, each with its own way along it: nothing twice, and
        nothing left out."""
        for walk in (self.way(), self.way(True, (0, -6, 0, -1),
                                          box(-6, -6, 6, 6), Polygon())):
            got = front_walk.pieces(walk)
            self.assertEqual(len(got), len(walk.line) - 1)
            whole = self.laid(walk, self.street, self.drive)
            strips = [Polygon(ring) for ring, _at in got]
            self.assertGreater(unary_union(strips).intersection(whole).area,
                               0.999 * whole.area)
            for a, b in zip(strips, strips[1:]):
                self.assertLess(a.intersection(b).area, 1e-6)
            for strip, (_ring, (x, y, ux, uy)) in zip(strips, got):
                long = strip.area / walk.width
                half = strip.boundary.distance(Point(x + ux * long / 2,
                                                     y + uy * long / 2))
                self.assertAlmostEqual(half, min(long, walk.width) / 2, 5)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class WhatTheScanOffers(unittest.TestCase):

    def _guess(self, *features, drives=None, **more):
        design = made.yard(*features, made.STREET, **more)
        drives = driveway.guess(design) if drives is None else drives
        return design, drives, front_walk.guess(design, drives)

    def test_from_the_porch_to_the_drive(self):
        """A path, as one drawn along its middle is kept, so that it can be
        taken by its corners; of concrete."""
        _yard, (drive,), (walk,) = self._guess(made.front_garage())
        p = walk["properties"]
        self.assertEqual(yard_kinds.kind_of(walk).key, "path")
        self.assertEqual(p["surface"], "concrete")
        self.assertIn(p["surface"], dict(yard_kinds.PATH_SURFACES))
        self.assertEqual(len(p["centre_line"]), 3)
        self.assertTrue(1.2 <= p["width_m"] <= 1.9, p["width_m"])
        ground = _metres(walk)
        self.assertAlmostEqual(ground.area, p["area_m2"], delta=0.1)
        # From the foot of the porch's step, up to the drive and not over it.
        self.assertAlmostEqual(ground.bounds[3], -6, delta=0.02)
        self.assertLess(ground.distance(_metres(drive)), 0.02)
        self.assertLess(ground.intersection(_metres(drive)).area, 0.05)
        self.assertLess(ground.intersection(Polygon(made.FRONT)).area, 0.05)

    def test_straight_to_the_lot_line_from_an_entry(self):
        _yard, drives, (walk,) = self._guess(made.building(ENTRY, 5.0))
        self.assertEqual(drives, [])
        x0, y0, x1, y1 = _metres(walk).bounds
        self.assertAlmostEqual(y0, -18, delta=0.02)
        self.assertAlmostEqual(y1, -7.5, delta=0.02)
        self.assertAlmostEqual(x1 - x0, front_walk.WIDE_M, delta=0.02)
        self.assertAlmostEqual((x0 + x1) / 2, 0, delta=0.05)

    def test_none_where_nothing_shows_the_door(self):
        self.assertEqual(self._guess(made.bungalow())[2], [])

    def test_none_without_an_outline_or_a_house(self):
        self.assertEqual(self._guess()[2], [])
        design = made.yard(made.front_garage(), made.STREET)
        del design["features"][0]
        self.assertEqual(front_walk.guess(design), [])

    def test_none_where_one_comes_to_the_door_already(self):
        """Whatever it is made of, and wherever it goes from there."""
        for kind, points in (("path", made.box(0.3, -12, 2.0, -6)),
                             ("patio", made.box(0.3, -9, 6, -6.2)),
                             ("path", made.box(-2, -7.2, 9, -6))):
            with self.subTest(kind=kind, points=points):
                self.assertEqual(self._guess(
                    made.front_garage(), made.area(kind, points))[2], [])
        # Kept, it is offered no second time.
        design, drives, walks = self._guess(made.front_garage())
        design["features"] += drives + walks
        self.assertEqual(front_walk.guess(design, driveway.guess(design)), [])

    def test_none_where_something_says_that_nobody_walks_there(self):
        fence = {"type": "Feature", "geometry": {
            "type": "LineString", "coordinates": [made.ll(0.2, -9),
                                                  made.ll(8, -9)]},
            "properties": yard_kinds.drawn_props("fence")}
        plant = {"type": "Feature", "geometry": {
            "type": "Point", "coordinates": made.ll(1.2, -9)},
            "properties": {"element_type": "plant", "plant_id": 1}}
        for what in (made.area("bed", made.box(0.2, -11, 5, -7)), fence, plant,
                     _old_tree(1.2, -9)):
            with self.subTest(what["properties"]):
                self.assertEqual(self._guess(made.front_garage(), what)[2], [])

    def test_kept_it_only_brings_the_door_to_its_middle(self):
        """A door is where a path comes to the wall (V5.36), so that of the
        house steps a hand's breadth or two to the middle of it. Nothing else
        of the doors changes."""
        design, drives, walks = self._guess(made.front_garage())
        was = scene_parts.doors_of(design)
        design["features"] += drives + walks
        now = scene_parts.doors_of(design)
        self.assertEqual([d["kind"] for d in now], [d["kind"] for d in was])
        for a, b in zip(was, now):
            (x0, y0), (x1, y1) = (made.metres(d["lng"], d["lat"])
                                  for d in (a, b))
            self.assertAlmostEqual(y0, y1, places=3)
            self.assertLess(abs(x0 - x1), 0.5 if a["kind"] == "front" else 1e-3)
            if a["kind"] == "front":
                middle = walks[0]["properties"]["centre_line"][0]
                self.assertAlmostEqual(
                    x1, made.metres(middle[1], middle[0])[0], delta=0.05)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheNeighbours(unittest.TestCase):
    """In 3D a neighbour's door has its walk by the same rule, as their garage
    has its drive (V5.37): among the street's ``crossings``."""

    def _walks(self, *features, **more):
        """Those narrower than a strip of a drive is."""
        street = made.scene(made.yard(*features, made.STREET, **more))["street"]
        return [c for c in street.get("crossings", ()) if c["width_m"] < 2.2]

    def test_along_their_garage_and_none_of_mine(self):
        got = self._walks(made.front_garage(), made.front_garage(-17.5),
                          made.front_garage(17.5))
        self.assertEqual(sorted(round(c["at"][0]) for c in got),
                         [-17, -16, 18, 19])            # two stretches to each
        for c in got:
            self.assertGreater(min(y for _x, y in c["ring"]), -13)

    def test_out_to_the_sidewalk_from_an_entry(self):
        at = [(x + 18, y) for x, y in ENTRY]
        (walk,) = self._walks(made.bungalow(), made.building(at, 5.0))
        x, y, ux, uy = walk["at"]
        self.assertAlmostEqual(x, 18, delta=0.05)
        self.assertEqual((round(ux), round(uy)), (0, -1))
        ys = [p[1] for p in walk["ring"]]
        self.assertAlmostEqual(max(ys), -7.5, delta=0.05)
        street = made.scene(made.yard(made.bungalow(), made.STREET))["street"]
        edge = max(y for _x, y in street["sidewalk"])
        self.assertAlmostEqual(min(ys), edge, delta=0.05)

    def test_none_where_nothing_shows_the_door(self):
        self.assertEqual(self._walks(made.bungalow(), made.bungalow(17)), [])

    def test_none_over_an_old_tree(self):
        self.assertEqual(self._walks(
            made.bungalow(), made.building([(x + 18, y) for x, y in ENTRY], 5.0),
            _old_tree(18, -12)), [])

    def test_never_over_the_yard(self):
        """What lies there is for the person's own map to say."""
        behind = made.building([(x, y + 27) for x, y in ENTRY], 5.0)
        self.assertEqual(self._walks(made.bungalow(0, -8), behind), [])


if __name__ == "__main__":
    unittest.main()
