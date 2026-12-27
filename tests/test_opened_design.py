"""
tests/test_opened_design.py — opening a design changes nothing in it (V5.09,
F416).

The owner's review of V5.04, item 5: a saved design was marked changed a second
or two after it was opened, so closing asked about saving a design nobody had
touched. The map told the app of the design's own pin as it would of one just
put down, and the Site page asked for every reading again and stored the
answers.

Held here in the real window, with the map's page loaded: the page is what told.
"""

import copy
import os
import sys
import time
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402
from src import site_data_flow, site_fetch  # noqa: E402
_TMP = temp_db("opened_design.db")

try:
    import PyQt6.QtWebEngineWidgets  # noqa: F401
    _HAVE_QT = True
except Exception:                                          # noqa: BLE001
    _HAVE_QT = False

HERE = (53.5232, -113.4935)
#: What a pin online brings, as a design keeps it. The figures are nobody's.
READ = {
    "elevation": {"elevation_m": 671.0, "slope_pct": 2.0, "slope_deg": 1.15,
                  "aspect_deg": 180.0, "aspect": "S",
                  "source": "Copernicus DEM 30m (via Open-Meteo)"},
    "winter": {"reliability": "reliable", "snow_cover_days": 101.0,
               "freeze_thaw_cycles": 30, "midwinter_thaw_days": 9,
               "rain_on_snow_days": 2, "source": "Open-Meteo / ERA5-Land"},
    "soil": {"summary": {"ph_top": 7.4, "texture_class": "Clay loam"},
             "source": "SoilGrids v2.0 (ISRIC)"},
    "rainfall": {"annual_mm": 455.0, "monthly_mm": [20.0] * 5 + [80.0, 95.0]
                 + [36.0] * 5, "years_used": 30,
                 "source": "Environment Canada 1981–2010 normal — Edmonton"},
    "hardiness": {"zone": "3b", "source": "NRCan plant hardiness zones (local)"},
}


class WhatIsKeptOfASavedDesign(unittest.TestCase):

    def test_what_a_service_said_stands_and_the_apps_own_is_read_again(self):
        """The zone, a station's rain and a region's typical soil come from the
        app's own files: a newer app may know better, and reading is free."""
        self.assertEqual(site_fetch.kept(READ),
                         {"elevation", "winter", "soil"})
        typical = {"soil": dict(READ["soil"], fallback=True)}
        self.assertEqual(site_fetch.kept(typical), frozenset())
        far = {k: dict(READ[k], source="Open-Meteo / ERA5-Land")
               for k in ("rainfall", "hardiness")}
        self.assertEqual(site_fetch.kept(far), {"rainfall", "hardiness"})

    def test_a_reading_that_is_not_one_is_left_out(self):
        """A design file is somebody else's JSON."""
        self.assertEqual(site_fetch.saved(
            {"soil": "loam", "rainfall": None, "elevation": 668.0,
             "winter": {}, "hardiness": READ["hardiness"], "latitude": 53.5}),
            {"hardiness": READ["hardiness"]})

    def test_a_pin_that_goes_or_moves_takes_its_place_with_it(self):
        """The readings are trusted at the next opening, so they have to be
        this pin's: the winter and the wind stayed with a pin removed."""
        main = SimpleNamespace(plant_panel=mock.MagicMock())
        sc = dict(READ, latitude=1.0, longitude=2.0, yard_setting="back",
                  soil_ph=7.4, soil_texture="Clay loam", wind_mean_kmh=14.0,
                  wind_prevailing_deg=270.0, wind_exposure="moderate",
                  data_fetched_at="2026-12-27T00:00:00Z")
        site_data_flow.forget(main, sc)
        self.assertEqual(sc, {"latitude": 1.0, "longitude": 2.0,
                              "yard_setting": "back"})
        main.plant_panel.set_soil_ph.assert_called_once_with(None)


