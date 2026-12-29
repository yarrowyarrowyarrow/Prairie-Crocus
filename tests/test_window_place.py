"""
tests/test_window_place.py: a window opens at a size its screen has room for,
and the main window comes back as it was left (F412, V5.05).

The screens are made up: Qt's offscreen platform takes them from a file when a
process starts, so each case here is a process of its own.
"""

import ast
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

try:
    import PyQt6                                             # noqa: F401
    HAVE_QT = True
except ImportError:
    HAVE_QT = False

#: What is free on a 1080p laptop at Windows' own 150%, and on a desktop.
LAPTOP, DESKTOP = (1280, 672), (1920, 1032)

#: A main window's own parts, without its map: the splitter and the panel.
_SCRIPT = '''
import json, os, sys
sys.path.insert(0, {root!r})
from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtWidgets import QApplication, QMainWindow, QSplitter, QWidget
from src import window_place
from src.collapsible_panel import CollapsibleSidebar
app = QApplication(["place"])
settings = QSettings({ini!r}, QSettings.Format.IniFormat)

def a_window():
    w = QMainWindow()
    w._splitter = QSplitter(Qt.Orientation.Horizontal)
    w._side_wrapper = CollapsibleSidebar("Side Panel", "place_test")
    w._side_wrapper.setMinimumWidth(320)
    w._side_wrapper.setMaximumWidth(760)
    w._splitter.addWidget(QWidget())
    w._splitter.addWidget(w._side_wrapper)
    w._splitter.setSizes([700, 300])
    w._splitter.setStretchFactor(0, 7)
    w._splitter.setStretchFactor(1, 3)
    w.setCentralWidget(w._splitter)
    return w

def said(w):
    for _ in range(5):
        app.processEvents()
    g, f, s = w.geometry(), w.frameGeometry(), w.screen().geometry()
    print(json.dumps(dict(
        size=[g.width(), g.height()], at=[g.x(), g.y()],
        whole=s.contains(f), filling=w.isMaximized(), away=w.isMinimized(),
        least=[w.minimumWidth(), w.minimumHeight()],
        panel=w._splitter.sizes()[1])), flush=True)

{body}
os._exit(0)
'''


