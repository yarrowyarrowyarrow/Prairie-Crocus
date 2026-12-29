"""things.py: the yard's things, one function each. Sizes are the catalogue's (src/db/structures.py)."""
from __future__ import annotations

import numpy as np

import deadwood
import made
import shelter
import stones
from looks import size_m
from mesh import Thing, turn, unit

S = {k: size_m(k) for k in ("cedar", "bare", "bark", "twig", "cane", "zinc", "rust", "iron", "concrete", "granite", "compost", "ash", "char", "brass", "paint")}


def packed(rng, inside, sizes, gap=0.0004, miss=60):
    """Round things put by hand into a frame until no more go in: each where there is room, as low as
    it goes. `inside(x, y, r)`: whether one fits the frame; `sizes()`: the next one's radius."""
    out, missed = [], 0
    x0, x1, y0, y1 = inside.box
    while missed < miss:
        r, best = sizes(), None
        Q = np.array(out).reshape(-1, 3)
        for x in rng.uniform(x0 + r, x1 - r, 26):
            near = Q[np.abs(Q[:, 0] - x) < Q[:, 2] + r + gap]
            y = y0 + r
            for _ in range(12):                 # let it down, then up past whatever it is in
                hit = near[(near[:, 0] - x) ** 2 + (near[:, 1] - y) ** 2 < (near[:, 2] + r) ** 2 * 0.9995]
                if not len(hit):
                    break
                y = float((hit[:, 1] + np.sqrt((hit[:, 2] + r + gap) ** 2 - (hit[:, 0] - x) ** 2)).max())
            else:
                continue
            if inside(x, y, r) and (best is None or y < best[1]):
                best = (x, y, r)
        if best:
            out.append(best)
            missed = 0
        else:
            missed += 1
    return out


def _box(x0, x1, y0, y1):
    def inside(x, y, r):
        return x - r >= x0 and x + r <= x1 and y - r >= y0 and y + r <= y1
    inside.box = (x0, x1, y0, y1)
    return inside


def screw(t, at, out=(0, 0, 1), r=0.0042):
    """The head of a screw, a little below the wood."""
    from mesh import frame
    rot, _ = frame((0, 0, 0), out)
    th = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    rim = np.asarray(at) + (np.stack([np.full(8, 0.0006), r * np.cos(th), r * np.sin(th)], 1)) @ rot.T
    t.end(rim, unit(out), "zinc", tint=0.62, capsize=0.24, dome=0.0004)


def tube(t, x, y, r, z0, z1, wall=0.18, sides=9, shut=None, tone=1.0):
    """A cane lying along z, its open end at `z1`: the cut rim, the hole down it, and as much of its outside as shows."""
    sides = 11 if r > 0.0095 else 9 if r > 0.0072 else 8
    th = np.linspace(0, 2 * np.pi, sides + 1) + t.rng.uniform(0, 1)
    c = np.stack([np.cos(th), np.sin(th)], 1)
    ri = r * (1 - 2 * wall)
    at = lambda rad, z: np.stack([x + c[:, 0] * rad, y + c[:, 1] * rad, np.full(sides + 1, z)], 1)
    n = sides + 1
    quad = lambda a: [[a + j, a + j + n, a + j + 1] for j in range(sides)] + [[a + j + 1, a + j + n, a + j + n + 1] for j in range(sides)]
    u, v = t.rng.uniform(0, 1, 2)
    out = np.stack([c[:, 0], c[:, 1], np.zeros(n)], 1)
    uv = lambda along, rad: np.stack([np.full(n, u + along / S["cane"]), v + th * rad / S["cane"]], 1)
    front = np.tile([0, 0, 1.0], (n, 1))
    t.add("cane", np.vstack([at(r, z1 - 0.045), at(r, z1)]), np.vstack([out, out]), np.vstack([uv(z1 - 0.045, r), uv(z1, r)]), quad(0), tone * 0.92)
    t.add("cane", np.vstack([at(r, z1), at(ri, z1)]), np.vstack([front, front]), np.vstack([uv(z1, r), uv(z1 + .006, r)]), quad(0), tone * 1.13)
    deep = 0.002 if shut else 0.05
    t.add("cane", np.vstack([at(ri, z1), at(ri, z1 - deep)]), np.vstack([-out, -out]), np.vstack([uv(z1, ri), uv(z1 - deep, ri)]), quad(0),
          np.r_[np.full(n, 0.55), np.full(n, 0.06 if not shut else 0.45)][:, None] * np.ones(3) * tone)
    if shut:
        look, tint = shut
        rim = at(ri, z1 - deep)[:-1]
        pos = np.vstack([[x, y, z1 - deep + 0.0012], rim])
        nor = np.vstack([[0, 0, 1.0], unit(np.stack([c[:-1, 0], c[:-1, 1], np.full(sides, 1.6)], 1))])
        t.add(look, pos, nor, t.rng.uniform(0, 1, 2) + (pos[:, :2] - [x, y]) / 0.3, [[0, 1 + j, 1 + (j + 1) % sides] for j in range(sides)], np.asarray(tint) * t.rng.uniform(0.85, 1.1))


