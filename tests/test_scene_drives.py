"""
tests/test_scene_drives.py — how a driveway gets from the lot line to the road
in 3D (V5.37, F581; ``src/scene_drives.py``).

A drive is drawn on the yard it belongs to, and it ended at the lot line: then
came the sidewalk, a boulevard of grass and the curb. What goes on past the
outline is the City's or nobody's, so the scene works it out from where the
drive comes to the line and where the road is, and draws none where either is
not known. It was tried over satellite pictures of real blocks; the yards here
are made up (``tests/_houses.py``), their street along the south.
"""

import json
import math
import pathlib
import re
import sys
import unittest
from unittest import mock

_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))

from src import scene_drives, yard_kinds  # noqa: E402
from tests import _houses as made  # noqa: E402

try:
    from shapely.geometry import LineString, Point, Polygon
    from shapely.ops import unary_union
    _HAVE_SHAPELY = True
except ImportError:                                         # pragma: no cover
    _HAVE_SHAPELY = False

_JS = _ROOT / "html" / "scene3d"
LANE = made.road(-90, 24, 90, 24, "service")
DRIVE = made.box(-5.6, -18, -0.2, -10)


def drive(points=DRIVE, surface="concrete"):
    return made.area("driveway", points, surface=surface)


def bent_road(*points, kind="residential"):
    got = made.road(0, 0, 1, 1, kind)
    got["geometry"]["coordinates"] = [made.ll(*p) for p in points]
    return got


def drives_of(street):
    """The crossings that are a drive's. A walk's (V5.40, F586; they are
    ``test_front_walk.py``'s) are narrower than half of one."""
    return [c for c in (street or {}).get("crossings", ())
            if c["width_m"] > 2.2]


