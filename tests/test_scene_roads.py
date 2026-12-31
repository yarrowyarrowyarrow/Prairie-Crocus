"""
tests/test_scene_roads.py: the streets a scan recorded, as one piece of asphalt
(V5.13, F476).

The use test's third yard stands on a crescent, and in 3D that street was a fan
of planks: a rectangle to each stretch of the line, each with gutters of its
own, grass standing on it, and a sidewalk that ran dead straight through the
neighbours' houses. src/scene_roads.py works out the shape they are, and
html/scene3d/02u-street.js lays it, whose own sums run here under Node.
"""

import json
import math
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import scene_roads as R                                # noqa: E402
from src import scene_site as S                                 # noqa: E402
from tests._support import run_node, skip_without_node, slow    # noqa: E402

try:
    from shapely.geometry import LineString, Point, Polygon
    from shapely.ops import unary_union
except ImportError:                                             # pragma: no cover
    LineString = None

JS = ROOT / "html" / "scene3d"


def road(points, width=8.0):
    return {"points": points, "width_m": width, "name": ""}


def box(x, y, w=10.0, h=10.0):
    return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]


def arc(cx, cy, r, a0, a1, n):
    """Points round a middle, by the degree."""
    at = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in at]


#: Kinds of street a lot in this city stands on, as they are recorded.
STRAIGHT = [road([(-120, 0), (120, 0)])]
CRESCENT = [road([(-150, 40), (-60, 40), *arc(0, 0, 40, 135, 45, 4), (60, 40), (150, 40)]),
            road([(-150, 120), (150, 120)])]
CROSSING = [road([(-120, 0), (120, 0)], 9.0), road([(0, -120), (0, 120)]), road([(40, 0), (40, 90)], 4.0)]
KEYHOLE = [road([(-120, 0), (0, 0)]), road([(0, 0), *arc(18, 0, 18, 160, -160, 9), (0, 0)])]
DEAD_END = [road([(-120, 0), (0, 0)])]
#: Houses down both its sides, and three round its end.
HOUSES = [box(x, y) for x in range(-110, -20, 14) for y in (-18, 18)] + [
    box(24, 0), box(12, 24), box(12, -24), box(-18, 22), box(-18, -22)]


@unittest.skipIf(LineString is None, "no shapely")
class WhatIsLeftOfALine(unittest.TestCase):

    def test_it_is_cut_where_the_scene_ends(self):
        """A line whose own points were all farther off was left out whole, and
        one with a point past the reach stopped short of it."""
        got = R.within([(-400, 0), (400, 0)], 250)
        self.assertEqual([[tuple(round(v, 6) for v in p) for p in run] for run in got], [[(-250, 0), (250, 0)]])
        self.assertEqual(R.within([(-400, 300), (400, 300)], 250), [])
        self.assertEqual(R.within([(0, 0), (100, 0)], 250), [[(0, 0), (100, 0)]])

    def test_one_that_comes_back_is_two(self):
        got = R.within([(0, 0), (300, 0), (300, 100), (0, 100)], 250)
        self.assertEqual(len(got), 2)
        for run in got:
            self.assertTrue(all(math.hypot(*p) <= 250 + 1e-6 for p in run))

    def test_a_corner_is_gone_round(self):
        for name, line in {"a right angle": [(0, 0), (60, 0), (60, 60)],
                           "a bend": [(0, 0), (60, 0), (110, 30), (160, 30)],
                           "short ones": arc(0, 0, 20, 0, 200, 6)}.items():
            with self.subTest(name):
                got = R.smooth(line)
                self.assertEqual((got[0], got[-1]), tuple((round(x, 2), round(y, 2)) for x, y in (line[0], line[-1])))
                ways = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(got, got[1:])]
                turns = [abs(math.degrees(math.remainder(v - u, math.tau))) for u, v in zip(ways, ways[1:])]
                self.assertLess(max(turns), 1.5 * R.STEP_DEG)
                # And it is where it was recorded: no farther off than a corner is cut.
                self.assertLess(LineString(line).hausdorff_distance(LineString(got)), 3.1)

    def test_a_straight_line_and_a_line_that_turns_back_are_left(self):
        self.assertEqual(R.smooth([(0, 0), (50, 0), (100, 0.5)]), [(0, 0), (50, 0), (100, 0.5)])
        self.assertEqual(R.smooth([(0, 0), (50, 0), (0, 2)]), [(0, 0), (50, 0), (0, 2)])


