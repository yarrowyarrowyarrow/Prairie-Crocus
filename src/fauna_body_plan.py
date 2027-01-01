"""
fauna_body_plan.py — what kind of animal an insect IS, read from the catalogue
rather than from words in its common name (V2.88).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md. The 3D scene drew every
``other_insect`` it could not name as a yellow-and-black hoverfly, because it
looked for "beetle", "lacewing" or a dragonfly word in the common name — and
since the V2.59-V2.65 fauna expansion 347 of the 408 insects carry their
scientific name AS their common name. So 208 wasps, beetles, aphids, ants and
grasshoppers were drawn with a body they do not have.

The catalogue already knew. Every insect row's ``description`` opens by naming
its group (*"Crabronid wasps, native."*, *"Flower longhorns, boreal and
montane."*). :func:`insect_group` reads that, first rule wins;
``tests/test_fauna_body_plan.py`` checks that every insect in the shipped
catalogue lands in a group and none falls through, which is how a new arrival
gets looked at rather than trusted. **Seven genera are asked by name first**
(:data:`_BY_GENUS`, V5.30): a fly whose young live in a bee is called a
parasitoid, a wasp is said to hunt flies, and *gnat* stands in the middle of
*Plagiognathus*, so eleven kinds were filed as the wrong animal.

:func:`insect_appearance` then says how one is drawn: the family of animal the
viewer moves and lists it as (``kind``), and the body, the colours and the
length its genus has (``src/insect_forms.py``). Until V5.30 there were two
models for all of them, and six groups wore one that was not theirs.

Qt-free and DB-free.
"""

from __future__ import annotations

import re

from src import insect_forms

# (group, pattern over "common name | description"), first match wins. Order
# matters where one group's words contain another's: "Ant-hunting wasps" is a
# wasp, "Ant-mimicking longhorns" a beetle, "Aphid-eating hoverflies" a
# hoverfly, "Flesh flies that parasitise grasshoppers" a fly.
_RULES = (
    ("odonata", r"dragonfl|damselfl|darner|skimmer|meadowhawk"),
    ("lacewing", r"lacewing|aphid lion"),
    ("hoverfly", r"hoverfl|hover fl|drone fl|flower fl|syrphid|sap runs|sap-run"),
    ("bee_fly", r"bee fl"),
    ("social_wasp", r"yellowjacket|hornet|paper wasp"),
    ("sawfly", r"sawfl|horntail"),
    ("wasp", r"wasp|beewol|parasitoid|chalcid|braconid|ichneumon|leucospid"
             r"|mud dauber"),
    ("lady_beetle", r"lady beetle|ladybug|ladybird"),
    ("beetle", r"beetle|longhorn|weevil|firefl|scarab|fruitworm|borer"),
    ("ant", r"\bants?\b"),
    ("fly", r"\bfl(?:y|ies)\b|midge|tachinid|muscid|gnat|agromyzid"),
    ("bug", r"\bbugs?\b|aphid|adelgid|leafhopper|spittlebug|treehopper|cicada"
            r"|\bscale\b|sharpshooter|psyllid"),
    ("grasshopper", r"grasshopper|cricket|katydid"),
    ("thrips", r"\bthrips\b"),
)
_COMPILED = tuple((g, re.compile(p)) for g, p in _RULES)

#: Genera whose row names another animal, or has another's name inside it (V5.30).
_BY_GENUS = {
    # thick-headed flies, tachinids and a tangle-veined fly: "parasitoid"
    "physocephala": "fly", "physoconops": "fly", "exorista": "fly", "phasia": "fly",
    "neorhynchocephalus": "fly",
    "oxybelus": "wasp",                  # "hunts flies"
    "plagiognathus": "bug",              # a plant bug with "gnat" in it
}

#: Every group :func:`insect_group` can return, in rule order.
GROUPS = tuple(g for g, _ in _RULES)

#: What an unrecognised insect falls back to. The hoverfly was the pre-V2.88
#: default for everything; keeping it as the default for the genuinely unknown
#: means an unclassified row looks exactly as it always did.
UNKNOWN = "hoverfly"


def insect_group(scientific_name: str = "", common_name: str = "",
                 description: str = "") -> str:
    """The body-plan group of an ``other_insect`` row, or :data:`UNKNOWN`.

    Reads the description (it names the group in every shipped row) and the
    common name with it, so a row with a real common name and no description
    ("Nine-spotted Lady Beetle") still resolves.
    """
    known = _BY_GENUS.get((scientific_name or "").split(" ")[0].lower())
    if known:
        return known
    text = f"{common_name or ''} | {description or ''}".lower()
    for group, rx in _COMPILED:
        if rx.search(text):
            return group
    return UNKNOWN


def is_known(scientific_name: str = "", common_name: str = "",
             description: str = "") -> bool:
    """True when a rule matched, rather than the fallback."""
    text = f"{common_name or ''} | {description or ''}".lower()
    return any(rx.search(text) for _, rx in _COMPILED)


# ── how each group is drawn ─────────────────────────────────────────────────
#
# kind: the family of animal in the viewer, which says how it moves, what the
# roster lists it under and whether the net takes it (INSECT_KINDS,
# html/scene3d/07-wildlife.js). A dragonfly and a lacewing go with the flies.
_KIND = {
    "hoverfly": "fly", "bee_fly": "fly", "fly": "fly",
    "odonata": "fly", "lacewing": "fly",
    "social_wasp": "wasp", "wasp": "wasp", "sawfly": "wasp",
    "lady_beetle": "beetle", "beetle": "beetle",
    "bug": "bug", "thrips": "bug", "ant": "ant", "grasshopper": "grasshopper",
}


def insect_appearance(group: str, scientific_name: str = "") -> dict:
    """The viewer's appearance bag for an insect of ``group``: its ``kind``, and
    the ``form``, the typical length (``mm``) and the ``look`` of its genus, or
    its group's plain one where nobody has looked (``insect_forms.form_for``)."""
    group = group if group in _KIND else UNKNOWN
    return {"kind": _KIND[group], "group": group,
            **insect_forms.form_for(scientific_name, group)}
