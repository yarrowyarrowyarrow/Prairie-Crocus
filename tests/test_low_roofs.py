"""
tests/test_low_roofs.py — the low parts of a house read off the survey's heights
(V5.36, F579; ``docs/plans/V5.36-a-garage-a-porch-and-a-front-door.md``).

``src/low_roofs.py`` finds the garage, the porch and the room one storey high in
the heights a scan has in its hand. A house is made up here as the survey sees
one (a roof of slopes, a little noise, a tree or two), so what is right is
known. What could go wrong, and is held here:

* a garage missed because the map's outline lies a metre off its own roof, or
  because the house is turned;
* a steep bungalow cut half way up, for want of any low part;
* a strip of lawn inside the outline, or a tree over the garage, read as a roof;
* a roof's slopes the wrong way round;
* a second scan that moves what the first one laid right.
"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None

from src import city_lidar as cl  # noqa: E402
from src import lidar_features as lf  # noqa: E402
from src import low_roofs  # noqa: E402
from src.projection import metres_per_deg  # noqa: E402
from tests.test_lidar_features import CELL, _survey  # noqa: E402

N = 100                                     # cells a side: 40 m

#: The roofs of a house in its own axes, metres: ``(box, eave, pitch, falls)``.
#: Two storeys 12 m square, hipped; a garage 6.2 x 6 m before one half of it,
#: gabled to the street; and what an entry's porch has beside that.
HOUSE = ((0, 0, 12, 12), 5.4, 0.35, "u0 u1 v0 v1")
GARAGE = ((0, -6, 6.2, 0.4), 2.8, 0.5, "u0 u1")
PORCH = ((6.2, -2.2, 11.4, 0.4), 2.6, 0.3, "v0")
OUTLINE = [(0, -6), (6.2, -6), (6.2, 0), (12, 0), (12, 12), (0, 12)]
WITH_PORCH = [(0, -6), (6.2, -6), (6.2, -2.2), (11.4, -2.2), (11.4, 0),
              (12, 0), (12, 12), (0, 12)]


class Surveyed:
    """Made-up roofs over a 40 m block as ``city_lidar.Heights``."""

    def __init__(self, *bodies, turn=0.0, trees=(), noise=0.03, smear=False,
                 seed=5, eaves=0.4):
        self.turn = math.radians(turn)
        rows, cols = np.mgrid[0:N, 0:N].astype(float)
        u, v = self._uv(cols * CELL - 20.0, 20.0 - rows * CELL)
        nd = np.zeros((N, N))
        e = eaves                                  # how far out they come
        for (u0, v0, u1, v1), eave, pitch, falls in bodies:
            off = {"u0": u - u0, "u1": u1 - u, "v0": v - v0, "v1": v1 - v}
            z = eave + pitch * np.min([off[s] for s in falls.split()], 0) \
                if falls else np.full(u.shape, float(eave))
            on = (u > u0 - e) & (u < u1 + e) & (v > v0 - e) & (v < v1 + e)
            nd = np.where(on, np.maximum(nd, z), nd)
        rng = np.random.default_rng(seed)
        if smear:              # a cell half over the eaves reads half as high
            wide = np.pad(nd, 1)
            nd = sum(wide[1 + i:1 + i + N, 1 + j:1 + j + N]
                     for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
        nd = np.where(nd > 0, nd + rng.normal(0, noise, nd.shape), nd)
        for tu, tv, high, radius in trees:
            d = np.hypot(u - tu, v - tv)
            crown = high * (1 - 0.4 * (d / radius) ** 2) \
                - rng.uniform(0, 2.5, nd.shape)
            nd = np.where(d <= radius, np.maximum(nd, crown), nd)
        survey = _survey()
        self.h = cl.Heights(
            nd=nd.astype(np.float32), top=nd.astype(np.float32),
            x0=survey.west, y_top=survey.south + 40.0, cell=CELL,
            survey=survey)
        (north, west), (south, east) = self.h.latlng(0, 0), self.h.latlng(
            N - 1, N - 1)
        self.h.bbox = {"south": south, "north": north, "west": west,
                       "east": east}

    def _uv(self, x, y):
        """The house's axes, its front wall 4 m south of the block's middle."""
        c, s = math.cos(self.turn), math.sin(self.turn)
        return x * c + y * s + 6.0, -x * s + y * c + 4.0

    def lnglat(self, u, v, east=0.0, north=0.0):
        c, s = math.cos(self.turn), math.sin(self.turn)
        a, b = u - 6.0, v - 4.0
        x, y = a * c - b * s + east, a * s + b * c + north
        lat, lng = self.h.latlng((20.0 - y) / CELL, (x + 20.0) / CELL)
        return [lng, lat]

    def ring(self, corners=OUTLINE, **off):
        got = [self.lnglat(u, v, **off) for u, v in corners]
        return got + got[:1]

    def read(self, corners=OUTLINE, **off):
        union, _masks, planar = lf.roofs(self.h.nd, CELL)
        return low_roofs.read(self.h, self.ring(corners, **off), union, planar)

    def metres(self, ring, **off):
        """A ring back in the house's axes (``off``: what it was laid by)."""
        lng0, lat0 = self.lnglat(0, 0, **off)
        m_lat, m_lng = metres_per_deg(lat0)
        c, s = math.cos(self.turn), math.sin(self.turn)
        out = []
        for lng, lat in ring:
            x, y = (lng - lng0) * m_lng, (lat - lat0) * m_lat
            out.append((x * c + y * s, -x * s + y * c))
        return out


