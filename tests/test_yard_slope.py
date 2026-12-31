"""
tests/test_yard_slope.py — which way a yard falls, in words (F458, V5.13).

The use test of December 2026 read a real yard on the City's own survey, every
0.4 m, and was told "Max slope: 32.0%, mean: 6.6% — Aspect: NE (59% of slope
≥2%) — Water: 7 ponding cell(s) — 5 contour level(s)", of a box with the
neighbours' garages in it. Here yards of a known fall are read and the sentences
checked against them: which way, how much, what is front and what is back, and
whether the ground beside the house runs to it; the words where none of that can
be known; the picture kept to the outline; the page, its key and the map's
legend; and a design opened again.
"""

import json
import math
import os
import pathlib
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import (qapp, run_node, skip_without_node,  # noqa: E402
                            temp_db)

temp_db()

try:
    import numpy as np
except ImportError:                                            # pragma: no cover
    np = None

from src import frontage, yard_slope as ys                     # noqa: E402
from src.projection import Projector                           # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent
#: A lot 15 m wide and 40 m deep, its street on the south, in metres about its
#: middle; the house stands 8 to 20 m from the street.
_HERE = Projector(53.5, -113.5)
_LOT = [(-7.5, -20), (7.5, -20), (7.5, 20), (-7.5, 20)]
_HOUSE = [(-5.0, -12), (5.0, -12), (5.0, 0.0), (-5.0, 0.0)]


def _ring(points):
    out = [list(reversed(_HERE.to_latlng(x, y))) for x, y in points]
    return out + [out[0]]


def _place(street=180.0, lane=False, house=_HOUSE, built=(), lot=_LOT):
    return {"ring": _ring(lot) if lot else [],
            "house": _ring(house) if house else [],
            "built": ([_ring(house)] if house else []) + [_ring(b) for b in built],
            "street": street, "lane": lane, "pin": [53.5, -113.5]}


def _ground(height, cell=0.4, lot=_LOT, room=0.0):
    """The ground ``height(x, y)`` (metres) over the lot's own box."""
    xs = [p[0] for p in lot]
    ys_ = [p[1] for p in lot]
    s, w = _HERE.to_latlng(min(xs) - room, min(ys_) - room)
    n, e = _HERE.to_latlng(max(xs) + room, max(ys_) + room)
    wide, high = max(xs) - min(xs) + 2 * room, max(ys_) - min(ys_) + 2 * room
    cols, rows = int(round(wide / cell)) + 1, int(round(high / cell)) + 1
    x, y = np.meshgrid(np.linspace(min(xs) - room, max(xs) + room, cols),
                       np.linspace(max(ys_) + room, min(ys_) - room, rows))
    z = np.vectorize(height, otypes=[float])(x, y)
    return {"grid": z.tolist(), "rows": rows, "cols": cols,
            "bbox": {"south": s, "west": w, "north": n, "east": e}}


def _said(height, place, cell=0.4, **kw):
    return ys.read(_ground(height, cell, **kw), place, cell_m=cell)


def _words(height, place, cell=0.4, **kw):
    said = _said(height, place, cell, **kw)
    json.dumps(said)                      # it is kept with the design
    return ys.sentences(said)


