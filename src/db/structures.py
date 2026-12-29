"""
structures.py — Structure definitions for placeable landscape elements.

Each structure has an id, name, category, icon (emoji/unicode), default size,
color, description, and optional maintenance hours/year estimate.

The library is curated for native-habitat / lawn-to-habitat design: water
features, wildlife shelters, and lightweight built elements. Several
permaculture-era structures (herb spiral, hugelkultur, keyhole bed,
chicken coop, beehive, greenhouse, cold frame) were removed in the
"Native Habitat Designer" reframe — see the brush pile, snag, native
bee log, rock xeriscape, and bee hotel entries below for the native
habitat equivalents.
"""

from __future__ import annotations

STRUCTURE_CATEGORIES = [
    "Water",
    "Habitat",
    "Growing",
    "Storage",
    "Infrastructure",
]

# Each structure definition
# size_m: approximate footprint diameter in metres
# maintenance_hours_year: estimated annual labour hours
STRUCTURES: list[dict] = [
    # ── Water ─────────────────────────────────────────────────────────
    {
        "id": "pond",
        "name": "Pond",
        "category": "Water",
        "icon": "\U0001F4A7",      # 💧
        "shape": "ellipse",
        "size_m": 6.0,
        "color": "#1565c0",
        "fill_color": "#42a5f5",
        "fill_opacity": 0.35,
        "description": "Wildlife pond. Place at a low point so it collects runoff naturally. Stock with native plants only; provide a shallow shoreline for amphibians and birds.",
        "maintenance_hours_year": 8,
    },
    {
        "id": "swale",
        "name": "Bioswale",
        "category": "Water",
        "icon": "\U0001F30A",      # 🌊
        "shape": "rectangle",
        "size_m": 10.0,
        "width_m": 1.5,
        "color": "#0277bd",
        "fill_color": "#4fc3f7",
        "fill_opacity": 0.25,
        "description": "Shallow vegetated channel that captures runoff and lets it infiltrate. Align along contour; plant with sedges, rushes, and water-tolerant natives.",
        "maintenance_hours_year": 4,
    },
    {
        "id": "rain_garden",
        "name": "Rain Garden",
        "category": "Water",
        "icon": "\U0001F327️",  # 🌧️
        "shape": "ellipse",
        "size_m": 4.0,
        "color": "#00838f",
        "fill_color": "#4dd0e1",
        "fill_opacity": 0.30,
        "description": "Depressed bed that captures roof or driveway runoff. Plant with water-tolerant natives like blue flag iris, swamp milkweed, and sedges.",
        "maintenance_hours_year": 6,
    },
    {
        "id": "rain_barrel",
        "name": "Rain Barrel",
        "category": "Water",
        "icon": "\U0001FAA3",      # 🪣
        "shape": "circle",
        "size_m": 0.8,
        "color": "#37474f",
        "fill_color": "#546e7a",
        "fill_opacity": 0.6,
        "description": "Rainwater collection barrel (200-300L). Place under downspouts; use to water new plantings during establishment.",
        "maintenance_hours_year": 2,
    },
    # On a building's wall (V3.76): placed onto the nearest wall within
    # src/wall_objects.WALL_SNAP_M, the long side along it. Their width is
    # what stands out from the wall: a door's doorstep, a downspout's splash
    # block, a spigot's reach.
    {
        "id": "downspout",
        "name": "Downspout",
        "category": "Water",
        "icon": "\U0001F4A7",      # 💧
        "shape": "rectangle",
        "size_m": 0.3,
        "width_m": 0.6,
        "on_wall": True,
        "color": "#546e7a",
        "fill_color": "#90a4ae",
        "fill_opacity": 0.6,
        "description": "Where the roof's water comes down a wall, onto a splash block. A rain barrel or a rain garden can take it.",
        "maintenance_hours_year": 0,
    },
    {
        "id": "spigot",
        "name": "Spigot",
        "category": "Water",
        "icon": "\U0001F6B0",      # 🚰
        "shape": "rectangle",
        "size_m": 0.3,
        "width_m": 0.3,
        "on_wall": True,
        "color": "#1565c0",
        "fill_color": "#42a5f5",
        "fill_opacity": 0.7,
        "description": "An outdoor tap for city water. With Advanced tools on, Design › Water says how far a hose from it reaches.",
        "maintenance_hours_year": 0,
    },

    # ── Habitat (native wildlife shelter & nesting structures) ────────
    {
        "id": "native_bee_log",
        "name": "Native Bee Habitat Log",
        "category": "Habitat",
        "icon": "\U0001FAB5",      # 🪵
        "shape": "rectangle",
        "size_m": 1.2,
        "width_m": 0.4,
        "color": "#6d4c41",
        "fill_color": "#8d6e63",
        "fill_opacity": 0.55,
        "description": "Drilled hardwood log or stumpery providing cavity nesting for native solitary bees (mason, leafcutter). Place sun-facing in a dry spot.",
        "maintenance_hours_year": 1,
    },
    {
        "id": "bee_hotel",
        "name": "Bee Hotel / Nest Box",
        "category": "Habitat",
        "icon": "\U0001F41D",      # 🐝
        "shape": "rectangle",
        "size_m": 0.6,
        "width_m": 0.3,
        "color": "#8d6e63",
        "fill_color": "#a1887f",
        "fill_opacity": 0.55,
        "description": "Purpose-built nesting structure with hollow stems / reed tubes for native solitary bees. South-facing, sheltered from wind and rain.",
        "maintenance_hours_year": 2,
    },
    {
        "id": "brush_pile",
        "name": "Brush Pile",
        "category": "Habitat",
        "icon": "\U0001F343",      # 🍃
        "shape": "circle",
        "size_m": 2.5,
        "color": "#5d4037",
        "fill_color": "#795548",
        "fill_opacity": 0.45,
        "description": "Loose stack of branches and prunings. Shelters chickadees, juncos, sparrows, native bees, and small mammals through winter.",
        "maintenance_hours_year": 1,
    },
    {
        "id": "snag",
        "name": "Snag (Standing Deadwood)",
        "category": "Habitat",
        "icon": "\U0001F332",      # 🌲
        "shape": "circle",
        "size_m": 1.0,
        "color": "#4e342e",
        "fill_color": "#6d4c41",
        "fill_opacity": 0.6,
        "description": "Standing dead or dying tree retained for woodpeckers, cavity nesters, fungi, and saproxylic insects. Leave 3–6 m where safe.",
        "maintenance_hours_year": 0,
    },
    {
        "id": "rock_xeriscape",
        "name": "Rock Xeriscape",
        "category": "Habitat",
        "icon": "\U0001FAA8",      # 🪨
        "shape": "ellipse",
        "size_m": 3.0,
        "color": "#6d6d6d",
        "fill_color": "#9e9e9e",
        "fill_opacity": 0.45,
        "description": "Dry-stacked rock garden / cairn for xeric natives (pasqueflower, harebell, prairie crocus), basking reptiles, and overwintering insects.",
        "maintenance_hours_year": 2,
    },
    {
        "id": "native_lawn_patch",
        "name": "Native Lawn Patch",
        "category": "Habitat",
        "icon": "\U0001F33F",      # 🌿
        "shape": "rectangle",
        "size_m": 6.0,
        "width_m": 4.0,
        "color": "#7cb342",
        "fill_color": "#aed581",
        "fill_opacity": 0.30,
        "description": "Low-mow native turf alternative — sedge meadow, blue grama, sheep fescue. Mow once or twice a year; supports ground-nesting bees.",
        "maintenance_hours_year": 4,
    },

    # ── Growing ───────────────────────────────────────────────────────
    {
        "id": "raised_bed",
        "name": "Raised Bed",
        "category": "Growing",
        "icon": "\U0001F331",      # 🌱
        "shape": "rectangle",
        "size_m": 3.0,
        "width_m": 1.2,
        "color": "#6d4c41",
        "fill_color": "#8d6e63",
        "fill_opacity": 0.35,
        "description": "Standard raised garden bed (3 m × 1.2 m). Useful for vegetable annuals or starting native seedlings before transplanting out.",
        "maintenance_hours_year": 20,
    },

    # ── Storage & Compost ─────────────────────────────────────────────
    {
        "id": "compost_bin",
        "name": "Compost Bin",
        "category": "Storage",
        "icon": "♻️",    # ♻️
        "shape": "circle",
        "size_m": 1.5,
        "color": "#4e342e",
        "fill_color": "#6d4c41",
        "fill_opacity": 0.45,
        "description": "3-bin compost system. Returns yard waste to soil instead of sending it to landfill.",
        "maintenance_hours_year": 12,
    },
    {
        "id": "shed",
        "name": "Tool Shed",
        "category": "Storage",
        "icon": "\U0001F3E0",      # 🏠
        "shape": "rectangle",
        "size_m": 3.0,
        "width_m": 2.5,
        "color": "#5d4037",
        "fill_color": "#795548",
        "fill_opacity": 0.45,
        "description": "Tool and equipment storage. Position near working beds for convenience.",
        "maintenance_hours_year": 3,
    },

    # ── Infrastructure ────────────────────────────────────────────────
    {
        "id": "door",
        "name": "Door",
        "category": "Infrastructure",
        "icon": "\U0001F6AA",      # 🚪
        "shape": "rectangle",
        "size_m": 0.9,
        "width_m": 1.2,
        "on_wall": True,
        "color": "#6d4c41",
        "fill_color": "#bcaaa4",
        "fill_opacity": 0.5,
        "description": "A door out to the yard. Its doorstep is kept clear, and the 3D's From the house stands here.",
        "maintenance_hours_year": 0,
    },
    {
        "id": "fence",
        "name": "Fence / Wall",
        "category": "Infrastructure",
        "icon": "\U0001F9F1",      # 🧱
        "shape": "rectangle",
        "size_m": 5.0,
        "width_m": 0.3,
        "color": "#78909c",
        "fill_color": "#90a4ae",
        "fill_opacity": 0.40,
        "description": "Fence, wall, or windbreak. A native hedge is usually a better choice for habitat: Placement → Communities has several.",
        "maintenance_hours_year": 4,
    },
    {
        "id": "fire_pit",
        "name": "Fire Pit",
        "category": "Infrastructure",
        "icon": "\U0001F525",      # 🔥
        "shape": "circle",
        "size_m": 2.0,
        "color": "#e64a19",
        "fill_color": "#ff7043",
        "fill_opacity": 0.35,
        "description": "Fire pit or outdoor cooking area. Keep clear of dry vegetation; treat as a gathering anchor for the human-use zone.",
        "maintenance_hours_year": 3,
    },
    # A bench (V4.29, F345): the owner's park had its benches as Custom areas,
    # drawn as flat patches in the 3D. It faces to the right of the way it is
    # turned, the side away from its back, which the map draws heavier
    # (``has_back``, html/map/05b-yard.js); the 3D draws it as a seat on two
    # end frames with a back and arms (html/scene3d/02e-furniture.js).
    {
        "id": "bench",
        "name": "Bench",
        "category": "Infrastructure",
        "icon": "\U0001F4BA",      # 💺
        "shape": "rectangle",
        "size_m": 1.8,
        "width_m": 0.6,
        "has_back": True,
        "color": "#4e342e",
        "fill_color": "#a1887f",
        "fill_opacity": 0.6,
        "description": "A bench with a back and arms. It faces away from its back, the heavier edge on the map: turn it with R or a right-click.",
        "maintenance_hours_year": 1,
    },
    # A pergola and a cabana (V5.21, F528, the owner on the second park: "these
    # should each be designed as features for the yard placement tab"). Both
    # are as wide as is typed, not only as long (``width_range``); ``plan`` is
    # what the map shows of one inside its outline (html/map/05b-yard.js); the
    # 3D builds each of its own boards (tools/yard_things/shelter.py).
    {
        "id": "pergola",
        "name": "Pergola",
        "category": "Infrastructure",
        "icon": "\u26F1\uFE0F",      # ⛱️
        "shape": "rectangle",
        "size_m": 3.6,
        "width_m": 3.0,
        "plan": "rafters",
        "color": "#6d4c41",
        "fill_color": "#d7ccc8",
        "fill_opacity": 0.35,
        "description": "Posts and beams with rafters over them, open to the sky between. About half of the midday sun comes through. It has no floor: draw a patio under it for one.",
        "maintenance_hours_year": 2,
    },
    {
        "id": "cabana",
        "name": "Cabana",
        "category": "Infrastructure",
        "icon": "\U0001F6D6",      # 🛖
        "shape": "rectangle",
        "size_m": 3.6,
        "width_m": 2.6,
        "plan": "room",
        "color": "#4e342e",
        "fill_color": "#a1887f",
        "fill_opacity": 0.6,
        "description": "A small room to sit in: a roof, three walls, a wooden floor and a bench. The side with no heavy line on the map is its open front: turn it with R or a right-click.",
        "maintenance_hours_year": 3,
    },
]

