"""
tests/test_ground_look.py — the ground is built of what it is made of (V4.81,
F393; the owner, 23 December 2026: "Lawn, beds and road").

``html/scene3d/02g-ground.js`` builds a square of each ground out of blades,
crumbs, chips or stones and photographs it; ``02h-groundlook.js`` lays it over
the yard and lights it. What would show from a walk and fail nothing else:

* a **seam**: a square is laid side by side with itself, so its edges have to
  meet, or a yard is ruled in one-metre lines;
* a **ring round the walker**: underfoot the eye's line is followed blade by
  blade, and farther off the mean of that is drawn. If the two are not as bright
  as each other, a circle walks with you;
* **grass where there is none**: blades hang over a bed's edge only where lawn is
  what lies outside it;
* a surface that **hides** what grows in it, which is V4.76's fault: all of this
  is still paint;
* no picture at all on a machine that cannot take one: it keeps the painted look.
"""

import json
import math
import os
import pathlib
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import run_node, skip_without_node, slow                # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts")]
JS = ROOT / "html" / "scene3d"

LAT, LNG, NORTH = 53.55, -113.5, 1 / 111320            # a degree of latitude, a metre
EAST = NORTH / math.cos(math.radians(LAT))
#: Laid stones, whose joints a square's edge may run along.
LAID = {"flagstone", "pavers", "course", "deck", "stepping_stones"}
#: Looks of the snow and not of a surface (html/scene3d/02j-snow.js).
SNOW = {"snow", "field", "roof"}


def _tables() -> dict:
    src = "".join((JS / name).read_text(encoding="utf-8") for name in ("02g-ground.js", "02h-groundlook.js"))
    looks = re.search(r"const SURFACE_LOOK = \{.*?\n\};", (JS / "02c-site.js").read_text(encoding="utf-8"), re.S).group(0)
    more = re.search(r"Object\.assign\(SURFACE_LOOK, \{.*?\n\}\);", (JS / "02d-kinds.js").read_text(encoding="utf-8"), re.S).group(0)
    return run_node("const THREE = { Vector4: function () {} };\n" + looks + more + src + """
console.log(JSON.stringify({ of: Object.fromEntries(Object.entries(GROUND_OF).map(([k, v]) => [k, { make: v.make, like: v.like || null }])),
  make: Object.keys(GROUND_MAKE), look: GROUND_LOOK, surfaces: Object.keys(SURFACE_LOOK) }));""")


class AStreetIsMeasuredAlongItself(unittest.TestCase):
    @skip_without_node
    def test_a_walk_that_follows_the_yard(self):
        """Its slabs and its rims are laid by `aRun`. Its other side may be the
        yard's outline since V4.94 (src/scene_site.py), so its ring is no longer
        four corners: the slabs still run square to the street, and where it
        fills a cut corner it is a slab and a half wide and goes on past that."""
        from src import scene_site
        lot = [(-7.5, -20.0), (4.0, -20.0), (7.5, -16.5), (7.5, 20.0), (-7.5, 20.0)]
        yard = scene_site._Along(lot, scene_site._facing(lot, 180.0))
        walk, road = yard.walk(), yard.strip(yard.edge + 4.5, yard.edge + 12.5)
        src = (JS / "02h-groundlook.js").read_text(encoding="utf-8")
        cut = re.search(r"\nfunction groundRun\(.*?\n\}\n", src, re.S).group(0)
        got = run_node("""
const THREE = { BufferAttribute: function (a) { this.a = a; } };
%s
const of = (ring) => { const at = {}, pos = { count: ring.length, getX: (i) => ring[i][0], getZ: (i) => -ring[i][1] };
  const len = groundRun({ attributes: { position: pos }, setAttribute: (k, v) => { at[k] = v.a; } }, ring, 0);
  return { len, run: ring.map((_p, i) => Array.from(at.aRun.slice(i * 3, i * 3 + 3))) }; };
console.log(JSON.stringify({ walk: of(%s), road: of(%s) }));""" % (cut, json.dumps(walk), json.dumps(road)))
        for name, ring, wide in (("walk", walk, scene_site.SIDEWALK_WIDTH_M), ("road", road, scene_site.ROAD_WIDTH_M)):
            with self.subTest(name):
                run = got[name]["run"]
                self.assertAlmostEqual(got[name]["len"], 15 + 2 * scene_site.STREET_RUN_M, places=1)
                for (x, y), (along, across, half) in zip(ring, run):
                    self.assertAlmostEqual(half, wide / 2, places=2)
                    self.assertAlmostEqual(along, abs(x - ring[0][0]), places=2, msg="metres of street, from its end")
                self.assertAlmostEqual(abs(run[0][1]), wide / 2, places=2)
                self.assertAlmostEqual(run[0][1], -run[-1][1], places=2, msg="its two sides are as far from its middle")
        self.assertAlmostEqual(max(abs(r[1]) for r in got["walk"]["run"]), scene_site.SIDEWALK_WIDTH_M / 2 + 3.5, places=1)


