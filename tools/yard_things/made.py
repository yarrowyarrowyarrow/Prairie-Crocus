"""made.py: what somebody built: the compost bin, the rain barrel, the fire ring, the bench, and what is
on a house's wall: its door, its downspout and its tap."""
from __future__ import annotations

import numpy as np

from fields import field
from looks import size_m
from mesh import Thing, frame, turn, unit

S = {k: size_m(k) for k in ("cedar", "oak", "slat", "deal", "bark", "twig", "cane", "zinc", "rust", "iron", "concrete", "compost", "ash", "char", "brass", "paint")}
TAU = 2 * np.pi
lit = lambda *c: np.asarray(c[0] if len(c) == 1 else c, float) ** 2.2            # a colour as a picture says it -> as light is counted


def head(t, at, out, look="zinc", r=0.0042, h=0.0008, tint=0.62, sides=8, group=None):
    """The head of a screw or a bolt: flat, or a dome `h` high."""
    rot, _ = frame((0, 0, 0), out)
    q = np.linspace(0, TAU, sides, endpoint=False)
    rim = np.stack([0 * q + 0.0003, r * np.cos(q), r * np.sin(q)], 1)
    top = np.stack([0 * q + h, 0.62 * r * np.cos(q), 0.62 * r * np.sin(q)], 1)
    P = np.vstack([rim, top, [[h * 1.12, 0, 0]]]) @ rot.T + at
    N = unit(np.vstack([rim * [0, 1, 1] / r + [0.9, 0, 0], top * [0, 1, 1] / r * 0.6 + [1, 0, 0], [[1, 0, 0]]]) @ rot.T)
    k = sides
    tri = [[j, (j + 1) % k, k + j] for j in range(k)] + [[(j + 1) % k, k + (j + 1) % k, k + j] for j in range(k)] + [[k + j, k + (j + 1) % k, 2 * k] for j in range(k)]
    uv = t.rng.uniform(0, 1, 2) + np.vstack([rim[:, 1:], top[:, 1:], [[0, 0]]]) / 0.3
    t.add(look, P, N, uv, tri, tint, group)


