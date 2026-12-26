"""
poison_words.py — the plants of a design that are rated poisonous, named (F410,
V5.05; docs/plans/V5.05-four-fixes-before-it-is-shared.md).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

The catalogue rates a plant for people and for pets: high, low, or nothing,
which is most of them and means nobody has looked. *About this plan* names
what is rated high (:func:`line`); the printed plan and its text name what is
rated at all, and say that the rest are not checked (:func:`lines`). A design
with nothing rated is said nothing about. The words are the plant pages' own
("Poisonous to pets if eaten", "Low poison risk to people", "Not checked for
poison"), so a person meets one wording.

What a plan leaves out is ``src/plan_leaves_out.py``'s. Qt-free.
"""

from __future__ import annotations

from typing import Callable, Iterable, Optional

#: The two ratings, and who each is about, in the order they are said.
RATINGS = (("toxicity_humans", "people"), ("toxicity_pets", "pets"))
#: Said after the names in print. A blank is not a promise (P9).
REST = "The rest are not checked for poison."


def _join(words: list) -> str:
    return (", ".join(words[:-1]) + " and " + words[-1]
            if len(words) > 1 else "".join(words))


def _rows(plant_ids: Iterable, get_plant: Optional[Callable]) -> list:
    """Each plant's row once, by name."""
    if get_plant is None:
        from src.db.plants import get_plant                   # noqa: PLC0415
    rows = {}
    for pid in plant_ids or ():
        if pid is not None and pid not in rows:
            rows[pid] = get_plant(pid) or {}
    return sorted((r for r in rows.values() if r.get("common_name")),
                  key=lambda r: r["common_name"].lower())


def _groups(rows: list, level: str) -> list:
    """``[(who, names)]`` at ``level``: people and pets first, then people
    alone, then pets alone."""
    found: dict = {}
    for r in rows:
        who = tuple(w for field, w in RATINGS if r.get(field) == level)
        found.setdefault(who, []).append(r["common_name"])
    return [(_join(list(who)), _join(found[who]))
            for who in (("people", "pets"), ("people",), ("pets",))
            if who in found]


def _high(rows: list) -> str:
    return " ".join(f"Poisonous to {who} if eaten: {names}."
                    for who, names in _groups(rows, "high"))


def line(plant_ids: Iterable, get_plant: Optional[Callable] = None) -> str:
    """What a design holds that is rated highly poisonous: "Poisonous to pets
    if eaten: Chokecherry." ``""`` when it holds none."""
    return _high(_rows(plant_ids, get_plant))


def lines(plant_ids: Iterable, get_plant: Optional[Callable] = None) -> list:
    """The printed plan's lines, two at most: what is rated high, then what is
    rated low with who for, the last ending with :data:`REST`. A plant can be
    in both: Chokecherry is a low risk to people. ``[]`` when nothing is
    rated."""
    rows = _rows(plant_ids, get_plant)
    low = "; ".join(f"{names} ({who})" for who, names in _groups(rows, "low"))
    out = [said for said in (_high(rows),
                             f"Low poison risk: {low}." if low else "")
           if said]
    if out and any(not any(r.get(field) for field, _who in RATINGS)
                   for r in rows):
        out[-1] += " " + REST
    return out
