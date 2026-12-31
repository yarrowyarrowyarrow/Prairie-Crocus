"""
src/lot_line.py: a shrub's crown stays in its own yard (F446, V5.13).

Design principle P4 (design the trajectory, not the install day) — see
docs/DESIGN_PHILOSOPHY.md.

Found by planning four Edmonton lots and walking them in 3D: every plan stood
its big shrubs 0.2 to 0.9 m from the lot line. The tallest belong at a bed's
back, the back is the fence, and a kind was kept clear of a wall by half its
width (``exclusion.is_clear``) and of the lot line by nothing at all. Planted
as a pot nobody would see it. Grown, a chokecherry is 4.5 m across, and two
metres of it were in the neighbour's yard, through the fence.

So a tree or a shrub stands half its grown width inside the line, which is what
extension services answer when somebody asks (docs/REFERENCES.md). A bed along
a fence is often not as deep as that. Then it stands in the middle of the bed:
further in it would stand before the plants it is the back of, and hang over
the lawn instead.

The planner asks in two places: where it lays a kind's own plants
(``llm_design``, before anything is planted round them) and where the design
review adds one (``open_ground``). A stem moves, by less than the width of its
plant. Where another shrub stands in the place it would move to, it goes
elsewhere, and one of a group that finds nowhere is left out: of sixty plans
for a whole outline ten had a shrub with its stem nearly on the fence (F471).

Qt-free, and plain arithmetic: no geometry library.
"""

from __future__ import annotations

import math
from typing import Callable, Iterable, Optional

from src.projection import Projector

#: What has a crown to keep in: everything else is no wider than its spacing.
WOODY = ("tree", "shrub")
#: How finely the way in from the line is looked along, metres.
STEP_M = 0.1
#: As good as inside, metres: what a survey of a bed looks along it by, and how
#: much less room a place may have than the roomiest and still be chosen.
NEAR_M = 0.25
#: Two plants of one group stay this share of their spacing apart when one of
#: them is moved (``bed_composition.CROWD`` is the same number, for the same).
APART = 0.7
#: A crown may hang over the line by this share of its reach, where another
#: shrub stands in the way of it stepping in; with more, it is not planted.
HANG = 0.5


def reach_m(row: dict) -> float:
    """Half the grown width of a tree or a shrub, metres; 0 for anything
    else."""
    row = row or {}
    if (row.get("plant_type") or "").lower() not in WOODY:
        return 0.0
    try:
        wide = float(row.get("mature_canopy_m") or 0.0)
        if wide <= 0:
            wide = 1.5 * float(row.get("spacing_meters") or 0.0)
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, wide / 2.0)


