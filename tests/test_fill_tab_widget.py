"""
tests/test_fill_tab_widget.py

V1.60 — FillTabWidget spreads its tabs across the full strip width (so there's
no empty gap to the right of the last tab) even with a QTabBar::tab stylesheet
applied, where Qt's own setExpanding is ignored. Qt smoke test; skips when
PyQt6 isn't installed.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp  # noqa: E402

try:
    from PyQt6.QtCore import Qt
except ImportError:                                  # pragma: no cover
    Qt = None


def _qt_available():
    try:
        import PyQt6  # noqa: F401
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        return True
    except Exception:
        return False


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestFillTabWidget(unittest.TestCase):

    _app = None

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls._app = qapp()

    def test_tabs_fill_the_bar_width(self):
        from PyQt6.QtWidgets import QWidget
        from src.fill_tab_widget import FillTabWidget, _FillTabBar
        w = FillTabWidget()
        # Document mode lets the bar span the full width (as the app sets it).
        w.setDocumentMode(True)
        w.setStyleSheet("QTabBar::tab { padding: 4px 10px; }")
        for name in ("Site", "Plants", "Structures"):
            w.addTab(QWidget(), name)
        self.assertIsInstance(w.tabBar(), _FillTabBar)
        w.resize(600, 120)
        w.show()
        self._app.processEvents()
        bar = w.tabBar()
        # End-to-end: the tabs span the whole strip — the last tab reaches the
        # widget's right edge (no empty gap), and each tab expanded past its
        # tight content width.
        last = bar.tabRect(bar.count() - 1)
        self.assertGreaterEqual(last.right(), w.width() - 8)
        widths = [bar.tabSizeHint(i).width() for i in range(3)]
        self.assertGreater(min(widths), 30)
        w.hide()
        w.deleteLater()


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestNoLabelIsCutOff(unittest.TestCase):
    """V3.05: each tab was widened to an equal share of the bar, so a label
    wider than its share lost the room it needed to the narrow ones, and
    Analysis' "Sun & Shade" and Planning's "Timeline" read "Sun & Sh…" and
    "Timel…" on a 1366-wide screen with room to spare (the surface audit)."""

    _app = None

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls._app = qapp()

    def _settle(self, w):
        w.show()
        for _ in range(4):
            self._app.processEvents()

    def _assert_whole(self, tabs, label=""):
        from PyQt6.QtWidgets import QTabBar
        bar = tabs.tabBar()
        natural = [QTabBar.tabSizeHint(bar, i).width() for i in range(bar.count())]
        if sum(natural) > bar.width():
            self.skipTest(f"{label}: the labels need more than the strip")
        for i in range(bar.count()):
            self.assertGreaterEqual(
                bar.tabRect(i).width(), natural[i],
                f"{label}: '{bar.tabText(i)}' is narrower than its label")

    def test_a_wide_label_keeps_its_width(self):
        from PyQt6.QtWidgets import QWidget
        from src.fill_tab_widget import FillTabWidget
        w = FillTabWidget(allow_shrink=True)
        w.setStyleSheet("QTabBar::tab { padding: 4px 6px; }")
        for text in ("Sun && Shade", "Wind", "Habitat", "This Month", "Bees"):
            w.addTab(QWidget(), text)
        w.resize(420, 200)
        self._settle(w)
        self._assert_whole(w, "synthetic")
        last = w.tabBar().tabRect(w.count() - 1)
        self.assertGreaterEqual(last.right(), w.width() - 8, "the row no longer fills")

    def test_the_analysis_and_planning_strips_at_a_laptops_width(self):
        from src.analysis_panel import AnalysisPanel
        from src.planning_panel import PlanningPanel
        for cls in (AnalysisPanel, PlanningPanel):
            panel = cls()
            panel.resize(420, 700)
            self._settle(panel)
            self._assert_whole(panel._tabs, cls.__name__)
            panel.close()


@unittest.skipUnless(_qt_available(), "PyQt6 not installed in this env")
class TestTheFewestNamesAreCut(unittest.TestCase):
    """F426 (V5.09): with the advanced tools on, five of the Design tab's six
    page names were cut on a 1400-wide screen ("Habi…"), with room for all."""

    _app = None

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls._app = qapp()

    def test_the_longest_gives_way_first(self):
        from src.fill_tab_widget import LEAST, shared_out
        natural = [66, 106, 51, 49, 63, 42]
        self.assertEqual(shared_out(natural, 354), [66, 83, 51, 49, 63, 42])
        self.assertEqual(shared_out(natural, 325), [66, 54, 51, 49, 63, 42])
        self.assertEqual(shared_out(natural, 310), [57, LEAST, 51, 49, 63, 42])
        # A strip being laid out has almost no width for a moment.
        for room in (0, 1, 7, 100, 200, 286, 287, 310, 376):
            out = shared_out(natural, room)
            self.assertEqual(sum(out), room)
            self.assertTrue(all(0 <= w <= n for w, n in zip(out, natural)))

    def _drawn(self, tabs) -> list:
        """The names as the bar draws them, dots and all."""
        from PyQt6.QtWidgets import QStyleOptionTab
        bar, out = tabs.tabBar(), []
        for i in range(bar.count()):
            opt = QStyleOptionTab()
            bar.initStyleOption(opt, i)
            out.append(opt.text)
        return out

    def test_a_name_with_room_is_not_cut(self):
        """Qt cuts a name by the bar's font and draws it in the tab's: every
        strip's stylesheet gives both the same."""
        from PyQt6.QtGui import QFont, QFontMetrics
        from PyQt6.QtWidgets import QVBoxLayout, QWidget
        from src import ui_style
        from src.fill_tab_widget import FillTabWidget
        names = ["Overview", "Through the year", "Planted", "Habitat",
                 "Over time", "Water"]
        for style in (ui_style.top_tab_stylesheet, ui_style.inner_tab_stylesheet,
                      ui_style.leaf_tab_stylesheet):
            with self.subTest(style.__name__):
                window = QWidget()          # whose larger letters are the
                window.setStyleSheet("QWidget { font-size: 17px; }")   # bar's
                lay = QVBoxLayout(window)
                lay.setContentsMargins(0, 0, 0, 0)
                w = FillTabWidget(window, allow_shrink=True)
                lay.addWidget(w)
                w.tabBar().setElideMode(Qt.TextElideMode.ElideRight)
                w.setStyleSheet(style() + "QTabBar::tab { padding: 4px 3px; }")
                for name in names:
                    w.addTab(QWidget(), name)
                font = QFont(w.tabBar().font())
                font.setPixelSize(12)
                fm = QFontMetrics(font)
                # Each name, its 6 px of padding and its frame, and 4 to spare.
                window.resize(
                    sum(fm.horizontalAdvance(n) + 13 for n in names), 90)
                window.show()
                for _ in range(4):
                    self._app.processEvents()
                self.assertEqual(self._drawn(w), names)
                window.close()


if __name__ == "__main__":
    unittest.main()