@unittest.skipUnless(_HAVE_QT, "PyQt6 and PyQt6-WebEngine needed")
class OpeningADesignChangesNothing(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        from src import settings
        settings._CONFIG_PATH = os.path.join(_TMP, "config.json")
        from src.app import MainWindow
        cls.win = MainWindow()
        ready = []
        cls.win.map_widget.bridge.map_ready.connect(lambda: ready.append(1))
        cls._until(lambda: ready, "the map's page never loaded")

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "win", None) is None:
            return
        cls.win._modified = False
        cls.win.close()
        cls.win.deleteLater()

    @classmethod
    def _until(cls, done, why, seconds=30.0):
        end = time.monotonic() + seconds
        while not done():
            if time.monotonic() > end:
                raise AssertionError(why)
            cls._app.processEvents()
            time.sleep(0.005)

    def setUp(self):
        """Every question the app asks about a place, by its host, and no
        answer: a site asked for nothing it already has."""
        self.asked = []

        def _nobody_answers(url, timeout=0.0):
            self.asked.append(url.split("/")[2])

        for module in ("property_data", "climate", "wind"):
            patch = mock.patch(f"src.{module}._http_get_json", _nobody_answers)
            patch.start()
            self.addCleanup(patch.stop)

    def _page_has_spoken(self):
        """What the map's page was told to draw is drawn, and anything it had
        to say of it has arrived."""
        back = []
        self.win.map_widget.page().runJavaScript("1", back.append)
        self._until(lambda: back, "the map's page did not answer")
        end = time.monotonic() + 0.3
        self._until(lambda: time.monotonic() > end, "")

    def _design(self, **site):
        from src.project import new_project
        project = new_project("A saved yard")
        lat, lng = HERE
        project["features"].append({
            "type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [[
                [lng + dx, lat + dy] for dx, dy in (
                    (0, 0), (2e-4, 0), (2e-4, 1e-4), (0, 1e-4), (0, 0))]]},
            "properties": {"element_type": "property_boundary",
                           "boundary_id": "b1"}})
        project["properties"]["site_config"].update(copy.deepcopy(site))
        return project

    def _open(self, project):
        """``project`` opened as File → Open would, and left alone until the
        page has spoken and the Site page has finished asking."""
        from src.project import save_project
        path = os.path.join(_TMP, "saved.perma.geojson")
        save_project(project, path)
        arrived = []
        note = lambda result: arrived.append(result)       # noqa: E731
        self.win.site_panel.site_data_updated.connect(note)
        self.addCleanup(self.win.site_panel.site_data_updated.disconnect, note)
        self.win._modified = False
        self.win._load_from_path(path)
        if project["properties"]["site_config"].get("latitude") is not None:
            self._until(lambda: arrived, "the Site page never finished")
        self._page_has_spoken()
        return arrived

    def _is_as_it_was(self):
        self.assertFalse(self.win._modified, "opening it changed it")
        self.assertNotIn("*", self.win.windowTitle())
        self.assertEqual(self.win._undo_stack, [])

    @property
    def _kept(self):
        return self.win._project["properties"]["site_config"]

    def test_with_every_reading(self):
        from src.keyboard_help import show_panel
        show_panel(self.win.plant_panel)
        page = self.win._side_tabs.currentWidget()
        self._open(self._design(latitude=HERE[0], longitude=HERE[1],
                                pin_label="10423 81 Avenue NW, Edmonton",
                                soil_ph=7.4, soil_texture="Clay loam", **READ))
        self._is_as_it_was()
        for key in ("elevation", "winter", "soil"):
            self.assertEqual(self._kept[key], READ[key])
        said = self.win.site_panel.summary_text()
        self.assertIn("10423 81 Avenue NW", said)
        self.assertIn("Clay loam", said)
        self.assertEqual(self.win.site_panel._lbl_info_elev.text(), "671 m")
        self.assertEqual(self.win.plant_panel.picker.soil_ph(), 7.4)
        # Asked for the wind and the growing-degree days, which a design does
        # not hold and this computer had not seen, and for nothing it has.
        self.assertEqual(set(self.asked), {"archive-api.open-meteo.com"})
        self.assertLessEqual(len(self.asked), 2)
        # …and the page somebody was on stays where it was.
        self.assertIs(self.win._side_tabs.currentWidget(), page)

    def test_a_reading_nobody_answers_for_again_is_not_lost(self):
        """Typical soil is asked for again in case the service answers now,
        and stays when it does not. A site outside any pack keeps its rain."""
        soil = dict(READ["soil"], fallback=True, source="Regional approximation")
        self._open(self._design(latitude=43.65, longitude=-79.38, soil=soil))
        self.assertIn("rest.isric.org", self.asked)
        self.assertEqual(self._kept["soil"], soil)
        self.assertIn("Clay loam", self.win.site_panel.summary_text())
        self.assertEqual(self.win.site_panel._lbl_soil_ph.text(), "7.4",
                         "the row under Details went blank")
        self._is_as_it_was()

    def test_one_saved_without_its_readings_takes_them_quietly(self):
        """Pinned with no internet, or an example: they are fetched, kept with
        the design for its next save, and are no reason to ask for one."""
        with mock.patch("src.property_data.fetch_elevation",
                        return_value=READ["elevation"]):
            self._open(self._design(latitude=HERE[0], longitude=HERE[1]))
        self._is_as_it_was()
        self.assertEqual(self._kept["elevation"], READ["elevation"])
        self.assertEqual(self._kept["hardiness"]["zone"], self.win._current_zone)

    def test_one_with_no_place_says_no_zone(self):
        """The bottom line kept the last design's."""
        from src.project import new_project
        self._open(self._design(latitude=HERE[0], longitude=HERE[1], **READ))
        self.assertTrue(self.win._sb_zone.text().startswith("Zone 3"))
        self._open(new_project("Nowhere yet"))
        self.assertEqual(self.win._sb_zone.text(), "")
        self.assertIsNone(self.win._current_zone)

    def test_one_with_no_pin_does_not_keep_the_last_ones(self):
        """Its address, its soil and its region stayed on the page."""
        self._open(self._design(latitude=HERE[0], longitude=HERE[1],
                                pin_label="Somewhere else", soil_ph=7.4, **READ))
        self._open(self._design())
        self.assertFalse(self.win.site_panel.has_pin())
        self.assertEqual(self.win.site_panel.summary_text(), "")
        self.assertIsNone(self.win.plant_panel.picker.soil_ph())
        self._is_as_it_was()
        # Nor does a pin nobody named take the last one's address.
        self._open(self._design(latitude=HERE[0], longitude=HERE[1]))
        self.assertNotIn("Somewhere else", self.win.site_panel.summary_text())

    def test_a_pin_a_person_puts_down_is_still_a_change(self):
        self._open(self._design())
        done = []
        note = lambda result: done.append(result)          # noqa: E731
        self.win.site_panel.site_data_updated.connect(note)
        self.addCleanup(self.win.site_panel.site_data_updated.disconnect, note)
        self.win.map_widget.place_site_pin(*HERE, "Home")
        self._until(lambda: done, "the map never told of the pin")
        self.assertTrue(self.win._modified)
        self.assertEqual((self._kept["latitude"], self._kept["longitude"]), HERE)
        self.assertIn("data_fetched_at", self._kept)
        self.assertTrue(self.win._undo_stack)

    def test_a_copy_recovered_after_a_crash_brings_its_pages_back(self):
        """Its notes, its field notes and the Design tab's plants came back
        only with the next edit, and the first word typed into the empty notes
        box replaced the ones recovered (V5.09)."""
        from src.controllers import persistence
        from src.project import save_project
        project = self._design(latitude=HERE[0], longitude=HERE[1], **READ)
        project["properties"]["notes"] = "The hose bib leaks."
        path = os.path.join(_TMP, "auto.perma.geojson")
        save_project(project, path)
        self._open(self._design())
        keeper = persistence.PersistenceController(self.win)
        with mock.patch.object(persistence, "autosave_path", lambda: path), \
                mock.patch("src.onboarding_flow.should_show_welcome",
                           return_value=False), \
                mock.patch.object(
                    persistence.QMessageBox, "question",
                    return_value=persistence.QMessageBox.StandardButton.Yes):
            keeper.maybe_offer_autosave_recovery()
        self._page_has_spoken()
        self.assertEqual(self.win.planning_panel.get_notes(),
                         "The hose bib leaks.")
        self.assertIn("Clay loam", self.win.site_panel.summary_text())
        self.assertTrue(self.win._modified, "recovered work is not on disk")


if __name__ == "__main__":
    unittest.main()
