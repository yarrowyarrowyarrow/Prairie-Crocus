"""
under_trees.py — what Plan My Yard plants under a tree already in the yard, and
where (V5.13, F463).

Design principle P3 — see docs/DESIGN_PHILOSOPHY.md.

A bed drawn round the front yard's own tree came back with a bare circle of
soil in its middle, as wide as the tree's crown: a plan kept everything out of
the whole crown, as it must a chokecherry or a drift of sun plants, and planted
nothing there. In the 3D preview it was the first thing a person saw of their
new garden. It is also the ground that wants planting most. The caterpillars of
a tree drop to pupate in the leaf litter and the low plants under it, and in a
lawn they do not ("soft landings": Heather Holm; Penn State and University of
Illinois Extension).

So the ground under a crown is planted by a rule of its own, as a rain garden
is (:mod:`src.rain_garden_planting`), and the main pass goes on keeping out of
it:

* **low, and herbaceous**: nothing over :data:`MAX_HEIGHT_M` once grown, no
  tree, shrub or vine. A shrub's hole is what an established tree's roots do
  not forgive;
* **plants that take the shade there**, at its deepest, by the 3D preview's own
  model (:class:`src.plan_shade.Light`): nine tenths of the light goes under a
  tree nobody has named, about half under one known to be broadleaf;
* **none recorded for wet ground alone**: a tree drinks first;
* **no nearer the trunk than** ``exclusion.trunk_radius_m``, and set in from the
  crown's edge by half a plant, where the main pass's plants begin;
* **in patches**, each kind one or more of its own, laid outward from the
  patch's middle at a spacing from its grown width that gives the cover the plan
  was asked for (P1), the taller of these low plants farther back;
* **woodland plants first**, those recorded for full shade, and among them the
  plan's own, so the ground under the tree belongs to the bed round it.

**Not under a conifer** (``exclusion.planted_under``): its shade is as deep all
year, its needles lie thick, and the advice is to leave it its low branches and
the ground alone (University of Saskatchewan). A tree nobody has said anything
about is planted under, by the deeper shade (P9). A neighbour's tree that hangs
over the yard counts: its shade does.

The plan says to set the plants between the roots and to add no soil over them,
which is what every source asks (Penn State Extension; University of
Nebraska-Lincoln Extension).

Qt-free and network-free; needs shapely, as the Overview does. Without it, and
in a yard with no such tree, a plan is what it was.
"""

from __future__ import annotations

import math
import random
from typing import Callable, Iterable, Optional

from src import plan_layers, why_here
from src.exclusion import crown_radius_m, keepout_areas, planted_under
from src.plan_notes import leave

#: The tallest plant put under a tree, metres once grown. A front yard's street
#: edge asks the same (``street_band``), so nothing here is graded away there.
MAX_HEIGHT_M = 0.6
#: About one kind per this many m², from 1 to :data:`MAX_KINDS`.
M2_PER_KIND = 4.0
MAX_KINDS = 6
#: About one patch per this many m²: more patches than kinds under a big tree,
#: each kind then in several.
M2_PER_PATCH = 5.0
#: With fewer plants to be had than the ground would hold, a patch is still
#: about this many: one good group reads as planted and six specks do not.
PER_PATCH = 7
#: Ground smaller than this is left to the tree.
MIN_PIECE_M2 = 1.0
#: Never closer than this to the ground's own edge, metres.
EDGE_M = 0.12
#: The spacing is tightened by these steps until the plants cover the target.
TIGHTEN = (1.0, 0.88, 0.77, 0.68, 0.6)
#: The spots the light is read at, and the cells a patch is laid out on.
LIGHT_SPOTS, CELLS, MIN_CELL_M = 12, 3000, 0.12


# ── the ground ──────────────────────────────────────────────────────────────

