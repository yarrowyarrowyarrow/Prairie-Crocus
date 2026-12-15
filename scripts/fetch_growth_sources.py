#!/usr/bin/env python3
"""
fetch_growth_sources.py — a source for how fast each plant grows (V4.19, F326;
docs/plans/V4.19-where-the-growth-rates-come-from.md).

Run on a computer with an internet connection (this project's cloud sessions
cannot reach the USDA):

    python scripts/fetch_growth_sources.py --probe
    python scripts/fetch_growth_sources.py
    python scripts/fetch_growth_sources.py --compare

Every plant in the catalogue has ``years_to_maturity``, ``growth_curve`` and
``growth_rate``, and none says where it came from: flower colour, nativity and
safety each carry a ``*_source`` field, growth carries none. The owner's YD7
(V4.11): give each a source, and a slow, expected and fast band where the
sources disagree, its sources named on the card.

**The source here is the USDA PLANTS database** (public domain, a US
government work): for many species it records *Growth Rate* (slow, moderate,
rapid), *Lifespan*, *Height at 20 Years* and *Height, Mature*, *Seedling Vigor*
and *Vegetative Spread Rate*. It does not record years to first flower, so for
a wildflower it is a check on our rate, not a number of years; for a tree or a
shrub, its height at 20 years against its mature height is a trajectory.

**Why ``--probe`` first.** The same rule ``fetch_flower_colour.py`` states:
*a URL asserted from memory that fetches the wrong dataset and parses
successfully is the failure hardest to notice.* The three addresses below are
the ones the PLANTS website itself reads, written from memory in a session
that could not reach them. ``--probe`` asks about four plants and prints what
came back, raw, and **writes nothing**; send its output to a session before
the full run. USDA's bulk *Advanced Search* export is not used: a real one
(V2.8x, the flower colours) came back with no characteristic columns at all.

1. ``--probe`` asks for four plants and prints, for each, the symbol it
   matched, the plant's id and every characteristic the USDA returned. Bur
   oak should read *Slow* growth and a long life, trembling aspen *Rapid* and
   a short one; big bluestem and saskatoon carry a growth rate too. If it
   prints errors, or nothing like that, send the output anyway.
2. With no options it asks about every plant in the catalogue: two requests a
   plant, about 850, one a second, so about fifteen minutes. It caches to
   ``data/fetched/growth_sources.json``; stop it any time (Ctrl+C) and the
   next run carries on with what is missing.
3. ``--compare`` reads that file, with no network, and prints each plant's
   growth as the catalogue has it beside the USDA's. **Send
   ``data/fetched/growth_sources.json`` to a session** either way: the session
   reads it before any number changes.

**A failure is not an absence**: a plant the USDA would not answer for is
asked again next run, never written down as having no data. A plant the USDA
does not list at all is written down as such, once.

``--checklist FILE``: the name-to-symbol list, if the download in step 1 is
refused. On the PLANTS website it is *Downloads* → *Complete PLANTS
Checklist*; save it anywhere and give its path.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
from typing import Callable, Optional

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)

OUT = os.path.join(_ROOT, "data", "fetched", "growth_sources.json")
CHECKLIST_CACHE = os.path.join(_ROOT, "data", "fetched", "usda_plantlst.txt")
PROBE_OUT = os.path.join(_ROOT, "data", "fetched", "growth_probe.txt")
MASTER = os.path.join(_ROOT, "data", "plants_master.json")

#: From memory, unverified from a session (see the docstring): the complete
#: checklist (symbol, synonym symbol, scientific name with author, …), one
#: plant's profile by symbol (its numeric ``Id``), and one plant's
#: characteristics by that id.
CHECKLIST_URL = ("https://plants.usda.gov/assets/docs/CompletePLANTSList/"
                 "plantlst.txt")
PROFILE_URL = "https://plantsservices.sc.egov.usda.gov/api/PlantProfile?symbol={}"
CHARACTERISTICS_URL = ("https://plantsservices.sc.egov.usda.gov/api/"
                       "PlantCharacteristics/{}")

SOURCE = "USDA, NRCS. The PLANTS Database (plants.usda.gov)"

PROBE = (("Quercus macrocarpa", "bur oak: Slow, a long life"),
         ("Populus tremuloides", "trembling aspen: Rapid, a short life"),
         ("Andropogon gerardi", "big bluestem: a growth rate"),
         ("Amelanchier alnifolia", "saskatoon: a growth rate"))

HOW_TO_GET_IT = (
    "Get it by hand: open https://plants.usda.gov in a browser, click "
    "Downloads in the blue bar at the top, download the Complete PLANTS "
    "Checklist, and run again with --checklist <the file>.")

#: The four plants' symbols, so the probe can try the USDA's plant service
#: even when the checklist cannot be had (the owner's second probe, V4.19:
#: the checklist address served the website's own page).
PROBE_SYMBOLS = {"quercus macrocarpa": "QUMA2",
                 "populus tremuloides": "POTR5",
                 "andropogon gerardi": "ANGE",
                 "andropogon gerardii": "ANGE",
                 "amelanchier alnifolia": "AMAL2"}

#: The characteristics the session reads first (all are kept, raw).
WANTED = ("Growth Rate", "Lifespan", "Height at 20 Years, Maximum (feet)",
          "Height, Mature (feet)", "Seedling Vigor", "Vegetative Spread Rate",
          "Growth Habit", "Active Growth Period", "Bloom Period")

PAUSE_S = 1.0


class FetchFailed(Exception):
    """The USDA did not answer as expected: ask again next run."""


class ChecklistUnreadable(Exception):
    """What came back, or what was given, is not the PLANTS checklist."""


# ── the network, one place ──────────────────────────────────────────────────

def accept_for(url: str) -> str:
    """Ask for JSON only from the JSON service. The checklist is a text file,
    and asking for it as JSON drew a 406 *Not Acceptable* (the owner's first
    probe, V4.19)."""
    return ("application/json" if "plantsservices." in url
            else "text/plain, */*")


def http_get(url: str, *, timeout: float = 30.0) -> bytes:
    from src.http_utils import _USER_AGENT
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT,
                                               "Accept": accept_for(url)})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise FetchFailed(f"{url}: {exc}") from exc


def get_json(url: str, get: Callable = http_get):
    body = get(url)
    try:
        return json.loads(body.decode("utf-8", "replace"))
    except ValueError as exc:
        start = body[:120].decode("utf-8", "replace").replace("\n", " ")
        raise FetchFailed(f"{url}: not JSON, it began {start!r}") from exc


# ── names ───────────────────────────────────────────────────────────────────

def binomial(name: str) -> str:
    """'Quercus macrocarpa Michx.' → 'quercus macrocarpa'; a hybrid's '×'
    read as 'x'; a genus alone as itself."""
    parts = (name or "").replace("×", "x ").split()
    if len(parts) >= 2 and parts[1] == "x" and len(parts) >= 3:
        parts = [parts[0], "x" + parts[2]]
    return " ".join(parts[:2]).lower()


def read_checklist(text: str) -> dict:
    """``{binomial: accepted symbol}`` from the complete checklist (a CSV with
    a header naming ``Symbol``, ``Synonym Symbol`` and ``Scientific Name with
    Author``). A synonym's row carries the accepted symbol in ``Symbol``, so
    a name the USDA files as a synonym still finds the accepted plant; an
    accepted name wins over a synonym of the same spelling."""
    head = text.lstrip()[:200].lower()
    if head.startswith("<") or "<html" in head:
        raise ChecklistUnreadable(
            "that is a web page, not the checklist (it began "
            f"{text.lstrip()[:40]!r})")
    reader = csv.DictReader(io.StringIO(text))
    fields = {(f or "").strip().lower(): f for f in reader.fieldnames or []}
    sym = fields.get("symbol")
    syn = fields.get("synonym symbol")
    name = next((fields[k] for k in fields if k.startswith("scientific name")),
                None)
    if not sym or not name:
        raise ChecklistUnreadable("it has no Symbol or Scientific Name "
                                  f"column; its columns are "
                                  f"{reader.fieldnames}")
    accepted, synonyms = {}, {}
    for row in reader:
        key = binomial(row.get(name) or "")
        code = (row.get(sym) or "").strip()
        if not key or not code:
            continue
        if syn and (row.get(syn) or "").strip():
            synonyms.setdefault(key, code)
        else:
            accepted.setdefault(key, code)
    return {**synonyms, **accepted}


def checklist(path: Optional[str] = None, get: Callable = http_get) -> dict:
    """The checklist: ``path`` if given (kept as the cached copy once it
    reads), else the cached copy, else fetched. **Nothing is cached until it
    reads as a checklist**, and a cached copy that does not read is thrown
    away: the first real run cached the website's own page."""
    if path:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
        symbols = read_checklist(text)
        _keep(text)
        return symbols
    if os.path.exists(CHECKLIST_CACHE):
        with open(CHECKLIST_CACHE, encoding="utf-8", errors="replace") as f:
            try:
                return read_checklist(f.read())
            except ChecklistUnreadable:
                pass
        os.remove(CHECKLIST_CACHE)
    text = get(CHECKLIST_URL).decode("utf-8", "replace")
    symbols = read_checklist(text)
    _keep(text)
    return symbols