class TheTables(unittest.TestCase):
    @skip_without_node
    def test_every_row_names_what_there_is(self):
        t = _tables()
        for kind, row in t["look"].items():
            with self.subTest(kind):
                if kind not in SNOW:
                    self.assertIn(kind, t["surfaces"], "a look for a surface nothing draws")
                self.assertIn(row["of"], t["of"])
                self.assertIn(row.get("asleep", "lawn"), t["of"])
        for kind, row in t["of"].items():
            with self.subTest(kind):
                self.assertIn(row["make"], t["make"])
                self.assertIn(row["like"] or "lawn", t["of"])

    @skip_without_node
    def test_what_the_owner_asked_for_has_its_own(self):
        self.assertLessEqual({"lawn", "bed", "mulch", "road", "sidewalk"}, set(_tables()["look"]))


class SteppingStones(unittest.TestCase):
    """Laid as a pattern they were cut along the path's edge, half stones all the
    way down it. Each is laid by itself now."""
    PATHS = {"narrow": [[0, 0], [1, 0], [1, 13], [0, 13]],
             "aslant": [[0, 0], [7, 7], [6.3, 7.7], [-0.7, 0.7]],
             "bent": [[0, 0], [4, 0], [4, 4], [3, 4], [3, 1], [0, 1]],
             "wide": [[0, 0], [5, 0], [5, 3], [0, 3]],
             "thinner than a stone": [[0, 0], [0.4, 0], [0.4, 6], [0, 6]]}

    @classmethod
    @skip_without_node
    def setUpClass(cls):
        src = "".join((JS / n).read_text(encoding="utf-8") for n in ("02g-ground.js", "02h-groundlook.js"))
        cut = lambda name, f: re.search(r"^function " + name + r"\(.*?^\}", (JS / f).read_text(encoding="utf-8"), re.S | re.M).group(0)
        cls.laid = run_node("const THREE = { Vector4: function () {} };\n" + cut("_stops", "02c-site.js") + "\n" + cut("_inRing", "02d-kinds.js") + "\n" + src
                            + f"\nconst P = {json.dumps(cls.PATHS)};\nconsole.log(JSON.stringify({{ stone: STONE_M, step: STONE_STEP_M, "
                              "laid: Object.fromEntries(Object.entries(P).map(([k, r]) => [k, stoneSpots(r)])) }));")

    @staticmethod
    def _edge(x, y, ring) -> float:
        best = 1e9
        for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
        return best

    def test_no_stone_is_cut_by_the_edge(self):
        from src.geometry import in_ring
        for name, ring in self.PATHS.items():
            for x, y, size, _turn in self.laid["laid"][name]:
                with self.subTest(name, x=round(x, 2), y=round(y, 2)):
                    self.assertTrue(in_ring(x, y, ring))
                    self.assertGreaterEqual(self._edge(x, y, ring) + 0.02, self.laid["stone"] * size)

    def test_they_go_all_the_way_and_do_not_touch(self):
        for name, ring in self.PATHS.items():
            spots = self.laid["laid"][name]
            with self.subTest(name):
                near = [min(math.hypot(a[0] - b[0], a[1] - b[1]) for b in spots if b is not a) for a in spots]
                self.assertGreater(min(near), 2 * 0.27 * min(s[2] for s in spots) * 0.95)
                self.assertLess(max(near), 1.0, "a gap no foot steps over")
        ys = [s[1] for s in self.laid["laid"]["narrow"]]
        self.assertLess(min(ys), 0.6)
        self.assertGreater(max(ys), 12.0)

    def test_on_a_narrow_path_they_fall_left_and_right(self):
        xs = [s[0] - 0.5 for s in self.laid["laid"]["narrow"]]
        turns = sum(a * b < 0 for a, b in zip(xs, xs[1:]))
        self.assertGreater(turns, 0.7 * (len(xs) - 1))


