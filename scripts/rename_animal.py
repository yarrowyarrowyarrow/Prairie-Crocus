#!/usr/bin/env python3
"""
scripts/rename_animal.py — file an animal under another scientific name
(V4.07, F333; docs/plans/V4.07-the-birds-checked.md).

**Reports by default. Applies nothing without --apply.**

    python scripts/rename_animal.py "Argynnis hydaspe" "Speyeria hydaspe"
    python scripts/rename_animal.py "Argynnis hydaspe" "Speyeria hydaspe" --apply --authority "the owner, V4.07"

An animal's scientific name is the key everything about it joins by: its plant
edges (``plant_fauna_master.json`` names the animal by it), its butterfly, bee
and bird attributes, its records near each region pack, and the caches the
fetch scripts carry on from. A row renamed in ``fauna_master.json`` alone keeps
its card and quietly loses its edges, its flight season and its "recorded near
you". Plants have ``rename_taxon.py`` and ``remove_taxon.py``; animals had
nothing until the catalogue was found holding the Aphrodite and Mormon
Fritillaries twice, under *Speyeria* and under *Argynnis* (F333).

**A rename or a merge, by what the catalogue holds.** When the new name is not
in the catalogue, the row and everything keyed by its name move to it. When it
is, the two rows are one animal (GBIF counted both fritillaries' records alike,
to the record) and the old one is merged in:

* the catalogue row keeps its own values and takes what only the old row had
  (the Aphrodite's photograph and provinces were on its *Argynnis* row);
* the edges are re-pointed, and a claim the new name already makes absorbs
  the old one's, sources unioned (``remove_taxon.absorb``, V2.82's rule);
* an attribute row, a cached count or a photograph the new name already has is
  kept, and the old name's dropped.

The catalogue row and every moved edge say so (``renamed_from``), as
``rename_taxon.py`` does for a plant: the records filed here arrived under
another name, and nobody should need the commit log to find that out.
``tests/test_rename_animal.py`` holds that a name re-filed this way never comes
back into the catalogue. Each pack's ``animal_records.json`` is derived from
the catalogue and the two count caches, so it is re-derived, never edited.

What it leaves alone: the GloBI candidate files and ``curate_new_fauna.py``'s
tables, which record what a source said under the source's own name; and a
person's Learn-mode ledger (``discovered_species``), which keeps the old name,
so someone who had found the *Argynnis* row finds the *Speyeria* one afresh.

A schema bump has to follow (``src/db/plants.py``), or installs never see it.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from remove_taxon import absorb  # noqa: E402  V2.82: one row per claim

DATA = os.path.join(ROOT, "data")
FAUNA = "fauna_master.json"
EDGES = "plant_fauna_master.json"
#: One row per animal, by ``scientific_name``.
ATTRIBUTES = ("lepidoptera_attributes_master.json", "bee_attributes_master.json",
              "bird_morphology_master.json", "bird_seasons_master.json")
#: The caches the packs' records are derived from: GBIF's count within each
#: pack's circle, and across its province.
NEAR = os.path.join("fetched", "animals_near.json")
NATIVITY = os.path.join("fetched", "fauna_nativity.json")
PHOTOS = os.path.join("fetched", "animal_photos.json")


# ── Reading and writing a file in its own layout ────────────────────────────

def _inline_numbers(text: str) -> str:
    """A list of plain integers on one line, as ``bird_seasons_master.json``
    writes its months."""
    return re.sub(r"\[\n\s+(-?\d+(?:,\n\s+-?\d+)*)\n\s*\]",
                  lambda m: "[" + ", ".join(re.split(r",\n\s+", m.group(1)))
                  + "]", text)


def _layouts(raw: str):
    m = re.match(r"[\[{]\n( +)", raw)
    width = len(m.group(1)) if m else None
    for inline in (False, True):
        for ascii_only in (False, True):
            for end in ("\n", ""):
                yield width, ascii_only, end, inline


def _dump(data, layout) -> str:
    width, ascii_only, end, inline = layout[:4]
    text = json.dumps(data, indent=width, ensure_ascii=ascii_only) + end
    return _inline_numbers(text) if inline else text


def read(path: str):
    """``(data, layout)``: the file's contents and the one way of writing them
    that gives back its own text, line endings and all (a cache fetched on
    the owner's Windows PC ends its lines CRLF). Raises ``SystemExit`` for a
    file no layout here reproduces: rewriting it would reformat every line."""
    with open(path, encoding="utf-8", newline="") as fh:
        raw = fh.read()
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n") if crlf else raw
    data = json.loads(text)
    for layout in _layouts(text):
        if _dump(data, layout) == text:
            return data, (*layout, crlf)
    raise SystemExit(f"{path}: cannot write it back in its own layout; "
                     "nothing written")


def write(path: str, data, layout) -> None:
    text = _dump(data, layout)
    if layout[4:] and layout[4]:
        text = text.replace("\n", "\r\n")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


# ── The change ──────────────────────────────────────────────────────────────

def _also(row: dict, old: str) -> None:
    """Add ``old`` to the row's ``renamed_from``; a second rename keeps the
    first (V2.82)."""
    names = [t.strip() for t in (row.get("renamed_from") or "").split(",")
             if t.strip()]
    row["renamed_from"] = ", ".join(dict.fromkeys([*names, old]))


def _take(keep: dict, other: dict) -> list:
    """Fill ``keep``'s missing or empty fields from ``other``; the fields
    taken."""
    taken = []
    for k, v in other.items():
        if k in ("scientific_name", "common_name", "renamed_from"):
            continue
        if keep.get(k) in (None, "", [], {}) and v not in (None, "", [], {}):
            keep[k] = v
            taken.append(k)
    return taken


def _rekey(d: dict, old: str, new: str) -> str:
    """Move ``d[old]`` to ``d[new]``, keeping an alphabetical dict so; or
    drop it when ``new`` has one. What happened, or ``""``."""
    if old not in d:
        return ""
    value = d.pop(old)
    if new in d:
        return "dropped (the new name has its own)"
    was_sorted = list(d) == sorted(d)
    d[new] = value
    if was_sorted:
        items = sorted(d.items())
        d.clear()
        d.update(items)
    return "moved"


def refile(data_dir: str, old: str, new: str, authority: str = "") -> tuple:
    """``(changes, report)``: ``{path: (data, layout)}`` for every file the
    change touches, and what it does to each, in words. Writes nothing."""
    changes, report = {}, []
    path = os.path.join(data_dir, FAUNA)
    rows, layout = read(path)
    olds = [r for r in rows if r.get("scientific_name") == old]
    news = [r for r in rows if r.get("scientific_name") == new]
    if len(olds) != 1:
        raise SystemExit(f"{old}: {len(olds)} rows in {FAUNA}, not one")
    if len(news) > 1:
        raise SystemExit(f"{new}: {len(news)} rows in {FAUNA}")
    row = olds[0]
    if news:
        keep = news[0]
        taken = _take(keep, row)
        rows.remove(row)
        report.append(f"{FAUNA}: merged into {new} ({keep.get('common_name')})"
                      + (f", taking {', '.join(taken)}" if taken else ""))
    else:
        keep = row
        keep["scientific_name"] = new
        if keep.get("common_name") == old:
            keep["common_name"] = new
        report.append(f"{FAUNA}: renamed")
    _also(keep, old)
    if authority:
        keep["renamed_authority"] = authority
        keep["renamed_on"] = date.today().isoformat()
    changes[path] = (rows, layout)

    path = os.path.join(data_dir, EDGES)
    edges, layout = read(path)
    claim = (lambda e: ((e.get("plant") or "").strip().lower(),
                        (e.get("fauna") or "").strip(),
                        e.get("relationship") or ""))
    made = {claim(e): e for e in edges
            if isinstance(e, dict) and e.get("fauna") == new}
    out, moved, absorbed = [], 0, 0
    for e in edges:
        if not (isinstance(e, dict) and e.get("fauna") == old):
            out.append(e)
            continue
        e = dict(e, fauna=new)
        _also(e, old)
        if claim(e) in made:
            there = made[claim(e)]
            had = there.get("renamed_from")
            absorb(there, e)                 # sources unioned, notes kept
            if had:
                there["renamed_from"] = had
            _also(there, old)
            absorbed += 1
            continue
        made[claim(e)] = e
        out.append(e)
        moved += 1
    if moved or absorbed:
        changes[path] = (out, layout)
        report.append(f"{EDGES}: {moved} edges re-pointed"
                      + (f", {absorbed} absorbed into a claim {new} already "
                         "makes" if absorbed else ""))

    for name in ATTRIBUTES:
        path = os.path.join(data_dir, name)
        if not os.path.exists(path):
            continue
        rows, layout = read(path)
        mine = [r for r in rows if isinstance(r, dict)
                and r.get("scientific_name") == old]
        if not mine:
            continue
        theirs = [r for r in rows if isinstance(r, dict)
                  and r.get("scientific_name") == new]
        if theirs:
            taken = _take(theirs[0], mine[0])
            for r in mine:
                rows.remove(r)
            report.append(f"{name}: kept {new}'s row"
                          + (f", taking {', '.join(taken)}" if taken
                             else "; the old one dropped"))
        else:
            for r in mine:
                r["scientific_name"] = new
                if r.get("common_name") == old:
                    r["common_name"] = new
            report.append(f"{name}: renamed")
        changes[path] = (rows, layout)

    path = os.path.join(data_dir, NEAR)
    if os.path.exists(path):
        blob, layout = read(path)
        said = {k: _rekey(p.get("animals") or {}, old, new)
                for k, p in (blob.get("packs") or {}).items()}
        if any(said.values()):
            changes[path] = (blob, layout)
            report.append(f"{NEAR}: " + "; ".join(
                f"{k} {v}" for k, v in said.items() if v))
    path = os.path.join(data_dir, NATIVITY)
    if os.path.exists(path):
        blob, layout = read(path)
        said = _rekey(blob, old, new)
        if said:
            changes[path] = (blob, layout)
            report.append(f"{NATIVITY}: {said}")
    path = os.path.join(data_dir, PHOTOS)
    if os.path.exists(path):
        blob, layout = read(path)
        photos, none = blob.get("photos") or {}, blob.get("none") or []
        said = _rekey(photos, old, new)
        if old in none:
            none.remove(old)
            said = said or "moved"
            if new not in photos and new not in none:
                none.append(new)
        if new in photos and new in none:
            none.remove(new)
        if said:
            changes[path] = (blob, layout)
            report.append(f"{PHOTOS}: {said}")
    return changes, report


def derive_packs() -> int:
    """Each pack's ``animal_records.json``, derived again from the catalogue
    and the two caches (``derive_animals_here.py --write``)."""
    import derive_animals_here                               # noqa: PLC0415
    return derive_animals_here.main(["--write"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("old", help="the scientific name the catalogue has now")
    ap.add_argument("new", help="the one to file the animal under")
    ap.add_argument("--apply", action="store_true", help="write the change")
    ap.add_argument("--authority", default="",
                    help="who or what says so; --apply needs it")
    args = ap.parse_args(argv)
    if args.apply and not args.authority.strip():
        raise SystemExit("--apply needs --authority: a rename with no source "
                         "recorded is one the next data pass will undo.")
    changes, report = refile(DATA, args.old, args.new, args.authority.strip())
    print(f"{args.old} -> {args.new}")
    for line in report:
        print(f"  {line}")
    if not args.apply:
        print("\nNothing written: run again with --apply --authority \"...\".")
        return 0
    for path, (data, layout) in changes.items():
        write(path, data, layout)
    print(f"\nWrote {len(changes)} files. The packs' records follow:")
    derive_packs()
    print("\nNow bump _SCHEMA_VERSION in src/db/plants.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
