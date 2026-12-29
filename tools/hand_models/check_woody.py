#!/usr/bin/env python3
"""
tools/hand_models/check_woody.py — a woody plant's parts, before any picture.

    python tools/hand_models/check_woody.py "Prunus virginiana"
    python tools/hand_models/check_woody.py --all

A tree or a shrub made by hand keeps the body the app grows for it and its
species' model says what stands on that body: its parts
(``html/scene3d/22k-woodyparts.js`` and a chunk a family after it). This
builds every part of each plant named under Node, at the part's own size, in
every stage its year can name, every variant and every kind of plant its model
has, in full and lighter, and prints:

* **its year**, month by month, from the plant's own recorded months and the
  season the scene gives it that month (in leaf or bare);
* **each build's triangles**, the worst of its variants;
* **what is wrong**: a number that is not a number; a part outside the box it
  says it is built in (a tenth larger than its ``len`` and ``wid``, its foot at
  the origin); a lighter build over 600 triangles or no lighter than the full
  one; a full one over 6,000; a year that breaks the rules (in flower in its
  recorded months and not two months before; fruit in its fruit months, green
  or turning only before them; held no longer than is recorded; nothing on a
  plant that is nearly gone).

It takes seconds, where a picture takes a minute and a look at it costs more:
run it after every edit and photograph only what passes. The budgets and the
rules are ``tests/test_woody_parts.py``'s (TheParts, TheYear). Exits 1 if
anything is wrong.

A family's chunk that does not parse is left out and named, unless it is the
one asked about. ``HAND_SHOTS`` names another shots file (``shoot.py --woody``
reads it too), for a plant whose row is not in ``woody_shots.json`` yet.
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

#: Triangles: a hundred lighter builds are themselves at once, a handful of full ones.
LIGHT_MOST, FULL_MOST = 600, 6000
#: The words a stage may be.
STAGES = ("rest", "bud", "flower", "late", "green", "turn", "fruit", "held")

_JS = """
const CHUNKS = %s, BROKEN = [];
for (const [name, src] of CHUNKS) { try { eval(src); } catch (e) { BROKEN.push([name, String(e).slice(0, 200)]); } }
const W = %s, WORDS = %s, out = { __broken: BROKEN };
for (const key in W) {
  const m = WOODY_MODELS[key], plant = W[key];
  if (!m) { out[key] = null; continue; }
  const kinds = m.kinds && m.kinds.length ? m.kinds : [''], row = { kinds: kinds, parts: [] };
  for (const part of m.parts) {
    const P = { name: part.name, lasting: !!part.lasting, keeps: !!part.keeps, len: part.len, wid: part.wid, variants: part.variants || 1, years: {}, faint: {}, builds: [] };
    for (const kind of kinds) {
      // Every stage its function names (a quoted word that is one of the stages' words: 'male' is not), and below
      // every one its year does.
      const stages = new Set((String(part.stage).match(/'[a-z]+'/g) || []).map((s) => s.slice(1, -1))
        .filter((s) => WORDS.indexOf(s) >= 0));
      P.years[kind] = []; P.faint[kind] = [];
      for (let month = 1; month <= 12; month++) {
        const p = Object.assign({ opacity: 1, season: { look: plant.looks[month - 1] } }, plant.months);
        P.years[kind].push(part.stage(p, month, kind));
        P.faint[kind].push(part.stage(Object.assign({}, p, { opacity: 0.1 }), month, kind));
      }
      for (const s of P.years[kind]) if (s) stages.add(s);
      for (const stage of stages) {
        const b = { kind: kind, stage: stage };
        for (const lod of [2, 1]) {
          // Every variant the part has, by the viewer's own chance and by the one the
          // suite tries (tests/test_woody_parts.py), and the worst of them all.
          let bad = 0, y0 = 0, y1 = 0, r = 0, most = 0;
          for (let q = 0; q < 2 * P.variants; q++) {
            const B = handPen(lod), v = q %% P.variants, first = q < P.variants ? 1013 + (key + '/' + part.name).length * 131 : 7;
            part.build(B, { stage: stage, v: v, H: part.len, W: part.wid, kind: kind, rnd: mulberry32(first + v * 7919) });
            let tris = 0;
            for (const body of ['leaf', 'pig', 'fuzz']) {
              const Q = B[body];
              tris += Q.idx.length / 3;
              for (let i = 0; i < Q.pos.length; i += 3) {
                const x = Q.pos[i], y = Q.pos[i + 1], z = Q.pos[i + 2];
                if (!isFinite(x) || !isFinite(y) || !isFinite(z)) { bad++; continue; }
                y0 = Math.min(y0, y); y1 = Math.max(y1, y); r = Math.max(r, Math.hypot(x, z));
              }
              for (const c of Q.col) if (!isFinite(c) || c < 0) bad++;
              for (const i of Q.idx) if (i < 0 || i >= Q.pos.length / 3) bad++;
            }
            most = Math.max(most, tris);
          }
          b[lod === 2 ? 'full' : 'light'] = { tris: most, bad: bad, y0: y0 / part.len, y1: y1 / part.len, r: r / part.wid };
        }
        P.builds.push(b);
      }
    }
    row.parts.push(P);
  }
  out[key] = row;
}
console.log(JSON.stringify(out));
"""


def _family_chunks() -> list:
    """The families' chunks: what chunks.js lists after the layer and before the pond."""
    import re
    names = re.findall(r"'scene3d/([\w.-]+)'", (ROOT / "html" / "scene3d" / "chunks.js").read_text(encoding="utf-8"))
    return names[names.index("22k-woodyparts.js") + 1:names.index("23-pond.js")]


