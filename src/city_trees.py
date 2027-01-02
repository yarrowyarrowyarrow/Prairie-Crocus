"""
city_trees.py — what a city knows of the trees in a yard's street (V3.95, F306).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

Two of a city's own tree records, where its region pack names them (the
``scan`` block's ``trees`` and ``canopy``), both asked for the yard's box at
once and both answered in under a second:

* **The tree inventory**: every tree the city looks after (boulevards, parks,
  not private yards), each with its species, trunk and planting date. The scan
  gives each such tree its **own crown** (``lidar_features`` never merges two
  of them) and **its name**: the city's common name, "Ash, Green" said "Green
  Ash", and its kind, the catalogue's tree or the town's (``town_trees``) when
  its scientific name is one the app knows, so that it is drawn as itself; else
  the kind nearest to it, where there is one, and whether it keeps its needles. A
  city tree no crown was measured for (planted since the survey, or under 2 m)
  is added at a size **estimated from its trunk**, and says so.
* **The canopy map**: the city's classes of its canopy, public and private,
  conifer or broadleaf, which say of a crown nobody has named whether it is
  evergreen. Edmonton's agreed with the species of 88% of the City's own trees
  (the V3.95 plan); a young conifer is the usual miss, and the tree's form says the
  class is the city's.

Each fetch returns ``(rows, "")`` or ``(None, why)``: a scan goes on without
either (P9: a tree with no record is not a tree with no name, only one the
person names).

Qt-free.
"""

from __future__ import annotations

import math
import urllib.parse
from typing import Callable, Optional

from src import fruit_trees, town_trees
from src.log import get_logger

log = get_logger(__name__)

#: Most rows asked for: far more than a yard's box holds (Edmonton's: about
#: 40 trees and 450 canopy pieces a city block).
_LIMIT = 50000
#: Genera that keep their needles all year; any other tree genus drops its
#: leaves (larches, *Larix*, are conifers that do). Botany, not a place.
EVERGREEN_GENERA = frozenset({
    "Abies", "Chamaecyparis", "Juniperus", "Picea", "Pinus", "Pseudotsuga",
    "Taxus", "Thuja", "Tsuga"})


def _box(bbox: dict) -> str:
    return f"{bbox['north']},{bbox['west']},{bbox['south']},{bbox['east']}"


def inventory_url(block: dict, bbox: dict) -> str:
    """The query for a pack's tree inventory over a box."""
    q = {"$where": f"within_box({block['point']},{_box(bbox)})",
         "$limit": str(_LIMIT)}
    return block["url"] + "?" + urllib.parse.urlencode(q)


def canopy_url(block: dict, bbox: dict) -> str:
    """The query for a pack's canopy classes over a box: only the classes
    the pack says are evergreen or deciduous trees."""
    kinds = ",".join("'" + k.replace("'", "''") + "'"
                     for k in sorted(block["foliage"]))
    q = {"$select": f"{block['kind']},{block['shape']}",
         "$where": (f"within_box({block['shape']},{_box(bbox)}) AND "
                    f"{block['kind']} in ({kinds})"),
         "$limit": str(_LIMIT)}
    return block["url"] + "?" + urllib.parse.urlencode(q)


#: Ask again after this long without an answer. Edmonton's open-data server
#: answers a yard's box in a quarter of a second, and now and then in eight
#: (3 of 12 timed tries, whatever the query): the second ask almost always
#: beats the first.
HEDGE_S = 2.0


