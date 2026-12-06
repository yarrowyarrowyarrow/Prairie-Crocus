"""
bed_composition.py — a plan laid out with intention (V3.88, F301;
docs/plans/V3.88-plans-with-intention.md).

Design principle P13 (a native planting has to be loved to survive) — see
docs/DESIGN_PHILOSOPHY.md. Also P2: the rules are the ones a planted
community reads by, so a plan reads as grown, not scattered.

The owner: "Currently the designs lack intention." Measured on four yards
(the plan): every kind in small groups spread as far apart as the bed allowed,
the drifts laid at a random angle, the tallest flowers as often on the street
edge as at the back, two plants in five (more in an open yard) 90 cm or
taller, a third of the plants added one at a time to fill the gaps, and the
composition terms tuned for a 6 m grid, so in a bed they pushed everything
apart. What a planted bed is read by, in the sources the plan cites, is a
handful of rules, and each is one rule here:

* **A bed is seen from somewhere.** Its edges against a fence, a wall, a
  hedge, a building or a lot line (not the street's) are its back; the rest
  are its front, where a person stands: the street, a path, a patio, the lawn,
  and in a back yard the house. Every spot in a bed has a *depth*, 0 at the
  front to 1 at the back (:meth:`Composer.depth`). A bed with no back is an
  island, deepest in the middle. Ground with no front known is seen from the
  sun's side (:data:`SUN_SIDE`), so its tall plants stand at the north and
  shade none of the low ones; ground with no front even then is enclosed,
  deepest at its edges.
* **Heights rise from the front.** A kind's place is its height's rank among
  the plan's kinds (:meth:`Composer.target`): the lowest along the front, the
  tallest behind (an island's middle). A rank, so every bed has a front and a
  back whatever its plants; trees and vines keep their own rules.
* **Nothing stands in front of its place** (:meth:`Composer.forward`): a
  drift's first plant, its members, the fill and the design review's plants
  are refused a spot well in front of their depth. Behind it is allowed: a
  low plant there is the ground layer under taller ones, which Rainer & West
  run through the whole planting; but the fill puts no plant of the ground
  layer so far back that it would be hidden (:meth:`Composer.hidden`), and a
  drift grows only within reach of its depth (:meth:`Composer.astray`).
* **Tall plants are a few of many**: herbaceous plants 90 cm and taller are
  at most a fifth of a plan's plants (``plan_layers.TALL_SHARE``; the sources
  put the structure layer at about a tenth), and a meadow whose
  best-ranked flowers are all tall takes lower ones from further down the
  ranking.
* **Each kind is planted in drifts sized by what it is** (sociability, Hansen
  & Stahl): a tall plant singly or in threes, a middle one in drifts of five to
  seven, a low one in long bands of up to twelve (:func:`drift_cap`); a kind
  with plants enough for two drifts is repeated along the bed.
* **A drift runs along the bed**, its long axis following the bed's depth
  (:meth:`Composer.bearing`), so the front is a band of low plants and the
  drifts overlap as seen from the front, as Jekyll drew them.
* **Drifts meet at their edges, not on top of each other**: a member that
  would land on a plant already placed moves to its own drift's edge
  (``llm_design``, :data:`CROWD`). A mixed stand is graded too, its lowest
  plants on the side it is seen from (:data:`MINGLE`).
* **The gaps are filled by the drifts growing into them**: the fill grows the
  design's own drifts from their edges first (:meth:`Composer.growing`,
  ``open_ground.grow_spot``), starts a kind as wide as the plants left need
  only where a drift of it has room, and knits the last gaps with one such
  kind for each third of the bed's depth (:data:`MATRIX_KINDS`); the design
  review leans toward its own kind and depth (:meth:`Composer.leaning`), so
  the ground fills as masses, not as singles.

The numbers are judgements, written here, measured in the plan and the
owner's to change. :func:`measure` is how the plan measures a design.

Qt-free; needs shapely, without which :meth:`Composer.for_plan` returns None
and the plan is laid out as before.
"""

from __future__ import annotations

import math
from typing import Callable, Iterable, Optional

