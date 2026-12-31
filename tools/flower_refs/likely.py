#!/usr/bin/env python3
"""
tools/flower_refs/likely.py — which of the region's natives are most likely to
be planted there, so the reference page can start with them (F390, V4.46;
docs/plans/V4.46-the-plants-people-plant.md).

    python tools/flower_refs/likely.py             # print the three groups
    python tools/flower_refs/likely.py --measure   # plan the lots again (~5 min) → likely.json

The owner, 21 December 2026: "This is a cumbersome job and I want to focus on
the species most likely to be planted in Edmonton". Nothing records what people
plant, so three signals stand in for it, each from its own source:

* **shops**: the catalogue's ``availability_class`` is ``big_box`` or
  ``garden_centre``. An estimate, as each row's ``sourcing_notes`` says.
* **listed**: a local native nursery or plant sale lists it
  (``local_stock.tier`` is ``available``; the transcribed lists in
  ``tools/stock_review/lists/``).
* **planned**: Plan My Yard places it in at least :data:`PLANNED_SHARE` of the
  plans it makes on a spread of lots (:func:`measure`). The share is kept in
  ``likely.json`` beside this file, because the plans take minutes.

Two or three signals is **most likely planted**, one is **sometimes planted**,
none is **rarely planted**. This orders and filters a page of the owner's work;
nothing in the app reads it.
"""

from __future__ import annotations

import itertools
import json
import math
import os
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

HERE = Path(__file__).resolve().parent
SHARES = HERE / "likely.json"

#: The catalogue's availability classes that mean a shop carries it.
SHOPS = ("big_box", "garden_centre")
#: The least share of plans that counts as Plan My Yard planting it.
PLANNED_SHARE = 0.10
#: The groups, most likely first: (signals at least, key, the page's words).
TIERS = ((2, "most", "Most likely planted"), (1, "some", "Sometimes planted"),
         (0, "rare", "Rarely planted"))

#: The lots planned: where they stand from the pack's centre (km east, km
#: north), their size (m), the goals asked, front and back, two variants.
#: Half the grid is planned (alternate cells), 160 plans.
OFFSETS_KM = ((-3.2, -2.5), (0.5, -10.7), (5.0, 8.2), (-8.6, -0.7))
LOTS_M = ((15, 10), (12, 8), (20, 15), (30, 12), (9, 6))
GOALSETS = (("native_only", "pollinator", "well_behaved", "low_cost"),
            ("native_only", "pollinator", "well_behaved", "low_cost", "flowers_all_season"),
            ("local_native", "food_producing", "well_behaved"),
            ("local_native", "pet_friendly", "kid_friendly", "year_round_interest"))


def signals(row: dict, share: float) -> dict:
    """The three signals for one catalogue row, and its group."""
    from src import local_stock                               # noqa: PLC0415
    got = {"shops": row.get("availability_class") in SHOPS,
           "listed": local_stock.tier(row["scientific_name"]) == "available",
           "planned": share >= PLANNED_SHARE}
    n = sum(got.values())
    tier = next(key for least, key, _ in TIERS if n >= least)
    return {**got, "share": round(share, 2), "tier": tier}


def why(sig: dict) -> list:
    """The signals as the page says them."""
    out = []
    if sig["shops"]:
        out.append("Garden centres carry it (the catalogue's estimate)")
    if sig["listed"]:
        out.append("On a local native nursery's list")
    if sig["share"]:
        out.append(f"In {round(100 * sig['share'])}% of Plan My Yard's test plans")
    return out


def planted(row: dict, shares: dict) -> dict:
    """What the page's record carries: ``{tier, rank_share, why}``."""
    sig = signals(row, shares.get(row["scientific_name"], 0.0))
    return {"tier": sig["tier"], "share": sig["share"], "why": why(sig)}


def load_shares() -> dict:
    return json.loads(SHARES.read_text(encoding="utf-8"))["share"]


def measure() -> dict:
    """Plan the grid on a throwaway database and count, for each native, the
    share of plans that place it."""
    import src.db.plants as P                                 # noqa: PLC0415
    tmp = tempfile.mkdtemp(prefix="likely_")
    P._DATA_DIR = tmp
    P._DB_PATH = os.path.join(tmp, "likely.db")
    P.init_db()
    from src import native_here, region                       # noqa: PLC0415
    from src.llm_design import generate_design_offline         # noqa: PLC0415
    lat_c, lng_c = region.default().place()["centre"]
    master = json.loads((ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))
    sci_of = {r["common_name"]: r["scientific_name"] for r in master}
    native = native_here.native_names()
    counts: dict = {}
    plans, t0 = 0, time.time()
    for (i, (de, dn)), (j, (w, d)), (k, goals), setting, variant in itertools.product(
            enumerate(OFFSETS_KM), enumerate(LOTS_M), enumerate(GOALSETS),
            ("front", "back"), (0, 1)):
        if (i + j + k + variant) % 2:
            continue
        ky = 111320.0
        kx = ky * math.cos(math.radians(lat_c))
        lat0, lng0 = lat_c + dn * 1000 / ky, lng_c + de * 1000 / kx
        boundary = [[lat0 + n / ky, lng0 + e / kx] for e, n in ((0, 0), (w, 0), (w, d), (0, d))]
        site = {"latitude": lat0 + d / 2 / ky, "longitude": lng0 + w / 2 / kx}
        project = generate_design_offline(site_config=site, boundary=boundary, goals=list(goals),
                                          density="balanced", setting=setting,
                                          variant=variant).as_dict()
        plans += 1
        seen = {sci_of.get(f["properties"].get("common_name"))
                for f in project["features"] if f.get("properties", {}).get("plant_id")}
        for sci in seen - {None}:
            counts[sci] = counts.get(sci, 0) + 1
    share = {s: round(counts.get(s, 0) / plans, 3) for s in sorted(native)}
    print(f"{plans} plans in {time.time() - t0:.0f} s")
    return {"comment": "The share of Plan My Yard's test plans that place each native "
                       "(tools/flower_refs/likely.py --measure). Regenerate after the "
                       "planner or the list changes; never edit by hand.",
            "measured": date.today().isoformat(), "plans": plans, "share": share}


def groups(shares: dict | None = None) -> dict:
    """Every native's signals, by scientific name."""
    from src import native_here                               # noqa: PLC0415
    shares = load_shares() if shares is None else shares
    master = json.loads((ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))
    native = native_here.native_names()
    return {r["scientific_name"]: signals(r, shares.get(r["scientific_name"], 0.0))
            for r in master if r["scientific_name"] in native}


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--measure" in argv:
        out = measure()
        SHARES.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"wrote {SHARES.relative_to(ROOT)}")
    got = groups()
    for _, key, words in TIERS:
        names = sorted(s for s, g in got.items() if g["tier"] == key)
        print(f"{words}: {len(names)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
