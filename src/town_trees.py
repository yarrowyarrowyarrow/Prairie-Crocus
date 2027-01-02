"""
town_trees.py — the trees people plant in town, which are in no catalogue of
native plants: Green Ash, Colorado Blue Spruce, the crabapples, lindens and the
rest (V5.39, F585), and the flowering trees of its yards (V5.46, F588).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

The catalogue is of native plants alone (V2.80), and most of what stands along
an Edmonton street is not one. Of the 495,739 trees in the City's own list, 37
in a hundred are of a kind the catalogue has; every other was drawn in 3D as a
Trembling Aspen or a White Spruce, whatever it was, and the biggest thing in
most yards is the neighbours' trees. So each of the commonest has a row in
``data/town_trees.json``, under the catalogue's own field names, as the fruit
trees have theirs (``src/fruit_trees.py``): what draws and shades a catalogue
tree draws and shades one of these, and nothing of it is written twice.

**None of these is ever one to plant.** A row is what a tree that *stands
already* is (``existing_tree``, ``src/existing_trees.py``): the scan's answer for
a tree the City names, or the person's own in *What it is*. No plan proposes
one, and no count, score, food page or buying list says anything of it.

Two ways a name comes to one:

* :func:`known_as`, a botanical name as a city writes it, by the longest part of
  it that the file has (``Malus x adstringens Thunderchild``, ``Larix siberica``,
  which is how Edmonton spells it): **its own kind**, or the tree **nearest to
  it** where it has no body of its own. A Manchurian Ash is drawn as a Green
  Ash, a Siberian Elm as an American, and the tree's form says so; where nothing
  is near (a Silver Maple) it stays a plain broadleaf or conifer stand-in;
* :func:`by_label`, for a tree named only in words: one scanned before these
  were known, or a label a person typed. It is read from its end, longest
  first, so that *Mountain Ash* is none of the ashes, and it never goes against
  what has been said of its leaves.

Qt-free, and reads no database.
"""

from __future__ import annotations

import functools
import json
import os
import re
from typing import Optional

#: How a name comes to a tree: it is that kind, or the kind nearest to it.
NAMED, KIN = "named", "kin"


@functools.lru_cache(maxsize=1)
def _doc() -> dict:
    from src.resources import resource_path                  # noqa: PLC0415
    path = os.path.join(resource_path("data"), "town_trees.json")
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        return doc if isinstance(doc, dict) else {}
    except (OSError, ValueError):
        return {}


@functools.lru_cache(maxsize=1)
def trees() -> tuple:
    """The records, by name. Shared: never change one."""
    return tuple(_doc().get("trees") or ())


def record(scientific_name: Optional[str]) -> Optional[dict]:
    """The record of a town tree by its scientific name, or ``None``."""
    return next((t for t in trees()
                 if t["scientific_name"] == scientific_name), None)


def catalogue() -> list:
    """The trees as ``existing_trees.catalogue_trees`` gives the catalogue's:
    ``(scientific_name, name, foliage)``."""
    return [(t["scientific_name"], t["common_name"], t["deciduous_evergreen"])
            for t in trees()]


@functools.lru_cache(maxsize=1)
def _botanical() -> dict:
    """``{a botanical name, in small letters: (scientific name, how)}``."""
    out = {name.lower(): (sci, KIN) for name, sci
           in (_doc().get("kin") or {}).items()}
    for rec in trees():
        for name in (rec["scientific_name"], *rec.get("also_written", ())):
            out[name.lower()] = (rec["scientific_name"], NAMED)
    return out


@functools.lru_cache(maxsize=4096)
def known_as(botanical: str, genus: str = "") -> Optional[tuple]:
    """``(scientific name, NAMED or KIN)`` of the tree that draws a botanical
    name, as a city writes it, cultivar and all: by the longest part of the
    name that is known, then by ``genus``; ``None`` where nothing is near."""
    words = (botanical or "").lower().split()
    names = [" ".join(words[:n]) for n in range(len(words), 0, -1)]
    for name in names + [(genus or "").lower()]:
        if name in _botanical():
            sci, how = _botanical()[name]
            return (sci, how) if sci else None
    return None


@functools.lru_cache(maxsize=1)
def _words() -> dict:
    """``{words a label ends in: (scientific name, leaves, how)}``."""
    out = {words: (sci, leaves, *(how or [KIN])) for words, (sci, leaves, *how)
           in (_doc().get("words") or {}).items()}
    for rec in trees():
        for words in rec.get("called", ()):
            out[words] = (rec["scientific_name"], rec["deciduous_evergreen"],
                          NAMED)
    return out


def by_label(label, foliage: str = "") -> Optional[tuple]:
    """``(scientific name, NAMED or KIN)`` of the tree a label names, by the
    words it ends in, or ``None``. Never one whose leaves are not as
    ``foliage`` has them: a conifer called *Ash* is somebody's joke."""
    return _by_words(str(label or "")[-60:], foliage)


@functools.lru_cache(maxsize=4096)
def _by_words(label: str, foliage: str) -> Optional[tuple]:
    words = re.findall(r"[a-z]+", label.lower().replace("'", ""))
    while words and words[-1] in ("tree", "trees"):
        words.pop()
    for n in range(min(4, len(words)), 0, -1):
        found = _words().get(" ".join(words[-n:]))
        if found is not None:
            sci, leaves, how = found
            return (sci, how) if sci and foliage in ("", leaves) else None
    return None


def made_since(label, like: str, foliage: str = "") -> Optional[tuple]:
    """``(scientific name, NAMED)`` of the tree a label names, where a scan could
    say only that it was nearest to ``like`` before that tree was made here (a
    Mayday was a Pin Cherry until V5.46: the record's ``was_like``); else
    ``None``, and the scan's word stands. It knew more than the label says: a
    Colorado Spruce that is no blue one is a White Spruce."""
    said = by_label(label, foliage)
    return said if said and (record(said[0]) or {}).get(
        "was_like") == like else None


#: What a record holds beside the catalogue's own fields, and of what sort.
_ITS_OWN = {"leaf_data_citation": str, "also_written": list, "called": list}


def faults() -> list:
    """What is wrong with ``data/town_trees.json``, as sentences, for the data
    gate (``data_quality.validate_all``): each row by the catalogue's own rules
    for a plant, and then what only these have."""
    from src.data_quality import validate_records            # noqa: PLC0415
    rows, said = trees(), "town_trees.json"
    if not rows:
        return [f"{said}: it has no trees, or cannot be read"]
    errors, _warnings = validate_records(rows, said)
    for rec in rows:
        errors += [f"{said}: {rec.get('common_name')}: {field} is not given"
                   for field, sort in _ITS_OWN.items()
                   if not isinstance(rec.get(field), sort)]
        # How late it turns and is bare (scene_season.py): past six weeks it
        # would stand in the snow in leaf.
        errors += [f"{said}: {rec.get('common_name')}: {field} is no whole "
                   "number of days from 1 to 42"
                   for field in ("turns_late", "falls_late") if field in rec
                   and not (type(rec[field]) is int and 1 <= rec[field] <= 42)]
    if len({r["scientific_name"] for r in rows}) < len(rows):
        errors.append(f"{said}: two trees go by one name")
    return errors
