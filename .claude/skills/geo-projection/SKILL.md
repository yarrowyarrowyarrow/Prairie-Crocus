---
name: geo-projection
description: Use when writing any coordinate, distance, area, bearing, or polygon math — lat/lng↔metres conversions, shapely geometry, shade/wind-shadow footprints, GeoJSON handling. Covers THE RULE (store only lat/lon; metric math goes through src/projection.py), the one cosLat backend and its error bar, src/geometry.py point-in-ring and ring area, shadow_geometry as the shared shapely engine, and the lat/lng-vs-lng/lat ordering traps.
---

# Coordinates, distance/area math, and geometry

## THE RULE

**The map and the project file store only `(lat, lon)` in WGS-84. Every
distance, area, offset, or bearing computation converts to local metres
through `src/projection.py` — never with inline `111320`-style arithmetic in
new code.** The constant exists once as `projection.M_PER_DEG_LAT`, and since
V3.93 it is written nowhere else in `src/`: `tests/test_projection.py` reads
every module's tokens and fails on a literal `111320`. Some older distance and
offset helpers still do the cosLat sum themselves with that constant (each
with its own reference latitude); they were left so, because the planner
compares those distances with spacings at exact lattice ties, and a new code
path could flip one. New code uses `Projector`.

Why: an inline formula is where degree-vs-metre bugs breed, and it cannot
follow a change made behind `Projector`.

## One backend

`src/projection.py` centralises the math behind `class Projector`
(`Projector(lat0, lng0)`): the equirectangular "cosLat" approximation, 1° lat ≈
111,320 m and 1° lng ≈ 111,320·cos(lat) m, accurate to about 1% for spans under
a couple of kilometres at prairie latitudes. That error bar is part of the
module's contract. `tests/test_projection.py:TestMatchesLegacyMaths` pins the
numbers to the formulas the modules used before it.

A parallel pyproj/UTM backend behind a per-project `use_utm_projection` flag
was deleted in V2.22: no code path ever enabled it. There is no backend to
choose and no flag to wire. If large sites ever need one, it goes behind the
same `Projector` interface.

## The conversion toolkit (actual names)

| Need | Use |
|------|-----|
| lat/lng → metres east/north of an origin | `Projector(lat0, lng0).to_xy(lat, lng)` → `(x, y)` |
| metres → lat/lng | `Projector.to_latlng(x, y)` → `(lat, lng)` |
| origin at a point set's centroid | `Projector.for_positions([(lat, lng), …])` |
| distance between two lat/lng points | `Projector.distance_m(lat1, lng1, lat2, lng2)` |
| project a whole list | `Projector.project_many([(lat, lng), …])` |
| metres-per-degree at a latitude | `projection.metres_per_deg(lat)` → `(m_per_deg_lat, m_per_deg_lng)` |
| centroid-relative local frame for a cluster | `projection.to_local_xy(positions)` (the polyculture optimiser path) |
| a point on a city's survey grid (transverse Mercator) | `projection.tm_forward(lat, lng, lon0=…)` → `(easting, northing)`; `projection.tm_inverse(x, y, lon0=…)` → `(lat, lng)`. The grid's parameters come from the region pack, never from code (`src/city_lidar.py` is the caller; `tests/test_projection_tm.py` holds it) |

Notes with teeth:

- `Projector.to_xy` takes **`(lat, lng)`**. The shadow engine's
  `_MetricOrigin.to_xy` (below) takes **`(lng, lat)`** — the single most
  bite-prone inconsistency in this codebase. Check the signature every time.
- `to_xy` maps the origin to `(0, 0)`. Only **relative** distances mean
  anything: never persist raw `x, y`, and never compare them across frames
  with different origins.
- `cos(lat)` is clamped to `1e-9` near the poles in both `Projector` and
  `metres_per_deg` — copy the clamp if you ever must write a local formula.

## The shapely engine: `src/shadow_geometry.py`

This is the shared metric-polygon engine for **both** sun shade and wind
shadow. shapely is optional: every entry point checks `_HAVE_SHAPELY` and
returns `None`/`[]` so callers can fall back (`src/shade.py` reverts to its
circle model; headless CI keeps working). Match that pattern in new geometry
code — guard, degrade, never crash on a missing optional dep.

Core pieces:

- `_MetricOrigin(lat0, lng0)` — tiny cosLat frame; **`to_xy(lng, lat)`** /
  `to_lnglat(x, y)` (GeoJSON argument order, unlike `Projector`).
  `origin_for_bbox(bbox)` anchors one at a grid bbox's SW corner.
- `footprint_to_metric(coords_lnglat, origin)` — GeoJSON ring → metric shapely
  `Polygon`, with `buffer(0)` self-touching-ring repair.
- `cast_shadow(polygon, height_m, azimuth, altitude)` — exact Minkowski-sum
  sweep of the footprint down-sun by `height/tan(altitude)`; convex footprints
  take the cheap hull path, concave ones keep their notches (`_swept_region`).
  Sun below `_MIN_SUN_ALT` (5°) → `None`; length clamped to `_MAX_SHADOW_M`
  (60 m). Azimuth convention: **degrees clockwise from north**; down-sun
  decomposes as east = sin, north = cos.
- `cast_tree_shadow(center_xy, radius_m, height_m, az, alt)` — trunk streak +
  tapering canopy teardrop (a tree is not a column).
- `union_shadows`, `union_geometries` — merge casters / sun moments.
- `latlng_rings(geom, origin)` — metric (Multi)Polygon → nested
  **`[lat, lng]`** rings (exterior + holes) exactly as `L.polygon` accepts.
  This is the standard way geometry returns to the Leaflet layer.
