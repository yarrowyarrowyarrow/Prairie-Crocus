"""
loose_ground.py — gravel and wood chips: how much of either a yard takes, and
what it costs (V5.22, F526 and F534;
docs/plans/V5.22-gravel-and-what-a-path-costs.md; the chips' price V5.25, F555).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

The owner: "build gravel as it's own mulch so I can use this app to estimate the
cost of gravel paths". Until V5.22 a gravel path had no price anywhere, and
whatever covered a bed was bought as wood chips.

**One place works it out**, so that one path has one price: the Yard form before
anything is drawn, the words when it is, the map under the pointer, the
Overview, the printed plan and the text plan all ask here.

* :func:`of` is a design's: its paths and patios, what covers its beds, and the
  cubic metres of each material (:class:`Ground`).
* :func:`cost` is what the gravel in that costs at a place, brought to the yard
  (:class:`Cost`), and :func:`chips_cost` the wood chips: the same yards', priced
  the same way, so that the two can be compared. Until V5.25 the chips had an
  older price with the delivery in it, and looked cheaper beside gravel than
  they are.
* The words for one path or one bed are :func:`words_for` and
  :func:`words_per`.

What it goes by:

* **A path is as deep as it says** (``yard_kinds.TO_ADD``, 10 cm where nobody
  did), and a patio of gravel is laid as a path is (F537). What shows is gravel,
  :data:`TOP_CM` of it; whatever is deeper is road crush, tamped, for the base.
  Wood chips have no base.
* **A bed's cover is as deep as its mulch**, gravel or wood chips
  (``site_prep.MULCH_DEPTH_CM``).
* **Crushed stone packs down** when it is tamped, so a path's amount runs from
  what it measures to :data:`SPARE` more: a stated guess, for no Alberta figure
  was found.
* **Bringing it is in the price.** For a small path it is more than the gravel.
  At the least everything comes in as few loads as hold it; at the most each
  material comes in loads of its own. Wood chips always do: they are often free,
  from somebody else.
* **The prices are the region pack's** (``ground_prices``), with a coarse
  estimate for a pack that has none.

Not counted: digging it out, an edge to hold it, cloth, anybody's labour; and
flagstone, pavers and concrete, which have no price here (:data:`NOT_COUNTED`).

Qt-free.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable, Mapping, Optional

from src import yard_kinds as yk
from src.yard_kinds import GRAVEL, WOOD_CHIPS

ROAD_CRUSH = "road_crush"
#: What is bought by the cubic metre, as a list names it, in the order laid.
MATERIALS = ((ROAD_CRUSH, "Road crush for the base"), (GRAVEL, "Gravel"),
             (WOOD_CHIPS, "Wood chips"))
#: How much of a gravel path is the gravel you see, centimetres.
TOP_CM = 5.0
#: How much more than it measures a path may take, once tamped.
SPARE = 0.15
#: Landscape yards sell by the cubic yard.
YARDS_A_M3 = 1.308
#: For a pack with no prices of its own: what landscape yards ask across
#: Canada, coarsely, in dollars a cubic metre and a load (docs/REFERENCES.md).
COARSE = {"note": "at Canadian landscape yards", ROAD_CRUSH: (40.0, 95.0),
          GRAVEL: (60.0, 200.0), WOOD_CHIPS: (45.0, 110.0),
          "delivery": (75.0, 200.0), "load_m3": 9.0}
NOT_COUNTED = "Not counted: digging it out, an edge to hold it, and labour."

NOTHING = (0.0, 0.0)


@dataclass(frozen=True)
class Ground:
    """What a design's ground is covered with, and what that takes."""
    #: ``((surface, how deep in cm, m², what), …)``: the paths and patios with
    #: something to buy; ``what`` is "path", "patio" or "path and patio".
    paths: tuple = ()
    #: The beds' ground under gravel, and under wood chips (the mulch rings'
    #: too), m².
    gravel_m2: float = 0.0
    chips_m2: float = 0.0
    #: ``{material: (least, most)}``, m³.
    cubic: Mapping = field(default_factory=dict)

    @property
    def beds_m2(self) -> float:
        """All the ground a mulch of either kind is bought for."""
        return self.gravel_m2 + self.chips_m2

    @property
    def besides_mulch(self) -> bool:
        """Whether there is anything to buy but the beds' wood chips."""
        return bool(self.paths) or self.gravel_m2 > 0

    def of(self, material: str) -> tuple:
        return self.cubic.get(material, NOTHING)


