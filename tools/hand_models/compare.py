#!/usr/bin/env python3
"""
tools/hand_models/compare.py — a part of a made plant beside the same part in
its photograph, at one size; and the colour of either (F369; V4.88).

    python tools/hand_models/compare.py beside OUT.jpg PHOTO x0,y0,x1,y1 PICTURE x0,y0,x1,y1
    python tools/hand_models/compare.py colour IMAGE x0,y0,x1,y1 [x0,y0,x1,y1 …]

A box is in shares of the picture, 0 to 1, from its top left. ``beside`` cuts
each box out and lays the cuts side by side at one height (``--high``, 700
pixels): choose them so that the part fills both cuts alike. Every flower
called finished in a picture of the whole plant has been wrong beside its
photograph at the same size (the ``hand-models`` skill), so this belongs in
the first round and not the last. ``shoot.py --loupe`` takes the picture.

``colour`` prints the middle colour of a box, and its darker and lighter ends
(the 15th and the 85th of a hundred by brightness): as hex, as the hue in
degrees round the wheel, and how strong and how bright it is, 0 to 1. Choose a
box that lies wholly on the part. The plans' tables of colours are these
numbers, the photograph's against the model's.

Needs Pillow. Dev tool: nothing in ``src/`` imports it.
"""

from __future__ import annotations

import argparse
import colorsys
import sys
from pathlib import Path


def cut(path: str, box: str):
    """The part of the picture at ``path`` inside ``box``."""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    x0, y0, x1, y1 = (float(v) for v in box.split(","))
    left, top = int(x0 * im.width), int(y0 * im.height)
    return im.crop((left, top, max(int(x1 * im.width), left + 1), max(int(y1 * im.height), top + 1)))


def beside(out: str, pairs: list, high: int = 700):
    """The cuts of ``pairs`` ((path, box), …) side by side, ``high`` tall."""
    from PIL import Image, ImageDraw
    cuts = []
    for path, box in pairs:
        c = cut(path, box)
        c = c.resize((max(1, round(c.width * high / c.height)), high), Image.LANCZOS)
        ImageDraw.Draw(c).text((6, 6), Path(path).name, fill=(255, 0, 80))
        cuts.append(c)
    sheet, x = Image.new("RGB", (sum(c.width + 8 for c in cuts) - 8, high), "white"), 0
    for c in cuts:
        sheet.paste(c, (x, 0))
        x += c.width + 8
    sheet.save(out, quality=92)
    return sheet.size


def colours(px: list) -> dict:
    """{'dark', 'middle', 'light'}: each the mean of the pixels ((r, g, b), 0
    to 255) about that rank by brightness, as (hex, hue in degrees, strength,
    brightness)."""
    px, out = sorted(px, key=lambda p: 0.3 * p[0] + 0.59 * p[1] + 0.11 * p[2]), {}
    for name, rank in (("dark", 0.15), ("middle", 0.5), ("light", 0.85)):
        k, reach = int(rank * (len(px) - 1)), len(px) // 20
        near = px[max(0, k - reach):k + reach + 1]
        r, g, b = (sum(p[i] for p in near) / len(near) for i in range(3))
        hue, strong, bright = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        out[name] = (f"#{round(r):02x}{round(g):02x}{round(b):02x}", round(hue * 360), round(strong, 2), round(bright, 2))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("beside", "colour"))
    ap.add_argument("rest", nargs="+", help="beside: OUT, then a picture and its box, and again; colour: a picture, then boxes")
    ap.add_argument("--high", type=int, default=700, help="beside: how tall the sheet is, in pixels")
    args = ap.parse_args(argv)
    if args.what == "beside":
        out, rest = args.rest[0], args.rest[1:]
        if len(rest) < 2 or len(rest) % 2:
            ap.error("beside takes OUT, then a picture and its box, and again")
        print(out, "x".join(str(v) for v in beside(out, list(zip(rest[::2], rest[1::2])), args.high)))
        return 0
    for box in args.rest[1:] or ["0,0,1,1"]:
        raw = cut(args.rest[0], box).tobytes()
        got = colours(list(zip(raw[0::3], raw[1::3], raw[2::3])))
        print(box + ": " + "; ".join(f"{name} {h}, hue {hue}, {s} strong, {v} bright" for name, (h, hue, s, v) in got.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
