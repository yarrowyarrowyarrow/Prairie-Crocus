"""wood.py: sheets of wood: sawn boards, old bare trunks, cut ends, bark, charcoal.

A board is cut out of a tree that is grown first: rings of uneven width round a pith that wanders,
pushed aside by knots. The saw's plane through them gives the arches a sawn board has, which no
stretched noise does. What the weather does comes after: it takes the soft wood of spring before
the hard wood of summer, greys both, opens cracks along the grain, and leaves the hollows dark.
"""
from __future__ import annotations

import numpy as np

from fields import blur, cells, field, hollow, mix, rgb, step, wave


def _rings(r, seed, wide):
    """Where in its year each place is, 0 (spring) to 1 (its hard summer wood), at `r` mm from the
    pith, the years `wide` mm across, more or less; and which year it is."""
    rng = np.random.default_rng(seed)
    n = int(r.max() / wide * 2.6) + 8
    slow = 1 + 0.45 * np.interp(np.arange(n), np.linspace(0, n, 9), rng.uniform(-1, 1, 9))
    w = wide * slow * rng.uniform(0.7, 1.35, n)
    edge = np.concatenate([[0], np.cumsum(w)])
    i = np.clip(np.searchsorted(edge, r, side="right") - 1, 0, n - 1)
    return (r - edge[i]) / w[i], i


def _cracks(shape, seed, count, long, wide, path, wave_px=2.0):
    """Cracks along x: how deep each place is in one, 0 to 1. `long`, `wide`: the least and the most,
    in pixels. `path`: how far the grain has wandered from straight at each place."""
    h, w = shape
    rng = np.random.default_rng(seed)
    out = np.zeros(shape)
    x = np.arange(w)
    for _ in range(count):
        y0, x0 = rng.uniform(0, h), rng.uniform(0, w)
        ln, half = rng.uniform(*long), rng.uniform(*wide) / 2
        t = ((x - x0 + w / 2) % w - w / 2) / (ln / 2)
        on = np.abs(t) < 1
        prof = half * np.sqrt(np.clip(1 - np.abs(t), 0, 1)) * (0.75 + 0.35 * wave(w, rng.integers(1 << 30), 40, 0.4))
        cy = y0 + path[int(y0) % h, :] - path[int(y0) % h, int(x0) % w] + wave_px * wave(w, rng.integers(1 << 30), 14, 1.0)
        for dy in range(-int(wide[1]) - 3, int(wide[1]) + 4):
            yy = np.round(cy).astype(int) + dy
            d = np.abs(yy - cy)
            v = np.where(on, np.clip((prof + 0.6 - d) / 1.2, 0, 1), 0)
            np.maximum.at(out, (yy % h, x), v)
    return out


def board(length, width, seed, mm=1.0, ring=2.4, pith=(18, 70), knots=0, wander=5.0, aside=(0, 0)):
    """One sawn face, `width` by `length` pixels of `mm`: its rings, the mm its knots reach, and how
    far its grain wanders (pixels, for its cracks to follow). `aside`: how far to one side of it the pith
    lay (mm): a board sawn toward the pith has straight, fine lines and no arches."""
    rng = np.random.default_rng(seed)
    y = (np.arange(width)[:, None] - width / 2) * mm
    x = np.arange(length)[None, :] * mm
    deep = rng.uniform(*pith) + wander * 2.2 * wave(length, seed + 1, 2, 1.2)[None, :]
    side = rng.uniform(-0.35, 0.35) * width * mm + wander * wave(length, seed + 2, 3)[None, :]
    if aside[1]:
        side = side + rng.choice([-1, 1]) * rng.uniform(*aside)
    push = 1.6 * field((width, length), seed + 3, 1.7, 9.0, 0, 30)
    knot = np.zeros((width, length))
    core = np.full((width, length), np.inf)
    for _ in range(knots):
        ky, kx, kr = rng.uniform(-0.32, 0.32) * width * mm, rng.uniform(0, length) * mm, rng.uniform(4.5, 11)
        dx = (x - kx + length * mm / 2) % (length * mm) - length * mm / 2
        d = np.hypot((y - ky), dx / 1.25)
        near = np.exp(-(d / (2.1 * kr)) ** 2)
        push = push + 1.9 * kr * near * np.sign(y - ky + 1e-3) * (0.55 + 0.45 * np.tanh(np.abs(y - ky) / kr))
        knot = np.maximum(knot, step(kr * 1.18, kr * 0.86, d))
        core = np.minimum(core, np.where(d < kr * 1.3, d, np.inf))
    r = np.hypot(y - side + push, np.maximum(4.0, deep))
    p, year = _rings(r, seed + 5, ring)
    hard = step(0.35, 0.9, p) * (1 - step(0.965, 1.0, p))
    path = -(wander * wave(length, seed + 2, 3)[None, :]) / mm * np.ones((width, 1))
    return hard, year, knot, core, path


