"""
scene3d_picker.py — the Fly door's one choice: which creature to fly as
(V4.03, F282 inside F327; planned in docs/plans/V4.02-three-doors.md).

Design principle P5 (make the invisible ecology visible) and P9 (uncertainty
is a feature: an animal with no record near the yard is never out of reach)
— see docs/DESIGN_PHILOSOPHY.md.

Fly's one choice is the creature, and the list it chose from had 721 entries:
338 bees and 343 butterflies and moths under 40 headings, 206 of them with an
English name. A person who wanted to fly as something that visits their own
yard had to know its genus, and typing could not search it (F89's last part).

:func:`visitors` is the short list the Fly door opens on: the creatures in the
list (``scene3d_creatures.rows``) that this design's plants are food for and
that the Overview may name for this yard (``through_the_year.nameable``: one
species with an English name, recorded near the yard, or any outside every
region pack), the ones on the most of the design's kinds first
(``what_it_feeds.animals_fed``'s order), at most :data:`SHORT`. The whole list
stays one choice away, and :func:`matching` is what typing searches it with.

Qt-free: ``scene3d_creature_list`` shows what this decides.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Callable, Iterable, Optional

#: How many of the design's visitors the Fly door offers before "More…".
SHORT = 12


def visitors(listed: list, plant_ids: Iterable[int], *, records=None,
             fed: Optional[Callable] = None, limit: int = SHORT) -> list:
    """Indexes into ``listed`` (``scene3d_creatures.rows``) of this design's
    visitors, most of its kinds first, then by name; ``[]`` for a design with
    nothing planted, or when nothing it holds is food for a listed creature.

    ``records`` is the yard's (``what_it_feeds.yard_records``; ``None``
    outside every pack, where every animal may be named). ``fed`` is
    injectable for tests: ``plant_ids -> [{fauna_id, name, scientific_name,
    food, plants}, ...]`` in ``what_it_feeds.animals_fed``'s order."""
    ids = sorted({int(p) for p in plant_ids or () if p is not None})
    by_fid = {c["fid"]: i for i, (_label, c) in enumerate(listed or ())
              if c is not None}
    if not ids or not by_fid:
        return []
    from src.through_the_year import nameable
    try:
        if fed is None:
            from src.what_it_feeds import animals_fed as fed
        animals = fed(ids)
    except Exception:      # noqa: BLE001 — a data fault leaves the whole list
        return []
    out: list = []
    for animal in animals:
        index = by_fid.get(animal.get("fauna_id"))
        if index is None or index in out or not animal.get("food"):
            continue
        # The list's own names decide: the catalogue row it was built from.
        if not nameable(records, listed[index][1]):
            continue
        out.append(index)
        if len(out) >= limit:
            break
    return out


def _words(text: str) -> list:
    """Lower case, accents off, split at anything not a letter or a digit:
    "Hunt's Bumble Bee" is hunt, s, bumble, bee; "Mélissodes" is found by
    "melissodes"."""
    decomposed = unicodedata.normalize("NFKD", text or "")
    plain = "".join(ch for ch in decomposed
                    if not unicodedata.combining(ch)).lower()
    return re.findall(r"[a-z0-9]+", plain)


def matching(listed: list, text: str) -> list:
    """Indexes of the creatures in ``listed`` where every word typed starts
    a word of the English or the Latin name, in list order (headings are
    never matched); every creature for nothing typed. "tern" finds *Bombus
    ternarius* and not the Western Bumble Bee."""
    typed = _words(text)
    out = []
    for index, (_label, creature) in enumerate(listed or ()):
        if creature is None:
            continue
        names = _words(f"{creature.get('name', '')} "
                       f"{creature.get('scientific_name', '')}")
        if all(any(n.startswith(t) for n in names) for t in typed):
            out.append(index)
    return out


def photo(fid: int, *, get: Optional[Callable] = None,
          cached: Optional[Callable] = None) -> dict:
    """The creature's photograph, if one is already cached: ``{path,
    attribution, licence}``, or ``{}``. Never reaches the network
    (``image_cache.get_cached_image``): a photograph not fetched yet is
    simply not shown, and none is ever made up (P9)."""
    try:
        if get is None:
            from src.db.fauna import get_fauna as get
        if cached is None:
            from src.image_cache import get_cached_image as cached
        row = get(int(fid)) or {}
        path = cached(row.get("image_url") or "")
    except Exception:      # noqa: BLE001 — a photograph is a nicety
        return {}
    if not path:
        return {}
    return {"path": path,
            "attribution": row.get("image_attribution") or "",
            "licence": row.get("image_license") or ""}