def box(t, lo, hi, look, tint=1.0, soft=0.003, group=None, sheet=None, ends=None):
    """A block from corner to corner, its edges eased."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    m, d = (lo + hi) / 2, hi - lo
    t.board((lo[0], m[1], m[2]), (hi[0], m[1], m[2]), d[2], d[1], look, soft=soft, seg=0.25, strips=1, sheet=sheet or S[look], ends=ends or look, tint=tint, lane=0.12, group=group, endtint=1.0)


# ── the compost bin ───────────────────────────────────────────────────────────

def compost_bin():
    """A bay of slats for a yard's leaves and kitchen peelings: open to the air on three sides, loose boards
    in front, and the heap in it. About 1.2 m a side, 1.0 high."""
    t = Thing(41)
    rng = t.rng
    W, D, H = 1.26, 1.14, 1.0
    p = 0.089
    zf, zb = D / 2, -D / 2
    for x in (-1, 1):
        for z in (zf - p / 2 - 0.022, zb + p / 2 + 0.022):
            t.board((x * (W / 2 - p / 2 - 0.022), -0.02, z), (x * (W / 2 - p / 2 - 0.022), H, z), p, p, "cedar", up=(0, 0, 1), soft=0.004, tint=rng.uniform(0.78, 0.92))
    ys = 0.055 + np.arange(6) * 0.158 + 0.070
    ys = ys[ys < H - 0.07]
    for y in ys:
        for x in (-1, 1):
            j = rng.normal(0, 0.004, 4)
            t.board((x * (W / 2 - 0.011), y + j[0], zb + j[1]), (x * (W / 2 - 0.011), y + j[2], zf + j[3]), 0.138, 0.022, "cedar", up=(x, 0, 0), bow=rng.normal(0, 0.003), twist=rng.normal(0, 0.02))
            for z in (zb + 0.03 + p / 2, zf - 0.03 - p / 2):
                for dy in (-0.036, 0.036):
                    head(t, (x * (W / 2 + 0.0006), y + dy, z), (x, 0, 0))
        j = rng.normal(0, 0.004, 4)
        t.board((-W / 2 + 0.024 + j[0], y + j[1], zb + 0.011), (W / 2 - 0.024 + j[2], y + j[3], zb + 0.011), 0.138, 0.022, "cedar", up=(0, 0, -1), bow=rng.normal(0, 0.003))
        for x in (-1, 1):
            for dy in (-0.036, 0.036):
                head(t, (x * (W / 2 - 0.024 - p / 2), y + dy, zb - 0.0006), (0, 0, -1))
    # In front, two battens on each post make a slot, and the boards drop into it.
    for x in (-1, 1):
        for z in (zf - 0.024 - p * 0.18, zf - 0.024 - p * 0.86):
            t.board((x * (W / 2 - 0.022 - p - 0.011), 0.02, z), (x * (W / 2 - 0.022 - p - 0.011), H - 0.03, z), 0.026, 0.022, "deal", up=(-x, 0, 0), tint=0.86)
    zs = zf - 0.024 - p * 0.52
    for k in range(3):
        j = rng.normal(0, 0.003, 2)
        t.board((-W / 2 + 0.115, 0.072 + k * 0.147 + j[0], zs), (W / 2 - 0.115, 0.072 + k * 0.147 + j[1], zs), 0.140, 0.022, "cedar", up=(0, 0, 1), bow=rng.normal(0, 0.003), tint=rng.uniform(0.95, 1.08))
    # The heap: highest at the back, slumped to the boards in front.
    nx, nz = 46, 44
    xs, zz = np.linspace(-W / 2 + 0.026, W / 2 - 0.026, nx), np.linspace(zb + 0.026, zs - 0.012, nz)
    X, Z = np.meshgrid(xs, zz, indexing="ij")
    lump = field((nx, nz), 5, 1.5, 1.0, 1, 7) * 0.032 + field((nx, nz), 6, 1.0, 1.0, 5, 22) * 0.012
    back = (zz[-1] - Z) / (zz[-1] - zz[0])
    side = 1 - np.abs(X / (W / 2)) ** 3
    Y = 0.375 + 0.33 * np.clip(back * 1.35, 0, 1) ** 0.9 + 0.07 * side + lump
    P = np.stack([X, Y, Z], -1)
    N = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
    k = nz
    tri = [q for i in range(nx - 1) for j in range(nz - 1) for q in ((i * k + j, i * k + j + 1, i * k + k + j + 1), (i * k + j, i * k + k + j + 1, i * k + k + j))]
    uv = np.stack([X / S["compost"] + 0.2, (Z - 0.4 * Y) / S["compost"]], -1)
    t.add("compost", P.reshape(-1, 3), N.reshape(-1, 3), uv.reshape(-1, 2), tri, 1.0)
    # What shows of it between the slats.
    ring = np.vstack([P[:, 0], P[1:, -1][::-1][:0], ])
    for line, out in ((P[:, 0], (0, 0, -1)), (P[0], (-1, 0, 0)), (P[-1], (1, 0, 0)), (P[:, -1], (0, 0, 1))):
        n = len(line)
        low = line * [1, 0, 1]
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
        t.add("compost", np.vstack([line, low]), np.tile(np.asarray(out, float), (2 * n, 1)), np.vstack([np.stack([run / S["compost"], line[:, 1] / S["compost"]], 1), np.stack([run / S["compost"], 0 * run], 1)]),
              [q for i in range(n - 1) for q in ((i, i + 1, n + i), (i + 1, n + i + 1, n + i))], 0.7)

    def on(x, z):
        i, j = np.clip(int(round((x - xs[0]) / (xs[1] - xs[0]))), 0, nx - 1), np.clip(int(round((z - zz[0]) / (zz[1] - zz[0]))), 0, nz - 1)
        return Y[i, j], N[i, j]
    # Leaves, stalks and straw thrown on last.
    brown = lit([[0.62, 0.44, 0.26], [0.70, 0.53, 0.31], [0.50, 0.35, 0.23], [0.74, 0.60, 0.37], [0.47, 0.50, 0.28], [0.56, 0.42, 0.29], [0.66, 0.51, 0.35]])
    for _ in range(150):
        x, z = rng.uniform(xs[0] + 0.05, xs[-1] - 0.05), rng.uniform(zz[0] + 0.05, zz[-1] - 0.03)
        y, n = on(x, z)
        leaf(t, (x, y + 0.004, z), unit(n + rng.normal(0, 0.28, 3)), rng.uniform(0.028, 0.062), brown[rng.integers(len(brown))] * rng.uniform(0.75, 1.1))
    for _ in range(90):
        x, z, a, L = rng.uniform(xs[0] + 0.1, xs[-1] - 0.1), rng.uniform(zz[0] + 0.1, zz[-1] - 0.1), rng.uniform(0, TAU), rng.uniform(0.06, 0.22)
        q = np.linspace(-0.5, 0.5, 4)
        px, pz = np.clip(x + q * L * np.cos(a), xs[0], xs[-1]), np.clip(z + q * L * np.sin(a), zz[0], zz[-1])
        py = np.array([on(u, v)[0] for u, v in zip(px, pz)]) + 0.005 + rng.uniform(0, 0.010, 4)
        straw = rng.random() < 0.7
        t.pole(np.stack([px, py, pz], 1), rng.uniform(0.0011, 0.0019) if straw else rng.uniform(0.002, 0.004), "cane" if straw else "twig", 4, S["cane"], 0.1, caps=(False, False), tint=rng.uniform(0.85, 1.25))
    # A mower's worth of grass, tipped out over one corner and going yellow.
    for _ in range(620):
        a, d = rng.uniform(0, TAU), 0.25 * np.sqrt(rng.random())
        x, z = np.clip(-0.27 + 1.25 * d * np.cos(a), xs[0] + 0.02, xs[-1] - 0.02), np.clip(0.12 + d * np.sin(a), zz[0] + 0.02, zz[-1] - 0.02)
        y, n = on(x, z)
        blade(t, (x, y + 0.006 + 0.016 * rng.random() * (1 - d / 0.26), z), n, rng.uniform(0.025, 0.060), lit([[0.42, 0.53, 0.24], [0.52, 0.58, 0.30], [0.66, 0.63, 0.38], [0.35, 0.45, 0.21]])[rng.integers(4)] * rng.uniform(0.75, 1.2))
    # Three stalks out of a bed, stiff and lying on what is highest under them; then the kitchen's bucket: a
    # cabbage's outer leaves, peel, and shells trodden to bits.
    for x, z, a, L, r in ((0.17, 0.02, 0.35, 0.58, 0.0060), (0.05, -0.16, -0.22, 0.66, 0.0075), (0.29, -0.05, 1.05, 0.40, 0.0050)):
        q = np.linspace(-0.5, 0.5, 6)
        px, pz = np.clip(x + q * L * np.cos(a), xs[0], xs[-1]), np.clip(z + q * L * np.sin(a), zz[0], zz[-1])
        py = np.array([on(u, v)[0] for u, v in zip(px, pz)])
        flat = py[0] + (py[-1] - py[0]) * (q + 0.5)
        t.pole(np.stack([px, flat + 0.75 * np.maximum(py - flat, 0).max() + r + rng.normal(0, 0.003, 6), pz + rng.normal(0, 0.004, 6)], 1), np.linspace(r, 0.62 * r, 6), "cane", 7, S["cane"], 0.1, cap="cane", tint=np.array([0.80, 0.74, 0.60]) * rng.uniform(0.72, 0.95))
    some = lambda: (rng.normal(0.22, 0.13), rng.normal(0.27, 0.07))
    for kind, many in (("peel", 8), ("carrot", 14), ("leaf", 6), ("shell", 26)):
        for _ in range(many):
            x, z = some()
            x, z = np.clip(x, xs[0] + 0.05, xs[-1] - 0.05), np.clip(z, zz[0] + 0.05, zz[-1] - 0.03)
            y, n = on(x, z)
            scrap(t, (x, y + 0.007, z), n, kind)
    return t


def blade(t, at, up, long, tint):
    """A cut blade of grass, lying as it fell."""
    rng = t.rng
    way = unit(np.cross(up, rng.normal(0, 1, 3)))
    side = np.cross(way, up) * rng.uniform(0.0012, 0.0022)
    lift = np.asarray(up) * rng.uniform(-0.004, 0.012)
    a, b = np.asarray(at) - way * long / 2, np.asarray(at) + way * long / 2 + lift
    m = (a + b) / 2 + np.asarray(up) * rng.uniform(0.0, 0.006)
    P = np.array([a - side * 0.6, a + side * 0.6, m - side, m + side, b])
    t.add("paint", P, np.tile(unit(up + 0.3 * rng.normal(0, 1, 3)), (5, 1)), rng.uniform(0, 1, 2) + np.zeros((5, 2)), [[0, 1, 2], [1, 3, 2], [2, 3, 4]], tint)


def scrap(t, at, up, kind):
    """What a kitchen throws out: a curl of orange peel, a shaving of carrot, a cabbage leaf, half an egg's shell."""
    rng = t.rng
    x = unit(np.cross(up, rng.normal(0, 1, 3)))
    z = np.cross(x, up)
    if kind == "shell":
        # A chip of one: a scrap of a small ball's skin, its rim as it broke, hollow side up or down.
        r, n = rng.uniform(0.019, 0.023), 8
        lean = unit(np.asarray(up) * rng.choice([-1, 1]) + rng.normal(0, 0.30, 3))
        x = unit(np.cross(lean, x))
        z = np.cross(x, lean)
        th = np.linspace(0, TAU, n, endpoint=False) + rng.uniform(-0.25, 0.25, n)
        far = rng.uniform(0.24, 0.62) * rng.uniform(0.62, 1.15, n)
        rows = [(np.zeros(1), np.zeros(1)), (th, far * 0.55), (th, far)]
        d = np.vstack([np.outer(np.sin(f) * np.cos(q), x) + np.outer(np.sin(f) * np.sin(q), z) + np.outer(np.cos(f), lean) for q, f in rows])
        P = np.asarray(at) + (d - lean * 0.86) * r
        tri = [[0, 1 + k, 1 + (k + 1) % n] for k in range(n)] + [q for k in range(n) for q in ([1 + k, 1 + n + k, 1 + n + (k + 1) % n], [1 + k, 1 + n + (k + 1) % n, 1 + (k + 1) % n])]
        a, b, c = P[tri[0]]
        if np.cross(b - a, c - a) @ d[0] < 0:
            tri = [q[::-1] for q in tri]
        uv = rng.uniform(0, 1, 2) + P[:, [0, 2]] / 0.3
        t.add("paint", P, d, uv, tri, lit([0.84, 0.80, 0.73] if rng.random() < 0.55 else [0.72, 0.53, 0.40]) * rng.uniform(0.85, 1.05))
        t.add("paint", P - d * 0.0005, -d, uv, [q[::-1] for q in tri], lit(0.84, 0.81, 0.76) * 0.9)
        return
    if kind == "leaf":
        # A cabbage's outer leaf, gone limp and torn: smaller scraps of it, no two facing one way.
        for _ in range(3):
            leaf(t, np.asarray(at) + rng.normal(0, 0.018, 3) * [1, 0.15, 1], unit(np.asarray(up) + rng.normal(0, 0.55, 3)), rng.uniform(0.028, 0.062), lit([[0.40, 0.47, 0.25], [0.50, 0.52, 0.31], [0.34, 0.41, 0.21]])[rng.integers(3)])
        return
    long, wide, turn_, tone = (rng.uniform(0.07, 0.12), 0.013, rng.uniform(1.5, 3.2), lit(0.86, 0.50, 0.16)) if kind == "peel" else (rng.uniform(0.05, 0.10), 0.0065, rng.uniform(0.6, 1.8), lit(0.80, 0.45, 0.18))
    n = 9
    a = np.linspace(-0.5, 0.5, n) * turn_
    r = long / turn_
    mid = np.outer(np.sin(a) * r, x) + np.outer((1 - np.cos(a)) * r * 0.45, up) + np.outer((1 - np.cos(a)) * r * 0.6, z)
    w = wide / 2 * np.sin(np.linspace(0.25, np.pi - 0.25, n)) ** 0.6
    tilt = unit(z + np.asarray(up) * rng.uniform(-0.5, 0.5))
    P = np.vstack([mid + np.outer(w, tilt), mid - np.outer(w, tilt)]) + at
    nn = unit(np.cross(np.gradient(mid, axis=0), tilt))
    nn *= np.where((nn @ np.asarray(up))[:, None] < 0, -1, 1)
    N = np.vstack([nn, nn])
    tri = [q for i in range(n - 1) for q in ((i, i + 1, n + i), (i + 1, n + i + 1, n + i))]
    uv = rng.uniform(0, 1, 2) + P[:, [0, 2]] / 0.3
    t.add("paint", P, N, uv, tri, tone * rng.uniform(0.85, 1.05))
    t.add("paint", P - N * 0.0012, -N, uv, [q[::-1] for q in tri], lit(0.86, 0.79, 0.63) if kind == "peel" else tone * 0.8)


def leaf(t, at, up, long, tint):
    """A dead leaf, curled, lying with its face toward `up`."""
    rng = t.rng
    a = rng.normal(0, 1, 3)
    x = unit(np.cross(up, a))
    z = np.cross(x, up)
    f = np.array([0, 0.28, 0.62, 1.0])
    w = np.array([0.06, 0.36, 0.30, 0.0]) * rng.uniform(0.75, 1.15)
    cup, bend = rng.uniform(0.05, 0.30), rng.uniform(-0.10, 0.28)
    mid = np.outer(f - 0.5, x) * long + np.outer(bend * (f - 0.4) ** 2 * long, up)
    l, r = mid + (np.outer(w, z) + np.outer(cup * w, up)) * long, mid + (np.outer(-w, z) + np.outer(cup * w, up)) * long
    P = np.vstack([l, mid, r]) + at
    n = np.vstack([up - z * cup, up + 0 * z, up + z * cup])
    N = np.vstack([np.tile(unit(q), (4, 1)) for q in n])
    tri = [q for i in range(3) for s in (0, 4) for q in ((s + i, s + i + 4, s + i + 1), (s + i + 1, s + i + 4, s + i + 5))]
    uv = rng.uniform(0, 1, 2) + np.stack([np.tile(f, 3) * long, np.repeat([1, 0, -1], 4) * np.tile(w, 3) * long], 1) / 0.3
    c = np.repeat([[1.0], [0.82], [1.0]], 4, 0) * np.asarray(tint)
    t.add("paint", P, N, uv, tri, c)
    t.add("paint", P - np.asarray(up) * 0.0008, -N, uv, tri, np.asarray(tint) * 0.8)


