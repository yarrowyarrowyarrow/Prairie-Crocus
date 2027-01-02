#!/usr/bin/env python3
"""
tools/ground_walk.py: a yard with every ground there is and a street, one with
every hedge, fence and raised bed, one to go through the year in, one with
one of everything on the Yard list, and one under the trees of a town's street.

    python tools/ground_walk.py [OUT]               # docs/walks/ where it is not said

A session cannot see the ground on a real screen and the owner can (V4.81,
F393). ``docs/walks/the-ground.perma.geojson`` is a yard the app opens as it is:
a lawn with a flagstone path from the street to the house, a bed, a mulched
one and a rain garden on its left, and on its right a strip of everything else a
yard is laid with, the last an asphalt driveway with its garage (V5.37). Its street
side is told, so its street is drawn.
``tests/test_ground_look.py`` fails when a ground is missing from it.

``docs/walks/the-hedges-and-fences.perma.geojson`` (V4.82) is a second: a raised
bed of every height, a hedge of every kind in a row behind them, one round a
corner, the three fences and a wall. ``tests/test_uprights.py`` does the same.

``docs/walks/the-pond-and-the-year.perma.geojson`` (V4.83) is a third: a pond
with what grows in it, trees and shrubs that drop their leaves and one that does
not, a walk and a drive to shovel, beds, a hedge and a fence, for water, fallen
leaves and snow. ``tests/test_yard_year.py`` draws it.

``docs/walks/the-yards-things.perma.geojson`` (V5.12) is a fourth: one of
everything Placement → Yard offers, each where a yard would have it, along a
path from the street to the door, and a concrete walk round its garage (V5.40);
its deck is four steps up (V5.42).
``tests/test_yard_things.py`` fails when one is missing and
``tests/test_yard_things_drawn.py`` draws it.

``docs/walks/the-trees-of-the-street.perma.geojson`` (V5.39) is a fifth: a house
among the trees of ``data/town_trees.json``, each with the City's words for it and
nothing else, as a yard scanned before there were any. ``tests/test_town_trees.py``
fails when one is missing.
"""
from __future__ import annotations

import json
import sys
from math import cos, pi, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT = ROOT / "docs" / "walks"
FILE = "the-ground.perma.geojson"
WIDE_M, DEEP_M = 26.5, 26.0                 # the yard, from its south-west corner
#: (what it is, its options, west, south, east, north), in metres.
LAID = (
    ("building", {"building": "house", "height_m": 6.0}, 3.0, 19.2, 15.0, 25.0),
    ("path", {"surface": "flagstone"}, 8.4, 0.0, 9.6, 19.0),
    ("patio", {"surface": "pavers"}, 10.2, 15.4, 13.8, 18.6),
    ("deck", {}, 14.6, 15.4, 17.6, 18.6),
    ("path", {"surface": "gravel"}, 10.6, 1.4, 11.8, 14.4),
    ("path", {"surface": "wood_chips"}, 12.4, 1.4, 13.6, 14.4),
    ("path", {"surface": "stepping_stones"}, 14.2, 1.4, 15.2, 14.4),
    ("patio", {"surface": "concrete"}, 15.8, 8.0, 17.6, 14.4),
    ("remnant", {}, 15.8, 1.4, 17.6, 7.2),
    ("bare_ground", {}, 1.0, 0.8, 7.4, 2.2),
    ("building", {"building": "garage", "height_m": 4.0}, 19.4, 12.4, 25.6, 18.4),
    ("driveway", {"surface": "asphalt"}, 19.9, 0.0, 25.1, 12.4),
)
#: (what it is, its middle, half its width and half its depth, what stands in it
#: from the middle), in metres.
ROUND = (
    ("bed", 4.3, 13.6, 2.8, 1.5, (("Geum triflorum", -1.5, -0.7), ("Monarda fistulosa", -0.5, 0.5),
                                  ("Symphyotrichum laeve", 0.7, 0.4), ("Fragaria virginiana", -0.3, -0.6),
                                  ("Fragaria virginiana", 0.4, -0.8), ("Campanula rotundifolia", 1.1, -0.7),
                                  ("Achillea borealis", 1.7, -0.2), ("Antennaria rosea", -0.9, -0.9))),
    ("mulch", 4.3, 9.4, 2.5, 1.35, (("Dasiphora fruticosa", -1.3, 0.1), ("Gaillardia aristata", 0.2, -0.5),
                                    ("Solidago missouriensis", 1.1, 0.3), ("Geum triflorum", 0.0, 0.4))),
    ("rain_garden", 4.3, 5.2, 2.3, 1.3, (("Iris missouriensis", -0.5, 0.1), ("Carex sprengelii", 0.6, 0.0))),
)
TREE = ("Betula papyrifera", 1.6, 16.8)     # so that some of the lawn lies in shade

