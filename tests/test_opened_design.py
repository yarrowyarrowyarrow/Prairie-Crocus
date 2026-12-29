"""
tests/test_opened_design.py — opening a design changes nothing in it (V5.09,
F416), and nothing of the last one stays (V5.13, F437).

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
               "snow_cover_range": [90, 112],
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

    def test_a_winter_read_from_blanks_is_no_reading(self):
        """V5.13 (F502): a design saved before it says "unreliable, 0 days",
        because the archive had not answered. It is asked again, and until
        somebody answers nothing is said."""
        old = {"reliability": "unreliable", "snow_cover_days": 0.0,
               "freeze_thaw_cycles": 56.0, "midwinter_thaw_days": 25.0,
               "rain_on_snow_days": 0.0, "years_used": 6,
               "source": "Open-Meteo / ERA5-Land (modelled snowpack)"}
        self.assertEqual(set(site_fetch.saved(dict(READ, winter=old))),
                         set(READ) - {"winter"})
        self.assertNotIn("winter", site_fetch.kept(dict(READ, winter=old)))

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


class WhereToLook(unittest.TestCase):
    """At a design with no outline of the yard (V5.13): a pin and a bed is how
    a yard begins."""

    #: Metres, near enough: a degree of latitude, and one of longitude at 53.5°.
    UP, ALONG = 111320.0, 66216.0

    def _at(self, east, north):
        return [HERE[1] + east / self.ALONG, HERE[0] + north / self.UP]

    def _thing(self, kind, *spots):
        ring = [self._at(*s) for s in spots]
        geometry = ({"type": "Point", "coordinates": ring[0]} if len(ring) == 1
                    else {"type": "Polygon", "coordinates": [ring + ring[:1]]})
        return {"type": "Feature", "geometry": geometry,
                "properties": {"element_type": kind}}

    def _seen(self, *things, pin=None):
        """The box in metres east and north of HERE: west, south, east, north."""
        from src.opened_design import where
        sc = {} if pin is None else {
            "longitude": self._at(*pin)[0], "latitude": self._at(*pin)[1]}
        box = where({"features": list(things), "properties": {"site_config": sc}})
        if box is None:
            return None
        south, west, north, east = box
        return tuple(round(v, 0) for v in (
            (west - HERE[1]) * self.ALONG, (south - HERE[0]) * self.UP,
            (east - HERE[1]) * self.ALONG, (north - HERE[0]) * self.UP))

    def test_a_bed_and_the_pin_beside_it(self):
        bed = self._thing("custom_shape", (10, 0), (16, 0), (16, 30), (10, 30))
        self.assertEqual(self._seen(bed, pin=(0, 10)), (-6, -6, 22, 36))
        self.assertEqual(self._seen(bed), (4, -6, 22, 36))

    def test_a_pin_somewhere_else_is_left_out(self):
        plant = self._thing("plant", (0, 0))
        self.assertEqual(self._seen(plant, pin=(900, 0)), (-6, -15, 6, 15))

    def test_what_a_scan_found_down_the_street_is_not_the_yard(self):
        bed = self._thing("custom_shape", (0, 0), (9, 0), (9, 20), (0, 20))
        far = [self._thing(k, (90, 0), (99, 0), (99, 9))
               for k in ("canopy_footprint", "osm_road", "existing_tree")]
        self.assertEqual(self._seen(bed, *far), self._seen(bed))

    def test_a_pin_alone_and_nothing(self):
        self.assertEqual(self._seen(pin=(0, 0)), (-6, -60, 6, 60))
        self.assertIsNone(self._seen())


class _TheWindow(unittest.TestCase):
    """The real window with the map's page loaded, and a place nobody answers
    questions about."""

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

    def _page_says(self, expression: str):
        """The value of ``expression`` in the map's page."""
        back = []
        self.win.map_widget.page().runJavaScript(expression, back.append)
        self._until(lambda: back, "the map's page did not answer")
        return back[0]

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


@unittest.skipUnless(_HAVE_QT, "PyQt6 and PyQt6-WebEngine needed")
class OpeningADesignChangesNothing(_TheWindow):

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
                                pin_label="1 Example Street NW, Edmonton",
                                soil_ph=7.4, soil_texture="Clay loam", **READ))
        self._is_as_it_was()
        for key in ("elevation", "winter", "soil"):
            self.assertEqual(self._kept[key], READ[key])
        said = self.win.site_panel.summary_text()
        self.assertIn("1 Example Street NW", said)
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


