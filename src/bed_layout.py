"""
bed_layout.py — beds for a yard that has none (F567, V5.29).

Design principle P1 — see docs/DESIGN_PHILOSOPHY.md.

Asked for a plan with no bed drawn, Plan My Yard stood its plants straight in
the lawn, over most of the outline: "like weeds", the use test said of it, in 3D
and on the ground, and of the same plants in beds that they made a garden. This
lays the beds first, and the plan is then made for them as for any bed a person
drew. (A line drawn afterwards round a plan's own groups was tried on real lots:
it took in two thirds of the yard, in up to nine ragged pieces.)

**One rule makes every bed.** Whatever a bed can lean on draws the ground beside
it: a lot line away from the street, a fence, the wall of the house the street
sees, a shed, a tree. Whatever has to stay open holds it off: the street, the way
to the front door, the gap beside a wall. A bed is the ground that is drawn the
hardest, as much of it as was asked for. So a corner comes out deep and a long
straight fence shallow, and the edge is one curve a mower can follow; and more
bed is the same beds, deeper.

Then what a person has to live with: no bed too narrow to plant in rows of two
heights, no strip of lawn too narrow to mow, a metre of grass along the street
(the neat edge: ``street_band``, ``cues_to_care``), room to walk round the house,
and no piece of the yard shut off from the rest.

**What it cannot know** is what nobody has drawn: a gate, a side door, a
driveway (which has been a kind to draw since V5.37, and is kept off). So nothing
here is kept by itself: ``bed_preview_flow`` shows the beds on the map, over the
satellite picture, and a person says which to keep. Where the
front door is and the garage's it supposes as the 3D does
(``scene_parts.doors_of``, V5.36), and leaves the way to each open.

:class:`Yard` reads a design once; :meth:`Yard.lay` answers for any share of it
and any variant, the same every time it is asked. Needs shapely (which brings
numpy). Qt-free.
"""

from __future__ import annotations

import copy
import math
import random
from typing import NamedTuple, Optional

from src import yard_kinds

# ── How much ──────────────────────────────────────────────────────────────

#: The share of a yard's open ground that is laid as bed when nobody has said,
#: and the most it goes to: half the lawn (Tallamy asks for half; a yard with
#: more bed than that has no lawn left to walk on).
SHARE, MOST = 0.30, 0.50
#: The most ground at :data:`SHARE`, m², and in proportion at another: about
#: what a plan's 300 plants fill (``planting_rules.MAX_GENERATED_PLANTS``), and
#: more than most people weed in a first summer.
MOST_M2 = 110.0
#: What *Bigger* and *Smaller* change the share by, and the least laid, m².
STEP, LEAST_M2 = 1.35, 5.0

# ── What a bed is ─────────────────────────────────────────────────────────

#: No bed is narrower than this, metres: a low plant before a taller one.
NARROWEST_M = 1.3
#: Nor smaller than this, m², nor than this share of all that is laid: three
#: beds of a yard and not six.
SMALLEST_M2, SMALLEST = 5.0, 0.20
#: No lawn is narrower than this between two beds: two passes of a mower.
LAWN_M = 2.4
#: A nook that no mower turns in goes to the bed when it is up to this size, and
#: so does a pocket of lawn with a bed on every side, m².
NOOK_M2, POCKET_M2 = 4.0, 9.0
#: A corner sharper than some 60° is blunted, in a bed (nothing fits in it) and
#: in the lawn (nothing turns in it): how far a corner may stand out past the
#: widest circle that fits in it, in that circle's radii (1 / sin of half the
#: angle); and for a square one.
SHARP, SQUARE = 2.0, 1.45
#: The end of a bed that stands free is rounded to this, metres.
END_M = 0.8
#: Ground narrower than this is a way through and never a bed, metres.
PASSAGE_M = 3.0
#: An outline with no house in it, and no more ground than this (m²) or no wider
#: than this (metres), is a bed already: nobody keeps a lawn in it.
WHOLE_M2, WHOLE_M = 28.0, 3.4

# ── What is kept open ─────────────────────────────────────────────────────

#: Mown, along the street; walked, round the house but for the wall the street
#: sees; and either side of the line to the front door. Metres.
STREET_M, WALK_M, DOOR_M = 1.0, 1.2, 0.9
#: Before a door that is drawn: this far out. And what a car needs past either
#: side of a garage's door.
DOORSTEP_M, DRIVE_M = 3.0, 0.3
#: A path that ends this near a front door comes to it: at the edge of a porch.
PORCH_M = 3.2
#: What a person with a mower gets through, and the way cut in a bed that shuts
#: off a piece of the yard, metres. A cut that makes two beds of one is taken
#: only when it saves this much bed, m².
THROUGH_M, GATE_M, ONE_BED_M2 = 0.9, 1.1, 2.0

# ── What draws and what holds off ─────────────────────────────────────────

