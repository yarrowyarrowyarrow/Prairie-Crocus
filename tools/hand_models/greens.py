#!/usr/bin/env python3
"""
tools/hand_models/greens.py — is a crown as green as its photographs? (V4.79)

    python tools/hand_models/greens.py PICTURES PHOTOGRAPHS

PICTURES holds July pictures of whole trees and shrubs, each alone in the
middle of its own (``corylus_cornuta_7_whole.jpg``: genus, species, the month,
the view). PHOTOGRAPHS holds a folder a plant of the same name, as ``refs.py``
writes them; three at least with green in them. For each plant it prints how
much green there is to red and how much blue to green, in the picture and in
the middling photograph, and what to write for it in ``LEAF_TINTS``
(``html/scene3d/22c-leafrows.js``).

An eye judges a green against the one beside it, so forty crowns each made
alone, each a little too vivid, all looked right alone and like plastic in a
yard. Measured together (43 woody plants, 414 photographs), the middling crown
had 0.89 of the blue of its photographs and the worst had 0.6. It is a guide
and not a target. Half way is what looks right: a photographed leaf shines with
the sky, and that shine is counted here as its green; and a photograph's dry
grass is redder than any leaf, so red is barely moved. All the way is for the
plants in ``WHOLE``, needles and grey leaves, whose photographs show the whole
plant and little else.

It draws nothing and reaches no network. Dev tool: nothing in ``src/`` imports
it and the installers leave ``tools/`` out.
"""

from __future__ import annotations

import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEAVES = ROOT / "html" / "scene3d" / "22c-leafrows.js"
#: Corrected all the way (see above).
WHOLE = {"larix laricina", "pinus banksiana", "shepherdia canadensis",
         "ledum groenlandicum", "salix interior", "betula papyrifera"}
#: Where the crown stands in a picture of a whole plant, as shares of it.
CROWN = (0.2, 0.05, 0.8, 0.75)


def green(path, box=None):
    """``(green over red, blue over green)`` of the middling plainly green
    pixel of a picture, or None with too few of them to say."""
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("RGB")
    if box:
        w, h = im.size
        im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    im.thumbnail((320, 320))
    a = np.asarray(im).astype(float).reshape(-1, 3) / 255
    r, g, b = a.T
    top, low = a.max(1), a.min(1)
    spread = np.maximum(top - low, 1e-6)
    # Its hue, for a pixel that is more green than blue: 60 yellow, 120 green.
    hue = np.where(r >= g, 60 * (g - b) / spread, 120 + 60 * (b - r) / spread)
    k = (g >= b) & (hue > 58) & (hue < 160) & (spread / np.maximum(top, 1e-6) > 0.15) & (top > 0.15) & (top < 0.92)
    if k.sum() < 0.06 * len(a):
        return None
    return (float(np.median((g / np.maximum(r, 1e-3))[k])),
            float(np.median((b / np.maximum(g, 1e-3))[k])))


def factors(mine, theirs, every, whole=False) -> list:
    """What to multiply a tint by, in linear light, from a crown's
    ``(green/red, blue/green)``, its photographs' and all the plants' together
    (a plant's own few are held a little toward them)."""
    red, blue = mine
    want_red = theirs[0] if whole else (red * theirs[0]) ** 0.5 if theirs[0] > red \
        else red * (theirs[0] / red) ** (0.4 if red > 1.5 else 0.2)
    want_blue = theirs[1] ** 0.7 * every[1] ** 0.3
    if not whole:
        want_blue = (want_blue * blue) ** 0.5
    return [(red / want_red) ** 2.2, 1.0, (want_blue / blue) ** 2.2]


def tints(source: str) -> dict:
    """``LEAF_TINTS`` as the viewer has it, by species."""
    body = re.search(r"const LEAF_TINTS = \{\n(.*?)\n\};", source, re.S).group(1)
    return {m.group(1): [float(v) for v in m.group(2).split(",")]
            for m in re.finditer(r"'([a-z -]+)': \[([^\]]+)\]", body)}


def measured(pictures: Path, photographs: Path) -> dict:
    """``{species: (its picture's green, its photographs' or None)}``."""
    out = {}
    for f in sorted(pictures.glob("*.jpg")):
        m = re.match(r"([a-z]+)_([a-z-]+?)_m?7_\w+$", f.stem)
        mine = m and green(f, CROWN)
        if not mine:
            continue
        got = [green(p) for p in sorted((photographs / f"{m.group(1)}_{m.group(2)}").glob("*.jpg"))]
        got = [v for v in got if v]
        out[f"{m.group(1)} {m.group(2)}"] = (
            mine, tuple(statistics.median(v[i] for v in got) for i in (0, 1)) if len(got) >= 3 else None)
    return out


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print(__doc__)
        return 2
    got = measured(Path(argv[0]), Path(argv[1]))
    seen = [t for _, t in got.values() if t]
    if not seen:
        print("no picture here has three photographs of its plant with green in them")
        return 1
    every = tuple(statistics.median(t[i] for t in seen) for i in (0, 1))
    now = tints(LEAVES.read_text(encoding="utf-8"))
    for name, (mine, theirs) in got.items():
        if not theirs:
            print(f"{name:30s} no photographs to say")
            continue
        by = factors(mine, theirs, every, name in WHOLE)
        old = now.get(name)
        row = [round(a * b, 2) for a, b in zip(old, by)] if old else None
        print(f"{name:30s} green/red {mine[0]:.2f}, photographs {theirs[0]:.2f}   blue/green {mine[1]:.2f}, "
              f"photographs {theirs[1]:.2f}   " + (f"'{name}': {row}" if row else
                                                   "its tint by " + str([round(v, 2) for v in by])))
    apart = [m[1] / t[1] for m, t in got.values() if t]
    print(f"{len(apart)} plants: the middling crown has {statistics.median(apart):.2f} of its photographs' blue")
    return 0


if __name__ == "__main__":
    sys.exit(main())