def box_of(pts):
    return (min(p[0] for p in pts), min(p[1] for p in pts),
            max(p[0] for p in pts), max(p[1] for p in pts))


@unittest.skipIf(np is None, "numpy is missing")
class TheLowParts(unittest.TestCase):

    def near(self, got, want, by, what=""):
        for a, b in zip(got, want):
            self.assertAlmostEqual(a, b, delta=by, msg=(what, got, want))

    def one(self, parts, n=1):
        self.assertEqual(len(parts), n, parts)
        return parts[0]

    def falls(self, part, where, **off):
        """The sides a part's roof falls to, by the way they look."""
        pts = where.metres(part["ring"], **off)
        u0, v0, u1, v1 = box_of(pts)
        out = set()
        for i in part["falls"]:
            (a, b), (c, d) = pts[i], pts[(i + 1) % 4]
            mu, mv = (a + c) / 2, (b + d) / 2
            out.add(min((("u0", abs(mu - u0)), ("u1", abs(mu - u1)),
                         ("v0", abs(mv - v0)), ("v1", abs(mv - v1))),
                        key=lambda q: q[1])[0])
        return " ".join(sorted(out))

    def test_a_garage_at_the_front(self):
        where = Surveyed(HOUSE, GARAGE)
        parts, rest = where.read()
        got = self.one(parts)
        self.near(box_of(where.metres(got["ring"])), (0, -6, 6.2, 0), 0.5)
        self.assertAlmostEqual(got["eave_m"], 2.8, delta=0.25)
        self.assertAlmostEqual(got["height_m"], 2.8 + 0.5 * 3.1, delta=0.35)
        self.assertEqual(self.falls(got, where), "u0 u1")
        # And the house's own roof is read without it.
        self.assertEqual(rest["roof_form"], "hip")

    def test_whichever_way_it_stands_and_a_metre_off_its_outline(self):
        """The map's outlines are off by as much, each its own way."""
        for turn, off in ((0, {"east": 1.1, "north": -0.7}), (27, {}),
                          (63, {"east": -0.9, "north": 1.0})):
            with self.subTest(turn=turn, off=off):
                where = Surveyed(HOUSE, GARAGE, turn=turn)
                got = self.one(where.read(**off)[0])
                # It lies on the outline as the map has it, not where the roof is.
                self.near(box_of(where.metres(got["ring"], **off)),
                          (0, -6, 6.2, 0), 0.75)
                self.assertEqual(self.falls(got, where, **off), "u0 u1")
                self.assertAlmostEqual(got["eave_m"], 2.8, delta=0.3)

    def test_a_porch_beside_it(self):
        where = Surveyed(HOUSE, GARAGE, PORCH)
        parts, _rest = where.read(WITH_PORCH)
        self.one(parts, 2)
        porch = min(parts, key=lambda p: box_of(where.metres(p["ring"]))[3]
                    - box_of(where.metres(p["ring"]))[1])
        self.near(box_of(where.metres(porch["ring"])), (6.2, -2.2, 11.4, 0),
                  0.75)
        self.assertEqual(self.falls(porch, where), "v0")
        self.assertLess(porch["height_m"], 3.8)

    def test_a_steep_bungalow_is_not_cut_half_way_up(self):
        """Every height there is between its eaves and its ridge: no gap."""
        where = Surveyed(((0, 0, 11, 13), 2.6, 0.6, "u0 u1 v0 v1"))
        self.assertEqual(where.read([(0, 0), (11, 0), (11, 13), (0, 13)]),
                         ([], None))

    def test_a_strip_of_lawn_in_the_outline_is_no_roof(self):
        """An outline 3 m too long to the south: more than it is laid over by."""
        where = Surveyed(((0, 0, 12, 12), 5.4, 0.35, "u0 u1 v0 v1"))
        self.assertEqual(where.read([(0, -3), (12, -3), (12, 12), (0, 12)]),
                         ([], None))

    def test_a_tree_over_its_corner_hides_no_garage(self):
        where = Surveyed(HOUSE, GARAGE, trees=((0.2, -6.2, 8.5, 2.6),))
        got = self.one(where.read()[0])
        self.near(box_of(where.metres(got["ring"])), (0, -6, 6.2, 0), 1.0)
        self.assertAlmostEqual(got["eave_m"], 2.8, delta=0.5)

    def test_a_garage_by_itself_has_no_low_part(self):
        where = Surveyed(((0, 0, 6, 7), 2.7, 0.4, "u0 u1"))
        self.assertEqual(where.read([(0, 0), (6, 0), (6, 7), (0, 7)]),
                         ([], None))

    def test_what_is_no_outline_of_a_house_is_left_alone(self):
        where = Surveyed(HOUSE, GARAGE)
        self.assertEqual(where.read([(0, 0), (9, 2), (4, 11)]), ([], None))
        self.assertEqual(low_roofs.read(where.h, [], None, None), ([], None))