class LotLine:
    """The outline of a yard, asked how much room there is beside it.

    ``fits(lat, lng)`` says whether a plant may stand there at all: in the bed
    it is planned into, clear of what is built."""

    def __init__(self, boundary: Iterable):
        pts = [(float(p[0]), float(p[1])) for p in boundary or [] if p]
        if len(pts) > 1 and pts[0] == pts[-1]:
            pts.pop()
        self._proj = (Projector(sum(p[0] for p in pts) / len(pts),
                                sum(p[1] for p in pts) / len(pts))
                      if len(pts) >= 3 else None)
        self._ring = ([self._proj.to_xy(la, ln) for la, ln in pts]
                      if self._proj else [])

    def __bool__(self) -> bool:
        return bool(self._ring)

    def _nearest(self, x: float, y: float) -> tuple:
        """``(distance, qx, qy)`` of the nearest place on the outline."""
        best = (float("inf"), x, y)
        for i, b in enumerate(self._ring):
            a = self._ring[i - 1]
            ex, ey = b[0] - a[0], b[1] - a[1]
            t = ((x - a[0]) * ex + (y - a[1]) * ey) / ((ex * ex + ey * ey)
                                                       or 1.0)
            t = max(0.0, min(1.0, t))
            qx, qy = a[0] + ex * t, a[1] + ey * t
            d = math.hypot(x - qx, y - qy)
            if d < best[0]:
                best = (d, qx, qy)
        return best

    def room(self, lat: float, lng: float) -> float:
        """How far a place is from the outline, metres."""
        if not self._ring:
            return float("inf")
        return self._nearest(*self._proj.to_xy(lat, lng))[0]

    def _in_from(self, x: float, y: float, reach: float,
                 fits: Callable, step: float = STEP_M) -> tuple:
        """One step: straight in from the nearest edge, until the crown is
        clear of it or in the middle of the ground it may stand in."""
        d, qx, qy = self._nearest(x, y)
        if d >= reach or d < 1e-6:
            return x, y
        ux, uy = (x - qx) / d, (y - qy) / d

        def ok(s: float) -> bool:
            return fits(*self._proj.to_latlng(qx + ux * s, qy + uy * s))

        lo = hi = d
        while lo - step > 0 and ok(lo - step):
            lo -= step
        while hi + step <= 2.0 * reach - lo and ok(hi + step):
            hi += step
        at = min(reach, max(d, (lo + hi) / 2.0))
        return qx + ux * at, qy + uy * at

    def off(self, row: dict, spots: list, fits: Callable,
            standing: Iterable = (), apart_m: float = 0.0) -> list:
        """``spots`` (lat, lng) of one kind, each moved in from the line as far
        as its crown asks and ``fits`` allows.

        ``standing``: the woody plants already in the design, and ``apart_m``
        the spacing this kind is planted at: a spot that would come too near
        one of them, or another of its own group, is tried a little to either
        side along the line. With no room there either it is left where it
        was, or left out where more than :data:`HANG` of its crown would be
        over the line and its group has another.

        The view from a drawn lawn or patio (``sight_lines``) is not asked.
        It sends the tallest shrub to the farthest corner of the lot, and a
        rule that then held it there kept two of the three metres of a pussy
        willow over the fence, for a top that stands half a metre lower
        against the sky."""
        reach = reach_m(row)
        if not self._ring or reach <= 0:
            return list(spots)
        taken = [self._proj.to_xy(la, ln) for la, ln in standing]
        least = APART * apart_m
        out = []
        for i, (lat, lng) in enumerate(spots):
            x, y = self._proj.to_xy(lat, lng)
            found, kept_out = (lat, lng), 0.0
            if fits(lat, lng) and self._nearest(x, y)[0] < reach:
                was = self._nearest(x, y)[0]
                for nx, ny in self._tries(x, y, reach, apart_m, fits):
                    room = self._nearest(nx, ny)[0]
                    if room < was + 1e-9:
                        continue
                    if any(math.hypot(nx - tx, ny - ty) < least
                           for tx, ty in taken):
                        kept_out = max(kept_out, room - was)
                        continue
                    place = self._proj.to_latlng(nx, ny)
                    if fits(*place):
                        found, kept_out = place, 0.0
                        break
                if (kept_out > NEAR_M and was < (1.0 - HANG) * reach
                        and (out or i + 1 < len(spots))):
                    continue
            taken.append(self._proj.to_xy(*found))
            out.append(found)
        return out

    def _tries(self, x, y, reach, apart_m, fits):
        """Where a stem at (x, y) could go: straight in, then the same from a
        place a little along the line to either side."""
        _d, qx, qy = self._nearest(x, y)
        d = math.hypot(x - qx, y - qy) or 1.0
        along = (-(y - qy) / d, (x - qx) / d)
        for k in (0.0, 0.25, -0.25, 0.5, -0.5, 0.75, -0.75, 1.0, -1.0):
            nx = x + along[0] * k * apart_m
            ny = y + along[1] * k * apart_m
            if k and not fits(*self._proj.to_latlng(nx, ny)):
                continue
            # Away from one edge may be nearer another, in a corner.
            for _ in range(3):
                tx, ty = self._in_from(nx, ny, reach, fits)
                if math.hypot(tx - nx, ty - ny) < STEP_M / 2:
                    break
                nx, ny = tx, ty
            yield nx, ny
            if not apart_m:
                return

    def deepest(self, row: dict, cells: Iterable, fits: Callable,
                standing: Iterable = (), apart_m: float = 0.0) -> set:
        """Of the places a group of ``row`` could be anchored at, those where
        its crown ends with the most room once it has stepped in: the deep
        part of a border that narrows, and near enough to it for the rest of
        the rules to have a choice (:data:`NEAR_M`). ``standing`` and
        ``apart_m`` as in :meth:`off`: nothing steps in to where another
        shrub stands."""
        cells, reach = list(cells), reach_m(row)
        if not self._ring or reach <= 0:
            return set(cells)
        taken = [self._proj.to_xy(la, ln) for la, ln in standing]
        least, rooms = APART * apart_m, {}
        for c in cells:
            x, y = self._proj.to_xy(c[0], c[1])
            if self._nearest(x, y)[0] < reach:
                nx, ny = self._in_from(x, y, reach, fits, NEAR_M)
                if not any(math.hypot(nx - tx, ny - ty) < least
                           for tx, ty in taken):
                    x, y = nx, ny
            rooms[c] = min(reach, self._nearest(x, y)[0])
        need = max(rooms.values(), default=0.0) - NEAR_M
        return {c for c, r in rooms.items() if r >= need}

    def holds(self, row: dict, lat: float, lng: float) -> bool:
        """Whether the crown of one of ``row`` stays inside at a place, near
        enough."""
        return self.room(lat, lng) >= reach_m(row) - NEAR_M

    def roomiest(self, row: dict, spots: list) -> list:
        """Of ``spots``, those where the crown of one of ``row`` clears the
        line; where there is none, those with the most room, near enough."""
        reach = reach_m(row)
        if not self._ring or reach <= 0 or not spots:
            return spots
        rooms = [self.room(*s[:2]) for s in spots]
        need = min(reach, max(rooms) - STEP_M)
        return [s for s, r in zip(spots, rooms) if r >= need]
