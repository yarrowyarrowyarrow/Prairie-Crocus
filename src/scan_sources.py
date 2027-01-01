"""
scan_sources.py — every source *Scan this area* reads, at once (V3.95, F306).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

The owner, V3.94: a scan "took over a minute", its trees were "not properly
scanned whatsoever", every building read 5 m, and "truly the main thing I want
is for this feature to be snappy and accurate". The minute was OpenStreetMap's
query servers, asked one after another with 30 s each before the map tiles
that answer in a second; the trees were a machine-learning canopy map that
blurs a block's crowns into blobs. So:

* **Buildings come off the map tiles first** (``vector_tiles``: a CDN, no
  queue), with the streets the frontage reads, the offline building pack
  before them when it covers the yard, and OpenStreetMap's query servers only
  when neither answers.
* **Where the region pack has a city's LiDAR, it is the measurement**
  (``city_lidar``, ``lidar_features``): each building's roof height, roofs no
  map has, every tree's crown, height and width; the city's tree inventory and
  canopy map (``city_trees``) name the trees and say which are evergreen.
* **All of it at once**, off the UI thread: the map, the LiDAR and the city's
  two tree records are separate servers, so a scan takes as long as the
  slowest, about 2 to 4 s the first time in a neighbourhood and under one
  after (the LiDAR is kept).

Outside a pack with LiDAR, or when it cannot be read, the scan's trees come
from the canopy-height map as before (``tree_detect_flow``), and the result
says why (P9).

``gather`` is the whole read; the Qt worker in ``features_scan_flow`` only
runs it. Qt-free.
"""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Optional

from src.log import get_logger

log = get_logger(__name__)

#: Where the buildings came from, for the status line.
FROM_PACK, FROM_TILES, FROM_OVERPASS = "pack", "tiles", "overpass"


def map_items(bbox: dict, *, why: list, pack: Optional[Callable] = None,
              tiles: Optional[Callable] = None,
              overpass: Optional[Callable] = None) -> dict:
    """Buildings, streets and mapped trees for the box: the offline building
    pack when it covers it, else OpenStreetMap's map tiles, else its query
    servers. ``{"buildings", "roads", "trees", "from"}`` (and ``"bridges"``
    from the tiles), or ``{"failed":
    why}`` when nothing answered. The three readers are injectable."""
    if pack is None:
        def pack(b):
            from src.building_store import BuildingStore
            store = BuildingStore()
            return store.buildings_in_bbox(b) if store.has_data() else None
    if tiles is None:
        from src.vector_tiles import fetch_map as tiles
    if overpass is None:
        from src.osm_features import fetch_existing_features as overpass
    try:
        got = pack(bbox)
    except Exception:  # noqa: BLE001 — a broken pack is no pack
        log.exception("offline building pack unreadable")
        got = None
    if got:
        res = tiles(bbox, why=[])     # the streets and bridges, if they answer
        return {"buildings": list(got), "trees": [],
                "roads": list((res or {}).get("roads") or []),
                "bridges": list((res or {}).get("bridges") or []),
                "from": FROM_PACK}
    res = tiles(bbox, why=why)
    if res is not None:
        return {"buildings": list(res.get("buildings") or []), "trees": [],
                "roads": list(res.get("roads") or []),
                "bridges": list(res.get("bridges") or []), "from": FROM_TILES}
    res = overpass(bbox, why=why)
    if res is not None:
        out = dict(res)
        out["from"] = FROM_OVERPASS
        return out
    return {"failed": list(why)}


def _pack_scan(lat: float, lng: float) -> tuple:
    """``(the pack's key, its scan block)`` for a point, or ``("", {})``."""
    try:
        from src import region
        pack = region.at(lat, lng)
    except Exception:  # noqa: BLE001
        return "", {}
    if pack is None:
        return "", {}
    return pack.key, dict(pack.scan or {})


