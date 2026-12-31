#!/usr/bin/env python3
"""
tools/flower_refs/closeups.py — each native's 3D model seen close, in flower
and in fruit, for the reference page (V4.35; every native and fruit, V4.36).

    python tools/flower_refs/closeups.py            # all of them, one run
    python tools/flower_refs/closeups.py --part 0/4 # a quarter: run four side by side
    python tools/flower_refs/closeups.py --missing  # only the pictures not there yet

``scripts/model_references.py render`` draws a model whole, from two metres,
where a flower is ten pixels. This draws the same specimen scene, in the
middle of its flowering, from where the fly view stands: looking down a
little onto the top of the plant from a third of its height away, never
nearer than 22 cm nor farther than 90. Where exactly a plant's flowers are
is the viewer's to say, so the aim is an estimate; a picture that misses is
still the model as it is. Into ``data/fetched/model_refs/model/<plant>_close.jpg``,
which ``build.py`` puts first on the plant's sheet. A plant with no recorded
flower (a grass, a sedge, a conifer) is drawn in July, when its head or its
cones are on it. A plant whose fruit the viewer draws (a recorded fruit
colour and season) gets a second picture in the middle of that season,
``<plant>_fruitclose.jpg``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import model_references as mr          # noqa: E402
import render_yard as ry               # noqa: E402

BATCH = 24
PX = 640


def close_view(plant: dict) -> dict:
    h = max(float(plant.get("height_m") or 0.3), 0.15)
    r = max(float(plant.get("canopy_m") or 0.3), 0.2) / 2
    d = min(0.9, max(0.22, 0.3 * h))
    off = min(r, 0.5) * 0.3 + d * 0.7
    return {"at": [off, h * 0.88 + d * 0.4, off], "looks_at": [0, h * 0.86, 0]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--part", default="0/1", help="k/n: every nth plant from the kth")
    ap.add_argument("--missing", action="store_true", help="only pictures not drawn yet")
    args = ap.parse_args(argv)
    k, n = (int(x) for x in args.part.split("/"))
    master = json.loads((ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))
    manifest = json.loads((mr.OUT / "manifest.json").read_text(encoding="utf-8"))
    from src.scene_contract import _bloom_months
    rows = sorted((r for r in master if r["scientific_name"] in manifest),
                  key=lambda r: r["scientific_name"])[k::n]
    out = mr.OUT / "model"
    out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for i, row in enumerate(rows):
        when = mr.months(row)
        s = mr.slug(row["scientific_name"])
        wanted = [("close", when.get("flower", when["main"]))]
        fs, fe = _bloom_months(row.get("fruit_period"))
        if fs and row.get("fruit_color"):
            wanted.append(("fruitclose", mr._middle(fs, fe)))
        for kind, month in wanted:
            if args.missing and (out / f"{s}_{kind}.jpg").exists():
                continue
            scene = mr.scene_for(row, i, month)
            jobs.append((f"/__yard/{s}_{kind}.json", scene, f"{s}__{kind}",
                         close_view(mr._subject(scene, row))))
    done = 0
    for b in range(0, len(jobs), BATCH):
        batch = jobs[b:b + BATCH]
        routes = {url: scene for url, scene, _n, _v in batch}
        routes["/__yard/shots.json"] = {
            "width": PX, "height": PX, "keep_shots": True,
            "shots": [{"name": name, "scene": url, "view": view, "quality": 2}
                      for url, _s, name, view in batch]}
        srv = ry.Server(routes)
        try:
            dom = ry.run_probe(srv.url("/yard_probe.html?shots=/__yard/shots.json"),
                               budget_ms=30000 + 4000 * len(batch))
        finally:
            srv.stop()
        for name, data in ry.images(dom, "shot").items():
            (out / f"{name.replace('__', '_')}.jpg").write_bytes(data)
            done += 1
        print(f"  {min(b + BATCH, len(jobs))}/{len(jobs)} pictures", flush=True)
    print(f"{done} close pictures.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
