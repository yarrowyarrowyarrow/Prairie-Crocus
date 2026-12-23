"""
tests/test_uprights.py — hedges, boards and stone (V4.82, F393; the owner, 23
December 2026: "Lawn, beds and road").

``html/scene3d/02i-uprights.js`` lays the ground's way of making a surface
(``02g-ground.js``, ``02h-groundlook.js``) on what stands along a line. What would
show from a walk and fail nothing else:

* leaves **upside down**, or lit from the wrong side: a face has to say which way
  its picture runs, and its corners have to go round the way its light says;
* a hedge that is **not the size it was drawn at**, or that a corner tears open;
* a raised bed's board **cut in two** lengthways, and a frame whose corners are in
  the same place twice, which flicker;
* a bare hedge that is a solid brown block again, or as empty at its top as at its
  foot;
* shoots **darker** than the hedge they stand out of: they were, by a picture whose
  empty part said "turned from the sun";
* the plain blocks gone where the made ones cannot be drawn.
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
CORE = ROOT / "html" / "vendor" / "three" / "three.core.js"

#: A line, its height and its width: as a hedge is drawn, and as it might be.
LINES = {
    "straight": ([[1, 9], [4.4, 9]], 1.5, 1.0),
    "round a corner": ([[1.5, 13], [1.5, 18], [6, 18]], 1.5, 1.0),
    "aslant and short": ([[0, 0], [0.8, 0.7]], 2.5, 1.5),
    "low and wide": ([[0, 0], [6, 1]], 0.5, 2.0),
    "tall and thin": ([[0, 0], [0, -7]], 3.0, 0.5),
    "back on itself": ([[0, 0], [5, 0], [5.6, 2.4], [2, 4]], 1.8, 0.9),
}


def _js(name: str) -> str:
    return (JS / name).read_text(encoding="utf-8")


def _cut(name: str, chunk: str) -> str:
    return re.search(r"^function " + name + r"\(.*?^\}", _js(chunk), re.S | re.M).group(0)


def _run(script: str):
    """``script`` with three.js's own geometry (its core, which imports nothing)
    and the chunks a line is drawn with. ``slope`` is the ground's rise a metre."""
    chunks = "\n".join((_cut("mulberry32", "01-core.js"), _cut("_boxBetween", "02c-site.js"), _cut("_stops", "02c-site.js"),
                        _js("02g-ground.js"), _js("02h-groundlook.js"), _js("02i-uprights.js")))
    return run_node(f"""
(async () => {{
  const src = require('fs').readFileSync({json.dumps(str(CORE))});
  const THREE = await import('data:text/javascript;base64,' + src.toString('base64'));
  let slope = 0; const groundHeightAt = (x, y) => slope * x + slope * 0.5 * y;
  {chunks}
  {_TOLD}
  {script}
}})().catch((e) => {{ console.error(e); process.exit(1); }});""")


