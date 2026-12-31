"""
tests/test_hollows.py — a swale and a rain garden read as what they are (V5.21,
F529; docs/plans/V5.21-a-second-park.md).

The owner, on the example park: "The path of water that currently has 2 wooden
path parts across I would like to be integrated into a proper rain
garden/swale(?) design that is more clear from the visual." On the map a swale
was a dashed line nine pixels wide whatever width had been typed, on paper a
thin grey one; in 3D a deck laid across one sagged into it.

What is held here is what would undo that and fail nothing else: a swale is as
wide as it is, on the map, on paper and in 3D; its ticks and a rain garden's
point down into it, are the same on the map and on paper, and are never a solid
line; every drawing knows how both are painted; and a deck over a swale is its
footbridge, while a house's deck stays a deck.
"""

from __future__ import annotations

import json
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from src import hollow as H                                         # noqa: E402
from src import scene_kinds as K                                    # noqa: E402
from src import yard_kinds                                          # noqa: E402
from src.geometry import in_ring, signed_area                       # noqa: E402
from tests._support import (                                        # noqa: E402
    run_node, skip_without_node, viewer_function)
from tests.test_scene_site import _line, _ll, _outline, _project, _scene   # noqa: E402
from tests.test_yard_shapes import _clicked, _oval, _row            # noqa: E402

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#: Lines somebody draws: straight, bent, bent back sharply, with a point twice.
LINES = [
    ([(0, 0), (12, 0)], 1.5),
    ([(0, 0), (5, 1.2), (10, 4), (15.2, 8)], 2.0),
    ([(0, 0), (6, 0), (6, 5), (1, 5)], 0.8),
    ([(3, 3), (3, 3), (9, 4), (4, 4.6)], 2.4),
]
RINGS = [
    [(0, 0), (8, 0), (8, 6), (0, 6)],
    [(0, 0), (0, 6), (8, 6), (8, 0)],                            # clockwise
    [(6 * math.cos(k * 0.5236), 3 * math.sin(k * 0.5236)) for k in range(12)],
    [(0, 0), (20, 0), (20, 0.7), (0, 0.7)],                      # a strip
]


def _swale(points, wide=1.5):
    return _line("swale", points, kind="swale", width_m=wide)


class WhatIsDug(unittest.TestCase):

    def test_a_rain_garden_and_a_swale_are_and_a_pond_is_not(self):
        """A pond has water in it, which says it better than any tick."""
        dug = {k for k in ("rain_garden", "pond", "bed", "lawn", "path", "deck",
                           "rock_garden")
               if yard_kinds.is_dug(_clicked([(0, 0), (1, 0), (1, 1)], k))}
        self.assertEqual(dug, {"rain_garden"})
        self.assertTrue(yard_kinds.is_dug(_swale([(0, 0), (4, 0)])))
        self.assertFalse(yard_kinds.is_dug(_line("fence", [(0, 0), (4, 0)])))


