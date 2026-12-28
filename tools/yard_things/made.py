"""made.py: what somebody built: the compost bin, the rain barrel, the fire ring, the bench, and what is
on a house's wall: its door, its downspout and its tap."""
from __future__ import annotations

import numpy as np

from fields import field
from looks import size_m
from mesh import Thing, frame, turn, unit

S = {k: size_m(k) for k in ("cedar", "oak", "slat", "deal", "bark", "twig", "cane", "zinc", "rust", "iron", "concrete", "compost", "ash", "char", "brass", "paint")}
TAU = 2 * np.pi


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
    brown = np.array([[0.62, 0.42, 0.22], [0.72, 0.52, 0.26], [0.50, 0.33, 0.20], [0.80, 0.64, 0.34], [0.42, 0.50, 0.24], [0.55, 0.60, 0.30], [0.66, 0.50, 0.33]])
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
    return t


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
        P = np.array([[r * np.cos(x), y, r * np.sin(x)] for r, y in ((re - 0.005, y0 + H), (ri, y0 + H - 0.002), (ri - 0.002, y0 + H - 0.042)) for x in q])
        top, inn = np.array([0, 1.0, 0]), np.array([-np.cos(q.mean()), 0, -np.sin(q.mean())])
        e = rng.uniform(0.1, 0.35, 2)
        t.add("cut", P[:4], np.tile(top, (4, 1)), e + (P[:4][:, [0, 2]] - P[0][[0, 2]]) * 1.6, [[0, 1, 2], [1, 3, 2]], tone * 0.9)
        t.add("oak", P[2:], np.tile(inn, (4, 1)), np.array([[0, 0], [0, 0.06], [0.04, 0], [0.04, 0.06]]) + rng.uniform(0, 1, 2), [[0, 1, 2], [1, 3, 2]], tone * 0.85)
    # The lid, and the mouth in it.
    yl = y0 + H - 0.040
    q = np.linspace(0, TAU, 49)[:-1]
    c = np.stack([np.cos(q), np.sin(q)], 1) * (re - 0.027)
    t.plate(c, lambda p, d: (np.stack([p[:, 0], np.full(len(p), yl - d), p[:, 1]], 1), np.tile([0, 1.0, 0], (len(p), 1))), 0.01, "oak", lambda p: np.stack([0.37 + p[:, 0] / S["oak"], 0.52 + p[:, 1] / S["oak"]], 1), 0.95)
    mx, mz, mr = -0.05, 0.03, 0.088
    t.put(None, (mx, yl, mz))
    t.turned([(mr + 0.014, 0.0), (mr + 0.014, 0.010), (mr + 0.010, 0.014), (mr, 0.014), (mr - 0.003, 0.004)], "zinc", 36, S["zinc"], tint=0.92)
    t.put()
    q = np.linspace(0, TAU, 33)[:-1]
    t.end(np.stack([mx + mr * np.cos(q), np.full(32, yl + 0.002), mz + mr * np.sin(q)], 1), (0, 1, 0), "iron", tint=0.30)
    for k in np.linspace(-1, 1, 23)[1:-1]:
        h = mr * np.sqrt(1 - k * k)
        for a, b in (((mx + k * mr, yl + 0.0085, mz - h), (mx + k * mr, yl + 0.0085, mz + h)), ((mx - h, yl + 0.0092, mz + k * mr), (mx + h, yl + 0.0092, mz + k * mr))):
            t.pole([a, b], 0.0007, "zinc", 3, S["zinc"], 0.1, caps=(False, False), tint=0.85)
    # Six hoops of steel, each lapped and riveted.
    for y, h in ((0.022, 0.044), (0.150, 0.038), (0.285, 0.036), (H - 0.285, 0.036), (H - 0.150, 0.038), (H - 0.022, 0.044)):
        lo, hi = max(0.0, y - h / 2), min(H, y + h / 2)
        a, b = float(rr(lo)) + 0.0026, float(rr(hi)) + 0.0026
        t.put(None, (0, y0, 0))
        tone = rng.uniform(0.62, 0.78)
        t.turned([(a - 0.0026, lo), (a, lo + 0.0004), ((a + b) / 2 + 0.0004, (lo + hi) / 2), (b, hi - 0.0004), (b - 0.0026, hi)], "zinc", 60, S["zinc"], tint=tone * np.array([1.0, 0.97, 0.93]))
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
    a = -0.5
    r = float(rr(H - 0.085))
    d = np.array([np.cos(a), 0, np.sin(a)])
    p = d * (r - 0.01) + [0, y0 + H - 0.085, 0]
    t.pole([p, p + d * 0.05], 0.0155, "brass", 14, S["brass"], 0.1, caps=(False, True), cap="iron", tint=0.9)
    t.pole([p + d * 0.008, p + d * 0.020], 0.0245, "brass", 6, S["brass"], 0.1, caps=(True, True), cap="brass", tint=0.95)
    return t