EDGES = "the-hedges-and-fences.perma.geojson"
EDGES_M = 20.0                              # that yard's side
#: (how high in centimetres, its west side, what grows in it from there), in metres.
RAISED = (
    (45, 3.0, (("Campanula rotundifolia", 0.6), ("Fragaria virginiana", 1.5), ("Geum triflorum", 2.3))),
    (60, 8.0, (("Monarda fistulosa", 0.8), ("Achillea borealis", 1.9))),
    (30, 13.0, (("Gaillardia aristata", 1.4),)),
    (90, 16.8, ()),
)

YEAR = "the-pond-and-the-year.perma.geojson"
YEAR_M = (21.0, 26.0)                       # wide and deep
#: As LAID, and as ROUND.
YEAR_LAID = (
    ("building", {"building": "house", "height_m": 6.0}, 3.0, 18.8, 16.0, 25.0),
    ("path", {}, 8.6, 0.0, 9.8, 18.6),
    ("driveway", {}, 16.6, 0.0, 19.6, 18.0),            # (a patio until there was such a kind, V5.37)
    ("bed", {"raised_cm": 45}, 11.0, 14.6, 14.4, 15.8),
)
YEAR_ROUND = (
    ("pond", 4.5, 6.4, 2.9, 2.1, (("Nuphar variegata", -0.9, 0.4), ("Sagittaria cuneata", 1.5, 0.9), ("Carex aquatilis", 1.9, 0.1),
                                  ("Typha latifolia", -1.9, 1.0), ("Caltha palustris", 0.6, -1.5))),
    ("bed", 13.0, 8.4, 2.6, 2.0, (("Symphyotrichum laeve", -1.3, 0.8), ("Solidago missouriensis", -0.4, 1.0), ("Monarda fistulosa", 0.7, 0.9),
                                  ("Achillea borealis", 1.5, 0.3), ("Geum triflorum", -1.2, -0.8), ("Gaillardia aristata", 0.1, -0.7),
                                  ("Helianthus nuttallii", 0.1, 0.4), ("Fragaria virginiana", 1.0, -1.0))),
    ("leaf_litter", 2.6, 11.6, 1.3, 0.9, ()),
)
#: What stands on its lawn, in metres.
YEAR_STANDS = (("Betula papyrifera", 2.6, 12.8), ("Prunus virginiana", 6.4, 15.6), ("Cornus sericea", 6.9, 11.4),
               ("Picea glauca", 13.6, 2.6), ("Iris missouriensis", 7.7, 5.3), ("Carex sprengelii", 7.6, 7.4))

