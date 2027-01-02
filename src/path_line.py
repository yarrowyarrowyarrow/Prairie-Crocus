"""
path_line.py — a path, or a driveway, drawn as a line at a width (V3.82, F291).

Design principle P2 — see docs/DESIGN_PHILOSOPHY.md.

The owner (V3.77): "I'd also add a draw as line option for the paths as the
fill area method is a bit cumbersome and unintuitive." A path was an area only:
an outline traced corner by corner, a rectangle or a circle, which is a lot of
clicks for a winding path.

The Yard tab's path now also places *as a line, along its middle*, at a width.
The line tool draws it (``mode._enter_hedgerow_mode``, with ``path_line`` in its
configuration), and :func:`store` keeps **the strip's outline as an ordinary
path area**, so the Overview's planting area, the bare-ground and mulch figures,
the 3D surface and the planner all read it with no change; the centre line and
the width are kept on the feature (``centre_line``, ``width_m``) so it can be
edited as a line later. Storing it as a line kind instead would have meant
teaching every area reader about lines, for nothing a person sees (the V3.77
plan). Joins are mitred and the ends square; a corner sharper than the mitre
limit is bevelled, and a path that crosses itself is refused, as an outline is
(``outline_check``). A driveway is drawn the same way since V5.37 (F581): a click
at the garage and one at the street, and it is as wide as one usually is.

The geometry is Qt-free plain cosLat arithmetic, as the map's.
"""

from __future__ import annotations

import math
import uuid
from typing import Optional

from src import yard_kinds
from src.projection import M_PER_DEG_LAT

#: A path's width when drawn as a line, metres: ``SHAPE_SIZE_M``'s path.
WIDTH_M = yard_kinds.SHAPE_SIZE_M["path"][1]
#: A mitred corner longer than this many half-widths is bevelled instead, or a
#: sharp turn would throw a spike far past the path.
MITRE_LIMIT = 3.0
_M_PER_DEG = M_PER_DEG_LAT


def width_of(key: str) -> float:
    """How wide a ``key`` drawn as a line starts out (m), the person's to
    change."""
    return yard_kinds.SHAPE_SIZE_M.get(key, (0.0, WIDTH_M))[1]


def _dedupe(points: list) -> list:
    out = []
    for p in points or []:
        p = (float(p[0]), float(p[1]))
        if not out or abs(p[0] - out[-1][0]) > 1e-9 or \
                abs(p[1] - out[-1][1]) > 1e-9:
            out.append(p)
    return out


def strip(points: list, width_m: float = WIDTH_M) -> Optional[list]:
    """The outline of a path ``width_m`` wide along ``points`` (``[[lat, lng],
    ...]``, its middle), as a closed ``[lng, lat]`` ring: mitred joins, square
    ends. ``None`` for fewer than two distinct points or no width."""
    pts = _dedupe(points)
    if len(pts) >= 3 and pts[0] == pts[-1]:
        pts = pts[:-1]                  # a closed line is walked as an open one
    if len(pts) < 2 or width_m <= 0:
        return None
    lat0 = sum(p[0] for p in pts) / len(pts)
    lng0 = sum(p[1] for p in pts) / len(pts)
    kx = _M_PER_DEG * (math.cos(math.radians(lat0)) or 1e-9)
    ring = [[lng0 + x / kx, lat0 + y / _M_PER_DEG] for x, y in strip_m(
        [((lng - lng0) * kx, (lat - lat0) * _M_PER_DEG) for lat, lng in pts],
        width_m)]
    return ring + [list(ring[0])]