@unittest.skipIf(LineString is None, "no shapely")
class OnePieceOfAsphalt(unittest.TestCase):

    KINDS = {"straight": STRAIGHT, "a crescent": CRESCENT, "a crossing": CROSSING, "a keyhole": KEYHOLE,
             "a dead end": DEAD_END}

    def _all(self):
        for name, roads in self.KINDS.items():
            got = R.Streets(roads, walls=HOUSES if name == "a dead end" else []).fields()
            yield name, roads, got, unary_union([Polygon(r) for r in got["asphalt"]])

    def test_it_lies_where_the_streets_do(self):
        for name, roads, got, ground in self._all():
            with self.subTest(name):
                bands = unary_union([LineString(R.smooth(r["points"])).buffer(r["width_m"] / 2, cap_style="flat") for r in roads])
                self.assertLess(bands.difference(ground.buffer(0.08)).area, 0.5, "some of a street is not there")
                spare = ground.difference(bands.buffer(R.CORNER_M + 2.0 if name != "a dead end" else 12.0))
                self.assertLess(spare.area, 1.0, "asphalt where there is no street")

    def test_its_pieces_are_plain_outlines(self):
        """The viewer's surfaces have no holes, and whoever asks what lies at a
        place asks each of them."""
        for name, _roads, got, ground in self._all():
            for ring in got["asphalt"]:
                with self.subTest(name, at=ring[0]):
                    p = Polygon(ring)
                    self.assertTrue(p.is_valid)
                    self.assertTrue(p.exterior.is_ccw)
                    x0, y0, x1, y1 = p.bounds
                    self.assertLessEqual(max(x1 - x0, y1 - y0), R.PIECE_M + 1)
            area = sum(Polygon(r).area for r in got["asphalt"])
            self.assertLess(area - ground.area, 0.01 * ground.area, "they lie over each other")

    def test_a_kerb_has_the_asphalt_on_its_left_and_nothing_across_it(self):
        for name, _roads, got, ground in self._all():
            # (Past the mouth of a lane it runs on, as a dropped one does.)
            inside = unary_union([LineString(R.smooth(r["points"])).buffer(r["width_m"] / 2 - 0.4, cap_style="flat")
                                  for r in _roads if r["width_m"] > R.KERBED_M])
            for ring in got["kerbs"]:
                with self.subTest(name, at=ring[0]):
                    self.assertNotEqual(ring[0], ring[-1], "closed, and its first place not said twice")
                    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
                        l, mx, my = math.hypot(bx - ax, by - ay), (ax + bx) / 2, (ay + by) / 2
                        nx, ny = -(by - ay) / l, (bx - ax) / l
                        self.assertTrue(ground.buffer(0.03).contains(Point(mx + nx * 0.2, my + ny * 0.2)))
                        self.assertFalse(ground.buffer(-0.03).contains(Point(mx - nx * 0.2, my - ny * 0.2)))
                        self.assertFalse(inside.intersects(LineString([(ax, ay), (bx, by)])), "a kerb lies across the road")

    def test_there_is_one_round_an_island_too(self):
        kerbs = R.Streets(KEYHOLE).fields()["kerbs"]
        round_the_island = [r for r in kerbs if not Polygon(r).exterior.is_ccw]
        self.assertEqual(len(round_the_island), 1)
        self.assertGreater(Polygon(round_the_island[0]).area, R.ISLAND_M2)

    def test_a_lane_has_none(self):
        """Asphalt beside the street, as wide as it is, and nobody laid a gutter."""
        got = R.Streets([road([(-50, 0), (50, 0)], 4.0)]).fields()
        self.assertEqual(got["kerbs"], [])
        self.assertAlmostEqual(sum(Polygon(r).area for r in got["asphalt"]), 400 + math.pi * 4, delta=2)
        beside = R.Streets(CROSSING).fields()["kerbs"]
        lane = LineString([(40, 10), (40, 90)])
        self.assertTrue(all(LineString(r + r[:1]).distance(lane) > 4 for r in beside), "a lane has a kerb")

    def test_the_greater_road_runs_through(self):
        """Where the wheels run: the tar and the bare tracks of a side street lay
        right across the one it comes out on."""
        tracks = [LineString(t["points"]) for t in R.Streets(CROSSING).fields()["tracks"]]
        wide = [t["width_m"] for t in R.Streets(CROSSING).fields()["tracks"]]
        self.assertEqual(sorted(wide), [4.0, 8.0, 8.0, 9.0])
        through = tracks[wide.index(9.0)]
        self.assertAlmostEqual(through.length, 240, delta=0.1)
        for t in tracks:
            if t is not through:
                self.assertAlmostEqual(t.distance(through), 4.5, delta=0.05)

    def test_it_is_worked_out_once(self):
        a, b = R.Streets(CRESCENT, box(0, 10), HOUSES), R.Streets(CRESCENT, box(0, 10), HOUSES)
        self.assertIs(a._got, b._got, "at every step of a slider")
        json.dumps(a.fields())