@unittest.skipUnless(HAVE_QT, "PyQt6 not installed in this env")
class TestOnAScreen(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="window_place_")

    def _run(self, screen, body, ini="settings.ini"):
        width, height = screen
        config = os.path.join(self.dir, f"{width}x{height}.json")
        with open(config, "w", encoding="utf-8") as fh:
            json.dump({"synchronousWindowSystemEvents": False,
                       "windowFrameMargins": True,
                       "screens": [{"name": "made up", "x": 0, "y": 0,
                                    "width": width, "height": height,
                                    "logicalDpi": 96, "logicalBaseDpi": 96,
                                    "dpr": 1}]}, fh)
        # A relative name: on Windows an absolute one has a colon in it, and
        # a colon parts the platform's own options.
        env = {**os.environ,
               "QT_QPA_PLATFORM":
                   f"offscreen:configfile={os.path.basename(config)}"}
        done = subprocess.run(
            [sys.executable, "-c", _SCRIPT.format(
                root=ROOT, ini=os.path.join(self.dir, ini), body=body)],
            cwd=self.dir, env=env, capture_output=True, text=True,
            encoding="utf-8", timeout=60)
        rows = [json.loads(line) for line in done.stdout.splitlines()
                if line.startswith("{")]
        self.assertTrue(rows, done.stderr[-2000:])
        return rows

    OPENED = "w = a_window(); window_place.install(w, settings); w.show(); "

    def test_the_first_time(self):
        """Its own size on a desktop; a laptop's screen filled, not run off."""
        desktop = self._run(DESKTOP, self.OPENED + "said(w)")[0]
        self.assertEqual((desktop["size"], desktop["filling"]),
                         ([1400, 860], False))
        laptop = self._run(LAPTOP, self.OPENED + "said(w); w.showNormal(); "
                                                 "said(w)")
        self.assertTrue(laptop[0]["filling"])
        self.assertTrue(laptop[1]["whole"], laptop)
        for row in (desktop, *laptop):
            self.assertTrue(row["whole"], row)
            self.assertEqual(row["least"], [900, 600])

    def test_a_screen_smaller_than_the_least_size(self):
        """1080p at 200%: the window may be made as small as its screen."""
        row = self._run((960, 500), self.OPENED + "said(w)")[0]
        self.assertEqual(row["least"], [900, 460])
        self.assertTrue(row["whole"], row)

    MOVED = OPENED + ("w.showNormal(); w.setGeometry(120, 90, 1210, 700); "
                      "app.processEvents(); w._splitter.setSizes([705, 500]); "
                      "said(w); w.close(); settings.sync()")

    def test_it_comes_back_as_it_was_left(self):
        left = self._run(DESKTOP, self.MOVED)[0]
        self.assertGreater(left["panel"], 480)
        back = self._run(DESKTOP, self.OPENED + "said(w)")[0]
        self.assertEqual(back, left)
        # On the laptop that is off the edge: a first start again.
        laptop = self._run(LAPTOP, self.OPENED + "said(w)")[0]
        self.assertTrue(laptop["filling"])
        self.assertTrue(laptop["whole"], laptop)

    def test_one_left_filling_the_screen_fills_it_again(self):
        self._run(DESKTOP, self.OPENED + "w.showMaximized(); said(w); "
                                         "w.close(); settings.sync()")
        rows = self._run(DESKTOP, self.OPENED + "said(w); w.showNormal(); "
                                                "said(w)")
        self.assertTrue(rows[0]["filling"])
        self.assertEqual(rows[1]["size"], [1400, 860])

    def test_a_panel_put_away_keeps_its_width(self):
        """It opens again at every start, so its strip's width is not kept."""
        left = self._run(DESKTOP, self.MOVED)[0]
        self._run(DESKTOP, self.OPENED +
                  "w._side_wrapper.set_expanded(False, persist=False); "
                  "said(w); w.close(); settings.sync()")
        back = self._run(DESKTOP, self.OPENED + "said(w)")[0]
        self.assertEqual(back["panel"], left["panel"])

    def test_one_put_away_comes_back_when_it_is_asked_for(self):
        """F507 (V5.13): "See it in 3D" with the 3D view minimised did
        nothing. As big as it was, and one that filled the screen fills it."""
        ask = "said(w); window_place.to_front(w); said(w)"
        for opened in (self.OPENED + "w.showNormal(); ",
                       self.OPENED + "w.showMaximized(); "):
            here, gone, back = self._run(DESKTOP, (
                opened + "said(w); w.setWindowState(w.windowState() | "
                "Qt.WindowState.WindowMinimized); " + ask))
            self.assertEqual((here["away"], gone["away"], back["away"]),
                             (False, True, False))
            self.assertEqual((back["size"], back["filling"]),
                             (here["size"], here["filling"]))

    def test_one_never_shown_is_not_remembered(self):
        """The window is built behind the start screen, and quitting there
        closes it unseen."""
        self._run(DESKTOP, self.MOVED)
        rows = self._run(DESKTOP, (
            "before = settings.value(window_place.KEY_PLACE); w = a_window(); "
            "window_place.install(w, settings); w.resize(950, 610); "
            "w.close(); print(json.dumps(dict(same="
            "before == settings.value(window_place.KEY_PLACE))))"))
        self.assertTrue(rows[0]["same"])

    def test_nonsense_in_the_settings_is_a_first_start(self):
        rows = self._run(DESKTOP, (
            "settings.setValue(window_place.KEY_PLACE, 'here'); "
            "settings.setValue(window_place.KEY_PANEL, 'wide'); "
            + self.OPENED + "said(w)"))
        self.assertEqual(rows[0]["size"], [1400, 860])


class TestEveryWindow(unittest.TestCase):

    def test_nobody_brings_one_forward_by_hand(self):
        """``show``, ``raise_`` and ``activateWindow`` leave a minimised
        window where it is: seven openers had just these three (F507)."""
        found = []
        for folder, _dirs, files in os.walk(os.path.join(ROOT, "src")):
            for name in files:
                if name.endswith(".py") and name != "window_place.py":
                    with open(os.path.join(folder, name),
                              encoding="utf-8") as fh:
                        if ".activateWindow(" in fh.read():
                            found.append(name)
        self.assertEqual(found, [], "window_place.to_front(window)")

    def test_a_tall_window_opens_through_fit(self):
        """A literal size of 500 px or more is one some laptop has no room
        for. The main window's own is what a test or a tool gets."""
        src = os.path.join(ROOT, "src")
        found = []
        for name in sorted(os.listdir(src)):
            if not name.endswith(".py") or name == "app.py":
                continue
            with open(os.path.join(src, name), encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
            for node in ast.walk(tree):
                if (isinstance(node, ast.Call)
                        and isinstance(node.func, ast.Attribute)
                        and node.func.attr in ("resize", "setMinimumSize")
                        and len(node.args) == 2
                        and isinstance(node.args[1], ast.Constant)
                        and isinstance(node.args[1].value, int)
                        and node.args[1].value >= 500):
                    found.append(f"{name}:{node.lineno}")
        self.assertEqual(found, [])

    def test_the_app_places_its_window_before_showing_it(self):
        with open(os.path.join(ROOT, "main.py"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn('window_place.install(built["window"])', text)
        self.assertLess(text.index("window_place.install("),
                        text.index("window.show()"))


if __name__ == "__main__":
    unittest.main()