def old_tree(x, y):
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": made.ll(x, y)},
            "properties": {"element_type": "existing_tree", "height_m": 9.0,
                           "canopy_radius_m": 3.0}}


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class OverTheBoulevard(unittest.TestCase):

    def street(self, *features, **more):
        """A yard's street, and what of it is a drive's way, all looked at."""
        scene = made.scene(made.yard(*features, **more))
        street = scene["street"]
        road = unary_union([Polygon(r).buffer(0) for r in (
            street.get("asphalt") or [street["road"]])])
        yard = Polygon([p[:2] for p in scene["boundary"]])
        for c in street.get("crossings", ()):
            strip, (x, y, ux, uy) = Polygon(c["ring"]), c["at"]
            self.assertTrue(strip.is_valid)
            self.assertLess(strip.intersection(road).area, 0.1)
            self.assertLess(strip.intersection(yard).area, 0.1)
            self.assertLess(strip.distance(road), 0.05, "short of the road")
            self.assertAlmostEqual(math.hypot(ux, uy), 1.0, delta=0.002)
            # Its slabs are counted along its own middle.
            middle = LineString([(x, y), (x + 30 * ux, y + 30 * uy)])
            self.assertGreater(middle.intersection(strip).length, 1.0)
            self.assertAlmostEqual(strip.buffer(-c["width_m"] / 2 + 0.05)
                                   .distance(middle), 0, delta=0.1)
        return scene, street

    def ways(self, *features, **more):
        scene, street = self.street(*features, **more)
        return [Polygon(c["ring"]) for c in street.get("crossings", ())]

    def test_from_the_lot_line_to_the_curb(self):
        """Straight on and as wide as the drive, a strip for each wheel."""
        for road in ([made.STREET], []):        # recorded, or only told
            _scene, street = self.street(made.front_garage(), drive(), *road)
            got = street["crossings"]
            self.assertEqual([c["width_m"] for c in got], [2.7, 2.7])
            x0, y0, x1, y1 = unary_union(
                [Polygon(c["ring"]) for c in got]).bounds
            self.assertAlmostEqual(x0, -5.6, delta=0.02)
            self.assertAlmostEqual(x1, -0.2, delta=0.02)
            self.assertAlmostEqual(y1, -18, delta=0.02)
            self.assertIn(round(y0), (-23, -22))

    def test_one_cars_is_one_strip(self):
        got = self.ways(made.bungalow(), made.STREET,
                        drive(made.box(6.4, -18, 8.4, -2)))
        self.assertEqual(len(got), 1)
        least = float(re.search(r"SLAB_M = \{ least: ([\d.]+)", (
            _JS / "02h-groundlook.js").read_text(encoding="utf-8")).group(1))
        self.assertEqual(scene_drives.TWO_M, 2 * least,
                         "the strips and the slabs are poured alike")

    def test_over_a_sidewalk_every_drive_is_concrete(self):
        """Whatever it is made of in the yard; and its own ring stays."""
        for surface in ("asphalt", "gravel", "pavers"):
            scene, street = self.street(made.front_garage(), made.STREET,
                                        drive(surface=surface))
            self.assertEqual(len(street["crossings"]), 2, surface)
            (mine,) = [s for s in scene["surfaces"] if s.get("driven")]
            self.assertEqual(mine["kind"], surface)
            self.assertAlmostEqual(min(y for _x, y in mine["ring"]), -18,
                                   delta=0.02)

    def test_onto_a_lane_it_goes_on_as_itself(self):
        """No sidewalk runs along one: what is laid there is the drive's."""
        scene, street = self.street(
            made.bungalow(), made.garage(4, 13), made.STREET, LANE,
            drive(made.box(1.2, 16.4, 6.8, 18), "gravel"))
        self.assertNotIn("crossings", street)
        (mine,) = [s for s in scene["surfaces"] if s.get("driven")]
        self.assertEqual(mine["kind"], "gravel")
        ys = [y for _x, y in mine["ring"]]
        self.assertAlmostEqual(min(ys), 16.4, delta=0.02)
        self.assertGreater(max(ys), 20, "it ended at the lot line")
        road = unary_union([Polygon(r).buffer(0) for r in street["asphalt"]])
        self.assertLess(Polygon(mine["ring"]).distance(road), 0.05)

    def test_round_a_crescent_and_along_a_street_askew(self):
        for what, road in (
                ("a crescent", bent_road(*[(40 * math.sin(a), 18 - 47
                                            * math.cos(a)) for a in (
                                                x / 10 for x in range(-9, 10)
                                            )])),
                ("askew", bent_road((-90, -45), (90, -12)))):
            with self.subTest(what=what):
                got = self.ways(made.front_garage(), drive(), road)
                self.assertEqual(len(got), 2)

    def test_to_the_side_street_it_runs_to(self):
        """A garage behind a corner lot's house is driven into from the side,
        over the sidewalk that goes on round the corner: it went to the road as
        itself there, asphalt over the walk."""
        side = made.road(20, -90, 20, 90)
        scene, street = self.street(
            made.bungalow(-2, wide=9), made.garage(0, 14), made.STREET, side,
            drive(made.box(3.2, 11.5, 9, 16.5), "asphalt"))
        xs = [x for c in street["crossings"] for x, _y in c["ring"]]
        self.assertAlmostEqual(min(xs), 9, delta=0.02)
        self.assertGreater(max(xs), 13)

    def test_round_a_bend_as_its_last_stretch_runs(self):
        bend = [(-8, -2), (-4, -2), (-4, 4), (8, 4), (8, 8), (-8, 8)]
        bend = [(y - 4, -x - 10) for x, y in bend]      # its end to the south
        got = self.ways(made.STREET, drive(bend))
        (_x0, _y0, _x1, top) = unary_union(got).bounds
        self.assertEqual(len(got), 2)
        self.assertAlmostEqual(top, -18, delta=0.05)

    def test_none_where_nothing_goes_out(self):
        for what, features, more in (
                ("a pad beside the house",
                 [made.STREET, drive(made.box(-8, -6, -3, 0))], {}),
                ("no street told or recorded",
                 [drive()], {"street": None}),
                ("one drawn as far as the curb",
                 [made.STREET, drive(made.box(-5.6, -23, -0.2, -10))], {}),
                ("as wide as a parking lot",
                 [made.STREET, drive(made.box(-7, -18, 7, -10))], {}),
                ("a patio at the lot line",
                 [made.STREET, made.area("patio", DRIVE)], {}),
                ("a wall in the way",
                 [made.STREET, drive(), made.building(
                     made.box(-5, -22, -2, -19), 2.5, building="shed")], {})):
            with self.subTest(what=what):
                scene = made.scene(made.yard(*features, **more))
                self.assertFalse((scene["street"] or {}).get("crossings"))

    def test_the_same_in_every_year_and_month(self):
        yard = made.yard(made.front_garage(), drive(), made.STREET)
        from datetime import datetime
        first = made.scene(yard)["street"]
        for more in ({"year": 5}, {"when": datetime(2026, 1, 15, 9)}):
            self.assertEqual(made.scene(yard, **more)["street"], first)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheNeighbours(unittest.TestCase):
    """Of 72 front garages looked at on real blocks every one has a driveway,
    so a neighbour's garage door has a strip out to the road."""

    def test_from_each_of_their_garages_and_from_none_of_mine(self):
        scene = made.scene(made.yard(
            made.front_garage(), made.front_garage(-17.5),
            made.front_garage(17.5), made.STREET))
        xs = sorted(round(c["at"][0]) for c in drives_of(scene["street"]))
        self.assertEqual(xs, [-22, -19, 13, 16])
        # Mine is not drawn, and nobody said whether it is there.
        self.assertFalse([s for s in scene["surfaces"] if s.get("driven")])

    def test_none_where_nobody_can_say_whose_they_are(self):
        """A design without an outline."""
        yard = made.yard(made.front_garage(), made.STREET)
        del yard["features"][0]
        street = made.scene(yard)["street"] or {}
        self.assertNotIn("crossings", street)

    def test_a_tree_or_a_house_in_the_way(self):
        garage = made.front_garage(-17.5)
        for what in (old_tree(-20.4, -14),
                     made.building(made.box(-22, -18, -18, -14), 2.6)):
            street = made.scene(made.yard(
                made.bungalow(), garage, what, made.STREET))["street"]
            self.assertFalse(drives_of(street))

    def test_never_over_the_yard(self):
        """Their drive on the person's own map is theirs to draw."""
        # A garage behind whose way to the street lies over the yard.
        scene = made.scene(made.yard(
            made.garage(0, 26), made.STREET, lot=made.LOT))
        self.assertFalse(scene["street"].get("crossings"))


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class UnderWhatEndsThere(unittest.TestCase):

    def test_concrete_goes_in_under_the_end_of_a_drive_and_a_path(self):
        """What is laid lies a little over the lawn and the walk does not: from
        low down a line of grass showed between the two."""
        street = made.scene(made.yard(
            made.front_garage(), drive(), made.STREET,
            made.area("path", made.box(3, -18, 4.2, -6))))["street"]
        self.assertEqual(len(street["lips"]), 2)
        for lip in street["lips"]:
            self.assertEqual(lip["kind"], "sidewalk")
            ys = [y for _x, y in lip["ring"]]
            self.assertAlmostEqual(min(ys), -18, delta=0.02)
            self.assertAlmostEqual(max(ys), -18 + scene_drives.LIP_M,
                                   delta=0.02)

    def test_and_under_what_fills_the_gap_a_hand_left(self):
        """A path drawn a hand short of the line is drawn up to it
        (``src/scene_seams.py``), so the concrete goes in under that."""
        street = made.scene(made.yard(
            made.front_garage(), made.STREET,
            made.area("path", made.box(3, -17.85, 4.2, -6))))["street"]
        under = unary_union([Polygon(lip["ring"]).buffer(0.01)
                             for lip in street["lips"]])
        self.assertLess(under.bounds[1], -17.99)
        self.assertGreater(under.bounds[3], -17.67)

    def test_a_lane_goes_in_under_one_that_ends_at_it(self):
        scene = made.scene(made.yard(
            made.bungalow(0, -8), made.garage(0, 10), made.STREET, LANE,
            drive(made.box(-2.6, 13.4, 2.6, 18), "gravel")))
        (lip,) = scene["street"]["lips"]
        self.assertEqual(lip["kind"], "road")
        xs, ys = zip(*lip["ring"])
        curb = max(y for s in scene["surfaces"] if s.get("driven")
                   for _x, y in s["ring"])
        self.assertGreater(curb, 20, "it does not go on to the lane")
        self.assertAlmostEqual(max(ys), curb, delta=0.02)
        self.assertAlmostEqual(min(ys), curb - scene_drives.LIP_M, delta=0.02)
        self.assertAlmostEqual(max(xs) - min(xs), 5.2, delta=0.05)

    def test_one_drawn_a_little_short_of_the_line_comes_up_to_it(self):
        """As most are that a hand draws: a strip of the yard's lawn lay across
        the drive, before the City's concrete."""
        for short in (0.0, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9):
            drawn = made.box(-5.6, -18 + short, -0.2, -10)
            scene = made.scene(made.yard(made.front_garage(), drive(drawn),
                                         made.STREET))
            (ring,) = [s["ring"] for s in scene["surfaces"] if s.get("driven")]
            with self.subTest(short):
                if short in (0.0, 0.9):         # up to it, and a pad inside
                    self.assertEqual(ring, [list(p) for p in drawn])
                    self.assertEqual(bool(scene["street"].get("crossings")),
                                     not short)
                    continue
                self.assertAlmostEqual(min(y for _x, y in ring), -18, delta=.02)
                self.assertAlmostEqual(made.size(ring), 8 * 5.4, delta=0.1)
                under = unary_union([Polygon(lip["ring"]).buffer(0.01) for lip
                                     in scene["street"]["lips"]])
                self.assertGreater(under.intersection(Polygon(
                    made.box(-5.6, -18, -0.2, -18 + scene_drives.LIP_M))).area,
                    0.98 * 5.4 * scene_drives.LIP_M)

    def test_none_under_a_lawn_or_a_bed(self):
        street = made.scene(made.yard(
            made.front_garage(), made.STREET,
            made.area("bed", made.box(3, -18, 8, -12)),
            made.area("lawn", made.box(-9, -18, 0, -10))))["street"]
        self.assertFalse(street.get("lips"))


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class NothingStopsAScene(unittest.TestCase):

    def test_a_strip_whose_corners_cross_to_the_centimetre(self):
        """On one of some hundred real lots: a strip's end, rounded, ran out and
        back along itself, shapely refused it, and the yard had no 3D at all."""
        spiked = ((27.53, -16.85), (16.04, -17.22), (16.05, -17.22),
                  (16.54, -16.74), (16.64, -16.65), (17.11, -16.16),
                  (17.67, -15.55), (18.2, -14.92), (18.63, -14.38),
                  (27.44, -14.1))
        self.assertFalse(Polygon(spiked).is_valid)
        yard = made.yard(made.front_garage(), drive(), made.STREET)
        with mock.patch.object(scene_drives, "_slabs", lambda *_a: [
                (spiked, (27.5, -15.48, -1.0, 0.0), 2.75)]):
            scene_drives._worked_out.cache_clear()
            with self.assertNoLogs(scene_drives._log):
                street = made.scene(yard)["street"]
        scene_drives._worked_out.cache_clear()
        self.assertEqual(len(street["crossings"]), 1)
        self.assertTrue(street["lips"])

    def test_whatever_goes_wrong_there_is_a_yard(self):
        yard = made.yard(made.front_garage(), drive(), made.STREET)
        with mock.patch.object(scene_drives, "_worked_out",
                               side_effect=ValueError("side location")), \
                self.assertLogs(scene_drives._log, "ERROR"):
            scene = made.scene(yard)
        self.assertNotIn("crossings", scene["street"])
        self.assertTrue(scene["buildings"])
        self.assertTrue([s for s in scene["surfaces"] if s.get("driven")])


