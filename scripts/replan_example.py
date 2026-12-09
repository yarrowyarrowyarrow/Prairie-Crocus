#!/usr/bin/env python3
"""
scripts/replan_example.py — plan the worked example again on its own lot
(V3.80; docs/plans/V3.80-more-kinds-fewer-plants.md).

The example is the owner's lot (V3.54), planned by Plan My Yard as the simple
app runs it: native here and pollinators, *Over two or three summers* (the
owner's answer, V3.80), the front on its two beds with the street to the
east, then the back on its two with the front's plants already there. V3.54
did this by hand; this does it the same way every time, so a change to Plan
My Yard can be carried into the example:

    python scripts/replan_example.py /tmp/example.perma.geojson
    python scripts/make_example.py /tmp/example.perma.geojson \
        --name "Example — A city lot, front and back"            # report
    ... --write                                                   # write it

It keeps everything the pack's example draws but its plants, and puts the
brush pile and the bee hotel where a person would in the back yard (V3.54's
back-yard plan had seated them in the front beds). A throwaway database, so
no design or catalogue of yours is touched.

Run again on the pack it wrote, it can differ by a plant or two in a kind
(measured: three kinds, one or two plants each): ``make_example.py`` rounds
every position to the centimetre, and the plan's grid follows the lot.
"""
import argparse
import copy
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--cover", type=float, default=0.40)
args = ap.parse_args()

import src.db.plants as P  # noqa: E402
tmp = tempfile.mkdtemp(prefix="replan_")
P._DATA_DIR, P._DB_PATH = tmp, os.path.join(tmp, "x.db")
P.init_db()

from src import region  # noqa: E402
from src.llm_design import generate_design_offline  # noqa: E402
from src.onboarding import build_example_project  # noqa: E402

FRONT_BEDS = ("Front bed", "Bed by the walk")
BACK_BEDS = ("Sunny bed by the garage", "Bed by the south fence")
#: The two habitat features, where a person would put them in the back yard:
#: the bee hotel on the garage's sunny south wall, at the back of its bed; the
#: brush pile in the shade of the two trees by the lane.
MOVED = {"bee_hotel": [12.0, 30.25], "brush_pile": [3.0, 27.2]}

ex = copy.deepcopy(region.default().example)
ex["planting"] = []
for f in ex["features"]:
    sid = (f.get("props") or {}).get("struct_id")
    if f["kind"] == "structure" and sid in MOVED:
        f["at"] = MOVED[sid]
proj, missing = build_example_project(example=ex)
assert not missing, missing
feats = proj["features"]
site = dict(proj["properties"]["site_config"])
boundary = next(f for f in feats
                if (f.get("properties") or {}).get("element_type")
                == "property_boundary")
ring = [[c[1], c[0]] for c in boundary["geometry"]["coordinates"][0][:-1]]
others = [f for f in feats if f is not boundary]


def label(f):
    return (f.get("properties") or {}).get("label", "")


out = []
for setting, skip in (("front", BACK_BEDS), ("back", FRONT_BEDS)):
    mine = [f for f in others if label(f) not in skip]
    made = generate_design_offline(
        site_config=dict(site, yard_setting=setting), boundary=ring,
        goals=["local_native", "pollinator"], density="balanced",
        cover=args.cover, existing_features=mine + out, setting=setting,
        street_side="east" if setting == "front" else "").as_dict()
    out += [f for f in made["features"]
            if (f.get("properties") or {}).get("plant_id")]
    for w in made["properties"].get("generation_warnings", []):
        print(f"  [{setting}] {w}")

proj["features"] = feats + out
names = {f["properties"].get("common_name") for f in out}
pack = region.default()
proj["properties"]["notes"] = (
    "This is a worked example, not a recommendation for your yard.\n\n"
    f"It holds {len(out)} plants of {len(names)} kinds, every one native "
    f"around {pack.short}, planted to cover about two fifths of the beds "
    "once grown (Plan My Yard's Over two or three summers): they grow to "
    "fill the rest, and the mulch keeps the weeds down until they do. "
    "Design → Overview says what it feeds, when it flowers and how full it "
    "is.")
with open(args.out, "w", encoding="utf-8") as fh:
    json.dump(proj, fh, indent=1)
print(f"{len(out)} plants of {len(names)} kinds -> {args.out}")