#: What a shape says of itself, a triangle at a time and by how large each is:
#: `wound`, it goes round the way its light says; `along` and `across`, its picture
#: runs the way `aTan` says and the way up from that; `upright`, on what stands,
#: that way is up, and `pull`, how far the picture is stretched (the middle nine tenths).
_TOLD = """
  function told(geo) {
    const p = geo.attributes.position, n = geo.attributes.normal, f = geo.attributes.aFace, t = geo.attributes.aTan, ix = geo.index, V = (a, i) => [a.getX(i), a.getY(i), a.getZ(i)];
    const sub = (a, b) => a.map((v, k) => v - b[k]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], mean = (a, k) => _upUnit([0, 1, 2].map((q) => k.reduce((s, i) => s + V(a, i)[q], 0)));
    const got = { all: 0, wound: 0, laid: 0, along: 0, across: 0, stands: 0, upright: 0 }, pull = [], over = [];
    for (let i = 0; i < ix.count; i += 3) {
      const k = [0, 1, 2].map((j) => ix.getX(i + j)), [a, b, c] = k.map((j) => V(p, j)), e = sub(b, a), g = sub(c, a), x = _upCross(e, g), area = Math.hypot(...x) / 2;
      if (area < 1e-6) continue;
      const N = mean(n, k), T = mean(t, k), B = _upCross(N, T); got.all += area; if (dot(x, N) > 0) got.wound += area;
      const u = k.map((j) => f.getX(j)), v = k.map((j) => f.getY(j)), du = [u[1] - u[0], u[2] - u[0]], dv = [v[1] - v[0], v[2] - v[0]], det = du[0] * dv[1] - du[1] * dv[0];
      if (Math.abs(det) < 1e-7) continue;
      const U = e.map((_, q) => (e[q] * dv[1] - g[q] * dv[0]) / det), W = e.map((_, q) => (g[q] * du[0] - e[q] * du[1]) / det);
      got.laid += area; if (dot(U, T) > 0) got.along += area; if (dot(W, B) > 0) got.across += area;
      if (Math.abs(x[1]) < area) { got.stands += area; if (W[1] > 0) got.upright += area; pull.push([Math.hypot(...U), area], [Math.hypot(...W), area]); }
    }
    pull.sort((q, r) => q[0] - r[0]); const sum = pull.reduce((s, q) => s + q[1], 0); let was = 0, lo = null, hi = null; for (const [v, w] of pull) { was += w; if (lo === null && was > sum * 0.05) lo = v; if (was < sum * 0.95) hi = v; }
    return { wound: got.wound / got.all, along: got.along / got.laid, across: got.across / got.laid, upright: got.upright / (got.stands || 1), laid: got.laid / got.all, pull: [lo, hi], area: got.all };
  }
  // Where it lies: how low and how high over the ground under it, how far from its line.
  function lies(geo, pts) {
    const p = geo.attributes.position; let low = 1e9, high = -1e9, out = 0;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = -p.getZ(i), z = p.getY(i) - groundHeightAt(x, y); low = Math.min(low, z); high = Math.max(high, z); let near = 1e9;
      for (let k = 0; k + 1 < pts.length; k++) { const [ax, ay] = pts[k], [bx, by] = pts[k + 1], dx = bx - ax, dy = by - ay, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))); near = Math.min(near, Math.hypot(x - ax - t * dx, y - ay - t * dy)); }
      out = Math.max(out, near);
    }
    return { low, high, out };
  }
"""


@skip_without_node
class TheTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = _run("""console.log(JSON.stringify({ leaf: Object.keys(HEDGE_LEAF), turns: Object.keys(HEDGE_LEAF).filter((k) => HEDGE_LEAF[k].fall),
          bare: Object.keys(HEDGE_BARE), young: Object.keys(HEDGE_YOUNG), looks: Object.keys(UPRIGHT_LOOK), make: Object.keys(GROUND_MAKE),
          of: Object.fromEntries(Object.entries(GROUND_OF).map(([k, v]) => [k, v.make])), board: GROUND_OF.boards.each, high: GROUND_OF.boards.size, wall: GROUND_OF.stones.tall, across: GROUND_OF.stones.size,
          tones: Object.values(HEDGE_LEAF).flatMap((L) => [..._upTones(L, ''), ...(L.fall ? _upTones(L, '_fall') : [])]) }));""")

    def test_every_kind_of_hedge_has_its_leaves(self):
        from src.yard_kinds import HEDGE_KINDS
        kinds = {k for k, _words in HEDGE_KINDS}
        for table in ("leaf", "bare", "young"):
            with self.subTest(table):
                self.assertEqual(set(self.t[table]), kinds)
        # A cedar is green all year; its kind is `evergreen` in HEDGE_LOOK.
        self.assertEqual(set(self.t["turns"]), kinds - {"cedar"})
        self.assertIn("cedar: { green: 0x35593f, evergreen: true }", _js("02d-kinds.js"))
        for kind in kinds:
            for square in [f"hedge_{kind}", f"sprig_{kind}"] + [f"{s}_{kind}_fall" for s in ("hedge", "sprig") if kind != "cedar"]:
                self.assertIn(square, self.t["of"])

    def test_every_square_has_what_makes_it(self):
        for name, make in self.t["of"].items():
            with self.subTest(name):
                self.assertIn(make, self.t["make"])
        for tone in self.t["tones"]:
            self.assertTrue(all(0 <= v <= 1 for v in tone), tone)

    def test_a_bed_and_a_wall_are_whole_boards_and_courses(self):
        from src.yard_kinds import RAISED_CM, WALL_HEIGHT_M
        for cm, _words in RAISED_CM:
            with self.subTest(cm):
                self.assertAlmostEqual((cm / 100 / self.t["board"]) % 1, 0, places=6)
        self.assertAlmostEqual((self.t["high"] / self.t["board"]) % 1, 0, places=6)
        self.assertEqual(self.t["wall"], WALL_HEIGHT_M)
        self.assertAlmostEqual((self.t["across"] / self.t["wall"]) % 1, 0, places=6)


