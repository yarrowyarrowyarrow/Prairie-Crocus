"""
yard_list.py — the Yard list as a person sees it (Placement › Yard): its
headings, each row's emoji, and the rows that are no kind of thing drawn or
placed (out of ``yard_kinds.py`` in V5.21, which hands all of it on).

What a kind *is* stays in ``yard_kinds.KINDS``: how it is put on the map, what
is planted in it, what it counts for. This is only where its row stands and
what stands beside its name. A row that is no kind (:data:`ACTIONS`) is a tree,
or the scan that finds the trees and the houses: the palette
(``src/yard_palette.py``) gives each its own form and its own button.

Qt-free, and imports nothing of the app's own.
"""

from __future__ import annotations

#: A kind's emoji on the Yard list (V3.78, F292; the owner's D7: "the emojis
#: are useful ... it helps catch the eye"). Until V3.78 only the objects had
#: one, from the catalogue, so 21 of 31 rows had none. An object's is its
#: catalogue icon, which the map's marker draws (a test holds them equal); the
#: pond is a frog because the downspout keeps the drop. Every one is in Emoji
#: 13 or older, which Windows 10 draws. A screen reader hears the name alone.
ICONS: dict = {
    "bed": "\U0001F331", "mulch": "\U0001F342", "lawn": "\U0001F7E9",
    "path": "\U0001F463", "patio": "\U0001FA91", "deck": "\U0001F7EB",
    "remnant": "\U0001F3DE\uFE0F",
    "pond": "\U0001F438", "rain_garden": "\U0001F327\uFE0F",
    "swale": "\U0001F30A", "rock_garden": "\U0001FAA8",
    "native_lawn": "\U0001F33C",
    "fence": "\U0001F6A7", "wall": "\U0001F9F1", "hedge": "\U0001F33F",
    "building": "\U0001F3E0", "custom": "\u270F\uFE0F",
    "driveway": "\U0001F697",
    "door": "\U0001F6AA", "downspout": "\U0001F4A7", "spigot": "\U0001F6B0",
    "bee_hotel": "\U0001F41D", "bee_log": "\U0001FAB5", "snag": "\U0001F332",
    "brush_pile": "\U0001F343", "compost_bin": "\u267B\uFE0F",
    "rain_barrel": "\U0001FAA3", "fire_pit": "\U0001F525", "bench": "\U0001F4BA",
    "pergola": "\u26F1\uFE0F", "cabana": "\U0001F6D6",
    "leaf_litter": "\U0001F341", "bare_ground": "\U0001F573\uFE0F",
}


def icon_of(key: str) -> str:
    """A kind's emoji on the Yard list, or "" for one with none."""
    return ICONS.get(key, "")


#: Rows of the Yard list that are not kinds (V3.81, F278): what is already
#: here is found by a scan or marked as a tree, neither of which draws a kind.
#: ``(words, about)``; the palette gives each its own options and verb.
ACTIONS: dict = {
    "scan": ("Scan this area",
             "Finds the buildings and trees in your outline and 30 m around "
             "it, and how tall they are, then lists them for you to check."),
    "existing_tree": ("Tree",
                      "A tree already growing here. Its shade is counted "
                      "on the map, in the planting zones and by Plan My "
                      "Yard, and nothing is planted in its trunk's place."),
    # To plant, and no plant of the design (V5.21, F527: src/fruit_trees.py).
    "fruit_tree": ("Fruit tree",
                   "An apple, a pear, a plum or a sour cherry to plant. None "
                   "is native to North America, so it counts as a thing in "
                   "the yard and not as a plant of the design."),
}
ICONS.update({"scan": "\U0001F6F0\uFE0F", "existing_tree": "\U0001F333",
              "fruit_tree": "\U0001F34E"})

#: The group a person adds what is already there with, first (V3.81, the
#: owner's D4 in V3.77: "all under the Yard tab"). Its sentence is said at its
#: head on the Sun & Shade page's link.
ALREADY_HERE = "Already here"
ALREADY_HERE_WORDS = "Shade comes from what is already here: add it first."

#: Placement › Yard (V3.72): the headings, and the kinds under each in the
#: order shown. Every kind and every one of the ``ACTIONS`` is under exactly
#: one (a test holds it).
PALETTE: tuple = (
    # The buildings, trees, hedges, fences and walls already on the lot, and
    # the scan that finds them (V3.81, F278): Site › Features until then, a
    # tab away from the Yard and after the Sun & Shade page that needs them.
    # A door is on a building's wall, so it is here with the building; and a
    # driveway leads up to one (V5.37).
    (ALREADY_HERE, ("scan", "building", "driveway", "existing_tree", "hedge",
                    "fence", "wall", "door")),
    ("Beds and ground", ("bed", "mulch", "lawn", "path", "patio", "deck")),
    ("Water", ("pond", "rain_garden", "swale", "rain_barrel", "downspout",
               "spigot")),
    ("For wildlife", ("native_lawn", "rock_garden", "remnant", "leaf_litter",
                      "bare_ground", "brush_pile", "bee_hotel", "bee_log",
                      "snag")),
    ("Around the yard", ("fruit_tree", "pergola", "cabana", "compost_bin",
                         "fire_pit", "bench", "custom")),
)