@unittest.skipIf(np is None, "numpy is missing")
class AScanKeepsThem(unittest.TestCase):

    def item(self, where, corners=OUTLINE, seen=None, **off):
        ring = where.ring(corners, **off)
        out = {"kind": "building", "height_m": 5.0, "footprint": ring,
               "source": "osm",
               "lat": sum(p[1] for p in ring[:-1]) / (len(ring) - 1),
               "lng": sum(p[0] for p in ring[:-1]) / (len(ring) - 1)}
        return out if seen is None else dict(out, seen=seen)

    def test_on_the_building_it_is_of(self):
        where = Surveyed(HOUSE, GARAGE)
        got = lf.measure(where.h, [self.item(where)])["buildings"][0]
        # As high as the top of its roof, as ever, and not as its garage's. (The
        # very tip of a roof that comes to a point is left out, as ever too.)
        self.assertAlmostEqual(got["height_m"], 5.4 + 0.35 * 6, delta=0.5)
        self.assertEqual(len(got["roof_parts"]), 1)
        self.assertEqual(got["roof_form"], "hip")
        self.assertLessEqual(set(lf.ROOF_KEYS) & set(got), set(lf.ROOF_KEYS))

    def test_a_house_with_none_says_so(self):
        """An empty list: it has been looked at, and is not looked at again."""
        where = Surveyed(((0, 0, 12, 12), 5.4, 0.35, "u0 u1 v0 v1"))
        got = lf.measure(where.h, [self.item(
            where, [(0, 0), (12, 0), (12, 12), (0, 12)])])["buildings"][0]
        self.assertEqual(got["roof_parts"], [])

    def test_a_low_roof_round_a_house_has_its_own_roof(self):
        """One the map leaves out is outlined by the smallest rectangle round
        it, and that takes in the corner of the house it goes round: the house's
        roof is no part of it, nor it of a house as low as itself."""
        where = Surveyed(HOUSE, ((-5, -5, 12, 0.4), 2.6, 0.2, "v0"),
                         ((-5, -5, 0.4, 12), 2.6, 0.2, "u0"))
        house, low = lf.measure(where.h, [self.item(
            where, [(0, 0), (12, 0), (12, 12), (0, 12)])])["buildings"]
        self.assertEqual((house["source"], low["source"]), ("osm", "lidar"))
        self.assertEqual(low["roof_parts"], [])
        self.assertAlmostEqual(low["height_m"], 3.6, delta=0.2)
        self.assertLess(low["roof_rise_m"], 1.1)

    def test_what_an_earlier_scan_laid_right_is_not_moved_again(self):
        """Until V5.36 a building whose roof nobody had seen was moved by every
        scan, and the map's copy of it put down once more."""
        where = Surveyed(HOUSE, GARAGE)
        unseen = [(-12, 2), (-7, 2), (-7, 8), (-12, 8)]      # no roof there
        new = [self.item(where, east=1.2), self.item(where, unseen, east=1.2)]
        first = lf.measure(where.h, new)
        east, north = first["moved_m"]
        self.assertLess(east, -0.5, "the map's outlines were not laid over")
        laid = [dict(b, seen=i == 0) for i, b in enumerate(first["buildings"])]
        again = lf.measure(where.h, new + laid)
        for was, now in zip(laid, again["buildings"][len(new):]):
            self.assertEqual(was["footprint"], now["footprint"])
        # One put down by hand as the map has it goes with the map's.
        mapped = lf.measure(where.h, new + [self.item(
            where, unseen, east=1.2, seen=False)])["buildings"][-1]
        m_lat, m_lng = metres_per_deg(mapped["lat"])
        self.assertAlmostEqual(
            (mapped["lng"] - new[1]["lng"]) * m_lng, east, delta=0.05)

    def test_a_design_scanned_again(self):
        """From before V5.36, its outlines laid by the scan of then: it has the
        garage now, nothing is put down twice or moved, and a height somebody
        typed since is theirs."""
        import copy

        from src import scan_sources
        where = Surveyed(HOUSE, GARAGE)
        unseen = [(-12, 2), (-7, 2), (-7, 8), (-12, 8)]
        found = {"buildings": [self.item(where, east=1.2),
                               self.item(where, unseen, east=1.2)],
                 "trees": [], "roads": [], "bridges": [], "from": "the test"}

        def scan(design):
            feats, outlines = scan_sources.unmeasured_outlines(
                design, where.h.bbox)
            got = scan_sources.gather(
                where.h.bbox, outlines=outlines, catalogue=[],
                read_map=lambda _box: copy.deepcopy(found),
                read_lidar=lambda _box, _survey, cache_dir=None: (where.h, ""),
                survey=where.h.survey, scan={"lidar": True})
            scan_sources.apply_to_project(
                design, got, bbox=where.h.bbox, outline_feats=feats)
            return [f for f in design["features"] if
                    f["properties"]["element_type"] == "canopy_footprint"]

        design = {"type": "FeatureCollection", "features": [],
                  "properties": {}}
        first = scan(design)
        self.assertEqual(len(first), 2)
        house = first[0]["properties"]
        self.assertEqual(len(house["roof_parts"]), 1)
        for f in first:
            f["properties"].pop("roof_parts", None)      # as V5.35 left it
        house["height_m"] = 9.9
        laid = copy.deepcopy([f["geometry"] for f in first])
        again = scan(design)
        self.assertEqual([f["geometry"] for f in again], laid)
        self.assertEqual(len(again[0]["properties"]["roof_parts"]), 1)
        self.assertEqual(again[0]["properties"]["height_m"], 9.9)
        # And a third time there is nothing left to read of it.
        self.assertEqual([f["properties"].get("height_measured")
                          for f in scan(design)], [True, None])
        self.assertEqual(
            len(scan_sources.unmeasured_outlines(design, where.h.bbox)[0]), 1)


if __name__ == "__main__":
    unittest.main()