@skip_without_node
class TheShapes(unittest.TestCase):
    """Every kind of hedge along every line, in leaf and bare, level and up a slope."""

    @classmethod
    def setUpClass(cls):
        got = _run(f"""
  const LINES = {json.dumps(LINES)}, out = {{ body: {{}}, bare: {{}}, box: {{}} }};
  for (const at of [0, 0.12]) for (const name in LINES) for (const key of ['cotoneaster', 'caragana', 'cedar']) {{
    slope = at; const [pts, h, w] = LINES[name], id = name + (at ? ', uphill' : '') + ', ' + key;
    const s = hedgeShape(pts, h, w, key, null, 0.035), shoots = hedgeShoots(s, 2 * _UP_SPRIG, 46, 5003, _HEDGE_GROWS[key] ? 0.45 : 0.66, 0);
    out.body[id] = {{ body: told(s.geo), shoots: told(shoots), at: lies(s.geo, pts), tips: lies(shoots, pts), h, w }};
    const inset = Math.min(0.12, w * 0.12), b = hedgeShape(pts, h, w, key, null, inset), twigs = hedgeShoots(b, 2 * _UP_SPRIG, 70, 5003, 0.45, 0.4), [shell, stems] = hedgeStems(b, pts, w, null, GROUND_OF.hedge_bare.size, 709);
    out.bare[id] = {{ body: told(shell), stems: told(stems), shoots: told(twigs), at: lies(shell, pts), within: lies(stems, pts), tips: lies(twigs, pts), h, w }};
  }}
  slope = 0; const ring = [[3, 4], [6, 4], [6, 5.2], [3, 5.2], [3, 4]], run = uprightRun(ring, null, 0.45, 0.1), boxes = run.map((g) => {{ g.computeBoundingBox(); const b = g.boundingBox; return [b.min.x, -b.max.z, b.max.x, -b.min.z, b.min.y, b.max.y]; }});
  out.frame = {{ boxes, told: run.map(told) }};
  out.fence = [told(uprightBox(0, 0, 2.4, 0, null, 0.04, 1.72, 0.03, true, 2.4)), told(uprightBox(1, 1, 2.2, 2.6, null, 0.04, 1.72, 0.03, true, 0))];
  slope = 0.12; out.uphill = told(uprightBox(0, 0, 2, 1, null, 0, 1.2, 0.2, false, 1));
  console.log(JSON.stringify(out));""")
        cls.got = got

    def _each(self, *kinds) -> list:
        """Every hedge drawn that way: its name and what it says of itself."""
        return [(f"{kind}: {name}", row) for kind in kinds for name, row in self.got[kind].items()]

    def test_each_goes_round_the_way_its_light_says(self):
        for name, row in self._each("body", "bare"):
            for part in {"body", "shoots", "stems"} & set(row):
                with self.subTest(name, part=part):
                    self.assertGreater(row[part]["wound"], 0.98)

    def test_each_picture_runs_the_way_it_says_and_is_the_right_way_up(self):
        for name, row in self._each("body", "bare"):
            for part in {"body", "shoots", "stems"} & set(row):
                with self.subTest(name, part=part):
                    self.assertGreater(row[part]["along"], 0.98)
                    self.assertGreater(row[part]["across"], 0.98)
            with self.subTest(name):
                self.assertGreater(row["body"]["upright"], 0.99)
                self.assertGreater(row["body"]["laid"], 0.97, "a face with no place on the square")

    def test_leaves_are_the_size_they_are(self):
        for name, row in self._each("body"):
            with self.subTest(name):
                low, high = row["body"]["pull"]
                self.assertGreater(low, 0.8, "squeezed")
                self.assertLess(high, 1.6 if "caragana" in name else 1.3, "stretched")      # let grow, it is lumpy

    def test_a_bare_hedge_is_no_squashed_picture(self):
        """As tall as the hedge, its stems are as much wider: across as up."""
        for name, row in self._each("bare"):
            with self.subTest(name):
                low, high = row["stems"]["pull"]
                self.assertLess(high / low, 1.5)

    def test_what_is_inside_stays_inside(self):
        for name, row in self._each("bare"):
            with self.subTest(name):
                self.assertLess(row["within"]["out"], row["at"]["out"] + 0.02)
                self.assertLess(row["within"]["high"], row["at"]["high"])

    def test_it_is_the_size_it_was_drawn(self):
        for name, row in self._each("body"):
            with self.subTest(name):
                self.assertAlmostEqual(row["at"]["high"], row["h"], delta=0.05)
                self.assertLess(row["tips"]["high"], row["h"] + 0.26)
        for name, row in self._each("bare"):
            with self.subTest(name):
                self.assertLess(row["at"]["high"], row["h"] + 0.02)
                self.assertGreater(row["tips"]["high"], row["h"] - 0.02, "shorter with its leaves down")
        for name, row in self._each("body", "bare"):
            with self.subTest(name):
                self.assertGreater(row["at"]["out"], row["w"] * 0.32)
                self.assertLess(row["at"]["out"], row["w"] * 0.5 * 1.35 + 0.05)

    def test_it_stands_on_the_ground(self):
        for name, row in self._each("body", "bare"):
            with self.subTest(name):
                self.assertLess(row["at"]["low"], 0.0)
                self.assertGreater(row["at"]["low"], -0.35)

    def test_a_raised_bed_is_nailed_up_at_its_corners(self):
        """Each side runs over the end of the next: nowhere are two boards in
        one place, and nowhere is there a gap."""
        boxes, w = self.got["frame"]["boxes"], 0.1
        self.assertEqual(len(boxes), 4)
        self.assertAlmostEqual(sum((b[2] - b[0]) * (b[3] - b[1]) for b in boxes), 2 * w * (3 + 1.2), places=5)
        self.assertAlmostEqual(min(b[0] for b in boxes), 3 - w / 2, places=5)
        self.assertAlmostEqual(max(b[2] for b in boxes), 6 + w / 2, places=5)
        self.assertAlmostEqual(min(b[1] for b in boxes), 4 - w / 2, places=5)
        self.assertAlmostEqual(max(b[3] for b in boxes), 5.2 + w / 2, places=5)
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                over = [min(a[k + 2], b[k + 2]) - max(a[k], b[k]) for k in (0, 1)]
                self.assertFalse(min(over) > 1e-6, "two boards in one place")
        for b in boxes:
            self.assertAlmostEqual(b[5], 0.45, places=5)

    def test_boards_and_stones_are_laid_true(self):
        for name, rows in (("frame", self.got["frame"]["told"]), ("fence", self.got["fence"]), ("uphill", [self.got["uphill"]])):
            for row in rows:
                with self.subTest(name):
                    for what in ("wound", "along", "across", "laid"):
                        self.assertAlmostEqual(row[what], 1, places=6, msg=what)
                    self.assertAlmostEqual(row["pull"][0], 1, delta=0.02)
                    self.assertAlmostEqual(row["pull"][1], 1, delta=0.02)