@unittest.skipIf(LineString is None, "no shapely")
class WhereAStreetEnds(unittest.TestCase):

    def test_among_houses_it_is_a_circle(self):
        (x, y, r), = R.Streets(DEAD_END, walls=HOUSES).turnings
        self.assertEqual((x, y, r), (0, 0, R.TURNING_M))
        ground = unary_union([Polygon(q) for q in R.Streets(DEAD_END, walls=HOUSES).fields()["asphalt"]])
        self.assertTrue(ground.buffer(0.1).contains(Point(0, 0).buffer(R.TURNING_M)))
        self.assertEqual(len(R.Streets(DEAD_END, walls=HOUSES).fields()["kerbs"]), 1)

    def test_at_nothing_it_only_stops(self):
        """A ravine, a fence, a field: 139 of the 765 measured have no house past
        the end, and no more is drawn there than is known."""
        beside = [h for h in HOUSES if max(p[0] for p in h) < 0]
        self.assertEqual(R.Streets(DEAD_END).turnings, ())
        self.assertEqual(R.Streets(DEAD_END, walls=beside).turnings, ())

    def test_a_street_that_goes_on_has_no_end(self):
        for name, roads in {"into another": DEAD_END + [road([(0, -90), (0, 90)])],
                            "in another line": DEAD_END + [road([(0, 0), (90, 20)])],
                            "back to itself": KEYHOLE}.items():
            with self.subTest(name):
                self.assertEqual([t for t in R.Streets(roads, walls=HOUSES).turnings if abs(t[0]) < 40], [])
        self.assertEqual(R.Streets(DEAD_END, walls=HOUSES, reach=120.5).turnings, ((0, 0, 11),))
        self.assertEqual(R.Streets([road([(-120, 0), (120, 0)])], walls=[box(135, 0), box(-135, 0)], reach=120.0).turnings,
                         (), "cut there by the scene, and not an end")

    def test_it_keeps_off_a_house_and_off_the_yard(self):
        close = HOUSES + [box(18, 0)]                       # its wall 13 m from the end
        (_x, _y, r), = R.Streets(DEAD_END, walls=close).turnings
        self.assertAlmostEqual(r, 13 - R.FRONT_M)
        yard = box(0, 26, 20, 30)                           # its street edge 11 m off, and a walk to go between
        (_x, _y, r), = R.Streets(DEAD_END, yard, HOUSES, room=2.0).turnings
        self.assertAlmostEqual(r, 9.0)
        self.assertEqual(R.Streets(DEAD_END, box(0, 22, 20, 30), HOUSES, room=2.0).turnings, (), "no bigger than the street")

    def test_a_car_goes_round_it(self):
        track, = [t for t in R.Streets(DEAD_END, walls=HOUSES).fields()["tracks"] if t["points"][0] == t["points"][-1]]
        self.assertEqual(track["width_m"], R.LANE_M)
        far = [math.hypot(*p) for p in track["points"]]
        self.assertLess(max(far) + R.LANE_M / 2, R.TURNING_M)
        self.assertGreater(min(far), R.TURNING_M / 2)