# ── the rain barrel ───────────────────────────────────────────────────────────

def rain_barrel():
    """An oak barrel on two courses of concrete block, high enough to stand a can under its brass tap;
    a screened mouth in its lid. 0.64 m through its belly, 1.3 to its top."""
    t = Thing(53)
    rng = t.rng
    y0, H, re, rb = 0.385, 0.875, 0.262, 0.319
    # The blocks: two one way, two the other.
    for k, (a, b) in enumerate((((-0.196, -0.200), (-0.006, 0.200)), ((0.004, -0.196), (0.194, 0.204)))):
        box(t, (a[0], 0.0, a[1]), (b[0], 0.188, b[1]), "concrete", rng.uniform(0.9, 1.05), 0.005)
    for a, b in (((-0.203, -0.192), (0.197, -0.004)), ((-0.196, 0.006), (0.204, 0.196))):
        box(t, (a[0], 0.193, a[1]), (b[0], 0.381, b[1]), "concrete", rng.uniform(0.92, 1.08), 0.005)
    rr = lambda y: rb - (rb - re) * np.abs(2 * np.clip(y, 0, H) / H - 1) ** 2.1
    # Its staves, no two as wide, a seam between each and the next.
    n = 25
    w = rng.uniform(0.78, 1.22, n)
    edge = np.r_[0, np.cumsum(w / w.sum() * TAU)] + 0.3
    ys = np.r_[0, 0.006, np.linspace(0.03, H - 0.03, 15), H - 0.006, H]
    tall = S["oak"] / 9
    for k in range(n):
        a, b = edge[k], edge[k + 1]
        d = 0.0034 / rb
        th = np.array([a, a + d, a + (b - a) * 0.33, a + (b - a) * 0.67, b - d, b])
        deep = np.array([0.0040, 0.0, -0.0006, -0.0006, 0.0, 0.0040])
        own = rng.normal(0, 0.0006)
        R = np.stack([rr(ys) + own - q - 0.004 * ((ys < 0.003) | (ys > H - 0.003)) for q in deep], 1)
        pos = np.stack([R * np.cos(th), np.repeat(ys[:, None], 6, 1) + y0, R * np.sin(th)], -1)
        g = np.gradient(rr(ys), ys)
        tilt = np.stack([0.5 * np.ones(6) * 0, 0 * th], 0)
        lean = np.array([-0.9, -0.25, -0.05, 0.05, 0.25, 0.9])
        out = np.stack([np.cos(th + lean * 0.9), 0 * th, np.sin(th + lean * 0.9)], -1)
        nor = unit(np.repeat(out[None], len(ys), 0) + np.stack([0 * g, -g, 0 * g], 1)[:, None, :])
        strip, u0 = rng.integers(9), rng.uniform(0, 1)
        v0 = (strip + 0.5) * tall + np.array([-1, -0.92, -0.33, 0.33, 0.92, 1]) * (b - a) * rb * 0.5
        uv = np.stack([np.repeat((u0 + ys / S["oak"])[:, None], 6, 1), np.repeat(1 - v0[None] / S["oak"], len(ys), 0)], -1)
        tri = [q for i in range(len(ys) - 1) for j in range(5) for q in ((i * 6 + j, i * 6 + j + 1, i * 6 + 7 + j), (i * 6 + j, i * 6 + 7 + j, i * 6 + 6 + j))]
        tone = rng.uniform(0.90, 1.10) * np.array([1, rng.uniform(0.97, 1.0), rng.uniform(0.92, 1.0)])
        shade = np.tile(np.array([0.45, 0.95, 1, 1, 0.95, 0.45]), len(ys))[:, None] * tone
        t.add("oak", pos.reshape(-1, 3), nor.reshape(-1, 3), uv.reshape(-1, 2), tri, shade)
        # Its top end, and what shows of its inside above the lid.
        q = np.array([a + 0.004, b - 0.004])
        ri = re - 0.026
        P = np.array([[r * np.cos(x), y, r * np.sin(x)] for r, y in ((re - 0.005, y0 + H), (ri, y0 + H - 0.002), (ri - 0.002, y0 + H - 0.021)) for x in q])
        top, inn = np.array([0, 1.0, 0]), np.array([-np.cos(q.mean()), 0, -np.sin(q.mean())])
        e = rng.uniform(0.1, 0.35, 2)
        t.add("cut", P[:4], np.tile(top, (4, 1)), e + (P[:4][:, [0, 2]] - P[0][[0, 2]]) * 1.6, [[0, 1, 2], [1, 3, 2]], tone * 0.9)
        t.add("oak", P[2:], np.tile(inn, (4, 1)), np.array([[0, 0], [0, 0.06], [0.04, 0], [0.04, 0.06]]) + rng.uniform(0, 1, 2), [[0, 1, 2], [1, 3, 2]], tone * 0.85)
    # The lid, and the mouth in it.
    yl = y0 + H - 0.019
    q = np.linspace(0, TAU, 49)[:-1]
    c = np.stack([np.cos(q), np.sin(q)], 1) * (re - 0.027)
    t.plate(c, lambda p, d: (np.stack([p[:, 0], np.full(len(p), yl - d), p[:, 1]], 1), np.tile([0, 1.0, 0], (len(p), 1))), 0.01, "oak", lambda p: np.stack([0.37 + p[:, 0] / S["oak"], 0.52 + p[:, 1] / S["oak"]], 1), 0.95)
    mx, mz, mr = 0.0, 0.0, 0.112
    t.put(None, (mx, yl, mz))
    t.turned([(mr + 0.024, 0.0), (mr + 0.024, 0.007), (mr + 0.006, 0.010), (mr + 0.004, 0.030), (mr + 0.007, 0.034), (mr + 0.004, 0.037), (mr, 0.034), (mr - 0.001, 0.004)], "zinc", 40, S["zinc"], tint=0.92)
    t.put()
    for v in np.arange(4) * TAU / 4 + 0.4:
        head(t, (mx + (mr + 0.015) * np.cos(v), yl + 0.0085, mz + (mr + 0.015) * np.sin(v)), (0, 1, 0), "zinc", 0.0045, 0.0022, 0.7, 6)
    q = np.linspace(0, TAU, 33)[:-1]
    t.end(np.stack([mx + mr * np.cos(q), np.full(32, yl + 0.002), mz + mr * np.sin(q)], 1), (0, 1, 0), "iron", tint=0.30)
    # The mesh is a shallow dome: leaves slide off one, and lie on a flat one.
    up_ = lambda x, z: yl + 0.034 + 0.026 * (1 - (x * x + z * z) / (mr * mr))
    for k in np.linspace(-1, 1, 25)[1:-1]:
        h = mr * np.sqrt(1 - k * k)
        u = np.linspace(-h, h, 7)
        for px, pz, y in ((np.full(7, k * mr), u, 0.0), (u, np.full(7, k * mr), 0.0009)):
            t.pole(np.stack([mx + px, up_(px, pz) + y, mz + pz], 1), 0.0009, "zinc", 3, S["zinc"], 0.1, caps=(False, False), tint=0.85)
    # Six hoops of steel, each lapped and riveted.
    for y, h in ((0.022, 0.044), (0.150, 0.038), (0.285, 0.036), (H - 0.285, 0.036), (H - 0.150, 0.038), (H - 0.022, 0.044)):
        lo, hi = max(0.0, y - h / 2), min(H, y + h / 2)
        a, b = float(rr(lo)) + 0.0026, float(rr(hi)) + 0.0026
        t.put(None, (0, y0, 0))
        tone = rng.uniform(0.44, 0.54)
        t.turned([(a - 0.0026, lo), (a, lo + 0.0004), ((a + b) / 2 + 0.0004, (lo + hi) / 2), (b, hi - 0.0004), (b - 0.0026, hi)], "zinc", 60, S["zinc"], tint=tone * np.array([1.0, 0.92, 0.82]))
        v = rng.uniform(1.1, 2.1)
        t.turned([(a, lo + 0.001), (a + 0.0022, lo + 0.0014), (b + 0.0022, hi - 0.0014), (b, hi - 0.001)], "zinc", 5, S["zinc"], tint=tone * 0.95, arc=(v, v + 0.17))
        t.put()
        for d in (0.045, 0.125):
            r = (a + b) / 2 + 0.0022
            head(t, (r * np.cos(v + d), y0 + (lo + hi) / 2, r * np.sin(v + d)), (np.cos(v + d), 0, np.sin(v + d)), "zinc", 0.0056, 0.0030, tone * 1.05, 9)
    # A tap low in front, and a stub near the top for when it is full.
    r = float(rr(0.085))
    t.put(None, (0, y0 + 0.085, r + 0.001))
    tap(t, wheel=False, scale=0.92)
    t.put()
    a = -0.62
    r = float(rr(H - 0.085))
    d = np.array([np.cos(a), 0, np.sin(a)])
    yo = y0 + H - 0.085
    p = d * (r - 0.01) + [0, yo, 0]
    t.pole([p + d * 0.008, p + d * 0.020], 0.0245, "brass", 6, S["brass"], 0.1, caps=(True, True), cap="brass", tint=0.95)
    t.pole([p, p + d * 0.050], 0.0135, "brass", 14, S["brass"], 0.1, caps=(False, False), tint=0.9)
    # And from it a hose down its side and away over the grass.
    e = np.array([-d[2], 0, d[0]])
    way = [d * (r + 0.026) + [0, yo, 0], d * (r + 0.070) + [0, yo - 0.003, 0], d * (r + 0.112) + [0, yo - 0.036, 0], d * (r + 0.132) + e * 0.010 + [0, yo - 0.12, 0], d * (rb + 0.112) + e * 0.034 + [0, yo - 0.36, 0],
           d * (rb + 0.088) + e * 0.062 + [0, 0.40, 0], d * (rb + 0.096) + e * 0.082 + [0, 0.17, 0], d * (rb + 0.140) + e * 0.110 + [0, 0.040, 0], d * (rb + 0.220) + e * 0.170 + [0, 0.011, 0], d * (rb + 0.285) + e * 0.270 + [0, 0.009, 0],
           d * (rb + 0.270) + e * 0.385 + [0, 0.009, 0], d * (rb + 0.315) + e * 0.490 + [0, 0.010, 0]]
    hose = lit(0.22, 0.34, 0.25)
    t.pole(curve(way, 54), 0.0150, "paint", 10, S["paint"], 0.1, caps=(False, True), cap="iron", tint=hose)
    t.pole([p + d * 0.030, p + d * 0.044], 0.0172, "zinc", 14, S["zinc"], 0.1, caps=(True, True), cap="zinc", tint=0.8)
    return t