#: Herbaceous plants at least this tall (m, grown) are the plan's structure:
#: singly or in threes. The German mixed-planting roles put the structure
#: plants over 70 cm; the catalogue's heights are a grown plant in flower, so
#: the line is drawn a little higher.
STRUCTURE_M = 0.9
#: Below this (m) a plant is the ground layer: long bands along the front
#: (the German mixed plantings' ground-covering plants are 5 to 40 cm).
GROUND_M = 0.4
#: The most plants one drift holds, by role (Hansen & Stahl's sociability, as
#: a German planting paper quotes it: levels I and II singly or in groups of
#: three to nine, III to V in groups of ten to twenty or more around them).
DRIFT_CAP = {"structure": 3, "theme": 7, "ground": 12}
#: A bed edge this near (m) a fence, wall, hedge, building or a lot line not
#: on the street stands against it: the bed's back.
BACKDROP_M = 1.5
#: Ground with no front known (no street, house, path or lawn) is taken to be
#: seen from this side, the sun's (compass degrees): its tall plants then
#: stand at the north, where they shade none of the low ones.
SUN_SIDE = 180.0
#: Where the lowest and the tallest kinds aim, as depth (0 front, 1 back).
FRONT_DEPTH, BACK_DEPTH = 0.1, 0.9
#: How far from its depth a spot still suits a plant: its fit falls to 0 here.
DEPTH_TOLERANCE = 0.5
#: A drift's length over its width, by role: the ground layer a band along
#: the edge, a middle plant the drift ``layout`` lays, a tall one a clump.
ASPECT = {"structure": 1.6, "theme": 2.6, "ground": 4.0}
#: How far a drift's long axis may turn from the bed's run, either way.
BEARING_JITTER_DEG = 15.0
#: How strongly a plant added to the gaps leans toward its depth and toward
#: its own kind, against ``open_ground``'s fit (0.75) and nearness (0.25).
W_DEPTH, W_GROW = 0.6, 0.4
#: Its own kind counts as near within this many of its spacings, and not at
#: all past ``GROW_FAR``.
GROW_NEAR, GROW_FAR = 1.5, 4.0
#: How far in front of its depth a plant may stand, as the fit it keeps
#: there (:meth:`Composer.forward`): the fill, a growing drift and a drift's
#: anchor go no further forward than this. Behind its depth only a growing
#: drift (:meth:`Composer.astray`) and the hidden ground layer
#: (:meth:`Composer.hidden`) are refused.
MISFIT = 0.25
#: How many of one kind the fill adds in a row, by role, so it adds clumps:
#: a tall plant alone, a middle one in threes, a low one in fives.
FILL_RUN = {"structure": 1, "theme": 3, "ground": 5}
#: How many of the design's own drifts the fill grows at a time, widest
#: first (the same cover in fewer plants, ``plan_cover``'s V3.29 rule).
GROW_KINDS = 4
#: How many kinds the fill knits the last gaps with, where its drifts can grow
#: no further and the cover asked for needs wider plants than they are
#: (:meth:`Composer.filling`): one for each third of the bed's depth, each
#: knitting the gaps at its own, as Rainer & West's ground layer runs through
#: a planting. The gaps a main pass leaves are a plant wide, not a drift:
#: started there, 26 of 27 new kinds stayed one plant; scattered, a dozen
#: kinds undid a third of the layering; grown from the narrow drifts, two of
#: four plans reached the plant ceiling at 60% cover. With them, three of the
#: probe yard's eight plans (four variants, with heights and without) still
#: stop at the ceiling, at 64 to 67%: the widest plants are tall, and tall
#: plants are a fifth of a plan (the plan's table).
MATRIX_KINDS = 3
#: A mixed stand in a composed plan is graded low to tall from its front, each
#: spot's depth taken give or take this much, so its plants mingle where they
#: meet (``llm_design``).
MINGLE = 0.15
#: A drift's member is laid no nearer a plant already placed than this share
#: of the two plants' spacings (``llm_design``): drifts touch and interlock at
#: their edges, as the sources draw them, and are not laid over each other.
#: One that would be moves to its own drift's edge. 0.85 cost the front yard
#: plants and massing; 0.7 kept both (the plan's table).
CROWD = 0.7
#: Two plants of one kind are one mass within this many of their planting
#: spacing (their grown spread, never under ``MIN_SPACING_M``).
MASS_REACH, MIN_SPACING_M = 1.3, 0.5
#: The plants that keep their own rules: trees (canopy, shade), vines (at a
#: host's foot), and what grows in water.
OWN_RULES = ("tree", "vine", "aquatic", "")
#: What a bed's edges and depths are sampled at (m), coarser on big ground.
SAMPLE_M = 0.5
MAX_SAMPLES = 900
#: Edge pieces are classified at most this long (m).
PIECE_M = 1.0

_SIDES = {"north": 0.0, "east": 90.0, "south": 180.0, "west": 270.0}


def height_of(row: dict) -> float:
    try:
        return float((row or {}).get("mature_height_meters") or 0.0)
    except (TypeError, ValueError):
        return 0.0


def _type(row: dict) -> str:
    return ((row or {}).get("plant_type") or "").strip().lower()


def role_of(row: dict) -> str:
    """``structure``, ``theme`` or ``ground``: what a plant does in a bed, by
    its grown height (a shrub is always structure)."""
    if _type(row) in ("shrub", "tree"):
        return "structure"
    h = height_of(row)
    if h >= STRUCTURE_M:
        return "structure"
    if 0 < h < GROUND_M:
        return "ground"
    return "theme"


def is_tall(row: dict) -> bool:
    """A plant of the structure layer that is not woody: herbaceous and
    :data:`STRUCTURE_M` or taller (``plan_layers.TALL_SHARE`` counts them)."""
    return (_type(row) not in OWN_RULES + ("shrub",)
            and height_of(row) >= STRUCTURE_M)