def _keep(text: str) -> None:
    os.makedirs(os.path.dirname(CHECKLIST_CACHE), exist_ok=True)
    with open(CHECKLIST_CACHE, "w", encoding="utf-8") as f:
        f.write(text)


# ── one plant ───────────────────────────────────────────────────────────────

def characteristics_of(raw) -> list:
    """``[[name, value], …]`` from the characteristics answer, whatever of
    its likely shapes it came in (a list of objects naming a characteristic
    and its value). ``[]`` for a plant with none recorded.

    **Each pair once.** The owner's third probe: big bluestem came back as
    790 rows, its 79 characteristics about ten times over (one set for each
    of the USDA's records of it, its cultivars by the look of it), with the
    mature height running from 6.0 to 7.0 ft between them. A value repeated
    is kept once; values that differ are all kept, in the order they came,
    since a spread like that is a range (P9), not a duplicate."""
    rows = raw if isinstance(raw, list) else (
        (raw or {}).get("Characteristics") or (raw or {}).get("characteristics")
        or [])
    out = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        low = {k.lower(): v for k, v in r.items()}
        name = next((low[k] for k in ("plantcharacteristicname",
                                      "characteristicname", "name")
                     if low.get(k)), None)
        value = next((low[k] for k in ("plantcharacteristicvalue",
                                       "characteristicvalue", "value")
                      if low.get(k) not in (None, "")), None)
        pair = [str(name).strip(), str(value).strip()] if (
            name and value is not None) else None
        if pair and pair not in out:
            out.append(pair)
    return out


