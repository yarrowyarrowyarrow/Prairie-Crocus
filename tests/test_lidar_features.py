"""
tests/test_lidar_features.py — buildings and trees measured from LiDAR heights
(V3.95, F306).

``src/lidar_features.py`` reads, off height above the ground, each building's
height, the roofs no map has an outline for and each tree's crown. The suite
draws a 40 m block at 0.4 m the way a survey sees it: a roof is planar in the
surface's mean, a crown is rough in the mean and a dome in the highest
returns. On it:

* a gabled house 8 x 10 m, 6.5 m at its ridge, whose mapped outline is 2 m
  east of it (as OpenStreetMap's were off in a neighbourhood);
* a flat garage 3 m tall no map has;
* two trees whose crowns touch, 9 and 7 m tall;
* a wire 8 m up, one cell wide;
* a tree in the margin, outside the yard read for.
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
from src.projection import tm_forward  # noqa: E402

CELL = 0.4
N = 100                      # cells a side: 40 m
GRID = {"lon0": -114.0, "k0": 0.9999, "fe": 0.0, "fn": 0.0}
HOUSE = (20, 40, 20, 45)     # rows, cols (inclusive): 8.4 x 10.4 m
GARAGE = (60, 71, 8, 19)
TREES = ((72, 62, 9.0, 3.2), (72, 78, 7.0, 3.0))    # row, col, height, radius
MARGIN_TREE = (8, 92, 8.0, 2.4)
WIRE_ROW = 92


def _survey():
    x, y = tm_forward(53.5, -113.5, **GRID)
    return cl.Survey(name="test", flown="", year=2025, urls={}, tiles={},
                     sizes={}, grid=dict(GRID), to_map=(0.0, 0.0),
                     west=x - 20.0, south=y - 20.0, size_m=40.0, pixels=100,
                     layout={})


def _dome(rows, cols, r0, c0, height, radius):
    d = np.hypot(rows - r0, cols - c0) * CELL
    return np.where(d <= radius, height * (1 - 0.45 * (d / radius) ** 2), 0.0)


def block():
    """``Heights`` over the block: ``nd`` the surface's mean, ``top`` its
    highest returns. The yard read for is all of it below its 12th row."""
    rng = np.random.default_rng(3)
    rows, cols = np.mgrid[0:N, 0:N].astype(float)
    nd = np.zeros((N, N))
    top = np.zeros((N, N))
    r0, r1, c0, c1 = HOUSE
    ridge = (r0 + r1) / 2
    house = (rows >= r0) & (rows <= r1) & (cols >= c0) & (cols <= c1)
    nd[house] = (6.5 - 0.5 * np.abs(rows - ridge) * CELL)[house]
    g0, g1, h0, h1 = GARAGE
    garage = (rows >= g0) & (rows <= g1) & (cols >= h0) & (cols <= h1)
    nd[garage] = 3.0
    top[:] = nd
    for r, c, h, rad in TREES + (MARGIN_TREE,):
        dome = _dome(rows, cols, r, c, h, rad)
        crown = dome > 0
        top = np.maximum(top, dome)
        # In the mean, a crown is rough: the beam goes in among the leaves.
        rough = dome - rng.uniform(0.0, 2.5, (N, N))
        nd = np.where(crown, np.maximum(nd, np.maximum(rough, 0.0)), nd)
    top[WIRE_ROW, 30:70] = 8.0
    nd[WIRE_ROW, 30:70] = 4.0
    survey = _survey()
    h = cl.Heights(nd=nd.astype(np.float32), top=top.astype(np.float32),
                   x0=survey.west + CELL / 2, y_top=survey.south + 40.0
                   - CELL / 2, cell=CELL, survey=survey)
    (north, west), (south, east) = h.latlng(12, 0), h.latlng(N - 1, N - 1)
    h.bbox = {"south": south, "north": north, "west": west, "east": east}
    return h


def ring_of(h, r0, r1, c0, c1, east_m=0.0):
    """The map's ring round cells (their outer corners), moved east."""
    out = []
    for r, c in ((r0 - .5, c0 - .5), (r0 - .5, c1 + .5), (r1 + .5, c1 + .5),
                 (r1 + .5, c0 - .5), (r0 - .5, c0 - .5)):
        lat, lng = h.latlng(r, c + east_m / CELL)
        out.append([lng, lat])
    return out


def outline(h, cells, east_m=0.0, **extra):
    ring = ring_of(h, *cells, east_m=east_m)
    lat = sum(p[1] for p in ring[:-1]) / 4
    lng = sum(p[0] for p in ring[:-1]) / 4
    return dict({"kind": "building", "lat": lat, "lng": lng, "height_m": 5.0,
                 "footprint": ring, "source": "osm"}, **extra)


def near(h, item, row, col, cells=3.0):
    r, c = h.rowcol(item["lat"], item["lng"])
    return math.hypot(r - row, c - col) <= cells