@dataclass(frozen=True)
class Cost:
    """What the gravel costs, or the wood chips, brought to the yard."""
    #: ``((material, (m³ least, most), (dollars least, most)), …)``
    rows: tuple = ()
    loads: tuple = (0, 0)
    delivery: tuple = NOTHING
    note: str = ""

    @property
    def materials(self) -> tuple:
        """``(least, most)`` dollars before it is brought."""
        return tuple(round(sum(r[2][n] for r in self.rows), 2)
                     for n in (0, 1))

    @property
    def low(self) -> float:
        return round(self.materials[0] + self.delivery[0], 2)

    @property
    def high(self) -> float:
        return round(self.materials[1] + self.delivery[1], 2)


# ── What is there ───────────────────────────────────────────────────────────

def depth_cm(props: Mapping) -> float:
    """How much a path says to add, centimetres; ``yard_kinds.PATH_DEPTH_CM``
    where it says nothing (one drawn before V5.22) or nothing that is a
    number."""
    from src.design_safety import is_number
    said = (props or {}).get("depth_cm")
    if not is_number(said):
        return yk.PATH_DEPTH_CM
    return min(max(float(said), yk.TO_ADD.lo), yk.TO_ADD.hi)


def path_of(feature: Mapping) -> Optional[tuple]:
    """``(surface, how deep in cm)`` of a path of gravel or of wood chips, or of
    a patio of gravel, else ``None``."""
    k = yk.kind_of(feature)
    if k is None or yk.option(k, "depth_cm") is None:
        return None
    props = (feature or {}).get("properties") or {}
    if props.get("surface") not in yk.TO_ADD.only[1]:
        return None
    return props["surface"], depth_cm(props)


def of(project: Mapping, *, get_plant: Optional[Callable] = None) -> Ground:
    """The design's ground. With nothing planted and no bed drawn there is
    nothing to mulch, whatever the outline holds: a path alone had asked for
    wood chips over the whole yard."""
    features = yk.features_of(project)
    paths = _paths(features)
    gravel = chips = 0.0
    if any(yk.is_fill(f) or (f.get("properties") or {}).get("element_type")
           == "plant" for f in features):
        from src.mulch_rings import mulch_area_m2
        area = mulch_area_m2(project, get_plant=get_plant)
        gravel = min(area, _under_gravel(project, features))
        chips = area - gravel
    cubic: dict = {}
    for surface, deep, m2, _what in paths:
        _add(cubic, path_cubic(surface, deep, m2))
    _add(cubic, {GRAVEL: cover_cubic(gravel), WOOD_CHIPS: cover_cubic(chips)})
    return Ground(paths, gravel, chips, cubic)


def path_cubic(surface: str, deep_cm: float, m2: float) -> dict:
    """``{material: (least, most)}`` m³ for ``m2`` of a path so deep."""
    if surface == WOOD_CHIPS:
        layers = {WOOD_CHIPS: deep_cm}
    else:
        top = min(deep_cm, TOP_CM)
        layers = {ROAD_CRUSH: deep_cm - top, GRAVEL: top}
    return {material: (m2 * cm / 100.0, m2 * cm / 100.0 * (1.0 + SPARE))
            for material, cm in layers.items() if cm > 0}


def cover_cubic(m2: float) -> tuple:
    """``(least, most)`` m³ to cover ``m2`` of a bed, with either."""
    from src.site_prep import MULCH_DEPTH_CM
    return tuple(m2 * cm / 100.0 for cm in MULCH_DEPTH_CM)


