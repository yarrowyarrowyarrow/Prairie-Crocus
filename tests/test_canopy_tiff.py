"""
tests/test_canopy_tiff.py — the canopy-height map read in plain Python (V3.81,
F276).

Installed copies had never read the canopy-height map: the reader needed
rasterio, which the builds leave out. ``src/canopy_tiff.py`` reads the tiles
with ``struct`` and ``zlib``. These tests read files written two ways:

* by GDAL, through rasterio, laid out as Meta's tiles are (Web Mercator,
  whole-metre bytes, one strip a row, Deflate with the horizontal predictor),
  classic and BigTIFF: an encoder this module did not write, so agreement
  means the format is read, not a writer and reader agreeing with each other.
  Skipped where rasterio is missing; CI installs it.
* by a small writer below, so the reader is tested on every machine.

The real tiles were checked once by hand on 29 November 2026: the Edmonton
tile's window over the example lot read equal, pixel for pixel, to rasterio's
read of the same window, and a window across the tile's east edge stitched
from two tiles equal to rasterio's (the V3.81 plan).
"""

from __future__ import annotations

import http.server
import os
import struct
import tempfile
import threading
import unittest
import zlib

from src import canopy_tiff as ct

try:
    import numpy as np
    _HAVE_NUMPY = True
except ImportError:  # pragma: no cover
    _HAVE_NUMPY = False

try:
    import rasterio
    from rasterio.transform import Affine
    _HAVE_RASTERIO = True
except ImportError:
    _HAVE_RASTERIO = False

#: The real tiles' pixel, Web Mercator metres (zoom 17's).
PX = 1.1943285669559032
#: Tile 021211312 (Edmonton) and its east neighbour, read off Meta's index.
EDMONTON_QK = "021211312"
EDMONTON_BOX = (-113.90625, 53.33087298301705, -113.203125, 53.748710796898976)


def _pattern(rows: int, cols: int, seed: int = 0) -> list:
    """Heights in whole metres, with crowns and bare ground."""
    out = []
    for r in range(rows):
        row = []
        for c in range(cols):
            v = ((r * 7 + c * 13 + seed * 31) % 23)
            row.append(v if v > 4 else 0)
        out.append(row)
    return out


def write_strip_tiff(path: str, heights: list, origin: tuple, *,
                     predictor: int = 2, big: bool = False) -> None:
    """A Web Mercator uint8 GeoTIFF, one Deflate strip a row (Meta's layout),
    written without GDAL."""
    rows, cols = len(heights), len(heights[0])
    strips = []
    for row in heights:
        raw = bytearray(row)
        if predictor == 2:
            diff = bytearray(cols)
            prev = 0
            for i, v in enumerate(raw):
                diff[i] = (v - prev) & 255
                prev = v
            raw = diff
        strips.append(zlib.compress(bytes(raw)))
    e = "<"
    geokeys = (1, 1, 0, 3, 1024, 0, 1, 1, 1025, 0, 1, 1, 3072, 0, 1, 3857)
    # (tag, type, values)
    entries = [
        (256, 4, [cols]), (257, 4, [rows]), (258, 3, [8]), (259, 3, [8]),
        (262, 3, [1]), (273, 16 if big else 4, None), (277, 3, [1]),
        (278, 3, [1]), (279, 16 if big else 4, [len(s) for s in strips]),
        (317, 3, [predictor]), (339, 3, [1]),
        (33550, 12, [PX, PX, 0.0]),
        (33922, 12, [0.0, 0.0, 0.0, origin[0], origin[1], 0.0]),
        (34735, 3, list(geokeys)),
    ]
    fmt = {3: "H", 4: "I", 12: "d", 16: "Q"}
    size = {3: 2, 4: 4, 12: 8, 16: 8}
    head = 16 if big else 8
    entry_size, count_size, next_size, inline = ((20, 8, 8, 8) if big
                                                 else (12, 2, 4, 4))
    ifd_size = count_size + len(entries) * entry_size + next_size
    data_at = head + ifd_size
    extra = bytearray()
    blobs = {}
    # The strip offsets are known once the extra block's size is: lay the
    # strips after it.
    for tag, typ, vals in entries:
        n = len(vals) if vals is not None else rows
        if size[typ] * n > inline:
            blobs[tag] = data_at + len(extra)
            extra += b"\0" * (size[typ] * n)
    strip_at = data_at + len(extra)
    offsets = []
    pos = strip_at
    for s in strips:
        offsets.append(pos)
        pos += len(s)
    out = bytearray()
    if big:
        out += b"II" + struct.pack(e + "HHHQ", 43, 8, 0, head)
    else:
        out += b"II" + struct.pack(e + "HI", 42, head)
    out += struct.pack(e + ("Q" if big else "H"), len(entries))
    for tag, typ, vals in entries:
        if tag == 273:
            vals = offsets
        packed = struct.pack(e + fmt[typ] * len(vals), *vals)
        if tag in blobs:
            extra[blobs[tag] - data_at:blobs[tag] - data_at + len(packed)] = \
                packed
            value = struct.pack(e + ("Q" if big else "I"), blobs[tag])
        else:
            value = packed.ljust(inline, b"\0")
        out += struct.pack(e + ("HHQ" if big else "HHI"), tag, typ,
                           len(vals)) + value
    out += b"\0" * next_size
    out += extra
    for s in strips:
        out += s
    with open(path, "wb") as fh:
        fh.write(bytes(out))


