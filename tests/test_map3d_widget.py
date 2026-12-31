"""
tests/test_map3d_widget.py

D1 foundation — the Map3DWidget scaffold. Qt + WebEngine smoke test; skips when
PyQt6 / QtWebEngine aren't installed. Verifies the widget constructs (placeholder
when no built map3d dist), and that set_sun_for / set_scene push the expected
guarded JS through run_js (run_js is overridden to capture, so no real page).

    QT_QPA_PLATFORM=offscreen python -m unittest tests.test_map3d_widget -v
"""

import os
import sys
import unittest
from datetime import datetime
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def _webengine_available():
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        from PyQt6.QtWebEngineWidgets import QWebEngineView  # noqa: F401
        return True
    except Exception:
        return False


@unittest.skipUnless(_webengine_available(), "PyQt6/WebEngine not installed")
class TestMap3DWidget(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
        # WebEngine needs this set before the QApplication is created.
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
        import PyQt6.QtWebEngineWidgets  # noqa: F401
        cls._app = qapp()

    def test_constructs_with_the_built_in_viewer_and_its_bridge(self):
        from src.map3d_widget import Map3DWidget, builtin_viewer_path
        w = Map3DWidget()
        self.assertIsNotNone(builtin_viewer_path())
        # The bridge is registered before the page loads (V3.91: always,
        # now that the web3d/dist fork lookup is gone).
        self.assertIsNotNone(w.bridge)
        w.deleteLater()

    def test_js_queued_until_load_finished(self):
        # Pushes that race the page load must be replayed, not dropped —
        # the && guards in the page silently no-op early calls.
        from src.map3d_widget import Map3DWidget
        w = Map3DWidget()
        ran = []

        class _FakePage:
            def runJavaScript(self, js):
                ran.append(js)

        w.page = lambda: _FakePage()           # capture instead of running
        w._loaded = False                      # simulate pre-load push
        w.apply_scene({"version": 1, "bounds": {}})
        self.assertEqual(ran, [])
        self.assertEqual(len(w._pending_js), 1)
        w._on_load_finished(True)              # page ready → replay
        self.assertEqual(len(ran), 1)
        self.assertIn("permaSetScene", ran[0])
        w.run_js("window.permaSetSun && window.permaSetSun(1.0, 2.0);")
        self.assertEqual(len(ran), 2)          # post-load runs immediately
        w.deleteLater()

    def test_set_scene_pushes_guarded_plants_js(self):
        from src.map3d_widget import Map3DWidget
        w = Map3DWidget()
        captured = []
        w.run_js = lambda js: captured.append(js)   # capture instead of running
        fake = {1: {"plant_type": "tree", "years_to_maturity": 20,
                    "growth_curve": "steady", "mature_height_meters": 10.0,
                    "mature_canopy_m": 6.0}}
        placed = [{"plant_id": 1, "lat": 53.5, "lng": -113.5}]
        w.set_scene(placed, 10, get_plant=lambda pid: fake.get(pid))
        self.assertEqual(len(captured), 1)
        self.assertIn("window.permaSetPlants", captured[0])
        self.assertIn('"plant_id": 1', captured[0])
        w.deleteLater()

    def test_set_sun_for_night_is_noop(self):
        from src.map3d_widget import Map3DWidget
        w = Map3DWidget()
        captured = []
        w.run_js = lambda js: captured.append(js)
        # 1 AM local → sun below horizon → map3d_js returns None → run_js(None).
        w.set_sun_for(53.5461, -113.4938, datetime(2025, 6, 21, 1, 0))
        # run_js is called with None; the real run_js guards on truthiness, but
        # here we just confirm no JS hook string was produced.
        self.assertTrue(all(c is None for c in captured))
        w.deleteLater()

    def test_apply_scene_pushes_the_scene_as_given(self):
        # V3.22 (RM-2): the yard scan's splat field and its localhost file
        # route are gone; a scene goes to the page unchanged.
        from src import map3d_js
        from src.map3d_widget import Map3DWidget
        w = Map3DWidget()
        captured = []
        w.run_js = lambda js: captured.append(js)
        scene = {"version": 1, "bounds": {}, "plants": []}
        w.apply_scene(scene)
        self.assertEqual(captured, [map3d_js.set_scene(scene)])
        w.offer_scene(scene)                # the sliders' way (V4.86)
        self.assertEqual(captured[1:], [map3d_js.offer_scene(scene)])
        self.assertFalse(hasattr(w, "capture_ortho"))
        w.deleteLater()

    def test_the_page_is_told_how_much_memory_there_is(self):
        """By which it keeps what it has made (V4.88, F397). A browser says 8 for
        8 gigabytes and for all that is more."""
        from src import machine_memory, map3d_widget
        for has, says in ((15.54, "&memory=15.5"), (None, "")):
            with mock.patch.object(machine_memory, "gigabytes", return_value=has):
                self.assertEqual(map3d_widget.memory_query(), says)
        w = map3d_widget.Map3DWidget()
        self.addCleanup(w.deleteLater)
        self.assertIn(map3d_widget.memory_query(), w.url().toString() or "?" + w.page().requestedUrl().toString())
        room = []
        w.bridge.scene_foreseen.connect(room.append)
        for n in (2, 1, 0):
            w.bridge.sceneForeseen(n)
        self.assertEqual(room, [2, 1, 0])

    def test_what_has_been_written_out_is_fetched(self):
        """V4.88 (F397): the page is told where a made scene lies, and the cards;
        one that JSON has no words for goes whole."""
        from src import map3d_js, scene_text, web_assets
        from src.map3d_widget import Map3DWidget
        from src.scene3d_make_flow import Made
        w = Map3DWidget()
        self.addCleanup(w.deleteLater)
        self.addCleanup(web_assets.let_texts_go)
        captured = []
        w.run_js = lambda js: captured.append(js)
        made = Made(9, (5, 7), {"version": 1, "origin": {"lat": 1.0}, "sun": None, "plants": [{"id": 1}]})
        made.of = 4                                        # (what the page knows it by: Maker.known)
        later = dict(made.scene, sun={"azimuth_deg": 9.0})
        w.offer_scene(later, made)
        w.foresee_scene(made.scene, made)
        at = web_assets.TEXT_PATH + made.name
        self.assertEqual(captured, [map3d_js.offer_scene(later, at, 4), map3d_js.foresee_scene(made.scene, at, 4)])
        self.assertEqual(web_assets._texts[made.name], made.lines)
        self.assertLess(max(map(len, captured)), 330)
        del captured[:]
        odd = Made(4, (5, 8), dict(made.scene, x=float("nan")))
        w.offer_scene(odd.scene, odd)
        self.assertEqual(captured, [map3d_js.offer_scene(odd.scene)])
        del captured[:]
        cards = {"plants": {"1": {"name": "Yarrow"}}, "fauna": {}}
        w.set_dossier(cards, scene_text.cards(cards))
        w.set_dossier(cards)
        self.assertEqual(captured[1], map3d_js.set_dossier(cards))
        self.assertEqual(scene_text.read(web_assets._texts[list(web_assets._texts)[-1]]), cards)
        self.assertIn(list(web_assets._texts)[-1], captured[0])


if __name__ == "__main__":
    unittest.main()
