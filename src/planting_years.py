"""
src/planting_years.py — a design planted over several years, not on one day
(V4.37, F378).

Design principle P4 (time is the most undervalued design variable: design the
trajectory, not the install day), P8 (repair as a staged plan) and P9 (ranges
and stated guesses, never false precision) — see docs/DESIGN_PHILOSOPHY.md.

The owner, 19 December 2026: "Desperately need an option that takes a design
and spreads the planting/placement of elements over the course of X years.
Currently the design is all planted on year 1 and this does not reflect the
reality that it takes multiple seasons to plan a space this large as the park
example. This brings in the time component."

The example park is 2,147 plants. Every figure the app gave for it (the cost,
the first year's hours, the 3D's first summer) assumed all of them went in at
once. This module gives each plant, and each bed it stands in, **the year of
the plan it goes in** (``stage_year``, 1 for the first), by a rule a person
can then change:

1. **What is built is there from the start**: the paths, the raised beds, the
   benches, the fences. A wheelbarrow needs the path.
2. **Every tree goes in in year 1.** Trees take the longest, and every year
   one is not in the ground is a year added at the far end. It is the first of
   the three steps the planting plan has always printed (structure, then
   matrix, then fill: ``planting_plan.PHASES``).
3. **Then place by place, the slowest first.** A place is a named area (every
   piece that shares a name: "Flowers along the path" is one place), and what
   stands in no area is *the rest of the yard*. Places are ordered by how long
   their plants take to grow in (the mean of their years to maturity), so the
   woodland edge goes in before the meadow and the two arrive nearer together.
4. **Dealt into the years so each plants about the same number.** A place is
   never split between years, so each year ends with whole places that can be
   tended and that read as cared for (P13). Where a design has fewer places
   than years, each place is split into the plan's three steps instead.

It is a first split, not a schedule: it knows nothing of a crew, a budget or
a grant, and says so where it is shown. :func:`set_years` moves anything to
another year.

**Stored on the design.** A plant carries ``stage_year`` and, with it,
``planted_year = stage_year - 1``, which drew a plant at its own age when this
was built (V4.37). Since V4.99 ``scene3d.first_summer`` reads the
``stage_year`` itself, so one in its first summer is as big as an unstaged
design's plants are in theirs, and a tree goes in as nursery stock; the pair
stays as saved designs have it. Both are written
through the single write path (``ProjectStore.set_stage_years``). A bed
carries ``stage_year`` alone. A design made before this has neither, and
nothing about it changes.

:func:`present` is what the 3D asks: the design as it stands in a given year,
without what has not gone in yet. Year 0 is the design fully grown, with
everything. :func:`summary` is the table: read back from the design, so it is
right after a reopen and after a person has moved things.

Qt-free. ``get_plant`` is passed in.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Callable, Optional

from src import yard_kinds
from src.geometry import point_in_ring

#: The property a plant or a bed carries: the year of the plan it goes in.
STAGE = "stage_year"
#: How many years a planting can be spread over.
MIN_YEARS, MAX_YEARS = 2, 10
#: What stands in no named area.
REST = "The rest of the yard"
#: ``ProjectStore.set_stage_years``' answer for a plant that keeps its year.
KEEP = "keep"

#: The planting plan's three steps, as a place is split into them when a
#: design has fewer places than years: the step's short name.
_STEPS = ("trees and shrubs", "perennials and groundcover",
          "self-spreaders and gaps")


def stage_of(props: Optional[dict]) -> Optional[int]:
    """The year of the plan a feature goes in, or ``None`` when it has none
    (and so is there from the start)."""
    try:
        y = int((props or {}).get(STAGE))
    except (TypeError, ValueError):
        return None
    return y if y >= 1 else None


def years_of(project: dict) -> int:
    """How many years the design's planting is spread over: its last
    ``stage_year``, or 0 when nothing in it has one."""
    last = 0
    for f in (project or {}).get("features") or []:
        y = stage_of(f.get("properties"))
        if y and y > last:
            last = y
    return last


def is_staged(project: dict) -> bool:
    return years_of(project) > 1


# ── The places ───────────────────────────────────────────────────────────────

def _is_plant(f: dict) -> bool:
    props = f.get("properties") or {}
    return (props.get("element_type") == "plant"
            and (f.get("geometry") or {}).get("type") == "Point")


def _is_tree(plant: Optional[dict]) -> bool:
    return ((plant or {}).get("plant_type") or "").strip().lower() == "tree"


def _planted_pieces(project: dict) -> list:
    """Every drawn piece of ground the plan plants into: ``(area, name,
    ring, feature)``, smallest first, so a plant is filed under the innermost
    piece it stands in."""
    out = []
    for f in project.get("features") or []:
        geom = f.get("geometry") or {}
        if geom.get("type") != "Polygon" or not yard_kinds.is_fill(f):
            continue
        ring = (geom.get("coordinates") or [[]])[0]
        if len(ring) < 4:
            continue
        props = f.get("properties") or {}
        kind = yard_kinds.kind_of(f)
        name = str(props.get("label") or "").strip() or (
            kind.words if kind is not None else "Bed")
        out.append((yard_kinds.ring_area_m2(ring), name, ring, f))
    out.sort(key=lambda p: p[0])
    return out


def _box(ring: list) -> tuple:
    lngs, lats = [c[0] for c in ring], [c[1] for c in ring]
    return min(lats), max(lats), min(lngs), max(lngs)


def place_names(project: dict) -> list:
    """The place each plant feature stands in, in the features' order: the
    name of the innermost planted area round it, else :data:`REST`."""
    pieces = [(name, ring, _box(ring))
              for _a, name, ring, _f in _planted_pieces(project)]
    names = []
    for f in project.get("features") or []:
        if not _is_plant(f):
            continue
        lng, lat = f["geometry"]["coordinates"][:2]
        found = REST
        for name, ring, (s, n, w, e) in pieces:
            if s <= lat <= n and w <= lng <= e and point_in_ring(lat, lng, ring):
                found = name
                break
        names.append(found)
    return names


# ── The rule ─────────────────────────────────────────────────────────────────

@dataclass
class Lot:
    """Plants that go in together: a place, or one step of a place."""
    name: str
    slow: float                  # mean years to maturity: the slowest first
    plants: list = field(default_factory=list)     # plant features


@dataclass
class Split:
    """The rule's answer, before anything is written."""
    years: int                                     # as many as it filled
    asked: int                                     # as many as were asked for
    plant_years: dict = field(default_factory=dict)    # id(feature) -> year
    place_years: dict = field(default_factory=dict)    # place name -> year
    by_steps: bool = False                         # places split into steps


