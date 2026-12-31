"""deadwood.py: what is left of trees: the bee log, the snag and the brush pile."""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from scipy import ndimage

import wood
from fields import blur
from looks import size_m
from mesh import Thing, unit

S = {k: size_m(k) for k in ("bare", "bark", "twig", "cut", "concrete")}
TAU = 2 * np.pi


class Waves:
    """A slow, uneven surface round a stem: a few waves of its own, all of them whole round it."""

    def __init__(self, rng, size, round_=(1, 5), along=(0.6, 5.0), n=14):
        self.k = rng.integers(round_[0], round_[1] + 1, n)
        self.f = rng.uniform(*along, n) * rng.choice([-1, 1], n)
        self.p = rng.uniform(0, TAU, n)
        self.a = rng.normal(0, 1, n) * size / np.sqrt(n / 2)

    def __call__(self, u, v):
        u, v = np.asarray(u, float), np.asarray(v, float)
        return sum(a * np.cos(k * v + f * u * TAU + p) for a, k, f, p in zip(self.a, self.k, self.f, self.p))


def _uv(look, reps, twist=0.0, u0=0.0, v0=0.0):
    """A sheet along a stem (metres) and `reps` times round it, its grain winding by `twist` turns a metre."""
    return lambda u, v: np.stack([u0 + u / S[look], v0 + (v / TAU + twist * u) * reps], 1)


@lru_cache(None)
def _plates():
    """The bark sheet's own relief, metres about its middle, softened to what a mesh can follow."""
    rel = blur(wood.bark()[1], 7)
    return (rel - rel.mean()) / 1000


def plates(uv):
    """How far old bark stands out at a place on its sheet: so the plates that are painted there are thick, and the
    furrows between them are deep, in what the thing is made of too."""
    rel = _plates()
    px = len(rel)
    return ndimage.map_coordinates(rel, [((1 - uv[:, 1]) % 1) * px, (uv[:, 0] % 1) * px], order=1, mode="grid-wrap")


# ── the bee log ───────────────────────────────────────────────────────────────

