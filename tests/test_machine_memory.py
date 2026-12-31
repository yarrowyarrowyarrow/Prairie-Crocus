"""How much memory the machine has (V4.88, F397; ``src/machine_memory.py``): by it
the 3D preview keeps what it has made, and the window its scenes."""

import ctypes
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import machine_memory as mm  # noqa: E402


class HowMuchThereIs(unittest.TestCase):

    def setUp(self):
        mm.gigabytes.cache_clear()
        self.addCleanup(mm.gigabytes.cache_clear)

    def test_this_machine_says(self):
        self.assertTrue(0.4 < mm.gigabytes() < 4096)

    def test_windows_fills_in_what_it_is_handed(self):
        """64 bytes, and it is told so first: with any other length Windows
        answers nothing."""
        self.assertEqual(ctypes.sizeof(mm._Status), 64)

        class Kernel:
            answer = 1

            def GlobalMemoryStatusEx(self, at):             # noqa: N802
                status = at._obj
                assert status.dwLength == 64
                status.ullTotalPhys, status.ullAvailPhys = 17_000_000_000, 3
                return self.answer
        kernel = Kernel()
        with mock.patch.object(sys, "platform", "win32"), \
                mock.patch.object(ctypes, "windll", mock.Mock(kernel32=kernel), create=True):
            self.assertAlmostEqual(mm.gigabytes(), 15.83, 2)
            mm.gigabytes.cache_clear()
            kernel.answer = 0
            self.assertIsNone(mm.gigabytes(), "it would not say")

    def test_one_that_does_not_say(self):
        with mock.patch.object(sys, "platform", "darwin"):
            for wrong in (ValueError, OSError, AttributeError):
                mm.gigabytes.cache_clear()
                with mock.patch.object(os, "sysconf", side_effect=wrong, create=True):
                    self.assertIsNone(mm.gigabytes())
                    self.assertFalse(mm.at_least(1))
            mm.gigabytes.cache_clear()
            with mock.patch.object(os, "sysconf", return_value=-1, create=True):
                self.assertIsNone(mm.gigabytes())

    def test_one_sold_as_sixteen_says_a_little_less(self):
        for has, sold in ((15.7, 16), (7.9, 8), (31.3, 32)):
            with mock.patch.object(mm, "gigabytes", return_value=has):
                self.assertTrue(mm.at_least(sold))
                self.assertFalse(mm.at_least(2 * sold))


if __name__ == "__main__":
    unittest.main()
