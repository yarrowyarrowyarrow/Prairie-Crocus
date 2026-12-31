"""mesh.py: how the yard's things are put together, and the file they go into.

A thing is built at its own size in metres, x along its long side, y up, its front toward +z, its
foot on y = 0. Each of its faces wears a **look** (looks.py): a sheet of wood, of bark, of steel,
laid at the size it is in life. `Thing.done()` works out the shade in every corner by casting rays,
and `write_glb` writes the lot.
"""
from __future__ import annotations

import json
import struct

import numpy as np


def turn(ax=0.0, ay=0.0, az=0.0):
    """A turn round x, then y, then z, in radians."""
    cx, sx, cy, sy, cz, sz = np.cos(ax), np.sin(ax), np.cos(ay), np.sin(ay), np.cos(az), np.sin(az)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rz @ ry @ rx


def frame(a, b, up=(0, 1, 0)):
    """The turn that lays x along a to b, with y as near `up` as it can be; and how far it is."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    n = np.linalg.norm(d)
    x = d / n
    u = np.asarray(up, float)
    if abs(np.dot(u, x)) > 0.98:
        u = np.array([0.0, 0.0, 1.0]) if abs(x[2]) < 0.9 else np.array([1.0, 0, 0])
    z = np.cross(x, u)
    z /= np.linalg.norm(z)
    y = np.cross(z, x)
    return np.stack([x, y, z], 1), n


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


class Thing:
    """A thing as it is being built: for each look, its corners and its faces."""

    def __init__(self, seed=1):
        self.rng = np.random.default_rng(seed)
        self.parts = {}
        self.at = (np.eye(3), np.zeros(3))
        self.solid = True                       # whether what is added next throws shade on the rest

    # ── corners and faces ───────────────────────────────────────────────────
    def add(self, look, pos, nor, uv, tri, tint=1.0, group=None):
        pos, nor, uv = np.asarray(pos, float), np.asarray(nor, float), np.asarray(uv, float)
        rot, off = self.at
        pos, nor = pos @ rot.T + off, unit(nor @ rot.T)
        t = np.broadcast_to(np.asarray(tint, float), (len(pos), 3)) if np.ndim(tint) != 1 or len(np.asarray(tint)) == 3 \
            else np.repeat(np.asarray(tint, float)[:, None], 3, 1)
        # Each face turned the way its corners look, whichever way round it was named.
        tri = np.asarray(tri, int).reshape(-1, 3)
        a, b, c = pos[tri[:, 0]], pos[tri[:, 1]], pos[tri[:, 2]]
        face = np.cross(b - a, c - a)
        size = np.linalg.norm(face, axis=1)
        back = (face * nor[tri].sum(1)).sum(1) < 0
        tri[back] = tri[back][:, ::-1]
        tri = tri[size > 1e-12]
        p = self.parts.setdefault((look, group), dict(pos=[], nor=[], uv=[], tint=[], tri=[], n=0))
        p["pos"].append(pos), p["nor"].append(nor), p["uv"].append(uv), p["tint"].append(t)
        p["tri"].append(tri + p["n"])
        p["n"] += len(pos)

    def put(self, rot=None, off=(0, 0, 0)):
        """Where what is added next stands: a turn and a place."""
        self.at = (np.eye(3) if rot is None else rot, np.asarray(off, float))
        return self

    # ── a board ─────────────────────────────────────────────────────────────
    def board(self, a, b, wide, thick, look="cedar", up=(0, 1, 0), soft=0.003, seg=0.22, strips=6, sheet=1.024,
              ends="cut", tint=None, bow=0.0, twist=0.0, group=None, shift=None, lane=0.06, endtint=0.92):
        """A sawn board from `a` to `b`: `wide` across, `thick` along `up`, its edges eased by `soft`.
        Its grain runs along it, out of one strip of the sheet, so that no two are alike."""
        rng = self.rng
        rot, L = frame(a, b, up)
        mid = (np.asarray(a, float) + np.asarray(b, float)) / 2
        w, t, c = wide / 2, thick / 2, min(soft, thick * 0.3, wide * 0.3)
        # Once round it, two corners to each eased edge, and its wide faces in lanes no wider than `lane`.
        k_ = max(1, int(np.ceil((wide - 2 * c) / lane)))
        run_ = np.linspace(-w + c, w - c, k_ + 1)
        ring = np.array([[-t + c, -w], [t - c, -w]] + [[t, z] for z in run_] + [[t - c, w], [-t + c, w]] + [[-t, z] for z in run_[::-1]])   # (y, z)
        rn = np.array([[0, -1], [0, -1]] + [[1, 0]] * (k_ + 1) + [[0, 1], [0, 1]] + [[-1, 0]] * (k_ + 1), float)
        R = len(ring)
        ring9, rn9 = np.vstack([ring, ring[:1]]), np.vstack([rn, rn[:1]])
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring9, axis=0), axis=1))]
        n = max(1, int(np.ceil((L - 2 * c) / seg)))
        xs = np.r_[-L / 2, np.linspace(-L / 2 + c, L / 2 - c, n + 1), L / 2]
        inset = np.ones(len(xs)) * 0.0
        inset[[0, -1]] = c
        pos, nor, uv, tri = [], [], [], []
        tall = sheet / strips
        k = rng.integers(strips)
        u0, room = rng.uniform(0, 1), tall - (wide + 2 * c)
        # Its upper face lies within the strip; what goes round beyond it shows only underneath.
        v0 = k * tall + max(0.004, room * rng.uniform(0.15, 0.85)) - run[2] if shift is None else shift
        for i, x in enumerate(xs):
            s = inset[i]
            yz = ring9 - np.sign(ring9) * s
            f = (x / L + 0.5)
            lift = bow * L * 4 * f * (1 - f)
            q = np.stack([np.full(R + 1, x), yz[:, 0] + lift, yz[:, 1]], 1)
            if twist:
                a_ = twist * (f - 0.5)
                ca, sa = np.cos(a_), np.sin(a_)
                q[:, 1], q[:, 2] = q[:, 1] * ca - q[:, 2] * sa, q[:, 1] * sa + q[:, 2] * ca
            nn = np.stack([np.zeros(R + 1), rn9[:, 0], rn9[:, 1]], 1)
            if s:
                nn[:, 0] = np.sign(x) * 1.0
            pos.append(q), nor.append(unit(nn))
            uv.append(np.stack([np.full(R + 1, u0 + x / sheet), 1 - (v0 + run) / sheet], 1))
        m = len(xs)
        for i in range(m - 1):
            for j in range(R):
                p, q = i * (R + 1) + j, i * (R + 1) + j + 1
                tri += [[p, p + R + 1, q], [q, p + R + 1, q + R + 1]]
        tn = rng.uniform(0.9, 1.08) if tint is None else tint
        if np.ndim(tn) == 0:
            tn = np.array([tn * rng.uniform(0.985, 1.015), tn, tn * rng.uniform(0.98, 1.02)])
        P = np.vstack(pos) @ rot.T + mid
        self.add(look, P, np.vstack(nor) @ rot.T, np.vstack(uv), tri, tn, group)
        if ends:
            for e in (0, m - 1):
                q = pos[e][:R]
                s = -1 if e == 0 else 1
                kx, ky = rng.integers(2, size=2)
                cx, cy = rng.uniform(0.30, 0.70, 2)
                uvq = np.stack([(kx + np.clip(cx + q[:, 2] / 0.30, 0.02, 0.98)) / 2, (ky + np.clip(cy + q[:, 1] / 0.30, 0.02, 0.98)) / 2], 1)
                top_, low_ = list(range(2, k_ + 3)), list(range(R - 1, R - k_ - 2, -1))      # the two wide faces' corners, side by side
                fan = [[0, 1, 2], [0, 2, R - 1]] + [[k_ + 3, k_ + 4, k_ + 2], [k_ + 4, k_ + 5, k_ + 2]]
                for g_ in range(k_):
                    fan += [[top_[g_], top_[g_ + 1], low_[g_]], [top_[g_ + 1], low_[g_ + 1], low_[g_]]]
                self.add(ends, q @ rot.T + mid, np.tile([s, 0, 0], (R, 1)) @ rot.T, uvq, fan, np.asarray(tn) * endtint, group)
        return self

    # ── anything round ──────────────────────────────────────────────────────
    def pole(self, path, radius, look, sides=10, sheet=0.6, across=None, caps=(True, True), cap="cut", tint=1.0, rough=0.0,
             seam=None, group=None, smooth=True, capsize=0.24, u0=None, squash=1.0):
        """What is round, along `path`, `radius` all along it or at each point. Its sheet runs along it
        and once round. `rough`: how far from round. `sheet`: metres of it, `across`: round it."""
        rng = self.rng
        path = np.asarray(path, float)
        n = len(path)
        r = np.broadcast_to(np.asarray(radius, float), (n,)).copy()
        d = np.gradient(path, axis=0)
        d = unit(d)
        ref = np.array([0.0, 1.0, 0.0]) if abs(d[0][1]) < 0.9 else np.array([1.0, 0.0, 0.0])
        s = unit(np.cross(d[0], ref))
        th = np.linspace(0, 2 * np.pi, sides + 1)
        bump = 1 + rough * np.interp(th, np.linspace(0, 2 * np.pi, 7), np.r_[(q := rng.uniform(-1, 1, 6)), q[:1]])
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        round_ = 2 * np.pi * r.mean()
        across = across or sheet
        reps = round_ / across
        if seam == "fit":
            reps = max(1, round(reps))
        v = th / (2 * np.pi) * reps + rng.uniform(0, 1)
        if seam == "mirror":
            v = np.abs(th / np.pi - 1) * reps / 2 + rng.uniform(0, 1)
        u0 = rng.uniform(0, 1) if u0 is None else u0
        pos, nor, uv = [], [], []
        slope = np.gradient(r, np.maximum(run, 1e-9)) if n > 1 and run[-1] > 0 else np.zeros(n)
        for i in range(n):
            s = unit(s - np.dot(s, d[i]) * d[i])
            t = np.cross(d[i], s)
            o = np.cos(th)[:, None] * s + np.sin(th)[:, None] * t * squash
            on = np.cos(th)[:, None] * s * squash + np.sin(th)[:, None] * t
            pos.append(path[i] + o * (r[i] * bump)[:, None])
            nor.append(unit(unit(on) - d[i] * slope[i]))
            uv.append(np.stack([np.full(sides + 1, u0 + run[i] / sheet), v], 1))
        tri = []
        k = sides + 1
        for i in range(n - 1):
            for j in range(sides):
                p, q = i * k + j, i * k + j + 1
                tri += [[p, q, p + k], [q, q + k, p + k]]
        self.add(look, np.vstack(pos), np.vstack(nor), np.vstack(uv), tri, tint, group)
        for e, (on, i) in enumerate(zip(caps, (0, n - 1))):
            if on and r[i] > 1e-4:
                self.end(pos[i][:-1], -d[i] if e == 0 else d[i], cap, tint=tint, group=group, capsize=capsize)
        return self

    def end(self, rim, out, look="cut", tint=1.0, group=None, which=None, capsize=None, dome=0.0):
        """A round end: the middle and its rim, wearing one of the four cut ends of the sheet."""
        rim = np.asarray(rim, float)
        mid = rim.mean(0)
        rot, _ = frame((0, 0, 0), out)
        loc = (rim - mid) @ rot
        reach = np.linalg.norm(loc[:, 1:], axis=1).max()
        k = self.rng.integers(4) if which is None else which
        sc = 0.235 / reach if capsize is None else min(0.235 / reach, 0.5 / capsize * 1.0)
        a = self.rng.uniform(0, 2 * np.pi)
        ca, sa = np.cos(a), np.sin(a)
        yz = loc[:, 1:] * sc
        uvr = np.stack([yz[:, 0] * ca - yz[:, 1] * sa, yz[:, 0] * sa + yz[:, 1] * ca], 1)
        c = np.array([0.25 + 0.5 * (k % 2), 0.25 + 0.5 * (k // 2)])
        n = len(rim)
        pos = np.vstack([mid + np.asarray(out) * dome, rim])
        nor = np.tile(np.asarray(out, float), (n + 1, 1))
        way = np.dot(np.cross(rim[0] - mid, rim[1] - mid), out) > 0
        tri = [[0, 1 + j, 1 + (j + 1) % n] if way else [0, 1 + (j + 1) % n, 1 + j] for j in range(n)]
        self.add(look, pos, nor, np.vstack([c, c + uvr]), tri, tint, group)

    def turned(self, profile, look, sides=32, sheet=0.6, across=None, tint=1.0, group=None, sharp=0.6, arc=(0, 2 * np.pi), flip=False, u_up=False):
        """Something turned round the y axis: `profile` is (r, y) from one end to the other. An edge
        sharper than `sharp` (radians) stays an edge."""
        p = np.asarray(profile, float)
        seg = np.diff(p, axis=0)
        nr = unit(np.stack([seg[:, 1], -seg[:, 0]], 1)) * (-1 if flip else 1)
        rows, norm = [], []
        for i in range(len(p)):
            before, after = nr[max(0, i - 1)], nr[min(len(nr) - 1, i)]
            if i in (0, len(p) - 1) or np.arccos(np.clip(np.dot(before, after), -1, 1)) < sharp:
                rows.append(i), norm.append(unit(before + after))
            else:
                rows += [i, i]
                norm += [before, after]
        th = np.linspace(arc[0], arc[1], sides + 1)
        run = np.r_[0, np.cumsum(np.linalg.norm(seg, axis=1))]
        rmax = p[:, 0].max()
        across = across or sheet
        reps = max(1, round(2 * np.pi * rmax / across)) * (arc[1] - arc[0]) / (2 * np.pi)
        pos, nor, uv, tri = [], [], [], []
        v0, w0 = self.rng.uniform(0, 1, 2)
        for i, m in zip(rows, norm):
            r, y = p[i]
            pos.append(np.stack([np.cos(th) * r, np.full(len(th), y), np.sin(th) * r], 1))
            nor.append(np.stack([np.cos(th) * m[0], np.full(len(th), m[1]), np.sin(th) * m[0]], 1))
            a, b = th / (2 * np.pi) * reps + v0, np.full(len(th), run[i] / sheet + w0)
            uv.append(np.stack([b, a] if u_up else [a, b], 1))
        k = sides + 1
        for i in range(len(rows) - 1):
            if rows[i] == rows[i + 1]:
                continue
            for j in range(sides):
                a, b = i * k + j, i * k + j + 1
                tri += [[a, a + k, b], [b, a + k, b + k]] if not flip else [[a, b, a + k], [b, b + k, a + k]]
        self.add(look, np.vstack(pos), np.vstack(nor), np.vstack(uv), tri, tint, group)
        return self

    # ── a skin over a grid ──────────────────────────────────────────────────
    def skin(self, at, us, vs, look, uv, keep=None, under=None, tint=1.0, rim=0.6, group=None, flip=False):
        """A surface: `at(u, v)` gives its points (n, 3) over the grid `us` by `vs`, `uv(u, v)` where its sheet
        lies. Where `keep(u, v)` falls below 0 it stops, along the very line; there a border is turned down
        to `under(u, v)`, its colour `rim` of the rest."""
        us, vs = np.asarray(us, float), np.asarray(vs, float)
        nu, nv = len(us), len(vs)
        U, V = (q.ravel() for q in np.meshgrid(us, vs, indexing="ij"))
        P = at(U, V)
        g = P.reshape(nu, nv, 3)
        round_ = np.linalg.norm(g[:, 0] - g[:, -1], axis=1).max() < 1e-6
        du, dv = np.gradient(g, axis=0), np.gradient(g, axis=1)
        if round_:
            dv[:, 0] = dv[:, -1] = (g[:, 1] - g[:, -2]) / 2
        N = unit(np.cross(du, dv)).reshape(-1, 3) * (-1 if flip else 1)
        cell = [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)]
        tris, uu, vv, nn, cuts, border = [], list(U), list(V), list(N), {}, []
        M = None if keep is None else keep(U, V)

        def cross(a, b):
            key = (min(a, b), max(a, b))
            if round_:                                # the seam's two sides are cut at one place
                key = tuple(sorted(k_ - (nv - 1) if k_ % nv == nv - 1 and a % nv == nv - 1 and b % nv == nv - 1 else k_ for k_ in key)) + (a % nv == nv - 1 and b % nv == nv - 1,)
            if key not in cuts:
                f = M[a] / (M[a] - M[b])
                cuts[key] = len(uu)
                uu.append(U[a] + f * (U[b] - U[a])), vv.append(V[a] + f * (V[b] - V[a])), nn.append(unit(N[a] + f * (N[b] - N[a])))
            return cuts[key]

        for q in cell:
            if M is None or all(M[k] > 0 for k in q):
                tris += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
                continue
            if not any(M[k] > 0 for k in q):
                continue
            ring, out = [], []
            for a, b in zip(q, q[1:] + q[:1]):
                if M[a] > 0:
                    ring.append(a)
                if (M[a] > 0) != (M[b] > 0):
                    c = cross(a, b)
                    ring.append(c), out.append((c, M[a] > 0))
            tris += [[ring[0], ring[k], ring[k + 1]] for k in range(1, len(ring) - 1)]
            for k in range(0, len(out) - 1, 2):
                border.append((out[k][0], out[k + 1][0], q))
        uu, vv, nn = np.array(uu), np.array(vv), np.array(nn)
        pos = np.vstack([P, at(uu[len(U):], vv[len(U):])]) if len(uu) > len(U) else P
        used = np.unique(np.array(tris).ravel()) if tris else np.array([], int)
        new = np.full(len(pos), -1)
        new[used] = np.arange(len(used))
        col = tint(uu[used], vv[used]) if callable(tint) else tint
        if len(used):
            self.add(look, pos[used], nn[used], uv(uu[used], vv[used]), new[np.array(tris)], col, group)
        if under is not None and border:
            a, b = np.array([x[0] for x in border]), np.array([x[1] for x in border])
            inside = np.array([np.mean([pos[k] for k in x[2] if M[k] > 0], 0) for x in border])
            mid = (pos[a] + pos[b]) / 2
            way = unit(np.cross(unit(pos[b] - pos[a]), nn[a]))
            way *= np.where(((mid - inside) * way).sum(1) < 0, -1.0, 1.0)[:, None]
            low = under(uu, vv) if len(uu) else pos
            n = len(a)
            p = np.concatenate([pos[a], pos[b], low[a], low[b]])
            uvs = np.concatenate([uv(uu[a], vv[a]), uv(uu[b], vv[b]), uv(uu[a], vv[a]) + 0.02, uv(uu[b], vv[b]) + 0.02])
            i = np.arange(n)
            t = np.asarray(rim, float) * (np.ones(3) if np.ndim(rim) == 0 else 1)
            self.add(look, p, np.tile(way, (4, 1)), uvs, np.concatenate([np.stack([i, i + n, i + 2 * n], 1), np.stack([i + n, i + 3 * n, i + 2 * n], 1)]), t, group)
        return self

    # ── a flat piece cut to a shape ─────────────────────────────────────────
    def plate(self, outline, place, thick, look, uv, tint=1.0, edge=0.8, group=None):
        """A piece cut to `outline` (its own two axes, metres), `thick`: its face, its back and its edge.
        `place(xy, depth)` gives points and the way out, as for `drilled`."""
        import shapely
        from shapely.geometry import Polygon
        q = np.asarray(outline, float)
        tris = [np.asarray(g.exterior.coords)[:3] for g in shapely.constrained_delaunay_triangles(Polygon(q)).geoms]
        flat, idx = np.unique(np.round(np.vstack(tris), 7), axis=0, return_inverse=True)
        for depth, s in ((0.0, 1), (thick, -1)):
            p, n = place(flat, depth)
            self.add(look, p, n * s, uv(flat), idx.reshape(-1, 3), tint, group)
        ring = np.vstack([q, q[:1]])
        a, b = ring[:-1], ring[1:]
        (a0, n), (b0, _), (a1, _), (b1, _) = place(a, 0.0), place(b, 0.0), place(a, thick), place(b, thick)
        way = unit(np.cross(b0 - a0, n))
        c = place(flat.mean(0)[None], 0.0)[0]
        way *= np.where((way * ((a0 + b0) / 2 - c)).sum(1) < 0, -1.0, 1.0)[:, None] if shapely.is_ccw(shapely.LinearRing(ring)) is None else (1.0 if (way * ((a0 + b0) / 2 - c)).sum() > 0 else -1.0)
        k, i = len(a), np.arange(len(a))
        far = np.linalg.norm(b - a, axis=1)
        start = np.cumsum(np.r_[0, far[:-1]])
        t = np.concatenate([np.stack([start, 0 * start], 1), np.stack([start + far, 0 * start], 1), np.stack([start, 0 * start + thick], 1), np.stack([start + far, 0 * start + thick], 1)])
        self.add(look, np.concatenate([a0, b0, a1, b1]), np.tile(way, (4, 1)), uv(t), np.concatenate([np.stack([i, i + k, i + 2 * k], 1), np.stack([i + k, i + 3 * k, i + 2 * k], 1)]), np.asarray(tint) * edge, group)
        return self

    # ── a flat bar bent to a line ───────────────────────────────────────────
    def bar(self, path, wide, thick, look, up=(0, 0, 1), soft=0.004, sheet=0.6, tint=1.0, caps=True, group=None):
        """A bar bent along `path`: `wide` along `up`, `thick` the other way; each may be told at every point."""
        path = np.asarray(path, float)
        n = len(path)
        W, T = np.broadcast_to(np.asarray(wide, float), (n,)) / 2, np.broadcast_to(np.asarray(thick, float), (n,)) / 2
        d = unit(np.gradient(path, axis=0))
        up = np.asarray(up, float)
        u = unit(up - (d @ up)[:, None] * d)
        t = np.cross(d, u)
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        pos, nor, uv, tri = [], [], [], []
        u0, v0 = self.rng.uniform(0, 1, 2)
        for i in range(n):
            w, h = W[i], T[i]
            c = min(soft, w * 0.45, h * 0.45)
            ring = [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]
            nn = [(0, -1), (0, -1), (1, 0), (1, 0), (0, 1), (0, 1), (-1, 0), (-1, 0)]
            ring, nn = np.array(ring + ring[:1]), np.array(nn + nn[:1], float)
            pos.append(path[i] + ring[:, :1] * u[i] + ring[:, 1:] * t[i])
            nor.append(nn[:, :1] * u[i] + nn[:, 1:] * t[i])
            uv.append(np.stack([np.full(9, u0 + run[i] / sheet), v0 + np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))] / sheet], 1))
        for i in range(n - 1):
            for j in range(8):
                p = i * 9 + j
                tri += [[p, p + 1, p + 9], [p + 1, p + 10, p + 9]]
        self.add(look, np.vstack(pos), np.vstack(nor), np.vstack(uv), tri, tint, group)
        if caps:
            for e, s in ((0, -1), (n - 1, 1)):
                self.add(look, pos[e][:8], np.tile(d[e] * s, (8, 1)), uv[e][:8], [[0, j, j + 1] for j in range(1, 7)], tint, group)
        return self

    # ── a face with holes in it ─────────────────────────────────────────────
    def drilled(self, outline, holes, place, look, deep=0.03, inside="cut", uv=None, tint=1.0, sides=10, plug=None, group=None, floor=True):
        """A flat face, `outline` in its own two axes (metres), with round `holes` (x, y, radius) bored
        into it. `place(xy, depth)` gives points and the way out. `plug`: which are closed, and with what."""
        import shapely
        from shapely.geometry import Polygon
        th = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        rims = [np.stack([x + r * np.cos(th), y + r * np.sin(th)], 1) for x, y, r in holes]
        poly = Polygon(outline, rims)
        tris = [np.asarray(g.exterior.coords)[:3] for g in shapely.constrained_delaunay_triangles(poly).geoms]
        flat = np.vstack(tris)
        q, idx = np.unique(np.round(flat, 7), axis=0, return_inverse=True)
        idx = idx.reshape(-1, 3)
        ab, ac = q[idx[:, 1]] - q[idx[:, 0]], q[idx[:, 2]] - q[idx[:, 0]]
        neg = ab[:, 0] * ac[:, 1] - ab[:, 1] * ac[:, 0] < 0
        idx[neg] = idx[neg][:, ::-1]
        pos, out = place(q, 0.0)
        self.add(look, pos, out, uv(q), idx, tint, group)
        for h, (rim, (x, y, r)) in enumerate(zip(rims, holes)):
            shut = plug(h) if plug else None
            d = deep * (0.10 if shut else 1.0)
            ring = np.vstack([rim, rim[:1]])
            p0, o0 = place(ring, 0.0)
            p1, _ = place(ring, d)
            c0, _ = place(np.array([[x, y]]), 0.0)
            inward = unit(c0 - p0)
            m = sides + 1
            tri = []
            for j in range(sides):
                tri += [[j, j + m, j + 1], [j + 1, j + m, j + m + 1]]
            shade = np.r_[np.full(m, 0.62), np.full(m, 0.2 if not shut else 0.5)]
            self.add(look, np.vstack([p0, p1]), np.vstack([inward, inward]), np.vstack([uv(ring), uv(ring + [0.0, d * 0.3])]), tri, shade[:, None] * np.ones(3) * np.asarray(tint), group)
            if floor:
                c1, o1 = place(np.array([[x, y]]), d - (0.0012 if shut else 0.0))
                pts = np.vstack([c1, p1[:-1]])
                fan = [[0, 1 + j, 1 + (j + 1) % sides] for j in range(sides)]
                if shut:
                    self.add(shut[0], pts, np.vstack([o1, unit(np.repeat(o1, sides, 0) + 0.5 * (p1[:-1] - c1) / r)]), np.random.default_rng(h).uniform(0, 1, 2) + np.vstack([[0, 0], rim - [x, y]]) / 0.3, fan, np.asarray(shut[1]) * self.rng.uniform(0.85, 1.1), group)
                else:
                    self.add(look, pts, np.repeat(o1, len(pts), 0), uv(np.vstack([[x, y], rim])), fan, 0.10, group)
        return self

    # ── the shade in its corners, and the file ──────────────────────────────
    def done(self, rays=96, reach=0.9, ground=True, keep=0.14, seed=3, others=(), ghosts=(), alone=False):
        """How much of the sky and of the ground each corner sees, 0 to 1, by rays. A group in `ghosts` is
        not always there (a long bench's third leg): it shades nothing but itself. `alone`: each group is a
        thing by itself (a set of stones), and none shades another."""
        from embreex import rtcore_scene as rtcs
        from embreex.mesh_construction import TriangleMesh
        out = {}
        for key, p in self.parts.items():
            out[key] = {k: np.vstack(p[k]) for k in ("pos", "nor", "uv", "tint", "tri")}
        def seen(keys):
            it = rtcs.EmbreeScene()
            TriangleMesh(it, np.concatenate([out[k]["pos"][out[k]["tri"]] for k in keys] + list(others)).astype(np.float32))
            return it
        always = seen([k for k in out if k[1] not in ghosts])
        with_ghosts = seen(list(out)) if ghosts else always
        rng = np.random.default_rng(seed)
        # Directions spread evenly over a half sphere, more of them near straight up (what counts most).
        i = np.arange(rays) + 0.5
        phi, z = np.pi * (1 + 5 ** 0.5) * i, np.sqrt(1 - i / rays)
        rr = np.sqrt(1 - z * z)
        hemi = np.stack([np.cos(phi) * rr, np.sin(phi) * rr, z], 1)
        for key, o in out.items():
            sc = seen([k for k in out if k[1] == key[1]]) if alone else with_ghosts if key[1] in ghosts else always
            n = unit(o["nor"])
            helper = np.where(np.abs(n[:, 1:2]) < 0.9, [[0, 1.0, 0]], [[1.0, 0, 0]])
            t = unit(np.cross(helper, n))
            b = np.cross(n, t)
            spin = rng.uniform(0, 2 * np.pi, len(n))
            hidden = np.zeros(len(n))
            tri = o["tri"]
            mids, many, about = o["pos"][tri].mean(1), np.zeros(len(n)), np.zeros((len(n), 3))
            for k in range(3):
                np.add.at(about, tri[:, k], mids)
                np.add.at(many, tri[:, k], 1)
            toward = about / np.maximum(many, 1)[:, None] - o["pos"]
            # Along the surface and never into it: the faces round a corner of something round lie lower than it does.
            toward -= n * np.minimum((toward * n).sum(1, keepdims=True), 0)
            far_ = np.linalg.norm(toward, axis=1, keepdims=True)
            start = o["pos"] + n * 0.0015 + toward / np.maximum(far_, 1e-9) * np.minimum(far_ * 0.3, 0.012) * (many > 0)[:, None]
            for h in hemi:
                x, y = h[0] * np.cos(spin) - h[1] * np.sin(spin), h[0] * np.sin(spin) + h[1] * np.cos(spin)
                d = t * x[:, None] + b * y[:, None] + n * h[2]
                far = sc.run(start.astype(np.float32), d.astype(np.float32), query="DISTANCE").astype(float)
                far = np.where(far > 1e3, 1e3, far)
                hid = np.exp(-far / (reach * 0.45))
                if ground:
                    down = np.maximum(1e-6, -d[:, 1])
                    g = np.where(d[:, 1] < 0, np.maximum(o["pos"][:, 1], 0) / down, 1e3)
                    hid = np.where(g < far, 0.62 * np.exp(-g / 0.30), hid)
                hidden += hid
            a = 1 - hidden / rays
            o["ao"] = keep + (1 - keep) * np.clip(a, 0, 1) ** 1.15
        self.out = out
        return self

    def count(self):
        return {(" ".join(str(x) for x in k if x)): len(o["tri"]) for k, o in self.out.items()}


def write_glb(path, thing, name):
    """The thing as one binary glTF: a mesh to each look (and to each `group`, for what the viewer moves
    by itself), its numbers packed small. `extras.uv` says what a texture coordinate of 1 stands for."""
    views, accs, meshes, nodes, blob = [], [], [], [], bytearray()

    def push(a, target):
        while len(blob) % 4:
            blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": a.nbytes, "target": target})
        blob.extend(a.tobytes())
        return len(views) - 1

    looks = []
    for (look, group), o in thing.out.items():
        pos, nor, uv, tint, ao, tri = (o[k] for k in ("pos", "nor", "uv", "tint", "ao", "tri"))
        lo, hi = pos.min(0), pos.max(0)
        mid, half = (lo + hi) / 2, float(np.max(hi - lo) / 2) or 1.0
        q = np.zeros((len(pos), 4), np.int16)
        q[:, :3] = np.round((pos - mid) / half * 32767)
        vn = np.zeros((len(pos), 4), np.int8)
        vn[:, :3] = np.round(unit(nor) * 127)
        base = np.floor(uv.min(0))
        uv = uv - base
        big = float(max(1.0, np.ceil(uv.max())))
        vt = np.round(uv / big * 65535).astype(np.uint16)
        col = np.round(np.clip(np.concatenate([tint / 2, ao[:, None]], 1), 0, 1) * 255).astype(np.uint8)
        idx = tri.astype(np.uint16 if len(pos) < 65536 else np.uint32).ravel()
        n = len(pos)
        first = len(accs)
        accs += [
            {"bufferView": push(q, 34962), "componentType": 5122, "normalized": True, "count": n, "type": "VEC3",
             "min": [int(v) for v in q[:, :3].min(0)], "max": [int(v) for v in q[:, :3].max(0)]},
            {"bufferView": push(vn, 34962), "componentType": 5120, "normalized": True, "count": n, "type": "VEC3"},
            {"bufferView": push(vt, 34962), "componentType": 5123, "normalized": True, "count": n, "type": "VEC2"},
            {"bufferView": push(col, 34962), "componentType": 5121, "normalized": True, "count": n, "type": "VEC4"},
            {"bufferView": push(idx, 34963), "componentType": 5123 if idx.dtype == np.uint16 else 5125, "count": len(idx), "type": "SCALAR"}]
        views[accs[first]["bufferView"]]["byteStride"] = 8
        views[accs[first + 1]["bufferView"]]["byteStride"] = 4
        if look not in looks:
            looks.append(look)
        meshes.append({"name": look, "primitives": [{"attributes": {"POSITION": first, "NORMAL": first + 1, "TEXCOORD_0": first + 2, "COLOR_0": first + 3},
                                                     "indices": first + 4, "material": looks.index(look)}]})
        node = {"name": look + (":" + group if group else ""), "mesh": len(meshes) - 1, "translation": [float(v) for v in mid],
                "scale": [half] * 3, "extras": {"look": look, "uv": big}}
        if group:
            node["extras"]["group"] = group
        nodes.append(node)
    doc = {"asset": {"version": "2.0", "generator": "Prairie Crocus tools/yard_things"}, "extensionsUsed": ["KHR_mesh_quantization"],
           "extensionsRequired": ["KHR_mesh_quantization"], "scene": 0, "scenes": [{"name": name, "nodes": list(range(len(nodes)))}],
           "nodes": nodes, "meshes": meshes, "materials": [{"name": k} for k in looks], "accessors": accs, "bufferViews": views,
           "buffers": [{"byteLength": len(blob)}]}
    j = json.dumps(doc, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    while len(blob) % 4:
        blob.append(0)
    total = 12 + 8 + len(j) + 8 + len(blob)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob))
    return total