@unittest.skipIf(np is None, "numpy not installed")
class TestAYardOfAKnownFall(unittest.TestCase):

    def test_front_to_the_street_and_back_to_the_lane(self):
        """A lot highest at the house: 4 cm a metre to the street, 10 back."""
        def height(_x, y):
            return 650 + (0.04 * (y + 12) if y < -12 else
                          0.0 if y < 0 else -0.10 * y)
        words = _words(height, _place(lane=True))
        self.assertEqual(words[0], "Your front yard falls about 30 cm toward "
                                   "the street: gentle, 4 cm in each metre.")
        self.assertRegex(words[1], r"^Your back yard falls about (1\.8|1\.9|2\.0)"
                                   r" m toward the lane: (moderate|steep), 10 cm "
                                   r"in each metre\.$")

    def test_a_back_with_no_lane_falls_to_the_back_of_the_lot(self):
        words = _words(lambda _x, y: 650 - 0.06 * y, _place())
        self.assertRegex(words[1], r"^Your back yard falls about 1\.[12] m toward "
                                   r"the back of the lot: moderate, 6 cm in each "
                                   r"metre\.$")

    def test_a_front_that_falls_to_the_house_says_the_house(self):
        words = _words(lambda _x, y: 650 - 0.06 * y, _place())
        self.assertTrue(words[0].startswith("Your front yard falls about 45 cm "
                                            "toward the house: moderate, "), words)

    def test_a_fall_to_one_side_names_the_side(self):
        words = _words(lambda x, _y: 650 - 0.04 * x, _place())
        self.assertIn("toward the east", words[0])
        self.assertIn("toward the east", words[1])

    def test_level_ground_is_called_so(self):
        words = _words(lambda _x, _y: 650.0, _place())
        self.assertEqual(words[:2], ["Your front yard is nearly level.",
                                     "Your back yard is nearly level."])

    def test_ground_with_no_one_way_is_given_none(self):
        """P9: a hump in the back is uneven, not a bearing of its own noise."""
        words = _words(lambda x, y: 650 + (
            0.9 * math.exp(-((x) ** 2 + (y - 10) ** 2) / 18.0)), _place())
        self.assertEqual(words[1], "Your back yard is uneven: about "
                         + words[1].split("about ")[1])
        self.assertRegex(words[1], r"uneven: about (70|75|80|85) cm between its "
                                   r"highest and its lowest ground\.$")

    def test_a_street_nobody_knows_makes_no_front(self):
        words = _words(lambda _x, y: 650 + 0.05 * y, _place(street=None))
        self.assertEqual(len([w for w in words if "front" in w or "back" in w]),
                         0, words)
        self.assertRegex(words[0], r"^Your yard falls about (1\.9|2\.0) m, from "
                                   r"its north side to its south: moderate, 5 cm "
                                   r"in each metre\.$")

    def test_no_outline_is_an_area_and_not_a_yard(self):
        place = dict(_place(lot=None, house=None), ring=[])
        words = _words(lambda x, _y: 650 + 0.05 * x, place)
        self.assertTrue(words[0].startswith("This area falls about "), words)
        self.assertIn("from its east side to its west", words[0])

    def test_half_a_yard_is_read_as_an_area(self):
        """The map's view may show a piece of the lot: it has no front yard."""
        half = [(-7.5, -20), (7.5, -20), (7.5, 0), (-7.5, 0)]
        said = _said(lambda _x, y: 650 + 0.05 * y, _place(), lot=half)
        self.assertFalse(said["yard"])
        self.assertEqual([p["name"] for p in said["parts"]], ["area"])

    def test_the_numbers_are_the_yards_and_not_its_boxs(self):
        """A neighbour's bank inside the box is nobody's slope here."""
        def height(x, _y):
            return 650 + (5.0 * (abs(x) - 12) if abs(x) > 12 else 0.02 * x)
        said = _said(height, _place(), room=10.0)
        self.assertLess(said["max_pct"], 5.0)
        self.assertEqual(said["bands_m2"][-1], 0.0)

    def test_the_ground_under_a_building_is_not_read(self):
        """The survey guesses what is under a roof."""
        def height(x, y):
            under = -5 < x < 5 and -12 < y < 0
            return 650 + (3.0 if under else 0.0)
        said = _said(height, _place())
        self.assertLess(said["max_pct"], 1.0, said)

    def test_a_bank_is_told_of(self):
        words = _words(lambda _x, y: 650 - (
            0.0 if y < 14 else 0.5 * (y - 14)), _place())
        self.assertRegex(words[-1], r"^About \d+ m² of it is a bank, steeper "
                                    r"than 1 in 3\.$")

    def test_a_coarse_model_says_nothing_of_a_yard(self):
        got = ys.read(_ground(lambda _x, y: 650 + 0.05 * y, 4.0), _place(),
                      cell_m=30.0)
        self.assertEqual(ys.sentences(got), [
            "Only heights 30 m apart were found here: they show how the land "
            "lies, not how one yard does."])