class TheSignForAHollow(unittest.TestCase):

    def test_a_swale_is_as_wide_as_it_is(self):
        for line, wide in LINES[:3]:                 # (the last lies over itself)
            ring, _marks = H.swale(line, wide)
            with self.subTest(line=line):
                a, b = line[0], next(p for p in line if p != line[0])
                far = math.dist(a, b)
                x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                nx, ny = -(b[1] - a[1]) / far, (b[0] - a[0]) / far
                for share, there in ((0.48, True), (0.52, False)):
                    for side in (1, -1):
                        at = (x + side * nx * wide * share,
                              y + side * ny * wide * share)
                        self.assertIs(in_ring(*at, ring), there, (share, side))

    def test_it_is_the_strip_a_path_of_that_width_is(self):
        """One geometry: ``path_line.strip`` lays a path's; round ordinary
        bends this is the same outline to a hand's breadth."""
        from src import path_line
        from src.projection import Projector
        line, wide = LINES[1]
        ring, _marks = H.swale(line, wide)
        pr = Projector(53.5461, -113.4938)
        ll = [pr.to_latlng(x, y) for x, y in line]
        strip = [pr.to_xy(la, ln) for ln, la in path_line.strip(ll, wide)]
        self.assertAlmostEqual(abs(signed_area(ring[:-1])),
                               abs(signed_area(strip[:-1])), delta=0.05)
        for p in ring:
            self.assertLess(min(math.dist(p, q) for q in strip), 0.1, p)

    def test_every_tick_points_down_into_it(self):
        for line, wide in LINES[:3]:
            ring, marks = H.swale(line, wide)
            with self.subTest(line=line):
                self.assertGreater(len(marks), 8)
                for a, b in marks:
                    self.assertTrue(in_ring(*b, ring), (a, b))
                    self.assertLessEqual(math.dist(a, b), H.SWALE * wide + 1e-9)
        for ring in RINGS:
            marks = H.garden(ring)
            with self.subTest(ring=ring):
                self.assertGreater(len(marks), 8)
                for a, b in marks:
                    self.assertTrue(in_ring(*b, ring), (a, b))
                    self.assertLessEqual(math.dist(a, b), H.MOST_M + 1e-9)

    def test_no_line_goes_across_a_swales_ends(self):
        """Water comes in at one and leaves at the other."""
        line, wide = LINES[0]
        for a, b in H.swale(line, wide)[1]:
            self.assertAlmostEqual(abs(a[1]), wide / 2, places=6)

    def test_on_a_drawing_of_a_farm_they_do_not_run_together(self):
        self.assertEqual(H.every(20), H.EACH_M)
        for wide in (150, 400, 2000):
            # An A4 page 180 mm across: never nearer than a millimetre and a half.
            self.assertGreater(H.every(wide) / wide * 180, 1.5)

    def test_none_is_drawn_under_the_deck_across_it(self):
        ring, marks = H.swale([(0, 0), (12, 0)], 1.5)
        deck = [(5, -2), (7, -2), (7, 2), (5, 2)]
        lawn = [(-20, -20), (20, -20), (20, 20), (-20, 20)]
        seen = H.in_sight(marks, ring, [deck, lawn, ring])
        self.assertLess(len(seen), len(marks))
        self.assertFalse([a for a, _b in seen if in_ring(*a, deck)])
        self.assertEqual(len(H.in_sight(marks, ring, [lawn])), len(marks),
                         "what it lies in does not hide it")

    def test_nothing_to_draw_is_no_error(self):
        self.assertEqual(H.swale([(0, 0)], 1.5), ([], []))
        self.assertEqual(H.swale([(0, 0), (0, 0)], 1.5), ([], []))
        self.assertEqual(H.garden([(0, 0), (1, 1)]), [])
        for bad in ("wide", None, ""):                     # somebody else's file
            ring, _m = H.drawn({"geometry": {"type": "LineString"},
                                "properties": {"width_m": bad}}, [(0, 0), (4, 0)])
            self.assertAlmostEqual(abs(signed_area(ring[:-1])), 6.0, places=6)


@skip_without_node
class TheMapDrawsTheSame(unittest.TestCase):
    """``html/map/05k-hollows.js`` against ``src/hollow.py``."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(_ROOT, "html", "map", "05k-hollows.js"),
                  encoding="utf-8") as fh:
            js = fh.read()
        jobs = {"lines": LINES, "rings": RINGS}
        cls.got = run_node(js + """
