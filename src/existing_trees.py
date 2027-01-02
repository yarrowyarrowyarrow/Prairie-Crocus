"""
existing_trees.py — what a tree already in the yard is, as the person says it
(V3.81, F276).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

A tree the scan finds, or one marked by hand, carries a height, a crown and,
when the satellite photo's colour was clear, whether it is a conifer. The
V3.69 tester found the trees wrong three ways: missed, heights off, conifer and
broadleaf mixed up, and all of them drawn in 3D as the generic pre-V3.50 tree,
every unknown one as a spruce. The scan now reads the canopy-height map in
installed copies (``canopy_tiff``); this module is the other half, the person's
word:

* **What it is**, one list: *Not sure*, *A conifer*, *A broadleaf tree*, or a
  tree by name: the catalogue's, the fruit trees and, since V5.39, the trees
  people plant in town (``src/town_trees.py``). A named tree sets conifer or
  broadleaf from its record, so the shade (a conifer shades all year), the map's
  colour and the 3D follow from one answer. Stored as ``tree_foliage`` (as since
  V2.13) and ``tree_species``, the scientific name (ids change with a reseed).
* **Its height**, which the canopy-height map measures to about 3 m.

How it is drawn in 3D (``scene_contract``'s ``_existing_tree``): a named tree with its species' own
crown (``tree_habit``, V3.50) at the measured height and width; one whose own
kind has no crown here as the kind **nearest** to it (``tree_like``, V5.39); a
conifer or a broadleaf tree with a **stand-in's** crown, White Spruce or
Trembling Aspen, and its card says so; a tree nobody has said as **neither**, a plain rounded
crown in a neutral colour that keeps its leaves all year, which is what the
shade model assumes of it (year-round shade), and its card says to tell the app
what it is. Until V3.81 an unknown tree was drawn as a spruce.

An existing tree is not a plant of the design: no ``plant_id``, so it is not
counted in the score, the food pages or the buy list.

Qt-free.
"""

from __future__ import annotations

import math
from typing import Optional

from src import fruit_trees, town_trees

#: The list's first three answers; the rest are trees by name.
NOT_SURE = ""
CONIFER = "conifer"
BROADLEAF = "broadleaf"
GENERAL = ((NOT_SURE, "Not sure"), (CONIFER, "A conifer"),
           (BROADLEAF, "A broadleaf tree"))
_FOLIAGE_OF = {CONIFER: "evergreen", BROADLEAF: "deciduous", NOT_SURE: ""}

#: The crown a conifer or a broadleaf tree is drawn with when nobody has said
#: which tree it is: the region's commonest of each, both read (V3.50).
STAND_INS = {"evergreen": "Picea glauca", "deciduous": "Populus tremuloides"}

#: An unknown tree's crown and bark: neither a conifer's blue-green nor a
#: broadleaf's yellow-green, and as light as a tree in a yard is. Until V5.13
#: (F479) they were a third darker and drew as near black.
UNKNOWN_COLOUR = "#93a58f"
UNKNOWN_BARK = "#8a8176"
#: The crown it is drawn with: a yard tree's most usual, and no kind's own.
PLAIN_CROWN = {"crown_shape": "rounded", "limb_habit": "spreading",
               "crown_clear": 0.3, "woody_stems": 1, "leaf_shape": "ovate",
               "leaf_size_cm": 6.0, "leaf_arrangement": "alternate"}
#: How wide that crown is for its height where it is bare as far as that.
PLAIN_WIDE = 0.5
#: A conifer's or broadleaf's crown when no catalogue row could draw it (the
#: muted green existing trees had before V3.81).
KNOWN_COLOUR = "#4e6e52"

#: What the map's label calls a tree with no name.
PLAIN_LABEL = "Tree"


def catalogue_trees() -> list:
    """The catalogue's trees as ``(scientific_name, common_name, foliage)``,
    by common name. Empty when the database cannot be read."""
    try:
        from src.db.plants import get_connection
        conn = get_connection()
        try:
            rows = conn.execute(
                "SELECT scientific_name, common_name, deciduous_evergreen "
                "FROM plants WHERE lower(plant_type) = 'tree' "
                "ORDER BY common_name").fetchall()
        finally:
            conn.close()
    except Exception:                                      # noqa: BLE001
        return []
    return [(r[0], r[1], (r[2] or "").lower()) for r in rows if r[0]]


