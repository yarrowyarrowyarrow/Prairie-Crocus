"""
src/design_plants.py — which of the catalogue's plants each plant in a saved
design is (V4.79, F392).

A design keeps a plant's row number and its common name. The number is good
only until the catalogue is next refreshed, which an update does whenever a
plant or an animal in it has changed: the rows are written again and numbered
on from the last (``src/db/plants.py``, *Plant ids are NOT stable across a
reseed*). So every design saved before such an update opened with its plants'
names on the map and no plants behind them. Fifty-one trees, shrubs and vines
that scored 82 for habitat the day they were saved scored 0 after it, with no
flowers, no animals and no native share, and in 3D a twenty-metre poplar was a
half-metre tuft. The plant communities a person made were already re-pointed by
name (``_remap_user_polyculture_plants``); their designs never were. A design
from another computer is worse off still, for its number may be another plant's
here.

So the name decides. :func:`repoint` runs as a design is read
(``src/project.py`` ``load_project``, the one way in for a file) and gives each
plant the number its name has in this catalogue. A name still in use has always
meant the same plant: the lists of twenty-six releases from V1.64 to V4.40 were
compared with today's (V4.79). Of the thirty names no longer in use, eighteen
are plants the catalogue still has, renamed or merged with another row, and
:func:`_former_names` finds those; the plant takes the name it has now. The
other twelve left it (the introduced species, two apples and two cherries).
A plant this catalogue does not have keeps its name and gets 0, which is
nobody's: it is drawn as unknown, and never as somebody else.

Nothing is written to the file until the person saves it. Qt-free, no network.
"""

from __future__ import annotations

import json
import os

from src.log import get_logger
from src.taxon_names import binomial

_log = get_logger(__name__)

#: Names changed before anything recorded a change of name (V2.46 to V2.54),
#: and the species each was. A later one is recorded where it is made:
#: ``scripts/rename_common_name.py`` and ``scripts/remove_taxon.py``.
UNRECORDED = {
    "Prairie Smoke": "Geum triflorum",
    "Old Man's Whiskers (Prairie Smoke)": "Geum triflorum",
    "Valerian": "Valeriana sitchensis",
}


def _key(name) -> str:
    return " ".join(str(name or "").split()).casefold()


def _catalogue() -> dict:
    """``{number: (common name, scientific name)}`` of this install's plants;
    empty with no database yet (a tool or a test reading a file by itself)."""
    from src.db import plants as db
    if not os.path.exists(db._DB_PATH):
        return {}
    try:
        conn = db.get_connection()
        try:
            return {int(r[0]): (r[1], r[2]) for r in conn.execute(
                "SELECT id, common_name, scientific_name FROM plants")}
        finally:
            conn.close()
    except Exception:
        _log.warning("no catalogue to check a design's plants against", exc_info=True)
        return {}


def _seed(name: str):
    from src.resources import resource_path
    try:
        with open(resource_path("data", name), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        _log.warning("could not read the plants' former names in %s", name, exc_info=True)
        return {}


def _former_names() -> dict:
    """``{a common name a plant had: its species}``. A name is followed to the
    species and not to the next name, which may have changed again since.

    A row says what it was called before (``common_renamed_from``, one name or
    a list). A row merged into another left its name in
    ``data/excluded_taxa.json``. A species taken out of the catalogue left its
    name there too, with another to plant instead, and that one is never put in
    its place: what somebody planted is theirs to say.
    """
    out = {_key(old): _key(species) for old, species in UNRECORDED.items()}
    for taxon in (_seed("excluded_taxa.json") or {}).get("taxa") or []:
        if str(taxon.get("reason")).startswith(("merged_into_", "duplicate_of_")):
            for old in taxon.get("common_names") or []:
                out[_key(old)] = _key(binomial(taxon.get("substitute")))
    for row in _seed("plants_master.json") or []:
        old = row.get("common_renamed_from") or []
        for name in [old] if isinstance(old, str) else old:
            out[_key(name)] = _key(binomial(row["scientific_name"]))
    return out


def repoint(data: dict) -> list:
    """Give every plant in ``data`` (a design as read) its number in this
    catalogue, in place. Returns the names this catalogue does not have, each
    once. With no catalogue to ask, and for a plant with no name to go by,
    nothing is touched."""
    placed = [f["properties"] for f in data.get("features") or []
              if ((f or {}).get("properties") or {}).get("element_type") == "plant"]
    known = _catalogue() if placed else {}
    if not known:
        return []
    by_name = {_key(common): number for number, (common, _s) in known.items()}
    by_species = {_key(binomial(s)): number for number, (_c, s) in known.items()}
    former, missing = None, []
    for props in placed:
        name = _key(props.get("common_name"))
        if not name:
            continue
        number = by_name.get(name)
        if number is None:
            former = _former_names() if former is None else former
            number = by_species.get(former.get(name))
            if number is not None:
                props["common_name"] = known[number][0]
        if number is None:
            if props["common_name"] not in missing:
                missing.append(props["common_name"])
            number = 0
        props["plant_id"] = number
    if missing:
        _log.warning("this catalogue has no plant called %s", ", ".join(missing))
    return missing


def told_apart(placed) -> list:
    """``placed`` (placed-plant dicts) with a number of its own, below nought,
    for each kind this catalogue does not have: a list that goes by number read
    "Goodland Apple ×5" for three cherries and two apples, all of them 0
    (V5.11). The same plants in the same order get the same numbers, so a list
    and a drawing made apart agree."""
    own: dict = {}
    return [dict(p, plant_id=own.setdefault(_key(p["common_name"]), -1 - len(own)))
            if p.get("plant_id") == 0 and p.get("common_name") else p
            for p in placed or []]


def kind_of(placed, number: int) -> list:
    """The plants in ``placed`` of the kind that a list made by
    :func:`told_apart` calls ``number``: the same records, not copies."""
    placed = list(placed or [])
    return [p for p, told in zip(placed, told_apart(placed))
            if told.get("plant_id") == number]