class Piece:
    """Ground under one tree or under several that touch, in ``Ground``'s
    metres: its ``shape``, and the ``crowns`` over it as ``(x, y, r)``."""

    __slots__ = ("shape", "crowns")

    def __init__(self, shape, crowns):
        self.shape, self.crowns = shape, crowns

    def inside_crown(self, x: float, y: float) -> float:
        """How far a spot is inside the crowns' edge, metres."""
        return max((r - math.hypot(x - cx, y - cy)
                    for cx, cy, r in self.crowns), default=0.0)


class Ground:
    """The ground under the yard's leafy trees that a plan plants: its
    ``pieces``, their ``area_m2``, and ``crowns_m2``, all the planting ground
    those crowns take from the main pass, the trunks' room among it.
    ``open_m2`` is what is left for that pass, the conifers' ground and
    everything drawn out of it too. ``kinds`` are the ids :func:`plant` put
    there, and ``trees`` the crowns it put them under."""

    __slots__ = ("proj", "pieces", "area_m2", "crowns_m2", "open_m2", "kinds",
                 "trees")

    def __init__(self, proj, pieces, crowns_m2, open_m2):
        self.proj, self.pieces = proj, pieces
        self.kinds, self.trees = set(), set()
        self.area_m2 = sum(p.shape.area for p in pieces)
        self.crowns_m2, self.open_m2 = crowns_m2, open_m2


def ground(boundary, existing_features: Optional[list]) -> Optional[Ground]:
    """The ground under the trees already here that is the plan's to plant: the
    area the Overview measures (the beds, when there are any), under a crown a
    plan plants under, less the trunks and all else a plan keeps out of.
    ``None`` when there is none."""
    feats = list(existing_features or [])
    trees = [(f, f.get("properties") or {}) for f in feats
             if planted_under(f.get("properties") or {})
             and (f.get("geometry") or {}).get("type") == "Point"]
    if not trees or not boundary:
        return None
    try:
        from shapely.geometry import Point
        from shapely.ops import unary_union
        from src import yard_overview
    except ImportError:                                       # pragma: no cover
        return None
    proj, area = yard_overview.local_area({"features": [{
        "type": "Feature", "properties": {"element_type": "property_boundary"},
        "geometry": {"type": "Polygon", "coordinates": [
            [[float(p[1]), float(p[0])] for p in boundary]]}}]
        + yard_overview.for_a_plan(feats)})
    if area is None or area.area <= 0:
        return None
    # Ground nobody has said the tree of is darker than a known broadleaf's:
    # planted apart from it, by its own light.
    pieces, taken = [], None
    keep = keepout_areas({"features": feats}, under=True).geometry(proj)
    for known in (False, True):
        crowns = []
        for f, props in trees:
            if bool(props.get("tree_foliage")) == known:
                lng, lat = f["geometry"]["coordinates"][:2]
                crowns.append((*proj.to_xy(lat, lng), crown_radius_m(props)))
        if not crowns:
            continue
        under = unary_union([Point(x, y).buffer(r, 24) for x, y, r in crowns]
                            ).intersection(area)
        mine = under if taken is None else under.difference(taken)
        taken = under if taken is None else taken.union(under)
        if keep is not None:
            mine = mine.difference(keep)
        mine = mine.buffer(-EDGE_M).buffer(EDGE_M)            # no slivers
        for part in getattr(mine, "geoms", [mine]):
            if part.area >= MIN_PIECE_M2:
                pieces.append(Piece(part, [c for c in crowns if Point(
                    c[0], c[1]).buffer(c[2]).intersects(part)]))
    if not pieces:
        return None
    every = keepout_areas({"features": feats}).geometry(proj)
    return Ground(proj, pieces, taken.area, area.difference(every).area)


# ── the kinds ───────────────────────────────────────────────────────────────

def _height(row: dict) -> float:
    try:
        return float(row.get("mature_height_meters") or 0.0)
    except (TypeError, ValueError):
        return 0.0