def raw_rows(raw) -> list:
    rows = raw if isinstance(raw, list) else (
        (raw or {}).get("Characteristics") or (raw or {}).get("characteristics")
        or [])
    return [r for r in rows if isinstance(r, dict)]


def symbol_for(scientific: str, symbols: dict) -> Optional[str]:
    """The name as given, else the same epithet ending in *-ii* for *-i* or
    the other way round: an old orthographic variant the checklist does not
    list as a synonym (the owner's fourth probe: our *Andropogon gerardi* is
    the USDA's *gerardii*; ten of the catalogue's names end that way)."""
    key = binomial(scientific)
    if key in symbols:
        return symbols[key]
    parts = key.split()
    if len(parts) == 2 and parts[1].endswith("i"):
        alt = parts[1][:-1] if parts[1].endswith("ii") else parts[1] + "i"
        return symbols.get(f"{parts[0]} {alt}")
    return None


def ask(scientific: str, symbols: dict, get: Callable = http_get) -> dict:
    """One plant's record: ``{"status": "ok", "symbol", "id",
    "characteristics"}``, or ``{"status": "not_in_usda"}`` when the checklist
    has no such name. Raises :class:`FetchFailed` when the USDA does not
    answer, so nothing is written for it."""
    symbol = symbol_for(scientific, symbols)
    if not symbol:
        return {"status": "not_in_usda"}
    profile = get_json(PROFILE_URL.format(symbol), get)
    pid = (profile or {}).get("Id") if isinstance(profile, dict) else None
    if pid is None:
        raise FetchFailed(f"{symbol}: the profile has no Id; its keys are "
                          f"{sorted((profile or {}).keys())[:12]}")
    time.sleep(PAUSE_S if get is http_get else 0)
    raw = get_json(CHARACTERISTICS_URL.format(pid), get)
    rows = raw_rows(raw)
    wild = [r for r in rows if not str(r.get("CultivarName") or "").strip()]
    cultivars = sorted({str(r.get("CultivarName")).strip() for r in rows
                        if str(r.get("CultivarName") or "").strip()})
    return {"status": "ok", "symbol": symbol, "id": pid,
            "rows": len(rows),
            # what one row holds, to learn which field tells the records
            # apart (a cultivar's name, if that is what they are)
            "row_keys": sorted(rows[0].keys()) if rows else [],
            # the species itself where the USDA has it: a cultivar's rows
            # are kept apart (the owner's fourth probe showed the field)
            "cultivars": cultivars,
            "wild": bool(wild),
            "characteristics": characteristics_of(wild or rows),
            "cultivar_characteristics": (characteristics_of(
                [r for r in rows if r not in wild]) if wild and cultivars
                else [])}