# One-time install-cost estimate (CAD [low, high]) per structure id. Coarse
# Alberta material/DIY-install ranges — surfaced only as an estimate, with the
# same disclaimer as plant pricing (see src/sourcing.py). Retained natural
# features (brush pile, snag) and free salvage cost nothing to "install".
# Lists, not tuples: struct_def is embedded in placed features and must
# round-trip through project JSON unchanged (a tuple reloads as a list and
# breaks save/load equality).
_INSTALL_COST_CAD: dict[str, list[float]] = {
    "pond":             [400.0, 2000.0],
    "swale":            [150.0, 700.0],
    "rain_garden":      [150.0, 600.0],
    "rain_barrel":      [60.0, 160.0],
    "native_bee_log":   [0.0, 50.0],
    "bee_hotel":        [25.0, 90.0],
    "brush_pile":       [0.0, 0.0],
    "snag":             [0.0, 0.0],
    "rock_xeriscape":   [120.0, 600.0],
    "native_lawn_patch": [50.0, 200.0],
    "raised_bed":       [80.0, 350.0],
    "compost_bin":      [50.0, 300.0],
    "shed":             [400.0, 2500.0],
    "fence":            [250.0, 1500.0],
    "fire_pit":         [120.0, 900.0],
    "bench":            [200.0, 1800.0],
    # What kits cost in Canada in December 2026 (V5.21; docs/REFERENCES.md,
    # *A pergola and a cabana*): built by somebody, either costs more.
    "pergola":          [600.0, 6000.0],
    "cabana":           [2000.0, 11000.0],
}
for _s in STRUCTURES:
    _s.setdefault("install_cost_cad", _INSTALL_COST_CAD.get(_s["id"], [0.0, 0.0]))

