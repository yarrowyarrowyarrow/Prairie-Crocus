"""
tests/test_scene3d_marks.py — the 3D preview's sliders say where you are
(V3.99, F315).

The Year, Time of year and Time of day sliders (Advanced tools) were bare
grooves. ``src/scene3d_marks.py`` says what goes under each and over the handle;
``src/scene3d_slider_marks.py`` paints it. The day's marks are the scene's own
night rule, so the band ends where the picture goes dark.
"""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import scene3d_marks as marks           # noqa: E402
from src import scene3d_stops as stops           # noqa: E402
from tests._support import qapp                  # noqa: E402

EDMONTON = (53.52, -113.53)


class TheMarksAreTheNamedStops(unittest.TestCase):

    def test_the_year_marks_are_the_named_years(self):
        self.assertEqual({y for y, _t in marks.year_marks()},
                         {y for y, _w in stops.WHEN_STOPS})
        self.assertIn((0, "grown"), marks.year_marks())
        self.assertIn((5, "5"), marks.year_marks())

    def test_the_season_marks_are_the_season_list(self):
        self.assertEqual(sorted(marks.season_marks()),
                         sorted(stops.SEASON_STOPS))

    def test_the_opening_year_keeps_its_words_first(self):
        self.assertEqual(marks.year_marks()[0][0], stops.OPENING["year"])


class TheSunIsUpWhenTheSceneSaysSo(unittest.TestCase):

    def test_edmonton_in_july_and_in_december(self):
        rise, sett = marks.daylight(*EDMONTON, 7)
        self.assertTrue(3.5 < rise < 4.6 and 19.5 < sett < 20.6, (rise, sett))
        rise, sett = marks.daylight(*EDMONTON, 12)
        self.assertTrue(8.0 < rise < 8.8 and 15.2 < sett < 16.0, (rise, sett))

    def test_the_band_ends_where_the_picture_goes_dark(self):
        """One number, one source: the scene's own night rule on each side."""
        from src.scene_contract import _is_night
        for month in (1, 4, 7, 10):
            rise, sett = marks.daylight(*EDMONTON, month)
            for hour, dark in ((int(rise), True), (int(rise) + 1, False),
                               (int(sett), False), (int(sett) + 1, True)):
                when = datetime(2025, month, 21, hour % 24)
                self.assertEqual(_is_night(*EDMONTON, when), dark,
                                 (month, hour, rise, sett))

    def test_no_place_no_band(self):
        self.assertIsNone(marks.daylight(None, None, 7))
        self.assertEqual(marks.day_marks(None, None, 7), [(12.0, "noon")])

    def test_where_the_sun_does_not_set_or_rise(self):
        self.assertEqual(marks.daylight(80.0, 15.0, 6), (0.0, 24.0))
        self.assertEqual(marks.daylight(80.0, 15.0, 12), (12.0, 12.0))
        self.assertEqual(marks.day_marks(80.0, 15.0, 6), [(12.0, "noon")])
        self.assertIn("does not set", marks.describe("hour", 6, (0.0, 24.0)))

    def test_its_ends_are_said_to_the_quarter_hour(self):
        """P9: the sun model is an approximation; a minute would claim more."""
        self.assertEqual(marks.clock(4.08), "4:00")
        self.assertEqual(marks.clock(8.373), "8:15")
        self.assertEqual(marks.clock(15.58), "15:30")
        for _h, text in marks.day_marks(*EDMONTON, 12):
            if ":" in text:
                self.assertIn(text.split(":")[1], ("00", "15", "30", "45"))


class TheReadoutIsTheListsOwnWords(unittest.TestCase):

    def test_year(self):
        self.assertEqual(marks.readout("year", 5, 7), "Fifth summer")
        self.assertEqual(marks.readout("year", 5, 1), "Fifth year")
        self.assertEqual(marks.readout("year", 0), stops.FULLY_GROWN)

    def test_month(self):
        self.assertEqual(marks.readout("month", 7), "July · Summer")
        self.assertEqual(marks.readout("month", 8), "August")

    def test_hour_says_whether_the_sun_is_up(self):
        span = marks.daylight(*EDMONTON, 7)
        self.assertEqual(marks.readout("hour", 15, 7, span), "15:00 · Afternoon")
        self.assertEqual(marks.readout("hour", 14, 7, span), "14:00")
        self.assertEqual(marks.readout("hour", 21, 7, span), "21:00 · after sunset")
        self.assertEqual(marks.readout("hour", 3, 7, span), "3:00 · before sunrise")
        self.assertEqual(marks.readout("hour", 23, 7, span), "23:00 · Night")

    def test_a_screen_reader_hears_the_marks(self):
        self.assertIn("Fifth summer", marks.describe("year"))
        self.assertIn("Summer (July)", marks.describe("month"))
        span = marks.daylight(*EDMONTON, 7)
        self.assertEqual(marks.describe("hour", 7, span),
                         "The sun is up from 4:00 to 20:00 in July.")