class TheYardForTheOwner(unittest.TestCase):
    @skip_without_node
    def test_it_has_every_ground_and_a_street(self):
        """``docs/walks/the-ground.perma.geojson``: ``python tools/ground_walk.py`` writes it."""
        from src import yard_kinds
        from src.project import load_project
        project = load_project(str(ROOT / "docs" / "walks" / "the-ground.perma.geojson"))
        self.assertEqual(project["properties"]["site_config"]["street_side"], "south")
        there = {yard_kinds.look_of(f) for f in project["features"] if f["geometry"]["type"] == "Polygon"}
        want = set(_tables()["look"]) - {"road", "sidewalk", "lawn", "quiet_lawn"} - SNOW     # the street, what lies under and round all of it, and over it
        # a planted meadow, a seeded one and a rain garden's floor are seasons or parts of these
        self.assertEqual(want - there - {"young_meadow", "seeded", "rain_floor"}, set(), "run python tools/ground_walk.py")


def _ring(points) -> list:
    return [[LNG + e * EAST, LAT + n * NORTH] for e, n in [*points, points[0]]]


BED, PATH = [(-5, -4), (-1, -4), (-1, -1), (-5, -1)], [(-3.6, -8), (-2.6, -8), (-2.6, 3), (-3.6, 3)]