# ── the cache ───────────────────────────────────────────────────────────────

def load(path: str = OUT) -> dict:
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {"source": SOURCE, "plants": {}}


def save(blob: dict, path: str = OUT) -> None:
    blob["fetched"] = dt.date.today().isoformat()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(blob, f, indent=1, ensure_ascii=False, sort_keys=True)
    os.replace(tmp, path)


def catalogue() -> list:
    with open(MASTER, encoding="utf-8") as f:
        rows = json.load(f)
    return sorted({r["scientific_name"] for r in rows if r.get("scientific_name")})


def run(names: list, symbols: dict, blob: dict, *, get: Callable = http_get,
        save_every: int = 10, out: str = OUT, say=print) -> dict:
    """Ask for every name not yet answered; ``{"asked", "failed"}``."""
    plants = blob.setdefault("plants", {})
    todo = [n for n in names if n not in plants]
    asked = failed = 0
    for i, name in enumerate(todo, 1):
        try:
            plants[name] = ask(name, symbols, get)
            asked += 1
        except FetchFailed as exc:
            failed += 1
            say(f"  could not ask about {name}: {exc}")
        if i % save_every == 0:
            save(blob, out)
            say(f"  {i} of {len(todo)} asked")
        if get is http_get:
            time.sleep(PAUSE_S)
    save(blob, out)
    return {"asked": asked, "failed": failed}


# ── what to say ─────────────────────────────────────────────────────────────

def probe(symbols: dict, get: Callable = http_get, say=print,
          out: Optional[str] = None) -> int:
    """Four plants, the growth characteristics first and the rest counted.
    Everything, every characteristic included, also goes to ``out``
    (``data/fetched/growth_probe.txt``) to send instead of screenshots."""
    out = out or PROBE_OUT
    full = []

    def both(line, short=True):
        full.append(line)
        if short:
            say(line)
    bad = 0
    for name, expect in PROBE:
        both(f"\n{name}  (expected: {expect})")
        try:
            got = ask(name, symbols, get)
        except FetchFailed as exc:
            both(f"  FAILED: {exc}")
            bad += 1
            continue
        if got["status"] != "ok":
            both(f"  {got['status']}")
            bad += 1
            continue
        both(f"  symbol {got['symbol']}, id {got['id']}, {got['rows']} rows, "
             f"{len(got['characteristics'])} distinct")
        both(f"  one row holds: {', '.join(got['row_keys'])}")
        for k in WANTED:
            v = value(got, k)
            if v:
                both(f"    {k}: {v}")
        rest = [kv for kv in got["characteristics"] if kv[0] not in WANTED]
        both(f"    … and {len(rest)} more, in the file")
        for k, v in rest:
            both(f"      {k}: {v}", short=False)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(full) + "\n")
    say(f"\nThe whole of it is in {os.path.relpath(out, _ROOT)}: send that "
        "file to a session. No growth data was written.")
    return 1 if bad == len(PROBE) else 0


