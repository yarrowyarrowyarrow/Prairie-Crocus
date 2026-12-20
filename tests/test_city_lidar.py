"""
tests/test_city_lidar.py — a city's LiDAR read a yard at a time (V3.95, F306).

``src/city_lidar.py`` fetches a tile's compressed bytes by ranged reads,
inflates them from the start and stops past the yard's southern row, keeps
what it fetched, and pools the two surveys' heights into 0.4 m cells. The
suite has no network, so a fake survey is built as Edmonton's 2025 one is laid
out (a little-endian TIFF: 8-byte header naming its directory straight after
the rows, uncompressed float32 rows from north to south, each file deflated
whole) but with tiles of 64 cells, and served by an injected ``stream``.

Every tile's surface is its ground plus a few "posts" at known cells of the
whole grid, so where a post lands in the heights says whether rows, columns,
tiles and the map shift are put together the right way round.
"""

import os
import shutil
import struct
import sys
import tempfile
import unittest
import warnings
import zlib

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None

from src import city_lidar as cl  # noqa: E402
from src.projection import tm_forward  # noqa: E402

PX = 64                      # cells a tile side
CELL = 0.2
SIZE = PX * CELL             # 12.8 m
NODATA = -32767.0
GRID = {"lon0": -114.0, "k0": 0.9999, "fe": 0.0, "fn": 0.0}
SHIFT = (-1.0, 1.25)
#: Posts of the whole grid: (column from the west, row from the south) → m.
POSTS = {(70, 70): 10.0,          # tile (1, 1)
         (130, 150): 6.0,         # tile (2, 2)
         (64, 127): 4.0}          # tile (1, 1)'s north-west cell


def _tiff(rows_north_first) -> bytes:
    body = rows_north_first.astype("<f4").tobytes()
    return b"II*\x00" + struct.pack("<I", 8 + len(body)) + body + b"\0" * 64


def _deflate(raw: bytes) -> bytes:
    z = zlib.compressobj(6, zlib.DEFLATED, -15)
    return z.compress(raw) + z.flush()


