"""
tests/test_ground_picture.py — one coloured picture of the ground at a time
(V5.13, F460).

Found walking a real yard through the Site tab: the slope's colours, the shade,
the planting zones and the ground out of the wind each stayed on the map until
its own Clear was found, four deep, and none of them could be read. The page's
half runs under Node over a stand-in for Leaflet's map; the app's half in a real
MainWindow (skips without PyQt6 and its WebEngine).
"""

import json
import os
import pathlib
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import (  # noqa: E402
    qapp, run_node, skip_without_node, temp_db)

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import src.settings as _settings_mod  # noqa: E402

_settings_mod._CONFIG_PATH = os.path.join(temp_db(prefix="sp_ground_picture_"),
                                          "config.json")

_MAP = pathlib.Path(__file__).resolve().parent.parent / "html" / "map"

#: A map that knows what is on it, and layers that say their names.
_STAND_IN = """
var on = [];
var map = {
  hasLayer: function (l) { return on.indexOf(l) >= 0; },
  removeLayer: function (l) { on = on.filter(function (x) { return x !== l; }); }
};
function layer(n) {
  return { n: n, addTo: function () { on.push(this); return this; } };
}
function seen() { return on.map(function (l) { return l.n; }).sort(); }
var out = {};
"""


def _run(steps: str) -> dict:
    return run_node("\n".join([
        _STAND_IN,
        (_MAP / "06c-one-picture.js").read_text(encoding="utf-8"),
        steps, "console.log(JSON.stringify(out));"]))


@skip_without_node
class OnTheMap(unittest.TestCase):

    def test_until_one_is_asked_for_all_there_is_shows(self):
        """A design opened with its contour lines has them on the map."""
        self.assertEqual(_run("""
            groundOn('slope', layer('lines')); groundOn('wind', layer('lee'));
            out.a = seen();""")["a"], ["lee", "lines"])

    def test_one_in_front_and_the_others_kept(self):
        got = _run("""
            var lines = groundOn('slope', layer('lines')),
                shade = groundOn('shade', layer('shade'));
            showGroundPicture('shade'); out.shade = seen();
            groundOn('slope', layer('colours')); out.still = seen();
            showGroundPicture('slope'); out.slope = seen();
            showGroundPicture(''); out.all = seen();""")
        self.assertEqual(got["shade"], ["shade"])
        self.assertEqual(got["still"], ["shade"])          # made, and not seen
        self.assertEqual(got["slope"], ["colours", "lines"])
        self.assertEqual(got["all"], ["colours", "lines", "shade"])

    def test_one_redrawn_while_it_is_put_aside_stays_aside(self):
        """Every edit draws the lee again, whatever a person is looking at."""
        got = _run("""
            var lee = groundOn('wind', layer('old lee'));
            showGroundPicture('slope');
            groundOff('wind', lee); groundOn('wind', layer('new lee'));
            out.a = seen(); showGroundPicture('wind'); out.b = seen();""")
        self.assertEqual(got, {"a": [], "b": ["new lee"]})

    def test_one_that_was_cleared_does_not_come_back(self):
        got = _run("""
            var a = groundOn('zones', layer('zones')), b = groundOn('shade', layer('shade'));
            showGroundPicture('shade'); groundOff('shade', b); out.bare = seen();
            groundOff('zones', a); showGroundPicture('zones'); out.gone = seen();
            groundOff('zones', null);""")
        self.assertEqual(got, {"bare": [], "gone": []})

    def test_a_layer_is_added_once(self):
        self.assertEqual(_run("""
            var a = layer('a'); groundOn('wind', a); groundOn('wind', a);
            showGroundPicture('wind'); out.a = seen();""")["a"], ["a"])

    def test_no_layer_of_a_picture_goes_round_it(self):
        """One ``addTo(map)`` of its own and a picture is on the map again under
        the others."""
        names = ("autoContourLayer slopeOverlayLayer waterOverlayLayer "
                 "shadeOverlayLayer shadowPolyLayer shadeZonesLayer windLayer "
                 "windShadowLayer windGhostLayer snowCatchLayer "
                 "contourLabelLayer").split()
        for path in sorted(_MAP.glob("*.js")):
            text = path.read_text(encoding="utf-8")
            for name in names:
                with self.subTest(file=path.name, layer=name):
                    self.assertNotRegex(text, rf"\b{name}\.addTo\(map\)")
                    self.assertNotRegex(text, rf"removeLayer\({name}\)")
                    self.assertNotRegex(
                        text, rf"\b{name} = L\.[^;]*?\.addTo\(map\);")

    def test_the_names_are_pythons(self):
        from src import ground_picture as gp
        text = (_MAP / "06c-one-picture.js").read_text(encoding="utf-8")
        listed = re.search(r"_GROUND_PICTURES = (\[.*?\]);", text).group(1)
        self.assertEqual(json.loads(listed.replace("'", '"')),
                         [gp.SLOPE, gp.SHADE, gp.ZONES, gp.WIND])