MUD = ("concrete", (0.98, 0.76, 0.55))
LEAF = ("concrete", (0.60, 0.66, 0.38))


def bee_hotel():
    """A house for the bees that nest alone: a cedar box on a post, its front open on cut canes, reeds
    and drilled wood, some of them already sealed. 0.6 m wide, 0.3 deep, 1.6 to its ridge."""
    t = Thing(7)
    rng = t.rng
    W, D, y0, eave, ridge = 0.52, 0.19, 0.93, 1.385, 1.575
    zf, zb, th = 0.105, 0.105 - D, 0.019
    # The post, and a short brace under the floor on each side.
    t.board((0, -0.02, 0.012), (0, y0 + 0.30, 0.012), 0.089, 0.089, "cedar", up=(0, 0, 1), soft=0.006, tint=(0.80, 0.80, 0.80))
    for s in (-1, 1):
        t.board((s * 0.045, y0 - 0.17, 0.012), (s * 0.19, y0 - 0.004, 0.012), 0.060, 0.032, "cedar", up=(0, 0, 1), tint=(0.88, 0.86, 0.84))
    # The box: floor, sides, back, the shelf and what stands between.
    mid = y0 + 0.245
    t.board((-W / 2 - 0.012, y0, (zf + zb) / 2), (W / 2 + 0.012, y0, (zf + zb) / 2), D + 0.012, th, "cedar")
    for s in (-1, 1):
        t.board((s * W / 2, y0 + th / 2, (zf + zb) / 2), (s * W / 2, eave + 0.012, (zf + zb) / 2), D, th, "cedar", up=(s, 0, 0))
    t.plate([[-W / 2, eave - 0.02], [W / 2, eave - 0.02], [W / 2, eave + 0.006], [0, ridge - 0.004], [-W / 2, eave + 0.006]],
            lambda q, d: (np.stack([q[:, 0], q[:, 1], np.full(len(q), zb + 0.015 - d)], 1), np.tile([0, 0, 1.0], (len(q), 1))), 0.014, "cedar",
            lambda q: np.stack([0.3 + q[:, 0] / S["cedar"], 0.02 + (q[:, 1] % 0.16) / S["cedar"]], 1), 0.8)
    for i in range(4):
        y = y0 + th / 2 + 0.056 + i * 0.112
        half = W / 2 - 0.004
        t.board((-half, y, zb + 0.008), (half, y, zb + 0.008), 0.110, 0.014, "cedar", up=(0, 0, 1), tint=(0.8, 0.8, 0.8))
    t.board((-W / 2 + th / 2, mid, (zf + zb) / 2 - 0.004), (W / 2 - th / 2, mid, (zf + zb) / 2 - 0.004), D - 0.012, th * 0.85, "cedar", tint=(0.95, 0.92, 0.88))
    top = eave + 0.004
    t.board((-W / 2 + th / 2, top, (zf + zb) / 2 - 0.004), (W / 2 - th / 2, top, (zf + zb) / 2 - 0.004), D - 0.012, th * 0.85, "cedar", tint=(0.95, 0.92, 0.88))
    cut = 0.035
    t.board((cut, y0 + th / 2, (zf + zb) / 2 - 0.004), (cut, mid - th * 0.42, (zf + zb) / 2 - 0.004), D - 0.012, th * 0.8, "cedar", up=(1, 0, 0), tint=(0.92, 0.9, 0.86))
    cut2 = -0.055
    t.board((cut2, mid + th * 0.42, (zf + zb) / 2 - 0.004), (cut2, top - th * 0.42, (zf + zb) / 2 - 0.004), D - 0.012, th * 0.8, "cedar", up=(1, 0, 0), tint=(0.92, 0.9, 0.86))
    # The roof: three lapped boards a side, over the front and the back by a hand's breadth.
    slope = np.arctan2(ridge - eave, W / 2)
    for s in (-1, 1):
        d = np.array([np.cos(slope) * s, -np.sin(slope), 0])
        n = np.array([np.sin(slope) * s, np.cos(slope), 0])
        run = (W / 2) / np.cos(slope) + 0.045
        for k in range(3):
            m = np.array([0, ridge + 0.004, 0]) + d * (run * (k + 0.5) / 3) + n * (0.012 - 0.0045 * k)
            tilt = unit(n + d * 0.085)
            t.board(m + [0, 0, zb - 0.045], m + [0, 0, zf + 0.058], run / 3 + 0.020, 0.014, "cedar", up=tilt, tint=(0.86, 0.87, 0.88), bow=0.002)
    t.board((0, ridge + 0.021, zb - 0.048), (0, ridge + 0.021, zf + 0.061), 0.052, 0.016, "cedar", tint=(0.84, 0.85, 0.86))
    for s in (-1, 1):
        for y in (y0 + 0.004, mid, top):
            screw(t, (s * (W / 2), y, zf + 0.0005))
        for y in (y0 + 0.06, y0 + 0.2, mid + 0.05, mid + 0.17):
            screw(t, (s * (W / 2 + th / 2 + 0.0004), y, 0.02), (s, 0, 0))
    seal = lambda p: (MUD if rng.random() < 0.72 else LEAF) if rng.random() < p else None
    face = zf - 0.022
    pushed = lambda: 0.010 - 0.034 * rng.random() ** 2.2          # most stand level at the front, some went in farther
    # Bamboo below on the left, as big as a thumb and as small as a pencil.
    room = _box(-W / 2 + th / 2 + 0.001, cut - th * 0.4 - 0.001, y0 + th / 2, mid - th * 0.42)
    for x, y, r in packed(rng, room, lambda: rng.uniform(0.0092, 0.0135) if rng.random() < 0.42 else rng.uniform(0.0064, 0.0088)):
        tube(t, x, y, r, zb + 0.02, face + pushed(), 0.14, 10, seal(0.24), rng.uniform(0.78, 1.10))
    # Reeds above on the right.
    room = _box(cut2 + th * 0.4 + 0.001, W / 2 - th / 2 - 0.001, mid + th * 0.42, top - th * 0.42)
    for x, y, r in packed(rng, room, lambda: rng.uniform(0.0076, 0.0104) if rng.random() < 0.8 else rng.uniform(0.0060, 0.0072)):
        tube(t, x, y, r, zb + 0.05, face + pushed(), 0.15, 8, seal(0.22), rng.uniform(0.80, 1.15) * np.array([1.0, 0.97, 0.9]))
    # Drilled rounds of a branch below on the right, with small ones and canes between.
    room = _box(cut + th * 0.4 + 0.001, W / 2 - th / 2 - 0.001, y0 + th / 2, mid - th * 0.42)
    order = iter([0.056, 0.047, 0.051, 0.043, 0.036, 0.040, 0.030, 0.033, 0.026, 0.024, 0.021, 0.019, 0.022, 0.017])
    for x, y, r in packed(rng, room, lambda: next(order, None) or rng.uniform(0.0065, 0.0135), miss=140):
        z = face + rng.uniform(-0.008, 0.012)
        if r < 0.0135:
            tube(t, x, y, r, zb + 0.03, z, 0.14, 9, seal(0.12), rng.uniform(0.85, 1.05))
        else:
            drilled_round(t, x, y, r, zb + 0.03, z, seal)
    # A drilled block above on the left.
    x0, x1, ya, yb = -W / 2 + th / 2 + 0.002, cut2 - th * 0.4 - 0.002, mid + th * 0.42, top - th * 0.42 - 0.002
    rows = 3
    hh = (yb - ya) / rows
    for k in range(rows):
        lo, hi = ya + k * hh + 0.0008, ya + (k + 1) * hh - 0.0008
        z = face + rng.uniform(-0.006, 0.008)
        drilled_block(t, x0, x1, lo, hi, zb + 0.03, z, seal)
    # Under the ridge, canes again.
    def gable(x, y, r):
        room_ = (ridge - 0.012 - y) / (ridge - eave) * (W / 2)
        return y - r >= gable.box[2] and abs(x) + r / np.sin(np.pi / 2 - slope) * 1.02 <= room_
    gable.box = (-W / 2 + 0.03, W / 2 - 0.03, top + th * 0.42, ridge - 0.02)
    for x, y, r in packed(rng, gable, lambda: rng.uniform(0.0090, 0.0128) if rng.random() < 0.5 else rng.uniform(0.0064, 0.0088), miss=160):
        tube(t, x, y, r, zb + 0.03, face + pushed(), 0.14, 9, seal(0.22), rng.uniform(0.80, 1.08))
    return t


