"""
tests/test_where_the_features_meet.py — where V4.09–V4.22's features met
(V4.23, F336; docs/plans/V4.23-where-the-features-meet.md).

A review of the 3D increments found each feature right on its own and wrong
where two met: the Flyover left running behind a closed window; the map's
timeline (and V4.21's rings) kept the plants as they were before an edit; and
every tick of the Season and Time sliders built every card again, about two
thirds of the tick, for cards a month or an hour does not change. The camera
cut is held in the real viewer by tests/test_camera_moves.py, a ring that
follows its plant by tests/test_move_selection.py, the card drawn where it was
read by tests/test_garden_drawer.py, the shower's fade by
tests/test_scene3d_stops.py and the months read once by
tests/test_what_it_feeds.py.
"""

import inspect
import os
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from src import walk_cards  # noqa: E402


def _qt_available():
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        from PyQt6.QtWebEngineWidgets import QWebEngineView  # noqa: F401
        return True
    except Exception:
        return False


def _scene(**over):
    scene = {"origin": {"lat": 53.5, "lng": -113.5}, "year": 5, "month": 7,
             "hour": 15,
             "plants": [{"plant_id": 1, "common_name": "Wild Bergamot",
                         "x": 0.0, "y": 0.0},
                        {"plant_id": 2, "common_name": "Saskatoon",
                         "x": 1.0, "y": 1.0},
                        {"plant_id": None, "common_name": "", "existing": True},
                        {"plant_id": 3, "common_name": "Gone", "gone": True}]}
    scene.update(over)
    return scene


class TheCardsKey(unittest.TestCase):
    """``walk_cards.key``: what the cards are built from."""

    def test_a_month_an_hour_or_a_plant_moved_changes_no_card(self):
        k = walk_cards.key(_scene())
        self.assertEqual(walk_cards.key(_scene(month=1, hour=3)), k)
        moved = _scene()
        moved["plants"][0] = dict(moved["plants"][0], x=5.0)
        self.assertEqual(walk_cards.key(moved), k)

    def test_a_year_with_the_same_plants_standing_changes_no_card(self):
        """V4.45 (F383): the viewer marks the year's row of a card's size
        over time from the scene, and that was all a card read of the year."""
        k = walk_cards.key(_scene())
        self.assertEqual(walk_cards.key(_scene(year=6)), k)
        self.assertEqual(walk_cards.key(_scene(year=0)), k)

    def test_the_plants_standing_or_the_place_do(self):
        k = walk_cards.key(_scene())
        self.assertNotEqual(
            walk_cards.key(_scene(origin={"lat": 52.0, "lng": -113.5})), k)
        fewer = _scene()
        fewer["plants"] = fewer["plants"][1:]
        self.assertNotEqual(walk_cards.key(fewer), k)
        dead = _scene()
        dead["plants"][1] = dict(dead["plants"][1], health_state="dead")
        self.assertNotEqual(walk_cards.key(dead), k)
        back = _scene()
        back["plants"][3] = dict(back["plants"][3], gone=False)
        self.assertNotEqual(walk_cards.key(back), k, "a plant come back")

    def test_it_holds_all_the_cards_read_of_the_scene(self):
        """A card that read the month or the year would go stale under the
        cache: the scene's fields ``build_dossier`` reads are the key's, and
        nothing else is handed the scene but ``standing_plants``."""
        from src import scene_dossier
        src = inspect.getsource(scene_dossier.build_dossier)
        body = src[src.index('"""', src.index('"""') + 3) + 3:]
        read = set(re.findall(r"scene(?:\.get\(|\[)\s*[\"'](\w+)[\"']", body))
        self.assertEqual(read, {"origin"})
        handed = set(re.findall(r"(\w+)\(scene\s*[,)]", body))
        self.assertEqual(handed, {"standing_plants"})


