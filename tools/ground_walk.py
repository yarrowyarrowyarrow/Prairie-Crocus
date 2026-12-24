#!/usr/bin/env python3
"""
tools/ground_walk.py: a yard with every ground there is and a street, one with
every hedge, fence and raised bed, and one to go through the year in.

    python tools/ground_walk.py [OUT]               # docs/walks/ where it is not said

A session cannot see the ground on a real screen and the owner can (V4.81,
F393). ``docs/walks/the-ground.perma.geojson`` is a yard the app opens as it is:
a lawn with a flagstone path from the street to the house, a bed, a mulched
one and a rain garden on its left, and on its right a strip of everything else a
yard is laid with. Its street side is told, so its street is drawn.
``tests/test_ground_look.py`` fails when a ground is missing from it.

``docs/walks/the-hedges-and-fences.perma.geojson`` (V4.82) is a second: a raised
bed of every height, a hedge of every kind in a row behind them, one round a
corner, the three fences and a wall. ``tests/test_uprights.py`` does the same.

``docs/walks/the-pond-and-the-year.perma.geojson`` (V4.83) is a third: a pond
with what grows in it, trees and shrubs that drop their leaves and one that does
not, a walk and a drive to shovel, beds, a hedge and a fence, for water, fallen
leaves and snow. ``tests/test_yard_year.py`` draws it.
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
WIDE_M, DEEP_M = 18.5, 26.0                 # the yard, from its south-west corner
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
    ("patio", {"surface": "concrete"}, 16.6, 0.0, 19.6, 18.0),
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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
