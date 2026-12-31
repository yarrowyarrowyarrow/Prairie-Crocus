"""
tests/test_hand_models_drawn_too.py — the other half of the plants made by hand,
drawn by the real viewer as ``tests/test_hand_models_drawn.py`` draws the first.

Two modules because a module has twenty minutes on GitHub's machine and each
plant made takes four and a half seconds of them: 215 took 973 s (V4.96). When
either half nears a thousand, make it three: ``SHARE`` is the only thing to change.
"""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tests import test_hand_models_drawn as drawn  # noqa: E402  (its classes by name here would be run again)
from tests._support import slow  # noqa: E402
from tests.test_hand_models import _models  # noqa: E402


@slow("draws every other plant made twice in headless Chromium")
class TheRealViewerDrawsTheRest(drawn.TheRealViewer):

    SHARE = (1, 2)
    #: The pond with duckweed on it is the first half's.
    PONDSIDE = {}
    test_a_duckweed_is_seen_on_a_yards_pond = None


class NoneIsLeftOut(unittest.TestCase):

    def test_the_two_halves_are_every_plant_made(self):
        first, rest = drawn.TheRealViewer.ours(), TheRealViewerDrawsTheRest.ours()
        self.assertEqual(sorted(first + rest), sorted(_models()))
        self.assertLessEqual(abs(len(first) - len(rest)), 1)


if __name__ == "__main__":
    unittest.main()
