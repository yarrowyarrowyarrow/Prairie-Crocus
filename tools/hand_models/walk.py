#!/usr/bin/env python3
"""
tools/hand_models/walk.py: two designs to walk through, with every plant made by hand.

    python tools/hand_models/walk.py [OUT]          # docs/walks/ where it is not said

A session cannot see these models on a real screen and the owner can, but
docs/OWNER_CHECKS.md had come to ask them to place some hundred and fifty
plants by hand first (V4.79, F369). This writes two designs the app opens as
they are: ``the-flowers.perma.geojson`` and ``the-trees-and-shrubs.perma.geojson``.
In each a path goes round a middle bed, and every plant made so far stands
beside it with its own kin next to it, so that one walk passes all of them.
A release that makes plants writes them again (``tests/test_hand_model_tools.py``
says so when it has not).

Each has what it needs: a climbing pea has a snowberry beside it and a woody
vine a dogwood, what floats has a pond, and a plant of two sexes that do not look
alike is planted four times, a little further apart until both are there, since
which one it is goes by where it stands (`sex`).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for p in (HERE, ROOT / "tools" / "flower_refs", ROOT):
    sys.path.insert(0, str(p))

WALKS = ROOT / "docs" / "walks"
PATH_M = 1.6                        # the path's width
EDGE_M = 0.3                        # bare ground between the path and the leaves
BETWEEN = {"flowers": 0.35, "woody": 0.8}      # and between two plants in a row
TWO_SEXES = ("Salix discolor", "Shepherdia canadensis", "Antennaria pulcherrima")       # four of each: see above
AFLOAT = ("Lemna trisulca", "Nuphar variegata", "Caltha natans", "Myriophyllum sibiricum", "Stuckenia pectinata", "Utricularia vulgaris")
POND_M = 4.6                        # how far the pond they float in reaches from the walk's west end
HOST = {"flowers": "Symphoricarpos albus", "woody": "Cornus sericea"}
FILES = {"flowers": "the-flowers.perma.geojson", "woody": "the-trees-and-shrubs.perma.geojson"}
NAMES = {"flowers": "Made by hand: the flowers", "woody": "Made by hand: trees, shrubs and vines"}


def two(row: dict) -> str:
    return " ".join(row["scientific_name"].split()[:2])


def made() -> dict:
    """{"flowers": rows, "woody": rows} of the plants made by hand, kin together."""
    from kinship import family_of
    from src.permadesign_api import query_plants
    from tests import test_hand_models as t, test_woody_parts as w
    families = json.loads((HERE / "families.json").read_text(encoding="utf-8"))
    order = {f["name"]: i for i, f in enumerate(families)}
    herbs, woody = set(t._models()), set(w._models())
    rows = sorted(query_plants(), key=lambda r: (
        order[family_of(r["scientific_name"], r.get("plant_type") or "", families)["name"]],
        r["scientific_name"]))
    return {"flowers": [r for r in rows if two(r).lower() in herbs],
            "woody": [r for r in rows if two(r).lower() in woody - herbs]}


def sex(r: dict, x: float, y: float) -> int:
    """Which of its two sexes a plant is, ``x`` and ``y`` metres from the middle of
    the yard's boundary, which is where the 3D scene counts from. The viewer's own
    rule, from the tenth of a metre it stands on: a herb's is 04-quality.js
    ``indHash``, a shrub's 22k-woodyparts.js ``woodyPlace``. The viewer itself is
    asked in ``tests/test_hand_model_tools.py``."""
    from math import floor
    mul = lambda a, b: a * b & 0xFFFFFFFF                                                       # noqa: E731
    h = mul(floor(round(x, 2) * 10 + 0.5), 73856093) ^ mul(floor(round(y, 2) * 10 + 0.5), 19349663)
    if r["plant_type"] not in ("tree", "shrub", "vine"):
        return (h ^ r["id"]) % 2
    h = mul(h ^ h >> 15, 2246822519)
    h = mul(h ^ h >> 13, 3266489917)
    return (h ^ h >> 16) >> 31


def lay_out(rows: list, which: str, by_name: dict, apart: dict | None = None) -> dict:
    """Where each stands, in metres east and north of the first path's west
    end: ``{"plants": [(row, x, y)], "length", "middle", "south", "north"}``.

    Four rows face two paths: the first row and the second look at each other
    over the south path, the third and the fourth over the north one. ``apart``:
    {name: how much wider than the others' the gap after it is, in metres}."""
    from src.vine_seating import crown_m_of
    wide = {r["scientific_name"]: max(0.35, crown_m_of(r)) for r in rows + list(by_name.values())}
    line = []
    for r in rows:
        if two(r) not in AFLOAT:
            line += [r] * (4 if two(r) in TWO_SEXES else 1)
    host = by_name[HOST[which]]

    def room(r):                    # a climber takes the width of what it climbs
        return max(wide[r["scientific_name"]], wide[host["scientific_name"]] if r["plant_type"] == "vine" else 0)
    share = sum(room(r) + BETWEEN[which] for r in line) / 4
    lanes, at = [[], [], [], []], 0.0
    for r in line:
        lane = min(3, int(at / share))
        lanes[lane].append(r)
        at += room(r) + BETWEEN[which]
    # What one lane holds, front to back: the plant, and behind a climber its host.
    deep = [EDGE_M + max((room(r) for r in lane), default=0) for lane in lanes]
    middle = deep[1] + deep[2] + 0.4
    front = [(0.0, -1), (PATH_M, 1), (PATH_M + middle, -1), (2 * PATH_M + middle, 1)]
    out, length = [], 0.0
    for lane, (edge, way) in zip(lanes, front):
        x = 0.0
        for r in lane:
            w = room(r)
            x += w / 2
            middle_of = edge + way * (EDGE_M + w / 2)
            if r["plant_type"] == "vine":
                from src.vine_seating import seat_distance_m
                off = seat_distance_m(wide[host["scientific_name"]])
                out.append((host, x, middle_of))
                out.append((r, x, middle_of - way * off))
            else:
                out.append((r, x, edge + way * (EDGE_M + wide[r["scientific_name"]] / 2)))
            x += w / 2 + BETWEEN[which] + (apart or {}).get(two(r), 0)
        length = max(length, x)
    return {"plants": out, "length": length, "middle": middle, "south": deep[0], "north": deep[3],
            "afloat": [r for r in rows if two(r) in AFLOAT]}


def design(which: str, rows: list, by_name: dict):
    """The Project for one of the two walks."""
    from src import region
    from src.permadesign_api import Project
    from src.projection import metres_per_deg
    doc = json.loads((ROOT / "data" / "regions" / region.default().key / "region.json").read_text(encoding="utf-8"))
    lat0, lng0 = (doc.get("examples") or [{"centre": doc["area"]["centre"]}])[-1]["centre"]     # the open ground
    north_m, east_m = metres_per_deg(lat0)
    apart = {}
    for _ in range(50):
        plan = lay_out(rows, which, by_name, apart)
        L, mid, top = plan["length"], plan["middle"], 2 * PATH_M + plan["middle"]
        west, east = -PATH_M - (POND_M + 1.6 if plan["afloat"] else 1.5), L + PATH_M + 1.5
        x0, y0 = (west + east) / 2, (top + plan["north"] - plan["south"]) / 2
        alike = [n for n in TWO_SEXES if len({sex(r, x - x0, y - y0) for r, x, y in plan["plants"] if two(r) == n}) == 1]
        if not alike:
            break
        apart.update({n: apart.get(n, 0) + 0.1 for n in alike})
    cx, cy = L / 2, top / 2
    ll = lambda x, y: (lat0 + (y - cy) / north_m, lng0 + (x - cx) / east_m)                     # noqa: E731
    box = lambda x0, y0, x1, y1: [ll(x0, y0), ll(x1, y0), ll(x1, y1), ll(x0, y1)]               # noqa: E731
    proj = Project.create(NAMES[which], site_config={"latitude": lat0, "longitude": lng0},
                          boundary=box(west, -plan["south"] - 1.5, east, top + plan["north"] + 1.5))
    for y0, y1 in ((-plan["south"], 0), (PATH_M, PATH_M + mid), (top, top + plan["north"])):
        proj.draw_area("bed", box(0, y0, L, y1))
    for ring in (box(-PATH_M, 0, L + PATH_M, PATH_M), box(-PATH_M, top - PATH_M, L + PATH_M, top),
                 box(-PATH_M, PATH_M, 0, top - PATH_M), box(L, PATH_M, L + PATH_M, top - PATH_M)):
        proj.draw_area("path", ring)
    if plan["afloat"]:
        # Along the west path, and long enough for all of them: each kind twice, by the edge and further out.
        from math import copysign, cos, pi, sin
        from src.vine_seating import crown_m_of
        wide = [max(0.45, crown_m_of(r)) for r in plan["afloat"]]
        half, px = (sum(wide) + 0.35 * len(wide)) / 2 + 0.9, -PATH_M - 0.6 - POND_M / 2
        round_off = lambda v: copysign(abs(v) ** 0.55, v)                                       # noqa: E731
        proj.draw_area("pond", [ll(px + POND_M / 2 * round_off(cos(i * pi / 16)), cy + half * round_off(sin(i * pi / 16))) for i in range(32)])
        y = cy + half - 0.9
        for r, w in zip(plan["afloat"], wide):
            y -= w / 2 + 0.175
            for out in (0.35 + w / 2, 1.0 + 1.5 * w):
                proj.place_plant(r["id"], *ll(px + POND_M / 2 - out, y))
            y -= w / 2 + 0.175
    for r, x, y in plan["plants"]:
        proj.place_plant(r["id"], *ll(x, y))
    return proj, plan


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) > 1 or any(a.startswith("-") for a in args):
        print(__doc__)
        return 2
    from src.permadesign_api import query_plants
    from tests._support import temp_db
    temp_db()                       # this run's catalogue, and never a person's
    out = Path(args[0]) if args else WALKS
    out.mkdir(parents=True, exist_ok=True)
    by_name = {two(r): r for r in query_plants()}
    for which, rows in made().items():
        proj, plan = design(which, rows, by_name)
        proj.save(str(out / FILES[which]))
        print(f"{FILES[which]}: {len(rows)} kinds, {len(proj.placed_plants)} plants, "
              f"{plan['length'] + 2 * PATH_M:.0f} m long")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
