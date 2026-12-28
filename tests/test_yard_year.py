"""
tests/test_yard_year.py — a yard through its year: snow that lies, leaves that
come down, and a pond of water (V4.83, F394).

``html/scene3d/02j-snow.js``, ``02k-litter.js`` and ``02l-water.js`` draw what
``src/scene_season.py`` says of a month. What would show from a walk and fail
nothing else:

* **snow that is paint**: a low plant stood on top of it, unburied, for a year and
  a half; and a walk nobody can walk, as deep as the lawn beside it;
* **leaves of nobody's**: under a spruce, in July, or yellow under a dogwood that
  went red;
* a pond that is **one sheet of blue**;
* anything of it at Stylised, which is as it was, or in a scene that says nothing
  of its season.

The yard is ``docs/walks/the-pond-and-the-year.perma.geojson``, which the owner
opens as it is.
"""

import datetime
import json
import math
import os
import pathlib
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import slow                                            # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]
YARD = ROOT / "docs" / "walks" / "the-pond-and-the-year.perma.geojson"


class WhatTheMonthSays(unittest.TestCase):
    """The season block's own numbers. All three are estimates, and stated so."""

    @staticmethod
    def _in(month: int, day: int = 21) -> dict:
        from src import scene_season
        return scene_season.apply_seasons([], datetime.datetime(2026, month, day, 12))

    def test_snow_lies_a_depth_in_the_months_it_lies_and_none_in_the_others(self):
        for month in range(1, 13):
            with self.subTest(month):
                s = self._in(month)
                self.assertEqual(s["snow_m"] > 0, s["snow"])
                self.assertLess(s["snow_m"], 0.3, "a drift, not a winter's snow")
        self.assertGreater(self._in(2)["snow_m"], self._in(11)["snow_m"])

    def test_leaves_are_down_when_the_trees_are_bare(self):
        self.assertEqual([self._in(m)["fallen"] for m in (4, 7, 8)], [0.0, 0.0, 0.0])
        self.assertTrue(0.05 < self._in(9)["fallen"] < 0.5, "the first come down with the frost")
        october = self._in(10)
        self.assertEqual((october["leaves"], october["fallen"]), ("bare", 1.0))

    def test_what_a_bed_kept_is_there_in_april_and_grown_through_by_june(self):
        self.assertGreater(self._in(4)["kept"], 0.9)
        self.assertGreater(self._in(4)["kept"], self._in(5)["kept"])
        self.assertEqual([self._in(m)["kept"] for m in (6, 7, 9, 10)], [0.0] * 4)

    def test_neither_shows_through_snow(self):
        for month in (11, 12, 1, 2, 3):
            self.assertEqual((self._in(month)["fallen"], self._in(month)["kept"]), (0.0, 0.0), month)


class TheYardForTheOwner(unittest.TestCase):

    def test_it_has_what_a_year_needs(self):
        from src.project import load_project
        from src.yard_kinds import look_of
        yard = load_project(str(YARD))
        looks = {look_of(f) for f in yard["features"]}
        self.assertLessEqual({"water", "leaves", "flagstone", "concrete", "bed"}, looks)
        kinds = {f["properties"].get("kind") for f in yard["features"]}
        self.assertLessEqual({"hedge", "fence"}, kinds)
        self.assertTrue((yard["properties"]["site_config"] or {}).get("street_side"))