class _Files:
    """Tiles by quadkey, served as byte ranges as S3 serves them."""

    def __init__(self):
        self.files = {}
        self.ranges = []

    def url(self, qk: str) -> str:
        return qk

    def get(self, url: str, start: int, end: int) -> bytes:
        if url not in self.files:
            raise ct.Unread(ct.NO_MAP, "403")
        self.ranges.append((start, end))
        with open(self.files[url], "rb") as fh:
            fh.seek(start)
            return fh.read(end - start + 1)


def _box_around(x: float, y: float, half_px: int) -> dict:
    """A lat/lng box ``half_px`` tile pixels either side of mercator x, y."""
    w, s = ct.lnglat(x - half_px * PX, y - half_px * PX)
    e, n = ct.lnglat(x + half_px * PX, y + half_px * PX)
    return {"west": w, "south": s, "east": e, "north": n}


class TestWhereATileIs(unittest.TestCase):
    def test_quadkey_matches_the_published_index(self):
        w, s, e, n = EDMONTON_BOX
        for lat, lng in ((53.4875, -113.5426), (s + 0.001, w + 0.001),
                         (n - 0.001, e - 0.001)):
            self.assertEqual(ct.quadkey(lat, lng), EDMONTON_QK)
        self.assertNotEqual(ct.quadkey(53.5, e + 0.001), EDMONTON_QK)

    def test_a_yard_in_one_tile_asks_one(self):
        self.assertEqual(ct.quadkeys_for({"south": 53.487, "north": 53.488,
                                          "west": -113.543,
                                          "east": -113.542}),
                         [EDMONTON_QK])

    def test_a_yard_on_a_seam_asks_both(self):
        qks = ct.quadkeys_for({"south": 53.5, "north": 53.501,
                               "west": -113.2035, "east": -113.2027})
        self.assertEqual(len(qks), 2)
        self.assertIn(EDMONTON_QK, qks)

    def test_mercator_round_trip(self):
        x, y = ct.mercator(-113.5, 53.5)
        lng, lat = ct.lnglat(x, y)
        self.assertAlmostEqual(lng, -113.5, places=9)
        self.assertAlmostEqual(lat, 53.5, places=9)

    def test_the_url_is_meta_s(self):
        self.assertTrue(ct.tile_url("021").endswith("/chm/021.tif"))
        self.assertIn("dataforgood-fb-data", ct.tile_url("021"))