def tap(t, wheel=True, scale=1.0, group=None):
    """A brass tap on a wall, its middle at the origin and out along +z: a flange, a body, a spout bent down
    with a thread for a hose, and a wheel or a lever to turn it."""
    k = scale
    R, off = t.at
    brass = dict(look="brass", sheet=S["brass"], across=0.12)

    def go(path, r, sides=16, tint=1.0, caps=(False, False), look="brass", cap="brass"):
        t.pole(np.asarray(path, float) * k, np.asarray(r, float) * k, look, sides, S[look], 0.12, caps=caps, cap=cap, tint=tint, group=group, capsize=0.3)
    go([(0, 0, 0), (0, 0, 0.003), (0, 0, 0.007), (0, 0, 0.009)], [0.0290, 0.0290, 0.0265, 0.0150], 24, 0.95)
    go([(0, 0, 0.008), (0, 0, 0.030)], [0.0118, 0.0118])
    go([(0, 0, 0.028), (0, 0, 0.0285), (0, 0, 0.044), (0, 0, 0.0445)], [0.010, 0.0168, 0.0168, 0.010], 6, 1.02)      # the nut
    go([(0, 0, 0.043), (0, 0, 0.055), (0, 0.001, 0.066), (0, 0, 0.078), (0, -0.003, 0.088)], [0.0125, 0.0150, 0.0165, 0.0150, 0.0125])      # its body
    a = np.linspace(0, 1, 8) * np.pi * 0.44
    path = np.stack([0 * a, -0.003 - 0.034 * (1 - np.cos(a)), 0.086 + 0.034 * np.sin(a)], 1)
    go(np.vstack([path, [[0, path[-1][1] - 0.012, path[-1][2] + 0.002]]]), np.r_[np.linspace(0.0122, 0.0112, 8), 0.0112], 16)
    e = path[-1] + [0, -0.012, 0.002]
    y = np.linspace(0, 1, 15)
    go(np.stack([0 * y + e[0], e[1] - y * 0.017, 0 * y + e[2] + 0.0004], 1), 0.0128 + 0.0012 * np.sign(np.sin(y * np.pi * 7)) * (y > 0.02), 16, 1.05, (False, True), cap="iron")
    go([(0, 0.012, 0.066), (0, 0.022, 0.066), (0, 0.0225, 0.066), (0, 0.031, 0.066), (0, 0.0315, 0.066), (0, 0.041, 0.066)], [0.0105, 0.0105, 0.0128, 0.0128, 0.0048, 0.0048], 12)      # its neck
    if wheel:
        m = np.array([0, 0.043, 0.066])
        q = np.linspace(0, TAU, 25)
        wob = 0.0265 + 0.0022 * np.cos(q * 6)
        red = np.array([0.62, 0.10, 0.075])
        t.pole((m + np.stack([wob * np.cos(q), 0 * q, wob * np.sin(q)], 1)) * k, 0.0043 * k, "paint", 8, S["paint"], 0.1, caps=(False, False), tint=red, group=group)
        for v in np.arange(6) * TAU / 6:
            t.pole(np.array([m + [0, 0.001, 0], m + [0.025 * np.cos(v), 0, 0.025 * np.sin(v)]]) * k, 0.0030 * k, "paint", 6, S["paint"], 0.1, caps=(False, False), tint=red, group=group)
        go([m + [0, -0.004, 0], m + [0, 0.004, 0], m + [0, 0.0075, 0]], [0.0075, 0.0075, 0.0045], 10, 1.0, (False, True))
    else:
        q = np.linspace(0, 1, 6)
        t.bar(np.stack([0 * q, 0.043 + 0.006 * np.sin(q * np.pi), 0.066 + q * 0.055], 1) * k, np.interp(q, [0, 0.4, 1], [0.011, 0.009, 0.014]) * k, 0.0045 * k, "brass", up=(1, 0, 0), soft=0.0015, sheet=S["brass"], group=group)
        go([(0, 0.038, 0.066), (0, 0.048, 0.066)], [0.0085, 0.0070], 6, 1.0, (False, True))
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
    t.turned(np.vstack([[(R, 0.0), (R, 0.10), (R, 0.22), (R, H - 0.036)]]), "rust", 72, S["rust"], tint=1.0)
    t.turned(np.vstack([[(R - th, H - 0.016)], roll]), "rust", 72, S["rust"], tint=np.array([1.06, 1.0, 0.94]), sharp=1.2, flip=True)
    t.turned([(R - th, H - 0.016), (R - th, 0.24), (R - th, 0.12), (R - th, 0.0)], "rust", 72, S["rust"], tint=np.array([0.36, 0.38, 0.42]), flip=False)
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
    seat = curve([(0.268, 0.418), (0.215, 0.4335), (0.10, 0.4235), (-0.03, 0.4115), (-0.145, 0.412)], 40)        # (z, y): under the slats
    back = curve([(-0.183, 0.445), (-0.205, 0.55), (-0.236, 0.70), (-0.268, 0.832)], 30)

    def frame_(x, arm, group):
        def bar(p, thick, wide=w, up=(1, 0, 0), n=26, **k):
            q = curve(p, n) if len(p) > 2 else np.asarray(p, float)
            t.bar(np.stack([np.full(len(q), x), q[:, 1], q[:, 0]], 1), wide, thick, "iron", up=up, soft=0.004, sheet=S["iron"], group=group, **k)
        # The front leg, down from the seat to a foot turned out; the back one, up into the back.
        bar([(0.244, 0.408), (0.247, 0.33), (0.205, 0.20), (0.212, 0.09), (0.262, 0.012)], np.interp(np.linspace(0, 1, 26), [0, 0.3, 0.8, 1], [0.030, 0.026, 0.021, 0.018]))
        bar([(-0.283, 0.012), (-0.232, 0.10), (-0.198, 0.22), (-0.166, 0.36), (-0.176, 0.455), (-0.200, 0.565), (-0.231, 0.710), (-0.262, 0.838)], np.interp(np.linspace(0, 1, 40), [0, 0.3, 0.5, 1], [0.018, 0.023, 0.028, 0.016]), n=40)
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
            bar([(-0.226, 0.655), (-0.12, 0.668), (0.02, 0.668), (0.14, 0.660), (0.218, 0.632), (0.252, 0.582), (0.236, 0.536), (0.204, 0.540), (0.204, 0.566)], np.r_[np.full(24, 0.017), np.linspace(0.017, 0.010, 12)], n=36)
            bar([(0.244, 0.410), (0.262, 0.470), (0.236, 0.530), (0.222, 0.585), (0.232, 0.612)], 0.017, w * 0.85, n=18)
    for x, arm, g in ((-L / 2 + 0.1, True, "left"), (L / 2 - 0.1, True, "right"), (0.0, False, "third")):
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
        t.board((-L / 2, c[1] + rng.normal(0, 0.0008), c[0]), (L / 2, c[1] + rng.normal(0, 0.0008), c[0]), wide, thick, "slat", up=(0, n[1], n[0]), soft=0.0065, strips=12, ends="cut", tint=rng.uniform(0.94, 1.05), group="slats", lane=0.03, endtint=np.array([0.85, 0.62, 0.46]), seg=0.30)
        for g, x in (("left", -L / 2 + 0.1), ("right", L / 2 - 0.1), ("third", 0.0)):
            q = p + n * (thick - 0.0004)
            head(t, (x, q[1], q[0]), (0, n[1], n[0]), "zinc", 0.0085, 0.0034, 0.72, 10, g)
    _, _, far = along(seat, 0)
    wide, gap = 0.0775, 0.0125
    for k in range(5):
        p, d, _ = along(seat, 0.014 + wide / 2 + k * (wide + gap))
        slat(p, d, wide, 0.030, np.array([0, 1.0]))
    for k in range(3):
        p, d, _ = along(back, 0.105 + k * 0.1055)
        slat(p, d, 0.093, 0.027, np.array([1.0, 0.2]))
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
    piece(x0 + 0.03, x1 - 0.03, y0 + 0.022, y0 + 0.185, zp + 0.0018, zp - 0.002, 0.95, "zinc", 0.0008)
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