def tap(t, wheel=True, scale=1.0, group=None):
    """A brass tap on a wall, its middle at the origin and out along +z: a flange, a body, a spout bent down
    with a thread for a hose, and a wheel or a lever to turn it."""
    k = scale
    R, off = t.at
    brass = dict(look="brass", sheet=S["brass"], across=0.12)

    def go(path, r, sides=16, tint=1.0, caps=(False, False), look="brass", cap="brass"):
        t.pole(np.asarray(path, float) * k, np.asarray(r, float) * k, look, sides, S[look], 0.12, caps=caps, cap=cap, tint=tint, group=group, capsize=0.3)
    go([(0, 0, 0), (0, 0, 0.0025), (0, 0, 0.0060), (0, 0, 0.0085), (0, 0, 0.0100)], [0.0315, 0.0315, 0.0300, 0.0250, 0.0165], 28, 0.95)
    go([(0, 0, 0.009), (0, 0, 0.021)], [0.0142, 0.0142], 18)
    go([(0, 0, 0.0195), (0, 0, 0.0200), (0, 0, 0.0215), (0, 0, 0.0365), (0, 0, 0.0380), (0, 0, 0.0385)], [0.012, 0.0186, 0.0198, 0.0198, 0.0186, 0.012], 6, 1.02)      # the nut, its corners eased
    # The body: a bulb round the valve's seat, drawn in where it meets the nut and the spout.
    z = np.array([0.0375, 0.043, 0.049, 0.056, 0.064, 0.072, 0.079, 0.085, 0.091])
    go(np.stack([0 * z, -0.0005 - 0.0020 * np.sin((z - 0.0375) / 0.0535 * np.pi), z], 1), [0.0140, 0.0158, 0.0190, 0.0216, 0.0224, 0.0214, 0.0188, 0.0160, 0.0146], 22)
    a = np.linspace(0, 1, 9) * np.pi * 0.43
    path = np.stack([0 * a, -0.0015 - 0.030 * (1 - np.cos(a)), 0.089 + 0.030 * np.sin(a)], 1)
    go(np.vstack([path, [[0, path[-1][1] - 0.008, path[-1][2] + 0.0014]]]), np.r_[np.linspace(0.0148, 0.0132, 9), 0.0130], 20)
    e = path[-1] + [0, -0.007, 0.0012]
    go([e, e + [0, -0.0010, 0], e + [0, -0.0052, 0.0004], e + [0, -0.0062, 0.0004]], [0.0135, 0.0168, 0.0168, 0.0140], 20, 1.02)      # a bead where the threads begin
    y = np.linspace(0, 1, 21)
    go(np.stack([0 * y, e[1] - 0.006 - y * 0.0175, 0 * y + e[2] + 0.0008], 1), 0.0139 + 0.0010 * np.sin(y * np.pi * 9.5), 20, 1.05, (False, True), cap="iron")
    # The bonnet: a neck out of the body, its nut, the packing nut on that, and the stem.
    go([(0, 0.0165, 0.064), (0, 0.0235, 0.064)], [0.0150, 0.0138], 18)
    go([(0, 0.0230, 0.064), (0, 0.0234, 0.064), (0, 0.0245, 0.064), (0, 0.0325, 0.064), (0, 0.0338, 0.064), (0, 0.0342, 0.064)], [0.011, 0.0160, 0.0170, 0.0170, 0.0160, 0.009], 6, 1.03)
    go([(0, 0.0335, 0.064), (0, 0.0338, 0.064), (0, 0.0400, 0.064), (0, 0.0408, 0.064)], [0.008, 0.0112, 0.0112, 0.0070], 6, 0.98)
    go([(0, 0.040, 0.064), (0, 0.054, 0.064)], [0.0046, 0.0046], 10, 0.95)
    if wheel:
        m = np.array([0, 0.054, 0.064])
        q = np.linspace(0, TAU, 25)
        wob = 0.0300 + 0.0024 * np.cos(q * 6)
        red = np.array([0.62, 0.10, 0.075])
        t.pole((m + np.stack([wob * np.cos(q), 0 * q, wob * np.sin(q)], 1)) * k, 0.0050 * k, "paint", 9, S["paint"], 0.1, caps=(False, False), tint=red, group=group)
        for v in np.arange(6) * TAU / 6:
            t.pole(np.array([m + [0, 0.001, 0], m + [0.0285 * np.cos(v), 0, 0.0285 * np.sin(v)]]) * k, 0.0034 * k, "paint", 7, S["paint"], 0.1, caps=(False, False), tint=red, group=group)
        go([m + [0, -0.004, 0], m + [0, 0.004, 0], m + [0, 0.0075, 0]], [0.0075, 0.0075, 0.0045], 10, 1.0, (False, True))
    else:
        q = np.linspace(0, 1, 6)
        t.bar(np.stack([0 * q, 0.0540 + 0.006 * np.sin(q * np.pi), 0.064 + q * 0.058], 1) * k, np.interp(q, [0, 0.4, 1], [0.011, 0.009, 0.014]) * k, 0.0045 * k, "brass", up=(1, 0, 0), soft=0.0015, sheet=S["brass"], group=group)
        go([(0, 0.049, 0.064), (0, 0.059, 0.064)], [0.0085, 0.0070], 6, 1.0, (False, True))
    return t


# ── the fire ring ─────────────────────────────────────────────────────────────

