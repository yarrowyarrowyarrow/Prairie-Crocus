"""
tests/test_driveway.py — a driveway as a kind of its own, and the one a scan
offers (V5.37, F581; ``docs/plans/V5.37-a-driveway.md``).

Until V5.37 a person with a driveway drew a patio, or nothing, and the beds the
app lays asked them to untick whatever covered it. What is held here: nothing is
planted on one, beds and rain go by it, and it can be drawn as a line; and a
scan offers one only where there is a garage door and nothing that says no.

In 3D it is ``tests/test_scene_drives.py`` and ``tests/test_house_drawn.py``; the
door it leads to, ``tests/test_house_doors.py``; its row in the scan's review,
``tests/test_features_scan.py``. The yards are made up (``tests/_houses.py``).
"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import (bed_preview_flow, driveway, exclusion, path_line,  # noqa: E402
                 runoff_ground, scene_drives, scene_parts, sight_lines,
                 yard_kinds, yard_list)
from tests import _houses as made  # noqa: E402

try:
    from shapely.geometry import Polygon
    _HAVE_SHAPELY = True
except ImportError:                                         # pragma: no cover
    _HAVE_SHAPELY = False

S = 180
LANE = made.road(-90, 24, 90, 24, "service")
#: From the garage door of ``made.front_garage`` to the lot line.
DRIVE = made.box(-5.6, -18, -0.2, -10)


def _metres(feature):
    return [made.metres(*p) for p in feature["geometry"]["coordinates"][0][:-1]]


def _plant(x, y):
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": made.ll(x, y)},
            "properties": {"element_type": "plant", "plant_id": 1}}


def _tree(x, y, crown=3.0):
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": made.ll(x, y)},
            "properties": {"element_type": "existing_tree", "height_m": 8.0,
                           "canopy_radius_m": crown}}


def _line(kind, *points):
    return {"type": "Feature", "geometry": {
        "type": "LineString", "coordinates": [made.ll(*p) for p in points]},
        "properties": yard_kinds.drawn_props(kind)}


class WhatADrivewayIs(unittest.TestCase):

    def setUp(self):
        self.kind = yard_kinds.BY_KEY["driveway"]

    def test_it_is_among_what_is_already_there(self):
        there = dict(yard_list.PALETTE)[yard_list.ALREADY_HERE]
        self.assertIn("driveway", there)
        self.assertIn("driveway", yard_list.ICONS)
        surface = yard_kinds.option(self.kind, "surface")
        self.assertEqual(surface.default, "concrete")
        self.assertEqual({v for v, _w in surface.choices},
                         {"concrete", "asphalt", "pavers", "gravel"})

    def test_every_reader_asks_one_list_of_what_is_laid(self):
        """Four modules had a list each, and a new kind had to be told to all."""
        said = {k.key for k in yard_kinds.KINDS if k.cue == "path"}
        self.assertEqual(set(yard_kinds.LAID), said | {"driveway"})
        for key in yard_kinds.LAID:
            self.assertEqual(yard_kinds.BY_KEY[key].planting,
                             yard_kinds.KEEP_OUT, key)
            self.assertIn(key, yard_kinds.BED_VIEWPOINTS)
            self.assertIn(key, sight_lines.NOUNS)
        # It is no sign that somebody looks after the place.
        self.assertFalse(self.kind.cue)

    def test_nothing_is_planted_on_it(self):
        yard = made.yard(made.front_garage(), made.area("driveway", DRIVE),
                         made.STREET)
        keep = exclusion.keepout_areas(yard)
        on, beside = made.ll(-2.9, -14), made.ll(4, -14)
        self.assertFalse(exclusion.is_clear(on[1], on[0], keep))
        self.assertTrue(exclusion.is_clear(beside[1], beside[0], keep))

    def test_rain_runs_off_what_is_hard_and_into_gravel(self):
        for surface, hard in (("concrete", True), ("asphalt", True),
                              ("pavers", True), ("gravel", False)):
            drive = made.area("driveway", DRIVE, surface=surface)
            self.assertEqual(yard_kinds.is_paved(drive), hard, surface)
        self.assertEqual(runoff_ground.thing_words(
            made.area("driveway", DRIVE)), "the driveway")

    def test_its_colours_are_what_it_is_made_of(self):
        def fill(surface):
            return yard_kinds.drawn_props("driveway", surface=surface)[
                "fill_color"]
        self.assertEqual(fill("gravel"), yard_kinds.GRAVEL_COLOURS[0])
        self.assertNotEqual(fill("concrete"), fill("gravel"))
        for surface in ("concrete", "asphalt", "pavers", "gravel"):
            self.assertEqual(yard_kinds.look_of(
                made.area("driveway", DRIVE, surface=surface)), surface)

    def test_drawn_along_its_middle(self):
        """A click at the garage and one at the street; a path was as wide as
        a path, whatever was being drawn."""
        line = [made.ll(-3, -10)[::-1], made.ll(-3, -18)[::-1]]
        drive = path_line.feature(line, {"kind": "driveway",
                                         "surface": "asphalt"})
        props = drive["properties"]
        self.assertEqual(yard_kinds.kind_of(drive).key, "driveway")
        self.assertEqual(props["surface"], "asphalt")
        self.assertEqual(props["width_m"], yard_kinds.SHAPE_SIZE_M[
            "driveway"][1])
        self.assertAlmostEqual(made.size(_metres(drive)),
                               8 * props["width_m"], delta=0.1)
        path = path_line.feature(line, {})
        self.assertEqual(yard_kinds.kind_of(path).key, "path")
        self.assertEqual(path["properties"]["width_m"], path_line.WIDTH_M)

    def test_an_old_design_says_what_it_was_called(self):
        """One drawn as a patio stays the patio it was called."""
        patio = made.area("patio", DRIVE, surface="concrete")
        patio["properties"]["label"] = "Driveway"
        self.assertEqual(yard_kinds.kind_of(patio).key, "patio")
        # And an app from before V5.37 reads a driveway as a patio.
        self.assertEqual(made.area("driveway", DRIVE)["properties"][
            "shape_type"], "Patio / Deck")


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheBedsTheAppLays(unittest.TestCase):

    def test_they_keep_off_it(self):
        from src.bed_layout import Yard
        drive = made.box(3.0, -18, 8.4, -6)     # where no garage says it is
        open_ = Polygon(drive)

        def over(*more):
            yard = Yard.read(made.yard(made.bungalow(), made.STREET, *more),
                             setting="front")
            return sum(Polygon([made.metres(*q) for q in yard.ring(b)])
                       .intersection(open_).area
                       for variant in range(3)
                       for b in yard.lay(0.4, variant).beds)
        self.assertGreater(over(), 3.0, "no bed would lie there anyway")
        self.assertLess(over(made.area("driveway", drive)), 0.05)

    def test_what_the_strip_asks_to_be_unticked(self):
        """Nobody is asked about a driveway that is drawn."""
        (before, _tip), (after, tip) = bed_preview_flow._HINTS
        self.assertIn("driveway", before)
        self.assertNotIn("driveway", after + tip)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheOneAScanOffers(unittest.TestCase):

    def offered(self, *features, **more):
        return driveway.guess(made.yard(*features, **more))

    def test_from_the_garage_to_the_lot_line(self):
        yard = made.yard(made.front_garage(), made.STREET)
        (drive,) = driveway.guess(yard)
        (door,) = [d for d in scene_parts.doors_of(yard)
                   if d["kind"] == "garage"]
        middle = made.metres(door["lng"], door["lat"])[0]
        xs, ys = zip(*_metres(drive))
        half = door["width_m"] / 2 + driveway.BESIDE_M
        self.assertAlmostEqual(min(xs), middle - half, delta=0.05)
        self.assertAlmostEqual(max(xs), middle + half, delta=0.05)
        self.assertAlmostEqual(min(ys), -18, delta=0.05)    # the lot line
        self.assertAlmostEqual(max(ys), -10, delta=0.05)    # the garage
        self.assertEqual(yard_kinds.kind_of(drive).key, "driveway")
        self.assertEqual(drive["properties"]["surface"], "concrete")
        self.assertAlmostEqual(drive["properties"]["area_m2"],
                               8 * 2 * half, delta=0.5)
        # As wide as the neighbours' in the picture (scene_drives.py).
        self.assertEqual(driveway.BESIDE_M, scene_drives.BESIDE_M)
        self.assertEqual(driveway.TOGETHER_M, scene_drives.TOGETHER_M)

    def test_it_goes_in_like_any_other_and_moves_no_door(self):
        for features in ([made.front_garage(), made.STREET],
                         [made.bungalow(), made.garage(4, 13), made.STREET,
                          LANE]):
            yard = made.yard(*features)
            (drive,) = driveway.guess(yard)
            before = made.doors(yard)
            yard["features"].append(drive)
            self.assertEqual(made.doors(yard), before)
            self.assertEqual(driveway.guess(yard), [], "offered twice")

    def test_two_doors_beside_each_other_have_one(self):
        house = made.building(
            [(-7, -10), (2, -10), (2, -5), (7, -5), (7, 8), (-7, 8)], 7.9,
            made.part(made.box(-7, -10, 2, -4), 4.5, 2.8, 1, 3))
        yard = made.yard(house, made.STREET)
        doors = [d for d in scene_parts.doors_of(yard)
                 if d["kind"] == "garage"]
        self.assertEqual(len(doors), 2)
        (drive,) = driveway.guess(yard)
        xs = [x for x, _y in _metres(drive)]
        self.assertGreater(max(xs) - min(xs),
                           sum(d["width_m"] for d in doors))

    def test_a_garage_on_a_lane_has_a_short_one(self):
        (drive,) = self.offered(made.bungalow(), made.garage(4, 13),
                                made.STREET, LANE)
        ys = [y for _x, y in _metres(drive)]
        self.assertAlmostEqual(min(ys), 16.4, delta=0.05)
        self.assertAlmostEqual(max(ys), 18, delta=0.05)

    def test_nothing_where_nobody_knows_enough(self):
        house = made.front_garage()
        for what, yard in (
                ("no garage", made.yard(made.bungalow(), made.STREET)),
                ("no street", made.yard(house, street=None)),
                ("no outline", {"type": "FeatureCollection",
                                "features": [house, made.STREET],
                                "properties": {"site_config": {
                                    "street_side": "south"}}}),
                ("nothing", {"features": []}),
                # Its garage stands on the lot line.
                ("no room", made.yard(house, made.STREET, lot=(
                    (-9, -10.5), (9, -10.5), (9, 18), (-9, 18)))),
                # A farm's is a road of its own, and no strip to its door.
                ("too far", made.yard(house, made.STREET, lot=(
                    (-9, -45), (9, -45), (9, 18), (-9, 18))))):
            with self.subTest(what=what):
                self.assertEqual(driveway.guess(yard), [])

    def test_a_neighbours_garage_is_not_the_persons(self):
        self.assertEqual(self.offered(
            made.bungalow(), made.front_garage(-17.5), made.STREET), [])

    def test_what_stands_or_lies_there_says_no(self):
        """Whoever planted the ground before a door, or fenced it, knows that
        nobody drives there."""
        half = made.box(-5.6, -18, -2.6, -10)
        for what, feature in (
                ("a driveway", made.area("driveway", half)),
                ("half of it a patio", made.area("patio", half)),
                ("a bed", made.area("bed", made.box(-5, -15, -1, -12))),
                ("a pond", made.area("pond", made.box(-5, -15, -1, -12))),
                ("a shed", made.building(made.box(-4, -15, -1, -12), 2.5,
                                         building="shed")),
                ("a plant", _plant(-3, -14)),
                ("a fence across", _line("fence", (-9, -13), (2, -13))),
                ("a tree in the middle", _tree(-2.9, -14))):
            with self.subTest(what=what):
                self.assertEqual(self.offered(made.front_garage(),
                                              made.STREET, feature), [])

    def test_what_is_only_near_it_says_nothing(self):
        for what, feature in (
                ("a tree at its edge, its crown over it", _tree(0.2, -14)),
                ("a plant beside it", _plant(1.0, -14)),
                ("a fence along the lot", _line("fence", (-9, -18), (-9, 0))),
                ("a path that comes out on it",
                 made.area("path", made.box(-1.2, -11.5, 3, -10.3))),
                ("a door that somebody put in the garage's wall",
                 made.door(0.2, -8, 90)),
                ("a note", {"type": "Feature", "geometry": {
                    "type": "Point", "coordinates": made.ll(-3, -14)},
                    "properties": {"element_type": "annotation",
                                   "text": "Park here"}})):
            with self.subTest(what=what):
                self.assertEqual(len(self.offered(
                    made.front_garage(), made.STREET, feature)), 1)

    def test_however_the_yard_stands(self):
        """The same one, turned with everything in it."""
        for deg in (17, 90, 203):
            turn = lambda pts: made.turned(pts, deg)        # noqa: E731
            house = made.building(turn(made.FRONT), 7.9, made.part(
                turn(made.GARAGE), 4.5, 2.8, 1, 3), made.part(
                turn(made.PORCH), 3.5, 2.7, 0))
            (x0, y0), (x1, y1) = turn([(-90, -27), (90, -27)])
            out = math.radians(-deg)
            side = ("north", "east", "south", "west")[round(math.degrees(
                math.atan2(-math.sin(-out), -math.cos(out))) / 90) % 4]
            yard = made.yard(house, made.road(x0, y0, x1, y1), turn=deg,
                             street=side)
            (drive,) = driveway.guess(yard)
            self.assertAlmostEqual(made.size(_metres(drive)), 44, delta=1.0)


if __name__ == "__main__":
    unittest.main()