@slow("builds every ground's square and photographs a yard in the real viewer")
class InTheViewer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium (set CHROME= to run this)")
        ry.use_throwaway_database()
        from src.permadesign_api import Project
        from src.yard_kinds import drawn_props
        yard = Project.create("Yard", boundary=[(LAT + n * NORTH, LNG + e * EAST) for e, n in ((-8, -8), (8, -8), (8, 8), (-8, 8))]).as_dict()
        yard.setdefault("properties", {}).setdefault("site_config", {}).update(latitude=LAT, longitude=LNG, street_side="south")
        for kind, points in (("bed", BED), ("mulch", [(2, -4), (5, -4), (5, -1), (2, -1)]), ("path", PATH)):
            area = ry._shape(kind, _ring(points))
            area["properties"].update(drawn_props(kind))
            yard["features"].insert(0, area)
        july, january = ry.scene(yard, 5, 7, 13), ry.scene(yard, 5, 1, 13)
        for s in (july, january):
            s["mulch_rings"] = [[6.5, 5, 0.6]]
        april, october = ry.scene(yard, 5, 4, 13), ry.scene(yard, 5, 10, 13)
        #: The same with no lawn of its own: round it a lawn, as round any yard, and a meadow.
        open_ = {**july, "surfaces": [s for s in july["surfaces"] if s["kind"] != "lawn"], "mulch_rings": []}
        bare = {**open_, "ground": "meadow"}
        #: Plants on a map, with nothing drawn and no street.
        empty = {**open_, "surfaces": [], "street": None, "lines": [], "buildings": []}
        cls.kinds = re.findall(r"^  (\w+): \{ make: '(?!fringe)", (JS / "02g-ground.js").read_text(encoding="utf-8"), re.M)
        #: A look down at each from a person's height, a metre and a half ahead.
        levels = [[k, [x, 1.65, y + 1.5], [x, 0, y]] for k, x, y in (("lawn", 6, 0), ("bed", -4.4, 2.6), ("mulch", 3.5, 2.6), ("road", 0, 16))]
        from src.project import load_project
        #: The owner's yard at four on a July afternoon: the sun is all but along
        #: the front of the house. From six metres, and with no windows in it.
        grazed = ry.scene(load_project(str(ROOT / "docs" / "walks" / "the-ground.perma.geojson")), 5, 7, 16)
        for b in grazed["buildings"]:
            b["windows"] = []
        wall = {"scene": grazed, "at": [-1, 2.2, -0.2], "to": [-1, 2.2, -6.2]}
        srv = ry.Server({"/__yard/job.json": {"squares": cls.kinds, "levels": levels, "wall": wall,
                                              "scenes": {"july": july, "april": april, "october": october, "january": january, "open": open_, "bare": bare, "empty": empty}}})
        try:
            dom = ry.run_probe(srv.url("ground_probe.html?job=/__yard/job.json"), budget_ms=240000)
        finally:
            srv.stop()
        match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
        errors = re.search(r'<pre id="probe-errors">(.*?)</pre>', dom, re.S)
        if match is None:
            raise AssertionError("the probe did not finish: " + (errors.group(1) if errors else dom[-400:]))
        cls.got = json.loads(match.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
        cls.errors = errors.group(1) if errors else ""

    def test_nothing_failed(self):
        self.assertFalse(self.got.get("error"), self.got.get("error"))
        self.assertFalse(self.errors.strip(), self.errors)
        self.assertTrue(self.got["renderer"], "building a square left the renderer changed")

    def test_a_square_meets_itself(self):
        self.assertGreater(len(self.kinds), 9)
        for kind in self.kinds:
            with self.subTest(kind):
                q = self.got["squares"][kind]
                self.assertIsNotNone(q, "no picture was taken")
                if kind not in LAID:
                    self.assertLess(max(q["across"], q["along"]), 1.35, "its edges do not meet")
                self.assertGreater(q["sun"], 0.3)
                self.assertGreater(q["sky"], 0.4)

    def test_each_is_the_colour_of_what_it_is(self):
        c = {k: q["colour"] for k, q in self.got["squares"].items()}
        self.assertGreater(c["lawn"][1], max(c["lawn"][0], c["lawn"][2]) + 12, "a lawn is not green")
        self.assertGreater(c["lawn_asleep"][0], c["lawn_asleep"][2] + 25, "last year's grass is not straw")
        for soil in ("bed", "mulch"):
            self.assertTrue(c[soil][0] > c[soil][1] > c[soil][2], (soil, c[soil]))
        for grey in ("road", "sidewalk"):
            self.assertLess(max(c[grey]) - min(c[grey]), 20, (grey, c[grey]))
        self.assertGreater(sum(c["sidewalk"]), sum(c["road"]) + 150)

    def _rows(self, scene: str) -> dict:
        return {r["name"]: r for r in self.got["scenes"][scene]}

    def test_every_ground_of_a_summer_yard_is_its_own(self):
        rows = self._rows("july")
        for name in ("surface:lawn", "surface:bed", "surface:mulch", "mulch-rings", "street:road", "street:sidewalk"):
            with self.subTest(name):
                self.assertTrue(rows[name]["own"], "it is still painted")
        self.assertNotIn("fringe", self._rows("january"), "grass through the snow")       # what January draws: tests/test_yard_year.py

    def test_it_is_paint_and_hides_nothing(self):
        for scene, rows in self.got["scenes"].items():
            for r in rows:
                with self.subTest(scene, name=r["name"]):
                    self.assertFalse(r["depth"], "it hides the foot of what stands in it")
                    self.assertFalse(r["clear"], "drawn after the plants, it covers them")
                    self.assertLess(r["order"], 0, "drawn after what stands on it")

    def test_grass_hangs_over_an_edge_only_from_a_lawn(self):
        fringe = self._rows("july")["fringe"]
        self.assertGreater(fringe["pieces"], 60)
        self.assertGreater(fringe["order"], max(r["order"] for r in self.got["scenes"]["july"] if not r["name"].startswith("fringe")))
        (x0, y0), (x1, y1) = PATH[0], PATH[2]
        for x, y in fringe["at"]:                       # never in the middle of the path, where it crosses the bed
            self.assertFalse(x0 + 0.2 < x < x1 - 0.2 and y0 + 0.2 < y < y1 - 0.2, (x, y))
        across = [(x, y) for x, y in fringe["at"] if x0 + 0.2 < x < x1 - 0.2 and -4.2 < y < -0.8]
        self.assertEqual(across, [], "grass along a bed's edge under a path")
        for name in self._rows("bare"):
            self.assertFalse(name.startswith("fringe"), "blades from a lawn that is not there")

    def test_grass_hangs_over_the_street_from_both_sides(self):
        """The yard's own lawn over the walk's near edge, and over its far one
        and the curb the lawn that is round the yard (V4.97)."""
        rows = self._rows("july")
        own, quiet = rows["fringe"]["at"], rows["fringe:quiet_lawn"]["at"]
        walk = [y for x, y in own if y < -7.5 and abs(x) < 7]
        self.assertGreater(len(walk), 20, "none over the walk's edge at the yard")
        self.assertGreater(len([y for x, y in quiet if y < -9 and abs(x) < 7]), 40, "none past the walk")
        self.assertEqual([(x, y) for x, y in quiet if abs(x) < 7.5 and abs(y) < 7.5], [], "the lawn round the yard grows inside it")
        self.assertLess(max(abs(x) for x, _ in quiet), 40, "it goes on where nobody sees it")
        end = [(x, y) for x, y in own + quiet if PATH[0][0] + 0.3 < x < PATH[1][0] - 0.3 and -8.3 < y < -7.7]
        self.assertEqual(end, [], "grass across the path where it meets the walk")
        self.assertGreater(self._rows("open")["fringe:quiet_lawn"]["pieces"], 60, "a bed on the open ground has a cut edge")
        self.assertNotIn("fringe", self._rows("open"))

    def test_the_lawn_outside_is_the_yards_own_and_paler_in_every_month(self):
        """One tint over the green square and the sleeping one was salmon in
        April: each season has its own (GROUND_TINT.quiet_lawn)."""
        light = lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        for month in ("april", "july", "october"):
            with self.subTest(month):
                g = self.got["grounds"][month]
                self.assertEqual(g["look"], "quiet_lawn")
                own, out = g["own"], g["open"]
                self.assertTrue(1.25 < light(out) / light(own) < 1.7, (own, out))
                self.assertLess(abs(out[0] / out[1] - 1), abs(own[0] / own[1] - 1) + 0.03, f"another hue than the yard's: {own}, {out}")
        self.assertEqual(self.got["grounds"]["january"]["look"], "field")
        self.assertEqual(self.got["grounds"]["bare"]["look"], "")

    def test_a_yards_shade_ends_with_it(self):
        """What is on the picture's border goes on outward for ever: a tree on
        the outline laid a dark band across the neighbours' lawns (V4.97)."""
        above = self.got["above"]
        self.assertEqual(above["rim"], 255)
        lawn, rim, outside, crown = above["at"]
        self.assertLess(lawn[2], 2, "the open ground is worked out under the yard's own lawn")
        self.assertEqual([rim[2], outside[2]], [255, 255], "a gap round the yard where the ground is not drawn")
        self.assertLess(crown[0], 230, "the crown past the outline shades nothing")

    def test_the_ground_is_there_where_snow_was_shovelled(self):
        """What is not worked out is a flat colour, and it had been black: a black
        line where a cleared path meets the cleared walk (V4.97)."""
        self.assertGreater(self.got["crack"], 60)

    def test_what_a_yard_is_drawn_with_was_asked_for_ahead(self):
        """One it had not said is built while the window waits (28gb-aheadground.js)."""
        for name, got in self.got["wants"].items():
            with self.subTest(name):
                self.assertGreater(len(got["made"]), 0 if name == "empty" else 5)
                self.assertEqual(set(got["made"]) - set(got["wanted"]), set())

    def test_the_ground_runs_into_the_sky(self):
        """The haze was lighter than the sky it was meant for: a white line
        along the horizon, seen as soon as the ground below it was a lawn (V4.97)."""
        for when, reds in (("day", self.got["horizon"]), ("night", self.got["night"])):
            with self.subTest(when):
                self.assertGreater(max(reds) - min(reds), 5, f"not looking at the horizon: {reds}")
                steps = [abs(b - a) for a, b in zip(reds, reds[1:])]
                self.assertLess(max(steps), 5, f"an edge where the ground meets the sky: {reds}")

    def test_near_and_far_are_as_bright(self):
        for kind, (followed, mean) in self.got["levels"].items():
            with self.subTest(kind):
                self.assertLess(abs(followed - mean) / mean, 0.1, f"{followed} underfoot, {mean} from the same place as its mean")

    def test_soil_under_shrubs_is_dark_and_not_black(self):
        """V4.81 multiplied each crown's shade by the next one's, and a bed under
        three shrubs was a black pit."""
        sky = self.got["sky"]
        self.assertEqual(sky["open"], 1.0, "open ground is dimmed")
        self.assertTrue(0.45 < sky["six"] < sky["one"] < 0.8, sky)

    def test_a_wall_the_sun_grazes_is_not_striped(self):
        """Drawn two-sided it was in the shadow's own picture, and shaded itself
        in stripes a few centimetres wide. (Its boards have a grain of their own
        since V5.12: what they are with no shadow is no stripe.)"""
        lit, unlit = self.got["wall"]
        self.assertLess(lit - unlit, 0.004)           # 0.000; two-sided, 0.02
        self.assertLess(unlit, 0.02, "boards that are striped by themselves")

    def test_it_is_painted_where_it_cannot_be_photographed(self):
        for how in ("stylised", "blind"):
            with self.subTest(how):
                rows = self.got["plain"][how]
                self.assertGreater(len(rows), 4)
                self.assertEqual([r["name"] for r in rows if r["own"] or r["name"].startswith("fringe")], [])


if __name__ == "__main__":
    unittest.main()
