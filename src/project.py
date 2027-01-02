"""
project.py — Save/load Prairie Crocus projects as GeoJSON (Step 4 implementation).

For Step 1 this provides a minimal stub with the data structures defined,
but no file I/O yet.  The full implementation comes in Step 4.
"""

import json
import os
import tempfile
from datetime import datetime, timezone
from typing import Optional
from src.projection import M_PER_DEG_LAT


def _utc_now_iso() -> str:
    """Naive-UTC ISO timestamp, matching the legacy datetime.utcnow()
    output exactly while avoiding its Python 3.12+ deprecation warning."""
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat()

# 1.7 (V1.48): added the `existing_tree` / `existing_building` feature types
# (user-marked shade casters).
# 1.8 (V2.05): added the `site_photo` feature type (F24 map-underlay photo) and
# the `field_notes` properties block (F6 site-walk notes). Additive — older
# readers ignore unknown element_types in project_to_map_data and unknown
# properties keys, so projects stay forward/backward compatible.
# 1.9 (V2.22): plant features carry a stable `feature_id` (pf_<hex>), minted
# at placement by src/project_store.plant_feature. Identity for mutations —
# coordinate matching remains as the legacy-file fallback. Additive.
# 1.10 (V3.11): the `measurement` feature type (src/measurements.py: a
# measurement is part of the design, so undo and save reach it), and a
# boundary's `name` and `show_handles` properties (the legend's names and the
# corner-handle switch). Additive, like 1.7 and 1.8.
# 1.11 (V3.72): every drawn area and line carries its `kind`
# (src/yard_kinds.py) and its options (`raised_cm`, `surface`, `fence_kind`,
# `building`, and since V5.42 a deck's `deck_cm`); a drawn Building is a
# `canopy_footprint` like a scanned one; a placed object may carry
# `bearing_deg`. Older designs are converted on open
# (src/yard_upgrade.py), and every drawn area keeps a shape type an older copy
# reads, so this too is additive for anything a 1.10 copy draws.
SCHEMA_VERSION = "1.11"


def new_placement_group_id() -> str:
    """Generate a fresh unique placement group identifier.

    Plants placed by the same gesture (Single click, Row, Grid, Circle, Polyculture)
    share a group id so they can be selected/deleted as one unit.
    """
    import uuid
    return "pg_" + uuid.uuid4().hex[:10]


def community_id_for(center_lat, center_lng):
    """Stable per-instance key for a placed community, derived from its
    anchor centre. Members of the same community instance share this key so
    the map can isolate one community within a row/grid of communities (which
    all share a single placement_group_id). Returns ``None`` for plants that
    have no community centre.
    """
    if center_lat is None or center_lng is None:
        return None
    return f"{round(float(center_lat), 6)}_{round(float(center_lng), 6)}"


def new_project(name: str = "Untitled Design") -> dict:
    """Return a fresh empty project dict."""
    return {
        "type": "FeatureCollection",
        "properties": {
            "schema_version": SCHEMA_VERSION,
            "project_name": name,
            "created": _utc_now_iso(),
            "hardiness_zone": None,
            "notes": "",
            "site_config": {
                "latitude": None,
                "longitude": None,
                "area_m2": None,
                "hardiness_zone": None,
                "soil_type": None,
                "sun_exposure": None,
                "wind_exposure": None,
                "priorities": [],
            }
        },
        "features": []
    }


