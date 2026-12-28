"""stones.py: the boulders and cobbles of a rock garden: what the ice left on the prairie, granite and
gneiss, broken once and rounded since. Each is about a metre through; the viewer sizes, turns and
beds them (html/scene3d/02m-things.js, rocksLaid)."""
from __future__ import annotations

import numpy as np


from looks import size_m
from mesh import Thing, unit

S = size_m("granite")


def ball(times):
    """A sphere of even triangles: an icosahedron, each face cut in four `times` over."""
    g = (1 + 5 ** 0.5) / 2
    V = unit(np.array([[-1, g, 0], [1, g, 0], [-1, -g, 0], [1, -g, 0], [0, -1, g], [0, 1, g], [0, -1, -g], [0, 1, -g], [g, 0, -1], [g, 0, 1], [-g, 0, -1], [-g, 0, 1]], float))
    F = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    for _ in range(times):
        made, new, out = {}, list(V), []

        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in made:
                made[k] = len(new)
                new.append(unit((V[a] + V[b])[None])[0])
            return made[k]
        for a, b, c in F:
            x, y, z = mid(a, b), mid(b, c), mid(c, a)
            out += [[a, x, z], [x, b, y], [z, y, c], [x, y, z]]
        V, F = np.array(new), np.array(out)
    return V, F


def lumps(d, rng, waves, sharp=1.0):
    """A smooth unevenness over the sphere, about -1 to 1: `waves` lie across it."""
    out = np.zeros(len(d))
    for _ in range(14):
        k = unit(rng.normal(0, 1, 3)[None])[0] * waves * rng.uniform(0.7, 1.4)
        out += np.cos(d @ k * np.pi + rng.uniform(0, 6.28))
    return out / 14 ** 0.5 / 1.2


def boulder(t, name, seed, times, planes, round_, squash, rough):
    """One stone: a block of `planes` faces with its corners worn (`round_`: high is a sharper corner)."""
    rng = np.random.default_rng(seed)
    d, F = ball(times)
    n = unit(rng.normal(0, 1, (planes, 3)))
    for _ in range(60):                                   # spread them, or a stone is a wedge
        push = n[:, None] - n[None]
        n = unit(n + 0.05 * (push / (np.linalg.norm(push, axis=2, keepdims=True) ** 3 + 1e-3)).sum(1))
    h = rng.uniform(0.70, 1.0, planes)
    r = (np.maximum(0, d @ n.T / h) ** round_).sum(1) ** (-1 / round_)
    r = r * (1 + rough * lumps(d, rng, 3.2) + 0.45 * rough * lumps(d, rng, 7.5) + (0.22 * rough * lumps(d, rng, 15) if times > 2 else 0))
    P = d * r[:, None] * np.asarray(squash)
    P *= 1.0 / np.ptp(P[:, [0, 2]], axis=0).max()          # a metre across
    # Which way each corner faces, from the faces round it.
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    N = unit(N)
    # The sheet is laid on from the six sides, each face from the one it looks at most.
    ax = np.abs(fn).argmax(1)
    for a in range(3):
        f = F[ax == a]
        if not len(f):
            continue
        used, at = np.unique(f, return_inverse=True)
        u, v = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[a]
        uv = P[used][:, [u, v]] / S + rng.uniform(0, 1, 2)
        t.add("granite", P[used], N[used], uv, at.reshape(-1, 3), 1.0, name)


def capstone(t, name, seed, size=(0.5, 0.062, 0.26)):
    """A flat stone for the top of a wall: split along its bed, its sides dressed with a hammer."""
    rng = np.random.default_rng(seed)
    d, F = ball(3)
    # A box, its corners worn, and a chip gone from here and there.
    c = np.sign(d) * np.abs(d) ** 0.8
    n = np.vstack([np.eye(3), -np.eye(3)])
    n = unit(n + rng.normal(0, 0.035, n.shape))
    r = (np.maximum(0, unit(c) @ n.T / rng.uniform(0.96, 1.0, 6)) ** 26).sum(1) ** (-1 / 26)
    P = unit(c) * r[:, None]
    side = np.abs(P[:, 1]) / np.abs(P).max(1)                 # 1 on the top and the bottom
    P *= (1 + 0.020 * lumps(d, rng, 6) + 0.05 * (1 - side) * lumps(d, rng, 13))[:, None]
    P = P / np.ptp(P, axis=0) * np.asarray(size)
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, F[:, k], unit(fn))
    N, ax = unit(N), np.abs(fn).argmax(1)
    for a in range(3):
        f = F[ax == a]
        used, at = np.unique(f, return_inverse=True)
        u, v = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[a]
        t.add("granite", P[used], N[used], P[used][:, [u, v]] / S + rng.uniform(0, 1, 2), at.reshape(-1, 3), 1.0, name)


def rocks():
    """Six boulders, four cobbles, four pebbles, and four flat stones a wall is topped with, all standing
    at the same place: a set, not a heap."""
    t = Thing(131)
    for k, (seed, planes, corner, squash) in enumerate(((3, 11, 13, (1.0, 0.66, 0.80)), (8, 9, 16, (1.0, 0.56, 0.90)), (17, 13, 11, (1.0, 0.74, 0.72)), (21, 10, 15, (1.0, 0.50, 0.68)), (34, 12, 10, (1.0, 0.70, 0.95)), (40, 8, 18, (1.0, 0.62, 0.78)))):
        boulder(t, f"b{k}", seed, 3, planes, corner, squash, 0.030)
    for k, (seed, planes, corner, squash) in enumerate(((52, 12, 6, (1.0, 0.62, 0.78)), (57, 10, 8, (1.0, 0.55, 0.72)), (63, 14, 5, (1.0, 0.70, 0.86)), (68, 9, 10, (1.0, 0.60, 0.80)))):
        boulder(t, f"c{k}", seed, 2, planes, corner, squash, 0.020)
    # What the water rolled: small, and of few faces, for there are many of them.
    for k, (seed, planes, corner, squash) in enumerate(((71, 14, 4, (1.0, 0.58, 0.74)), (77, 12, 5, (1.0, 0.50, 0.66)), (83, 14, 4, (1.0, 0.66, 0.84)), (91, 11, 5, (1.0, 0.54, 0.80)))):
        boulder(t, f"d{k}", seed, 1, planes, corner, squash, 0.012)
    for k, seed in enumerate((111, 118, 124, 137)):
        capstone(t, f"s{k}", seed)
    return t
