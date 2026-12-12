#!/usr/bin/env python3
"""
fetch_bird_months.py — in which months each bird is recorded near each region
pack and across its province (V4.06; docs/plans/V4.06-in-this-garden.md).

Run on a computer with an internet connection (this project's cloud sessions
cannot reach GBIF):

    python scripts/fetch_bird_months.py --probe
    python scripts/fetch_bird_months.py
    python scripts/fetch_bird_months.py --compare

V4.06 gave each of the catalogue's 49 birds a season, the months it is about
(``data/bird_seasons_master.json``), which decides whether the 3D view draws it
and whether the Design tab names it in a month. A session drafted them without
network access, from each bird's catalogue note and its general status in
Alberta, so every row ships ``verified: false``. This script is the check.

What it counts: GBIF records of the bird in each month, within each pack's
circle (50 km of downtown Edmonton) and across the pack's province, and the
same for **all birds**. A bird's own count follows the birders, who are out in
May far more than in January; its **share** of all the bird records of a month
follows the bird. ``--compare`` turns the shares into months.

1. ``--probe`` asks about four birds whose seasons are not in doubt and prints
   their twelve months: the Black-capped Chickadee all year, the Ruby-throated
   Hummingbird May to September, the Bohemian Waxwing in winter and the Snow
   Goose in spring and fall. It writes nothing. If the four do not look like
   that, send the output to a session before the full run.
2. With no options it asks about every bird, near each pack and across its
   province: about 100 requests, a few minutes at GBIF's pace. It caches to
   ``data/fetched/bird_months.json``; stop it any time (Ctrl+C) and the next
   run carries on.
3. ``--compare`` reads that file, with no network, and prints each bird's
   drafted months beside the months its records say it is about. Send
   ``data/fetched/bird_months.json`` to a session either way: the session
   reads the records again before changing a season.

**A failure is not an absence**: a bird GBIF would not answer for is asked
again next run, never written down as twelve zeros.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from urllib.parse import urlencode

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts"))

import fetch_animals_near as near  # noqa: E402  its bases, its packs, its GBIF
import fetch_fauna_nativity as nativity  # noqa: E402  the province boxes

OUT = os.path.join(_ROOT, "data", "fetched", "bird_months.json")
SEASONS = os.path.join(_ROOT, "data", "bird_seasons_master.json")

#: GBIF's backbone key for the class Aves: every bird, the baseline a bird's
#: own records are read against.
AVES = 212

PROBE = (("Poecile atricapillus", "all year"),
         ("Archilochus colubris", "May to September"),
         ("Bombycilla garrulus", "October to April"),
         ("Anser caerulescens", "April and May, September and October"))

#: A month the bird is about: its share of the month's bird records is at
#: least this fraction of its share in its best month, from at least
#: ``MIN_RECORDS`` records of its own. A starting point for a person reading
#: the shares, not a verdict: ``--compare`` prints the shares themselves.
SHARE_OF_PEAK = 0.15
MIN_RECORDS = 3
#: Fewer records than this near a pack, and the province's months are read
#: instead (a mountain bird has none near Edmonton).
FEW_NEAR = 100

MONTH_ABBR = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def places() -> list:
    """``[(key, where), ...]``: each pack's circle, ``("circle", ((lat, lng),
    radius_km))``, and each pack's province once, ``("box", (lat_min,
    lat_max, lng_min, lng_max))``."""
    from src.region import regions                            # noqa: PLC0415
    out, provinces = [], []
    for key, r in sorted(regions().items()):
        out.append((key, ("circle", (tuple(r.centre), float(r.radius_km)))))
        if r.province and r.province not in provinces:
            provinces.append(r.province)
    for code in provinces:
        out.append((code, ("box", tuple(nativity.PROVINCE_BOXES[code]))))
    return out


def query(where, *, name: str = "", taxon_key: int = 0) -> str:
    """The GBIF search that counts ``name`` (or every taxon under
    ``taxon_key``) at ``where``, month by month."""
    params = [("hasCoordinate", "true"), ("hasGeospatialIssue", "false"),
              ("occurrenceStatus", "PRESENT"), ("facet", "month"),
              ("facetLimit", "12"), ("limit", "0")]
    params += [("basisOfRecord", b) for b in near.BASES]
    params.append(("scientificName", name) if name
                  else ("taxonKey", str(taxon_key)))
    kind, value = where
    if kind == "circle":
        (lat, lng), radius = value
        params.append(("geoDistance", f"{lat},{lng},{radius:g}km"))
    else:
        lat_min, lat_max, lng_min, lng_max = value
        params += [("decimalLatitude", f"{lat_min},{lat_max}"),
                   ("decimalLongitude", f"{lng_min},{lng_max}")]
    return f"{near.gbif().GBIF_SEARCH}?{urlencode(params)}"


def months(mod, url: str, throttle) -> list:
    """Twelve record counts, January first. Raises the seeder's
    ``FetchFailed`` rather than returning zeros."""
    data = mod._get_json(url, 60.0, throttle)
    if "count" not in data:
        raise mod.FetchFailed(f"no 'count' in GBIF's answer: {sorted(data)}")
    out, faceted = [0] * 12, False
    for facet in data.get("facets") or []:
        if str(facet.get("field", "")).upper() != "MONTH":
            continue
        faceted = True
        for c in facet.get("counts") or []:
            try:
                m = int(c.get("name"))
            except (TypeError, ValueError):
                continue
            if 1 <= m <= 12:
                out[m - 1] = int(c.get("count") or 0)
    if int(data["count"]) > 0 and not faceted:
        raise mod.FetchFailed("GBIF counted records but gave no months")
    return out


def birds() -> list:
    """``[(scientific_name, common_name), ...]`` for every catalogue bird."""
    with open(os.path.join(_ROOT, "data", "fauna_master.json"),
              encoding="utf-8") as fh:
        rows = json.load(fh)
    return [(r["scientific_name"], r.get("common_name") or "")
            for r in rows if r.get("taxon") == "bird"
            and r.get("scientific_name")]


def load() -> dict:
    try:
        with open(OUT, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {"version": 1, "places": {}}


def save(blob: dict) -> None:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(blob, fh, indent=1, ensure_ascii=False, sort_keys=True)
    os.replace(tmp, OUT)


# ── Reading the counts (no network) ─────────────────────────────────────────

def shares(counts: list, baseline: list) -> list:
    """Each month's share of all the bird records there that month."""
    return [c / b if b else 0.0 for c, b in zip(counts, baseline)]