class OnlyWhatFitsIsSaid(unittest.TestCase):

    def test_words_that_would_touch_are_dropped_in_order(self):
        # Three 30 px labels at 50, 60 and 120: the second runs into the first.
        self.assertEqual(marks.fit_labels([50, 60, 120], [30, 30, 30], 200),
                         [35.0, None, 105.0])

    def test_the_first_in_the_list_wins_whatever_its_place(self):
        self.assertEqual(marks.fit_labels([60, 50], [30, 30], 200), [45.0, None])

    def test_words_slide_inside_the_strip_at_its_ends(self):
        self.assertEqual(marks.fit_labels([2, 198], [30, 30], 200), [0.0, 170.0])

    def test_words_wider_than_the_strip_are_not_said(self):
        self.assertEqual(marks.fit_labels([50], [120], 100), [None])


def _qt_available():
    try:
        import PyQt6.QtWidgets  # noqa: F401
        import PyQt6.QtWebEngineWidgets  # noqa: F401
        return True
    except Exception:  # noqa: BLE001
        return False


@unittest.skipUnless(_qt_available(), "PyQt6/WebEngine not installed")
class TheWindowsSlidersCarryThem(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
        cls._app = qapp()

    def _window(self):
        from src.scene3d_window import Scene3DWindow

        class _Fake:
            pass
        m = _Fake()
        m._project = {"type": "FeatureCollection",
                      "properties": {"site_config": {}}, "features": []}
        win = Scene3DWindow(m)
        win.viewer.run_js = lambda js: None
        win.doors.fine_btn.setChecked(True)      # the ⚙ row (V4.03)
        win.resize(1148, 700)
        win.show()
        for _ in range(5):
            self._app.processEvents()
        self.addCleanup(win.deleteLater)
        self.addCleanup(win.close)
        return win

    def test_each_slider_has_its_strip_under_it(self):
        win = self._window()
        for slider, strip in ((win._year, win._marks.year),
                              (win._month, win._marks.month),
                              (win._hour, win._marks.hour)):
            self.assertTrue(strip.isVisible())
            self.assertGreaterEqual(slider.width(), 100)
            # The window's stylesheet may set it larger; never under 12 px.
            self.assertGreaterEqual(strip.fontInfo().pixelSize(), 12)
            g, s = slider.geometry(), strip.geometry()
            self.assertGreaterEqual(s.top(), g.bottom())
            # Year and Time of year walk a track of values since V4.11
            # (F324/F325): its first value is at the left, its last at the right.
            ends = ((slider.track()[0], slider.track()[-1])
                    if hasattr(slider, "track")
                    else (slider.minimum(), slider.maximum()))
            lo, hi = strip.x_of(ends[0]), strip.x_of(ends[1])
            self.assertTrue(0 <= lo < hi <= strip.width(), (lo, hi))

    def test_a_tick_sits_under_the_handle_at_its_value(self):
        from PyQt6.QtWidgets import QStyle, QStyleOptionSlider
        win = self._window()
        win._year.setValue(10)
        opt = QStyleOptionSlider()
        win._year.initStyleOption(opt)
        handle = win._year.style().subControlRect(
            QStyle.ComplexControl.CC_Slider, opt,
            QStyle.SubControl.SC_SliderHandle, win._year)
        self.assertAlmostEqual(win._marks.year.x_of(10), handle.center().x(),
                               delta=1.5)

    def test_the_day_band_follows_the_yard_and_the_month(self):
        win = self._window()
        win._marks.place({"lat": EDMONTON[0], "lng": EDMONTON[1]}, 7)
        july = win._marks.hour.band()
        win._marks.place({"lat": EDMONTON[0], "lng": EDMONTON[1]}, 12)
        december = win._marks.hour.band()
        self.assertLess(july[0], december[0])
        self.assertGreater(july[1], december[1])
        self.assertIn("in December", win._hour.accessibleDescription())

    def test_a_month_on_the_slider_moves_the_band(self):
        win = self._window()
        before = win._marks.hour.band()
        win._month.setValue(1 if win._month.value() != 1 else 7)
        self.assertNotEqual(before, win._marks.hour.band())

    def test_the_handle_says_the_moment_while_it_is_dragged(self):
        from PyQt6.QtWidgets import QToolTip
        win = self._window()
        win._year.setSliderDown(True)
        win._year.setValue(3)
        self._app.processEvents()
        self.assertEqual(QToolTip.text(), "Third summer")
        win._year.setSliderDown(False)


if __name__ == "__main__":
    unittest.main()
