"""
tests/test_asking_again.py — when the elevation fetch asks again (V3.90).

Until V3.90 ``terrain`` asked every failed Open-Meteo request four times with
0.5, 1 and 2 s pauses, whatever the failure, and went on to the next batch.
With no network that is 3.5 s of waiting per elevation lookup for nothing: an
offline Plan My Yard waited through it, and the test suite, whose network guard
fails every request at once, spent 560 s of a 25-minute run asleep in it.

Now ``http_utils.get_json`` says why a request came back empty, and only a busy
or slow server, or an answer cut short, is asked again. No connection is
answered at once and ends the grid; a connection that took seconds to fail is
not tried again for a minute.
"""

import os
import sys
import tempfile
import types
import unittest
import urllib.error
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import http_utils
import src.terrain as t

# About 110 m by 65 m at Edmonton: at 5 m, 322 points, four batches.
BBOX = {"south": 53.5, "north": 53.501, "west": -113.5, "east": -113.499}


class _Clock:
    """A stand-in for ``terrain.time``: a clock that moves only when told,
    and a record of every pause asked for."""

    def __init__(self):
        self.now = 1000.0
        self.slept: list[float] = []

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.slept.append(seconds)
        self.now += seconds


class _Answers:
    """A stand-in for ``terrain._ask``, answering from a list (the last
    answer repeats) and counting the requests."""

    def __init__(self, *answers, clock=None, takes_s=0.0):
        self.answers = list(answers)
        self.calls: list[str] = []
        self.clock = clock
        self.takes_s = takes_s

    def __call__(self, url, timeout=None):
        self.calls.append(url)
        if self.clock is not None:
            self.clock.now += self.takes_s
        answer = self.answers[min(len(self.calls), len(self.answers)) - 1]
        return answer(url) if callable(answer) else answer


def _elevations(url):
    """Open-Meteo's answer for every point the request names."""
    n = len(url.split("latitude=")[1].split("&")[0].split(","))
    return {"elevation": [650.0] * n}, None


class _Case(unittest.TestCase):
    def setUp(self):
        t._offline_until = 0.0
        self.clock = _Clock()
        patcher = mock.patch.object(t, "time", types.SimpleNamespace(
            monotonic=self.clock.monotonic, sleep=self.clock.sleep))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(setattr, t, "_offline_until", 0.0)

    def ask(self, answers, **kw):
        with mock.patch.object(t, "_ask", answers):
            return t._ask_open_meteo("https://api.open-meteo.com/v1/x", **kw)


class AskingAgain(_Case):

    def test_a_busy_or_slow_server_is_asked_again(self):
        answers = _Answers((None, http_utils.BUSY), (None, http_utils.SLOW),
                           ({"ok": 1}, None))
        self.assertEqual(self.ask(answers), ({"ok": 1}, None))
        self.assertEqual(len(answers.calls), 3)
        self.assertEqual(self.clock.slept, [0.5, 1.0])

    def test_it_gives_up_after_the_attempts(self):
        answers = _Answers((None, http_utils.GARBLED))
        self.assertEqual(self.ask(answers, attempts=2),
                         (None, http_utils.GARBLED))
        self.assertEqual(len(answers.calls), 2)
        self.assertEqual(self.clock.slept, [0.5])

    def test_no_connection_is_answered_at_once(self):
        answers = _Answers((None, http_utils.UNREACHABLE))
        self.assertEqual(self.ask(answers), (None, http_utils.UNREACHABLE))
        self.assertEqual(len(answers.calls), 1)
        self.assertEqual(self.clock.slept, [])

    def test_a_refusal_is_not_asked_again(self):
        answers = _Answers((None, http_utils.REFUSED))
        self.assertEqual(self.ask(answers), (None, http_utils.REFUSED))
        self.assertEqual(len(answers.calls), 1)
        self.assertEqual(self.clock.slept, [])

    def test_a_dead_connection_is_not_tried_again_for_a_minute(self):
        answers = _Answers((None, http_utils.UNREACHABLE),
                           clock=self.clock, takes_s=5.0)
        self.ask(answers)
        self.ask(answers)
        self.assertEqual(len(answers.calls), 1, "asked again within the minute")
        self.clock.now += 61.0
        self.ask(answers)
        self.assertEqual(len(answers.calls), 2, "not asked after the minute")

    def test_a_quick_failure_is_not_remembered(self):
        answers = _Answers((None, http_utils.UNREACHABLE))
        self.ask(answers)
        self.ask(answers)
        self.assertEqual(len(answers.calls), 2)


