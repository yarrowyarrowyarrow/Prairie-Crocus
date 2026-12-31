"""
tests/test_paint_on_the_ground.py — what is laid on the ground lies on it (V5.13, F461).

The use test's first real yard, on the City's own heights, had shards of pale
grass standing through its lawn, its sidewalk and the lane behind it. The
ground's mesh and what is laid on it were cut into different triangles: over a
square of the heights whose corners are not in one plane (3 m a side, and hardly
one of a real yard is) the two were up to 14 cm apart, and 13% of the lawn was
under the ground. Every picture before it was of a yard on a smooth slope.

Now the ground's squares are about a metre, and a lawn, a road or a mulch ring is
cut along them (``drapedShape`` in ``02c-site.js``, ``shapedSurface`` in
``02n-lie.js``), so nothing of the ground can stand through one. The sums are run
under Node from the chunks themselves; ``tests/test_slope_render.py`` asks the
whole viewer the same on a slope.
"""

import json
import math
import pathlib
import random
import re
import unittest

from tests._support import run_node, skip_without_node

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_JS = _ROOT / "html" / "scene3d"
_THREE = (_ROOT / "html" / "vendor" / "three" / "three.core.js").as_uri()


def _cut(name: str, chunk: str) -> str:
    """One function out of a chunk, as it stands there."""
    text = (_JS / chunk).read_text(encoding="utf-8")
    return re.search(r"^function " + name + r"\(.*?^\}", text, re.S | re.M).group(0)


def _const(name: str, chunk: str) -> str:
    text = (_JS / chunk).read_text(encoding="utf-8")
    return re.search(r"^const " + name + r"\b.*?;", text, re.S | re.M).group(0)


def _bumpy(rows=15, cols=17, cell=3.0, seed=7):
    """Heights as a real lot has them: a slope, and a hand's breadth of bumps."""
    rng = random.Random(seed)
    return {"rows": rows, "cols": cols, "min_x": -cell * (cols - 1) / 2, "max_x": cell * (cols - 1) / 2,
            "min_y": -cell * (rows - 1) / 2, "max_y": cell * (rows - 1) / 2, "base_m": 660,
            "heights": [[round(0.06 * c + 0.03 * r + rng.uniform(-0.15, 0.15), 2)
                         for c in range(cols)] for r in range(rows)]}


def _turned(ring, degrees):
    a = math.radians(degrees)
    return [[x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)] for x, y in ring]


#: What a person draws, none of it along the heights' own squares.
RINGS = {
    "a lot": _turned([[-8, -14], [7, -14], [7, 15], [-8, 15]], 22),
    "a road past the heights": _turned([[-60, -4], [60, -4], [60, 4], [-60, 4]], 31),
    "a path": _turned([[-0.5, -9], [0.6, -9], [0.6, 9], [-0.5, 9]], -13),
    "an L": _turned([[0, 0], [9, 0], [9, 3], [3, 3], [3, 8], [0, 8]], 8),
    "a round bed": [[4 + 2.2 * math.cos(i * math.pi / 12), -3 + 2.2 * math.sin(i * math.pi / 12)] for i in range(24)],
    "a mulch ring": [[-5 + 0.5 * math.cos(i * math.pi / 8), 2 + 0.5 * math.sin(i * math.pi / 8)] for i in range(16)],
}


def _area(ring):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))) / 2