def _add(to: dict, more: Mapping) -> None:
    for material, (lo, hi) in more.items():
        if hi > 0:
            was = to.get(material, NOTHING)
            to[material] = (was[0] + lo, was[1] + hi)


def _paths(features: list) -> tuple:
    """The paths and patios with something to add, by surface and depth, the
    largest first. Where two lie over each other the ground counts once, as
    the deeper."""
    laid: dict = {}
    what: dict = {}
    for f in features:
        made, rings = path_of(f), yk.footprint_rings(f)
        if made and made[1] > 0 and rings:
            laid.setdefault(made, []).extend(rings)
            what.setdefault(made, set()).add(yk.kind_of(f).words.lower())
    if not laid:
        return ()
    out, had = [], None
    shapes = _shapes([r for rings in laid.values() for r in rings])
    for (surface, deep), rings in sorted(
            laid.items(), key=lambda kv: (-kv[0][1], kv[0][0])):
        if shapes is None:                                   # no shapely
            m2 = sum(yk.ring_area_m2(r) for r in rings)
        else:
            here = shapes(rings)
            m2 = (here if had is None else here.difference(had)).area
            had = here if had is None else had.union(here)
        if m2 > 0:
            out.append((surface, deep, float(m2),
                        " and ".join(sorted(what[surface, deep]))))
    return tuple(sorted(out, key=lambda row: -row[2]))


def _shapes(rings: list) -> Optional[Callable]:
    """What joins rings into one shape in metres, or ``None`` without
    shapely."""
    try:
        from shapely.ops import unary_union
    except ImportError:                                      # pragma: no cover
        return None
    from src.projection import Projector
    from src.yard_overview import _poly
    proj = Projector.for_positions([(p[1], p[0]) for r in rings for p in r])
    return lambda some: unary_union([_poly(proj, r) for r in some])


def _under_gravel(project: Mapping, features: list) -> float:
    """How much of the beds' ground is under gravel, m²."""
    rings = [r for f in features if yk.covered_with(f) == GRAVEL
             for r in yk.footprint_rings(f)]
    if not rings:
        return 0.0
    try:
        from shapely.ops import unary_union
    except ImportError:                                      # pragma: no cover
        return sum(yk.ring_area_m2(r) for r in rings)
    from src.yard_overview import _poly, local_area
    proj, area = local_area(project)
    if area is None:
        return 0.0
    return float(unary_union([_poly(proj, r) for r in rings])
                 .intersection(area).area)


# ── What it costs ───────────────────────────────────────────────────────────

def prices(site_config: Optional[Mapping] = None) -> dict:
    """What landscape yards ask where the design is: its region pack's
    ``ground_prices``, or :data:`COARSE`."""
    from src import region
    pack = region.for_site(site_config)
    return dict(COARSE, **(getattr(pack, "ground_prices", None) or {}))


def cost(cubic: Mapping, at: Optional[Mapping] = None) -> Cost:
    """What the road crush and the gravel of ``cubic`` cost at the prices
    ``at`` (:func:`prices`), with bringing them. Wood chips are apart
    (:func:`chips_cost`)."""
    return _bought(cubic, at, (ROAD_CRUSH, GRAVEL))


def chips_cost(cubic: Mapping, at: Optional[Mapping] = None) -> Cost:
    """The same for the wood chips of ``cubic``, if they are bought: they are
    often free."""
    return _bought(cubic, at, (WOOD_CHIPS,))


