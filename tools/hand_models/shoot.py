#!/usr/bin/env python3
"""
tools/hand_models/shoot.py — photograph plants through the real 3D viewer,
for the before-and-after sheets of the plants made by hand (F369; V4.48 on).

    python tools/hand_models/shoot.py OUT "Achillea borealis" "Solidago rigida"
    python tools/hand_models/shoot.py OUT --all                 # every plant in shots.json
    python tools/hand_models/shoot.py OUT --root OLD/html NAMES # the same pictures from another checkout's viewer

For each plant, from ``shots.json`` beside this file: in the middle of its
flowering, a close picture of its flowers, one of the whole plant and one from
seven metres through a long lens (where the light version is drawn); and the
other months listed for it. Each as ``<slug>_m<month>_<view>.jpg`` in OUT, and
``counts.json`` with the triangles the viewer drew for each.

The cameras come from the plant's own height and width, so a picture from
``--root`` (the release before) is from the same place. ``focus`` in
shots.json is how far up the plant its flowers are (0.9 where it does not say).

It plans nothing, uses a throwaway database and reaches no network. It needs
Node with Playwright and a Chromium (as the render tests do). Dev tool: nothing
in ``src/`` imports it and the installers leave ``tools/`` out.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

PX = 800
#: Where the long lens stands, in the viewer's axes (y up).
FAR = (3.5, 1.7, 6.0)


def cameras(height: float, width: float, focus: float, close: float = 0.0) -> dict:
    """The three cameras for a plant ``height`` tall and ``width`` across whose
    flowers are ``focus`` of the way up it: {view: (at, looks_at, fov or None)}.
    ``close`` is how far the near one stands (m), where a row of shots.json
    says: a flower a centimetre across wants it nearer than a quarter metre."""
    size = max(height, width)
    close = close or min(0.5, max(0.25, 0.28 * height + 0.18))
    whole = size * 1.7 + 0.25
    aim = focus * height
    reach = math.dist(FAR, (0, 0.5 * height, 0))
    fov = min(20.0, max(4.0, math.degrees(2 * math.atan(0.9 * size / reach)) * 1.6))
    return {
        "close": ([0.55 * close, aim + 0.45 * close, 0.7 * close], [0, aim, 0], None),
        "whole": ([0.13 * whole, 0.45 * height + 0.33 * whole, whole], [0, 0.5 * height, 0], None),
        "far": (list(FAR), [0, 0.5 * height, 0], round(fov, 1)),
        # From nearly overhead, and from half way up the sky: where a far plant
        # is its flat card, and where it is changing from one card to the other.
        "above": ([0.04 * whole, 0.5 * height + 1.25 * whole, 0.1 * whole], [0, 0.5 * height, 0], None),
        "high": ([0.1 * whole, 0.5 * height + 0.85 * whole, 0.8 * whole], [0, 0.5 * height, 0], None),
    }


def spec() -> dict:
    """The rows: shots.json beside this file, or the file ``HAND_SHOTS`` names
    (a plant whose row is not in the shared one yet)."""
    return json.loads(Path(os.environ.get("HAND_SHOTS") or HERE / "shots.json").read_text(encoding="utf-8"))


def flower_month(row: dict, want: dict) -> int:
    """The month a plant is photographed in flower: the one shots.json names,
    else the middle of its recorded flowering."""
    import model_references as mr
    from src.scene_contract import _bloom_months
    start, end = _bloom_months(row.get("bloom_period"))
    return int(want.get("flower") or (mr._middle(start, end) if start else 7))


def turned(point: list, degrees: float) -> list:
    """``point`` carried round the plant's own upright axis by ``degrees``."""
    a = math.radians(degrees)
    x, y, z = point
    return [x * math.cos(a) + z * math.sin(a), y, -x * math.sin(a) + z * math.cos(a)]


