"""Where the design review plants what it adds: in open ground (F183, V2.91).

Design principle P2 — see docs/DESIGN_PHILOSOPHY.md

After the main pass has laid out a design, three follow-up steps can add plants:
the critic's repairs (:func:`src.design_critic.apply_repairs`), the goal top-up
and the wildlife top-up (:mod:`src.llm_design`). Until V2.91 each put every plant
it added on the boundary's first 6 m grid cell, its north-west corner, so in a
test design a willow, a buckbean and a sunflower stood on one point.

:class:`OpenGround` finds a spot for one plant at a time, from the plants
actually in the ground. The main pass's positioner is usually spent by then
(measured: no free anchor cell at all on a 12 x 18 m yard at full density), and
it never knew about the vines F181 seats.

* **Where a plant may go at all:** inside the boundary, clear of keep-out (the
  design's own pond or rain garden included, which the main pass places after
  its plants), and inside the drawn restoration zones when there are any. The
  main pass's rules.
* **Free ground first.** Free means every placed plant is at least half their
  two spacings away: the spacing the main pass lays its drifts at.
* **Among free spots, the ground that suits the plant** (the main pass's own
  cell score) when the terrain is known, and then the spot nearest the planting,
  so an addition joins the design instead of standing alone in a far corner.
* **In a composed plan (V3.88, ``src/bed_composition.py``) a free spot also
  leans toward the plant's depth in its bed and toward its own kind**, so what
  the review adds joins the drifts at their own height instead of standing
  alone; and the fill asks :meth:`OpenGround.grow_spot`, which grows a drift
  by one plant from its edge, the way a planted bed fills in.
* **With no free spot, the least crowded one.**
* **A vine at the foot of a tree or shrub** when one has room (F181's seats).
* **In the light the plant takes**, for the fill that makes good what the shade
  took (F448, V5.13): with ``light`` (``plan_shade.Light``) a spot the house or
  a tree already here shades more than the plant bears is passed over.

Ties go to the candidate grid's row-major order, so a design always comes out
the same way.
"""

from __future__ import annotations

import math
from typing import Callable, Optional

from src.lot_line import LotLine
from src.projection import Projector

#: The candidate grid is this fine, coarsened on a large lot so that one search
#: never weighs more than ``MAX_CANDIDATES`` spots.
STEP_M = 0.5
MAX_CANDIDATES = 2500
#: With no boundary, how far past the planted ground the search reaches (a
#: plant's own spacing when that is more).
MARGIN_M = 3.0
#: Room is counted up to this many times what a plant needs: four spacings from
#: anything, one spot is as far from the planting as another.
RATIO_CAP = 4.0
#: Among free spots: how well the ground suits the plant, then how near it is.
W_FIT = 0.75
W_NEAR = 0.25
#: A drift grows (V3.88, :meth:`OpenGround.grow_spot`) by a plant these many of
#: its spacings from one of its own, tried at ``BUD_ANGLES`` angles round each,
#: and leans to spots beside more of its own (``W_HUG``), so a mass grows round
#: rather than as a tendril.
BUD_STEPS = (1.05, 1.25)
BUD_ANGLES = 12
W_HUG = 0.15
#: A kind the plan has none of starts only where the nearest plant is this many
#: times the room the two need (:meth:`OpenGround.seed_spot`): a drift's room.
#: Started in any gap, 26 of the 27 kinds a fill started stayed one plant.
SEED_ROOM = 2.0
#: The fill's last plants go where the most room is left, and little is: by
#: then no spot is a whole spacing from every plant. A run of one kind there
#: takes the spot beside the plant before it that leaves this much of the room
#: two plants need, so the run is a clump and not a scatter (V3.88).
RUN_ROOM = 0.75


def plants_in(project) -> list:
    """``(lat, lng, plant id)`` of every plant in ``project``, read straight
    off its features: a fill asks several times a plant, and the map's list of
    them was a third of the time a full plan of a scanned yard took (V5.13)."""
    return [(f["geometry"]["coordinates"][1], f["geometry"]["coordinates"][0],
             f["properties"].get("plant_id"))
            for f in project.as_dict().get("features") or []
            if (f.get("properties") or {}).get("element_type") == "plant"
            and (f.get("geometry") or {}).get("type") == "Point"]