def gather(bbox: dict, *, outlines: list = (), catalogue: Optional[list] = None,
           min_height_m: Optional[float] = None, cache_dir: Optional[str] = None,
           read_map: Optional[Callable] = None,
           read_lidar: Optional[Callable] = None,
           get: Optional[Callable] = None, survey=None,
           scan: Optional[dict] = None) -> dict:
    """Read every source for ``bbox`` at once and measure what stands there.

    ``outlines``: buildings already in the design that there is something left
    to measure of (:func:`unmeasured_outlines`), along with the new ones.
    Returns::

        {"map": map_items' result, "survey": the Survey or None,
         "lidar_why": "" or city_lidar's reason (None: no LiDAR here),
         "buildings": items to add,
         "updates": [(i, height_m or None, footprint or None, its roof)],
         "trees": items to add, "measured": bool,
         "records": city trees found, "named": crowns a city tree named,
         "canopy": canopy pieces read, "moved_m": (east, north),
         "seconds": how long it took}

    ``updates`` are for ``outlines[i]``: a height when its roof was seen for
    the first time, a footprint when it was moved, and what
    ``lidar_features.ROOF_KEYS`` say of it. ``measured`` says whether the trees
    are the LiDAR's; when not, the caller asks the canopy-height map.
    Everything that reads the network is injectable for tests."""
    from src import city_lidar, city_trees
    started = time.monotonic()
    lat = (bbox["south"] + bbox["north"]) / 2.0
    lng = (bbox["west"] + bbox["east"]) / 2.0
    if scan is None:
        _key, scan = _pack_scan(lat, lng)
    if survey is None and scan.get("lidar"):
        survey = city_lidar.survey_for(lat, lng)
    read_map = read_map or (lambda b: map_items(b, why=[]))
    read_lidar = read_lidar or city_lidar.read_why
    trees_block, canopy_block = scan.get("trees"), scan.get("canopy")

    jobs = {"map": lambda: read_map(bbox)}
    if survey is not None:
        jobs["lidar"] = lambda: read_lidar(bbox, survey, cache_dir=cache_dir)
    if trees_block:
        jobs["records"] = lambda: city_trees.fetch(
            city_trees.inventory_url(trees_block, bbox), get=get)
    if canopy_block and survey is not None:
        jobs["canopy"] = lambda: city_trees.fetch(
            city_trees.canopy_url(canopy_block, bbox), get=get)
    with ThreadPoolExecutor(len(jobs)) as pool:
        futures = {k: pool.submit(fn) for k, fn in jobs.items()}
        got = {}
        for k, fut in futures.items():
            try:
                got[k] = fut.result()
            except Exception:  # noqa: BLE001 — one source must not end the scan
                log.exception("scan source %s failed", k)
                got[k] = None
    mapped = got.get("map") or {"failed": []}
    heights, lidar_why = (got.get("lidar") or (None, city_lidar.UNREADABLE)) \
        if survey is not None else (None, None)
    rows, _w = got.get("records") or (None, "")
    records = city_trees.parse_inventory(rows, trees_block) \
        if rows and trees_block else []
    pieces, _w = got.get("canopy") or (None, "")
    canopy = city_trees.parse_canopy(pieces, canopy_block) \
        if pieces and canopy_block else []
    if catalogue is None:
        from src.existing_trees import catalogue_trees
        catalogue = catalogue_trees()
    owner = (trees_block or {}).get("owner_words") or "a city tree"

    out = {"map": mapped, "survey": survey, "lidar_why": lidar_why,
           "buildings": list(mapped.get("buildings") or []), "updates": [],
           "trees": [], "measured": False, "records": len(records),
           "named": 0, "canopy": len(canopy), "moved_m": (0.0, 0.0)}
    if heights is not None:
        out.update(_measure(heights, out["buildings"], list(outlines),
                            records, canopy, catalogue, owner,
                            (canopy_block or {}).get("name", ""),
                            min_height_m,
                            [b["line"] for b in mapped.get("bridges") or []]))
    else:
        # No measurement: each city tree at a size estimated from its trunk,
        # named; the canopy-height map's trees are deduplicated against them.
        out["trees"] = [city_trees.unmeasured_item(r, catalogue, owner)
                        for r in records]
    out["seconds"] = round(time.monotonic() - started, 1)
    return out


