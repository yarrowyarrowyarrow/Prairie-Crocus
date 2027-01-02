#!/usr/bin/env python3
"""
scripts/fetch_animal_photos.py — a photograph for each animal in the
catalogue, from iNaturalist, openly licensed (F270, V3.55; docs/plans/
V3.55-the-year-and-who-it-feeds.md; widened in V4.47, F257).

**Needs iNaturalist's API** (``api.inaturalist.org``), which a cloud session
reaches only where its environment allows the host; the owner's PC always
can. V4.47 ran it in a session the owner allowed.

It looks for every animal that is **one species and has no photograph**,
**bees first** (F257), then the most recorded near the region pack's place.
Until V4.47 it asked only animals with an English name, the ones Design ›
Through the year may name; that left 266 of the 280 bees with no photograph
unasked, and a plain run asked nobody at all. A photograph is seen wherever
an animal is: the website gives every animal a page and the 3D card shows any
creature's. A genus row (*Andrena spp.*, "Mining Bees") is still not asked:
no one species' photograph shows a genus.

For each it asks iNaturalist for the species (``species_for``: the name
itself, else the one species iNaturalist holds it as a synonym of, and only
an animal; V4.47), then for the most-liked photograph of an adult that may
ship (``choose``, V4.47), and only then reads its own photo set
(``fetch_inaturalist_images``, whose licence rules this uses unchanged: CC0,
CC BY and CC BY-SA, bees too since V3.79), and when none of those may
ship, the most-liked research-grade observations whose photo may. V3.34 found
that the species' own set is where the old fetch fell short, not the licences:
observations are where the open photographs are.

It writes ``data/fetched/animal_photos.json``, which is committed and folded
into ``data/fauna_master.json`` in a session by
``scripts/fold_animal_photos.py``.
Resumable: an animal found is not asked again, nor one found wanting under
every licence its kind may take today (``none_asked`` keeps the licences each
was asked under; a miss without them, as the V3.76 run's are, is asked again).
``--misses`` asks every miss again, as after a change to how a name is
matched (V4.47's), and ``--force`` everyone but the animals whose photograph
somebody looked at and chose (``chosen``, V5.51). About one request a second, as
iNaturalist asks: two or three an animal, so the 838 V4.47 found unasked take
about forty-five minutes.

Windows (PowerShell), from the repo root:

    python .\\scripts\\fetch_animal_photos.py --probe
    python .\\scripts\\fetch_animal_photos.py

``--probe`` asks about the Monarch and the first bee the run would ask, and
prints what came back, without writing anything. ``--limit 20`` stops after
twenty animals.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "scripts"))

from fetch_inaturalist_images import (  # noqa: E402
    accept_for, license_ok, open_candidates, still, taxon_candidates,
)

FAUNA = os.path.join(_ROOT, "data", "fauna_master.json")
RECORDS = os.path.join(_ROOT, "data", "regions", "edmonton",
                       "animal_records.json")
OUT = os.path.join(_ROOT, "data", "fetched", "animal_photos.json")
API = "https://api.inaturalist.org/v1"
#: How many observations to read when the species' own photos may not ship.
OBSERVATIONS = 10
#: How many of iNaturalist's answers to a name are read. It ranks other
#: kingdoms' names first: asked for "Lagopus lagopus", it put the Willow
#: Ptarmigan seventh, after a clover and a plantain once named *Lagopus*.
SEARCH = 30
#: iNaturalist's id for the animal kingdom: a photograph is taken only of a
#: species under it.
ANIMALIA = 1
#: iNaturalist's annotation for an adult: Life Stage (term 1) is Adult (2),
#: as its ``controlled_terms`` gave them on 21 December 2026.
ADULT = {"term_id": 1, "term_value_id": 2}


# ── Which animals (no network) ──────────────────────────────────────────────

def askable(animal: dict) -> bool:
    """One species, whatever it is called (V4.47): a binomial, not a genus
    row such as *Andrena spp.*, which no one species' photograph shows."""
    sci = (animal.get("scientific_name") or "").strip()
    return len(sci.split()) >= 2 and "spp" not in sci


def wanted(fauna: list, near: dict, force: bool = False) -> list:
    """The animals to look for: every single species that, unless ``force``,
    has no photograph yet; bees first (F257), then the most recorded near
    the place, then by name."""
    rows = [f for f in fauna
            if askable(f) and (force or not f.get("image_url"))]
    rows.sort(key=lambda f: (
        (f.get("taxon") or "") != "bee",
        -(near.get(f["scientific_name"]) or {}).get("near", 0),
        (f.get("common_name") or f["scientific_name"]).lower()))
    return rows


