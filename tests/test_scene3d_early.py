"""The 3D view, begun before it is asked for (V4.88, F397;
src/scene3d_early_flow.py).

The owner, 24 December 2026: "It takes 20 s from when I click the 3d preview
button for the image to actually load". For somebody who uses the 3D view the
work is begun while they are at the map. What could go wrong with work that
nobody has asked for, and is held here:

  * **somebody it is not for**: who never opens the 3D view, whose computer has
    no graphics card or not the memory for it;
  * **the network**: nothing may be asked of it before the click;
  * **the way of the map**: never while a hand or a dialog is up, never where the
    3D window is open and follows the design itself;
  * **a computer it ends**: a mark says so to the next launch;
  * **another yard**: the click has the design as it is then, on the ground as it
    is read then, and what was made ready is made only once;
  * **a guess**: behind the start screen no design is open yet, and the one that was
    last looked at in 3D is made ready. It stands for nothing but its own picture;
  * **a page that nobody sees** goes on making it, and rests when it is there.

The clock is the owner's to read (Ctrl+Shift+F in the 3D window, and
docs/OWNER_CHECKS.md).
"""

from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, slow, temp_db  # noqa: E402

temp_db("scene3d_early.db")

from src import graphics_mode, http_utils, machine_memory  # noqa: E402
from src.db import plants as db  # noqa: E402

try:
    from PyQt6 import QtWebEngineWidgets  # noqa: F401
    from PyQt6.QtWidgets import QWidget

    from src import scene3d_early_flow as early
except ImportError:                                        # no Qt
    early, QWidget = None, object

ROOT = pathlib.Path(__file__).resolve().parent.parent

_CARD = "ANGLE (NVIDIA, NVIDIA GeForce GTX 1060 Direct3D11 vs_5_0 ps_5_0, D3D11)"
_SOFTWARE = "ANGLE (Mesa, llvmpipe (LLVM 20.1.2 256 bits), OpenGL 4.5)"


class _Settings(dict):
    """``QSettings``, as far as this asks it."""

    synced = 0

    def value(self, key, default=None, type=None):         # noqa: A002
        return self.get(key, default)

    def setValue(self, key, value):                        # noqa: N802
        self[key] = value

    def contains(self, key):
        return key in self

    def sync(self):
        self.synced += 1


def _theirs(**more) -> _Settings:
    """The settings of somebody who opened the 3D view at their last sitting, on
    a computer with a graphics card."""
    return _Settings({early.SITTINGS_KEY: "yn", graphics_mode.RENDERER_KEY: _CARD, **more})


def _memory(gigabytes):
    return mock.patch.object(machine_memory, "gigabytes", return_value=gigabytes)


@unittest.skipIf(early is None, "PyQt6-WebEngine is not installed")
class WhomItIsFor(unittest.TestCase):

    def test_who_uses_it_on_a_computer_that_can(self):
        with _memory(15.7):
            self.assertTrue(early.may(_theirs()))
            for what, but in {
                    "nobody has opened it in the last sittings": {early.SITTINGS_KEY: "nnnn"},
                    "nobody has ever": {early.SITTINGS_KEY: ""},
                    "it ended the app": {early.MARK_KEY: early.OFF},
                    "the processor draws": {graphics_mode.RENDERER_KEY: _SOFTWARE},
                    "nothing has drawn yet": {graphics_mode.RENDERER_KEY: ""},
                    "drawn in software by choice": {graphics_mode.MODE_KEY: graphics_mode.SOFTWARE}}.items():
                with self.subTest(what):
                    self.assertFalse(early.may(_theirs(**but)))
        for gigabytes in (3.9, None):
            with _memory(gigabytes):
                self.assertFalse(early.may(_theirs()), "a computer with %s GB" % gigabytes)

    def test_a_sitting_is_remembered_and_then_forgotten(self):
        s = _Settings()
        early.launched(s)
        self.assertEqual(s[early.SITTINGS_KEY], "n")
        early.opened(s)
        said = [s[early.SITTINGS_KEY]]
        for _ in range(early.SITTINGS + 1):
            early.launched(s)
            said.append(s[early.SITTINGS_KEY])
        self.assertEqual(said, ["y", "yn", "ynn", "ynnn", "nnnn"])

    def test_who_chose_its_detail_before_this_was_written_down_uses_it(self):
        from src.scene3d_toolbar import DETAIL_KEY
        s = _Settings({DETAIL_KEY: 2})
        early.launched(s)
        self.assertEqual(s[early.SITTINGS_KEY], "yn")

    def test_a_launch_that_was_ended_by_it_is_the_last(self):
        s = _theirs(**{early.MARK_KEY: early.BEGUN})
        with self.assertLogs(early._log, "WARNING"):
            early.launched(s)
        with _memory(15.7):
            self.assertFalse(early.may(s))
            early.launched(s)
            self.assertFalse(early.may(s), "nor at the launch after")
            early.opened(s)                                # they opened it themselves, and it stood
            self.assertTrue(early.may(s))

    def test_only_main_asks_for_it(self):
        who = [p.name for p in [ROOT / "main.py", *(ROOT / "src").rglob("*.py"),
                                *(ROOT / "scripts").rglob("*.py")]
               if "scene3d_early_flow.install" in p.read_text(encoding="utf-8")]
        self.assertEqual(who, ["main.py"])


