#!/usr/bin/env python3
"""
tools/hand_models/brief.py — what whoever makes a family of plants by hand
needs to know of each plant, in one file, with a shots file of their own.

    python tools/hand_models/brief.py PICKS.json OUT "Elymus canadensis" "Festuca hallii" …

Writes ``OUT/brief.json``: for each plant its key, its grown height and width
as the viewer will draw it, the months the scene gives it, the catalogue's
facts a model reads, how likely it is to be planted, and, where the owner
reviewed it on the reference page, the owner's note word for word, the parts
ticked as most wrong and the colours clicked on the photographs. And
``OUT/shots.json``: a row a plant, for its maker to finish. A plant that is
made already (its kin are to be added to its chunk) may be named too: the
brief marks it ``made`` and its row is the shared file's own.

Why a shots file apart (V4.55): several families are made at once, each by its
own agent, and one shared ``shots.json`` written by all of them is a file each
would overwrite. ``HAND_SHOTS=OUT/shots.json`` points check.py and shoot.py at
this one, and ``gather.py`` brings the finished rows home.

``PICKS.json`` is the reference page's ``picks`` collection as a session reads
it (``tools/flower_refs/README.md``). A plant the owner has not reviewed gets
``owner_reviewed: false`` and no note: it is made from the photographs
``refs.py`` offers and the catalogue alone. Reads the catalogue and nothing
else; reaches no network.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tools" / "flower_refs"))
sys.path.insert(0, str(HERE))

#: The catalogue's fields a model is read from. Nothing of a plant's uses.
FACTS = ("common_name", "plant_type", "mature_height_m", "bloom_period", "fruit_period",
         "flower_color", "flower_colours", "flower_form", "flower_arch", "flower_diameter_cm",
         "flower_center_color", "flowering_stems", "leaf_color", "leaf_shape", "leaf_size_cm",
         "leaf_arrangement", "leaf_surface", "stem_leaf_nodes", "growth_form",
         "inflorescence_form", "deciduous_evergreen", "fall_color", "head_width_cm",
         "fruit_color", "fruit_form", "bark_class", "bark_color", "crown_form", "habit")


def key_of(sci: str) -> str:
    """``Arctostaphylos uva-ursi var. x`` -> ``arctostaphylos uva-ursi``: a model's key."""
    return " ".join(sci.split()[:2]).lower()


def plant(sci: str, row: dict, pick: dict | None, likely: dict) -> tuple:
    """(what the brief says of one plant, its first shots row)."""
    import model_references as mr
    when = mr.months(row)
    month = when.get("flower", when["main"])
    subject = mr._subject(mr.scene_for(row, 0, month), row)
    how = likely.get(sci) or {}
    said = {
        "scientific_name": sci, "common_name": row["common_name"], "key": key_of(sci),
        "planted": (f"{how['tier']} likely, in {round(100 * how.get('share', 0))}% of Plan My Yard's test plans"
                    if how else "not on the region's list"),
        "grown_height_m": subject.get("mature_height_m") or subject.get("height_m"),
        "grown_width_m": round(float(subject.get("mature_canopy_m") or subject.get("canopy_m")), 3),
        "months_the_viewer_gives_it": {k: subject.get(k) for k in
                                       ("bloom_start", "bloom_end", "fruit_start", "fruit_end")},
        "foliage_type": subject.get("foliage_type"),
        "catalogue": {k: row[k] for k in FACTS if row.get(k) not in (None, "")},
        "owner_reviewed": bool(pick), "owner_starred": bool((pick or {}).get("star")),
        "owner_note_word_for_word": (pick or {}).get("note") or None,
        "owner_ticked_as_most_wrong": (pick or {}).get("wrong") or [],
        "owner_clicked_colours": {part: got.get("hex") for part, got in ((pick or {}).get("colours") or {}).items()},
    }
    return said, {"focus": 0.9, "flower": month}


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) < 3:
        print(__doc__)
        return 2
    import likely
    picks = {r["data"]["sci"]: r["data"] for r in json.loads(Path(argv[0]).read_text(encoding="utf-8"))}
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    out, names = Path(argv[1]), argv[2:]
    unknown = [n for n in names if n not in rows]
    if unknown:
        print("not in the catalogue: " + ", ".join(unknown))
        return 1
    out.mkdir(parents=True, exist_ok=True)
    groups, plants, shots = likely.groups(), [], {}
    shared = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))
    for sci in names:
        said, row = plant(sci, rows[sci], picks.get(sci), groups)
        said["made"] = sci in shared
        plants.append(said)
        shots[sci] = shared.get(sci) or row
    (out / "brief.json").write_text(json.dumps(
        {"scratch": str(out), "made_already": [q["scientific_name"] for q in plants if q["made"]],
         "plants": plants}, indent=1, ensure_ascii=False), encoding="utf-8")
    kept = out / "shots.json"
    if kept.exists():          # a second run keeps what its maker has finished
        shots.update({sci: row for sci, row in json.loads(kept.read_text(encoding="utf-8")).items()
                      if sci in shots})
    kept.write_text(json.dumps(shots, indent=1), encoding="utf-8")
    for said in plants:
        print(f"  {said['scientific_name']:<34} {said['grown_height_m']} m x {said['grown_width_m']} m"
              f"  {'reviewed' if said['owner_reviewed'] else 'not reviewed'}  ({said['planted']})"
              + ("  MADE ALREADY" if said["made"] else ""))
    print(f"wrote {out / 'brief.json'} and {kept}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