def drilled_round(t, x, y, r, z0, z1, seal):
    """A length of branch lying along z with its bark on, its cut end full of holes."""
    rng = t.rng
    n = 20 if r > 0.03 else 14
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    wob = 1 + 0.025 * np.interp(th, np.linspace(0, 2 * np.pi, 7), np.r_[(q := rng.uniform(-1, 1, 6)), q[:1]])
    ring = np.stack([np.cos(th) * r * wob, np.sin(th) * r * wob], 1)
    outer = np.vstack([ring, ring[:1]])
    k = n + 1
    bark = lambda z: np.stack([x + outer[:, 0], y + outer[:, 1], np.full(k, z)], 1)
    nn = np.stack([outer[:, 0] / r, outer[:, 1] / r, np.zeros(k)], 1)
    v = np.linspace(0, 2 * np.pi * r / S["bark"], k) + rng.uniform(0, 1)
    u = rng.uniform(0, 1)
    quad = [[j, j + k, j + 1] for j in range(n)] + [[j + 1, j + k, j + k + 1] for j in range(n)]
    t.add("bark", np.vstack([bark(z0), bark(z1)]), np.vstack([nn, nn]), np.stack([np.r_[np.full(k, u), np.full(k, u + (z1 - z0) / S["bark"])], np.r_[v, v]], 1), quad, 0.9)
    # The bark's own edge, then the wood, a hair higher.
    inner = outer * (1 - min(0.12, 0.0028 / r))
    a, b = bark(z1), np.stack([x + inner[:, 0], y + inner[:, 1], np.full(k, z1 + 0.0004)], 1)
    t.add("bark", np.vstack([a, b]), np.tile([0, 0, 1.0], (2 * k, 1)), np.stack([np.r_[np.full(k, u), np.full(k, u + .01)], np.r_[v, v]], 1), quad, 0.62)
    rad = r * (1 - min(0.12, 0.0028 / r))
    holes = []
    for _ in range(900):
        h = rng.choice([0.0021, 0.0029, 0.0037, 0.0046])
        a_, d = rng.uniform(0, 2 * np.pi), np.sqrt(rng.uniform(0, 1)) * (rad - h - 0.004)
        p = (np.cos(a_) * d, np.sin(a_) * d)
        if d >= 0 and all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > (h + q[2] + 0.0042) ** 2 for q in holes):
            holes.append((p[0], p[1], h))
        if len(holes) >= (r / 0.0105) ** 1.35:
            break
    kq = rng.integers(4)
    sc, c = min(0.235 / rad, 2.083), np.array([0.25 + 0.5 * (kq % 2), 0.25 + 0.5 * (kq // 2)])
    place = lambda q, d: (np.stack([x + q[:, 0], y + q[:, 1], np.full(len(q), z1 + 0.0004 - d)], 1), np.tile([0, 0, 1.0], (len(q), 1)))
    t.drilled(inner[:-1], holes, place, "cut", 0.03, uv=lambda q: c + np.asarray(q) * sc, tint=rng.uniform(0.95, 1.12), sides=9, plug=lambda i: seal(0.16))


def drilled_block(t, x0, x1, y0, y1, z0, z1, seal):
    """A sawn block lying along z with rows of holes bored in its end."""
    rng = t.rng
    w, h = x1 - x0, y1 - y0
    m = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    e = 0.0016
    q = np.array([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]])
    f = q - np.sign(q) * e
    tone = rng.uniform(0.92, 1.12) * np.array([1, 0.985, 0.955])
    kq = rng.integers(4)
    off = np.array([0.25 + 0.5 * (kq % 2), 0.25 + 0.5 * (kq // 2)]) + rng.uniform(-0.05, 0.05, 2)
    uv = lambda p: off + np.asarray(p) * [1.35, 1.35]
    ring = np.vstack([q, q[:1]])
    ringf = np.vstack([f, f[:1]])
    P = lambda r_, z: np.stack([m[0] + r_[:, 0], m[1] + r_[:, 1], np.full(len(r_), z)], 1)
    for j in range(4):
        a, b, fa, fb = ring[j:j + 1], ring[j + 1:j + 2], ringf[j:j + 1], ringf[j + 1:j + 2]
        n = np.array([[b[0, 1] - a[0, 1], -(b[0, 0] - a[0, 0]), 0]])
        n = unit(n)
        pos = np.vstack([P(a, z0), P(b, z0), P(a, z1 - e), P(b, z1 - e), P(fa, z1), P(fb, z1)])
        nor = np.vstack([n, n, n, n, [[0, 0, 1]], [[0, 0, 1]]])
        L = np.linalg.norm(b - a)
        u0, v0 = rng.uniform(0, 1), rng.integers(6) / 6 + 0.02
        zz = np.array([z0, z0, z1 - e, z1 - e, z1, z1]) / S["cedar"]
        t.add("cedar", pos, nor, np.stack([u0 + zz, 1 - (v0 + np.array([0, L, 0, L, 0, L]) / S["cedar"])], 1), [[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4]], tone)
    cols, rows = int(w / 0.0165), 2
    holes = []
    for i in range(cols):
        for k in range(rows):
            r = rng.choice([0.0025, 0.0033, 0.0041, 0.0049])
            holes.append(((i + 0.5) / cols * (w - 0.008) - (w - 0.008) / 2 + rng.uniform(-0.0012, 0.0012), (k + 0.5) / rows * h - h / 2 + rng.uniform(-0.0012, 0.0012), r))
    place = lambda p, d: (np.stack([m[0] + p[:, 0], m[1] + p[:, 1], np.full(len(p), z1 - d)], 1), np.tile([0, 0, 1.0], (len(p), 1)))
    t.drilled(f, holes, place, "cut", 0.03, uv=uv, tint=tone, sides=9, plug=lambda i: seal(0.18))


THINGS = {
    "bee_hotel": dict(make=bee_hotel, size_m=0.6, width_m=0.3, height_m=1.6, scale="uniform"),
    "native_bee_log": dict(make=deadwood.bee_log, size_m=1.2, width_m=0.4, height_m=0.45, scale="uniform"),
    "snag": dict(make=deadwood.snag, size_m=1.0, height_m=3.5, scale="uniform"),
    "brush_pile": dict(make=deadwood.brush_pile, size_m=2.5, height_m=1.0, scale="uniform"),
    "compost_bin": dict(make=made.compost_bin, size_m=1.5, height_m=1.0, scale="uniform"),
    "rain_barrel": dict(make=made.rain_barrel, size_m=0.8, height_m=1.3, scale="uniform"),
    "fire_pit": dict(make=made.fire_pit, size_m=2.0, height_m=0.45, scale="wide"),
    "bench": dict(make=made.bench, size_m=1.8, width_m=0.6, height_m=0.85, scale="bench", shade=dict(ghosts=("third",))),
    "door": dict(make=made.door, size_m=0.9, width_m=1.2, height_m=2.36, scale="wall"),
    "downspout": dict(make=made.downspout, size_m=0.3, width_m=0.6, height_m=1.7, scale="wall", shade=dict(alone=True)),        # (its pipe is drawn out to the wall it is on)
    "rocks": dict(make=stones.rocks, size_m=1.0, height_m=0.6, scale="set", shade=dict(alone=True, ground=False)),
    "spigot": dict(make=made.spigot, size_m=0.3, width_m=0.3, height_m=0.56, scale="wall"),
    # What is walked under (V5.21): a corner each sees the other's roof, so the rays go farther than to a bench's own slats.
    "pergola": dict(make=shelter.pergola, size_m=3.6, width_m=3.0, height_m=2.6, scale="frame", third=5.2, feet_m=0.4, shade=dict(reach=1.6, ghosts=("tb", "tf"))),
    "cabana": dict(make=shelter.cabana, size_m=3.6, width_m=2.6, height_m=2.75, scale="frame", feet_m=0.4, roof="paint", shade=dict(reach=3.2)),
}