_RUN = """
(async () => {
const THREE = await import(%s);
%s
const T = %s, RINGS = %s, LIFT = 0.004, out = { rings: {} };
let SITE_LINES = null; const SITE_SHAPES = [];
const siteShapeAt = () => 0;
%s
const lines = (n) => [_groundLines(0, T.min_x, T.max_x, n(T.min_x, T.max_x, T.cols)), _groundLines(0, T.min_y, T.max_y, n(T.min_y, T.max_y, T.rows))];
// The height of the ground's mesh itself, wherever.
const meshOf = ([xs, ys]) => {
  const geo = _groundLaid(xs, ys, T), pos = geo.attributes.position, w = xs.length, n = ys.length;
  const cell = (all, v) => { let i = 0; while (i + 2 < all.length && all[i + 1] <= v) i++; return i; };
  const h = (i, j) => pos.getY((n - 1 - j) * w + i);
  return (x, y) => { const i = cell(xs, x), j = cell(ys, y), u = (x - xs[i]) / (xs[i + 1] - xs[i]), v = (y - ys[j]) / (ys[j + 1] - ys[j]);
    return u > v ? h(i, j) + u * (h(i + 1, j) - h(i, j)) + v * (h(i + 1, j + 1) - h(i + 1, j)) : h(i, j) + v * (h(i, j + 1) - h(i, j)) + u * (h(i + 1, j + 1) - h(i, j + 1)); };
};
const off = (mesh, past = 0) => { let worst = 0; for (let x = T.min_x - past; x <= T.max_x + past; x += 0.37) for (let y = T.min_y - past; y <= T.max_y + past; y += 0.41) worst = Math.max(worst, Math.abs(mesh(x, y) + 0.02 - landHeightAt(x, y, T))); return worst; };
out.asRead = off(meshOf(lines((a, b, n) => n)));
const [xs, ys] = lines(_groundFiner), mesh = meshOf([xs, ys]);
out.off = off(mesh); out.past = off(mesh, 45); out.cells = [xs.length, ys.length];
SITE_LINES = { xs, ys };
for (const k in RINGS) {
  const geo = drapedShape(RINGS[k], T, LIFT, 1), p = geo.attributes.position, ix = geo.index.array; let low = 1e9, high = -1e9, area = 0, up = 1;
  for (let i = 0; i < ix.length; i += 3) {
    const [A, B, C] = [ix[i], ix[i + 1], ix[i + 2]].map((q) => [p.getX(q), p.getY(q), -p.getZ(q)]);
    const turn = (B[0] - A[0]) * (C[2] - A[2]) - (C[0] - A[0]) * (B[2] - A[2]); area += turn / 2;      // (a triangle that faces down takes away)
    if (Math.abs(turn) < 1e-4) continue;
    for (let a = 0; a <= 4; a++) for (let b = 0; a + b <= 4; b++) { const s = a / 4, t = b / 4, at = [0, 1, 2].map((q) => A[q] + (B[q] - A[q]) * s + (C[q] - A[q]) * t), over = at[1] - mesh(at[0], at[2]); low = Math.min(low, over); high = Math.max(high, over); }
  }
  for (let i = 0; i < p.count; i++) up = Math.min(up, geo.attributes.normal.getY(i));
  out.rings[k] = { low, high, area, up, triangles: ix.length / 3 };
}
const flat = drapedShape(RINGS['a lot'], null, LIFT, 1); out.flat = { triangles: flat.index.count / 3, y: Array.from({ length: flat.attributes.position.count }, (_, i) => flat.attributes.position.getY(i)) };
console.log(JSON.stringify(out));
})().catch((e) => { console.error(e); process.exit(1); });
"""


@skip_without_node
class PaintLiesOnTheGround(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        consts = "\n".join([_const("_GROUND_REACH_M", "02-plants.js"), _const("_GROUND_CELL_M", "02-plants.js"),
                            _const("_EDGES", "02-plants.js"),
                            "const _GROUND_TILE_M = 9;"])
        fns = "\n".join([_cut(n, "02-plants.js") for n in ("_groundFiner", "_groundLines", "_groundLaid", "groundHeightAt", "landHeightAt",
                                                         "_edgesOf", "_edgeMean", "_linesRound", "heightPast")]
                        + [_cut("drapedShape", "02c-site.js")]
                        + [_cut(n, "02n-lie.js") for n in ("_lieHalf", "shapedSurface")])
        cls.got = run_node(_RUN % (json.dumps(_THREE), consts, json.dumps(_bumpy()), json.dumps(RINGS), fns))

    def test_the_ground_is_where_things_stand(self):
        """And the heights here are ones where, cut only where they were read, it
        was not: or this would pass against what it is for."""
        self.assertGreater(self.got["asRead"], 0.05)
        self.assertLess(self.got["off"], 0.02, "a plant's foot is off the ground it is drawn on")
        self.assertLess(self.got["past"], 0.02, "a neighbour's tree, past the heights that were read, is off the ground (F563)")
        self.assertLess(max(self.got["cells"]), 300)

    def test_none_of_the_ground_stands_through_what_is_laid_on_it(self):
        for name, r in self.got["rings"].items():
            with self.subTest(name):
                self.assertAlmostEqual(r["low"], 0.024, delta=0.002, msg="the ground is over it")
                self.assertAlmostEqual(r["high"], 0.024, delta=0.002, msg="it hangs over the ground")

    def test_it_covers_what_was_drawn_once(self):
        for name, r in self.got["rings"].items():
            with self.subTest(name):
                self.assertAlmostEqual(r["area"], _area(RINGS[name]), delta=0.002 * _area(RINGS[name]) + 0.002)
                self.assertGreater(r["up"], 0.9, "some of it faces away from the sky")

    def test_on_level_ground_it_is_not_cut(self):
        self.assertEqual(self.got["flat"]["triangles"], 2)
        self.assertEqual(set(round(y, 6) for y in self.got["flat"]["y"]), {0.004})


if __name__ == "__main__":
    unittest.main()
