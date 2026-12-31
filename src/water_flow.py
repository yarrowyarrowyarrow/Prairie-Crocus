"""
water_flow.py — map-side glue for the water flow & accumulation overlay (V2.13).

Free functions taking ``main`` (the MainWindow), in the wind_flow /
building_flow mould: the terrain controller is at its line ceiling
(tests/test_architecture_guard.py), so the water-overlay rendering +
project persistence live here. The actual hydrology (D8 routing,
accumulation, raster/arrows) is in the Qt-free src/hydrology.py; the
compute runs inside terrain.generate_terrain on the terrain worker thread.
"""

from __future__ import annotations

import base64


def draw(main, result: dict) -> bool:
    """The water's picture on the map, from a terrain worker's result."""
    png, bbox = result.get("water_png_bytes"), result.get("water_bbox")
    if not png or not bbox:
        return False
    main.map_widget.draw_water_overlay({
        "image":   "data:image/png;base64,"
                   + base64.b64encode(png).decode("ascii"),
        "bbox":    bbox,
        # The coarse picture's wash at 0.65; the city ground's dots say how
        # opaque they want to be (V4.38, F342).
        "opacity": float(result.get("water_opacity") or 0.65),
        "arrows":  result.get("water_arrows") or [],
        "stands":  bool((result.get("stats") or {}).get("n_ponding")),
    })
    return True


def render_water_overlay(main, result: dict) -> bool:
    """Draw the water overlay from a terrain-worker result and persist its
    marker feature (PNG regenerated on demand, like the slope overlay).
    Returns True when an overlay was drawn."""
    if not draw(main, result):
        return False
    water_bbox = result["water_bbox"]
    ring = [
        [water_bbox["west"], water_bbox["south"]],
        [water_bbox["east"], water_bbox["south"]],
        [water_bbox["east"], water_bbox["north"]],
        [water_bbox["west"], water_bbox["north"]],
        [water_bbox["west"], water_bbox["south"]],
    ]
    main._project["features"].append({
        "type": "Feature",
        "geometry": {"type": "Polygon", "coordinates": [ring]},
        "properties": {
            "element_type": "water_overlay",
            "bbox":         water_bbox,
            "resolution_m": result.get("resolution_m"),
            "source":       result.get("source", ""),
        },
    })
    return True


def water_words(result: dict) -> list[str]:
    """What the water picture shows, for the line under the yard's own words:
    what its dots are, how much ground rain would stand on, and the coarse
    model's caveat (P9)."""
    stats = result.get("stats") or {}
    cell = float(result.get("resolution_m") or 0.0)
    n = stats.get("n_ponding", 0)
    if stats.get("water_dem_coarse"):
        return ["⚠ The water is read off heights 30 m apart: the broad way "
                "the land drains, not a yard's."]
    m2 = stats.get("standing_m2", n * cell * cell)
    # The picture goes on past the outline (a neighbour's wall in cyan beside
    # it); the figure does not, where the area is the yard's (V5.13).
    yours = (" of your yard" if "standing_m2" in stats
             and (stats.get("yard") or {}).get("yard") else "")
    return ["Blue dots show where rain gathers as it runs downhill, bigger "
            "where there is more of it.",
            f"It would stand on about {max(1, round(m2))} m²{yours}, in cyan."
            if n else "It would stand nowhere " + ("in your yard." if yours
                                                  else "here.")]
