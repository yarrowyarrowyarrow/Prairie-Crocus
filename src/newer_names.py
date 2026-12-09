"""
newer_names.py — the newer scientific name, shown beside the familiar one
(V3.79; the owner's answer to the V3.77 decisions: "Keep the names people and
nurseries use, and show the newer name as a synonym on the plant page").

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md: say what is known, and by
whom, rather than pick one silently.

Eighteen catalogue plants are filed under a name VASCAN (the checklist the
catalogue's nativity is read from) has since replaced: *Galium boreale* is
*Trichogalium boreale* there, *Ledum groenlandicum* is *Rhododendron
groenlandicum*. Moss's Flora of Alberta, nursery tags and most people searching
still use the familiar name, so the catalogue keeps it, and the data gate
allows each by name (``data_quality.KNOWN_NOMENCLATURE``, with the reason).
This is the table a page reads: :data:`NEWER`, the familiar name to the newer
one, for the sixteen where VASCAN's answer is plainly the same plant.

Two are not shown (:data:`NOT_SHOWN`): the match itself is in doubt, and a
synonym that may be another plant is worse than none. ``tests/test_newer_names.py``
holds every name here to the gate's own entry, so the two cannot drift.

Qt-free.
"""

from __future__ import annotations

#: Familiar name -> the name VASCAN uses for the same plant.
NEWER: dict = {
    "Avenula hookeri": "Helictochloa hookeri",
    "Bromus marginatus": "Bromus sitchensis var. marginatus",
    "Calamovilfa longifolia": "Sporobolus rigidus",
    "Escobaria vivipara": "Pelecyphora vivipara",
    "Galium boreale": "Trichogalium boreale",
    "Hedysarum mackenziei": "Hedysarum boreale subsp. mackenziei",
    "Ledum groenlandicum": "Rhododendron groenlandicum",
    "Matteuccia struthiopteris": "Matteuccia pensylvanica",
    "Oxytropis monticola": "Oxytropis campestris var. spicata",
    "Piptatherum canadense": "Piptatheropsis canadensis",
    "Polemonium acutiflorum": "Polemonium villosum",
    "Polygala senega": "Senega officinalis",
    "Potentilla anserina": "Argentina anserina",
    "Spartina gracilis": "Sporobolus hookerianus",
    "Spartina pectinata": "Sporobolus michauxianus",
    "Symphyotrichum hesperium": "Symphyotrichum lanceolatum subsp. hesperium",
}

#: In the gate's list, and not shown, with why.
NOT_SHOWN: dict = {
    "Carex raymondii": "VASCAN's Carex atratiformis has other English names: "
                       "the match needs a printed flora",
    "Spiraea betulifolia": "VASCAN's Spiraea splendens var. rosea is pink and "
                           "this plant is white: a suspect match",
}


def newer_name(scientific_name: str) -> str:
    """The newer name for a plant filed under its familiar one, or ``""``."""
    return NEWER.get((scientific_name or "").strip(), "")


def words(scientific_name: str) -> str:
    """The line a page shows under the name, or ``""``: "Newer name:
    Trichogalium boreale"."""
    newer = newer_name(scientific_name)
    return f"Newer name: {newer}" if newer else ""