def strip_m(xy: list, width_m: float) -> list:
    """:func:`strip` in metres, and open: along one side of the line ``xy`` and
    back along the other, so that corner ``i`` faces corner ``-1 - i``
    (``stripOf``, 02h-groundlook.js, cuts a walk's slabs by that)."""
    h = width_m / 2.0

    def normal(p, q):
        dx, dy = q[0] - p[0], q[1] - p[1]
        d = math.hypot(dx, dy) or 1e-12
        return (-dy / d, dx / d)          # the left side, looking along it

    left, right = [], []
    n = len(xy)
    for i, p in enumerate(xy):
        if i == 0 or i == n - 1:
            nx, ny = normal(xy[0], xy[1]) if i == 0 else normal(xy[-2], xy[-1])
            left.append((p[0] + h * nx, p[1] + h * ny))
            right.append((p[0] - h * nx, p[1] - h * ny))
            continue
        n1, n2 = normal(xy[i - 1], p), normal(p, xy[i + 1])
        mx, my = n1[0] + n2[0], n1[1] + n2[1]
        ml = math.hypot(mx, my)
        cos = (mx * n1[0] + my * n1[1]) / ml if ml > 1e-9 else 0.0
        if ml <= 1e-9 or cos <= 1e-9 or h / cos > MITRE_LIMIT * h:
            for nx, ny in (n1, n2):       # bevel
                left.append((p[0] + h * nx, p[1] + h * ny))
                right.append((p[0] - h * nx, p[1] - h * ny))
            continue
        s = h / cos
        left.append((p[0] + s * mx / ml, p[1] + s * my / ml))
        right.append((p[0] - s * mx / ml, p[1] - s * my / ml))
    return left + right[::-1]


def crosses_itself(ring: list) -> bool:
    """Whether the strip's outline crosses itself (a path drawn over
    itself); ``outline_check``'s rule, as an outline's."""
    from src.outline_check import crosses_itself as _crosses
    return _crosses([[p[1], p[0]] for p in ring[:-1]])


def _kind(config: dict):
    return yard_kinds.BY_KEY.get(config.get("kind") or "",
                                 yard_kinds.BY_KEY["path"])


def feature(points: list, config: dict) -> Optional[dict]:
    """A path area for the line ``points`` with the Yard tab's ``config`` (its
    surface, how deep it is laid and its width), or a driveway's where its
    ``kind`` is one; ``None`` when it has no outline or crosses itself."""
    key = _kind(config).key
    width = float(config.get("width_m") or width_of(key))
    ring = strip(points, width)
    if ring is None or crosses_itself(ring):
        return None
    props = yard_kinds.drawn_props(key, surface=config.get("surface"),
                                   depth_cm=config.get("depth_cm"))
    props.update({"shape_id": f"shape_{uuid.uuid4().hex[:12]}",
                  "label": config.get("label") or "",
                  "area_m2": round(yard_kinds.ring_area_m2(ring), 1),
                  "centre_line": [[round(float(la), 7), round(float(ln), 7)]
                                  for la, ln in _dedupe(points)],
                  "width_m": round(width, 2)})
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring]},
            "properties": props}


def store(main, points: list) -> bool:
    """The line tool finished a path (``map_events._on_hedgerow_complete``,
    inside its undo step): store it as its strip, or say why not. The map is
    drawn again from the design either way, so the line the tool left gives
    way to the path, or goes."""
    cfg = dict(getattr(main, "_hedge_config", None) or {})
    f, words = feature(points, cfg), _kind(cfg).words
    if f is not None:
        main._project.setdefault("features", []).append(f)
        main._mark_modified()
        from src.loose_ground import words_for           # V5.22, F534
        price = words_for(f)
        words = (f"{words} drawn: {f['properties']['area_m2']:.1f} m², "
                 f"{f['properties']['width_m']:g} m wide"
                 + (f". {price}" if price else ""))
    else:
        words = (f"A {words.lower()} that crosses itself is not kept: draw it "
                 "again without crossing")
    persistence = getattr(main, "_persistence", None)
    if persistence is not None:
        persistence.render_project_to_map()
    if hasattr(main, "_set_mode_label"):
        main._set_mode_label("Ready")
    main.statusBar().showMessage(words, 9000)
    return f is not None