#: How far the pull of an edge reaches, metres, in a small yard and a big one:
#: at this distance from a long straight fence it is half of what it is at it.
REACH_M = (1.9, 3.0)
#: Each metre of an edge by what it is. A push is less than nothing.
LOT, FRONT_WALL, BUILDING = 1.0, 0.9, 0.55
STREET, DOOR_WAY, WAY, CUT = -0.55, -0.35, -0.45, -0.45
#: A tree already there, as so many metres of fence standing at its trunk: one
#: near a bed is taken in, and one alone in the lawn stays alone.
TREE = 1.6
#: The pull of the lot line rises and falls along it by this much, a wave about
#: every so many metres, so that a border is not a strip of one width.
WAVE, WAVE_M = 0.6, 22.0
#: And by this much from one side of the yard to the other, in *Other beds*.
SIDES = 0.45
#: An outline over this, m², is an acreage, whose fence is too far off to lean
#: a first bed on: its beds are within so many metres of the house, at the
#: house's corners (this much of each wall, up to so many metres), with the
#: middle of a wall left for its doors.
ACREAGE_M2, NEAR_M, CORNER, CORNER_M = 2500.0, 15.0, 0.3, 4.0
#: A yard with less of it than this open beside a lawn that is drawn has its
#: beds laid in the lawn.
SOME_OPEN = 0.15
#: A spruce this much of whose ground a bed has is taken in whole.
TAKEN_IN = 0.4

#: The grid the pull is worked out on: this fine, metres, or as many spots.
CELL_M, CELLS = 0.25, 24_000
#: From one spot of a grid to those beside it.
_ROUND = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]


class Layout(NamedTuple):
    """Beds laid in a yard, in metres (:meth:`Yard.ring` puts them on the
    map)."""
    beds: list                      #: shapely polygons, west to east
    share: float                    #: of the yard, as asked
    variant: int = 0
    whole: bool = False             #: the outline is one bed: no lawn is kept

    @property
    def m2(self) -> float:
        return float(sum(b.area for b in self.beds))