# What Placement › Yard's Size box (Structures' until V3.72) allows for each kind, in metres, as
# [low, high] (V3.70). Until then it ran 0.5 to 50 m for everything, and a
# bee hotel set to 50 m was drawn 133 m tall. **Estimates**, by form: a
# backyard wildlife pond to a large one, one rain barrel to a big cistern, a
# small stack of branches to a pile wildlife agencies call large. Kept out of
# the definitions themselves, which are saved into every placed structure.
_SIZE_RANGE_M: dict[str, tuple[float, float]] = {
    "pond":             (1.5, 12.0),
    "swale":            (3.0, 30.0),
    "rain_garden":      (1.5, 10.0),
    "rain_barrel":      (0.5, 1.2),
    "native_bee_log":   (0.5, 2.5),
    "bee_hotel":        (0.2, 1.2),
    "brush_pile":       (1.0, 5.0),
    "snag":             (0.3, 1.5),
    "rock_xeriscape":   (1.0, 10.0),
    "native_lawn_patch": (2.0, 30.0),
    "raised_bed":       (1.0, 8.0),
    "compost_bin":      (0.8, 3.0),
    "shed":             (1.5, 6.0),
    "fence":            (1.0, 50.0),
    "fire_pit":         (1.0, 4.0),
    "bench":            (1.0, 3.0),
    "pergola":          (2.0, 8.0),
    "cabana":           (2.0, 5.0),
    "door":             (0.7, 2.5),
    "downspout":        (0.2, 0.6),
    "spigot":           (0.1, 0.5),
}


