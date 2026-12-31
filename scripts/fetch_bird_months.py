#!/usr/bin/env python3
"""
fetch_bird_months.py — in which months each bird is recorded near each region
pack and across its province (V4.06; docs/plans/V4.06-in-this-garden.md).

Run on a computer that reaches GBIF (``api.gbif.org``: the owner's PC, or a
cloud session whose environment allows the host, as V4.47's did):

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
same for **all birds**. ``--compare`` turns them into months (:func:`about`):
a bird's own count runs high in May, when the birders are out, and its share
of a month's bird records runs high in winter, when few birds are about to
share them with, so each month is read by both at once.

**V4.07, after the first run** (docs/plans/V4.07-the-birds-checked.md): the
province was a box, 49-60 N by 110-120 W, which takes in the BC interior west
of the divide (a Spotted Towhee's Okanagan winter read as Alberta's), so it is
asked now by the province's own outline, as GBIF files each record (GADM).
And a bird GBIF may file under a second name since a checklist split it is
asked under both (:data:`NAMES`). A second run asks only what changed: the
province again, and the birds with a second name.

1. ``--probe`` asks about four birds whose seasons are not in doubt and prints
   their twelve months: the Black-capped Chickadee all year, the Ruby-throated
   Hummingbird May to September, the Bohemian Waxwing in winter and the Snow
   Goose in spring and fall. It writes nothing. If the four do not look like
   that, send the output to a session before the full run.
2. With no options it asks about every bird, near each pack and across its
   province: about 100 requests the first time, a few minutes at GBIF's pace.
   It caches to ``data/fetched/bird_months.json``; stop it any time (Ctrl+C)
   and the next run carries on, asking only what is missing or was asked
   another way.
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
import math
import os
import sys
from urllib.parse import urlencode

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts"))

import fetch_animals_near as near  # noqa: E402  its bases, its packs, its GBIF
import fetch_fauna_nativity as nativity  # noqa: E402  GBIF's name match

OUT = os.path.join(_ROOT, "data", "fetched", "bird_months.json")
SEASONS = os.path.join(_ROOT, "data", "bird_seasons_master.json")

#: GBIF's backbone key for the class Aves: every bird, the baseline a bird's
#: own records are read against.
AVES = 212

PROBE = (("Poecile atricapillus", "all year"),
         ("Archilochus colubris", "May to September"),
         ("Bombycilla garrulus", "October to April"),
         ("Anser caerulescens", "April and May, September and October"))

#: A month the bird is about (V4.07). Each month gets a reading, 0 to 1: the
#: geometric mean of the bird's share of that month's bird records, against
#: its share in its best month, and its count, against its count in its best
#: month. A share runs high in winter and a count in May; the mean of the two
#: leans neither way. A month reading at least ``ABOUT``, from at least
#: ``MIN_RECORDS`` records, is one the bird is about. V4.06 read the share
#: alone (at 0.15 of the best month), which put Edmonton's robins in January
#: and took its Ruffed Grouse out of July. Set by reading the first run
#: (docs/plans/V4.07-the-birds-checked.md): at 0.10 every edge month it moved
#: is one the birds are known for, a hummingbird gone in September, a
#: waxwing come in November.
ABOUT = 0.10
MIN_RECORDS = 3
#: Recorded in every month, the quietest at least this fraction of the
#: busiest: about all year. A grouse or an owl goes quiet in summer, and no
#: month's records can tell quiet from gone.
RESIDENT_FLOOR = 0.05
#: Fewer records than this near a pack, and the province's months are read
#: instead: a mountain bird has none near Edmonton, and a Canada Jay's 123
#: there leave months with none.
FEW_NEAR = 500
#: Fewer than this even across the province, and the records say nothing.
FEW_ANYWHERE = 100

#: Each pack's province by its own outline: GBIF files every record under the
#: GADM areas its coordinates fall in (GADM 3.6, level 1). The box V4.06 asked
#: (``fetch_fauna_nativity.PROVINCE_BOXES``) takes in the BC interior.
PROVINCE_GADM = {"AB": "CAN.1_1", "SK": "CAN.12_1"}

#: Other names GBIF may file a catalogue bird's records under, asked with its
#: own. The first run found 55 Yellow Warbler records near Edmonton, where the
#: Red-eyed Vireo has 12,796: its North American birds may be filed under
#: *Setophaga aestiva* since a checklist split them from the Mangrove Warbler.
#: The Warbling Vireo's 105 may be the same story, its western birds as
#: *Vireo swainsoni*. Each name is matched to GBIF's own species first, so two
#: names for one species are counted once.
NAMES = {"Setophaga petechia": ("Setophaga aestiva",),
         "Vireo gilvus": ("Vireo swainsoni",)}

MONTH_ABBR = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def places() -> list:
    """``[(key, where), ...]``: each pack's circle, ``("circle", ((lat, lng),
    radius_km))``, and each pack's province once, by its own outline,
    ``("gadm", "CAN.1_1")``."""
    from src.region import regions                            # noqa: PLC0415
    out, provinces = [], []
    for key, r in sorted(regions().items()):
        out.append((key, ("circle", (tuple(r.centre), float(r.radius_km)))))
        if r.province and r.province not in provinces:
            provinces.append(r.province)
    for code in provinces:
        out.append((code, ("gadm", PROVINCE_GADM[code])))
    return out


def stored(where) -> list:
    """``where`` as the cache keeps it, to tell a place asked another way."""
    kind, value = where
    if kind == "circle":
        (lat, lng), radius = value
        return [kind, [[lat, lng], radius]]
    if kind == "gadm":
        return [kind, value]
    return [kind, list(value)]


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
    elif kind == "gadm":
        params.append(("gadmGid", value))
    else:
        lat_min, lat_max, lng_min, lng_max = value
        params += [("decimalLatitude", f"{lat_min},{lat_max}"),
                   ("decimalLongitude", f"{lng_min},{lng_max}")]
    return f"{near.gbif().GBIF_SEARCH}?{urlencode(params)}"


def match(mod, name: str, throttle) -> tuple:
    """``(key, status)``: the GBIF species ``name`` belongs to (for a
    synonym, the species it is a synonym in), or ``(None, why not)``.
    Raises ``FetchFailed``.

    The species is the answer's ``speciesKey``, never the name a synonym is
    accepted as. GBIF accepts *Vireo swainsoni* as the subspecies *Vireo
    gilvus swainsoni*, whose records a count of *Vireo gilvus* already holds:
    asked by the accepted key, the Warbling Vireo's western birds were
    counted twice (V4.47, the first live probe of the second names)."""
    m = mod._get_json(f"{nativity.GBIF_MATCH}?"
                      f"{urlencode({'name': name, 'strict': 'true'})}",
                      30.0, throttle)
    throttle.wait()
    how = str(m.get("matchType") or "NONE").upper()
    if how == "NONE":
        return None, "not matched"
    key = m.get("speciesKey")
    if not key:
        rank = str(m.get("rank") or "").lower()
        return None, f"matched only as a {rank or 'name'}"
    status = str(m.get("status") or "").lower()
    if how == "FUZZY":
        status += ", spelled differently"
    return int(key), status


def species_keys(mod, names, throttle) -> list:
    """GBIF's species for ``names``, each once: two names GBIF counts as
    one species are asked once. Raises ``FetchFailed``."""
    out = []
    for name in names:
        key, _status = match(mod, name, throttle)
        if key is not None and key not in out:
            out.append(key)
    return out


def asked_as(sci: str) -> list:
    """The names a catalogue bird is asked under: its own, then
    :data:`NAMES`'."""
    return [sci, *NAMES.get(sci, ())]


