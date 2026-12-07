"""
tests/test_graphics_mode.py — how the 3D view is drawn, chosen at launch
(V3.84, F267).

Where Chromium will not use a computer's graphics driver the 3D view showed
only an error. These hold the choice the error screen offers: the switches each
way of drawing adds on each system, that a person's own switches are kept, that
a choice is pending until a launch settles and undone if one never does (and
said once), that the page's title reaches Python as a choice, a renderer or a
lowered detail level, that a choice asks before restarting, that the window's
Detail list follows a level the page lowered without saving it, that main.py
puts the switches in before any web engine starts, and the About box's line.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp  # noqa: E402
from src import graphics_mode as gm  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _Settings:
    """A QSettings stand-in: a dict."""

    def __init__(self, **kv):
        self.d = dict(kv)

    def value(self, key, default=None, **_kw):
        return self.d.get(key, default)

    def setValue(self, key, value):
        self.d[key] = value


class TheSwitches(unittest.TestCase):
    def test_each_way_on_each_system(self):
        self.assertEqual(gm.flags_for(gm.AUTO, "win32"), [])
        self.assertEqual(gm.flags_for(gm.CARD, "win32"),
                         ["--ignore-gpu-blocklist"])
        self.assertEqual(gm.flags_for(gm.SOFTWARE, "win32"),
                         ["--use-angle=d3d11-warp", "--ignore-gpu-blocklist"])
        self.assertEqual(gm.flags_for(gm.SOFTWARE, "linux"),
                         ["--ignore-gpu-blocklist"])

    def test_windows_is_offered_both_elsewhere_one(self):
        self.assertEqual(gm.choices("win32"), (gm.CARD, gm.SOFTWARE))
        self.assertEqual(gm.choices("darwin"), (gm.CARD,))

    def test_a_persons_own_switches_are_kept_and_none_twice(self):
        got = gm.merged("--no-sandbox --use-angle=gl",
                        ["--use-angle=d3d11-warp", "--ignore-gpu-blocklist",
                         "--ignore-gpu-blocklist"])
        self.assertEqual(got, "--no-sandbox --use-angle=gl "
                              "--ignore-gpu-blocklist")


class TheLaunch(unittest.TestCase):
    def test_the_default_adds_nothing(self):
        env = {"QTWEBENGINE_CHROMIUM_FLAGS": "--no-sandbox"}
        self.assertEqual(gm.at_launch(_Settings(), env, "win32"), gm.AUTO)
        self.assertEqual(env["QTWEBENGINE_CHROMIUM_FLAGS"], "--no-sandbox")

    def test_a_choice_is_pending_until_the_launch_settles(self):
        s, env = _Settings(**{gm.MODE_KEY: gm.CARD}), {}
        self.assertEqual(gm.at_launch(s, env, "win32"), gm.CARD)
        self.assertEqual(env[gm.ENV], "--ignore-gpu-blocklist")
        self.assertEqual(s.d[gm.PENDING_KEY], gm.CARD)
        gm.confirm(s)
        self.assertEqual(s.d[gm.PENDING_KEY], "")
        env2 = {}
        self.assertEqual(gm.at_launch(s, env2, "win32"), gm.CARD)
        self.assertIn("--ignore-gpu-blocklist", env2[gm.ENV])

    def test_a_launch_that_never_settled_is_undone_and_said_once(self):
        s = _Settings(**{gm.MODE_KEY: gm.SOFTWARE})
        gm.at_launch(s, {}, "win32")                      # never confirmed
        env = {}
        self.assertEqual(gm.at_launch(s, env, "win32"), gm.AUTO)
        self.assertNotIn(gm.ENV, env)
        self.assertEqual(gm.mode_of(s), gm.AUTO)
        self.assertEqual(gm.take_reverted(s), gm.SOFTWARE)
        self.assertEqual(gm.take_reverted(s), "")

    def test_an_unknown_mode_reads_as_the_default(self):
        self.assertEqual(gm.mode_of(_Settings(**{gm.MODE_KEY: "turbo"})),
                         gm.AUTO)

    def test_main_puts_the_switches_in_before_any_web_engine(self):
        with open(os.path.join(ROOT, "main.py"), encoding="utf-8") as fh:
            src = fh.read()
        at = src.index("graphics_mode.at_launch(")
        self.assertLess(at, src.index("from PyQt6.QtWebEngineWidgets"))
        self.assertLess(at, src.index("from PyQt6.QtWidgets import QApplication"))
        self.assertIn("graphics_mode.confirm(", src)
        # The settle timer starts before the start screen's own loop.
        self.assertLess(src.index("graphics_mode.confirm("),
                        src.index("onboarding_flow.choose_start_action()"))


class TheTitle(unittest.TestCase):
    def test_a_title_asks_for_a_mode(self):
        self.assertEqual(gm.from_title("prairie-crocus:graphics:card:17"),
                         gm.CARD)
        self.assertEqual(gm.from_title("prairie-crocus:graphics:auto:1"),
                         gm.AUTO)
        self.assertIsNone(gm.from_title("prairie-crocus:graphics:turbo:1"))
        self.assertIsNone(gm.from_title("3D view"))

    def test_the_restart_words(self):
        self.assertIn("starts again", gm.restart_words(gm.CARD))
        self.assertIn("goes back on its own", gm.restart_words(gm.CARD))
        self.assertIn("slowly", gm.restart_words(gm.SOFTWARE))


try:
    from PyQt6.QtWidgets import QApplication, QComboBox  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheWindowsSide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def test_a_choice_asks_and_restarts(self):
        from src import graphics_flow as gf
        s, asked, again = _Settings(), [], []
        got = gf.choose(None, gm.CARD, s,
                        ask=lambda _p, m: (asked.append(m), True)[1],
                        again=lambda: (again.append(1), True)[1])
        self.assertEqual((got, asked, again), ("restarting", [gm.CARD], [1]))
        self.assertEqual(gm.mode_of(s), gm.CARD)
        self.assertEqual(gf.choose(None, gm.CARD, s, ask=lambda *_: True),
                         "same")

    def test_said_no_is_kept_for_the_next_start(self):
        from src import graphics_flow as gf
        s = _Settings()
        self.assertEqual(gf.choose(None, gm.SOFTWARE, s,
                                   ask=lambda *_: False), "later")
        self.assertEqual(gm.mode_of(s), gm.SOFTWARE)

    def test_the_page_title_reaches_python(self):
        from src import graphics_flow as gf
        from PyQt6.QtCore import QObject, pyqtSignal

        class _View(QObject):
            detail_lowered = pyqtSignal(int)

            def window(self):
                return None
        view, lowered, s = _View(), [], _Settings()
        view.detail_lowered.connect(lowered.append)
        gf.on_page_title(view, gf.renderer_title("ANGLE (Mesa, llvmpipe)"), s)
        self.assertEqual(s.d[gm.RENDERER_KEY], "ANGLE (Mesa, llvmpipe)")
        gf.on_page_title(view, "prairie-crocus:detail:0:123", s)
        self.assertEqual(lowered, [0])
        saved = gf._ask
        gf._ask = lambda *_: False
        try:
            gf.on_page_title(view, gf.title_for(gm.CARD, 4), s)
        finally:
            gf._ask = saved
        self.assertEqual(gm.mode_of(s), gm.CARD)
        gf.on_page_title(view, "anything else", s)       # never raises

    def test_the_detail_list_follows_without_saving(self):
        from src import graphics_flow as gf
        from PyQt6.QtCore import QObject, pyqtSignal

        class _View(QObject):
            detail_lowered = pyqtSignal(int)
        view, combo, chosen = _View(), QComboBox(), []
        self.addCleanup(combo.deleteLater)
        combo.addItems(["Stylised", "Balanced", "Lifelike"])
        combo.setCurrentIndex(1)
        combo.currentIndexChanged.connect(chosen.append)
        gf.follow_detail(view, combo)
        view.detail_lowered.emit(0)
        self.assertEqual(combo.currentIndex(), 0)
        self.assertEqual(chosen, [])                  # not the person's choice

    def test_the_page_is_told_the_mode_and_a_mode_undone(self):
        from src import graphics_flow as gf
        s = _Settings(**{gm.MODE_KEY: gm.CARD, gm.REVERTED_KEY: gm.SOFTWARE})
        q = gf.query(s)
        self.assertTrue(q.startswith("?graphics=card&os="))
        self.assertIn("&undone=software", q)
        self.assertNotIn("undone", gf.query(s))       # said once

    def test_the_about_box_says_what_drew_it(self):
        from src.controllers import update_flow
        self.assertTrue(update_flow._graphics_line().startswith(
            "3D drawn by: "))

    def test_the_widget_listens_for_its_title(self):
        with open(os.path.join(ROOT, "src", "map3d_widget.py"),
                  encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("self.titleChanged.connect(self._on_title)", src)
        self.assertIn("builtin_viewer_url() + graphics_query()", src)


if __name__ == "__main__":
    unittest.main()
