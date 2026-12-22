#!/usr/bin/env python3
"""far.py - how like the whole plant a made plant's far picture is, by numbers.

    python tools/hand_models/far.py "Mitella nuda" "Fragaria virginiana"
    python tools/hand_models/far.py --all
    python tools/hand_models/far.py --sheet /tmp/far "Mitella nuda"   # and the two side by side

From a distance a made plant is pictures of its own whole model
(html/scene3d/15ia-handcards.js), so the whole model, drawn from the same place,
is what its picture ought to look like. This draws both, from level to straight
overhead, and prints for each height of the eye:

- cover: how much the picture covers, as a share of what the plant covers.
  1.00 is right; 0.40 is a plant that has mostly gone, 1.60 one drawn twice.
- apart: how much of what the two cover is in different places, judged in
  squares a fortieth of the picture wide. 0 is the same, 1 is nothing in common.
  A leaf that floats shows here, whatever it covers.
- colour: how far the mean colours are from each other, in steps of 255.

Everything is drawn in software, over black and over white, so that what covers
a pixel is measured and not guessed. Nobody has seen these on a graphics card.
"""

# V4.61. The faults it was written to find: a mat that thinned to a line from
# across a yard, leaves lying in the air above their own stalks, and flowers
# drawn twice from half way up (docs/plans/V4.61-the-far-pictures-from-where-the-eye-is.md).

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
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
PX = 240
#: Metres off, through a lens narrowed to the plant.
DIST = 8.0


def measure(names: list, months: dict | None = None, root: str = "", sheet: str = "", opts: dict | None = None,
            screen: int = 0, dist: float = DIST, up: tuple = UP, around: tuple = ROUND) -> dict:
    """{scientific name: {"side": texels, "rows": [a row an elevation]}}, and
    under "faults" whatever the page complained of. ``root``: another
    checkout's html/. ``opts``: settings of HAND_CARD's to try. ``screen``: draw
    the plant as large as a screen so many pixels tall shows it from ``dist``
    metres, not filling the picture: where a thin blade is a share of a pixel."""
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
    out = Path(sheet) if sheet else ry.throwaway_folder() if hasattr(ry, "throwaway_folder") else Path(".")
    if sheet:
        out.mkdir(parents=True, exist_ok=True)
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        job = Path(tmp) / "job.json"
        job.write_text(json.dumps({"px": PX, "plants": plants, "up": up, "round": around, "dist": dist, "screen": screen,
                                   "sheet": str(out) if sheet else "", "opts": opts}), encoding="utf-8")
        server = ry.Server(routes, viewer_root=root) if root else ry.Server(routes)
        try:
            base = server.url("/x").rsplit("/x", 1)[0]
            run = subprocess.run(["node", str(HERE / "far.cjs"), base, str(job)],
                                 capture_output=True, text=True, encoding="utf-8", timeout=1800)
        finally:
            server.stop()
    got: dict = {"faults": []}
    for line in run.stdout.splitlines():
        if line.startswith("{"):
            one = json.loads(line)
            got[by[one["name"]]] = {"side": one["side"], "rows": one["rows"]}
        elif line.strip():
            got["faults"].append(line)
    if run.returncode:
        got["faults"].append(run.stderr[-600:])
    return got


def verdict(row: dict) -> tuple:
    """(cover, apart, colour) of one elevation's row."""
    cover = row["far_cm2"] / max(1, row["whole_cm2"])
    return cover, row["apart"], math.dist(row["rgb_whole"], row["rgb_far"])


def table(got: dict) -> str:
    lines = [f"{'degrees up':34}" + "".join(f"{u:>14}" for u in UP)]
    totals = [[0.0, 0.0, 0.0] for _ in UP]
    names = [n for n in got if n != "faults"]
    for sci in names:
        cells = [verdict(r) for r in got[sci]["rows"]]
        lines.append(f"{sci[:28]:28}{got[sci]['side']:>5} " + "".join(f"{c:5.2f} {a:4.2f} {d:3.0f}" for c, a, d in cells))
        for t, cell in zip(totals, cells):
            t[0] += abs(math.log(max(0.05, cell[0]))); t[1] += cell[1]; t[2] += cell[2]
    if names:
        n = len(names)
        lines.append(f"{'mean (cover: how far off 1.00)':34}" + "".join(
            f"{math.exp(t[0] / n) - 1:5.2f} {t[1] / n:4.2f} {t[2] / n:3.0f}" for t in totals))
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--all", action="store_true", help="every plant in shots.json")
    ap.add_argument("--month", type=int, default=0, help="this month, not the plant's flowering one")
    ap.add_argument("--sheet", default="", help="a folder for a picture a plant: whole above, far picture below")
    ap.add_argument("--root", default="", help="another checkout's html/: a release's own viewer")
    ap.add_argument("--screen", type=int, default=0,
                    help="as large as a screen this many pixels tall shows it (1080), not filling the picture")
    ap.add_argument("--dist", type=float, default=DIST, help="metres off")
    ap.add_argument("--set", default="", help='settings of HAND_CARD\'s to try, as JSON: \'{"edge": [0.1, 0.8]}\'')
    ap.add_argument("--colours", action="store_true", help="and the mean colours themselves")
    ap.add_argument("--json", default="", help="write the numbers here too")
    args = ap.parse_args(argv)
    import shoot
    names = list(shoot.spec()) if args.all else args.names
    if not names:
        ap.error("name a plant, or --all")
    got = measure(names, {n: args.month for n in names} if args.month else None, args.root, args.sheet,
                  json.loads(args.set) if args.set else None, args.screen, args.dist)
    print("each cell: cover, apart, colour (see --help)")
    print(table(got))
    if args.colours:
        for sci in got:
            if sci != "faults":
                print(f"{sci}: whole, then far, at each height\n  " + "  ".join(str(r["rgb_whole"]) for r in got[sci]["rows"])
                      + "\n  " + "  ".join(str(r["rgb_far"]) for r in got[sci]["rows"]))
    for fault in got["faults"]:
        print("FAULT", fault)
    if args.json:
        Path(args.json).write_text(json.dumps(got, indent=1), encoding="utf-8")
    return 1 if got["faults"] or len(got) - 1 != len(names) else 0


if __name__ == "__main__":
    sys.exit(main())
