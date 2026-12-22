#!/usr/bin/env python3
"""tools/hand_models/far.py — how like the whole plant a made plant's far
picture is, by numbers.

    python tools/hand_models/far.py "Mitella nuda" "Fragaria virginiana"
    python tools/hand_models/far.py --all                             # every plant in shots.json: about two minutes
    python tools/hand_models/far.py --look DIR "Mitella nuda"         # and a picture of the two, one above the other
    python tools/hand_models/far.py --root OLD/html "Mitella nuda"    # another checkout's viewer, for a before
    python tools/hand_models/far.py --set '{"edge": [0.1, 0.8]}' "Mitella nuda"   # a setting of HAND_CARD's to try

From a distance a made plant is pictures of its own whole model
(``html/scene3d/15ia-handcards.js``), so the whole model, drawn from the same
place, is what its picture ought to look like. This draws both, from level to
straight overhead and from three sides, and prints for each height of the eye:

- cover: how much the picture covers, as a share of what the plant covers.
  1.00 is right; 0.40 is a plant that has mostly gone, 1.60 one drawn twice.
- apart: how much of what the two cover is in different places, judged in
  squares a fortieth of the picture wide. 0 is the same, 1 is nothing in
  common. A leaf that floats shows here, whatever it covers.
- light: how bright the picture is, as a share of the plant. 1.00 is right.

and under the table, for all the plants together, ``contrast`` (how much light
and dark there is within the picture, as a share of the plant's) and ``colour``
(how far apart the mean colours are, in steps of 255).

The plant is drawn as large as a screen 1,080 pixels tall shows it from eight
metres, where a thin blade is a share of a pixel, as it is for whoever looks;
``--look`` draws it filling the picture. Everything is drawn in software, over
black and over white, so what covers a pixel is measured and not guessed. It
says nothing of a graphics card. Each model is held to its first variant, which
is the one that is photographed.

It was written for V4.61, to find a mat that thinned to a line from across a
yard, leaves lying in the air above their own stalks, and flowers drawn twice
from half way up (docs/plans/V4.61-the-far-pictures-from-where-the-eye-is.md).
Dev tool: nothing in ``src/`` imports it.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts"), str(HERE)]

#: How far overhead the eye is, in degrees: a yard walked (3 to 25), a yard
#: looked over (35 to 65), and a plan (88).
UP = (4, 9, 16, 26, 38, 50, 65, 88)
#: From how far round, in degrees: not a whole share of a turn, so that no
#: plant is only ever seen from where a picture was taken.
ROUND = (10, 135, 260)
#: A picture's side, in pixels; how many tall the screen is that it is a part of; metres off.
PX, SCREEN, DIST = 240, 1080, 8.0


def measure(names: list, months: dict | None = None, root: str = "", look: str = "", opts: dict | None = None,
            screen: int = SCREEN, dist: float = DIST, up: tuple = UP, around: tuple = ROUND) -> dict:
    """{scientific name: {"side": texels, "rows": [a row an elevation]}}, and
    under "faults" whatever the page complained of. ``root``: another
    checkout's html/. ``look``: a folder for a picture a plant. ``opts``:
    settings of HAND_CARD's to try. ``screen``: 0 to fill the picture."""
    import model_references as mr
    import render_yard as ry
    import shoot
    ry.use_throwaway_database()
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    plan, routes, plants, by = shoot.spec(), {}, [], {}
    for i, sci in enumerate(names):
        month = (months or {}).get(sci) or shoot.flower_month(rows[sci], plan.get(sci, {}))
        scene = mr.scene_for(rows[sci], i, month)
        subject = mr._subject(scene, rows[sci])
        slug = f"{mr.slug(sci)}_m{month}"
        routes[f"/__yard/{slug}.json"] = scene
        by[slug] = sci
        plants.append({"name": slug, "scene": f"/__yard/{slug}.json",
                       "height": float(subject.get("height_m") or 0.3), "width": float(subject.get("canopy_m") or 0.3)})
    # Two browsers at once: a plant is a hundred pictures drawn in software.
    halves = [half for half in (plants[::2], plants[1::2]) if half]
    for i, half in enumerate(halves):
        routes[f"/__yard/far{i}.json"] = {"px": PX, "plants": half, "up": up, "round": around, "dist": dist,
                                          "screen": screen, "look": bool(look), "opts": opts}
    server = ry.Server(routes, viewer_root=root) if root else ry.Server(routes)
    try:
        with ThreadPoolExecutor(len(halves)) as pool:
            pages = list(pool.map(lambda i: ry.run_probe(server.url(f"/far_probe.html?job=/__yard/far{i}.json"),
                                                         budget_ms=60000), range(len(halves))))
    finally:
        server.stop()
    got, faults = {}, []
    for page in pages:
        said = re.search(r'<pre id="far">(.*?)</pre>', page, re.S)
        for slug, one in (json.loads(html.unescape(said.group(1))) if said else {}).items():
            got[by[slug]] = one
        wrong = re.search(r'<pre id="probe-errors">(.*?)</pre>', page, re.S)
        faults += [line for line in html.unescape(wrong.group(1) if wrong else "").splitlines() if line.strip()]
        if not said:
            faults.append("the page never finished: " + page[:200])
        if look:
            Path(look).mkdir(parents=True, exist_ok=True)
            for slug, picture in ry.images(page, "shot").items():
                (Path(look) / f"{slug}_far.jpg").write_bytes(picture)
    return {**{sci: got[sci] for sci in names if sci in got}, "faults": sorted(set(faults))}


