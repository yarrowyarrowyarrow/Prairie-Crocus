#!/usr/bin/env python3
"""
tools/flower_refs/build.py — the page the owner picks each flower's reference
photographs on (V4.35; docs/plans/V4.35-flowers-near-the-eye.md).

    python scripts/model_references.py fetch              # the photographs, once
    python scripts/model_references.py render --only …    # the models, as they are now
    python tools/flower_refs/closeups.py                  # and their flowers, close
    python tools/flower_refs/build.py                     # → data/fetched/flower_refs/

It writes a folder a session publishes as an artifact (README.md beside this
file says how, and how the picks come back):

* ``index.html``: the page, copied from here;
* ``plants.json``: one record a line for every native with a recorded flower
  architecture: its names, what the catalogue records of its flower, what the
  last reading of its model said, and its photographs (in flower, from its
  iNaturalist page, the app's own, and the whole plant), each with its credit
  and the observation it came from;
* ``p/<plant>.jpg``: one sheet a plant, a grid of square cells: first the 3D
  model as it is drawn now (where ``model_references.py render`` has drawn
  it), then the photographs in the order ``plants.json`` lists them.

An artifact's page cannot load a picture from another site, so the
photographs travel with it, small: a cell is CELL pixels. Each is CC0, CC BY
or CC BY-SA and keeps its credit on the page; the observation's link opens
the full photograph on iNaturalist. Nothing here ships in the app.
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

REFS = ROOT / "data" / "fetched" / "model_refs"
OUT = ROOT / "data" / "fetched" / "flower_refs"
HERE = Path(__file__).resolve().parent

CELL = 400          # pixels a cell of a sheet
COLS = 4
QUALITY = 76
#: The kinds of photograph offered, in the page's order, and the most of each.
GROUPS = (("flower", 6), ("chosen", 3), ("now", 1), ("plant", 4))
#: What the catalogue records of a flower, as the page shows it.
RECORDED = ("flower_arch", "flower_form", "petal_count", "petal_shape", "flower_symmetry",
            "flower_color", "flower_center_color", "flower_diameter_cm", "florets_per_head",
            "flowering_stems", "head_length_cm", "head_width_cm", "bloom_period")


def slug(sci: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", sci.lower()).strip("_")


def _photo_id(photo: dict) -> str:
    m = re.search(r"/photos/(\d+)/", photo.get("url", ""))
    return m.group(1) if m else Path(photo["file"]).stem.split("_")[-1]


def _models(sci: str) -> list:
    """The model's pictures to show: its flowers close (closeups.py), then the
    whole plant from the side (model_references.py render), in flower where
    it was drawn so."""
    s, folder = slug(sci), REFS / "model"
    whole = folder / f"{s}_flower.jpg"
    found = [folder / f"{s}_close.jpg", whole if whole.exists() else folder / f"{s}_side.jpg"]
    return [p for p in found if p.exists()]


def build() -> int:
    from PIL import Image
    manifest = json.loads((REFS / "manifest.json").read_text(encoding="utf-8"))
    master = {r["scientific_name"]: r for r in
              json.loads((ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    review = json.loads((ROOT / "data" / "fetched" / "model_review.json").read_text(encoding="utf-8"))
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "p").mkdir(parents=True)
    records, total = [], 0
    for sci in sorted(manifest):
        row = master.get(sci) or {}
        if not row.get("flower_arch"):
            continue
        entry, seen, photos = manifest[sci], set(), []
        for group, most in GROUPS:
            kept = 0
            for ph in entry["photos"]:
                pid = _photo_id(ph)
                if ph["group"] != group or pid in seen or kept >= most:
                    continue
                if not (REFS / ph["file"]).exists():
                    continue
                seen.add(pid); kept += 1
                photos.append((ph, pid))
        models = _models(sci)
        cells = [(p, None) for p in models] + [(REFS / ph["file"], ph) for ph, _ in photos]
        if not cells:
            continue
        rows = -(-len(cells) // COLS)
        sheet = Image.new("RGB", (COLS * CELL, rows * CELL), (24, 30, 27))
        for i, (path, _) in enumerate(cells):
            im = Image.open(path).convert("RGB")
            im.thumbnail((CELL, CELL))
            sheet.paste(im, ((i % COLS) * CELL + (CELL - im.width) // 2,
                             (i // COLS) * CELL + (CELL - im.height) // 2))
        s = slug(sci)
        sheet.save(OUT / "p" / f"{s}.jpg", quality=QUALITY, optimize=True)
        total += (OUT / "p" / f"{s}.jpg").stat().st_size
        rev = review.get(sci) or {}
        refs = rev.get("refs") or {}
        suggested = {pid: kind for kind in ("habit", "flower") for pid in refs.get(kind, [])}
        records.append({
            "id": s, "sci": sci, "common": row.get("common_name") or entry.get("common_name"),
            "type": row.get("plant_type"),
            "recorded": {k: row.get(k) for k in RECORDED if row.get(k) not in (None, "")},
            "score": rev.get("score"), "faults": rev.get("faults") or [],
            "read": (rev.get("note") or "")[:700],
            "sheet": {"cols": COLS, "rows": rows, "models": len(models)},
            "photos": [{"id": pid, "group": ph["group"], "credit": ph.get("attribution", ""),
                        "licence": ph.get("license", ""), "place": ph.get("place", ""),
                        "taken": ph.get("taken_on", ""), "obs": ph.get("observation"),
                        "suggested": suggested.get(pid, "")} for ph, pid in photos],
        })
    with open(OUT / "plants.json", "w", encoding="utf-8") as fh:
        fh.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n]\n")
    shutil.copy(HERE / "index.html", OUT / "index.html")
    n = sum(len(r["photos"]) for r in records)
    with_model = sum(1 for r in records if r["sheet"]["models"])
    print(f"{len(records)} plants, {n} photographs, {with_model} with the model drawn, "
          f"sheets {total / 1e6:.1f} MB → {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(build())