def drift_cap(row: dict) -> int:
    """The most plants one drift of ``row`` holds."""
    return DRIFT_CAP[role_of(row)]


def drift_sizes(qty: int, row: dict) -> list:
    """``qty`` plants of ``row`` as drifts no bigger than its cap, as even as
    they divide (12 of a middle plant: 6 and 6, never 7 and 5)."""
    qty = max(1, int(qty or 1))
    cap = drift_cap(row)
    n = -(-qty // cap)
    base, extra = divmod(qty, n)
    return [base + (1 if i < extra else 0) for i in range(n)]


class Composer:
    """The planted ground of one plan, and where each kind belongs in it.

    Built by :meth:`for_plan`; asked by the main pass (``llm_design``), the
    open ground (``open_ground``) and the fill (``plan_cover``)."""

    def __init__(self, proj, areas: list, fronts, backs, kinds: list,
                 heights: list, views=None):
        self._proj = proj
        self._areas = areas          # [(polygon, F, B, lo, hi, kind)]
        self._fronts = fronts
        self._backs = backs
        self.kinds = kinds           # each area's: border, island, enclosed
        self._heights = sorted(heights)
        self._cache: dict = {}
        # The drawn paths, patios, decks and lawns, seen over (V3.89, F304).
        self.views = views if views else None
        self._sight: dict = {}
        # The kinds that knit the last gaps (:meth:`filling`).
        self.matrix: frozenset = frozenset()

    # ── Building ─────────────────────────────────────────────────────────

    @classmethod
    def for_plan(cls, *, boundary, fills=None, features: Iterable = (),
                 setting: str = "", street_bearing: Optional[float] = None,
                 rows: Iterable[dict] = ()) -> Optional["Composer"]:
        """The composer for a plan: ``boundary`` ``[(lat, lng)]``, ``fills``
        the beds' rings ``[[lng, lat]]`` (none: the lot is the bed),
        ``features`` the drawn ones, ``setting`` front or back,
        ``street_bearing`` toward the street when it is known (or assumed in
        a front yard), ``rows`` the plan's kinds. ``None`` without shapely or
        an outline."""
        try:
            from shapely.geometry import LineString, Polygon
            from shapely.ops import unary_union
        except ImportError:
            return None
        from src.projection import Projector
        pts = [tuple(p) for p in (boundary or []) if p]
        if len(pts) < 3:
            return None
        proj = Projector(sum(p[0] for p in pts) / len(pts),
                         sum(p[1] for p in pts) / len(pts))
        lot = [proj.to_xy(la, ln) for la, ln in pts]
        features = list(features or [])
        backs, fronts = _sources(proj, lot, features, setting, street_bearing,
                                 LineString)
        if not fronts and street_bearing is None:
            backs, fronts = _sources(proj, lot, features, setting, SUN_SIDE,
                                     LineString)
        rings = [[proj.to_xy(p[1], p[0]) for p in r]
                 for r in (fills or []) if r and len(r) >= 3]
        polys = [_valid(Polygon(r)) for r in rings] or [_valid(Polygon(lot))]
        polys = [p for p in polys if p is not None and p.area > 0.5]
        if not polys:
            return None
        back_geom = unary_union(backs) if backs else None
        front_geom = unary_union(fronts) if fronts else None
        areas, kinds = [], []
        for poly in polys:
            fp, bp = _pieces(poly, front_geom, back_geom, LineString)
            f_all = unary_union(fp + ([front_geom] if front_geom else []))
            b_all = unary_union(bp + ([back_geom] if back_geom else []))
            f_all = None if f_all.is_empty else f_all
            b_all = None if b_all.is_empty else b_all
            kind = ("island" if not bp else "border"
                    if fp or front_geom is not None else "enclosed")
            raws = [_raw(f_all, b_all, x, y) for x, y in _samples(poly)]
            lo, hi = (min(raws), max(raws)) if raws else (0.0, 1.0)
            areas.append((poly, f_all, b_all, lo, hi, kind))
            kinds.append(kind)
        heights = [height_of(r) for r in rows or ()
                   if _type(r) not in OWN_RULES and height_of(r) > 0]
        from src import sight_lines
        return cls(proj, areas, front_geom, back_geom, kinds, heights,
                   views=sight_lines.views_for(proj, features))

    # ── Depth ────────────────────────────────────────────────────────────

    def _area_at(self, x: float, y: float):
        from shapely.geometry import Point
        pt = Point(x, y)
        best, best_d = None, 1.0
        for area in self._areas:
            d = area[0].distance(pt)
            if d == 0:
                return area
            if d < best_d:
                best, best_d = area, d
        return best

    def depth(self, lat: float, lng: float) -> Optional[float]:
        """0 at the front of the bed the spot is in, 1 at its back; ``None``
        outside every bed."""
        key = (round(lat, 7), round(lng, 7))
        if key in self._cache:
            return self._cache[key]
        x, y = self._proj.to_xy(lat, lng)
        area = self._area_at(x, y)
        out = None
        if area is not None:
            _poly, f_all, b_all, lo, hi, _kind = area
            raw = _raw(f_all, b_all, x, y)
            out = (0.5 if hi - lo < 1e-9
                   else max(0.0, min(1.0, (raw - lo) / (hi - lo))))
        self._cache[key] = out
        return out

    def kind_at(self, lat: float, lng: float) -> str:
        area = self._area_at(*self._proj.to_xy(lat, lng))
        return area[5] if area is not None else ""

    def bearing(self, lat: float, lng: float) -> Optional[float]:
        """The bed's run at a spot: the compass bearing (0–180) along which
        its depth does not change. ``None`` where the depth is flat."""
        x, y = self._proj.to_xy(lat, lng)
        area = self._area_at(x, y)
        if area is None:
            return None
        _poly, f_all, b_all, _lo, _hi, _k = area
        h = SAMPLE_M
        gx = _raw(f_all, b_all, x + h, y) - _raw(f_all, b_all, x - h, y)
        gy = _raw(f_all, b_all, x, y + h) - _raw(f_all, b_all, x, y - h)
        if math.hypot(gx, gy) < 1e-6:
            return None
        # Along the isoline: (-gy, gx) as (east, north).
        return math.degrees(math.atan2(-gy, gx)) % 180.0

    # ── Where a kind belongs ─────────────────────────────────────────────

    def target(self, row: dict) -> Optional[float]:
        """The depth ``row`` belongs at: its height's rank among the plan's
        kinds, low at the front. ``None`` for a plant with rules of its own
        or no recorded height."""
        if _type(row) in OWN_RULES:
            return None
        h = height_of(row)
        if h <= 0 or not self._heights:
            return None
        import bisect
        below = bisect.bisect_left(self._heights, h)
        same = bisect.bisect_right(self._heights, h) - below
        rank = (below + 0.5 * same) / len(self._heights)
        return FRONT_DEPTH + (BACK_DEPTH - FRONT_DEPTH) * rank

    def fit(self, row: dict, lat: float, lng: float) -> Optional[float]:
        """1 where ``row``'s depth is, falling to 0 ``DEPTH_TOLERANCE`` away;
        ``None`` when either is unknown."""
        t = self.target(row)
        if t is None:
            return None
        d = self.depth(lat, lng)
        if d is None:
            return None
        return max(0.0, 1.0 - abs(d - t) / DEPTH_TOLERANCE)

    def layout_for(self, row: dict, layout: str) -> tuple:
        """``(layout, aspect)`` for one drift of ``row``: a band or a drift
        where the plan would lay a row, a ring of shrubs or a scatter; a
        tree's grid stays (trees keep their own rules). A shrub's ring had
        reached from the back of a 3 m bed to its front."""
        from src import layout as _layout
        if self.target(row) is None:
            return layout, None
        if layout in ("", _layout.ROW, _layout.SCATTER, _layout.DRIFT,
                      _layout.CIRCLE):
            return _layout.DRIFT, ASPECT[role_of(row)]
        return layout, None

    def drift_bearing(self, row: dict, lat: float, lng: float,
                      seed: int = 0) -> Optional[float]:
        """The bed's run at the drift's anchor, turned a little by ``seed``
        so two drifts are not stamped alike."""
        if self.target(row) is None:
            return None
        b = self.bearing(lat, lng)
        if b is None:
            return None
        import random
        return (b + random.Random(seed).uniform(-BEARING_JITTER_DEG,
                                                BEARING_JITTER_DEG)) % 180.0

    def why(self, row: dict, lat: float, lng: float) -> Optional[str]:
        """Where in the bed a plant stands, in words, or ``None``: only where
        the third of the bed it stands in is the third its height puts it in,
        so the words never call a 90 cm grass a little forward of its depth
        "low enough to see over"."""
        f, t = self.fit(row, lat, lng), self.target(row)
        if f is None or f < MISFIT or t is None:
            return None
        d = self.depth(lat, lng)
        part = _third(d)
        if part != _third(t):
            return None
        if part == 0 and self.views is not None:
            from src import sight_lines
            dist, noun = self.views.nearest(*self._proj.to_xy(lat, lng))
            if dist is not None and dist <= sight_lines.BESIDE_M:
                return sight_lines.beside(noun)
        return WHY[self.kind_at(lat, lng)][part]

    # ── The gaps ─────────────────────────────────────────────────────────

    def leaning(self, row: dict, placed: list,
                spacing: float) -> Optional[Callable]:
        """``(lat, lng) -> extra score`` for a plant added to the gaps: its
        depth's fit and the nearness of its own kind. ``placed`` is
        ``[(lat, lng, plant_id)]``; ``None`` when it has no depth here."""
        if self.target(row) is None:
            return None
        pid = row.get("id")
        s = max(0.2, float(spacing or 0.5))
        cell = GROW_FAR * s
        buckets: dict = {}
        for la, ln, p in placed:
            if p == pid:
                x, y = self._proj.to_xy(la, ln)
                key = (math.floor(x / cell), math.floor(y / cell))
                buckets.setdefault(key, []).append((x, y))

        def near(x, y) -> float:
            if not buckets:
                return 0.0
            bx, by = math.floor(x / cell), math.floor(y / cell)
            d = min((math.hypot(x - px, y - py)
                     for i in (-1, 0, 1) for j in (-1, 0, 1)
                     for px, py in buckets.get((bx + i, by + j), ())),
                    default=None)
            if d is None:
                return 0.0
            return max(0.0, min(1.0, (GROW_FAR * s - d)
                                / ((GROW_FAR - GROW_NEAR) * s)))

        def lean(lat: float, lng: float) -> float:
            f = self.fit(row, lat, lng)
            x, y = self._proj.to_xy(lat, lng)
            return W_DEPTH * (0.5 if f is None else f) + W_GROW * near(x, y)
        return lean

    def forward(self, row: dict, lat: float, lng: float) -> bool:
        """Whether a spot stands in front of ``row``'s depth by more than
        :data:`MISFIT` allows: the misplacement the fill, a growing drift and
        a kind's next drift refuse. Behind its depth a low plant is the
        ground layer under taller ones (Rainer & West's ground cover runs
        through the whole planting), so that is never refused. Since V3.89
        a spot is also forward of a plant taller than a person on a drawn
        path, patio, deck or lawn sees over there (:meth:`blocks_view`), so
        every step that asks this keeps the sight line (F304)."""
        t = self.target(row)
        d = self.depth(lat, lng) if t is not None else None
        if d is not None and d < t - (1.0 - MISFIT) * DEPTH_TOLERANCE:
            return True
        return t is not None and self.blocks_view(row, lat, lng)

    def blocks_view(self, row: dict, lat: float, lng: float) -> bool:
        """Whether ``row`` would stand taller than a person on a drawn path,
        patio, deck or lawn can see over (``sight_lines``, V3.89)."""
        if self.views is None or _type(row) in OWN_RULES:
            return False
        key = (round(lat, 7), round(lng, 7))
        if key not in self._sight:
            self._sight[key] = self.views.distance(
                *self._proj.to_xy(lat, lng))
        d = self._sight[key]
        from src.sight_lines import tallest
        return d is not None and height_of(row) > tallest(d) + 1e-9

    def hidden(self, row: dict, lat: float, lng: float) -> bool:
        """Whether a plant of the ground layer (under :data:`GROUND_M`) would
        stand so far behind its depth that its fit is gone
        (:data:`DEPTH_TOLERANCE`): at the back edge, behind every taller plant
        in the bed. Nearer its depth it runs under taller plants, which is
        the ground layer, and allowed. A middle plant at the back still shows
        over its neighbours; refusing it there too cost the back yard's fill
        a quarter of its plants and three points of cover (the plan)."""
        t = self.target(row)
        if t is None or role_of(row) != "ground":
            return False
        d = self.depth(lat, lng)
        return d is not None and d - t >= DEPTH_TOLERANCE

    def misplaced(self, row: dict, lat: float, lng: float) -> bool:
        """:meth:`forward` or :meth:`hidden`: a spot ``row`` is not put at."""
        return self.forward(row, lat, lng) or self.hidden(row, lat, lng)

    def astray(self, row: dict, lat: float, lng: float) -> bool:
        """Whether a spot is outside ``row``'s depth band on either side (its
        fit under :data:`MISFIT`): where a growing drift does not grow. The
        fill had grown three crocuses a seeded community put at the back of
        the yard into a band of 41 along the back edge."""
        f = self.fit(row, lat, lng)
        return f is not None and f < MISFIT

    def growing(self, project, get_plant: Callable, min_spread: float,
                types: Iterable[str] = (), step: int = 0,
                fits: Optional[Callable] = None, extra: list = (),
                floor: Optional[float] = None) -> list:
        """The kinds the fill grows: the design's own drifts
        (``plan_layers.MIN_DRIFT`` plants or more) of plants with a depth
        here, of ``types`` (the fill's herbaceous layers), spreading at least
        ``min_spread``, not needing standing water and with room (``fits``:
        the plan's grass and tall shares), ``GROW_KINDS`` at a time, the
        widest first (``step`` is how many times the wider ones could grow no
        further), then ``extra`` (:meth:`filling`'s kinds, each started where
        it belongs and grown from there, the :attr:`matrix` kinds last), then
        the drifts narrower than ``min_spread`` down to ``floor``; ``[]`` past
        the last."""
        from src.plan_layers import MIN_DRIFT
        from src.yard_overview import canopy_m
        from src.zoning import needs_standing_water
        counts: dict = {}
        for p in project.placed_plants:
            counts[p.get("plant_id")] = counts.get(p.get("plant_id"), 0) + 1
        least = min_spread if floor is None else min(floor, min_spread)
        out = []
        for pid, n in sorted(counts.items(), key=lambda kv: -kv[1]):
            row = get_plant(pid) or {}
            if (n >= MIN_DRIFT and self.target(row) is not None
                    and (not types or _type(row) in types)
                    and canopy_m(row) >= least
                    and not needs_standing_water(row)
                    and (fits is None or fits(row))):
                out.append(row)
        out = sorted(out, key=lambda r: -canopy_m(r))
        wide = [r for r in out if canopy_m(r) >= min_spread]
        ids = {r.get("id") for r in out}
        new = [r for r in extra if r.get("id") not in ids]
        # The kinds that knit the gaps last, together, so they take turns.
        wide += sorted(new, key=lambda r: r.get("id") in self.matrix)
        wide += [r for r in out if canopy_m(r) < min_spread]
        return wide[step * GROW_KINDS:(step + 1) * GROW_KINDS]

    def filling(self, project, pool: list, get_plant: Callable, short: float,
                area_m2: float, left: int, floor: float,
                types: Iterable[str] = (),
                fits: Optional[Callable] = None) -> tuple:
        """``(need, wide, grow)`` for the fill: ``need`` the grown spread its
        plants need, on average, to cover ``short`` (a share) more of
        ``area_m2`` with the ``left`` plants the plan's ceiling leaves (never
        under ``floor``); ``wide`` the kinds that wide, of ``types``, with
        room (``fits``), needing no standing water and not recorded as an
        aggressive runner (the rain garden's rule): the design's own, most
        numerous first, then the whole ranked ``pool``'s in its order;
        and ``grow`` the kinds it grows first (:meth:`growing`: its drifts
        ``need`` wide, then ``wide``, then its narrower drifts down to
        ``floor``). Grown from 60 cm asters, a plan's fill
        had reached the plant ceiling at 59% cover where the person asked for
        70%; the German mixed plantings' filler plants are the same idea,
        kinds that spread to close a young planting's gaps. Each is started
        as a drift where a drift has room and grown from there; the first of
        them in each third of the bed's depth also knits the gaps there that
        no drift fits (:attr:`matrix`, ``open_ground.grow_spot``)."""
        from src.yard_overview import canopy_m
        from src.zoning import needs_standing_water
        need = floor
        if left > 0 and short > 0 and area_m2 > 0:
            need = max(floor, 2.0 * math.sqrt(short * area_m2 / left
                                              / math.pi))
        if need <= floor:
            return need, [], self.growing(project, get_plant, need, types,
                                          fits=fits)
        counts: dict = {}
        for p in project.placed_plants:
            counts[p.get("plant_id")] = counts.get(p.get("plant_id"), 0) + 1
        own = [get_plant(pid) or {} for pid, _n in
               sorted(counts.items(), key=lambda kv: -kv[1])]
        wide, seen = [], set()
        for row in own + list(pool):
            if (row.get("id") in seen or canopy_m(row) < need
                    or (types and _type(row) not in types)
                    or needs_standing_water(row)
                    or row.get("spread_habit") == "aggressive_rhizomatous"
                    or (fits is not None and not fits(row))):
                continue
            seen.add(row.get("id"))
            wide.append(row)
        knit: dict = {}
        for row in wide:
            t = self.target(row)
            if t is not None and len(knit) < MATRIX_KINDS:
                knit.setdefault(_third(t), row.get("id"))
        self.matrix = frozenset(knit.values())
        return need, wide, self.growing(project, get_plant, need, types,
                                        fits=fits, extra=wide, floor=floor)

    @staticmethod
    def run(row: dict) -> int:
        """How many of ``row`` the fill adds in a row."""
        return FILL_RUN[role_of(row)]


#: :meth:`Composer.why`'s words: by the ground's kind, front, middle, back.
def _third(depth: float) -> int:
    """0, 1 or 2: the front, middle or back third of a bed (:data:`WHY`)."""
    return 0 if depth < 0.34 else 2 if depth > 0.66 else 1


WHY = {
    "border": ("At the front of the bed, low enough to see over",
               "In the middle of the bed, between taller and lower plants",
               "Toward the back of the bed, where its height shows over "
               "lower plants"),
    "island": ("Along the bed's edge, low enough to see over",
               "Between the bed's edge and its middle",
               "In the middle of the bed, seen from all round"),
    "enclosed": ("Toward the open middle, low enough to see over",
                 "Between the open middle and the edges",
                 "Toward the yard's edges, where its height frames the "
                 "planting"),
}


# ── Geometry ─────────────────────────────────────────────────────────────

def _valid(poly):
    try:
        return poly if poly.is_valid else poly.buffer(0)
    except Exception:                                      # noqa: BLE001
        return None


def _raw(f_all, b_all, x: float, y: float) -> float:
    """Depth before it is scaled to its bed: the share of the way from the
    front to the back, or with no front how near a back, or with no back
    how far from a front."""
    from shapely.geometry import Point
    pt = Point(x, y)
    if f_all is not None and b_all is not None:
        df, db = f_all.distance(pt), b_all.distance(pt)
        return 0.5 if df + db <= 0 else df / (df + db)
    if b_all is not None:
        return -b_all.distance(pt)
    if f_all is not None:
        return f_all.distance(pt)
    return 0.0


def _samples(poly) -> list:
    from shapely.geometry import Point
    xmin, ymin, xmax, ymax = poly.bounds
    step = max(SAMPLE_M, math.sqrt(poly.area / MAX_SAMPLES))
    out = []
    y = ymin + step / 2.0
    while y < ymax:
        x = xmin + step / 2.0
        while x < xmax:
            if poly.contains(Point(x, y)):
                out.append((x, y))
            x += step
        y += step
    if not out:
        c = poly.representative_point()
        out.append((c.x, c.y))
    return out


def _pieces(poly, front_geom, back_geom, LineString) -> tuple:
    """The bed's edge in pieces at most ``PIECE_M`` long, as ``(front,
    back)``: a piece is back when a backdrop is within ``BACKDROP_M``, no
    nearer than anything a person stands on, and on its outer side
    (:func:`_facing`): the far edge of a bed 1 m deep along a fence is
    within reach of the fence too, but the fence is behind the bed."""
    from shapely.geometry import Point
    ring = list(poly.exterior.coords)
    ccw = _signed_area(ring[:-1]) > 0
    fronts, backs = [], []
    for a, b in zip(ring, ring[1:]):
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        if length <= 0:
            continue
        out = ((b[1] - a[1]) / length, -(b[0] - a[0]) / length)
        if not ccw:
            out = (-out[0], -out[1])
        n = max(1, int(math.ceil(length / PIECE_M)))
        for i in range(n):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
            q = (a[0] + (b[0] - a[0]) * (i + 1) / n,
                 a[1] + (b[1] - a[1]) * (i + 1) / n)
            mid = Point((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
            db = back_geom.distance(mid) if back_geom is not None else 1e9
            df = front_geom.distance(mid) if front_geom is not None else 1e9
            piece = LineString([p, q])
            back = (db <= BACKDROP_M and db <= df
                    and _facing(mid, out, back_geom, db))
            (backs if back else fronts).append(piece)
    return fronts, backs


#: A backdrop this near (m) a bed's edge is on it, whichever side it is.
ON_EDGE_M = 0.1
#: A backdrop is on an edge's outer side when the way to it turns no more
#: than this from the edge's outward normal (degrees).
FACING_DEG = 60.0


def _facing(mid, out: tuple, back_geom, db: float) -> bool:
    """Whether the backdrop nearest the edge piece at ``mid`` lies on its
    outer side (``out``, the outward normal): stepping out brings it nearer.
    A backdrop on the edge itself counts."""
    if db <= ON_EDGE_M:
        return True
    from shapely.ops import nearest_points
    _m, near = nearest_points(mid, back_geom)
    dx, dy = near.x - mid.x, near.y - mid.y
    d = math.hypot(dx, dy)
    if d <= 0:
        return True
    return ((dx * out[0] + dy * out[1]) / d
            >= math.cos(math.radians(FACING_DEG)))


def _sources(proj, lot: list, features: list, setting: str,
             street_bearing: Optional[float], LineString) -> tuple:
    """``(backs, fronts)`` as lines in metres: what a bed stands against, and
    where a person stands to see it."""
    from src import yard_kinds
    backs, fronts = [], []
    # The lot line: a back except the street's side, which is a front.
    ccw = _signed_area(lot) > 0
    for a, b in zip(lot, lot[1:] + lot[:1]):
        line = LineString([a, b])
        if line.length <= 0:
            continue
        if street_bearing is not None and _faces(a, b, ccw, street_bearing):
            fronts.append(line)
        else:
            backs.append(line)
    n_lot = len(backs)
    buildings = []
    for f in features:
        geom = (f or {}).get("geometry") or {}
        edge = yard_kinds.bed_edge(f)
        if edge == "back" and geom.get("type") == "LineString":
            xy = [proj.to_xy(p[1], p[0]) for p in geom.get("coordinates", [])]
            if len(xy) >= 2:
                backs.append(LineString(xy))          # a fence, wall, hedge
            continue
        ring = yard_kinds.footprint_ring(f) if edge else None
        if not ring or len(ring) < 4:
            continue
        xy = [proj.to_xy(p[1], p[0]) for p in ring]
        if edge == "back":
            buildings.append(xy)
        else:
            fronts.append(LineString(xy))
    house = (max(buildings, key=lambda r: abs(_signed_area(r)))
             if buildings and setting == "back" else None)
    for xy in buildings:
        (fronts if xy is house else backs).append(LineString(xy))
    if house is not None:
        backs[:n_lot] = _along_house(backs[:n_lot], lot, house)
    return backs, fronts


def _along_house(lines: list, lot: list, house: list) -> list:
    """The lot line less where it runs along a back yard's house outside the
    outline: an outline drawn to the house stops at the bed's front, not at
    a backdrop, which had stood tall plants at the back door (V3.89)."""
    from shapely.geometry import Polygon
    try:
        out = _valid(Polygon(house)).difference(_valid(Polygon(lot)))
    except Exception:                                      # noqa: BLE001
        return lines
    if out.is_empty:
        return lines
    near = out.buffer(BACKDROP_M)
    return [g for g in (ln.difference(near) for ln in lines) if not g.is_empty]


def _signed_area(xy: list) -> float:
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1]
                     for a, b in zip(xy, xy[1:] + xy[:1]))


def _faces(a, b, ccw: bool, bearing: float) -> bool:
    """Whether the lot edge ``a``→``b`` faces ``bearing`` (within 50°)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    nx, ny = (dy, -dx) if ccw else (-dy, dx)          # outward normal
    nb = math.degrees(math.atan2(nx, ny)) % 360.0
    diff = abs((nb - bearing + 180.0) % 360.0 - 180.0)
    return diff <= 50.0


def street_bearing_for(setting: str, street_side: str, site_config,
                       project: dict) -> Optional[float]:
    """Toward the street, when the plan knows it: the side passed or told,
    else the one measured from the roads; a front yard takes the assumed
    side, as its street band does. ``None`` otherwise."""
    side = (street_side or "").strip().lower()
    if side in _SIDES:
        return _SIDES[side]
    told = ((site_config or {}).get("street_side") or "").strip().lower()
    if told in _SIDES:
        return _SIDES[told]
    try:
        from src import frontage
        f = frontage.frontage_for_project(project or {})
    except Exception:                                      # noqa: BLE001
        return 180.0 if setting == "front" else None
    if f.known or setting == "front":
        return float(f.bearing)
    return None


# ── Measuring a design ───────────────────────────────────────────────────

def measure(features: Iterable[dict], composer: Optional[Composer],
            get_plant: Callable) -> dict:
    """How a design reads, as the plan measures it: ``plants`` and ``kinds``
    (herbaceous and shrubs), ``mass`` (plants per mass: one kind's plants
    within ``MASS_REACH`` of their planting spacing), ``alone`` (the share
    standing alone),
    ``layering`` (rank correlation of height with depth; 1 is every plant at
    its depth), ``tall_front`` (the share of plants ``STRUCTURE_M`` or taller
    in the front quarter of their bed) and ``looks`` (the most kinds sharing
    one flower colour and form)."""
    from src.yard_overview import canopy_m
    rows: dict = {}
    pts = []
    for f in features or ():
        props = (f or {}).get("properties") or {}
        pid = props.get("plant_id")
        coords = ((f or {}).get("geometry") or {}).get("coordinates") or []
        if not pid or len(coords) < 2:
            continue
        if pid not in rows:
            rows[pid] = get_plant(pid) or {}
        if _type(rows[pid]) in OWN_RULES:
            continue
        pts.append((pid, float(coords[1]), float(coords[0])))
    n = len(pts)
    if not n:
        return {"plants": 0, "kinds": 0, "mass": 0.0, "alone": 0.0,
                "layering": None, "tall_front": 0.0, "looks": 0}
    from src.projection import Projector
    proj = Projector(sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)
    xy = [proj.to_xy(la, ln) for _pid, la, ln in pts]
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(n):
        reach = MASS_REACH * max(MIN_SPACING_M, canopy_m(rows[pts[i][0]]))
        for j in range(i + 1, n):
            if pts[i][0] == pts[j][0] and math.hypot(
                    xy[i][0] - xy[j][0], xy[i][1] - xy[j][1]) <= reach:
                parent[find(i)] = find(j)
    sizes: dict = {}
    for i in range(n):
        sizes[find(i)] = sizes.get(find(i), 0) + 1
    alone = sum(1 for s in sizes.values() if s == 1)
    h, d, tall, tall_front = [], [], 0, 0
    if composer is not None:
        for pid, la, ln in pts:
            dep = composer.depth(la, ln)
            if dep is None:
                continue
            hh = height_of(rows[pid])
            if hh <= 0:
                continue
            h.append(hh)
            d.append(dep)
            if hh >= STRUCTURE_M and _type(rows[pid]) != "shrub":
                tall += 1
                tall_front += dep < 0.25
    from src.flower_colour import classify
    looks: dict = {}
    for row in rows.values():
        if _type(row) in OWN_RULES or not row.get("flower_form"):
            continue
        key = (classify(row), row.get("flower_form"))
        looks[key] = looks.get(key, 0) + 1
    return {"plants": n, "kinds": len({p[0] for p in pts}),
            "mass": round(n / len(sizes), 2),
            "alone": round(alone / n, 3),
            "layering": (round(_spearman(h, d), 3) if len(h) > 2 else None),
            "tall_front": round(tall_front / tall, 3) if tall else 0.0,
            "looks": max(looks.values()) if looks else 0}


def _ranks(v: list) -> list:
    order = sorted(range(len(v)), key=lambda i: v[i])
    out = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2.0
        i = j + 1
    return out


def _spearman(a: list, b: list) -> float:
    ra, rb = _ranks(a), _ranks(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = math.sqrt(sum((x - ma) ** 2 for x in ra))
    vb = math.sqrt(sum((y - mb) ** 2 for y in rb))
    return cov / (va * vb) if va > 0 and vb > 0 else 0.0