def fire_pit():
    """A ring of steel a metre across, rusted as they do, with a rolled lip: ash and charcoal in it, what is
    left of the last logs, and a grate on a post that swings over them."""
    t = Thing(61)
    rng = t.rng
    R, H, th = 0.5, 0.36, 0.006
    q = np.linspace(0, np.pi * 1.5, 10)
    roll = np.stack([R + 0.019 + 0.019 * np.cos(np.pi - q), H - 0.019 + 0.019 * np.sin(np.pi - q) * 1.0], 1)
    ys, sides = np.linspace(0.0, H - 0.036, 15), 144
    around = np.linspace(0, TAU, sides + 1)
    lick = sum(a * np.cos(k * around + rng.uniform(0, TAU)) for k, a in ((2, 0.030), (3, 0.034), (5, 0.028), (7, 0.022), (11, 0.016), (17, 0.010)))
    soot = np.clip((ys[:, None] + lick[None] - 0.185) / 0.10, 0, 1) ** 1.3
    # The paint it came in is long gone and the steel under it has gone two ways: orange where the wet stands, grey
    # and scaled where the fire was against it; and from its lip the rain has run down, each run as far as it got.
    hot = np.clip((ys[:, None] + 1.4 * lick[None] - 0.225) / 0.07, 0, 1) * (0.55 + 0.45 * np.cos(around * 1.0 - 0.6))[None]
    runs = np.zeros((len(ys), sides + 1))
    for _ in range(46):
        a, w, far, k = rng.uniform(0, TAU), rng.uniform(0.012, 0.042), rng.uniform(0.09, 0.33), rng.uniform(0.35, 1.0)
        side = np.abs(np.angle(np.exp(1j * (around - a)))) / w
        runs = np.maximum(runs, k * np.clip(1.6 - side, 0, 1)[None] * np.clip((ys[:, None] - (ys[-1] - far)) / 0.05, 0, 1))
    damp = np.exp(-ys[:, None] / 0.045) * (0.6 + 0.4 * np.cos(3 * around + 1.0)[None])
    lay = lambda c, of, share: c * (1 - share[..., None]) + c * np.asarray(of, float) * share[..., None]
    skin = np.tile(np.array([1.34, 1.16, 0.98]), (len(ys), sides + 1, 1))
    skin = lay(skin, (1.24, 0.96, 0.62), np.clip(damp, 0, 1))
    skin = lay(skin, (0.34, 0.37, 0.43), soot * 0.92)
    skin = lay(skin, (1.75, 1.95, 2.25), hot * soot * 0.55)
    skin = lay(skin, (0.58, 0.50, 0.44), runs * 0.72)
    t.turned([(R, y) for y in ys], "rust", sides, S["rust"], tint=skin.reshape(-1, 3))
    t.turned(np.vstack([[(R - th, H - 0.016)], roll]), "rust", 72, S["rust"], tint=np.array([0.80, 0.74, 0.72]), sharp=1.2, flip=True)
    t.turned([(R - th, H - 0.016), (R - th, 0.24), (R - th, 0.12), (R - th, 0.0)], "rust", 72, S["rust"], tint=np.array([0.24, 0.26, 0.30]), flip=False)
    # Where it is welded, and the feet it stands on.
    y = np.linspace(0.004, H - 0.034, 24)
    v = 2.35
    for r in (R + 0.001,):
        t.pole(np.stack([(r) * np.cos(v) + 0 * y, y, (r) * np.sin(v) + 0 * y], 1), 0.0042 + 0.0009 * np.sin(y * 260), "rust", 6, S["rust"], 0.2, caps=(False, False), tint=0.8)
    for v in np.array([0.2, 0.2 + TAU / 3, 0.2 + 2 * TAU / 3]):
        d = np.array([np.cos(v), 0, np.sin(v)])
        t.bar([d * (R + 0.003) + [0, 0.16, 0], d * (R + 0.003) + [0, 0.012, 0], d * (R + 0.010) + [0, 0.004, 0], d * (R + 0.085) + [0, 0.004, 0]], 0.044, 0.005, "rust", up=(-d[2], 0, d[0]), sheet=S["rust"], tint=0.92)
        head(t, d * (R + 0.0058) + [0, 0.12, 0], d, "rust", 0.010, 0.006, 0.9, 6)
        head(t, d * (R + 0.06) + [0, 0.0068, 0], (0, 1, 0), "rust", 0.010, 0.006, 0.9, 6)
    # The ash, heaped toward the middle.
    n, k = 15, 48
    f, a = np.linspace(0, 1, n), np.linspace(0, TAU, k + 1)
    F, A = np.meshgrid(f, a, indexing="ij")
    rough = field((64, 64), 9, 1.3, 1.0, 1, 14)
    X, Z = F * (R - th - 0.002) * np.cos(A), F * (R - th - 0.002) * np.sin(A)
    bump = rough[((X + 0.6) / 1.2 * 63).astype(int), ((Z + 0.6) / 1.2 * 63).astype(int)]
    ash_y = lambda x, z: 0.070 + 0.055 * np.exp(-(x * x + z * z) / 0.055)
    Y = ash_y(X, Z) + 0.0075 * bump
    P = np.stack([X, Y, Z], -1)
    N = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
    N[0], N[:, 0] = [0, 1, 0], N[:, 1]
    N[:, -1] = N[:, 0]
    m = k + 1
    tri = [q for i in range(n - 1) for j in range(k) for q in ((i * m + j, i * m + j + 1, i * m + m + j + 1), (i * m + j, i * m + m + j + 1, i * m + m + j))]
    t.add("ash", P.reshape(-1, 3), N.reshape(-1, 3), np.stack([X, Z], -1).reshape(-1, 2) / S["ash"], tri, 1.0)
    for _ in range(120):
        r, v = 0.40 * np.sqrt(rng.random()) , rng.uniform(0, TAU)
        x, z = r * np.cos(v), r * np.sin(v)
        lump(t, (x, ash_y(x, z) + 0.002, z), rng.uniform(0.007, 0.024) * (1.15 - r), "char", rng.uniform(0.7, 1.2))
    # What is left of the logs: charred through at the middle, their ends still wood.
    logs = [(0.12, 0.45, 0.60, 0.056, 0.02), (-0.10, 2.30, 0.54, 0.050, 0.075), (0.02, 1.35, 0.50, 0.046, 0.135), (0.16, 3.60, 0.34, 0.040, 0.05)]
    for off, way, L, r, up in logs:
        c, s = np.cos(way), np.sin(way)
        q = np.linspace(-0.5, 0.5, 12)
        base = np.array([-s * off, 0, c * off])
        eaten = 1 - 0.34 * np.exp(-((q + 0.05) / 0.22) ** 2) + rng.normal(0, 0.03, 12)
        y = 0.118 + up + r * 0.6 + 0.03 * np.abs(q) * rng.choice([-1, 1]) + 0.004 * rng.normal(0, 1, 12)
        path = base + np.stack([q * L * c, y, q * L * s], 1)
        split(t, path, r * eaten, np.abs(q) * L, L)
    # The grate, swung half over the fire.
    x = R + 0.075
    t.pole([(x, 0.0, 0.0), (x, 0.445, 0.0)], 0.0165, "rust", 14, S["rust"], 0.2, caps=(False, True), cap="rust", tint=0.85)
    t.pole([(x, 0.402, 0.0), (x, 0.436, 0.0)], 0.0225, "iron", 14, S["iron"], 0.2, caps=(True, True), cap="iron", tint=0.95)
    gw, gd, gy = 0.60, 0.40, 0.418
    x1 = x - 0.03
    x0 = x1 - gw
    fr = [(x0, gy, -gd / 2), (x1, gy, -gd / 2), (x1, gy, gd / 2), (x0, gy, gd / 2), (x0, gy, -gd / 2)]
    for a, b in zip(fr, fr[1:]):
        t.pole([a, b], 0.0062, "rust", 8, S["rust"], 0.2, caps=(True, True), cap="rust", tint=0.50)
    for q in np.linspace(x0, x1, 15)[1:-1]:
        t.pole([(q, gy + 0.004, -gd / 2), (q, gy + 0.004, gd / 2)], 0.0040, "rust", 7, S["rust"], 0.2, caps=(False, False), tint=rng.uniform(0.40, 0.58))
    t.pole([(x1 + 0.004, gy, 0.0), (x, gy, 0.0)], 0.009, "iron", 8, S["iron"], 0.2, caps=(False, False))
    q = np.linspace(0, 1, 60)
    hx = x0 - 0.02 - 0.13 * q
    t.pole([(x0, gy, 0), (x0 - 0.16, gy, 0)], 0.0042, "rust", 7, S["rust"], 0.2, caps=(False, False), tint=0.6)
    t.pole(np.stack([hx, gy + 0.0125 * np.cos(q * TAU * 9), 0.0125 * np.sin(q * TAU * 9)], 1), 0.0024, "zinc", 5, S["zinc"], 0.1, caps=(False, False), tint=0.75)
    return t


def lump(t, at, r, look, tint):
    """A broken piece of something: eight corners, none of them square."""
    rng = t.rng
    P = np.array([[1, 0, 0], [0.3, 0, 0.9], [-0.8, 0, 0.6], [-0.8, 0, -0.6], [0.3, 0, -0.9], [0.4, 0.8, 0.2], [-0.4, 0.75, 0.35], [-0.1, 0.7, -0.5]]) * rng.uniform(0.7, 1.25, (8, 3)) * r
    rot = turn(0, rng.uniform(0, TAU), 0)
    P = P @ rot.T + at
    from scipy.spatial import ConvexHull
    h = ConvexHull(P)
    c = P.mean(0)
    for s in h.simplices:
        q = P[s]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        n = unit(n * np.sign(np.dot(n, q.mean(0) - c)))
        if n[1] < -0.5:
            continue
        e = unit(q[1] - q[0])
        f = np.cross(n, e)
        t.add(look, q, np.tile(n, (3, 1)), rng.uniform(0, 1, 2) + np.stack([(q - q[0]) @ e, (q - q[0]) @ f], 1) / S[look], [[0, 1, 2]], tint)