@slow("draws a yard in four months in the real viewer")
class InTheViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium (set CHROME= to run this)")
        ry.use_throwaway_database()
        from src.project import load_project
        yard = load_project(str(YARD))
        scenes = {name: ry.scene(yard, 8, month, 13) for name, month in (("july", 7), ("october", 10), ("january", 1), ("april", 4))}
        cotoneaster = next(ln["points"] for ln in scenes["july"]["lines"] if ln.get("hedge_kind") == "cotoneaster")
        cedar = [[-9.6, -12.2], [-6.0, -12.2]]                                     # nothing near it drops a leaf
        for scene in scenes.values():
            scene["lines"].append({"kind": "hedge", "points": cedar, "width_m": 1.0, "height_m": 1.8, "hedge_kind": "cedar"})
        where = {}
        for p in scenes["july"]["plants"]:
            where.setdefault(p["common_name"], [p["x"], p["y"]])
        middle = lambda ring: [sum(p[k] for p in ring) / len(ring) for k in (0, 1)]                  # noqa: E731
        by = {s["kind"]: s["ring"] for s in scenes["july"]["surfaces"] if s["kind"] != "bed"}
        beds = sorted((s["ring"] for s in scenes["july"]["surfaces"] if s["kind"] == "bed" and not s.get("lift_m")), key=len)
        walk, pond = middle(by["flagstone"]), middle(by["water"])
        house = max(scenes["july"]["buildings"], key=lambda b: b["height_m"])["ring"]
        front = min(p[1] for p in house)
        #: Lawn with nothing near it, between the walk and the drive.
        lawn = [walk[0] + 3.4, front - 6.4]
        # (Under the birch on its far side: a patch of leaves somebody kept begins a step from it, and a few blow off that, V5.12.)
        cls.at = {"lawn": lawn, "walk": walk, "spruce": where["White Spruce"], "birch": [where["Paper Birch"][0], where["Paper Birch"][1] + 0.6], "dogwood": where["Red Osier Dogwood"],
                  "wall": [walk[0] + 2.2, front - 0.12], "bed": middle(beds[-1]), "pond": pond, "patch": middle(by["leaves"]),
                  "road": middle(scenes["july"]["street"]["road"]), "hedge": middle(cotoneaster), "cedar": middle(cedar)}
        eye = lambda at, dx, dy, up: [[at[0] + dx, up, -(at[1] + dy)], [at[0], 0.0, -at[1]]]          # noqa: E731
        job = {"scenes": scenes, "at": cls.at,
               "look": {"pond": ["july", *eye(pond, 0.4, -4.2, 1.7)], "snow": ["january", *eye(lawn, 0.0, -2.5, 1.7)], "patch": ["july", *eye(cls.at["patch"], 0.3, -1.6, 1.6)]}}
        srv = ry.Server({"/__yard/job.json": job})
        try:
            dom = ry.run_probe(srv.url("year_probe.html?job=/__yard/job.json"), budget_ms=240000)
        finally:
            srv.stop()
        match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
        errors = re.search(r'<pre id="probe-errors">(.*?)</pre>', dom, re.S)
        if match is None:
            raise AssertionError("the probe did not finish: " + (errors.group(1) if errors else dom[-400:]))
        cls.got = json.loads(match.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
        cls.errors, cls.scenes = errors.group(1) if errors else "", scenes

    def test_nothing_failed(self):
        self.assertFalse(self.got.get("error"), self.got.get("error"))
        self.assertFalse(self.errors.strip(), self.errors)

    # ── snow ──
    def test_snow_lies_as_deep_as_the_month_says_and_is_shovelled(self):
        top, deep = self.got["year"]["january"]["top"], self.scenes["january"]["season"]["snow_m"]
        self.assertTrue(0.6 * deep < top["lawn"] < 1.5 * deep, top)
        self.assertLess(top["walk"], 0.02, "nobody can walk there")
        self.assertLess(top["spruce"], 0.45 * top["lawn"], "as deep under a spruce as in the open")
        self.assertLess(top["wall"], 0.85 * top["lawn"], "as deep against a wall as in the open")
        for month in ("july", "october", "april"):
            self.assertEqual(set(self.got["year"][month]["top"].values()), {0}, month)

    def test_it_buries_what_is_low_and_the_plants_stand_in_it(self):
        january = self.got["year"]["january"]["meshes"]
        for name in ("snow", "bed-snow", "roof-snow"):
            with self.subTest(name):
                self.assertTrue(january[name]["depth"], "what is under it shows through it")
        self.assertNotIn("fringe", january, "grass over the snow")
        soil = self.got["year"]["july"]["meshes"]["surface:bed"]["top"]
        self.assertTrue(0.1 < january["bed-snow"]["top"] - soil < 0.3, "a raised bed is painted white and not under snow")

    def test_what_it_buries_is_not_drawn_and_what_is_shovelled_is(self):
        """A lawn under snow cost a winter's frame a third of itself, and nobody saw it."""
        january = self.got["year"]["january"]["meshes"]
        laid = lambda kind: sum(s["kind"] == kind for s in self.scenes["january"]["surfaces"])      # noqa: E731  (and what of it reaches what is beside it: V4.94)
        for name, seen in (("surface:lawn", 0), ("surface:water", 0), ("surface:leaves", 0), ("shore", 0), ("surface:flagstone", laid("flagstone")), ("surface:concrete", laid("concrete")),
                           ("street:road", 1), ("surface:bed", 1)):      # of the two beds, the raised one
            with self.subTest(name):
                self.assertEqual(january[name]["seen"], seen)
        self.assertGreater(january["snow"]["order"], 0, "worked out behind the house as well")

    def test_the_outline_lies_on_it(self):
        for month, got in self.got["year"].items():
            with self.subTest(month):
                self.assertGreater(got["line"], 0.1)

    def test_it_is_white_and_has_a_grain(self):
        snow = self.got["look"]["snow"]
        self.assertGreater(min(snow["colour"]), 150, snow)
        self.assertLess(max(snow["colour"]) - min(snow["colour"]), 40, snow)
        self.assertGreater(snow["varies"], 1.5, "one flat white")

    # ── leaves ──
    def test_leaves_lie_under_what_dropped_them_in_its_own_colour(self):
        got = self.got["year"]["october"]["leaves"]
        self.assertGreater(got["birch"][3], 90)
        self.assertLess(got["spruce"][3], 25, "a spruce drops no leaves in October")
        self.assertLess(got["lawn"][3], got["birch"][3] / 3)
        (r, g, _b, _), (r2, g2, _b2, _) = got["birch"], got["dogwood"]
        self.assertGreater(g / r, g2 / r2 + 0.15, "a birch's yellow and a dogwood's red are one colour")

    def test_a_hedge_drops_its_own_and_a_cedar_keeps_them(self):
        got = self.got["year"]["october"]["leaves"]
        self.assertGreater(got["hedge"][3], 60)
        r, g, b, _ = got["hedge"]
        self.assertTrue(r > g + 15 > b + 15, ("a cotoneaster goes red", got["hedge"]))
        self.assertLess(got["cedar"][3], 25)

    def test_none_lie_in_july_but_what_was_left_on_purpose(self):
        """And that is a ground of its own since V5.12: of the sheet that lies over
        the yard it has only the few that blew off it."""
        got = self.got["year"]["july"]["leaves"]
        self.assertIn("surface:leaves", self.got["year"]["july"]["meshes"])
        self.assertLess(got["patch"][3], 80)
        for place in ("birch", "dogwood", "lawn", "walk", "bed", "hedge"):
            with self.subTest(place):
                self.assertLess(got[place][3], 6)

    def test_a_lawn_is_raked_before_spring(self):
        april, october = self.got["year"]["april"]["leaves"], self.got["year"]["october"]["leaves"]
        self.assertLess(april["birch"][3], october["birch"][3] / 3)

    def test_they_are_paint(self):
        litter = self.got["year"]["october"]["meshes"]["litter"]
        self.assertFalse(litter["depth"])
        self.assertLess(litter["order"], 0)
        self.assertEqual(litter["many"], 2, "one over the yard, and one on the raised bed's soil")
        self.assertNotIn("litter", self.got["year"]["january"]["meshes"])

    def test_they_lie_on_the_ground_where_it_goes_up_and_down(self):
        """They were laid on level (V5.12): a lid on a rain garden's dip, and under
        the shoulder of a bed heaped a hand high, which was bare in a band across it."""
        over = self.got["year"]["october"]["over"]
        self.assertGreater(over["bent"], 100, "nothing of this yard goes up or down")
        self.assertGreater(over["least"], 0.02)
        self.assertLess(over["most"], 0.05)

    # ── water ──
    def test_a_pond_is_water(self):
        year = self.got["year"]
        for month in ("july", "october", "april"):
            with self.subTest(month):
                self.assertEqual(year[month]["meshes"]["surface:water"]["look"], "water")
                self.assertGreater(year[month]["mirror"], 5, "nothing round it shows in it")
        pond = self.got["look"]["pond"]
        self.assertLess(sum(pond["colour"]) / 3, 95, "as light as a painted sheet")
        self.assertLess(pond["colour"][2] - pond["colour"][0], 45, "blue")
        self.assertGreater(pond["varies"], 6, "one flat colour")

    def test_its_stones_are_one_band(self):
        self.assertEqual(self.got["year"]["july"]["meshes"]["shore"]["many"], 1)

    # ── and where nothing of this is drawn ──
    def test_stylised_is_as_it_was(self):
        for month, got in self.got["plain"].items():
            with self.subTest(month):
                self.assertEqual(set(got["meshes"]) & {"snow", "bed-snow", "roof-snow", "litter", "fringe"}, set())
                self.assertEqual(set(got["top"].values()), {0})
                self.assertEqual([k for k, m in got["meshes"].items() if m["seen"] < m["many"]], [])


if __name__ == "__main__":
    unittest.main()