def _bought(cubic: Mapping, at: Optional[Mapping], materials: tuple) -> Cost:
    at = at or prices()
    rows, some = [], []
    for material in materials:
        lo, hi = cubic.get(material, NOTHING)
        if hi <= 0:
            continue
        rows.append((material, (lo, hi), (round(lo * at[material][0], 2),
                                          round(hi * at[material][1], 2))))
        some.append((lo, hi))
    if not rows:
        return Cost(note=at.get("note", ""))
    load = float(at["load_m3"])
    loads = (max(1, math.ceil(sum(lo for lo, _hi in some) / load - 1e-9)),
             sum(max(1, math.ceil(hi / load - 1e-9)) for _lo, hi in some))
    return Cost(tuple(rows), loads,
                (loads[0] * float(at["delivery"][0]),
                 loads[1] * float(at["delivery"][1])), at.get("note", ""))


# ── In words ────────────────────────────────────────────────────────────────

def cubic_words(some: tuple) -> str:
    """"2.4–2.8 m³"; "under 0.1 m³"."""
    return _span(some, "m³")


def yard_words(some: tuple) -> str:
    """The same as the yards sell it: "3.1–3.7 cubic yards"."""
    return _span([v * YARDS_A_M3 for v in some], "cubic yards")


def _span(some, unit: str) -> str:
    lo, hi = (f"{v:.1f}" for v in some)
    if hi == "0.0":
        return f"under 0.1 {unit}"
    return f"{lo} {unit}" if lo == hi else f"{lo}–{hi} {unit}"


def load_words(loads: tuple) -> str:
    """"1 load", "1 or 2 loads", "2 to 5 loads"."""
    lo, hi = loads
    if lo == hi:
        return f"{lo} load{'' if lo == 1 else 's'}"
    return f"{lo} {'or' if hi == lo + 1 else 'to'} {hi} loads"


def about(low: float, high: float) -> str:
    """A price in two figures, for a sentence that says *about*: "$130–$240",
    "$9–$17". ``sourcing.about_cost`` is for a whole design's thousands."""
    from src.sourcing import format_cost
    lo, hi = _two_figures(low), _two_figures(high)
    return format_cost(lo, hi) if lo != hi else f"${hi:,}"


def _two_figures(amount: float) -> int:
    if amount < 1:
        return int(math.ceil(amount))
    step = 10 ** max(0, int(math.floor(math.log10(amount))) - 1)
    return int(round(amount / step) * step)


def _price_words(cubic: Mapping, at: Mapping) -> str:
    """"Gravel: about $130–$240, plus delivery", or the wood chips'."""
    chips = chips_cost(cubic, at)
    if chips.rows:
        return (f"Wood chips: about {about(*chips.materials)}, plus delivery; "
                "often free")
    gravel = cost(cubic, at)
    return (f"Gravel: about {about(*gravel.materials)}, plus delivery"
            if gravel.rows else "")


def what_for(ground: Ground) -> str:
    """What the gravel and the chips are for, so that a person can check it:
    "For 14 m² of gravel path 10 cm deep, and 20 m² of beds under gravel."."""
    said = [f"{m2:,.0f} m² of {'wood-chip' if surface == WOOD_CHIPS else 'gravel'}"
            f" {what} {deep:g} cm deep"
            for surface, deep, m2, what in ground.paths]
    said += [f"{m2:,.0f} m² of beds under {what}" for m2, what in
             ((ground.gravel_m2, "gravel"), (ground.chips_m2, "wood chips"))
             if m2 >= 0.5]
    if not said:
        return ""
    return ("For " + ", ".join(said[:-1]) + (", and " if said[1:] else "")
            + said[-1] + ".")


def to_buy(gravel: Cost, chips: Cost) -> list:
    """What to ask a landscape yard for, a row each: ``(what and how much,
    (least, most) dollars)``; by the cubic metre as it is measured and by the
    cubic yard as it is sold."""
    names = dict(MATERIALS, **{WOOD_CHIPS: "Wood chips, often free"})
    out = [(f"{names[material]}: {cubic_words(some)} ({yard_words(some)})",
            dollars)
           for material, some, dollars in gravel.rows[::-1] + chips.rows]
    for what, bought, them in (("gravel", gravel, "it"),
                               ("wood chips", chips, "them")):
        if bought.rows:
            out.append((f"Bringing the {what}, {load_words(bought.loads)}: "
                        f"nothing if you fetch {them}", bought.delivery))
    return out