THINGS = "the-yards-things.perma.geojson"
THINGS_M = (33.6, 31.0)
#: As LAID, and as ROUND.
THINGS_LAID = (
    ("lawn", {}, 0.0, 0.0, 33.6, 31.0),
    ("building", {"building": "house", "height_m": 4.9}, 7.0, 21.8, 19.4, 30.4),
    ("building", {"building": "shed", "height_m": 2.6}, 21.0, 17.2, 25.2, 20.4),
    ("building", {"building": "garage", "height_m": 3.9}, 26.8, 14.0, 33.0, 20.0),
    ("driveway", {}, 27.3, 0.0, 32.5, 14.0),
    ("path", {"surface": "flagstone"}, 12.6, 0.0, 13.8, 20.7),
    ("patio", {"surface": "pavers"}, 14.8, 18.6, 18.8, 21.6),
    ("deck", {"deck_cm": 75}, 7.6, 18.8, 11.6, 21.8),            # four steps up (V5.42)
    ("bed", {}, 14.8, 14.8, 18.0, 16.4),
)
THINGS_ROUND = (
    ("rain_garden", 17.2, 11.3, 2.2, 1.5, (("Eutrochium maculatum", -0.9, 0.5), ("Eutrochium maculatum", 0.2, 0.7), ("Carex bebbii", 0.9, 0.1),
                                           ("Juncus balticus", -0.2, -0.2), ("Anemonastrum canadense", -1.2, -0.4), ("Anemonastrum canadense", 1.1, -0.6))),
    ("pond", 9.4, 10.4, 1.8, 1.3, ()),
    ("rock_garden", 17.2, 6.4, 1.8, 1.3, (("Gaillardia aristata", -0.9, 0.4), ("Bouteloua gracilis", 0.1, 0.5), ("Campanula rotundifolia", 0.9, 0.2), ("Bouteloua gracilis", 0.6, -0.5))),
    ("mulch", 9.6, 14.4, 1.6, 1.1, (("Rosa arkansana", -0.6, 0.1), ("Symphoricarpos albus", 0.6, 0.0))),
    ("native_lawn", 22.4, 4.4, 2.6, 2.6, (("Bouteloua gracilis", -1.0, 0.6), ("Achillea borealis", 0.6, 0.9), ("Gaillardia aristata", 0.4, -0.9))),
    ("remnant", 4.2, 15.6, 2.4, 2.6, (("Symphyotrichum laeve", -0.8, 0.8), ("Solidago missouriensis", 0.7, -0.4), ("Galium boreale", -0.4, -1.0))),
    ("leaf_litter", 4.6, 6.2, 1.5, 1.0, ()),
    ("bare_ground", 9.0, 5.6, 0.9, 0.7, ()),
)
#: A concrete walk, by the line along its middle and its width: from the drive, round the garage and the shed to the house.
THINGS_WALK = (((27.35, 12.7), (26.2, 12.7), (26.2, 21.2), (20.6, 21.2)), 1.0)
#: In the bed.
THINGS_STAND = (("Monarda fistulosa", 15.3, 15.9), ("Liatris punctata", 16.0, 15.3), ("Monarda fistulosa", 16.7, 15.9), ("Gaillardia aristata", 17.4, 15.3), ("Bouteloua gracilis", 15.2, 15.1))
#: (what it is, where), in metres, and which way it lies where that is not north: the last three hang on the house.
PLACED = (("bench", 11.2, 16.9), ("fire_pit", 21.6, 13.6), ("compost_bin", 20.0, 18.6), ("rain_barrel", 19.9, 21.3), ("brush_pile", 3.4, 20.4),
          ("snag", 3.2, 23.6), ("bee_log", 6.9, 5.4), ("bee_hotel", 11.4, 7.6), ("pergola", 3.2, 28.2, 90.0), ("cabana", 22.8, 27.4, 90.0), ("door", 13.2, 21.75), ("downspout", 19.2, 21.75), ("spigot", 6.95, 24.0))

STREET = "the-trees-of-the-street.perma.geojson"
STREET_M = (97.0, 31.0)
STREET_LAID = (("building", {"building": "house", "height_m": 6.2}, 18.0, 17.0, 31.0, 27.0), ("path", {}, 23.9, 0.0, 25.1, 16.9),
               ("bed", {}, 18.4, 14.6, 23.0, 16.4))
STREET_STANDS = (("Geum triflorum", 19.2, 15.2), ("Campanula rotundifolia", 20.1, 15.7), ("Gaillardia aristata", 21.0, 15.1), ("Achillea borealis", 22.0, 15.7))
#: (the City's words for it, its leaves, where, how tall, how far its crown reaches from its trunk), in metres.
TREES = (("Green Ash", "deciduous", 6.0, 4.5, 12.5, 4.3), ("Crabapple", "deciduous", 14.6, 5.4, 4.6, 2.2), ("Siberian Crabapple", "deciduous", 31.5, 5.6, 6.2, 2.2),
         ("Littleleaf Linden", "deciduous", 40.0, 4.6, 9.5, 3.4), ("Colorado Spruce", "evergreen", 5.0, 16.0, 13.0, 3.1), ("Siberian Larch", "deciduous", 11.6, 24.6, 16.0, 3.2),
         ("Scots Pine", "evergreen", 42.0, 19.0, 13.5, 3.8), ("Swedish Columnar Aspen", "deciduous", 33.6, 12.4, 9.5, 0.9),
         ("Swedish Columnar Aspen", "deciduous", 33.6, 15.0, 10.0, 0.95), ("Swedish Columnar Aspen", "deciduous", 33.6, 17.6, 9.0, 0.9),
         # The flowering ones (V5.46, F588), on the lawn beside the house's, so that the street sees them all at once.
         ("Japanese Tree Lilac", "deciduous", 49.8, 4.6, 5.6, 2.2), ("Chokecherry", "deciduous", 54.0, 11.4, 6.2, 2.5), ("Amur Maple", "deciduous", 58.4, 4.6, 5.0, 2.6),
         ("European Mountain Ash", "deciduous", 63.2, 11.8, 7.8, 2.9), ("Mayday", "deciduous", 68.2, 4.8, 7.6, 3.0),
         ("Amur Cherry", "deciduous", 75.6, 5.0, 7.5, 3.0), ("Ohio Buckeye", "deciduous", 82.2, 5.0, 6.8, 2.8), ("Laurel Leaf Willow", "deciduous", 90.6, 7.4, 10.5, 4.6))


