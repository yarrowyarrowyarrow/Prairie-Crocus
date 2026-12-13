"""
field_journal.py — the field journal: who you have met in the 3D garden, and
who you have caught (V4.13, F329; planned in
docs/plans/V4.13-a-net-and-a-journal.md).

Design principle P11 (the body and the site know things the screen does not:
a catch is a walk up to an animal, and the journal is the record of having
gone) and P13 (a native planting has to be loved to survive: the reason to
look closely) — see docs/DESIGN_PHILOSOPHY.md.

The app has written a ledger of every species a person found since V2.43
(``src/db/progress.py``, ``discovered_species``) and shown it nowhere. This is
what the Walk door's 📓 *Field journal* shows of it, as data;
``html/scene3d/28d-journal.js`` draws it.

* **The animals only.** The ledger keeps plants as well (each one planted or
  looked at), but a journal of who you met is a list of creatures; the
  plants are counted in one line under it.
* **Caught, then seen**, each newest first. A catch is said as one; anything
  else (a card opened, a creature clicked) is "seen". How it was first met is
  not kept apart from a catch (``progress.record_seen``).
* **Looked up both ways.** The viewer records an animal by its common name,
  in a column called ``scientific_name``, and other callers by the
  scientific name. A name the catalogue no longer has (a rename since) is
  still listed, by the name recorded, with no photograph: a record somebody
  made is never dropped (P9: unknown is not absent).
* **Photographs** are the cards' own (``scene_dossier._photo``): from the
  cache only, credited, or none.

Qt-free; nothing here raises.
"""

from __future__ import annotations

import datetime
from typing import Callable, Iterable, Optional

#: What the journal says before anything is in it.
EMPTY_WORDS = ("Nothing yet. Take the 🥅 Net, walk up to an insect until a "
               "ring appears round it, and swing; or click a creature with "
               "🔍 Look closer. Everyone you meet is kept here.")

#: Where a sighting was, in words: the 3D view of your design, or one of the
#: reference plantings' windows (their community key).
DESIGN_WHERE = "design"

#: The month's short name, not the locale's: every other word here is English.
_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep",
           "Oct", "Nov", "Dec")

_TAXON_LABEL = {
    "bee": "native bee", "lepidoptera": "butterfly or moth", "bird": "bird",
    "other_insect": "insect", "mammal": "mammal",
}


def build(ledger: Iterable[dict], fauna: Iterable[dict], *,
          photo: Optional[Callable[[dict], Optional[dict]]] = None,
          now: Optional[datetime.datetime] = None) -> dict:
    """The journal's block: ``{head, caught, seen, plants, empty}``.

    ``ledger`` is ``progress.ledger()`` output, newest first; ``fauna`` the
    catalogue's rows (``fauna.list_fauna()``); ``photo`` turns a row into
    ``{key, credit}`` or ``None``. Each entry is ``{name, scientific,
    group, label, caught, first, last, times, where, photo?}``.
    """
    by_name: dict = {}
    for row in fauna or ():
        for key in (row.get("scientific_name"), row.get("common_name")):
            key = (key or "").strip().lower()
            if key and key not in by_name:
                by_name[key] = row
    caught, seen, plants, done = [], [], 0, set()
    for rec in ledger or ():
        if rec.get("kind") == "plant":
            plants += 1
            continue
        if rec.get("kind") != "fauna":
            continue
        recorded = (rec.get("name") or "").strip()
        row = by_name.get(recorded.lower()) or {}
        # One entry per animal, whichever name it was recorded by.
        ident = row.get("id") if row else recorded.lower()
        if not recorded or ident in done:
            continue
        done.add(ident)
        entry = _entry(rec, row, recorded, photo, now)
        (caught if entry["caught"] else seen).append(entry)
    met = len(caught) + len(seen)
    return {"head": _head(met, len(caught)), "caught": caught, "seen": seen,
            "plants": _plants_words(plants),
            "empty": "" if met else EMPTY_WORDS}


def _entry(rec: dict, row: dict, recorded: str, photo, now) -> dict:
    group = row.get("taxon") or ""
    out = {
        "name": row.get("common_name") or recorded,
        "scientific": row.get("scientific_name") or "",
        "group": group,
        "label": _TAXON_LABEL.get(group, ""),
        "caught": rec.get("how") == "caught",
        "first": date_words(rec.get("first_seen_at"), now),
        "last": date_words(rec.get("last_seen_at"), now),
        "times": int(rec.get("times_seen") or 1),
        "where": where_words(rec.get("where_seen")),
    }
    if row and photo is not None:
        try:
            pic = photo(row)
        except Exception:                                  # noqa: BLE001
            pic = None
        if pic:
            out["photo"] = pic
    return out


def _head(met: int, caught: int) -> str:
    if not met:
        return ""
    words = f"{met} {'creature' if met == 1 else 'creatures'} met"
    if caught:
        words += f" · {caught} caught"
    return words


def _plants_words(n: int) -> str:
    if not n:
        return ""
    return (f"And {n} {'plant' if n == 1 else 'plants'} planted or looked at "
            "closely.")


def date_words(stamp, now: Optional[datetime.datetime] = None) -> str:
    """An ISO stamp as the day it was, on this computer's clock: *today*,
    *yesterday*, *14 Jul*, or *14 Jul 2025* in another year. Blank for a
    stamp that does not read."""
    try:
        when = datetime.datetime.fromisoformat(str(stamp))
    except (TypeError, ValueError):
        return ""
    if when.tzinfo is not None:
        when = when.astimezone()
    today = (now or datetime.datetime.now()).date()
    day = when.date()
    if day == today:
        return "today"
    if (today - day).days == 1:
        return "yesterday"
    words = f"{day.day} {_MONTHS[day.month - 1]}"
    return words if day.year == today.year else f"{words} {day.year}"


def where_words(where) -> str:
    """Your garden, a reference planting, or nothing said."""
    where = (where or "").strip()
    if not where:
        return ""
    return "in your garden" if where == DESIGN_WHERE else \
        "in a reference planting"


def from_database() -> dict:
    """The journal as the database holds it now. A database that cannot be
    read gives an empty journal, never an error in front of a walk."""
    try:
        from src.db import progress
        from src.db.fauna import list_fauna
        from src.scene_dossier import _photo
        return build(progress.ledger(), list_fauna(), photo=_photo)
    except Exception:                                      # noqa: BLE001
        return build((), ())
