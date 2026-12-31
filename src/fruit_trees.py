"""
fruit_trees.py — the fruit trees a yard can hold: apple, pear, plum and sour
cherry (V5.21, F527).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

The owner, 29 December 2026, of the park: *"orchard style fruit trees (apple,
pear, plum, cherry). These fruit trees will need to be rendered properly in
3D."* The catalogue is of native plants alone since V2.80, and a garden apple is
native to nowhere here. So a fruit tree is **a thing in the yard**, as a bench is
(Placement › Yard › Around the yard), and never a plant of the design: the
native count, the habitat score, the food pages and the plant list say nothing
of it. Its record is a row of ``data/fruit_trees.json`` under the catalogue's own
field names, so that everything which draws, shades and grows a catalogue tree
draws, shades and grows one of these, and nothing of it is written twice.

It is stored as a tree of the yard (``existing_tree``, ``src/existing_trees.py``)
whose kind is one of these. **Two things are told apart by one mark**
(:data:`MARK`): one that stands there already is drawn at the size a person gives
it, in every year; one **planted now** starts as nursery stock, and the size a
person gives is what it grows to (:func:`size_in`).

Qt-free, and reads no database.
"""

from __future__ import annotations

import functools
import json
import os
from typing import Optional

#: The property of a tree that goes in with the design, and is not there yet.
MARK = "to_plant"


@functools.lru_cache(maxsize=1)
def trees() -> tuple:
    """The records, in the order a list shows them. Shared: never change one."""
    from src.resources import resource_path                  # noqa: PLC0415
    path = os.path.join(resource_path("data"), "fruit_trees.json")
    try:
        with open(path, encoding="utf-8") as f:
            return tuple(json.load(f)["trees"])
    except (OSError, ValueError, KeyError):
        return ()


def by_key(key: str) -> Optional[dict]:
    return next((t for t in trees() if t["key"] == key), None)


def record(scientific_name: Optional[str]) -> Optional[dict]:
    """The record of a fruit tree by its scientific name, or ``None``."""
    return next((t for t in trees()
                 if t["scientific_name"] == scientific_name), None)


def catalogue() -> list:
    """The trees as ``existing_trees.catalogue_trees`` gives the catalogue's:
    ``(scientific_name, name, foliage)``."""
    return [(t["scientific_name"], tree_name(t), t["deciduous_evergreen"])
            for t in trees()]


def to_plant(props: Optional[dict]) -> Optional[dict]:
    """The record of a tree that is planted with the design, from its
    properties; ``None`` for a tree already there, and for anything else."""
    props = props or {}
    if not props.get(MARK):
        return None
    return record(props.get("tree_species"))


def props_for(key: str, height_m: float, crown_m: float) -> dict:
    """What a fruit tree to plant is stored with, at the size it grows to."""
    rec = by_key(key) or trees()[0]
    return {"element_type": "existing_tree", MARK: True,
            "tree_species": rec["scientific_name"], "label": tree_name(rec),
            "tree_foliage": rec["deciduous_evergreen"],
            "height_m": round(float(height_m), 1),
            "canopy_radius_m": round(float(crown_m) / 2.0, 2),
            "size_m": round(float(crown_m), 1), "struct_id": "existing_tree"}


#: A fruit tree to plant on the map: the green of what is planted, where a
#: tree already there is ochre, and its own fruit where there is an emoji of
#: it (there is none of a plum).
_MAP_COLOURS = {"color": "#558b2f", "fill_color": "#9ccc65"}
_FRUIT = {"apple": "\U0001F34E", "pear": "\U0001F350", "cherry": "\U0001F352"}


def map_look(props: Optional[dict]) -> dict:
    """What the map draws a tree to plant with instead of a standing tree's
    look, and the mark its menu goes by; ``{}`` for any other tree."""
    rec = to_plant(props)
    if rec is None:
        return {}
    return dict(_MAP_COLOURS, icon=_FRUIT.get(rec["key"], "\U0001F333"),
                tree_species=rec["scientific_name"], **{MARK: True})


def growing(props: dict) -> Optional[dict]:
    """The few properties :func:`size_in` reads, of a tree to plant; ``None``
    for one that stands there already and stays the size it is."""
    if to_plant(props) is None:
        return None
    return {k: props[k] for k in (MARK, "tree_species", "height_m",
                                  "canopy_radius_m", "stage_year",
                                  "planted_year") if k in props}


def bears(props: dict, year: Optional[int]) -> bool:
    """Whether a planted tree is old enough to flower and fruit in ``year``
    of the timeline (0: grown)."""
    from src.scene3d import first_summer, summers_standing   # noqa: PLC0415
    rec = to_plant(props)
    if rec is None:
        return False
    summer = summers_standing(year or 0, first_summer(props))
    return summer == 0 or summer >= int(rec["bears_from"])