def values(record: dict, name: str) -> list:
    return [v for k, v in (record or {}).get("characteristics") or []
            if k.lower() == name.lower()]


def value(record: dict, name: str) -> str:
    """Every value the USDA gave, ``6.0/6.5/7.0`` where its records differ."""
    return "/".join(values(record, name))


def compare(blob: dict, say=print) -> int:
    with open(MASTER, encoding="utf-8") as f:
        rows = json.load(f)
    plants = blob.get("plants") or {}
    say(f"{'plant':34s} {'ours':24s} USDA")
    counts = {"ok": 0, "not_in_usda": 0, "no rate": 0, "missing": 0}
    for r in sorted(rows, key=lambda r: r.get("scientific_name") or ""):
        rec = plants.get(r.get("scientific_name"))
        if rec is None:
            counts["missing"] += 1
            continue
        counts[rec.get("status", "ok")] = counts.get(rec.get("status"), 0) + 1
        rate = value(rec, "Growth Rate")
        if rec.get("status") == "ok" and not rate:
            counts["no rate"] += 1
        ours = (f"{r.get('growth_rate')}, {r.get('years_to_maturity')} y, "
                f"{r.get('growth_curve')}")
        usda = ", ".join(x for x in (
            rate and f"rate {rate}",
            value(rec, "Lifespan") and f"life {value(rec, 'Lifespan')}",
            value(rec, "Height at 20 Years, Maximum (feet)")
            and f"20 y {value(rec, 'Height at 20 Years, Maximum (feet)')} ft",
            value(rec, "Height, Mature (feet)")
            and f"mature {value(rec, 'Height, Mature (feet)')} ft") if x)
        say(f"{(r.get('scientific_name') or '')[:34]:34s} {ours[:24]:24s} "
            f"{usda or rec.get('status')}")
    say(f"\n{counts['ok']} found ({counts['no rate']} of them without a growth "
        f"rate), {counts['not_in_usda']} not in the USDA's list, "
        f"{counts['missing']} not asked yet.")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--probe", action="store_true",
                    help="ask about four plants, print, write nothing")
    ap.add_argument("--compare", action="store_true",
                    help="print ours beside the USDA's, from the cache")
    ap.add_argument("--checklist", metavar="FILE",
                    help="the Complete PLANTS Checklist, downloaded by hand")
    args = ap.parse_args(argv)
    if args.compare:
        return compare(load())
    try:
        symbols = checklist(args.checklist)
        print(f"The checklist names {len(symbols):,} plants.")
    except (FetchFailed, ChecklistUnreadable) as exc:
        where = args.checklist or CHECKLIST_URL
        print(f"The checklist could not be read from {where}: {exc}\n"
              f"{HOW_TO_GET_IT}")
        if not args.probe:
            return 1
        print("The probe goes on with the four plants' symbols, to try "
              "the plant service on its own.")
        symbols = PROBE_SYMBOLS
    if args.probe:
        return probe(symbols)
    names = catalogue()
    blob = load()
    print(f"{len(names)} plants in the catalogue, "
          f"{len([n for n in names if n in blob.get('plants', {})])} "
          "already asked.")
    try:
        got = run(names, symbols, blob)
    except KeyboardInterrupt:
        save(blob)
        print("\nStopped; what was asked is kept. Run again to carry on.")
        return 0
    print(f"\nAsked {got['asked']}, could not ask {got['failed']} "
          "(asked again next run). Saved to data/fetched/growth_sources.json.")
    print("Now: python scripts/fetch_growth_sources.py --compare, and send "
          "the json file to a session.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
