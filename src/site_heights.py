"""
site_heights.py — the finest ground heights to be had for a yard, or none
(V3.83, F281).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

Where a downspout's water runs is a question of a few centimetres over a few
metres, which only the fine sources answer: the City of Edmonton's 0.5 m LiDAR
contours (read into a 3 m grid, ``terrain._grid_from_contours``) and NRCan's
HRDEM (1 to 2 m LiDAR, where it has been flown). The 30 m Copernicus model the
Slope page falls back to puts a whole lot in one or two cells, so a trace on it
would be invented: :func:`fine_grid` never reads it, and says so.

The same sources, in the same order, as ``terrain.generate_terrain`` (the
Slope page): both read the Edmonton contours through its disk cache, so a yard
whose slope has been shown is traced with no network. Network-bound: call it
off the window's thread (``src/runoff_flow.py``).
"""

from __future__ import annotations

from typing import Optional

#: A grid coarser than this cannot say where a downspout's water runs.
FINE_ENOUGH_M = 5.0
#: How far round the yard the heights are read, metres: a trace may leave it.
MARGIN_M = 20.0
_M_PER_DEG = 111320.0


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


def fine_grid(bbox: dict) -> tuple:
    """``(elev, source, resolution_m)`` from the finest source that covers
    ``bbox``, or ``(None, why, None)``: ``why`` is ``"unreachable"`` when the
    City's contours could not be fetched, else ``"coarse"`` (no LiDAR to be
    had here: HRDEM needs rasterio, which the installed app leaves out)."""
    from src import terrain
    res = terrain.auto_resolution_m(bbox, terrain.CONTOUR_GRID_M)
    # The box's size is checked as the Slope page checks it: at the coarse
    # model's grid, whose 5 m floor is an Open-Meteo rule, not a LiDAR one.
    if (terrain.validate_bbox(bbox, terrain.auto_resolution_m(
            bbox, terrain.COARSE_GRID_M)) or res > FINE_ENOUGH_M):
        return None, "coarse", None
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
    lidar = terrain.auto_resolution_m(bbox, terrain.LIDAR_GRID_M)
    try:
        from src import hrdem
        elev = hrdem.fetch_hrdem_grid(bbox, lidar)
    except Exception:                                      # noqa: BLE001
        elev = None
    if elev is not None and lidar <= FINE_ENOUGH_M:
        return elev, elev.get("source") or "NRCan HRDEM LiDAR", lidar
    return None, ("unreachable" if failed else "coarse"), None