def _yard(name: str, wide: float, deep: float):
    """An empty yard with its street to the south, on the open ground walk.py's
    are on: ``(project, a place in metres as latitude and longitude, a box of
    them, every plant's id by its binomial)``."""
    from src import region
    from src.permadesign_api import Project, query_plants
    from src.projection import metres_per_deg
    doc = json.loads((ROOT / "data" / "regions" / region.default().key / "region.json").read_text(encoding="utf-8"))
    lat0, lng0 = (doc.get("examples") or [{"centre": doc["area"]["centre"]}])[-1]["centre"]
    north_m, east_m = metres_per_deg(lat0)
    ll = lambda x, y: (lat0 + y / north_m, lng0 + x / east_m)                                   # noqa: E731
    box = lambda x0, y0, x1, y1: [ll(x0, y0), ll(x1, y0), ll(x1, y1), ll(x0, y1)]               # noqa: E731
    ids = {" ".join(r["scientific_name"].split()[:2]): r["id"] for r in query_plants()}
    return Project.create(name, boundary=box(0, 0, wide, deep),
                          site_config={"latitude": lat0, "longitude": lng0, "street_side": "south"}), ll, box, ids


def _lay(proj, ll, box, ids, laid, rounds, stands) -> None:
    for kind, options, *sides in laid:
        proj.draw_area(kind, box(*sides), **options)
    for kind, x, y, a, b, plants in rounds:
        proj.draw_area(kind, [ll(x + a * cos(t) * (1 + 0.1 * sin(3 * t + 1)), y + b * sin(t) * (1 + 0.1 * sin(2 * t)))
                              for t in (2 * pi * i / 28 for i in range(28))])
        for name, dx, dy in plants:
            proj.place_plant(ids[name], *ll(x + dx, y + dy))
    for name, x, y in stands:
        proj.place_plant(ids[name], *ll(x, y))


def _liner(yard: dict, ll):
    def line(kind: str, points, **more) -> None:            # as a line finished on the map is kept
        yard["features"].append({"type": "Feature", "geometry": {"type": "LineString", "coordinates": [ll(*p)[::-1] for p in points]},
                                 "properties": {"element_type": "hedgerow", "hedge_id": f"{kind}_{len(yard['features'])}", "species": "", "style": kind,
                                                "color": "#4caf50", "width_m": 1.0, "spacing_m": 1.0, "kind": kind, **more}})
    return line


def design():
    """The yard as a :class:`src.permadesign_api.Project`."""
    proj, *at = _yard("The ground: every kind, and a street", WIDE_M, DEEP_M)
    _lay(proj, *at, LAID, ROUND, (TREE,))
    return proj


def year() -> dict:
    """The yard with the pond, as a saved design's document."""
    from src.yard_kinds import HEDGE_SIZE_M
    proj, ll, box, ids = _yard("A pond, and a yard through the year", *YEAR_M)
    _lay(proj, ll, box, ids, YEAR_LAID, YEAR_ROUND, YEAR_STANDS)
    for name, x in (("Fragaria virginiana", 11.7), ("Campanula rotundifolia", 12.5), ("Geum triflorum", 13.4)):       # in the raised bed
        proj.place_plant(ids[name], *ll(x, 15.2))
    yard = proj.as_dict()
    line, (h, w) = _liner(yard, ll), HEDGE_SIZE_M["cotoneaster"]
    line("hedge", [(20.3, 1.0), (20.3, 13.0)], hedge_kind="cotoneaster", height_m=h, width_m=w)
    line("fence", [(0.4, 9.0), (0.4, 18.6)], fence_kind="board")
    return yard