@unittest.skipIf(LineString is None, "no shapely")
class TheSidewalkGoesOn(unittest.TestCase):
    """From the yard's own along the kerb. It ran on dead straight for 150 m."""

    #: A yard on the outside of the crescent's bend, its street to the south.
    YARD = [(-8, 47.5), (8, 47.5), (8, 80), (-8, 80)]
    WIDE, RUN = S.SIDEWALK_WIDTH_M, S.STREET_RUN_M

    def _walks(self, roads, yard, walls, off):
        """``off``: from the yard's street edge (its first two points) to the
        middle of the walk."""
        (ax, ay), (bx, by) = yard[:2]
        l = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / l, (by - ay) / l
        out = (uy * off, -ux * off)
        ends = [((ax + out[0], ay + out[1]), (-ux, -uy)), ((bx + out[0], by + out[1]), (ux, uy))]
        got = R.Streets(roads, yard, walls, self.WIDE + S.BOULEVARD_LEAST_M)
        return got, got.walks_on(ends, self.WIDE, self.RUN), ends

    def test_it_goes_round_with_the_street(self):
        streets, walks, ends = self._walks(CRESCENT, self.YARD, [], 0.75)
        ground = unary_union([Polygon(r) for r in streets.fields()["asphalt"]])
        self.assertEqual(len(walks), 2)
        for walk, (at, _way) in zip(walks, ends):
            line = LineString(walk["points"])
            self.assertLess(Point(at).distance(Point(walk["points"][0])), 0.3, "it does not begin where the yard's own ends")
            self.assertGreater(line.length, 100)
            far = ground.distance(Point(at))
            for i in range(1, 40):
                p = line.interpolate(i / 40, normalized=True)
                self.assertAlmostEqual(ground.distance(p), far, delta=0.2)
            self.assertFalse(line.buffer(self.WIDE / 2 - 0.05).intersects(Polygon(self.YARD)))

    def test_it_stops_at_a_wall_and_goes_through_none(self):
        house = box(-40, 47, 12, 8)                          # its front stands out over the walk
        _streets, walks, _ends = self._walks(CRESCENT, self.YARD, [house], 0.75)
        lines = [LineString(w["points"]) for w in walks]
        self.assertGreater(min(ln.distance(Polygon(house)) for ln in lines), self.WIDE / 2)
        self.assertLess(min(ln.length for ln in lines), 40)
        self.assertGreater(max(ln.length for ln in lines), 100, "and the other way it goes on")

    def test_round_a_corner_and_over_no_road(self):
        """A lot on a corner: the walk goes round it, and lies on no road (over
        the mouth of a lane it goes on, as they do)."""
        yard = [(10, 6.5), (26, 6.5), (26, 40), (10, 40)]
        _streets, walks, _ends = self._walks(CROSSING, yard, [], 0.75)
        ground = unary_union([LineString(r["points"]).buffer(r["width_m"] / 2) for r in CROSSING[:2]])
        toward_the_corner = LineString(walks[0]["points"])
        self.assertGreater(max(p[1] for p in walks[0]["points"]), 60, "it does not turn up the side street")
        for w in walks:
            self.assertGreater(LineString(w["points"]).distance(ground), self.WIDE / 2)
        self.assertGreater(toward_the_corner.distance(Polygon(yard)), self.WIDE / 2 - 0.05)

    def test_round_an_island_two_ends_do_not_meet(self):
        yard = [(20, -5), (20, 5), (12, 5), (12, -5)]        # it stands on the island of the keyhole
        _streets, walks, _ends = self._walks(KEYHOLE, yard, [], -0.75)
        if len(walks) == 2:
            one, two = (LineString(w["points"]) for w in walks)
            self.assertGreater(Point(one.coords[-1]).distance(Point(two.coords[-1])), 0.5)

    def test_away_from_a_street_there_is_none(self):
        _streets, walks, _ends = self._walks(STRAIGHT, box(0, 90, 16, 30), [], 0.75)
        self.assertEqual(walks, [])