class NothingIsAsked(unittest.TestCase):

    def test_what_is_not_on_this_computer_is_not_there(self):
        """As it is offline: no word of an address leaves it before the click."""
        asked, elsewhere = [], []

        def answers(req, timeout=0):
            asked.append(req.full_url)
            raise urllib_error("no")

        from urllib.error import URLError as urllib_error
        with mock.patch.object(http_utils.urllib.request, "urlopen", answers):
            with http_utils.from_this_computer():
                self.assertEqual(http_utils.get_json("https://example.org/1"), (None, http_utils.UNREACHABLE))
                with http_utils.from_this_computer():
                    pass
                self.assertIsNone(http_utils.http_get_json("https://example.org/2"), "one within another")
                other = threading.Thread(target=lambda: elsewhere.append(http_utils.http_get_json("https://example.org/3")))
                other.start()                              # (what somebody asks for at the map, meanwhile)
                other.join()
            http_utils.http_get_json("https://example.org/4")
        self.assertEqual(asked, ["https://example.org/3", "https://example.org/4"])

    def test_the_grounds_heights_are_all_asked_through_it(self):
        """Everything ``zoning.scene_elevation_grid`` may read the ground with."""
        for name in ("terrain", "hrdem", "site_heights", "city_contours", "zoning"):
            path = ROOT / "src" / f"{name}.py"
            if path.exists():
                with self.subTest(name):
                    self.assertNotIn("urlopen(", path.read_text(encoding="utf-8"))