def _measure(heights, new_buildings: list, outlines: list, records: list,
             canopy: list, catalogue: list, owner: str, canopy_name: str,
             min_height_m: Optional[float], bridges: list = ()) -> dict:
    """The LiDAR's buildings and trees, named; city trees it saw no crown
    for added at their trunk's estimate."""
    from src import city_trees, lidar_features
    old_at = [i for i, o in enumerate(outlines) if o.get("footprint")]
    old = [outlines[i] for i in old_at]
    with_ring = [b for b in new_buildings if b.get("footprint")]
    without = [b for b in new_buildings if not b.get("footprint")]
    seeds = [(r["lat"], r["lng"], r) for r in records]
    kw = {} if not min_height_m else {"min_height_m": float(min_height_m)}
    got = lidar_features.measure(heights, with_ring + old, seeds,
                                 canopy=canopy, bridges=bridges, **kw)
    measured = got["buildings"]
    buildings = measured[:len(with_ring)] + without
    # An outline already in the design moves with the new ones (the fit is
    # one shift for the map's whole box), measured or not: else the map's
    # copy of it, moved, is no longer within a duplicate's reach of it. One
    # measured before lies on its roof already, and keeps its height: what a
    # person typed since is theirs (V5.36).
    updates = []
    for i, item in enumerate(measured[len(with_ring):len(with_ring) + len(old)]):
        roof = {k: item[k] for k in lidar_features.ROOF_KEYS
                if item.get(k) is not None}
        height = item["height_m"] if item.get("height_measured") \
            and not old[i].get("seen") else None
        footprint = item["footprint"] \
            if item["footprint"] != old[i]["footprint"] else None
        if height is not None or footprint or roof:
            updates.append((old_at[i], height, footprint, roof))
    buildings += measured[len(with_ring) + len(old):]       # the LiDAR's own
    trees = got["trees"]
    named = sum(1 for t in trees if isinstance(t.get("seed"), dict))
    seen = {id(t["seed"]) for t in trees if isinstance(t.get("seed"), dict)}
    city_trees.name_crowns(trees, catalogue, owner, canopy_name)
    # A city tree with no crown: planted since the survey, or under 2 m, or
    # standing under a bigger one. Its size from its trunk, said so.
    for r in records:
        if id(r) not in seen and heights.in_yard(r["lat"], r["lng"]):
            trees.append(city_trees.unmeasured_item(r, catalogue, owner))
    return {"buildings": buildings, "updates": updates, "trees": trees,
            "measured": True, "named": named, "moved_m": got["moved_m"]}


# ── Into the design ──────────────────────────────────────────────────────────

#: Trees an earlier scan guessed (the canopy-height map's, the photo's): a
#: measurement replaces them unless the person has named one.
GUESSED = ("canopy-height", "imagery")


def _in_box(lat, lng, bbox: dict) -> bool:
    return (lat is not None and lng is not None
            and bbox["south"] <= lat <= bbox["north"]
            and bbox["west"] <= lng <= bbox["east"])


def unmeasured_outlines(project: dict, bbox: dict) -> tuple:
    """``(features, outlines)``: the buildings in the box an earlier scan left
    something of to measure, and their outlines for :func:`gather`: at a
    placeholder height, or, measured before V5.36, without the low parts of
    their roofs (and before V4.17 without its form). One whose height was
    measured or typed is marked ``"seen"``: it keeps it."""
    from src.osm_features import SCANNED
    feats, outlines = [], []
    for f in project.get("features", []):
        p = f.get("properties") or {}
        ring = ((f.get("geometry") or {}).get("coordinates") or [None])[0]
        if (p.get("element_type") != "canopy_footprint"
                or p.get("source") not in SCANNED
                or "roof_parts" in p
                or not ring or not _in_box(p.get("lat"), p.get("lng"), bbox)):
            continue
        feats.append(f)
        outlines.append({"lat": p["lat"], "lng": p["lng"],
                         "footprint": [list(pt) for pt in ring],
                         "seen": "height_measured" in p})
    return feats, outlines


def guessed_trees(project: dict, bbox: dict) -> list:
    """The trees in the box an earlier scan guessed and nobody has named."""
    out = []
    for f in project.get("features", []):
        p = f.get("properties") or {}
        c = (f.get("geometry") or {}).get("coordinates") or []
        if (p.get("element_type") == "existing_tree"
                and p.get("source") in GUESSED and not p.get("tree_species")
                and len(c) >= 2 and _in_box(c[1], c[0], bbox)):
            out.append(f)
    return out


