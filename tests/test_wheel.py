"""The wheel moves the page it is over (F524, V5.20, src/wheel.py).

An event a test makes up is offered to one widget and to nobody else: Qt hands
only a real one on to what stands behind. So what is asked here is whether the
control kept it (``isAccepted``) and changed; the page's own turn after that is
Qt's.
"""
import unittest

try:
    from PyQt6.QtCore import QPoint, QPointF, Qt
    from PyQt6.QtGui import QWheelEvent
    from PyQt6.QtWidgets import (QComboBox, QDial, QHBoxLayout, QScrollArea,
                                 QSlider, QSpinBox, QTabWidget, QVBoxLayout,
                                 QWidget)
    from src import target_size, wheel
    _QT = None
except Exception as exc:                       # pragma: no cover
    _QT = f"needs PyQt6: {exc}"

from tests._support import qapp


def _controls():
    box = QComboBox()
    box.addItems(["Most wildlife first", "A to Z", "Tallest first"])
    box.setCurrentIndex(1)
    made = [box]
    for kind in (QSpinBox, QSlider, QDial):
        one = kind()
        one.setRange(0, 10)
        one.setValue(5)
        made.append(one)
    return made


def _value(widget):
    return (widget.currentIndex() if isinstance(widget, QComboBox)
            else widget.value())


@unittest.skipIf(_QT, _QT or "")
class TheWheel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = qapp()
        target_size.install(cls.app)

    def _shown(self, widget, w=320, h=240):
        widget.resize(w, h)
        widget.show()
        self.addCleanup(widget.deleteLater)
        self.addCleanup(widget.close)
        self.app.processEvents()
        return widget

    def _roll(self, widget, notches=-1):
        """One turn over ``widget``: did it keep the event for itself?"""
        middle = widget.rect().center()
        event = QWheelEvent(
            QPointF(middle), QPointF(widget.mapToGlobal(middle)), QPoint(0, 0),
            QPoint(0, 120 * notches), Qt.MouseButton.NoButton,
            Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False)
        event.ignore()
        self.app.sendEvent(widget, event)
        self.app.processEvents()
        return event.isAccepted()

    def _page(self, controls, tall=900):
        body = QWidget()
        col = QVBoxLayout(body)
        for one in controls:
            col.addWidget(one)
        body.setMinimumHeight(tall)
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setWidget(body)
        return area

    def test_a_control_nobody_pressed_lets_it_by(self):
        """A person scrolling past the year's slider turned the year."""
        made = _controls()
        self._shown(self._page(made))
        for one in made:
            one.clearFocus()
            was = _value(one)
            self.assertFalse(self._roll(one), type(one).__name__)
            self.assertEqual(_value(one), was, type(one).__name__)

    def test_one_that_was_pressed_turns_but_a_list_never(self):
        made = _controls()
        self._shown(self._page(made))
        for one in made:
            one.setFocus()
            was = _value(one)
            self._roll(one)
            if isinstance(one, QComboBox):
                self.assertEqual(_value(one), was, "a list is chosen from")
            else:
                self.assertNotEqual(_value(one), was, type(one).__name__)

    def test_the_wheel_gives_nobody_the_focus(self):
        """Qt gives it to some of them at the first notch: the second one would
        have turned them after all."""
        made = _controls()
        self._shown(self._page(made))
        for one in made:
            self.assertNotEqual(one.focusPolicy(), Qt.FocusPolicy.WheelFocus,
                                type(one).__name__)

    def test_off_a_page_a_box_keeps_it(self):
        """The bar over the map while placing: nothing there scrolls past."""
        bar = QWidget()
        row = QHBoxLayout(bar)
        made = _controls()
        for one in made:
            row.addWidget(one)
        self._shown(bar)
        for one in made:
            one.clearFocus()
            was = _value(one)
            self._roll(one)
            self.assertEqual(_value(one) == was, isinstance(one, QComboBox),
                             type(one).__name__)

    def test_over_the_tabs_it_moves_the_page_that_is_open(self):
        """Press a tab and read on: two notches later another page was open."""
        inner = QTabWidget()
        overview = self._page([])
        inner.addTab(overview, "Overview")
        inner.addTab(self._page([]), "Through the year")
        outer = QTabWidget()
        outer.addTab(self._page([]), "Site")
        outer.addTab(inner, "Design")
        outer.addTab(self._page([]), "Share")
        outer.setCurrentIndex(1)
        self._shown(outer)
        down = overview.verticalScrollBar()
        at = down.value()
        for strip in (inner.tabBar(), outer.tabBar()):
            self.assertTrue(self._roll(strip))
            self.assertGreater(down.value(), at)
            at = down.value()
        self.assertEqual((outer.currentIndex(), inner.currentIndex()), (1, 0))
        # A page with nothing below its foot stays where it is.
        inner.insertTab(0, QWidget(), "Short")
        inner.setCurrentIndex(0)
        self.app.processEvents()
        self._roll(inner.tabBar())
        self.assertEqual(inner.currentIndex(), 0)
        self.assertIsNone(wheel._page_under(inner.tabBar()))


if __name__ == "__main__":
    unittest.main()