def bee_log():
    """A log for the bees that nest in wood: laid up off the wet ground on two short lengths of branch, its
    sunny side drilled with holes of many sizes. 1.2 m long, 0.4 across its feet, 0.45 to its top."""
    t = Thing(11)
    rng = t.rng
    L, R, cy = 1.14, 0.158, 0.262
    big, fine = Waves(rng, 0.0062, (1, 3), (0.2, 1.4)), Waves(rng, 0.0022, (4, 9), (1.0, 5.0))
    burl = lambda u, v, u0, v0, h, w: h * np.exp(-((u - u0) ** 2 + (R * np.angle(np.exp(1j * (v - v0)))) ** 2) / (2 * w * w))

    def rad(u, v):
        return R * (1.03 - 0.07 * (u / L)) + big(u, v) + fine(u, v) + burl(u, v, -0.22, 2.2, 0.030, 0.045) + burl(u, v, 0.31, -2.6, 0.022, 0.05)

    def at(u, v, up=0.0):                    # v: 0 faces the front (+z), a quarter turn is the top
        r = rad(u, v) + up
        bend = 0.010 * np.cos(u / L * np.pi * 0.9)      # a little up in the middle, as a trunk seldom is straight
        return np.stack([u, cy + bend + r * np.sin(v), r * np.cos(v)], 1)

    nv, nu = 32, 30
    vs = np.linspace(-np.pi, np.pi, nv + 1)
    us = np.linspace(-L / 2, L / 2, nu + 1)
    uv = _uv("bare", 1, 0.10)
    # Where the bark still holds: along its back and over its top, coming away toward the front.
    rag, tear = Waves(rng, 0.34, (1, 4), (0.4, 2.2)), Waves(rng, 0.16, (3, 9), (2.0, 9.0), 20)
    # (Not under it: its lower edge, seen from in front, was scraps hanging in the air.)
    has_bark = lambda u, v: np.abs(np.angle(np.exp(1j * (v - 2.40)))) * -1 + 1.20 + rag(u, v) + tear(u, v)
    front = lambda v: (v > -0.72) & (v < 1.0)
    # The drilled side, laid out in small panels, each with a hole or none.
    P0 = lambda u, v: at(np.asarray(u, float), np.asarray(v, float))
    G = P0(*[q.ravel() for q in np.meshgrid(us, vs, indexing="ij")]).reshape(nu + 1, nv + 1, 3)
    N = unit(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)))
    N[:, 0] = N[:, -1] = unit(N[:, 0] + N[:, -1])
    arc = lambda v: v * R
    seal = lambda: (("concrete", (0.98, 0.76, 0.55)) if rng.random() < 0.75 else ("concrete", (0.60, 0.66, 0.38))) if rng.random() < 0.16 else None
    plain, wood = [], 0.98
    for i in range(nu):
        for j in range(nv):
            vm, um = (vs[j] + vs[j + 1]) / 2, (us[i] + us[i + 1]) / 2
            if front(vm) and abs(um) < L / 2 - 0.05 and rng.random() < 0.52 and has_bark(np.array([um]), np.array([vm]))[0] < -0.10:
                hr = float(rng.choice([0.0016, 0.0022, 0.0028, 0.0034, 0.0042, 0.0050], p=[.12, .18, .22, .22, .16, .10]))
                a, b = us[i + 1] - us[i], arc(vs[j + 1] - vs[j])
                hu, hv = um + rng.uniform(-1, 1) * (a / 2 - hr - 0.005), arc(vm) + rng.uniform(-1, 1) * (b / 2 - hr - 0.005)
                corners = [[us[i], arc(vs[j])], [us[i + 1], arc(vs[j])], [us[i + 1], arc(vs[j + 1])], [us[i], arc(vs[j + 1])]]

                def place(q, d, i=i, j=j):
                    f, g = (q[:, 0] - us[i]) / (us[i + 1] - us[i]), (q[:, 1] / R - vs[j]) / (vs[j + 1] - vs[j])
                    w = np.stack([(1 - f) * (1 - g), f * (1 - g), f * g, (1 - f) * g], 1)
                    c, n = np.stack([G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]), np.stack([N[i, j], N[i + 1, j], N[i + 1, j + 1], N[i, j + 1]])
                    nn = unit(w @ n)
                    return w @ c - nn * d, nn
                t.drilled(corners, [(hu, hv, hr)], place, "bare", 0.03, uv=lambda q: uv(q[:, 0], q[:, 1] / R), tint=wood, sides=9, plug=lambda _: seal())
            else:
                plain.append((i, j))
    flat = lambda a: a.reshape(-1, a.shape[-1])
    U, V = np.meshgrid(us, vs, indexing="ij")
    k = nv + 1
    t.add("bare", flat(G), flat(N), uv(U.ravel(), V.ravel()), [x for i, j in plain for x in ((i * k + j, i * k + j + 1, i * k + k + j + 1), (i * k + j, i * k + k + j + 1, i * k + k + j))], wood)
    for e, s, k in ((0, -1, 0), (-1, 1, 1)):
        rim, x0 = G[e][:-1][:, [2, 1]], G[e][0, 0]                      # (z, y)
        c = rim.mean(0)
        reach = np.linalg.norm(rim - c, axis=1).max()
        put_ = []
        for _ in range(400):
            hr = float(rng.choice([0.0022, 0.0030, 0.0040, 0.0050]))
            a, d = rng.uniform(0, TAU), reach * 0.80 * np.sqrt(rng.random())
            q = c + [d * np.cos(a), d * np.sin(a)]
            if all((q[0] - o[0]) ** 2 + (q[1] - o[1]) ** 2 > (hr + o[2] + 0.017) ** 2 for o in put_):
                put_.append((q[0], q[1], hr))
            if len(put_) >= 17:
                break
        mid, turn_ = np.array([0.25 + 0.5 * (k % 2), 0.25 + 0.5 * (k // 2)]), rng.uniform(0, TAU)
        spin = np.array([[np.cos(turn_), np.sin(turn_)], [-np.sin(turn_), np.cos(turn_)]])
        t.drilled(rim, put_, lambda q, d, x0=x0, s=s: (np.stack([np.full(len(q), x0) - s * d, q[:, 1], q[:, 0]], 1), np.tile([float(s), 0, 0], (len(q), 1))), "cut", 0.03,
                  uv=lambda q, mid=mid, c=c, reach=reach, spin=spin: mid + (np.asarray(q) - c) @ spin * (0.235 / reach), tint=1.30, sides=9, plug=lambda _: seal())
    # The bark, a finger thick, ragged where it has come away.
    sheet = _uv("bark", 2, 0.0, 0.3, 0.1)
    stands = lambda u, v: plates(sheet(u, v))
    thick = lambda u, v: 0.0185 + 1.35 * stands(u, v)
    us2, vs2 = np.linspace(-L / 2 + 0.004, L / 2 - 0.004, 122), np.linspace(-np.pi, np.pi, 113)
    ends = Waves(rng, 0.016, (2, 9), (0.0, 0.1), 10)
    # (It comes away along its furrows, a plate at a time.)
    keep = lambda u, v: np.minimum(has_bark(u, v) + 46 * stands(u, v), (L / 2 - 0.012 - np.abs(u) + ends(u * 0, v)) * 30)
    t.skin(lambda u, v: at(u, v, thick(u, v)), us2, vs2, "bark", sheet, keep, lambda u, v: at(u, v, -0.002), tint=lambda u, v: (1.0 + 22 * np.clip(stands(u, v), -0.012, 0.006))[:, None] * np.array([1.0, 0.98, 0.95]), rim=0.42)
    # What it lies on: two lengths of branch, a notch cut in each.
    for x in (-0.36, 0.34):
        z = np.linspace(-0.195, 0.195, 7)
        w = rng.uniform(-0.006, 0.006, 7)
        t.pole(np.stack([x + rng.uniform(-0.02, 0.02) + w, 0.050 + w * 0.5, z], 1), np.linspace(0.052, 0.047, 7), "bark", 14, S["bark"], S["bark"] / 2, rough=0.05, seam="fit", tint=0.92, capsize=0.12)
    return t


# ── the snag ──────────────────────────────────────────────────────────────────

def snag():
    """A dead tree left standing, broken off at three and a half metres: silver and split, hollow at the
    top, its bark gone but for what still holds round its foot, and holes in it that somebody has used."""
    t = Thing(23)
    rng = t.rng
    H = 3.235                                      # its tallest splinter is at the three and a half metres the catalogue says
    big, mid_, fine = Waves(rng, 0.012, (1, 3), (0.1, 0.8)), Waves(rng, 0.0055, (3, 7), (0.2, 1.2), 18), Waves(rng, 0.0024, (9, 19), (0.3, 2.0), 26)
    wind = 0.16                                    # turns the grain makes in a metre
    limbs = [(1.02, 0.5, 0.036, 0.07, 0.35), (1.55, 2.55, 0.050, 0.21, 0.42), (1.93, 4.4, 0.042, 0.30, 0.30), (2.28, 1.35, 0.036, 0.10, 0.50), (2.55, 3.4, 0.030, 0.13, 0.45), (1.30, 5.35, 0.032, 0.04, 0.2)]
    holes = [(2.02, 0.12, 0.030, 0.036), (2.42, -0.42, 0.020, 0.023), (1.72, 0.62, 0.013, 0.016), (2.62, 0.35, 0.012, 0.013), (1.36, -0.25, 0.010, 0.012)]
    roots = rng.uniform(0, TAU, 5) + np.arange(5) * TAU / 5 * 0.0 + np.arange(5) * TAU / 5

    turn_ = lambda v, v0: np.angle(np.exp(1j * (v - v0)))
    axis = lambda y: (0.055 * np.sin(y * 0.9 + 0.3) - 0.055 * np.sin(0.3) + 0.012 * y, 0.040 * np.sin(y * 1.2 + 2.0) - 0.040 * np.sin(2.0))

    def rad(y, v):
        w = v + wind * TAU * y
        r = 0.182 - 0.020 * y + big(y, v) + mid_(y, w) + fine(y, w)
        r = r + 0.085 * np.exp(-y / 0.11) + sum(0.16 * np.exp(-y / 0.13) * np.exp(-(turn_(v, q) / 0.30) ** 2) for q in roots)
        for y0, v0, r0, *_ in limbs:
            r = r + 0.85 * r0 * np.exp(-(((y - y0) / 1.25) ** 2 + (0.13 * turn_(v, v0)) ** 2) / (2 * (r0 * 1.05) ** 2))
        # A long check, open a finger wide.
        for v0, a, b, d in ((0.95, 0.55, 2.3, 0.016), (3.9, 0.9, 3.0, 0.014), (5.3, 1.5, 3.2, 0.012)):
            s = np.clip((y - a) / 0.35, 0, 1) * np.clip((b - y) / 0.35, 0, 1)
            r = r - d * s * np.exp(-((turn_(w, v0 + 0.10 * np.sin(5 * y)) * 0.13) / 0.0075) ** 2)
        return r

    # How high the wood still stands, round the break: splinters, highest at the back.
    th = np.linspace(-np.pi, np.pi, 257)
    spikes = np.zeros_like(th)
    back = np.clip(0.5 + 1.25 * np.cos(turn_(th, 2.4)) + 0.28 * np.sin(3 * th + 1.0), 0, 1)
    spikes = 0.15 * back * back * (3 - 2 * back)     # the half of it that held on longest
    for _ in range(9):                               # slabs, each torn off across at its own height
        c, w, h = rng.uniform(-np.pi, np.pi), rng.uniform(0.22, 0.55), rng.uniform(0.02, 0.10)
        side = turn_(th, c) / w
        spikes = spikes + h * np.clip((1 - np.abs(side)) * 5, 0, 1) * (1 + 0.45 * side) * (0.4 + 0.6 * back)
    for _ in range(46):                              # and splinters all along it, a finger wide, no two as long
        c, w, h = rng.uniform(-np.pi, np.pi), rng.uniform(0.05, 0.11), 0.012 + 0.075 * rng.random() ** 2.2
        side = np.abs(turn_(th, c)) / w
        spikes = spikes + h * np.clip((1 - side) * 2.2, 0, 1)
    spikes *= 0.285 / spikes.max()                   # (as tall as it was: three and a half metres)
    spikes[-1] = spikes[0]
    rim_at = lambda v: H - 0.10 + 0.10 * np.cos(turn_(v, 2.4)) + np.interp(np.angle(np.exp(1j * np.asarray(v, float))), th, spikes)

    def at(y, v, up=0.0):
        ax, az = axis(y)
        r = rad(y, v) + up
        return np.stack([ax + r * np.sin(v), y, az + r * np.cos(v)], 1)

    vs = np.linspace(-np.pi, np.pi, 73)
    ys = np.r_[-0.03, np.array([0.0, 0.02, 0.045, 0.08, 0.12, 0.17, 0.23, 0.30, 0.38]), np.linspace(0.46, 2.80, 52)]
    uv = _uv("bare", 1, wind, 0.1, 0.35)

    def not_hole(y, v):
        d = np.full(len(y), 9.0)
        for y0, v0, a, b in holes:
            d = np.minimum(d, np.sqrt(((y - y0) / b) ** 2 + (0.150 * turn_(v, v0) / a) ** 2) - 1)
        return d

    # A finer grid near the holes, so that they are round.
    extra = np.unique(np.round(np.concatenate([np.linspace(y0 - 1.5 * b, y0 + 1.5 * b, 9) for y0, v0, a, b in holes]), 4))
    ys = np.unique(np.r_[ys, extra])
    side = np.unique(np.round(np.concatenate([np.linspace(v0 - 1.5 * a / 0.150, v0 + 1.5 * a / 0.150, 7) for y0, v0, a, b in holes]), 4))
    vs = np.unique(np.r_[vs, side])
    into = lambda y, v: at(y, v, -0.055)
    silver = lambda y, v: (np.clip(0.80 + 0.12 * np.clip(y / 0.5, 0, 1) + 0.09 * np.clip(mid_(y, v) / 0.0055, -1, 1), 0.6, 1.1)[:, None]) * np.array([1.0, 0.985, 0.96])
    t.skin(at, ys, vs, "bare", uv, not_hole, into, tint=silver, rim=0.45, flip=True)
    for y0, v0, a, b in holes:                      # the dark at the back of each hole
        q = np.linspace(0, TAU, 13)[:-1]
        rim = at(y0 + 1.3 * b * np.sin(q), v0 + 1.3 * a / 0.150 * np.cos(q), -0.050)
        t.end(rim, unit(at(np.array([y0]), np.array([v0]), 0.1)[0] - at(np.array([y0]), np.array([v0]))[0]), "bare", tint=0.10)
    # Above that the wood stops where it broke: up to the splinters, over them, and down inside.
    f = np.linspace(0, 1, 9)
    ff, vv = (q.ravel() for q in np.meshgrid(f, vs, indexing="ij"))
    lift = lambda f_, v: ys[-1] + (rim_at(v) - ys[-1]) * f_
    thin = lambda f_: -0.010 * f_ ** 2
    t.skin(lambda f_, v: at(lift(f_, v), v, thin(f_)), f, vs, "bare", lambda f_, v: uv(lift(f_, v), v), tint=lambda f_, v: silver(lift(f_, v), v) * (1 + 0.10 * f_[:, None] * np.array([1.0, 0.92, 0.80])), flip=True)

    rot = Waves(rng, 0.045, (2, 9), (0.0, 2.0), 22)

    def inner(f_, v):                               # from the rim (0) down the hollow to its floor (1)
        y1 = 2.48 + 0.10 * np.cos(v - 1.0) + rot(f_ * 0.3, v) * 0.9 * (f_ > 0.65)
        y = rim_at(v) * (1 - f_) + y1 * f_
        y = np.where(f_ < 0.02, rim_at(v), y)
        ax, az = axis(y)
        r = (rad(np.minimum(y, 3.2), v) - 0.010 - 0.022 * np.clip(f_ / 0.25, 0, 1)) * np.where(f_ > 0.72, 1 - (f_ - 0.72) / 0.28 * 0.93, 1) + 0.25 * rot(y * 0.7, v) * np.clip(f_ / 0.2, 0, 1) * (f_ < 0.75)
        return np.stack([ax + np.maximum(0.004, r) * np.sin(v), y, az + np.maximum(0.004, r) * np.cos(v)], 1)
    ins = np.r_[0, 0.05, 0.12, 0.2, 0.3, 0.42, 0.55, 0.65, 0.72, 0.78, 0.85, 0.92, 1.0]
    t.skin(inner, ins, vs, "bare", lambda f_, v: np.stack([(2.9 - 0.75 * f_) / S["bare"], v / TAU * 1.0], 1), tint=lambda f_, v: (1.0 - 0.28 * f_)[:, None] * np.array([1.02, 0.80, 0.58]))
    # The limbs, snapped short.
    for y0, v0, r0, far, up in limbs:
        out = np.array([np.sin(v0), up, np.cos(v0)])
        out = unit(out)
        base = at(np.array([y0]), np.array([v0]), -0.055)[0]
        n = max(4, int(far / 0.05) + 3)
        q = np.linspace(0, 1, n)
        crook = np.cumsum(rng.normal(0, 0.010, (n, 3)), 0) * q[:, None]
        path = base + np.outer(q * (far + 0.07), out) + crook + np.outer(q ** 2 * far * 0.18, [0, 1, 0])
        rr = r0 * (1.22 - 0.30 * q) * (1 + 0.10 * np.sin(q * 9 + y0))
        t.pole(path, rr, "bare", 14, S["bare"], S["bare"] / 2, caps=(False, False), rough=0.15, seam="fit", tint=silver(np.array([y0]), np.array([v0]))[0])
        _snapped(t, path[-1], unit(path[-1] - path[-2]), rr[-1], silver(np.array([y0]), np.array([v0]))[0])
    # The bark that still holds, thick and in tongues, highest on the north.
    tear, sheet = Waves(rng, 0.20, (2, 7), (0.6, 3.0), 24), _uv("bark", 2, 0.0, 0.2, 0.4)
    stands = lambda y, v: plates(sheet(y, v))
    top = lambda v: 0.56 + 0.42 * np.cos(turn_(v, 2.9)) + 0.20 * np.cos(3 * v + 1.0)
    patch = lambda y, v: np.maximum(top(v) - y, 0.24 - np.sqrt(((y - 1.62) / 2.0) ** 2 + (0.13 * turn_(v, 3.3) * 1.9) ** 2) * 1.5)
    keep = lambda y, v: patch(y, v) + tear(y, v) * 0.75 + 22 * stands(y, v)
    yb = np.r_[-0.03, 0.0, 0.02, 0.04, 0.06, 0.08, np.linspace(0.1, 2.2, 88)]
    vb = np.linspace(-np.pi, np.pi, 81)
    t.skin(lambda y, v: at(y, v, 0.0165 + 1.25 * stands(y, v) + 0.006 * np.exp(-np.maximum(keep(y, v), 0) / 0.05)), yb, vb, "bark", sheet, keep, lambda y, v: at(y, v, -0.002), tint=lambda y, v: (0.80 + 0.2 * np.clip(y / 0.4, 0, 1))[:, None] * np.ones(3), rim=0.5, flip=True)
    # Bark that has come down, lying about its foot.
    for _ in range(11):
        a, d = rng.uniform(0, TAU), rng.uniform(0.24, 0.47)
        _slab(t, (np.sin(a) * d, 0.0, np.cos(a) * d), rng.uniform(0.05, 0.17), rng.uniform(0.03, 0.07), rng.uniform(0, TAU))
    return t


def _snapped(t, at, way, r, tint):
    """The broken end of a limb: torn, a little hollow, one side longer, and splinters standing out of it."""
    rng = t.rng
    from mesh import frame
    rot, _ = frame((0, 0, 0), way)
    n = 18
    q = np.linspace(0, TAU, n + 1)[:-1]
    side = np.clip(np.cos(q - rng.uniform(0, TAU)), 0, 1)
    far = r * (0.10 + 0.55 * side + rng.uniform(0, 0.20, n))
    long_ = rng.permutation(n)[:7]
    far[long_] += r * rng.uniform(0.5, 1.9, 7) * (0.35 + 0.65 * side[long_])
    low = np.stack([0 * q, np.cos(q) * r, np.sin(q) * r], 1)
    high = np.stack([far, np.cos(q) * r * 0.80, np.sin(q) * r * 0.80], 1)
    mid = np.array([[r * 0.10, 0, 0]])
    P = np.vstack([low, high, high, mid]) @ rot.T + at
    out = np.stack([0 * q, np.cos(q), np.sin(q)], 1)
    nin = unit(np.stack([0 * q + 1.0, -np.cos(q), -np.sin(q)], 1))
    N = np.vstack([out, out, nin, [[1, 0, 0]]]) @ rot.T
    u = rng.uniform(0, 1)
    uv = np.concatenate([np.stack([np.full(n, u), q / TAU * 0.3], 1), np.stack([u + far / S["bare"], q / TAU * 0.3], 1), np.stack([u + far / S["bare"], q / TAU * 0.3], 1), [[u, 0.1]]])
    tri = [[i, (i + 1) % n, n + i] for i in range(n)] + [[(i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[2 * n + i, 2 * n + (i + 1) % n, 3 * n] for i in range(n)]
    c = np.vstack([np.tile(tint, (2 * n, 1)), np.tile(np.asarray(tint) * [1.12, 0.98, 0.78], (n + 1, 1))])
    t.add("bare", P, N, uv, tri, c)


def _slab(t, at, long, wide, way):
    """A piece of fallen bark, curled, lying on the ground."""
    rng = t.rng
    n = 7
    x, z = np.linspace(-1, 1, n), np.linspace(-1, 1, 5)
    X, Z = (q.ravel() for q in np.meshgrid(x, z, indexing="ij"))
    edge = 1 - 0.35 * np.abs(X) ** 3 + rng.uniform(-0.12, 0.12, len(X)) * (np.abs(Z) > 0.9)
    curl = rng.uniform(0.25, 0.55)
    px, pz = X * long / 2, Z * edge * wide / 2
    py = 0.010 + (1 - Z ** 2) * wide * curl * 0.5 + 0.006 * np.sin(X * 3 + long * 40)
    c, s = np.cos(way), np.sin(way)
    P = np.stack([px * c - pz * s, py, px * s + pz * c], 1) + at
    g = P.reshape(n, 5, 3)
    N = unit(np.cross(np.gradient(g, axis=1), np.gradient(g, axis=0))).reshape(-1, 3)
    N *= np.where(N[:, 1] < 0, -1, 1)[:, None]
    uv = rng.uniform(0, 1, 2) + np.stack([px, pz], 1) / S["bark"]
    tri = [q for i in range(n - 1) for j in range(4) for q in ((i * 5 + j, i * 5 + j + 1, i * 5 + 6 + j), (i * 5 + j, i * 5 + 6 + j, i * 5 + 5 + j))]
    t.add("bark", P, N, uv, tri, rng.uniform(0.75, 1.0))
    t.add("bark", P - N * 0.006, -N, uv, tri, 0.55)


# ── the brush pile ────────────────────────────────────────────────────────────

class Ground:
    """What a stick can lie on: how high the heap is over each hand's breadth of the ground."""

    def __init__(self, half=1.6, cell=0.02):
        self.half, self.cell = half, cell
        self.h = np.zeros((int(2 * half / cell),) * 2)

    def ij(self, x, z):
        n = len(self.h) - 1
        return np.clip(((np.asarray(x) + self.half) / self.cell).astype(int), 0, n), np.clip(((np.asarray(z) + self.half) / self.cell).astype(int), 0, n)

    def lay(self, x, z, r, sag=0.0):
        """Where a stick over the points (x, z) comes to lie: a straight line that rests on two places, one on
        either side of its middle; `sag`: how far it gives between them. Returns its heights."""
        top = np.zeros(len(x))
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            i, j = self.ij(x + dx * r * 0.7, z + dz * r * 0.7)
            top = np.maximum(top, self.h[i, j])
        s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]
        s = s - s[-1] / 2
        hull = []
        for k in range(len(s)):                      # the upper edge of what is under it
            while len(hull) > 1 and (top[hull[-1]] - top[hull[-2]]) * (s[k] - s[hull[-2]]) <= (top[k] - top[hull[-2]]) * (s[hull[-1]] - s[hull[-2]]):
                hull.pop()
            hull.append(k)
        for a, b in zip(hull, hull[1:]):
            if s[a] <= 0 <= s[b]:
                break
        slope = np.clip((top[b] - top[a]) / max(1e-6, s[b] - s[a]), -0.42, 0.42)
        y = slope * s + max(top[a] - slope * s[a], top[b] - slope * s[b])
        return np.maximum(y - sag * (s / s[-1]) ** 2, 0) + r, slope

    def put(self, x, y, z, r):
        k = max(1, int(np.ceil(r / self.cell)))
        for dx in range(-k, k + 1):
            for dz in range(-k, k + 1):
                d2 = (dx * self.cell) ** 2 + (dz * self.cell) ** 2
                over = np.sqrt(np.maximum(0, r * r - d2))
                i, j = self.ij(x + dx * self.cell, z + dz * self.cell)
                np.maximum.at(self.h, (i, j), np.where(d2 <= (r * 1.05) ** 2, y + over, 0))


def brush_pile():
    """Prunings and a few logs left in a heap for whoever wants to live in it: logs crossed at the bottom,
    branches over them, twigs on top. Two and a half metres across and a metre high."""
    t = Thing(31)
    rng = t.rng
    G = Ground()
    # A heap settles: what would stand over a metre is pressed down to it.
    settle = lambda y: np.where(y > 0.74, 0.74 + 0.35 * (1 - np.exp(-(y - 0.74) / 0.35)), y)

    def stick(x0, z0, way, long, r0, r1, look, sides, crook=0.05, sag=0.0, steps=None, tint=1.0, caps=(True, True), twigs=0):
        n = steps or max(5, int(long / 0.11))
        q = np.linspace(-0.5, 0.5, n)
        c, s = np.cos(way), np.sin(way)
        bend = Waves(rng, crook * long, (0, 0), (0.3, 1.3), 5)
        off = bend(q, 0 * q) - bend(np.array([0.0]), np.array([0.0]))
        off = off - q * (off[-1] - off[0])
        x, z = x0 + q * long * c - off * s, z0 + q * long * s + off * c
        r = np.interp(q, [-0.5, 0.5], [r0, r1])
        y, slope = G.lay(x, z, float(r.mean()), sag)
        up = Waves(rng, crook * long * 0.45, (0, 0), (0.4, 1.5), 5)
        y = np.maximum(y + np.abs(up(q, 0 * q)) * (0.3 + np.abs(q)), r)
        y = settle(y)
        path = np.stack([x, y, z], 1)
        fine = 0.62 if look == "bark" else 1.0       # a branch's bark is finer than a trunk's
        t.pole(path, r, look, sides, S[look] * fine, S[look] * fine if r0 > 0.02 else 0.128, caps=caps, rough=0.07 if sides > 6 else 0.0, seam="fit" if look == "bark" else "mirror", tint=tint, capsize=0.10 if r0 > 0.03 else 0.05)
        G.put(x, y, z, float(r.mean()))
        for _ in range(twigs):
            k = rng.uniform(0.25, 0.97)
            i = min(n - 2, int(k * (n - 1)))
            p = path[i] + (path[i + 1] - path[i]) * (k * (n - 1) - i)
            d = unit(path[i + 1] - path[i])
            side = unit(np.cross(d, rng.normal(0, 1, 3)))
            side[1] = abs(side[1]) * 0.8 if p[1] < 0.35 else side[1] * 0.7
            far = rng.uniform(0.14, 0.5) * (1.1 - 0.5 * k) * min(1, long)
            m = 5
            f = np.linspace(0, 1, m)
            way3 = unit(d * rng.uniform(0.5, 1.3) + side)
            way3[1] *= np.clip(1.15 - p[1] / 0.85, -0.2, 0.8)
            pp = p + np.outer(f * far, way3) + np.outer(f ** 2 * far * 0.25, rng.normal(0, 0.6, 3)) + np.cumsum(rng.normal(0, 0.006, (m, 3)), 0)
            pp[:, 1] = settle(np.maximum(pp[:, 1], 0.004))
            rr = np.interp(r0 + (r1 - r0) * k, [0, 0.03], [0.0026, 0.0090]) * (1 - 0.55 * f)
            t.pole(pp, rr, "twig", 5 if rr[0] > 0.005 else 4, S["twig"], 0.128, caps=(False, False), tint=tint, seam="mirror")
            if far > 0.24:
                for g in (0.45, 0.7):
                    a = pp[int(g * (m - 1))]
                    w2 = unit(way3 + rng.normal(0, 0.6, 3))
                    b = np.stack([a, a + w2 * far * 0.22, a + (w2 + [0, 0.1, 0]) * far * 0.42])
                    b[:, 1] = settle(np.maximum(b[:, 1], 0.004))
                    t.pole(b, rr[2] * np.array([0.80, 0.62, 0.42]), "twig", 3, S["twig"], 0.128, caps=(False, False), tint=tint)

    tone = lambda lo=0.8, hi=1.1: rng.uniform(lo, hi) * np.array([1.0, rng.uniform(0.96, 1.0), rng.uniform(0.90, 1.0)])
    # The logs: three one way, two or three across them.
    a0 = 0.35
    for d in (-0.52, 0.02, 0.50):
        stick(-np.sin(a0) * d, np.cos(a0) * d, a0 + rng.normal(0, 0.09), rng.uniform(1.35, 1.75), 0.088, 0.066, "bark", 16, 0.012, tint=tone(0.85, 1.05))
    for d in (-0.40, 0.32):
        w = a0 + np.pi / 2 + rng.normal(0, 0.16)
        stick(-np.sin(w) * d, np.cos(w) * d, w, rng.uniform(1.2, 1.55), 0.070, 0.052, "bark" if d < 0 else "bare", 14, 0.014, tint=tone(0.85, 1.05))
    # Branches as thick as a wrist, then as a thumb: dragged there and thrown down much the one way, some across.
    fell = lambda: a0 + 0.55 + (rng.normal(0, 0.36) if (k := rng.random()) < 0.60 else np.pi / 2 + rng.normal(0, 0.42) if k < 0.88 else rng.uniform(0, np.pi)) + np.pi * rng.integers(2)
    for i in range(15):
        r = rng.uniform(0.018, 0.036)
        d = rng.uniform(0.05, 0.62) * (1 - i / 30)
        a = rng.uniform(0, TAU)
        stick(np.cos(a) * d, np.sin(a) * d, fell(), rng.uniform(1.2, 2.0), r, r * 0.5, "bark" if r > 0.027 else "twig" if rng.random() < 0.65 else "bare", 9, 0.045, tint=tone(), twigs=rng.integers(2, 5))
    for i in range(44):
        r = rng.uniform(0.008, 0.017)
        d = 0.78 * np.sqrt(rng.random()) * (1 - i / 80)
        a = rng.uniform(0, TAU)
        stick(np.cos(a) * d, np.sin(a) * d, fell(), rng.uniform(0.8, 1.7), r, r * 0.45, "twig" if rng.random() < 0.8 else "bare", 6, 0.07, tint=tone(), twigs=rng.integers(4, 9))
    for i in range(54):
        r = rng.uniform(0.0040, 0.0078)
        d = 0.88 * np.sqrt(rng.random())
        a = rng.uniform(0, TAU)
        stick(np.cos(a) * d, np.sin(a) * d, fell(), rng.uniform(0.45, 1.05), r, r * 0.5, "twig", 5, 0.09, steps=7, tint=tone(), caps=(False, False), twigs=rng.integers(1, 3))
    # Last year's leaves, blown in and caught: most low down, some on what is under them.
    from made import leaf
    brown = np.array([[0.58, 0.42, 0.26], [0.66, 0.50, 0.30], [0.47, 0.33, 0.22], [0.72, 0.58, 0.37], [0.52, 0.39, 0.27]]) ** 2.2
    for i in range(200):
        a, d = rng.uniform(0, TAU), 1.02 * rng.random() ** 0.6
        x, z = np.cos(a) * d, np.sin(a) * d
        top = float(G.h[G.ij(np.array([x]), np.array([z]))][0])
        y = settle(np.array([top]))[0] * (rng.random() ** 2.0 if top > 0.10 else 1.0) + 0.006
        leaf(t, (x, y, z), unit(np.array([rng.normal(0, 0.45), 1.0, rng.normal(0, 0.45)])), rng.uniform(0.038, 0.075), brown[rng.integers(5)] * rng.uniform(0.65, 1.05))
    return t