@unittest.skipUnless(_HAVE_QT, "PyQt6 and PyQt6-WebEngine needed")
class NothingOfTheLastDesignStays(_TheWindow):
    """A use test started its second yard with the first one's water running
    over the map and its garage's quarter turn."""

    def _half_a_bed(self):
        self.win._enter_shape_mode({"kind": "bed", "shape_type": "Bed",
                                    "stroke_color": "#2e7d32"})
        # A hundred pixels apart: a window nobody sees frames its yard small.
        self.win.map_widget.run_js(
            "[[0, 0], [100, 0], [100, 100]].forEach(function (p) {"
            " var at = map.containerPointToLatLng(p);"
            " handleShapeClick(at.lat, at.lng); });")
        self._until(lambda: self.win._corners_down == 3,
                    "the page never told of its corners")

    def test_undo_takes_back_the_last_corner_first(self):
        self._open(self._design())
        self.assertFalse(self.win._act_undo.isEnabled())
        self._half_a_bed()
        self.assertTrue(self.win._act_undo.isEnabled())
        self.win._do_undo()
        self.assertEqual(self.win._corners_down, 2)
        self._page_has_spoken()
        self.assertEqual(self._page_says("shapePoints.length"), 2)
        self.win._do_undo()
        self.win._do_undo()
        self.assertFalse(self.win._act_undo.isEnabled())
        self._page_has_spoken()
        self.assertEqual(self._page_says("[shapePoints.length, currentMode]"),
                         [0, "shape"], "the tool went with its corners")
        self.assertEqual(len(self.win._project["features"]), 1,
                         "undo took the outline, not the corner")

    def test_esc_in_the_page_says_so_whatever_was_in_hand(self):
        self._open(self._design())
        self._half_a_bed()
        self.assertIn("click its corners", self.win._sb_mode.text())
        self.win.map_widget.run_js("setMode('none');")       # what its Esc does
        self._until(lambda: self.win._current_mode == "none",
                    "the window still held the tool")
        self.assertEqual(self.win._sb_mode.text(), "")
        self.assertEqual(self.win._corners_down, 0)

    def test_the_map_goes_to_a_yard_with_no_outline(self):
        """It went to the outline or nowhere: a pin and a bed, opened the next
        day, were on a map that stood where the last yard is."""
        self._open(self._design())
        self._page_has_spoken()
        there = self._design()
        bed = there["features"][0]
        bed["properties"] = {"element_type": "custom_shape", "kind": "bed",
                             "shape_id": "s1", "shape_type": "Garden Bed"}
        for corner in bed["geometry"]["coordinates"][0]:
            corner[0] += 0.05
            corner[1] -= 0.03
        self._open(there)
        lat, lng = self._page_says("[map.getCenter().lat, map.getCenter().lng]")
        self.assertAlmostEqual(lat, HERE[0] - 0.03 + 0.5e-4, places=4)
        self.assertAlmostEqual(lng, HERE[1] + 0.05 + 1e-4, places=4)

    def test_nor_does_the_page_of_a_plant(self):
        self._open(self._design())
        from src.db.plants import get_all_plants
        self.win.species_flyout.show_plant(get_all_plants()[0], placed=10)
        self.win._chosen_on_map = {"plant_id": 1, "lat": 1.0, "lng": 2.0}
        self.assertFalse(self.win.species_flyout.isHidden())
        self._open(self._design())
        self.assertTrue(self.win.species_flyout.isHidden())
        self.assertIsNone(self.win._chosen_on_map)

    def _left_behind(self):
        """Half a bed, a run of water, a quarter turn, an address typed, the
        sun's arc, and its third summer."""
        self._half_a_bed()
        self.win.planning_panel._timeline_page.slider.setValue(3)
        self.win._render_sun_path({"date": "2026-06-21"}, *HERE)
        self.win.site_panel._addr_input.setText("1 Example Street")
        self.win._runoff = [SimpleNamespace(as_map=lambda: {
            "key": "d1", "path": [list(HERE), [HERE[0], HERE[1] + 1e-4]]})]
        from src import runoff_flow
        runoff_flow.redraw(self.win)
        self.win.map_widget.run_js("_areaBearing = 90;")

    def _is_clean(self):
        self._page_has_spoken()
        self.assertEqual(self._page_says(
            "[shapePoints.length, currentMode, runoffItems().length, _areaBearing,"
            " drawnItems.getLayers().length]"), [0, "none", 0, 0, 0])
        self.assertEqual(self._page_says("[!!sunPathLayer]"), [False])
        self.assertIsNone(self.win._active_sun_state)    # Undo drew it again
        self.assertEqual(self.win.analysis_panel._sun_info.text(), "")
        self.assertEqual(
            self.win.planning_panel._timeline_page.slider.value(), 0,
            "the new yard's plants were drawn at the last one's summer")
        self.assertEqual(self.win._runoff, [])
        self.assertEqual(self.win._corners_down, 0)
        self.assertEqual(self.win._sb_mode.text(), "")
        self.assertEqual(self.win.site_panel._addr_input.text(), "")

    def test_a_new_one(self):
        self._open(self._design())
        self._left_behind()
        self.win._modified = False
        self.assertTrue(self.win._on_new())
        self._is_clean()

    def test_the_address_box_is_in_sight(self):
        """*New*, and "1. Find your yard", over a page scrolled to its soil."""
        bar = self.win.site_panel.info_page.verticalScrollBar()
        self.win._modified = False
        for how in (self.win._on_new,
                    self.win.site_panel.focus_address_search):
            bar.setRange(0, 500)            # a page nobody sees has no length
            bar.setValue(400)
            how()
            self.assertEqual(bar.value(), 0)

    def test_an_opened_one(self):
        self._open(self._design())
        self._left_behind()
        self._open(self._design())
        self._is_clean()

    def test_a_layer_switched_off_is_off_when_all_is_drawn_again(self):
        """V5.13 (F513): *Structures* off, and an undo or an opening put the
        house, the beds and the bench back with the switch still off; *Plants*,
        the trees already there. *Structures* is in sight only with the advanced
        tools, and is on without them."""
        from src import advanced_tools
        ticked = mock.patch.object(advanced_tools, "is_on", lambda *_: True)
        ticked.start()
        self.addCleanup(ticked.stop)
        project = self._design()
        at = lambda dx: [HERE[1] + dx * 1e-5, HERE[0] + 3e-5]
        bench = {"id": "bench", "name": "Bench", "icon": "🪑",
                 "shape": "rectangle", "size_m": 1.8}
        for dx, props in ((2, {"element_type": "structure", "name": "Bench",
                               "struct_id": "bench", "size_m": 1.8,
                               "struct_def": bench}),
                          (6, {"element_type": "existing_tree",
                               "struct_id": "existing_tree",
                               "canopy_radius_m": 2.0, "height_m": 7.0})):
            project["features"].append({
                "type": "Feature", "properties": props,
                "geometry": {"type": "Point", "coordinates": at(dx)}})
        self._open(project)
        bar = self.win.toolbar
        there = ("Object.values(structureMarkers).map(function (g) { return ["
                 "g._pdStruct.structId, map.hasLayer(g)]; }).sort()")
        both = [["bench", True], ["existing_tree", True]]
        self._page_has_spoken()
        self.assertEqual(self._page_says(there), both)
        for switch, off in ((bar._act_structures_layer, 0),
                            (bar._act_plants_layer, 1)):
            now = [list(b) for b in both]
            now[off][1] = False
            self.addCleanup(switch.setChecked, True)
            with self.subTest(switch.text()):
                switch.setChecked(False)
                with self.win._persistence.checkpoint("a taller tree"):
                    self.win._project["features"][-1]["properties"][
                        "height_m"] = 9.0
                self.win._do_undo()
                self._page_has_spoken()
                self.assertEqual(self._page_says(there), now, "after an undo")
                self._open(copy.deepcopy(project))
                self._page_has_spoken()
                self.assertEqual(self._page_says(there), now, "after an open")
            switch.setChecked(True)
        self._page_has_spoken()
        self.assertEqual(self._page_says(there), both)

    def test_water_still_being_followed_for_the_last_one_is_not_drawn(self):
        from src import runoff_flow
        self._open(self._design())
        was = self.win._project
        self._open(self._design())
        with mock.patch.object(runoff_flow, "_show") as show:
            runoff_flow._arrived(self.win, ["its water"], was)
            show.assert_not_called()
            runoff_flow._arrived(self.win, ["its own"], self.win._project)
            show.assert_called_once_with(self.win, ["its own"])

    def test_the_3d_window_starts_over(self):
        """It had opened on the last design's autumn, or with the walker
        behind its back fence (``tests/test_scene3d_window.py`` holds what
        starting over is)."""
        from src import scene3d_doors_flow
        self._open(self._design())
        was = getattr(self.win, "_scene3d_window", None)
        self.win._scene3d_window = there = mock.MagicMock()
        try:
            with mock.patch.object(scene3d_doors_flow, "start_over") as again:
                self._open(self._design())
                again.assert_called_once_with(there)
        finally:
            self.win._scene3d_window = was


if __name__ == "__main__":
    unittest.main()