@unittest.skipIf(early is None, "PyQt6-WebEngine is not installed")
class AtTheMap(unittest.TestCase):
    """The real window and its thread; only the page is a list of what it is told."""

    @classmethod
    def setUpClass(cls):
        db.init_db()
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
        cls._app = qapp()

    def setUp(self):
        from src import zoning
        from src.map3d_widget import Map3DWidget
        from src.scene3d_window import Scene3DWindow
        from tests.test_scene3d_settle import _LAT, _LNG, _design
        #: (With a pin: somewhere to read the ground.)
        self.design = lambda: dict(_design(), properties={"site_config": {"latitude": _LAT, "longitude": _LNG}})
        self.main, self.settings, self.sent, self.ground = QWidget(), _theirs(), [], {"grid": [[1.0, 2.0], [3.0, 4.0]]}
        self.main._project = {"type": "FeatureCollection", "features": [], "properties": {}}
        self.read, self.in_full = [], []

        def ground(boundary, site_config, around=()):
            self.read.append((getattr(http_utils._only, "here", False), threading.current_thread() is threading.main_thread()))
            return self.ground
        for patch in (_memory(15.7),
                      mock.patch.object(Map3DWidget, "run_js", lambda _view, js: self.sent.append(js)),
                      mock.patch.object(Map3DWidget, "load", lambda *_: None),
                      mock.patch.object(Scene3DWindow, "_start_photo_warm", lambda _win: self.sent.append("window.photographs(")),
                      mock.patch.object(zoning, "scene_elevation_grid", ground)):
            patch.start()
            self.addCleanup(patch.stop)
        self.early = self.main._early_3d = early.Early(self.main, self.settings)
        self.addCleanup(self._close)

    def _close(self):
        self.early.end()
        win = getattr(self.main, "_scene3d_window", None)
        if win is not None:
            win.close()
            win.deleteLater()
        self.main.close()
        self.main.deleteLater()

    def _names(self) -> list:
        from tests.test_scene3d_settle import Windows
        return Windows.names(self.sent)

    def _until(self, ok, what):
        end = time.monotonic() + 30
        while not ok():
            self.assertLess(time.monotonic(), end, what)
            self._app.processEvents()
            time.sleep(0.002)

    def _ready(self):
        """A design is opened, and its picture is there though nobody has asked."""
        self.main._project = self.design()
        self.early.poke()
        self.early._go()
        win = self.main._scene3d_window
        self._until(lambda: "permaOfferScene" in self._names(), "it was never made")
        self._until(lambda: win._maker.asked is None, "it is still at it")
        win.viewer.bridge.sceneShown()
        return win

    def test_it_waits_for_a_moment(self):
        """Another design has it in a moment, with all that opening one brings
        about; an edit only when the hands have rested."""
        rest = self.early._rest
        self.early.poke()
        self.main._project = self.design()
        self.early.poke()
        self.assertEqual(rest.interval(), early.OPEN_MS)
        self.early.poke()
        self.assertEqual(rest.interval(), early.OPEN_MS, "the same opening: its zones, its panels")
        rest.stop()                                        # (it has begun on it)
        self.early.poke()
        self.assertEqual(rest.interval(), early.EDIT_MS, "and an edit is an edit")

    def test_nothing_that_follows_a_picture_is_worked_out(self):
        win = self._ready()
        self.assertFalse(win.isVisible())
        names = self._names()
        self.assertEqual(names.count("permaOfferScene"), 1)
        self.assertIn("window.permaUnseen && window.permaUnseen(true);", self.sent)
        self.assertLess(names.index("permaUnseen"), names.index("permaOfferScene"))
        for what in ("permaSetDossier", "permaSetGarden", "permaForesee", "photographs"):
            self.assertNotIn(what, names)
        self.assertEqual(self.settings[early.MARK_KEY], "")
        self.assertEqual(self.settings[early.SITTINGS_KEY], "yn", "and nobody has opened it")

    def test_the_ground_is_what_this_computer_has_of_it(self):
        win = self._ready()
        self.assertEqual(self.read, [(True, False)], "read on the thread, with nobody asked")
        self.assertIs(win._elevation, self.ground)
        self.assertTrue(win._ground_early)

    def test_the_click_finds_it(self):
        from src.scene3d_window import open_3d_view
        win = self._ready()
        self.sent.clear()
        made = []
        from src import scene_contract
        build = scene_contract.build_scene
        with mock.patch.object(scene_contract, "build_scene", lambda *a, **k: made.append(1) or build(*a, **k)):
            self.assertIs(open_3d_view(self.main), win)
            self.assertIn("window.permaUnseen && window.permaUnseen(false);", self.sent)
            offered = [i for i, n in enumerate(self._names()) if n == "permaOfferScene"]
            self.assertEqual(len(offered), 1, "the same scene again, which stands: the page answers at once")
            win.viewer.bridge.sceneShown()
            self._until(lambda: len(self.read) == 2 and win._thread is None, "the ground was not asked for")
            self.assertEqual(self.read[1], (False, False), "in full this time, and beside the window")
            win._maker.finish()
        self.assertEqual(self._names().count("permaOfferScene"), 1, "the same ground changes nothing")
        self.assertFalse(win._ground_early)
        self.assertEqual(self.settings[early.SITTINGS_KEY], "yy")
        self.assertEqual(made, [], "nothing is made that was made")

    def test_another_ground_at_the_click_is_the_one_it_stands_on(self):
        from src.scene3d_window import open_3d_view
        win = self._ready()
        self.ground = {"grid": [[9.0, 9.0], [9.0, 9.0]]}
        self.sent.clear()
        open_3d_view(self.main)
        self._until(lambda: win._elevation == self.ground, "the ground never came")
        self._until(lambda: self._names().count("permaOfferScene") == 2, "it was not shown on it")

    def test_opened_before_the_ground_was_read(self):
        """The click reads its own, and what comes late is nobody's."""
        from src.scene3d_window import open_3d_view
        go, begun = threading.Event(), threading.Event()
        self.addCleanup(go.set)
        self.main._project = self.design()
        from src import zoning
        with mock.patch.object(zoning, "scene_elevation_grid", lambda *_a: (begun.set(), go.wait(20), {"late": 1})[-1]):
            self.early._go()
            self.assertTrue(begun.wait(20))
        win = self.main._scene3d_window
        threading.Timer(0.2, go.set).start()
        open_3d_view(self.main)
        self._until(lambda: win._thread is None and win._elevation is not None, "the ground never came")
        self._until(lambda: not win._maker._jobs, "still at it")
        self.assertEqual(win._elevation, self.ground)

    def test_never_in_the_way(self):
        """Nor of an open 3D window, which follows the design by itself."""
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication, QDialog
        self.main._project = self.design()
        with mock.patch.object(QApplication, "mouseButtons", return_value=Qt.MouseButton.LeftButton):
            self.early._go()
        self.assertFalse(hasattr(self.main, "_scene3d_window"), "a hand is on something")
        self.assertEqual(self.early._rest.interval(), early.AGAIN_MS)
        self.main.show()
        with mock.patch.object(QApplication, "activeModalWidget", return_value=QDialog(self.main)):
            self.early._go()
        self.assertFalse(hasattr(self.main, "_scene3d_window"), "a dialog is up")
        win = self._ready()
        win.show()
        self.sent.clear()
        self.early._go()
        self.assertEqual(self.sent, [])
        win.hide()

    def test_its_page_is_there_before_a_design_is(self):
        """Behind the start screen: the window, its page and nothing to draw."""
        self.early.poke(1)
        self.early._go()
        self.assertTrue(hasattr(self.main, "_scene3d_window"))
        self.assertNotIn("permaOfferScene", self._names())
        self.assertEqual(self.settings[early.MARK_KEY], early.BEGUN, "a driver could end the app here")
        self.assertGreater(self.settings.synced, 0)
        self.early._page_is_well()
        self.assertEqual(self.settings[early.MARK_KEY], "")

    # ── the guess ──────────────────────────────────────────────────────────

    def _file(self, design, name="looked-at.perma.geojson") -> str:
        import tempfile
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(design, f)
        return path

    def _guessed(self, design=None):
        """Behind the start screen: the design in the file is there."""
        self.settings[early.LAST_KEY] = self._file(design or self.design())
        self.early.poke(1)
        self.early._go()
        win = self.main._scene3d_window
        self._until(lambda: "permaOfferScene" in self._names(), "it was never made")
        self._until(lambda: win._maker.asked is None and not win._maker._jobs, "it is still at it")
        win.viewer.bridge.sceneShown()
        return win

    def _scene_told(self, at=-1) -> dict:
        """What the page was told of a scene: where it lies, and what it is of."""
        said = [js for js in self.sent if js.startswith("window.permaOfferScene")][at]
        return json.loads(said[said.index("Scene(") + 6:said.rindex(")")])

    def test_the_design_looked_at_last_is_there_before_it_is_opened(self):
        self._guessed()
        self.assertEqual(self.read, [(True, False)], "its ground is what this computer has, read on the thread")
        self.assertEqual(self.settings[early.MARK_KEY], "")
        self.assertEqual(self.main._project["features"], [], "and no design is open")
        self.early._go()
        self.assertEqual(self._names().count("permaOfferScene"), 1, "one guess to a sitting")

    def test_opened_it_is_the_same_picture(self):
        """The app numbers an example's plants anew each time, and a design's
        rain and soil arrive once it is open: another design, to the letter,
        and the page has nothing to do."""
        from src.scene3d_window import open_3d_view
        self._guessed()
        first = self._scene_told()
        opened = self.design()
        opened["properties"]["created"] = "2026-12-25T05:22:45"
        opened["properties"]["site_config"]["rainfall"] = {"annual_mm": 450}
        for i, f in enumerate(opened["features"]):
            f["properties"]["feature_id"] = f"anew-{i}"
        self.main._project = opened
        open_3d_view(self.main)
        again = self._scene_told()
        self.assertEqual((again["of"], again["year"], again["month"]), (first["of"], first["year"], first["month"]))
        self.assertNotEqual(again["fetch"], first["fetch"], "it was made again, of the design that is open")

    def test_another_design_is_another_picture(self):
        from src.scene3d_window import open_3d_view
        self._guessed()
        first = self._scene_told()
        other = self.design()
        other["features"] = other["features"][:-1]
        self.main._project = other
        win = open_3d_view(self.main)
        self.assertNotEqual(self._scene_told()["of"], first["of"])
        self.assertEqual(len(win._scene["plants"]), len(other["features"]))

    def test_a_design_with_no_place_has_no_ground_of_the_last(self):
        from src.scene3d_window import open_3d_view
        win = self._guessed()
        self.assertIsNotNone(win._elevation)
        self.main._project = dict(self.design(), properties={})
        open_3d_view(self.main)
        self.assertIsNone(win._elevation)
        self.assertIsNone(win._scene["terrain"])

    def test_what_is_guessed(self):
        """What was looked at in 3D, where its file is there; or what the start
        screen's first row opens."""
        from src import saves
        mine, looked = self._file(self.design(), "mine.perma.geojson"), self._file(self.design())
        with mock.patch.object(saves, "last_design", return_value=mine):
            self.assertEqual(early.likely(self.settings), mine)
            early.opened(self.settings, looked)
            self.assertEqual(early.likely(self.settings), looked)
            early.opened(self.settings)                    # (a design in no file)
            self.assertEqual(early.likely(self.settings), looked)
            os.remove(looked)
            self.assertEqual(early.likely(self.settings), mine)

    def test_the_design_that_was_looked_at_is_remembered_by_its_file(self):
        """An example has no path of its own once it is open
        (``onboarding_flow.open_example``): the one it had when it was."""
        from src.scene3d_window import open_3d_view
        self.main._project, self.main._project_path = self.design(), "an-example.perma.geojson"
        self.early.poke()
        self.main._project_path = None
        win = open_3d_view(self.main)
        win.viewer.bridge.sceneShown()
        self.assertEqual(self.settings[early.LAST_KEY], "an-example.perma.geojson")
        self.main._project, self.main._project_path = self.design(), "mine.perma.geojson"
        self.early.poke()
        win.viewer.bridge.sceneShown()
        self.assertEqual(self.settings[early.LAST_KEY], "mine.perma.geojson", "and the one after it")

    def test_a_guess_nobody_waits_for(self):
        """A design is open before the file is read; a file that cannot be read."""
        from src import project
        read, go = threading.Event(), threading.Event()
        self.addCleanup(go.set)
        self.settings[early.LAST_KEY] = self._file(self.design())
        real = project.load_project
        with mock.patch.object(project, "load_project", lambda path: (read.set(), go.wait(20), real(path))[-1]), \
                mock.patch.object(self.early, "_begin") as begin:
            self.early._go()
            self.assertTrue(read.wait(20))
            self.main._project = self.design()
            go.set()
            win = self.main._scene3d_window
            win._maker.finish(9)
            self.assertFalse(begin.called)
        with open(self.settings[early.LAST_KEY], "w", encoding="utf-8") as f:
            f.write("{")
        self.main._project = {"features": []}
        self.early._guessed = False
        with mock.patch.object(self.early, "_begin") as begin, self.assertLogs("sitepattern.scene3d_make_flow", "ERROR"):
            self.early._go()
            win._maker.finish(9)
        self.assertFalse(begin.called)

    def test_it_is_guessed_behind_the_start_screen_alone(self):
        self.settings[early.LAST_KEY] = self._file(self.design())
        self.main.show()                                   # (a blank map)
        self.early._go()
        self.assertFalse(self.early._guessed)

    def test_a_large_garden_needs_a_larger_computer(self):
        many = self.design()
        many["features"] = many["features"] * (1 + early.MANY // len(many["features"]))
        for gigabytes, yes in ((7.8, False), (15.7, True)):
            with self.subTest(gigabytes=gigabytes), _memory(gigabytes), \
                    mock.patch.object(self.early, "_begin") as begin:
                self.main._project = many
                self.early._go()
                self.assertEqual(begin.called, yes)

    def test_the_mark_is_there_while_it_is_made(self):
        self.main._project = self.design()
        self.early._go()
        self.assertEqual(self.settings[early.MARK_KEY], early.BEGUN)
        self.early.end()                                   # the app is closed meanwhile
        self.assertEqual(self.settings[early.MARK_KEY], "")

    def test_a_page_that_ends_ends_it(self):
        from PyQt6.QtWebEngineCore import QWebEnginePage
        from src.scene3d_window import window_for
        self.main._project = self.design()
        self.early._go()
        win = self.main._scene3d_window
        with self.assertLogs("sitepattern.map3d_widget", "ERROR"):
            win.viewer.page().renderProcessTerminated.emit(
                QWebEnginePage.RenderProcessTerminationStatus.CrashedTerminationStatus, 5)
        self.assertEqual(self.settings[early.MARK_KEY], early.OFF)
        self.early.poke()
        self.assertFalse(self.early._rest.isActive(), "no more in this sitting")
        other = window_for(self.main)                      # and the click has a window that works
        self.addCleanup(other.close)
        self.assertIsNot(other, win)
        self.assertFalse(other.viewer.died)

    def test_one_that_never_comes_is_let_go(self):
        self.main._project = self.design()
        self.early._go()
        self.assertTrue(self.early._limit.isActive())
        with self.assertLogs(early._log, "WARNING"):
            self.early._too_long()
        self.assertEqual(self.settings[early.MARK_KEY], "")
        self.early.poke()
        self.assertFalse(self.early._rest.isActive())

    def test_what_goes_wrong_is_said_and_stops_nothing(self):
        self.main._project = self.design()
        with mock.patch.object(self.early, "_begin", side_effect=RuntimeError("no")), \
                self.assertLogs(early._log, "ERROR"):
            self.early._go()


#: ``main.py`` with the parts that would show something taken away.
_LAUNCH = """
import sys
import main
from PyQt6.QtCore import QEventLoop, QTimer
from PyQt6.QtWidgets import QApplication, QWidget
made, said = [], []
class Window(QWidget):
    def __init__(self):
        super().__init__()
        made.append(self)
main.MainWindow = Window
def screen():
    if %r:                                  # the start screen is up for a moment, in a loop of its own
        loop = QEventLoop(); QTimer.singleShot(300, loop.quit); loop.exec()
    return ""
main.onboarding_flow.choose_start_action = screen
main.onboarding_flow.act_on_start_choice = lambda window, choice: (said.append(window), QTimer.singleShot(400, QApplication.quit))
main.app_mode.opens_main_window = lambda choice: True
try:
    main.main()
except SystemExit:
    pass
print("MADE", len(made), said == made, hasattr(made[0], "_early_3d"))
"""


@unittest.skipIf(early is None, "PyQt6-WebEngine is not installed")
class OneMainWindow(unittest.TestCase):

    def test_with_the_start_screen_and_without(self):
        """With the screen turned off the app made its window, and a moment
        later a second one that nobody saw, with a map of its own (to V4.86)."""
        for screen in (True, False):
            with self.subTest(screen=screen):
                done = subprocess.run([sys.executable, "-c", _LAUNCH % screen], cwd=ROOT, capture_output=True, text=True,
                                      encoding="utf-8", timeout=120,
                                      env=dict(os.environ, QT_QPA_PLATFORM="offscreen", QTWEBENGINE_DISABLE_SANDBOX="1"))
                self.assertIn("MADE 1 True True", done.stdout, done.stderr[-1500:])


#: The viewer in a frame of no size, that is given no frames and says it is hidden: a
#: page whose window has not been shown. Then somebody opens it.
_UNSEEN = """
const told = { shown: 0 }, out = {}, frame = window.frameElement, wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
_bridge = { sceneShown: () => told.shown++, sceneForeseen: () => {} };
const stands = () => designGroup && plantsGroup ? plantsGroup.children.length : -1;
const hidden = (is) => Object.defineProperty(document, 'hidden', { value: is, configurable: true });
const nobody = async () => { renderer.setAnimationLoop(null); hidden(true); frame.width = frame.height = 0; await wait(150); permaUnseen(true); };
const opened = () => { frame.width = 480; frame.height = 320; hidden(false); renderer.setAnimationLoop(viewLoop); permaUnseen(false); };
const named = async (name, of) => Object.assign(await get(name), { of });
permaAdaptHold(); permaSetQuality(1);

// 1. It is all made, and then the page rests.
await nobody();
out.threads = [_ahThreads && _ahThreads.length, window.SCENE3D_THREADS];
let build = HAND_ASKS.build, n = told.shown;
const drawn = _viewNo;
permaOfferScene(await named('july', 'one'));
await until(() => told.shown > n, 'a yard that nobody sees');
let q = permaQuick();
out.ready = { plants: stands(), says: q.ready_ms > 0, opened: q.opened_ms, waits: q.waiting, drawn: _viewNo - drawn };
await wait(300);
{ const f = renderer.info.render.frame; await wait(300); out.rests = [renderer.info.render.frame - f, _qkSteps, _stGoing.length]; }

// 2. Opened: the same scene is offered again, and it stands.
build = HAND_ASKS.build; n = told.shown; const group = designGroup, t0 = performance.now();
opened(); permaOfferScene(await named('july', 'one'));
await until(() => permaQuick().opened_ms > 0, 'the yard, once it is opened');
out.opened = { builds: HAND_ASKS.build - build, same: designGroup === group, told: told.shown > n, ms: Math.round(performance.now() - t0), kept: permaQuick().ready_ms === q.ready_ms };
await until(() => innerWidth === 480 && Math.round(renderer.domElement.clientWidth) === 480, 'its size');
out.wide = [Math.round(renderer.domElement.clientWidth), Math.round(camera.aspect * 100) / 100];

// 3. Another design, opened while it is being made: what was done is not done again.
await nobody();
const other = await named('november', 'two'); other.origin = Object.assign({}, other.origin, { lat: other.origin.lat + 1 });
build = HAND_ASKS.build; n = told.shown;
permaOfferScene(other);
await until(() => (_qkOffer && _qkOffer.plan && _qkOffer.plan.left) || _qkMaking || told.shown > n, 'its plan');
const plan = _qkOffer && _qkOffer.plan;
opened(); permaOfferScene(Object.assign({}, other));
out.half = { early: told.shown === n, same: !!plan && !!_qkOffer && _qkOffer.plan === plan };
await until(() => told.shown > n && !permaQuick().waiting, 'the other yard');
out.other = { month: lastSceneObj.month, of: lastSceneObj.of, builds: HAND_ASKS.build - build, plants: stands() };
out.other.built = built();
return out;
"""

_AT_ONCE = """
permaAdaptHold(); permaSetQuality(1);
const other = await get('november'); other.origin = Object.assign({}, other.origin, { lat: other.origin.lat + 1 });
permaSetScene(other);
return { built: built() };
"""


@slow("a viewer that nobody sees makes a yard and is then opened, by the clock on the wall")
class APageThatNobodySees(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.test_quick_scene import _BUILT, _PAGE, live_yard
        ry, routes = live_yard((("july", 7, 15), ("november", 11, 15)))
        routes["/__yard/unseen.js"], routes["/__yard/once.js"] = (_BUILT + _UNSEEN).encode(), (_BUILT + _AT_ONCE).encode()
        routes["/__unseen.html"], routes["/__once.html"] = ((_PAGE % ("?threads=1", "unseen")).encode(),
                                                            (_PAGE % ("", "once")).encode())
        srv = ry.Server(routes)
        try:
            cls.page, cls.once = (ry.run_live(srv, page) for page in ("__unseen.html", "__once.html"))
        finally:
            srv.stop()
        cls.got = cls.page.get("out") or {}

    def setUp(self):
        for page in (self.page, self.once):
            self.assertEqual((page.get("wrong"), page.get("errors")), (None, []))

    def test_it_makes_the_yard_and_rests(self):
        ready = self.got["ready"]
        self.assertGreater(ready["plants"], 20)
        self.assertTrue(ready["says"])
        self.assertEqual(ready["opened"], 0, "and nobody has seen it")
        self.assertFalse(ready["waits"])
        self.assertEqual(self.got["rests"], [0, 0, 0], "no frame, no step and nothing in hand")

    def test_it_draws_what_the_card_must_have_and_no_more(self):
        """Nothing holds back the frames of a page that is given none. This one
        drew its yard at every step while it waited to hear that it had been
        drawn: some three hundred frames in line on a card that takes a second
        over one, and whoever opened the window waited six minutes for them."""
        self.assertIn(self.got["ready"]["drawn"], (1, 2, 3))
        self.assertLess(self.got["opened"]["ms"], 20000)

    def test_opened_it_stands(self):
        opened = self.got["opened"]
        self.assertEqual((opened["builds"], opened["same"], opened["told"], opened["kept"]), (0, True, True, True))
        self.assertEqual(self.got["wide"], [480, 1.5])

    def test_opened_half_way_it_goes_on(self):
        self.assertEqual(self.got["half"], {"early": True, "same": True})
        other = self.got["other"]
        self.assertEqual((other["month"], other["of"]), (11, "two"))
        self.assertLessEqual(other["builds"], 2, "the yard and then its plants, or both at once")
        mine, plain = other["built"], self.once["out"]["built"]
        self.assertGreater(len(plain), 40)
        self.assertEqual([m for m, p in zip(mine, plain) if m != p], [])
        self.assertEqual(len(mine), len(plain))


if __name__ == "__main__":
    unittest.main()