- `rasterize_to_grid(shadow_geom, elev, origin)` — onto the elevation grid
  (`[[fraction]]`, **row 0 = north**) using `shapely.prepared.prep` for fast
  repeated point-in-polygon. Keep `prep()` when rasterizing — the naive loop
  is an order of magnitude slower.

`src/wind_shadow.py` (V1.68) reuses `_MetricOrigin` + `latlng_rings` +
shapely `unary_union` for porosity-banded shelter trapezoids
(`merged_shelter`, `casters_from_project`). Its band math is intentionally
mirrored in JS (`html/map/06-overlays.js` `_windWedges`) for the live ghost —
if you change reach/band constants in one, change the other.

## Pure-Python polygon tests: `src/geometry.py`

**The one point-in-polygon test and the one ring area** (V3.93: until then
thirteen modules had a ray-casting loop of their own and six a shoelace sum).
No deps, no projection (containment is projection-invariant):

- `in_ring(a, b, ring)` — any plane, either axis order, so long as the point
  and the ring agree: `(x, y)` metres, `(lat, lng)` or `(lng, lat)`. Open or
  closed rings, either winding.
- `point_in_ring(lat, lng, ring)` / `point_in_polygon(lat, lng, polygon)` —
  **GeoJSON rings, `[lng, lat]` pairs**, the point as `(lat, lng)`; a polygon is
  `[exterior, *holes]`.
- `signed_area(xy)` — the shoelace over planar points (positive anticlockwise;
  `abs()` it). Project first: `yard_kinds.ring_area_m2` for a `[lng, lat]`
  ring, or `projection.to_local_xy`; `project._ring_area_m2` keeps the map
  JavaScript's own reference point so the stored area matches what it shows.
- `ring_bbox(ring)`.
- `join_lines(segments)` — pieces `((name, point), (name, point))` joined into
  whole lines wherever their ends share a name, whichever way each runs; a
  ring comes back with its first point last (V4.43). Every contour the app
  makes goes through it. Name an end by the grid edge it crosses, not by its
  rounded point: two crossings can share a spot (a level through a grid
  corner) and must not be joined.

`tests/test_geometry.py` fails on a new ray-casting loop anywhere else in
`src/` (a loop that tests whether an edge straddles a line *and* flips a flag;
a scanline fill or a segment-crossing test straddles but does not flip).

## Ordering cheat sheet — memorise this table

| Surface | Order |
|---------|-------|
| GeoJSON geometry on disk (project file) | `[lng, lat]` (spec order — see `docs/PROJECT_FILE_FORMAT.md`) |
| Internal map model / scripting API / bridge signals | `(lat, lng)` — `src/project.py:project_to_map_data` does the swap |
| Leaflet `L.latLng`, `L.polygon`, marker positions | `[lat, lng]` |
| `Projector.to_xy(...)` | args `(lat, lng)` |
| `_MetricOrigin.to_xy(...)` (shadow_geometry) | args `(lng, lat)` |
| `shadow_geometry.latlng_rings` output | `[lat, lng]` rings (Leaflet-ready) |
| `geometry.point_in_ring` ring arg | `[lng, lat]` (GeoJSON), scalars `(lat, lng)` |
| `geometry.in_ring(a, b, ring)` | whatever order the ring is in; the point in the same |
| `projection.tm_forward` / `tm_inverse` | `(lat, lng)` in, `(easting, northing)` out, and back |

When a feature "lands in the ocean off Ghana" (≈ `[0, 0]`) or appears mirrored
across the diagonal, it's this table. The canonical
swap-when-writing-GeoJSON example is `outline_check.closed_ring`
(`src/outline_check.py`), which the boundary handlers in
`src/controllers/map_events.py` call: `[[lng, lat] for lat, lng in pts]`,
closed once.

## Pitfalls & gotchas (real ones)

- **Area on raw degrees is wrong twice**: a degree of longitude at Edmonton is
  ~0.59× a degree of latitude, and both are ~111 km. Project to metres first
  (`Projector`/`to_local_xy`), then `geometry.signed_area` (the JS map's
  mirror is `tests/test_map_features.py:shoelace_area_m2`).
- **Degree/metre unit mixing**: grid cell sizes cross the bridge in degrees
  (`d_lat`/`d_lng` in `map_js.draw_shade_zones`) but geometry math wants
  metres. Name variables with units (`half_m`, `d_lat_deg`) and convert at the
  edge, once.
- **Don't compare absolute projected coords across origins.** Two cosLat
  frames differ by an offset and, at different latitudes, by a scale.
- shapely `Polygon` validity: user-drawn rings self-touch. Always follow the
  engine's pattern — `if not poly.is_valid: poly = poly.buffer(0)` — before
  union/rasterize, or `unary_union` throws deep in a paint path.
- The `1e-7` lat/lng tolerance in JS marker matching (`src/map_js.py`
  `undo_place_plant`) ≈ 1 cm; rounding coordinates below 7 decimals anywhere
  in the pipeline breaks undo matching.
- `metres_per_deg(lat)` depends on the latitude: don't cache it across
  latitudes.
- Tests that must run without shapely: gate with
  `@unittest.skipUnless(sg._HAVE_SHAPELY, ...)` exactly as
  `tests/test_shadow_geometry.py` does.

## Validation

```bash
python -m unittest tests.test_projection tests.test_shadow_geometry tests.test_wind_shadow -v
python -m unittest tests.test_map_features # JS-mirror haversine/shoelace math
python -m unittest tests.test_shade        # circle-model fallback when touching shadow_geometry
```

The suite: see CLAUDE.md, *Running tests*
(`python scripts/run_tests.py --exclude tests.test_undo_redo --max-skips 25`;
read its `RESULT:` line).

All run headlessly. The shapely-gated cases skip when shapely is absent, and a
skipped test proves nothing: read the skip count.