def split(t, path, r, away, L):
    """A log split in three and burnt: its rind and its two flat faces, black where the fire was."""
    rng = t.rng
    n = len(path)
    d = unit(np.gradient(path, axis=0))
    side = unit(np.cross(d, [0, 1, 0]))
    up = np.cross(side, d)
    a = rng.uniform(0, TAU)
    arc = np.linspace(-0.95, 0.95, 6)
    ring = np.vstack([np.stack([np.cos(arc) - 0.35, np.sin(arc)], 1), [[-0.55, 0.12], [-0.55, -0.12]]])
    m = len(ring)
    ca, sa = np.cos(a), np.sin(a)
    ring = np.stack([ring[:, 0] * ca - ring[:, 1] * sa, ring[:, 0] * sa + ring[:, 1] * ca], 1)
    u0, v0 = rng.uniform(0, 1, 2)
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    for j in range(m):
        p, q = ring[j], ring[(j + 1) % m]
        rind = j < 5
        A = path + (side * p[0] + up * p[1]) * r[:, None]
        B = path + (side * q[0] + up * q[1]) * r[:, None]
        nn = np.array([q[1] - p[1], -(q[0] - p[0])])
        nn *= np.sign(nn @ (p + q))
        if rind:
            na, nb = p + 0.35 * np.array([ca, sa]), q + 0.35 * np.array([ca, sa])
        else:
            na = nb = nn
        NA, NB = unit(side * na[0] + up * na[1]), unit(side * nb[0] + up * nb[1])
        w = np.linalg.norm(p - q) * r.mean()
        burnt = away < 0.40 * L * rng.uniform(0.85, 1.1)
        for look, on in (("char", burnt), ("bark" if rind else "deal", ~burnt)):
            tri = [x for i in range(n - 1) if on[i] or on[i + 1] and look == "char" for x in ((i, n + i, i + 1), (i + 1, n + i, n + i + 1))]
            if look != "char":
                tri = [x for i in range(n - 1) if on[i] and on[i + 1] for x in ((i, n + i, i + 1), (i + 1, n + i, n + i + 1))]
            if not tri:
                continue
            vv = v0 + j * 0.13
            uv = np.vstack([np.stack([u0 + run / S[look], np.full(n, vv)], 1), np.stack([u0 + run / S[look], np.full(n, vv + w / S[look])], 1)])
            t.add(look, np.vstack([A, B]), np.vstack([NA, NB]), uv, tri, 1.0 if look == "char" else np.array([0.62, 0.52, 0.44]))
    for e, s in ((0, -1), (n - 1, 1)):
        rim = path[e] + (side[e] * ring[:, :1] + up[e] * ring[:, 1:]) * r[e]
        t.end(rim, d[e] * s, "cut", tint=np.array([0.62, 0.50, 0.42]))


# ── the bench ─────────────────────────────────────────────────────────────────