def records() -> tuple:
    """The trees a yard can hold that are in no catalogue of native plants, as
    catalogue rows: the fruit trees and the trees people plant in town."""
    return tuple(fruit_trees.trees()) + town_trees.trees()


def named_trees(trees: Optional[list] = None) -> list:
    """Every tree a yard's may be said to be, by name: the catalogue's
    (``trees``, or read here), the fruit trees (V5.21, F527) and the trees
    people plant in town (V5.39, F585), which are in no catalogue of native
    plants."""
    return sorted((catalogue_trees() if trees is None else list(trees))
                  + fruit_trees.catalogue() + town_trees.catalogue(),
                  key=lambda t: t[1].lower())


def choices(trees: Optional[list] = None) -> list:
    """The *What it is* list: ``(value, words)``, the three general answers
    first, then each named tree (its value is its scientific name)."""
    return list(GENERAL) + [(sci, common)
                            for sci, common, _f in named_trees(trees)]


def choice_of(props: dict) -> str:
    """The list's value for a tree as stored: the kind it is said to be, or
    the one its label names."""
    sci, how = drawn_as(props)
    if how == "named":
        return sci
    fol = (props.get("tree_foliage") or "").lower()
    return {"evergreen": CONIFER, "deciduous": BROADLEAF}.get(fol, NOT_SURE)


def apply_choice(props: dict, choice: str, *, height_m: Optional[float] = None,
                 crown_m: Optional[float] = None,
                 trees: Optional[list] = None) -> bool:
    """Write the person's answer onto a tree's properties, in place. A named
    tree sets its foliage from the catalogue and the label to its name; a
    general answer clears the name, and an answer that changes the class
    forgets whose map it came from. ``crown_m`` is the crown across (V3.96).
    Returns whether anything changed."""
    before = dict(props)
    if choice in _FOLIAGE_OF:
        if choice != choice_of(before):
            how = drawn_as(before)[1]
            for key in ("tree_species", "tree_like", "tree_foliage"):
                props.pop(key, None)
            if _FOLIAGE_OF[choice]:
                props["tree_foliage"] = _FOLIAGE_OF[choice]
            if how == "named" or (how == "kin" and (
                    choice == NOT_SURE or drawn_as(props)[1] != "kin")):
                props["label"] = PLAIN_LABEL       # it named a tree this is not
    else:
        found = next((t for t in named_trees(trees) if t[0] == choice), None)
        if found is None:
            return False
        if town_trees.by_label(props.get("label")) != (found[0], "named"):
            props["label"] = found[1]          # (one that says so already stays)
        props["tree_species"] = found[0]
        props.pop("tree_like", None)
        if found[2] in ("evergreen", "deciduous"):
            props["tree_foliage"] = found[2]
    if props.get(fruit_trees.MARK) and fruit_trees.to_plant(props) is None:
        props.pop(fruit_trees.MARK)          # only a fruit tree is one to plant
    if height_m is not None and height_m > 0:
        props["height_m"] = round(float(height_m), 1)
    if crown_m is not None and crown_m > 0:
        props["canopy_radius_m"] = round(float(crown_m) / 2.0, 2)
        if props.get("size_m"):
            props["size_m"] = round(float(crown_m), 1)   # the map's mark
    if (props.get("tree_foliage") != before.get("tree_foliage")
            or props.get("tree_species")):
        props.pop("foliage_from", None)   # the class is the person's now
    return props != before