def _width(row: dict) -> float:
    from src.yard_overview import canopy_m
    return max(0.15, float(canopy_m(row) or 0.3))


def suits(row: dict, shade: float) -> bool:
    """Whether ``row`` is planted under a tree that takes ``shade`` of the
    light: low, herbaceous, recorded as taking that shade and ground that
    dries, and neither highly poisonous nor a runner."""
    from src.plan_cover import FILLER_TYPES
    from src.plan_leaves_out import rated_high
    from src.plan_shade import takes
    from src.zoning import condition_tokens, needs_standing_water
    row = row or {}
    return ((row.get("plant_type") or "") in FILLER_TYPES
            and 0.0 < _height(row) <= MAX_HEIGHT_M
            and set(condition_tokens(row.get("water_needs"))) != {"high"}
            and (row.get("spread_habit") or "") != "aggressive_rhizomatous"
            and not needs_standing_water(row) and not rated_high(row)
            and takes(row, shade))


def choose(rows: Iterable[dict], shade: float, area_m2: float) -> list:
    """The kinds for ``area_m2`` in ``shade``, from ``rows`` in their order
    (the plan's own kinds, then the ranked list), spread over the layers and
    the year as a bed's are (``plan_layers.pick``). A woodland plant, one
    recorded for full shade, comes before one that puts up with some; one that
    likes wet ground after both, and one that is rarely sold last. A grass only
    among three kinds or more."""
    from src.zoning import condition_tokens
    k = max(1, min(MAX_KINDS, 1 + int(area_m2 / M2_PER_KIND)))
    seen, fit = set(), []
    for row in rows:
        if row.get("id") not in seen and suits(row, shade):
            seen.add(row.get("id"))
            fit.append(row)
    fit.sort(key=lambda r: (
        (r.get("availability_class") or "") == "rare",
        "high" in condition_tokens(r.get("water_needs")),
        "full_shade" not in condition_tokens(r.get("sun_requirement"))))
    if k < 3:
        fit = [r for r in fit if not plan_layers.is_grass(r)] or fit
    return plan_layers.pick(fit, k)[:k]


# ── the layout ──────────────────────────────────────────────────────────────

def _cells(shape, variant: int = 0) -> list:
    """Spots over ``shape``, :data:`CELLS` of them or fewer: a grid with each
    spot moved a little, by the same chance every time. Plants set out on the
    grid itself stood in rows and columns."""
    from shapely.geometry import Point
    from shapely.prepared import prep
    step = max(MIN_CELL_M, math.sqrt(shape.area / CELLS))
    chance = random.Random(1009 * variant + 7)
    x0, y0, x1, y1 = shape.bounds
    inside, out = prep(shape), []
    for j in range(int((y1 - y0) / step) + 1):
        for i in range(int((x1 - x0) / step) + 1):
            x = x0 + (i + chance.random()) * step
            y = y0 + (j + chance.random()) * step
            if inside.contains(Point(x, y)):
                out.append((x, y))
    return out


def _nearest(spot, seeds) -> int:
    return min(range(len(seeds)), key=lambda i: math.hypot(
        spot[0] - seeds[i][0], spot[1] - seeds[i][1]))


def _patches(cells: list, n: int, variant: int = 0) -> list:
    """``(middle, its cells)`` for ``n`` patches of about one size: middles as
    far from one another as they go, then moved to their patch's own middle
    three times over."""
    if not cells or n <= 0:
        return []
    seeds = [cells[(variant * 7919) % len(cells)]]
    far = [math.hypot(c[0] - seeds[0][0], c[1] - seeds[0][1]) for c in cells]
    while len(seeds) < min(n, len(cells)):
        i = max(range(len(cells)), key=far.__getitem__)
        seeds.append(cells[i])
        far = [min(d, math.hypot(c[0] - cells[i][0], c[1] - cells[i][1]))
               for d, c in zip(far, cells)]
    for _ in range(3):
        held: list = [[] for _s in seeds]
        for c in cells:
            held[_nearest(c, seeds)].append(c)
        seeds = [(sum(c[0] for c in h) / len(h), sum(c[1] for c in h) / len(h))
                 if h else s for s, h in zip(seeds, held)]
    held = [[] for _s in seeds]
    for c in cells:
        held[_nearest(c, seeds)].append(c)
    return [(s, h) for s, h in zip(seeds, held) if h]


