"""
Work beside the window (F505, V5.13): ``qt_safety.thread_for``.

The app stood still for good while a design was opened in the use test: the
window waited for one of Qt's locks with Python's in its hand, and a worker
that was over and being deleted on its own thread had Qt's and waited for
Python's. Two of its threads, each with what the other wanted, and no error
anywhere. It takes two objects that share one of Qt's 131 locks, and a moment:
six times in nineteen thousand jobs on a small copy of the water page.

:data:`_FREEZE` brings that moment about on purpose. As the workers were wired
until V5.13 it stands still within a few jobs, on both versions of Qt tried
(6.7 and 6.12); through the helper it does all of them. **It needs ``run`` to be
a declared slot**: then the thread and the worker are joined directly, and the
worker, dying, tells the thread so. Five of the fourteen workers had one.
"""

from __future__ import annotations

import ast
import subprocess
import sys
import textwrap
import time
import unittest
import weakref
from pathlib import Path
from unittest import mock

from tests._support import parsed, qapp, slow, temp_db

_TMP_DIR = temp_db()

try:
    from PyQt6.QtCore import QEventLoop, QObject, QThread, QTimer, pyqtSignal
    from PyQt6.QtWidgets import QPushButton, QWidget
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False
    QObject = object

    def pyqtSignal(*_a):                                   # noqa: N802
        return None

_ROOT = Path(__file__).resolve().parent.parent
_SRC = _ROOT / "src"

#: The window in the very act, as the water page did it: a worker's answer
#: comes, the job is let go of, and fifteen hundred labels, enough to need each
#: of Qt's locks many times over, are taken off their page while the worker goes.
_FREEZE = textwrap.dedent("""
    import faulthandler, sys
    from PyQt6.QtCore import QObject, QThread, QTimer, pyqtSignal, pyqtSlot
    from PyQt6.QtWidgets import QApplication, QLabel, QWidget
    from src.qt_safety import thread_for

    old, seconds = sys.argv[1] == "old", int(sys.argv[2])
    faulthandler.dump_traceback_later(seconds, exit=True)
    app = QApplication(["freeze"])

    class Worker(QObject):
        done = pyqtSignal(object)
        @pyqtSlot()
        def run(self):
            self.done.emit(1)

    page, jobs, held = QWidget(), [], {}
    page.setStyleSheet("QLabel { color: #cfd8dc; font-size: 12px; }")

    def start():
        worker = Worker()
        if old:
            thread = QThread(app)
            worker.moveToThread(thread)
            thread.started.connect(worker.run)
            worker.done.connect(arrived)
            worker.done.connect(thread.quit)
            thread.finished.connect(thread.deleteLater)
        else:
            thread = thread_for(worker, app)
            worker.done.connect(arrived)
        held["job"] = (worker, thread)
        thread.start()

    def arrived(_):
        labels = [QLabel("a", page) for _ in range(1500)]
        for label in labels:
            label.ensurePolished()
        held["job"] = None
        for label in labels:
            label.setParent(None)
            label.deleteLater()
        jobs.append(1)
        if len(jobs) < 20:
            QTimer.singleShot(0, start)
        else:
            QTimer.singleShot(100, app.quit)

    QTimer.singleShot(0, start)
    app.exec()
    print("jobs done:", len(jobs))
""")


class _Worker(QObject):
    """Works until it is told to stop, ``steps`` tenths of a second at most."""

    said = pyqtSignal(object)

    def __init__(self, steps: int = 0):
        super().__init__()
        self.steps, self.cancelled = steps, False
        self.where = None

    def cancel(self):
        self.cancelled = True

    def run(self):
        self.where = (QThread.currentThread(), self.thread())
        done = 0
        while done < self.steps and not self.cancelled:
            time.sleep(0.1)
            done += 1
        self.said.emit(done)