class OpenGround:
    """The open ground in a design, asked for one plant at a time.

    ``project`` is read on every call, so each addition sees the ones before
    it. ``keepout`` and ``fills`` are the main pass's (an ``src.exclusion``
    ``KeepOut`` or circles, and rings), ``cell_env_map`` its scored anchor
    cells, and
    ``spacing_of(plant_id)`` its centre-to-centre spacing.
    """

    def __init__(self, project, boundary=None, center=None, *,
                 keepout=None, fills=None, cell_env_map=None,
                 spacing_of: Optional[Callable[[int], float]] = None,
                 composer=None, light=None, shares=None):
        from src.exclusion import as_keepout, keepout_areas
        self._project = project
        self._poly = _polygon(boundary)
        self._line = LotLine(boundary)
        self._keepout = (as_keepout(keepout)
                         + keepout_areas(project.as_dict()))
        self._fills = [r for r in (fills or []) if r and len(r) >= 3]
        self._env = dict(cell_env_map or {})
        self._spacing_of = spacing_of or _generator_spacing
        self.composer = composer
        #: Each bed's share (``bed_shares``, F477, V5.13), or ``None``.
        self.shares = shares
        self._light = light
        self._rows: dict = {}
        self._spacings: dict = {}
        ring = self._poly[0] if self._poly else []
        if ring:
            origin = (sum(p[1] for p in ring) / len(ring),
                      sum(p[0] for p in ring) / len(ring))
        else:
            origin = tuple(center) if center else (0.0, 0.0)
        self._center = tuple(center) if center else origin
        self._proj = Projector(origin[0], origin[1])
        self._base: Optional[list] = None
        self._kept: dict = {}       # margin -> the grid's spots clear by it
        self._env_cells: Optional[dict] = None
        self._env_step = 0.0
        self._fits: dict = {}       # (plant id, scored cell) -> its score

    # ── The question ────────────────────────────────────────────────────────

    def spot_for(self, row: dict, ok: Optional[Callable] = None
                 ) -> Optional[tuple[float, float]]:
        """Where to plant one of ``row`` (a catalogue row, with its ``id``).
        ``ok(lat, lng)``, when given, turns spots down, and then ``None``
        means none is left (:meth:`fill_spot`)."""
        placed = plants_in(self._project)
        if self.shares is not None:
            self.shares.count()
        if (row.get("plant_type") or "").lower() == "vine":
            seat = self._seat_vine(placed)
            if seat is not None:
                return seat
        own = self._spacing(row.get("id"))
        cands = self._clear(self._grid(placed, own), own)
        # A crown stays inside the lot line (F446, V5.13).
        cands = self._line.roomiest(row, cands)
        cands = [c for c in cands if self._lit(row, *c)] or cands
        if ok is not None:
            cands = [c for c in cands if ok(*c)]
            if not cands:
                return None
        if not cands:
            return self._center
        near = self._neighbours(placed, own)
        plant = dict(row, _uses=_uses_of(row))
        lean = (self.composer.leaning(row, placed, own)
                if self.composer is not None else None)
        best, best_key = cands[0], None
        for la, ln in cands:
            x, y = self._proj.to_xy(la, ln)
            room = _room(x, y, near)
            if room < 1.0 and best_key is not None and best_key[0]:
                continue                    # a free spot is found already
            fit = self._fit(plant, x, y)
            if room >= 1.0:
                key = (1, W_FIT * fit + W_NEAR / min(room, RATIO_CAP)
                       + (lean(la, ln) if lean is not None else 0.0))
            else:
                key = (0, room + 1e-3 * fit)
            if best_key is None or key > best_key:
                best, best_key = (la, ln), key
        return best

    def fill_spot(self, row: dict) -> Optional[tuple[float, float]]:
        """:meth:`spot_for` for the fill's own fillers: in a composed plan
        (V3.88) the best spot that is not ``Composer.misplaced`` for ``row``,
        ``None`` where none is left, and beside the plant before it while
        the fill adds a run of one kind (``Composer.run``), so a run is a
        clump; a new run starts beside a drift of its kind where one leaves
        :data:`RUN_ROOM`. Asked for its one best spot and then refused it,
        the fill asked again for the same spot until it gave up: a 6 x 3 m
        bed stopped at 60% cover with ground at every depth open. Sent each
        to the most open spot, half to four fifths of these plants stood
        alone; starting each run there, a fifth to a half still did."""
        comp = self.composer
        if comp is None:
            return self.spot_for(row, ok=lambda la, ln: self._lit(row, la, ln))

        def refuse(la: float, ln: float) -> bool:
            return comp.misplaced(row, la, ln) or not self._lit(row, la, ln)

        placed, pid = plants_in(self._project), row.get("id")
        # A run goes on beside its last plant, a new one beside its kind.
        around = (placed[-1:] if placed and placed[-1][2] == pid
                  else [p for p in placed if p[2] == pid])
        if around:
            spot = self._bud(row, [self._proj.to_xy(la, ln)
                                   for la, ln, _ in around], refuse,
                             room_min=RUN_ROOM)
            if spot is not None:
                return spot
        return self.spot_for(row, ok=lambda la, ln: not refuse(la, ln))

    def grow_spot(self, row: dict) -> Optional[tuple[float, float]]:
        """In a composed plan (V3.88, ``src/bed_composition.py``): where a
        drift of ``row`` grows by one plant: beside one of its own at its
        spacing, in open ground, nearest the depth in the bed it belongs at
        and only within reach of it (``Composer.astray``), so a drift seeded
        at the wrong depth is not grown there. ``None`` when no plant of it
        has such ground beside it. A kind with no plant yet is started where
        a drift of it has room (:meth:`seed_spot`); one of the kinds that
        knit the last gaps (``Composer.matrix``) is otherwise put in the gap
        :meth:`spot_for` finds, which leans to its depth and its own kind,
        where that is within reach of its depth."""
        comp, pid = self.composer, row.get("id")
        if comp is None:
            return None
        mine = [self._proj.to_xy(la, ln)
                for la, ln, p in plants_in(self._project) if p == pid]
        knit = pid in comp.matrix
        if not mine:
            return self.seed_spot(row) or (self._knit(row) if knit else None)
        best = self._bud(row, mine, lambda la, ln: (
            comp.astray(row, la, ln) or not self._lit(row, la, ln)))
        return best if best is not None or not knit else self._knit(row)

    def _bud(self, row: dict, around: list, refuse: Callable,
             room_min: float = 1.0) -> Optional[tuple[float, float]]:
        """The best open spot beside one of ``around`` (plants of ``row``,
        as metres) at ``row``'s spacing, inside, in the fill zones, clear of
        keep-out and not turned down by ``refuse(lat, lng)``: nearest its
        depth in the bed, then its fit, then hugging its own kind (V3.88).
        ``room_min`` is the least room a spot may leave (:func:`_room`); below
        a whole spacing, the roomier spot wins."""
        from src.bed_composition import W_DEPTH
        from src.exclusion import is_clear
        comp, pid = self.composer, row.get("id")
        placed = plants_in(self._project)
        mine = [self._proj.to_xy(la, ln) for la, ln, p in placed if p == pid]
        own = self._spacing(pid)
        near = self._neighbours(placed, own)
        plant = dict(row, _uses=_uses_of(row))
        best, best_key = None, None
        buds = [(st * own * math.cos(2.0 * math.pi * k / BUD_ANGLES),
                 st * own * math.sin(2.0 * math.pi * k / BUD_ANGLES))
                for st in BUD_STEPS for k in range(BUD_ANGLES)]
        for x0, y0 in around:
            for dx, dy in buds:
                x, y = x0 + dx, y0 + dy
                room = _room(x, y, near)
                if room < room_min:
                    continue
                la, ln = self._proj.to_latlng(x, y)
                depth = comp.fit(row, la, ln)
                if refuse(la, ln) or not (
                        self._inside(la, ln) and self._in_fill(la, ln)
                        and (not self._keepout or is_clear(
                            la, ln, self._keepout, own / 2.0))):
                    continue
                hug = sum(1 for mx, my in mine
                          if math.hypot(mx - x, my - y) <= 1.6 * own)
                key = (min(room, 1.0),
                       W_DEPTH * (0.5 if depth is None else depth)
                       + W_FIT * self._fit(plant, x, y)
                       + W_HUG * min(hug, 3) / 3.0)
                if best_key is None or key > (best_key[0],
                                              best_key[1] + 1e-9):
                    best, best_key = (la, ln), key
        return best

    def _knit(self, row: dict) -> Optional[tuple[float, float]]:
        """:meth:`spot_for`'s gap for a kind that knits, unless it is astray
        of the kind's depth (V3.88): the gaps at each depth are its own."""
        spot = self.spot_for(row)
        return (None if self.composer.astray(row, *spot)
                or not self._lit(row, *spot) else spot)

    def seed_spot(self, row: dict) -> Optional[tuple[float, float]]:
        """Where a kind the plan has none of starts a drift (V3.88, the wide
        kinds of ``Composer.filling``): open ground :data:`SEED_ROOM` of its
        room from any plant, clear of keep-out, at its depth in the bed (not
        astray, not misplaced), the best fitting first and then the snuggest;
        ``None`` where no such ground is left."""
        from src.bed_composition import W_DEPTH
        from src.exclusion import is_clear
        comp = self.composer
        placed = plants_in(self._project)
        own = self._spacing(row.get("id"))
        near = self._neighbours(placed, own)
        plant = dict(row, _uses=_uses_of(row))
        best, best_key = None, None
        for la, ln in self._grid(placed, own):
            x, y = self._proj.to_xy(la, ln)
            room = _room(x, y, near)
            if room < SEED_ROOM or not self._lit(row, la, ln) or (
                    comp is not None and (comp.astray(row, la, ln)
                                          or comp.misplaced(row, la, ln))):
                continue
            if self._keepout and not is_clear(la, ln, self._keepout,
                                              own / 2.0):
                continue
            depth = comp.fit(row, la, ln) if comp is not None else None
            key = (W_DEPTH * (0.5 if depth is None else depth)
                   + W_FIT * self._fit(plant, x, y)
                   + W_NEAR / min(room, RATIO_CAP))
            if best_key is None or key > best_key + 1e-9:
                best, best_key = (la, ln), key
        return best

    def _lit(self, row: dict, lat: float, lng: float) -> bool:
        """Whether ``row`` takes the light there (no ``light``: it does), in a
        bed that is not to wait for another (:attr:`shares`)."""
        return ((self.shares is None or self.shares.wants(lat, lng, row))
                and (self._light is None or self._light.suits(row, lat, lng)))

    # ── Candidates ──────────────────────────────────────────────────────────

    def _grid(self, placed, own: float) -> list:
        """Spots a plant could be put at before keep-out: the boundary's grid
        (computed once), or with no boundary the planted ground plus a margin."""
        if self._poly:
            if self._base is None:
                self._base = self._in_fills(self._grid_over(
                    self._poly_xy_bbox(), _area_xy(self._ring_xy())))
            return self._base
        pts = [self._proj.to_xy(la, ln) for la, ln, _ in placed]
        pts.append(self._proj.to_xy(*self._center))
        m = max(MARGIN_M, own)
        bbox = (min(p[0] for p in pts) - m, min(p[1] for p in pts) - m,
                max(p[0] for p in pts) + m, max(p[1] for p in pts) + m)
        return self._in_fills(self._grid_over(
            bbox, (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])))

    def _grid_over(self, bbox, area_m2: float) -> list:
        """Row-major from the north-west, like the main pass's grid."""
        xmin, ymin, xmax, ymax = bbox
        step = max(STEP_M, math.sqrt(max(area_m2, 0.0) / MAX_CANDIDATES))
        out = []
        y = ymax - step / 2.0
        while y > ymin:
            x = xmin + step / 2.0
            while x < xmax:
                la, ln = self._proj.to_latlng(x, y)
                if self._inside(la, ln):
                    out.append((la, ln))
                x += step
            y -= step
        return out

    def _in_fills(self, cands: list) -> list:
        """Inside the drawn beds, as the main pass steers its anchors: a
        closer look where the grid has no spot in them, and never the ground
        beside them (V5.13, F467)."""
        if not self._fills:
            return cands
        from src.exclusion import open_spots
        return ([c for c in cands if self._in_fill(*c)]
                or open_spots(self._fills, self._keepout) or cands)

    def _in_fill(self, lat: float, lng: float) -> bool:
        """Inside a drawn restoration zone, when there are any."""
        if not self._fills:
            return True
        from src.geometry import point_in_ring
        return any(point_in_ring(lat, lng, r) for r in self._fills)

    def _clear(self, cands: list, own: float) -> list:
        """Clear of keep-out by half the plant's spread, else by its centre,
        else (keep-out over everything) whatever there is."""
        if not self._keepout:
            return cands
        from src.exclusion import is_clear
        # Neither the outline's grid nor the keep-out changes: asked once a
        # margin. A scanned street's houses and trees made a fill 14 seconds.
        known = self._kept if cands is self._base else {}
        for margin in (own / 2.0, 0.0):
            if margin not in known:
                known[margin] = [c for c in cands if is_clear(
                    c[0], c[1], self._keepout, margin)]
            if known[margin]:
                return known[margin]
        return cands

    def _inside(self, lat: float, lng: float) -> bool:
        if not self._poly:
            return True
        from src.geometry import point_in_polygon
        return point_in_polygon(lat, lng, self._poly)

    def _ring_xy(self) -> list:
        return [self._proj.to_xy(p[1], p[0]) for p in self._poly[0]]

    def _poly_xy_bbox(self) -> tuple:
        xy = self._ring_xy()
        return (min(p[0] for p in xy), min(p[1] for p in xy),
                max(p[0] for p in xy), max(p[1] for p in xy))

    # ── Room and fit ────────────────────────────────────────────────────────

    def _neighbours(self, placed, own: float) -> list:
        """The placed plants bucketed on grids one largest-need wide, each
        with the room it and this plant need between them: ``[(buckets,
        cell)]``, a grid for those that need up to 50 cm, one up to a metre,
        and so on. On one grid as wide as a chokecherry each spot was held
        against eighty flowers (V5.13)."""
        sizes: dict = {}
        for la, ln, pid in placed:
            need = (own + self._spacing(pid)) / 2.0
            sizes.setdefault(math.frexp(need)[1], []).append(
                (*self._proj.to_xy(la, ln), need))
        out = []
        for pts in sizes.values():
            cell, buckets = max([p[2] for p in pts] + [0.25]), {}
            for p in pts:
                buckets.setdefault((math.floor(p[0] / cell),
                                    math.floor(p[1] / cell)), []).append(p)
            out.append((buckets, cell))
        return out

    def _fit(self, plant: dict, x: float, y: float) -> float:
        """The main pass's ecological cell score at the nearest scored anchor
        cell, or a neutral 0.5 when the terrain is unknown."""
        if not self._env:
            return 0.5
        cell = self._env_near(x, y)
        if cell is None:
            return 0.5
        key = (plant.get("id"), cell)
        if key not in self._fits:
            from src.placement_score import score_cell_for_plant
            self._fits[key] = score_cell_for_plant(plant, self._env[cell])
        return self._fits[key]

    def _env_near(self, x: float, y: float) -> Optional[tuple]:
        if self._env_cells is None:
            xy = {c: self._proj.to_xy(c[0], c[1]) for c in self._env}
            pts = list(xy.values())
            gap = min((math.hypot(a[0] - b[0], a[1] - b[1])
                       for b in pts[1:] for a in pts[:1]), default=6.0)
            self._env_step = max(gap, 0.5)
            self._env_cells = {}
            for c, (cx, cy) in xy.items():
                key = (math.floor(cx / self._env_step),
                       math.floor(cy / self._env_step))
                self._env_cells.setdefault(key, []).append((cx, cy, c))
        s = self._env_step
        ix, iy = math.floor(x / s), math.floor(y / s)
        best, best_d = None, float("inf")
        for bx in range(ix - 1, ix + 2):
            for by in range(iy - 1, iy + 2):
                for cx, cy, c in self._env_cells.get((bx, by), ()):
                    d = math.hypot(cx - x, cy - y)
                    if d < best_d:
                        best, best_d = c, d
        return best

    # ── Vines ───────────────────────────────────────────────────────────────

    def _seat_vine(self, placed) -> Optional[tuple[float, float]]:
        """F181's seat at a tree or shrub's foot, counting the vines already
        on each host, or None when no host has room."""
        from src.exclusion import is_clear
        from src.vine_habit import holds_vines
        from src.vine_seating import VineSeats, crown_m_of
        seats = VineSeats(lambda la, ln: (self._inside(la, ln)
                                          and is_clear(la, ln, self._keepout)))
        vines = []
        for la, ln, pid in placed:
            row = self._row(pid)
            kind = (row.get("plant_type") or "").lower()
            if holds_vines(row):
                seats.add_host(la, ln, kind, crown_m_of(row))
            elif kind == "vine":
                vines.append((la, ln))
        if not seats.hosts:
            return None
        for la, ln in vines:
            seats.note_vine(la, ln)
        return seats.seat([(la, ln) for la, ln, _ in placed])

    # ── Catalogue lookups, once per species ─────────────────────────────────

    def _row(self, plant_id) -> dict:
        if plant_id not in self._rows:
            try:
                from src.db.plants import get_plant
                self._rows[plant_id] = get_plant(plant_id) or {}
            except Exception:  # noqa: BLE001 — a lookup must not break a design
                self._rows[plant_id] = {}
        return self._rows[plant_id]

    def _spacing(self, plant_id) -> float:
        if plant_id not in self._spacings:
            try:
                self._spacings[plant_id] = max(0.25,
                                               float(self._spacing_of(plant_id)))
            except Exception:  # noqa: BLE001
                self._spacings[plant_id] = 1.0
        return self._spacings[plant_id]


