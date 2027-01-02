"""
src/yard_kinds.py — every kind of thing in a yard, as one row of one table
(V3.71, F280's first increment).

Design principle P9 (uncertainty is a feature: never false precision) — see
docs/DESIGN_PHILOSOPHY.md. A pond is one thing; the app must not say two
different things about it depending on which tool put it on the map.

The V3.69 review (``docs/plans/V3.69-structures-and-shapes-reviewed.md``) found
each structure and the shape that draws the same thing meaning different things
to every part of the app: a placed Pond scored and got pond plants and was
counted as ground to plant, a drawn Water Feature the reverse; a placed Raised
Bed was planted over as if absent and a drawn Garden Bed was the plan's only
ground; a shed had plants inside it. Each reader held its own list of shape
words and structure ids. This module is the one list, and the readers ask it
(``docs/plans/V3.71-one-palette.md``):

* :data:`KINDS`, each a :class:`Kind`: its words, its verb, the names it has
  had (Draw › Shape's shape types, Placement › Structures' ids, a drawn line's
  style), and the answers the readers need: whether Plan My Yard plants it
  (:data:`FILL`) or keeps out of it (:data:`KEEP_OUT`), the ground it is (wet or
  dry, for F281), whether it is a habitat structure for the score, what it is to
  the Water page, its care cue, its look in 3D.
* :func:`kind_of`, :func:`is_fill`, :func:`is_keep_out`: what a feature is.
* :func:`footprint_ring`: a feature's outline on the map, drawn or placed (a
  placed structure's is the one ``placeStructureOnMap`` draws).
* :func:`structure_defs`: what the score, the Water page, the care hours and the
  costs are handed, a drawn pond included as a pond.
* The readers' old names, derived (:func:`shape_types`, :func:`struct_ids`), so
  ``yard_overview.BED_SHAPES`` and the rest keep their values and their callers.

Since V3.72 it is also the Yard palette's table (``src/yard_palette.py``,
``docs/plans/V3.72-the-yard-palette.md``): :data:`PALETTE`'s headings, each
kind's sentence, options and map colours, and :func:`drawn_props`, the one way
a drawn feature is stored (with its ``kind``, file format 1.11). A drawn kind
keeps an older copy's shape type, so :func:`kind_of` reads ``kind`` first.

Qt-free, DB-free (the catalogue is read only for a drawn twin's definition) and
network-free. ``tests/test_yard_kinds.py`` holds the readers to it and fails on
a structure id or a shape word written as a literal in a new reader.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, Optional

#: What Plan My Yard does with a kind's ground: plants into it, or keeps out.
FILL = "fill"
KEEP_OUT = "keep_out"
NONE = ""

AREA, LINE, OBJECT = "area", "line", "object"
WET, DRY = "wet", "dry"
#: A kind's own planting rule (V3.83): plants that take standing water for a
#: day after a storm and dry weeks after it (``src/rain_garden_planting.py``).
WET_AND_DRY = "wet_and_dry"

#: What a thing does to water running over the ground (V3.87, F297): it goes
#: round it. A building, a wall, a raised bed's frame and the solid things
#: that stand on the ground; water runs on over a path or a patio, under a
#: deck, under a fence (lot grading keeps a fence off the ground's drainage)
#: and through a hedge, a brush pile or a planting.
BLOCKS = "blocks"

#: The words on the button that puts a kind on the map (V3.72).
VERB_WORDS = {AREA: "Draw on the map", LINE: "Draw on the map",
              OBJECT: "Place on the map"}


@dataclass(frozen=True)
class Option:
    """One thing a person chooses about a kind (V3.72, the owner's Q6): a
    list of ``choices`` (``(value, words)``), a number between ``lo`` and
    ``hi`` when there are none, or free text when ``text``."""
    key: str                         # the feature property it is stored as
    words: str
    choices: tuple = ()
    default: object = None
    unit: str = ""
    lo: float = 0.0
    hi: float = 0.0
    step: float = 0.0
    text: bool = False
    #: Asked only while another option has one of these answers: ``(its key,
    #: (values…))``. Its words may name that answer: ``{surface}`` (V5.22).
    only: tuple = ()
    least: str = ""                  # what a number at ``lo`` reads as


@dataclass(frozen=True)
class Kind:
    """One kind of thing in a yard."""
    key: str
    words: str
    verb: str                        # AREA | LINE | OBJECT
    shape_types: tuple = ()          # Draw › Shape's names for it
    struct_ids: tuple = ()           # Placement › Structures' ids for it
    line_styles: tuple = ()          # a drawn line's ``style``
    planting: str = NONE             # FILL | KEEP_OUT | NONE
    ground: str = ""                 # WET | DRY: what the planner should
                                     # read it as (F281 acts on it)
    # Planted by a rule of its own, not by the plan's main pass (V3.83,
    # F281): a rain garden is ground the plan plants, with what takes wet
    # feet and dry spells (``src/rain_garden_planting.py``). The main pass
    # and its follow-ups keep out of it (``src/exclusion.py``).
    own_planting: str = ""
    habitat: bool = False            # a habitat structure, for the score
    points: int = 0                  # what it is worth to the score (V3.79)
    care: tuple = ()                 # its yearly job: (month, words) (V3.79)
    water: str = ""                  # the Water page's input it answers
    water_way: str = ""              # BLOCKS: water goes round it (V3.87)
    clear_m: float = 0.0             # no bed the app lays comes nearer its
                                     # middle (V5.29, src/bed_layout.py)
    cue: str = ""                    # a care cue: lawn | bed | path | border
    look: str = ""                   # its 3D surface (scene_site)
    drawn_twin: str = ""             # the structure a drawn one counts as
    # The palette (V3.72).
    about: str = ""                  # one sentence under its name
    options: tuple = ()              # :class:`Option`, in the order shown
    # How the 2D map draws a drawn one: fill, outline, opacity, dashes (an
    # area), or a line's colour. Draw › Shape's presets until V3.72.
    colours: tuple = ()
    # The shape type a drawn one is stored with, for a copy of the app older
    # than V3.72 (which reads no ``kind``): its own where it has one, else the
    # closest older name, else Custom (the V3.71 plan).
    legacy_shape: str = ""
    advanced: bool = False           # only with Advanced tools on


def _zone(key: str) -> str:
    """A lawn-conversion zone's label (``src/lawn_zones.py`` owns them)."""
    from src.lawn_zones import ZONE_TYPES
    return ZONE_TYPES[key]["label"]


def _zone_colours(key: str) -> tuple:
    from src.lawn_zones import ZONE_TYPES
    z = ZONE_TYPES[key]
    return (z["fill"], z["stroke"], z["opacity"], "")


#: The surfaces a path and a patio are made of (the owner's Q6).
PATH_SURFACES = (("flagstone", "Flagstone"), ("pavers", "Pavers"),
                 ("gravel", "Gravel"), ("wood_chips", "Wood chips"),
                 ("stepping_stones", "Stepping stones"),
                 ("concrete", "Concrete"))      # (the walk to the door, V5.40)
PATIO_SURFACES = (("pavers", "Pavers"), ("flagstone", "Flagstone"),
                  ("concrete", "Concrete"), ("gravel", "Gravel"))
#: And a driveway (V5.37, F581), the usual one here first.
DRIVE_SURFACES = (("concrete", "Concrete"), ("asphalt", "Asphalt"),
                  ("pavers", "Pavers"), ("gravel", "Gravel"))
#: What covers the ground of a bed or a mulched area (V5.22, F526), which is
#: also what a path can be made of and is bought loose, by the cubic metre
#: (F534). How much of it, and what it costs, is ``src/loose_ground.py``'s.
WOOD_CHIPS, GRAVEL = "wood_chips", "gravel"
COVERS = ((WOOD_CHIPS, "Wood chips"), (GRAVEL, "Gravel"))
COVERED = Option("covered", "Covered with", COVERS, WOOD_CHIPS)
#: A mulched area under gravel on the map, or a patio of it: the brown is the
#: wood chips', the blue-grey the paving's.
GRAVEL_COLOURS = ("#a9a59c", "#6b675f")
#: Asked of an area, not answering them means something: a bed from before
#: V3.82 is read as it was, and a converted path has its kind's own look.
UNSAID = ("now", "surface")
#: How deep a new path is laid, base and all: garden guides say 10 to 15 cm. A
#: patio of gravel is laid as one (F537).
PATH_DEPTH_CM = 10.0
TO_ADD = Option("depth_cm", "{surface} to add", default=PATH_DEPTH_CM,
                unit="cm", lo=0.0, hi=30.0, step=1.0,
                only=("surface", (GRAVEL, WOOD_CHIPS)),
                least="None, it is there already")
#: What a bed is on now (V3.82, F292, the owner's D3): lawn means the sod
#: comes off first, which the site prep sheet, the conversion schedule and the
#: lawn contrast count (the *Lawn — to convert* area did until then). A bed
#: from before V3.82 has no answer and is read as it was.
BED_NOW = (("lawn", "Lawn: the sod comes off first"),
           ("bare", "Bare ground"))
#: A raised bed's height, centimetres; 0 is a bed at ground level.
RAISED_CM = ((0, "No, at ground level"), (30, "30 cm"), (45, "45 cm"),
             (60, "60 cm"), (90, "90 cm"))
#: A deck's, by the steps up to it, which a person knows (V5.42, src/decks.py).
DECK_CM = ((17, "One step, 17 cm"), (35, "Two steps, 35 cm"),
           (55, "Three steps, 55 cm"), (75, "Four steps, 75 cm"),
           (95, "Five steps, 95 cm"), (115, "Six steps, 1.15 m"),
           (135, "Seven steps, 1.35 m"))
FENCE_KINDS = (("rail", "Rail"), ("board", "Board"),
               ("chain_link", "Chain link"))
#: A building's height when a person names only what it is: **stated
#: estimates** (a bungalow's ridge, a single garage, a garden shed); the height
#: box beside it is theirs to change.
BUILDING_HEIGHT_M = {"house": 6.0, "garage": 4.0, "shed": 2.4}
BUILDINGS = (("house", "House"), ("garage", "Garage"), ("shed", "Shed"))
HOUSE, GARAGE, SHED = (b[0] for b in BUILDINGS)      # the 3D gives a shed its own roof (V5.12), a garage its door (V5.36)


#: A hedge already growing in the yard (V3.75, the owner: "most likely
#: cotoneaster or sometimes caragana" around Edmonton). Not a plant: none of
#: these is in the catalogue, and a hedge drawn here is a feature, as an
#: existing tree is. V3.74 planted a hedge with the region's shrubs, which
#: the owner found a second way to plant a row.
HEDGE_KINDS = (("cotoneaster", "Cotoneaster"), ("caragana", "Caragana"),
               ("lilac", "Common lilac"), ("cedar", "Cedar"),
               ("other", "Other"))
#: A hedge's height and width (m) when a person names only what it is:
#: **stated estimates** of a hedge kept as one usually is (a clipped
#: cotoneaster, an unclipped caragana or lilac, a cedar row); the boxes beside
#: them are the person's to change.
HEDGE_SIZE_M = {"cotoneaster": (1.5, 1.0), "caragana": (2.5, 1.5),
                "lilac": (2.5, 2.0), "cedar": (3.0, 1.0),
                "other": (1.5, 1.0)}
#: An existing hedge's green on the map and in 3D, by what it is.
HEDGE_COLOURS = {"cotoneaster": "#2f6b3a", "caragana": "#7a9a3c",
                 "lilac": "#557f45", "cedar": "#2d5a46", "other": "#4caf50"}
#: The hedges that keep their leaves through the winter.
EVERGREEN_HEDGES = ("cedar",)
#: The words a hedge was typed as before V3.75, read for what it is.
HEDGE_WORDS = {"cotoneaster": ("cotoneaster",), "caragana": ("caragana",
               "peashrub", "pea shrub"), "lilac": ("lilac", "syringa"),
               "cedar": ("cedar", "arborvitae", "thuja")}
HEDGE_OPTIONS = (
    Option("hedge_kind", "What it is", HEDGE_KINDS, "cotoneaster"),
    Option("height_m", "Height", default=HEDGE_SIZE_M["cotoneaster"][0],
           unit="m", lo=0.3, hi=8.0, step=0.1),
    Option("width_m", "Width", default=HEDGE_SIZE_M["cotoneaster"][1],
           unit="m", lo=0.3, hi=5.0, step=0.1))

#: A rectangle's length and width (m), and a circle's width across, that an
#: area placed by its dimensions starts at (V3.75): **stated guesses** of a
#: usual one, the person's to change. Anything not listed: 3 x 2 m, 3 m across.
SHAPE_SIZE_M = {"bed": (3.0, 1.2), "mulch": (3.0, 2.0), "path": (5.0, 1.0),
                "patio": (4.0, 3.0), "deck": (4.0, 3.0), "pond": (3.0, 2.0),
                "driveway": (6.0, 5.5),
                "rain_garden": (3.0, 2.0), "rock_garden": (3.0, 2.0),
                "building": (3.0, 2.4), "bare_ground": (1.5, 1.0)}
SHAPE_ACROSS_M = {"pond": 3.0, "rain_garden": 3.0, "rock_garden": 2.5,
                  "bare_ground": 1.5,
                  "bed": 2.0, "mulch": 2.0, "patio": 4.0}

#: How tall a fence stands by its kind, and a wall: **stated estimates**
#: (nothing in a design records them). A rail fence a person sees over (as
#: V3.45 drew every fence), a board fence at the usual privacy height, a
#: chain link fence at the usual lot-line height. The 3D draws them (V3.73)
#: and the shade map casts the ones that shade (V3.74).
FENCE_HEIGHT_M = {"rail": 1.2, "board": 1.8, "chain_link": 1.2}
WALL_HEIGHT_M = 1.2
#: The fences that cast shade, the owner's Q3: closed boards. A rail or a
#: chain link fence lets the light through.
SHADING_FENCES = ("board",)
#: A shading line is cast as a strip this wide at its height: a wall's
#: thickness, and near enough a board fence's for a shadow metres long.
SHADE_STRIP_M = 0.2


#: What a habitat kind is worth to the habitat score (``points``, F256, V3.79):
#: the V3.38 table the owner approved (its D3), with the bee items raised on
#: the owner's word ("bee hotels and logs should be worth more", V3.77; the
#: numbers confirmed when V3.79 was planned). The score adds them once a kind,
#: up to its 10 (``habitat_score.STRUCTURE_MAX``).
#:
#: * pond 4: water draws the widest range of animals of any one feature;
#: * snag, brush pile, leaf litter, bare ground, bee log 3: dead wood for
#:   cavity nesters and beetles; winter cover; where caterpillars, pupae and
#:   bumble bee queens spend the winter; where most native bees nest; nest
#:   holes for wood-nesting bees;
#: * rock garden, rain garden, bee hotel 2: warm dry shelter; wet ground for a
#:   day or two; tubes some solitary bees use, which parasites and mould build
#:   up in unless they are renewed each year (MacIvor & Packer 2015), so it
#:   stays a point under the log;
#: * swale, native lawn 1: mostly drainage; better than lawn, still mown.
#:
#: A rain barrel waters the garden and is not habitat (it had scored as much
#: as a snag). ``care`` is a kind's one job a year, which the care calendar
#: and Through the year say: a bee hotel's fresh tubes (the owner: "a note can
#: be included about yearly cleaning"). Last year's tubes hold this year's
#: bees, so they are set aside until those have come out.

#: The table. **Order matters**: the readers' derived tuples keep the order
#: they had (``yard_overview.BED_SHAPES`` then ``NOT_PLANTED``).
KINDS: tuple = (
    # Beds and ground Plan My Yard plants.
    # The retired Lawn conversion zones' labels read as a bed (V3.82), so an
    # older area that reaches a reader before ``yard_upgrade`` is still
    # planted ground.
    Kind("bed", "Bed", AREA, shape_types=("Garden Bed", _zone("lawn_remaining"),
                                          _zone("restoration_year_1"),
                                          _zone("restoration_year_3"),
                                          _zone("established_native")),
         struct_ids=("raised_bed",), planting=FILL, cue="bed", look="bed",
         drawn_twin="raised_bed",
         about="Ground to plant. Raised, it is a bed built up in a frame.",
         options=(Option("now", "There now", BED_NOW, "lawn"),
                  Option("raised_cm", "Raised", RAISED_CM, 0), COVERED),
         colours=("#4caf50", "#2e7d32", 0.25, ""), legacy_shape="Garden Bed"),
    Kind("mulch", "Mulch", AREA, shape_types=("Mulch Area",), planting=FILL,
         cue="bed", look="mulch",
         about="Ground to plant, under wood chips or gravel.",
         options=(COVERED,),
         colours=("#795548", "#5d4037", 0.30, ""), legacy_shape="Mulch Area"),
    # The Lawn conversion group (Lawn — to convert, Restoration Year 1 and
    # Year 3, Established native) was retired in V3.82 (F292, the owner's D3):
    # a stage told the timeline and Plan My Yard nothing. A bed says whether it
    # is on lawn now; ``yard_upgrade`` converts an older design's areas.
    Kind("rock_garden", "Rock garden", AREA,
         struct_ids=("rock_xeriscape",), planting=FILL, ground=DRY,
         habitat=True, look="rock", drawn_twin="rock_xeriscape",
         about="Rocks and dry ground, planted with what likes it dry.",
         colours=("#bcaaa4", "#8d6e63", 0.35, ""), legacy_shape="Garden Bed",
         points=2),
    # Ground Plan My Yard keeps out of.
    Kind("lawn", "Lawn", AREA, shape_types=("Lawn Area",), planting=KEEP_OUT,
         cue="lawn", look="lawn", about="Lawn you are keeping.",
         colours=("#66bb6a", "#43a047", 0.15, "2 4"),
         legacy_shape="Lawn Area"),
    Kind("native_lawn", "Native lawn", AREA,
         struct_ids=("native_lawn_patch",), planting=KEEP_OUT, habitat=True,
         cue="lawn", look="young_meadow", drawn_twin="native_lawn_patch",
         about="A low-mow lawn of native grasses and low flowers.",
         colours=("#9ccc65", "#689f38", 0.25, "2 4"),
         legacy_shape="Lawn Area",
         points=1),
    Kind("path", "Path", AREA, shape_types=("Pathway",), planting=KEEP_OUT,
         cue="path", look="path", about="A path you walk on.",
         options=(Option("surface", "Surface", PATH_SURFACES, "flagstone"),
                  TO_ADD),
         colours=("#8d6e63", "#5d4037", 0.35, "8 4"), legacy_shape="Pathway"),
    Kind("patio", "Patio", AREA, shape_types=("Patio / Deck",),
         planting=KEEP_OUT, cue="path", look="patio",
         about="Paving or gravel to sit out on.",
         options=(Option("surface", "Surface", PATIO_SURFACES, "pavers"),
                  TO_ADD),
         colours=("#78909c", "#546e7a", 0.40, ""),
         legacy_shape="Patio / Deck"),
    Kind("pond", "Pond", AREA, shape_types=("Water Feature",),
         struct_ids=("pond",), planting=KEEP_OUT, ground=WET, habitat=True,
         water="ponds", look="water", drawn_twin="pond",
         about="Standing water. Plan My Yard plants what grows in water in "
               "it, and nothing else.",
         colours=("#42a5f5", "#1565c0", 0.30, ""),
         legacy_shape="Water Feature",
         points=4),
    # Existing remnant until V3.82, in the retired Lawn conversion group.
    Kind("remnant", "Wild ground to keep", AREA,
         shape_types=(_zone("existing_remnant"),), planting=KEEP_OUT,
         look="meadow",
         about="Wild ground already here, kept as it is: nothing is planted "
               "or dug in it.",
         colours=_zone_colours("existing_remnant"),
         legacy_shape=_zone("existing_remnant")),
    # A rain garden is planted ground since V3.83 (F281), with what takes wet
    # feet and dry spells: the plants that need standing water in its floor
    # would die in its dry weeks, and a dry-ground plant would drown. Kept out
    # of until then: ordinary plants in its floor are worse than none.
    Kind("rain_garden", "Rain garden", AREA, struct_ids=("rain_garden",),
         planting=FILL, own_planting=WET_AND_DRY, ground=WET, habitat=True,
         look="rain_garden", drawn_twin="rain_garden",
         about="A shallow dip that takes the rain off a roof or a path. Plan "
               "My Yard plants it with what takes a soaking and dry spells.",
         colours=("#4db6ac", "#00796b", 0.30, ""), legacy_shape="Custom",
         points=2),
    # For wildlife, drawn flat (F256, V3.79, the owner's word): two features
    # the score had a row for and no yard could hold. Neither has a model or a
    # catalogue row: each is its own twin, so the score and the care calendar
    # read it as they read a drawn pond. Leaf litter lies over whatever ground
    # it is drawn on (a bed, the ground under a tree), so it neither plants
    # nor keeps out; bare ground is kept bare.
    Kind("leaf_litter", "Leaf litter", AREA, struct_ids=("leaf_litter",),
         habitat=True, look="leaves", drawn_twin="leaf_litter",
         about="Fallen leaves left where they lie over winter, on a bed or "
               "under a tree. Many caterpillars, bumble bee queens and "
               "beetles spend the winter in them.",
         colours=("#c0834a", "#8d5524", 0.30, "4 3"), legacy_shape="Custom",
         points=3, care=(10, "Leave the fallen leaves on the leaf litter "
                                "where they lie until late spring")),
    Kind("bare_ground", "Bare ground for bees", AREA,
         struct_ids=("bare_ground",), planting=KEEP_OUT, habitat=True,
         look="bare", drawn_twin="bare_ground",
         about="A sunny patch of bare soil, never dug or mulched, where "
               "ground-nesting bees dig their nests. Most native bees nest "
               "in the ground. Nothing is planted in it.",
         colours=("#d9b98a", "#a1887f", 0.35, ""), legacy_shape="Custom",
         points=3, care=(5, "Weed the bare ground for bees by hand. Do "
                               "not dig it or cover it with mulch")),
    Kind("building", "Building", AREA, struct_ids=("shed",),
         planting=KEEP_OUT, water_way=BLOCKS,
         about="A house, garage or shed. It casts shade, and nothing is "
               "planted inside it.",
         options=(Option("building", "It is a", BUILDINGS, "shed"),
                  Option("height_m", "Height", default=2.4, unit="m",
                         lo=1.0, hi=30.0, step=0.5)),
         colours=("#8d6e63", "#5d4037", 0.30, ""), legacy_shape="Building"),
    Kind("custom", "Custom", AREA, shape_types=("Custom",), look="custom",
         about="Any other area, in your own colours.",
         colours=("#9e9e9e", "#616161", 0.25, ""), legacy_shape="Custom",
         advanced=True),
    # Lines.
    # A line with a look lies on the ground as a strip at its width (V3.72).
    Kind("swale", "Swale", LINE, struct_ids=("swale",), line_styles=("swale",),
         planting=KEEP_OUT, ground=WET, habitat=True, water="swales",
         drawn_twin="swale", look="swale",
         about="A shallow ditch along the slope that slows rain and soaks "
               "it in. Draw it along the slope's contour. A deck drawn "
               "across it is its footbridge.",
         options=(Option("width_m", "Width", default=1.5, unit="m", lo=0.5,
                         hi=3.0, step=0.25),),
         colours=("#4fc3f7",),
         points=1),
    Kind("fence", "Fence", LINE, struct_ids=("fence",), line_styles=("fence",),
         cue="border", about="A fence, often along a lot line.",
         options=(Option("fence_kind", "Kind", FENCE_KINDS, "rail"),),
         colours=("#795548",)),
    Kind("wall", "Wall", LINE, line_styles=("wall",), cue="border",
         water_way=BLOCKS,
         about="A wall of brick, block or stone.", colours=("#9e9e9e",)),
    # A hedge already growing (V3.75); the living fence and the windbreak
    # V3.74 planted are read as one.
    Kind("hedge", "Hedge", LINE,
         line_styles=("hedge", "living_fence", "windbreak"),
         planting=KEEP_OUT, cue="border",
         about="A hedge already growing in the yard, drawn along its middle.",
         options=HEDGE_OPTIONS,
         colours=("#4caf50",)),
    # Objects: kept out of at their footprint (until V3.71 only a barrel and a
    # brush pile were, so a plan could put plants in a fire pit).
    # On a building's wall (V3.76, src/wall_objects.py): a door keeps its
    # doorstep clear; a downspout and a spigot are the Water page's.
    Kind("door", "Door", OBJECT, struct_ids=("door",), planting=KEEP_OUT,
         about="A door out to the yard, on a building's wall. Its doorstep "
               "is kept clear, and the 3D's From the house stands here."),
    Kind("downspout", "Downspout", OBJECT, struct_ids=("downspout",),
         water="downspouts",
         about="Where the roof's water comes down a wall, onto a splash "
               "block. Placed on the house, it shows where that water runs "
               "and where a rain garden would catch it."),
    Kind("spigot", "Spigot", OBJECT, struct_ids=("spigot",), water="spigots",
         about="An outdoor tap for city water, on a building's wall. With "
               "Advanced tools on, Design › Water says how far a hose "
               "from it reaches."),
    Kind("bee_hotel", "Bee hotel", OBJECT, struct_ids=("bee_hotel",),
         planting=KEEP_OUT, habitat=True,
         points=2,
         care=(4, "Put fresh tubes in the bee hotel. Set last year's in a box "
                  "beside it until the bees in them have come out, then "
                  "throw them out")),
    Kind("bee_log", "Bee log", OBJECT, struct_ids=("native_bee_log",),
         planting=KEEP_OUT, habitat=True, points=3, water_way=BLOCKS),
    Kind("snag", "Snag", OBJECT, struct_ids=("snag",), planting=KEEP_OUT,
         habitat=True, points=3),
    Kind("brush_pile", "Brush pile", OBJECT, struct_ids=("brush_pile",),
         planting=KEEP_OUT, habitat=True, points=3),
    Kind("compost_bin", "Compost bin", OBJECT, struct_ids=("compost_bin",),
         planting=KEEP_OUT, water_way=BLOCKS),
    # A rain barrel waters the garden; it is not habitat (F256, V3.79).
    Kind("rain_barrel", "Rain barrel", OBJECT, struct_ids=("rain_barrel",),
         planting=KEEP_OUT, ground=WET, water="rain_barrels",
         water_way=BLOCKS),
    # 3 m: the distance the City asks for (F562 asks it of every plan).
    Kind("fire_pit", "Fire pit", OBJECT, struct_ids=("fire_pit",),
         planting=KEEP_OUT, water_way=BLOCKS, clear_m=3.0),
    Kind("bench", "Bench", OBJECT, struct_ids=("bench",), planting=KEEP_OUT),
    # To sit under and in (V5.21, F528). A pergola's rain falls through it.
    Kind("pergola", "Pergola", OBJECT, struct_ids=("pergola",),
         planting=KEEP_OUT),
    Kind("cabana", "Cabana", OBJECT, struct_ids=("cabana",),
         planting=KEEP_OUT, water_way=BLOCKS),
    # A deck sits after the objects so the readers' derived tuples keep the
    # order they had: it has no shape type of its own (V3.72).
    Kind("deck", "Deck", AREA, planting=KEEP_OUT, cue="path", look="deck",
         about="A wooden deck, as high as you say.",
         options=(Option("deck_cm", "How high", DECK_CM, 17),),
         colours=("#a1887f", "#6d4c41", 0.40, ""), legacy_shape="Patio / Deck"),
    # And a driveway (V5.37, F581). No care cue: a path says that somebody
    # walks in here, and there is a drive before a house nobody looks after.
    Kind("driveway", "Driveway", AREA, planting=KEEP_OUT, look="concrete",
         about="Where a car is driven in and parked. Nothing is planted on "
               "it, and rain runs off it.",
         options=(Option("surface", "Surface", DRIVE_SURFACES, "concrete"),),
         colours=("#90979b", "#5f676b", 0.45, ""),
         legacy_shape="Patio / Deck"),
)

BY_KEY: dict = {k.key: k for k in KINDS}
_BY_SHAPE: dict = {t: k for k in KINDS for t in k.shape_types}
_BY_STRUCT: dict = {s: k for k in KINDS for s in k.struct_ids}
_BY_STYLE: dict = {s: k for k in KINDS for s in k.line_styles}

# The Yard list's own headings, emojis and the rows that are no kind
# (src/yard_list.py, V5.21), under the names they have always had here.
from src.yard_list import (  # noqa: E402,F401
    ACTIONS, ALREADY_HERE, ALREADY_HERE_WORDS, ICONS, PALETTE, icon_of,
)
# Where a thing lies and how big it is (src/yard_footprints.py, V5.22).
from src.yard_footprints import (  # noqa: E402,F401
    footprint_ring, footprint_rings, line_length_m, line_strips, ring_area_m2,
)


def option(kind: Kind, key: str) -> Optional[Option]:
    return next((o for o in kind.options if o.key == key), None)


def defaults(kind: Kind) -> dict:
    """Each option's default, by its key."""
    return {o.key: o.default for o in kind.options}


# ── the readers' old names, derived ─────────────────────────────────────────

def shape_types(**where) -> tuple:
    """The shape types of the kinds whose fields equal ``where``, in the
    table's order: ``shape_types(planting=FILL)`` is the Overview's beds."""
    return tuple(t for k in KINDS
                 if all(getattr(k, f) == v for f, v in where.items())
                 for t in k.shape_types)


def struct_ids(**where) -> tuple:
    """The structure ids of the kinds whose fields equal ``where``; a field
    given as ``True`` matches any value that is set (``water=True``)."""
    def ok(k):
        return all((bool(getattr(k, f)) if v is True else getattr(k, f) == v)
                   for f, v in where.items())
    return tuple(s for k in KINDS if ok(k) for s in k.struct_ids)


def habitat_points() -> dict:
    """``{structure id: points}`` for every habitat kind (the score's table)."""
    return {sid: k.points for k in KINDS if k.habitat for sid in k.struct_ids}


def habitat_care() -> dict:
    """``{structure id: (month, words)}``: each kind's yearly job."""
    return {sid: k.care for k in KINDS if k.care for sid in k.struct_ids}


#: Kinds named without "a" in a sentence ("leaf litter", not "a leaf litter").
_UNCOUNTED = ("leaf_litter", "bare_ground")


def feature_words(struct_id: str) -> str:
    """A habitat kind as a sentence names it: "a pond", "leaf litter"."""
    k = _BY_STRUCT.get(struct_id or "")
    if k is None:
        return ""
    words = k.words[:1].lower() + k.words[1:]
    return words if k.key in _UNCOUNTED else f"a {words}"


def surface_looks() -> dict:
    """``{shape_type: look}``: what each drawn area is in 3D."""
    return {t: k.look for k in KINDS for t in k.shape_types if k.look}


# ── what a feature is ───────────────────────────────────────────────────────

#: The looks of ground that is mulched already (V3.76): a plant standing in
#: a drawn bed or mulch area needs no ring of its own.
MULCHED_LOOKS = ("bed", "mulch")


def is_mulched(feature: dict) -> bool:
    """Whether a drawn area is mulched ground: with wood chips
    (:data:`MULCHED_LOOKS`) or with gravel, a rock garden among it (V5.22). A
    plant there needs no ring of its own."""
    props = (feature or {}).get("properties") or {}
    if props.get("element_type") not in ("custom_shape",):
        return False
    k = kind_of(feature)
    return k is not None and (k.look in MULCHED_LOOKS
                              or covered_with(feature) == GRAVEL)


def covered_with(feature: dict) -> str:
    """What is spread over a bed's ground (V5.22, F526): the answer to its
    *Covered with*, wood chips where nobody said, gravel on a rock garden; ""
    for ground that is not planted."""
    k = kind_of(feature)
    if k is None or k.planting != FILL:
        return ""
    if k.ground == DRY:
        return GRAVEL
    said = ((feature or {}).get("properties") or {}).get("covered")
    return GRAVEL if option(k, "covered") and said == GRAVEL else WOOD_CHIPS


def is_door(struct_id: str) -> bool:
    """Whether a structure id is a door (V3.76): where the 3D's From the
    house stands."""
    return _BY_STRUCT.get(struct_id or "") is BY_KEY["door"]


def struct_id_of(props: dict) -> str:
    """A structure feature's id, wherever it was stored (the interactive path
    stores ``struct_id``, the generator ``struct_def``, an old file
    ``structure_id``)."""
    props = props or {}
    return (props.get("struct_id")
            or (props.get("struct_def") or {}).get("id")
            or props.get("structure_id") or "")


#: The element types a drawn kind is stored as.
DRAWN_TYPES = ("custom_shape", "canopy_footprint", "hedgerow")


def is_building_footprint(props: dict) -> bool:
    """A building's outline, drawn or scanned: a ``canopy_footprint`` named a
    building (the scan's "Building (OSM)", Site › Features' "Building
    footprint", the Yard palette's Building since V3.72). An imported
    footprint may be a building or a crown, and is left as it was."""
    props = props or {}
    return (props.get("element_type") == "canopy_footprint"
            and props.get("caster_kind") != "tree"
            and (props.get("kind") == "building"
                 or (props.get("shape_type") or "").startswith("Building")))


def kind_of(feature: dict) -> Optional[Kind]:
    """The kind a feature is, or ``None`` (a plant, a boundary, an existing
    tree, a tree's crown, anything the table does not name). A feature saved
    by V3.72 or later says its ``kind``; an older one is read by the name it
    had (a structure id, a shape type, a line style)."""
    props = (feature or {}).get("properties") or {}
    et = props.get("element_type")
    if et == "structure":
        return _BY_STRUCT.get(struct_id_of(props))
    if et in DRAWN_TYPES and props.get("kind") in BY_KEY:
        return BY_KEY[props["kind"]]
    if et in ("custom_shape", "canopy_footprint"):
        # An old shape given a height cast shade, and the planting readers
        # still read its shape type (the V3.69 trap, which the conversion on
        # open ends, src/yard_upgrade.py).
        return _BY_SHAPE.get(props.get("shape_type") or "")
    if et == "hedgerow":
        return _BY_STYLE.get(props.get("style") or "")
    return None


#: What a chosen surface is drawn as in 3D (V3.73): a look each, so a gravel
#: path and a flagstone path differ. A path or patio with none chosen (every
#: converted one) keeps its kind's own look.
MATERIAL_LOOKS = {value: value for value, _w
                  in PATH_SURFACES + PATIO_SURFACES + DRIVE_SURFACES}


def look_of(feature: dict) -> str:
    """What a drawn area is in 3D (``scene_site``): its chosen surface's look
    (V3.73), else its kind's look, else ``custom`` (the person's own
    colour)."""
    k = kind_of(feature)
    if k is None:
        return "custom"
    surface = ((feature or {}).get("properties") or {}).get("surface")
    if option(k, "surface") is not None and surface in MATERIAL_LOOKS:
        return MATERIAL_LOOKS[surface]
    if option(k, "covered") and covered_with(feature) == GRAVEL:
        return GRAVEL                       # a bed under gravel (V5.22)
    return k.look or "custom"


def is_fill(feature: dict) -> bool:
    """Ground Plan My Yard plants into (a bed, a placed raised bed, a rock
    garden, a lawn-conversion zone)."""
    k = kind_of(feature)
    return k is not None and k.planting == FILL


def is_keep_out(feature: dict) -> bool:
    """Ground Plan My Yard keeps out of."""
    k = kind_of(feature)
    return k is not None and k.planting == KEEP_OUT


def is_dug(feature: dict) -> bool:
    """Ground dug out for water and with none standing in it, a rain garden or a
    swale: the map and the printed plan draw it as a hollow (V5.21, F529)."""
    k = kind_of(feature)
    return (k is not None and k.ground == WET and k.verb != OBJECT
            and k.look != "water")


def own_planting_of(feature: dict) -> str:
    """The rule a kind is planted by instead of the plan's main pass (V3.83:
    :data:`WET_AND_DRY` for a rain garden), or ``""``."""
    k = kind_of(feature)
    return k.own_planting if k is not None else ""


def blocks_water(feature: dict) -> bool:
    """Whether water running over the ground goes round this thing (V3.87,
    F297): a building (drawn or scanned, the neighbours' too), a wall, a bed
    raised in a frame, and the solid things that stand on the ground
    (:data:`BLOCKS`). Water runs on over everything else."""
    props = (feature or {}).get("properties") or {}
    if is_building_footprint(props):
        return True
    k = kind_of(feature)
    if k is None:
        return False
    if k.water_way == BLOCKS:
        return True
    if option(k, "raised_cm") is None:
        return False
    # A bed: a placed raised bed is raised; a drawn one when it says so.
    if props.get("element_type") == "structure":
        return True
    try:
        return float(props.get("raised_cm") or 0) > 0
    except (TypeError, ValueError):
        return False


#: The surfaces water runs straight over, and freezes on in a thaw (V3.87).
PAVED_SURFACES = ("flagstone", "pavers", "concrete", "asphalt")


def is_paved(feature: dict) -> bool:
    """A path, a patio or a driveway of flagstone, pavers, concrete or asphalt
    (its kind's own surface when none was chosen): ground a downspout's water
    runs over rather than into (V3.87)."""
    k = kind_of(feature)
    if k is None or option(k, "surface") is None:
        return False
    props = (feature or {}).get("properties") or {}
    surface = props.get("surface") or option(k, "surface").default
    return surface in PAVED_SURFACES


#: What is laid to walk, sit or drive on, whatever it is made of: a plan keeps
#: off it and a bed gives way to it (one list since V5.37, for four readers).
LAID = ("path", "patio", "deck", "driveway")

#: What a planted bed is seen against, and seen from (V3.88, F301,
#: ``src/bed_composition.py``): a bed's edge along a building, a fence, a wall
#: or a hedge is its back; along ground a person stands on, its front.
BED_BACKDROPS = ("building", "fence", "wall", "hedge")
BED_VIEWPOINTS = LAID + ("lawn", "native_lawn")


def is_laid(feature: dict) -> bool:
    """Whether an area is laid to walk, sit or drive on (:data:`LAID`)."""
    k = kind_of(feature)
    return k is not None and k.key in LAID


def bed_edge(feature: dict) -> str:
    """``"back"`` for what a bed stands against, ``"front"`` for ground a
    person stands on to see it, else ``""``. A scanned building is a back."""
    if is_building_footprint((feature or {}).get("properties") or {}):
        return "back"
    k = kind_of(feature)
    key = k.key if k is not None else ""
    return ("back" if key in BED_BACKDROPS
            else "front" if key in BED_VIEWPOINTS else "")


def hedge_kind(feature: dict) -> str:
    """What an existing hedge is (:data:`HEDGE_KINDS`), ``""`` for any other
    feature. A line from before V3.75 is read by the words typed on it."""
    k = kind_of(feature)
    if k is None or k.key != "hedge":
        return ""
    props = (feature or {}).get("properties") or {}
    known = {v for v, _w in HEDGE_KINDS}
    if props.get("hedge_kind") in known:
        return props["hedge_kind"]
    said = (props.get("species") or "").lower()
    for key, words in HEDGE_WORDS.items():
        if any(w in said for w in words):
            return key
    return "other"


def hedge_foliage(feature: dict) -> str:
    """An existing hedge's leaves for the shade's leaf-off break:
    ``"evergreen"`` or ``"deciduous"``, ``""`` for anything else."""
    kind = hedge_kind(feature)
    if not kind:
        return ""
    return "evergreen" if kind in EVERGREEN_HEDGES else "deciduous"


def line_height(feature: dict) -> float:
    """How tall a fence, a wall or an existing hedge stands
    (:data:`FENCE_HEIGHT_M`, :data:`WALL_HEIGHT_M`, a hedge's own height or
    :data:`HEDGE_SIZE_M`), 0 for any other line."""
    k = kind_of(feature)
    props = (feature or {}).get("properties") or {}
    if k is not None and k.key == "hedge":
        try:
            h = float(props.get("height_m") or 0.0)
        except (TypeError, ValueError):
            h = 0.0
        return h or HEDGE_SIZE_M[hedge_kind(feature)][0]
    if k is not None and k.key == "wall":
        return WALL_HEIGHT_M
    if k is not None and k.key == "fence":
        return FENCE_HEIGHT_M.get(props.get("fence_kind") or "rail",
                                  FENCE_HEIGHT_M["rail"])
    return 0.0


def shade_height(feature: dict) -> float:
    """How tall a line casts shade from: a wall and a board fence
    (:data:`SHADING_FENCES`, the owner's Q3) and an existing hedge (V3.75) at
    their height, anything else 0."""
    k = kind_of(feature)
    props = (feature or {}).get("properties") or {}
    if k is None or k.verb != LINE:
        return 0.0
    if k.key == "fence" and (props.get("fence_kind") or "rail") \
            not in SHADING_FENCES:
        return 0.0
    return line_height(feature)


def features_of(project_or_features) -> list:
    if isinstance(project_or_features, dict):
        return list(project_or_features.get("features") or [])
    return list(project_or_features or [])


# ── what the score, the Water page, the hours and the costs are handed ──────

def twin_of(feature: dict) -> str:
    """The catalogue structure a drawn feature counts as for the score, the
    Water page, the care hours and the buy list, or ``""``. A bed is a raised
    bed only when it is raised; a fence, a wall and a building have none: a
    drawn one is most often already there, as a drawn house always was
    (V3.72)."""
    k = kind_of(feature)
    props = (feature or {}).get("properties") or {}
    if (k is None or not k.drawn_twin
            or props.get("element_type") not in DRAWN_TYPES):
        return ""
    if k.key == "bed" and not props.get("raised_cm"):
        return ""
    return k.drawn_twin


def _catalogue_measure(sd: dict, verb: str) -> float:
    """A catalogue structure's default footprint: area (m²) for an area, the
    length for a line, as the map drew it placed (a circle of ``size_m`` for
    a circle or an ellipse, else ``size_m`` by ``width_m``)."""
    size = float(sd.get("size_m") or 0.0)
    if verb == LINE:
        return size
    if (sd.get("shape") or "rectangle") in ("circle", "ellipse"):
        return math.pi * (size / 2.0) ** 2
    return size * float(sd.get("width_m") or size)


def scale_of(feature: dict, twin: dict) -> float:
    """How many of the catalogue's default a drawn feature is: its area over
    the default's, a line's length over its default length. Costs and care
    hours are multiplied by it, the ranges staying the estimates they were
    (P9)."""
    k = kind_of(feature)
    geom = (feature or {}).get("geometry") or {}
    default = _catalogue_measure(twin, k.verb if k else AREA)
    if default <= 0:
        return 1.0
    if geom.get("type") == "LineString":
        here = line_length_m(geom.get("coordinates") or [])
    else:
        here = ring_area_m2(footprint_ring(feature) or [])
    # To a tenth, at least a tenth: the ranges are estimates, and a converted
    # 6 m pond (its circle drawn with 32 sides) stays exactly one pond.
    return max(0.1, round(here / default, 1)) if here > 0 else 1.0


def structure_defs(project_or_features: Iterable) -> list:
    """The structure definitions of a design, as the habitat score, the Water
    page, the care hours and the buy list read them: each placed structure's
    stored ``struct_def``, and **a drawn kind's twin** (:func:`twin_of`: a
    drawn pond is a pond, with the catalogue pond's definition, marked
    ``drawn`` and carrying its ``scale``), and a fruit tree to plant."""
    from src import fruit_trees
    from src.db.structures import get_structure
    out = []
    for f in features_of(project_or_features):
        props = f.get("properties") or {}
        if props.get("element_type") == "structure":
            sd = props.get("struct_def") or {}
            out.append(sd if sd else {"id": struct_id_of(props)})
            continue
        if props.get(fruit_trees.MARK):         # one to plant (V5.21, F527)
            tree = fruit_trees.structure(props)
            out.extend([tree] if tree else [])
            continue
        sid = twin_of(f)
        if sid:
            twin = dict(get_structure(sid) or {"id": sid})
            twin["drawn"] = True
            twin["scale"] = scale_of(f, twin)
            out.append(twin)
    return out


def scale(sd) -> float:
    """The ``scale`` a definition carries (1 for a placed one, or anything
    else): what the two cost paths and the care hours multiply by."""
    try:
        return float((sd or {}).get("scale") or 1.0) if isinstance(sd, dict) \
            else 1.0
    except (TypeError, ValueError):
        return 1.0


# ── a new drawn feature's properties ────────────────────────────────────────

def drawn_props(key: str, **options) -> dict:
    """The properties a drawn ``key`` is stored with (file format 1.11): its
    ``kind``, the shape type an older copy reads (:attr:`Kind.legacy_shape`),
    its map colours, and its options, each defaulted. The palette, the
    conversion on open and the scripting API all make features through this,
    so the three cannot store a kind differently."""
    k = BY_KEY[key]
    props: dict = {"kind": key}
    for o in k.options:
        value = options.get(o.key, o.default)
        if o.only and props.get(o.only[0]) not in o.only[1]:
            continue                        # not asked of this one (V5.22)
        if value is not None and value != "":
            props[o.key] = value
    if k.verb == LINE:
        props["element_type"] = "hedgerow"
        props["style"] = k.line_styles[0] if k.line_styles else key
        props["color"] = options.get("color") or k.colours[0]
        if key == "hedge":
            # Sized and coloured by what it is, unless the person said.
            what = props.get("hedge_kind") or "other"
            h, w = HEDGE_SIZE_M.get(what, HEDGE_SIZE_M["other"])
            props["height_m"] = float(options.get("height_m") or h)
            props["width_m"] = float(options.get("width_m") or w)
            props["color"] = options.get("color") or HEDGE_COLOURS.get(
                what, k.colours[0])
        return props
    fill, stroke, opacity, dash = k.colours
    if GRAVEL == props.get({"mulch": "covered", "patio": "surface",
                            "driveway": "surface"}.get(key)):
        fill, stroke = GRAVEL_COLOURS
    props.update({
        "element_type": "custom_shape",
        "shape_type": k.legacy_shape or k.words,
        "fill_color": options.get("fill_color") or fill,
        "stroke_color": options.get("stroke_color") or stroke,
        "fill_opacity": float(options.get("fill_opacity", opacity)),
        "dash_array": options.get("dash_array", dash),
    })
    if key == "building":
        # Stored as a scanned building is (a shade caster with a height), so
        # the shade map, the house view, the Overview's front and back and the
        # 3D's buildings read it as they read those.
        kind = props.get("building") or "shed"
        props["height_m"] = float(options.get("height_m")
                                  or BUILDING_HEIGHT_M.get(kind, 2.4))
        props.update({"element_type": "canopy_footprint", "cast_shade": True})
    return props


def has_details(feature: dict) -> bool:
    """Whether a drawn area has something about it to change once it is on the
    map (``src/area_details.py``): what a path is made of, what covers a bed.
    A building's height has a line of its own in the menu."""
    k = kind_of(feature)
    return (k is not None and k.verb == AREA and bool(k.options)
            and k.key != "building")


def answers_of(feature: dict) -> dict:
    """What a drawn area says of its kind's options: the default where it says
    nothing, and ``None`` where saying nothing is an answer (:data:`UNSAID`)."""
    from src.design_safety import is_number
    k = kind_of(feature)
    props = (feature or {}).get("properties") or {}
    out = {}
    for o in (k.options if k is not None else ()):
        said = props.get(o.key)
        if said in (None, "") or not (o.choices or o.text or is_number(said)):
            said = None if o.key in UNSAID else o.default
        out[o.key] = said
    return out


def answered(feature: dict, answers: dict) -> dict:
    """The properties of a drawn area with its options answered anew, as
    :func:`drawn_props` stores them: an option no longer asked goes, and the
    map's colours follow unless a person chose others."""
    k = kind_of(feature)
    props = (feature or {}).get("properties") or {}
    asked = {o.key for o in k.options}
    was = drawn_props(k.key, **{key: props[key] for key in asked
                                if key in props})
    out = {key: value for key, value in props.items() if key not in asked}
    for key, value in drawn_props(k.key, **answers).items():
        if key in asked or key == "kind" or props.get(key) == was.get(key):
            out[key] = value
    return out