@unittest.skipIf(np is None, "numpy not installed")
class TestTheGroundBesideTheHouse(unittest.TestCase):

    @staticmethod
    def _by_the_east_wall(rise):
        """Level ground but for the first 2.4 m east of the house, which climb
        ``rise`` metres in each one of them: the wall is the low side."""
        def height(x, y):
            if x > 5 and -12 < y < 0:
                return 650 + rise * min(x - 5, 2.4)
            return 650.0
        return height

    def test_ground_that_falls_to_the_house_is_said_with_its_side(self):
        words = _words(self._by_the_east_wall(0.05), _place())
        self.assertIn("Beside the house, on its east side, the ground falls "
                      "toward it, about 10 cm in 2 m: rain there runs to the "
                      "house.", words)

    def test_a_centimetre_is_not_a_fall(self):
        words = _words(self._by_the_east_wall(0.012), _place())
        self.assertIn("Beside the house no ground falls toward it.", words)

    def test_ground_that_falls_away_all_round(self):
        def height(x, y):
            out = max(abs(x) - 5, -12 - y, y, 0.0)
            return 650 - 0.05 * out
        self.assertIn("Beside the house the ground falls away from it.",
                      _words(height, _place()))

    def test_a_house_too_near_to_the_next_is_not_read(self):
        """Between two houses 2 m apart the ground is a trough: half of it is
        the neighbour's, and what is left says nothing."""
        near = [(7.0, -12), (17.0, -12), (17.0, 0.0), (7.0, 0.0)]
        said = _said(self._by_the_east_wall(0.05), _place(built=[near]),
                     room=6.0)
        self.assertEqual(said["house"]["toward"], [])
        self.assertEqual(said["house"]["read"], 3)

    def test_only_fine_heights_say_it(self):
        said = _said(self._by_the_east_wall(0.05), _place(), cell=1.0)
        self.assertNotIn("house", said)

    def test_the_house_is_never_the_reason_a_map_fails(self):
        """A house of two corners, a file's own nonsense: no words, no crash."""
        said = _said(lambda _x, _y: 650.0, dict(_place(), house=[[0, 0], [1, 1]]))
        self.assertIsNone(said["house"])
        for bad in (None, 7, "x", [], {"parts": 3}, {"parts": [{}]},
                    {"house": {"toward": 4}}, {"coarse_m": "far"},
                    {"parts": [{"name": "front", "bearing": "n"}]}):
            self.assertEqual(ys.sentences(bad), [], bad)
            self.assertIsInstance(ys.key(bad), list)


class TestTheKeyAndTheLine(unittest.TestCase):

    def test_there_is_a_word_for_every_colour_and_its_numbers_are_the_ramps(self):
        from src.terrain import _SLOPE_RAMP
        self.assertEqual(len(ys.BANDS), len(_SLOPE_RAMP))
        uppers = [int(u) for u, _c in _SLOPE_RAMP[:-1]]
        said = [re.findall(r"\d+", cm) for _w, cm in ys.BANDS]
        self.assertEqual([int(n[-1]) for n in said[:-1]], uppers)
        self.assertEqual([int(n[0]) for n in said[1:]], uppers)

    def test_the_key_names_only_what_is_there(self):
        key = ys.key({"bands_m2": [50.0, 20.0, 0.4, 0, 0, 12.0]})
        self.assertEqual([k["word"] for k in key], ["Level", "Gentle", "A bank"])
        self.assertEqual(len(ys.key(None)), 6)
        self.assertTrue(all(re.fullmatch(r"#[0-9a-f]{6}", k["colour"])
                            for k in ys.key()))

    @unittest.skipIf(np is None, "numpy not installed")
    def test_the_keys_colours_are_the_pictures_on_level_light(self):
        from src import city_ground
        for i, (upper, _c) in enumerate(__import__("src.terrain", fromlist=["t"])
                                        ._SLOPE_RAMP):
            pct = 40.0 if upper > 100 else upper - 0.5
            seen = city_ground.slope_picture(np.full((1, 1), pct),
                                             np.ones((1, 1)))[0, 0, :3]
            want = [int(ys.colours()[i][k:k + 2], 16) for k in (1, 3, 5)]
            for a, b in zip(seen, want):
                self.assertLessEqual(abs(int(a) - b), 3, ys.BANDS[i])

    def test_the_line_says_where_from_in_a_persons_words(self):
        line = ys.fine_print({
            "source": "The City of Edmonton's LiDAR, bare ground flown June 2025",
            "resolution_m": 0.4, "warnings": ["the far side was not flown"],
            "water_words": ["It would stand nowhere here."],
            "stats": {"yard": {"mean_pct": 7.4, "max_pct": 31.6, "yard": True}}})
        self.assertIn("Average slope inside your outline 7%, steepest 32%.", line)
        self.assertIn("It would stand nowhere here.", line)
        self.assertIn("From the City of Edmonton's LiDAR", line)
        self.assertIn("⚠ The far side was not flown.", line)