class Yard:
    """The ground beds can be laid on (:meth:`read`), in metres."""

    def __init__(self, proj, *, open_, lawns_m2, room, walked, paved, solid,
                 bare, edges, toward, whole, beds):
        self.proj = proj
        self.beds = beds                #: those it has already
        self.open = open_               #: the yard asked for, and nothing on it
        self.m2 = float(open_.area) + lawns_m2      #: with the lawn to be kept
        self.room = room                #: where a bed can be
        self.whole = whole
        self._ground = walked           #: all of the outline a person can walk
        self._paved = paved             #: and what of it is paved
        self._solid = solid             #: what a bed can stand square against
        self._bare = bare               #: conifers' crowns, one by one
        self._edges = edges             #: [(line, pull a metre, along or None)]
        self._toward = toward           #: the way to the street
        self._box = room.bounds         #: what the pull is worked out over
        self._fields: dict = {}

    # ── Reading a design ─────────────────────────────────────────────────

    @classmethod
    def read(cls, project: dict, *, setting: str = "",
             street: str = "") -> Optional["Yard"]:
        """The ground of ``project`` that has room for beds, on the side of the
        house ``setting`` names (``"front"``, ``"back"``, else both), ``street``
        being the side of the street as told. ``None`` with no outline, no open
        ground, an acreage with no house to lay them by, no room left beside the
        beds it has, or no shapely."""
        try:
            from shapely.geometry import LineString, Polygon
            from shapely.ops import unary_union
        except ImportError:
            return None
        from src import exclusion, frontage
        from src.projection import Projector
        ring = frontage.boundary_ring(project)
        if len(ring) < 3:
            return None
        proj = Projector.for_positions([(p[1], p[0]) for p in ring])

        def shape(r):
            return _valid(Polygon([proj.to_xy(p[1], p[0]) for p in r]))
        given = lot = _biggest(shape(ring))
        if lot is None or lot.area < LEAST_M2:
            return None
        feats = [f for f in project.get("features") or []
                 if (f.get("properties") or {}).get("element_type") != "plant"]
        stand = _Standing(feats, proj, lot, shape)
        stand.ruled = _ruled(project, proj, street) if stand.built.area else []
        house = stand.house
        if lot.area > ACREAGE_M2:
            if house is None:
                return None
            lot = _biggest(lot.intersection(house.buffer(NEAR_M))) or lot
        front = frontage.frontage_for_project(project, told=street)
        toward = math.radians(front.bearing)
        toward = (math.sin(toward), math.cos(toward))

        def parted(keep):
            """``(the ground, the part asked for, the line that parts it)``
            with ``keep`` kept out of."""
            ground = lot.difference(unary_union([stand.built, keep] + [
                line.buffer(0.05) for line in stand.lines]))
            wide = _where_wide(ground, PASSAGE_M, SQUARE)
            if wide.area < 0.5 * ground.area:   # narrow all over: a boulevard
                wide = ground
            return (ground, *side(wide))

        def side(shape):
            if house is None or setting not in ("front", "back"):
                return shape, None
            return _side_of(shape, house, toward, setting == "front")
        ground, part, cut = parted(stand.keep.union(stand.lawns))
        lawns_m2 = 0.0
        if stand.lawns.area:
            # A yard drawn whole as lawn is where beds go; a lawn that leaves
            # other ground open is one to keep, and the yard is still as big.
            without = parted(stand.keep)
            if part.area < SOME_OPEN * without[1].area:
                ground, part, cut = without
            else:
                lawns_m2 = max(0.0, float(without[1].area - part.area))
        if part.area < LEAST_M2:
            return None

        edges = _Edges(stand, lot, given, toward, front.bearing)
        ways = _opened(unary_union([shape(r) for r in exclusion.way_rings(
            [ring], feats)]), 0.3) if stand.built.area else Polygon()
        whole = (house is None and lot is given and not stand.beds
                 and (ground.area < WHOLE_M2
                      or ground.buffer(-WHOLE_M / 2.0).is_empty))
        room = part if whole else part.difference(unary_union(
            [ways, stand.apart] + edges.kept_open))
        if room.area < LEAST_M2:
            return None
        lines = edges.lines + [(ln, WAY, None) for ln in _outlines(ways)]
        if cut is not None:
            lines += [(ln, CUT, None) for ln in _lines(cut.intersection(part))]
        lines += [(LineString([at, at]), TREE, None) for at in stand.trees]
        solid = [given.buffer(6.0, join_style=2).difference(given),
                 stand.built, stand.keep]
        return cls(proj, open_=part, lawns_m2=lawns_m2, room=room,
                   walked=stand.walked, paved=stand.paved,
                   solid=unary_union(solid), bare=stand.bare, edges=lines,
                   toward=toward, whole=whole,
                   beds=[b for b in stand.beds
                         if side(b)[0].area > 0.5 * b.area])

    def less(self, beds: list) -> "Yard":
        """This yard with those ``beds`` left out: nothing is laid there, nor
        nearer than a lawn is wide."""
        from shapely.ops import unary_union
        yard = copy.copy(self)
        yard.room = self.room.difference(unary_union(
            [b.buffer(LAWN_M, 8) for b in beds])) if beds else self.room
        return yard

    # ── Laying ───────────────────────────────────────────────────────────

    def wanted(self, share: float = SHARE) -> float:
        """How much bed a ``share`` of the yard is, m²: never more than there
        is room for with a lawn beside it, nor than leaves :data:`MOST` of the
        yard in beds, those it has counted."""
        share = max(0.0, min(MOST, share))
        most = MOST * self.m2 - sum(b.area for b in self.beds)
        return max(LEAST_M2, min(
            share * self.m2, MOST_M2 * share / SHARE, most,
            0.9 * float(self.room.area)))

    def lay(self, share: float = SHARE, variant: int = 0) -> Layout:
        """The beds: about :meth:`wanted` of ground a plan can plant."""
        if self.whole:
            return Layout([_plain(p) for p in _polygons(self.room, 1.0)],
                          share, variant, True)
        want, best = self.wanted(share), None
        least = max(SMALLEST_M2, SMALLEST * want)
        for level, said in self._levels(want, variant):
            beds = self._beds(level, variant, least)
            got = sum(b.area - sum(b.intersection(c).area for c in self._bare)
                      for b in beds)
            said(got)
            if best is None or abs(got - want) < abs(best[0] - want):
                best = (got, beds)
        beds = [_plain(b) for b in (best[1] if best else [])]
        beds.sort(key=lambda b: b.centroid.x)
        return Layout(beds, share, variant)

    def _levels(self, want: float, variant: int):
        """The pull at which the ground drawn as hard is ``want`` m² of bed,
        closing in on it: each with a word to say what it gave."""
        from shapely import contains_xy
        np = _np()
        field, xs, ys, cell = self._field(variant)
        inside = field[contains_xy(self.room, *np.meshgrid(xs, ys))]
        inside.sort()
        spots, lo, hi = want / cell ** 2, 0.0, float(len(inside))
        for _ in range(8):
            if hi - lo < 4.0:
                return
            said: list = []
            yield (float(inside[-1 - min(len(inside) - 1, int(spots))]),
                   said.append)
            got = max(said[0], 0.2 * want)
            if abs(got - want) < 0.05 * want:
                return
            lo, hi = (lo, spots) if got > want else (spots, hi)
            spots *= want / got
            if not lo < spots < hi:
                spots = (lo + hi) / 2.0

    def _field(self, variant: int) -> tuple:
        """``(pull, xs, ys, cell)`` over the yard."""
        if variant in self._fields:
            return self._fields[variant]
        np = _np()
        x0, y0, x1, y1 = self._box
        x0, y0, x1, y1 = x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0
        cell = max(CELL_M, math.sqrt((x1 - x0) * (y1 - y0) / CELLS))
        xs, ys = np.arange(x0, x1, cell), np.arange(y0, y1, cell)
        gx, gy = np.meshgrid(xs, ys)
        reach = max(REACH_M[0], min(REACH_M[1], 0.22 * math.sqrt(
            self.open.area)))
        wave = _wave(variant, max((e[2] or 0.0 for e in self._edges),
                                  default=0.0))
        out = np.zeros_like(gx)
        for line, pull, along in self._edges:
            for (x, y), metres, at in _spots(line, 2.0 * cell):
                w = pull * metres * (1.0 if along is None
                                     else wave(along + at))
                r2 = (gx - x) ** 2 + (gy - y) ** 2
                out += w * (1.0 + r2 / reach ** 2) ** -1.5
        self._fields[variant] = (out / (2.0 * reach), xs, ys, cell)
        return self._fields[variant]

    def _beds(self, level: float, variant: int, least: float) -> list:
        """The ground drawn at least as hard as ``level``, as beds of
        ``least`` m² and more."""
        from shapely.ops import unary_union
        field, xs, ys, cell = self._field(variant)
        g = _above(field, level, xs[0], ys[0], cell).simplify(
            0.04).intersection(self.room)
        for crown in self._bare:
            if g.intersection(crown).area > TAKEN_IN * crown.area:
                g = g.union(crown.intersection(self.room))
        g = self._ended(_where_wide(g, NARROWEST_M))
        lawn = self.open.difference(g)
        mown = _where_wide(lawn, LAWN_M)
        lawns = unary_union(_polygons(mown, POCKET_M2)).buffer(0.02)
        pockets = [p for p in _polygons(mown) if p.area <= POCKET_M2]
        nooks = [n for n in _polygons(lawn.difference(mown.buffer(0.02)), 0.02)
                 if n.area < NOOK_M2]
        given = [n.buffer(0.03).intersection(self.room).difference(lawns)
                 for n in pockets + nooks if n.distance(g) < 0.05]
        g = self._ended(_where_wide(unary_union([g] + given), NARROWEST_M),
                        0.3)
        g = unary_union(self._joined(_polygons(g, least), least))
        return _polygons(_no_hair(self._tips(self._let_through(g, least))),
                         least)

    def _tips(self, g):
        """``g`` with the ends of ground behind it that nobody could reach:
        the sharp corner of a lot, blunted out of the bed that fills it."""
        from shapely.ops import unary_union
        left = self._ground.difference(g)
        walked = _opened(left, THROUGH_M / 2.0).buffer(0.3)
        return unary_union([g] + [
            p.buffer(0.02).intersection(self.room) for p in _polygons(
                left.difference(walked), 0.01) if p.area < NOOK_M2 / 2.0
            and p.distance(g) < 0.05])

    def _ended(self, g, r: float = END_M):
        """``g`` with the corners that stand free rounded, and those against a
        wall or a fence left square."""
        return _no_hair(_opened(g.buffer(0.02, 2).union(self._solid),
                                r).intersection(self.room))

    def _joined(self, beds: list, least: float) -> list:
        """``beds`` with no two nearer than a lawn is wide: made one along the
        fence they both stand at, or the smaller of the two drawn back. Those
        with a way between them stay, as far apart as a person needs."""
        from shapely.geometry import LineString
        from shapely.ops import nearest_points, unary_union
        room = self.room.buffer(0.02)

        def too_near():
            inner = [b.buffer(-0.05, 2) for b in beds]     # past any hairline
            for i, a in enumerate(beds):
                for j in range(i + 1, len(beds)):
                    gap = LineString(nearest_points(inner[i], inner[j]))
                    way = gap.difference(room).length > 0.1
                    if gap.length < (GATE_M if way else LAWN_M) + 0.08:
                        return a, beds[j], gap, way
            return None
        for _ in range(12):
            pair = too_near()
            if pair is None:
                break
            a, b, gap, way = pair
            rest = [x for x in beds if x is not a and x is not b]
            both, near = unary_union([a, b]), gap.buffer(LAWN_M)
            neck = both.intersection(near).convex_hull.intersection(self.room)
            one = _where_wide(both.union(neck), NARROWEST_M)
            if (not way and one.geom_type == "Polygon"
                    and neck.difference(both).distance(self._solid) < 0.05):
                beds = rest + [one]
                continue
            a, b = sorted((a, b), key=lambda x: -x.area)
            back = a.buffer((GATE_M if way else LAWN_M) + 0.05)
            beds = rest + [a] + _polygons(self._ended(
                _where_wide(b.difference(back), NARROWEST_M)), least)
        return beds

    def _let_through(self, g, least: float):
        """``g`` with a way cut to every piece of the yard it shuts off; one no
        bigger than a nook is given to it, or left (behind a shed)."""
        if g.is_empty:
            return g
        r = THROUGH_M / 2.0
        for whole in _polygons(_opened(self._ground, r), 2.0):
            left = _polygons(_opened(whole.difference(g), r), 0.8)
            left.sort(key=lambda p: -p.area)
            for piece in left[1:]:
                if piece.area < NOOK_M2 and piece.intersection(
                        self._paved).area < 0.1:
                    g = g.union(piece.buffer(0.05).intersection(self.room))
                    continue
                gate, g = self._gate(g, piece, left[0], least)
                left[0] = left[0].union(piece).union(gate)
        return g.intersection(self.room)

    def _gate(self, g, piece, lawn, least: float) -> tuple:
        """``(the way, what is left of g)``: from ``piece`` to the ``lawn``,
        straight toward the street or along it when that costs no more bed than
        the shortest one, round a corner where one is in the way, and beside a
        bed rather than through it."""
        from shapely.geometry import LineString
        from shapely.ops import nearest_points, unary_union
        ux, uy = self._toward
        ways = [LineString(nearest_points(piece, lawn))]
        edge = piece.exterior
        for i in range(int(edge.length / 0.5)):
            x, y = edge.interpolate(0.5 * i).coords[0]
            for dx, dy in ((ux, uy), (-ux, -uy), (uy, -ux), (-uy, ux)):
                ray = LineString([(x + 0.05 * dx, y + 0.05 * dy),
                                  (x + 9.0 * dx, y + 9.0 * dy)])
                far = ray.intersection(lawn)
                if not far.is_empty:
                    ways.append(LineString(nearest_points(
                        ray.interpolate(0.0), far)))
        ground, bands = self._ground.buffer(0.05), []
        for way in ways:
            (ax, ay), (bx, by) = way.coords[0], way.coords[-1]
            d = math.dist((ax, ay), (bx, by)) or 1.0
            dx, dy = (bx - ax) / d * THROUGH_M, (by - ay) / d * THROUGH_M
            band = LineString([(ax - dx, ay - dy), (bx + dx, by + dy)]).buffer(
                GATE_M / 2.0, cap_style=2)
            clear = way.buffer(GATE_M / 2.0, cap_style=2).within(ground)
            if way is ways[0] and not clear:
                clear = (way := self._round(g, piece, lawn)) is not None
                band = way.buffer(GATE_M / 2.0) if clear else band
            if clear:
                bands.append(band)
        found = [(g.intersection(b).area, n, b)
                 for n, b in enumerate(bands or [band])]
        best = None
        for _cost, n, band in sorted(found, key=lambda f: f[:2])[:6]:
            beds = _polygons(_where_wide(g.difference(band), NARROWEST_M),
                             least)
            cost = g.area - sum(b.area for b in beds) + ONE_BED_M2 * len(beds)
            if best is None or cost < best[0] - 0.01:
                best = (cost, band, unary_union(beds))
        return best[1], best[2]

    def _round(self, g, piece, lawn):
        """The line from ``piece`` to the ``lawn`` that crosses the least of
        ``g`` and has room for a person beside every wall it passes; ``None``
        when there is no such way."""
        import heapq
        from shapely import contains_xy
        from shapely.geometry import LineString
        np, cell = _np(), CELL_M
        far = piece.distance(lawn) + 4.0
        x0, y0, x1, y1 = piece.bounds
        xs = np.arange(x0 - far, x1 + far, cell)
        ys = np.arange(y0 - far, y1 + far, cell)
        at = np.meshgrid(xs, ys)
        r = THROUGH_M / 2.0
        free = contains_xy(self._ground.buffer(0.02 - r, 4), *at)
        bed = contains_xy(g, *at)
        ends = contains_xy(lawn.buffer(0.1 - r), *at) & free
        row, col = np.nonzero(contains_xy(piece.buffer(0.1 - r), *at) & free)
        best = {(int(i), int(j)): 0.0 for i, j in zip(row, col)}
        came, heap = {}, [(0.0, at_) for at_ in sorted(best)]
        while heap:
            cost, (i, j) = heapq.heappop(heap)
            if cost > best[i, j]:
                continue
            if ends[i, j]:
                line = [(i, j)]
                while line[-1] in came:
                    line.append(came[line[-1]])
                return LineString([(xs[b], ys[a]) for a, b in line]).simplify(
                    0.15) if len(line) > 1 else None
            for di, dj in _ROUND:
                a, b = i + di, j + dj
                if not (0 <= a < len(ys) and 0 <= b < len(xs) and free[a, b]):
                    continue
                then = cost + math.hypot(di, dj) * (9.0 if bed[a, b] else 1.0)
                if then < best.get((a, b), math.inf) - 1e-9:
                    best[a, b], came[a, b] = then, (i, j)
                    heapq.heappush(heap, (then, (a, b)))
        return None

    # ── On the map ───────────────────────────────────────────────────────

    def share_of(self, spots) -> float:
        """How much of ``spots``, ``(lat, lng)``, is in the part asked for."""
        from shapely.geometry import Point
        spots = list(spots)
        here = sum(self.open.covers(Point(self.proj.to_xy(*at)))
                   for at in spots)
        return here / len(spots) if spots else 0.0

    def ring(self, bed) -> list:
        """A bed as a closed ``[[lng, lat], …]`` ring."""
        out = []
        for x, y in bed.exterior.coords:
            lat, lng = self.proj.to_latlng(x, y)
            out.append([round(lng, 8), round(lat, 8)])
        out[-1] = list(out[0])
        return out