const jobs = %s;
console.log(JSON.stringify({ HOLLOW,
  edges: jobs.lines.map(([l, w]) => stripEdges(l, w)),
  ticks: jobs.lines.map(([l, w]) => stripEdges(l, w).map((e) => hollowTicks(e, false, HOLLOW.band * w, 0.9))),
  round: jobs.rings.map((r) => hollowTicks(r, true, 0.4, 0.9)) }));""" % json.dumps(jobs))

    def _same(self, one, two):
        flat = lambda v: [v] if isinstance(v, (int, float)) else [x for q in v for x in flat(q)]   # noqa: E731
        a, b = flat(one), flat(two)
        self.assertEqual(len(a), len(b))
        for x, y in zip(a, b):
            self.assertAlmostEqual(x, y, places=9)

    def test_the_numbers_are_the_same(self):
        said = self.got["HOLLOW"]
        self.assertEqual((said["eachM"], said["band"], said["area"], said["mostM"]),
                         (H.EACH_M, H.SWALE, H.GARDEN, H.MOST_M))

    def test_the_edges_and_the_ticks_are_the_same(self):
        for (line, wide), edges, ticks in zip(LINES, self.got["edges"], self.got["ticks"]):
            with self.subTest(line=line):
                self._same(edges, H.edges(line, wide))
                self._same(ticks, [H.ticks(e, False, H.SWALE * wide, 0.9)
                                   for e in H.edges(line, wide)])
        for ring, ticks in zip(RINGS, self.got["round"]):
            self._same(ticks, H.ticks(ring, True, 0.4, 0.9))


class OnPaper(unittest.TestCase):

    def setUp(self):
        self.project = _project(
            _outline(),
            _clicked([(-3, -1), (-1, -1), (-1, 5), (-3, 5)], "deck", shape_id="d"),
            _clicked([(-12, -12), (12, -12), (12, 12), (-12, 12)], "lawn", shape_id="l"),
            _swale([(-10, 2), (0, 2), (5, 0)], 2.0),
            _clicked(_oval(6, -1, 6, 4.4, 12), "rain_garden", shape_id="r"))

    def test_every_drawing_knows_how_both_are_painted(self):
        """A look with no row was drawn as *anything else*: a swale was grey on
        the cover and blue on the page behind it."""
        from src import height_map, pdf_cover, pdf_places, pdf_plan_drawing
        from src import yard_sketch_view
        for table in (height_map.AREA_LOOK, pdf_cover.LOOKS, pdf_places.LOOKS,
                      pdf_plan_drawing.AREA_LOOK):
            self.assertLessEqual({"dug", "channel"}, set(table))
            self.assertEqual(len({str(table[k]) for k in ("dug", "channel", "bed")}), 3)
        # (On the Overview's picture a rain garden is planted ground, as a bed is.)
        self.assertIn("channel", yard_sketch_view._AREAS)
        for table in (height_map.LINE_LOOK, pdf_cover.LINES, pdf_places.LINES):
            self.assertIn("tick", table)

    def test_the_ground_is_laid_largest_first(self):
        """As the map lays it: the deck, drawn before the lawn, was under it."""
        from src import height_map
        hm = height_map.build_height_map(self.project)
        looks = [a[0] for a in hm.areas]
        self.assertEqual(sorted(looks), ["channel", "dug", "lawn", "path"])
        self.assertEqual(looks[0], "lawn")
        self.assertLess(looks.index("channel"), looks.index("path"), "the deck")
        self.assertGreater(len([1 for l in hm.lines if l[0] == "tick"]), 20)

    def test_a_house_and_a_trees_crown_keep_their_places(self):
        from src.height_map import largest_first
        square = lambda s: [(0, 0), (s, 0), (s, s), (0, s)]                 # noqa: E731
        areas = [("path", square(2)), ("canopy", square(9)), ("lawn", square(20)),
                 ("building", square(8)), ("bed", square(5))]
        self.assertEqual([a[0] for a in largest_first(areas)],
                         ["lawn", "canopy", "bed", "building", "path"])

    def test_a_swale_has_its_number_and_its_size_in_the_key(self):
        from src.plan_drawing import build_plan_drawing
        plan = build_plan_drawing(self.project)
        row = {k.name: k for k in plan.key}["Swale"]
        self.assertEqual((row.what, row.pieces), ("area", 1))
        self.assertAlmostEqual(row.area_m2, 2.0 * (10 + math.hypot(5, 2)), delta=0.4)
        self.assertIn(row.number, [n for n, _marks in plan.marks])


class ADeckAcrossASwaleIsItsFootbridge(unittest.TestCase):

    def _deck(self, points, line=((-8, 0), (8, 0)), wide=1.5, more=()):
        scene = _scene(_project(_outline(), _clicked(points, "deck"),
                                _swale(list(line), wide), *more))
        return _row(scene, "deck"), next(ln for ln in scene["lines"]
                                         if ln.get("look") == "swale")

    def test_it_is_level_with_the_ground_and_goes_over(self):
        deck, ditch = self._deck([(-1, -2), (1, -2), (1, 2), (-1, 2)])
        self.assertEqual(deck["lift_m"], K.BRIDGE_M)
        self.assertLess(deck["lift_m"], 0.03, "a wheel goes over its end")
        ux, uy, deep = deck["spans"]
        self.assertAlmostEqual(math.hypot(ux, uy), 1.0, places=3)
        self.assertGreater(abs(ux), 0.99, "its boards lie along the water")
        self.assertEqual(deep, ditch["sunk_m"])

    def test_laid_across_a_bend_its_boards_are_square_to_it(self):
        turn = lambda x, y: (x * 0.8 - y * 0.6, x * 0.6 + y * 0.8)         # noqa: E731
        deck, _ = self._deck([turn(*p) for p in ((-1, -2), (1, -2), (1, 2), (-1, 2))],
                             line=((-7, -4), (0, 0), (7, 7)))
        self.assertAlmostEqual(abs(deck["spans"][0]), 0.8, delta=0.03)

    def test_a_houses_deck_and_one_beside_the_water_stay_decks(self):
        for name, points, line in (
                ("larger than any bridge", [(-4, -3), (4, -3), (4, 3), (-4, 3)], None),
                ("beside it", [(-1, 2), (1, 2), (1, 5), (-1, 5)], None),
                ("where it ends", [(-1, -2), (1, -2), (1, 2), (-1, 2)], ((0, 0), (8, 0)))):
            with self.subTest(name):
                deck, _ = self._deck(points, line or ((-8, 0), (8, 0)))
                self.assertEqual(deck["lift_m"], K.DECK_M)
                self.assertNotIn("spans", deck)

    def test_a_swale_is_cut_deeper_than_a_rain_garden_is_sunk(self):
        scene = _scene(_project(_outline(), _swale([(-8, 6), (8, 6)], 2.4),
                                _clicked(_oval(0, -4, 7, 5, 12), "rain_garden")))
        ditch = next(ln for ln in scene["lines"] if ln.get("look") == "swale")
        self.assertEqual(ditch["sunk_m"], K.SWALE_DIP_M)
        self.assertLessEqual(_row(scene, "rain_garden")["sunk_m"], K.DIP_M)


_SCENE_JS = """
const SURFACE_LOOK = { flagstone: { hard: true }, water: {}, rain_garden: {}, deck: {} };
const standing = (p) => !p.gone;
function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
// The land falls 8 in 100 to the east; the swale is a dip in it that a deck does not feel.
const landHeightAt = (x, y, t) => (t ? -0.08 * x : 0), groundHeightAt = (x, y, t) => landHeightAt(x, y, t) - (Math.abs(y) < 0.7 ? 0.2 : 0);
"""


@skip_without_node
class InTheViewer(unittest.TestCase):

    def test_a_footbridge_is_straight_and_a_deck_does_not_sag(self):
        ring = [[-1, -2], [1, -2], [1, 2], [-1, 2]]
        got = run_node(_SCENE_JS + viewer_function("liesOn", "02n-lie.js") + """