#: The two that are as wide as is typed (V5.21): what a board of the size they
#: are drawn with carries across, about.
_WIDTH_RANGE_M: dict[str, tuple[float, float]] = {
    "pergola": (1.8, 4.5),
    "cabana": (1.8, 4.0),
}


def size_range(structure_id: str) -> tuple[float, float]:
    """``(low, high)`` in metres for a structure's Size box (V3.70)."""
    return _SIZE_RANGE_M.get(structure_id, (0.5, 50.0))


def width_range(structure_id: str) -> tuple[float, float] | None:
    """``(low, high)`` in metres for a structure's Width box, or ``None`` for
    one whose width is the catalogue's (V5.21)."""
    return _WIDTH_RANGE_M.get(structure_id)


def placed_def(structure_id: str, name: str, size_m: float,
               width_m: float | None = None) -> dict:
    """The definition a placed structure keeps: the catalogue's, at the size
    asked for, and at the width where it has one of its own to ask."""
    sd = dict(get_structure(structure_id)
              or {"id": structure_id, "name": name})
    sd["size_m"] = size_m
    if width_m and width_range(structure_id):
        sd["width_m"] = float(width_m)
    return sd


def size_words(structure: dict) -> str:
    """What the Size box measures for a structure: a rectangle's length (its
    width stays the catalogue's, as the map draws it, but for the two of
    :func:`width_range`), a door's width along its wall, else the width
    across."""
    if structure.get("on_wall"):
        return "Width (m):"
    return "Length (m):" if structure.get("shape") == "rectangle" \
        else "Across (m):"