def section(w, d, ribs=3, deep=0.0035):
    """Round a rainwater pipe: a box with its corners rounded and its faces pressed into ribs."""
    c, out = 0.010, []
    for (ax, ay), (bx, by), n in (((-w / 2 + c, d / 2), (w / 2 - c, d / 2), (0, 1)), ((w / 2, d / 2 - c), (w / 2, -d / 2 + c), (1, 0)), ((w / 2 - c, -d / 2), (-w / 2 + c, -d / 2), (0, -1)), ((-w / 2, -d / 2 + c), (-w / 2, d / 2 - c), (-1, 0))):
        far = np.hypot(bx - ax, by - ay)
        k = max(2, int(round(far / 0.0052)))
        for i in range(k + 1):
            f = i / k
            r = ribs if far > 0.045 else ribs - 1
            press = deep * (0.5 - 0.5 * np.cos(TAU * r * f)) ** 1.6
            out.append((ax + (bx - ax) * f - n[0] * press, ay + (by - ay) * f - n[1] * press))
        q = np.pi / 4
        mx, my = {(0, 1): (w / 2 - c, d / 2 - c), (1, 0): (w / 2 - c, -d / 2 + c), (0, -1): (-w / 2 + c, -d / 2 + c), (-1, 0): (-w / 2 + c, d / 2 - c)}[n]
        a0 = np.arctan2(n[1], n[0])
        out.append((mx + c * np.cos(a0 - q), my + c * np.sin(a0 - q)))
    return np.array(out)


