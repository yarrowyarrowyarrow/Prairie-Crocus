"""
clicked_thing.py — the *Delete* key and the one thing that was clicked last:
what stays, and what is said (V5.48, F589).

The map takes it off (``html/map/05l-clicked.js``): where nothing is selected,
*Delete* takes what a plain click was on last, for as long as the map shows that
it was. Two things are decided here.

**What stays** (:func:`stays`). A click is a small thing to lose a house by, so
a drawn area that marks what is really there is left: one with a height (a
building, a tree's crown), what the Yard list has under *Already here*, wild
ground to keep, a gravel path whose *Gravel to add* says "None, it is there
already", and what the scan found. Its right-click takes it off the map, as it
did. The outline, a tree already there and a thing on a wall the page knows by
itself (``clickStays``), and never asks about here.

**What is said**, on the status line, where the app says such things. What went
because it was clicked went without a question, so it is named, with what brings
it back (:func:`say_it_went`); and what stays says why, or the key looks broken
(:func:`say_it_stays`). What was picked with *Select* or Shift goes as it always
did, and nothing is said of it.

Qt-free but for the two that take the window.
"""

from __future__ import annotations

from src import yard_kinds as yk

#: Where a drawn area came from, when nobody drew it: the scan's own words for
#: a building (``osm_features.SCANNED_SOURCES``), and for a driveway or a walk
#: it offered and a person ticked (``features_scan_flow.remove``).
SCAN = "scan"

#: What each is called that has no name, by its element's type; a thing in the
#: yard is called what its kind is (:func:`words_of`), and these two kinds are
#: called otherwise, since "the wild ground to keep stays" is no sentence.
_WORDS = {"plant": "Plant", "measurement": "Measurement", "annotation": "Note",
          "property_boundary": "Outline", "existing_tree": "Tree",
          "existing_building": "Building", "canopy_footprint": "Building",
          "hedgerow": "Line", "structure": "Object"}
_KINDS = {"remnant": "Wild ground", "custom": "Area"}

_SHOWN_MS = 8000


def _props(feature: dict) -> dict:
    return (feature or {}).get("properties") or {}


def stays(feature: dict) -> bool:
    """Whether a drawn area marks what is really there, so that *Delete* leaves
    it where a click is all that picked it."""
    from src.loose_ground import path_of
    from src.osm_features import SCANNED_SOURCES
    props = _props(feature)
    if (props.get("element_type") == "canopy_footprint"
            or (props.get("height_m") or 0) > 0
            or props.get("source") in (SCAN, *SCANNED_SOURCES)):
        return True
    laid = path_of(feature)                      # (what of, cm to add)
    if laid is not None and laid[1] <= 0:
        return True
    kind = yk.kind_of(feature)
    here = dict(yk.PALETTE)[yk.ALREADY_HERE]
    return kind is not None and kind.verb == yk.AREA and (
        kind.key in here or kind.key == "remnant")


def words_of(feature: dict) -> str:
    """What a thing is, whatever its name: "Bed", "House", "Fence"."""
    from src.naming_flow import plain_words
    kind, props = yk.kind_of(feature), _props(feature)
    etype = props.get("element_type")
    if kind is not None and kind.key in _KINDS:
        return _KINDS[kind.key]
    if kind is None and etype in _WORDS:
        return "Tree" if props.get("caster_kind") == "tree" else _WORDS[etype]
    return kind.words if etype in ("structure", "hedgerow") \
        else plain_words(feature)                # a drawn area


def name_of(feature: dict) -> str:
    """What a person calls it: the name it has, or what it is."""
    from src.naming_flow import LONGEST
    props = _props(feature)
    key = {"plant": "common_name", "structure": "name"}.get(
        props.get("element_type"), "label")
    return str(props.get(key) or words_of(feature))[:LONGEST]


def say_it_went(main, before: list) -> None:
    """Name the one thing *Delete* took because it was clicked: what was in the
    design ``before`` and is not now."""
    left = {id(f) for f in main._project.get("features") or []}
    gone = [f for f in before if id(f) not in left]
    if gone:
        main.statusBar().showMessage(
            f"{name_of(gone[0])} removed. Ctrl+Z brings it back.", _SHOWN_MS)


def say_it_stays(main, item: dict) -> None:
    """Say why *Delete* left what was clicked. ``item`` names it as the map
    does: an outline, a drawn area by its id, or a tree or a building marked on
    the map."""
    from src.naming_flow import area
    item = item if isinstance(item, dict) else {}
    found = {"boundary": {"element_type": "property_boundary"},
             "structure": {"element_type": item.get("structId")}}.get(
                 item.get("kind"))
    feature = {"properties": found} if found else \
        area(main._project, [item.get("shapeId")])
    if feature is None:
        return
    words = words_of(feature)
    main.statusBar().showMessage(
        f"The {words[:1].lower()}{words[1:]} stays: it marks what is really "
        "there. Right-click it to remove it.", _SHOWN_MS)
