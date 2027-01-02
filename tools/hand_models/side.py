#!/usr/bin/env python3
"""
tools/hand_models/side.py — a made plant drawn flat from the side in a second
or two, with no browser (F369; V4.88).

    python tools/hand_models/side.py OUT.jpg "Koeleria macrantha" leaf,flower,seed,dry
    python tools/hand_models/side.py OUT.jpg "Koeleria macrantha" flower --crop 0,0.6,1,1 --high 900

The whole model is built in Node, as ``check.py`` builds it, and its triangles
are painted from the back to the front in their own colours: no light, no
shadow and no season. So it says nothing about how a plant shines or how its
green looks (that is ``shoot.py``'s), and it is the quickest way to see its
**habit**: how the blades hang, how the stems stand, whether two stages differ,
what a number just changed did. It found in one look what thirty photographs had
not: that no blade of any tuft was bending as its row asked (V4.88's plan).

The stages are drawn side by side at one scale. ``--crop`` is x0,y0,x1,y1 in
shares of the frame, from its bottom left. ``--turn`` looks from another side,
in degrees; ``--variant 1`` is the model's other variant.

Needs Node and Pillow. Dev tool: nothing in ``src/`` imports it.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for _p in (str(ROOT), str(ROOT / "scripts"), str(ROOT / "tools" / "hand_models")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from src.taxon_names import two_words          # noqa: E402

# Every chunk but the one asked for may be half written while several hands are at work: one that does not parse is left out.
_JS = """
const CHUNKS = %(chunks)s;
for (const [name, src] of CHUNKS) { try { eval(src); } catch (e) {} }
const m = HAND_MODELS[%(key)s], out = [];
for (const stage of %(stages)s) {
  const B = handPen(2);
  m.build(B, { stage, v: %(variant)d, H: %(high)f, W: %(wide)f, rnd: mulberry32(1013 + %(length)d * 131 + %(variant)d * 7919) });
  const g = {};
  for (const q of ['leaf', 'pig', 'fuzz']) g[q] = { pos: B[q].pos, col: B[q].col, idx: B[q].idx };
  out.push(g);
}
console.log(JSON.stringify({ green: m.green, out }));
"""


def built(name: str, stages: list, variant: int = 0) -> dict:
    """The model's own triangles at each stage, at the plant's size: {green, high, wide, out: [{part: {pos, col, idx}}]}."""
    import check
    from tests import test_hand_models as models
    from tests._support import run_node
    key = two_words(name)
    high, wide = check.sizes([name])[key][:2]
    got = run_node(models._STUBS + models._js("15j-byhand.js") + _JS % {
        "chunks": json.dumps([[n, models._js(n)] for n in models._model_chunks()]), "key": json.dumps(key),
        "stages": json.dumps(stages), "variant": variant, "high": high, "wide": wide, "length": len(key)})
    return {**got, "high": high, "wide": wide}


def triangles(parts: dict, green: tuple, turn: float = 0.0) -> list:
    """[(how near, [(across, up) three times], (r, g, b))] from the furthest to the nearest, in metres and 0 to 1."""
    cos, sin, found = math.cos(math.radians(turn)), math.sin(math.radians(turn)), []
    for part, g in parts.items():
        n = len(g["pos"]) // 3
        if not n:
            continue
        # A leaf's colour is three numbers a corner, a share of the row's green; any other part's is four, the last how much light it lets through.
        size, tint = len(g["col"]) // n, green if part == "leaf" else (1.0, 1.0, 1.0)
        for i in range(0, len(g["idx"]), 3):
            corners = g["idx"][i:i + 3]
            at = [g["pos"][3 * c:3 * c + 3] for c in corners]
            colour = tuple(min(1.0, sum(g["col"][size * c + k] for c in corners) / 3 * tint[k]) for k in range(3))
            found.append((sum(-p[0] * sin + p[2] * cos for p in at) / 3, [(p[0] * cos + p[2] * sin, p[1]) for p in at], colour))
    return sorted(found, key=lambda t: t[0])


def draw(got: dict, crop: tuple = (0.0, 0.0, 1.0, 1.0), high: int = 700, turn: float = 0.0):
    """The stages of ``got`` (``built``'s) side by side, as a picture ``high`` pixels high."""
    from PIL import Image, ImageDraw
    g = str(got.get("green") or "#6f8f4a").lstrip("#")
    green = tuple(int(g[i:i + 2], 16) / 255 for i in (0, 2, 4))
    frame = (max(got["wide"] * 1.5, got["high"] * 0.8), got["high"] * 1.12)
    x0, y0, x1, y1 = crop
    scale = 2 * high / (frame[1] * (y1 - y0))
    size = (max(2, round(frame[0] * (x1 - x0) * scale)), 2 * high)
    sheets = []
    for parts in got["out"]:
        im = Image.new("RGB", size, (92, 74, 58))
        pen = ImageDraw.Draw(im)
        for _, corners, colour in triangles(parts, green, turn):
            pts = [((x + frame[0] * (0.5 - x0)) * scale, size[1] - (y - y0 * frame[1]) * scale) for x, y in corners]
            pen.polygon(pts, fill=tuple(int(255 * c) for c in colour), outline=tuple(int(255 * c) for c in colour))
        sheets.append(im.resize((size[0] // 2, high)))
    out = Image.new("RGB", (sum(s.width for s in sheets), high))
    for i, s in enumerate(sheets):
        out.paste(s, (i * sheets[0].width, 0))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("name")
    ap.add_argument("stages", help="leaf, bud, flower, full, late, seed, rest, dry: any of them, with commas")
    ap.add_argument("--crop", default="0,0,1,1")
    ap.add_argument("--high", type=int, default=700)
    ap.add_argument("--turn", type=float, default=0.0)
    ap.add_argument("--variant", type=int, default=0)
    a = ap.parse_args(argv)
    import render_yard
    render_yard.use_throwaway_database()
    im = draw(built(a.name, a.stages.split(","), a.variant), tuple(float(v) for v in a.crop.split(",")), a.high, a.turn)
    im.save(a.out, quality=88)
    print(a.out, im.size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
