"""
tests/test_scene_seams.py: what was meant to meet does, in 3D (V4.94, F403,
src/scene_seams.py).

A gap between two drawn areas that no mower fits is the drawing's and not a strip
of lawn. What lies beside it reaches across, as a piece of ground of its own:
the drawn areas, and every number made from them, are as they were.
"""

from __future__ import annotations

import copy
import sys
import unittest
from unittest import mock

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

from src import scene_seams

YARD = [[0, 0], [20, 0], [20, 20], [0, 20]]


def box(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def ground(*drawn):
    """The rows of a yard: its lawn, and ``(kind, ring, more)`` for each."""
    return [{"kind": "lawn", "ring": copy.deepcopy(YARD), "base": True}] + [
        dict({"kind": d[0], "ring": copy.deepcopy(d[1])}, **(d[2] if len(d) > 2 else {})) for d in drawn]


def at(rows, x, y):
    """The kinds of the pieces that lie at a place."""
    return [r["kind"] for r in rows if Polygon(r["ring"]).buffer(0).contains(Point(x, y))]


class WhatMeets(unittest.TestCase):
    def seams(self, *drawn, **more):
        return scene_seams.seams(ground(*drawn), YARD, **more)

    def test_a_hand_between_two_beds_is_soil(self):
        out = self.seams(("bed", box(2, 2, 6, 6)), ("bed", box(6.1, 2, 10, 6)))
        self.assertEqual(at(out, 6.05, 4), ["bed"])
        self.assertEqual(at(out, 6.05, 7), [], "only between them")

    def test_a_strip_that_can_be_mown_is_lawn(self):
        for gap in (0.35, 0.6, 2.0):
            with self.subTest(gap=gap):
                self.assertEqual(self.seams(("bed", box(2, 2, 6, 6)), ("bed", box(6 + gap, 2, 12, 6))), [])

    def test_soil_reaches_the_path_and_not_the_path_the_soil(self):
        # Drawn in either order: the path keeps the width it was drawn at.
        bed, path = ("bed", box(2, 2, 6, 6)), ("gravel", box(6.15, 0, 7.75, 20))
        for order in ((bed, path), (path, bed)):
            out = self.seams(*order)
            self.assertEqual(at(out, 6.08, 4), ["bed"])
            self.assertEqual({r["kind"] for r in out}, {"bed"})

    def test_a_sharp_corner_reaches_no_further_than_a_side(self):
        # Along the outline: the bed ends in a point, and the path goes on beside the same gap (the park's north gate).
        out = self.seams(("bed", [[0.2, 2], [2, 2], [0.2, 8]]), ("gravel", [[0.2, 8.02], [2, 2.02], [4, 2], [4, 14], [0.2, 14]]))
        self.assertEqual(at(out, 0.1, 6), ["bed"])
        self.assertEqual(at(out, 0.1, 8.7), ["gravel"], "the soil ends where the bed does")

    def test_every_look_an_area_can_have_reaches_or_stays(self):
        # From the table of kinds: a path of pavers or concrete was left out of a list typed here.
        from src import scene_site
        kinds = scene_seams.PAVED + scene_seams.PLANTED + scene_seams.STAYS
        self.assertEqual(sorted(kinds), sorted(set(kinds)), "one is in two of them")
        self.assertEqual(set(kinds), set(scene_site.KINDS))
        for look in scene_seams.PAVED + scene_seams.PLANTED:
            with self.subTest(look=look):
                out = self.seams((look, box(2, 2, 6, 6)), (look, box(6.1, 2, 10, 6)))
                self.assertEqual(at(out, 6.05, 4), [look])

    def test_what_is_loose_runs_up_to_what_is_hard(self):
        out = self.seams(("concrete", box(2, 2, 6, 6)), ("gravel", box(6.1, 2, 10, 6)))
        self.assertEqual({r["kind"] for r in out}, {"gravel"})

    def test_two_paths_meet_as_a_path(self):
        out = self.seams(("gravel", box(0, 8, 9.9, 10)), ("gravel", box(10, 0, 12, 20)))
        self.assertEqual(at(out, 9.95, 9), ["gravel"])

    def test_a_line_across_a_path_is_path_beside_a_bed_too(self):
        out = self.seams(("bed", box(9, 5, 11, 7.95)), ("gravel", box(0, 8, 9.97, 10)), ("gravel", box(10, 8, 20, 10)))
        self.assertEqual(at(out, 9.985, 9.5), ["gravel"])
        self.assertEqual(at(out, 9.985, 8.1), ["gravel"])
        self.assertEqual(at(out, 9.5, 7.975), ["bed"], "and the soil reaches the path")

    def test_up_to_a_wall_a_fence_and_the_outline(self):
        bed = ("bed", box(4, 4, 8, 6))
        self.assertEqual(self.seams(bed), [])
        house = [{"kind": "house", "ring": box(4, 6.2, 12, 12)}]
        self.assertEqual(at(self.seams(bed, buildings=house), 6, 6.1), ["bed"])
        self.assertEqual(self.seams(bed, buildings=[{"kind": "canopy", "ring": box(4, 6.2, 12, 12)}]), [],
                         "a tree's crown is not on the ground")
        fence = [{"kind": "fence", "points": [[0, 3.8], [20, 3.8]], "width_m": 0.1}]
        self.assertEqual(at(self.seams(bed, lines=fence), 6, 3.9), ["bed"])
        self.assertEqual(at(self.seams(("bed", box(0.2, 4, 8, 6))), 0.1, 5), ["bed"])

    def test_a_drawn_lawn_stays_a_lawn(self):
        out = self.seams(("lawn", box(2, 2, 6, 6)), ("bed", box(6.1, 2, 10, 6)))
        self.assertEqual(at(out, 6.05, 4), [], "the gap is that lawn's edge")

    def test_what_stays_where_it_was_drawn(self):
        for kind, more in (("bed", {"lift_m": 0.4}), ("water", {}), ("custom", {"color": "#ff0000"})):
            with self.subTest(kind=kind):
                out = self.seams((kind, box(2, 2, 6, 6), more), (kind, box(6.1, 2, 10, 6), more))
                self.assertEqual(out, [])

    def test_a_piece_that_goes_round_something_has_no_hole(self):
        out = self.seams(("bed", box(4, 4, 8, 8)), ("gravel", box(1, 1, 11, 3.9)), ("gravel", box(1, 8.1, 11, 11)),
                         ("gravel", box(1, 3.9, 3.9, 8.1)), ("gravel", box(8.1, 3.9, 11, 8.1)))
        for x, y in ((3.95, 6), (8.05, 6), (6, 3.95), (6, 8.05)):
            self.assertEqual(at(out, x, y), ["bed"], (x, y))
        self.assertEqual(at(out, 6, 6), [], "and what it goes round is left")

    def test_they_are_ground_and_not_drawn_areas(self):
        from src import scene_timeline
        rows = ground(("bed", box(2, 2, 6, 6), {"label": "One"}), ("bed", box(6.1, 2, 10, 6), {"label": "Two"}))
        was, out = copy.deepcopy(rows), scene_seams.seams(rows, YARD)
        self.assertEqual(rows, was, "what was drawn is as it was")
        self.assertTrue(out and all(set(r) == {"kind", "ring", "base"} and r["base"] is True for r in out))
        rows[1:1] = out
        self.assertIsNone(scene_timeline.place_of(6.05, 4, rows))
        self.assertEqual(rows[scene_timeline.place_of(4, 4, rows)]["label"], "One")

    def test_none_where_there_is_no_yard_or_nothing_drawn(self):
        self.assertEqual(scene_seams.seams(ground(), YARD), [])
        self.assertEqual(scene_seams.seams(ground(("bed", box(2, 2, 6, 6))), None), [])

    def test_without_shapely_the_gaps_are_lawn_as_they_were(self):
        rows = ground(("bed", box(2, 2, 6, 6)), ("bed", box(6.1, 2, 10, 6)))
        scene_seams._pieces.cache_clear()
        self.addCleanup(scene_seams._pieces.cache_clear)
        with mock.patch.dict(sys.modules, {"shapely": None, "shapely.geometry": None, "shapely.ops": None}):
            self.assertEqual(scene_seams.seams(rows, YARD), [])


class TheExamplePark(unittest.TestCase):
    """The owner's: 34 m² of it were lines of mown grass between its beds."""

    @classmethod
    def setUpClass(cls):
        from src import onboarding, scene_site
        from src.projection import Projector
        example = onboarding.example_for("ravine_park")
        project, _placed = onboarding.build_example_project(example=example)
        lat, lng = example["centre"]
        cls.proj = Projector(lat, lng)
        cls.outline = next(
            [list(cls.proj.to_xy(p[1], p[0])) for p in f["geometry"]["coordinates"][0][:-1]]
            for f in project["features"] if (f.get("properties") or {}).get("element_type") == "property_boundary")
        cls.site = scene_site.site_fields(project, cls.proj, cls.outline, [])
        cls.areas = list(scene_site._flat_areas(project, cls.proj))
        cls.drawn = scene_site.surfaces(project, cls.proj, cls.outline)

    def left(self, rows):
        yard = Polygon(self.outline).buffer(0)
        return yard.difference(unary_union([Polygon(r["ring"]).buffer(0) for r in rows]))

    def test_nothing_a_mower_does_not_fit_is_left(self):
        rows = self.site["surfaces"]
        before, after = self.left(self.drawn[1:]).area, self.left(rows[1:]).area
        self.assertGreater(before, 25)
        self.assertLess(after, 4, "what is left is lawn that is wide enough to be one")

    def test_its_corners_stay_where_they_were_drawn(self):
        """What soil and water make is a curve since V5.12 (``scene_kinds.soft``),
        but for a corner that lies against something, and here nearly all do."""
        from src import scene_kinds
        from src.geometry import signed_area
        self.assertGreater(len(self.areas), 80)
        corners = kept = 0
        for (_f, ring), got in zip(self.areas, scene_kinds.outlines(self.areas, self.proj)):
            self.assertGreater(abs(signed_area(got)), 0.97 * abs(signed_area(ring)))
            there = {(round(x, 2), round(y, 2)) for x, y in got}
            corners, kept = corners + len(ring), kept + sum((round(x, 2), round(y, 2)) in there for x, y in ring)
        self.assertGreater(kept / corners, 0.95)

    def test_every_drawn_area_is_as_it_was(self):
        rows = self.site["surfaces"]
        self.assertEqual(rows[0], self.drawn[0])
        self.assertEqual([r for r in rows if not r.get("base")], self.drawn[1:])
        first = next(i for i, r in enumerate(rows) if not r.get("base"))
        self.assertTrue(all(r.get("base") for r in rows[:first]) and not any(r.get("base") for r in rows[first:]),
                        "over the lawn, and under all that is drawn")


if __name__ == "__main__":
    unittest.main()