def chosen(done: dict, animal: dict) -> bool:
    """Whether somebody looked at ``animal``'s photograph and chose it: its
    row in the fetched file says ``"stage": "chosen"``, written there by hand.
    No run asks for another, ``--force`` included, or what the rule finds
    would take its place. The first five (V5.51) are there because the rule
    had found an owl's feather in a hand and a vole in an egret's bill, and
    for the Yellow Warbler a tropical bird: iNaturalist files the northern one
    as *Setophaga aestiva*, and *S. petechia*, its name here, holds the rest."""
    row = (done.get("photos") or {}).get(animal["scientific_name"]) or {}
    return row.get("stage") == "chosen"


def settled(done: dict, animal: dict) -> bool:
    """Whether ``animal`` need not be asked again: found, or found wanting
    under every licence its kind may take today. A miss with no licences
    recorded is asked again: the V3.76 run asked bees under CC0 and CC BY
    only, before V3.79 let them take CC BY-SA, and kept no record of it."""
    sci = animal["scientific_name"]
    if sci in done.get("photos", {}):
        # Asked for again: a GIF, or one found before V4.47 asked for an
        # adult first (it has no ``stage``). An animal whose photograph is
        # already in the catalogue is not wanted, so V3.76's stay.
        row = done["photos"][sci]
        return still(row.get("url")) and bool(row.get("stage"))
    if sci not in done.get("none", []):
        return False
    asked = set((done.get("none_asked") or {}).get(sci) or ())
    return accept_for(animal.get("taxon")) <= asked


def to_ask(fauna: list, near: dict, done: dict, force: bool = False,
           misses: bool = False) -> list:
    """This run's animals, in ``wanted``'s order: those not ``settled``;
    with ``misses`` every miss as well (after a change to how a name is
    matched, as V4.47's); with ``force`` everyone; never one whose photograph
    was ``chosen``."""
    again = set(done.get("none") or ()) if misses else set()
    return [f for f in wanted(fauna, near, force) if not chosen(done, f)
            and (force or f["scientific_name"] in again
                 or not settled(done, f))]


def record(done: dict, animal: dict, row: "dict | None") -> None:
    """Keep what one question found: the photograph, or the miss with the
    licences it was asked under. A photograph already kept stays when a
    ``--force`` question finds none, unless it is a GIF, which may not ship."""
    sci = animal["scientific_name"]
    misses = done.setdefault("none", [])
    asked = done.setdefault("none_asked", {})
    if row:
        done.setdefault("photos", {})[sci] = row
        if sci in misses:
            misses.remove(sci)
        asked.pop(sci, None)
        return
    old = done.get("photos", {}).get(sci)
    if old is not None and not still(old.get("url")):
        del done["photos"][sci]                 # a GIF may not ship
    if sci in done.get("photos", {}):
        return                                  # --force kept what it had
    if sci not in misses:
        misses.append(sci)
    asked[sci] = sorted(accept_for(animal.get("taxon")))


def species_for(results: list, sci: str) -> "dict | None":
    """The species iNaturalist files ``sci`` under, among its answers to a
    search: the one of that name, else the one it holds ``sci`` as a synonym
    of (its ``matched_term``: *Grus canadensis* is its *Antigone canadensis*,
    *Speyeria cybele* its *Argynnis cybele*). Only an animal, and only one: a
    name two species hold as a synonym (a species split) is neither's here.
    Until V4.47 the fetch took only the exact name among the first five
    answers, and missed the Sandhill Crane, the Northern Shoveler and the
    fritillaries."""
    want = (sci or "").strip().lower()
    animals = [t for t in results or []
               if ANIMALIA in (t.get("ancestor_ids") or ())
               and t.get("is_active") is not False]
    exact = [t for t in animals if (t.get("name") or "").lower() == want]
    if exact:
        return exact[0]
    synonym = [t for t in animals
               if (t.get("matched_term") or "").lower() == want]
    return synonym[0] if len(synonym) == 1 else None


def from_observations(results: list, accept) -> "dict | None":
    """The first observation photo whose licence may ship: ``{url,
    attribution, license, page}``, the medium-size image."""
    for obs in results or []:
        for ph in obs.get("photos") or []:
            code = (ph.get("license_code") or "").strip().lower()
            if not license_ok(code, accept):
                continue
            url = (ph.get("url") or "").replace("/square.", "/medium.")
            if not url or not still(url):
                continue
            return {"url": url,
                    "attribution": (ph.get("attribution") or "").strip(),
                    "license": code,
                    "page": f"https://www.inaturalist.org/observations/"
                            f"{obs.get('id')}"}
    return None


