"""
tests/test_scene3d_picture.py — *Save a picture › This view…* (F485, V5.13).

From V2.33 to V5.13 the button opened a box with one line in it on every design,
"The design at year 8 — year 8, July, overview", and saved that; what one was
looking at could not be saved at all. The parts each had tests, and each test
handed in what the app never made. So these press the button of a window that
stands in for the real one, and ``tests/test_scene3d_round_trip.py`` (slow)
presses it on the real page and reads the picture it wrote.
"""

import base64
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import PyQt6.QtWidgets  # noqa: F401
    _HAVE_QT = True
except Exception:                                          # noqa: BLE001
    _HAVE_QT = False

from tests._support import qapp


class _Bar:
    def __init__(self, value):
        self._value = value

    def value(self):
        return self._value


class _View:
    """The viewer: loads after ``ticks`` looks, and draws what it is asked."""

    def __init__(self, url):
        self._loaded, self.url = True, url
        self.asked, self.said = [], []

    def width(self):
        return 960

    def height(self):
        return 600

    def say(self, text):
        self.said.append(text)

    def models_ready(self, callback):
        callback(True)

    def snapshot(self, callback, **how):
        self.asked.append(how)
        callback(self.url)


def _png(size=(48, 30)) -> bytes:
    from PyQt6.QtCore import QBuffer, QIODevice
    from PyQt6.QtGui import QColor, QImage
    image = QImage(*size, QImage.Format.Format_RGB32)
    image.fill(QColor("#4c7a3a"))
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    return bytes(buffer.data())


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed")
class ThisView(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def setUp(self):
        from src import scene3d_picture_flow as flow
        self.flow = flow
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "A picture.png")
        url = "data:image/png;base64," + base64.b64encode(_png()).decode()
        bar = mock.Mock()
        self.win = SimpleNamespace(
            viewer=_View(url), _page_busy=False, isVisible=lambda: True,
            _year=_Bar(5), _month=_Bar(7),
            _maker=SimpleNamespace(shown=(5, 7)),
            _main=SimpleNamespace(
                _project={"properties": {"project_name": "Bungalow on a lane"}},
                statusBar=lambda: bar, _presentation_still=(None, "")))
        self.waits = []
        patch = mock.patch.object(flow, "_later",
                                  lambda ms, fn: self.waits.append(fn))
        patch.start()
        self.addCleanup(patch.stop)

    def _save(self, path=None):
        with mock.patch("src.export_place.ask",
                        return_value=self.path if path is None else path) as ask:
            self.flow.save_view(self.win)
        return ask

    def _go_on(self, most=5):
        """The waits it asked for, one after another."""
        for _ in range(most):
            if self.waits:
                self.waits.pop(0)()

    def test_it_asks_where_and_nothing_else(self):
        ask = self._save()
        self.assertEqual(ask.call_args.args[2],
                         "Bungalow on a lane - fifth summer, July.png")
        with open(self.path, "rb") as fh:
            self.assertEqual(fh.read(), _png())

    def test_the_picture_has_the_windows_shape_at_print_size(self):
        self._save()
        (how,) = self.win.viewer.asked
        self.assertEqual((how["px"], how["height"]), (1600, 1000))
        self.assertEqual((how["pixel_ratio"], how["mime"]), (2, "image/png"))

    def test_the_next_plan_printed_has_it(self):
        self._save()
        pixmap, caption = self.win._main._presentation_still
        self.assertEqual((pixmap.width(), caption), (48, "Fifth summer, July."))
        self.assertIn("“A picture.png”", self.win.viewer.said[-1])

    def test_it_says_what_it_is_of(self):
        """The moment the lists say. It had said "year 8", of the seventh."""
        for (year, month), words in {(20, 1): "Twentieth year, January",
                                     (0, 9): "Fully grown, September"}.items():
            self.win._year, self.win._month = _Bar(year), _Bar(month)
            self.win._maker.shown = (year, month)
            ask = self._save()
            self.assertEqual(ask.call_args.args[2], "Bungalow on a lane - "
                             + words[0].lower() + words[1:] + ".png")
            self.assertEqual(self.win._main._presentation_still[1], words + ".")

    def test_closing_the_box_saves_nothing(self):
        self._save("")
        self.assertEqual((self.win.viewer.asked, os.listdir(self.dir)), ([], []))

    def test_a_month_on_its_way_is_waited_for(self):
        """The list says another month than the picture shows yet."""
        self.win._month, self.win._page_busy = _Bar(9), True
        self._save()
        self._go_on()
        self.assertEqual(self.win.viewer.asked, [])
        self.win._maker.shown, self.win._page_busy = (5, 9), False
        self._go_on(1)
        self.assertEqual(len(self.win.viewer.asked), 1)
        self.assertEqual(self.win._main._presentation_still[1],
                         "Fifth summer, September.")

    def test_a_page_that_has_not_loaded_is_waited_for_so_long(self):
        self.win.viewer._loaded, self.win.viewer.url = False, ""
        with mock.patch.object(self.flow, "LOOKS", 3):
            self._save()
            self._go_on(2)
            self.assertEqual(self.win.viewer.asked, [])
            self._go_on(9)
        self.assertEqual(len(self.win.viewer.asked), 1, "it gives up waiting")
        self.assertIn("could not be drawn", self.win.viewer.said[-1])
        self.assertEqual(self.win._main._presentation_still, (None, ""))

    def test_a_window_that_is_closed_is_not_waited_for(self):
        self.win._page_busy = True
        self._save()
        self.win.isVisible = lambda: False
        self._go_on()
        self.assertEqual((self.waits, self.win.viewer.asked), ([], []))

    def test_a_folder_that_takes_no_file_is_said(self):
        self._save(os.path.join(self.dir, "not there", "a.png"))
        self.assertIn("“a.png” could not be written there",
                      self.win.viewer.said[-1])

    def test_share_opens_it_and_leaves_the_view_to_the_person(self):
        with mock.patch("src.scene3d_doors_flow.enter") as enter:
            self.flow.find_a_view(self.win)
        enter.assert_called_once_with(self.win, "look")
        self.assertEqual(self.win.viewer.said, [self.flow.FIND])
        self.assertEqual(self.win.viewer.asked, [])


if __name__ == "__main__":
    unittest.main()