class TheGrid(_Case):
    """``fetch_openmeteo_grid`` over four batches, its caches set aside."""

    def setUp(self):
        super().setUp()
        folder = tempfile.mkdtemp()
        cache = mock.patch.object(t, "_cache_root", lambda: folder)
        cache.start()
        self.addCleanup(cache.stop)
        store = mock.patch("src.terrain_store.TerrainStore",
                           side_effect=RuntimeError("no store in a test"))
        store.start()
        self.addCleanup(store.stop)

    def grid(self, answers):
        with mock.patch.object(t, "_ask", answers):
            return t.fetch_openmeteo_grid(BBOX, 5.0)

    def test_no_connection_ends_the_grid_without_waiting(self):
        answers = _Answers((None, http_utils.UNREACHABLE))
        self.assertIsNone(self.grid(answers))
        self.assertEqual(len(answers.calls), 1)
        self.assertEqual(self.clock.slept, [])

    def test_a_busy_batch_does_not_end_the_grid(self):
        answers = _Answers(_elevations, (None, http_utils.BUSY),
                           (None, http_utils.BUSY), (None, http_utils.BUSY),
                           (None, http_utils.BUSY), _elevations)
        out = self.grid(answers)
        self.assertIsNotNone(out)
        self.assertEqual((out["n_batches"], out["failed_batches"]), (4, 1))
        self.assertEqual(len(answers.calls), 7)
        self.assertEqual(self.clock.slept,
                         [t._OPEN_METEO_INTERVAL, 0.5, 1.0, 2.0,
                          t._OPEN_METEO_INTERVAL, t._OPEN_METEO_INTERVAL])

    def test_a_connection_lost_part_way_counts_what_it_skipped(self):
        answers = _Answers(_elevations, _elevations,
                           (None, http_utils.UNREACHABLE))
        out = self.grid(answers)
        self.assertIsNotNone(out, "two batches of four are enough for a grid")
        self.assertEqual((out["n_batches"], out["failed_batches"]), (4, 2))
        self.assertEqual(len(answers.calls), 3)


class WhyItCameBackEmpty(unittest.TestCase):
    """``http_utils.get_json``'s words for each way a request fails."""

    def answer(self, outcome):
        def urlopen(*_a, **_kw):
            if isinstance(outcome, BaseException):
                raise outcome
            return mock.MagicMock(**{
                "__enter__.return_value.read.return_value": outcome})
        with mock.patch.object(http_utils.urllib.request, "urlopen", urlopen):
            return http_utils.get_json("https://example.invalid/x")

    def http(self, code):
        return urllib.error.HTTPError("https://example.invalid/x", code,
                                      "", {}, None)

    def test_each_failure_has_its_word(self):
        cases = (
            (self.http(429), http_utils.BUSY),
            (self.http(503), http_utils.BUSY),
            (self.http(404), http_utils.REFUSED),
            (urllib.error.URLError("Name or service not known"),
             http_utils.UNREACHABLE),
            (urllib.error.URLError(TimeoutError("timed out")),
             http_utils.UNREACHABLE),
            (TimeoutError("read timed out"), http_utils.SLOW),
            (ConnectionResetError("reset by peer"), http_utils.BUSY),
            (b"<html>not json</html>", http_utils.GARBLED),
        )
        for outcome, word in cases:
            with self.subTest(outcome=outcome):
                self.assertEqual(self.answer(outcome), (None, word))

    def test_an_answer_has_no_word(self):
        self.assertEqual(self.answer(b'{"elevation": [1.0]}'),
                         ({"elevation": [1.0]}, None))
        with mock.patch.object(http_utils, "get_json",
                               return_value=({"a": 1}, None)):
            self.assertEqual(http_utils.http_get_json("u"), {"a": 1})

    def test_the_suites_network_guard_reads_as_no_connection(self):
        # tests/__init__.py fails every request past the machine with a
        # URLError: the planner must not wait through it.
        if not getattr(http_utils.urllib.request.urlopen, "__name__", "") \
                == "guarded":
            self.skipTest("run without the suite's network guard (-t .)")
        self.assertEqual(
            http_utils.get_json("https://api.open-meteo.com/v1/elevation"),
            (None, http_utils.UNREACHABLE))


if __name__ == "__main__":
    unittest.main()
