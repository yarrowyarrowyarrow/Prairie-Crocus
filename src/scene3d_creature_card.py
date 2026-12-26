"""
scene3d_creature_card.py — a creature's card beside the *Fly as…* list, and
its photograph in each row (V4.18, F282's last part;
``docs/plans/V4.18-the-flyover-presents.md``).

Design principle P5 (make the invisible ecology visible) and P9 (unknown is
not absent) — see docs/DESIGN_PHILOSOPHY.md.

The list of every bee, butterfly and moth (``scene3d_creature_list``) is the
one place a person meets a creature they do not know, and it was a list of
names. Each row now carries the creature's photograph where the photo cache
has one, and the list's creature has a card beside it: who it is, how it
lives, and which of this design's plants it is recorded on.

**The card is the picture's card** (``scene_dossier``): a creature the design
feeds has its entry in the window's last dossier, with its ``uses``; any other
is read by ``scene_dossier.fauna_card`` and says that no plant here is
recorded as its food, which is not the same as none being (P9).

**A photograph is never without its credit** (V2.29): in a row the credit is
the row's second line, and on the card it is under the photograph. Photos are
the cache's only (``scene3d_picker.photo``): never fetched here, none made up.

:func:`card_html` and :func:`row_words` are Qt-free; the dialog draws them.
"""

from __future__ import annotations

from html import escape
from typing import Callable, Optional

#: What the card says when no plant in the design is recorded as its food.
NOT_RECORDED = ("No plant in this design is recorded as its food. That is "
                "not the same as none being: a record is what someone "
                "wrote down.")


def credit_for(found: dict) -> str:
    """The short credit for a cached photograph (``{attribution,
    licence}``), or its attribution whole, or ``""``."""
    if not found:
        return ""
    from src.photo_tiles import short_credit
    return (short_credit(found.get("attribution") or "",
                         found.get("licence") or "")
            or found.get("attribution") or "")


def cached_photos(fids, *, query: Optional[Callable] = None,
                  cached: Optional[Callable] = None) -> dict:
    """``{fid: {path, attribution, licence}}`` for every creature among
    ``fids`` whose photograph the cache already holds and can be credited:
    one query for the whole list (it is 721 long), never the network."""
    want = sorted({int(f) for f in fids if f is not None})
    if not want:
        return {}
    try:
        if cached is None:
            from src.image_cache import get_cached_image as cached
        if query is None:
            from src.db.plants import get_connection
            conn = get_connection()
            try:
                marks = ",".join("?" * len(want))
                rows = [dict(r) for r in conn.execute(
                    "SELECT id, image_url, image_attribution, image_license "
                    f"FROM fauna WHERE id IN ({marks})", want)]
            finally:
                conn.close()
        else:
            rows = query(want)
    except Exception:          # noqa: BLE001 — a photograph is a nicety
        return {}
    out = {}
    for r in rows:
        url = (r.get("image_url") or "").strip()
        path = cached(url) if url else None
        # A photograph that cannot say whose it is is not shown (V2.29).
        if path and (r.get("image_attribution") or "").strip():
            out[int(r["id"])] = {"path": path,
                                 "attribution": r.get("image_attribution") or "",
                                 "licence": r.get("image_license") or ""}
    return out


def row_words(text: str, credit: str) -> str:
    """A row's words: the name, and under it the photograph's credit when
    the row shows one."""
    return f"{text}\n📷 {credit}" if credit else text


def entry_for(creature: dict, dossier: Optional[dict], *,
              card: Optional[Callable] = None) -> dict:
    """The card for ``creature`` (a ``scene3d_creatures`` row: ``fid``,
    ``name``): the dossier's, which carries what it uses here, else one
    read by id with no uses."""
    if not creature:
        return {}
    entry = ((dossier or {}).get("fauna") or {}).get(creature.get("name"))
    if entry:
        return entry
    if card is None:
        from src.scene_dossier import fauna_card as card
    return card(creature.get("fid")) or {}


def card_html(entry: dict, credit: str = "") -> str:
    """The card's text as Qt rich text. ``credit``: the photograph's, shown
    under it (the dialog draws the photograph itself, above this)."""
    if not entry:
        return ""
    e = lambda v: escape(str(v or ""))                     # noqa: E731
    out = []
    if credit:
        out.append(f'<div style="color:#5f6b5a; font-size:12px;">📷 '
                   f'{e(credit)}</div>')
    out.append(f'<h3 style="margin:6px 0 0 0;">{e(entry.get("name"))}</h3>')
    sci = entry.get("scientific_name") or ""
    label = entry.get("taxon_label") or ""
    under = " · ".join(x for x in (f"<i>{e(sci)}</i>" if sci else "",
                                   e(label)) if x)
    if under:
        out.append(f'<div style="font-size:13px;">{under}</div>')
    if entry.get("status"):
        out.append(f'<p style="color:#8a4b00;"><b>{e(entry["status"])}</b></p>')
    if entry.get("season"):
        out.append(f"<p><b>Out:</b> {e(entry['season'])}</p>")
    if entry.get("description"):
        out.append(f"<p>{e(entry['description'])}</p>")
    facts = entry.get("facts") or []
    if facts:
        out.append("<ul>" + "".join(f"<li>{e(f)}</li>" for f in facts)
                   + "</ul>")
    uses = entry.get("uses") or []
    if uses:
        out.append("<p><b>In this design</b></p><ul>" + "".join(
            f"<li><b>{e(u.get('plant'))}</b> — "
            f"{e(u.get('does') or (u.get('how') or 'uses') + ' it')}</li>"
            for u in uses) + "</ul>")
    else:
        out.append(f'<p style="color:#4d5a48;">{e(NOT_RECORDED)}</p>')
    return "".join(out)
