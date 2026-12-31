"""
tests/test_status_line.py: the window's bottom line is silent until it has
something to say (F418, V5.09).

It opened on "Lat: — , Lng: —", "Zone: —" and "Mode: Ready" on a new yard.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp  # noqa: E402

try:
    from PyQt6.QtWidgets import QLabel, QMainWindow
    _HAVE_QT = True
except Exception:                                          # noqa: BLE001
    _HAVE_QT = False


@unittest.skipUnless(_HAVE_QT, "PyQt6 needed")
class TheBottomLine(unittest.TestCase):

    def setUp(self):
        self.app = qapp()       # kept: a window outlives no application
        from src import status_line
        self.line = status_line
        self.main = QMainWindow()
        self.addCleanup(self.main.close)
        self.bar = status_line.build(self.main)
        self.main.setStatusBar(self.bar)

    def _said(self):
        return [w.text() for w in self.bar.findChildren(QLabel) if w.text()]

    def test_a_new_yard_says_nothing(self):
        self.assertEqual(self._said(), [])
        self.line.show_zone(self.main, None)
        self.line.show_mode(self.main, "Ready")
        self.assertEqual(self._said(), [])
        self.assertNotIn("border", self.main._sb_zone.styleSheet())

    def test_each_is_there_once_it_holds_something(self):
        self.line.show_zone(self.main, 3)
        self.line.show_mode(self.main, "Bed — click its corners on the map")
        self.assertEqual(self._said(),
                         ["Zone 3", "Bed — click its corners on the map"])
        self.assertIn("border", self.main._sb_zone.styleSheet())
        self.line.show_mode(self.main, "Ready")
        self.line.show_zone(self.main, None)
        self.assertEqual(self._said(), [])


if __name__ == "__main__":
    unittest.main()
