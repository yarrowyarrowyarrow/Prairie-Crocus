"""
naming_flow.py — what a person calls the things they drew (an outline since
V3.11, F217; a bed, a lawn, a deck or a house since V5.13, F494).

The page asks: a right-click's *Name…* on an outline, *Name it…* on an area, or
a line of the legend, which can stand for several outlines of one colour. It
sends the ids and the name they have, and :func:`ask` puts the question.

**An outline's name is the legend's; an area's is everybody's.** The map writes
it on the area, the 3D preview says it of plants lost there
(``scene_timeline.place_words``), and the printed plan heads that bed's plants
with it (``planting_places``). All three read an area's ``label``, and until
V5.13 nothing in the app could set one: "Front bed" and "Bed by the south
fence" stood in the example yard because they had been written into its file,
and a person with five beds had five called "Bed".
"""

from __future__ import annotations

from typing import Optional

#: A longer name is cut here.
LONGEST = 60


def name_boundaries(project: dict, ids, name: str) -> bool:
    """Give these outlines the name the legend shows, or with an empty name
    take it away. ``True`` when any changed."""
    wanted = {str(i) for i in ids or []}
    changed = False
    for f in project.get("features", []):
        props = f.get("properties") or {}
        if (props.get("element_type") != "property_boundary"
                or props.get("boundary_id") not in wanted
                or (props.get("name") or "") == name):
            continue
        if name:
            props["name"] = name
        else:
            props.pop("name", None)
        changed = True
    return changed


def area(project: dict, ids) -> Optional[dict]:
    """The drawn area these ids name, when they name one."""
    wanted = {str(i) for i in ids or []}
    return next((f for f in project.get("features", [])
                 if (f.get("properties") or {}).get("shape_id") in wanted), None)


def plain_words(feature: dict) -> str:
    """What an area is called with no name of its own: "Bed", "House"."""
    from src.project import kind_words
    words = kind_words(feature) or \
        (feature.get("properties") or {}).get("shape_type") or "Area"
    return words.split(":")[0].split(",")[0]


def ask(main, ids: list, current: str) -> None:
    """Ask for the name and give it. A cancelled question changes nothing."""
    from src.plain_messages import ask_words
    bed = area(main._project, ids)
    if bed is not None:
        words = plain_words(bed)
        title = f"Name this {words[:1].lower()}{words[1:]}"
        said = "What do you call it? The map and the printed plan will say so."
        plain = words
    else:
        many = len(ids) > 1
        title = "Name this outline"
        said = (f"The name of these {len(ids)} outlines in the legend:" if many
                else "Its name in the legend:")
        plain = "Outline"
    name = ask_words(main, title,
                     f"{said}\n(Leave it empty to show it as “{plain}”.)",
                     current or "")
    if name is None:
        return
    name = name[:LONGEST]
    if bed is None:
        if name_boundaries(main._project, ids, name):
            main.map_widget.set_boundary_names(ids, name)
            main._mark_modified()
        return
    props = bed["properties"]
    if (props.get("label") or "") == name:
        return
    props["label"] = name
    from src.project import feature_to_shape
    drawn = feature_to_shape(bed)
    if drawn is not None:
        main.map_widget.load_shape(drawn)        # in its place, with its name
    main._mark_modified()