def feature_of(ring: list, shape_id: str, label: str = "") -> dict:
    """A bed as the design keeps one a person drew
    (``map_events._on_shape_complete``): an ordinary bed, on what is lawn
    now."""
    props = yard_kinds.drawn_props("bed", now="lawn")
    props.update(shape_id=shape_id, label=label,
                 area_m2=round(yard_kinds.ring_area_m2(ring), 2))
    return {"type": "Feature", "properties": props,
            "geometry": {"type": "Polygon", "coordinates": [ring]}}


# ── What stands in a yard ─────────────────────────────────────────────────

class _Standing:
    """What a yard holds already, in metres.

    ``house``: the lot's own, in the outline or drawn up to by it; ``others``:
    every other building that touches it; ``built``: all their roofs;
    ``lines``: fences, walls and hedges; ``keep``: paths, patios, ponds and
    whatever else a plan keeps out of; ``walked``: all of it a person can walk,
    and ``paved``, what of that is paved; ``lawns``: those drawn; ``doors``:
    those drawn, and ``ruled``, those that are supposed (:func:`_ruled`);
    ``beds``: those there already, a rain garden not one; ``apart``: what a new
    one stays a little way from (a bed, a fire); ``trees``: their trunks;
    ``bare``: the crowns nothing grows under."""

    def __init__(self, feats: list, proj, lot, shape):
        from shapely.geometry import LineString, Polygon
        from shapely.ops import unary_union
        from src import exclusion, frontage
        from src.sun_shade import is_tree

        def props(f):
            return f.get("properties") or {}

        def key(f):
            return getattr(yard_kinds.kind_of(f), "key", "")

        def clear(f):
            return getattr(yard_kinds.kind_of(f), "clear_m", 0.0)

        def kept(some):
            return (exclusion.keepout_areas({"features": some}).geometry(proj)
                    or Polygon())
        roofs = [f for f in feats if yard_kinds.is_building_footprint(props(f))]
        walls = [shape(r) for r in map(yard_kinds.footprint_ring, roofs) if r]
        here = [w for w in walls if w.intersection(lot).area > 1.0]
        ring = frontage.house_of(_corners(lot), [_corners(w) for w in walls
                                                 if w.geom_type == "Polygon"])
        house = _valid(Polygon(ring)) if ring else None
        self.house = (house if house is not None and house.distance(lot) < 0.5
                      else None)
        self.others = [w for w in here if house is None or not w.equals(house)]
        self.built = unary_union(here) if here else Polygon()

        trees = [f for f in feats if is_tree(props(f))]
        rest = [f for f in feats if f not in trees and f not in roofs]
        self.keep = kept([f for f in rest if key(f) != "lawn"])
        self.lawns = kept([f for f in rest if key(f) == "lawn"
                           or yard_kinds.is_fill(f)]).difference(self.keep)

        # (A bed never shuts off the drive on a lane: the bins go out there.)
        self.paved = kept(list(filter(yard_kinds.is_laid, rest))).intersection(
            lot).difference(self.built)
        self.lines, self.doors, self.beds, apart = [], [], [], []
        for f in feats:
            geom = f.get("geometry") or {}
            at = geom.get("coordinates") or []
            if geom.get("type") == "LineString" and len(at) > 1:
                if yard_kinds.bed_edge(f) == "back":
                    self.lines.append(LineString(
                        [proj.to_xy(p[1], p[0]) for p in at]))
            elif (geom.get("type") == "Point"
                  and yard_kinds.is_door(yard_kinds.struct_id_of(props(f)))):
                self.doors.append(proj.to_xy(at[1], at[0]))
            elif geom.get("type") == "Point" and clear(f):  # a fire pit
                apart.append(_disc(*proj.to_xy(at[1], at[0]), clear(f)))
            elif yard_kinds.is_fill(f):
                beds = [shape(r) for r in yard_kinds.footprint_rings(f)]
                apart += [b.buffer(LAWN_M, 8) for b in beds]
                if not yard_kinds.own_planting_of(f):
                    self.beds += beds
        self.apart = unary_union(apart) if apart else Polygon()
        self.walked = lot.difference(unary_union(
            [self.built, self.keep.difference(self.paved)] + self.beds
            + [line.buffer(0.05) for line in self.lines]))

        self.trees, self.bare = [], []
        for f in trees:
            geom = f.get("geometry") or {}
            if geom.get("type") == "Point":
                x, y = proj.to_xy(*reversed(geom["coordinates"][:2]))
                crown = _disc(x, y, exclusion.crown_radius_m(props(f)))
            else:
                ring = yard_kinds.footprint_ring(f)
                crown = shape(ring) if ring else Polygon()
                if crown.is_empty:
                    continue
                x, y = crown.centroid.x, crown.centroid.y
            if crown.intersects(lot):
                self.trees.append((x, y))
                if not exclusion.planted_under(props(f)):
                    self.bare.append(crown.intersection(lot))

    def front(self) -> Optional[tuple]:
        """Where the front door is supposed, or ``None``."""
        from shapely.geometry import Point
        return next((d.at for d in self.ruled if d.kind == "front"
                     and self.house.distance(Point(d.at)) < 0.5), None)

    def paved_way(self, lot) -> bool:
        """Whether paving is drawn from the front door to the lot line, or from
        the house where nobody can say which wall that is in: the way in is
        known, and none has to be supposed. A drive to the garage is no way to
        the door (V5.36)."""
        from shapely.geometry import Point
        door = self.front()
        to = self.house if door is None else Point(door)
        return any(p.distance(to) < (1.0 if door is None else PORCH_M)
                   and p.distance(lot.exterior) < 1.5
                   for p in _polygons(self.keep, 0.5))