def ask(mod, where, sci: str, throttle, keys: dict) -> list:
    """Twelve counts for a catalogue bird at ``where``: under its own name,
    or, for a bird in :data:`NAMES`, the sum over the species its names
    match (``keys`` keeps the matches for the run). Raises ``FetchFailed``."""
    if sci not in NAMES:
        return months(mod, query(where, name=sci), throttle)
    if sci not in keys:
        keys[sci] = species_keys(mod, asked_as(sci), throttle)
    if not keys[sci]:
        raise mod.FetchFailed(f"GBIF matches none of {asked_as(sci)} "
                              "to a species")
    total = [0] * 12
    for key in keys[sci]:
        got = months(mod, query(where, taxon_key=key), throttle)
        throttle.wait()
        total = [a + b for a, b in zip(total, got)]
    return total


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


def readings(counts: list, baseline: list) -> list:
    """Each month's reading, 0 to 1 (:data:`ABOUT`): the geometric mean of
    the bird's share against its best share and its count against its best
    count."""
    s = shares(counts, baseline)
    best_share, best_count = max(s, default=0.0), max(counts, default=0)
    if best_share <= 0 or best_count <= 0:
        return [0.0] * len(counts)
    return [math.sqrt((v / best_share) * (c / best_count))
            for v, c in zip(s, counts)]