def jobs(names: list, out: Path, by_rule: bool = False, turn: float = 0.0, views: tuple = ()) -> tuple:
    """(routes, shots) for the plants named: their scenes and every picture.
    ``by_rule`` draws each by the general layers, model or no model; ``turn``
    walks every camera that many degrees round the plant."""
    import model_references as mr
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    plan, routes, shots = spec(), {}, []
    for i, sci in enumerate(names):
        row, want = rows[sci], plan.get(sci, {})
        slug = mr.slug(sci)
        months = {flower_month(row, want): list(views or ("close", "whole", "far"))}
        for month, more in (want.get("also") or {}).items():
            months.setdefault(int(month), [])
            months[int(month)] += [v for v in more if v not in months[int(month)]]
        for month, shown in months.items():
            scene = mr.scene_for(row, i, month, by_rule=by_rule)
            subject = mr._subject(scene, row)
            cams = cameras(float(subject.get("height_m") or 0.3), float(subject.get("canopy_m") or 0.3),
                           float(want.get("focus") or 0.9), float(want.get("close") or 0))
            url = f"/__yard/{slug}_{month}.json"
            routes[url] = scene
            for view in shown:
                at, looks_at, fov = cams[view]
                at = turned(at, turn) if turn else at
                name = f"{slug}_m{month}_{view}"
                shots.append({"name": name, "scene": url, "at": at, "looks_at": looks_at, "fov": fov,
                              "out": str(out / f"{name}.jpg")})
    return routes, shots


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--all", action="store_true", help="every plant in shots.json")
    ap.add_argument("--root", default="", help="another checkout's html/: a release's own viewer")
    ap.add_argument("--draw", default="", choices=("", "whole", "far", "cut", "light"),
                    help="every made plant whole whatever its distance; none of them (cards even close to); "
                         "none, and the cards cut out as a canvas with one sample a pixel draws them (as before "
                         "V4.56); or none and no cards (the light plant, as before V4.54): to judge a far picture against")
    ap.add_argument("--views", default="",
                    help="the flowering month's pictures, in place of close,whole,far: any of those, above and high")
    ap.add_argument("--turn", type=float, default=0.0,
                    help="degrees to walk every camera round the plant: the same pictures from another side")
    ap.add_argument("--by-rule", action="store_true",
                    help="draw each plant by the general layers: the pictures before, from this checkout")
    args = ap.parse_args(argv)
    names = list(spec()) if args.all else args.names
    if not names:
        ap.error("name a plant, or --all")
    import render_yard as ry
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    ry.use_throwaway_database()
    routes, shots = jobs(names, out, by_rule=args.by_rule, turn=args.turn,
                         views=tuple(v for v in args.views.split(",") if v))
    job = out / "job.json"
    job.write_text(json.dumps({"px": PX, "shots": shots, "draw": args.draw}), encoding="utf-8")
    server = ry.Server(routes, viewer_root=args.root) if args.root else ry.Server(routes)
    try:
        base = server.url("/x").rsplit("/x", 1)[0]
        run = subprocess.run(["node", str(HERE / "shot.cjs"), base, str(job)],
                             capture_output=True, text=True, encoding="utf-8", timeout=3600)
    finally:
        server.stop()
    # Kept from one run to the next, so a plant shot again alone does not lose the others'.
    kept = out / "counts.json"
    counts, failed = (json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else {}), False
    before = len(counts)
    for line in run.stdout.splitlines():
        if line.startswith("{"):
            got = json.loads(line)
            counts[got["name"]] = {"triangles": got["triangles"], "whole": got["whole"], "cards": got.get("cards")}
        elif line.startswith(("PAGEERROR", "FAILED")):
            failed = True
            print(line)
    taken = sum(1 for shot in shots if Path(shot["out"]).exists() and shot["name"] in counts)
    kept.write_text(json.dumps(counts, indent=1), encoding="utf-8")
    print(f"{taken} of {len(shots)} pictures in {out}" + (f" ({before} counted before)" if before else ""))
    try:                                   # one picture a plant to look at, where PIL is installed
        import sheets
        for path in sheets.strips(names, out):
            print(f"  look at {path}")
    except ImportError:
        pass
    if run.returncode or failed or taken != len(shots):
        print(run.stderr[-2000:])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
