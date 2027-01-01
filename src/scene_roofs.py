"""
src/scene_roofs.py — the roof over a house that is more than one rectangle
(V5.13, F465; ``docs/plans/V5.13-a-use-test-and-the-rain.md``).

Design principle P2 (the best designs disappear into their context) — see
docs/DESIGN_PHILOSOPHY.md. Until V5.13 a building got a pitched roof only on a
clean four-corner outline (``scene_site.roof_for``), and a house with its
garage in front has six corners or eight: a street of the newer suburbs stood
in the 3D as a row of flat-topped blocks, and the garden was seen against them.

**What is worked out.** :func:`over` turns the outline into the house's own
axes, squares it up, and cuts it into the largest rectangles that fit in it
(an L is two, a T two, a U three). Each gets a roof at one pitch from one level
of eaves, and what is drawn is the highest of them everywhere, which makes the
valleys where two meet: for a hipped roof that is the exact answer, not an
approximation of one. Told or measured **hipped**, every side falls. Told
**gabled**, the main part and each wing have a gable at every end that stands
free, and a wing dies into the slope of the part it leaves.

A narrower wing has a lower ridge, as a garage's is. The highest ridge is at
the height recorded for the building and the walls stop lower, so a house is
never taller than the shade map's (the rule of ``scene_site``).

**What it does not claim.** Where the ridges of a real house run, or whether an
end is hipped, is known only as far as the City's survey says it for the whole
roof (``lidar_features.roof_shape``: its form, how far it rises, the way its
ridge runs). An outline that is not made of square corners, or a building too
wide to be a house, gives ``None``, and the caller keeps the flat roof it had
(P9). One height is recorded for all of an outline, and all of it is drawn that
high; where a scan saw a part that is lower in the wall than the rest (a garage
one storey high before a house of two: ``src/low_roofs.py``, V5.36), the outline
is cut before it comes here (``src/scene_parts.py``), and :func:`of_part` is the
roof over such a part.

The result is the viewer's to draw and nothing's to work out again
(``html/scene3d/02c-site.js:_roofLaid``)::

    {"form": "hip" | "gable", "rise_m": r, "eave_m": e,
     "faces": [[[x, y, h], ...], ...],      # each flat, h over the walls' top
     "ends":  [[[x, y, h], ...], ...],      # the walls up a gable, facing out
     "eaves": [[ax, ay, bx, by, nx, ny], ...]}   # level edges, n the way out

Every corner that lies on another face's edge is a corner of that face too, so
two faces that meet share whole edges: the ridges' caps, the boards along a
gable and the snow's rim are found by the edges two faces share
(``02q-house.js:_hsEdges``, ``02j-snow.js``).

Qt-free, DB-free and network-free: ``build_scene`` runs it on every slider
tick, and it keeps what it has worked out (:func:`over` is cached, so what it
gives is shared: change none of it in place).
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Optional

from src.geometry import in_ring, signed_area

#: How far a roof stands out past the walls, metres: the viewer's
#: ``_ROOF_OVERHANG_M`` (a test holds the two together).
OVERHANG_M = 0.4
#: A wall this near one of the house's own two directions follows it, degrees;
#: and what share of the walls' length may follow neither (a cut corner).
SQUARE_WITHIN_DEG, ASKEW_SHARE = 15.0, 0.15
#: A step in a wall smaller than this is not a wing of its own, metres; and two
#: walls this near the same line are on it.
STEP_M, SAME_LINE_M = 0.5, 0.3
#: How much of the house the squared outline may leave out, or add, together: a
#: share of it (tried at a point every so often across it, each way).
DIFFERS_WITHIN, _TRIED = 0.08, 24
#: More corners than this is not a house this reads.
MOST_CORNERS = 24
#: Smaller than this is no piece of a roof, m²; nearer than this one point, m.
_SPECK_M2, _SAME_M = 1e-3, 2e-3


# ── the outline, squared up ──────────────────────────────────────────────────

def _axis(pts: list) -> float:
    """The house's own direction, radians: every wall votes with its length,
    and a quarter turn is the same direction."""
    s = c = 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        run, a = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
        s += run * math.sin(4 * a)
        c += run * math.cos(4 * a)
    return math.atan2(s, c) / 4.0


def _walls_of(pts: list) -> Optional[list]:
    """``pts`` (in the house's own axes, against the clock) as walls that run
    along one axis and then the other, ``[level, at, run, way]`` each: ``level``
    whether it runs along u, ``at`` its v (or its u), ``way`` +1 or -1. ``None``
    where too much of the outline follows neither axis."""
    near = math.tan(math.radians(SQUARE_WITHIN_DEG))
    walls, askew, whole = [], 0.0, 0.0
    for (au, av), (bu, bv) in zip(pts, pts[1:] + pts[:1]):
        du, dv = bu - au, bv - av
        run = math.hypot(du, dv)
        if run < 1e-6:
            continue
        whole += run
        if abs(dv) <= near * abs(du):
            walls.append([True, (av + bv) / 2, run, 1 if du > 0 else -1])
        elif abs(du) <= near * abs(dv):
            walls.append([False, (au + bu) / 2, run, 1 if dv > 0 else -1])
        else:
            askew += run
            walls.append([None, ((au + bu) / 2, (av + bv) / 2), run, (du, dv)])
    if not whole or askew > ASKEW_SHARE * whole:
        return None
    walls = _slants_out(walls)
    changed = True
    while changed and len(walls) >= 4:
        changed = False
        for i in range(len(walls)):
            a, b = walls[i], walls[(i + 1) % len(walls)]
            if a[0] == b[0] and a[3] == b[3]:          # one wall, in two pieces
                run = a[2] + b[2]
                walls[i] = [a[0], (a[1] * a[2] + b[1] * b[2]) / run, run, a[3]]
                del walls[(i + 1) % len(walls)]
                changed = True
                break
        if changed:
            continue
        # The smallest step still there: taken out, the wall kept the outer one
        # of the two it joined (a roof over both, never a wall past its roof).
        runs = _runs(walls)
        if runs is None:
            return None
        i = min(range(len(walls)), key=lambda k: runs[k])
        if runs[i] >= STEP_M or len(walls) <= 4:
            continue
        n = len(walls)
        before, after = walls[(i - 1) % n], walls[(i + 1) % n]
        if before[3] == after[3]:
            # Against the clock the inside is on the left: outside is down for
            # a level wall that runs on, and to the right for one that climbs.
            out = min if (before[3] > 0) == before[0] else max
            keep = [before[0], out(before[1], after[1]), before[2] + after[2],
                    before[3]]
            gone = {i, (i + 1) % n}
            walls = [keep if k == (i - 1) % n else w
                     for k, w in enumerate(walls) if k not in gone]
        else:                                       # a tongue, or a slot: shut
            short = (i - 1) % n if runs[(i - 1) % n] <= runs[(i + 1) % n] \
                else (i + 1) % n
            walls = [w for k, w in enumerate(walls) if k not in (i, short)]
        changed = True
    if len(walls) < 4 or len(walls) % 2 or len(walls) > MOST_CORNERS:
        return None
    if any(a[0] == b[0] for a, b in zip(walls, walls[1:] + walls[:1])):
        return None
    return walls


def _slants_out(walls: list) -> list:
    """The walls without the slanting ones. Where one cuts a corner, the two it
    joins run on till they meet; where it steps from one wall to another that
    runs the same way (a bay's side), it is a square step through its middle."""
    n, out = len(walls), []
    for i, w in enumerate(walls):
        if w[0] is not None:
            out.append(w)
            continue
        a, b = walls[(i - 1) % n], walls[(i + 1) % n]
        if a[0] is not None and a[0] == b[0] and a[3] == b[3] \
                and abs(a[1] - b[1]) >= STEP_M:
            out.append([not a[0], w[1][1] if b[0] is False else w[1][0],
                        abs(b[1] - a[1]), 1 if b[1] > a[1] else -1])
    return out


def _runs(walls: list) -> Optional[list]:
    """How long each wall is between the two it meets, or ``None`` where two
    that follow each other run the same way."""
    n = len(walls)
    if n % 2 or any(walls[i][0] == walls[(i + 1) % n][0] for i in range(n)):
        return None
    return [abs(walls[(i + 1) % n][1] - walls[(i - 1) % n][1])
            for i in range(n)]


def _on_lines(walls: list) -> None:
    """Walls that stand on nearly the same line stand on it (in place)."""
    for level in (True, False):
        rows = sorted((w for w in walls if w[0] is level), key=lambda w: w[1])
        group: list = []
        for w in rows + [None]:
            if w is not None and group and w[1] - group[0][1] < SAME_LINE_M:
                group.append(w)
                continue
            if len(group) > 1:
                whole = sum(g[2] for g in group) or 1.0
                at = sum(g[1] * g[2] for g in group) / whole
                for g in group:
                    g[1] = at
            group = [w] if w is not None else []


def _differs(one: list, other: list) -> float:
    """What share of ``one`` is in one of two outlines and not in the other."""
    us, vs = [p[0] for p in one + other], [p[1] for p in one + other]
    u0, v0 = min(us), min(vs)
    du, dv = (max(us) - u0) / _TRIED, (max(vs) - v0) / _TRIED
    inside = apart = 0
    for i in range(_TRIED):
        for j in range(_TRIED):
            u, v = u0 + (i + 0.5) * du, v0 + (j + 0.5) * dv
            a = in_ring(u, v, one)
            inside += a
            apart += a != in_ring(u, v, other)
    return apart / max(1, inside)


def squared(ring: list) -> Optional[tuple]:
    """``(turn, corners)``: the outline in the house's own axes, turned by
    ``turn`` radians, every corner square and against the clock. ``None``
    where it is no such shape."""
    pts = [(float(p[0]), float(p[1])) for p in ring or []]
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    if len(pts) < 4 or len(pts) > 3 * MOST_CORNERS:
        return None
    turn = _axis(pts)
    c, s = math.cos(turn), math.sin(turn)
    own = [(x * c + y * s, -x * s + y * c) for x, y in pts]
    area = signed_area(own)
    if abs(area) < 1.0:
        return None
    if area < 0:
        own.reverse()
    walls = _walls_of(own)
    if not walls:
        return None
    _on_lines(walls)
    corners = []
    for a, b in zip(walls, walls[1:] + walls[:1]):
        corners.append((b[1], a[1]) if a[0] else (a[1], b[1]))
    if signed_area(corners) <= 0 or _differs(own, corners) > DIFFERS_WITHIN:
        return None
    # Every wall still runs the way it did: none has turned inside out.
    for (au, av), (bu, bv), w in zip(corners[-1:] + corners[:-1], corners,
                                     walls):
        if ((bu - au) if w[0] else (bv - av)) * w[3] < 0.05:
            return None
    return turn, corners


# ── the rectangles in it ─────────────────────────────────────────────────────

def rectangles(corners: list) -> list:
    """Every largest rectangle that fits in a squared outline, ``(u0, v0, u1,
    v1)``: one that could grow on no side."""
    us, vs = sorted({p[0] for p in corners}), sorted({p[1] for p in corners})
    nu, nv = len(us) - 1, len(vs) - 1
    inside = [[in_ring((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2,
                       corners) for j in range(nv)] for i in range(nu)]

    def full(i0, j0, i1, j1):
        return (0 <= i0 and 0 <= j0 and i1 <= nu and j1 <= nv
                and all(inside[i][j] for i in range(i0, i1)
                        for j in range(j0, j1)))

    out = []
    for i0 in range(nu):
        for i1 in range(i0 + 1, nu + 1):
            for j0 in range(nv):
                for j1 in range(j0 + 1, nv + 1):
                    if not full(i0, j0, i1, j1):
                        break
                    if not (full(i0 - 1, j0, i0, j1) or full(i1, j0, i1 + 1, j1)
                            or full(i0, j0 - 1, i1, j0)
                            or full(i0, j1, i1, j1 + 1)):
                        out.append((us[i0], vs[j0], us[i1], vs[j1]))
    return out


# ── one rectangle's roof, and the highest of several ─────────────────────────

_SIDES = ("u0", "u1", "v0", "v1")


def _planes(rect: tuple, pitch: float, gables: frozenset) -> dict:
    """The slopes of one rectangle's roof, ``{side: (a, b, c)}``: the height
    over the walls' top at (u, v) is ``a*u + b*v + c``. A gable end has none."""
    u0, v0, u1, v1 = rect
    every = {"u0": (pitch, 0.0, -pitch * u0), "u1": (-pitch, 0.0, pitch * u1),
             "v0": (0.0, pitch, -pitch * v0), "v1": (0.0, -pitch, pitch * v1)}
    return {k: every[k] for k in _SIDES if k not in gables}


def _clip(poly: list, a: float, b: float, c: float) -> list:
    """What of a convex polygon has ``a*u + b*v + c >= 0``."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        dp, dq = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if dp >= 0:
            out.append(p)
        if (dp > 0 > dq) or (dp < 0 < dq):
            t = dp / (dp - dq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def _area(poly: list) -> float:
    return abs(signed_area(poly)) if len(poly) >= 3 else 0.0


def _box(u0, v0, u1, v1) -> list:
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def _sides_of(poly: list) -> list:
    """The half-planes a convex polygon (against the clock) is made of."""
    out = []
    for (pu, pv), (qu, qv) in zip(poly, poly[1:] + poly[:1]):
        a, b = -(qv - pv), qu - pu
        run = math.hypot(a, b)
        if run > 1e-9:
            out.append((a / run, b / run, -(a * pu + b * pv) / run))
    return out


def _without(poly: list, planes: list) -> list:
    """A convex polygon with the convex region ``planes`` taken out of it, as
    convex pieces; itself where they do not meet."""
    rest = poly
    for h in planes:
        rest = _clip(rest, *h)
        if _area(rest) < _SPECK_M2:
            return [poly]
    out, rest = [], poly
    for a, b, c in planes:
        off = _clip(rest, -a, -b, -c)
        if _area(off) >= _SPECK_M2:
            out.append(off)
        rest = _clip(rest, a, b, c)
    return out


def _roof_of(rect: tuple, pitch: float, gables: frozenset) -> list:
    """One rectangle's own roof, its eaves out past the walls:
    ``[(polygon, plane), ...]``."""
    u0, v0, u1, v1 = rect
    o = OVERHANG_M
    grown, planes = _box(u0 - o, v0 - o, u1 + o, v1 + o), \
        _planes(rect, pitch, gables)
    out = []
    for side, (a, b, c) in planes.items():
        poly = grown
        for other, (a2, b2, c2) in planes.items():
            if other != side:
                poly = _clip(poly, a2 - a, b2 - b, c2 - c)
        if _area(poly) >= _SPECK_M2:
            out.append((poly, (a, b, c)))
    return out


def _past_gable(rect: tuple, gables: frozenset) -> list:
    """The half-planes past each gable's wall: where only its roof stands
    out."""
    u0, v0, u1, v1 = rect
    at = {"u0": (-1.0, 0.0, u0), "u1": (1.0, 0.0, -u1),
          "v0": (0.0, -1.0, v0), "v1": (0.0, 1.0, -v1)}
    return [at[g] for g in _SIDES if g in gables]


def _highest(parts: list, pitch: float) -> list:
    """The upper surface of the parts' roofs together, as flat pieces that do
    not overlap: ``[(polygon, plane), ...]``. ``parts``: ``(rect, gables)``,
    the earlier keeps what two share."""
    roofs = [_roof_of(rect, pitch, gables) for rect, gables in parts]
    # What each part takes from the others: its slopes, and apart from them
    # what stands out past a gable, which roofs nothing.
    takes = []
    for (rect, gables), faces in zip(parts, roofs):
        rows = []
        for poly, plane in faces:
            core = [poly]
            for h in _past_gable(rect, gables):
                rake = _clip(core[0], *h)
                if _area(rake) >= _SPECK_M2:
                    rows.append((rake, plane, True))
                core = [_clip(core[0], *(-x for x in h))]
            rows.append((core[0], plane, False))
        takes.append(rows)
    rakes = any(r[2] for rows in takes for r in rows)
    out = []
    for i, ((rect, _g), faces) in enumerate(zip(parts, roofs)):
        walls = _sides_of(_box(*rect))
        for poly, plane in faces:
            whole = [(poly, False)]
            if rakes and len(parts) > 1:
                # Under another's gable eave a part goes on to that gable's
                # wall, but its own eaves stop there.
                own = poly
                for h in walls:
                    own = _clip(own, *h)
                whole = [(q, False) for q in _without(poly, walls)] \
                    if _area(own) >= _SPECK_M2 else whole
                if _area(own) >= _SPECK_M2:
                    whole.append((own, True))
            for piece, within in whole:
                left = [piece]
                for j, rows in enumerate(takes):
                    if j == i:
                        continue
                    for cut, over_, rake in rows:
                        if rake and within:
                            continue
                        rel = tuple(p - q for p, q in zip(over_, plane))
                        same = max(abs(rel[0]), abs(rel[1])) < 1e-9 \
                            and abs(rel[2]) < 1e-6
                        if same and j > i:
                            continue
                        region = _sides_of(cut) + ([] if same else [rel])
                        left = [q for p in left for q in _without(p, region)]
                out += [(q, plane) for q in left]
    return out


# ── pieces that share whole edges ────────────────────────────────────────────

def _joined(pieces: list) -> tuple:
    """``(points, faces)``: the pieces' corners once each, and each piece as
    indexes into them, with every corner that lies on its edge put in it."""
    points: list = []

    def index(p):
        for k, q in enumerate(points):
            if abs(p[0] - q[0]) < _SAME_M and abs(p[1] - q[1]) < _SAME_M \
                    and abs(p[2] - q[2]) < _SAME_M:
                return k
        points.append(p)
        return len(points) - 1

    faces = []
    for poly, (a, b, c) in pieces:
        idx = []
        for u, v in poly:
            k = index((u, v, a * u + b * v + c))
            if not idx or (idx[-1] != k and idx[0] != k):
                idx.append(k)
        if len(idx) >= 3:
            faces.append(idx)
    out = []
    for idx in faces:
        got = []
        for p, q in zip(idx, idx[1:] + idx[:1]):
            got.append(p)
            A, B = points[p], points[q]
            d = [B[k] - A[k] for k in range(3)]
            run2 = sum(x * x for x in d) or 1.0
            on = []
            for k, P in enumerate(points):
                if k in (p, q):
                    continue
                t = sum((P[m] - A[m]) * d[m] for m in range(3)) / run2
                if 1e-6 < t < 1 - 1e-6 and all(
                        abs(A[m] + d[m] * t - P[m]) < 2 * _SAME_M
                        for m in range(3)):
                    on.append((t, k))
            got += [k for _t, k in sorted(on)]
        out.append(got)
    return points, out


def _eaves(points: list, faces: list, low: float) -> list:
    """The level edges at the foot of the roof, one a run: ``(au, av, bu, bv,
    nu, nv)`` in the house's axes, ``n`` the way out."""
    once: dict = {}
    for idx in faces:
        for p, q in zip(idx, idx[1:] + idx[:1]):
            key = (min(p, q), max(p, q))
            once[key] = None if key in once else (p, q)
    rows = []
    for pair in once.values():
        if pair is None:
            continue
        A, B = points[pair[0]], points[pair[1]]
        if abs(A[2] - low) > 5e-3 or abs(B[2] - low) > 5e-3:
            continue
        # A face runs against the clock, so out is on its right.
        run = math.hypot(B[0] - A[0], B[1] - A[1])
        if run < 1e-6:
            continue
        rows.append([A[0], A[1], B[0], B[1],
                     (B[1] - A[1]) / run, -(B[0] - A[0]) / run])
    joined = True
    while joined:
        joined = False
        for i, a in enumerate(rows):
            for j, b in enumerate(rows):
                if (i != j and abs(a[2] - b[0]) < 1e-2
                        and abs(a[3] - b[1]) < 1e-2
                        and a[4] * b[4] + a[5] * b[5] > 0.999):
                    rows[i] = a[:2] + b[2:4] + a[4:]
                    del rows[j]
                    joined = True
                    break
            if joined:
                break
    return rows


# ── which part is the house, and where its gables are ────────────────────────

def _half(rect: tuple) -> float:
    return min(rect[2] - rect[0], rect[3] - rect[1]) / 2.0


def _inside(strip: tuple, rect: tuple) -> bool:
    return (strip[0] >= rect[0] - 1e-6 and strip[1] >= rect[1] - 1e-6
            and strip[2] <= rect[2] + 1e-6 and strip[3] <= rect[3] + 1e-6)


def gabled(rects: list, ridge: Optional[float]) -> list:
    """``[(rect, gables), ...]``, the main part first: each part's ridge runs
    the long way (the main one's the way the survey saw it, ``ridge``, radians
    from the u axis, where it may), with a gable at every end of it that is not
    inside a bigger part."""
    def size(r):
        return (r[2] - r[0]) * (r[3] - r[1])

    def along_u(r):
        du, dv = r[2] - r[0], r[3] - r[1]
        return du >= dv

    main = max(rects, key=size)
    way = along_u(main)
    if ridge is not None:
        says_u = abs(math.cos(ridge)) >= abs(math.sin(ridge))
        du, dv = main[2] - main[0], main[3] - main[1]
        if says_u != way and max(du, dv) <= 1.4 * min(du, dv):
            way = says_u
    order = [main] + sorted((r for r in rects if r is not main),
                            key=lambda r: (-_half(r), -size(r)))
    out = []
    for i, r in enumerate(order):
        u0, v0, u1, v1 = r
        runs_u = way if i == 0 else along_u(r)
        strips = {"u0": (u0, v0, u0 + 0.1, v1), "u1": (u1 - 0.1, v0, u1, v1)} \
            if runs_u else {"v0": (u0, v0, u1, v0 + 0.1),
                            "v1": (u0, v1 - 0.1, u1, v1)}
        out.append((r, frozenset(
            side for side, strip in strips.items()
            if not any(_inside(strip, big) for big in order[:i]))))
    return out


# ── the whole of it ──────────────────────────────────────────────────────────

def _top(rect: tuple, gables: frozenset) -> float:
    """How far in from its lower walls a part's ridge is, metres."""
    if {"u0", "u1"} & gables:
        return (rect[3] - rect[1]) / 2.0
    if {"v0", "v1"} & gables:
        return (rect[2] - rect[0]) / 2.0
    return _half(rect)


def _gable_walls(parts: list, pitch: float) -> list:
    """The walls up the gables, ``(side, at, from, to, height)``, but for one
    that lies whole in a wider one on the same line."""
    walls = []
    for rect, gables in parts:
        up = pitch * _top(rect, gables)
        for g in _SIDES:
            if g in gables:
                k = _SIDES.index(g)
                at = rect[(0, 2, 1, 3)[k]]
                a, b = (rect[1], rect[3]) if k < 2 else (rect[0], rect[2])
                walls.append((g, at, a, b, up))
    return [w for i, w in enumerate(walls) if not any(
        i != j and o[0] == w[0] and abs(o[1] - w[1]) < 1e-6
        and o[2] <= w[2] + 1e-6 and o[3] >= w[3] - 1e-6
        and (o[3] - o[2] > w[3] - w[2] + 1e-6 or j < i)
        for j, o in enumerate(walls))]


def over(ring: list, *, form: str, pitch: Optional[float] = None,
         rise_m: Optional[float] = None, ridge_deg: Optional[float] = None,
         most_rise_m: float = math.inf, widest_m: float = 14.0
         ) -> Optional[dict]:
    """The roof over ``ring`` (scene metres, x east and y north), as the
    module's docstring says, or ``None`` where it is not a house's outline.

    ``form``: ``"hip"`` or ``"gable"``. Its slope is ``pitch`` (metres up a
    metre in), or what makes its highest ridge ``rise_m`` over the walls; no
    ridge rises more than ``most_rise_m``. ``ridge_deg``: the bearing of the
    ridge as measured. ``widest_m``: a part wider than this is no house's."""
    key = tuple((round(float(p[0]), 3), round(float(p[1]), 3))
                for p in ring or [])
    return _over(key, form, pitch, rise_m, ridge_deg, most_rise_m, widest_m)


@lru_cache(maxsize=512)
def _over(ring: tuple, form: str, pitch, rise_m, ridge_deg, most_rise_m,
          widest_m) -> Optional[dict]:
    got = squared(list(ring))
    if got is None:
        return None
    turn, corners = got
    rects = rectangles(corners)
    if not rects:
        return None
    if form == "gable":
        # A bearing is clockwise from north; the axes are turned by `turn`
        # against the clock from east.
        ridge = None if ridge_deg is None else \
            math.pi / 2 - math.radians(float(ridge_deg)) - turn
        parts = gabled(rects, ridge)
    else:
        parts = [(r, frozenset()) for r in
                 sorted(rects, key=lambda r: -_half(r))]
    in_m = max(_top(r, g) for r, g in parts)
    if 2 * in_m > widest_m or in_m < 1.0:
        return None
    if pitch is None:
        if not rise_m:
            return None
        pitch = float(rise_m) / in_m
    pitch = min(float(pitch), most_rise_m / in_m)
    if pitch * in_m < 0.3:
        return None

    points, faces = _joined(_highest(parts, pitch))
    if not faces:
        return None
    c, s = math.cos(turn), math.sin(turn)

    def out_of(u, v):
        return u * c - v * s, u * s + v * c

    def place(p):
        x, y = out_of(p[0], p[1])
        return [round(x, 4), round(y, 4), round(p[2], 4)]

    shown = [place(p) for p in points]
    ends = []
    for g, at, a, b, up in _gable_walls(parts, pitch):
        mid = (a + b) / 2
        tri = [(at, a, 0.0), (at, b, 0.0), (at, mid, up)] if g[0] == "u" \
            else [(a, at, 0.0), (b, at, 0.0), (mid, at, up)]
        # Against the clock as seen from outside: a gable may rise out of
        # another part's roof, and then nothing else says which way it faces.
        if g in ("u0", "v1"):
            tri[0], tri[1] = tri[1], tri[0]
        ends.append([place(p) for p in tri])
    low = -pitch * OVERHANG_M
    eaves = []
    for au, av, bu, bv, nu, nv in _eaves(points, faces, low):
        ax, ay = out_of(au, av)
        bx, by = out_of(bu, bv)
        nx, ny = out_of(nu, nv)
        eaves.append([round(ax, 3), round(ay, 3), round(bx, 3), round(by, 3),
                      round(nx, 4), round(ny, 4)])
    return {"form": form, "rise_m": round(pitch * in_m, 2),
            "eave_m": round(low, 4), "faces": [[shown[k] for k in idx]
                                               for idx in faces],
            "ends": ends, "eaves": eaves}


# ── a part lower than the rest of the house (V5.36, F579) ────────────────────

def reach_in(wide: float, deep: float, falls) -> float:
    """How far in from its eaves the ridge of a low roof is, metres, over a box
    ``wide`` (u) by ``deep`` (v) whose roof falls to the sides ``falls``."""
    u = [s for s in falls if s[0] == "u"]
    v = [s for s in falls if s[0] == "v"]
    each = ([wide / len(u)] if u else []) + ([deep / len(v)] if v else [])
    return min(each) if each else 0.0


def slopes(box: tuple, falls: tuple, rise_m: float) -> tuple:
    """The slopes of the roof :func:`of_part` lays over ``box``, ``(a, b, c)``
    each: ``a*u + b*v + c`` over its walls' top. None where that is flat."""
    falls = tuple(s for s in _SIDES if s in falls)
    in_m = reach_in(box[2] - box[0], box[3] - box[1], falls)
    if in_m < 0.5 or rise_m < 0.2:
        return ()
    return tuple(_planes(box, rise_m / in_m, frozenset(_SIDES)
                         - frozenset(falls)).values())


@lru_cache(maxsize=512)
def of_part(box: tuple, turn: float, falls: tuple, rise_m: float,
            past: tuple, beside: tuple = ()) -> dict:
    """The roof over one low part of a house: a slope to each side it ``falls``
    to, rising ``rise_m`` over its walls, and a wall up to it at the others.

    ``box`` (u0, v0, u1, v1) is in the house's axes, turned by ``turn``.
    ``past``: for each of ``u0, u1, v0, v1``, how far the roof goes on past that
    side: out past a wall, or (less than zero) that much in under the house's
    own roof, where there is no wall. ``beside``: the roofs over other low parts,
    ``(all it lies over, its slopes)`` each, in the same axes and as high over
    this one's walls: it ends where one of those is the higher. What it gives is
    :func:`over`'s, and shared as that is."""
    falls = tuple(s for s in _SIDES if s in falls)
    in_m = reach_in(box[2] - box[0], box[3] - box[1], falls)
    if in_m < 0.5 or rise_m < 0.2:
        return {"form": "flat"}
    pitch = rise_m / in_m
    planes = _planes(box, pitch, frozenset(_SIDES) - frozenset(falls))
    u0, v0, u1, v1 = box
    o = [abs(p) for p in past]
    grown = _box(u0 - o[0], v0 - o[2], u1 + o[1], v1 + o[3])
    pieces = []
    for side, plane in planes.items():
        poly = grown
        for other, (a, b, c) in planes.items():
            if other != side:
                poly = _clip(poly, a - plane[0], b - plane[1], c - plane[2])
        left = [poly] if _area(poly) >= _SPECK_M2 else []
        for plan, slopes_ in beside:
            under = _sides_of(_box(*plan)) + [
                (a - plane[0], b - plane[1], c - plane[2])
                for a, b, c in slopes_]
            left = [q for p in left for q in _without(p, under)]
        pieces += [(q, plane) for q in left]
    points, faces = _joined(pieces)
    c, s = math.cos(turn), math.sin(turn)

    def out_of(u, v):
        return u * c - v * s, u * s + v * c

    def place(p):
        x, y = out_of(p[0], p[1])
        return [round(x, 4), round(y, 4), round(p[2], 4)]

    ends = []
    for k, side in enumerate(_SIDES):
        if side in planes or past[k] <= 0:
            continue
        at, a, b = (box[(0, 2, 1, 3)[k]],
                    *((v0, v1) if k < 2 else (u0, u1)))

        def up(t):
            u, v = (at, t) if k < 2 else (t, at)
            return max(0.0, min(p * u + q * v + r
                                for p, q, r in planes.values()))
        # Where two slopes meet over this wall it has a corner.
        rows = [((p, q, r)[1 if k < 2 else 0],
                 p * at + r if k < 2 else q * at + r)
                for p, q, r in planes.values()]
        turns = {round(t, 9) for m1, d1 in rows for m2, d2 in rows
                 if abs(m1 - m2) > 1e-9 for t in [(d2 - d1) / (m1 - m2)]
                 if m1 * t + d1 < up(t) + 1e-6}
        line = [a, *sorted(t for t in turns if a + 1e-6 < t < b - 1e-6), b]
        wall = [(a, 0.0), (b, 0.0)] + [(t, up(t)) for t in reversed(line)
                                       if up(t) > 1e-3]
        if side in ("u0", "v1"):                # against the clock from outside
            wall.reverse()
        if len(wall) >= 3:
            ends.append([place((at, t, h) if k < 2 else (t, at, h))
                         for t, h in wall])
    low = -pitch * OVERHANG_M
    eaves = []
    for au, av, bu, bv, nu, nv in _eaves(points, faces, low):
        ax, ay = out_of(au, av)
        bx, by = out_of(bu, bv)
        nx, ny = out_of(nu, nv)
        eaves.append([round(ax, 3), round(ay, 3), round(bx, 3), round(by, 3),
                      round(nx, 4), round(ny, 4)])
    shown = [place(p) for p in points]
    return {"form": "gable" if len(falls) < 3 else "hip",
            "rise_m": round(pitch * in_m, 2), "eave_m": round(low, 4),
            "faces": [[shown[k] for k in idx] for idx in faces],
            "ends": ends, "eaves": eaves}


def height_at(roof: dict, x: float, y: float) -> Optional[float]:
    """How high a roof of faces is over its walls' top at (x, y), metres, or
    ``None`` off it (the viewer's ``roofFacesAt``, held to this by a test)."""
    best = None
    for face in roof.get("faces") or []:
        n = len(face)
        mx, my, mh = (sum(p[k] for p in face) / n for k in range(3))
        for a, b in zip(face, face[1:] + face[:1]):
            det = (a[0] - mx) * (b[1] - my) - (b[0] - mx) * (a[1] - my)
            if abs(det) < 1e-12:
                continue
            s = ((x - mx) * (b[1] - my) - (b[0] - mx) * (y - my)) / det
            t = ((a[0] - mx) * (y - my) - (x - mx) * (a[1] - my)) / det
            if s >= -1e-9 and t >= -1e-9 and s + t <= 1 + 1e-9:
                h = mh + s * (a[2] - mh) + t * (b[2] - mh)
                best = h if best is None or h > best else best
    return best
