#!/usr/bin/env python3
"""
tools/hand_models/patches.py — how many plants fill the ground that one which
spreads holds (V5.32, F572).

    python tools/hand_models/patches.py                       # every kind, beside the viewer's table
    python tools/hand_models/patches.py "Fragaria virginiana" # one
    python tools/hand_models/patches.py --write               # and write the table

A plant that creeps, runs or seeds itself stands in the 3D as a patch: itself and
the shoots that have come up round it. ``html/scene3d/15ie-patch.js`` stands them,
and its table ``HAND_PATCH`` says how many a full patch is. They are not chosen by
eye. Each model is built under Node, whole, at the plant's own size in July, and
looked at from straight above: how much of its own circle does it hide? From that
and from how far the plant spreads follows how many it takes until the patch hides
as much of the ground as is wanted:

  * seven tenths for a mat, falling to half for what stands 80 cm tall or more,
    which is open underneath: nobody sees ground that is hidden all the way through
    a goldenrod, and what stands beside it is seen from the side;
  * three fifths of that for what seeds itself: its seedlings stand apart, of every
    size, with soil between them;
  * and never more than a dozen, which is what a yard can carry.

Which kinds these are is ``src/scene3d.py patch_share``: recorded as spreading, or
filed as a ground cover. A kind whose one plant already hides enough has no row.

Run it with ``--write`` after a model is made for a plant that spreads, or the
looks of one are changed: ``tests/test_patches.py`` builds them again and fails on
a table that says another thing. It takes a few seconds.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for _p in (ROOT, ROOT / "scripts", HERE):
    sys.path.insert(0, str(_p))

CHUNK = ROOT / "html" / "scene3d" / "15ie-patch.js"
#: The month the plants are measured in: the 3D opens on it.
MONTH = 7
#: How much of its ground a full patch hides, of what is this tall and lower, and of what is that tall and higher.
MAT, TALL = (0.25, 0.7), (0.8, 0.5)
#: What of that is enough for one that comes up from seed, and the most plants in one patch.
SEEDS, MOST = 0.6, 12
#: Node runs at a time.
RUNS = 4

#: How much of its own circle each model hides from straight above: its variants' mean.
_JS = """
const W = %s, MONTH = %d, out = {};
for (const key in W) {
  const m = HAND_MODELS[key], [H, Wd, p] = W[key], stage = m.stage(p, MONTH), many = m.variants || 1, n = 150, cell = Wd / n;
  let own = 0;
  for (let v = 0; v < many; v++) {
    const B = handPen(2), hit = new Uint8Array(n * n);
    m.build(B, { stage, v, H, W: Wd, rnd: mulberry32(1013 + key.length * 131 + v * 7919) });
    for (const part of ['leaf', 'pig', 'fuzz']) {
      const q = B[part].pos, idx = B[part].idx, at = (k) => q[3 * idx[k]] / cell + n / 2, to = (k) => q[3 * idx[k] + 2] / cell + n / 2;
      for (let i = 0; i < idx.length; i += 3) {
        const ax = at(i), ay = to(i), bx = at(i + 1), by = to(i + 1), cx = at(i + 2), cy = to(i + 2);
        const x1 = Math.min(n - 1, Math.max(ax, bx, cx)), y1 = Math.min(n - 1, Math.max(ay, by, cy));
        for (let x = Math.max(0, Math.floor(Math.min(ax, bx, cx))); x <= x1; x++) for (let y = Math.max(0, Math.floor(Math.min(ay, by, cy))); y <= y1; y++) {
          const u = x + 0.5, w = y + 0.5;
          const e = (bx - ax) * (w - ay) - (by - ay) * (u - ax), f = (cx - bx) * (w - by) - (cy - by) * (u - bx), g = (ax - cx) * (w - cy) - (ay - cy) * (u - cx);
          if ((e >= 0 && f >= 0 && g >= 0) || (e <= 0 && f <= 0 && g <= 0)) hit[y * n + x] = 1;
        }
      }
    }
    let all = 0, hid = 0;
    for (let x = 0; x < n; x++) for (let y = 0; y < n; y++) if (Math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2) <= n / 2) { all++; hid += hit[y * n + x]; }
    own += hid / all / many;
  }
  out[key] = own;
}
console.log(JSON.stringify(out));
"""


def rows() -> dict:
    """{model key: its row in the catalogue} for each plant made by hand that
    makes a patch."""
    from src.scene3d import patch_share
    from tests import test_hand_models as t
    by = {" ".join(r["scientific_name"].split()[:2]).lower(): r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    return {k: by[k] for k in t._models() if k in by and patch_share(by[k], 0)}


def looks(which: dict) -> dict:
    """{model key: [height, width, how much of its own circle it hides]}."""
    import check
    from tests import test_hand_models as t
    from tests._support import run_node
    size = check.sizes([r["scientific_name"] for r in which.values()])
    kit = t._STUBS + t._js("15j-byhand.js") + "".join(t._js(c) for c in t._model_chunks())
    shares = [dict(list(size.items())[i::RUNS]) for i in range(RUNS)]
    with ThreadPoolExecutor(RUNS) as pool:
        done = list(pool.map(lambda some: run_node(kit + _JS % (json.dumps(some), MONTH)), filter(None, shares)))
    hides = {k: v for d in done for k, v in d.items()}
    return {k: [size[k][0], size[k][1], hides[k]] for k in which}


def how(row: dict) -> str:
    """Which of the table's two it is in: what fills its ground."""
    return "seeds" if (row.get("spread_habit") or "").strip().lower() == "self_seeding" else "creeps"


