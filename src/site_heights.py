"""
site_heights.py — the finest ground heights to be had for a yard, or none
(V3.83, F281).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

Read by the downspouts' traces (``src/runoff_flow.py``), since V3.86 (F295) by
Plan My Yard's wet and dry zones (``zoning.plan_elevation_grid``), and since
V4.26 (F204) by the ground the 3D preview stands a design on
(``zoning.scene_elevation_grid``), over a box reaching the trees round it.

Where a downspout's water runs is a question of a few centimetres over a few
metres, which only the fine sources answer: a city's own bare ground where its
pack has a LiDAR survey (``src/city_ground.py``), the City of Edmonton's 0.5 m
contours (read into a 3 m grid, ``terrain._grid_from_contours``) and NRCan's
HRDEM (1 to 2 m LiDAR, where it has been flown). The 30 m Copernicus model the
Slope page falls back to puts a whole lot in one or two cells, so a trace on it
would be invented: :func:`fine_grid` never reads it, and says so.

The same sources, in the same order, as the Slope page's
(``terrain.generate_terrain``), and through the same disk caches, so a yard
whose slope has been shown is traced with no network. From V4.38 to V5.12 the
page read the bare ground and this module still the contours, which are older
than the newer suburbs: on a lot above a ravine the page's water ran down the
front lawn to the street and a downspout's over the neighbour's line (F386,
V5.13). Network-bound: call it off the window's thread (``src/runoff_flow.py``).
"""

from __future__ import annotations

from typing import Optional
from src.projection import M_PER_DEG_LAT

#: A grid coarser than this cannot say where a downspout's water runs.
FINE_ENOUGH_M = 5.0
#: How far round the yard the heights are read, metres: a trace may leave it.
MARGIN_M = 20.0
_M_PER_DEG = M_PER_DEG_LAT


def bbox_round(points: list, margin_m: float = MARGIN_M) -> Optional[dict]:
    """The ``{south, north, west, east}`` box round ``points`` (``(lat,
    lng)``), ``margin_m`` wider each way; ``None`` with no points."""
    import math
    pts = [(float(a), float(b)) for a, b in points or []]
    if not pts:
        return None
    lats, lngs = [p[0] for p in pts], [p[1] for p in pts]
    mid = 0.5 * (min(lats) + max(lats))
    dlat = margin_m / _M_PER_DEG
    dlng = margin_m / (_M_PER_DEG * (math.cos(math.radians(mid)) or 1e-9))
    return {"south": min(lats) - dlat, "north": max(lats) + dlat,
            "west": min(lngs) - dlng, "east": max(lngs) + dlng}


#: What a level grid read from one contour says it is (V3.86): the contours'
#: own source (``terrain``, which names the place), and that one level only
#: was in reach.
def _flat_source() -> str:
    from src import terrain
    return terrain.CONTOUR_GRID_SOURCE + ", one level in reach"


FLAT_SOURCE = _flat_source()


def level_grid(bbox: dict, height_m: float, resolution_m: float) -> dict:
    """A grid at one height over ``bbox``, marked ``flat``: the City's
    survey covers the ground and finds it within one contour interval
    (0.5 m) of one line, with no second line to say which way it falls."""
    from src import terrain
    cols, rows = terrain.grid_dims(bbox, resolution_m)
    return {"grid": [[float(height_m)] * cols for _ in range(rows)],
            "rows": rows, "cols": cols, "bbox": dict(bbox),
            "source": FLAT_SOURCE, "flat": True}


def fine_grid(bbox: dict, *, lot=None, for_water: bool = False) -> tuple:
    """``(elev, source, resolution_m)`` from the finest source that covers
    ``bbox``, or ``(None, why, None)``: ``why`` is ``"unreachable"`` when the
    City's contours could not be fetched, else ``"coarse"`` (no LiDAR to be
    had here: HRDEM needs rasterio, which the installed app leaves out).

    A city's bare ground comes at the contours' own 3 m, which is what a
    plan's cells and the 3D's ground are, or ``for_water`` as finely as the
    Slope page routes its water. ``lot`` is the yard's ``[(lat, lng)]``:
    ground dug up in it when the survey was flown is not read
    (``city_ground.dug_up``).

    Where the City's contours come back with lines of one level only, the
    ground is too flat for them to say which way it falls: a
    :func:`level_grid`, marked ``flat``, so the downspouts say "too flat"
    and Plan My Yard calls no spot wet or dry by its height (V3.86). No line
    at all is not that: the box may be outside the City's survey."""
    from src import city_ground, terrain
    res = terrain.auto_resolution_m(bbox, terrain.CONTOUR_GRID_M)
    # The box's size is checked as the Slope page checks it: at the coarse
    # model's grid, whose 5 m floor is an Open-Meteo rule, not a LiDAR one.
    if (terrain.validate_bbox(bbox, terrain.auto_resolution_m(
            bbox, terrain.COARSE_GRID_M)) or res > FINE_ENOUGH_M):
        return None, "coarse", None
    elev, _why = city_ground.elevation_grid(bbox, None if for_water else res,
                                            lot=lot)
    if elev is not None:
        return elev, elev["source"], elev["resolution_m"]
    failed = False
    if terrain.bbox_in_edmonton(bbox):
        try:
            edm = terrain.fetch_edmonton_contours(bbox, interval_m=0.5)
        except Exception:                                  # noqa: BLE001
            edm = None
        failed = edm is None
        if edm:
            contours = [{"elevation_m": f["elevation_m"],
                         "segments": [f["coords"]]} for f in edm]
            elev = terrain._grid_from_contours(contours, bbox, res)
            if elev is not None:
                return elev, terrain.CONTOUR_GRID_SOURCE, res
            levels = {f.get("elevation_m") for f in edm} - {None}
            if len(levels) == 1:
                return (level_grid(bbox, levels.pop(), res), FLAT_SOURCE,
                        res)
    lidar = terrain.auto_resolution_m(bbox, terrain.LIDAR_GRID_M)
    try:
        from src import hrdem
        elev = hrdem.fetch_hrdem_grid(bbox, lidar)
    except Exception:                                      # noqa: BLE001
        elev = None
    if elev is not None and lidar <= FINE_ENOUGH_M:
        return elev, elev.get("source") or "NRCan HRDEM LiDAR", lidar
    return None, ("unreachable" if failed else "coarse"), None
