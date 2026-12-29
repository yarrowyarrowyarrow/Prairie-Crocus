"""
tests/test_wind_page.py — the Wind page's three switches act at once, by the
wind the page shows, and follow the design (V5.13, F438); and the page says first,
in words, which part of the yard the strong winds reach (F504).

Found walking four Edmonton yards through the app: four ticks and two buttons
for three things, two of them shelter by two rules; the shelter drawn for a west
wind while the dial beside it said west-northwest; Snow catch drawing nothing
with the region's wind on the page, and saying why for five seconds in the
bottom line; and a yard opened next with the last one's lee over its grass.

Builds a real MainWindow; skips without PyQt6 and its WebEngine.
"""

import json
import math
import os
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp, temp_db  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import src.settings as _settings_mod  # noqa: E402

_settings_mod._CONFIG_PATH = os.path.join(temp_db(prefix="sp_wind_page_"),
                                          "config.json")

LAT, LNG = 53.5, -113.5
_KX = 111320.0 * math.cos(math.radians(LAT))


def _qt_available():
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        return True
    except Exception:                                # noqa: BLE001
        return False


def _house(x=0.0):
    ring = [[LNG + (x + dx) / _KX, LAT + dy / 111320.0]
            for dx, dy in ((-4, -8), (4, -8), (4, 8), (-4, 8), (-4, -8))]
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring]},
            "properties": {"element_type": "canopy_footprint",
                           "shape_type": "Building (OSM)",
                           "caster_kind": "building", "height_m": 6.0,
                           "shape_id": f"house{x}"}}