def _step_of(plant: dict) -> int:
    from src.planting_plan import PHASES, _phase_for
    names = [p for p, _season in PHASES]
    return names.index(_phase_for(plant))


def _lots(project: dict, get_plant: Callable, years: int) -> tuple:
    """``(lots, trees, by_steps)``: the plants that are dealt into the years,
    in the order they go in, and the trees, which do not wait."""
    from src.succession import years_to_maturity
    cache: dict = {}

    def rec(pid):
        if pid not in cache:
            cache[pid] = get_plant(pid) or {}
        return cache[pid]

    plants = [f for f in project.get("features") or [] if _is_plant(f)]
    names = place_names(project)
    trees, by_place = [], {}
    for f, name in zip(plants, names):
        plant = rec(f["properties"].get("plant_id"))
        if _is_tree(plant):
            trees.append(f)
        else:
            by_place.setdefault(name, []).append((f, plant))

    def slow(members):
        return sum(years_to_maturity(p) for _f, p in members) / len(members)

    places = sorted(by_place.items(), key=lambda kv: (-slow(kv[1]), kv[0]))
    by_steps = 0 < len(places) < years
    lots = []
    for name, members in places:
        if not by_steps:
            lots.append(Lot(name, slow(members), [f for f, _p in members]))
            continue
        steps: dict = {}
        for f, plant in members:
            steps.setdefault(_step_of(plant), []).append(f)
        for step in sorted(steps):
            lots.append(Lot(f"{name}: {_STEPS[step]}", slow(members),
                            steps[step]))
    return lots, trees, by_steps