@unittest.skipIf(np is None, "numpy is missing")
class TheRoofs(unittest.TestCase):

    def test_a_roof_is_planar_and_a_crown_is_not(self):
        h = block()
        union, masks, planar = lf.roofs(h.nd, CELL)
        r0, r1, c0, c1 = HOUSE
        self.assertGreater(planar[r0 + 2:r1 - 1, c0 + 2:c1 - 1].mean(), 0.9)
        r, c, _h, _rad = TREES[0]
        self.assertLess(planar[r - 4:r + 5, c - 4:c + 5].mean(), 0.3)
        # The house and the garage, nothing else.
        self.assertEqual(len(masks), 2)
        self.assertFalse(union[r, c])

    def test_holes_in_a_roof_are_filled(self):
        m = np.zeros((10, 10), bool)
        m[2:8, 2:8] = True
        m[4, 4] = False
        self.assertTrue(lf.fill_holes(m)[4, 4])
        self.assertFalse(lf.fill_holes(m)[0, 0])

    def test_the_least_rectangle_round_a_roof(self):
        m = np.zeros((20, 20), bool)
        m[5:10, 3:15] = True
        corners = lf.rectangle(m)
        rows = [p[0] for p in corners]
        cols = [p[1] for p in corners]
        self.assertAlmostEqual(min(rows), 4.5, places=6)
        self.assertAlmostEqual(max(cols), 14.5, places=6)


@unittest.skipIf(np is None, "numpy is missing")
class TheYard(unittest.TestCase):

    def setUp(self):
        self.h = block()
        self.house = outline(self.h, HOUSE, east_m=2.0, label="House")
        self.got = lf.measure(self.h, [self.house])

    def test_the_mapped_outline_is_moved_onto_its_roof_and_measured(self):
        east, north = self.got["moved_m"]
        self.assertAlmostEqual(east, -2.0, delta=0.41)
        self.assertAlmostEqual(north, 0.0, delta=0.41)
        house = self.got["buildings"][0]
        self.assertEqual(house["label"], "House")
        self.assertTrue(house["height_measured"])
        # Its roof's top, not the eaves' 4.5 m nor OpenStreetMap's 5.
        self.assertAlmostEqual(house["height_m"], 6.5, delta=0.3)
        r0, r1, c0, c1 = HOUSE
        self.assertTrue(near(self.h, house, (r0 + r1) / 2, (c0 + c1) / 2))

    def test_a_roof_no_map_has_is_a_building_of_its_own(self):
        found = [b for b in self.got["buildings"]
                 if b.get("source") == "lidar"]
        self.assertEqual(len(found), 1)
        garage = found[0]
        self.assertAlmostEqual(garage["height_m"], 3.0, delta=0.05)
        self.assertEqual(len(garage["footprint"]), 5)
        g0, g1, h0, h1 = GARAGE
        self.assertTrue(near(self.h, garage, (g0 + g1) / 2, (h0 + h1) / 2))
        # About its 4.8 m square.
        self.assertAlmostEqual(garage["radius_m"],
                               math.sqrt(4.8 * 4.8 / math.pi), delta=0.3)

    def _bridge(self, row):
        """A mapped bridge along ``row`` past both ends of the garage, as
        far off as the map's outlines are (2 m east)."""
        _g0, _g1, h0, h1 = GARAGE
        return [[lng, lat] for lat, lng in
                (self.h.latlng(row, c + 2.0 / CELL) for c in (h0 - 6, h1 + 6))]

    def test_a_roof_a_mapped_bridge_crosses_is_a_deck(self):
        """V3.96: the Mill Creek bridge's deck, 21 m over the ravine floor,
        was a building 94 m long; a deck is no tree either."""
        g0, g1, h0, h1 = GARAGE
        got = lf.measure(self.h, [self.house],
                         bridges=[self._bridge((g0 + g1) / 2)])
        self.assertEqual([b for b in got["buildings"]
                          if b.get("source") == "lidar"], [])
        for t in got["trees"]:
            r, c = self.h.rowcol(t["lat"], t["lng"])
            self.assertFalse(g0 <= r <= g1 and h0 <= c <= h1, t)

    def test_a_bridge_beside_a_roof_leaves_it_a_building(self):
        g0, _g1, _h0, _h1 = GARAGE
        got = lf.measure(self.h, [self.house], bridges=[self._bridge(g0 - 3)])
        self.assertEqual(len([b for b in got["buildings"]
                              if b.get("source") == "lidar"]), 1)

    def test_each_crown_its_own_and_measured(self):
        trees = self.got["trees"]
        self.assertEqual(len(trees), 2, [(t["lat"], t["height_m"])
                                         for t in trees])
        for (r, c, height, radius), tree in zip(
                TREES, sorted(trees, key=lambda t: t["lng"])):
            self.assertTrue(near(self.h, tree, r, c, cells=2))
            self.assertAlmostEqual(tree["height_m"], height, delta=0.4)
            self.assertAlmostEqual(tree["radius_m"], radius, delta=0.7)
            self.assertEqual(tree["detect_confidence"], "measured (LiDAR)")
            self.assertIsNone(tree["seed"])
            self.assertIsNone(tree["foliage"])

    def test_no_tree_on_a_roof_on_a_wire_or_outside_the_yard(self):
        for tree in self.got["trees"]:
            r, c = self.h.rowcol(tree["lat"], tree["lng"])
            self.assertGreater(r, 50)            # not the house, the wire's
            self.assertLess(r, WIRE_ROW - 3)     # row, nor the margin's tree