def resident(counts: list) -> bool:
    """Recorded every month, the quietest at least :data:`RESIDENT_FLOOR`
    of the busiest."""
    return bool(counts) and min(counts) > 0 \
        and min(counts) >= RESIDENT_FLOOR * max(counts)


def about(counts: list, baseline: list) -> list:
    """The months (1-12) a bird's records say it is about."""
    if not counts or max(counts) <= 0:
        return []
    if resident(counts):
        return list(range(1, 13))
    r = readings(counts, baseline)
    return [m + 1 for m in range(12)
            if counts[m] >= MIN_RECORDS and r[m] >= ABOUT]


def bar(counts: list, baseline: list) -> str:
    """Twelve characters, January first: each month's reading in tenths, 1 or
    more a month the bird is about, 0 not, '.' no records."""
    r = readings(counts, baseline)
    return "".join("." if not c else "0" if c < MIN_RECORDS
                    else str(min(9, int(10 * v + 1e-9)))
                    for c, v in zip(counts, r))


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


#: Birds whose records follow the people who go to them, not the bird, so no
#: number of them reads a season: an alpine resident is recorded when hikers
#: climb to it, June to November, and the baseline it is read against is the
#: province's birders, most of them in the lowlands. Read anyway, the second
#: run (V4.47) put the White-tailed Ptarmigan about only in Feb-Mar and
#: Jun-Nov, and the Willow Ptarmigan away in May, June and October, birds that
#: stay all year. Their drafted seasons stand, unverified.
RECORDED_WHEN_VISITED = ("Lagopus lagopus", "Lagopus leucura", "Lagopus muta")
VISITED = "recorded when people go to it: the records cannot read it"

#: Verdicts that mean the records cannot read the bird yet.
UNREAD = ("not asked yet", "the province was asked as a box: run again",
          "asked under one name: run again", "too few records", VISITED)


def _counts_at(place: dict, sci: str):
    """A place's counts for a bird, or ``None`` when not asked, or asked
    under one name where :data:`NAMES` has more."""
    counts = (place.get("birds") or {}).get(sci)
    if counts is None:
        return None
    if sci in NAMES and ((place.get("asked_as") or {}).get(sci) or {}) \
            .get("names") != asked_as(sci):
        return "one name"
    return counts