def scan_words(props: dict) -> str:
    """Where a scanned tree's answer came from (V3.95), for its form: the
    city's record of it, whether its size was measured or estimated, and
    whose its conifer-or-broadleaf class is. Empty for a tree drawn by hand."""
    bits = []
    if props.get("tree_record"):
        bits.append(f"{props['tree_record']}.")
    source = props.get("source")
    if source in ("lidar", "city+lidar"):
        bits.append("The scan measured its height and crown from the air, "
                    "by laser (LiDAR).")
    elif source == "city":
        bits.append("Its height and crown are estimated from its trunk, not "
                    "measured: correct them if you know better.")
    if props.get("foliage_from"):
        bits.append(f"Conifer or broadleaf is from {props['foliage_from']}.")
    return " ".join(bits)


def foliage_words(props: dict) -> str:
    fol = (props.get("tree_foliage") or "").lower()
    return {"evergreen": "conifer", "deciduous": "broadleaf"}.get(
        fol, "kind not known")


def describe(props: dict) -> str:
    """One line for a list: what it is and how tall."""
    h = props.get("height_m")
    height = f", {float(h):.0f} m" if h else ""
    if props.get("tree_species"):
        return f"🌳 {props.get('label') or PLAIN_LABEL}{height}"
    icon = "🌲" if (props.get("tree_foliage") or "") == "evergreen" else "🌳"
    return f"{icon} Tree ({foliage_words(props)}){height}"


#: The lowest limb of a tree in a yard: people walk and mow under it.
HEADROOM_M = 2.0


def bare_trunk(clear: Optional[float], recorded: float, measured: float,
               height_m: float) -> Optional[float]:
    """The share of a yard tree's height that is bare trunk (V4.76), from its
    species' own (``crown_clear``: ``clear``) and how wide its crown is for its
    height, against how wide its species is recorded (``measured`` and
    ``recorded``, each a crown's width over a height).

    A tree sheds the limbs its neighbours shade. A Trembling Aspen is recorded
    from a grove, a quarter as wide as it is high and bare for half its height;
    one measured on a boulevard three quarters as wide has stood in the open,
    and has kept them. Drawn with a grove's trunk it was an umbrella on a pole,
    and it is the largest thing in most yards. So the bare share falls as the
    crown is wider than the species', down to the headroom under a yard tree.
    It is an estimate: a scan measures a crown's width and not its foot."""
    if clear is None or not (recorded > 0 and measured > 0 and height_m > 0):
        return clear
    if measured <= recorded:
        return clear
    least = min(float(clear), HEADROOM_M / height_m)
    return round(max(least, float(clear) * recorded / measured), 3)


#: Each size a measured tree's crown is grown at is so many times the last
#: (V4.93), from a tree ten metres high and a crown a quarter as wide as it is high.
GROWN_STEP = 1.25
_GROWN_HIGH_M, _GROWN_WIDE = 10.0, 0.25


def grown_as(height_m: float, canopy_m: float) -> tuple:
    """``(height, width)`` in metres that the crown of a tree measured at
    ``height_m`` by ``canopy_m`` is grown at (V4.93, F401): the nearest of a row
    of sizes. The viewer grows a crown from its numbers and scales it to where
    the tree stands, so this decides which limbs a tree has, never how large it
    is, and no crown is stretched by more than an eighth.

    A catalogue tree shares its species' numbers with its kind. One that was
    measured has its own, so each of the 155 trees of the example park's ravine
    forest had a crown grown for it alone: a third of all the work of opening
    the 3D view there, and two drawings a tree in every frame of it."""
    def near(value: float, first: float) -> float:
        return first * GROWN_STEP ** round(math.log(value / first, GROWN_STEP))

    height_m, canopy_m = max(0.5, float(height_m)), max(0.1, float(canopy_m))
    high = near(height_m, _GROWN_HIGH_M)
    return round(high, 3), round(high * near(canopy_m / height_m, _GROWN_WIDE), 3)