def save_project(project: dict, path: str) -> None:
    """Write project dict to a .perma.geojson file — atomically.

    A design is a single file, so durability is the whole game here:
    the JSON is serialized to a sibling temp file first (same directory ⇒
    same filesystem), fsynced, then ``os.replace``d over the target — a
    crash or power cut mid-save can truncate only the temp file, never the
    user's design. The previous on-disk version survives one save as
    ``<path>.bak`` so even a *successfully saved* mistake is recoverable.
    """
    path = os.path.abspath(path)
    directory = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(
        prefix=os.path.basename(path) + ".", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(project, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(path):
            try:
                os.replace(path, path + ".bak")
            except OSError:
                pass  # backup is best-effort; the atomic swap below still holds
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def load_project(path: str) -> dict:
    """Read and return a project dict from a .perma.geojson file, in the form
    this version stores (``src/yard_upgrade.py``: a design saved before V3.72
    is converted here, so every door a design comes in by reads it the same
    way; nothing is written back until it is saved)."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    # Checked before it is upgraded, drawn or remembered: the file may be a
    # stranger's (src/design_safety.py, V4.32).
    from src import design_plants, design_safety, yard_upgrade
    design_safety.check(data)
    yard_upgrade.upgrade(data)
    # Its plants by name: their numbers are the catalogue's it was saved with.
    design_plants.repoint(data)
    return data


def feature_to_shape(feature: dict) -> Optional[dict]:
    """Convert one ``custom_shape`` / ``canopy_footprint`` Polygon feature to the
    map-widget shape dict (``loadShape`` input), or ``None`` if it isn't a usable
    polygon. Shared by ``project_to_map_data`` and the footprint-import path so
    both build the shape dict identically (id + height round-trip)."""
    geom = feature.get("geometry", {})
    if geom.get("type") != "Polygon":
        return None
    coords = geom.get("coordinates") or []
    if not coords:
        return None
    props = feature.get("properties", {})
    points = [[pt[1], pt[0]] for pt in coords[0]]   # (lng,lat) → (lat,lng)
    if len(points) > 1 and points[0] == points[-1]:
        points = points[:-1]                        # drop closing duplicate
    if len(points) < 3:
        return None
    # canopy_footprint carries a height (it casts shade); plain shapes default
    # to 0. `or 0.0` coalesces a demoted shape's explicit None height.
    from src import clicked_thing, yard_kinds
    from src.loose_ground import words_for
    return {
        "points": points,
        "shape_id": props.get("shape_id"),
        "shape_type": props.get("shape_type", "Custom"),
        "label": props.get("label", ""),
        "fill_color": props.get("fill_color", "#4caf50"),
        "stroke_color": props.get("stroke_color", "#2e7d32"),
        "fill_opacity": props.get("fill_opacity", 0.25),
        "dash_array": props.get("dash_array", ""),
        "height_m": props.get("height_m") or 0.0,
        # What the map writes on it (V3.72): the kind's words, since a drawn
        # kind keeps an older shape type for older copies of the app.
        "kind": props.get("kind") or "",
        "kind_words": kind_words(feature),
        # Ground the plants stand in, which View → Planted Areas takes off
        # the map (V4.37, F379).
        "planted": _is_planted_area(feature),
        # A rain garden: ticks inside its edge say it goes down (V5.21).
        "dug": _is_dug(feature),
        # What it costs, under the pointer, and whether its right-click asks
        # what it is made of (V5.22, src/area_details.py).
        "note": words_for(feature),
        "details": yard_kinds.has_details(feature),
        # It marks what is really there: Delete leaves it when a click is all
        # that picked it (V5.48).
        "stays": clicked_thing.stays(feature),
    }


def _is_dug(feature: dict) -> bool:
    from src.yard_kinds import is_dug
    return is_dug(feature)


def _is_planted_area(feature: dict) -> bool:
    from src.planted_areas import is_planted_area
    return is_planted_area(feature)


def scans_word(props: dict) -> bool:
    """Whether a building's label is the word the scan writes on every roof,
    "Building", and no name anybody gave it."""
    return ((props or {}).get("label") or "").startswith("Building")


def kind_words(feature: dict) -> str:
    """What the map writes on a drawn area with no name of its own: "House",
    "Raised bed, 30 cm", "Path: flagstone", and "Bed: gravel" where gravel
    covers it (V5.22; wood chips go unsaid). Asked for one still being drawn
    too (``controllers/mode.py``), which had said "Building" until the map was
    next drawn afresh (V5.13)."""
    from src import decks, yard_kinds
    k = yard_kinds.kind_of(feature)
    if k is None:
        return ""
    words = k.words
    props = feature.get("properties") or {}
    if k.key == "bed" and props.get("raised_cm"):
        words = f"Raised bed, {int(props['raised_cm'])} cm"
    elif k.key == "deck" and decks.is_built(feature):
        words += f", {decks.height_cm(props)} cm up"            # (V5.42)
    elif k.key == "building" and props.get("building"):
        words = str(props["building"]).capitalize()
    elif props.get("surface"):
        opt = yard_kinds.option(k, "surface")
        words += ": " + dict(opt.choices).get(props["surface"],
                                              props["surface"]).lower()
    if (yard_kinds.option(k, "covered") is not None
            and yard_kinds.covered_with(feature) == yard_kinds.GRAVEL):
        words += ": gravel"
    return words


def feature_to_hedgerow(feature: dict) -> Optional[dict]:
    """A drawn line as the map's ``loadHedgerow`` takes it, or ``None``. Its
    ``hedge_id`` rides along (V3.72) so the map and the design name the same
    line, and the map draws it without telling Python it was drawn."""
    geom = feature.get("geometry", {})
    if geom.get("type") != "LineString":
        return None
    props = feature.get("properties", {})
    return {
        "hedge_kind": props.get("hedge_kind") or "",
        "points": [[pt[1], pt[0]] for pt in geom.get("coordinates") or []],
        "hedge_id": props.get("hedge_id") or "",
        "style": props.get("style", "hedge"),
        "kind": props.get("kind") or "",
        "fence_kind": props.get("fence_kind") or "",
        "color": props.get("color", "#4caf50"),
        "width_m": props.get("width_m", 1.5),
        "spacing_m": props.get("spacing_m", 1.0),
        "species": props.get("species", ""),
    }


def _ring_area_m2(ring_lnglat: list) -> float:
    """Planar shoelace area (m²) of a closed ``[lng, lat]`` ring via the local
    cos-lat metric — mirrors ``html/map.html``'s ``_polygonArea`` so the stored
    area matches what the map shows. ``0.0`` for a degenerate ring."""
    import math
    pts = ring_lnglat or []
    if len(pts) < 3:
        return 0.0
    ref_lng, ref_lat = pts[0][0], pts[0][1]
    cos_lat = math.cos(ref_lat * math.pi / 180.0) or 1e-9
    m = [((p[0] - ref_lng) * M_PER_DEG_LAT * cos_lat,
          (p[1] - ref_lat) * M_PER_DEG_LAT) for p in pts]
    from src.geometry import signed_area
    return abs(signed_area(m))


def update_shape_geometry(project: dict, shape_id: str,
                          points_latlng: list) -> bool:
    """Rewrite a ``custom_shape`` / ``canopy_footprint`` feature's polygon to a
    new outline after a map vertex-drag edit. ``points_latlng`` is the open ring
    the map sends (a list of ``[lat, lng]`` vertices). Re-sizes the footprint's
    ``canopy_radius_m`` from the new ring, refreshes the stored ``area_m2``, and
    refreshes the stored centroid for scanned buildings, so keep-out
    (``src/exclusion.py``), the area readout, and the circle fallback stay in
    step with the edited shape. Returns True when a matching shape was updated.
    Pure — mutates ``project`` in place (Qt-free, unit-testable)."""
    if not points_latlng or len(points_latlng) < 3:
        return False
    from src import house_parts
    from src.osm_features import SCANNED_SOURCES, ring_centroid, ring_radius_m
    ring = [[pt[1], pt[0]] for pt in points_latlng]    # [lat,lng] → [lng,lat]
    ring.append(ring[0])                               # close the ring
    for f in project.get("features", []):
        props = f.get("properties", {}) or {}
        if props.get("shape_id") != shape_id:
            continue
        geom = f.setdefault("geometry", {})
        if house_parts.KEY in props:            # its garage goes along (V5.36)
            house_parts.moved(props, (geom.get("coordinates") or [[]])[0], ring)
        geom["type"] = "Polygon"
        geom["coordinates"] = [ring]
        props["area_m2"] = _ring_area_m2(ring)         # keep the area readout fresh
        if (props.get("cast_shade")
                or props.get("element_type") == "canopy_footprint"):
            props["canopy_radius_m"] = max(0.5, ring_radius_m(ring))
            if props.get("source") in SCANNED_SOURCES:
                c = ring_centroid(ring)
                if c:
                    props["lat"], props["lng"] = c
        return True
    return False


def structure_map_def(props: dict) -> dict:
    """A placed structure's definition as the map draws it: the stored one,
    with the way it faces (V3.72; ``src/scene_structures.bearing_of``)."""
    from src.scene_structures import bearing_of
    sd = dict(props.get("struct_def") or {})
    if not sd.get("id") and props.get("struct_id"):
        sd["id"] = props["struct_id"]
    bearing = bearing_of(props)
    if bearing:
        sd["bearing_deg"] = bearing
    return sd


def project_to_map_data(project: dict) -> dict:
    """
    Extract map elements from the project for loading into the map widget.
    Returns dict with boundaries (list), plants, structures, hedgerows, shapes.
    """
    from src import measurements
    result = {
        "boundaries": [],   # list of {id, points, color, showLengths, showArea,
                            #          showHandles, name}
        "boundary": None,   # kept for backward compat — first boundary's points
        "plants": [],
        "structures": [],
        "hedgerows": [],
        "shapes": [],
        "contours": [],
        "auto_contours": [],   # auto-generated contour features (MultiLineString)
        "slope_overlay": None, # cached slope-overlay metadata (PNG regenerated on demand)
        "water_overlay": None, # cached water-flow metadata (PNG regenerated on demand)
        "annotations": [],     # text notes pinned to the map (V1.81)
        "measurements": [],    # {id, points: [[lat, lng], [lat, lng]]} (V3.11)
    }
    for feature in project.get("features", []):
        props = feature.get("properties", {})
        geom  = feature.get("geometry", {})
        etype = props.get("element_type")

        if etype == "property_boundary" and geom.get("type") == "Polygon":
            ring = geom["coordinates"][0]
            pts = [[pt[1], pt[0]] for pt in ring]
            bd = {
                "id":          props.get("boundary_id", f"b_loaded_{len(result['boundaries'])}"),
                "points":      pts,
                "color":       props.get("color", "green"),
                "showLengths": props.get("show_lengths", True),
                "showArea":    props.get("show_area", True),
                "showHandles": props.get("show_handles", True),
                "name":        props.get("name") or "",
            }
            result["boundaries"].append(bd)
            if result["boundary"] is None:
                result["boundary"] = pts   # backward compat

        elif etype == "plant" and geom.get("type") == "Point":
            lng, lat = geom["coordinates"]
            # Backward compat: legacy projects have no placement_group_id —
            # assign a fresh unique one so each pre-existing plant becomes a
            # singleton group. This keeps the group abstraction uniform and
            # lets group-delete operate consistently.
            group_id = props.get("placement_group_id") or new_placement_group_id()
            record = {
                "plant_id":    props.get("plant_id", 0),
                "common_name": props.get("common_name", "Unknown"),
                "lat": lat,
                "lng": lng,
                "placement_group_id": group_id,
                "polyculture_name": props.get("polyculture_name", ""),
                "polyculture_center_lat": props.get("polyculture_center_lat"),
                "polyculture_center_lng": props.get("polyculture_center_lng"),
            }
            # Stable per-feature identity (schema 1.9) — carried when the
            # file has one; legacy features stay id-less (coordinate
            # fallback) rather than minting fresh ids every load.
            if props.get("feature_id"):
                record["feature_id"] = props["feature_id"]
            result["plants"].append(record)

        elif etype in ("existing_tree", "existing_building") \
                and geom.get("type") == "Point":
            # V1.49: user-marked existing trees/buildings. Reconstruct a
            # structure-style def so they render through the same map path
            # (loadStructure) on reload.
            # Its crown's foliage goes with it, so that the map colours a
            # conifer and a broadleaf apart (V2.26).
            lng, lat = geom["coordinates"]
            from src.db.structures import feature_def_of
            result["structures"].append({
                "lat": lat, "lng": lng, "struct_def": feature_def_of(props),
            })

        elif etype == "structure" and geom.get("type") == "Point":
            lng, lat = geom["coordinates"]
            result["structures"].append({
                "lat": lat,
                "lng": lng,
                "struct_def": structure_map_def(props),
            })

        elif etype == "hedgerow" and geom.get("type") == "LineString":
            line = feature_to_hedgerow(feature)
            if line:
                result["hedgerows"].append(line)

        elif (etype in ("custom_shape", "canopy_footprint")
              and geom.get("type") == "Polygon"):
            sh = feature_to_shape(feature)
            if sh:
                result["shapes"].append(sh)

        elif etype == "contour_line" and geom.get("type") == "LineString":
            points = [[pt[1], pt[0]] for pt in geom["coordinates"]]
            result["contours"].append({
                "points": points,
                "elevation_m": props.get("elevation_m", 0),
                "color": props.get("color", "#795548"),
            })

        elif etype == "auto_contour":
            segments_lnglat = []
            if geom.get("type") == "MultiLineString":
                segments_lnglat = geom.get("coordinates") or []
            elif geom.get("type") == "LineString":
                segments_lnglat = [geom.get("coordinates") or []]
            segments = [
                [[pt[1], pt[0]] for pt in seg]
                for seg in segments_lnglat if len(seg) >= 2
            ]
            if segments:
                result["auto_contours"].append({
                    "elevation_m": props.get("elevation_m", 0),
                    "color":       props.get("color", "#44cc00"),
                    "segments":    segments,
                })

        elif etype == "slope_overlay":
            result["slope_overlay"] = {
                "bbox":         props.get("bbox") or {},
                "stats":        props.get("stats") or {},
                "interval_m":   props.get("interval_m"),
                "resolution_m": props.get("resolution_m"),
                "source":       props.get("source", ""),
            }

        elif etype == "water_overlay":
            result["water_overlay"] = {
                "bbox":         props.get("bbox") or {},
                "resolution_m": props.get("resolution_m"),
                "source":       props.get("source", ""),
            }

        elif etype == "annotation" and geom.get("type") == "Point":
            lng, lat = geom["coordinates"]
            result["annotations"].append({
                "annotation_id": props.get("annotation_id", ""),
                "lat": lat,
                "lng": lng,
                "text": props.get("text", ""),
            })

        elif etype == measurements.ELEMENT_TYPE:
            ms = measurements.to_map_data(feature)
            if ms:
                result["measurements"].append(ms)

    return result