const ring = %s, at = (s, x, y) => liesOn(s)(x, y, true);
const bridge = { edge: 'boards', ring, spans: [1, 0, 0.2] }, deck = { edge: 'boards', ring }, bed = { ring };
console.log(JSON.stringify({ bridge: [at(bridge, 0, 0), at(bridge, 1, 0), at(bridge, 0, 2)], deck: at(deck, 0, 0), bed: at(bed, 0, 0) }));""" % json.dumps(ring))
        for a, b in zip(got["bridge"], (0, -0.08, 0)):
            self.assertAlmostEqual(a, b, places=6)                     # level across it, falling with the land along it
        self.assertEqual(got["deck"], 0, "it goes over what was dug")
        self.assertAlmostEqual(got["bed"], -0.2, places=6)             # and a bed goes down it

    def test_its_boulders_keep_to_the_foot_of_its_banks(self):
        swale = {"kind": "strip", "look": "swale", "points": [[-12, 0], [0, 0], [12, 2]], "width_m": 2.0, "floor_m": 0.8, "sunk_m": 0.28}
        garden = {"kind": "rain_garden", "sunk_m": 0.2, "ring": [[9, -3], [15, -3], [15, 5], [9, 5]]}
        code = "".join(viewer_function(n, "02n-lie.js") for n in ("_lieTo", "_lieOff", "_lieBoulders", "streamOf"))
        got = run_node(_SCENE_JS + "const STREAM_END = 1.9;\n" + _in_ring() + code + """
