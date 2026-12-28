"""
tests/test_half_circle.py — half a circle, as an area and as a ring of things
(V4.37, F375).

The owner, 19 December 2026: "For bed (and other feature) placements ability
to place a half circle (this can be added within the circle option)." Read
both ways the Yard tab has a circle: an area placed as a circle can be half of
one, and a circle of things can go half way round. The map draws both
(``html/map/05c-areas.js``, ``05f-yardpatterns.js``, run here under node) and
Python stores the area (``src/yard_patterns.half_circle``), held to the map's
outline point for point.
"""

import json
import math
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import qapp, run_node, skip_without_node  # noqa: E402
from src import yard_patterns as yp  # noqa: E402
from src.geometry import point_in_ring  # noqa: E402

_ROOT = Path(__file__).resolve().parent.parent
_MAP = _ROOT / "html" / "map"
_LAT, _LNG = 53.5, -113.5
_KX = 111320.0 * math.cos(math.radians(_LAT))

#: What 05c-areas.js leans on from its neighbours, for node.
_STUBS = """
var currentMode = 'shape', currentShape = null, map = null, shapePoints = [];
function _structureCorners() { return []; }
function updateYardPattern() { return false; }
function yardPatternClick() { return false; }
function finishShape() {}
"""


def _js(*parts) -> str:
    return "\n".join(parts)


def _metres(ring_lnglat):
    return [((p[0] - _LNG) * _KX, (p[1] - _LAT) * 111320.0)
            for p in ring_lnglat]


@skip_without_node
class TheMapsHalfCircleIsPythons(unittest.TestCase):

    def _map_outline(self, across, bearing):
        out = run_node(_js(
            _STUBS, (_MAP / "05c-areas.js").read_text(encoding="utf-8"),
            "console.log(JSON.stringify(areaOutline(%s, %s, %s, %s)));" % (
                json.dumps({"place": "circle", "place_half": True,
                            "place_across_m": across}), _LAT, _LNG, bearing)))
        return [[p[1], p[0]] for p in out]              # [lat, lng] → [lng, lat]

    def test_point_for_point(self):
        for across, bearing in ((6.0, 0.0), (26.0, 135.0), (3.0, 285.0)):
            mine = yp.half_circle(_LAT, _LNG, across, bearing)[:-1]
            theirs = self._map_outline(across, bearing)
            self.assertEqual(len(mine), len(theirs))
            for a, b in zip(mine, theirs):
                self.assertAlmostEqual(a[0], b[0], places=10)
                self.assertAlmostEqual(a[1], b[1], places=10)

    def test_r_turns_a_half_circle_all_the_way_round(self):
        out = run_node(_js(
            _STUBS, (_MAP / "05c-areas.js").read_text(encoding="utf-8"),
            "currentShape = {place: 'circle', place_half: true};",
            "var n = 0; for (var i = 0; i < 13; i++) if (turnPlacingArea()) n++;",
            "currentShape = {place: 'circle'}; var whole = turnPlacingArea();",
            "console.log(JSON.stringify([n, _areaBearing, whole]));"))
        # Thirteen turns of 15°: past 180°, which a rectangle wraps at, and a
        # whole circle does not turn.
        self.assertEqual(out, [13, 195, False])


class AHalfCircleOfGround(unittest.TestCase):

    def test_it_is_half_the_circle(self):
        ring = yp.half_circle(_LAT, _LNG, 26.0)
        from src.yard_kinds import ring_area_m2
        whole = math.pi * 13.0 ** 2
        # A 32-sided circle is 0.6% under the true one; so is its half.
        self.assertAlmostEqual(ring_area_m2(ring), whole / 2, delta=whole * 0.01)
        self.assertEqual(ring[0], ring[-1])

    def test_it_sits_in_the_middle_of_its_box(self):
        """The point clicked is the middle of the box it fills, so a row or a
        grid of them spaces as rectangles do."""
        pts = _metres(yp.half_circle(_LAT, _LNG, 10.0)[:-1])
        es, ns = [p[0] for p in pts], [p[1] for p in pts]
        self.assertAlmostEqual(min(es), -5.0, places=3)
        self.assertAlmostEqual(max(es), 5.0, places=3)
        self.assertAlmostEqual(min(ns), -2.5, places=3)
        self.assertAlmostEqual(max(ns), 2.5, places=3)
        self.assertEqual(yp.footprint({"place": "circle", "place_half": True,
                                       "place_across_m": 10.0}),
                         (5.0, 10.0, False))

    def test_its_round_side_is_toward_its_bearing(self):
        east = _metres(yp.half_circle(_LAT, _LNG, 10.0, 90.0)[:-1])
        # Turned to face east: the straight side on the west, 5 m wide.
        self.assertAlmostEqual(min(p[0] for p in east), -2.5, places=3)
        self.assertAlmostEqual(max(p[0] for p in east), 2.5, places=3)
        flat = [p for p in east if abs(p[0] + 2.5) < 1e-6]
        self.assertEqual(len(flat), 2)

    def test_an_area_placed_as_half_is_stored_as_half(self):
        cfg = {"kind": "bed", "place": "circle", "place_across_m": 8.0,
               "place_half": True}
        whole = dict(cfg, place_half=False)
        item = [{"lat": _LAT, "lng": _LNG, "bearing": 0.0}]
        half_f = yp.area_features(cfg, item)[0]
        whole_f = yp.area_features(whole, item)[0]
        self.assertAlmostEqual(half_f["properties"]["area_m2"],
                               whole_f["properties"]["area_m2"] / 2, delta=0.2)
        # The way it was placed is not a property of the area.
        self.assertNotIn("place_half", half_f["properties"])
        ring = half_f["geometry"]["coordinates"][0]
        self.assertTrue(point_in_ring(_LAT, _LNG, ring))