@unittest.skipIf(np is None, "numpy is missing")
class WhatTheCityKnows(unittest.TestCase):

    def test_a_known_trunk_names_its_crown(self):
        h = block()
        r, c, _ht, _rad = TREES[0]
        lat, lng = h.latlng(r + 1, c - 1)           # a step off the top
        got = lf.measure(h, [], [(lat, lng, {"common": "Elm, American"})])
        named = [t for t in got["trees"] if t["seed"]]
        self.assertEqual(len(named), 1)
        self.assertTrue(near(h, named[0], r, c, cells=2))

    def test_two_known_trunks_in_one_crown_stay_two_trees(self):
        h = block()
        r, c, _ht, _rad = TREES[0]
        seeds = [(*h.latlng(r, c - 3), "west"), (*h.latlng(r, c + 3), "east")]
        got = lf.measure(h, [], seeds)
        self.assertEqual(sorted(t["seed"] for t in got["trees"] if t["seed"]),
                         ["east", "west"])

    def test_a_seed_with_nothing_standing_is_no_crown(self):
        h = block()
        got = lf.measure(h, [], [(*h.latlng(50, 50), "lawn")])
        self.assertNotIn("lawn", [t["seed"] for t in got["trees"]])

    def test_the_canopy_maps_class_is_the_crowns(self):
        h = block()

        def square(tree, more):
            r, c, _ht, rad = tree
            reach = rad / CELL + more
            return ring_of(h, int(r - reach), int(r + reach),
                           int(c - reach), int(c + reach))
        # A crown is its classed cells' majority, even where a neighbour's
        # polygon reaches over it (as the City's do).
        got = lf.measure(h, [], canopy=[(square(TREES[0], 2), "deciduous"),
                                        (square(TREES[1], 3), "evergreen")])
        by_lng = sorted(got["trees"], key=lambda t: t["lng"])
        self.assertEqual([t["foliage"] for t in by_lng],
                         ["deciduous", "evergreen"])
        # A crown the map has no class for has none.
        got = lf.measure(h, [], canopy=[(square(TREES[1], -2), "evergreen")])
        by_lng = sorted(got["trees"], key=lambda t: t["lng"])
        self.assertEqual([t["foliage"] for t in by_lng], [None, "evergreen"])

    def test_a_shed_under_a_crown_is_not_given_the_crowns_height(self):
        h = block()
        r, c, _ht, _rad = TREES[0]
        shed = outline(h, (r - 3, r + 3, c - 3, c + 3), label="Shed")
        got = lf.measure(h, [shed])
        shed_got = next(b for b in got["buildings"] if b["label"] == "Shed")
        self.assertEqual(shed_got["height_m"], 5.0)      # as it was
        self.assertNotIn("height_measured", shed_got)


@unittest.skipIf(np is None, "numpy is missing")
class TheCrowns(unittest.TestCase):

    def test_one_dome_is_one_crown_however_bumpy(self):
        rows, cols = np.mgrid[0:60, 0:60].astype(float)
        z = _dome(rows, cols, 30, 30, 10.0, 4.0)
        z += 0.3 * np.sin(rows) * np.sin(cols) * (z > 0)
        got = lf.crowns(z, np.zeros(z.shape, bool), cell=CELL)
        self.assertEqual(len(got), 1)
        self.assertAlmostEqual(got[0]["radius_m"], 4.0, delta=0.6)

    def test_a_crown_too_small_is_no_tree(self):
        z = np.zeros((30, 30))
        z[14:17, 14:17] = 5.0                    # 1.2 m square: 1.4 m²
        self.assertEqual(lf.crowns(z, np.zeros(z.shape, bool), cell=CELL), [])

    def test_nothing_grows_where_it_is_blocked(self):
        rows, cols = np.mgrid[0:40, 0:40].astype(float)
        z = _dome(rows, cols, 20, 20, 8.0, 3.0)
        blocked = np.ones(z.shape, bool)
        self.assertEqual(lf.crowns(z, blocked, cell=CELL), [])

    def test_a_building_with_no_roof_seen_has_no_height(self):
        nd = np.zeros((20, 20))
        inside = np.zeros((20, 20), bool)
        inside[5:15, 5:15] = True
        self.assertIsNone(lf.roof_height(nd, inside, inside))
        nd[5:15, 5:15] = 4.0
        self.assertEqual(lf.roof_height(nd, inside, inside), 4.0)


if __name__ == "__main__":
    unittest.main()
