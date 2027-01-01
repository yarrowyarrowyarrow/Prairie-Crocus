"""Made-up houses (no real home), for the tests of a house's parts and doors.

Metres about one place, east and north: the street runs along the south unless
a test lays another. :func:`building` keeps low parts as a scan does
(``src/low_roofs.py``), and :func:`scene` is the app's own.
"""

import math

from src import yard_kinds
from src.geometry import signed_area

LAT, LNG = 53.5, -113.5
_EAST = 111320.0 * math.cos(math.radians(LAT))
LOT = ((-9, -18), (9, -18), (9, 18), (-9, 18))


def ll(x, y):
    return [LNG + x / _EAST, LAT + y / 111320.0]


def metres(lng, lat):
    return (lng - LNG) * _EAST, (lat - LAT) * 111320.0


def ring(points):
    got = [ll(x, y) for x, y in points]
    return got + got[:1]


def turned(points, deg):
    """The points turned against the clock about the middle of it all."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(x * c - y * s, x * s + y * c) for x, y in points]


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def part(points, height_m, eave_m, *falls):
    """A low part as the building keeps it: ``falls`` are the sides its roof
    falls to, side ``i`` from corner ``i`` to the next."""
    return {"ring": [ll(x, y) for x, y in points], "height_m": height_m,
            "eave_m": eave_m, "falls": list(falls)}


def building(points, height_m, *parts, **props):
    xs, ys = zip(*points)
    lng, lat = ll(sum(xs) / len(xs), sum(ys) / len(ys))
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring(points)]},
            "properties": dict({
                "element_type": "canopy_footprint", "kind": "building",
                "shape_type": "Building (OSM)", "source": "osm",
                "cast_shade": True, "height_m": height_m,
                "height_measured": True, "lat": lat, "lng": lng,
                "roof_parts": list(parts)}, **props)}


def road(x0, y0, x1, y1, kind="residential"):
    return {"type": "Feature", "properties": {
        "element_type": "osm_road", "name": "", "highway": kind},
        "geometry": {"type": "LineString",
                     "coordinates": [ll(x0, y0), ll(x1, y1)]}}


def area(kind, points, **props):
    """Something drawn, as the Yard palette puts it down (``yard_kinds``)."""
    return {"type": "Feature",
            "properties": yard_kinds.drawn_props(kind, **props),
            "geometry": {"type": "Polygon", "coordinates": [ring(points)]}}


def door(x, y, facing, wide=1.2):
    """A door a person put on a wall that runs through ``(x, y)``."""
    out = math.radians(facing)
    return {"type": "Feature", "geometry": {"type": "Point", "coordinates": ll(
        x + math.sin(out) * wide / 2, y + math.cos(out) * wide / 2)},
        "properties": {"element_type": "structure", "struct_id": "door",
                       "facing_deg": facing, "on_wall": True, "struct_def": {
                           "id": "door", "name": "Door", "size_m": 0.9,
                           "width_m": wide, "on_wall": True,
                           "shape": "rectangle"}}}


def yard(*features, lot=LOT, street="south", turn=0.0):
    """A design. ``turn`` turns the lot alone: turn the rest yourself."""
    outline = {"type": "Feature", "properties": {
        "element_type": "property_boundary", "name": "Yard"},
        "geometry": {"type": "Polygon",
                     "coordinates": [ring(turned(lot, turn))]}}
    return {"type": "FeatureCollection", "features": [outline, *features],
            "properties": {"name": "Made up", "site_config": {
                "street_side": street} if street else {}}}


STREET = road(-90, -27, 90, -27)

# A house of two storeys with a garage one storey high before it, to the west,
# and a porch beside that under a roof of its own: what most of a new block is.
FRONT = [(-6, -10), (0.2, -10), (0.2, -6), (6, -6), (6, 10), (-6, 10)]
GARAGE = box(-6, -10, 0.2, -4)
PORCH = box(0.2, -6, 6, -4)


def front_garage(x=0.0, **props):
    """That house, ``x`` metres east: its garage's roof falls east and west, its
    porch's to the street."""
    at = lambda pts: [(px + x, py) for px, py in pts]      # noqa: E731
    return building(at(FRONT), 7.9, part(at(GARAGE), 4.5, 2.8, 1, 3),
                    part(at(PORCH), 3.5, 2.7, 0), **props)


def bungalow(x=0.0, y=-6.0, wide=11.0, deep=12.0, height_m=4.6, **props):
    return building(box(x - wide / 2, y, x + wide / 2, y + deep), height_m,
                    **props)


def garage(x, y, wide=6.4, deep=6.8, height_m=3.9, **props):
    """One by itself, about ``(x, y)``."""
    return building(box(x - wide / 2, y - deep / 2, x + wide / 2, y + deep / 2),
                    height_m, **props)


def scene(project, **more):
    from src.scene_contract import build_scene
    return build_scene(project, wind=False, get_plant=lambda _i: None, **more)


def size(points) -> float:
    return abs(signed_area([tuple(p[:2]) for p in points]))


def doors(project) -> list:
    """Every door by rule: ``(kind, x, y, the way it looks, part, own)``, the
    way in degrees clockwise from north, in the order the scene has them."""
    out = []
    for bld in scene(project)["buildings"]:
        for d in bld.get("doors", ()):
            x, y, nx, ny = d["at"]
            out.append((d["kind"], x, y, round(math.degrees(
                math.atan2(nx, ny))) % 360, bld.get("part"), bld.get("own")))
    return out
