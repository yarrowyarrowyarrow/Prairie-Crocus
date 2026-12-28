"""stuff.py: sheets of what is not wood: steel, zinc, paint, brass, stone, concrete, ash, compost.

Each gives its colour, its relief in millimetres and its roughness, as wood.py's do.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from fields import blur, cells, field, hollow, mix, moved, rgb, step


def rust(px=1024, seed=61, mm=0.7, soot=0.0):
    """Steel left out for years: brown, finely pitted, paler where it is worn and orange in blooms.
    x is along it; y runs up it, and what the rain has carried has run down."""
    s = (px, px)
    pit = field(s, seed, 0.75, 1.0, 14)
    grit = field(s, seed + 1, 0.25, 1.0, 60)
    big = field(s, seed + 2, 1.7, 1.6, 0, 10)
    mid = field(s, seed + 3, 0.85, 1.2, 14, 160)
    run = field(s, seed + 4, 0.9, 0.09, 10, 200)
    c = mix(rgb("#533a2d"), rgb("#775038"), np.clip(0.5 + 0.17 * mid + 0.19 * pit + 0.13 * run + 0.05 * big, 0, 1))
    c = mix(c, rgb("#94623d"), step(0.9, 2.6, 0.75 * mid + 0.75 * pit + 0.35 * run) * 0.6)
    c = mix(c, rgb("#46362f"), step(0.5, 2.2, 0.9 * run - 0.25 * big - 0.3 * mid) * 0.45)
    spots = step(1.9, 2.8, pit)
    c = mix(c, rgb("#30231d"), spots * 0.7)
    c = c * (1 + 0.075 * grit + 0.05 * pit)[..., None]
    rel = 0.10 * pit + 0.045 * grit - 0.22 * spots + 0.12 * mid
    if soot:
        c = mix(c, rgb("#1b1816"), np.clip(soot + 0.18 * mid + 0.1 * big, 0, 0.94))
    return c, rel, np.clip(0.72 + 0.05 * mid + 0.05 * grit + 0.12 * spots, 0.3, 1)


def zinc(px=512, seed=71, mm=0.7, tone="#a9adaf", dull=0.55):
    """Galvanised steel: a faint frost of crystals, dulled, white where water has stood."""
    s = (px, px)
    d, i, n = cells(s, 520, seed, 1.0, 1.0)
    own = np.random.default_rng(seed).uniform(-1, 1, n)[i[..., 0]]
    big = field(s, seed + 1, 1.6, 2.0, 0, 9)
    fine = field(s, seed + 2, 0.7, 6.0, 8)
    c = rgb(tone)[None, None] * (1 + 0.055 * own + 0.035 * big + 0.022 * fine)[..., None]
    white = step(0.9, 2.3, field(s, seed + 3, 1.3, 0.5, 0, 30))
    c = mix(c, rgb("#c9cac6"), white * 0.45)
    c = mix(c, rgb("#7f7468"), step(1.4, 2.6, field(s, seed + 4, 1.2, 0.4, 2, 40)) * 0.45)
    rel = 0.02 * own + 0.03 * fine + 0.16 * big
    return c, rel, np.clip(dull + 0.07 * own + 0.18 * white + 0.04 * fine, 0.2, 1)


def paint(px=512, seed=81, mm=0.9, tone="#ffffff", grain=0.0, dirt=0.045, sheen=0.42):
    """Paint on something smooth: all but even, a little dust, fine marks. White, so that what
    wears it may be any colour. `grain`: of the wood pressed into it, along x."""
    s = (px, px)
    big = field(s, seed, 1.7, 1.0, 0, 8)
    fine = field(s, seed + 1, 0.8, 1.0, 10)
    dust = step(0.3, 2.2, field(s, seed + 2, 1.3, 0.6, 0, 24))
    c = rgb(tone)[None, None] * (0.965 + 0.005 * big + 0.008 * fine)[..., None]
    c = mix(c, rgb("#9c9384"), dust * dirt)
    rel = 0.015 * fine + 0.05 * big
    if grain:
        g = field(s, seed + 3, 0.7, 26.0, 4, 120)
        rel = rel + grain * 0.10 * g
        c = c * (1 + 0.012 * g * grain)[..., None]
    return c, rel, np.clip(sheen + 0.05 * fine + 0.08 * dust, 0.1, 1)


def iron(px=512, seed=91, mm=0.6):
    """Cast iron under black enamel: the sand of its mould shows through; brown where it is chipped."""
    s = (px, px)
    sand = field(s, seed, 0.75, 1.0, 12)
    big = field(s, seed + 1, 1.6, 1.0, 0, 10)
    c = rgb("#3a3e3d")[None, None] * (1 + 0.06 * sand + 0.10 * big)[..., None]
    c = mix(c, rgb("#7d7d76"), step(0.4, 2.3, field(s, seed + 2, 1.4, 1.0, 0, 20)) * 0.40)
    chip = step(2.35, 2.8, field(s, seed + 3, 1.0, 1.0, 6, 60) + 0.7 * big)
    c = mix(c, rgb("#7a4c31"), chip * 0.85)
    rel = 0.11 * sand + 0.10 * big - 0.14 * chip
    return c, rel, np.clip(0.50 + 0.07 * sand + 0.06 * big + 0.36 * chip, 0.25, 1)


def brass(px=256, seed=101, mm=0.4):
    """Brass that has been out for some summers: dull gold, browned, a little green."""
    s = (px, px)
    big = field(s, seed, 1.5, 1.0, 0, 9)
    fine = field(s, seed + 1, 0.7, 1.0, 6)
    c = mix(rgb("#b08d4c"), rgb("#7d6038"), np.clip(0.42 + 0.25 * big + 0.1 * fine, 0, 1))
    c = mix(c, rgb("#7f9080"), step(1.3, 2.6, field(s, seed + 2, 1.2, 1.0, 2, 30)) * 0.4)
    return c, 0.03 * fine + 0.05 * big, np.clip(0.36 + 0.1 * big + 0.05 * fine, 0.12, 1)


def concrete(px=512, seed=111, mm=1.0, tone="#aaa69c"):
    """Cast concrete: pores, sand, stains."""
    s = (px, px)
    big = field(s, seed, 1.7, 1.0, 0, 8)
    fine = field(s, seed + 1, 0.55, 1.0, 14)
    hole = step(2.5, 3.0, field(s, seed + 2, 0.5, 1.0, 18, 70))
    stain = step(0.7, 2.6, 0.75 * field(s, seed + 3, 1.0, 0.8, 5, 60) + 0.6 * field(s, seed + 4, 0.6, 1.0, 20, 160))
    c = rgb(tone)[None, None] * (1 + 0.028 * big + 0.055 * fine)[..., None]
    c = mix(c, rgb("#7b7264"), stain * 0.30)
    rel = 0.12 * fine + 0.25 * big - 1.1 * hole
    dark = hollow(rel, mm, (2.0, 5.0), 1.0)
    return c * (0.6 + 0.4 * dark)[..., None], rel, np.clip(0.92 + 0.03 * fine, 0, 1)


def _lichen(c, rel, mid, pit, wide, seed, many, strong):
    """Rounds that began at a place and grew outward: lobed at the rim, crazed in the middle."""
    s = mid.shape
    yy, xx = np.mgrid[0:s[0], 0:s[1]].astype(float)
    dd, ii, m = cells(s, many, seed + 7, 1.0, 1.0, at=(yy + 5.0 * mid + 1.6 * pit, xx + 5.0 * wide + 1.6 * pit))
    r = np.random.default_rng(seed + 8).gamma(1.4, 9.0, m)[ii[..., 0]]
    tone = np.random.default_rng(seed + 9).choice(5, m, p=[0.34, 0.20, 0.16, 0.03, 0.27])[ii[..., 0]]
    pal = np.stack([rgb(t) for t in ("#aeb0a1", "#979a87", "#4f5049", "#b08a4c", "#aeb0a1")])
    f = dd[..., 0] / np.maximum(r, 1)
    inside = step(1.0, 0.86, f + 0.16 * mid + 0.08 * pit) * (tone != 4)
    crazed = step(1.4, 0.2, np.abs(field(s, seed + 12, 1.0, 1.0, 40, 140)) * 6) * step(0.75, 0.4, f)
    rim = 0.90 + 0.16 * step(0.62, 0.92, f) - 0.16 * crazed
    c = mix(c, pal[tone] * rim[..., None] * (1 + 0.05 * pit)[..., None], inside * np.where(tone == 2, 0.55, 0.72) * strong)
    return c, rel + 0.32 * inside + 0.10 * inside * pit


def granite(px=1024, seed=121, mm=0.9, tones=("#c6bfb4", "#b0a89c", "#9c958b", "#b7a08d", "#77726c", "#55514d"),
            share=(0.26, 0.26, 0.22, 0.13, 0.09, 0.04), grain=30000, lichen=1.0):
    """A field boulder's face: fine grains of white, grey, tan and black, long weathered: stained in clouds,
    pitted, seamed, and here and there a round of lichen, pale or nearly black."""
    s = (px, px)
    yy, xx = np.mgrid[0:px, 0:px].astype(float)
    wob, wub = 1.4 * field(s, seed, 0.8, 1.0, 20), 1.4 * field(s, seed + 1, 0.8, 1.0, 20)
    d, i, n = cells(s, grain, seed, 1.2, 1.0, at=(yy + wob, xx + wub))
    rng = np.random.default_rng(seed)
    kind = rng.choice(len(tones), n, p=np.array(share) / sum(share))
    lum = rng.uniform(0.90, 1.10, n)
    table = np.stack([rgb(t) for t in tones])
    c = table[kind[i[..., 0]]] * lum[i[..., 0]][..., None]
    c = 0.55 * c + 0.45 * blur(c, 3.0)
    big, wide = field(s, seed + 2, 1.7, 1.3, 0, 7), field(s, seed + 10, 1.5, 1.0, 2, 26)
    mid, pit = field(s, seed + 3, 1.2, 1.0, 4, 60), field(s, seed + 4, 0.7, 1.0, 20)
    own = rng.uniform(-1, 1, n)[i[..., 0]]
    c = c * (1 + 0.07 * big + 0.055 * wide + 0.045 * mid + 0.03 * pit)[..., None]
    c = mix(c, rgb("#857563"), step(0.0, 2.2, big + 0.5 * wide) * 0.40)          # iron, let out by the rain
    c = mix(c, rgb("#6b675f"), step(0.7, 2.3, wide - 0.4 * big) * 0.38)          # and soot and algae, where it stays damp
    hole = step(1.35, 2.3, field(s, seed + 11, 1.0, 1.0, 14, 120))
    rel = 0.55 * mid + 0.26 * pit + 0.16 * own + 0.8 * big + 0.5 * wide - 0.9 * hole
    seam = step(0.030, 0.0, np.abs(field(s, seed + 5, 1.5, 3.0, 0, 8)))
    rel = rel - 0.9 * seam * step(0.3, 1.2, field(s, seed + 6, 1.4, 1.0, 0, 7))
    if lichen:
        c, rel = _lichen(c, rel, mid, pit, wide, seed, 150, lichen)
    dark = hollow(rel, mm, (1.5, 4.0, 11.0), 1.0)
    return c * (0.6 + 0.4 * dark)[..., None], rel, np.clip(0.86 + 0.05 * pit, 0, 1)


def flag(px=1024, seed=211, mm=0.9):
    """Sandstone split along its bed, for a path and a garden wall: shallow terraces with ragged edges where
    it parted a layer lower, a warm grey that the iron and the damp have clouded, fine sand all through."""
    s = (px, px)
    big, wide = field(s, seed, 1.9, 1.0, 0, 6), field(s, seed + 1, 1.5, 1.0, 2, 24)
    mid, pit = field(s, seed + 2, 1.2, 1.0, 5, 70), field(s, seed + 4, 0.8, 1.0, 22)
    grit = field(s, seed + 3, 0.35, 1.0, 60)
    hill = 0.95 * big + 0.5 * wide + 0.16 * mid + 0.04 * pit
    bed = np.floor(hill)
    part = hill - bed
    riser = step(0.62, 1.0, part)
    own = np.random.default_rng(seed).uniform(-1, 1, 64)
    layer = own[(bed.astype(int)) % 64] * (1 - riser) + own[(bed.astype(int) + 1) % 64] * riser
    c = mix(rgb("#b3a68f"), rgb("#9f9482"), np.clip(0.5 + 0.28 * wide + 0.10 * mid, 0, 1))
    c = c * (1 + 0.055 * layer + 0.035 * mid + 0.022 * pit + 0.026 * grit)[..., None]
    c = mix(c, rgb("#a5855c"), step(0.5, 2.4, wide + 0.55 * big + 0.2 * mid) * 0.40)       # iron in it
    c = mix(c, rgb("#7b776d"), step(0.6, 2.3, 0.4 * mid - wide) * 0.42)                     # where it stays damp
    fleck = step(2.0, 2.9, field(s, seed + 6, 0.7, 1.0, 30, 200))
    c = mix(c, rgb("#5d574d"), fleck * 0.4)
    rel = 1.0 * (bed + riser) + 0.26 * mid + 0.12 * pit + 0.05 * grit + 0.12 * part
    rel = rel - 0.7 * step(1.7, 2.6, field(s, seed + 7, 1.0, 1.0, 14, 110))
    c, rel = _lichen(c, rel, mid, pit, wide, seed, 60, 0.4)
    dark = hollow(rel, mm, (1.5, 4.0, 11.0), 1.0)
    return c * (0.6 + 0.4 * dark)[..., None], rel, np.clip(0.88 + 0.04 * pit, 0, 1)


def _scatter(px, seed, layers, base):
    """Things thrown down one on another and seen from above: painted at twice the size, each with
    its own shade under it. `layers`: (how many, draw(rng) giving points, tone and height)."""
    k = 2
    n = px * k
    img = Image.new("RGB", (n, n), tuple(int(v * 255) for v in base))
    top = Image.new("F", (n, n), 0.0)
    di, dt = ImageDraw.Draw(img), ImageDraw.Draw(top)
    rng = np.random.default_rng(seed)
    for level, (count, make) in enumerate(layers):
        for q in range(count):
            pts, tone, h = make(rng)
            cx, cy = rng.uniform(0, n, 2)
            a = rng.uniform(0, 2 * np.pi)
            rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
            for part, (poly, dark) in enumerate(pts):
                p = np.asarray(poly) * k @ rot.T + [cx, cy]
                t = tuple(int(255 * v) for v in np.clip(tone * dark, 0, 1))
                up = level * 1.1 + q / max(1, count) * 1.1 + h
                lo, hi = p.min(0) - 6, p.max(0) + 6
                for ox in (-n, 0, n):
                    for oy in (-n, 0, n):
                        if hi[0] + ox < 0 or lo[0] + ox > n or hi[1] + oy < 0 or lo[1] + oy > n:
                            continue
                        moved_p = [tuple(v) for v in (p + [ox, oy])]
                        if len(moved_p) > 2:
                            if part == 0:
                                di.polygon([(x + 2.2, y + 3.0) for x, y in moved_p], fill=tuple(int(v * 0.36) for v in t))
                            di.polygon(moved_p, fill=t)
                            dt.polygon(moved_p, fill=float(up))
    img = img.resize((px, px), Image.LANCZOS)
    top = top.resize((px, px), Image.BILINEAR)
    return np.asarray(img, float) / 255, np.asarray(top, float)


def _leaf(long, wide, tones, curl=0.15):
    """A dead leaf, seen from above: its two halves, one lit and one not."""
    def make(rng):
        L, W = rng.uniform(*long), rng.uniform(*wide)
        t = np.linspace(0, 1, 9)
        w = W / 2 * np.sin(np.pi * t ** 0.8) * (1 + 0.12 * rng.standard_normal(9))
        w[0] = w[-1] = 0
        bend = curl * L * rng.uniform(-1, 1) * np.sin(np.pi * t)
        a = np.stack([(t - 0.5) * L, bend + w], 1)
        b = np.stack([(t - 0.5) * L, bend - w], 1)
        m = np.stack([(t - 0.5) * L, bend], 1)
        tone = rgb(tones[rng.integers(len(tones))]) * rng.uniform(0.8, 1.15)
        lo = rng.uniform(0.72, 0.92)
        rib = np.concatenate([m + [0, 0.5], m[::-1] - [0, 0.5]])
        return [(np.concatenate([a, m[::-1]]), 1.0), (np.concatenate([m, b[::-1]]), lo), (rib, 1.22)], tone, rng.uniform(0.2, 0.8)
    return make


def _stick(long, wide, tones):
    """A straw, a stem, a sliver."""
    def make(rng):
        L, W = rng.uniform(*long), rng.uniform(*wide)
        t = np.linspace(0, 1, 6)
        bend = 0.10 * L * rng.uniform(-1, 1) * np.sin(np.pi * t) + 0.03 * L * rng.standard_normal(6)
        a = np.stack([(t - 0.5) * L, bend + W / 2], 1)
        b = np.stack([(t - 0.5) * L, bend - W / 2], 1)
        m = np.stack([(t - 0.5) * L, bend + W * 0.1], 1)
        tone = rgb(tones[rng.integers(len(tones))]) * rng.uniform(0.82, 1.12)
        return [(np.concatenate([a, b[::-1]]), 0.82), (np.concatenate([a, m[::-1]]), 1.08)], tone, rng.uniform(0.2, 0.9)
    return make


def _lump(size, tones, corners=7):
    """A crumb, a chip, a stone."""
    def make(rng):
        r = rng.uniform(*size)
        a = np.sort(rng.uniform(0, 2 * np.pi, corners))
        q = np.stack([np.cos(a), np.sin(a)], 1) * r * rng.uniform(0.7, 1.15, corners)[:, None]
        tone = rgb(tones[rng.integers(len(tones))]) * rng.uniform(0.8, 1.15)
        return [(q, 0.86), (q * 0.7 + [-0.12 * r, -0.16 * r], 1.1)], tone, rng.uniform(0.1, 0.7)
    return make


def compost(px=1024, seed=131, mm=0.8):
    """What lies on a heap: last autumn's leaves, straw, stems, cuttings still green, crumbs."""
    leaves = ("#7a5a3a", "#8f6b43", "#6a4c33", "#a07c4c", "#584231", "#93805a")
    green = ("#6f7f43", "#5f7038", "#879052", "#7d8a55")
    straw = ("#b7a06c", "#a88f5e", "#c4b182", "#8f7a52", "#7a6748")
    c, top = _scatter(px, seed, [
        (5200, _lump((1.5, 5.0), ("#4d3b2c", "#5a4633", "#3f3127", "#6b543d"))),
        (1500, _leaf((22, 60), (10, 32), leaves)),
        (900, _stick((26, 120), (1.6, 3.6), straw)),
        (420, _leaf((24, 64), (9, 28), leaves + green)),
        (340, _stick((30, 150), (1.8, 4.0), straw + green)),
        (60, _lump((3.0, 7.0), ("#d9d2c2", "#c98f3f", "#b5a68a"), 6)),
    ], rgb("#3f3226"))
    rel = 1.15 * top + 0.35 * field((px, px), seed + 1, 0.9, 1.0, 6)
    c = c * (1 + 0.06 * field((px, px), seed + 2, 0.4, 1.0, 20))[..., None]
    dark = hollow(rel, mm, (2.0, 6.0, 16.0), 1.0)
    return c * (0.5 + 0.5 * dark)[..., None], rel, np.full((px, px), 0.94)


