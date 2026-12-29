#!/usr/bin/env python3
"""
tools/hand_models/check.py — a model's numbers, before any picture is taken.

    python tools/hand_models/check.py "Viola adunca" "Linum lewisii"
    python tools/hand_models/check.py --all
    python tools/hand_models/check.py --all --like /path/to/last/release/html

Builds each model named under Node, at the size the catalogue gives the plant,
for every stage its chunk names, whole and light, in every variant the model
has (the worst of them is what is printed), and prints the stage of each month
and each build's triangles. It says what is wrong: a number that is not
a number, a part under the ground, a part outside the plant's width, a light
plant or a whole one over its budget, a sheet numbered from the wrong corner or
leaves built face down (V4.79), a light plant that would lay black bars on the
ground beside a see-through one (V4.88), a year that breaks the stages' rules
(in flower in its recorded months and not two months before, dry or at rest
once it has died back, a leaf where it is nearly gone). It takes seconds, where a picture takes
a minute and a look at it costs more: run it after every edit and photograph
only what passes (V4.53: the first builds of V4.50 to V4.52 were each
photographed with a fault this prints).

``--like`` builds the same models from another checkout's viewer as well and
names each whose shape or colour is not the same: a kin added as a row must
leave the plants its chunk already makes exactly as the owner last saw them
(V4.74). A plant the other checkout has not made is counted, not compared.

The budgets and the rules are tests/test_hand_models.py's (TheGeometry,
TheStages), read at the plant's own size and not the test's. A plant named is
built at the test's size as well, and said to be wrong where it does not stand
inside that one (V4.80: two low asters lean out by their own height, which fits
their own width and not a narrower plant's; the suite said so after thirteen
plants, this says so after one). Exits 1 if any model is wrong.

A chunk that does not parse is left out and named, unless it is the one asked
about: with several people at work on several chunks, somebody else's
half-written file is not this plant's fault. ``HAND_SHOTS`` names another
``shots.json`` (shoot.py reads it too), for a plant whose row is not in the
shared one yet.
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(HERE))

#: Triangles: a light plant stands in every plant's place, a whole one only near the eye.
LIGHT_MOST, WHOLE_MOST, WHOLE_HEAVY = 5200, 95000, 45000

#: Two measures of one part of a pen's: how many of its corners no triangle uses
#: (a sheet numbered from the wrong place is torn, and leaves some over), and how
#: much of what the sky sees of it is its face and not its back. The suite's too.
MEASURES = """
function handIdle(P) {
  const used = new Uint8Array(P.pos.length / 3);
  for (const i of P.idx) used[i] = 1;
  return used.reduce((n, x) => n + 1 - x, 0);
}
function handFace(P) {
  let up = 0, all = 0;
  for (let i = 0, p = P.pos; i < P.idx.length; i += 3) {
    const a = P.idx[i] * 3, b = P.idx[i + 1] * 3, c = P.idx[i + 2] * 3;
    const n = (p[b + 2] - p[a + 2]) * (p[c] - p[a]) - (p[b] - p[a]) * (p[c + 2] - p[a + 2]);
    up += Math.max(0, n); all += Math.abs(n);
  }
  return all ? up / all : 1;
}
"""
#: The least of a leaf's face the sky may see: a rush's, which are round, is 0.50.
FACE_LEAST = 0.45
#: The light plant casts the shadow, whichever of the two is drawn. A see-through head given a
#: flat ribbon there laid a black bar on the ground beside a cloud of hairs (Ticklegrass, V4.88).
#: All the shade together does not tell: the hairs of one such head stop as much sun as the
#: ribbon, thinly. What tells is shade that is solid. This many times the plant's own, and this
#: much more (cm2, of its upper half), is that fault: with it Ticklegrass had 187 for 0, and of
#: the 128 models then made the worst has 122 for 39 (Water Sedge in spring).
SOLID_TIMES, SOLID_MORE = 2, 60
#: How much of the ground a build's upper half darkens for good (cm2): seen from the sun, 35
#: degrees up, from three sides, the squares 12 mm across that are three fifths covered.
SOLID = """
function handSolid(B, H) {
  const cell = Math.max(0.002, H / 700), many = 6;
  let all = 0;
  for (const az of [0.4, 2.5, 4.6]) {
    const ce = Math.cos(0.61), se = Math.sin(0.61), ca = Math.cos(az), sa = Math.sin(az), hit = new Set(), squares = new Map();
    for (const part of ['leaf', 'pig', 'fuzz']) {
      const p = B[part].pos, idx = B[part].idx;
      for (let i = 0; i < idx.length; i += 3) {
        const q = [0, 1, 2].map((j) => { const k = idx[i + j] * 3; return [(p[k + 2] * ca - p[k] * sa) / cell, (p[k + 1] * ce - (p[k] * ca + p[k + 2] * sa) * se) / cell, p[k + 1]]; });
        if (q[0][2] + q[1][2] + q[2][2] < 1.5 * H) continue;
        const xs = q.map((v) => v[0]), ys = q.map((v) => v[1]), side = (a, b, x, y) => (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]);
        for (let x = Math.ceil(Math.min(...xs)); x <= Math.max(...xs); x++) for (let y = Math.ceil(Math.min(...ys)); y <= Math.max(...ys); y++) {
          const a = side(q[0], q[1], x, y), b = side(q[1], q[2], x, y), c = side(q[2], q[0], x, y);
          if ((a >= 0 && b >= 0 && c >= 0) || (a <= 0 && b <= 0 && c <= 0)) hit.add(x * 8192 + y);
        }
      }
    }
    for (const h of hit) {
      const x = Math.round(h / 8192), k = Math.floor(x / many) * 8192 + Math.floor((h - x * 8192) / many);
      squares.set(k, (squares.get(k) || 0) + 1);
    }
    for (const n of squares.values()) if (n >= 0.6 * many * many) all += (cell * many) ** 2 * 1e4 / 3;
  }
  return all;
}
"""
#: How tall and how wide tests/test_hand_models.py builds every model, whatever the plant's own size.
SUITE_SIZE = [0.6, 0.5]
#: Node runs at a time, and the most models to one of them: with 101 made, all of them in one
#: passed `run_node`'s minute while a suite was running beside it (V4.80), and with 260 a quarter
#: of them did while pictures were being taken (V5.15).
RUNS, SHARE = 4, 20

_JS = MEASURES + SOLID + """
const CHUNKS = %s, BROKEN = [];
for (const [name, src] of CHUNKS) { try { eval(src); } catch (e) { BROKEN.push([name, String(e).slice(0, 200)]); } }
const W = %s, out = { __broken: BROKEN };
for (const key in W) {
  const m = HAND_MODELS[key], [H, Wd, p] = W[key], row = { months: [], builds: [], sum: 0 };
  if (!m) { out[key] = null; continue; }
  row.flowerless = !!m.flowerless;
  for (let month = 1; month <= 12; month++) row.months.push(m.stage(p, month));
  const stages = new Set(row.months);
  DIED = true; row.winter = m.stage(p, 1); stages.add(row.winter); DIED = false;
  row.faint = m.stage(Object.assign({}, p, { opacity: 0.1 }), p.bloom_start || 7);
  for (const stage of stages) {
    const b = { stage: stage };
    for (const lod of [2, 1]) {
      // Every variant the model has, and the worst of them: a second variant
      // that leans past the plant's width is as wrong as the first.
      let bad = 0, low = 0, far = 0, top = 0, most = 0, idle = 0, face = 1, solid = 0;
      for (let v = 0; v < (m.variants || 1); v++) {
        const B = handPen(lod);
        m.build(B, { stage: stage, v: v, H: H, W: Wd, rnd: mulberry32(1013 + key.length * 131 + v * 7919) });
        let tris = 0;
        for (const part of ['leaf', 'pig', 'fuzz']) {
          const P = B[part];
          tris += P.idx.length / 3;
          for (let i = 0; i < P.pos.length; i += 3) {
            const x = P.pos[i], y = P.pos[i + 1], z = P.pos[i + 2];
            if (!isFinite(x) || !isFinite(y) || !isFinite(z)) { bad++; continue; }
            low = Math.min(low, y); top = Math.max(top, y); far = Math.max(far, Math.hypot(x, z));
          }
          for (const c of P.col) if (!isFinite(c) || c < 0) bad++;
          // Its shape and colours as one number, to a hundredth of a millimetre and a thousandth.
          for (const q of P.pos) row.sum = (row.sum * 31 + Math.round(q * 1e5)) %% 1000000007;
          for (const c of P.col) row.sum = (row.sum * 31 + Math.round(c * 1e3)) %% 1000000007;
          for (const i of P.idx) if (i < 0 || i >= P.pos.length / 3) bad++;
          idle += handIdle(P);
        }
        most = Math.max(most, tris); face = Math.min(face, handFace(B.leaf));
        if (typeof SOLIDS !== 'undefined' && !bad) solid = Math.max(solid, handSolid(B, H));
      }
      b[lod === 2 ? 'whole' : 'light'] = { tris: most, bad: bad, low: low, far: far / Wd, top: top / H, idle: idle, face: face, solid: solid };
    }
    row.builds.push(b);
  }
  out[key] = row;
}
console.log(JSON.stringify(out));
"""


def built(viewer: str, chunks: list, want: dict, solids: bool = False) -> dict:
    """What each plant of ``want`` measures in a viewer, by ``_JS``: ``viewer`` is
    its kit and what that needs, ``chunks`` its models, [name, source] each.
    ``solids``: their solid shade too, a second or two more for each plant."""
    from tests._support import run_node
    n = max(min(RUNS, len(want)), -(-len(want) // SHARE))
    shares = [dict(list(want.items())[i::n]) for i in range(n)]
    with ThreadPoolExecutor(RUNS) as pool:
        done = list(pool.map(lambda some: run_node(
            viewer + ("const SOLIDS = true;" if solids else "") + _JS % (json.dumps(chunks), json.dumps(some))), shares))
    return {key: next(d[key] for d in done if key in d) for key in ("__broken", *want)}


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
        p = shoot.subject_of(scene, rows[sci])[0]
        plant = {k: p.get(k) for k in ("bloom_start", "bloom_end", "fruit_start", "fruit_end")}
        plant["opacity"] = 1
        out[" ".join(sci.split()[:2]).lower()] = [
            float(p.get("mature_height_m") or p.get("height_m") or 0.3),
            float(p.get("mature_canopy_m") or p.get("canopy_m") or 0.3), plant]
    return out


def year_faults(row: dict, plant: dict) -> list:
    """What a model's year gets wrong, by tests/test_hand_models.py's rules."""
    out, months = [], row["months"]
    start, end = int(plant.get("bloom_start") or 0), int(plant.get("bloom_end") or 0)
    in_flower = {"bud", "flower", "full", "late", "seed"} & set(months)
    if row.get("flowerless"):             # it says it draws none (the ivy-leaved duckweed, V4.75)
        if in_flower:
            out.append(f"it says it has no flower to draw, and is in '{sorted(in_flower)[0]}'")
        start = 0
    elif not start:
        return ["no flowering is recorded for it: a model's stages follow one, or the model says `flowerless`"]
    if start and months[start - 1] not in ("bud", "flower"):
        out.append(f"its first month in flower ({start}) is '{months[start - 1]}', not 'bud' or 'flower'")
    if start and months[end - 1] not in ("flower", "full", "late"):
        out.append(f"its last month in flower ({end}) is '{months[end - 1]}', not 'flower', 'full' or 'late'")
    if start and months[(start - 3) % 12] in ("flower", "full", "late", "seed"):
        out.append(f"two months before it flowers it is '{months[(start - 3) % 12]}'")
    if row["winter"] not in ("dry", "rest"):
        out.append(f"died back, it is '{row['winter']}', not 'dry' or 'rest'")
    if row["faint"] != "leaf":
        out.append(f"nearly gone (opacity 0.1), it is '{row['faint']}', not 'leaf'")
    return out


def faults(build: dict) -> list:
    out = []
    for lod, most in (("whole", WHOLE_MOST), ("light", LIGHT_MOST)):
        b = build[lod]
        if b["bad"]:
            out.append(f"{lod}: {b['bad']} numbers that are not numbers")
        if b["idle"]:
            out.append(f"{lod}: {b['idle']} corners no triangle uses (is a sheet numbered from before something else "
                       "went into its part?)")
        if b["face"] < FACE_LEAST:
            out.append(f"{lod}: its leaves lie face down ({b['face']:.0%} of what the sky sees of them is face)")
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
    light, whole = build["light"].get("solid") or 0, build["whole"].get("solid") or 0
    if light > SOLID_TIMES * whole + SOLID_MORE:
        out.append(f"light: black bars on the ground: the upper half of it throws {light:.0f} cm2 of solid shade, the "
                   f"plant itself {whole:.0f}. A see-through head is a few thin threads there")
    return out


def unlike(got: dict, there: Path, want: dict) -> int:
    """Name each model that another checkout's viewer builds differently."""
    from tests import test_hand_models as t
    names = [q.name for q in sorted(there.glob("*.js"))
             if "HAND_MODELS[" in q.read_text(encoding="utf-8") and q.name != "15j-byhand.js"]
    chunks = [[name, (there / name).read_text(encoding="utf-8")] for name in names]
    old = built(t._STUBS + (there / "15j-byhand.js").read_text(encoding="utf-8"), chunks, want)
    new, same, other = [], [], []
    for key, row in got.items():
        was = old.get(key)
        (new if not was else same if was["sum"] == (row or {}).get("sum") else other).append(key)
    for key in other:
        print(f"  NOT THE SAME  {key}")
    print(f"{len(same)} models the same as there, {len(other)} not, {len(new)} not made there"
          + (f": {', '.join(new)}" if new else ""))
    return 1 if other else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--all", action="store_true", help="every plant in shots.json")
    ap.add_argument("--like", default="", help="another checkout's html/: name each model that is not the same as its")
    args = ap.parse_args(argv)
    import shoot
    from tests import test_hand_models as t
    names = list(shoot.spec()) if args.all else args.names
    if not names:
        ap.error("name a plant, or --all")
    want = sizes(names)
    chunks = [[name, t._js(name)] for name in t._model_chunks()]
    viewer = t._STUBS + t._js("15j-byhand.js")
    got = built(viewer, chunks, want, solids=not (args.all or args.like))
    wrong, broken = 0, got.pop("__broken")
    if args.like:
        return unlike(got, Path(args.like) / "scene3d", want)
    # (Not for --all, which takes twice as long by it and is what the suite does.)
    suite = {} if args.all else built(viewer, chunks, {key: SUITE_SIZE + [row[2]] for key, row in want.items()})
    for name, said in broken:
        print(f"left out, it does not parse or run: {name}: {said}")
    for key, row in got.items():
        if row is None:
            wrong += 1
            print(f"\n{key}\n      WRONG  no model is registered for it (is its chunk in chunks.js after the kit, "
                  "does it parse, is its key the first two words of the scientific name in lower case?)")
            continue
        print(f"\n{key}  ({want[key][0]:g} m tall, {want[key][1]:g} m across)")
        print("  the year: " + " ".join(f"{m + 1}:{s}" for m, s in enumerate(row["months"])))
        for line in year_faults(row, want[key][2]):
            wrong += 1
            print(f"      WRONG  {line}")
        for i, b in enumerate(row["builds"]):
            said = faults(b)
            if suite and not said:
                said = [f"at the size the suite builds it, {SUITE_SIZE[0]} m tall and {SUITE_SIZE[1]} across: {line}"
                        for line in faults(suite[key]["builds"][i])]
            wrong += len(said)
            heavy = "  (heavy: a dozen of these near the eye is the whole budget)" if b["whole"]["tris"] > WHOLE_HEAVY else ""
            print(f"  {b['stage']:<8} whole {b['whole']['tris']:>7,.0f}   light {b['light']['tris']:>6,.0f}{heavy}")
            for line in said:
                print(f"      WRONG  {line}")
    print(f"\n{len(got)} models, {wrong} things wrong")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