const ln = %s, sc = { surfaces: [%s] }, run = streamOf(ln, sc.surfaces), free = (x) => Math.abs(x + 6) > 0.9;
const all = _lieBoulders(sc, ln, run, free);
console.log(JSON.stringify({ all, again: JSON.stringify(all) === JSON.stringify(_lieBoulders(sc, ln, run, free)), off: all.map(([x, y]) => _lieOff(ln.points, x, y, false)), ends: run.ends }));""" % (json.dumps(swale), json.dumps(garden)))
        self.assertGreater(len(got["all"]), 10)
        self.assertTrue(got["again"], "the same every time")
        self.assertEqual(got["ends"], [[12, 2]])
        for (x, y, r), off in zip(got["all"], got["off"]):
            self.assertLess(off, 1.2, (x, y))                          # within the swale and its lip
            self.assertGreater(abs(x + 6), 0.9, "one lies on the path")
            self.assertLessEqual(r, 0.3)
        # One on either hand where it comes into the rain garden.
        near = [y > 1.5 + (x - 9) / 6 for x, y, _r in got["all"] if abs(x - 9) < 0.8]
        self.assertEqual(set(near), {True, False}, near)


def _in_ring() -> str:
    return ("function _inRing(x, y, ring) { let c = false; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) "
            "if ((ring[i][1] > y) !== (ring[j][1] > y) && x < (ring[j][0] - ring[i][0]) * (y - ring[i][1]) / (ring[j][1] - ring[i][1]) + ring[i][0]) c = !c; return c; }\n")


class OnTheMap(unittest.TestCase):
    """The real map in headless Chromium, through ``html/hollow_probe.html``."""

    @classmethod
    def setUpClass(cls):
        from tests.test_boundary_press import _run_probe
        from tests.test_scene3d_render import _find_chromium
        if _find_chromium() is None:
            raise unittest.SkipTest("no Chromium (set CHROME= to run this)")
        cls.m = _run_probe("hollow_probe.html")

    def setUp(self):
        self.assertNotIn("error", self.m, self.m.get("error"))

    def _whole(self, got, wide=None):
        self.assertTrue(got["inward"] and got["on_edge"], got)
        self.assertGreaterEqual(got["ticks"], 4, got)
        self.assertGreater(got["gap"], 4.5, "they run together")
        if wide:
            self.assertAlmostEqual(got["wide"], wide, delta=0.02)
            self.assertEqual(got["sides"], 2, "a line goes across its ends")

    def test_a_swale_is_as_wide_as_was_typed_at_every_zoom(self):
        self._whole(self.m["loaded"]["s1"], 2.0)
        self._whole(self.m["loaded"]["s2"], 0.8)
        for z in (17, 19, 22):
            self._whole(self.m["zoom%d" % z]["s1"], 2.0)
            self._whole(self.m["zoom%d" % z]["rain"])

    def test_a_bed_and_a_lawn_have_no_ticks(self):
        self.assertEqual((self.m["loaded"]["bed"], self.m["loaded"]["lawn"]), (False, False))

    def test_a_saved_one_tells_python_nothing(self):
        self.assertEqual(set(self.m["loaded"]["sent"]) - {"onMapMoved"}, set())

    def test_its_whole_width_answers_a_click(self):
        got = self.m["click"]
        self.assertEqual(got["picked"], ["line:s1"])
        self.assertIsNone(got["lawn_opened"], "the lawn under it answered")
        self.assertEqual(got["look"]["colour"], "#fdd835")
        self.assertEqual(got["corners"], 4, "a second click has its corners out")
        self.assertIn("Remove the swale", " ".join(self.m["menu"]["band"]))
        self.assertNotIn("swale", " ".join(self.m["menu"]["lawn"]))

    def test_and_under_the_plants_as_well(self):
        got = self.m["under"]
        self.assertTrue(got["says"][0].startswith("Swale | "), got)
        self.assertTrue(got["rain"][0].startswith("Rain Garden | "), got)
        self.assertEqual([len(got[k]) for k in ("says", "rain", "open")], [1, 1, 1], got)
        self.assertEqual(got["picked"], ["line:s2"])

    def test_a_plant_in_it_comes_first(self):
        got = self.m["plant"]
        self.assertEqual((got["told"], got["picked"]), (1, 0))
        self.assertIn("Remove this plant", got["menu"])
        self.assertTrue(got["says"][0].startswith("Smooth Aster"), got)

    def test_it_goes_with_its_corners(self):
        self._whole(self.m["dragged"], 2.0)
        self.assertGreater(self.m["dragged"]["moved"], 2.0)
        self.assertEqual((self.m["dragged"]["sent"], self.m["dropped"]["sent"]), (0, 1))
        self.assertEqual(self.m["dropped"]["first"], [-18, -11])
        self._whole(self.m["dropped"], 2.0)
        for name in ("rain_dragged", "rain_clockwise"):
            self._whole(self.m[name])
            self.assertGreater(self.m[name]["ticks"], self.m["loaded"]["rain"]["ticks"], name)

    def test_outline_takes_its_lines_off_and_leaves_the_colour(self):
        for name in ("s1", "rain"):
            off, on = self.m["outline_off"][name], self.m["outline_on"][name]
            self.assertFalse(off["stroke"] or off["band_stroke"], name)
            self.assertGreater(off["fill"], 0.2, name)
            self.assertTrue(on["stroke"], name)

    def test_over_the_photograph_its_edge_is_lighter(self):
        light = lambda c: sum(int(c[i:i + 2], 16) for i in (1, 3, 5))       # noqa: E731
        for name in ("s1", "rain"):
            self.assertGreater(light(self.m["photo"][name]), light(self.m["plain"][name]) + 150)

    def test_a_deck_across_it_is_solid_and_lies_over_it(self):
        # A deck is painted see-through, and the swale's blue lay on its boards.
        got = self.m["decks"]
        self.assertEqual(got["laid"], {"bridge": 0.95, "terrace": 0.4, "wide": 0.95, "walk": 0.95})
        self.assertEqual(got["above"], [True, True], "the water runs over the boards")
        self.assertEqual(got["away"]["bridge"], 0.4, "the swale was dragged away")
        self.assertEqual(got["back"], got["laid"])
        self.assertEqual(got["moved"], dict(got["laid"], bridge=0.4), "the deck was")

    def test_taken_away_nothing_of_it_is_left(self):
        self.assertEqual(self.m["removed"], {"gone": 3, "kept": False})


if __name__ == "__main__":
    unittest.main()