def compare(blob: dict, drafts=None) -> list:
    """``[(common, place, records, draft, about, bar, verdict), ...]``: each
    drafted bird beside what the records near its pack say (the province's,
    when the pack has fewer than :data:`FEW_NEAR`). ``verdict`` is "agrees",
    what the records add or lack, "no records", or one of :data:`UNREAD`."""
    if drafts is None:
        with open(SEASONS, encoding="utf-8") as fh:
            drafts = json.load(fh)
    got = blob.get("places") or {}
    packs = [k for k, p in got.items() if p.get("where", ["", None])[0] == "circle"]
    rows = []
    for key in sorted(packs):
        pack = got[key]
        prov_key = pack.get("province") or ""
        prov = got.get(prov_key) or {}
        boxed = (prov.get("where") or [""])[0] == "box"
        for e in sorted(drafts, key=lambda e: e.get("common_name", "")):
            sci, place = e["scientific_name"], key
            counts, base = _counts_at(pack, sci), pack.get("all")
            if counts != "one name" and (counts is None
                                         or sum(counts) < FEW_NEAR):
                place = prov_key or "province"
                counts, base = (None if boxed else _counts_at(prov, sci),
                                prov.get("all"))
            unread = ("asked under one name: run again" if counts == "one name"
                      else "the province was asked as a box: run again"
                      if counts is None and boxed
                      else "not asked yet" if counts is None or base is None
                      else "too few records" if 0 < sum(counts) < FEW_ANYWHERE
                      else VISITED if sci in RECORDED_WHEN_VISITED
                      and sum(counts) > 0
                      else "")
            if unread:
                rows.append((e.get("common_name", sci), place,
                             None if not isinstance(counts, list)
                             else sum(counts),
                             span(e["months"]), "", "", unread))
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
    unread = sum(1 for r in rows if r[-1] in UNREAD)
    print(f"\n{agree} of {len(rows)} agree"
          + (f"; {unread} the records cannot read yet" if unread else "")
          + ". The bar is each month's reading in tenths, 1 or more a month "
          "the bird is about (a bird recorded every month, its quietest at "
          f"least {RESIDENT_FLOOR:.0%} of its busiest, is about all year). "
          f"Send {OUT} to a session.")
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
    # V4.07: the province by its own outline, and the second names.
    for pkey, pwhere in places()[1:]:
        try:
            n = sum(months(mod, query(pwhere, taxon_key=AVES), throttle))
            throttle.wait()
        except mod.FetchFailed as exc:
            print(f"  {pkey} by its outline ({pwhere[1]}): FAILED: {exc}")
            bad += 1
            continue
        print(f"  {pkey} by its outline ({pwhere[1]}): {n} bird records")
        if not n:
            print("  No birds at all there: GBIF did not understand the "
                  "outline.")
            bad += 1
    for sci in NAMES:
        for name in asked_as(sci):
            try:
                key, status = match(mod, name, throttle)
            except mod.FetchFailed as exc:
                print(f"  {name:24s} FAILED: {exc}")
                bad += 1
                continue
            print(f"  {name:24s} " + (f"GBIF species {key} ({status})"
                                      if key is not None else status))
    print("\nEach bar is January to December: the month's reading in tenths, "
          "1 or more a month the bird is about, '.' for no records.")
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
                    help="four birds near the first pack, the province's "
                         "outline and the second names; writes nothing")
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
    keys: dict = {}
    try:
        for key, where in places():
            place = blob["places"].get(key)
            if place is not None and place.get("where") != stored(where):
                print(f"{key}: asked before by a {place['where'][0]}, now by "
                      f"its {where[0]}: asking again")
                place = None
            if place is None:
                place = blob["places"][key] = {}
            place["where"] = stored(where)
            if where[0] == "circle":
                from src.region import regions                # noqa: PLC0415
                place["province"] = regions()[key].province
            counts = place.setdefault("birds", {})
            how = place.setdefault("asked_as", {})
            todo = [b for b in everyone if b[0] not in counts
                    or (b[0] in NAMES and (how.get(b[0]) or {}).get("names")
                        != asked_as(b[0]))]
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
                    counts[name] = ask(mod, where, name, throttle, keys)
                    if name in NAMES:
                        how[name] = {"names": asked_as(name),
                                     "keys": keys.get(name, [])}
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
