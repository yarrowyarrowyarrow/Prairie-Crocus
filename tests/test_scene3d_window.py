"""
tests/test_scene3d_window.py — the 3D Preview window (V1.62).

Qt-gated smoke tests: the window constructs against a minimal fake main,
refresh() builds a Scene JSON from the live project and pushes it through
the viewer, the year slider re-pushes with the new year, and open_3d_view
keeps a singleton on the main. The viewer's run_js is overridden to
capture — no real page, no network, no DB (plants are resolved through
build_scene's get_plant default only if a plant feature exists; these
projects use existing-feature types to stay DB-free).
"""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def _qt_available():
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        from PyQt6.QtWebEngineWidgets import QWebEngineView  # noqa: F401
        return True
    except Exception:
        return False


def _scene_payloads(captured):
    """The scene in each captured push: offered (the sliders', V4.86) or set
    at once (a still's)."""
    from tests._support import sent_scene
    return [sent_scene(js) for js in captured
            if "permaOfferScene(" in js or "permaSetScene(" in js]


@unittest.skipUnless(_qt_available(), "PyQt6/WebEngine not installed")
class TestScene3DWindow(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
        import PyQt6.QtWebEngineWidgets  # noqa: F401
        cls._app = qapp()

    def _fake_main(self):
        class _Fake:
            pass
        m = _Fake()
        # No boundary and no site pin → the terrain worker is never started.
        m._project = {
            "type": "FeatureCollection",
            "properties": {"site_config": {}},
            "features": [
                {"type": "Feature",
                 "geometry": {"type": "Point",
                              "coordinates": [-113.5, 53.5]},
                 "properties": {"element_type": "existing_tree",
                                "height_m": 9.0, "canopy_radius_m": 3.0}},
            ],
        }
        return m

    def test_refresh_pushes_scene_from_project(self):
        from src.scene3d_window import Scene3DWindow
        win = Scene3DWindow(self._fake_main())
        captured = []
        win.viewer.run_js = lambda js: captured.append(js)
        win.refresh()
        scenes = _scene_payloads(captured)
        self.assertEqual(len(scenes), 1)
        self.assertEqual(scenes[0]["version"], 1)
        self.assertEqual(len(scenes[0]["plants"]), 1)
        self.assertTrue(scenes[0]["plants"][0]["existing"])
        self.assertIsNone(win._thread)   # no boundary/pin → no fetch
        win.close()          # closeEvent stops its workers
        win.deleteLater()

    def test_year_slider_repushes_scene(self):
        from src.scene3d_window import Scene3DWindow
        win = Scene3DWindow(self._fake_main())
        captured = []
        win.viewer.run_js = lambda js: captured.append(js)
        win._year.setValue(10)
        scenes = _scene_payloads(captured)
        self.assertEqual(len(scenes), 1)
        self.assertEqual(scenes[0]["year"], 10)
        self.assertEqual(win._year_lbl.text(), "year 10")
        win.close()          # closeEvent stops its workers
        win.deleteLater()

    def test_the_time_sliders_have_room_on_a_laptop(self):
        """V3.05: at the 1148 px the window opens at on a 1366 x 768 screen,
        Year, Time of year and Time of day were 15 px wide, a handle that read
        as a checkbox, because their row also held six buttons (the surface
        audit measured it). Their row now holds only when and how it looks.
        They were the Advanced tools' from V3.44 and are the ⚙ row's since
        V4.03, so it is open here."""
        from src.scene3d_window import Scene3DWindow
        win = Scene3DWindow(self._fake_main())
        win.viewer.run_js = lambda js: None
        win.doors.fine_btn.setChecked(True)
        win.resize(1148, 700)
        win.show()
        for _ in range(5):
            self._app.processEvents()
        for slider in (win._year, win._month, win._hour):
            self.assertTrue(slider.isVisible())
            self.assertGreaterEqual(slider.width(), 100)
        win.close()
        win.deleteLater()

    # ── V3.44 (F261): a window a homeowner can use ──────────────────────────

    def _window(self, main=None):
        from src.scene3d_window import Scene3DWindow
        win = Scene3DWindow(main or self._fake_main())
        captured = []
        win.viewer.run_js = lambda js: captured.append(js)
        self.addCleanup(win.deleteLater)
        self.addCleanup(win.close)
        return win, captured

    def _shown(self, win):
        # As it opens on a screen with room: the tests' is 800 px wide.
        from src.scene3d_doors_flow import open_width
        win.resize(open_width(win), 700)
        win.show()
        for _ in range(5):
            self._app.processEvents()

    def _yard_main(self):
        """A fake main whose design has an outline, so it has a street."""
        main = self._fake_main()
        d = 0.0002
        ring = [[-113.5 - d, 53.5 - d], [-113.5 + d, 53.5 - d],
                [-113.5 + d, 53.5 + d], [-113.5 - d, 53.5 + d]]
        main._project["features"].append({
            "type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring + [ring[0]]]},
            "properties": {"element_type": "property_boundary"}})
        return main

    def test_it_opens_on_the_fifth_summer_in_july_from_the_street(self):
        """The owner's D5. It opened fully grown, in June, at one o'clock,
        from above: a picture no yard is ever in."""
        from src import scene3d_stops as stops
        win, captured = self._window(self._yard_main())
        win.refresh()
        scene = _scene_payloads(captured)[0]
        self.assertEqual((scene["year"], scene["month"]), (5, 7))
        self.assertEqual(win._hour.value(), 15)
        said = [box.currentText() for box, _e in win.when_bar._lists.values()]
        self.assertEqual(said, ["Fifth summer", "Summer", "Afternoon"])
        views = [js for js in captured if "permaShowView" in js]
        self.assertEqual(views, ['window.permaShowView && '
                                 'window.permaShowView("street");'])
        self.assertLess(captured.index(next(js for js in captured
                                            if "permaOfferScene" in js)),
                        captured.index(views[0]),
                        "the view must land after the scene it looks at")
        self.assertEqual(stops.OPENING["view"], "street")

    def test_the_opening_view_is_shown_once_a_design(self):
        """A slider moving, or an edit, leaves the camera where the person
        put it; another design gets the opening view again."""
        main = self._yard_main()
        win, captured = self._window(main)
        win.refresh()
        win._month.setValue(9)
        win.follow_design()
        self.assertEqual(len([j for j in captured if "permaShowView" in j]), 1)
        main._project = {
            "type": "FeatureCollection",
            "properties": {"site_config": {"latitude": 51.0,
                                           "longitude": -110.0}},
            "features": [{"type": "Feature", "geometry": {
                "type": "Point", "coordinates": [-110.0, 51.0]},
                "properties": {"element_type": "existing_tree",
                               "height_m": 9.0, "canopy_radius_m": 3.0}}]}
        win.follow_design()
        self.assertEqual(len([j for j in captured if "permaShowView" in j]), 2)

    def test_a_design_with_no_yard_opens_on_the_whole_of_it(self):
        """No outline and nothing planted: there is no street to stand on, and
        the opening view is the whole stage, as it always was. And where the
        house hides the planting from the street, it opens from the house
        (``scene_views.opening_view``)."""
        from unittest import mock
        win, captured = self._window()
        win.refresh()
        self.assertEqual([j for j in captured if "permaShowView" in j],
                         ['window.permaShowView && '
                          'window.permaShowView("whole");'])
        del captured[:]
        win._shown_origin = None
        with mock.patch("src.scene_views.opening_view", lambda _v: "house"):
            win._push_scene()
        self.assertIn('permaShowView("house")', "".join(captured))

    def test_it_does_not_take_the_camera_from_a_walk(self):
        win, captured = self._window()
        win.doors.door_buttons["walk"].click()
        win.refresh()
        self.assertEqual([j for j in captured if "permaShowView" in j], [])

    def test_another_design_starts_the_window_over(self):
        """V5.13 (F439): left on a night in October of the twentieth summer,
        walking, the window opened the next design there, with the walker
        behind its back fence. ``opened_design.put_away`` starts it over."""
        from src import scene3d_doors_flow as doors_flow
        win, captured = self._window(self._yard_main())
        win.refresh()
        win._year.setValue(20)
        win._month.setValue(10)
        win._hour.setValue(22)
        win.doors.door_buttons["walk"].click()
        del captured[:]
        doors_flow.start_over(win)
        self.assertEqual(
            (win._year.value(), win._month.value(), win._hour.value()),
            (5, 7, 15))
        said = [box.currentText() for box, _e in win.when_bar._lists.values()]
        self.assertEqual(said, ["Fifth summer", "Summer", "Afternoon"])
        self.assertEqual(win._door, "look")
        self.assertFalse(win._walking.isChecked())
        self.assertEqual([j for j in captured if "OfferScene" in j], [],
                         "the design that is going was drawn once more")
        win.refresh()                        # the same place, opened again
        self.assertIn('permaShowView("street")', "".join(captured))

    # ── V4.03 (F327): three doors, each with only what it needs ────────────

    #: What each door shows, besides the first row's (the doors, the moment,
    #: 🌼 and ⚙): the table in docs/plans/V4.02-three-doors.md, with V4.06's
    #: 🌼 *In this garden* in row 1 (YD16) and *Who's here* gone from Walk
    #: (YD17).
    _FIRST_ROW = ["Look", "Walk", "Fly", "When", "Season", "Time of day",
                  "In this garden", "Exact time, detail and insects"]
    _DOORS = {
        "look": ["From the street", "From the house", "From above",
                 "Reset view", "Beside the map", "🎬 Flyover",
                 "Save a picture"],
        "walk": ["🔍 Look closer", "🌱 Plant", "✖ Remove", "🥅 Net",
                 "Field journal"],
        "fly": ["Fly as", "Which flowers are lit", "🌸 Tour its year",
                "✨ Show its plants"],
    }
    #: V4.02 aimed at 10 to 14 controls a door. 🌼 is the moment's, in every
    #: door (YD16), and takes Look to 15; the rest stay under. V4.15's 🌧
    #: Rain took it to 16 and the owner said *"I need less options not
    #: more"*: V4.16 made rain a beat of the Flyover and put this back.
    _MOST = 15

    def _controls(self, win):
        from PyQt6.QtWidgets import QAbstractButton, QComboBox, QSlider
        seen = [w for w in win.findChildren((QAbstractButton, QComboBox,
                                             QSlider)) if w.isVisible()]
        return seen, [w.accessibleName() or w.text() for w in seen]

    def test_the_sliders_words_are_not_cut(self):
        """V5.22: the tail of the g in "grown" was."""
        from PyQt6.QtGui import QFontMetrics
        from src import scene3d_slider_marks as marks
        win, _captured = self._window()
        self._shown(win)
        win.doors.fine_btn.click()
        self._app.processEvents()
        strips = win.findChildren(marks.MarkStrip)
        self.assertEqual(len(strips), 3)
        for s in strips:
            self.assertGreaterEqual(s.height() - marks._WORDS_AT,
                                    QFontMetrics(s.font()).height())

    def test_the_insects_can_be_switched_off(self):
        """V5.22 (F535), the owner: *"Include a toggle in the 3d preview to
        turn insects on/off"*. Behind ⚙ beside Detail, for the rows in sight
        are full; said to the page at once, before its first scene the next
        time, and kept between sessions."""
        from PyQt6.QtCore import QSettings
        from src.scene3d_window import _INSECTS_KEY
        self.addCleanup(QSettings().remove, _INSECTS_KEY)
        win, captured = self._window()
        self._shown(win)
        self.assertTrue(win._insects.isChecked(), "on until somebody says so")
        self.assertFalse(win._insects.isVisible())
        win.doors.fine_btn.click()
        self._app.processEvents()
        self.assertTrue(win._insects.isVisible())
        self.assertGreaterEqual(win._insects.height(), 24)
        self.assertEqual(win._insects.accessibleName(), "Insects")
        captured.clear()
        win._insects.click()
        self.assertIn("window.permaSetInsects(false);", "".join(captured))
        self.assertFalse(_scene_payloads(captured),
                         "nothing is built again for it")

        again, said = self._window()
        self.assertFalse(again._insects.isChecked(), "it was not kept")
        again.refresh()
        words = "".join(said)
        self.assertIn("window.permaSetInsects(false);", words)
        self.assertLess(words.index("permaSetInsects"),
                        words.index("OfferScene"),
                        "the first scene comes with its insects")

    def test_which_flowers_are_lit_is_chosen_and_kept(self):
        """V5.27 (F565), the owner: *"As an insect I would like the option to
        toggle between all appropriate flowers being illuminated, one of each
        kind, or none lit up."* In the Fly door's row; said to the page at
        once, before its first scene the next time, and kept."""
        from PyQt6.QtCore import QSettings
        from src import scene3d_lights_flow as lights
        self.addCleanup(QSettings().remove, lights.KEY)
        win, captured = self._window()
        self._shown(win)
        self.assertFalse(win._lights_btn.isVisible(), "it is Fly's alone")
        win.doors.door_buttons["fly"].click()
        self._app.processEvents()
        self.assertTrue(win._lights_btn.isVisible())
        self.assertIn("All flowers lit", win._lights_btn.text())
        captured.clear()
        win._lights_btn.menu().actions()[1].trigger()
        self._app.processEvents()
        self.assertIn('window.permaSetBeeLights("one");', "".join(captured))
        self.assertFalse(_scene_payloads(captured),
                         "nothing is built again for it")
        self.assertIn("One of each kind lit", win._lights_btn.text())
        self.assertTrue(win._lights_btn.isVisible(), "its words went under »")

        again, said = self._window()
        self.assertIn("One of each kind lit", again._lights_btn.text())
        again.refresh()
        words = "".join(said)
        self.assertIn('window.permaSetBeeLights("one");', words)
        self.assertLess(words.index("permaSetBeeLights"),
                        words.index("OfferScene"))

    def test_each_door_shows_only_its_own_tools(self):
        """Finding 13 again, and the owner's notes on V3.100: twenty-odd
        controls in five rows. Each door shows its own and the first row, at
        most fifteen, each with its name on it, at least 24 px tall, and the
        window is not forced wider than a laptop's 960 px."""
        win, _captured = self._window()
        self._shown(win)
        for door in ("look", "walk", "fly", "look"):
            win.doors.door_buttons[door].click()
            self._app.processEvents()
            seen, names = self._controls(win)
            self.assertCountEqual(names, self._FIRST_ROW + self._DOORS[door],
                                  door)
            self.assertLessEqual(len(names), self._MOST, door)
            self.assertTrue(all(names), "a control with no name")
            for w, name in zip(seen, names):
                self.assertGreaterEqual(w.height(), 24, name)
            self.assertLessEqual(win.minimumSizeHint().width(), 960, door)
        self.assertFalse(win.doors.fine_row.isVisible())

    def test_it_opens_as_wide_as_its_words(self):
        """V5.20. A laptop's 960 px, and more where the letters are wider:
        a few px short, it opened with a sign for each door. Which letters a
        computer has is not ours to say, so they are made wider here."""
        from unittest import mock
        from src import window_place
        from src.scene3d_doors_flow import OPENS, open_width
        from src.ui_style import WINDOW_STYLE
        with mock.patch.object(window_place, "fit") as fit:
            win, _captured = self._window()
        fit.assert_called_once_with(win, open_width(win), 700)
        self.assertGreaterEqual(open_width(win), OPENS)
        win.setStyleSheet(WINDOW_STYLE + "QWidget, QPushButton, QToolButton,"
                                         " QComboBox { font-size: 18px; }")
        wide = open_width(win)
        self.assertGreater(wide, OPENS)
        self._shown(win)
        self.assertEqual(win.width(), wide)
        self.assertFalse(win.doors.is_narrow())
        win.resize(wide - 4, 700)
        self._app.processEvents()
        self.assertTrue(win.doors.is_narrow(), "no wider than it needs")

    def test_every_tool_is_behind_one_door(self):
        """Nothing the window had is gone: each control is in one door's
        row, the sliders and Detail in the ⚙ row, the two pictures in *Save a
        picture*'s menu, and there is one Walk and one Reset."""
        from PyQt6.QtWidgets import QAbstractButton
        win, _captured = self._window()
        self._shown(win)
        rows = {"look": (win._beside_btn, win._fly_btn, win._save_btn),
                "walk": (win._look_btn, win._plant_btn, win._pull_btn,
                         win._net_btn),
                "fly": (win._bee_combo, win._lights_btn, win._tour_btn,
                        win._spot_btn)}
        for door, mine in rows.items():
            win.doors.door_buttons[door].click()
            self._app.processEvents()
            for other, theirs in rows.items():
                for w in theirs:
                    self.assertEqual(w.isVisible(), other == door,
                                     (door, w.accessibleName() or w.text()))
            self.assertTrue(win.doors.garden_btn.isVisible(), door)
        self.assertEqual(win._save_btn.menu().actions(),
                         [win._still_btn, win._ba_btn])
        fine = (win._year, win._month, win._hour, win._detail, win._insects)
        self.assertFalse(any(w.isVisible() for w in fine))
        win.doors.fine_btn.click()
        self._app.processEvents()
        self.assertTrue(all(w.isVisible() for w in fine))
        walks = [b for b in win.findChildren(QAbstractButton)
                 if "Walk" in b.text()]
        self.assertEqual(walks, [win.doors.door_buttons["walk"]])
        resets = [b for b in win.findChildren(QAbstractButton)
                  if "Reset" in b.text()]
        self.assertEqual(len(resets), 1)

    def test_it_is_the_same_window_with_advanced_tools_on(self):
        """The owner's YD12: the doors are for everyone, and the Advanced
        tools switch no longer changes the 3D window."""
        from unittest import mock
        from src import advanced_tools
        names = {}
        for on in (False, True):
            with mock.patch.object(advanced_tools, "is_on", lambda *_a, v=on: v):
                win, _captured = self._window()
                self._shown(win)
                names[on] = self._controls(win)[1]
        self.assertEqual(names[True], names[False])
        self.assertNotIn("scene3d_tools", advanced_tools.ADVANCED_HOOKS)

    def test_a_door_keeps_the_moment(self):
        """The moment is the first row's, the same in every door."""
        win, captured = self._window()
        win.refresh()
        win._year.setValue(10)
        win._month.setValue(9)
        for door in ("walk", "fly", "look"):
            win.doors.door_buttons[door].click()
            self.assertEqual((win._year.value(), win._month.value()), (10, 9))

    def test_walk_walks_and_fly_flies(self):
        win, captured = self._window()
        win.refresh()
        del captured[:]
        win.doors.door_buttons["walk"].click()
        self.assertTrue(win._walking.isChecked())
        win.doors.door_buttons["fly"].click()
        self.assertFalse(win._walking.isChecked())
        self.assertTrue(win._flying.isChecked())
        win.doors.door_buttons["look"].click()
        self.assertFalse(win._flying.isChecked())
        sent = [js for js in captured if "WalkMode" in js or "BeeMode" in js
                or "SetDoor" in js]
        self.assertEqual(sent, [
            'window.permaSetDoor && window.permaSetDoor("walk");',
            'window.permaSetWalkMode && window.permaSetWalkMode(true, true);',
            'window.permaSetWalkMode && window.permaSetWalkMode(false, true);',
            'window.permaSetDoor && window.permaSetDoor("fly");',
            'window.permaSetBeeMode && window.permaSetBeeMode(true, true);',
            'window.permaSetBeeMode && window.permaSetBeeMode(false, true);',
            'window.permaSetDoor && window.permaSetDoor("look");'])

    def test_leaving_a_door_stops_what_only_it_can_stop(self):
        """As the Advanced tools switch did until V4.03, and as it cancels
        Measure on the map: nothing is left running with no button to stop
        it."""
        from src import scene3d_edit_flow as edit_flow
        win, captured = self._window()
        win.refresh()
        win._fly_btn.setChecked(True)                    # Look's Flyover
        del captured[:]
        win.doors.door_buttons["walk"].click()
        self.assertFalse(win._fly_btn.isChecked())
        self.assertIn("permaSetCinematic(false)", "".join(captured))
        self.assertFalse(win._fly_timer.isActive())
        win._plant_btn.setChecked(True)                  # Walk's tools
        edit_flow.set_mode(win, "plant")
        del captured[:]
        win.doors.door_buttons["fly"].click()
        self.assertFalse(win._plant_btn.isChecked())
        self.assertTrue(win._look_btn.isChecked())
        self.assertIn('permaSetEditMode("", null)', "".join(captured))
        win._tour_btn.setChecked(True)                   # Fly's tools
        win.doors.door_buttons["look"].click()
        for mode in (win._tour_btn, win._flying):
            self.assertFalse(mode.isChecked())
        self.assertFalse(win._flying.isChecked(),
                         "leaving Fly must not drop back into the flight")

    def test_the_field_journal_is_the_walks(self):
        """📓 (V4.13, F329): the Walk door's, it reads the ledger and opens
        the drawer; a catch while it is open writes the new line in; the
        page's × un-presses it; leaving the walk closes it."""
        from src import scene3d_edit_flow as edit_flow
        win, captured = self._window()
        win.refresh()
        win.doors.door_buttons["walk"].click()
        del captured[:]
        win._journal_btn.click()
        js = "".join(captured)
        self.assertIn("window.permaSetJournal && window.permaSetJournal(", js)
        self.assertEqual(captured[-1], "window.permaShowJournal && "
                                       "window.permaShowJournal(true);")
        self.assertLess(js.index("permaSetJournal("),
                        js.index("permaShowJournal("),
                        "the content arrives before the drawer opens")
        del captured[:]
        edit_flow.on_caught(win, "Hunt's Bumble Bee")
        self.assertIn("permaSetJournal(", "".join(captured))
        del captured[:]
        win.viewer.bridge.journalShown(False)            # the drawer's ×
        self.assertFalse(win._journal_btn.isChecked())
        self.assertNotIn("permaShowJournal", "".join(captured))
        win._journal_btn.click()
        del captured[:]
        win.doors.door_buttons["look"].click()
        self.assertFalse(win._journal_btn.isChecked())
        self.assertIn("permaShowJournal(false)", "".join(captured))

    def test_the_garden_stays_open_through_the_doors(self):
        """🌼 belongs to the moment, which every door shares (YD16): a door
        does not close the drawer, and the page's own × un-presses it."""
        win, captured = self._window()
        win.refresh()
        del captured[:]
        win.doors.garden_btn.click()
        self.assertEqual(captured[-1], "window.permaShowGarden && "
                                       "window.permaShowGarden(true);")
        for door in ("walk", "fly", "look"):
            win.doors.door_buttons[door].click()
            self.assertTrue(win.doors.garden_btn.isChecked(), door)
        self.assertNotIn("permaShowGarden(false)", "".join(captured))
        del captured[:]
        win.viewer.bridge.gardenShown(False)             # the drawer's ×
        self.assertFalse(win.doors.garden_btn.isChecked())
        self.assertEqual([j for j in captured if "ShowGarden" in j], [],
                         "the page's own news is not sent back to it")

    def test_each_scene_sends_its_month_to_the_garden(self):
        win, captured = self._window()
        win.refresh()
        sent = [j for j in captured if "permaSetGarden(" in j]
        self.assertEqual(len(sent), 1)
        block = json.loads(sent[0][sent[0].index("permaSetGarden(") + 15:-2])
        self.assertEqual(block.get("month"), win._month.value())

    def test_a_month_the_page_asks_for_moves_the_season(self):
        """V4.08 (F322): a month on a card, or a bar in the drawer, asks the
        window (``monthChosen``); the window moves its own Season there, the
        record of the moment, so the picture and the drawer come in that
        month and the Season list names it. A month out of range is ignored."""
        win, captured = self._window()
        win.refresh()
        win._push_timer.stop()
        del captured[:]
        win.viewer.bridge.monthChosen(6)
        self.assertEqual(win._month.value(), 6)
        self.assertEqual(_scene_payloads(captured)[-1]["month"], 6)
        sent = [j for j in captured if "permaSetGarden(" in j]
        self.assertTrue(sent, "the drawer's month is pushed with the scene")
        block = json.loads(sent[-1][sent[-1].index("permaSetGarden(") + 15:-2])
        self.assertEqual(block.get("month"), 6)
        self.assertEqual(win.when_bar._lists["month"][0].currentText(), "June")
        for wrong in (0, 13, -1):
            win._push_timer.stop()
            win.viewer.bridge.monthChosen(wrong)
            self.assertEqual(win._month.value(), 6, wrong)

    def test_plant_one_puts_that_plant_on_the_trowel_in_walk(self):
        """V4.09 (F335): Plant one beside a native that would feed a
        creature in an empty month (``choosePlant``): the window goes to Walk
        with 🌱 Plant on and that plant on the trowel, whatever the Plants
        panel has; the trowel put down, the panel's choice is back. A plant
        that is not native by the design's rule is refused."""
        from unittest import mock
        from src.scene3d_doors import LOOK, WALK
        rows = {41: {"id": 41, "common_name": "Wild Bergamot",
                     "scientific_name": "Monarda fistulosa",
                     "native_provinces": "AB,SK"},
                42: {"id": 42, "common_name": "Garden Tulip",
                     "scientific_name": "Tulipa gesneriana",
                     "native_provinces": ""}}
        win, captured = self._window()
        with mock.patch("src.db.plants.get_plant", rows.get):
            win.viewer.bridge.choosePlant(42)
            self.assertEqual(win._door, LOOK, "not native: nothing moves")
            self.assertIsNone(win._current_plant_pick())
            win.viewer.bridge.choosePlant(41)
        self.assertEqual(win._door, WALK)
        self.assertTrue(win._plant_btn.isChecked())
        self.assertEqual(win._current_plant_pick(),
                         {"plant_id": 41, "common_name": "Wild Bergamot"})
        self.assertIn("Planting Wild Bergamot", win._edit_hint.text())
        sent = [j for j in captured if "permaSetEditMode" in j]
        self.assertIn('"plant"', sent[-1])
        self.assertIn("Wild Bergamot", sent[-1])
        win._look_btn.click()                      # the trowel goes down
        self.assertIsNone(win._current_plant_pick())

    def test_show_its_plants_opens_its_card_and_keeps_flying(self):
        """V4.06 (YD17): ✨ lights the creature's plants on the ground and
        opens its card; the lights are seen from the air, so the flight goes
        on, where until V4.05 the button lifted the camera out of it."""
        from unittest import mock
        from src import scene3d_creatures as creatures
        win, captured = self._window()
        win.refresh()
        win.doors.door_buttons["fly"].click()
        bee = {"fid": 9, "kind": "bee", "taxon": "bee",
               "name": "Hunt's Bumble Bee"}
        del captured[:]
        with mock.patch.object(win, "_current_creature", lambda: bee), \
                mock.patch.object(creatures, "plant_ids_for",
                                  lambda _c: [12, 3, 12]):
            win._spot_btn.click()
        self.assertEqual(captured, [
            'window.permaShowCreature && window.permaShowCreature('
            '{"name": "Hunt\'s Bumble Bee", "plant_ids": [3, 12]});'])
        self.assertTrue(win._flying.isChecked())
        self.assertEqual(win._door, "fly")
        self.assertFalse(win._spot_btn.isCheckable())

    def test_show_its_plants_with_no_creature_sends_nothing(self):
        from unittest import mock
        win, captured = self._window()
        win.refresh()
        win.doors.door_buttons["fly"].click()
        del captured[:]
        with mock.patch.object(win, "_current_creature", lambda: None):
            win._spot_btn.click()
        self.assertEqual([j for j in captured if "ShowCreature" in j], [])

    def test_esc_in_the_picture_goes_back_to_look(self):
        """The viewer sends Esc it did not use (a card or a selection takes
        it first) through the bridge; the Flyover stops with it."""
        win, captured = self._window()
        win.refresh()
        win.doors.door_buttons["walk"].click()
        win.viewer.bridge.backToLook()
        self.assertEqual(win._door, "look")
        self.assertFalse(win._walking.isChecked())
        self.assertTrue(win.doors.door_buttons["look"].isChecked())
        win._fly_btn.click()
        win.viewer.bridge.backToLook()
        self.assertFalse(win._fly_btn.isChecked())

    def test_the_trowel_says_which_year_it_plants_in(self):
        """The year on the slider is the year a plant goes in (V2.44), and the
        window opens on the fifth summer now: a plant put in from there is
        five years behind the rest, so the hint says so and follows the year."""
        from unittest import mock
        from src import scene3d_edit_flow as edit_flow
        win, _captured = self._window()
        win.doors.door_buttons["walk"].click()
        pick = {"plant_id": 3, "common_name": "Wild Bergamot"}
        with mock.patch.object(win, "_current_plant_pick", lambda: pick):
            win._plant_btn.setChecked(True)
            edit_flow.set_mode(win, "plant")
            self.assertEqual(win._edit_hint.text(),
                             "Planting Wild Bergamot in the fifth summer.")
            win._year.setValue(1)
            self.assertEqual(win._edit_hint.text(),
                             "Planting Wild Bergamot in the first summer.")
            win._push_timer.stop()
            win._year.setValue(0)
            self.assertEqual(win._edit_hint.text(), "Planting Wild Bergamot.")
        with mock.patch.object(win, "_current_plant_pick", lambda: None):
            win._push_timer.stop()
            win._year.setValue(2)
            self.assertIn("first", win._edit_hint.text())     # pick one first

    def test_the_lists_and_the_sliders_say_the_same_thing(self):
        win, captured = self._window()
        box = win.when_bar._lists["year"][0]
        box.setCurrentIndex(box.findText("Tenth summer"))
        win.when_bar._on_list("year")
        self.assertEqual(win._year.value(), 10)
        self.assertEqual(_scene_payloads(captured)[-1]["year"], 10)
        win._push_timer.stop()
        win._year.setValue(7)                  # the fine slider, off a stop
        self.assertEqual(box.currentText(), "Seventh summer")
        self.assertEqual(win._year_lbl.text(), "year 7")
        win._push_timer.stop()
        win._year.setValue(0)
        self.assertEqual(box.currentText(), "Fully grown")
        self.assertEqual(box.count(), 6 + 2,               # (a line, and ▶: V5.43)
                         "the off-stop entry went with it")
        season = win.when_bar._lists["month"][0]
        season.setCurrentIndex(season.findText("Winter"))
        win.when_bar._on_list("month")
        self.assertEqual(win._month.value(), 1)

    def test_a_drag_is_one_push_an_interval(self):
        """Finding 14: every slider tick was a full rebuild, 25 for a drag of
        Year. The first move pushes at once; the rest of the interval's moves
        are one push, of the value the slider ends on."""
        win, captured = self._window()
        win._year.setValue(10)
        self.assertEqual(len(_scene_payloads(captured)), 1)
        for year in (11, 12, 13, 14, 15):
            win._year.setValue(year)
        self.assertEqual(len(_scene_payloads(captured)), 1)
        self.assertEqual(win._year_lbl.text(), "year 15",
                         "the label follows at once")
        win._on_push_interval()                # the interval ends
        scenes = _scene_payloads(captured)
        self.assertEqual([sc["year"] for sc in scenes], [10, 15])
        win._on_push_interval()                # nothing waiting: nothing sent
        self.assertEqual(len(_scene_payloads(captured)), 2)

    def test_a_named_view_leaves_the_walk_first(self):
        win, captured = self._window()
        win.refresh()
        del captured[:]
        win.doors.door_buttons["walk"].click()
        win.view_bar.view_buttons["above"].click()
        self.assertFalse(win._walking.isChecked())
        self.assertEqual(win._door, "look")
        import re
        order = [re.search(r"&& window\.(perma\w+\(.*\));$", js).group(1)
                 for js in captured if "WalkMode" in js or "ShowView" in js]
        # A person's click moves the camera rather than cutting (V3.99, F309).
        self.assertEqual(order, ["permaSetWalkMode(true, true)",
                                 "permaSetWalkMode(false, true)",
                                 'permaShowView("above", true)'])

    def test_space_in_the_picture_holds_the_flyover(self):
        """V3.99 (F309): the viewer's pause reaches the window through the
        bridge, and the storyboard waits with it."""
        win, _captured = self._window()
        win.refresh()
        win._fly_btn.click()
        self.assertTrue(win._fly_timer.isActive())
        win.viewer.bridge.flyoverPaused(True)
        self.assertFalse(win._fly_timer.isActive())
        win.viewer.bridge.flyoverPaused(False)
        self.assertTrue(win._fly_timer.isActive())
        win._fly_btn.click()
        win.viewer.bridge.flyoverPaused(False)     # after it is off: nothing
        self.assertFalse(win._fly_timer.isActive())

    def test_the_flyover_ends_its_seasons_on_a_shower(self):
        """V4.16: rain is a beat of the Flyover, never a button (the owner:
        "I need less options not more"), held while it falls, and only on a
        design with a downspout; switching the tour off stops it."""
        from src import scene3d_stops as stops
        win, captured = self._window()
        win.refresh()
        win._fly_btn.click()
        self.assertNotIn(stops.RAIN_BEAT, win._fly_frames)   # no downspout
        win._fly_btn.click()
        win._main._project["features"].append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [-113.5, 53.5]},
            "properties": {"element_type": "structure",
                           "struct_id": "downspout",
                           "struct_def": {"id": "downspout",
                                          "on_wall": True}}})
        win._fly_btn.click()
        self.assertIn(stops.RAIN_BEAT, win._fly_frames)
        win._fly_idx = win._fly_frames.index(stops.RAIN_BEAT)
        captured.clear()
        win._advance_flyover()
        self.assertFalse(any("permaRain(true)" in js for js in captured),
                         "June is on its way: it may not rain on the month before")
        win.viewer.bridge.sceneShown()            # June stands (V5.13, F433)
        self.assertTrue(any("permaRain(true)" in js for js in captured))
        self.assertTrue(any("permaSetWater" in js for js in captured))
        self.assertEqual(win._fly_timer.interval(), stops.RAIN_HOLD_MS)
        win._advance_flyover()                    # the evening: 2.2 s again
        win.viewer.bridge.sceneShown()
        self.assertEqual(win._fly_timer.interval(), 2200)
        captured.clear()
        win._fly_btn.click()
        self.assertTrue(any("permaRain(false)" in js for js in captured))
        self.assertFalse(hasattr(win, "_rain_btn"))

    def test_a_beats_words_wait_for_its_picture(self):
        """V5.13 (F433): a scene is offered and stands when it is ready
        (V4.86), so "May, first blooms" was up over brown April, and each
        beat's time ran while its picture was on its way."""
        from src import scene3d_flyover_flow as flow
        win, captured = self._window()
        win.refresh()
        said = lambda: [js for js in captured if "CineCaption" in js or "permaSetCinematicCaption" in js]  # noqa: E731
        captured.clear()
        win._fly_btn.click()
        self.assertEqual((said(), win._fly_timer.interval()), ([], flow.WAIT_MS))
        # The page has them, to put up in the frame that shows that moment
        # (F482): before the moment is asked for, or it might stand first.
        year, month, _hour, big, sub = win._fly_frames[0]
        ahead = [i for i, js in enumerate(captured) if "permaCineNext(" in js]
        self.assertEqual(len(ahead), 1)
        self.assertIn(f'({year}, {month}, "{big}", "{sub}")', captured[ahead[0]])
        self.assertLess(ahead[0], min(i for i, js in enumerate(captured)
                                      if "permaOfferScene" in js or "fetch" in js))
        win.viewer.bridge.sceneShown()
        self.assertEqual((len(said()), win._fly_timer.interval()), (1, flow.BEAT_MS))
        self.assertIn(win._fly_frames[0][3], said()[0])
        win._advance_flyover()
        self.assertEqual(len(said()), 1, "the second year is on its way")
        # Held meanwhile (Space): its picture comes and is named, and its time
        # does not run until it goes on.
        win.viewer.bridge.flyoverPaused(True)
        win.viewer.bridge.sceneShown()
        self.assertEqual((len(said()), win._fly_timer.isActive()), (2, False))
        win.viewer.bridge.flyoverPaused(False)
        self.assertEqual((win._fly_timer.isActive(), win._fly_timer.interval()), (True, flow.BEAT_MS))
        # A page that never answers holds it for so long and no longer.
        win._advance_flyover()
        self.assertEqual((len(said()), win._fly_timer.interval()), (2, flow.WAIT_MS))
        win._fly_timer.timeout.emit()
        self.assertEqual((len(said()), win._fly_timer.interval()), (3, flow.BEAT_MS))
        # And what is made ready while it plays is its own next two scenes.
        here = (win._year.value(), win._month.value())
        self.assertEqual(flow.to_come(win), [(4, 7), (5, 7)])
        self.assertEqual(here, (3, 7))
        win._fly_btn.click()
        self.assertIsNone(flow.to_come(win))
        win.viewer.bridge.sceneShown()            # one that comes after it was switched off
        self.assertEqual((len(said()), win._fly_timer.isActive()), (3, False))

    def test_the_flyover_is_the_presentation_mode(self):
        """V4.18 (F308): while the Flyover plays the strip is hidden, so the
        picture has the window; it comes back however the tour stops (its
        button, or Esc and the letterbox's Leave, which are back_to_look)."""
        from src import scene3d_doors_flow as doors_flow
        win, _captured = self._window()
        self._shown(win)
        win.refresh()
        self.assertFalse(win.doors.isHidden())
        win._fly_btn.click()
        self.assertTrue(win.doors.isHidden())
        win._fly_btn.click()
        self.assertFalse(win.doors.isHidden())
        win._fly_btn.click()
        doors_flow.back_to_look(win)                     # Esc, or Leave
        self.assertFalse(win.doors.isHidden())
        self.assertFalse(win._fly_btn.isChecked())

    def test_the_flyover_gives_the_moment_back(self):
        """V5.13 (F452): it goes round and round, so whoever watched it all and
        left was in the first summer again, the garden they had opened in its
        fifth bare earth. Held on a moment, that is the one that stays; and
        another design is never sent to the last one's."""
        from src import scene3d_doors_flow as doors_flow
        from src import scene3d_stops as stops
        win, _captured = self._window()
        self._shown(win)
        win.refresh()
        opened = tuple(stops.OPENING[k] for k in ("year", "month", "hour"))
        now = lambda: (win._year.value(), win._month.value(), win._hour.value())  # noqa: E731
        self.assertEqual(now(), opened)
        win._fly_btn.click()
        self.assertEqual(now(), tuple(win._fly_frames[0][:3]))
        self.assertNotEqual(now(), opened)
        win._fly_btn.click()
        self.assertEqual(now(), opened)
        self.assertEqual(win._year_lbl.text(), f"year {opened[0]}")
        # Held (Space), and left: somebody wants to look round there.
        win._fly_btn.click()
        win._advance_flyover()
        held = now()
        win.viewer.bridge.flyoverPaused(True)
        doors_flow.back_to_look(win)
        self.assertEqual(now(), held)
        # Closed while it plays: it opens again where it was started from.
        win._fly_btn.click()
        self.assertNotEqual(now(), held)
        win.close()
        self.assertEqual(now(), held)
        # Another design while it plays: that one's opening moment.
        self._shown(win)
        win._fly_btn.click()
        doors_flow.start_over(win)
        self.assertEqual(now(), opened)
        self.assertFalse(win._fly_btn.isChecked())

    def test_the_whole_list_has_faces_and_a_card(self):
        """V4.18 (F282): a cached, credited photograph in a row, its credit as
        the row's second line; the list's creature's card beside it, the
        design's own card where the design feeds it."""
        from unittest import mock
        from src import scene3d_creature_list as creature_list
        from tests.test_scene3d_creatures import ROWS
        import tempfile, os
        from PyQt6.QtGui import QColor, QPixmap
        pic = os.path.join(tempfile.mkdtemp(), "bee.png")
        px = QPixmap(60, 40)
        px.fill(QColor("#c08030"))
        px.save(pic)
        fid = next(c["fid"] for _l, c in ROWS if c and c["name"] == "A Sweat Bee")
        photos = {fid: {"path": pic, "licence": "cc-by",
                        "attribution": "(c) A. Person, some rights reserved "
                                       "(CC BY)"}}
        dossier = {"fauna": {"A Sweat Bee": {
            "name": "A Sweat Bee", "scientific_name": "Agapostemon texanus",
            "uses": [{"plant": "Wild Bergamot", "plant_id": 1,
                      "does": "drinks its nectar"}]}}}
        with mock.patch("src.scene3d_creature_card.cached_photos",
                        lambda _f: photos), \
                mock.patch("src.scene_dossier.fauna_card",
                           lambda _fid: {"name": "Somebody"}):
            dlg = creature_list.AllCreatures(None, list(ROWS), dossier=dossier)
            self.addCleanup(dlg.deleteLater)
            rows = [dlg.list.item(i) for i in range(dlg.list.count())]
            faced = [r for r in rows if not r.icon().isNull()]
            self.assertEqual(len(faced), 1)
            self.assertIn("\n📷 ", faced[0].text())
            self.assertIn("A. Person", faced[0].text())
            dlg.search.setText("agapostemon tex")
            self.assertIn("Wild Bergamot", dlg.card_text.text())
            self.assertIn("A. Person", dlg.card_text.text(), "the credit")
            self.assertFalse(dlg.card_photo.isHidden())
            dlg.search.setText("tricol")
            self.assertIn("Somebody", dlg.card_text.text())
            self.assertIn("not the same as none being", dlg.card_text.text())
            self.assertTrue(dlg.card_photo.isHidden(), "no photo, none shown")

    def test_from_the_house_says_what_it_needs(self):
        """No building in the outline: the button is off and says why, as a
        switch with nothing to change does (V3.19)."""
        from src import scene3d_stops as stops
        win, _captured = self._window()
        win.refresh()
        house = win.view_bar.view_buttons["house"]
        self.assertFalse(house.isEnabled())
        self.assertEqual(house.toolTip(), stops.NO_HOUSE)
        self.assertTrue(win.view_bar.view_buttons["street"].isEnabled())

    def test_the_season_list_says_what_its_seasons_are_drawn_from(self):
        """V3.46: the seasons come from the region's frost dates, a typical
        year. The list that picks one says so, in the scene's own sentence."""
        win, captured = self._window()
        win.refresh()
        box = win.when_bar._lists["month"][0]
        basis = win._scene["season"]["basis"]
        self.assertIn("frost", basis)
        self.assertIn("The time of year", box.toolTip())
        self.assertTrue(box.toolTip().endswith(basis), box.toolTip())
        # The other window's toolbar has the same list and the same method.
        win.view_bar.set_season_basis(basis)

    def test_the_shade_simulation_is_kept_between_pushes(self):
        from unittest import mock
        import src.scene_contract as mod
        win, _captured = self._window()
        memos = []
        real = mod.build_scene

        def spy(project, **kw):
            memos.append(kw.get("memo"))
            return real(project, **kw)
        with mock.patch.object(mod, "build_scene", spy):
            win.refresh()
            win._month.blockSignals(True)          # (the same month is not made again: V4.88)
            win._month.setValue(9)
            win._push_scene()
        self.assertEqual(len(memos), 2)
        self.assertIs(memos[0], win._memo)
        self.assertIs(memos[1], win._memo)

    def test_the_same_yard_in_the_same_month_is_made_once(self):
        """V4.88 (F397): opening the window again used to make the scene
        afresh, though nothing of the design had changed."""
        from unittest import mock
        import src.scene_contract as mod
        win, captured = self._window()
        real, made = mod.build_scene, []

        def spy(project, **kw):
            made.append(kw)
            return real(project, **kw)
        with mock.patch.object(mod, "build_scene", spy):
            win.refresh()
            win._push_scene()
            self.assertEqual(len(made), 1)
            self.assertEqual(len(_scene_payloads(captured)), 2, "it is still said to the page, which knows it")
            tree = win._main._project["features"][0]
            tree["geometry"]["coordinates"][0] += 2e-6
            win._push_scene()
        self.assertEqual(len(made), 2, "the tree was moved")

    def test_the_pollinator_it_starts_on_has_an_english_name(self):
        """It opened on *Agapostemon femoratus*: first by genus, Latin only,
        on a design that might hold nothing it uses. The rule is tested in
        ``test_scene3d_creatures``; this is the window obeying it, and leaving
        the person's own choice alone (since V4.03 one made in *More…*)."""
        from unittest import mock
        from src import scene3d_creature_list as creature_list
        from tests.test_scene3d_creatures import ROWS
        with mock.patch("src.scene3d_creatures.rows", lambda: list(ROWS)):
            win, _captured = self._window()
        self.assertEqual(win._current_creature()["name"],
                         "Half-black Bumble Bee")
        fed = lambda _rows, _ids, **_k: 5                      # noqa: E731
        with mock.patch("src.scene3d_creatures.default_row", fed):
            win.refresh()
        self.assertEqual(win._current_creature()["name"],
                         "Tricoloured Bumble Bee",
                         "the one this design feeds, once there is a design")
        creature_list.choose(win, 4)                     # the person chose
        win._shown_origin = win._creature_key = None     # another design
        with mock.patch("src.scene3d_creatures.default_row", fed):
            win._push_scene()
        self.assertEqual(win._current_creature()["name"],
                         "Half-black Bumble Bee")

    def test_it_follows_the_design_in_the_apps_colours(self):
        """F89: no Refresh from design, the window rebuilds when the design
        changes (src/follow_design.py); F209: dark like the app."""
        from PyQt6.QtWidgets import QPushButton
        from src.scene3d_window import Scene3DWindow
        from src.ui_style import WINDOW_STYLE
        main = self._fake_main()
        win = Scene3DWindow(main)
        captured = []
        win.viewer.run_js = lambda js: captured.append(js)
        words = [b.text() for b in win.findChildren(QPushButton)]
        self.assertFalse([w for w in words if "Refresh" in w], words)
        self.assertEqual(win.styleSheet(), WINDOW_STYLE)
        tree = dict(main._project["features"][0])
        tree["geometry"] = {"type": "Point", "coordinates": [-113.5001, 53.5]}
        main._project["features"].append(tree)
        win.follow_design()
        self.assertEqual(len(_scene_payloads(captured)[-1]["plants"]), 2)
        win.close()
        win.deleteLater()

    def test_open_3d_view_singleton(self):
        from src.scene3d_window import open_3d_view
        main = self._fake_main()
        w1 = open_3d_view(main)
        w2 = open_3d_view(main)
        self.assertIs(w1, w2)
        self.assertIs(main._scene3d_window, w1)
        w1.close()
        w1.deleteLater()

    def test_opening_it_again_keeps_the_camera_unless_a_view_is_asked(self):
        """The plan strip's door raises the window and leaves the camera where
        the person put it; the Overview's street item asks for the street."""
        from src.scene3d_window import open_3d_view
        main = self._fake_main()
        win = open_3d_view(main)
        captured = []
        win.viewer.run_js = lambda js: captured.append(js)
        open_3d_view(main)
        self.assertEqual([j for j in captured if "permaShowView" in j], [])
        open_3d_view(main, "street")
        self.assertEqual(len([j for j in captured if "permaShowView" in j]), 1)
        win.close()
        win.deleteLater()

    def test_the_fly_list_is_the_designs_visitors_then_more(self):
        """F282: 721 entries under 40 headings. The list is the design's
        visitors by the Overview's rule (``scene3d_picker``), then *More…*,
        which opens every creature and leaves the list on the one flown."""
        from unittest import mock
        from src import scene3d_creature_list as creature_list
        from tests.test_scene3d_creatures import ROWS
        with mock.patch("src.scene3d_creatures.rows", lambda: list(ROWS)):
            win, _captured = self._window()
        with mock.patch("src.scene3d_picker.visitors",
                        lambda *_a, **_k: [5, 4]):
            win.refresh()
        combo = win._bee_combo
        texts = [combo.itemText(i) for i in range(combo.count())]
        self.assertEqual(texts, ["🐝 Tricoloured Bumble Bee",
                                 "🐝 Half-black Bumble Bee", "",
                                 creature_list.MORE_WORDS])
        self.assertEqual(win.doors.door_buttons["fly"].text(), "🐝 Fly")
        more = combo.count() - 1
        combo.setCurrentIndex(more)                      # the person's pick
        combo.activated.emit(more)
        for _ in range(3):
            self._app.processEvents()
        self.assertEqual(win._current_creature()["name"],
                         "Tricoloured Bumble Bee")
        dlg = win._creature_dialog
        self.assertIsNotNone(dlg)
        dlg.search.setText("agapostemon tex")
        self.assertEqual(dlg.visible_names(), ["A Sweat Bee"])
        dlg.accept()
        self.assertEqual(win._current_creature()["name"], "A Sweat Bee")
        self.assertEqual(combo.itemText(0), "🐝 A Sweat Bee",
                         "a creature from More… joins the list at its top")
        self.assertTrue(win._creature_chosen)

    def test_a_list_with_no_creature_in_it_opens_nothing(self):
        """No catalogue (a test's data folder): the list is *More…* alone,
        and resting on it opens no dialog by itself."""
        from unittest import mock
        with mock.patch("src.scene3d_creatures.rows", lambda: []):
            win, _captured = self._window()
        win.refresh()
        for _ in range(3):
            self._app.processEvents()
        self.assertIsNone(getattr(win, "_creature_dialog", None))
        self.assertIsNone(win._current_creature())



if __name__ == "__main__":
    unittest.main()