def split(project: dict, years: int, *, get_plant: Callable) -> Split:
    """Deal the design's planting into ``years`` (:data:`MIN_YEARS` to
    :data:`MAX_YEARS`) by the rule in this module's docstring. Changes
    nothing. A design with too few lots fills fewer years than asked, and
    says how many it filled."""
    asked = max(MIN_YEARS, min(MAX_YEARS, int(years)))
    lots, trees, by_steps = _lots(project, get_plant, asked)
    out = Split(years=1, asked=asked, by_steps=by_steps)
    for f in trees:
        out.plant_years[id(f)] = 1
    total = sum(len(lot.plants) for lot in lots)
    if not total:
        return out
    share = total / asked
    dealt, before = [], 0
    for lot in lots:
        # The year its middle plant falls in: a lot is never split.
        middle = before + len(lot.plants) / 2.0
        dealt.append(min(asked, int(middle / share) + 1))
        before += len(lot.plants)
    # No year stands empty between two that plant.
    used = sorted(set(dealt))
    renumber = {y: i + 1 for i, y in enumerate(used)}
    for lot, y in zip(lots, dealt):
        year = renumber[y]
        for f in lot.plants:
            out.plant_years[id(f)] = year
        place = lot.name.split(": ")[0] if by_steps else lot.name
        out.place_years[place] = min(year, out.place_years.get(place, year))
    out.years = len(used)
    return out


# ── Writing it ───────────────────────────────────────────────────────────────

def apply(project: dict, store, plan: Split) -> int:
    """Write ``plan`` into the design: every plant its year (through the
    store), every planted bed the year its place begins. How many plants were
    given a year. Anything a person moved by hand before is dealt again."""
    def year_of(_record, feature):
        return plan.plant_years.get(id(feature))

    count = store.set_stage_years(year_of)
    for _area, name, _ring, f in _planted_pieces(project):
        props = f.setdefault("properties", {})
        year = plan.place_years.get(name, 1)
        if year > 1:
            props[STAGE] = int(year)
        else:
            props.pop(STAGE, None)           # there from the start
    for f in project.get("features") or []:
        if not _is_plant(f) and not yard_kinds.is_fill(f):
            (f.get("properties") or {}).pop(STAGE, None)
    return count


def clear(project: dict, store) -> int:
    """Everything in one year again, as a design made before V4.37 is: how
    many plants had a year."""
    count = store.set_stage_years(lambda _record, _feature: None)
    for f in project.get("features") or []:
        if not _is_plant(f):
            (f.get("properties") or {}).pop(STAGE, None)
    return count


def set_years(project: dict, store, payload: dict, year: int) -> int:
    """Move what ``payload`` names (the map's selection, as a drag names it:
    ``plants.originals``, ``structures``, ``shapes``, ``lines``) to ``year``.
    How many things moved. What marks what is really there (a building, a
    tree already there) is never named by the map and has no year."""
    year = max(1, min(MAX_YEARS, int(year)))
    from src.project_store import COORD_TOL_DEG
    spots = [(o.get("plantId"), float(o["lat"]), float(o["lng"]))
             for o in (payload.get("plants") or {}).get("originals") or []]

    def year_of(record, _feature):
        for pid, lat, lng in spots:
            if (record.get("plant_id") == pid
                    and abs(record["lat"] - lat) < COORD_TOL_DEG
                    and abs(record["lng"] - lng) < COORD_TOL_DEG):
                return year
        return KEEP

    count = store.set_stage_years(year_of) if spots else 0
    feats = project.get("features") or []
    wanted = {"shape_id": {str(s) for s in payload.get("shapes") or []},
              "hedge_id": {str(s) for s in payload.get("lines") or []}}
    taken = set()
    for f in feats:
        props = f.get("properties") or {}
        if any(str(props.get(key, "")) in ids and props.get(key)
               for key, ids in wanted.items()):
            _stamp(props, year)
            count += 1
    for struct_id, lat, lng in payload.get("structures") or []:
        for i, f in enumerate(feats):
            props = f.get("properties") or {}
            c = (f.get("geometry") or {}).get("coordinates") or []
            if (i not in taken and props.get("element_type") == "structure"
                    and props.get("struct_id") == struct_id and len(c) >= 2
                    and abs(c[1] - lat) < COORD_TOL_DEG
                    and abs(c[0] - lng) < COORD_TOL_DEG):
                _stamp(props, year)
                taken.add(i)
                count += 1
                break
    return count


