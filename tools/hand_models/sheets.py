#!/usr/bin/env python3
"""
tools/hand_models/sheets.py — one sheet a plant: the model before, the model
made by hand, and the new one through its year (F369; V4.48 on).

    python tools/hand_models/sheets.py OUT --before B --after A --was V4.49 --now V4.50 NAMES...
    python tools/hand_models/sheets.py OUT --before B --after A --was … --now … --refs R NAMES...
    python tools/hand_models/sheets.py OUT --woody --before B --after A --was … --now … NAMES...

``--woody`` is for trees, shrubs and vines (woody_shots.json): their part from
0.3 m, the crown from 1 m and the whole from 4 m, before over after, then the
year. Take A first and B with ``--like A``, so each pair is from one place.

B and A are folders of pictures from ``shoot.py`` (B taken with ``--root`` on
the release before). With ``--refs R`` the sheet also carries the photographs
the owner picked for the plant (``R/<plant id>/<photo id>.jpg`` and
``R/index.json``, as ``refs.py`` leaves them), each with its credit: that copy
is for the owner and is **not committed**, the photographs being other
people's. Without it the sheet is the renders alone, for ``docs/plans/``.

Needs Pillow. Dev tool: nothing in ``src/`` imports it.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))

_FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
          "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
          "C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf")


def _font(size: int):
    from PIL import ImageFont
    for path in _FONTS:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _cell(path: Path, size: int):
    from PIL import Image
    tile = Image.new("RGB", (size, size), (245, 245, 242))
    if path.exists():
        im = Image.open(path).convert("RGB")
        im.thumbnail((size, size), Image.LANCZOS)
        tile.paste(im, ((size - im.width) // 2, (size - im.height) // 2))
    return tile


def sheet(sci: str, row: dict, want: dict, before: Path, after: Path, refs: Path | None,
          was: str, now: str):
    """The sheet for one plant, as an image."""
    from PIL import Image, ImageDraw
    import model_references as mr
    import shoot
    slug, month = mr.slug(sci), shoot.flower_month(row, want)
    size = 520 if refs else 380
    extras = want.get("year") or []
    height = 70 + 34 + size + 44 + (34 + size + 44 if extras else 0) + (34 + 300 + 60 if refs else 10)
    im = Image.new("RGB", (size * 4 + 50, height), "white")
    d = ImageDraw.Draw(im)
    big, mid, small, tiny = _font(30), _font(20), _font(15), _font(11)
    name = row["common_name"].split(" (")[0]
    d.text((14, 16), f"{name}: before and after ({now})", fill=(20, 20, 20), font=big)
    y = 70
    d.text((14, y), f"BEFORE ({was})", fill=(150, 40, 40), font=mid)
    d.text((size * 2 + 34, y), "AFTER (made by hand)", fill=(30, 110, 50), font=mid)
    y += 34
    for k, (folder, view) in enumerate(((before, "close"), (before, "whole"), (after, "close"), (after, "whole"))):
        x = 10 + k * size + (20 if k >= 2 else 0)
        im.paste(_cell(folder / f"{slug}_m{month}_{view}.jpg", size), (x, y))
        d.text((x + 6, y + size + 4), ("close" if view == "close" else "whole plant")
               + f", month {month}, same camera", fill=(60, 60, 60), font=small)
    y += size + 44
    if extras:
        d.text((14, y), "AFTER, through the year", fill=(30, 110, 50), font=mid)
        y += 34
        for k, (key, caption) in enumerate(extras[:4]):
            x = 10 + k * size
            im.paste(_cell(after / f"{slug}_{key}.jpg", size), (x, y))
            d.text((x + 6, y + size + 4), caption, fill=(60, 60, 60), font=small)
        y += size + 44
    if refs:
        index = json.loads((refs / "index.json").read_text(encoding="utf-8")).get(slug, {})
        picked = any(meta.get("picked", True) for meta in index.values())
        d.text((14, y), "The photographs you picked that it was built from" if picked
               else "The photographs it was built from (you picked none: the reference page's first for each part)",
               fill=(40, 40, 120), font=mid)
        y += 34
        x = 10
        for photo in want.get("refs") or []:
            path = refs / slug / f"{photo}.jpg"
            if not path.exists():
                continue
            ph = Image.open(path).convert("RGB")
            ph.thumbnail((400, 300), Image.LANCZOS)
            im.paste(ph, (x, y))
            credit = (index.get(str(photo), {}).get("attribution") or "").replace(
                "some rights reserved", "").replace("(c)", "©")[:max(8, ph.width // 9)]
            d.text((x, y + 304), f"iNaturalist {photo}", fill=(90, 90, 90), font=tiny)
            d.text((x, y + 318), credit, fill=(90, 90, 90), font=tiny)
            x += ph.width + 12
    return im


def woody_sheet(sci: str, row: dict, want: dict, before: Path, after: Path, refs: Path | None, was: str, now: str):
    """The sheet for one tree, shrub or vine: three views of the month its row
    shows first (its flowers), as they were over as they are, and its year."""
    from PIL import Image, ImageDraw
    import model_references as mr
    slug, size = mr.slug(sci), 440
    month = next(iter(want["shots"]))
    views = [(v, say) for v, say in (("macro", "from 0.3 m"), ("near", "from 0.7 m"), ("m1", "from 1 m"),
                                     ("m4", "from 4 m"), ("m10", "from 10 m"))
             if (after / f"{slug}_m{month}_{v}.jpg").exists()]
    views = [v for v in views if v[0] != "near" or len(views) < 4][:4]
    extras = (want.get("year") or [])[:4]
    wide = max(len(views), len(extras))
    im = Image.new("RGB", (size * wide + 10 * (wide + 1),
                           64 + 2 * (size + 62) + (size + 62 if extras else 0) + (394 if refs else 0)), "white")
    d = ImageDraw.Draw(im)
    d.text((14, 14), f"{row['common_name'].split(' (')[0]}: before and after ({now})", fill=(20, 20, 20), font=_font(30))
    y = 60

    def line(title, colour, cells):
        nonlocal y
        d.text((12, y), title, fill=colour, font=_font(20))
        for k, (path, caption) in enumerate(cells):
            x = 10 + k * (size + 10)
            im.paste(_cell(path, size), (x, y + 30))
            d.text((x + 4, y + 34 + size), caption, fill=(60, 60, 60), font=_font(14))
        y += size + 62

    for folder, title, colour in ((before, f"BEFORE ({was})", (150, 40, 40)), (after, "AFTER, from the same places", (30, 110, 50))):
        line(title, colour, [(folder / f"{slug}_m{month}_{v}.jpg", f"month {month}, {say}") for v, say in views])
    if extras:
        line("AFTER, through the year", (30, 110, 50), [(after / f"{slug}_{key}.jpg", caption) for key, caption in extras])
    if refs:
        _credits(im, d, y, refs, slug, want)
    return im


def _credits(im, d, y: int, refs: Path, slug: str, want: dict) -> None:
    """The photographs it was built from, each with its credit: the owner's copy."""
    from PIL import Image
    index = json.loads((refs / "index.json").read_text(encoding="utf-8")).get(slug, {})
    d.text((12, y), "Photographs it was built from", fill=(40, 40, 120), font=_font(20))
    x = 10
    for photo in want.get("refs") or []:
        path = refs / slug / f"{photo}.jpg"
        if not path.exists():
            continue
        ph = Image.open(path).convert("RGB")
        ph.thumbnail((400, 300), Image.LANCZOS)
        im.paste(ph, (x, y + 30))
        credit = (index.get(str(photo), {}).get("attribution") or "").replace("some rights reserved", "").replace("(c)", "©")
        d.text((x, y + 334), f"iNaturalist {photo}", fill=(90, 90, 90), font=_font(11))
        d.text((x, y + 348), credit[:max(8, ph.width // 9)], fill=(90, 90, 90), font=_font(11))
        x += ph.width + 12


def strips(names: list, folder: Path) -> list:
    """For each plant, the flowering month's close, whole and far pictures in
    ``folder`` side by side as ``<slug>_strip.jpg``: one image to look at after
    a run, where three cost three looks. Returns the paths written."""
    from PIL import Image
    import model_references as mr
    import shoot
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    plan, out, size = shoot.spec(), [], 480
    for sci in names:
        slug, month = mr.slug(sci), shoot.flower_month(rows[sci], plan.get(sci, {}))
        cells = [folder / f"{slug}_m{month}_{view}.jpg" for view in ("close", "whole", "far")]
        if not all(c.exists() for c in cells):
            continue
        im = Image.new("RGB", (size * 3, size), "white")
        for k, cell in enumerate(cells):
            im.paste(_cell(cell, size), (k * size, 0))
        im.save(folder / f"{slug}_strip.jpg", quality=85)
        out.append(folder / f"{slug}_strip.jpg")
    return out


def overview(names: list, plan: dict, before: Path, after: Path, title: str, was: str):
    """A family on one page, a row a plant: as it was drawn, then the model
    whole, close and from 7 m, all in its flowering month. What to look at
    first when a batch is eighteen plants; each plant's own sheet has the rest."""
    from PIL import Image, ImageDraw
    import model_references as mr
    import shoot
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    size, left, top = 330, 250, 104
    heads = ((before, "whole", f"BEFORE ({was})", (150, 40, 40)), (after, "whole", "AFTER: the whole plant", (30, 110, 50)),
             (after, "close", "AFTER: close", (30, 110, 50)), (after, "far", "AFTER: from 7 m", (30, 110, 50)))
    im = Image.new("RGB", (left + size * 4 + 30, top + (size + 10) * len(names) + 10), "white")
    d = ImageDraw.Draw(im)
    d.text((14, 16), title, fill=(20, 20, 20), font=_font(30))
    for k, (_folder, _view, label, colour) in enumerate(heads):
        d.text((left + k * size + (20 if k else 0) + 4, 70), label, fill=colour, font=_font(18))
    for i, sci in enumerate(names):
        y, month = top + i * (size + 10), shoot.flower_month(rows[sci], plan.get(sci, {}))
        lines, words = [], []                  # a long name takes a second line, not the picture's edge
        for word in rows[sci]["common_name"].split(" (")[0].split():
            if words and d.textlength(" ".join(words + [word]), font=_font(19)) > left - 24:
                lines.append(" ".join(words))
                words = []
            words.append(word)
        lines.append(" ".join(words))
        for n, line in enumerate(lines):
            d.text((14, y + 8 + n * 24), line, fill=(20, 20, 20), font=_font(19))
        under = y + 12 + len(lines) * 24
        d.text((14, under), sci, fill=(90, 90, 90), font=_font(13))
        d.text((14, under + 22), f"month {month}", fill=(90, 90, 90), font=_font(13))
        for k, (folder, view, _label, _colour) in enumerate(heads):
            im.paste(_cell(folder / f"{mr.slug(sci)}_m{month}_{view}.jpg", size), (left + k * size + (20 if k else 0), y))
    return im


def table(names: list, before: Path, after: Path, was: str) -> str:
    """The plan's table of triangles, the plant alone: as the release before drew
    it in flower (the close frame's count less the ground's), and by ``check.py``
    the model's whole build in the stage that has most of them, with that stage's
    light one. Printed so no number in a plan is copied by hand. (The last column
    was the far frame's count until V5.01: since V4.54 a far plant is a picture
    of itself, and every plant's read the same.)"""
    import check
    import model_references as mr
    import shoot
    from tests import test_hand_models as t
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    plan = shoot.spec()
    was_drawn, now = (json.loads((d / "counts.json").read_text(encoding="utf-8")) for d in (before, after))
    ground = min((c["triangles"] for key, c in now.items() if key.endswith("_far")), default=0)
    got = check.built(t._STUBS + t._js("15j-byhand.js"), [[n, t._js(n)] for n in t._model_chunks()], check.sizes(names))
    lines = [f"| Plant | {was} | Whole | Light |", "|---|---|---|---|"]
    for sci in names:
        frame = was_drawn.get(f"{mr.slug(sci)}_m{shoot.flower_month(rows[sci], plan.get(sci, {}))}_close")
        most = max(got[" ".join(sci.split()[:2]).lower()]["builds"], key=lambda b: b["whole"]["tris"])
        lines.append(f"| {rows[sci]['common_name'].split(' (')[0]} | {frame['triangles'] - ground if frame else '?':{',' if frame else ''}} "
                     f"| {most['whole']['tris']:,.0f} | {most['light']['tris']:,.0f} |")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out")
    ap.add_argument("names", nargs="+")
    ap.add_argument("--before", required=True)
    ap.add_argument("--after", required=True)
    ap.add_argument("--was", required=True, help="the release the before pictures are of")
    ap.add_argument("--now", required=True)
    ap.add_argument("--refs", default="", help="the owner's picked photographs: the copy that is not committed")
    ap.add_argument("--woody", action="store_true", help="trees, shrubs and vines: the rows of woody_shots.json")
    ap.add_argument("--overview", default="", metavar="TITLE",
                    help="also the plants named on one page, a row each, as _<first word of the title>.jpg")
    args = ap.parse_args(argv)
    import model_references as mr
    import shoot
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    plan, out = shoot.spec(args.woody), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for sci in args.names:
        lay = woody_sheet if args.woody else sheet
        im = lay(sci, rows[sci], plan.get(sci, {}), Path(args.before), Path(args.after),
                 Path(args.refs) if args.refs else None, args.was, args.now)
        im.save(out / f"{mr.slug(sci)}.jpg", quality=88 if args.refs else 80)
        print(f"{sci}: {im.size[0]} x {im.size[1]}")
    if args.overview:
        page = overview(args.names, plan, Path(args.before), Path(args.after), args.overview, args.was)
        name = "_" + "".join(c for c in args.overview.split()[0].lower() if c.isalnum()) + ".jpg"
        page.save(out / name, quality=84)
        print(f"{out / name}: {page.size[0]} x {page.size[1]}")
    if not args.refs and not args.woody:   # with the copy the plan keeps: the plan's table too
        print("\n" + table(args.names, Path(args.before), Path(args.after), args.was))
    return 0


if __name__ == "__main__":
    sys.exit(main())
