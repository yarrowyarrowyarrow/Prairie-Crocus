"""
tests/test_city_ground.py — the Slope page's maps from a city's own bare
ground (V4.38, F342).

``src/city_ground.py`` reads a survey's bare ground (``city_lidar``), lays it
on the map's grid and draws the slope in the page's colours over a hillshade,
contours at the page's interval and the water as dots sized by the ground
draining through each point, cyan where it stands. The suite has no network:
a survey is built as Edmonton's is laid out (``tests/test_city_lidar.py``'s
TIFF and deflate), with a bare ground of a chosen shape (a plane, a bowl), and
served by an injected ``stream``.
"""

import math
import os
import struct
import sys
import unittest
import zlib
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None

from src import city_lidar as cl  # noqa: E402
from src import terrain  # noqa: E402
from src.geometry import join_lines  # noqa: E402
from src.projection import tm_forward  # noqa: E402

if np is not None:
    from src import city_ground as cg  # noqa: E402
    from tests.test_city_lidar import GRID, NODATA, SHIFT, _deflate, _tiff

PX = 128                     # cells a tile side
CELL = 0.2
SIZE = PX * CELL             # 25.6 m, two tiles a side: 51.2 m


def pixels(png: bytes):
    """An ``(h, w, 4)`` array of a PNG as ``terrain.encode_png_rgba`` writes
    it (8-bit RGBA, one IDAT, no filter), read without Pillow, which CI does
    not install."""
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", png[16:24])
    at = png.index(b"IDAT")
    (n,) = struct.unpack(">I", png[at - 4:at])
    rows = np.frombuffer(zlib.decompress(png[at + 4:at + 4 + n]),
                         dtype=np.uint8).reshape(h, 1 + 4 * w)
    assert not rows[:, 0].any(), "a row with a filter"
    return rows[:, 1:].reshape(h, w, 4)


class FakeGround:
    """A 2 x 2 tile survey round (53.5, -113.5) whose bare ground is
    ``height(x, y)``, metres east and north of the survey's corner, and the
    server of its zips. ``hole``: a box of those metres with no ground."""

    def __init__(self, height, *, hole=None):
        n = 2 * PX
        centres = (np.arange(n) + 0.5) * CELL
        xx, yy = np.meshgrid(centres, centres)        # rows from the south
        self.ground = height(xx, yy).astype(np.float64)
        if hole is not None:
            x0, y0, x1, y1 = hole
            self.ground[(xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1)] = \
                NODATA
        self.height = height
        cx, cy = tm_forward(53.5, -113.5, **GRID)
        self.west, self.south = cx - SIZE, cy - SIZE
        blobs = {cl.SURFACE: bytearray(b"PK"), cl.GROUND: bytearray(b"PK")}
        tiles = {}
        for c in range(2):
            for r in range(2):
                tiles[(c, r)] = {}
                block = self.ground[r * PX:(r + 1) * PX,
                                    c * PX:(c + 1) * PX][::-1]
                for layer in (cl.SURFACE, cl.GROUND):
                    comp = _deflate(_tiff(block))
                    tiles[(c, r)][layer] = (len(blobs[layer]), len(comp))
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
        self.asked = []

    def stream(self, url, start, end):
        self.asked.append(url)
        blob = self.blobs[url]
        for p in range(start, end + 1, 4096):
            yield blob[p:min(p + 4096, end + 1)]

    def bbox(self, x0, y0, x1, y1):
        """The map's box round metres from the survey's corner."""
        lats, lngs = [], []
        for x in (x0, x1):
            for y in (y0, y1):
                lat, lng = self.survey.map_latlng(self.west + x,
                                                  self.south + y)
                lats.append(lat)
                lngs.append(lng)
        return {"south": min(lats), "north": max(lats), "west": min(lngs),
                "east": max(lngs)}

    def at(self, lat, lng):
        """The ground's own height under a point of the map."""
        x, y = self.survey.grid_xy(lat, lng)
        return float(self.height(x - self.west, y - self.south))

    def read(self, bbox):
        return cl.read(bbox, self.survey, stream=self.stream,
                       margin_m=cg.MARGIN_M, layers=(cl.GROUND,))

    def generate(self, bbox, **options):
        return cg.generate(bbox, options, survey=self.survey,
                           stream=self.stream)