def yard_goods(gravel: Cost, chips: Cost) -> tuple:
    """``(what, whose prices)`` of what comes from a landscape yard: ("wood
    chips and gravel", "at Edmonton landscape yards"); ("", "") for nothing."""
    some = [(what, c.note) for what, c in
            (("wood chips", chips), ("gravel", gravel)) if c.rows]
    return (" and ".join(what for what, _n in some), some[0][1]) if some \
        else ("", "")


def chips_sentence(cost: Cost) -> str:
    """A design's wood chips in a sentence, behind the Overview's ⓘ: "Mulch:
    3.0–4.8 m³ of wood chips, often free. Bought, $165–$442, and $120–$150 to
    bring them in 1 load, at …"."""
    from src.sourcing import format_cost
    ((_material, some, _dollars),) = cost.rows
    return (f"Mulch: {cubic_words(some)} of wood chips, often free. Bought, "
            f"{format_cost(*cost.materials)}, and "
            f"{format_cost(*cost.delivery)} to bring them in "
            f"{load_words(cost.loads)}, {cost.note}.")


def sentence(cost: Cost) -> str:
    """A design's gravel in a sentence or two, behind the Overview's ⓘ:
    "Gravel: 0.7–0.8 m³ on 0.7–0.8 m³ of road crush for the base,
    $124–$234, and $120–$300 to bring it in 1 or 2 loads, at …"."""
    from src.sourcing import format_cost
    names = dict(MATERIALS)
    much = {material: cubic_words(some) for material, some, _d in cost.rows}
    base = much.get(ROAD_CRUSH)
    return (f"Gravel: {much[GRAVEL]}"
            + (f" on {base} of {names[ROAD_CRUSH].lower()}" if base else "")
            + f", {format_cost(*cost.materials)}, and "
            f"{format_cost(*cost.delivery)} to bring it in "
            f"{load_words(cost.loads)}, {cost.note}. {NOT_COUNTED}")


def _takes(feature: Mapping, m2: float) -> Optional[dict]:
    """What ``m2`` of a path of gravel or wood chips takes, of a patio of
    gravel, or of a bed under it; nothing for a path with nothing to add, and
    ``None`` for anything else (a bed's wood chips are said with the whole
    design's)."""
    made = path_of(feature)
    if made is not None:
        return path_cubic(*made, m2)
    return ({GRAVEL: cover_cubic(m2)}
            if yk.covered_with(feature) == GRAVEL else None)


def words_for(feature: Mapping, site_config: Optional[Mapping] = None) -> str:
    """What one path of gravel or wood chips, one patio of gravel or one bed
    under it costs by itself: "Gravel: about $130–$240, plus delivery"; "" for
    anything else, and for a path with nothing to add. Where it is says the
    prices, unless ``site_config`` does."""
    rings = yk.footprint_rings(feature)
    cubic = _takes(feature, sum(yk.ring_area_m2(r) for r in rings))
    if not cubic or not rings:
        return ""
    lng, lat = rings[0][0][:2]
    return _price_words(cubic, prices(
        site_config or {"latitude": lat, "longitude": lng}))


def words_per(props: Mapping, m2: float, each: str = "",
              site_config: Optional[Mapping] = None) -> str:
    """The same before it is drawn, for ``m2`` of what ``props`` say
    (``yard_kinds.drawn_props``): "Gravel: about $9–$17 a metre, plus
    delivery". ``each`` says what the area is of ("a metre", "a m²", "each")."""
    cubic = _takes({"properties": props}, m2)
    if cubic is None:
        return ""
    if not cubic:
        return "Nothing to buy"
    head, comma, tail = _price_words(cubic, prices(site_config)).partition(",")
    return f"{head} {each}".rstrip() + comma + tail