def choose(taxon_id: int, adults, species_set, observations,
           accept) -> "dict | None":
    """The photograph for one species: an adult's first (observations
    iNaturalist's users annotate Life Stage: Adult, most liked first), then
    the species' own photo set, then any research-grade observation. Each
    argument is called only when the one before found nothing that may ship.
    ``stage`` says which: "adult", or "any" where no adult's photograph may.

    Until V4.47 the species' set came first, and its first open photograph
    is whatever stage it is: a sample of the run's butterflies and moths had
    two caterpillars and a leaf mine in sixteen, and the Great Spangled
    Fritillary's was a caterpillar, where 3,603 adults were on file."""
    row = from_observations(adults(), accept)
    if row:
        row["stage"] = "adult"
        return row
    pick = next((c for c in open_candidates(taxon_candidates(species_set()),
                                            accept) if still(c[0])), None)
    if pick:
        url, attribution, code = pick
        return {"url": url, "attribution": attribution, "license": code,
                "page": f"https://www.inaturalist.org/taxa/{taxon_id}",
                "stage": "any"}
    row = from_observations(observations(), accept)
    if row:
        row["stage"] = "any"
    return row


# ── Network ─────────────────────────────────────────────────────────────────

def _get(path: str, params: dict) -> dict:
    from src.http_utils import user_agent
    url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={
        "User-Agent": user_agent(), "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def find(animal: dict, sleep: float) -> "dict | None":
    """One photograph for ``animal``, or None."""
    accept = accept_for(animal.get("taxon"))
    sci = animal["scientific_name"]
    found = _get("taxa", {"q": sci, "rank": "species", "per_page": SEARCH})
    taxon = species_for(found.get("results"), sci)
    time.sleep(sleep)
    if taxon is None:
        return None
    tid = int(taxon["id"])

    def ask(path: str, params: dict) -> dict:
        out = _get(path, params)
        time.sleep(sleep)
        return out

    def observations(**only):
        return lambda: ask("observations", {
            "taxon_id": tid, "quality_grade": "research",
            "photo_license": ",".join(sorted(accept)), "order_by": "votes",
            "per_page": OBSERVATIONS, **only}).get("results")

    row = choose(tid, observations(**ADULT),
                 lambda: (ask(f"taxa/{tid}", {}).get("results") or [taxon])[0],
                 observations(), accept)
    if row:
        row["taxon_id"] = taxon["id"]
        if (taxon.get("name") or "").lower() != sci.lower():
            row["inat_name"] = taxon["name"]     # found under a synonym
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--probe", action="store_true",
                    help="ask about the Monarch and print it; write nothing")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--misses", action="store_true",
                    help="ask again about every animal kept as a miss")
    ap.add_argument("--force", action="store_true",
                    help="ask again about animals already found, but for "
                         "those whose photograph was chosen by eye")
    ap.add_argument("--sleep", type=float, default=1.0)
    args = ap.parse_args(argv)

    with open(FAUNA, encoding="utf-8") as fh:
        fauna = json.load(fh)
    try:
        with open(RECORDS, encoding="utf-8") as fh:
            near = json.load(fh).get("animals") or {}
    except FileNotFoundError:
        near = {}
    if args.probe:
        monarch = next(f for f in fauna
                       if f["scientific_name"] == "Danaus plexippus")
        bee = next((f for f in wanted(fauna, near)
                    if (f.get("taxon") or "") == "bee"), None)
        for animal in [monarch] + ([bee] if bee else []):
            print(f"{animal['common_name']} ({animal['scientific_name']}):")
            print(json.dumps(find(animal, args.sleep), indent=2))
        return 0
    try:
        with open(OUT, encoding="utf-8") as fh:
            done = json.load(fh)
    except FileNotFoundError:
        done = {"_about": "Photographs for animals, from iNaturalist, openly "
                          "licensed. Written by scripts/fetch_animal_photos.py; "
                          "folded by scripts/fold_animal_photos.py.",
                "photos": {}, "none": [], "none_asked": {}}
    todo = to_ask(fauna, near, done, force=args.force, misses=args.misses)
    if args.limit:
        todo = todo[:args.limit]
    print(f"{len(todo)} animals to look for")
    for i, animal in enumerate(todo, 1):
        sci = animal["scientific_name"]
        try:
            row = find(animal, args.sleep)
        except Exception as exc:                           # noqa: BLE001
            print(f"  {sci}: {exc}; stopping here, run again to carry on")
            break
        record(done, animal, row)
        print(f"  {i}/{len(todo)} {animal['common_name']}: "
              f"{row['license'] if row else 'none that may ship'}")
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT + ".part", "w", encoding="utf-8") as fh:
            json.dump(done, fh, indent=1, sort_keys=True)
        os.replace(OUT + ".part", OUT)      # a stop mid-write keeps the last
    print(f"{len(done['photos'])} found, {len(done['none'])} with none that "
          f"may ship. Commit {os.path.relpath(OUT, _ROOT)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