def boards(px=1024, strips=6, seed=11, mm=1.0, ring=2.4, early="#cda774", late="#8f5f35", grey=0.0, old="#a39d92",
           oldlate="#7f766b", knots=(0, 2), cracks=5, eaten=0.22, fibre=0.055, pores=0.0, shine=None, tones=None, across=0.0,
           pith=(18, 70), stain="#3e342b", aside=(0, 0), wander=5.0):
    """A sheet of `strips` boards, one over another, each its own tree: colour, relief (mm), roughness.
    `grey`: how weathered, 0 to 1. `eaten`: mm the weather has taken of the soft wood. `pores`: oak's.
    `across`: the marks a saw or a planer left."""
    h = px // strips
    col, rel, rough = np.zeros((px, px, 3)), np.zeros((px, px)), np.zeros((px, px))
    rng = np.random.default_rng(seed)
    for s in range(strips):
        a, b = s * h, (s + 1) * h if s < strips - 1 else px
        n = b - a
        hard, year, knot, core, path = board(px, n, seed * 100 + s, mm, ring * rng.uniform(0.8, 1.25), pith, rng.integers(knots[0], knots[1] + 1), wander, aside)
        own = rng.uniform(-1, 1, 3)
        tone = (1 + 0.075 * own[0]) * np.array([1 + 0.02 * own[1], 1, 1 - 0.03 * own[1]])
        streak = field((n, px), seed * 7 + s, 0.55, 45.0)
        broad = field((n, px), seed * 9 + s, 1.6, 14.0, 0, 24)
        blotch = field((n, px), seed * 13 + s, 1.8, 2.5, 0, 18)
        c = mix(rgb(early), rgb(late), np.clip(hard * (0.8 + 0.12 * broad), 0, 1))
        c = c * (1 + fibre * streak + 0.045 * broad)[..., None]
        if knots[1]:
            kr = 0.5 + 0.5 * np.sin(np.where(np.isfinite(core), core, 0) * 1.9)
            kc = mix(rgb("#6d4527"), rgb("#8d6038"), kr)
            c = mix(c, kc, knot * 0.92)
        height = eaten * (hard - 0.4) + 0.05 * streak + 0.06 * broad
        height = height + knot * 0.12
        if grey > 0:
            old_c = mix(rgb(old), rgb(oldlate), np.clip(hard * 0.72 + 0.05 * streak, 0, 1)) * (1 + 0.075 * streak + 0.05 * broad)[..., None]
            old_c = mix(old_c, rgb("#77695c"), knot * 0.75)
            c = mix(c, old_c, np.clip(grey + 0.16 * blotch + 0.1 * broad, 0, 1) * (0.35 + 0.65 * min(1, grey * 1.4)))
        if pores > 0:
            dash = field((n, px), seed * 17 + s, 0.12, 26.0, 0, None)
            spring = 1 - step(0.18, 0.5, hard)
            hole = step(1.35, 2.3, dash) * (0.3 + 0.7 * spring) * pores
            c = c * (1 - 0.5 * hole)[..., None]
            height = height - 0.22 * hole
        ck = _cracks((n, px), seed * 19 + s, cracks, (60, 420), (0.7, 2.4), path) if cracks else np.zeros((n, px))
        height = height - 1.5 * ck
        if across:
            saw = np.sin(np.arange(px) / 6.1 * 2 * np.pi / 1.0 + 0.8 * wave(px, seed + s, 5))[None, :] * across
            height = height + 0.03 * saw
        c = c * tone
        dark = hollow(height, mm, (1.5, 4.0), 1.5)
        c = mix(c, rgb(stain), np.clip((1 - dark) * 1.15, 0, 0.85)) * (0.82 + 0.18 * dark)[..., None]
        c = mix(c, rgb(stain) * (0.55 + 0.25 * min(1, grey)), ck * (0.9 - 0.2 * min(1, grey)))
        col[a:b], rel[a:b] = c, height
        base = (0.86 if shine is None else shine)
        rough[a:b] = np.clip(base - 0.05 * hard + 0.03 * streak + 0.12 * ck, 0.05, 1)
    return col, rel, rough