def fetch(url: str, *, get: Optional[Callable] = None, timeout: float = 15.0,
          hedge_s: float = HEDGE_S) -> tuple:
    """``(rows, "")`` or ``(None, why)``, why being ``http_utils``' word.
    Unanswered after ``hedge_s``, the same request is sent again and the
    first answer taken."""
    if get is None:
        from src.http_utils import get_json
        get = get_json
    from concurrent.futures import (FIRST_COMPLETED, ThreadPoolExecutor,
                                    wait)
    pool = ThreadPoolExecutor(2)
    try:
        asks = [pool.submit(get, url, timeout=timeout)]
        done, _ = wait(asks, timeout=hedge_s)
        if not done:
            asks.append(pool.submit(get, url, timeout=timeout))
            done, _ = wait(asks, return_when=FIRST_COMPLETED)
        answer = next(iter(done)).result()
        if answer[0] is None and len(asks) > 1:
            answer = next((a.result() for a in asks
                           if a.result()[0] is not None), answer)
    finally:
        pool.shutdown(wait=False)            # a slower ask ends on its own
    data, why = answer
    if data is None:
        return None, why or "unreachable"
    if not isinstance(data, list):
        return None, "unreadable"
    return data, ""


def _num(value) -> Optional[float]:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def parse_inventory(rows: list, block: dict) -> list:
    """The inventory's rows as ``{"lat", "lng", "common", "botanical",
    "genus", "trunk_cm", "planted", "where"}``; a row with no place is
    skipped."""
    f = block.get("fields") or {}
    out = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        lat, lng = _num(row.get(f.get("lat", "latitude"))), _num(
            row.get(f.get("lng", "longitude")))
        if lat is None or lng is None:
            continue
        planted = str(row.get(f.get("planted", "")) or "")[:4]
        out.append({
            "lat": lat, "lng": lng,
            "common": str(row.get(f.get("common", "")) or "").strip(),
            "botanical": str(row.get(f.get("botanical", "")) or "").strip(),
            "genus": str(row.get(f.get("genus", "")) or "").strip(),
            "trunk_cm": _num(row.get(f.get("trunk_cm", ""))),
            "planted": planted if planted.isdigit() else "",
            "where": str(row.get(f.get("where", "")) or "").strip()})
    return out


def parse_canopy(rows: list, block: dict) -> list:
    """The canopy map's rows as ``(ring [[lng, lat], …], "evergreen" |
    "deciduous")``, one a polygon's outer ring."""
    classes = block.get("foliage") or {}
    out = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        foliage = classes.get(row.get(block["kind"]))
        shape = row.get(block["shape"]) or {}
        if foliage is None or not isinstance(shape, dict):
            continue
        polys = shape.get("coordinates") or []
        if shape.get("type") == "Polygon":
            polys = [polys]
        for poly in polys:
            if poly and len(poly[0]) >= 4:
                out.append((poly[0], foliage))
    return out


# ── Names ────────────────────────────────────────────────────────────────────

def plain_common(common: str) -> str:
    """A city's inventory name said the usual way round: "Ash, Green" →
    "Green Ash", "Spruce, Colorado" → "Colorado Spruce"."""
    if "," not in common:
        return common.strip()
    head, _sep, tail = common.partition(",")
    return f"{tail.strip()} {head.strip()}".strip()


def foliage_of_genus(genus: str, trees: list) -> Optional[str]:
    """Evergreen or deciduous for a genus: what the catalogue's trees of it
    agree on, else the botany of :data:`EVERGREEN_GENERA`; ``None`` with no
    genus."""
    genus = (genus or "").strip()
    if not genus:
        return None
    seen = {fol for sci, _c, fol in trees
            if sci.split(" ", 1)[0] == genus and fol in ("evergreen",
                                                         "deciduous")}
    if len(seen) == 1:
        return seen.pop()
    return "evergreen" if genus in EVERGREEN_GENERA else "deciduous"


