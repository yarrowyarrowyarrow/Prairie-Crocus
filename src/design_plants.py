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
plant the number its name has in this catalogue. A plant renamed since is found
by the name it had (``common_renamed_from`` in ``data/plants_master.json``) and
takes the name it has now. One this catalogue does not have keeps its name and
gets 0, which is nobody's: it is drawn as unknown, and never as somebody else.

Nothing is written to the file until the person saves it. Qt-free, no network.
"""

from __future__ import annotations

import json
import os

from src.log import get_logger

_log = get_logger(__name__)


def _key(name) -> str:
    return " ".join(str(name or "").split()).casefold()


def _catalogue() -> dict:
    """``{number: common name}`` of this install's plants; empty with no
    database yet (a tool or a test reading a file by itself)."""
    from src.db import plants as db
    if not os.path.exists(db._DB_PATH):
        return {}
    try:
        conn = db.get_connection()
        try:
            return {int(r[0]): r[1] for r in conn.execute("SELECT id, common_name FROM plants")}
        finally:
            conn.close()
    except Exception:
        _log.warning("no catalogue to check a design's plants against", exc_info=True)
        return {}


def _former_names() -> dict:
    """``{a name a plant had: the name it has}``, from the seed file."""
    from src.resources import resource_path
    try:
        with open(resource_path("data", "plants_master.json"), encoding="utf-8") as f:
            rows = json.load(f)
    except (OSError, ValueError):
        _log.warning("could not read the plants' former names", exc_info=True)
        return {}
    return {_key(old): r["common_name"] for r in rows
            for old in [r.get("common_renamed_from")] if old}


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
    by_name = {_key(name): number for number, name in known.items()}
    former, missing = None, []
    for props in placed:
        name = _key(props.get("common_name"))
        if not name or _key(known.get(props.get("plant_id"))) == name:
            continue
        number = by_name.get(name)
        if number is None:
            former = _former_names() if former is None else former
            number = by_name.get(_key(former.get(name)))
            if number is not None:
                props["common_name"] = known[number]
        if number is None:
            if props["common_name"] not in missing:
                missing.append(props["common_name"])
            number = 0
        props["plant_id"] = number
    if missing:
        _log.warning("this catalogue has no plant called %s", ", ".join(missing))
    return missing