def bare(px=1024, seed=5, mm=0.8, deep=2.6):
    """An old trunk with its bark long gone (x is up the trunk, y round it): silver, ribbed along its
    grain, which winds a little, with long cracks."""
    lean = field((px, px), seed, 2.2, 3.0, 0, 5) * 9
    yy, xx = np.mgrid[0:px, 0:px].astype(float)
    fine = field((px, px), seed + 1, 0.5, 60.0)
    rib = field((px, px), seed + 2, 1.05, 26.0, 6, 160)
    big = field((px, px), seed + 3, 1.6, 6.0, 0, 9)
    from fields import moved
    fine, rib = moved(fine, lean, 0 * lean), moved(rib, lean, 0 * lean)
    ck = _cracks((px, px), seed + 4, 26, (150, 760), (1.2, 7.0), -lean, 3.0)
    small = _cracks((px, px), seed + 5, 150, (30, 220), (0.5, 1.6), -lean, 1.5)
    rel = 0.5 * rib + 0.12 * fine + 0.5 * big - deep * ck - 0.7 * small
    warm = np.clip(0.5 + 0.35 * big + 0.2 * rib, 0, 1)
    c = mix(rgb("#aaa499"), rgb("#8b7d6c"), warm * 0.75)
    c = mix(c, rgb("#c9c4ba"), np.clip(0.28 * rib + 0.1, 0, 0.6))
    c = c * (1 + 0.075 * fine + 0.03 * rib)[..., None]
    rust = step(0.9, 2.2, field((px, px), seed + 6, 1.5, 5.0, 0, 14))
    c = mix(c, rgb("#8a6748"), rust * 0.45)
    lichen = step(1.75, 2.4, field((px, px), seed + 7, 1.0, 1.4, 5, 60)) * step(-0.3, 0.8, field((px, px), seed + 8, 1.6, 1.5, 0, 6))
    c = mix(c, rgb("#a3a98f"), lichen * 0.5)
    dark = hollow(rel, mm, (1.5, 4.5, 14.0), 1.0)
    c = c * (0.55 + 0.45 * dark)[..., None]
    c = mix(c, rgb("#2b241d"), np.clip(ck * 0.95 + small * 0.6, 0, 0.93))
    return c, rel, np.clip(0.84 - 0.03 * rib + 0.1 * ck, 0, 1)


def cut(px=512, seed=3, size_mm=240.0, ring=3.2, checks=7, early="#b9a283", late="#8b6d4c", grey=0.55, heart="#8c6a4b", crack=1.0, saw=0.4):
    """A cut end, its pith near the middle: rings, cracks that open toward the bark, and the weather's
    grey. Not a sheet that repeats. Colour, relief (mm), roughness."""
    mm = size_mm / px
    rng = np.random.default_rng(seed)
    yy, xx = (np.mgrid[0:px, 0:px] + 0.5) * mm - size_mm / 2
    ox, oy = rng.uniform(-0.05, 0.05, 2) * size_mm
    a = np.arctan2(yy - oy, xx - ox)
    r0 = np.hypot(yy - oy, xx - ox)
    lobes = sum(rng.uniform(-1, 1) * np.cos(k * a + rng.uniform(0, 6.28)) / k for k in range(1, 6))
    r = r0 * (1 + 0.05 * lobes * np.clip(r0 / (size_mm * 0.3), 0, 1)) + 0.35 * field((px, px), seed + 1, 1.6, 1.0, 0, 30)
    p, year = _rings(np.maximum(r, 0), seed + 2, ring)
    hard = step(0.3, 0.88, p) * (1 - step(0.95, 1.0, p))
    tone = np.random.default_rng(seed + 9).uniform(0.9, 1.08, year.max() + 2)[year]
    c = mix(rgb(early), rgb(late), hard * 0.85) * tone[..., None]
    c = mix(c, rgb(heart), 0.45 * step(size_mm * 0.34, size_mm * 0.22, r))
    # Rays, from the pith outward, too fine to see one by one.
    n_a = 1400
    ray = np.random.default_rng(seed + 3).standard_normal(n_a)
    ray = np.interp((a + np.pi) / (2 * np.pi) * n_a, np.arange(n_a), ray)
    c = c * (1 + 0.035 * ray * np.clip(r0 / 30, 0, 1))[..., None]
    grain = field((px, px), seed + 4, 0.2)
    c = c * (1 + 0.04 * grain)[..., None]
    rel = 0.25 * hard + 0.05 * grain
    # The saw's own marks, in long flat arcs across it.
    arc = np.hypot(xx - size_mm * 1.6, yy + size_mm * 0.7)
    marks = np.sin(arc * 2 * np.pi / 3.1 + 1.5 * field((px, px), seed + 5, 1.5, 1.0, 0, 8))
    rel = rel + 0.07 * saw * marks
    c = c * (1 + 0.03 * saw * marks)[..., None]
    old = mix(rgb("#a49d92"), rgb("#7b7267"), hard * 0.8) * (1 + 0.05 * grain)[..., None]
    c = mix(c, old, np.clip(grey + 0.16 * field((px, px), seed + 6, 1.6, 1.0, 0, 10), 0, 1))
    ck = np.zeros((px, px))
    ang = rng.uniform(0, 6.28)
    for i in range(checks):
        ang += 2 * np.pi / checks * rng.uniform(0.6, 1.4)
        inner = rng.uniform(0.02, 0.28) * size_mm / 2 * (0.3 if i == 0 else 1)
        half0 = crack * (rng.uniform(1.6, 3.2) if i == 0 else rng.uniform(0.35, 1.3))
        bend = rng.uniform(-0.25, 0.25)
        wob = 0.02 * np.interp(r0, np.linspace(0, size_mm, 40), rng.uniform(-1, 1, 40))
        da = np.angle(np.exp(1j * (a - ang - bend * r0 / size_mm - wob)))
        half = half0 * np.clip((r0 - inner) / (size_mm * 0.5 - inner), 0, 1) ** 0.8
        ck = np.maximum(ck, np.clip((half + 0.35 - np.abs(da) * r0) / (0.35 + mm), 0, 1) * (r0 > inner) * (np.cos(da) > 0))
    rel = rel - 3.0 * ck
    dark = hollow(rel, mm, (1.2, 3.5), 1.0)
    c = c * (0.6 + 0.4 * dark)[..., None]
    c = mix(c, rgb("#1f1812"), ck * 0.95)
    return c, rel, np.clip(0.88 + 0.08 * ck, 0, 1)