class Fake:
    """A 3 x 3 tile survey round (53.5, -113.5) and the server of its two
    zips. ``broken`` maps a tile to what is wrong with it."""

    def __init__(self, *, broken=None, missing=()):
        rng = np.random.default_rng(7)
        n = 3 * PX
        # Exact in float32: quarter metres, so a difference is exact too.
        # One height a pooled cell, so its highest return less its mean
        # ground is what stands on it (and the tiles still barely compress).
        self.ground = 600.0 + np.repeat(np.repeat(
            rng.integers(0, 4096, (n // 2, n // 2)) * 0.25, 2, 0), 2, 1)
        self.ground[2:4, 10:12] = NODATA       # one pooled cell unsurveyed
        self.surface = self.ground.copy()
        for (j, g), h in POSTS.items():
            self.surface[g, j] += h
        x, y = tm_forward(53.5, -113.5, **GRID)
        self.west, self.south = x - 1.5 * SIZE, y - 1.5 * SIZE
        blobs = {cl.SURFACE: bytearray(b"PK"), cl.GROUND: bytearray(b"PK")}
        tiles, self.csz = {}, {}
        for c in range(3):
            for r in range(3):
                if (c, r) in missing:
                    continue
                tiles[(c, r)] = {}
                for layer, whole in ((cl.SURFACE, self.surface),
                                     (cl.GROUND, self.ground)):
                    block = whole[r * PX:(r + 1) * PX,
                                  c * PX:(c + 1) * PX][::-1]
                    raw = _tiff(block)
                    if (broken or {}).get((c, r)) == "header":
                        raw = b"MM\x00*" + raw[4:]
                    comp = _deflate(raw)
                    if (broken or {}).get((c, r)) == "short":
                        comp = comp[:len(comp) // 3]
                    tiles[(c, r)][layer] = (len(blobs[layer]), len(comp))
                    self.csz[(c, r, layer)] = len(comp)
                    blobs[layer] += comp + b"PK\x03\x04"
        self.urls = {cl.SURFACE: "https://example.org/ff.zip",
                     cl.GROUND: "https://example.org/be.zip"}
        self.blobs = {self.urls[k]: bytes(v) for k, v in blobs.items()}
        self.survey = cl.Survey(
            name="the test survey", flown="June 2025", year=2025,
            urls=self.urls, tiles=tiles, sizes={}, grid=dict(GRID),
            to_map=SHIFT, west=self.west, south=self.south, size_m=SIZE,
            pixels=PX, layout={"header": 8, "row_bytes": PX * 4,
                               "dtype": "<f4", "nodata": NODATA})
        self.asked = []                      # (url, start, end)
        self.sent = 0

    def stream(self, url, start, end):
        self.asked.append((url, start, end))
        blob = self.blobs[url]
        for p in range(start, end + 1, 700):
            piece = blob[p:min(p + 700, end + 1)]
            self.sent += len(piece)
            yield piece

    def bbox(self, x0, y0, x1, y1):
        """The map's box round grid metres (from the survey's corner)."""
        lats, lngs = [], []
        for x in (x0, x1):
            for y in (y0, y1):
                lat, lng = self.survey.map_latlng(self.west + x,
                                                  self.south + y)
                lats.append(lat)
                lngs.append(lng)
        return {"south": min(lats), "north": max(lats), "west": min(lngs),
                "east": max(lngs)}

    def expected(self, heights, how):
        """What pooling the whole grid gives over the heights' window."""
        j0 = round((heights.x0 - self.west) / CELL - 1)
        g1 = round((heights.y_top - self.south) / CELL)
        rows, cols = heights.nd.shape
        s = self.surface.copy()
        g = self.ground.copy()
        s[s <= NODATA + 1] = np.nan
        g[g <= NODATA + 1] = np.nan
        out = np.full((rows, cols), np.nan)
        for i in range(rows):
            for k in range(cols):
                gs = slice(g1 - 2 * i - 1, g1 - 2 * i + 1)
                js = slice(j0 + 2 * k, j0 + 2 * k + 2)
                if gs.start < 0 or js.start < 0:
                    continue
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    out[i, k] = how(s[gs, js]) - np.nanmean(g[gs, js])
        return out


@unittest.skipIf(np is None, "numpy is missing")
class TheWindow(unittest.TestCase):

    def test_pairs_of_cells_from_an_even_one(self):
        fake = Fake()
        j0, j1, g0, g1 = cl.window_for(fake.survey,
                                       fake.bbox(13.1, 13.1, 14.3, 15.7))
        self.assertEqual((j0 % 2, j1 % 2, g0 % 2, g1 % 2), (0, 1, 0, 1))
        self.assertLessEqual(j0 * CELL, 13.1)
        self.assertGreaterEqual((j1 + 1) * CELL, 14.3)
        self.assertLessEqual(g0 * CELL, 13.1)
        self.assertGreaterEqual((g1 + 1) * CELL, 15.7)
        # The margin widens it by as much each way.
        w0, w1, h0, h1 = cl.window_for(fake.survey,
                                       fake.bbox(13.1, 13.1, 14.3, 15.7), 2.0)
        self.assertAlmostEqual((j0 - w0) * CELL, 2.0, delta=0.4)
        self.assertAlmostEqual((w1 - j1) * CELL, 2.0, delta=0.4)

    def test_the_grid_and_the_map_go_both_ways(self):
        s = Fake().survey
        lat, lng = s.map_latlng(s.west + 5.0, s.south + 7.0)
        x, y = s.grid_xy(lat, lng)
        self.assertAlmostEqual(x, s.west + 5.0, places=4)
        self.assertAlmostEqual(y, s.south + 7.0, places=4)
        # The shift moves a thing on the map, not on the grid.
        unshifted = cl.tm_inverse(s.west + 5.0, s.south + 7.0, **GRID)
        self.assertGreater(lat, unshifted[0])            # 1.25 m north
        self.assertLess(lng, unshifted[1])               # 1 m west


@unittest.skipIf(np is None, "numpy is missing")
class TheRead(unittest.TestCase):

    def test_heights_across_four_tiles_are_where_the_grid_has_them(self):
        fake = Fake()
        h = cl.read(fake.bbox(11.0, 11.0, 28.0, 32.0), fake.survey,
                    stream=fake.stream, margin_m=1.0)
        self.assertAlmostEqual(h.cell, 0.4)
        np.testing.assert_allclose(h.nd, fake.expected(h, np.nanmean),
                                   atol=1e-3)
        np.testing.assert_allclose(h.top, fake.expected(h, np.nanmax),
                                   atol=1e-3)
        # Each post is in the pooled cell over it: the mean a quarter of its
        # height, the highest return all of it.
        for (j, g), height in POSTS.items():
            x = fake.west + (j + 0.5) * CELL + SHIFT[0]
            y = fake.south + (g + 0.5) * CELL + SHIFT[1]
            lat, lng = cl.tm_inverse(x, y, **GRID)
            row, col = h.rowcol(lat, lng)
            r, c = int(round(row)), int(round(col))
            self.assertAlmostEqual(float(h.top[r, c]), height, places=3)
            self.assertAlmostEqual(float(h.nd[r, c]), height / 4, places=3)
            back = h.latlng(r, c)
            self.assertLess(abs(back[0] - lat) * 111320, 0.3)
        # Away from the posts, nothing stands.
        self.assertLess(float(np.nanmax(np.abs(h.nd[h.nd < 1.0]))), 1e-3)
        self.assertLess(float(np.nanmax(np.abs(h.top[h.top < 1.0]))), 1e-3)

    def test_the_bare_ground_comes_back_and_can_be_read_alone(self):
        """V4.38 (F342): the Slope page's maps are drawn from the ground, so
        ``read`` returns it, and with ``layers=(GROUND,)`` fetches nothing
        else (half the bytes) and measures nothing standing on it."""
        fake = Fake()
        yard = fake.bbox(11.0, 11.0, 28.0, 32.0)
        both = cl.read(yard, fake.survey, stream=fake.stream, margin_m=1.0)
        fake.asked.clear()
        alone = cl.read(yard, fake.survey, stream=fake.stream, margin_m=1.0,
                        layers=(cl.GROUND,))
        self.assertEqual({u for u, _s, _e in fake.asked},
                         {fake.urls[cl.GROUND]})
        self.assertIsNone(alone.nd)
        self.assertIsNone(alone.top)
        np.testing.assert_array_equal(alone.ground, both.ground)
        self.assertEqual((alone.x0, alone.y_top, alone.cell),
                         (both.x0, both.y_top, both.cell))
        # Each pooled cell is the mean of the ground's four under it.
        j0 = round((alone.x0 - fake.west) / CELL - 1)
        g1 = round((alone.y_top - fake.south) / CELL)
        g = fake.ground.copy()
        g[g <= NODATA + 1] = np.nan
        for i, k in ((3, 4), (20, 30), (40, 10)):
            want = np.nanmean(g[g1 - 2 * i - 1:g1 - 2 * i + 1,
                                j0 + 2 * k:j0 + 2 * k + 2])
            self.assertAlmostEqual(float(alone.ground[i, k]), float(want),
                                   places=3)

    def test_every_read_measures_from_the_ground(self):
        fake = Fake()
        with self.assertRaises(ValueError):
            cl.read(fake.bbox(11.0, 11.0, 28.0, 32.0), fake.survey,
                    stream=fake.stream, layers=(cl.SURFACE,))

    def test_an_unsurveyed_cell_is_nothing_not_nought(self):
        fake = Fake()
        h = cl.read(fake.bbox(0.4, 0.4, 6.0, 6.0), fake.survey,
                    stream=fake.stream, margin_m=0.0)
        self.assertTrue(np.isnan(fake.expected(h, np.nanmean)).any())
        np.testing.assert_array_equal(np.isnan(h.nd),
                                      np.isnan(fake.expected(h, np.nanmean)))

    def test_a_yard_in_a_tiles_north_is_read_without_its_south(self):
        fake = Fake()
        # The top row of tiles, within its northern quarter.
        cl.read(fake.bbox(16.0, 35.0, 18.0, 37.5), fake.survey,
                stream=fake.stream, margin_m=0.0)
        whole = fake.csz[(1, 2, cl.SURFACE)] + fake.csz[(1, 2, cl.GROUND)]
        self.assertEqual({u for u, _s, _e in fake.asked}, set(fake.urls.values()))
        self.assertLess(fake.sent, 0.6 * whole)

    def test_what_was_fetched_is_kept_and_read_again_without_asking(self):
        fake = Fake()
        keep = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, keep, True)
        yard = fake.bbox(16.0, 35.0, 18.0, 37.5)
        first = cl.read(yard, fake.survey, stream=fake.stream,
                        cache_dir=keep, margin_m=0.0)
        self.assertTrue(os.listdir(keep))

        def no_network(*_a):
            raise AssertionError("asked the server for what was kept")
        again = cl.read(yard, fake.survey, stream=no_network, cache_dir=keep,
                        margin_m=0.0)
        np.testing.assert_array_equal(first.nd, again.nd)
        # Further south in the same tile: only the rest is asked for.
        fake.asked.clear()
        cl.read(fake.bbox(16.0, 26.0, 18.0, 28.0), fake.survey,
                stream=fake.stream, cache_dir=keep, margin_m=0.0)
        data = fake.survey.tiles[(1, 2)][cl.SURFACE][0]
        starts = [s for u, s, _e in fake.asked
                  if u == fake.urls[cl.SURFACE]]
        self.assertEqual(len(starts), 1)
        self.assertGreater(starts[0], data)


@unittest.skipIf(np is None, "numpy is missing")
class TheReasons(unittest.TestCase):

    def test_outside_the_survey(self):
        fake = Fake()
        far = fake.bbox(500.0, 500.0, 510.0, 510.0)
        self.assertEqual(cl.read_why(far, fake.survey, stream=fake.stream),
                         (None, cl.NOT_COVERED))
        # Mostly off the survey's edge.
        edge = fake.bbox(-30.0, 1.0, 2.0, 3.0)
        self.assertEqual(cl.read_why(edge, fake.survey, stream=fake.stream,
                                     margin_m=0.0), (None, cl.NOT_COVERED))
        # A tile the index does not have.
        holed = Fake(missing={(1, 1)})
        self.assertEqual(cl.read_why(holed.bbox(14.0, 14.0, 24.0, 24.0),
                                     holed.survey, stream=holed.stream,
                                     margin_m=0.0), (None, cl.NOT_COVERED))

    def test_too_big_is_refused_before_anything_is_asked(self):
        fake = Fake()
        got = cl.read_why(fake.bbox(0.0, 0.0, 600.0, 600.0), fake.survey,
                          stream=fake.stream)
        self.assertEqual(got, (None, cl.TOO_BIG))
        self.assertEqual(fake.asked, [])

    def test_offline(self):
        fake = Fake()

        def offline(*_a):
            raise cl.Unread(cl.UNREACHABLE, "no route")
            yield b""                                    # noqa: unreachable
        with self.assertLogs(cl.log, "INFO"):
            self.assertEqual(cl.read_why(fake.bbox(14.0, 14.0, 16.0, 16.0),
                                         fake.survey, stream=offline),
                             (None, cl.UNREACHABLE))

    def test_a_tile_laid_out_otherwise_is_refused_and_forgotten(self):
        fake = Fake(broken={(1, 1): "header"})
        keep = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, keep, True)
        with self.assertLogs(cl.log, "INFO"):
            got = cl.read_why(fake.bbox(14.0, 14.0, 16.0, 16.0), fake.survey,
                              stream=fake.stream, cache_dir=keep,
                              margin_m=0.0)
        self.assertEqual(got, (None, cl.UNREADABLE))
        # What was kept of it is not read again next time.
        self.assertEqual([n for n in os.listdir(keep) if n.endswith(".z")],
                         [])

    def test_a_tile_that_ends_early(self):
        fake = Fake(broken={(1, 1): "short"})
        with self.assertLogs(cl.log, "INFO"):
            self.assertEqual(cl.read_why(fake.bbox(14.0, 14.0, 16.0, 13.0),
                                         fake.survey, stream=fake.stream,
                                         margin_m=0.0),
                             (None, cl.UNREADABLE))

    def test_a_server_that_ignores_the_range_is_not_read(self):
        class Whole:
            status = 200
            closed = False

            def read(self, _n):
                raise AssertionError("read the whole zip")

            def close(self):
                Whole.closed = True
        orig = cl.urllib.request.urlopen
        cl.urllib.request.urlopen = lambda req, timeout: Whole()
        self.addCleanup(setattr, cl.urllib.request, "urlopen", orig)
        with self.assertRaises(cl.Unread) as caught:
            list(cl.http_stream("https://example.org/ff.zip", 0, 10))
        self.assertEqual(caught.exception.reason, cl.UNREADABLE)
        self.assertTrue(Whole.closed)

    def test_the_words(self):
        s = Fake().survey
        self.assertIn("the test survey does not cover",
                      cl.reason_words(cl.NOT_COVERED, s))
        self.assertIn("outline the yard", cl.reason_words(cl.TOO_BIG))


class ThePack(unittest.TestCase):
    """Edmonton's survey, as its pack and index describe it."""

    @unittest.skipIf(np is None, "numpy is missing")
    def test_edmonton_reads_its_index(self):
        s = cl.survey_for(53.5461, -113.4938)
        self.assertIsNotNone(s)
        self.assertEqual((s.pixels, s.size_m, s.year), (2560, 512.0, 2025))
        self.assertAlmostEqual(s.cell, 0.2)
        self.assertGreater(len(s.tiles), 3000)
        # Every tile has both layers, and its bytes inside its zip.
        for key, layers in s.tiles.items():
            for layer in (cl.SURFACE, cl.GROUND):
                data, csz = layers[layer]
                self.assertGreater(csz, 0)
                self.assertLessEqual(data + csz, s.sizes[layer])
        # The point is on a tile the index has.
        x, y = s.grid_xy(53.5461, -113.4938)
        key = (int((x - s.west) // s.size_m), int((y - s.south) // s.size_m))
        self.assertIn(key, s.tiles)

    def test_outside_any_pack_there_is_no_survey(self):
        self.assertIsNone(cl.survey_for(49.28, -123.12))


if __name__ == "__main__":
    unittest.main()