@unittest.skipIf(LineString is None, "no shapely")
class TheScenesStreet(unittest.TestCase):
    """What src/scene_site.py says of a scanned yard's street."""

    def _street(self, *roads, walls=(), **patched):
        from tests import test_scene_site as T
        houses = [T._shape("Building", (0, 0, 1, 1)) for _ in walls]
        for h, ring in zip(houses, walls):
            h["properties"] = {"element_type": "canopy_footprint", "kind": "building", "height_m": 5.0}
            h["geometry"]["coordinates"] = [[T._ll(x, y) for x, y in list(ring) + [ring[0]]]]
        with mock.patch.multiple(R, **patched) if patched else mock.MagicMock():
            return T._scene(T._project(T._outline(), *(T._road(r) for r in roads), *houses))["street"]

    BEND = [(-120, -30), (-30, -30), (20, -30), (60, -5), (60, 80)]

    def test_what_it_says(self):
        street = self._street(self.BEND)
        self.assertEqual(set(street), {"bearing", "how", "roads", "asphalt", "kerbs", "tracks", "sidewalk", "walks"})
        from tests.test_scene_site import LOT
        xs = [p[0] for p in street["sidewalk"]]
        self.assertAlmostEqual(min(xs), LOT[0], places=1)
        self.assertAlmostEqual(max(xs), LOT[2], places=1, msg="the yard's own stretch, and the rest is `walks`")
        self.assertEqual(len(street["walks"]), 2)
        json.dumps(street)
        self.assertLess(len(json.dumps(street)), 60_000, "it is told with every scene")

    def test_no_sidewalk_runs_through_a_house(self):
        far = [box(-60, -23, 12, 9), box(75, -30, 10, 10)]
        street = self._street(self.BEND, walls=far)
        for walk in street["walks"]:
            band = LineString(walk["points"]).buffer(walk["width_m"] / 2)
            for wall in far:
                self.assertFalse(band.intersects(Polygon(wall)))

    def test_without_shapely_it_is_as_it_was(self):
        street = self._street(self.BEND, _paved=lambda *_a: None, _turnings=lambda *_a: ())
        self.assertEqual(set(street), {"bearing", "how", "roads", "sidewalk"})
        self.assertGreater(max(p[0] for p in street["sidewalk"]) - min(p[0] for p in street["sidewalk"]), 300)


def _js(body: str, *data) -> object:
    """The street chunk's own sums, with what they ask of their siblings."""
    src = (JS / "02u-street.js").read_text(encoding="utf-8")
    return run_node("""
const _ribbonRings = (pts, w) => pts.slice(1).map((b, i) => { const a = pts[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / l * w / 2, ny = (b[0] - a[0]) / l * w / 2;
  return [[a[0] + nx, a[1] + ny], [b[0] + nx, b[1] + ny], [b[0] - nx, b[1] - ny], [a[0] - nx, a[1] - ny]]; });
%s
const DATA = %s;
console.log(JSON.stringify((() => { %s })()));""" % (src, json.dumps(list(data)), body))