def _until(true, seconds: float = 10.0) -> bool:
    """The event loop, until ``true()`` or the time is up."""
    loop, end = QEventLoop(), time.monotonic() + seconds
    while not true() and time.monotonic() < end:
        QTimer.singleShot(10, loop.quit)
        loop.exec()
    return bool(true())


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestWorkBesideTheWindow(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = qapp()

    @staticmethod
    def _freeze(how: str, seconds: int):
        return subprocess.run(
            [sys.executable, "-c", _FREEZE, how, str(seconds)], cwd=_ROOT,
            capture_output=True, text=True, encoding="utf-8", timeout=120)

    def test_it_does_not_stand_still_for_good(self):
        out = self._freeze("new", 60)
        self.assertIn("jobs done: 20", out.stdout,
                      "the window and a worker waited for each other:\n"
                      + out.stderr[-3000:])

    @slow("the old wiring stands still until its time is up, 10 s")
    def test_the_old_wiring_still_does(self):
        """That the test above can fail. Should this one be skipped wherever it
        runs, Qt or PyQt has mended it."""
        out = self._freeze("old", 10)
        if "jobs done" in out.stdout:
            self.skipTest("the old wiring did not stand still here")
        self.assertIn("in arrived", out.stderr)

    def test_the_worker_stays_on_the_windows_thread_and_goes_there(self):
        from PyQt6 import sip
        from src.qt_safety import thread_for
        owner, worker, heard = QWidget(), _Worker(), []
        worker.said.connect(heard.append)
        thread = thread_for(worker, owner)
        # Whoever hears of the end still finds the thread.
        thread.finished.connect(lambda: heard.append(sip.isdeleted(thread)))
        thread.start()
        self.assertTrue(_until(lambda: len(heard) == 2))
        self.assertEqual(heard, [0, False])
        ran_on, lives_on = worker.where
        self.assertIs(lives_on, self.app.thread())
        self.assertIsNot(ran_on, self.app.thread())
        del ran_on, lives_on
        worker.where, gone = None, weakref.ref(worker)
        del worker
        self.assertTrue(_until(lambda: sip.isdeleted(thread)),
                        "the thread was never let go of")
        self.assertTrue(_until(lambda: gone() is None),
                        "the worker was kept when its work was over")

    def test_a_cancel_reaches_a_worker_that_is_at_it(self):
        """Its slot was called when its thread had time: after the download."""
        from src.qt_safety import thread_for
        owner, worker, heard = QWidget(), _Worker(steps=50), []
        button = QPushButton("Cancel", owner)
        button.clicked.connect(worker.cancel)
        worker.said.connect(heard.append)
        thread_for(worker, owner).start()
        QTimer.singleShot(300, button.click)
        self.assertTrue(_until(lambda: heard))
        self.assertLess(heard[0], 25, "the Cancel came when it was all over")

    def test_a_window_that_closes_asks_its_workers_to_stop(self):
        from src.qt_safety import stop_threads, thread_for
        owner, worker = QWidget(), _Worker(steps=50)
        thread = thread_for(worker, owner)
        thread.start()
        since = time.monotonic()
        self.assertEqual(stop_threads(owner, timeout_ms=9000), [])
        self.assertLess(time.monotonic() - since, 3.0)
        self.assertTrue(worker.cancelled)
        self.assertFalse(thread.isRunning())

    def test_nothing_moves_a_worker_off_the_windows_thread_again(self):
        """Fourteen places did, each in the same six lines, and it is what
        every example of Qt's shows."""
        moved = []
        for path in sorted(_SRC.rglob("*.py")):
            for node in ast.walk(parsed(path)[1]):
                if not isinstance(node, ast.Call):
                    continue
                name = getattr(node.func, "attr", getattr(node.func, "id", ""))
                if name in ("moveToThread", "QThread"):
                    moved.append(f"{path.relative_to(_SRC)}:{node.lineno}")
        self.assertEqual(
            moved, [], "use qt_safety.thread_for(worker, owner): a worker moved "
            "to a thread of its own dies there, and can freeze the app (F505)")


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestADownloadCanBeStopped(unittest.TestCase):
    """The three long downloads of Site Info, each with a *Cancel* that did
    nothing until V5.13: the download went on to its end, and nobody was told."""

    @classmethod
    def setUpClass(cls):
        cls.app = qapp()

    def setUp(self):
        from src.site_panel import SitePanel
        self.main = QWidget()
        self.panel = self.main.site_panel = SitePanel(self.main)
        self.main._project = {"features": [], "properties": {"site_config": {
            "latitude": 53.55, "longitude": -113.50}}}
        self.main._map_events = mock.Mock(
            _project_boundary_latlng=lambda: None)
        self.main.statusBar = mock.Mock()
        self.asked = []

    def tearDown(self):
        from src.qt_safety import stop_threads
        self.assertEqual(stop_threads(self.main), [])
        self.main.close()
        self.main.deleteLater()

    def _until_told(self, stop, seconds: float = 8.0):
        """What a download does here: nothing, until it is told to stop."""
        self.asked.append(time.monotonic())
        end = time.monotonic() + seconds
        while not stop() and time.monotonic() < end:
            time.sleep(0.02)
        self.asked.append(bool(stop()))
        return 7

    def _cancel(self, button, again, status):
        """Press Cancel once the download is at it; ``(at once, at the end)``
        is what the page then says."""
        self.assertTrue(_until(lambda: self.asked), "it never began")
        self.assertFalse(again.isEnabled())
        button.click()
        at_once = status.text()
        self.assertTrue(_until(lambda: len(self.asked) == 2, 5.0),
                        "the Cancel did not reach the download")
        self.assertTrue(self.asked[1])
        self.assertTrue(_until(again.isEnabled), "the button stayed grey")
        self.assertTrue(button.isHidden())
        return at_once, status.text()

    def test_the_soil_map(self):
        from src import soil_flow
        p = self.panel
        with mock.patch("src.soil_downloader.download_soil_pack",
                        side_effect=lambda _d, *, on_progress, should_cancel:
                        self._until_told(should_cancel)):
            p.download_soil_requested.connect(
                lambda: soil_flow.start_soil_download(self.main))
            p._soil_dl_btn.click()
            said = self._cancel(p._soil_cancel_btn, p._soil_dl_btn,
                                p._soil_dl_status)
        self.assertEqual(said, ("Stopping…", "Download stopped."))

    def test_the_buildings(self):
        from src import building_flow
        p = self.panel
        with mock.patch("src.building_downloader.download_region",
                        side_effect=lambda _b, _s, *, on_progress,
                        should_cancel, region_name:
                        self._until_told(should_cancel)):
            p.download_buildings_requested.connect(
                lambda: building_flow.start_building_download(self.main))
            p._bldg_dl_btn.click()
            said = self._cancel(p._bldg_cancel_btn, p._bldg_dl_btn,
                                p._osm_status)
        self.assertEqual(said, ("Stopping…", "Download stopped."))

    def test_the_contours(self):
        from src.controllers.map_events import MapEventRouter
        from src.terrain_downloader import EdmontonDownloadWorker
        p, router = self.panel, MapEventRouter.__new__(MapEventRouter)
        router._main = self.main
        with mock.patch.object(EdmontonDownloadWorker, "run", lambda w:
                               self._until_told(lambda: w._cancel)):
            p.download_edmonton_requested.connect(
                router._on_download_edmonton_requested)
            p._terrain_dl_btn.click()
            said = self._cancel(p._terrain_cancel_btn, p._terrain_dl_btn,
                                p._terrain_status_lbl)
        self.assertEqual(said[0], "Stopping…")
        self.assertIn("No offline", said[1])
        self.assertIsNone(self.main._dl_worker)


class TestTheSoilFileIsReadInPieces(unittest.TestCase):
    """The archive is one large file, and was read in one go: a *Cancel* that
    reached the worker would still have waited for all of it."""

    def test_a_cancel_in_the_middle_of_a_file_ends_it(self):
        import io
        from src import soil_downloader
        pieces = []

        class Answer(io.BytesIO):
            def read(self, n=-1):
                pieces.append(n)
                return b"x" * 10

        with mock.patch("urllib.request.urlopen", return_value=Answer()):
            n = soil_downloader.download_soil_pack(
                _TMP_DIR, ["https://example.org/a.zip"],
                should_cancel=lambda: len(pieces) >= 3)
        self.assertEqual((n, len(pieces)), (0, 3))
        self.assertNotIn(-1, pieces)

    def test_a_file_that_ends_is_all_there(self):
        import io
        from src import soil_downloader
        whole = bytes(range(256)) * 9000                   # over two pieces
        with mock.patch("urllib.request.urlopen",
                        return_value=io.BytesIO(whole)):
            self.assertEqual(soil_downloader._default_opener(
                "https://example.org/a.tif"), whole)


if __name__ == "__main__":
    unittest.main()