class WhatTheSceneSays(unittest.TestCase):

    def test_plain_data_and_told_in_the_contract(self):
        from src import scene_contract
        scene = made.scene(made.yard(made.front_garage(), drive(),
                                     made.STREET))
        json.dumps(scene)
        for word in ("driven", "crossings", "lips"):
            self.assertIn(word, scene_contract.__doc__)
        self.assertEqual(scene["version"], scene_contract.SCENE_VERSION)

    def test_a_drive_says_that_it_is_one(self):
        """However it is surfaced: snow is ploughed off it, a patio's is not."""
        for surface in ("concrete", "gravel"):
            rows = made.scene(made.yard(
                made.front_garage(), made.STREET, drive(surface=surface),
                made.area("patio", made.box(0, 11, 5, 15), surface=surface)
                ))["surfaces"]
            self.assertEqual(
                sorted((s["kind"], bool(s.get("driven"))) for s in rows
                       if s["kind"] == surface),
                [(surface, False), (surface, True)])

    def test_each_look_it_may_have_is_known_to_the_viewer(self):
        looks = "".join((_JS / name).read_text(encoding="utf-8")
                        for name in ("02c-site.js", "02d-kinds.js"))
        looks = "".join(re.findall(
            r"(?:const SURFACE_LOOK = |Object\.assign\(SURFACE_LOOK, )\{"
            r".*?\n\}", looks, re.S))
        for surface, _words in yard_kinds.DRIVE_SURFACES:
            self.assertRegex(looks, r"\n  %s:\s+\{ rank" % surface)


if __name__ == "__main__":
    unittest.main()