# Quick lookup by id
_BY_ID: dict[str, dict] = {s["id"]: s for s in STRUCTURES}


def get_structure(structure_id: str) -> dict | None:
    """Return structure definition by id, or None.

    Returns None for legacy structure ids (herb_spiral, hugelkultur,
    keyhole_bed, chicken_coop, beehive, greenhouse, cold_frame) that
    were removed in the Native Habitat Designer pivot. Callers loading
    older project files should handle the None case by rendering a
    placeholder marker rather than crashing.
    """
    return _BY_ID.get(structure_id)


def get_all_structures() -> list[dict]:
    """Return all structure definitions."""
    return STRUCTURES.copy()


# The objects the 3D viewer draws itself, with no Blender model (V4.29,
# html/scene3d/02e-furniture.js), and how tall it draws each: a bench (F345)
# to the top of its back, and the fire pit (F348), a steel fire ring, to the
# top of its grate's post. Neither height grows with the size. The shade map
# casts at these (src/scene_structures.drawn_height), and
# tests/test_furniture.py holds the viewer's numbers to them. A pergola's is to
# the top of its laths and a cabana's to the front edge of its roof (V5.21).
_VIEWER_DRAWN_HEIGHT_M: dict[str, float] = {
    "bench": 0.85,
    "fire_pit": 0.45,
    "pergola": 2.6,
    "cabana": 2.75,
}


# A roof of laths on posts lets light through (V5.21, F528): the share of the
# sun it takes, how high the light comes in under it, and how far it hangs past
# the outline on the map. Worked out with rays through the pergola's own boards
# (tools/yard_things/shelter.py) at Edmonton's latitude, hour by hour on five
# days from May to September: 0.62 to 0.64 of a day's sun by how it is turned,
# about half at midsummer's noon and most of it when the sun is low.
_OPEN_ROOF: dict[str, dict] = {
    "pergola": {"takes": 0.6, "from_m": 2.4, "past_m": 0.35},
}


def open_roof(structure_id: Optional[str]) -> Optional[dict]:
    """What a roof on posts takes of the sun, ``{takes, from_m, past_m}``;
    ``None`` for what stands on the ground whole."""
    return _OPEN_ROOF.get(structure_id or "")