def grown_size(props: dict) -> tuple:
    """``(height_m, crown_m)`` when it is grown, as the person gave it."""
    rec = record(props.get("tree_species")) or {}
    crown = 2 * float(props.get("canopy_radius_m") or 0)
    return (float(props.get("height_m") or rec.get("mature_height_meters") or 4.0),
            crown or float(rec.get("mature_canopy_m") or 4.0))


def as_plant(props: dict) -> Optional[dict]:
    """A planted fruit tree as a plant's record: its kind's, at the size the
    person says it grows to. What works a plant's size out works its out too."""
    rec = to_plant(props)
    if rec is None:
        return None
    high, wide = grown_size(props)
    return dict(rec, mature_height_meters=high, mature_canopy_m=wide)


def size_in(props: dict, year: Optional[int]) -> tuple:
    """``(height_m, crown_m)`` of a planted fruit tree in ``year`` of the
    timeline (0 or ``None``: grown), counted from the year it goes in."""
    from src.scene3d import first_summer, growth_shares, summers_standing  # noqa: PLC0415
    plant = as_plant(props)
    if plant is None:
        return grown_size(props)
    tall, wide = growth_shares(plant, summers_standing(year or 0,
                                                       first_summer(props)))
    return (plant["mature_height_meters"] * tall,
            plant["mature_canopy_m"] * wide)


def structure(props: dict) -> Optional[dict]:
    """A planted fruit tree as ``yard_kinds.structure_defs`` hands a thing of
    the yard on: what it costs and the hours it asks for. It counts for no
    habitat: no list of what does holds its id."""
    rec = to_plant(props)
    if rec is None:
        return None
    return {"id": f"fruit_{rec['key']}", "name": tree_name(rec),
            "category": "Fruit tree",
            "install_cost_cad": [rec["price_low_cad"], rec["price_high_cad"]],
            "maintenance_hours_year": rec["maintenance_hours_year"]}


def tree_name(rec: dict) -> str:
    """"Apple tree", "Sour cherry tree"."""
    return f"{rec['common_name'].capitalize()} tree"


#: The yearly jobs, by kind (``maintenance_calendar.structure_care``): fruit
#: trees are pruned while they sleep, after the worst of the cold, and black
#: knot is cut out of a plum or a cherry before its buds open (the City of
#: Edmonton: between late fall and early spring, when it is easiest to see).
_PRUNE = "prune while it sleeps: crossing, broken and upright shoots"
_KNOT = ("prune while it sleeps, and cut black knot out well below the swelling; "
         "bag the cuttings")


def care() -> dict:
    """``{structure id: (month, job)}``."""
    return {f"fruit_{t['key']}": (3, f"{tree_name(t)}: "
                                     f"{_KNOT if t.get('black_knot') else _PRUNE}")
            for t in trees()}


def needs(rec: dict) -> str:
    """What a person has to know before they choose this one, in a line or
    two: whether it sets fruit alone, how soon, and what is poisonous."""
    alone = (f"It sets fruit only with {rec['partner']}." if rec.get("partner")
             else "It sets fruit alone.")
    soon = f"It bears after about {rec['bears_from']} years."
    return " ".join(w for w in (alone, soon, rec.get("poison") or "") if w)


def hardy_words(rec: dict, pack=None) -> str:
    """The kinds a region's pack says are hardy there, or ""."""
    from src import region                                   # noqa: PLC0415
    pack = pack or region.default()
    names = list((pack.fruit_trees or {}).get(rec["key"]) or ())
    if not names:
        return ""
    said = " and ".join([", ".join(names[:-1])] * (len(names) > 1)
                        + names[-1:])
    return f"Hardy around {pack.short}: {said}."


#: What each record holds beside the catalogue's own fields, and of what sort.
_ITS_OWN = {"key": str, "size_words": str, "bears_from": int,
            "grown_years": int, "price_low_cad": (int, float),
            "price_high_cad": (int, float),
            "maintenance_hours_year": (int, float), "leaf_data_citation": str}


def faults() -> list:
    """What is wrong with ``data/fruit_trees.json``, as sentences, for the data
    gate (``data_quality.validate_all``): each row by the catalogue's own rules
    for a plant, and then what only a fruit tree has."""
    from src.data_quality import validate_records            # noqa: PLC0415
    rows, said = trees(), "fruit_trees.json"
    if not rows:
        return [f"{said}: it has no trees, or cannot be read"]
    errors, _warnings = validate_records(rows, said)
    for rec in rows:
        errors += [f"{said}: {rec.get('common_name')}: {field} is not given"
                   for field, sort in _ITS_OWN.items()
                   if not isinstance(rec.get(field), sort) or not rec[field]]
    if len({r.get("key") for r in rows}) < len(rows):
        errors.append(f"{said}: two trees go by one key")
    return errors


def size_words(rec: dict) -> str:
    """How far one such tree is from another, under the box a height is typed
    in: "3 to 6 m tall, by the kind and by the root it is grafted on."."""
    return (f"{rec['size_words']} tall, by the kind and by the root it is "
            "grafted on. The label says.")