def _whose(patches: list, kinds: list, depth: Callable) -> list:
    """The kind each patch is planted with, by its place in ``kinds``: the
    taller farther back, no patch the same as the ones beside it while another
    kind is to be had, each kind about as often."""
    low_first = sorted(range(len(kinds)), key=lambda i: _height(kinds[i]))
    rank = {k: (i + 0.5) / len(kinds) for i, k in enumerate(low_first)}
    back = sorted(range(len(patches)), key=lambda i: depth(*patches[i][0]))
    whose: dict = {}
    for place, i in enumerate(back):
        x, y = patches[i][0]
        beside = sorted((j for j in whose), key=lambda j: math.hypot(
            patches[j][0][0] - x, patches[j][0][1] - y))[:2]
        used = list(whose.values())
        whose[i] = min(range(len(kinds)), key=lambda k: (
            abs(rank[k] - (place + 0.5) / len(patches))
            + (1.0 if any(whose[j] == k for j in beside) else 0.0)
            + used.count(k) * len(kinds) / len(patches), k))
    return [whose[i] for i in range(len(patches))]


def lay_out(piece: Piece, kinds: list, target: float, *, taken=(),
            depth: Optional[Callable] = None, variant: int = 0,
            most: Optional[int] = None) -> list:
    """``[(row, x, y)]`` for ``piece``: each kind in its patches at the loosest
    spacing of :data:`TIGHTEN` whose plants cover ``target`` of the ground.
    ``taken`` is ``[(x, y, width)]`` of plants that stand there; ``depth(x, y)``
    how far back a spot is; ``most`` the plants there may be, each patch then
    holding its share of them round its middle and open ground between."""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    from src.rain_garden_planting import step_for
    if not kinds or most == 0:
        return []
    cells = _cells(piece.shape, variant)
    n = max(len(kinds), int(round(piece.shape.area / M2_PER_PATCH)))
    if most is not None:
        n = min(n, max(1, int(round(most / PER_PATCH))))
        kinds = kinds[:n]
    patches = _patches(cells, n, variant)
    whose = _whose(patches, kinds, depth or piece.inside_crown)
    # The cover is asked of the ground these plants can reach: at the crown's
    # own edge the bed's plants lean in. Asked of all of it, a ring under a
    # small tree was planted at twice the plants to make up for its rim.
    half = sum(_width(r) for r in kinds) / len(kinds) / 2.0
    reach = piece.shape.intersection(unary_union([
        Point(x, y).buffer(max(0.0, r - half), 24)
        for x, y, r in piece.crowns]))
    edge = piece.shape.boundary
    stand = [Point(x, y).buffer(w / 2.0) for x, y, w in taken]
    out: list = []
    for scale in TIGHTEN:
        out, placed = [], [(x, y, w) for x, y, w in taken]
        for (middle, mine), k in zip(patches, whose):
            row = kinds[k]
            step = scale * step_for(row, target)
            room = (None if most is None else
                    max(1, int(most * len(mine) / len(cells))))
            for x, y in sorted(mine, key=lambda c: math.hypot(
                    c[0] - middle[0], c[1] - middle[1])):
                if room == 0:
                    break
                if (piece.inside_crown(x, y) < step / 2.0
                        or edge.distance(Point(x, y)) < EDGE_M
                        or any(math.hypot(x - a, y - b) < 0.5 * (step + s)
                               for a, b, s in placed)):
                    continue
                out.append((row, x, y))
                placed.append((x, y, step))
                room = None if room is None else room - 1
        if most is not None and len(out) >= most:
            break
        discs = unary_union(stand + [Point(x, y).buffer(_width(r) / 2.0)
                                     for r, x, y in out])
        if discs.intersection(reach).area >= target * reach.area:
            break
    return out