class _Edges:
    """What draws a bed and what holds it off: ``lines`` of ``(line, pull a
    metre, how far along the yard's edge it starts or None)``; and the ground
    ``kept_open``: mown along the street, walked round the house, and the way
    out of each door."""

    def __init__(self, stand: _Standing, lot, given, toward, bearing: float):
        from shapely.geometry import LineString
        from src.bed_composition import faces_toward
        from src.geometry import signed_area
        self.lines, self.kept_open, self._along = [], [], 0.0

        def sides(shape):
            """``(line, whether it faces the street)`` for each edge."""
            ring = _corners(shape)
            ccw = signed_area(ring) > 0
            for a, b in zip(ring, ring[1:] + ring[:1]):
                if math.dist(a, b) > 1e-6:
                    yield LineString([a, b]), faces_toward(a, b, ccw, bearing)
        for line, facing in sides(lot):
            if line.interpolate(0.5, normalized=True).distance(
                    given.exterior) > 0.05:
                continue                            # where an acreage was cut
            if facing:
                self.lines.append((line, STREET, None))
                self.kept_open.append(line.buffer(STREET_M, cap_style=2))
            else:
                self._draws(line, LOT)
        for line in stand.lines:
            if line.intersects(lot):
                self._draws(line, LOT)
        for wall in stand.others:
            for line in _outlines(wall):
                self._draws(line, BUILDING)
        if stand.house is not None:
            walls = list(sides(stand.house))
            if given is lot:
                self._along_the_front(stand.house, walls, toward)
            else:
                self._at_the_corners(walls)
            self._ways_out(stand, lot, toward, bearing)

    def _along_the_front(self, house, walls: list, toward) -> None:
        """The wall the street sees, and room to walk round the others."""
        from shapely.ops import unary_union
        before = unary_union([_swept(line, toward) for line, facing in walls
                              if facing] + [house]).difference(house)
        for line, facing in walls:
            # A wall that runs toward the street, before one set back from it,
            # is as much the front as the two it joins.
            if facing or line.interpolate(0.5, normalized=True).buffer(
                    0.3).intersection(before).area > 0.05:
                self._draws(line, FRONT_WALL)
        self.kept_open.append(house.buffer(WALK_M, 8).difference(
            unary_union([before, house])))

    def _at_the_corners(self, walls: list) -> None:
        """An acreage's house: the ends of every wall, its middle left open."""
        from shapely.ops import substring
        for line, _facing in walls:
            n = min(CORNER * line.length, CORNER_M)
            for a, b in ((0.0, n), (line.length - n, line.length)):
                self._draws(substring(line, a, b), FRONT_WALL)
            self.kept_open.append(substring(line, n, line.length - n).buffer(
                NEAR_M, cap_style=2))

    def _draws(self, line, pull: float) -> None:
        self.lines.append((line, pull, self._along))
        self._along += line.length

    def _ways_out(self, stand, lot, toward, bearing) -> None:
        """The way from the front door to the street, out of every door that is
        drawn, and into the garage."""
        from shapely.geometry import LineString, Point
        from src import frontage
        sides = frontage.sides_of(_corners(stand.house))
        fronts = [s for s in sides
                  if frontage.turn(s.faces, bearing) < 45.0]
        out = []
        for at in stand.doors:
            side = min(sides, key=lambda s: math.dist(s.middle, at),
                       default=None)
            if side in fronts:
                out.append((at, toward, 60.0))
            elif side is not None:
                b = math.radians(side.faces)
                out.append((at, (math.sin(b), math.cos(b)), DOORSTEP_M))
        if (fronts and not any(far > DOORSTEP_M for *_x, far in out)
                and not stand.paved_way(lot)):
            out.append((stand.front() or max(
                fronts, key=lambda s: s.length_m).middle, toward, 60.0))
        out = [(*way, DOOR_M) for way in out]
        # Down from a deck, and a step or two on (V5.42).
        out += [(d.at, d.way, d.down + DOORSTEP_M, d.width / 2.0)
                for d in stand.ruled if d.kind == "stairs"]
        # What a car comes in by, as far as the next building in its way, where
        # no drive is drawn.
        out += [(d.at, d.way, 60.0, d.width / 2.0 + DRIVE_M)
                for d in stand.ruled if d.kind == "garage"
                and not stand.paved.buffer(1.0).contains(Point(d.at))]
        for (x, y), (ux, uy), far, half in out:
            line = LineString([(x, y), (x + ux * far, y + uy * far)])
            if half > DOOR_M:
                line = min(_lines(LineString(
                    [(x + ux * 0.2, y + uy * 0.2), line.coords[1]]).difference(
                        stand.built)), key=lambda ln: math.dist(
                            ln.coords[0], (x, y)), default=line)
            self.kept_open.append(line.buffer(half, cap_style=2))
            self.lines += [(ln, DOOR_WAY, None)
                           for ln in _lines(line.intersection(lot))]