LAT, LNG, NORTH = 53.55, -113.5, 1 / 111320            # a degree of latitude, a metre
EAST = NORTH / math.cos(math.radians(LAT))


def _line(style: str, points, **more) -> dict:
    return {"type": "Feature", "geometry": {"type": "LineString", "coordinates": [[LNG + e * EAST, LAT + n * NORTH] for e, n in points]},
            "properties": {"element_type": "hedgerow", "style": style, "kind": style, "hedge_id": f"{style}{points[0]}", "species": "", "width_m": 1.0, "spacing_m": 1.0, **more}}


@slow("builds every hedge's square and photographs a yard in the real viewer")
class InTheViewer(unittest.TestCase):
    """A hedge of each kind, a raised bed, a wall and the three fences, through a year."""
    MONTHS = {"july": 7, "september": 9, "october": 10, "january": 1}

    @classmethod
    def setUpClass(cls):
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium (set CHROME= to run this)")
        ry.use_throwaway_database()
        from src.permadesign_api import Project
        from src.yard_kinds import HEDGE_KINDS, HEDGE_SIZE_M
        cls.kinds, cls.size = [k for k, _words in HEDGE_KINDS], HEDGE_SIZE_M
        at = lambda e, n: (LAT + n * NORTH, LNG + e * EAST)
        project = Project.create("Yard", boundary=[at(e, n) for e, n in ((-10, -10), (10, -10), (10, 10), (-10, 10))], site_config={"latitude": LAT, "longitude": LNG})
        project.draw_area("bed", [at(-6, -6), at(-3, -6), at(-3, -4.8), at(-6, -4.8)], raised_cm=45)
        yard = project.as_dict()
        for i, kind in enumerate(cls.kinds):
            h, w = HEDGE_SIZE_M[kind]
            yard["features"].append(_line("hedge", [(-9.5 + i * 3.9, 0), (-6.3 + i * 3.9, 0)], hedge_kind=kind, height_m=h, width_m=w))
        for i, kind in enumerate(("rail", "board", "chain_link")):
            yard["features"].append(_line("fence", [(-8 + i * 4, 6), (-5 + i * 4, 6)], fence_kind=kind))
        yard["features"].append(_line("wall", [(4, 6), (8, 6)]))
        scenes = {name: ry.scene(yard, 5, month, 14) for name, month in cls.MONTHS.items()}
        src = _js("02i-uprights.js")
        squares = ["boards", "stones", "hedge_bare", "sprig_bare"] + [f"{s}_{k}{f}" for k in cls.kinds for s in ("hedge", "sprig") for f in ([""] if k == "cedar" else ["", "_fall"])]
        # The first of them, from three metres off its sunny side.
        light = {"scene": "july", "name": cls.kinds[0], "at": [-7.9, 1.0, 3.2], "to": [-7.9, 0.8, 0]}
        assert "GROUND_OF['hedge_' + k + fall]" in src
        srv = ry.Server({"/__yard/job.json": {"squares": squares, "scenes": scenes, "light": light}})
        try:
            dom = ry.run_probe(srv.url("upright_probe.html?job=/__yard/job.json"), budget_ms=60000)
        finally:
            srv.stop()
        match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
        errors = re.search(r'<pre id="probe-errors">(.*?)</pre>', dom, re.S)
        if match is None:
            raise AssertionError("the probe did not finish: " + (errors.group(1) if errors else dom[-400:]))
        cls.got = json.loads(match.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
        cls.errors = errors.group(1) if errors else ""

    def _rows(self, scene: str) -> dict:
        return {r["name"]: r for r in self.got["scenes"][scene]}

    def test_nothing_failed(self):
        self.assertFalse(self.got.get("error"), self.got.get("error"))
        self.assertFalse(self.errors.strip(), self.errors)
        self.assertTrue(self.got["renderer"], "building a square left the renderer changed")

    def test_every_line_is_made_of_what_it_is(self):
        want = {"frames": "boards", "fences": "boards", "fences:board": "boards", "fence-panels:board": "boards", "walls": "stones"}
        rows = self._rows("july")
        for name, square in want.items():
            with self.subTest(name):
                self.assertTrue(rows[name]["own"], "a plain block")
                self.assertEqual(rows[name]["look"], square)
        self.assertTrue(rows["fence-panels:chain_link"]["clear"], "a mesh nobody sees through")
        self.assertAlmostEqual(rows["frames"]["high"], 0.45, delta=0.02)
        self.assertAlmostEqual(rows["walls"]["high"], 1.2, delta=0.02)

    def test_a_hedge_is_leaves_then_turns_then_twigs(self):
        for kind in self.kinds:
            evergreen = kind == "cedar"
            for month, body in (("july", f"hedge_{kind}"), ("september", f"hedge_{kind}" + ("" if evergreen else "_fall")),
                                ("october", f"hedge_{kind}" if evergreen else "hedge_bare"), ("january", f"hedge_{kind}" if evergreen else "hedge_bare")):
                with self.subTest(kind, month=month):
                    rows = self._rows(month)
                    self.assertEqual(rows[f"hedges:{kind}"]["look"], body)
                    self.assertEqual(rows[f"hedge-shoots:{kind}"]["look"], body.replace("hedge_", "sprig_"))
                    self.assertEqual(f"hedge-stems:{kind}" in rows, body == "hedge_bare")
                    self.assertEqual(rows[f"hedges:{kind}"]["snow"], month == "january")
                    # As tall as it was drawn, whatever is on it.
                    self.assertGreater(rows[f"hedge-shoots:{kind}"]["high"], self.size[kind][0] - 0.03)
                    self.assertLess(rows[f"hedge-shoots:{kind}"]["high"], self.size[kind][0] + 0.26)

    def test_what_stands_inside_a_bare_hedge_casts_no_shadow_of_its_own(self):
        """Some of it would shade the far side of the twigs, and some not: they
        came out in dark patches half a metre wide."""
        rows = self._rows("january")
        self.assertTrue(rows["hedges:lilac"]["casts"])
        self.assertFalse(rows["hedge-stems:lilac"]["casts"])

    def test_each_picture_is_the_colour_of_what_it_is(self):
        c = {k: q["colour"] for k, q in self.got["squares"].items()}
        for kind in self.kinds:
            for part in ("hedge", "sprig"):
                with self.subTest(f"{part}_{kind}"):
                    r, g, b = c[f"{part}_{kind}"]
                    self.assertGreater(g, max(r, b) + 5, "not green")
        r, g, b = c["hedge_cotoneaster_fall"]
        self.assertGreater(r, g + 20, "a cotoneaster does not turn")
        for wood in ("boards", "hedge_bare"):
            r, g, b = c[wood]
            self.assertTrue(r > g > b, (wood, c[wood]))
        self.assertLess(max(c["stones"]) - min(c["stones"]), 25)

    def test_a_bare_hedge_is_stems_with_twigs_above(self):
        q = self.got["squares"]["hedge_bare"]
        self.assertLess(q["foot"], 0.45, "no seeing between its stems")
        self.assertGreater(q["high"], q["foot"] + 0.15, "as thin at its top as at its foot")
        for name in ("hedge_cotoneaster", "boards", "stones"):
            self.assertEqual(self.got["squares"][name]["all"], 1, f"a hole in {name}")

    def test_a_cut_out_is_as_bright_at_its_edges(self):
        """The empty part of a cut-out said "turned from the sun", and as its
        picture shrank with distance every shoot went dark."""
        for name, q in self.got["squares"].items():
            if name.startswith("sprig_") or name == "hedge_bare":
                with self.subTest(name):
                    self.assertGreater(q["all"], 0.05)
                    self.assertLess(q["all"], 0.8)
                    self.assertLessEqual(q["empty"], 1)
        body, both = self.got["light"]
        self.assertLess(abs(both - body) / body, 0.15, f"{body} without its shoots, {both} with them")

    def test_it_is_plain_where_it_cannot_be_photographed(self):
        for how in ("stylised", "blind"):
            with self.subTest(how):
                rows = {r["name"]: r for r in self.got["plain"][how]}
                self.assertEqual([n for n, r in rows.items() if r["own"]], [])
                self.assertEqual([n for n in rows if n.startswith("hedge-")], [])
                for kind in self.kinds:
                    self.assertAlmostEqual(rows[f"hedges:{kind}"]["high"], self.size[kind][0], delta=0.03)
                self.assertAlmostEqual(rows["walls"]["high"], 1.2, delta=0.02)


if __name__ == "__main__":
    unittest.main()