def _layout(b_east, b_north, fp, gap, turn="along", arc="half"):
    a = [_LAT, _LNG]
    b = [_LAT + b_north / 111320.0, _LNG + b_east / _KX]
    out = run_node(_js(
        (_MAP / "05f-yardpatterns.js").read_text(encoding="utf-8"),
        "console.log(JSON.stringify(yardPatternLayout(%s)));" % ", ".join(
            json.dumps(x) for x in ("circle", a, b, fp, gap, turn, arc))))
    return [((p["lng"] - _LNG) * _KX, (p["lat"] - _LAT) * 111320.0,
             p["bearing"]) for p in out]


_BED = {"len": 2.0, "wid": 1.1, "round": False}


@skip_without_node
class AHalfCircleOfThings(unittest.TestCase):

    def test_it_goes_half_way_round_toward_the_second_click(self):
        """Clicked due south at 12 m, as the park's beds open south of its
        fire: every bed on the south side, one at each end."""
        got = _layout(0.0, -12.0, _BED, 1.5, "across")
        self.assertGreater(len(got), 4)
        for e, n, _b in got:
            self.assertAlmostEqual(math.hypot(e, n), 12.0, places=3)
            self.assertLessEqual(n, 1e-6)
        ends = sorted((round(e, 3), round(n, 3)) for e, n, _b in
                      (got[0], got[-1]))
        self.assertEqual(ends, [(-12.0, 0.0), (12.0, 0.0)])

    def test_as_many_as_fit_at_their_size_and_the_gap(self):
        # Across the ring a bed takes its 1.1 m width plus the gap of arc.
        got = _layout(0.0, -12.0, _BED, 1.5, "across")
        self.assertEqual(len(got),
                         math.floor(math.pi * 12.0 / (1.1 + 1.5)) + 1)
        whole = _layout(0.0, -12.0, _BED, 1.5, "across", arc="")
        self.assertEqual(len(whole),
                         math.floor(2 * math.pi * 12.0 / (1.1 + 1.5)))

    def test_across_points_each_at_the_middle(self):
        for e, n, bearing in _layout(0.0, -12.0, _BED, 1.5, "across"):
            toward = math.degrees(math.atan2(e, n)) % 360
            self.assertAlmostEqual(min(abs(bearing - toward),
                                       360 - abs(bearing - toward)), 0.0,
                                   places=3)

    def test_a_whole_circle_is_what_it_was(self):
        """No arc, as a design made before V4.37 sends none."""
        a = [_LAT, _LNG]
        b = [_LAT, _LNG + 4.0 / _KX]
        src = (_MAP / "05f-yardpatterns.js").read_text(encoding="utf-8")
        log = {"len": 1.2, "wid": 1.2, "round": True}
        both = run_node(_js(src, "console.log(JSON.stringify(["
                            "yardPatternLayout('circle', %s, %s, %s, 0.6, 'along'),"
                            "yardPatternLayout('circle', %s, %s, %s, 0.6, 'along', '')]));"
                            % ((json.dumps(a), json.dumps(b), json.dumps(log)) * 2)))
        self.assertEqual(both[0], both[1])
        self.assertEqual(len(both[0]), 13)          # V3.82's figure

    def test_one_fits_when_the_ring_is_a_point(self):
        self.assertEqual(len(_layout(0.0, 0.0, _BED, 1.5)), 1)


