#!/usr/bin/env python3
"""
tools/hand_models/check.py — a model's numbers, before any picture is taken.

    python tools/hand_models/check.py "Viola adunca" "Linum lewisii"
    python tools/hand_models/check.py --all

Builds each model named under Node, at the size the catalogue gives the plant,
for every stage its chunk names, whole and light, and prints the stage of each
month and each build's triangles. It says what is wrong: a number that is not
a number, a part under the ground, a part outside the plant's width, a light
plant or a whole one over its budget. It takes seconds, where a picture takes
a minute and a look at it costs more: run it after every edit and photograph
only what passes (V4.53: the first builds of V4.50 to V4.52 were each
photographed with a fault this prints).

The budgets are tests/test_hand_models.py's (TheGeometry), read at the plant's
own size and not the test's. Exits 1 if any model is wrong.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))

#: Triangles: a light plant stands in every plant's place, a whole one only near the eye.
LIGHT_MOST, WHOLE_MOST, WHOLE_HEAVY = 5200, 95000, 45000

_JS = """
const W = %s, out = {};
for (const key in W) {
  const m = HAND_MODELS[key], [H, Wd, p] = W[key], row = { months: [], builds: [] };
  for (let month = 1; month <= 12; month++) row.months.push(m.stage(p, month));
  const stages = new Set(row.months);
  DIED = true; stages.add(m.stage(p, 1)); DIED = false;
  for (const stage of stages) {
    const b = { stage: stage };
    for (const lod of [2, 1]) {
      const B = handPen(lod);
      m.build(B, { stage: stage, v: 0, H: H, W: Wd, rnd: mulberry32(1013 + key.length * 131) });
      let bad = 0, low = 0, far = 0, top = 0, tris = 0;
      for (const part of ['leaf', 'pig', 'fuzz']) {
        const P = B[part];
        tris += P.idx.length / 3;
        for (let i = 0; i < P.pos.length; i += 3) {
          const x = P.pos[i], y = P.pos[i + 1], z = P.pos[i + 2];
          if (!isFinite(x) || !isFinite(y) || !isFinite(z)) { bad++; continue; }
          low = Math.min(low, y); top = Math.max(top, y); far = Math.max(far, Math.hypot(x, z));
        }
        for (const c of P.col) if (!isFinite(c) || c < 0) bad++;
        for (const i of P.idx) if (i < 0 || i >= P.pos.length / 3) bad++;
      }
      b[lod === 2 ? 'whole' : 'light'] = { tris: tris, bad: bad, low: low, far: far / Wd, top: top / H };
    }
    row.builds.push(b);
  }
  out[key] = row;
}
console.log(JSON.stringify(out));
"""


def sizes(names: list) -> dict:
    """{model key: [height, width, the plant as the viewer gets it]} from each
    plant's own specimen scene."""
    import model_references as mr
    import shoot
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    out = {}
    for sci in names:
        scene = mr.scene_for(rows[sci], 0, shoot.flower_month(rows[sci], shoot.spec().get(sci, {})))
        p = mr._subject(scene, rows[sci])
        plant = {k: p.get(k) for k in ("bloom_start", "bloom_end", "fruit_start", "fruit_end")}
        plant["opacity"] = 1
        out[" ".join(sci.split()[:2]).lower()] = [
            float(p.get("mature_height_m") or p.get("height_m") or 0.3),
            float(p.get("mature_canopy_m") or p.get("canopy_m") or 0.3), plant]
    return out


def faults(build: dict) -> list:
    out = []
    for lod, most in (("whole", WHOLE_MOST), ("light", LIGHT_MOST)):
        b = build[lod]
        if b["bad"]:
            out.append(f"{lod}: {b['bad']} numbers that are not numbers")
        if b["low"] < -0.02:
            out.append(f"{lod}: {-b['low'] * 100:.0f} cm under the ground")
        if b["far"] > 0.8:
            out.append(f"{lod}: reaches {b['far']:.2f} of the plant's width from its middle (0.5 is its edge)")
        if b["top"] > 1.5:
            out.append(f"{lod}: {b['top']:.2f} of the plant's height")
        if b["tris"] > most:
            out.append(f"{lod}: {b['tris']:,.0f} triangles, over {most:,}")
        if not b["tris"]:
            out.append(f"{lod}: nothing drawn")
    if build["light"]["tris"] >= build["whole"]["tris"] > 0:
        out.append("the light one is no lighter than the whole one")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--all", action="store_true", help="every plant in shots.json")
    args = ap.parse_args(argv)
    import shoot
    from tests import test_hand_models as t
    from tests._support import run_node
    names = list(shoot.spec()) if args.all else args.names
    if not names:
        ap.error("name a plant, or --all")
    want = sizes(names)
    missing = sorted(set(want) - set(t._models()))
    if missing:
        print("no model registered for: " + ", ".join(missing) + " (is its chunk in chunks.js, after the kit?)")
        return 1
    got, wrong = run_node(t._all_code() + _JS % json.dumps(want)), 0
    for key, row in got.items():
        print(f"\n{key}  ({want[key][0]:g} m tall, {want[key][1]:g} m across)")
        print("  the year: " + " ".join(f"{m + 1}:{s}" for m, s in enumerate(row["months"])))
        for b in row["builds"]:
            said = faults(b)
            wrong += len(said)
            heavy = "  (heavy: a dozen of these near the eye is the whole budget)" if b["whole"]["tris"] > WHOLE_HEAVY else ""
            print(f"  {b['stage']:<8} whole {b['whole']['tris']:>7,.0f}   light {b['light']['tris']:>6,.0f}{heavy}")
            for line in said:
                print(f"      WRONG  {line}")
    print(f"\n{len(got)} models, {wrong} things wrong")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