class _Door(NamedTuple):
    """A door by rule, in metres; ``way``: out of it. And a deck's stairs
    (``src/decks.py``), which come ``down`` so far out."""
    kind: str
    at: tuple
    way: tuple
    width: float
    down: float = 0.0


def _ruled(project: dict, proj, street: str) -> list:
    """The doors nobody drew, where the 3D has them (``src/scene_parts.py``)."""
    from src import scene_parts
    out = []
    for d in scene_parts.doors_of(project, street):
        b = math.radians(d["bearing"])
        out.append(_Door(d["kind"], proj.to_xy(d["lat"], d["lng"]),
                         (math.sin(b), math.cos(b)), d["width_m"],
                         d.get("run_m", 0.0)))
    return out


# ── Shapes ────────────────────────────────────────────────────────────────

def _np():
    import numpy
    return numpy


def _valid(shape):
    return shape if shape.is_valid else shape.buffer(0)


def _polygons(g, least: float = 1e-6) -> list:
    """The polygons of ``g`` over ``least`` m²."""
    if g is None or g.is_empty:
        return []
    return [p for p in getattr(g, "geoms", [g])
            if p.geom_type == "Polygon" and p.area > least]


def _biggest(g):
    return max(_polygons(g), key=lambda p: p.area, default=None)