try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class WithinTheCircleOption(unittest.TestCase):
    """The owner: "this can be added within the circle option". Neither list
    gained an entry; each circle gained a row that shows only with it."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls._app = qapp()

    def setUp(self):
        from src.yard_palette import YardPalette
        self.p = YardPalette()
        self.addCleanup(self.p.deleteLater)
        self.sent = []
        for sig in ("draw_area_requested", "place_object_requested"):
            getattr(self.p, sig).connect(
                lambda d, s=sig: self.sent.append((s, d)))

    def _shown(self, widget):
        return self.p._form.isRowVisible(widget)

    def test_an_area_as_half_a_circle(self):
        self.p.choose("bed")
        place, part = self.p._shape["place"], self.p._shape["part"]
        place.setCurrentIndex(place.findData("rectangle"))
        self.assertFalse(self._shown(part))
        place.setCurrentIndex(place.findData("circle"))
        self.assertTrue(self._shown(part))
        self.assertNotIn("place_half", self.p.placing())
        part.setCurrentIndex(part.findData(True))
        self.assertEqual(self.p.placing()["place_half"], True)
        self.p._on_verb()
        sig, props = self.sent[-1]
        self.assertEqual((sig, props["place"], props["place_half"]),
                         ("draw_area_requested", "circle", True))

    def test_half_a_circle_has_a_long_side(self):
        """A whole circle in a row has no long side to lay along it; half of
        one does."""
        self.p.choose("bed")
        place, part = self.p._shape["place"], self.p._shape["part"]
        place.setCurrentIndex(place.findData("circle"))
        how = self.p._pattern["how"]
        how.setCurrentIndex(how.findData("row"))
        self.assertFalse(self._shown(self.p._pattern["turn"]))
        part.setCurrentIndex(part.findData(True))
        self.assertTrue(self._shown(self.p._pattern["turn"]))

    def test_things_half_way_round(self):
        self.p.choose("bee_log")
        how, arc = self.p._pattern["how"], self.p._pattern["arc"]
        self.assertFalse(self._shown(arc))
        how.setCurrentIndex(how.findData("circle"))
        self.assertTrue(self._shown(arc))
        self.assertNotIn("arc", self.p.pattern())
        arc.setCurrentIndex(arc.findData("half"))
        self.assertEqual(self.p.pattern()["arc"], "half")
        self.p._on_verb()
        _sig, sd = self.sent[-1]
        self.assertEqual(sd["pattern"]["arc"], "half")
        # A row is never half way round.
        how.setCurrentIndex(how.findData("row"))
        self.assertNotIn("arc", self.p.pattern())

    def test_the_status_line_says_r_turns_it(self):
        from src.controllers.mode import shape_mode_words
        words = shape_mode_words({"place": "circle", "place_half": True,
                                  "place_across_m": 8})
        self.assertIn("half circle 8 m across", words)
        self.assertIn("R turns it", words)

    def test_the_status_line_names_what_is_drawn(self):
        """V5.09 (F418): *Draw a bed* said "Drawing an outline", which is the
        yard's, and then "Shape placed: Garden Bed"."""
        from src import yard_kinds
        from src.controllers.mode import shape_mode_words
        bed = yard_kinds.BY_KEY["bed"]
        self.assertTrue(shape_mode_words({"kind_words": bed.words}).startswith(
            "Bed — click its corners on the map"))

    def test_a_house_is_a_house_from_the_first_click(self):
        """V5.13: it was "Building" on the map, and in the line that said it
        was added, until the map was next drawn afresh from the design."""
        from unittest import mock
        from src import yard_kinds
        from src.controllers.mode import ModeController
        from src.project import feature_to_shape
        for key, options, words in (
                ("building", {"building": "house"}, "House"),
                ("building", {"building": "garage"}, "Garage"),
                ("bed", {}, "Bed")):
            main = mock.MagicMock()
            props = yard_kinds.drawn_props(key, **options)
            stored = dict(props)
            props.pop("element_type")
            ModeController(main)._enter_shape_mode(dict(
                props, kind_words=yard_kinds.BY_KEY[key].words))
            (cfg,), _ = main.map_widget.set_shape_mode.call_args
            self.assertEqual(cfg["kind_words"], words)
            self.assertEqual(main._area_config["kind_words"], words)
            again = feature_to_shape({
                "type": "Feature", "properties": stored,
                "geometry": {"type": "Polygon", "coordinates": [
                    [[0, 0], [1, 0], [1, 1], [0, 0]]]}})
            self.assertEqual(again["kind_words"], words)


if __name__ == "__main__":
    unittest.main()