def names_for(record: dict, trees: list) -> dict:
    """The properties a city's tree gives the tree drawn for it: the
    catalogue's species when its scientific name is ours, else the city's
    common name, with the town tree or the fruit tree it is (V5.39), or the one
    it is nearest to, and its genus's foliage. ``trees``:
    ``existing_trees.catalogue_trees()``."""
    from src.taxon_names import binomial, is_infraspecific
    name = binomial(record.get("botanical") or "")
    if is_infraspecific(name):       # a variety of a tree is that tree
        name = " ".join(name.split()[:2])
    found = next((t for t in trees if t[0] == name), None) if name else None
    if found is not None:
        props = {"tree_species": found[0], "label": found[1]}
        if found[2] in ("evergreen", "deciduous"):
            props["tree_foliage"] = found[2]
        return props
    props = {"label": plain_common(record.get("common") or "")
             or (name or "Tree")}
    genus = record.get("genus") or name.split(" ", 1)[0]
    fruit = fruit_trees.record(name)
    sci, how = ((name, town_trees.NAMED) if fruit else town_trees.known_as(
        record.get("botanical") or "", genus) or ("", ""))
    if how == town_trees.NAMED:
        return dict(props, tree_species=sci, tree_foliage=(
            fruit or town_trees.record(sci))["deciduous_evergreen"])
    if sci:
        props["tree_like"] = sci
    fol = foliage_of_genus(genus, trees)
    if fol:
        props["tree_foliage"] = fol
    return props


def record_words(record: dict, owner_words: str = "a city tree") -> str:
    """What the city says of the tree, for its form: "A City tree
    (boulevard), trunk 17 cm, planted 1990"."""
    bits = [owner_words[:1].upper() + owner_words[1:]]
    if record.get("where"):
        bits[0] += f" ({record['where'].lower()})"
    if record.get("trunk_cm"):
        bits.append(f"trunk {record['trunk_cm']:.0f} cm")
    if record.get("planted"):
        bits.append(f"planted {record['planted']}")
    return ", ".join(bits)


# ── A tree no crown was measured for ─────────────────────────────────────────
# Street-tree sizes from the trunk: a rough rule, not fitted to any study (a
# 30 cm trunk about 11 m tall with a crown 3.3 m across its radius, a
# sapling 3 m), and said as an estimate on the tree's form. It only sizes a
# tree the survey did not see, which is a young one or one planted since.

def size_from_trunk(trunk_cm: Optional[float],
                    species: Optional[str] = None) -> tuple:
    """``(height_m, radius_m)`` estimated from a trunk's width at breast
    height; a sapling's when the trunk is not recorded. One of a ``species``
    that grows as a column is one from the start, as wide for its height as
    its kind is (V5.39)."""
    d = trunk_cm if trunk_cm and trunk_cm > 0 else 5.0
    height = min(20.0, 1.5 + 0.33 * d)
    radius = min(8.0, max(0.6, 0.11 * d))
    grown = town_trees.record(species)
    if grown and 4 * grown["mature_canopy_m"] < grown["mature_height_meters"]:
        radius = min(radius, height / 2 * grown["mature_canopy_m"]
                     / grown["mature_height_meters"])
    return round(height, 1), round(radius, 1)


def unmeasured_item(record: dict, trees: list, owner_words: str) -> dict:
    """A city tree as a scan item, its size estimated from its trunk."""
    extra = names_for(record, trees)
    height, radius = size_from_trunk(record.get("trunk_cm"),
                                     extra.get("tree_species"))
    extra["tree_record"] = record_words(record, owner_words)
    return {"kind": "tree", "lat": record["lat"], "lng": record["lng"],
            "height_m": height, "radius_m": radius,
            "label": extra.pop("label"), "source": "city",
            "foliage": extra.pop("tree_foliage", None), "extra": extra,
            "detect_confidence": "size estimated from its trunk",
            "dedupe_m": 1.5}


def name_crowns(trees_found: list, catalogue: list, owner_words: str,
                canopy_name: str = "") -> None:
    """Give each measured crown a city tree named (its ``seed``) the tree's
    name, in place; a crown the canopy map classed says whose class it is."""
    for item in trees_found:
        record = item.pop("seed", None)
        extra = item.setdefault("extra", {})
        if isinstance(record, dict):
            got = names_for(record, catalogue)
            item["label"] = got.pop("label")
            if got.get("tree_foliage"):
                item["foliage"] = got.pop("tree_foliage")
            extra.update(got)
            extra["tree_record"] = record_words(record, owner_words)
            item["source"] = "city+lidar"
        elif item.get("foliage") and canopy_name:
            extra["foliage_from"] = canopy_name