@skip_without_node
class TheViewersSums(unittest.TestCase):

    def test_a_line_is_laid_without_a_gap(self):
        line = [[0, 0], [60, 0], *([round(x, 3), round(y, 3)] for x, y in arc(60, 20, 20, -80, 60, 14)), [40, 60]]
        got = _js("return { lengths: streetLengths(DATA[0], 2, 1), each: streetLengths(DATA[0], 2, 1, 1) };", line)
        for name, most in (("lengths", 12), ("each", 1)):
            with self.subTest(name):
                rows, at = got[name], 0.0
                for i, row in enumerate(rows):
                    n = len(row["line"])
                    self.assertLessEqual(n - 1, most)
                    self.assertLessEqual(row["long"], 26.01)
                    self.assertAlmostEqual(row["from"], at, places=5)
                    at += row["long"]
                    if i:                                    # it begins with the two corners the last one ended with
                        before, n0 = rows[i - 1]["ring"], len(rows[i - 1]["line"])
                        for a, b in ((before[n0 - 1], row["ring"][0]), (before[n0], row["ring"][-1])):
                            self.assertLess(math.dist(a, b), 1e-6)
                self.assertAlmostEqual(at, sum(math.dist(a, b) for a, b in zip(line, line[1:])), places=3)
        if LineString is not None:
            laid = unary_union([Polygon(r["ring"]).buffer(1e-4) for r in got["each"]])
            self.assertEqual(laid.geom_type, "Polygon")
            for x, y in line[1:-1]:
                self.assertTrue(laid.contains(Point(x, y)))

    def test_a_line_that_ends_where_it_began_is_shut(self):
        ring = [[round(x, 3), round(y, 3)] for x, y in arc(0, 0, 9, 0, 345, 23)]
        got = _js("return streetLengths(DATA[0].concat([DATA[0][0]]), 0.76, 0, 1);", ring)
        first, last = got[0]["ring"], got[-1]["ring"]
        self.assertLess(math.dist(last[1], first[0]), 1e-6)
        self.assertLess(math.dist(last[2], first[-1]), 1e-6)

    def test_the_marks_run_on_from_one_to_the_next(self):
        """How far along, and how far from the middle: a stretch begins with what
        the last one stopped with, or the tracks jump at every bend."""
        line = [[0, 0], [10, 0], [19, 4], [26, 11]]
        rows = _js("""return streetLengths(DATA[0], 3, 3, 1).map((l) => { const at = _streetAlong(l); return l.ring.map(([x, y]) => at(x, y)); });""", line)
        for one, two in zip(rows, rows[1:]):
            for a, b in ((one[1], two[0]), (one[2], two[-1])):
                self.assertAlmostEqual(a[0], b[0], places=3)
                self.assertAlmostEqual(a[1], b[1], places=3)
        for row in rows:
            self.assertEqual([round(off, 6) for _along, off in row], [3, 3, -3, -3], "left is over nothing, and right is under it")

    def test_whoever_asks_is_told_of_all_of_it(self):
        """The grass, the snow and the fallen leaves asked for a street by two of
        its fields, and a scanned yard's had neither."""
        new = {"asphalt": [[[0, 0], [9, 0], [9, 9]]], "kerbs": [[[0, 0], [9, 0], [9, 9]]], "roads": [{"points": [[0, 0], [9, 9]], "width_m": 8}],
               "sidewalk": [[0, 0], [5, 0], [5, 1]], "walks": [{"points": [[5, 0], [29, 0], [53, 0]], "width_m": 1.5}]}
        old = {"roads": [{"points": [[0, 0], [9, 0], [9, 9]], "width_m": 8}], "sidewalk": [[0, 0], [5, 0], [5, 1]]}
        made_up = {"road": [[0, 0], [9, 0], [9, 9], [0, 9]], "sidewalk": [[0, 0], [5, 0], [5, 1]]}
        got = _js("""return DATA.map((street) => { const sc = { street }, lies = streetLies(sc);
  return { kinds: lies.map(([k]) => k), whole: lies.every(([, r]) => r.length > 2), again: streetLies(sc) === lies, kerbs: streetKerbs(sc).length }; });""", new, old, made_up)
        self.assertEqual([g["kinds"] for g in got],
                         [["road", "sidewalk", "sidewalk", "sidewalk"], ["road", "road", "sidewalk"], ["road", "sidewalk"]])
        self.assertEqual([g["kerbs"] for g in got], [1, 2, 1])
        self.assertTrue(all(g["whole"] and g["again"] for g in got))
        self.assertEqual(_js("return [streetLies({}), streetLies(null), streetKerbs({})];"), [[], [], []])

    def test_a_lane_is_as_wide_as_the_python_says(self):
        self.assertEqual(_js("return STREET.lane;"), R.KERBED_M)