def _lines(g) -> list:
    if g is None or g.is_empty:
        return []
    return [ln for ln in getattr(g, "geoms", [g])
            if ln.geom_type == "LineString"]


def _outlines(g) -> list:
    from shapely.geometry import LineString
    return [LineString(p.exterior.coords) for p in _polygons(g)]


def _corners(polygon) -> list:
    return list(polygon.exterior.coords)[:-1]


def _disc(x: float, y: float, r: float):
    from shapely.geometry import Point
    return Point(x, y).buffer(r, 16)


def _opened(g, r: float):
    """``g`` where a disc of radius ``r`` fits, its corners rounded to it."""
    return g.buffer(-r, 8).buffer(r, 8)


def _no_hair(g):
    """``g`` without the slivers under 8 cm that rounding leaves along a fence:
    two metres of one reached out of a bed for the next (V5.29)."""
    from shapely.ops import unary_union
    g = unary_union(_polygons(g))           # and without its loose lines
    core = g.buffer(-0.04, 4)
    return core if core.is_empty else g.intersection(core.buffer(0.12, 4))


def _where_wide(g, side: float, sharp: float = SHARP):
    """``g`` where it is ``side`` metres wide or more: its corners kept but for
    the ``sharp`` ones, a narrow neck between two wide parts let go. (By round
    buffers: GEOS's mitred ones hand back corners that are not numbers now and
    then.)"""
    from shapely.ops import unary_union
    r = side / 2.0
    core = g.buffer(-r, 6)
    if core.is_empty:
        return core
    wide, reach, cut = core.buffer(r, 6), core.buffer(sharp * r, 6), []
    # What a square corner leaves outside the circle in it is 0.21 r²: only
    # more than that can be a neck, or a corner drawn out.
    for bit in _polygons(g.difference(wide), 0.3 * r * r):
        ends = _polygons(bit.buffer(0.02, 1).intersection(wide))
        over = bit if len(ends) != 1 else bit.difference(reach)
        if over.area > 1e-3:
            cut.append(over.buffer(0.01, 1))
    if cut:
        g = g.difference(unary_union(cut))
    return unary_union([p for p in _polygons(g) if p.intersects(core)])