def about(counts: list, baseline: list) -> list:
    """The months (1-12) a bird's records say it is about."""
    s = shares(counts, baseline)
    peak = max(s) if s else 0.0
    if peak <= 0:
        return []
    return [m + 1 for m in range(12)
            if counts[m] >= MIN_RECORDS and s[m] >= SHARE_OF_PEAK * peak]


def bar(counts: list, baseline: list) -> str:
    """Twelve characters, January first: each month's share as 0-9 of the
    bird's best month, '.' for none."""
    s = shares(counts, baseline)
    peak = max(s) if s else 0.0
    return "".join("." if not v or not peak else str(min(9, round(9 * v / peak)))
                   for v in s)


def span(ms) -> str:
    """'Apr-May, Sep-Oct': runs of months, wrapping the year end."""
    ms = sorted(set(ms))
    if not ms:
        return "none"
    if len(ms) == 12:
        return "all year"
    runs, start, prev = [], ms[0], ms[0]
    for m in ms[1:]:
        if m != prev + 1:
            runs.append([start, prev])
            start = m
        prev = m
    runs.append([start, prev])
    if len(runs) > 1 and runs[0][0] == 1 and runs[-1][1] == 12:
        runs[0][0] = runs.pop()[0]           # Dec joins Jan: one winter run
    return ", ".join(MONTH_ABBR[a - 1] if a == b
                     else f"{MONTH_ABBR[a - 1]}-{MONTH_ABBR[b - 1]}"
                     for a, b in runs)


def compare(blob: dict, drafts=None) -> list:
    """``[(common, place, records, draft, about, bar, verdict), ...]``: each
    drafted bird beside what the records near its pack say (the province's,
    when the pack has fewer than ``FEW_NEAR``)."""
    if drafts is None:
        with open(SEASONS, encoding="utf-8") as fh:
            drafts = json.load(fh)
    got = blob.get("places") or {}
    packs = [k for k, p in got.items() if p.get("where", ["", None])[0] == "circle"]
    rows = []
    for key in sorted(packs):
        pack = got[key]
        prov = got.get(pack.get("province") or "") or {}
        for e in sorted(drafts, key=lambda e: e.get("common_name", "")):
            sci, place = e["scientific_name"], key
            counts, base = (pack.get("birds") or {}).get(sci), pack.get("all")
            if counts is None or sum(counts) < FEW_NEAR:
                if (prov.get("birds") or {}).get(sci) is not None:
                    counts, base = prov["birds"][sci], prov.get("all")
                    place = pack.get("province") or "province"
            if counts is None or base is None:
                rows.append((e.get("common_name", sci), place, None,
                             span(e["months"]), "", "", "not asked yet"))
                continue
            draft, said = set(e["months"]), set(about(counts, base))
            if not said:
                verdict = "no records"
            elif said == draft:
                verdict = "agrees"
            else:
                bits = []
                if said - draft:
                    bits.append(f"records add {span(said - draft)}")
                if draft - said:
                    bits.append(f"records lack {span(draft - said)}")
                verdict = "; ".join(bits)
            rows.append((e.get("common_name", sci), place, sum(counts),
                         span(draft), span(said), bar(counts, base), verdict))
    return rows