def _room(x: float, y: float, near: list) -> float:
    """How many times over the nearest placed plant leaves this spot the room
    the two of them need; ``RATIO_CAP`` when nothing is that near. ``near`` as
    :meth:`OpenGround._neighbours` gives it.

    Searched ring by ring out from the spot's bucket: once rings ``0..r`` are
    done, anything left is at least ``r`` cells away, and no pair needs more
    than a cell, so a best of ``r`` or less cannot be beaten."""
    best = RATIO_CAP
    for buckets, cell in near:
        ix, iy, r = math.floor(x / cell), math.floor(y / cell), 0
        while True:
            for dx, dy in _RINGS[r]:
                for px, py, need in buckets.get((ix + dx, iy + dy), ()):
                    q = math.hypot(px - x, py - y) / need
                    if q < best:
                        best = q
            if best <= r:
                break
            r += 1
    return best


#: The buckets ``r`` out from one, for ``r`` up to :data:`RATIO_CAP`.
_RINGS = [[(dx, dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1)
           if max(abs(dx), abs(dy)) == r] for r in range(int(RATIO_CAP) + 1)]


def _polygon(boundary) -> Optional[list]:
    """A ``(lat, lng)`` boundary as a GeoJSON polygon, or None."""
    pts = [p for p in (boundary or [])
           if isinstance(p, (list, tuple)) and len(p) >= 2]
    if len(pts) < 3:
        return None
    ring = [[float(p[1]), float(p[0])] for p in pts]
    if ring[0] != ring[-1]:
        ring.append(ring[0])
    return [ring]


def _area_xy(ring: list) -> float:
    n = len(ring)
    twice = sum(ring[i][0] * ring[(i + 1) % n][1]
                - ring[(i + 1) % n][0] * ring[i][1] for i in range(n))
    return abs(twice) / 2.0


def _uses_of(row: dict) -> set:
    """The use tags the cell score reads (``_uses``), from the row."""
    if isinstance(row.get("_uses"), (set, frozenset)):
        return set(row["_uses"])
    return {u.strip() for u in (row.get("permaculture_uses") or "").split(",")
            if u.strip()}


def _generator_spacing(plant_id) -> float:
    """The main pass's spacing, so "room" means the same thing to both."""
    from src.llm_design import _plant_spacing_m
    return _plant_spacing_m(plant_id)