def _swept(line, way: tuple, far: float = 60.0):
    """The ground a straight ``line`` passes over going ``far`` metres one
    ``way``."""
    from shapely.geometry import Polygon
    a, b = line.coords[0], line.coords[-1]
    dx, dy = way[0] * far, way[1] * far
    return _valid(Polygon([a, b, (b[0] + dx, b[1] + dy),
                           (a[0] + dx, a[1] + dy)]))


def _side_of(ground, house, toward: tuple, front: bool) -> tuple:
    """``(ground, line)``: the part before or behind the house, and the line
    across the yard through its middle that parts them
    (``yard_overview.yard_parts``)."""
    from shapely.geometry import LineString
    x0, y0, x1, y1 = ground.union(house).bounds
    far = 2.0 * math.hypot(x1 - x0, y1 - y0)
    cx, cy = house.centroid.x, house.centroid.y
    px, py = -toward[1] * far, toward[0] * far
    line = LineString([(cx + px, cy + py), (cx - px, cy - py)])
    half = _swept(line, toward, far)
    part = ground.intersection(half) if front else ground.difference(half)
    return part, line


def _spots(line, step: float):
    """``((x, y), metres, how far along)`` for pieces of ``line``."""
    if line.length < 1e-6:                          # a tree's trunk
        yield line.coords[0], 1.0, 0.0
        return
    n = max(1, int(round(line.length / step)))
    for i in range(n):
        at = (i + 0.5) * line.length / n
        yield line.interpolate(at).coords[0], line.length / n, at


def _wave(variant: int, around: float):
    """How the pull of the yard's edge rises and falls along it."""
    rng = random.Random(1000 + variant)
    a, b, c = (rng.uniform(0.0, 2.0 * math.pi) for _ in range(3))
    around = max(around, 1.0)
    n = max(2, round(around / WAVE_M))

    def at(s: float) -> float:
        t = 2.0 * math.pi * s / around
        return (1.0 + WAVE * (0.65 * math.sin(n * t + a)
                              + 0.35 * math.sin((n + 1) * t + b))
                + (SIDES * math.sin(t + c) if variant else 0.0))
    return at


def _above(field, level: float, x0: float, y0: float, cell: float):
    """The ground where ``field`` is at least ``level``, as one shape."""
    from shapely.geometry import LineString, Polygon
    from shapely.ops import polygonize, unary_union
    from src.city_ground import _segments
    from src.geometry import join_lines
    rows, cols = field.shape
    lines = [LineString([(x0 + (c - 1.0) * cell, y0 + (r - 1.0) * cell)
                         for r, c in line])
             for line in join_lines(_segments(
                 _np().pad(field, 1, constant_values=-99.0), level))
             if len(line) > 3]
    keep = []
    for face in polygonize(unary_union(lines)) if lines else ():
        at = face.representative_point()
        r = min(max((at.y - y0) / cell, 0.0), rows - 1.001)
        c = min(max((at.x - x0) / cell, 0.0), cols - 1.001)
        i, j = int(r), int(c)
        fr, fc = r - i, c - j
        here = ((field[i, j] * (1 - fc) + field[i, j + 1] * fc) * (1 - fr)
                + (field[i + 1, j] * (1 - fc) + field[i + 1, j + 1] * fc) * fr)
        if here >= level:
            keep.append(face)
    return unary_union(keep) if keep else Polygon()


def _plain(bed):
    """A bed as a person could have drawn it: some twenty corners, no hole (a
    shed or a spruce in it stands in it)."""
    from shapely.geometry import Polygon
    return Polygon(bed.simplify(0.06).exterior)