def ash(px=512, seed=141, mm=0.8):
    """The bed of a fire that has gone out: pale ash, soft, with charcoal in it."""
    c, top = _scatter(px, seed, [
        (900, _lump((1.0, 3.0), ("#8f8a84", "#a39e97", "#7b7670"))),
        (260, _lump((2.5, 9.0), ("#22201e", "#2e2b29", "#3a3633"), 6)),
        (90, _stick((14, 60), (3.0, 7.5), ("#26221f", "#332d29", "#4a3a2e"))),
        (700, _lump((0.8, 2.4), ("#b4aea6", "#98928b", "#6a655f"))),
    ], rgb("#8d8781"))
    s = (px, px)
    soft = field(s, seed + 1, 1.3, 1.0, 0, 40)
    veil = step(-0.9, 1.5, field(s, seed + 2, 1.4, 1.0, 0, 26))
    c = mix(c, rgb("#a8a29b"), 0.42 * veil)
    c = c * (1 + 0.05 * field(s, seed + 3, 0.6, 1.0, 10))[..., None]
    rel = 0.9 * top + 1.0 * soft
    dark = hollow(rel, mm, (2.0, 6.0, 14.0), 1.0)
    return c * (0.6 + 0.4 * dark)[..., None], rel, np.full(s, 0.97)


def glass(px=128, seed=111, mm=2.0):
    """A pane with a dark room behind it."""
    s = (px, px)
    big = field(s, seed, 1.8, 1.0, 0, 4)
    return rgb("#20282b")[None, None] * (1 + 0.10 * big)[..., None], 0.02 * big, np.full(s, 0.07)