def _stamp(props: dict, year: int) -> None:
    if year > 1:
        props[STAGE] = int(year)
    else:
        props.pop(STAGE, None)


# ── Reading it back ──────────────────────────────────────────────────────────

@dataclass
class YearRow:
    year: int
    plants: int = 0
    kinds: int = 0
    trees: int = 0
    places: list = field(default_factory=list)   # [(name, plants)], most first
    built: list = field(default_factory=list)    # [(words, count)], year's things
    cost: tuple = (0.0, 0.0)                     # the plants', low and high


def _built_words(f: dict) -> str:
    kind = yard_kinds.kind_of(f)
    props = f.get("properties") or {}
    if kind is None:
        return ""
    if kind.key == "bed" and float(props.get("raised_cm") or 0) > 0:
        return "raised bed"
    return kind.words[:1].lower() + kind.words[1:]


def summary(project: dict, *, get_plant: Callable) -> list:
    """The table: one :class:`YearRow` for each year the design's planting is
    spread over, read from the design. Empty when it is not spread at all.

    Year 1 holds everything with no year of its own, built things included.
    A plant's cost is ``sourcing.estimate_cost``'s, the Overview's."""
    last = years_of(project)
    if last <= 1:
        return []
    from src.sourcing import estimate_cost
    rows = {y: YearRow(y) for y in range(1, last + 1)}
    places = {y: Counter() for y in rows}
    kinds = {y: set() for y in rows}
    pids = {y: [] for y in rows}
    built = {y: Counter() for y in rows}
    cache: dict = {}
    names = iter(place_names(project))
    for f in project.get("features") or []:
        props = f.get("properties") or {}
        y = stage_of(props) or 1
        if _is_plant(f):
            name = next(names)
            pid = props.get("plant_id")
            if pid not in cache:
                cache[pid] = get_plant(pid) or {}
            row = rows[y]
            row.plants += 1
            kinds[y].add(pid)
            pids[y].append((pid, 1))
            if _is_tree(cache[pid]):
                row.trees += 1
            else:
                places[y][name] += 1
            continue
        if props.get("element_type") in ("structure", "hedgerow") or (
                props.get("element_type") == "custom_shape"
                and not _is_ground(f)):
            words = _built_words(f)
            if words:
                built[y][words] += 1
    for y, row in rows.items():
        row.kinds = len(kinds[y])
        row.places = places[y].most_common()
        row.built = built[y].most_common()
        row.cost = estimate_cost(pids[y], get_plant=lambda pid: cache.get(pid)
                                 or {})
    return list(rows.values())


def _is_ground(f: dict) -> bool:
    """A planted area at ground level: ground, not a thing that is built."""
    from src.planted_areas import is_planted_area
    return is_planted_area(f)


def _join(parts: list) -> str:
    parts = [p for p in parts if p]
    if len(parts) <= 1:
        return "".join(parts)
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def _count(n: int, one: str) -> str:
    if n == 1:
        return f"1 {one}"
    many = one + ("es" if one.endswith(("s", "ch", "sh")) else "s")
    return f"{n:,} {many}"


