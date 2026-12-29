"""
tests/test_compass_dial.py — the Wind page's dial has north at the top (V5.13,
F504).

Qt's has its nought at the foot: set to a wind from the west-north-west its mark
stood at the east-south-east, under a rose that said west-north-west.
"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests._support import qapp  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtCore import QPoint, Qt
    from PyQt6.QtTest import QTest
    _QT = True
except ImportError:
    _QT = False


@unittest.skipUnless(_QT, "PyQt6 not installed in this env")
class TheDial(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def setUp(self):
        from src.compass_dial import CompassDial
        self.dial = CompassDial()
        self.dial.setFixedSize(96, 96)
        self.addCleanup(self.dial.deleteLater)

    def _at(self, deg, far=30):
        """A place on the dial, that way from its middle."""
        way = math.radians(deg)
        return QPoint(round(48 + far * math.sin(way)),
                      round(48 - far * math.cos(way)))

    def test_it_points_where_it_is_pressed(self):
        left = Qt.MouseButton.LeftButton
        let_go = []
        self.dial.sliderReleased.connect(lambda: let_go.append(1))
        for deg in (0, 90, 180, 270, 292, 45):
            QTest.mouseClick(self.dial, left, pos=self._at(deg))
            off = abs((self.dial.value() - deg + 180) % 360 - 180)
            self.assertLessEqual(off, 2, deg)
        self.assertEqual(len(let_go), 6)             # each a step to undo
        QTest.mouseClick(self.dial, Qt.MouseButton.RightButton,
                         pos=self._at(180))
        self.assertLess(abs(self.dial.value() - 45), 3)

    def test_it_is_turned_by_hand_and_by_key(self):
        left = Qt.MouseButton.LeftButton
        QTest.mousePress(self.dial, left, pos=self._at(350))
        self.assertLessEqual(abs(self.dial.value() - 350), 2)
        QTest.mouseMove(self.dial, self._at(20))
        QTest.mouseRelease(self.dial, left, pos=self._at(20))
        self.assertLessEqual(abs(self.dial.value() - 20), 2)   # past the north
        self.dial.setValue(359)
        QTest.keyClick(self.dial, Qt.Key.Key_Right)
        self.assertIn(self.dial.value(), (0, 1))     # Qt takes its ends as one

    def test_its_mark_is_on_the_side_the_wind_comes_from(self):
        """Read off the picture: what is drawn in the wind's own colour, at the
        rim, is on the side the value names.

        In that colour and no other, and not out where the letters stand: a
        machine that smooths its letters with colour (GitHub's does) gives the
        W a pale blue edge, which was counted as the mark (V5.17)."""
        from PyQt6.QtGui import QColor
        from src import compass_dial
        blue = QColor(compass_dial._WIND)
        for deg in (292, 0, 135):
            self.dial.setValue(deg)
            picture = self.dial.grab().toImage()
            k = picture.width() / 96.0
            x = y = n = 0.0
            for i in range(picture.width()):
                for j in range(picture.height()):
                    c = picture.pixelColor(i, j)
                    dx, dy = i / k - 48, j / k - 48
                    if 30 < math.hypot(dx, dy) < 37 \
                            and abs(c.red() - blue.red()) \
                            + abs(c.green() - blue.green()) \
                            + abs(c.blue() - blue.blue()) < 12:
                        x, y, n = x + dx, y + dy, n + 1
            self.assertGreater(n, 8, deg)
            seen = math.degrees(math.atan2(x, -y)) % 360
            self.assertLess(abs((seen - deg + 180) % 360 - 180), 6, deg)


if __name__ == "__main__":
    unittest.main()