def shoot_sizes() -> dict:
    """The viewer's ``PATCH``: how large a shoot is beside the plant, [the least, and how much more]."""
    text = CHUNK.read_text(encoding="utf-8")
    return {k: [float(v) for v in re.search(rf"^  {k}: \[([\d., ]+)\],", text, re.M).group(1).split(",")]
            for k in ("creeps", "domes", "seeds")}


def tall() -> float:
    """The viewer's ``PATCH.tall``: from how many metres on a patch that creeps is a dome."""
    return float(re.search(r"^  tall: ([\d.]+),", CHUNK.read_text(encoding="utf-8"), re.M).group(1))


def sizes_of(height: float, kind: str) -> list:
    """Which row of :func:`shoot_sizes` the shoots of such a plant go by."""
    return shoot_sizes()["domes" if kind == "creeps" and height >= tall() else kind]


def wanted(height: float, kind: str) -> float:
    """How much of its ground a full patch is to hide."""
    (low, mat), (high, tall) = MAT, TALL
    part = mat - (mat - tall) * max(0.0, min(1.0, (height - low) / (high - low)))
    return part * (SEEDS if kind == "seeds" else 1.0)


def many(height: float, hides: float, spread: float, kind: str, size: list) -> float:
    """How many plants such a patch is, as it comes out: between two, the next is
    taken. Each shoot hides its part of what is still bare, as a thing does that is
    set down without looking; the plant itself is a whole one and counts for more."""
    least, more = size
    mean = least * least + least * more + more * more / 3           # of a shoot's ground beside the plant's
    one = min(0.95, hides * mean / spread ** 2)
    return math.log(1 - wanted(height, kind)) / math.log(1 - one) - (1 / mean - 1)


def found(names=()) -> dict:
    """{model key: {height, width, hides, kind, many, n}} as the models are now."""
    from src.planting_spacing import spread_factor
    which, out = rows(), {}
    if names:
        which = {k: r for k, r in which.items() if k in {" ".join(n.split()[:2]).lower() for n in names}}
    for key, (height, width, hides) in looks(which).items():
        kind = how(which[key])
        x = many(height, hides, spread_factor(which[key]), kind, sizes_of(height, kind))
        out[key] = {"name": which[key]["common_name"], "height": height, "width": width, "hides": hides, "kind": kind,
                    "many": x, "n": max(1, min(MOST, math.ceil(x)))}
    return out


def table() -> dict:
    """What the viewer's table says now: {model key: [kind, how many]}."""
    text = CHUNK.read_text(encoding="utf-8")
    return {key: [kind, int(n)] for kind in ("creeps", "seeds")
            for key, n in re.findall(r"'([a-z -]+)': (\d+),", _block(text, kind).group(2))}


def _block(text: str, kind: str):
    return re.search(rf"(^  {kind}: \{{\n)(.*?)(^  \}},\n)", text, re.S | re.M)


def written(got: dict) -> str:
    """The chunk with its table as ``got`` says."""
    text = CHUNK.read_text(encoding="utf-8")
    for kind in ("creeps", "seeds"):
        some = [f"'{k}': {r['n']}," for k, r in sorted(got.items()) if r["kind"] == kind and r["n"] > 1]
        lines, line = [], "   "
        for one in some:
            if len(line) + len(one) > 128:
                lines.append(line)
                line = "   "
            line += " " + one
        lines.append(line)
        at = _block(text, kind)
        text = text[:at.start(2)] + "\n".join(lines) + "\n" + text[at.end(2):]
    return text


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("names", nargs="*", help="scientific names; every kind that spreads if none")
    ap.add_argument("--write", action="store_true", help="write the viewer's table")
    args = ap.parse_args(argv)
    if args.write and args.names:
        ap.error("the table is written whole")
    got, said = found(args.names), table()
    for key, r in sorted(got.items(), key=lambda kr: (kr[1]["kind"], -kr[1]["n"], kr[0])):
        was = said.get(key, ["", 1])[1]
        print(f"{r['n']:>3}  {r['kind']:<6} {r['name']:<28} {r['height']:.2f} m tall, {r['width']:.2f} across, "
              f"hides {r['hides']:.0%} of its own circle" + (f"   (the viewer says {was})" if was != r["n"] else ""))
    if args.write:
        CHUNK.write_text(written(got), encoding="utf-8")
        print(f"written: {sum(r['n'] > 1 for r in got.values())} kinds")
    return 0


if __name__ == "__main__":
    sys.exit(main())