def edges() -> dict:
    """The yard of hedges and fences, as a saved design's document."""
    from src.yard_kinds import FENCE_KINDS, HEDGE_KINDS, HEDGE_SIZE_M
    proj, ll, box, ids = _yard("Hedges, fences, a wall and raised beds", EDGES_M, EDGES_M)
    for cm, x, plants in RAISED:
        proj.draw_area("bed", box(x, 4, x + (3.0 if plants else 1.6), 5.2), raised_cm=cm)
        for name, dx in plants:
            proj.place_plant(ids[name], *ll(x + dx, 4.65))
    yard = proj.as_dict()
    line = _liner(yard, ll)
    for i, (kind, _words) in enumerate(HEDGE_KINDS):
        h, w = HEDGE_SIZE_M[kind]
        line("hedge", [(1 + 3.8 * i, 9), (4.4 + 3.8 * i, 9)], hedge_kind=kind, height_m=h, width_m=w)
    h, w = HEDGE_SIZE_M["cotoneaster"]
    line("hedge", [(1.5, 13), (1.5, 18), (6, 18)], hedge_kind="cotoneaster", height_m=h, width_m=w)
    for i, (kind, _words) in enumerate(FENCE_KINDS):
        line("fence", [(8 + 3.8 * i, 14), (11.4 + 3.8 * i, 14)], fence_kind=kind)
    line("wall", [(8, 17), (14, 17)])
    return yard


def things() -> dict:
    """The yard with one of everything on the Yard list, as a saved design's document."""
    from src import fruit_trees, wall_objects
    from src.path_line import strip_m
    from src.yard_kinds import BY_KEY, HEDGE_SIZE_M
    proj, ll, box, ids = _yard("One of everything on the Yard list", *THINGS_M)
    _lay(proj, ll, box, ids, THINGS_LAID, THINGS_ROUND, THINGS_STAND)
    proj.draw_area("path", [ll(*p) for p in strip_m(*THINGS_WALK)], surface="concrete")
    for kind, x, y, *lies in PLACED:
        proj.place_structure(BY_KEY[kind].struct_ids[0], *ll(x, y))
        if lies:
            proj._gen.project["features"][-1]["properties"]["bearing_deg"] = lies[0]
    yard = proj.as_dict()
    for f in yard["features"]:                              # the last three on their wall, as the map puts them
        if wall_objects.is_wall_object(f["properties"].get("struct_def")):
            lng, lat = f["geometry"]["coordinates"]
            f["geometry"]["coordinates"] = list(wall_objects.place(yard, f["properties"], lat, lng))[::-1]
    line, (h, w) = _liner(yard, ll), HEDGE_SIZE_M["cotoneaster"]
    line("hedge", [(0.7, 9.0), (0.7, 20.0)], hedge_kind="cotoneaster", height_m=h, width_m=w)
    line("fence", [(25.6, 8.0), (25.6, 16.8)], fence_kind="rail")
    line("wall", [(1.0, 1.4), (6.6, 1.4)])
    line("swale", [(25.0, 9.6), (22.4, 9.9), (19.6, 11.0)], width_m=1.8)
    lat, lng = ll(9.4, 2.3)
    yard["features"].append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [lng, lat]}, "properties": fruit_trees.props_for("apple", 4.5, 4.5)})
    yard["features"].append(_there(ll, "Tree", "deciduous", 4.4, 7.4, 8.0, 3.0))
    return yard


def _there(ll, label: str, leaves: str, x: float, y: float, tall: float, reach: float) -> dict:
    """A tree that is there already, as the map keeps one."""
    lat, lng = ll(x, y)
    return {"type": "Feature", "geometry": {"type": "Point", "coordinates": [lng, lat]}, "properties": {
                "element_type": "existing_tree", "struct_id": "existing_tree", "label": label, "height_m": tall, "canopy_radius_m": reach,
                "tree_foliage": leaves}}


def street() -> dict:
    """The yard under the town's own trees, as a saved design's document."""
    proj, *at = _yard("The trees of an Edmonton street", *STREET_M)
    _lay(proj, *at, STREET_LAID, (), STREET_STANDS)
    yard = proj.as_dict()
    yard["features"] += [_there(at[0], *tree) for tree in TREES]
    return yard


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) > 1 or any(a.startswith("-") for a in args):
        print(__doc__)
        return 2
    from tests._support import temp_db
    temp_db()                       # this run's catalogue, and never a person's
    out = Path(args[0]) if args else OUT
    out.mkdir(parents=True, exist_ok=True)
    design().save(str(out / FILE))
    print(f"{out / FILE}: {len(LAID) + len(ROUND)} areas and a street")
    from src.project import save_project
    save_project(edges(), str(out / EDGES))
    print(f"{out / EDGES}: {len(RAISED)} raised beds and every kind of line")
    save_project(year(), str(out / YEAR))
    print(f"{out / YEAR}: a pond, and a yard through the year")
    save_project(things(), str(out / THINGS))
    print(f"{out / THINGS}: one of everything on the Yard list")
    save_project(street(), str(out / STREET))
    print(f"{out / STREET}: {len(TREES)} trees a town plants")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