def sweep(t, path, sec, look, up, tint=1.0, group=None, sheet=None, scale=None):
    """`sec` (across, out) carried along `path`; mitred where it bends."""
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
    t.add(look, np.vstack(pos), np.vstack(nor), np.vstack(uv), tri, tint, group)


def downspout():
    """Rain off the roof and away from the wall: a ribbed pipe held by straps, bent out to the eavestrough at
    its head and out onto a splash block at its foot. `pipe` is a metre, to be as long as the wall asks;
    `strap` goes where one is wanted; `head` reaches 0.45 m out and 0.42 up."""
    t = Thing(97)
    tone = np.array([0.80, 0.79, 0.755])
    sec = section(0.080, 0.058)
    z = 0.040
    sweep(t, [(0, 0.27, z), (0, 0.77, z), (0, 1.27, z)], sec, "paint", (0, 0, 1), tone, "pipe")
    # The elbow at the foot, crimped, and the length that carries the water out.
    a = np.linspace(0, 1, 9) * np.pi * 0.42
    bend = np.stack([0 * a, 0.205 - 0.070 * np.sin(a), z + 0.070 * (1 - np.cos(a))], 1)
    e = unit(bend[-1] - bend[-2])
    path = np.vstack([[[0, 0.292, z]], bend, [bend[-1] + e * 0.03, bend[-1] + e * 0.31]])
    crimp = np.r_[1.05, 1.04, 0.975, 1.03, 0.975, 1.03, 0.975, 1.03, 0.975, 1.03, 1.0, 1.0]
    sweep(t, path, sec, "paint", (0, 1, 1), tone, "foot", scale=crimp)
    sweep(t, path[-2:], sec * 0.93, "paint", (0, 1, 1), 0.10, "foot")
    end = path[-1]
    ring = np.array([end + np.array([1, 0, 0]) * p[0] * 0.95 + unit(np.cross([1.0, 0, 0], e)) * -p[1] * 0.95 - e * 0.012 for p in sec])
    t.end(ring, e, "iron", tint=0.12, group="foot")
    for y in (0.0, ):
        box(t, (-0.052, y - 0.0125, z - 0.031), (0.052, y + 0.0125, z + 0.0330), "paint", tone * 0.97, 0.002, "strap")
        for s in (-1, 1):
            box(t, (min(s * 0.044, s * 0.078), y - 0.0125, -0.002), (max(s * 0.044, s * 0.078), y + 0.0125, 0.0045), "paint", tone * 0.97, 0.001, "strap")
            head(t, (s * 0.066, y, 0.0045), (0, 0, 1), "zinc", 0.0048, 0.0026, 0.8, 6, "strap")
    # Its head: up from the pipe, out under the eave, and up into the trough.
    zo = 0.45
    q = [(0, -0.03, z), (0, 0.02, z), (0, 0.045, z + 0.008), (0, 0.066, z + 0.030), (0, 0.255, zo - 0.030), (0, 0.276, zo - 0.008), (0, 0.300, zo), (0, 0.42, zo)]
    sweep(t, q, sec * 1.02, "paint", (0, 0, 1), tone, "head", scale=np.r_[1.04, 1.0, 1.03, 1.0, 1.0, 1.03, 1.0, 1.0])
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
    t.add("concrete", P.reshape(-1, 3), N.reshape(-1, 3), np.stack([P[..., 0], P[..., 2] + P[..., 1]], -1).reshape(-1, 2) / S["concrete"], tri, 1.0, "foot")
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
