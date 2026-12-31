"""make.py [name …]: makes the yard's things, and the sheets they wear, into html/assets/things/.

With no name it makes everything; with names, those looks and things only. README.md says what it needs.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

from looks import LOOKS, size_m, write
from mesh import write_glb
from things import THINGS

OUT = Path(__file__).resolve().parents[2] / "html" / "assets" / "things"


def evenly(name):
    """A look's own colour and roughness, taken over all of its sheet: what it is drawn in until its
    pictures have come, and at the plainest Detail."""
    a = np.asarray(Image.open(OUT / f"{name}.webp").convert("RGB"), float) / 255
    n = np.asarray(Image.open(OUT / f"{name}_n.jpg").convert("RGB"), float)
    lin = (a ** 2.2).reshape(-1, 3).mean(0) ** (1 / 2.2)
    return {"mean": [int(round(v * 255)) for v in lin], "rough": int(round(n[..., 2].mean()))}


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    for name in LOOKS:
        if names and name not in names:
            continue
        t0 = time.time()
        px = write(OUT, name)
        a, b = (OUT / f"{name}.webp").stat().st_size, (OUT / f"{name}_n.jpg").stat().st_size
        print(f"look  {name:9} {px} px  {size_m(name):.2f} m  {a // 1024} + {b // 1024} KB  {time.time() - t0:.1f} s", flush=True)
    for name, spec in THINGS.items():
        if names and name not in names:
            continue
        t0 = time.time()
        t = spec["make"]()
        t.done(**spec.get("shade", {}))
        size = write_glb(OUT / f"{name}.glb", t, name)
        lo = min(o["pos"][:, 1].min() for o in t.out.values())
        hi = max(o["pos"][:, 1].max() for o in t.out.values())
        n = t.count()
        print(f"thing {name:9} {sum(n.values())} faces {n}  {lo:.2f} to {hi:.2f} m  {size // 1024} KB  {time.time() - t0:.1f} s", flush=True)
    told = {"version": 1,
            "looks": {k: {"m": round(size_m(k), 4), "metal": v.get("metal", 0), **evenly(k)} for k, v in LOOKS.items()},
            "things": {k: {q: v[q] for q in ("size_m", "width_m", "height_m", "scale", "third", "feet_m", "roof") if q in v} for k, v in THINGS.items()}}
    (OUT / "things.json").write_text(json.dumps(told, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
