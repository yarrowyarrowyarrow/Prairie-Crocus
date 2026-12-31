#!/usr/bin/env python3
"""
tools/hand_models/refs.py — fetch the photographs the owner picked for a
plant on the reference page, to model it from and for the owner's sheet.

    python tools/hand_models/refs.py PICKS.json OUT "Achillea borealis" …

PICKS.json is the reference page's ``picks`` collection as a session reads it
(``tools/flower_refs/README.md``: the artifact's ``db_query``, saved as a list
of ``{id, data}``). For each plant named it downloads every photograph the
owner marked for any part, and those a colour was clicked on, from
iNaturalist's open-data store, into ``OUT/<plant id>/<photo id>.jpg``, and
keeps ``OUT/index.json``: which parts each was picked for, its licence and its
credit. Sizes and credits come from ``data/fetched/photo_candidates.json``.

It first names every review in PICKS.json that ``docs/feedback/`` does not hold
yet (`unwritten`). The owner made ten more the evening a session had read 73,
and some twenty releases went by before another read the page (V4.77): read the
page's ``picks`` again at the start of every batch, and write down what is new.

**What it fetches is other people's work under their own licences: look at it,
credit it where it is shown, and do not commit it.** It reaches one host,
``inaturalist-open-data.s3.amazonaws.com``, and only when a person runs it.
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PARTS = ("flower", "side", "cluster", "fruit", "leaf", "plant", "winter", "bark")
STORE = "https://inaturalist-open-data.s3.amazonaws.com/photos/{}/medium.jpg"


def unwritten(records: list, feedback: Path = ROOT / "docs" / "feedback") -> list:
    """The reviews marked done whose plant no file in ``docs/feedback/`` has an
    entry for (a line that begins with its scientific name, starred or not)."""
    held = {m.group(1) for path in feedback.glob("*.txt")
            for m in re.finditer(r"^[ *]*([A-Z][a-z-]+ [a-z-]+)\b.* — ", path.read_text(encoding="utf-8"), re.M)}
    return [r["data"] for r in records if r["data"].get("done") and r["data"]["sci"] not in held]


def wanted(pick: dict) -> dict:
    """{photo id: [what it was picked for]} for one plant's picks."""
    out: dict = {}
    for part in PARTS:
        for photo in pick.get(part) or []:
            out.setdefault(str(photo), []).append(part)
    for colour in (pick.get("colours") or {}).values():
        out.setdefault(str(colour["photo"]), []).append("colour")
    return out


def offered(sci: str, candidates: dict) -> dict:
    """For a plant the owner picked nothing for: the first two photographs the
    reference page offers for each part. {photo id: [part]}. Most of the
    region's list has not been reviewed, and a model is still built from
    photographs (V4.53)."""
    out: dict = {}
    for part, group in (candidates.get(sci, {}).get("groups") or {}).items():
        for photo in group[:2]:
            out.setdefault(str(photo["photo"]), []).append(part)
    return out


def contact_sheet(out: Path, plant_id: str, index: dict) -> None:
    """Every photograph of one plant on one image, each under its id and what
    it is for: what a session looks at before it builds."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return
    order = {part: k for k, part in enumerate(PARTS)}
    items = sorted(index.items(), key=lambda kv: min(order.get(p, 9) for p in kv[1]["parts"]))
    cell, cols = 400, 5
    sheet = Image.new("RGB", (cols * cell, ((len(items) + cols - 1) // cols or 1) * (cell + 22)), "white")
    draw = ImageDraw.Draw(sheet)
    for i, (photo, meta) in enumerate(items):
        path = out / plant_id / f"{photo}.jpg"
        if not path.exists():
            continue
        im = Image.open(path).convert("RGB")
        im.thumbnail((cell - 4, cell - 4))
        x, y = (i % cols) * cell, (i // cols) * (cell + 22)
        sheet.paste(im, (x + (cell - im.width) // 2, y + 22 + (cell - im.height) // 2))
        draw.text((x + 4, y + 4), f"{photo} {'/'.join(sorted(set(meta['parts'])))}", fill="black")
    sheet.save(out / f"sheet_{plant_id}.jpg", quality=88)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 3:
        print(__doc__)
        return 2
    records = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    for new in unwritten(records):
        print(f"NOT WRITTEN DOWN in docs/feedback/: {new['sci']} ({new.get('common')}), reviewed {new.get('at')}; "
              f"ticked {', '.join(new.get('wrong') or []) or 'nothing'}; note: {new.get('note') or 'none'}")
    picks = {r["data"]["sci"]: (r["id"], r["data"]) for r in records}
    candidates = json.loads((ROOT / "data" / "fetched" / "photo_candidates.json").read_text(encoding="utf-8"))
    # A variety is asked for by the name the viewer knows its model by as well (V5.24).
    for name in [n for n in candidates if len(n.split()) > 2]:
        candidates.setdefault(" ".join(name.split()[:2]), candidates[name])
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    index_path = out / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else {}
    for sci in argv[2:]:
        plant_id, pick = picks.get(sci) or (re.sub(r"[^a-z0-9]+", "_", sci.lower()).strip("_"), None)
        want = wanted(pick) if pick else offered(sci, candidates)
        known = {str(p["photo"]): p for group in (candidates.get(sci, {}).get("groups") or {}).values() for p in group}
        (out / plant_id).mkdir(exist_ok=True)
        for photo, parts in want.items():
            meta, dest = known.get(photo, {}), out / plant_id / f"{photo}.jpg"
            url = meta.get("url") or STORE.format(photo)
            for address in (url.replace("/medium.", "/large."), url):
                if dest.exists():
                    break
                try:
                    request = urllib.request.Request(address, headers={"User-Agent": "reference-fetch/1.0"})
                    dest.write_bytes(urllib.request.urlopen(request, timeout=60).read())
                except OSError as exc:
                    print(f"  {address}: {exc}")
                time.sleep(0.2)
            index.setdefault(plant_id, {})[photo] = {
                "parts": parts, "license": meta.get("license"), "attribution": meta.get("attribution"),
                "place": meta.get("place"), "fetched": dest.exists(), "picked": bool(pick)}
        contact_sheet(out, plant_id, index.get(plant_id, {}))
        print(f"{sci}: {len(want)} photographs" + ("" if pick else ", none of them the owner's pick")
              + f"; look at {out / ('sheet_' + plant_id + '.jpg')}")
    index_path.write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