def curve(points, n=24):
    """A smooth line through `points`."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(points, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return CubicSpline(s, p)(np.linspace(0, s[-1], n))


def bench():
    """A park bench: ends of cast iron, varnished slats bolted to them. 1.8 m long, 0.6 deep, its seat at
    0.45 and its back at 0.85. `slats` are as long as the bench is; `left`, `right` and `third` stand where they do."""
    t = Thing(71)
    rng = t.rng
    L, w = 1.8, 0.042
    seat = curve([(0.246, 0.4195), (0.200, 0.4335), (0.09, 0.4235), (-0.035, 0.4115), (-0.148, 0.412)], 40)        # (z, y): under the slats
    back = curve([(-0.183, 0.445), (-0.205, 0.55), (-0.236, 0.70), (-0.268, 0.832)], 30)

    def frame_(x, arm, group):
        def bar(p, thick, wide=w, up=(1, 0, 0), n=26, **k):
            q = curve(p, n) if len(p) > 2 else np.asarray(p, float)
            t.bar(np.stack([np.full(len(q), x), q[:, 1], q[:, 0]], 1), wide, thick, "iron", up=up, soft=0.004, sheet=S["iron"], group=group, **k)
        # The front leg, down from the seat to a foot turned out; the back one, up into the back.
        bar([(0.262, 0.408), (0.254, 0.33), (0.206, 0.20), (0.212, 0.09), (0.262, 0.012)], np.interp(np.linspace(0, 1, 26), [0, 0.3, 0.8, 1], [0.030, 0.026, 0.021, 0.018]))
        bar([(-0.283, 0.012), (-0.232, 0.10), (-0.198, 0.22), (-0.166, 0.36), (-0.176, 0.455), (-0.200, 0.565), (-0.231, 0.710), (-0.248, 0.782), (-0.263, 0.816), (-0.286, 0.826), (-0.303, 0.811), (-0.297, 0.791), (-0.281, 0.792)], np.interp(np.linspace(0, 1, 56), [0, 0.26, 0.44, 0.84, 1], [0.018, 0.023, 0.028, 0.017, 0.010]), n=56)          # and over, rolled back on itself, as iron is finished
        bar(np.stack([seat[:, 0], seat[:, 1] - 0.012], 1)[::4], 0.024)
        # Between the legs, a bow with a ring in it.
        bar([(0.206, 0.205), (0.12, 0.285), (0.01, 0.315), (-0.10, 0.295), (-0.196, 0.225)], 0.015, w * 0.8)
        a = np.linspace(0, TAU, 21)
        t.bar(np.stack([np.full(21, x), 0.358 + 0.030 * np.sin(a), 0.012 + 0.034 * np.cos(a)], 1), w * 0.62, 0.010, "iron", up=(1, 0, 0), soft=0.003, sheet=S["iron"], caps=False, group=group)
        for s, z0 in ((1, 0.12), (-1, -0.095)):          # a leaf of iron in each corner
            bar([(z0 + s * 0.055, 0.262), (z0 + s * 0.030, 0.318), (z0 - s * 0.004, 0.330), (z0 + s * 0.012, 0.300)], np.linspace(0.011, 0.007, 14), w * 0.6, n=14)
        for z in (0.262, -0.283):                        # feet, bolted down
            box(t, (x - 0.034, 0.0, z - 0.036), (x + 0.034, 0.012, z + 0.036), "iron", 1.0, 0.004, group)
            head(t, (x + 0.021, 0.012, z), (0, 1, 0), "zinc", 0.0075, 0.005, 0.6, 6, group)
        if arm:
            bar([(-0.232, 0.690), (-0.13, 0.697), (0.02, 0.694), (0.150, 0.683), (0.236, 0.651), (0.272, 0.598), (0.256, 0.550), (0.222, 0.552), (0.221, 0.580)], np.r_[np.full(24, 0.017), np.linspace(0.017, 0.010, 12)], n=36)
            bar([(0.262, 0.408), (0.279, 0.470), (0.258, 0.530), (0.240, 0.590), (0.251, 0.632)], 0.017, w * 0.85, n=18)
    for x, arm, g in ((-L / 2 + 0.052, True, "left"), (L / 2 - 0.052, True, "right"), (0.0, False, "third")):
        frame_(x, arm, g)

    def along(line, at):
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
        p = np.array([np.interp(at, s, line[:, k]) for k in (0, 1)])
        d = unit(np.array([np.interp(at + 0.004, s, line[:, k]) - np.interp(at - 0.004, s, line[:, k]) for k in (0, 1)]))
        return p, d, s[-1]

    def slat(p, d, wide, thick, face):
        n = np.array([-d[1], d[0]])                      # out of the slat's face
        n = n if n @ face > 0 else -n
        c = p + n * thick / 2
        t.board((-L / 2, c[1] + rng.normal(0, 0.0008), c[0]), (L / 2, c[1] + rng.normal(0, 0.0008), c[0]), wide, thick, "slat", up=(0, n[1], n[0]), soft=0.0065, strips=8, sheet=S["slat"], ends="cut", tint=rng.uniform(0.84, 1.10) * np.array([1.0, rng.uniform(0.96, 1.01), rng.uniform(0.90, 1.0)]), group="slats", lane=0.03, endtint=np.array([0.72, 0.62, 0.54]), seg=0.30)
        for g, x in (("left", -L / 2 + 0.052), ("right", L / 2 - 0.052), ("third", 0.0)):
            q = p + n * (thick - 0.0004)
            head(t, (x, q[1], q[0]), (0, n[1], n[0]), "zinc", 0.0085, 0.0034, 0.72, 10, g)
    _, _, far = along(seat, 0)
    wide, gap = 0.0700, 0.0125
    for k in range(5):
        p, d, _ = along(seat, 0.004 + wide / 2 + k * (wide + gap))
        slat(p, d, wide, 0.030, np.array([0, 1.0]))
    for at in (0.092, 0.192, 0.306):                     # (the arms go in between the second and the third)
        p, d, _ = along(back, at)
        slat(p, d, 0.088, 0.027, np.array([1.0, 0.2]))
    return t


# ── on a wall ─────────────────────────────────────────────────────────────────

def door():
    """The back door: painted, two panels under a light of three panes, in a plain white casing; a lever
    and a bolt, a kick plate, and a step of concrete. Its leaf is 0.9 wide."""
    t = Thing(83)
    W, H, y0 = 0.90, 2.05, 0.18
    y1 = y0 + H - 0.0
    leaf_, white = np.array([0.245, 0.335, 0.335]), np.array([0.90, 0.885, 0.85])
    z = 0.012
    # The leaf: a slab, and on it the stiles and rails that stand a finger proud of its panels.
    st, zp = 0.112, z + 0.013

    def piece(x0, x1, a, b, out, back=0.0, tint=leaf_, look="paint", soft=0.004, group="leaf"):
        upright = (b - a) > (x1 - x0)
        m = (out + back) / 2
        if upright:
            t.board(((x0 + x1) / 2, a, m), ((x0 + x1) / 2, b, m), x1 - x0, out - back, look, up=(0, 0, 1), soft=soft, strips=1, sheet=S[look], ends=look, tint=tint, lane=0.08, group=group, endtint=1.0)
        else:
            t.board((x0, (a + b) / 2, m), (x1, (a + b) / 2, m), b - a, out - back, look, up=(0, 0, 1), soft=soft, strips=1, sheet=S[look], ends=look, tint=tint, lane=0.08, group=group, endtint=1.0)
    x0, x1 = -W / 2 + 0.003, W / 2 - 0.003
    piece(x0, x1, y0 + 0.012, y1 - 0.003, z, -0.03)
    rails = [(y0 + 0.012, y0 + 0.215), (y0 + 0.90, y0 + 1.02), (y0 + 1.56, y0 + 1.655), (y1 - 0.118, y1 - 0.003)]
    for a, b in ((x0, x0 + st), (x1 - st, x1)):
        piece(a, b, y0 + 0.012, y1 - 0.003, zp, z - 0.004)
    for a, b in rails:
        piece(x0 + st, x1 - st, a, b, zp, z - 0.004)
    # Two tall panels below, one broad above them, each raised in its frame.
    mid = (x0 + x1) / 2
    piece(mid - 0.05, mid + 0.05, rails[0][1], rails[1][0], zp, z - 0.004)
    for a, b, c, d in ((x0 + st, mid - 0.05, rails[0][1], rails[1][0]), (mid + 0.05, x1 - st, rails[0][1], rails[1][0]), (x0 + st, x1 - st, rails[1][1], rails[2][0])):
        m = 0.030
        P = np.array([[a, c, z + 0.001], [b, c, z + 0.001], [b, d, z + 0.001], [a, d, z + 0.001], [a + m, c + m, z + 0.0095], [b - m, c + m, z + 0.0095], [b - m, d - m, z + 0.0095], [a + m, d - m, z + 0.0095]])
        for j, n in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
            q = P[[j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j]]
            t.add("paint", q, np.tile(unit(np.array([n[0] * 0.30, n[1] * 0.30, 1.0])), (4, 1)), q[:, :2] / S["paint"], [[0, 1, 2], [0, 2, 3]], leaf_, "leaf")
        t.add("paint", P[4:], np.tile([0, 0, 1.0], (4, 1)), P[4:, :2] / S["paint"], [[0, 1, 2], [0, 2, 3]], leaf_, "leaf")
    # The light at the top: three panes and two bars.
    a, b, c, d = x0 + st, x1 - st, rails[2][1], rails[3][0]
    q = np.array([[a, c, z + 0.004], [b, c, z + 0.004], [b, d, z + 0.004], [a, d, z + 0.004]])
    t.add("glass", q, np.tile([0, 0, 1.0], (4, 1)), q[:, :2] / 0.3, [[0, 1, 2], [0, 2, 3]], 1.0, "leaf")
    for k in (1, 2):
        x = a + (b - a) * k / 3
        piece(x - 0.011, x + 0.011, c, d, zp - 0.002, z)
    # The handle and the bolt over it, both on the right; the kick plate.
    hx, hy = x1 - st / 2, y0 + 0.96
    t.put(None, (hx, hy, zp))
    R90 = turn(np.pi / 2, 0, 0)
    t.put(R90, (hx, hy, zp))
    t.turned([(0.0, 0.0115), (0.022, 0.0110), (0.0295, 0.0075), (0.0310, 0.0)], "zinc", 24, S["zinc"], tint=1.0, group="lock", flip=True)
    t.put(R90, (hx, hy + 0.145, zp))
    t.turned([(0.0, 0.0165), (0.0110, 0.0165), (0.0118, 0.0125), (0.0250, 0.0115), (0.0290, 0.0085), (0.0300, 0.0)], "zinc", 24, S["zinc"], tint=1.0, group="lock", flip=True)
    t.put()
    t.pole([(hx, hy, zp + 0.008), (hx, hy, zp + 0.050)], 0.0098, "zinc", 14, S["zinc"], 0.1, caps=(False, True), cap="zinc", group="lock")
    t.pole([(hx, hy, zp + 0.045), (hx - 0.020, hy, zp + 0.047), (hx - 0.075, hy - 0.001, zp + 0.047), (hx - 0.108, hy - 0.003, zp + 0.045)], [0.0100, 0.0092, 0.0082, 0.0068], "zinc", 14, S["zinc"], 0.1, caps=(True, True), cap="zinc", group="lock")
    piece(x0 + 0.03, x1 - 0.03, y0 + 0.022, y0 + 0.185, zp + 0.0018, zp - 0.002, np.array([0.36, 0.36, 0.345]), "paint", 0.0008)
    for x in (x0 + 0.045, x0 + 0.24, mid, x1 - 0.24, x1 - 0.045):
        for y in (y0 + 0.034, y0 + 0.173):
            head(t, (x, y, zp + 0.0018), (0, 0, 1), "zinc", 0.0040, 0.0014, 0.8, 8, "leaf")
    for y in (y0 + 0.20, y0 + 1.02, y0 + 1.85):          # the hinges' knuckles
        t.pole([(x0 - 0.003, y - 0.05, zp + 0.003), (x0 - 0.003, y + 0.05, zp + 0.003)], 0.0060, "zinc", 10, S["zinc"], 0.1, caps=(True, True), cap="zinc", tint=0.9, group="leaf")
    # The casing: a board up each side and one over them, with a drip cap; the sill.
    cw, ct = 0.092, 0.040
    for s in (-1, 1):
        a, b = sorted((s * (W / 2 + 0.004), s * (W / 2 + 0.004 + cw)))
        piece(a, b, y0 - 0.004, y1 + 0.006, ct, -0.01, white, soft=0.003, group="left" if s < 0 else "right")
    piece(-W / 2 - cw - 0.022, W / 2 + cw + 0.022, y1 + 0.006, y1 + 0.112, ct + 0.005, -0.01, white, soft=0.003, group="over")
    piece(-W / 2 - cw - 0.040, W / 2 + cw + 0.040, y1 + 0.112, y1 + 0.130, ct + 0.030, -0.01, white, soft=0.004, group="over")
    t.board((-W / 2 - 0.01, y0 + 0.002, 0.018), (W / 2 + 0.01, y0 + 0.002, 0.018), 0.110, 0.020, "zinc", soft=0.004, strips=1, sheet=S["zinc"], ends="zinc", tint=0.95, group="over")
    # The step.
    box(t, (-W / 2 - 0.16, 0.0, 0.0), (W / 2 + 0.16, y0 - 0.012, 0.90), "concrete", 1.0, 0.012, "over")
    return t


def section(w, d, ribs=3, deep=0.0062):
    """Round a rainwater pipe: a box with its corners rounded and its faces pressed into ribs."""
    c, out = 0.010, []
    for (ax, ay), (bx, by), n in (((-w / 2 + c, d / 2), (w / 2 - c, d / 2), (0, 1)), ((w / 2, d / 2 - c), (w / 2, -d / 2 + c), (1, 0)), ((w / 2 - c, -d / 2), (-w / 2 + c, -d / 2), (0, -1)), ((-w / 2, -d / 2 + c), (-w / 2, d / 2 - c), (-1, 0))):
        far = np.hypot(bx - ax, by - ay)
        k = max(2, int(round(far / 0.0052)))
        for i in range(k + 1):
            f = i / k
            r = ribs if far > 0.045 else ribs - 1
            press = deep * (0.5 - 0.5 * np.cos(TAU * r * f)) ** 2.2
            out.append((ax + (bx - ax) * f - n[0] * press, ay + (by - ay) * f - n[1] * press))
        q = np.pi / 4
        mx, my = {(0, 1): (w / 2 - c, d / 2 - c), (1, 0): (w / 2 - c, -d / 2 + c), (0, -1): (-w / 2 + c, -d / 2 + c), (-1, 0): (-w / 2 + c, d / 2 - c)}[n]
        a0 = np.arctan2(n[1], n[0])
        out.append((mx + c * np.cos(a0 - q), my + c * np.sin(a0 - q)))
    return np.array(out)


def sweep(t, path, sec, look, up, tint=1.0, group=None, sheet=None, scale=None, soil=None):
    """`sec` (across, out) carried along `path`; mitred where it bends. `soil`: what the rain has left on it, a
    colour for each point round it (n, 3), and a share of it for each place along it."""
    path = np.asarray(path, float)
    sheet = sheet or S[look]
    n = len(path)
    leg = unit(np.diff(path, axis=0))
    d = np.vstack([leg[:1], unit(leg[:-1] + leg[1:]), leg[-1:]]) if n > 2 else np.vstack([leg, leg])
    x = np.array([1.0, 0, 0])                            # it only ever bends in the plane across the wall
    ring = np.vstack([sec, sec[:1]])
    k = len(ring)
    tang = np.gradient(np.vstack([sec[-1:], ring, sec[1:2]]), axis=0)[1:-1]
    nn = unit(np.stack([-tang[:, 1], tang[:, 0]], 1))
    nn *= np.sign((nn * ring).sum(1).mean())
    v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))]
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    pos, nor, uv = [], [], []
    for i in range(n):
        o = unit(np.cross(x, d[i]))
        o = o * np.sign(o @ np.asarray(up, float)) if abs(o @ np.asarray(up, float)) > 1e-6 else o
        cosm = leg[min(i, n - 2)] @ d[i]
        s = 1.0 if scale is None else scale[i]
        pos.append(path[i] + ring[:, :1] * s * x + ring[:, 1:] * s / max(0.5, cosm) * o)
        nor.append(nn[:, :1] * x + nn[:, 1:] * o)
        uv.append(np.stack([np.full(k, run[i] / sheet), v / sheet], 1))
    tri = [q for i in range(n - 1) for j in range(k - 1) for q in ((i * k + j, i * k + j + 1, i * k + k + j), (i * k + j + 1, i * k + k + j + 1, i * k + k + j))]
    col = tint
    if soil is not None:
        of, share = np.vstack([soil[0], soil[0][:1]]), np.asarray(soil[1], float)
        col = np.concatenate([np.asarray(tint, float) * (1 + (of - 1) * s) for s in share])
    t.add(look, np.vstack(pos), np.vstack(nor), np.vstack(uv), tri, col, group)


def downspout():
    """Rain off the roof and away from the wall: a ribbed pipe held by straps, bent out to the eavestrough at
    its head and out onto a splash block at its foot. `pipe` is a metre, to be as long as the wall asks;
    `strap` goes where one is wanted; `head` reaches 0.45 m out and 0.42 up."""
    t = Thing(97)
    tone = np.array([0.80, 0.79, 0.755])
    sec = section(0.080, 0.058)
    z = 0.040
    # How far each point round it lies down in a groove: there the dust stays.
    r = np.max(np.abs(sec) / np.array([0.040, 0.029]), axis=1)
    low = np.clip((1 - r) / 0.10, 0, 1)[:, None] * (np.abs(sec[:, :1]) < 0.033)
    dust = 1 - low * np.array([0.06, 0.07, 0.085])
    streak = 1 - (0.045 * (0.5 + 0.5 * np.sin(np.arange(len(sec)) * 0.9 + 0.7)))[:, None] * np.array([0.9, 1.0, 1.15])
    grime = dust * streak
    sweep(t, [(0, 0.27, z), (0, 0.283, z), (0, 0.30, z), (0, 0.36, z), (0, 0.77, z), (0, 1.24, z), (0, 1.27, z)], sec, "paint", (0, 0, 1), tone, "pipe", soil=(grime, [1.5, 1.45, 1.4, 1.25, 1.0, 1.0, 1.0]))
    # The elbow at the foot, crimped, and the length that carries the water out.
    a = np.linspace(0, 1, 9) * np.pi * 0.42
    bend = np.stack([0 * a, 0.205 - 0.070 * np.sin(a), z + 0.070 * (1 - np.cos(a))], 1)
    e = unit(bend[-1] - bend[-2])
    path = np.vstack([[[0, 0.292, z]], bend, [bend[-1] + e * 0.03, bend[-1] + e * 0.31]])
    crimp = np.r_[1.05, 1.045, 0.955, 1.04, 0.955, 1.04, 0.955, 1.04, 0.955, 1.04, 1.0, 1.0]
    sweep(t, path, sec, "paint", (0, 1, 1), tone, "foot", scale=crimp, soil=(grime * np.array([0.97, 0.95, 0.915]), np.where(crimp < 1, 1.7, 1.25)))
    # Its mouth: the inside of its last few centimetres, dark, and nothing behind the rest of its skin.
    at = lambda q, k: np.array([q + np.array([1, 0, 0]) * p[0] * k + unit(np.cross([1.0, 0, 0], e)) * -p[1] * k for p in sec])
    lip, deep = at(path[-1], 0.965), at(path[-1] - e * 0.05, 0.93)
    m = len(sec)
    inward = unit(np.vstack([path[-1] - lip, path[-1] - e * 0.05 - deep]))
    t.add("paint", np.vstack([lip, deep]), inward, np.vstack([lip, deep])[:, :2] / S["paint"],
          [q for j in range(m) for q in ((j, (j + 1) % m, m + j), ((j + 1) % m, m + (j + 1) % m, m + j))], 0.12, "foot")
    rim = at(path[-1], 1.0)
    t.add("paint", np.vstack([rim, lip]), np.tile(e, (2 * m, 1)), np.vstack([rim, lip])[:, :2] / S["paint"],
          [q for j in range(m) for q in ((j, (j + 1) % m, m + j), ((j + 1) % m, m + (j + 1) % m, m + j))], tone * 0.8, "foot")
    t.end(deep, e, "iron", tint=0.10, group="foot")
    # What holds it: a band a thumb and a half wide, folded out flat onto the wall and screwed there. And under it
    # the end of the upper length, slipped into the lower one, whose mouth stands out round it with a line of shade.
    b = 0.019
    box(t, (-0.0455, -b, z - 0.034), (0.0455, b, z + 0.0345), "paint", tone * 0.93, 0.003, "strap")
    for s in (-1, 1):
        box(t, (min(s * 0.041, s * 0.086), -b, -0.002), (max(s * 0.041, s * 0.086), b, 0.0050), "paint", tone * 0.93, 0.0012, "strap")
        head(t, (s * 0.070, 0.0, 0.0050), (0, 0, 1), "paint", 0.0062, 0.0030, tone * 0.86, 8, "strap")
    head(t, (0.0, 0.0, z + 0.0345), (0, 0, 1), "paint", 0.0050, 0.0024, tone * 0.86, 8, "strap")
    sweep(t, [(0, -0.142, z), (0, -0.139, z), (0, -0.074, z), (0, -0.071, z)], sec, "paint", (0, 0, 1), tone * 0.97, "strap", scale=np.r_[1.005, 1.075, 1.075, 1.045], soil=(grime, [1.2, 1.0, 1.0, 1.6]))
    sweep(t, [(0, -0.0712, z), (0, -0.0640, z)], sec, "paint", (0, 0, 1), tone * 0.62, "strap", scale=np.r_[1.045, 1.004])
    for s in (-1, 1):
        head(t, (s * 0.0135, -0.106, z + 0.0312), (0, 0, 1), "paint", 0.0044, 0.0020, tone * 0.84, 8, "strap")
    # Its head: up from the pipe, out under the eave, and up into the trough.
    zo = 0.45
    q = [(0, -0.03, z), (0, 0.02, z), (0, 0.045, z + 0.008), (0, 0.066, z + 0.030), (0, 0.255, zo - 0.030), (0, 0.276, zo - 0.008), (0, 0.300, zo), (0, 0.42, zo)]
    sweep(t, q, sec * 1.02, "paint", (0, 0, 1), tone, "head", scale=np.r_[1.04, 1.0, 1.04, 0.985, 1.0, 1.04, 0.985, 1.0], soil=(grime, [1.0, 1.0, 1.5, 1.5, 1.0, 1.5, 1.5, 1.0]))
    # The splash block: a trough of concrete, open at the far end.
    n = 11
    zz = np.linspace(0.10, 0.70, n)
    f = (zz - zz[0]) / (zz[-1] - zz[0])
    half = 0.105 + 0.045 * f
    prof = lambda h, lift: np.array([(-h - 0.022, 0.0), (-h - 0.018, 0.074 * lift), (-h - 0.004, 0.082 * lift), (-h + 0.010, 0.076 * lift), (-h + 0.030, 0.034), (0.0, 0.030), (h - 0.030, 0.034), (h - 0.010, 0.076 * lift), (h + 0.004, 0.082 * lift), (h + 0.018, 0.074 * lift), (h + 0.022, 0.0)])
    P = np.array([[(x, y + 0.004 * (1 - g) + 0.0, w) for x, y in prof(h, 1 - 0.28 * g)] for h, w, g in zip(half, zz, f)])
    m = P.shape[1]
    N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
    N *= np.where(N[..., 1:2] < -0.2, -1, 1)
    tri = [q for i in range(n - 1) for j in range(m - 1) for q in ((i * m + j, i * m + j + 1, i * m + m + j), (i * m + j + 1, i * m + m + j + 1, i * m + m + j))]
    # (Its sheet goes round it, up one side and down the other: laid from above it ran down the sides in streaks.)
    over = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
    t.add("concrete", P.reshape(-1, 3), N.reshape(-1, 3), np.stack([over, P[..., 2]], -1).reshape(-1, 2) / S["concrete"], tri, 1.0, "foot")
    for i, s in ((0, -1), (n - 1, 1)):
        q = P[i]
        low = q * [1, 0, 1]
        t.add("concrete", np.vstack([q, low]), np.tile([0, 0, float(s)], (2 * m, 1)), np.vstack([q, low])[:, :2] / S["concrete"], [x for j in range(m - 1) for x in ((j, j + 1, m + j), (j + 1, m + j + 1, m + j))], 0.95, "foot")
    return t


def spigot():
    """An outdoor tap for a hose: brass, a red wheel to turn it, half a metre up the wall."""
    t = Thing(101)
    t.put(None, (0, 0.5, 0.0))
    tap(t, True, 1.12)
    t.put()
    return t
