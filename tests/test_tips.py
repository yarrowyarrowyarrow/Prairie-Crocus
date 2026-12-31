"""
tests/test_tips.py — a tip in a few short lines, never one across the screen
(V5.13, F441; ``src/tips.py``).
"""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp  # noqa: E402

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False

LONG = ("What the plants need in their first summer, when everything is "
        "watered in, and from year 3, when a native plant needs a fifth as "
        "much and only in a drought.")


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class ATip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def test_a_long_one_is_broken_and_loses_no_word(self):
        from src.glossary import WRAP_COLS
        from src.tips import wrapped
        lines = wrapped(LONG)
        self.assertGreater(lines.count("\n"), 1)
        self.assertLessEqual(max(map(len, lines.split("\n"))), WRAP_COLS)
        self.assertEqual(lines.split(), LONG.split())

    def test_its_own_lines_stay_and_markup_is_left_alone(self):
        from src.tips import wrapped
        self.assertEqual(wrapped("June\n4 kinds in flower"),
                         "June\n4 kinds in flower")
        two = wrapped(f"{LONG}\n\n{LONG}")
        self.assertIn("\n\n", two)
        marked = f"<p>{LONG}</p>"
        self.assertEqual(wrapped(marked), marked)
        self.assertEqual(wrapped(""), "")

    def _hover(self, widget):
        """The words Qt is asked to show when the pointer rests on it."""
        from PyQt6.QtCore import QEvent, QPoint
        from PyQt6.QtGui import QHelpEvent
        from src import target_size
        target_size.install(self._app)
        shown = []
        with mock.patch("PyQt6.QtWidgets.QToolTip.showText",
                        lambda _p, words, *_a: shown.append(words)):
            self._app.sendEvent(widget, QHelpEvent(
                QEvent.Type.ToolTip, QPoint(2, 2), QPoint(20, 20)))
        return shown

    def test_every_widget_of_the_app_shows_it_so(self):
        from PyQt6.QtWidgets import QPushButton
        from src.tips import wrapped
        button = QPushButton("Add")
        self.addCleanup(button.deleteLater)
        button.setToolTip(LONG)
        self.assertEqual(self._hover(button), [wrapped(LONG)])
        self.assertEqual(button.toolTip(), LONG)      # as it was written

    def test_an_i_that_is_pressed_and_a_picture_show_it_so(self):
        from src.design_cards import Why
        from src.pictures import Picture
        from src.tips import wrapped
        why = Why("a dry week", LONG)
        self.addCleanup(why.deleteLater)
        shown = []
        with mock.patch("PyQt6.QtWidgets.QToolTip.showText",
                        lambda _p, words, *_a: shown.append(words)):
            why.click()
        self.assertEqual(shown, [wrapped(LONG)])
        picture = Picture()
        self.addCleanup(picture.deleteLater)
        picture.tell(LONG)
        self.assertEqual(self._hover(picture), [wrapped(LONG)])

    def test_every_window_gives_them_one_look(self):
        from src import ui_style
        for style in (ui_style.APP_STYLE, ui_style.WINDOW_STYLE,
                      ui_style.BASE_SURFACE):
            self.assertEqual(style.count("QToolTip"), 1)


if __name__ == "__main__":
    unittest.main()