def bark(px=1024, seed=21, mm=0.6, plate=(25, 105), deep=7.5, low="#40362d", mid="#6f6459", high="#969084", red="#80604b", moss=0.5):
    """Old bark (x is up the trunk): plates that part and join, `plate` mm across and along, each cracked
    into scales that lie at their own height; its colour goes with how far out a place stands."""
    shape = (px, px)
    size = px * mm
    yy, xx = np.mgrid[0:px, 0:px].astype(float)
    big = 9.0 * field(shape, seed, 1.5, 2.0, 2, 14) / mm + 2.6 * field(shape, seed + 1, 1.0, 1.6, 14, 70) / mm
    far = 15.0 * field(shape, seed + 2, 1.5, 1.4, 2, 14) / mm + 4.0 * field(shape, seed + 3, 1.0, 1.2, 14, 70) / mm
    d, i, n = cells(shape, max(12, round(size * size / (plate[0] * plate[1]))), seed, plate[1] / plate[0], 0.98, at=(yy + big, xx + far))
    rng = np.random.default_rng(seed)
    own = rng.uniform(-1, 1, n)[i[..., 0]]
    ragged = field(shape, seed + 4, 1.0, 2.2, 20, 160)
    gap = np.clip(3.4 + 1.9 * field(shape, seed + 5, 1.4, 1.5, 0, 12) + 0.8 * ragged, 0.5, 9)
    e = np.maximum(0, (d[..., 1] - d[..., 0]) * mm)
    t1 = np.clip(e / (gap * 2.3), 0, 1)
    ridge = 1 - (1 - t1) ** 2.2
    d2, i2, n2 = cells(shape, max(40, round(size * size / (plate[0] * plate[1] * 0.085))), seed + 9, 2.1, 0.98, at=(yy + big * 1.2, xx + far * 0.8))
    own2 = rng.uniform(-1, 1, n2)[i2[..., 0]]
    e2 = np.maximum(0, (d2[..., 1] - d2[..., 0]) * mm)
    open2 = np.clip(0.55 + 0.5 * field(shape, seed + 6, 1.4, 1.2, 0, 18), 0, 1)
    scale = 1 - np.exp(-e2 / 0.9)
    leaf = field(shape, seed + 7, 1.15, 2.8, 6, 150)
    step_ = np.floor(leaf * 1.7) + step(0.55, 1.0, (leaf * 1.7) % 1.0)
    fine, grit = field(shape, seed + 8, 0.9, 3.0, 12), field(shape, seed + 10, 0.5, 1.3, 40)
    rel = deep * ridge * (0.86 + 0.14 * own) + ridge * (1.9 * scale * open2 + 0.95 * own2 * scale) + 0.55 * step_ * (0.4 + 0.6 * ridge) + 0.42 * fine + 0.16 * grit
    out = (rel - rel.mean()) / rel.std()
    dark = hollow(rel, mm, (1.2, 3.5, 9.0), 0.85)
    c = mix(rgb(low), rgb(mid), step(-1.9, 0.1, out + 0.22 * fine))
    c = mix(c, rgb(high), np.clip(step(-0.2, 1.7, out + 0.25 * leaf) * (0.72 + 0.28 * own2), 0, 1))
    c = mix(c, rgb(red), np.clip(step(0.6, 1.9, field(shape, seed + 11, 1.2, 2.0, 3, 60) + 0.5 * own2) * 0.55, 0, 1))
    c = c * (1 + 0.075 * own2 * scale + 0.05 * fine + 0.05 * grit + 0.05 * own)[..., None]
    grown = step(1.0, 2.3, field(shape, seed + 12, 1.2, 1.2, 6, 90)) * step(-0.2, 0.8, out)
    c = mix(c, rgb("#a3a892"), grown * moss)
    c = c * (0.50 + 0.50 * dark)[..., None]
    return c, rel, np.clip(0.93 + 0.02 * grit, 0, 1)