def _qt_available():
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        return True
    except Exception:                                # noqa: BLE001
        return False


_CELLS = [{"lat": 53.5, "lng": -113.5, "tag": "full_sun"},
          {"lat": 53.5001, "lng": -113.5, "tag": "full_shade"}]


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class InTheApp(unittest.TestCase):

    _win = None
    _error = None

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        try:
            from src.app import MainWindow
            cls._win = MainWindow()
        except Exception as exc:                     # noqa: BLE001
            cls._error = exc

    @classmethod
    def tearDownClass(cls):
        if cls._win is not None:
            cls._win._modified = False
            cls._win.close()
            cls._win.deleteLater()
            cls._win = None

    def setUp(self):
        if self._error is not None:
            self.skipTest(f"MainWindow construction failed in this env: "
                          f"{type(self._error).__name__}: {self._error}")
        self.page = self._win.analysis_panel
        self._win._modified = False
        self._win._on_new()
        self._win._clear_undo()
        patch = mock.patch.object(self._win.map_widget, "run_js")
        self.js = patch.start()
        self.addCleanup(patch.stop)

    def _front(self):
        """The picture the map was last told to show, or None."""
        for call in reversed(self.js.call_args_list):
            got = re.match(r'showGroundPicture\((.*)\);$', call[0][0])
            if got:
                return json.loads(got.group(1))
        return None

    def _sent(self, name):
        return [c[0][0] for c in self.js.call_args_list
                if c[0][0].startswith(name + "(")]

    def _open(self, page):
        """The page comes on screen, by its tab or its panel's."""
        from PyQt6.QtCore import QCoreApplication
        from PyQt6.QtGui import QShowEvent
        QCoreApplication.sendEvent(page, QShowEvent())

    def _slope(self):
        """What Generate does when the heights are in."""
        self._win._map_events._on_terrain_ready({
            "contours": [{"elevation_m": 640.0,
                          "segments": [[[53.5, -113.5], [53.501, -113.5]]]}],
            "bbox": {"south": 53.5, "north": 53.501, "west": -113.501,
                     "east": -113.5},
            "interval_m": 0.5, "stats": {}, "source": "x"})

    def _shade(self):
        self._win._shade_overlay_active = True
        self._win._last_shade_payload = {"kind": "vector", "bbox": {},
                                         "polygons": []}

    def _zones(self):
        self._win._map_events._on_shade_zones_ready([
            {"centroid_lat": c["lat"], "centroid_lng": c["lng"],
             "shade_tag": c["tag"], "zone_id": str(i), "shade_frac": 0.1}
            for i, c in enumerate(_CELLS)])

    # ── the one asked for last ───────────────────────────────────────────────

    def test_each_comes_to_the_front_when_it_is_asked_for(self):
        with mock.patch.object(self._win._map_events, "_run_worker"):
            self.page._wind_shadow_chk.setChecked(True)
            self.assertEqual(self._front(), "wind")
            self._slope()
            self.assertEqual(self._front(), "slope")
            self._win._project["properties"].setdefault(
                "site_config", {}).update(latitude=53.5, longitude=-113.5)
            self.page._on_show_shade()
            self.assertEqual(self._front(), "shade")
            self._zones()
            self.assertEqual(self._front(), "zones")
            self.page._snow_catch_chk.setChecked(True)
            self.assertEqual(self._front(), "wind")

    def test_a_tick_put_out_brings_nothing_up(self):
        self._slope()
        self.page._wind_shadow_chk.setChecked(True)
        self.js.reset_mock()
        self.page._wind_shadow_chk.setChecked(False)
        self.assertIsNone(self._front())                 # and not the slope's

    def test_an_edit_that_redraws_one_put_aside_leaves_it_there(self):
        from src import wind_shadow_flow
        self.page._wind_shadow_chk.setChecked(True)
        self._slope()
        self.js.reset_mock()
        wind_shadow_flow.follow(self._win)
        self.assertTrue(self._sent("drawMergedWindShelter"))
        self.assertIsNone(self._front())

    def test_the_clock_shows_the_shade_it_moves_and_makes_none(self):
        self._zones()
        self.page._emit_shade_for_scrub()
        self.assertEqual(self._front(), "zones")          # no shade was shown
        self._shade()
        with mock.patch.object(self._win._map_events, "_run_worker"):
            self.page._emit_shade_for_scrub()
        self.assertEqual(self._front(), "shade")

    # ── a page brings its own back ───────────────────────────────────────────

    def test_opening_a_page_brings_back_what_it_made(self):
        self._slope()
        self.page._wind_shadow_chk.setChecked(True)
        self._open(self._win.site_panel.slope_page)
        self.assertEqual(self._front(), "slope")
        self._open(self.page._wind_page)
        self.assertEqual(self._front(), "wind")

    def test_a_page_that_has_made_nothing_changes_nothing(self):
        self._slope()
        self.js.reset_mock()
        self._open(self.page._sun_page)
        self._open(self.page._wind_page)
        self.assertIsNone(self._front())

    def test_sun_and_shade_brings_back_the_later_of_its_two(self):
        self._zones()
        self._shade()
        from src import ground_picture as gp
        gp.choose(self._win, gp.SHADE)
        self._slope()
        self._open(self.page._sun_page)
        self.assertEqual(self._front(), "shade")
        gp.choose(self._win, gp.ZONES)
        self._slope()
        self._open(self.page._sun_page)
        self.assertEqual(self._front(), "zones")

    def test_the_arrows_drawn_for_a_new_wind_take_nothing_away(self):
        self._slope()
        self.page._wind_arrows.blockSignals(True)
        self.page._wind_arrows.setChecked(True)
        self.page._wind_arrows.blockSignals(False)
        self.js.reset_mock()
        self.page.wind_arrows_again()
        self.assertTrue(self._sent("drawWindOverlay"))
        self.assertIsNone(self._front())

    # ── Show on map says whether they are ────────────────────────────────────

    def test_the_zones_tick_is_true(self):
        tick = self.page._zones_show_cb
        self._zones()
        self.assertTrue(tick.isChecked())
        self._shade()
        from src import ground_picture as gp
        gp.choose(self._win, gp.SHADE)
        self.assertFalse(tick.isChecked())                 # the shade is shown
        tick.setChecked(True)
        self.assertEqual(self._front(), "zones")
        self.assertIn("true", self._sent("setShadeZonesVisible")[-1])

    def test_zones_a_person_has_hidden_stay_hidden(self):
        self._zones()
        self.page._zones_show_cb.setChecked(False)
        self._slope()
        self.js.reset_mock()
        self._open(self.page._sun_page)
        self.assertIsNone(self._front())

    # ── undo, and another design ─────────────────────────────────────────────

    def test_an_undo_gives_back_the_picture_that_was_there(self):
        self._zones()
        self._slope()
        self._win._do_undo()
        self.assertEqual(self._front(), "zones")
        self.assertTrue(self._sent("drawShadeZones"))
        self.assertTrue(self.page._zones_show_cb.isChecked())
        self._win._do_redo()
        self.assertEqual(self._front(), "slope")

    def test_taking_back_the_shade_gives_back_the_slope(self):
        self._win._project["properties"].setdefault(
            "site_config", {}).update(latitude=53.5, longitude=-113.5)
        self._slope()
        with mock.patch.object(self._win._map_events, "_run_worker"):
            self.page._on_show_shade()
        self.assertEqual(self._front(), "shade")
        self._shade()                                      # it has come
        self._win._persistence.commit_shade_undo()
        self._win._do_undo()
        self.assertEqual(self._front(), "slope")
        self._win._do_redo()
        self.assertEqual(self._front(), "shade")

    def test_an_undo_of_something_else_keeps_the_zones(self):
        """Taking back a plant took the zones with it, for good, and the tick
        went on saying they were on the map."""
        self._zones()
        with self._win._persistence.checkpoint("add a house"):
            self._win._project["features"].append({
                "type": "Feature", "geometry": {"type": "Point",
                                                "coordinates": [-113.5, 53.5]},
                "properties": {"element_type": "structure", "struct_id": "x"}})
        self.js.reset_mock()
        self._win._do_undo()
        self.assertEqual(len(self._sent("drawShadeZones")), 1)
        self.assertEqual(self._front(), "zones")

    def test_nothing_of_it_goes_to_the_next_design(self):
        self._zones()
        self.js.reset_mock()
        self._win._modified = False
        self._win._on_new()
        self.assertEqual(self._front(), "")
        self.assertTrue(self._sent("clearShadeZones"))
        from src import ground_picture as gp
        self.assertFalse(gp.there(self._win, gp.ZONES))


if __name__ == "__main__":
    unittest.main()
