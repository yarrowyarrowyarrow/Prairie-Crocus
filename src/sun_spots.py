"""
src/sun_spots.py: a yard's sun and shade spot by spot (F443, V5.13).

*Classify planting zones* on the Sun & Shade page, which answers the first
question anybody has of a bed: how much sun is there? What it was, found by
using it on four Edmonton lots:

* It was worked out on the heights' own grid, whose step is 10 m. A lot 7.6 m
  wide and 40 m long was ten spots, most of them under its house.
* Where no heights were held it was refused ("no terrain grid for this site
  yet"), which is every yard without the internet. But a yard's shade is its
  buildings' and its trees'. The ground's own shape adds to it beside a hill or
  a ravine, and nowhere else.

So a spot is :data:`SPOT_M` across whatever the heights are. They are laid onto
the spots where they are held, and the ground is level where they are not. What
is under a building, or outside the outline, is no spot.

What a spot is called is ``src/db/shade_zones.py``'s: this only says where the
spots are and how much of the time each is shaded.

Qt-free. Network-bound where the heights are not kept yet
(``zoning.site_elevation_grid``), so the window asks off its own thread.
"""

from __future__ import annotations

from typing import Optional

#: How wide a spot is, metres: about a bed's depth.
SPOT_M = 1.5
#: And how many a yard is cut into at most: a larger one has larger spots.
MOST_SPOTS = 2500


def ground(boundary, site_config, elev: Optional[dict] = None
           ) -> Optional[dict]:
    """The spots' own grid, which fills the outline's box (or the one round
    the pin) from edge to edge, with ``elev``'s heights laid onto it, or level
    where there are none. ``None`` when there is neither outline, pin nor
    height."""
    from src import hydrology, terrain_shade, zoning
    from src.terrain import bbox_size_m
    box = (zoning._boundary_bbox(boundary) or zoning._pin_bbox(site_config)
           or (elev or {}).get("bbox"))
    if box is None:
        return None
    wide, deep = bbox_size_m(box)
    step = max(SPOT_M, (wide * deep / MOST_SPOTS) ** 0.5)
    cols, rows = max(1, round(wide / step)), max(1, round(deep / step))
    # A grid's box is that of its cells' middles.
    half_lat = (box["north"] - box["south"]) / rows / 2
    half_lng = (box["east"] - box["west"]) / cols / 2
    grid = {"rows": rows, "cols": cols, "flat": True,
            "grid": [[0.0] * cols for _ in range(rows)],
            "bbox": {"north": box["north"] - half_lat,
                     "south": box["south"] + half_lat,
                     "east": box["east"] - half_lng,
                     "west": box["west"] + half_lng}}
    if elev and terrain_shade.has_relief(elev):
        fine = hydrology.routing_grid(elev, step)
        grid["flat"] = False
        for r in range(rows):
            for c in range(cols):
                at = hydrology.cell_at(fine, *zoning.cell_latlng(grid, r, c))
                if at:
                    grid["grid"][r][c] = fine["grid"][at[0]][at[1]]
    return grid


def under_a_roof(features) -> list:
    """The outlines of the buildings, drawn or scanned, as rings of
    ``[lng, lat]``."""
    from src import yard_kinds
    out = []
    for f in features or []:
        kind = yard_kinds.kind_of(f)
        if (yard_kinds.is_building_footprint(f.get("properties") or {})
                or (kind is not None and kind.key == "building")):
            out += yard_kinds.footprint_rings(f)
    return out


def tags(project: dict, boundary, site_config, plants_year=None
         ) -> Optional[list]:
    """Each spot of the yard, as the rows ``shade_zones.store_zone_tags``
    keeps: ``{zone_id, shade_tag, shade_frac, centroid_lat, centroid_lng}``.
    ``None`` when nothing says where the yard is."""
    from src import shade, zoning
    from src.db.shade_zones import tag_for_fraction
    from src.geometry import point_in_ring
    grid = ground(boundary, site_config,
                  zoning.site_elevation_grid(boundary, site_config))
    if grid is None:
        return None
    share = shade.shade_grid_for_design(project, grid, plants_year=plants_year)
    roofs = under_a_roof((project or {}).get("features"))
    outline = ([[float(p[1]), float(p[0])] for p in boundary]
               if boundary and len(boundary) >= 3 else None)
    out = []
    for r, row in enumerate(share):
        for c, frac in enumerate(row):
            lat, lng = zoning.cell_latlng(grid, r, c)
            if outline and not point_in_ring(lat, lng, outline):
                continue
            if any(point_in_ring(lat, lng, ring) for ring in roofs):
                continue
            out.append({"zone_id": f"r{r}c{c}",
                        "shade_tag": tag_for_fraction(frac),
                        "shade_frac": frac,
                        "centroid_lat": lat, "centroid_lng": lng})
    return out
