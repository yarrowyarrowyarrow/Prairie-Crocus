#!/usr/bin/env python3
"""
tools/flower_refs/build.py — the page the owner picks each plant's reference
photographs on (V4.35; every native and every part in one pass, V4.36;
docs/plans/V4.36-one-pass-over-every-plant.md).

    python scripts/model_references.py fetch              # the photographs, once
    python scripts/model_references.py render             # the models, as they are now
    python tools/flower_refs/closeups.py                  # and close, in flower and in fruit
    python tools/flower_refs/build.py                     # → data/fetched/flower_refs/

It writes a folder a session publishes as an artifact (README.md beside this
file says how, and how the picks come back):

* ``index.html``: the page, copied from here;
* ``plants.json``: one record a line for every native of the region: its
  names, **the parts it has to be drawn from** (:func:`parts_for`: one
  flower, the cluster, its fruit, a leaf, its bark, the whole plant, winter,
  by the kind of plant it is), what the catalogue records of each, what the
  last reading of its model said, and its photographs (in flower, in fruit,
  its leaves and the whole plant, in winter), each with its credit, the
  observation it came from, and the parts an earlier reading chose it for;
  and since V4.46 (F390) ``planted``, how likely it is to be planted in the
  region (``likely.py``: its group, its share of Plan My Yard's test plans and
  the signals in words), which the page orders and filters by;
* ``p/<plant>.jpg``: one sheet a plant, a grid of square cells: first the 3D
  model as it is drawn now, then the photographs in ``plants.json``'s order.

An artifact's page cannot load a picture from another site, so the
photographs travel with it, small: a cell is CELL pixels. Each is CC0, CC BY
or CC BY-SA and keeps its credit on the page; the observation's link opens
the full photograph on iNaturalist. Nothing here ships in the app.

**A plant's id (:func:`slug`) and a part's key are what the picks are saved
under**: neither may change (``tests/test_flower_refs.py``).
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

REFS = ROOT / "data" / "fetched" / "model_refs"
OUT = ROOT / "data" / "fetched" / "flower_refs"
HERE = Path(__file__).resolve().parent

CELL = 400          # pixels a cell of a sheet
COLS = 4
QUALITY = 74
#: The kinds of photograph offered, in the page's order, and the most of each.
GROUPS = (("flower", 6), ("chosen", 3), ("now", 1), ("fruit", 4), ("plant", 4), ("winter", 3))

#: Every part a photograph can be a reference for. The keys are the fields a
#: plant's picks are saved under: add one, never rename one.
PART_KEYS = ("flower", "side", "cluster", "fruit", "leaf", "bark", "plant", "winter")
GRAMINOIDS = ("grass", "sedge", "rush")
WOODY = ("tree", "shrub", "vine")
#: What an earlier reading filed a reference under (model_review.json's
#: ``refs``), as a part here.
REVIEW_PART = {"flower": "flower", "habit": "plant", "fruit": "fruit", "leaf": "leaf",
               "winter": "winter", "bark": "bark"}

#: What the catalogue records, as the page shows it: by the part it is of.
RECORDED = (
    ("flower", ("flower_arch", "petal_count", "petal_shape", "flower_symmetry", "flower_color",
                "flower_center_color", "flower_diameter_cm", "florets_per_head", "bloom_period")),
    ("head", ("inflorescence_form", "head_length_cm", "head_color", "head_attitude")),
    ("fruit", ("fruit_form", "fruit_color", "fruit_period")),
    ("leaf", ("leaf_shape", "leaf_size_cm", "leaf_color", "fall_color")),
    ("bark", ("bark_texture", "bark_color")),
    ("plant", ("mature_height_m",)),
)


def slug(sci: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", sci.lower()).strip("_")


def kind_of(row: dict) -> str:
    """``gram`` (a grass, sedge or rush), ``woody``, ``herb`` (it has a
    recorded flower), or ``other`` (a fern, a horsetail, a duckweed)."""
    t = row.get("plant_type")
    if t in GRAMINOIDS:
        return "gram"
    if t in WOODY:
        return "woody"
    return "herb" if row.get("flower_arch") else "other"


def parts_for(row: dict, groups: set) -> list:
    """The parts this plant is drawn from, as ``[key, the page's words]`` in
    the order the page asks for them. By the kind of plant, and by what there
    is a photograph of: nobody is asked for a winter picture of a plant that
    has none. ``groups``: the kinds of photograph it has."""
    kind, flowers = kind_of(row), bool(row.get("flower_arch"))
    fruity = "fruit" in groups or bool(row.get("fruit_period"))
    if kind == "gram":
        parts = [["cluster", "Seed head"], ["leaf", "Blades"], ["plant", "Whole plant"]]
    elif kind == "woody" and not flowers:
        parts = [["fruit", "Cones or fruit"], ["leaf", "Needles or leaves"],
                 ["bark", "Bark"], ["plant", "Whole plant"]]
    elif kind == "woody":
        parts = [["flower", "One flower"], ["side", "Side or back"], ["cluster", "The cluster"],
                 ["fruit", "Fruit"], ["leaf", "Leaf"], ["bark", "Bark"], ["plant", "Whole plant"]]
    elif kind == "herb":
        parts = [["flower", "One flower"], ["side", "Side or back"], ["cluster", "The cluster"]]
        if fruity:
            parts.append(["fruit", "Fruit or seed"])
        parts += [["leaf", "Leaf"], ["plant", "Whole plant"]]
    else:
        parts = [["leaf", "Leaf or frond"], ["plant", "Whole plant"]]
        if fruity:
            parts.insert(0, ["fruit", "Fruit or spores"])
    if "winter" in groups:
        parts.append(["winter", "Winter"])
    return parts


def _photo_id(photo: dict) -> str:
    m = re.search(r"/photos/(\d+)/", photo.get("url", ""))
    return m.group(1) if m else Path(photo["file"]).stem.split("_")[-1]


def _models(sci: str, kind: str) -> list:
    """The model's pictures, as ``(path, what the page says of it)``: close,
    in fruit close where the viewer draws its fruit, then the whole plant."""
    s, folder = slug(sci), REFS / "model"
    whole = folder / f"{s}_flower.jpg"
    close = {"gram": "Its head, close", "herb": "Its flowers, from where a bee is",
             "woody": "Its flowers, close"}.get(kind, "Close")
    found = [(folder / f"{s}_close.jpg", close),
             (folder / f"{s}_fruitclose.jpg", "In fruit, close"),
             (whole if whole.exists() else folder / f"{s}_side.jpg", "The whole plant, fully grown")]
    return [(p, words) for p, words in found if p.exists()]


def build() -> int:
    from PIL import Image
    manifest = json.loads((REFS / "manifest.json").read_text(encoding="utf-8"))
    master = {r["scientific_name"]: r for r in
              json.loads((ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    review = json.loads((ROOT / "data" / "fetched" / "model_review.json").read_text(encoding="utf-8"))
    import likely                                             # noqa: PLC0415
    shares = likely.load_shares()
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "p").mkdir(parents=True)
    records, total = [], 0
    for sci in sorted(manifest):
        row = master.get(sci) or {}
        entry, rev = manifest[sci], review.get(sci) or {}
        # What an earlier reading chose each photograph for.
        chosen: dict = {}
        for was, ids in (rev.get("refs") or {}).items():
            for pid in ids:
                chosen.setdefault(str(pid), []).append(REVIEW_PART.get(was, was))
        seen, photos = set(), []
        for group, most in GROUPS:
            mine = [ph for ph in entry["photos"] if ph["group"] == group
                    and (REFS / ph["file"]).exists()]
            # The ones an earlier reading chose come first, so the cut keeps them.
            mine.sort(key=lambda ph: _photo_id(ph) not in chosen)
            kept = 0
            for ph in mine:
                pid = _photo_id(ph)
                if pid in seen or kept >= most:
                    continue
                seen.add(pid); kept += 1
                photos.append((ph, pid))
        kind = kind_of(row)
        parts = parts_for(row, {ph["group"] for ph, _ in photos})
        keys = {k for k, _ in parts}
        # A grass's "in flower" and "in fruit" are both its head.
        as_part = (lambda k: "cluster" if kind == "gram" and k in ("flower", "fruit") else k)
        models = _models(sci, kind)
        cells = [p for p, _ in models] + [REFS / ph["file"] for ph, _ in photos]
        if not cells:
            continue
        rows = -(-len(cells) // COLS)
        sheet = Image.new("RGB", (COLS * CELL, rows * CELL), (24, 30, 27))
        for i, path in enumerate(cells):
            im = Image.open(path).convert("RGB")
            im.thumbnail((CELL, CELL))
            sheet.paste(im, ((i % COLS) * CELL + (CELL - im.width) // 2,
                             (i // COLS) * CELL + (CELL - im.height) // 2))
        s = slug(sci)
        sheet.save(OUT / "p" / f"{s}.jpg", quality=QUALITY, optimize=True)
        total += (OUT / "p" / f"{s}.jpg").stat().st_size
        records.append({
            "id": s, "sci": sci, "common": row.get("common_name") or entry.get("common_name"),
            "type": row.get("plant_type"), "kind": kind, "parts": parts,
            "recorded": [[part, {k: row.get(k) for k in fields if row.get(k) not in (None, "")}]
                         for part, fields in RECORDED
                         if any(row.get(k) not in (None, "") for k in fields)],
            "score": rev.get("score"), "faults": rev.get("faults") or [],
            "planted": likely.planted({**row, "scientific_name": sci}, shares),
            "read": (rev.get("note") or "")[:700],
            "sheet": {"cols": COLS, "rows": rows, "cell": CELL,
                      "models": [words for _, words in models]},
            "photos": [{"id": pid, "group": ph["group"], "credit": ph.get("attribution", ""),
                        "licence": ph.get("license", ""), "place": ph.get("place", ""),
                        "taken": ph.get("taken_on", ""), "obs": ph.get("observation"),
                        "suggested": sorted({as_part(k) for k in chosen.get(pid, [])} & keys,
                                            key=PART_KEYS.index)}
                       for ph, pid in photos],
        })
    with open(OUT / "plants.json", "w", encoding="utf-8") as fh:
        fh.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n]\n")
    shutil.copy(HERE / "index.html", OUT / "index.html")
    n = sum(len(r["photos"]) for r in records)
    pictured = sum(1 for r in records if r["sheet"]["models"])
    in_fruit = sum(1 for r in records if "In fruit, close" in r["sheet"]["models"])
    print(f"{len(records)} plants, {n} photographs, {pictured} with the model drawn "
          f"({in_fruit} of them in fruit too), sheets {total / 1e6:.1f} MB → {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(build())
