#!/usr/bin/env python3
"""
apply_growth_sources.py — the USDA's growth answers, read into the catalogue's
growth sources (V4.20, F326; docs/plans/V4.20-the-growth-rates-sourced.md).

    python scripts/fetch_growth_sources.py        # the owner's run, V4.19
    python scripts/apply_growth_sources.py        # this: writes the file below

Reads ``data/fetched/growth_sources.json`` (the raw rows) and writes
``data/growth_sources.json``, the few facts the app reads through
``src/growth_sources.py``: for each catalogue plant the USDA rates, its growth
rate, lifespan and heights, **from the species' own record only**. Where the
USDA holds only cultivars of a plant (five, in the owner's run: 'Egan'
sloughgrass, 'Pryor' slender wheatgrass, …) nothing is taken: a cultivar is
selected, often for vigour, and is not the plant a native planting grows.

The catalogue's own numbers are not changed. The band is worked out where it
is read (``growth_sources.band``), so a later change to a plant's
``years_to_maturity`` moves its band with it.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(_ROOT, "data", "fetched", "growth_sources.json")
OUT = os.path.join(_ROOT, "data", "growth_sources.json")
MASTER = os.path.join(_ROOT, "data", "plants_master.json")

RATE = {"slow": "slow", "moderate": "moderate", "rapid": "fast"}
LIFE = {"short": "short", "moderate": "moderate", "long": "long"}


def _first(chars, name):
    for k, v in chars:
        if k == name:
            return v
    return ""


def _feet_to_m(text):
    try:
        ft = float(text)
    except (TypeError, ValueError):
        return None
    return round(ft * 0.3048, 1) if ft > 0 else None


def facts(record: dict) -> dict:
    """One plant's facts, ``{}`` when the USDA rates nothing of its own."""
    if (record or {}).get("status") != "ok" or not record.get("wild"):
        return {}
    chars = record.get("characteristics") or []
    out = {"symbol": record.get("symbol", "")}
    rate = RATE.get(_first(chars, "Growth Rate").strip().lower())
    if rate:
        out["rate"] = rate
    life = LIFE.get(_first(chars, "Lifespan").strip().lower())
    if life:
        out["lifespan"] = life
    h20 = _feet_to_m(_first(chars, "Height at 20 Years, Maximum (feet)"))
    if h20:
        out["height_20y_m"] = h20
    mature = _feet_to_m(_first(chars, "Height, Mature (feet)"))
    if mature:
        out["height_mature_m"] = mature
    return out if len(out) > 1 else {}


def build(raw: dict, names) -> dict:
    plants = raw.get("plants") or {}
    got = {}
    for name in sorted(names):
        f = facts(plants.get(name))
        if f:
            got[name] = f
    asked = [n for n in names if n in plants]
    return {
        "source": raw.get("source") or "USDA, NRCS. The PLANTS Database",
        "fetched": raw.get("fetched") or "",
        "note": ("The species' own record only; a plant the USDA lists with "
                 "no growth characteristics, or only its cultivars', is "
                 "absent: unknown, not slow (P9)."),
        "asked": len(asked),
        "not_in_usda": sorted(n for n in asked
                              if plants[n].get("status") == "not_in_usda"),
        "plants": got,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--raw", default=RAW)
    args = ap.parse_args(argv)
    with open(args.raw, encoding="utf-8") as f:
        raw = json.load(f)
    with open(MASTER, encoding="utf-8") as f:
        names = [r["scientific_name"] for r in json.load(f)]
    blob = build(raw, names)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(blob, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")
    rated = sum(1 for p in blob["plants"].values() if "rate" in p)
    print(f"{len(blob['plants'])} plants with USDA facts, {rated} with a "
          f"growth rate, of {len(names)}. Wrote {os.path.relpath(OUT, _ROOT)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
