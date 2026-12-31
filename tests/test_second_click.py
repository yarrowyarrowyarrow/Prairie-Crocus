"""A double-click's second half belongs to what its first half pressed (F525,
V5.20, src/second_click.py).

The clicks here go in at the window, as a mouse's do, so that Qt itself says
which are double and finds the widget under each.
"""
import unittest

try:
    from PyQt6.QtCore import QEvent, QPoint, QPointF, Qt
    from PyQt6.QtGui import QMouseEvent
    from PyQt6.QtTest import QTest
    from PyQt6.QtWidgets import (QDialog, QLabel, QPushButton, QVBoxLayout,
                                 QWidget)
    from src import second_click, target_size
    _QT = None
except Exception as exc:                       # pragma: no cover
    _QT = f"needs PyQt6: {exc}"

from tests._support import qapp

_LEFT, _NONE = (Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier) \
    if _QT is None else (None, None)


class _Tile(QLabel if _QT is None else object):
    """Something clicked that is no button, as the lists' rows and tiles are."""

    def __init__(self, words, parent):
        super().__init__(words, parent)
        self.presses = 0

    def mousePressEvent(self, event):                         # noqa: N802
        self.presses += 1


@unittest.skipIf(_QT, _QT or "")
class TheSecondHalf(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = qapp()
        target_size.install(cls.app)

    def setUp(self):
        second_click._first, second_click._kept = None, False
        self.win = QWidget()
        self.win.resize(300, 200)
        self.behind = QPushButton("Plan My Yard", self.win)
        self.behind.setGeometry(0, 0, 300, 200)
        self.behind_got = []
        self.behind.clicked.connect(lambda: self.behind_got.append(1))
        self.win.show()
        QTest.qWaitForWindowExposed(self.win)

    def tearDown(self):
        self.win.close()
        self.win.deleteLater()
        self.app.processEvents()

    def _over(self, words):
        """A button over the first, which counts and does what it is told."""
        button = QPushButton(words, self.win)
        button.setGeometry(50, 50, 200, 60)
        button.got = []
        button.clicked.connect(lambda: button.got.append(1))
        button.show()
        return button

    def _double(self):
        QTest.mouseDClick(self.win.windowHandle(), _LEFT, _NONE, QPoint(150, 80))
        self.app.processEvents()

    def _once(self):
        QTest.mouseClick(self.win.windowHandle(), _LEFT, _NONE, QPoint(150, 80))
        self.app.processEvents()

    def test_what_was_behind_a_page_that_closed_is_not_pressed(self):
        place = self._over("Place Shrubby Cinquefoil on the map")
        place.clicked.connect(place.hide)
        self._double()
        self.assertEqual((len(place.got), len(self.behind_got)), (1, 0))
        # And the next click is a click again, at once.
        self._once()
        self.assertEqual(len(self.behind_got), 1)
        self._double()
        self.assertEqual(len(self.behind_got), 3, "a double-click of its own")

    def test_nor_what_came_over_what_was_pressed(self):
        page = self._over("Swap for another")
        page.hide()
        self.behind.clicked.connect(page.show)
        self._double()
        self.assertEqual((len(self.behind_got), len(page.got)), (1, 0))
        self._once()
        self.assertEqual(len(page.got), 1)

    def test_nor_a_dialog_that_opened_under_the_pointer(self):
        dialog = QDialog(self.win)
        ok = QPushButton("Make my plan", dialog)
        QVBoxLayout(dialog).addWidget(ok)
        ok.setMinimumSize(260, 160)
        got = []
        ok.clicked.connect(lambda: got.append(1))
        self.addCleanup(dialog.close)

        def open_it():
            dialog.show()
            dialog.move(self.win.mapToGlobal(QPoint(10, 10)))
            QTest.qWaitForWindowExposed(dialog)
        self.behind.clicked.connect(open_it)
        self._once()
        at = ok.mapFromGlobal(self.win.mapToGlobal(QPoint(150, 80)))
        self.assertTrue(ok.rect().contains(at), "the dialog is not there")
        # The screen of the tests sends a window what it is told to, so the
        # second half is sent to the dialog's button by hand.
        where = QPointF(ok.mapToGlobal(at))
        for kind, down in ((QEvent.Type.MouseButtonDblClick, _LEFT),
                           (QEvent.Type.MouseButtonRelease,
                            Qt.MouseButton.NoButton)):
            self.app.sendEvent(ok, QMouseEvent(kind, QPointF(at), where, _LEFT,
                                               down, _NONE))
        self.assertEqual(got, [])
        QTest.mouseClick(ok, _LEFT)
        self.assertEqual(got, [1])

    def test_a_button_that_stays_gets_both(self):
        nxt = self._over("\u203a")
        self._double()
        self.assertEqual((len(nxt.got), len(self.behind_got)), (2, 0))

    def test_so_does_one_built_anew_that_is_the_same(self):
        """A card is often built again at a click: pressing its arrow fast goes
        on through the months, and a row's bin takes one row and no more."""
        for words, again, presses in (("\u203a", "\u203a", 1),
                                      ("Remove Blue Grama Grass",
                                       "Remove Smooth Aster", 0)):
            old = self._over(words)
            new = self._over(again)
            new.hide()
            old.clicked.connect(lambda _=False, a=old, b=new: (a.hide(), b.show()))
            self._double()
            self.assertEqual((len(old.got), len(new.got)), (1, presses), words)
            old.deleteLater()
            new.deleteLater()
            self.app.processEvents()
        self.assertEqual(self.behind_got, [])

    def test_a_tile_whose_picture_ignores_the_press_still_gets_it(self):
        """A press nobody took goes on to the parent, both halves of it."""
        tile = _Tile("", self.win)
        tile.setGeometry(50, 50, 200, 60)
        picture = QLabel("a picture", tile)
        picture.setGeometry(0, 0, 200, 60)
        tile.show()
        self._double()
        self.assertEqual(tile.presses, 2)       # QWidget's own answer to a second half


if __name__ == "__main__":
    unittest.main()