def print_compare(blob: dict) -> int:
    rows = compare(blob)
    if not rows:
        print(f"Nothing to compare yet: run without --compare first ({OUT}).")
        return 1
    print("bird                        place      records  JFMAMJJASOND  "
          "draft              records say")
    for common, place, n, draft, said, b, verdict in rows:
        print(f"{common[:27]:27s} {place[:9]:9s} "
              f"{('-' if n is None else n):>8}  {b or ' ' * 12:12s}  "
              f"{draft[:18]:18s} {said[:18]:18s} {verdict}")
    agree = sum(1 for r in rows if r[-1] == "agrees")
    print(f"\n{agree} of {len(rows)} agree. The bar is each month's share of "
          "all bird records there, 9 for the bird's best month. Send "
          f"{OUT} to a session.")
    return 0


# ── Asking GBIF ─────────────────────────────────────────────────────────────

def probe(mod, throttle) -> int:
    key, where = places()[0]
    print(f"Months near {key}: {where[1]}\n")
    bad = 0
    try:
        base = months(mod, query(where, taxon_key=AVES), throttle)
        throttle.wait()
    except mod.FetchFailed as exc:
        print(f"  all birds: FAILED: {exc}")
        return 1
    print(f"  all birds: {sum(base)} records, by month {base}")
    for name, expect in PROBE:
        try:
            counts = months(mod, query(where, name=name), throttle)
            throttle.wait()
        except mod.FetchFailed as exc:
            print(f"  {name:24s} FAILED: {exc}")
            bad += 1
            continue
        print(f"  {name:24s} {bar(counts, base)}  {sum(counts):>7d} records   "
              f"about {span(about(counts, base)):20s} (expected {expect})")
    print("\nEach bar is January to December: the month's share of all bird "
          "records there, 9 for the bird's best month, '.' for none.")
    if bad:
        print("Something is not as this script expects. Send this output to "
              "a session before the full run.")
        return 1
    return 0


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(errors="replace")    # an old Windows console
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--probe", action="store_true",
                    help="four birds near the first pack; writes nothing")
    ap.add_argument("--compare", action="store_true",
                    help="the drafted seasons beside the records; no network")
    args = ap.parse_args(argv)
    if args.compare:
        return print_compare(load())
    mod = near.gbif()
    throttle = mod._Throttle()
    if args.probe:
        return probe(mod, throttle)
    blob = load()
    everyone = birds()
    failed = 0
    try:
        for key, where in places():
            place = blob["places"].setdefault(key, {})
            place["where"] = [where[0], [list(where[1][0]), where[1][1]]
                              if where[0] == "circle" else list(where[1])]
            if where[0] == "circle":
                from src.region import regions                # noqa: PLC0415
                place["province"] = regions()[key].province
            counts = place.setdefault("birds", {})
            todo = [b for b in everyone if b[0] not in counts]
            print(f"{key}: {len(everyone)} birds, asking about {len(todo)}"
                  f"{'' if 'all' in place else ' and all birds'}")
            if "all" not in place:
                try:
                    place["all"] = months(mod, query(where, taxon_key=AVES),
                                          throttle)
                except mod.FetchFailed as exc:
                    failed += 1
                    print(f"  all birds: not answered ({exc}); asked again "
                          "next run")
                    continue
                finally:
                    throttle.wait()
            for n, (name, common) in enumerate(todo, 1):
                try:
                    counts[name] = months(mod, query(where, name=name),
                                          throttle)
                except mod.FetchFailed as exc:
                    failed += 1
                    print(f"  {n:3d}/{len(todo)} {common or name}: not "
                          f"answered ({exc}); asked again next run")
                    continue
                finally:
                    throttle.wait()
                if n % 10 == 0 or n == len(todo):
                    print(f"  {n:3d}/{len(todo)} {common or name}: "
                          f"{sum(counts[name])} records")
                    place["fetched"] = dt.date.today().isoformat()
                    save(blob)
            place["fetched"] = dt.date.today().isoformat()
            save(blob)
    except KeyboardInterrupt:
        print("\nStopped. What was counted is kept; run again to carry on.")
        save(blob)
        return 0
    save(blob)
    if failed:
        print(f"{failed} not answered; run the same command again.")
        return 0
    print(f"\nSaved {OUT}.\n")
    return print_compare(blob)


if __name__ == "__main__":
    sys.exit(main())