def row_words(row: YearRow, *, places: int = 4, built: int = 4) -> str:
    """What goes in in a year, in a sentence for the table: what is built,
    the trees, then its places, most plants first. ``places`` and ``built``
    say how many of each are named before the rest are counted."""
    parts = []
    if row.built:
        most, built = built, [_count(n, w) for w, n in row.built[:built]]
        if len(row.built) > most:
            built.append(_count(sum(n for _w, n in row.built[most:]),
                                "more thing"))
        parts.append("What is built: " + _join(built))
    if row.trees:
        parts.append(_count(row.trees, "tree"))
    named = [f"{name} ({n:,})" for name, n in row.places[:places]]
    if len(row.places) > places:
        named.append(_count(len(row.places) - places, "more place"))
    if named:
        parts.append(_join(named))
    return ". ".join(parts) + "." if parts else "Nothing new."


def said(plan: Split, count: int) -> str:
    """The status line after a split."""
    if not count:
        return "There are no plants to plant over several years yet."
    words = (f"Split {count:,} plants over {plan.years} years: every tree in "
             "year 1, then place by place, the slowest to grow in first.")
    if plan.years < plan.asked:
        words += (f" You asked for {plan.asked}; the design has only enough "
                  f"separate parts for {plan.years}.")
    return words + " Ctrl+Z puts them back in one year."


#: What the page says under the table (P9).
ABOUT = ("A first split, by rule: what is built and every tree in year 1, "
         "then place by place, the slowest to grow in first, about the same "
         "number of plants each year. It knows nothing of your crew, your "
         "budget or the weather. Select anything on the map and move it to "
         "the year that suits the work.")


# ── The design as it stands in a year ────────────────────────────────────────

def present(project: dict, year: int) -> tuple:
    """``(design, stage)``: ``project`` without what has not gone in by
    ``year``, and what to say about it, or ``(project, None)`` untouched when
    the design is not spread over years or ``year`` is 0 (fully grown, with
    everything).

    ``stage`` is ``{"years", "year", "waiting", "new", "of"}``: how many years
    the planting is spread over, the year shown, the plants still to go in,
    the plants that went in this year, and all of the design's."""
    feats = (project or {}).get("features") or []
    last = 0
    for f in feats:
        y = stage_of(f.get("properties"))
        if y and y > last:
            last = y
    if last <= 1:
        return project, None
    try:
        year = int(year)
    except (TypeError, ValueError):
        year = 0
    kept, waiting, new, plants = [], 0, 0, 0
    for f in feats:
        y = stage_of(f.get("properties")) or 1
        plant = _is_plant(f)
        plants += plant
        if year > 0 and y > year:
            waiting += plant
            continue
        new += plant and year > 0 and y == year
        kept.append(f)
    stage = {"years": last, "year": year, "waiting": waiting, "new": new,
             "of": plants}
    if year <= 0 or len(kept) == len(feats):
        return project, stage
    return dict(project, features=kept), stage


def plant_spots(project: dict, year: int) -> dict:
    """What goes in in ``year``, for the map to select: ``{"plants": [[lat,
    lng], ...], "shapes": [shape_id, ...], "objects": [[struct_id, lat, lng],
    ...]}``. Year 1 is everything with no later year: only its plants and its
    planted beds are named, since the rest of year 1 is the whole yard."""
    out = {"plants": [], "shapes": [], "objects": []}
    for f in (project or {}).get("features") or []:
        props = f.get("properties") or {}
        y = stage_of(props) or 1
        if y != int(year):
            continue
        geom = f.get("geometry") or {}
        if _is_plant(f):
            lng, lat = geom["coordinates"][:2]
            out["plants"].append([lat, lng])
        elif props.get("shape_id") and (stage_of(props) or _is_ground(f)):
            out["shapes"].append(str(props["shape_id"]))
        elif (props.get("element_type") == "structure" and stage_of(props)
              and len(geom.get("coordinates") or []) >= 2):
            lng, lat = geom["coordinates"][:2]
            out["objects"].append([props.get("struct_id") or "", lat, lng])
    return out
