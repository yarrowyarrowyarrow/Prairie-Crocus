"""
tests/test_contour_download.py — the City's contours as one download: whole, or
what was there before (V5.13, F505).

A connection lost half-way ended as a finished download, and a yard in the part
that had not come was told there are no contours there. And a second download took
the first one's away as it began, so one that was cancelled left nothing.
"""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import src.terrain_store as ts  # noqa: E402

try:
    from src import terrain_downloader as td
    _QT = True
except ImportError:
    _QT = False


def _page(first, n):
    """``n`` lines of the City's, each a hundred metres north of the last."""
    return {"features": [
        {"properties": {"elev": 650 + (first + i) * 0.5},
         "geometry": {"type": "LineString", "coordinates": [
             [-113.50, 53.50 + (first + i) * 1e-5],
             [-113.499, 53.50 + (first + i) * 1e-5]]}}
        for i in range(n)]}


@unittest.skipUnless(_QT, "PyQt6 not installed in this env")
class TheDownload(unittest.TestCase):

    def setUp(self):
        tmp = tempfile.mkdtemp(prefix="contour_download_")
        for patch in (
                mock.patch.object(ts, "_db_path", return_value=os.path.join(
                    tmp, "terrain.db")),
                mock.patch.object(td, "_edm_detect_fields",
                                  return_value=("elev", "geom")),
                mock.patch.object(td, "_ASK_AGAIN_S", (0, 0, 0)),
                mock.patch("sys.stderr")):
            patch.start()
            self.addCleanup(patch.stop)
        self.store = ts.TerrainStore()

    def _run(self, answers, cancel_at=None):
        """The worker with these pages for answers (``None`` is one that did
        not come, the last goes on for ever): what it said at its end."""
        worker, said, asked = td.EdmontonDownloadWorker(), [], []
        worker.finished.connect(lambda n: said.append(("finished", n)))
        worker.error.connect(lambda why: said.append(("error", why)))
        self.status = []
        worker.progress.connect(lambda n, page, words: self.status.append(words))

        def answer(url, timeout=None):
            if "order" not in url:                 # the same page, asked plainly
                return None
            asked.append(url)
            if len(asked) == cancel_at:
                worker.cancel()
            return answers[min(len(asked), len(answers)) - 1]

        with mock.patch.object(td, "_http_get_json", side_effect=answer):
            worker.run()
        self.assertLessEqual(len(said), 1, said)
        return said[0] if said else None

    def _lines(self):
        return len(self.store.get_edmonton_contours(
            {"south": 53.4, "north": 53.6, "west": -113.6, "east": -113.4}))

    def _unfinished(self):
        with ts._connect() as conn:
            return conn.execute(
                "SELECT COUNT(*) FROM edmonton_staging").fetchone()[0]

    def test_one_that_reaches_its_end_is_whole(self):
        said = self._run([_page(0, 1000), _page(1000, 200)])
        self.assertEqual(said, ("finished", 1200))
        self.assertTrue(self.store.has_edmonton_data())
        self.assertEqual(self._lines(), 1200)

    def test_one_that_breaks_off_is_not_the_city(self):
        what, why = self._run([_page(0, 1000), _page(1000, 1000), None])
        self.assertEqual(what, "error")
        self.assertIn("lost after 2,000 lines", why)
        self.assertFalse(self.store.has_edmonton_data())
        self.assertEqual(self._unfinished(), 0)

    def test_a_city_that_does_not_answer(self):
        """In a person's words: it was twenty lines of field names."""
        nothing = (False, None, None, "no route", b"")
        with mock.patch.object(td, "_diag_fetch", return_value=nothing), \
                mock.patch.object(td, "_find_local_seed", return_value=None):
            self.assertEqual(self._run([None]), ("error", td._NO_ANSWER))
            self.assertEqual(len(self.status), 1, self.status)
            with mock.patch.object(td, "_edm_detect_fields",
                                   return_value=(None, None)):
                self.assertEqual(self._run([None]), ("error", td._NO_ANSWER))
            self.assertEqual(self.status,
                             ["Asking the City for its contour lines…"])

    def test_an_answer_that_is_lost_is_asked_for_again(self):
        said = self._run([_page(0, 1000), None, None, _page(1000, 1000), None,
                          _page(2000, 10)])
        self.assertEqual(said, ("finished", 2010))
        self.assertEqual(self._lines(), 2010)

    def test_a_second_one_that_does_not_end_leaves_the_first(self):
        self._run([_page(0, 300)])
        for how, answers, cancel_at in (
                ("broken off", [_page(0, 1000), None], None),
                ("cancelled", [_page(0, 1000)], 3)):
            with self.subTest(how):
                self._run(answers, cancel_at)
                self.assertTrue(self.store.has_edmonton_data())
                self.assertEqual(self.store.get_edmonton_feature_count(), 300)
                self.assertEqual(self._lines(), 300)
                self.assertEqual(self._unfinished(), 0)
        self._run([_page(0, 500)])                         # and one that does
        self.assertEqual(self._lines(), 500)


if __name__ == "__main__":
    unittest.main()
