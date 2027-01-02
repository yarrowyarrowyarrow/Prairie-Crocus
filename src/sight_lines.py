"""
sight_lines.py — a planting a person on the path can see over (V3.89, F304).

Design principle P13 — see docs/DESIGN_PHILOSOPHY.md.

The owner (V3.89): "id like to implement a way for it to factor in pathways i
draw. Like a sidewalk leading up to the house or a trail through a larger
yard. So the height is considered for these vantage points."

V3.88 (``bed_composition``) already read a drawn path, patio, deck or lawn as a
bed's front and gave every spot a depth from it. That depth is a share of the
way to the bed's back, so it says nothing about distance: where a trail ran
within two metres of the lot line, a spot 0.9 m from the trail was half way
back, and a 1.2 m plant stood there. Measured on four yards with a drawn path
(the V3.89 plan), one plant in eleven within a metre of the path was 90 cm or
taller.

The rule here is absolute. A plant stands no taller than :data:`SIGHT` of its
distance from the nearest place a person stands to look, plus :data:`BASE_M`.
Extension guides cap a border's tallest plant at two thirds of the border's
width; read from every point of the edge, the same ratio keeps every plant's
top under a line rising two in three from where a person stands, so the
planting is seen from the path, low plants first. The base lets a low edge run
up to the path, as path-edge guides plant it. Both numbers are the owner's to
change; neither is a measurement.

Only what a person drew counts: a path, patio, deck, driveway, lawn or native
lawn (``yard_kinds.BED_VIEWPOINTS``; from a drive, whoever backs out sees over
it too). The street keeps its own band
(``street_band``), and the house in a back yard keeps V3.88's depth, since a
window is a metre or more above the ground. Every viewpoint is kept out of
(``exclusion``), so no plant stands on one.

Qt-free; shapely, as ``bed_composition``.
"""

from __future__ import annotations

from typing import Callable, Iterable, Optional

#: How much taller a plant may be for each metre it stands from the edge: a
#: border's tallest plant at two thirds of its width (the V3.89 plan's
#: sources).
SIGHT = 2.0 / 3.0
#: How tall a plant may be at the edge itself (m): a low edge to the path.
BASE_M = 0.2
#: Within this many metres of a viewpoint, a plant is said to stand beside it.
BESIDE_M = 1.5
#: The plant page's words for a low plant beside a viewpoint.
BESIDE = "Beside the {}, low enough to see over"
#: What each viewpoint is called in those words.
NOUNS = {"path": "path", "patio": "patio", "deck": "deck", "lawn": "lawn",
         "native_lawn": "lawn", "driveway": "driveway"}


def tallest(distance_m: float) -> float:
    """The tallest plant (m) that keeps the sight line ``distance_m`` from
    where a person stands."""
    return BASE_M + SIGHT * max(0.0, float(distance_m))


class Views:
    """The places a person stands to look at the planting, in the plan's
    local metres: ``[(polygon, noun)]``."""

    def __init__(self, shapes: list):
        self._shapes = list(shapes)
        self._all = None
        if self._shapes:
            from shapely.ops import unary_union
            self._all = unary_union([s for s, _n in self._shapes])

    def __bool__(self) -> bool:
        return bool(self._shapes)

    @property
    def nouns(self) -> list:
        """The viewpoints' words, each once, as drawn."""
        out = []
        for _s, noun in self._shapes:
            if noun not in out:
                out.append(noun)
        return out

    def distance(self, x: float, y: float) -> Optional[float]:
        """Metres to the nearest viewpoint, or ``None`` with none."""
        if self._all is None:
            return None
        from shapely.geometry import Point
        return float(self._all.distance(Point(x, y)))

    def nearest(self, x: float, y: float) -> tuple:
        """``(metres, noun)`` of the nearest viewpoint; ``(None, "")`` with
        none."""
        from shapely.geometry import Point
        pt, best = Point(x, y), (None, "")
        for shape, noun in self._shapes:
            d = float(shape.distance(pt))
            if best[0] is None or d < best[0]:
                best = (d, noun)
        return best

    def allows(self, height_m: float, x: float, y: float) -> bool:
        """Whether a plant ``height_m`` tall keeps the sight line at
        ``(x, y)``: always, with no height recorded or no viewpoint."""
        d = self.distance(x, y)
        if d is None or not height_m or height_m <= 0:
            return True
        return height_m <= tallest(d) + 1e-9


#: Lawn left beside a bed that was drawn on it is somewhere to stand from this
#: width (m): the sliver between a bed and the fence behind it is not.
STAND_M = 0.4


def standing_ground(proj, features: Iterable[dict]) -> list:
    """``[(polygon, noun)]``: the ground a person stands on to look, as drawn,
    projected by ``proj`` (``src.projection.Projector``); a lawn without the
    beds drawn on it (V5.13, F468, ``exclusion.beds_on``)."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    from src import yard_kinds
    from src.exclusion import beds_on

    def polygon(ring):
        shape = Polygon([proj.to_xy(p[1], p[0]) for p in ring])
        return shape if shape.is_valid else shape.buffer(0)
    features = list(features or ())
    on, out = beds_on(features), []
    for f in features:
        if yard_kinds.bed_edge(f) != "front":
            continue
        ring = yard_kinds.footprint_ring(f)
        if not ring or len(ring) < 4:
            continue
        kind = yard_kinds.kind_of(f)
        noun = NOUNS.get(kind.key if kind is not None else "", "path")
        try:
            shape, beds = polygon(ring), [polygon(b) for b in on(f, ring)]
            if any(shape.intersects(b) for b in beds):
                shape = shape.difference(unary_union(beds)).buffer(
                    -STAND_M / 2, join_style=2).buffer(STAND_M / 2,
                                                       join_style=2)
        except Exception:                                  # noqa: BLE001
            continue
        if not shape.is_empty and shape.area > 0:
            out.append((shape, noun))
    return out


def views_for(proj, features: Iterable[dict]) -> Views:
    """The drawn viewpoints among ``features``, projected by ``proj``."""
    return Views(standing_ground(proj, features))


def community_sight(composer, cid) -> Optional[Callable]:
    """``(lat, lng) -> bool`` for a seat of community ``cid``: whether every
    member, at its own offset, keeps the sight line of the drawn paths, patios,
    decks and lawns (V3.89, F304). ``None`` when there is nothing to keep. A
    community keeps its layout (F302 is open): only its seat is chosen."""
    if composer is None or composer.views is None or cid is None:
        return None
    from src.db.plants import get_plant
    from src.db.polycultures import get_polyculture_by_id
    from src.projection import metres_per_deg
    try:
        members = [((get_plant(m.get("plant_id")) or {}),
                    float(m.get("offset_x") or 0.0),
                    float(m.get("offset_y") or 0.0))
                   for m in (get_polyculture_by_id(cid) or {})
                   .get("members") or []]
    except Exception:  # noqa: BLE001 — a seat is never refused on an error
        return None

    def keeps(cell) -> bool:
        m_lat, m_lng = metres_per_deg(cell[0])
        return not any(composer.blocks_view(row, cell[0] + dy / m_lat,
                                            cell[1] + dx / m_lng)
                       for row, dx, dy in members)
    return keeps


def beside(noun: str) -> str:
    """The plant page's line for a low plant beside a viewpoint."""
    return BESIDE.format(noun or "path")