# ── the plan's step ─────────────────────────────────────────────────────────

def _plants_near(features, proj) -> list:
    """``(x, y, width)`` of every plant in ``features``."""
    from src.db.plants import get_plant
    out = []
    for f in features or []:
        props, geom = f.get("properties") or {}, f.get("geometry") or {}
        if props.get("element_type") == "plant" and geom.get("type") == "Point":
            lng, lat = geom["coordinates"][:2]
            out.append((*proj.to_xy(lat, lng),
                        _width(get_plant(props.get("plant_id")) or {})))
    return out


def shade_of(piece: Piece, proj, light) -> float:
    """The deepest shade on ``piece``, read at :data:`LIGHT_SPOTS` spots."""
    cells = _cells(piece.shape)
    step = max(1, len(cells) // LIGHT_SPOTS)
    return max((light.shade(*proj.to_latlng(x, y)) for x, y in cells[::step]),
               default=0.0)


def plant(project, under: Ground, existing_features, rows: Iterable[dict],
          target: float, *, wider: Optional[Callable] = None, composer=None,
          variant: int = 0, most: Optional[int] = None,
          budget: Optional[float] = None) -> list:
    """Plant ``under`` with :func:`choose`'s kinds of ``rows``, laid out by
    :func:`lay_out` to ``target`` cover; ``wider()`` is asked for more rows
    when none of those suit. At most ``most`` plants and ``budget`` dollars
    (the middle of their price) in all, each piece its share of both by its
    size. Leaves the plan's line about it, and returns the common names of the
    kinds planted, the most of them first."""
    from src import sourcing
    from src.plan_shade import Light
    rows, asked = list(rows), False
    light = Light(project, existing_features)
    stand = _plants_near(list(project.as_dict().get("features") or [])
                         + list(existing_features or []), under.proj)
    counts: dict = {}
    for piece in under.pieces:
        shade = shade_of(piece, under.proj, light)
        kinds = choose(rows, shade, piece.shape.area)
        if not kinds and wider is not None and not asked:
            rows, asked = rows + list(wider() or []), True
            kinds = choose(rows, shade, piece.shape.area)
        if not kinds:
            continue
        share = piece.shape.area / under.area_m2
        room = None if most is None else int(most * share)
        if budget is not None:
            low, high = sourcing.estimate_cost([(r["id"], 1) for r in kinds])
            each = max(0.01, (low + high) / 2.0 / len(kinds))
            can = int(budget * share / each)
            room = can if room is None else min(room, can)

        def depth(x, y, piece=piece):
            d = (composer.depth(*under.proj.to_latlng(x, y))
                 if composer is not None else None)
            return d if d is not None else piece.inside_crown(x, y)
        spots = lay_out(piece, kinds, target, taken=stand, depth=depth,
                        variant=variant, most=room)
        for row, x, y in spots:
            project.place_plant(row["id"], *under.proj.to_latlng(x, y),
                                quantity=1)
            under.kinds.add(row["id"])
            name = row.get("common_name") or ""
            counts[name] = counts.get(name, 0) + 1
        if spots:
            under.trees.update(piece.crowns)
        why_here.stamp(project, len(spots), [why_here.UNDER_TREE])
    names = sorted((n for n in counts if n), key=lambda n: -counts[n])
    if names:
        one = len(under.trees) == 1
        where = f"the {'tree' if one else 'trees'} already here"
        whose = "its" if one else "their"
        leave(project, f"Planted the ground under {where} with low plants "
              f"that take {whose} shade: {', '.join(names)}. Set them between "
              "the roots and add no soil.", "under_tree", names=names[:4],
              where=where, whose=whose)
    return names
