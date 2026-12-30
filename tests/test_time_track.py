"""
tests/test_time_track.py — where the 3D preview's Year and Time of year sliders
spend their length (V4.11, F324 and F325).

``src/time_track.py`` is Qt-free and tested here alone; ``StepSlider``, the
slider that walks a track, under offscreen Qt; the 3D window's use of both at
the end.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import time_track as T  # noqa: E402

#: The worked example's kinds in flower, January to December (measured in
#: V4.11 by ``what_it_feeds.month_by_month``).
EXAMPLE = dict(zip(range(1, 13), (0, 0, 2, 2, 3, 6, 8, 10, 8, 1, 0, 0)))
WINTER = (11, 12, 1, 2, 3)


class TheYearTrack(unittest.TestCase):

    def test_planting_summer_left_fully_grown_right(self):
        self.assertEqual(T.YEAR_TRACK[0], 1)
        self.assertEqual(T.YEAR_TRACK[-1], 0)

    def test_the_first_five_summers_a_step_each_then_wider(self):
        self.assertEqual(T.YEAR_TRACK, (1, 2, 3, 4, 5, 7, 10, 15, 20, 0))
        # Half the track for the five summers in which the example grows.
        self.assertEqual(T.share(T.YEAR_TRACK, range(1, 6)), 0.5)

    def test_a_year_off_the_track_shows_at_the_nearest(self):
        at = lambda y: T.YEAR_TRACK[T.position_of(T.YEAR_TRACK, y)]  # noqa: E731
        self.assertEqual([at(y) for y in (6, 8, 12, 13, 25, 0)],
                         [5, 7, 10, 15, 20, 0])


class TheSeasonTrack(unittest.TestCase):

    def test_months_as_wide_as_what_flowers(self):
        track = T.month_track(EXAMPLE)
        widths = [track.count(m) for m in range(1, 13)]
        self.assertEqual(widths, [1, 1, 2, 2, 3, 4, 5, 6, 5, 1, 1, 1])
        self.assertEqual(sorted(set(track)), list(range(1, 13)))
        self.assertEqual(list(track), sorted(track), "January to December")

    def test_winter_is_a_sliver(self):
        """Equal months gave November to March 42% of the track."""
        self.assertAlmostEqual(T.share(T.month_track({}), WINTER), 5 / 12)
        self.assertLess(T.share(T.month_track(EXAMPLE), WINTER), 0.2)

    def test_nothing_in_flower_keeps_equal_months(self):
        self.assertEqual(T.month_track({}), tuple(range(1, 13)))
        self.assertEqual(T.month_track({m: 0 for m in range(1, 13)}),
                         tuple(range(1, 13)))

    def test_a_month_sits_in_the_middle_of_its_run(self):
        track = T.month_track(EXAMPLE)
        pos = T.position_of(track, 8)
        self.assertEqual(track[pos], 8)
        self.assertEqual(track[pos - 2], 8)
        self.assertEqual(track[pos + 2], 8)

    def test_no_plants_no_flowers(self):
        self.assertEqual(T.in_flower([]), {})


def _qt():
    try:
        from tests._support import qapp
        return qapp()
    except Exception:          # noqa: BLE001
        return None


#: Held for the module: a QApplication nobody holds is collected, and the
#: next widget aborts the process.
_APP = _qt()


@unittest.skipIf(_APP is None, "PyQt6 not installed")
class TheSlider(unittest.TestCase):

    def _slider(self, track, value):
        from src.step_slider import StepSlider
        s = StepSlider(track, value)
        self.addCleanup(s.deleteLater)
        return s

    def test_it_speaks_in_values(self):
        s = self._slider(T.YEAR_TRACK, 5)
        self.assertEqual(s.value(), 5)
        self.assertEqual(s.minimum(), 0)
        self.assertEqual(s.maximum(), len(T.YEAR_TRACK) - 1)
        s.setValue(0)
        self.assertEqual((s.value(), s.sliderPosition()), (0, s.maximum()))
        s.setValue(13)
        self.assertEqual(s.value(), 15)

    def test_one_signal_a_month_however_wide(self):
        s = self._slider(T.month_track(EXAMPLE), 1)
        seen = []
        s.stepped.connect(seen.append)
        for pos in range(s.minimum(), s.maximum() + 1):
            s.setSliderPosition(pos)
        self.assertEqual(seen, list(range(2, 13)))

    def test_the_keys_move_a_month_at_a_time(self):
        from PyQt6.QtCore import QEvent, Qt
        from PyQt6.QtGui import QKeyEvent
        s = self._slider(T.month_track(EXAMPLE), 7)

        def press(key):
            s.keyPressEvent(QKeyEvent(QEvent.Type.KeyPress, key,
                                      Qt.KeyboardModifier.NoModifier))
        press(Qt.Key.Key_Right)
        self.assertEqual(s.value(), 8)
        press(Qt.Key.Key_Left); press(Qt.Key.Key_Left)
        self.assertEqual(s.value(), 6)
        press(Qt.Key.Key_End)
        self.assertEqual(s.value(), 12)
        press(Qt.Key.Key_Right)
        self.assertEqual(s.value(), 12)

    def test_a_new_track_keeps_the_month_and_says_nothing(self):
        s = self._slider(T.month_track({}), 7)
        seen = []
        s.stepped.connect(seen.append)
        s.set_track(T.month_track(EXAMPLE))
        self.assertEqual((s.value(), seen), (7, []))

    def test_set_quietly_then_moved(self):
        """A window sets the moment with its signals blocked; the next real
        move must still be announced, and only a real one."""
        s = self._slider(T.YEAR_TRACK, 5)
        seen = []
        s.stepped.connect(seen.append)
        s.blockSignals(True); s.setValue(10); s.blockSignals(False)
        s.setValue(10)
        s.setValue(15)
        self.assertEqual(seen, [15])


@unittest.skipIf(_APP is None, "PyQt6 not installed")
class TheWindow(unittest.TestCase):

    def test_the_window_lays_its_months_by_its_design(self):
        from tests._support import temp_db
        temp_db()
        from src.db.plants import init_db
        init_db()
        try:
            from src.scene3d_window import Scene3DWindow  # noqa: F401
        except Exception as exc:          # noqa: BLE001
            self.skipTest(f"no 3D window here: {exc}")
        from src.step_slider import StepSlider

        class Win:
            pass
        win = Win()
        win._month = StepSlider(T.month_track({}), 7)
        win._month_ids = None

        class Marks:
            class month:
                @staticmethod
                def update():
                    pass
        win._marks = Marks()
        from src.scene3d_window import Scene3DWindow as W
        from src.onboarding import build_example_project
        from src.scene_contract import build_scene
        scene = build_scene(build_example_project()[0], year=5)
        from src.scene3d_make_flow import Made
        W._lay_month_track(win, Made(0, (5, 7), scene).kinds)
        widths = [win._month.track().count(m) for m in range(1, 13)]
        # The example as V5.13 planted it: June and its 22 kinds the widest,
        # and July as wide with 20 since V5.24 (F550).
        self.assertEqual(widths, [1, 1, 1, 1, 3, 6, 6, 5, 4, 1, 1, 1])
        self.assertEqual(win._month.value(), 7)


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()
