"""
tests/test_new_beds_in_the_window.py — *Plan my yard* in a yard with no bed,
walked through the real window (V5.29, F567).

A yard outlined, its house drawn and nothing else is what a new person has, and
until V5.29 a plan for it stood in the lawn. Here the plan window's own answers
are taken, its button shows the beds, one is left out, the rest are planted, and
all of it is undone, redone, planted again, saved and opened. The parts are
``tests/test_bed_preview.py``'s; this says they are joined.
"""

import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp, temp_db  # noqa: E402
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from tests.test_bed_layout import _HAVE_SHAPELY  # noqa: E402

_TMP = tempfile.mkdtemp(prefix="sp_new_beds_")


def _qt_available():
    try:
        import PyQt6.QtWebEngineWidgets  # noqa: F401
        return True
    except Exception:  # noqa: BLE001
        return False


@unittest.skipUnless(_qt_available() and _HAVE_SHAPELY,
                     "needs PyQt6-WebEngine and shapely")
class PlanMyYardWithNoBed(unittest.TestCase):
    """One window; each test opens the yard afresh."""

    @classmethod
    def setUpClass(cls):
        cls.app = qapp()
        temp_db()
        from src import saves
        cls._saves_dir = saves.saves_dir
        saves.saves_dir = lambda: _TMP
        from src.app import MainWindow
        cls.win = MainWindow()
        cls.win.resize(1366, 768)
        cls.win.show()
        cls.app.processEvents()

    @classmethod
    def tearDownClass(cls):
        from src import saves
        saves.saves_dir = cls._saves_dir
        cls.win._modified = False
        cls.win.close()
        cls.win.deleteLater()
        cls.win = None
        shutil.rmtree(_TMP, ignore_errors=True)

    def setUp(self):
        from tests.test_bed_preview import _yard
        lot = _yard()
        lot.tree(2.5, 33, 1.5)
        project = lot.project
        project["properties"] = {
            "project_name": "A yard", "site_config": {
                "latitude": 53.5461, "longitude": -113.4937,
                "yard_setting": "back", "street_side": "south"}}
        self.path = os.path.join(_TMP, "yard.perma.geojson")
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(project, f)
        self.win._modified = False
        self._open(self.path)

    def _open(self, path):
        self.assertTrue(self.win._load_from_path(path) is not False)
        self.app.processEvents()

    def _features(self):
        return json.dumps(self.win._project["features"], sort_keys=True)

    def _in(self, what):
        return [f for f in self.win._project["features"]
                if (f["properties"].get("kind") == "bed") == (what == "beds")
                and (what == "beds"
                     or f["properties"].get("element_type") == "plant")]

    def _ask(self):
        """*Plan my yard*, with its own answers taken."""
        from PyQt6.QtWidgets import QDialog
        seen = {}

        def accept(dlg):
            seen.update(where=dlg.where(), button=dlg._ok.text())
            return QDialog.DialogCode.Accepted
        with mock.patch.object(self.win._generation, "_exec", accept):
            self.win.first_step_bar._generate.click()
        self.app.processEvents()
        return seen

    def _planned(self, press):
        """What ``press`` starts, planned here and not on a thread."""
        from src.controllers import generation
        from src.generate_worker import GenerateWorker

        def run_now(ctl, **kw):
            worker, got = GenerateWorker(**kw), {}
            worker.finished.connect(lambda p: got.setdefault("project", p))
            worker.failed.connect(lambda m: got.setdefault("error", m))
            worker.run()
            self.assertNotIn("error", got, got.get("error"))
            ctl._on_finished(got["project"])
        with mock.patch.object(generation.GenerationController, "_start",
                               run_now):
            press()
        self.app.processEvents()

    def _where_the_plants_stand(self):
        from src.geometry import point_in_ring
        rings = [b["geometry"]["coordinates"][0] for b in self._in("beds")]
        return [any(point_in_ring(p["geometry"]["coordinates"][1],
                                  p["geometry"]["coordinates"][0], r)
                    for r in rings) for p in self._in("plants")]

    def test_shown_kept_undone_and_planted_again(self):
        win, before = self.win, self._features()
        seen = self._ask()
        self.assertEqual(seen, {"where": "new", "button": "Show me the beds"})
        bar = win.bed_bar
        self.assertTrue(bar.isVisible())
        self.assertGreater(len(bar.ticks), 1)
        self.assertEqual(self._features(), before, "nothing is kept yet")

        bar.ticks[0].click()
        self._planned(bar.buttons["Plant these"].click)
        self.assertFalse(bar.isVisible())
        self.assertTrue(win.plan_bar.isVisible())
        self.assertEqual(len(self._in("beds")), len(bar.ticks) - 1)
        stands = self._where_the_plants_stand()
        self.assertGreater(len(stands), 40)
        self.assertTrue(all(stands),
                        f"{stands.count(False)} plants stand in the lawn")
        self.assertEqual(win._store.check_consistency(), [])
        # The summary says so first, and in the app's own voice.
        from src import plan_notes
        from src.project_store import laid_beds, last_plan
        run, _n = last_plan(win._project["features"])
        said = plan_notes.summary(
            win._project, win._project["properties"]["generation_notes"],
            where="beds", setting="back", plan_run=run)
        self.assertIn("It laid a bed for them, about", json.dumps(said))

        after = self._features()
        win._do_undo()
        self.assertEqual(self._features(), before, "one Undo, all of it")
        win._do_redo()
        self.assertEqual(self._features(), after)

        beds = [b["geometry"] for b in self._in("beds")]
        self._planned(win._generation.try_another)
        self.assertEqual([b["geometry"] for b in self._in("beds")], beds)
        self.assertNotEqual(self._features(), after)
        self.assertTrue(all(self._where_the_plants_stand()))

        # Saved and opened, the plan still knows its beds, and new ones go
        # where they were.
        path = os.path.join(_TMP, "planned.perma.geojson")
        win._project["properties"]["project_name"] = "Planned"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(win._project, f)
        win._modified = False
        self._open(path)
        run, _n = last_plan(win._project["features"])
        self.assertEqual(len(laid_beds(win._project["features"], run)),
                         len(beds))

    def test_closed_or_put_away_nothing_is_kept(self):
        win, before = self.win, self._features()
        self._ask()
        win.bed_bar.close_button.click()
        self.assertFalse(win.bed_bar.isVisible())
        self.assertEqual(self._features(), before)
        # A design opened over it, and a new one.
        for other in (lambda: self._open(self.path), self._new):
            win._modified = False
            self._open(self.path)
            self._ask()
            self.assertTrue(win.bed_bar.isVisible())
            win._modified = False
            other()
            self.assertFalse(win.bed_bar.isVisible())
            self.assertIsNone(win._bed_preview)

    def _new(self):
        from src import start_flow
        start_flow.start_new_yard(self.win)

    def test_a_plan_asked_for_in_one_design_is_not_planted_in_another(self):
        """It was, until V5.29: the plan is made beside the window, and *New*
        does not wait for it."""
        from src.controllers import generation
        made = []
        win = self.win
        self._ask()

        def later(ctl, **kw):
            ctl._thread = mock.Mock()
            made.append(kw)
        with mock.patch.object(generation.GenerationController, "_start",
                               later):
            win.bed_bar.buttons["Plant these"].click()
        self.assertEqual(len(made), 1)
        win._modified = False
        self._new()
        from src.llm_design import generate_design_offline
        plan = generate_design_offline(**{
            k: v for k, v in made[0].items() if k != "own_only"})
        win._generation._on_finished(plan)
        self.assertEqual(win._project["features"], [])
        self.assertEqual(win._placed_plants, [])
        self.assertIsNone(win._generation._thread)


if __name__ == "__main__":
    unittest.main()