def plane(xx, yy):
    """Rising 5% to the east and 2% to the north."""
    return 600.0 + 0.05 * xx + 0.02 * yy


def bowl(xx, yy):
    """A plane falling to the west, with a hollow 0.6 m deep at (30, 26)."""
    d2 = (xx - 30.0) ** 2 + (yy - 26.0) ** 2
    return 600.0 + 0.03 * xx - 0.6 * np.exp(-d2 / (2 * 3.0 ** 2))


def cone(xx, yy):
    return 600.0 + 0.1 * np.hypot(xx - 25.6, yy - 25.6)


@unittest.skipIf(np is None, "numpy is missing")
class TheGroundOnTheMapsGrid(unittest.TestCase):

    def test_a_plane_is_where_the_map_puts_it(self):
        fake = FakeGround(plane)
        bbox = fake.bbox(12.0, 12.0, 38.0, 36.0)
        heights = fake.read(bbox)
        for centred in (True, False):
            z = cg.ground_on(heights, bbox, 0.4, 0.0, centred=centred)
            rows, cols = z.shape
            self.assertEqual((rows, cols), cg.lattice(bbox, 0.4,
                                                      centred=centred))
            for r, c in ((0, 0), (rows // 2, cols // 3), (rows - 1, cols - 1)):
                if centred:
                    t, u = (r + 0.5) / rows, (c + 0.5) / cols
                else:
                    t, u = r / (rows - 1), c / (cols - 1)
                lat = bbox["north"] - t * (bbox["north"] - bbox["south"])
                lng = bbox["west"] + u * (bbox["east"] - bbox["west"])
                self.assertAlmostEqual(float(z[r, c]), fake.at(lat, lng),
                                       delta=0.002)

    def test_the_terrains_grid_is_its_elevation_grid(self):
        fake = FakeGround(plane)
        bbox = fake.bbox(12.0, 12.0, 38.0, 36.0)
        z = cg.ground_on(fake.read(bbox), bbox, 0.8, 0.0)
        cols, rows = terrain.grid_dims(bbox, 0.8)
        self.assertEqual(z.shape, (rows, cols))

    def test_smoothing_leaves_a_plane_as_it_is(self):
        fake = FakeGround(plane)
        bbox = fake.bbox(12.0, 12.0, 38.0, 36.0)
        heights = fake.read(bbox)
        raw = cg.ground_on(heights, bbox, 0.4, 0.0, centred=True)
        for sigma in (cg.LIGHT_SMOOTH_M, cg.SLOPE_SMOOTH_M,
                      cg.CONTOUR_SMOOTH_M):
            got = cg.ground_on(heights, bbox, 0.4, sigma, centred=True)
            np.testing.assert_allclose(got, raw, atol=1e-3)

    def test_a_hole_is_filled_only_from_ground_near_it(self):
        z = np.full((9, 9), 5.0)
        z[4, 4] = np.nan
        self.assertAlmostEqual(float(cg.smooth(z, 1.0)[4, 4]), 5.0)
        far = np.full((40, 40), np.nan)
        far[0, 0] = 1.0
        self.assertTrue(np.isnan(cg.smooth(far, 1.0)[39, 39]))


@unittest.skipIf(np is None, "numpy is missing")
class TheNumbers(unittest.TestCase):
    """The colours, the slope and the aspect are the page's own."""

    def _grid(self):
        rng = np.random.default_rng(3)
        z = 600.0 + rng.random((7, 9)) * 0.8
        z[1:4, 1:4] = 600.0                    # level ground: no aspect
        bbox = {"south": 53.5, "north": 53.5 + 6 * 0.4 / 111320.0,
                "west": -113.5, "east": -113.5 + 8 * 0.3 / 66000.0}
        return z, bbox

    def test_slope_and_aspect_are_terrains(self):
        z, bbox = self._grid()
        elev = {"grid": z.tolist(), "rows": 7, "cols": 9, "bbox": bbox}
        width_m, height_m = terrain.bbox_size_m(bbox)
        dx, dy = width_m / 8, height_m / 6
        np.testing.assert_allclose(cg.slope_pct(z, dx, dy),
                                   terrain.compute_slope_grid(elev),
                                   atol=1e-3)
        mine = cg.aspect_deg(z, dx, dy)
        theirs = np.array(terrain.compute_aspect_grid(elev))
        self.assertEqual(float(mine[2, 2]), -1.0)
        np.testing.assert_allclose(mine, theirs, atol=0.01)

    def test_the_bands_are_the_pages(self):
        slopes = np.array([[0.0, 1.99, 2.0, 4.99, 5.0, 9.99, 10.0],
                           [19.99, 20.0, 32.99, 33.0, 60.0, 400.0, 1e6]])
        got = cg.ramp_rgba(slopes)
        for (r, c), s in np.ndenumerate(slopes):
            self.assertEqual(tuple(int(v) for v in got[r, c]),
                             terrain._slope_to_rgba(float(s)), s)

    def test_level_ground_shows_each_bands_colour(self):
        slopes = np.array([[1.0, 3.0, 7.0, 15.0, 25.0, 50.0]])
        pic = cg.slope_picture(slopes, np.ones_like(slopes))
        self.assertTrue((pic[..., 3] == 255).all())
        for c, s in enumerate(slopes[0]):
            r, g, b, a = terrain._slope_to_rgba(float(s))
            al = a / 255.0
            want = [round(v * al + (1 - al) * cg.PAPER) for v in (r, g, b)]
            self.assertEqual([int(v) for v in pic[0, c, :3]], want, s)

    def test_the_light_comes_from_the_north_west_and_lifts_the_relief(self):
        def lit(east, north):
            yy, xx = np.mgrid[0:5, 0:5] * 0.4
            z = east * xx + north * (-yy)        # row 0 is the north
            return float(cg.light(z, 0.4, 0.4)[2, 2])
        self.assertAlmostEqual(lit(0.0, 0.0), 1.0)
        rise = 0.03 / math.sqrt(2)
        toward = lit(rise, -rise)        # falls to the north-west: faces it
        away = lit(-rise, rise)          # falls to the south-east
        self.assertGreater(toward, 1.0)
        self.assertLess(away, 1.0)
        # Four times as steep in the light: 3% darkens by over a tenth, where
        # drawn as it is it would darken by three hundredths.
        self.assertGreater(1.0 - away, 0.1)
        with mock.patch.object(cg, "RELIEF", 1.0):
            self.assertLess(1.0 - lit(-rise, rise), 0.04)


@unittest.skipIf(np is None, "numpy is missing")
class TheContours(unittest.TestCase):

    BBOX = {"south": 53.5, "north": 53.5 + 47.2 / 111320.0,
            "west": -113.5, "east": -113.5 + 47.2 / 66216.0}

    def _cone(self, n=60):
        yy, xx = np.mgrid[0:n, 0:n] * 0.8
        return 600.0 + 0.1 * np.hypot(xx - 23.6, yy - 23.6)

    def test_a_cones_rings_are_each_one_whole_line(self):
        z = self._cone()
        for level in (600.5, 601.0, 601.5):
            lines = join_lines(cg._segments(z, level))
            self.assertEqual(len(lines), 1, level)
            self.assertEqual(lines[0][0], lines[0][-1])

    def test_every_point_lies_on_its_level(self):
        z = self._cone()
        for line in join_lines(cg._segments(z, 601.2)):
            for r, c in line:
                r0, c0 = min(int(r), 58), min(int(c), 58)
                tr, tc = r - r0, c - c0
                v = ((z[r0, c0] * (1 - tc) + z[r0, c0 + 1] * tc) * (1 - tr)
                     + (z[r0 + 1, c0] * (1 - tc) + z[r0 + 1, c0 + 1] * tc)
                     * tr)
                self.assertAlmostEqual(float(v), 601.2, places=6)

    def test_pieces_join_whichever_way_they_run(self):
        z = self._cone()
        segs = cg._segments(z, 601.0)
        rng = np.random.default_rng(1)
        mixed = [s[::-1] if rng.random() < 0.5 else s for s in segs]
        order = rng.permutation(len(mixed))
        lines = join_lines([mixed[i] for i in order])
        self.assertEqual(len(lines), 1)
        self.assertEqual(len(lines[0]), len(segs) + 1)

    def test_the_lines_reach_the_map_whole_and_thinned(self):
        z = self._cone()
        levels, iv = cg.levels_for(z, 0.5)
        out = cg.contour_lines(z, levels, self.BBOX)
        self.assertEqual(iv, 0.5)
        self.assertTrue(out)
        for c in out:
            self.assertEqual(round(c["elevation_m"] / 0.5, 6) % 1, 0)
            for seg in c["segments"]:
                for lat, lng in seg:
                    self.assertTrue(self.BBOX["south"] - 1e-9 <= lat
                                    <= self.BBOX["north"] + 1e-9)
                    self.assertTrue(self.BBOX["west"] - 1e-9 <= lng
                                    <= self.BBOX["east"] + 1e-9)
        rings = [c for c in out if c["elevation_m"] < 602.0]
        for c in rings:
            self.assertEqual(len(c["segments"]), 1, c["elevation_m"])
            seg = c["segments"][0]
            self.assertEqual(seg[0], seg[-1])
            # A circle of 5 m radius and more, thinned to a tenth of a metre,
            # keeps only a few dozen points of its marching squares' hundreds.
            self.assertLess(len(seg), 80)

    def test_a_tussock_is_left_out(self):
        yy, xx = np.mgrid[0:60, 0:60] * 0.8
        z = 600.0 + 0.02 * xx + 0.3 * np.exp(
            -((xx - 20) ** 2 + (yy - 20) ** 2) / (2 * 0.35 ** 2))
        out = cg.contour_lines(z, [600.55], self.BBOX)
        segs = out[0]["segments"]
        self.assertEqual(len(segs), 1)              # the plane's line alone
        self.assertNotEqual(segs[0][0], segs[0][-1])

    def test_levels_are_terrains_until_there_are_too_many(self):
        z = self._cone()
        for iv in (0.25, 0.5, 1.0):
            self.assertEqual(cg.levels_for(z, iv),
                             (terrain._levels_for_grid(z.tolist(), iv), iv))
        tall = np.array([[0.0, 0.0], [0.0, 60.0]])
        levels, iv = cg.levels_for(tall, 0.25)
        self.assertEqual(iv, 0.5)
        self.assertLessEqual(len(levels), cg.MAX_LEVELS)
        self.assertEqual(terrain._levels_for_grid(tall.tolist(), 0.25), [])

    def test_thinning_keeps_the_ends_and_the_corners(self):
        pts = [(0, 0), (1, 0.01), (2, 0), (3, 0), (3, 1), (3, 2.02), (3, 3)]
        self.assertEqual(cg._thin(pts, 0.1), [0, 3, 6])


@unittest.skipIf(np is None, "numpy is missing")
class TheWater(unittest.TestCase):

    def test_water_stands_in_the_hollow_and_runs_to_it(self):
        fake = FakeGround(bowl)
        bbox = fake.bbox(8.0, 6.0, 44.0, 44.0)
        got = fake.generate(bbox, want_water=True, want_contours=False,
                            want_slope_overlay=False)
        self.assertTrue(got["ok"], got)
        self.assertGreater(got["stats"]["n_ponding"], 0)
        pic = pixels(got["water_png_bytes"])
        h, w = pic.shape[:2]
        lat, lng = fake.survey.map_latlng(fake.west + 30.0,
                                          fake.south + 26.0)
        y = int((bbox["north"] - lat) / (bbox["north"] - bbox["south"]) * h)
        x = int((lng - bbox["west"]) / (bbox["east"] - bbox["west"]) * w)
        self.assertEqual(tuple(pic[y, x]), cg.STANDING_RGBA)
        blue = (pic[..., :3] == cg.WATER_RGBA[:3]).all(axis=-1) & (
            pic[..., 3] > 0)
        self.assertTrue(blue.any())
        # Nothing drains through the high ground's eastern edge, so no water
        # is drawn there.
        self.assertEqual(int(pic[h // 2 - 20:h // 2 + 20, w - 8:, 3].max()),
                         0)

    def test_a_dot_grows_with_the_ground_draining_through_it(self):
        areas = cg.DRAINS_FROM_M2 * np.array([1.0, 2.5, 10.0, 100.0, 1e3,
                                              1e5])
        r = cg.dot_radius_m(areas, 0.8)
        self.assertTrue((np.diff(r) >= 0).all())
        self.assertAlmostEqual(float(r[0]), cg.DOT_START * 0.8)
        self.assertAlmostEqual(float(r[-1]), cg.DOT_LARGEST * 0.8)

    def _flat(self, accum, ponding=None, side_m=8.0):
        rows, cols = len(accum), len(accum[0])
        bbox = {"south": 53.5, "north": 53.5 + side_m / 111320.0,
                "west": -113.5, "east": -113.5 + side_m / 66216.0}
        on = {"rows": rows, "cols": cols, "bbox": bbox}
        flow = {"accum": accum,
                "ponding": ponding or [[False] * cols for _ in range(rows)]}
        return on, flow, bbox

    def test_less_than_the_starting_area_draws_nothing(self):
        least = cg.DRAINS_FROM_M2
        on, flow, bbox = self._flat([[0.0] * 5,
                                     [0.0, least - 0.1, 0.0, least, 0.0],
                                     [0.0] * 5])
        pic, px = cg.water_picture(on, flow, bbox)
        h, w = pic.shape[:2]
        sy, sx = h / 2, w / 4
        self.assertEqual(int(pic[int(sy), int(1 * sx), 3]), 0)
        self.assertGreater(int(pic[int(sy), int(3 * sx), 3]), 0)

    def test_a_big_box_is_drawn_coarser_never_bigger(self):
        on, flow, bbox = self._flat([[0.0, 100.0], [0.0, 0.0]], side_m=1000.0)
        pic, px = cg.water_picture(on, flow, bbox)
        self.assertLessEqual(max(pic.shape[:2]), cg.WATER_MAX_PIXELS)
        self.assertGreater(px, cg.WATER_PIXEL_M)
        on, flow, bbox = self._flat([[0.0, 100.0], [0.0, 0.0]], side_m=30.0)
        pic, px = cg.water_picture(on, flow, bbox)
        self.assertEqual(px, cg.WATER_PIXEL_M)

    def test_the_routing_grid_is_capped_as_every_routing_grid_is(self):
        from src import hydrology
        small = {"south": 53.5, "north": 53.5 + 30 / 111320.0,
                 "west": -113.5, "east": -113.5 + 30 / 66216.0}
        self.assertEqual(cg.routing_step(small, 0.4), 0.4)
        big = {"south": 53.5, "north": 53.5 + 400 / 111320.0,
               "west": -113.5, "east": -113.5 + 400 / 66216.0}
        step = cg.routing_step(big, 0.4)
        cols, rows = terrain.grid_dims(big, step)
        self.assertLessEqual(cols * rows, hydrology.ROUTE_MAX_CELLS)
        cols, rows = terrain.grid_dims(big, step / 2)
        self.assertGreater(cols * rows, hydrology.ROUTE_MAX_CELLS)


@unittest.skipIf(np is None, "numpy is missing")
class ThePage(unittest.TestCase):
    """``generate`` end to end, on the fake survey."""

    def test_every_layer_from_the_city_ground(self):
        fake = FakeGround(cone)
        bbox = fake.bbox(10.0, 10.0, 41.0, 41.0)
        got = fake.generate(bbox, interval_m=0.25, want_contours=True,
                            want_slope_overlay=True, want_water=True)
        self.assertTrue(got["ok"], got)
        self.assertEqual(set(fake.asked), {fake.urls[cl.GROUND]})
        self.assertEqual(got["source"],
                         "The test survey, bare ground flown June 2025")
        self.assertAlmostEqual(got["resolution_m"], 0.4)
        self.assertEqual(got["interval_m"], 0.25)
        self.assertEqual(got["bbox"], bbox)
        self.assertEqual(got["slope_bbox"], bbox)
        self.assertEqual(got["water_bbox"], bbox)
        self.assertEqual(got["water_arrows"], [])
        self.assertEqual(got["warnings"], [])
        for key in ("slope_png_bytes", "water_png_bytes"):
            self.assertTrue(got[key].startswith(b"\x89PNG\r\n\x1a\n"), key)
        w, h = __import__("struct").unpack(">II",
                                           got["slope_png_bytes"][16:24])
        self.assertEqual((h, w), cg.lattice(bbox, 0.4, centred=True))
        stats = got["stats"]
        # The cone is 10% everywhere, smoothed a little at its point.
        self.assertAlmostEqual(stats["mean_slope_pct"], 10.0, delta=0.5)
        self.assertLess(stats["max_slope_pct"], 10.5)
        self.assertFalse(stats["water_dem_coarse"])
        self.assertLess(stats["min_elev"], 600.3)
        self.assertTrue(got["contours"])
        for c in got["contours"]:
            self.assertEqual(round(c["elevation_m"] / 0.25, 6) % 1, 0)

    def test_only_what_was_asked_is_drawn(self):
        fake = FakeGround(plane)
        bbox = fake.bbox(12.0, 12.0, 38.0, 36.0)
        got = fake.generate(bbox, want_contours=False,
                            want_slope_overlay=False, want_water=False)
        self.assertTrue(got["ok"])
        self.assertIsNone(got["slope_png_bytes"])
        self.assertIsNone(got["slope_bbox"])
        self.assertIsNone(got["water_png_bytes"])
        self.assertEqual(got["contours"], [])
        self.assertNotIn("n_ponding", got["stats"])
        # The plane's slope and the way it faces are said all the same: down
        # to the west-south-west, 248°, just inside the west's bucket.
        self.assertAlmostEqual(got["stats"]["mean_slope_pct"],
                               math.hypot(5, 2), delta=0.05)
        facing = math.degrees(math.atan2(-0.05, -0.02)) % 360.0
        self.assertAlmostEqual(facing, 248.2, delta=0.05)
        self.assertEqual(got["stats"]["dominant_aspect"],
                         terrain.classify_aspect_8way(facing))
        self.assertEqual(got["stats"]["dominant_aspect"], "W")

    def test_where_it_cannot_say_why(self):
        fake = FakeGround(plane)
        # No city has flown the middle of the ocean.
        ocean = {"south": 0.0, "north": 0.0005, "west": -30.0,
                 "east": -29.9995}
        self.assertEqual(cg.generate(ocean, {}), {"ok": False,
                                                  "warnings": []})

        def offline(*_a):
            raise cl.Unread(cl.UNREACHABLE, "no network")
        got = cg.generate(fake.bbox(12.0, 12.0, 38.0, 36.0), {},
                          survey=fake.survey, stream=offline)
        self.assertEqual(got, {"ok": False, "warnings": [
            cl.reason_words(cl.UNREACHABLE, fake.survey)]})
        lat, lng = 53.5, -113.5
        far = {"south": lat - 0.003, "north": lat + 0.003,
               "west": lng - 0.005, "east": lng + 0.005}
        got = cg.generate(far, {}, survey=fake.survey, stream=fake.stream)
        self.assertFalse(got["ok"])
        self.assertIn(f"about {cg.widest_m(fake.survey):.0f} m",
                      got["warnings"][0])

    def test_a_hole_in_the_box_is_said_and_not_drawn_over(self):
        fake = FakeGround(plane, hole=(20.0, 20.0, 30.0, 30.0))
        got = fake.generate(fake.bbox(12.0, 12.0, 38.0, 36.0))
        self.assertEqual(got, {"ok": False, "warnings": [
            "the test survey does not cover all of this area"]})


@unittest.skipIf(np is None, "numpy is missing")
def dug(deep_m, side_m=11.0):
    """An even slope with a pit ``deep_m`` deep and ``side_m`` across dug in
    the middle of the survey."""
    def height(xx, yy):
        z = plane(xx, yy)
        half = side_m / 2.0
        return np.where((np.abs(xx - 25.6) < half)
                        & (np.abs(yy - 25.6) < half), z - deep_m, z)
    return height


class WhoeverAsksForFineHeights(unittest.TestCase):
    """F386 (V5.13): the downspouts, the plan and the 3D read the ground the
    Slope page draws, and not the older contours."""
    YARD = (13.0, 10.0, 38.0, 41.0)
    BOX = (7.0, 7.0, 44.0, 44.0)

    def _yard(self, fake):
        x0, y0, x1, y1 = self.YARD
        return [fake.survey.map_latlng(fake.west + x, fake.south + y)
                for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]

    def _ask(self, fake, step=None, lot=None):
        return cg.elevation_grid(fake.bbox(*self.BOX), step, lot=lot,
                                 survey=fake.survey, stream=fake.stream)

    def test_the_bare_ground_on_the_grid_asked_for(self):
        fake = FakeGround(plane)
        elev, why = self._ask(fake, 3.0, self._yard(fake))
        self.assertEqual(why, "")
        self.assertEqual(elev["resolution_m"], 3.0)
        self.assertIn("bare ground flown June 2025", elev["source"])
        from src import zoning
        for r, c in ((2, 2), (elev["rows"] // 2, 5), (elev["rows"] - 3, 9)):
            self.assertAlmostEqual(
                elev["grid"][r][c], fake.at(*zoning.cell_latlng(elev, r, c)),
                delta=0.02)

    def test_the_water_is_read_as_finely_as_the_page_routes_it(self):
        fake = FakeGround(plane)
        elev, _why = self._ask(fake)
        self.assertEqual(elev["resolution_m"], cg.routing_step(
            elev["bbox"], fake.read(elev["bbox"]).cell))

    def test_a_yard_flown_while_it_was_dug_up_is_not_its_ground(self):
        fake = FakeGround(dug(2.0))                  # a basement's hole
        lot = self._yard(fake)
        self.assertEqual(self._ask(fake, 3.0, lot), (None, cg.DUG))
        self.assertEqual(self._ask(fake, None, lot), (None, cg.DUG))
        # The pit next door is next door's.
        away = [(lat, lng + 0.0006) for lat, lng in lot]
        self.assertIsNotNone(self._ask(fake, 3.0, away)[0])
        self.assertIsNotNone(self._ask(fake, 3.0)[0])
        got = cg.generate(fake.bbox(*self.BOX), {"boundary": lot},
                          survey=fake.survey, stream=fake.stream)
        self.assertFalse(got["ok"])
        self.assertIn("while this yard was dug up", got["warnings"][0])
        self.assertIn("June 2025", got["warnings"][0])

    def test_a_hollow_a_yard_may_have_is_read(self):
        for height in (dug(0.4), dug(1.2, side_m=4.0)):
            fake = FakeGround(height)
            elev, why = self._ask(fake, 3.0, self._yard(fake))
            self.assertIsNotNone(elev, why)

    def test_the_contours_only_where_it_does_not_answer(self):
        from src import site_heights
        box = {"south": 53.517, "north": 53.518, "west": -113.476,
               "east": -113.474}
        lot = [(53.5172, -113.4757), (53.5178, -113.4757),
               (53.5178, -113.4743)]
        ground = {"grid": [[670.0, 670.1]] * 2, "rows": 2, "cols": 2,
                  "bbox": box, "source": "the survey", "resolution_m": 3.0}
        with mock.patch.object(cg, "elevation_grid",
                               return_value=(ground, "")) as asked, \
                mock.patch.object(terrain, "fetch_edmonton_contours") as old:
            self.assertEqual(site_heights.fine_grid(box, lot=lot),
                             (ground, "the survey", 3.0))
            asked.assert_called_with(box, terrain.CONTOUR_GRID_M, lot=lot)
            site_heights.fine_grid(box, lot=lot, for_water=True)
            asked.assert_called_with(box, None, lot=lot)
        old.assert_not_called()
        lines = [{"elevation_m": 670.0 + 0.5 * i, "coords": [
            [box["south"] + i * 0.00025, box["west"]],
            [box["south"] + i * 0.00025, box["east"]]]} for i in range(5)]
        with mock.patch.object(cg, "elevation_grid",
                               return_value=(None, cg.DUG)), \
                mock.patch.object(terrain, "fetch_edmonton_contours",
                                  return_value=lines):
            _elev, source, _res = site_heights.fine_grid(box, lot=lot)
        self.assertEqual(source, terrain.CONTOUR_GRID_SOURCE)


class TheSlopePage(unittest.TestCase):
    """``terrain.generate_terrain`` asks the city's ground first."""

    BBOX = {"south": 53.517, "north": 53.518, "west": -113.476,
            "east": -113.474}

    def test_the_city_ground_is_asked_first(self):
        drawn = {"ok": True, "from": "the city"}
        with mock.patch.object(cg, "generate", return_value=drawn) as asked:
            self.assertIs(terrain.generate_terrain(self.BBOX, {}), drawn)
        asked.assert_called_once()
        with mock.patch.object(cg, "generate") as asked, \
                mock.patch.object(terrain, "fetch_edmonton_contours",
                                  return_value=None), \
                mock.patch.object(terrain, "fetch_openmeteo_grid",
                                  return_value=None):
            terrain.generate_terrain(self.BBOX, {"force_source": "edmonton"})
        asked.assert_not_called()

    def test_why_it_was_not_used_is_said_with_what_was(self):
        grid = {"grid": [[600.0 + 0.1 * c for c in range(6)]
                         for _ in range(5)],
                "rows": 5, "cols": 6, "bbox": self.BBOX,
                "source": "Open-Meteo (Copernicus DEM 30 m)"}
        with mock.patch.object(cg, "generate", return_value={
                "ok": False, "warnings": ["the reason"]}), \
                mock.patch.object(terrain, "fetch_edmonton_contours",
                                  return_value=None), \
                mock.patch.object(terrain, "fetch_openmeteo_grid",
                                  return_value=grid):
            got = terrain.generate_terrain(self.BBOX, {"want_water": True})
        self.assertTrue(got["ok"])
        self.assertEqual(got["warnings"][0], "the reason")
        self.assertTrue(got["stats"]["water_dem_coarse"])

    def test_both_sources_route_the_water_one_way(self):
        from src import hydrology, runoff
        grid = {"grid": [[600.0 + 0.05 * c - 0.02 * r for c in range(12)]
                         for r in range(10)],
                "rows": 10, "cols": 12, "bbox": self.BBOX}
        on, flow = runoff.water_for(grid, [], None)
        self.assertIs(on, grid)
        self.assertEqual(flow["accum"],
                         hydrology.flow_accumulation(grid)["accum"])
        house = {"type": "Feature", "properties": {
            "element_type": "canopy_footprint", "kind": "building",
            "shape_type": "Building footprint", "building_height_m": 6.0},
            "geometry": {"type": "Polygon", "coordinates": [[
                [-113.4755, 53.5174], [-113.4750, 53.5174],
                [-113.4750, 53.5176], [-113.4755, 53.5176],
                [-113.4755, 53.5174]]]}}
        self.assertTrue(runoff.stands_on([house]))
        on, flow = runoff.water_for(grid, [house], None)
        g = runoff.ground([house], None, grid)
        self.assertEqual(flow["accum"], g.flow["accum"])
        self.assertEqual(on["rows"], g.elev["rows"])
        # The house's own cells gather nothing: the water goes round it.
        self.assertIn(0.0, [v for row in flow["accum"] for v in row])


class TheWaterOnTheMap(unittest.TestCase):

    def test_the_city_grounds_dots_say_how_opaque_they_are(self):
        from src import water_flow

        class Map:
            def draw_water_overlay(self, payload):
                self.payload = payload

        class Main:
            map_widget = Map()
            _project = {"features": []}
        bbox = {"south": 1.0, "north": 2.0, "west": 3.0, "east": 4.0}
        main = Main()
        self.assertTrue(water_flow.render_water_overlay(main, {
            "water_png_bytes": b"png", "water_bbox": bbox,
            "water_opacity": 0.85}))
        self.assertEqual(main.map_widget.payload["opacity"], 0.85)
        water_flow.render_water_overlay(main, {"water_png_bytes": b"png",
                                               "water_bbox": bbox})
        self.assertEqual(main.map_widget.payload["opacity"], 0.65)


if __name__ == "__main__":
    unittest.main()