def plants(names: list) -> dict:
    """{model key: {months, looks, height, width}} for the plants named: each
    one's own recorded months as the scene carries them, and the season's look
    the scene gives it in each month of the year."""
    import model_references as mr
    rows = {r["scientific_name"]: r for r in json.loads(
        (ROOT / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    out = {}
    for sci in names:
        looks, p = [], {}
        for month in range(1, 13):
            scene = mr.scene_for(rows[sci], 0, month)
            # A vine is photographed on its host, which is what the cameras frame (V4.69).
            p = next((q for q in scene["plants"] if (q.get("species") or "").lower() == sci.lower()),
                     None) or mr._subject(scene, rows[sci])
            looks.append((p.get("season") or {}).get("look") or "")
        out[" ".join(sci.split()[:2]).lower()] = {
            "months": {k: p.get(k) or 0 for k in ("bloom_start", "bloom_end", "fruit_start", "fruit_end",
                                                  "fruit_held_until")},
            "looks": looks, "height": float(p.get("height_m") or 0), "width": float(p.get("canopy_m") or 0)}
    return out


def build(want: dict) -> dict:
    """Every part of the models in ``want`` built under Node: what main prints."""
    from tests import test_hand_models as t
    from tests._support import run_node
    chunks = [[name, t._js(name)] for name in _family_chunks()]
    return run_node(t._STUBS + t._js("15j-byhand.js") + t._js("22k-woodyparts.js")
                    + _JS % (json.dumps(chunks), json.dumps(want), json.dumps(list(STAGES))))


def _within(month: int, first: int, last: int) -> bool:
    return bool(first) and (month - first) % 12 <= (last - first) % 12


def year_faults(year: list, faint: list, months: dict, lasting: bool = False, keeps: bool = False) -> list:
    """What a part's year gets wrong, by tests/test_woody_parts.py's rules.
    ``keeps``: its dry fruit hangs on until the plant flowers again.
    ``lasting``: it stays on its plant for years (a cone), so it is there in
    every month and the rules of a year's flowers and fruit are not its."""
    out = []
    start, end = int(months.get("bloom_start") or 0), int(months.get("bloom_end") or 0)
    first, last = int(months.get("fruit_start") or 0), int(months.get("fruit_end") or 0)
    until = int(months.get("fruit_held_until") or 0)
    for stage in set(year) - {""} - set(STAGES):
        out.append(f"'{stage}' is not a stage the layer knows ({', '.join(STAGES)})")
    if set(faint) != {""}:
        out.append("nearly gone (opacity 0.1) it still carries " + ", ".join(sorted(set(faint) - {""})))
    if lasting:
        out += [f"month {k}: it lasts for years and is not there" for k in range(1, 13) if not year[k - 1]]
        out += [f"month {k}: in flower, and not recorded to be" for k in range(1, 13)
                if year[k - 1] == "flower" and not _within(k, start, end)]
        return out
    if start and any(year[k - 1] for k in range(1, 13) if _within(k, start, end)):
        if year[start - 1] not in ("bud", "flower"):
            out.append(f"its first month in flower ({start}) is '{year[start - 1]}', not 'bud' or 'flower'")
        if year[end - 1] not in ("flower", "late"):
            out.append(f"its last month in flower ({end}) is '{year[end - 1]}', not 'flower' or 'late'")
        if year[(start - 3) % 12] in ("flower", "late"):
            out.append(f"two months before it flowers it is '{year[(start - 3) % 12]}'")
    for k in range(1, 13):
        stage = year[k - 1]
        both = start and _within(k, start, end)            # recorded in flower and in fruit: either (a willow's, V5.16), or the last of one beside the first of the other
        over = first != last and k == last                  # the last of its fruit, gone by (an elm's seeds to straw, V5.02)
        if first and _within(k, first, last) and "fruit" in year and stage != "fruit" and not (both and stage == "flower" or (both or over) and stage == "late"):
            out.append(f"month {k} is in its fruit months and is '{stage}', not 'fruit'")
        if stage in ("green", "turn"):
            if start and _within(k, start, end):
                out.append(f"month {k} is '{stage}' while it is still in flower")
            elif first and not 0 < (first - k) % 12 < 6:
                out.append(f"month {k} is '{stage}' and is not before its fruit months")
        stays = keeps and start and _within(k, (last or end) % 12 + 1, (start - 2) % 12 + 1)      # (no fruit on record: from its last flowers, V5.19)
        if stage == "held" and not stays and not (until and _within(k, last % 12 + 1, until)):
            out.append(f"month {k} is 'held', past what is recorded ({until or 'nothing'})")
    return out


def build_faults(b: dict) -> list:
    out = []
    for lod, most in (("full", FULL_MOST), ("light", LIGHT_MOST)):
        g = b[lod]
        if g["bad"]:
            out.append(f"{lod}: {g['bad']} numbers that are not numbers")
        if g["y0"] < -0.1:
            out.append(f"{lod}: reaches {-g['y0']:.2f} of its length behind its own foot")
        if g["y1"] > 1.1:
            out.append(f"{lod}: {g['y1']:.2f} of the length it says it is")
        if g["r"] > 0.55:
            out.append(f"{lod}: reaches {g['r']:.2f} of its width from its axis (0.5 is its box's side)")
        if g["tris"] >= most:
            out.append(f"{lod}: {g['tris']:,.0f} triangles, not under {most:,}")
        if g["tris"] <= 8:
            out.append(f"{lod}: nothing drawn")
    if b["light"]["tris"] >= b["full"]["tris"] > 0:
        out.append("the lighter build is no lighter than the full one")
    return out


def faults(key: str, row: dict, plant: dict) -> list:
    """Everything wrong with one model, as lines to print."""
    if row is None:
        return ["no model is registered for it (is its chunk in chunks.js between 22k-woodyparts.js and "
                "23-pond.js, does it parse, is its key the first two words of the scientific name in lower case?)"]
    out = []
    for part in row["parts"]:
        for kind in row["kinds"]:
            who = part["name"] + (f" ({kind})" if kind else "")
            out += [f"{who}: {line}" for line in year_faults(part["years"][kind], part["faint"][kind], plant["months"],
                                                      part.get("lasting"), part.get("keeps"))]
        for b in part["builds"]:
            who = part["name"] + (f" ({b['kind']})" if b["kind"] else "") + f" {b['stage']}"
            out += [f"{who}: {line}" for line in build_faults(b)]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--all", action="store_true", help="every plant in woody_shots.json")
    args = ap.parse_args(argv)
    import shoot
    names = list(shoot.spec(woody=True)) if args.all else args.names
    if not names:
        ap.error("name a plant, or --all")
    want = plants(names)
    got = build(want)
    wrong = 0
    for name, said in got.pop("__broken"):
        print(f"left out, it does not parse or run: {name}: {said}")
    for key, row in got.items():
        plant = want[key]
        print(f"\n{key}  ({plant['height']:g} m tall, {plant['width']:g} m across)")
        if row is not None:
            bare = [m + 1 for m, look in enumerate(plant["looks"]) if look == "bare"]
            print("  out of leaf in months " + (", ".join(map(str, bare)) or "none"))
            for part in row["parts"]:
                print(f"  {part['name']}: {part['len'] * 100:g} cm by {part['wid'] * 100:g} cm, "
                      f"{part['variants']} variant{'s' if part['variants'] != 1 else ''}")
                for kind in row["kinds"]:
                    print("    the year" + (f" ({kind})" if kind else "") + ": "
                          + " ".join(f"{m + 1}:{s or '-'}" for m, s in enumerate(part["years"][kind])))
                for b in part["builds"]:
                    print(f"    {(b['kind'] + ' ' if b['kind'] else '') + b['stage']:<14} "
                          f"full {b['full']['tris']:>6,.0f}   lighter {b['light']['tris']:>5,.0f}")
        for line in faults(key, row, plant):
            wrong += 1
            print(f"      WRONG  {line}")
    print(f"\n{len(got)} models, {wrong} things wrong")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