class TestTheLaneBehind(unittest.TestCase):

    @staticmethod
    def _project(lane_y):
        def line(name, highway, y):
            return {"type": "Feature", "geometry": {
                "type": "LineString", "coordinates": [
                    list(reversed(_HERE.to_latlng(x, y))) for x in (-60, 60)]},
                "properties": {"element_type": "osm_road", "name": name,
                               "highway": highway}}
        return {"type": "FeatureCollection", "properties": {}, "features": [
            {"type": "Feature", "geometry": {
                "type": "Polygon", "coordinates": [_ring(_LOT)]},
             "properties": {"element_type": "property_boundary"}},
            line("A Street", "residential", -30), line("", "service", lane_y)]}

    def test_it_is_known_and_only_behind(self):
        for y, behind in ((23, True), (45, False), (-24, False)):
            p = self._project(y)
            front = frontage.frontage_for_project(p)
            self.assertEqual(front.side, "south", y)
            self.assertEqual(frontage.lane_behind(p, front), behind, y)

    def test_a_design_becomes_plain_data(self):
        place = ys.place_of(self._project(23))
        json.dumps(place)
        self.assertTrue(place["lane"])
        self.assertAlmostEqual(place["street"], 180.0, delta=1.0)
        self.assertEqual(place["house"], [])
        self.assertIsNone(ys.place_of({"features": []})["street"])


@unittest.skipIf(np is None, "numpy not installed")
class TestThePictureStopsAtTheOutline(unittest.TestCase):
    """The area was the outline's box: a pie lot's was half its neighbours'."""

    TRIANGLE = [(-10, -10), (10, -10), (-10, 10)]

    def setUp(self):
        s, w = _HERE.to_latlng(-10, -10)
        n, e = _HERE.to_latlng(10, 10)
        self.bbox = {"south": s, "west": w, "north": n, "east": e}
        self.ring = _ring(self.TRIANGLE)

    def test_pixels(self):
        from src import city_ground
        got = city_ground.pixels_in(self.bbox, 50, 50, self.ring)
        self.assertAlmostEqual(got.mean(), 0.5, delta=0.03)
        self.assertTrue(got[-2, 1])                 # the south-west corner
        self.assertFalse(got[1, -2])                # and not the north-east

    def test_lines_are_cut_at_it(self):
        from src import city_ground
        a, b = _HERE.to_latlng(-10, 0), _HERE.to_latlng(10, 0)
        got = city_ground.lines_in([{"elevation_m": 650, "segments": [
            [list(a), list(b)]]}], self.ring)
        end = _HERE.to_xy(*got[0]["segments"][0][-1])
        self.assertAlmostEqual(abs(end[0]) % 10, 0.0, delta=0.05)
        self.assertEqual(len(got[0]["segments"]), 1)
        out = city_ground.lines_in([{"elevation_m": 1, "segments": [
            [list(_HERE.to_latlng(8, 8)), list(_HERE.to_latlng(9, 9))]]}],
            self.ring)
        self.assertEqual(out, [])