def plain_look(foliage: str, x: float, y: float, height_m: float,
               canopy_m: float) -> dict:
    """The colours and the crown of a tree drawn with no catalogue row: one
    nobody has said the kind of, or (``foliage``: with no database) a conifer
    or a broadleaf tree, which keeps the crown the viewer has for it.

    The first had the viewer's oldest tree until V5.13 (F479), a pole with a
    dozen dark clumps at its top, between crowns drawn from what was read; on a
    scanned lot up to half the trees are that. It is drawn as they are, limb by
    limb (``tree_habit``), at the size that was measured."""
    if foliage:
        return {"color": KNOWN_COLOUR}
    from src import tree_habit
    high, wide = grown_as(height_m, canopy_m)
    crown = dict(PLAIN_CROWN, x=round(x, 2), y=round(y, 2),
                 height_m=height_m, canopy_m=canopy_m, existing=True)
    crown["crown_clear"] = bare_trunk(crown["crown_clear"], PLAIN_WIDE,
                                      wide / high, high)
    return {"color": UNKNOWN_COLOUR, "bark_color": UNKNOWN_BARK,
            "drawn": tree_habit.drawn_block(crown, crown["crown_shape"])}


def drawn_as(props: dict) -> tuple:
    """``(scientific_name or None, how)``: the species whose crown draws this
    tree, and ``"named"``, ``"kin"`` (the nearest to a kind with none of its
    own), ``"stand_in"`` or ``"unknown"``. One named in words alone, scanned
    before V5.39 or labelled by hand, goes by its label; and so does one whose
    kind was made after the scan that named the nearest (V5.46)."""
    if props.get("tree_species"):
        return props["tree_species"], "named"
    fol, like = (props.get("tree_foliage") or "").lower(), props.get("tree_like")
    if like:
        return town_trees.made_since(props.get("label"), like, fol) or (like, "kin")
    said = town_trees.by_label(props.get("label"), fol)
    if said:
        return said
    if fol in STAND_INS:
        return STAND_INS[fol], "stand_in"
    return None, "unknown"


def name_of(scientific_name: str) -> str:
    """What a tree is called in the list, by its scientific name."""
    for sci, name, _foliage in town_trees.catalogue() + fruit_trees.catalogue():
        if sci == scientific_name:
            return name
    return (plant_by_name(scientific_name) or {}).get(
        "common_name") or scientific_name


def drawn_words(props: dict) -> str:
    """How the tree is drawn in 3D, in a sentence (the form says it)."""
    sci, how = drawn_as(props)
    if fruit_trees.to_plant(props):
        return ("One to plant: the height and the crown are its size when it "
                "is grown, and in 3D it starts small.")
    if how == "named":
        return "In 3D it is drawn as its kind, at the height given here."
    if how == "kin":
        return (f"In 3D it is drawn as the nearest kind the app knows, "
                f"{name_of(sci)}, at the height given here.")
    if how == "stand_in":
        kind = ("a White Spruce's" if props.get("tree_foliage") == "evergreen"
                else "a Trembling Aspen's")
        return (f"In 3D it is drawn with {kind} crown at this height: choose "
                "its kind to draw it as itself.")
    return ("Not known whether it is a conifer, so its shade is counted all "
            "year and in 3D it is drawn as a plain crown.")


#: The catalogue's ids by scientific name, and the in-memory catalogue they
#: were read from (``plants._cached_plants``): made again whenever that is.
_by_name: tuple = (None, {})


def plant_by_name(scientific_name: str) -> Optional[dict]:
    """The catalogue row for a scientific name, or the record of a fruit
    tree's or a town tree's; ``None`` for any other.

    Read from the catalogue the app keeps in memory, as ``get_plant`` is
    (F340, V4.38). The 3D window asks once per existing tree at every tick of
    its sliders, and until V4.38 each ask opened the database: on the example
    park's 155 trees, a quarter of a tick. The answer is the query's: the same
    name to the letter, and of two rows with one name the first written."""
    global _by_name
    try:
        from src.db import plants
        rows = plants._cached_plants()
        if _by_name[0] is not rows:
            ids: dict = {}
            for pid, p in rows.items():
                name = p.get("scientific_name")
                if name is not None and (name not in ids or pid < ids[name]):
                    ids[name] = pid
            _by_name = (rows, ids)
        pid = _by_name[1].get(scientific_name)
        if pid is not None:
            return plants.get_plant(pid)
    except Exception:                                      # noqa: BLE001
        pass
    return (fruit_trees.record(scientific_name)
            or town_trees.record(scientific_name))