def _rose(deg=292.5, winter=315.0):
    return {"annual": {"prevailing_deg": deg, "prevailing_label": "WNW",
                       "mean_speed": 17.0, "calm_pct": 3.0},
            "seasons": {"winter": {"prevailing_deg": winter}},
            "source": "Regional approximation", "approximate": True}


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TheWindPage(unittest.TestCase):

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

    def _sent(self, name):
        """What the map was last told by ``name(…)``, or None."""
        for call in reversed(self.js.call_args_list):
            got = re.match(rf"{name}\((.*)\);$", call[0][0], re.S)
            if got:
                body = got.group(1)
                if body.startswith("JSON.parse("):
                    return json.loads(json.loads(body[len("JSON.parse("):-1]))
                return body
        return None

    def _with_a_house(self):
        self._win._project["features"].append(_house())

    # ── one press, no button after it ────────────────────────────────────────

    def test_three_ticks_and_no_button_to_press_after_them(self):
        from PyQt6.QtWidgets import QCheckBox, QPushButton
        page = self.page._wind_page
        self.assertEqual([b.text() for b in page.findChildren(QPushButton)],
                         ["Refresh wind data"])
        boxes = page.findChildren(QCheckBox)
        self.assertEqual(len(boxes), 3)
        for box in boxes:
            self.assertFalse(box.isChecked(), box.text())

    def test_the_lee_is_drawn_for_the_wind_the_page_shows(self):
        self._with_a_house()
        self.page.set_wind_data(_rose(), None)
        self.assertEqual(self.page.wind_from(), 292)
        self.page._wind_shadow_chk.setChecked(True)
        drawn = self._sent("drawMergedWindShelter")
        self.assertEqual(drawn["wind_from_deg"], 292.0)       # it was 270
        self.assertEqual([b["strength"] for b in drawn["bands"]],
                         ["weak", "moderate", "strong"])

    def test_the_page_goes_by_the_strong_wind(self):
        """Fetched at last with real winds on it, the page set its dial to a
        light southerly in half the yards walked, the commonest wind by a few
        days, and advised a hedge across that."""
        from src.wind import compute_wind_rose

        def hours(n, month, deg, speed):
            return [{"month": month, "dir_deg": deg, "speed": speed}] * n
        rose = dict(compute_wind_rose(
            hours(101, 7, 157.5, 9.0) + hours(40, 1, 157.5, 9.0)
            + hours(30, 1, 292.5, 27.0)), source="Open-Meteo / ERA5")
        self._with_a_house()
        self.page.set_wind_data(rose, None)
        self.assertEqual(self.page.wind_from(), 292)
        self.assertIn("Most often from the SSE; the strong winds (orange and "
                      "red, 20 km/h and over) mostly from the WNW",
                      self.page._wind_status_lbl.text())
        self.page._snow_catch_chk.setChecked(True)            # the winter's too
        self.assertEqual(self._sent("drawSnowCatch")["wind_from_deg"], 292.5)

    def _outline(self):
        ring = [[LNG + x / _KX, LAT + y / 111320.0]
                for x, y in ((-8, -20), (8, -20), (8, 20), (-8, 20), (-8, -20))]
        self._win._project["features"].append({
            "type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring]},
            "properties": {"element_type": "property_boundary"}})

    def test_the_yard_is_said_first_and_follows_the_design(self):
        from src import wind_shadow_flow, yard_wind
        said = self.page._wind_said
        self.assertIn(yard_wind.BEFORE, said.accessibleName())
        self.page.set_wind_data(_rose(), None)
        live = self._win._wind_live
        fill = live._pages[self.page._wind_page]
        fill()
        self.assertIn(yard_wind.NO_OUTLINE, said.accessibleName())
        self._outline()
        self._with_a_house()
        live._timer.stop()
        self._win._mark_modified()                 # any edit asks again
        self.assertTrue(live._timer.isActive())
        live._timer.stop()
        fill()
        self.assertIn("west and north-west", said.accessibleName())
        self.assertIn("Your yard is open to", said.accessibleName())
        self._win._modified = False
        self._win._on_new()
        self.assertIn(yard_wind.BEFORE, said.accessibleName())
        self.assertIs(wind_shadow_flow.poke(object()), None)   # nothing to ask

    def test_a_regions_wind_does_not_say_how_often_it_is_calm(self):
        """It is one direction and one speed: "calm 0%" was a number nobody
        measured."""
        self.page.set_wind_data(_rose(), None)
        self.assertNotIn("calm", self.page._wind_status_lbl.text())
        self.page.set_wind_data(dict(_rose(), approximate=False), None)
        self.assertIn("calm 3%", self.page._wind_status_lbl.text())

    def test_another_wind_from_the_pin_turns_it(self):
        from src import wind_flow
        self._with_a_house()
        self.page._wind_shadow_chk.setChecked(True)
        wind_flow._apply(self._win, {"rose": _rose(180.0)}, persist=False)
        self.assertEqual(
            self._sent("drawMergedWindShelter")["wind_from_deg"], 180.0)

    def test_it_follows_an_edit_that_drags_nothing(self):
        """A house drawn, a fence taken away, an undo: only a dragged plant
        moved it."""
        from src import wind_shadow_flow
        self.page._wind_shadow_chk.setChecked(True)
        self.assertEqual(self._sent("drawMergedWindShelter")["bands"], [])
        self._with_a_house()
        self._win._mark_modified()
        self.assertTrue(self._win._wind_timer.isActive())
        self._win._wind_timer.stop()
        wind_shadow_flow.follow(self._win)
        self.assertTrue(self._sent("drawMergedWindShelter")["bands"])

    def test_nothing_is_worked_out_with_nothing_ticked(self):
        with mock.patch("src.wind_shadow.casters_from_project") as read:
            self._win._mark_modified()
            from src import wind_shadow_flow
            wind_shadow_flow.follow(self._win)
        read.assert_not_called()

    # ── the snow ─────────────────────────────────────────────────────────────

    def test_snow_catch_reads_the_rose_on_the_page(self):
        """With no internet it is the region's: the page showed it, and Snow
        catch drew nothing."""
        self._with_a_house()
        self.page.set_wind_data(_rose(winter=315.0), None)
        self.page._snow_catch_chk.setChecked(True)
        drawn = self._sent("drawSnowCatch")
        self.assertEqual(drawn["wind_from_deg"], 315.0)       # the winter's
        self.assertEqual([b["catch"] for b in drawn["bands"]],
                         ["light", "moderate", "deep"])
        self.assertTrue(self.page._wind_need_lbl.isHidden())

    def test_what_a_layer_waits_for_is_said_on_the_page(self):
        said = self.page._wind_need_lbl
        self.page._snow_catch_chk.setChecked(True)
        self.assertFalse(said.isHidden())
        self.assertIn("your yard's wind", said.text())
        self.page.set_wind_data(_rose(), None)
        self.page._wind_shadow_chk.setChecked(True)
        from src import wind_shadow_flow
        wind_shadow_flow.follow(self._win)
        self.assertEqual(said.text(), wind_shadow_flow.NOTHING_STANDS)  # once
        self._with_a_house()
        wind_shadow_flow.follow(self._win)
        self.assertTrue(said.isHidden())

    # ── the arrows ───────────────────────────────────────────────────────────

    def test_the_arrows_follow_the_dial_and_go_with_the_tick(self):
        self.page.set_wind_data(_rose(), None)
        self.page._wind_arrows.setChecked(True)
        drawn = self._sent("drawWindOverlay")
        self.assertEqual(drawn["direction_from"], 292)
        self.assertEqual(drawn["words"], "Wind from WNW (292°)")
        self.page._wind_dial.setValue(0)                      # due north: 0 was
        self.assertEqual(self._sent("drawWindOverlay")["direction_from"], 0)
        self.js.reset_mock()
        self._win._persistence.redraw()                       # clearAll took them
        self.assertEqual(self._sent("drawWindOverlay")["direction_from"], 0)
        self.page._wind_arrows.setChecked(False)
        self.assertEqual(self._sent("clearWindOverlay"), "")

    # ── undo, and another design ─────────────────────────────────────────────

    def test_an_undo_turns_the_dial_back_and_the_tick(self):
        self._with_a_house()
        self.page.set_wind_data(_rose(), None)
        self.page._wind_shadow_chk.setChecked(True)
        self.page._wind_dial.setValue(200)
        self.page.wind_shadow_commit.emit(200)                # let go
        self.assertEqual(
            self._sent("drawMergedWindShelter")["wind_from_deg"], 200.0)
        self._win._do_undo()
        self.assertEqual(self.page.wind_from(), 292)
        self.assertEqual(
            self._sent("drawMergedWindShelter")["wind_from_deg"], 292.0)
        self._win._do_undo()
        self.assertFalse(self.page._wind_shadow_chk.isChecked())

    def test_nothing_of_the_last_yards_wind_stays(self):
        self._with_a_house()
        self.page.set_wind_data(_rose(), None)
        for box in (self.page._wind_shadow_chk, self.page._snow_catch_chk,
                    self.page._wind_arrows):
            box.setChecked(True)
        self.js.reset_mock()
        self._win._modified = False
        self._win._on_new()
        for box in (self.page._wind_shadow_chk, self.page._snow_catch_chk,
                    self.page._wind_arrows):
            self.assertFalse(box.isChecked(), box.text())
        for name in ("clearWindShadow", "clearSnowCatch", "clearWindOverlay",
                     "clearShadeOverlay", "clearShadowPolygons"):
            self.assertIsNotNone(self._sent(name), name)
        self.assertIsNone(self.page.wind_rose())
        self.assertIn("your yard's pin", self.page._wind_status_lbl.text())


if __name__ == "__main__":
    unittest.main()