def viewer_drawn() -> dict[str, dict]:
    """Each object the viewer draws itself, described as a model's manifest
    entry describes a model: its catalogue size (and a rectangle's width),
    the height it is drawn and how it scales, by its footprint."""
    out = {}
    for sid, height in _VIEWER_DRAWN_HEIGHT_M.items():
        sd = _BY_ID[sid]
        spec = {"size_m": sd["size_m"], "height_m": height,
                "scale_mode": "footprint"}
        if "width_m" in sd:
            spec["width_m"] = sd["width_m"]
        out[sid] = spec
    return out


# ── Existing on-site features (V1.49) ────────────────────────────────────────
#
# Trees and buildings that already exist on the property. These are NOT part of
# the placeable structure catalogue (they don't belong in the structure browser
# and don't count toward the Habitat Value Score) — they're context the user
# marks so the design generator's shade model honours their cast shade
# (src/shade.py reads element_type existing_tree / existing_building). They ride
# the existing structure placement pipeline via these reserved ids, which
# src/controllers/map_events.py:_on_structure_placed recognises and writes as
# the existing_* feature types instead of a structure.

EXISTING_TREE_ID = "existing_tree"
EXISTING_BUILDING_ID = "existing_building"
EXISTING_FEATURE_IDS = frozenset({EXISTING_TREE_ID, EXISTING_BUILDING_ID})


#: The shape type a tree's traced outline is stored as: the map's controller
#: makes it a tree caster (``caster_kind``). The Yard tab's Tree traces one
#: with Advanced tools on (V3.81; Site › Features' Draw tree canopy before).
TREE_OUTLINE_SHAPE = "Tree canopy"


def existing_feature_def(feature_id: str, *, size_m: float,
                         height_m: float, foliage: str = "") -> dict:
    """Build a structure-style placement payload for an existing tree/building
    so it flows through the normal click-to-place machinery (the map renders it
    like any structure). ``size_m`` is the canopy/footprint diameter; height is
    carried through for the shade model. ``foliage`` ("deciduous"/"evergreen",
    trees only, V2.13) rides along so winter shade knows whether the crown is
    bare at the solstice."""
    if feature_id == EXISTING_TREE_ID:
        # Colour the crown by foliage so conifer vs deciduous is visible on
        # the 2D map (not just in the winter-shade weighting): a deep blue-
        # green conifer, a lighter/warmer broadleaf, a neutral green when the
        # type is unknown. Icon follows suit (🌲 vs 🌳).
        fol = (foliage or "").lower()
        if fol == "evergreen":
            color, fill, icon = "#1b5e20", "#2e7d32", "🌲"
        elif fol == "deciduous":
            color, fill, icon = "#8d6e00", "#c0ca33", "🌳"
        else:
            color, fill, icon = "#33691e", "#7cb342", "🌳"
        out = {"id": EXISTING_TREE_ID, "name": "Existing tree", "icon": icon,
               "shape": "circle", "size_m": float(size_m),
               "color": color, "fill_color": fill,
               "fill_opacity": 0.3, "height_m": float(height_m),
               "category": "Existing"}
        if foliage:
            out["tree_foliage"] = foliage
        return out
    return {"id": EXISTING_BUILDING_ID, "name": "Existing building",
            "icon": "🏠", "shape": "rectangle", "size_m": float(size_m),
            "width_m": float(size_m), "color": "#5d4037",
            "fill_color": "#8d6e63", "fill_opacity": 0.3,
            "height_m": float(height_m), "category": "Existing"}


def feature_def_of(props: dict) -> dict:
    """:func:`existing_feature_def` out of a stored tree's or building's own
    properties, under its name: what the map draws it with when a design
    opens, and what a redo puts back. A fruit tree to plant wears its own
    look (V5.21, ``src/fruit_trees.py``)."""
    from src import fruit_trees
    sd = existing_feature_def(
        EXISTING_BUILDING_ID if props.get("element_type")
        == EXISTING_BUILDING_ID else EXISTING_TREE_ID,
        size_m=props.get("size_m")
        or float(props.get("canopy_radius_m", 3.0)) * 2.0,
        height_m=props.get("height_m") or 6.0,
        foliage=props.get("tree_foliage") or "")
    sd["name"] = props.get("label", sd["name"])
    sd.update(fruit_trees.map_look(props))
    return sd