def twig(px=512, seed=31, mm=0.5, tone="#7b7063", light="#9f9484", scar="#4a4036"):
    """Young bark, smooth: fine wrinkles along it, breathing pores in short dashes round it, scars."""
    shape = (px, px)
    fine = field(shape, seed, 1.15, 5.0, 4)
    broad = field(shape, seed + 1, 1.6, 2.0, 0, 8)
    ring = field(shape, seed + 2, 1.0, 0.22, 6)
    pore = step(2.0, 2.7, field(shape, seed + 3, 0.0, 0.35, 16, 44))
    c = mix(rgb(tone), rgb(light), np.clip(0.42 + 0.26 * broad + 0.16 * fine, 0, 1))
    c = mix(c, rgb("#b9ae9b"), pore * 0.6)
    rel = 0.13 * fine + 0.07 * ring + 0.26 * pore + 0.3 * broad
    crack = _cracks(shape, seed + 4, 22, (20, 130), (0.5, 1.5), np.zeros(shape), 1.0)
    rel = rel - 0.6 * crack
    c = c * (1 + 0.045 * fine + 0.03 * ring)[..., None]
    c = mix(c, rgb(scar), crack * 0.7)
    dark = hollow(rel, mm, (1.2, 3.0), 1.0)
    return c * (0.65 + 0.35 * dark)[..., None], rel, np.clip(0.8 - 0.03 * fine, 0, 1)


def char(px=512, seed=41, mm=0.6):
    """Burnt wood (x along the grain): checked into blocks, black with a silver bloom, ash in its cracks."""
    shape = (px, px)
    yy, xx = np.mgrid[0:px, 0:px].astype(float)
    push = 7.0 * field(shape, seed + 7, 1.4, 1.0, 2, 26)
    pull = 9.0 * field(shape, seed + 8, 1.4, 1.0, 2, 26)
    d, i, n = cells(shape, 230, seed, 1.7, 0.95, at=(yy + push, xx + pull))
    wide = 1.1 + 0.7 * field(shape, seed + 9, 1.3, 1.0, 0, 9)
    edge = np.maximum(0, (d[..., 1] - d[..., 0]) * mm - np.clip(wide, 0.15, 3) * 0.5)
    dome = 1 - np.exp(-edge / 1.6)
    own = np.random.default_rng(seed).uniform(-1, 1, n)[i[..., 0]]
    line = field(shape, seed + 1, 0.8, 18.0, 6)
    rel = 2.6 * dome + 0.55 * own * dome + 0.2 * line
    c = mix(rgb("#0f0d0c"), rgb("#373432"), np.clip(dome * (0.62 + 0.18 * own + 0.12 * line), 0, 1))
    ash = step(0.3, 2.2, field(shape, seed + 3, 1.5, 1.6, 0, 26) + 0.25 * line)
    c = mix(c, rgb("#9b958e"), np.clip(ash * (0.5 - 0.15 * dome), 0, 0.7))
    c = mix(c, rgb("#4a3526"), step(0.9, 2.4, field(shape, seed + 4, 1.6, 2.0, 0, 9)) * 0.5)
    dark = hollow(rel, mm, (2.0, 5.0), 0.8)
    return c * (0.6 + 0.4 * dark)[..., None], rel, np.clip(0.93 + 0.05 * line * 0.5 + 0.06 * ash, 0.8, 1)
