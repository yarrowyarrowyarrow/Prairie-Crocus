"""What the 3D view's browser keeps between launches (V4.86, F396).

``src/viewer_profile.py`` gives the 3D page a profile of its own, so that the
programs a graphics driver compiled for the last yard are there for the next.
It is a cache: these hold that it is used where the app asks for it and
nowhere else, that a second copy of the app does without, that a run which did
not end well is not handed the same programs again, and that quitting lets go
of everything in the order Qt asks for.
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    from PyQt6 import QtWebEngineWidgets  # noqa: F401
    _WEB = True
except ImportError:
    _WEB = False

_ROOT = Path(__file__).resolve().parent.parent

#: One launch of an application that opens a page on the kept profile.
_LAUNCH = """
import os, sys
from PyQt6.QtCore import QCoreApplication, QTimer, QUrl, Qt
from PyQt6.QtWidgets import QApplication
from PyQt6.QtWebEngineWidgets import QWebEngineView
QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
app = QApplication(["launch"])
from src import viewer_profile as vp
from src.map_widget import _LoggingPage
vp.install(app)
view = QWebEngineView()
view.setPage(vp.page(_LoggingPage, view))
profile = view.page().profile()
here = lambda n: os.path.exists(os.path.join(vp.folder(), n))
print("KEPT", profile.storageName() == "viewer" and not profile.isOffTheRecord())
print("HELD", here(vp.LOCK), here(vp.OPEN_MARK))
view.page().loadFinished.connect(lambda ok: QTimer.singleShot(0, app.quit))
QTimer.singleShot(30000, app.quit)
view.setUrl(QUrl("about:blank"))
code = app.exec()
print("LEFT", here(vp.LOCK), here(vp.OPEN_MARK))
sys.stdout.flush()
sys.exit(code)
"""


@unittest.skipUnless(_WEB, "PyQt6-WebEngine is not installed")
class TheKeptProfile(unittest.TestCase):

    def setUp(self):
        held = tempfile.TemporaryDirectory(prefix="viewer_profile_")
        self.addCleanup(held.cleanup)
        self.home = held.name
        # Every system's data folder is under one of these (src/user_paths.py).
        self.env = dict(os.environ, HOME=self.home, XDG_DATA_HOME=self.home,
                        APPDATA=self.home, USERPROFILE=self.home,
                        QT_QPA_PLATFORM="offscreen",
                        QTWEBENGINE_DISABLE_SANDBOX="1")

    def _launch(self) -> str:
        done = subprocess.run([sys.executable, "-c", _LAUNCH], cwd=_ROOT,
                              env=self.env, capture_output=True, text=True,
                              encoding="utf-8", timeout=120)
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        return done.stdout

    def _folder(self) -> Path:
        return next(Path(self.home).rglob("3d-view"))

    def test_a_launch_keeps_it_and_quits_cleanly(self):
        said = self._launch()
        self.assertIn("KEPT True", said)
        self.assertIn("HELD True True", said)
        self.assertIn("LEFT False False", said)
        self.assertTrue((self._folder() / "store").is_dir())

    def test_a_run_that_did_not_end_well_is_not_handed_its_programs_again(self):
        self._launch()
        folder = self._folder()
        kept = folder / "store" / "GPUCache"
        kept.mkdir(parents=True, exist_ok=True)
        (kept / "data_from_last_time").write_bytes(b"x")
        self._launch()                    # ended well: what is kept stays
        self.assertTrue((kept / "data_from_last_time").exists())
        (folder / "open").write_text("1", encoding="utf-8")
        self._launch()
        self.assertFalse((kept / "data_from_last_time").exists())

    def test_a_second_copy_of_the_app_does_without(self):
        self._launch()
        from PyQt6.QtCore import QLockFile
        first = QLockFile(str(self._folder() / "in-use.lock"))
        first.setStaleLockTime(0)
        self.assertTrue(first.tryLock(0))
        self.addCleanup(first.unlock)
        self.assertIn("KEPT False", self._launch())


@unittest.skipUnless(_WEB, "PyQt6-WebEngine is not installed")
class NothingWithoutTheApp(unittest.TestCase):

    def test_no_profile_and_no_folder_unless_the_app_asked(self):
        """Tests and scripts make the 3D window without ``main.py``."""
        from unittest import mock

        from src import viewer_profile as vp
        with mock.patch.object(vp, "_prepare") as prepare:
            self.assertIsNone(vp.get())
        prepare.assert_not_called()

    def test_main_is_the_only_one_who_asks(self):
        who = [p.name for p in [_ROOT / "main.py", *(_ROOT / "src").rglob("*.py"),
                                *(_ROOT / "scripts").rglob("*.py")]
               if "viewer_profile.install" in p.read_text(encoding="utf-8")]
        self.assertEqual(who, ["main.py"])


if __name__ == "__main__":
    unittest.main()