def apply_to_project(project: dict, gathered: dict, *, bbox: dict,
                     boundary=None, margin_m: float = 30.0,
                     area_note: str = "", outline_feats: list = ()) -> dict:
    """Put what :func:`gather` found into the design (in place; the caller
    makes it one undo step): the buildings and streets, the heights measured
    for buildings already there, and, when the trees were measured, the trees,
    replacing those an earlier scan guessed. Returns ``{"osm":
    import_osm_result's answer, "updated" (buildings there was something new to
    say of: a height, or a low garage or porch), "moved"
    (outlines moved), "replaced", "trees_added"}``."""
    from src.lidar_features import ROOF_KEYS
    from src.osm_features import (add_features_to_project, filter_to_boundary,
                                  import_osm_result, ring_centroid)
    # The outlines already here first: moved onto the roofs, the new copies
    # of them are recognised as the same buildings and not added again.
    updated = moved = 0
    for i, height, footprint, *roof in gathered.get("updates") or []:
        if not 0 <= i < len(outline_feats):
            continue
        feat = outline_feats[i]
        props = feat.setdefault("properties", {})
        if height is not None:
            props["height_m"] = float(height)
            props["height_measured"] = True
        of_it = roof[0] if roof else {}
        if of_it:                         # V4.17, V5.36: what its roof is
            for key in ROOF_KEYS:
                props.pop(key, None)
            props.update(of_it)
        if height is not None or of_it.get("roof_parts"):
            updated += 1
        if footprint:
            feat["geometry"] = {"type": "Polygon", "coordinates": [footprint]}
            centre = ring_centroid(footprint)
            if centre:
                props["lat"], props["lng"] = centre
            moved += 1
    mapped = gathered.get("map") or {"failed": []}
    lidar_only = [b for b in gathered.get("buildings") or []
                  if b.get("source") == "lidar"]
    if "failed" in mapped:
        osm = import_osm_result(mapped, project, boundary=boundary,
                                margin_m=margin_m, area_note=area_note)
        kept, _i, _n = filter_to_boundary(lidar_only, boundary, margin_m)
        osm["added"] += add_features_to_project(kept, project)
    else:
        # Streets: an Overpass answer with none says there are none; the
        # tiles not answering for a pack's yard says nothing (``None`` keeps
        # the streets an earlier import stored).
        roads = mapped.get("roads")
        if not roads and mapped.get("from") != FROM_OVERPASS:
            roads = None
        osm = import_osm_result(
            {"buildings": gathered.get("buildings") or [],
             "trees": ([] if gathered.get("measured")
                       else list(mapped.get("trees") or [])),
             "roads": roads},
            project, boundary=boundary, margin_m=margin_m,
            area_note=area_note)
    replaced = 0
    if gathered.get("measured"):
        gone = {id(f) for f in guessed_trees(project, bbox)}
        if gone:
            project["features"] = [f for f in project.get("features", [])
                                   if id(f) not in gone]
            replaced = len(gone)
    kept, _i, _n = filter_to_boundary(gathered.get("trees") or [], boundary,
                                      margin_m)
    added = add_features_to_project(kept, project)
    name_the_house(project)
    return {"osm": osm, "updated": updated, "moved": moved,
            "replaced": replaced, "trees_added": added}


def name_the_house(project: dict) -> None:
    """The scan calls every roof "Building", the person's own among fourteen:
    theirs is a House, as one they drew would be (V5.13). Only a scanned one
    the size of a house, standing in the outline, that nobody has named."""
    from src import frontage, yard_kinds
    from src.geometry import point_in_ring
    from src.project import scans_word
    from src.sun_shade import feature_centre
    from src.yard_overview import HOUSE_M2
    lot, house = frontage.boundary_ring(project), frontage.house_in(project)
    at = feature_centre(house) if house else None
    if at is None or len(lot) < 3 or not point_in_ring(at[0], at[1], lot):
        return
    props = house.get("properties") or {}
    ring = yard_kinds.footprint_ring(house) or []
    if (props.get("building") or not scans_word(props)
            or len(ring) < 4 or yard_kinds.ring_area_m2(ring) < HOUSE_M2):
        return
    props["building"], props["label"] = yard_kinds.BUILDINGS[0][0], ""


def words(gathered: dict, *, updated: int = 0, replaced: int = 0) -> str:
    """Where a scan's finds came from, for the status line (P9: a source that
    could not be read is said, with why)."""
    from src import city_lidar
    survey = gathered.get("survey")
    bits = []
    if gathered.get("measured") and survey is not None:
        flown = f" ({survey.flown})" if survey.flown else ""
        named = gathered.get("named") or 0
        bits.append(f"Measured from {survey.name}{flown}"
                    + (f"; {named} tree{'s' if named != 1 else ''} named by "
                       "the city." if named else "."))
    elif survey is not None:
        why = city_lidar.reason_words(gathered.get("lidar_why") or "", survey)
        bits.append(why[:1].upper() + why[1:]
                    + ": the trees came from the canopy-height map instead.")
    # The outlines moved onto the roofs (V3.95) is the log's, not the
    # line's: the owner found the panel said too much (V3.96).
    east, north = gathered.get("moved_m") or (0.0, 0.0)
    if (east * east + north * north) ** 0.5 >= 1.0:
        log.info("map outlines moved %.1f m east, %.1f m north onto the "
                 "roofs", east, north)
    if updated:
        bits.append(f"Measured {updated} building"
                    f"{'s' if updated != 1 else ''} already on the map.")
    if replaced:
        bits.append(f"Replaced {replaced} guessed tree"
                    f"{'s' if replaced != 1 else ''}.")
    if gathered.get("seconds") is not None:
        bits.append(f"({gathered['seconds']:.1f} s)")
    return " ".join(bits)