@slow("draws a scanned yard's street in the real viewer")
@unittest.skipIf(LineString is None, "no shapely")
class InTheViewer(unittest.TestCase):
    """A lot turned to the compass, on a hill, on a bend: a crossing on one side
    of it, a street that ends among houses, a lane behind."""

    LOT = [(-14.4, -8.0), (6.2, -18.5), (14.4, -2.4), (-6.2, 8.1)]
    ROADS = [([(-190, 45), (-60, -2), (20, -43), (70, -52), (190, -52)], "residential"),
             ([(70, -52), (74, 60)], "residential"), ([(-60, -2), (-88, -70)], "residential"),
             ([(-120, 66), (60, 22)], "service")]
    HOUSES = [box(-100, -92), box(-84, -98), box(-68, -86), box(-108, -72), box(-70, -62), box(40, -26, 9, 9)]

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "scripts"))
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium (set CHROME= to run this)")
        from tests import test_scene_site as T
        from datetime import datetime
        outline = T._outline()
        outline["geometry"]["coordinates"] = [[T._ll(x, y) for x, y in cls.LOT + cls.LOT[:1]]]
        houses = []
        for ring in cls.HOUSES:
            houses.append(T._building((0, 0, 1, 1)))
            houses[-1]["geometry"]["coordinates"] = [[T._ll(x, y) for x, y in ring + ring[:1]]]
        project = T._project(outline, *(T._road(line, kind, kind) for line, kind in cls.ROADS), *houses)
        (west, south), (east, north) = T._ll(-60, -60), T._ll(60, 60)
        hill = {"bbox": {"west": west, "south": south, "east": east, "north": north},
                "grid": [[650 + 0.05 * 3 * i + 0.9 * math.sin(j / 5) + 0.6 * math.cos(i / 6) for i in range(41)] for j in range(41)]}
        scenes = {name: T._scene(project, when=datetime(2025, month, 21, 13), elevation=hill) for name, month in (("july", 7), ("january", 1))}
        cls.street = scenes["july"]["street"]
        dx, dy = (scenes["july"]["boundary"][0][k] - cls.LOT[0][k] for k in (0, 1))
        on = lambda line, off: [LineString(line).parallel_offset(abs(off), "left" if off > 0 else "right").interpolate(i / 60, normalized=True) for i in range(3, 58)]  # noqa: E731
        near = lambda pts: [[round(p.x + dx, 3), round(p.y + dy, 3)] for p in pts if math.hypot(p.x, p.y) < 55]                                                       # noqa: E731
        (ax, ay), (bx, by) = cls.street["sidewalk"][:2]
        mid = Polygon(cls.street["sidewalk"]).centroid
        cls.at = {"road": near(q for line, _k in cls.ROADS[:3] for off in (-2.9, -1, 1, 2.9) for q in on(line, off)),
                  "lane": near(on(cls.ROADS[3][0], 0.5)),
                  "walk": [[round(mid.x + (bx - ax) * i / 40, 3), round(mid.y + (by - ay) * i / 40, 3)] for i in range(-17, 18)],
                  "beside the road": near(on(cls.ROADS[0][0], 4.9)),
                  "lawn": [[dx, dy], [dx - 3, dy + 1]]}
        srv = ry.Server({"/__yard/job.json": {"scenes": scenes, "at": cls.at}})
        try:
            dom = ry.run_probe(srv.url("street_probe.html?job=/__yard/job.json"), budget_ms=120000)
        finally:
            srv.stop()
        match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
        errors = re.search(r'<pre id="probe-errors">(.*?)</pre>', dom, re.S)
        if match is None:
            raise AssertionError("the probe did not finish: " + (errors.group(1) if errors else dom[-400:]))
        cls.got = json.loads(match.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
        cls.errors, cls.scenes = errors.group(1) if errors else "", scenes

    def test_nothing_failed(self):
        self.assertFalse(self.got.get("error"), self.got.get("error"))
        self.assertFalse(self.errors.strip(), self.errors)
        self.assertGreater(min(len(v) for k, v in self.at.items() if k != "lawn"), 8, "it asked of too few places")

    def test_each_is_one_mesh_and_lies_on_the_hill(self):
        """One drawing for the road and one for the walk, however many pieces;
        and wherever the hill goes, neither under it nor over it."""
        for month, got in self.got["drawn"].items():
            for name in ("street:road", "street:sidewalk"):
                with self.subTest(month, name=name):
                    row = got["street"][name]
                    self.assertEqual(row["meshes"], 1)
                    self.assertTrue(row["marked"])
                    self.assertFalse(row["depth"], "it hides the foot of what stands on it")
                    self.assertGreater(row["low"], 0.002, "the ground comes through it")
                    self.assertLess(row["high"], 0.05, "it floats")

    def test_all_of_it_is_there(self):
        for month, got in self.got["drawn"].items():
            asphalt = sum(Polygon(r).area for r in self.street["asphalt"])
            walk = Polygon(self.street["sidewalk"]).area + sum(LineString(w["points"]).length * w["width_m"] for w in self.street["walks"])
            with self.subTest(month):
                self.assertAlmostEqual(got["street"]["street:sidewalk"]["area"], walk, delta=0.02 * walk)
                # (Under the marks it is all laid plain once, and the tracks and gutters over that.)
                self.assertGreater(got["street"]["street:road"]["area"], 1.5 * asphalt)
        for got in self.got["plain"].values():
            self.assertAlmostEqual(got["street:road"]["area"], asphalt, delta=0.02 * asphalt)
            self.assertFalse(got["street:road"]["marked"])

    def test_its_marks_are_the_roads(self):
        """A gutter along a kerb (100), a place with no marks (1000), and the
        tracks, whose own two edges are no gutters (under 0)."""
        row = self.got["drawn"]["july"]["street"]["street:road"]
        self.assertEqual((row["least"], row["most"]), (-4.0, 1000.0))

    def test_nothing_grows_on_it(self):
        """Tufts of grass stood all over the road of a scanned yard."""
        got = self.got["drawn"]["july"]
        self.assertEqual((got["top"]["road"], got["top"]["lane"], got["top"]["walk"]), (["road"], ["road"], ["sidewalk"]))
        self.assertEqual((got["grass"]["road"], got["grass"]["lane"], got["grass"]["walk"]), (0, 0, 0))
        self.assertGreater(got["grass"]["beside the road"], 0.8 * len(self.at["beside the road"]), "no boulevard")

    def test_it_is_ploughed_and_shovelled(self):
        """And the bank along the walk stands beside it, not over it: where a
        walk ran aslant every third square of snow lay out across it."""
        got = self.got["drawn"]["january"]
        for where in ("road", "walk"):
            self.assertLess(max(got["snow"][where]), 0.02, where)
        self.assertGreater(min(got["snow"]["lawn"]), 0.08)
        self.assertLessEqual(got["over"], 6)


if __name__ == "__main__":
    unittest.main()