def _bright(colour) -> float:
    """How bright a colour in steps of 255 is, as light."""
    return sum(k * (v / 255) ** 2.2 for k, v in zip((.2126, .7152, .0722), colour))


def verdict(row: dict) -> dict:
    """What one elevation's row says of the far picture beside the whole plant."""
    return {"cover": row["far_cm2"] / max(1, row["whole_cm2"]), "apart": row["apart"],
            "light": _bright(row["rgb_far"]) / max(1e-3, _bright(row["rgb_whole"])),
            "contrast": row["spread_far"] / max(0.01, row["spread_whole"]),
            "colour": math.dist(row["rgb_whole"], row["rgb_far"])}


def table(got: dict, up: tuple = UP) -> str:
    lines = [f"{'cover  apart  light':34}" + "".join(f"{f'{u} up':>16}" for u in up)]
    names = [n for n in got if n != "faults"]
    said = {sci: [verdict(r) for r in got[sci]["rows"]] for sci in names}
    for sci in names:
        lines.append(f"{sci[:28]:28}{got[sci]['side']:>5} " + "".join(
            f"  {v['cover']:4.2f} {v['apart']:4.2f} {v['light']:4.2f}" for v in said[sci]))
    for what in ("cover", "apart", "light", "contrast", "colour") if names else ():
        cells = []
        for i in range(len(up)):
            values = [max(1e-3, said[sci][i][what]) for sci in names]
            ratio = what in ("cover", "light", "contrast")
            cells.append(math.exp(sum(map(math.log, values)) / len(values)) if ratio else sum(values) / len(values))
        lines.append(f"{'all together: ' + what:34}" + "".join(f"{c:16.2f}" for c in cells))
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="How like the whole plant a made plant's far picture is, by numbers.")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--all", action="store_true", help="every plant in shots.json")
    ap.add_argument("--month", type=int, default=0, help="this month, not the plant's flowering one")
    ap.add_argument("--look", default="", help="a folder for a picture a plant: whole above, far picture below, "
                                              "each filling its square (the numbers are then those of that size)")
    ap.add_argument("--root", default="", help="another checkout's html/: a release's own viewer")
    ap.add_argument("--screen", type=int, default=SCREEN, help="how many pixels tall the screen is; 0 to fill the picture")
    ap.add_argument("--dist", type=float, default=DIST, help="metres off")
    ap.add_argument("--set", default="", help="settings of HAND_CARD's to try, as JSON")
    ap.add_argument("--json", default="", help="write the numbers here too")
    args = ap.parse_args(argv)
    import shoot
    names = list(shoot.spec()) if args.all else args.names
    if not names:
        ap.error("name a plant, or --all")
    got = measure(names, {n: args.month for n in names} if args.month else None, args.root, args.look,
                  json.loads(args.set) if args.set else None, 0 if args.look else args.screen, args.dist)
    print(table(got))
    for fault in got["faults"]:
        print("FAULT", fault)
    if args.json:
        Path(args.json).write_text(json.dumps(got, indent=1), encoding="utf-8")
    return 1 if got["faults"] or len(got) - 1 != len(names) else 0


if __name__ == "__main__":
    sys.exit(main())