@unittest.skipUnless(_HAVE_NUMPY, "numpy not installed")
class TestReadingAWindow(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.files = _Files()
        # A tile whose top-left corner is on the real zoom-17 pixel grid
        # inside the Edmonton tile.
        x, y = ct.mercator(-113.5426, 53.4875)
        self.origin = (x - 100 * PX, y + 80 * PX)
        self.centre = (x, y)

    def _place(self, path, qk=None):
        qk = qk or ct.quadkey(53.4875, -113.5426)
        self.files.files[qk] = path

    def _read(self, half_px=20):
        return ct.read_canopy(_box_around(*self.centre, half_px),
                              _get=self.files.get, _url=self.files.url)

    def _expect(self, heights, gt):
        col = round((gt[0] - self.origin[0]) / PX)
        row = round((self.origin[1] - gt[3]) / PX)
        return col, row

    def _check(self, heights, arr, gt):
        col, row = self._expect(heights, gt)
        want = np.array([r[col:col + arr.shape[1]]
                         for r in heights[row:row + arr.shape[0]]],
                        dtype="float64")
        self.assertTrue(np.array_equal(arr, want))

    def test_classic_tiff_with_the_predictor(self):
        heights = _pattern(160, 200)
        path = os.path.join(self.dir, "a.tif")
        write_strip_tiff(path, heights, self.origin)
        self._place(path)
        arr, gt, to_ll = self._read()
        self.assertEqual(arr.shape, (40, 40))
        self._check(heights, arr, gt)
        # The window, not the file: four ranged reads, a few kilobytes.
        self.assertLessEqual(len(self.files.ranges), 6)

    def test_bigtiff_without_the_predictor(self):
        heights = _pattern(160, 200, seed=3)
        path = os.path.join(self.dir, "b.tif")
        write_strip_tiff(path, heights, self.origin, predictor=1, big=True)
        self._place(path)
        arr, gt, _ = self._read()
        self._check(heights, arr, gt)

    def test_the_corner_maps_back_to_the_place(self):
        heights = _pattern(160, 200)
        path = os.path.join(self.dir, "c.tif")
        write_strip_tiff(path, heights, self.origin)
        self._place(path)
        arr, gt, to_ll = self._read()
        lng, lat = to_ll(gt[0] + gt[1] * arr.shape[1] / 2,
                         gt[3] + gt[5] * arr.shape[0] / 2)
        self.assertAlmostEqual(lat, 53.4875, delta=2e-5)
        self.assertAlmostEqual(lng, -113.5426, delta=3e-5)

    def test_a_window_off_the_tile_is_partly_unknown(self):
        heights = _pattern(160, 200)
        path = os.path.join(self.dir, "d.tif")
        # This tile ends 10 px east of the centre: the rest is NaN.
        write_strip_tiff(path, [r[:110] for r in heights], self.origin)
        self._place(path)
        arr, _, _ = self._read()
        self.assertTrue(np.isnan(arr[:, -5]).all())
        self.assertFalse(np.isnan(arr[:, 0]).any())


@unittest.skipUnless(_HAVE_NUMPY, "numpy not installed")
class TestTheReasons(unittest.TestCase):
    BOX = {"south": 53.487, "north": 53.4875, "west": -113.543,
           "east": -113.5425}

    def test_offline(self):
        def get(url, a, b):
            raise ct.Unread(ct.UNREACHABLE, "no route")
        with self.assertRaises(ct.Unread) as cm:
            ct.read_canopy(self.BOX, _get=get)
        self.assertEqual(cm.exception.reason, ct.UNREACHABLE)

    def test_no_tile_here(self):
        def get(url, a, b):
            raise ct.Unread(ct.NO_MAP, "403")
        with self.assertRaises(ct.Unread) as cm:
            ct.read_canopy(self.BOX, _get=get)
        self.assertEqual(cm.exception.reason, ct.NO_MAP)

    def test_not_a_tiff(self):
        with self.assertRaises(ct.Unread) as cm:
            ct.read_canopy(self.BOX, _get=lambda u, a, b: b"<html>" * 2000)
        self.assertEqual(cm.exception.reason, ct.UNREADABLE)

    def test_too_big_for_a_yard(self):
        d = tempfile.mkdtemp()
        path = os.path.join(d, "t.tif")
        x, y = ct.mercator(-113.5426, 53.4875)
        write_strip_tiff(path, _pattern(10, 10), (x, y))
        files = _Files()
        files.files[ct.quadkey(53.4875, -113.5426)] = path
        with self.assertRaises(ct.Unread) as cm:
            ct.read_canopy({"south": 53.45, "north": 53.52, "west": -113.6,
                            "east": -113.48}, _get=files.get, _url=files.url)
        self.assertEqual(cm.exception.reason, ct.TOO_BIG)

    def test_each_reason_has_words(self):
        for reason in (ct.UNREACHABLE, ct.NO_MAP, ct.UNREADABLE, ct.TOO_BIG):
            words = ct.reason_words(reason)
            self.assertIn("canopy-height map", words)
        self.assertNotIn("rasterio", " ".join(
            ct.reason_words(r) for r in (ct.UNREACHABLE, ct.NO_MAP)))


@unittest.skipUnless(_HAVE_NUMPY and _HAVE_RASTERIO, "rasterio not installed")
class TestAgainstGdal(unittest.TestCase):
    """Files GDAL wrote, laid out as Meta's are, read equal to rasterio."""

    def _gdal(self, path, heights, origin, **opts):
        arr = np.array(heights, dtype="uint8")
        with rasterio.open(
                path, "w", driver="GTiff", width=arr.shape[1],
                height=arr.shape[0], count=1, dtype="uint8",
                crs="EPSG:3857",
                transform=Affine(PX, 0, origin[0], 0, -PX, origin[1]),
                compress="deflate", predictor=2, blockysize=1, tiled=False,
                **opts) as ds:
            ds.write(arr, 1)

    def _both(self, origin, centre, half_px, files):
        arr, gt, _ = ct.read_canopy(_box_around(*centre, half_px),
                                    _get=files.get, _url=files.url)
        return arr, gt

    def test_classic_and_bigtiff(self):
        x, y = ct.mercator(-113.5426, 53.4875)
        origin = (x - 120 * PX, y + 90 * PX)
        for big in ("NO", "YES"):
            with self.subTest(bigtiff=big):
                d = tempfile.mkdtemp()
                path = os.path.join(d, "g.tif")
                heights = _pattern(180, 240, seed=5)
                self._gdal(path, heights, origin, BIGTIFF=big)
                files = _Files()
                files.files[ct.quadkey(53.4875, -113.5426)] = path
                arr, gt = self._both(origin, (x, y), 30, files)
                with rasterio.open(path) as ds:
                    col = round((gt[0] - ds.transform.c) / PX)
                    row = round((ds.transform.f - gt[3]) / PX)
                    from rasterio.windows import Window
                    ref = ds.read(1, window=Window(col, row, arr.shape[1],
                                                   arr.shape[0]))
                self.assertTrue(np.array_equal(arr, ref.astype("float64")))

    def test_a_window_across_a_seam_is_stitched(self):
        # Two tiles meeting at the Edmonton tile's real east edge.
        edge_x, _ = ct.mercator(EDMONTON_BOX[2], 53.5)
        _, y = ct.mercator(-113.2, 53.5)
        d = tempfile.mkdtemp()
        west_path = os.path.join(d, "w.tif")
        east_path = os.path.join(d, "e.tif")
        west = _pattern(120, 100, seed=1)
        east = _pattern(120, 100, seed=2)
        self._gdal(west_path, west, (edge_x - 100 * PX, y + 60 * PX))
        self._gdal(east_path, east, (edge_x, y + 60 * PX))
        files = _Files()
        box = _box_around(edge_x, y, 25)
        qks = ct.quadkeys_for(box)
        self.assertEqual(len(qks), 2)
        for qk in qks:
            files.files[qk] = (west_path if qk == EDMONTON_QK else east_path)
        arr, gt, _ = ct.read_canopy(box, _get=files.get, _url=files.url)
        self.assertFalse(np.isnan(arr).any())
        seam = round((edge_x - gt[0]) / PX)
        row = round((y + 60 * PX - gt[3]) / PX)
        self.assertTrue(np.array_equal(
            arr[:, :seam], np.array([r[100 - seam:] for r in
                                     west[row:row + arr.shape[0]]])))
        self.assertTrue(np.array_equal(
            arr[:, seam:], np.array([r[:arr.shape[1] - seam] for r in
                                     east[row:row + arr.shape[0]]])))


class TestAServerThatIgnoresRanges(unittest.TestCase):
    """A server that sends the whole file is read no further than asked."""

    def test_only_the_range_is_kept(self):
        body = bytes(range(256)) * 64

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass

        server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/t.tif"
            self.assertEqual(ct.http_range(url, 300, 309), body[300:310])
        finally:
            server.shutdown()
            server.server_close()

    def test_a_missing_file_is_no_map(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(403)
                self.end_headers()

            def log_message(self, *a):
                pass

        server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with self.assertRaises(ct.Unread) as cm:
                ct.http_range(f"http://127.0.0.1:{server.server_port}/x",
                              0, 10)
            self.assertEqual(cm.exception.reason, ct.NO_MAP)
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()


class TestTheScanSaysWhichSource(unittest.TestCase):
    """The scan said "couldn't reach the canopy-height map" whatever had
    happened (V3.81); now it says why it read the photo instead."""

    class _Main:
        def __init__(self):
            self._project = {"features": []}

            class _Site:
                @staticmethod
                def satellite_offset():
                    return (0.0, 0.0)
            self.site_panel = _Site()

    def _words(self, reason, res):
        from src import tree_detect_flow
        return tree_detect_flow.import_tree_result(
            self._Main(), {"mode": "rgb", "res": res, "chm_unread": reason},
            boundary=None, margin=30.0, area_note="")["message"]

    def test_offline_and_no_map_differ(self):
        empty = {"trees": [], "m_per_px": 0.3}
        offline = self._words(ct.UNREACHABLE, empty)
        nomap = self._words(ct.NO_MAP, empty)
        self.assertIn("Couldn't reach", offline)
        self.assertIn("no data for this place", nomap)
        self.assertNotIn("Couldn't reach", nomap)
        for words in (offline, nomap):
            self.assertIn("satellite photo", words)
            self.assertNotIn("rasterio", words)

    def test_nothing_at_all(self):
        words = self._words(ct.UNREACHABLE, None)
        self.assertIn("Nothing was imported", words)
        self.assertIn("Already here", words)
