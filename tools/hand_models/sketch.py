"""sketch.py — a tree's or a shrub's body from the side, in seconds (V5.19, F402).

    python tools/hand_models/sketch.py OUT.png "Rhus aromatica" "Rhus aromatica" '{"fill": 0.3, "stems": 2}'

Grows each body as the viewer grows it, under Node and with no browser, and
draws its wood and its leaf cards from the side beside the outline the catalogue
records. A species may be followed by an object laid over its row of ``HABITS``
(``html/scene3d/22h-habit.js``; ``crown`` and ``clear`` go to its reading), so
settings can be set side by side. Over each: how many leafy ends and cards, its
triangles of those it may spend, and **how tall and how wide it was built** as a
share of what is recorded. One far from 1 is squeezed to fit, leaves and all;
``tests/test_woody_habit.py`` holds it. It says nothing of leaves, bark or
light: ``shoot.py --woody`` does, when the outline is right.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

SKY, LAWN, WOOD, FRAME = (205, 222, 240), (150, 170, 110), (110, 70, 50, 220), (200, 60, 60, 160)

_GROW = """
const JOBS = %s, PS = %s, res = [], short = (v) => +v.toFixed(4);
let AX = [], ENDS = 0, G = null, FIT = [1, 1];
{ const was = _wdGeometry; _wdGeometry = (B, sy, sxz) => { FIT = [1 / sy, sxz / sy]; return was(B, sy, sxz); }; }
{ const was = _hbWood; _hbWood = (g, pts, rs) => { AX.push({ pts, rs }); return was(g, pts, rs); }; }
{ const was = _crTrunk; _crTrunk = (g, pts, r, own, at) => { AX.push({ pts, rs: pts.map((q, i) => (at ? at(i / (pts.length - 1)) : r)) }); return was(g, pts, r, own, at); }; }
{ const was = _hbEnds; _hbEnds = (g, ...a) => { const e = was(g, ...a); ENDS = e.length; G = g; return e; }; }
for (const [sp, over] of JOBS) {
  AX = [];
  const p = JSON.parse(JSON.stringify(PS[sp])), keep = HABITS[sp], { crown, clear, ...row } = over;
  if (crown) p.drawn.crown = crown;
  if (clear != null) p.drawn.clear = clear;
  HABITS[sp] = Object.assign({}, keep, row);
  const made = (p.drawn.body === 'crown' ? buildCrownGeo : buildWoodyGeo)(p, 0).foliageGeo.userData.woody;      // (a tree on its trunk, not as a shrub: V5.46)
  HABITS[sp] = keep;
  res.push({ species: sp, over, tall: G.P.H, reach: G.P.R, ends: ENDS, built: [FIT[0] / G.P.H, FIT[1]], triangles: made.triangles, budget: G.P.budget,
    cards: Array.from(G.F.pos, short), wood: AX.map((a) => ({ line: a.pts.map((q) => q.map(short)), thick: a.rs.map((r) => +r.toFixed(5)) })) });
}
console.log(JSON.stringify(res));
"""


def grown(jobs: list) -> list:
    """What the viewer builds for each (species, settings laid over its row)."""
    from tests import test_woody_habit as bodies
    from tests._support import run_node
    every = bodies._drawn()
    missing = [sp for sp, _ in jobs if sp not in every]
    if missing:
        raise SystemExit("no body of its own to grow: " + ", ".join(missing))
    return run_node(bodies._bodies() + _GROW % (json.dumps(jobs), json.dumps({sp: every[sp] for sp, _ in jobs})))


def drawn(one: dict, size: int):
    """One body from the side: cards paler the nearer, its wood, and its recorded outline in red."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (size, size), SKY)
    d = ImageDraw.Draw(im, "RGBA")
    s = size / max(2.5 * one["reach"], 1.25 * one["tall"])

    def at(v):
        return size / 2 + v[0] * s, size * 0.92 - v[1] * s

    d.rectangle([0, at((0, 0))[1], size, size], fill=LAWN)
    flat = one["cards"]
    cards = [[flat[i + 3 * j:i + 3 * j + 3] for j in range(4)] for i in range(0, len(flat), 12)]
    things = [(sum(v[2] for v in c) / 4, c, None) for c in cards]
    things += [(a["line"][len(a["line"]) // 2][2], a["line"], a["thick"]) for a in one["wood"]]
    things.sort(key=lambda t: t[0])
    low, high = things[0][0], things[-1][0]
    for z, pts, thick in things:
        if thick:
            for j in range(1, len(pts)):
                d.line([at(pts[j - 1]), at(pts[j])], fill=WOOD, width=max(1, int(2 * thick[j] * s)))
            continue
        near, mx, my = (z - low) / (high - low + 1e-9), sum(v[0] for v in pts) / 4, sum(v[1] for v in pts) / 4
        ring = sorted(pts, key=lambda v: math.atan2(v[1] - my, v[0] - mx))
        d.polygon([at((mx + 0.8 * (v[0] - mx), my + 0.8 * (v[1] - my))) for v in ring],
                  fill=(int(60 + 70 * near), int(100 + 70 * near), int(45 + 40 * near), 120))
    d.rectangle([*at((-one["reach"], one["tall"])), *at((one["reach"], 0))], outline=FRAME)
    d.text((6, 4), f"{one['species']} {json.dumps(one['over']) if one['over'] else ''}", fill=(0, 0, 0))
    d.text((6, 18), f"{one['ends']} ends, {len(cards)} cards, {one['triangles']} of {one['budget']} triangles, "
                    f"built {one['built'][0]:.2f} tall {one['built'][1]:.2f} wide", fill=(0, 0, 0))
    return im


def jobs_of(words: list) -> list:
    """[(the name the viewer knows it by, its settings)] from the command line."""
    from scripts.model_references import look_of, rows_by_name
    jobs, rows = [], rows_by_name()
    for w in words:
        if w.startswith("{"):
            jobs[-1] = (jobs[-1][0], json.loads(w))
        else:
            jobs.append((look_of(w, rows), {}))
    return jobs


def main(argv: list) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    from PIL import Image
    got, size = grown(jobs_of(argv[1:])), 420
    across = min(4, len(got))
    sheet = Image.new("RGB", (size * across, size * -(-len(got) // 4)), SKY)
    for n, one in enumerate(got):
        sheet.paste(drawn(one, size), (n % 4 * size, n // 4 * size))
    sheet.save(argv[0])
    for one in got:
        print(f"{one['species']}: built {one['built'][0]:.2f} of its height, {one['built'][1]:.2f} of its width; "
              f"{one['triangles']} of {one['budget']} triangles")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
