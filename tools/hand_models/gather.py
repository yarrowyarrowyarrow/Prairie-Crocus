#!/usr/bin/env python3
"""
tools/hand_models/gather.py — bring home the shots rows that people made apart.

    python tools/hand_models/gather.py SCRATCH/grasses SCRATCH/sedges …
    python tools/hand_models/gather.py --dry SCRATCH/grasses

Each folder is one ``brief.py`` wrote and a maker finished: its ``shots.json``
rows are checked and written into the shared ``shots.json`` beside this file,
one row a line as that file is kept, a row of the same name replaced.

A row is refused, and then nothing at all is written, when: no model is
registered for its plant; it holds a field the tools do not read; ``year``
names a picture the row does not take (``m9_close`` needs month 9 in ``also``
with ``close``, or 9 to be its flowering month); a picture ``year`` names is
not in the folder's ``after/``; ``refs`` is not a list of at most five
photograph ids. ``--dry`` checks and writes nothing.

Why (V4.55): with several families made at once, each maker writes a shots
file of its own (``HAND_SHOTS``, see brief.py) and never the shared one.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))

FIELDS = {"focus", "close", "head", "nth", "up", "flower", "also", "year", "refs"}
VIEWS = {"close", "whole", "far", "high", "above", "leaf"}


def taken(row: dict, flower: int) -> set:
    """Every picture a row takes, as ``m<month>_<view>``."""
    out = {f"m{flower}_{view}" for view in ("close", "whole", "far")}
    for month, views in (row.get("also") or {}).items():
        out |= {f"m{int(month)}_{view}" for view in views}
    return out


def faults(sci: str, row: dict, catalogue: dict, models: dict, after: Path) -> list:
    """What is wrong with one row; empty when it may go home."""
    import model_references as mr
    import shoot
    if sci not in catalogue:
        return ["not in the catalogue"]
    out = []
    if " ".join(sci.split()[:2]).lower() not in models:
        out.append("no model is registered for it")
    extra = set(row) - FIELDS
    if extra:
        out.append("fields the tools do not read: " + ", ".join(sorted(extra)))
    for month, views in (row.get("also") or {}).items():
        if not str(month).isdigit() or not 1 <= int(month) <= 12 or set(views) - VIEWS:
            out.append(f"'also' {month}: {views} is not a month and views of {sorted(VIEWS)}")
    if out:
        return out
    flower = shoot.flower_month(catalogue[sci], row)
    has, slug = taken(row, flower), mr.slug(sci)
    for entry in row.get("year") or []:
        if len(entry) != 2 or entry[0] not in has:
            out.append(f"'year' names {entry[0] if entry else entry}, which the row does not take")
        elif not (after / f"{slug}_{entry[0]}.jpg").exists():
            out.append(f"'year' names {entry[0]}, and {after.name}/{slug}_{entry[0]}.jpg is not there")
    refs = row.get("refs") or []
    if len(refs) > 5 or any(not isinstance(r, int) for r in refs):
        out.append("'refs' is not at most five photograph ids (numbers)")
    return out


def write(shared: Path, rows: dict) -> None:
    """The shared file, one row a line, in the order its rows came."""
    body = ",\n".join(f" {json.dumps(name)}: {json.dumps(row, ensure_ascii=False)}" for name, row in rows.items())
    shared.write_text("{\n" + body + "\n}\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--dry", action="store_true", help="check, and write nothing")
    args = ap.parse_args(argv)
    from tests import test_hand_models as t
    catalogue = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    models, shared = t._models(), HERE / "shots.json"
    rows, wrong, new = json.loads(shared.read_text(encoding="utf-8")), 0, []
    for folder in map(Path, args.folders):
        for sci, row in json.loads((folder / "shots.json").read_text(encoding="utf-8")).items():
            said = faults(sci, row, catalogue, models, folder / "after")
            for line in said:
                wrong += 1
                print(f"REFUSED  {sci}: {line}")
            if not said:
                new.append(sci)
                rows[sci] = row
    if wrong:
        print(f"{wrong} things wrong: nothing written")
        return 1
    if not args.dry:
        write(shared, rows)
    print(f"{len(new)} rows {'would go' if args.dry else 'written'} into {shared.relative_to(ROOT)}: " + ", ".join(new))
    return 0


if __name__ == "__main__":
    sys.exit(main())