@unittest.skipUnless(_qt_available(), "PyQt6/WebEngine not installed")
class TheWindow(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
        import PyQt6.QtWebEngineWidgets  # noqa: F401
        cls._app = qapp()

    def _window(self):
        class _Main:
            pass
        main = _Main()
        # No boundary and no site pin: the terrain worker never starts.
        main._project = {
            "type": "FeatureCollection",
            "properties": {"site_config": {}},
            "features": [
                {"type": "Feature",
                 "geometry": {"type": "Point", "coordinates": [-113.5, 53.5]},
                 "properties": {"element_type": "existing_tree",
                                "height_m": 9.0, "canopy_radius_m": 3.0}}],
        }
        from src.scene3d_window import Scene3DWindow
        win = Scene3DWindow(main)
        captured = []
        win.viewer.run_js = lambda js: captured.append(js)
        self.addCleanup(win.deleteLater)
        self.addCleanup(win.close)
        return win, captured

    @staticmethod
    def _cards(captured):
        return sum("permaSetDossier(" in js for js in captured)

    @staticmethod
    def _tick(win, slider, value):
        """A slider moved and its scene pushed, without the push throttle."""
        slider.blockSignals(True)
        slider.setValue(value)
        slider.blockSignals(False)
        win._push_scene()

    def test_a_month_an_hour_or_a_year_sends_no_cards(self):
        from src import scene3d_make_flow as make_flow
        win, captured = self._window()
        built = []

        def build(scene, **_kw):
            built.append(int(scene.get("year") or 0))
            return {"plants": {"1": {"name": "Wild Bergamot"}}, "fauna": {}}
        with mock.patch("src.walk_cards.build", side_effect=build):
            win.refresh()
            self.assertEqual((len(built), self._cards(captured)), (1, 1))
            self._tick(win, win._month, 4)
            self._tick(win, win._hour, 9)
            self.assertEqual((len(built), self._cards(captured)), (1, 1),
                             "the cards were built for a month or an hour")
            self._tick(win, win._year, 10)       # on its track (time_track)
            self.assertEqual((len(built), self._cards(captured)), (1, 1),
                             "the same plants stand: no cards (V4.45)")
            win._on_photos_warmed()
            win._maker.finish(make_flow.FOLLOWS)     # beside the window (V4.86)
            self.assertEqual(self._cards(captured), 2, "a photo came")
            win.refresh()
            self.assertEqual(self._cards(captured), 3, "opened again")
        self.assertEqual(win._dossier, {"plants": {"1": {"name":
                                                         "Wild Bergamot"}},
                                        "fauna": {}},
                         "Fly as… reads the cards the viewer has")

    def test_cards_that_failed_are_built_again(self):
        win, captured = self._window()
        with mock.patch("src.walk_cards.build", return_value={}):
            win.refresh()
            self._tick(win, win._month, 4)
        self.assertEqual(self._cards(captured), 2)

    def test_closing_the_window_ends_the_flyover(self):
        """The window is kept and shown again: it came back frozen on one
        caption, the letterbox down and no strip of buttons."""
        win, captured = self._window()
        win.resize(960, 700)
        win.show()
        for _ in range(5):
            self._app.processEvents()
        win.refresh()
        win._fly_btn.click()
        self.assertTrue(win.doors.isHidden())
        captured.clear()
        win.close()
        self.assertFalse(win._fly_btn.isChecked())
        self.assertFalse(win._fly_timer.isActive())
        self.assertFalse(win.doors.isHidden(), "the strip is back")
        self.assertIn("permaSetCinematic(false)", "".join(captured))
        self.assertIn("permaRain(false)", "".join(captured))


@unittest.skipUnless(_qt_available(), "PyQt6 not installed")
class TheTimeline(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def test_an_edit_shows_the_map_s_timeline_again_past_planting_day(self):
        """Placed, pulled, undone, redone or another design opened: the map
        kept the plants' sizes before it, and the growth sources' rings
        (V4.21) where plants had stood."""
        from PyQt6.QtCore import QEventLoop, QTimer
        from src.planning_panel import PlanningPanel
        panel = PlanningPanel()
        self.addCleanup(panel.deleteLater)
        years = []
        panel.timeline_year_changed.connect(years.append)
        timer = panel._timeline_timer
        panel.set_placed_plants([])
        self.assertFalse(timer.isActive(), "planting day: nothing to redraw")
        panel._year_slider.setValue(4)
        timer.stop()
        panel.set_placed_plants([])
        self.assertTrue(timer.isActive())
        loop = QEventLoop()
        QTimer.singleShot(300, loop.quit)
        loop.exec()
        self.assertEqual(years, [4])


if __name__ == "__main__":
    unittest.main()