@unittest.skipIf(np is None, "numpy not installed")
class TestTheWaterOfAYard(unittest.TestCase):
    """The survey's own ground (``tests/test_city_ground.py``'s), routed past
    the box and cut back to it."""

    def _pixels(self, ground, **options):
        from tests.test_city_ground import FakeGround, pixels
        fake = FakeGround(ground)
        bbox = fake.bbox(12.0, 12.0, 40.0, 40.0)
        got = fake.generate(bbox, want_water=True, want_contours=False,
                            want_slope_overlay=True, **options)
        self.assertTrue(got["ok"], got)
        self.assertEqual(got["water_bbox"], bbox)
        return fake, bbox, got, pixels

    def test_no_false_stream_runs_down_the_pictures_side(self):
        """Ground falling to the north-west leaves over the north edge and the
        west; kept on the grid, it ran along both and drew a stream there."""
        def slant(e, n):
            return 600.0 + 0.04 * e - 0.04 * n
        _f, _b, got, pixels = self._pixels(slant)
        pic = pixels(got["water_png_bytes"])[..., 3] > 0
        edge = 6                                       # a routing step and more
        rim = np.concatenate([pic[:edge].any(axis=0), pic[:, :edge].any(axis=1)])
        # Lines that cross the edge are there; a line along it is not.
        self.assertLess(rim.mean(), 0.5)

    def test_what_stands_is_counted_in_the_yard_alone(self):
        def pits(e, n):
            deep = np.minimum(np.hypot(e - 17, n - 17), np.hypot(e - 35, n - 35))
            return 600.0 + np.minimum(0.5, 0.2 * deep) + 0.001 * e
        from tests.test_city_ground import FakeGround
        fake = FakeGround(pits)
        west = [fake.survey.map_latlng(fake.west + x, fake.south + y)
                for x, y in ((12, 12), (24, 12), (24, 40), (12, 40))]
        ring = [[lng, lat] for lat, lng in west]
        ring.append(ring[0])
        _f, _b, both, _p = self._pixels(pits)
        _f, _b, one, pixels = self._pixels(pits, only=ring)
        self.assertGreater(one["stats"]["standing_m2"], 3.0)
        self.assertAlmostEqual(one["stats"]["standing_m2"] * 2,
                               both["stats"]["standing_m2"], delta=4.0)
        slope = pixels(one["slope_png_bytes"])
        self.assertEqual(int(slope[:, -10:, 3].max()), 0)   # the neighbour's
        self.assertEqual(int(slope[10:-10, 3:20, 3].min()), 255)

    def test_no_colour_under_a_roof(self):
        from tests.test_city_ground import FakeGround
        fake = FakeGround(lambda e, n: 600.0 + 0.05 * e)
        house = [fake.survey.map_latlng(fake.west + x, fake.south + y)
                 for x, y in ((20, 20), (30, 20), (30, 30), (20, 30), (20, 20))]
        _f, _b, got, pixels = self._pixels(
            lambda e, n: 600.0 + 0.05 * e,
            yard={"built": [[[lng, lat] for lat, lng in house]]})
        slope = pixels(got["slope_png_bytes"])
        h, w = slope.shape[:2]
        self.assertEqual(int(slope[h // 2, int(w * 13 / 28), 3]), 0)
        self.assertEqual(int(slope[h // 2, int(w * 3 / 28), 3]), 255)


class TestTheLegendsKey(unittest.TestCase):

    @skip_without_node
    def test_the_colours_are_named_and_only_the_pictures_own(self):
        chunks = "\n".join(
            (_ROOT / "html" / "map" / f).read_text(encoding="utf-8")
            for f in ("10-plant-key.js", "12-legend.js"))
        got = run_node(chunks + """
        var on = {analysis: {slope: [{colour: '#9bca9d', label: 'Level (under 2)'},
          {colour: 'red;x', label: '<b>'}], water: true, stands: true}};
        console.log(JSON.stringify([legendModel(on, legendDetail),
          legendHtml(legendModel(on, legendDetail)),
          legendModel({analysis: {slope: []}}, legendDetail)]));""")
        model, html, none = got
        self.assertEqual([s["title"] for s in model],
                         ["How steep the ground is", "Analysis"])
        self.assertEqual([i["label"] for i in model[1]["items"]],
                         ["Where rain gathers (bigger is more)",
                          "Where rain would stand"])
        self.assertIn("background:#9bca9d", html)
        self.assertNotIn("red;x", html)              # a design file's own words
        self.assertIn("&lt;b&gt;", html)
        self.assertEqual(none, [])

    def test_the_water_words_are_a_persons(self):
        from src import water_flow
        self.assertEqual(water_flow.water_words(
            {"stats": {"n_ponding": 7, "standing_m2": 5.4}})[1],
            "It would stand on about 5 m², in cyan.")
        self.assertIn("nowhere", water_flow.water_words({"stats": {}})[1])
        # The picture goes on past the outline and the figure does not.
        lot = {"n_ponding": 9, "standing_m2": 1.2, "yard": {"yard": True}}
        self.assertIn("about 1 m² of your yard, in cyan",
                      water_flow.water_words({"stats": lot})[1])
        self.assertIn("nowhere in your yard", water_flow.water_words(
            {"stats": dict(lot, n_ponding=0, standing_m2=0)})[1])
        coarse = water_flow.water_words({"stats": {"water_dem_coarse": True,
                                                   "n_ponding": 3}})
        self.assertEqual(len(coarse), 1)
        self.assertIn("not a yard's", coarse[0])


class TestThePage(unittest.TestCase):
    """The page itself, in the window."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        from src.site_panel import SitePanel
        cls.panel = SitePanel()

    def test_it_opens_on_the_question_and_on_the_yard(self):
        p = self.panel
        self.assertIn("which way your yard falls", p._slope_said.text())
        self.assertEqual(p._auto_area_source.currentData(), "boundary")
        self.assertFalse(p._slope_key.isVisibleTo(p._slope_box))

    def test_generate_asks_for_what_is_ticked(self):
        got = []
        self.panel.auto_terrain_requested.connect(got.append)
        self.panel._auto_want_water.setChecked(True)
        self.panel._on_auto_terrain_generate()
        self.panel._auto_want_water.setChecked(False)
        self.assertEqual(got[0]["area_source"], "boundary")
        self.assertTrue(got[0]["want_water"])
        self.assertEqual(got[0]["interval_m"], 0.5)

    def _main(self):
        main = mock.Mock(site_panel=self.panel, _slope_drawn=None,
                         _ground_picture="", _ground_recent=None, _zones=None)
        main._map_events._project_boundary_latlng.return_value = None
        return main

    SAID = {"parts": [{"name": "front", "bearing": 180.0, "toward": "street",
                       "fall_m": 0.34, "range_m": 0.35, "slope_pct": 3.2,
                       "m2": 149.0}],
            "house": {"toward": [["south-east", 0.05]], "read": 4, "away": 2},
            "bands_m2": [50.0, 90.0, 0, 0, 0, 0], "mean_pct": 3.0,
            "max_pct": 5.0, "yard": True}

    def test_what_came_back_is_said_and_an_undo_has_it_again(self):
        from src import slope_page
        main, bbox = self._main(), {"south": 1, "north": 2, "west": 3, "east": 4}
        result = {"stats": {"yard": self.SAID}, "slope_png_bytes": b"png",
                  "slope_bbox": bbox, "bbox": bbox, "source": "a survey",
                  "resolution_m": 0.4}
        slope_page.show(main, result, False)
        self.assertIn("about 35 cm toward the street", self.panel._slope_said.text())
        self.assertIn("color:#ffcc80", self.panel._slope_said.text())
        self.assertTrue(self.panel._slope_key.isVisibleTo(self.panel._slope_box))
        self.assertIn("Gentle", self.panel._slope_key.text())
        self.assertNotIn("Moderate", self.panel._slope_key.text())

        # Undone, and done again: the picture is this sitting's own.
        slope_page.show_saved(main, {})
        self.assertIn("which way your yard falls", self.panel._slope_said.text())
        data = {"slope_overlay": {"bbox": bbox, "stats": {"yard": self.SAID}}}
        slope_page.show_saved(main, data)
        main.map_widget.draw_slope_overlay.assert_called_once()
        key = main.map_widget.draw_slope_overlay.call_args.args[3]
        self.assertEqual([k["label"] for k in key],
                         ["Level (under 2 cm in a metre)", "Gentle (2 to 5)"])

        # Opened another day: the words, and that the picture is not kept.
        slope_page.put_away(main)
        main.map_widget.reset_mock()
        slope_page.show_saved(main, data)
        main.map_widget.draw_slope_overlay.assert_not_called()
        self.assertIn("toward the street", self.panel._slope_said.text())
        self.assertEqual(self.panel._auto_status.text(), slope_page.NOT_KEPT)
        slope_page.put_away(main)

    def test_a_drawn_map_follows_its_ticks(self):
        """*Water flow* ticked beside a drawn map drew nothing and said nothing
        until *Generate* was pressed again (V5.13, F475)."""
        from src import slope_page
        p, main = self.panel, self._main()
        bbox = {"south": 1, "north": 2, "west": 3, "east": 4}
        main._slope_area = "viewport"
        slope_page.show(main, {"bbox": bbox, "stats": {"yard": self.SAID},
                               "slope_png_bytes": b"png", "slope_bbox": bbox},
                        False)
        p._auto_want_water.setChecked(True)
        self.assertTrue(p._slope_timer.isActive())
        p._slope_timer.stop()
        slope_page._again(main)
        main._map_events._on_terrain_bbox_ready.assert_called_once_with(bbox)
        self.assertTrue(main._pending_terrain_config["want_water"])
        # The yard's outline is read as it is now, not as it was then.
        main._slope_area = "boundary"
        slope_page._again(main)
        asked = main._map_events._on_auto_terrain_requested.call_args.args[0]
        self.assertEqual((asked["area_source"], asked["want_water"]),
                         ("boundary", True))

        # The water comes, and the undo of it takes its tick with it.
        slope_page.show(main, {"bbox": bbox, "stats": {"yard": self.SAID},
                               "slope_png_bytes": b"png", "slope_bbox": bbox,
                               "water_png_bytes": b"wet", "water_bbox": bbox},
                        True)
        slope = {"bbox": bbox, "stats": {"yard": self.SAID}}
        slope_page.show_saved(main, {"slope_overlay": slope})
        self.assertFalse(p._auto_want_water.isChecked())
        self.assertFalse(p._slope_timer.isActive())      # it asks for nothing
        slope_page.show_saved(main, {"slope_overlay": slope,
                                     "water_overlay": {"bbox": bbox}})
        self.assertTrue(p._auto_want_water.isChecked())

        # The colours off: the lines and the words stay, and so do the colours
        # for an undo.
        slope_page.show(main, {"bbox": bbox, "stats": {"yard": self.SAID}},
                        False)
        slope_page.show_saved(main, {"auto_contours": [{}]})
        self.assertIn("toward the street", p._slope_said.text())
        self.assertFalse(p._auto_want_slope.isChecked())
        main.map_widget.reset_mock()
        slope_page.show_saved(main, {"slope_overlay": slope})
        main.map_widget.draw_slope_overlay.assert_called_once()

        # Cleared, or another design: a tick is for Generate again.
        slope_page.clear(p)
        main._map_events.reset_mock()
        slope_page._again(main)
        main._map_events._on_auto_terrain_requested.assert_not_called()
        p._auto_want_water.setChecked(False)
        p._slope_timer.stop()
        slope_page.put_away(main)

    def test_with_no_outline_it_reads_what_the_map_shows(self):
        from src import slope_page
        main, config = self._main(), {"area_source": "boundary"}
        self.assertEqual(slope_page.area(main, config), "viewport")
        self.assertEqual(config["area_source"], "viewport")
        main._map_events._project_boundary_latlng.return_value = [(1, 2)] * 3
        self.assertEqual(slope_page.area(main, {"area_source": "boundary"}),
                         "boundary")

    def test_the_survey_fills_an_elevation_nobody_answered(self):
        from src import slope_page
        pin = {"elevation_m": 642.92, "slope_pct": 3.68, "slope_deg": 2.1,
               "aspect_deg": 244.8, "aspect": "SW", "source": "the City"}
        main = self._main()
        for standing, want in (("Unavailable", "642.9 m"), ("640.0 m", "640.0 m")):
            self.panel._lbl_elev.setText(standing)
            slope_page.show(main, {"stats": {"pin": pin}}, False)
            self.assertEqual(self.panel._lbl_elev.text(), want)
        slope_page.put_away(main)


if __name__ == "__main__":
    unittest.main()
