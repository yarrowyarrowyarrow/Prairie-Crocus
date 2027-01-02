"""
tests/test_perches.py — a bird sits where it can be seen, and holds on to its plant (V5.41, F584;
docs/plans/V5.41-birds-where-one-can-see-them.md).

Until V5.41 a bird was where Python has its plant: over the middle of it, at seven or eight
tenths of its height, on a twig of its own that began in the air. In July that is among the
leaves. Now the viewer finds it a place on the plant that is drawn (``html/scene3d/
21l-perches.js``), and here is held, on the crowns the viewer's own code grows for the trees
and shrubs the catalogue has a bird at, with that bird:

* **The place.** Just past the end of a real shoot, on a twig that leaves that shoot's wood and
  passes under its feet; a woodpecker on the bark of the trunk, facing it; over a plant too low
  to sit in, the ground beside it, on legs that stand.
* **That it is seen.** Asked without the viewer's own count of leaves: lines from somebody's eye
  to the bird, against every face of every leaf and stem. The middle of the plant is asked the
  same, and if that is as good the rest of this proves nothing.
* **The wind, and the way there.** It goes with its wood, its twig with it, and comes down where it
  then sits; from one frame to the next it is never somewhere else.
* **What it costs.** One search to a frame, none over again where nothing is to be found, and no bird
  that waits for ever on a plant that is not there.

With ``--all`` one of the owner's yards is put into the real viewer in July, and each of its
birds is clicked by its name: at least four fifths of it is to be seen from where the eye ends.
"""

import json
import math
import os
import pathlib
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from src import bird_body_plan as BP  # noqa: E402
from src import bird_forms  # noqa: E402
from tests._support import run_node, skip_without_node, slow, viewer_function  # noqa: E402

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"
_CORE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.core.js"
#: How tall each plant is built, in summers; 0 is grown.
_AGES = (4, 0, 7)


def _js(name: str) -> str:
    return (_S3D / name).read_text(encoding="utf-8")


def _rows(name: str) -> list:
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as fh:
        return [r for r in json.load(fh) if "_comment" not in r]


def _const(name: str, chunk: str) -> str:
    """The viewer's ``const <name> = {…};``, word for word."""
    return re.search(r"^const %s = \{.*?^\};" % name, _js(chunk), re.S | re.M).group(0) + "\n"


def _app(row: dict, **more) -> dict:
    """What a scene says of a bird's body."""
    return dict(BP.appearance(row["common_name"], row["scientific_name"]), anim="perch", **more)


def _grown(row: dict, years: int) -> dict:
    """A tree or a shrub of the catalogue, so many summers old (0 is grown), as a scene has it."""
    from src import shrub_habit, tree_habit, woody_growth
    sci = " ".join(row["scientific_name"].split()[:2]).lower()
    tall, wide = float(row["mature_height_m"]), 1.5 * float(row["spacing_m"])
    h, w = woody_growth.share(row, years, tall, wide)
    p = dict(row, height_m=tall * h, canopy_m=wide * w, mature_height_m=tall, mature_canopy_m=wide, x=0, y=0)
    shrub_habit.apply_shrub_habits([p])
    tree_habit.apply_tree_habits([p])
    return {"plant_id": 0, "common_name": row["common_name"], "species": sci, "genus": sci.split()[0], "plant_type": row["plant_type"],
            "height_m": p["height_m"], "canopy_m": p["canopy_m"], "x": 0, "y": 0, "drawn": p.get("drawn")}


def _pairs() -> list:
    """``[name, app, plant]``: each tree and shrub that a bird which perches has a record with, and
    one of its birds: turn about, so that every one of them comes. And who sits on tops or on
    trunks, at a grown tree as well."""
    from tests.test_woody_habit import WHOLE
    birds = {r["scientific_name"]: r for r in _rows("fauna_master.json") if r.get("taxon") == "bird"}
    build = {s: BP.plan_for(s, r["common_name"]) for s, r in birds.items()}
    perch = {s for s in birds if BP.STANCE[build[s]] in ("crown", "tree") and bird_forms.look_for(s, build[s])["legs"]["on"] != "air"}
    by: dict = {}
    for e in _rows("plant_fauna_master.json"):
        if e.get("fauna") in perch:
            by.setdefault(e["plant"], set()).add(e["fauna"])
    out, been = [], {s: 0 for s in perch}
    for row in _rows("plants_master.json"):
        if row["plant_type"] not in ("tree", "shrub") or row["common_name"] not in by or " ".join(row["scientific_name"].split()[:2]).lower() in WHOLE:
            continue
        who = min(sorted(by[row["common_name"]]), key=lambda s: been[s])
        top = BP.STANCE[build[who]] == "tree"
        p = _grown(row, _AGES[len(out) % len(_AGES)])
        if not p["drawn"] or p["drawn"]["body"] not in ("woody", "crown") or p["drawn"]["form"] == "mat" or p["height_m"] <= BP.LOW_PLANT_M:
            continue
        been[who] += 1
        app = _app(birds[who], top=top)
        out.append([birds[who]["common_name"], app, p])
        if top or app["look"]["legs"]["on"] == "trunk":
            out.append([birds[who]["common_name"], app, _grown(row, 0)])
    for i, (_name, _a, p) in enumerate(out):
        p["plant_id"] = 100 + i
    return out


def _viewer() -> str:
    """The chunks that grow a crown, build a bird and find it a place, and what of the animals' loop
    moves it, with no viewer."""
    from tests.test_woody_habit import _bodies
    return ("const REAL = await import(%s);\n" % json.dumps(_CORE.as_uri()) + _bodies() + "\n;Object.assign(THREE, REAL); const sceneNight = false;\n"
            + "\n;".join(_js(n) for n in ("07d-figures.js", "21b-insects.js", "21i-birdplumage.js", "21j-birdbody.js", "21k-birds.js")) + "\n"
            + _const("SEATS", "21g-seats.js") + viewer_function("seatChance", "21g-seats.js") + viewer_function("swayNow", "21g-seats.js") + _const("_WILD_MOVE", "07-wildlife.js")
            + "".join(viewer_function(n, "10d-cometo.js") for n in ("standsRound", "_inBody", "comeHidden"))
            + "".join(viewer_function(n, "07-wildlife.js") for n in ("flapWings", "critterHeading", "_wingState", "_birdAttitude", "boundRoom", "_footing", "animateWildlife"))
            + "".join(viewer_function(n, "18-flight.js") for n in ("_boutPhase", "boundOffset", "beatGain")) + viewer_function("wayRound", "18b-ways.js")
            + "".join(viewer_function(n, "08-modes.js") for n in ("buildCritterObstacles", "resolveCritterCollision")) + viewer_function("_crownPoints", "15b-anchors.js") + r"""
const INSECT_KINDS = new Set(), GOES_WATCHED = 1.7, _MAX_DIVE = 0.6, _PERCH_PITCH = 0.45, _WV = new THREE.Vector3(), lastTerrain = null, MAT_PRESETS = { bark: { wind: 0.05 } }, _WALK_LINES = new Set();
const windUniforms = { uTime: { value: 0 }, uWindAmp: { value: 0 }, uWindDir: { value: new THREE.Vector2(0.82, 0.57) }, uGust: { value: 0 }, uWindLean: { value: 1 }, uHasShelter: { value: 0 } }, leeAt = () => 1;
const terrainHeightAt = () => 0, _goesGround = () => SNOW, standing = (p) => !p.gone, updateWildSpeedChip = () => {}, _labelNow = () => {}, _wildDt = () => DT, seatsAfresh = () => { _seatsMay = SEATS.frame; }, bodyHeightOf = (p) => p.height_m, ringNearest = () => ({ d: 9 });
let SNOW = 0, _seatsMay = 1e9, _wildClock = 0, DT = 1 / 30, EYE = null, wildlifeGroup = new THREE.Group(), wildlifeCritters = [], lastSceneObj = { plants: [] }, wildLabelsOn = false;
let critterObstacles = [], BARE = false; const _CROWN_CACHE = new Map(), leafless = () => BARE;
const comeEye = (c) => (EYE && EYE.c === c ? EYE.o : null), hosts = new Map(), vineHostOf = (p) => hosts.get(p), seatFor = () => null, seatNow = () => {};
"""
            + _js("21l-perches.js") + r"""
// A plant as it is drawn: its two shapes, and how large they stand there.
const grow = (p, x, z, turned) => {
  const made = (p.drawn.body === 'crown' ? buildCrownGeo : buildWoodyGeo)(p, 0), leaves = made.foliageGeo, wood = made.branchGeo || made.stemGeo;
  p.x = x; p.y = -z; hosts.set(p, { geos: [leaves, wood], x: x, gy: 0, z: z, sxz: p.canopy_m / 2 / leaves.userData.unitHalfWidth, sy: p.height_m, rotY: turned || 0 });
  return p;
};
// A bird as the viewer has it, with these for its round: [[plant, [x, height, z]]].
const bird = (name, app, stops, seed, made) => {
  const obj = made || makeBird(app), at = stops.map(([, q]) => new THREE.Vector3(...q)), shadow = new THREE.Object3D(); obj.position.copy(at[0]); obj.rotation.order = 'YXZ';
  obj.userData.critterInfo = { name: name, kind: 'bird', stops: stops.map(([p]) => p && { id: p.plant_id, name: p.common_name }), onId: null };
  const c = { obj: obj, shadow: shadow, pos: at[0].clone(), route: at, ri: 0, dwell: 0, anim: 'perch', seed: seed, wanderPh: 1, speed: 1.3, bodyR: 0.05, beatPhase: 0.3, flight: { hz: 12, style: 'bounding', burst: 6, pause_s: 0.3, dip_m: 0.12 } };
  wildlifeGroup.add(obj); wildlifeCritters.push(c); return c;
};
const clear = () => { wildlifeCritters = []; wildlifeGroup = new THREE.Group(); hosts.clear(); _seatsMay = 1e9; critterObstacles = []; };
""")


_PLACES = r"""
const v = new THREE.Vector3(), out = { rows: [] };
let looks = 0; { const open = _pcOpen; _pcOpen = (...q) => { looks++; return open(...q); }; }       // what a search costs, and no clock says it
// Whether a line from a to b meets any of these faces: [ax, ay, az, edge, edge] of each.
const faces = (geos, H) => { const F = []; for (const g of geos) { const P = g.attributes.position.array, I = g.index ? g.index.array || g.index : Array.from({ length: P.length / 3 }, (_, i) => i), k = [H.sxz, H.sy, H.sxz];
  for (let i = 0; i + 2 < I.length; i += 3) { const q = [0, 1, 2].map((j) => [0, 1, 2].map((m) => P[3 * I[i + j] + m] * k[m])); F.push(...q[0], ...[1, 2].flatMap((j) => [0, 1, 2].map((m) => q[j][m] - q[0][m]))); } } return Float64Array.from(F); };
const meets = (F, a, d, from) => { let near = 2; for (let i = 0; i < F.length; i += 9) {
  const e1x = F[i + 3], e1y = F[i + 4], e1z = F[i + 5], e2x = F[i + 6], e2y = F[i + 7], e2z = F[i + 8], hx = d[1] * e2z - d[2] * e2y, hy = d[2] * e2x - d[0] * e2z, hz = d[0] * e2y - d[1] * e2x, det = e1x * hx + e1y * hy + e1z * hz;
  if (Math.abs(det) < 1e-12) continue;
  const sx = a[0] - F[i], sy = a[1] - F[i + 1], sz = a[2] - F[i + 2], u = (sx * hx + sy * hy + sz * hz) / det; if (u < 0 || u > 1) continue;
  const qx = sy * e1z - sz * e1y, qy = sz * e1x - sx * e1z, qz = sx * e1y - sy * e1x, w = (d[0] * qx + d[1] * qy + d[2] * qz) / det; if (w < 0 || u + w > 1) continue;
  const t = (e2x * qx + e2y * qy + e2z * qz) / det; if (t > from && t < near) near = t; } return near; };
// How much of a bird is seen from each of twelve sides, by somebody three metres off (or as far as it is high): so many of the points of its coat.
const sides = (F, pts) => { const mid = [0, 1, 2].map((m) => pts.reduce((s, p) => s + p[m], 0) / pts.length), off = Math.max(3, mid[1]); return Array.from({ length: 12 }, (_, k) => { const a = Math.PI * k / 6, eye = [mid[0] + off * Math.cos(a), 1.6, mid[2] + off * Math.sin(a)]; return pts.filter((p) => meets(F, p, [0, 1, 2].map((m) => eye[m] - p[m]), 0.003) > 1).length / pts.length; }); };
const own = (H, x, y, z) => { const c = Math.cos(H.rotY), s = Math.sin(H.rotY), dx = x - H.x, dz = z - H.z; return [dx * c - dz * s, y - H.gy, dx * s + dz * c]; };
// Sixteen points of its feathers, where it now sits.
const coat = (c, H) => { const pts = []; c.obj.updateMatrixWorld(true); c.obj.traverseVisible((m) => { if (m.name !== 'coat') return; const P = m.geometry.attributes.position; for (let i = 0; i < 16; i++) { v.fromBufferAttribute(P, Math.floor((i + 0.5) * P.count / 16)).applyMatrix4(m.matrixWorld); pts.push(own(H, v.x, v.y, v.z)); } }); return pts; };
for (const [name, app, p] of PAIRS) {
  clear(); const high = (app.top ? 1 : 0.72) * p.height_m; grow(p, 2, -3, 0.7); lastSceneObj = { plants: [p] };
  const c = bird(name, app, [[p, [2, high, -3]]], 77), H = hosts.get(p), before = looks, t0 = performance.now(); perchesNow();
  const s = c.perch.seat, S = c.obj.userData.sits, k = c.obj.scale.x, span = S.span * k, row = { name, plant: p.common_name, tall: p.height_m, on: s.on, span, ms: performance.now() - t0, looks: looks - before };
  const pts = coat(c, H);
  const F = faces(H.geos, H), W = H.geos[1].userData.twigs, A = W.at, kx = W.sxz * H.sxz, ky = W.sy * H.sy, foot = own(H, s.F.x, s.F.y, s.F.z); row.high = foot[1];
  row.seen = sides(F, pts); row.middle = sides(F, pts.map((q) => [q[0] - foot[0], q[1] - foot[1] + high, q[2] - foot[2]]));
  if (s.twig) {
    // How far its feet are from the nearest shoot's end, and its twig's from that shoot and from its feet.
    let near = 9, at = 0; for (let i = 0; i < A.length; i += 15) { const d = Math.hypot(A[i] * kx - foot[0], A[i + 1] * ky - foot[1], A[i + 2] * kx - foot[2]); if (d < near) { near = d; at = i; } }
    const h = own(H, s.hinge.x, s.hinge.y, s.hinge.z), line = (q) => { let best = 9; for (let i = 0; i < A.length; i += 15) { const a = [A[i + 3] * kx, A[i + 4] * ky, A[i + 5] * kx], b = [A[i] * kx - a[0], A[i + 1] * ky - a[1], A[i + 2] * kx - a[2]], l = b[0] ** 2 + b[1] ** 2 + b[2] ** 2 || 1, t = Math.max(0, Math.min(1, [0, 1, 2].reduce((w, m) => w + (q[m] - a[m]) * b[m], 0) / l)); best = Math.min(best, Math.hypot(...[0, 1, 2].map((m) => q[m] - a[m] - t * b[m]))); } return best; };
    const T = s.twig.geometry.attributes.position; s.twig.updateMatrixWorld(true); let root = 9; for (let i = 0; i < T.count; i++) root = Math.min(root, v.fromBufferAttribute(T, i).applyMatrix4(s.twig.matrixWorld).distanceTo(s.hinge));
    // (how much higher its top is, right under them: a line straight down)
    const r = S.perch.r * k, one = [], at0 = c.obj.position.clone().sub(s.off), I = s.twig.geometry.index.array; for (let i = 0; i + 2 < I.length; i += 3) { const q = [0, 1, 2].map((j) => v.fromBufferAttribute(T, I[i + j]).applyMatrix4(s.twig.matrixWorld).toArray()); one.push(...q[0], ...[1, 2].flatMap((j) => [0, 1, 2].map((m) => q[j][m] - q[0][m]))); }
    const down = 4 * r - 8 * r * meets(one, [at0.x + 0.11 * r, at0.y + 4 * r, at0.z + 0.07 * r], [0, -8 * r, 0], 0), up = 8 * r * meets(one, [at0.x + 0.11 * r, at0.y - 4 * r, at0.z + 0.07 * r], [0, 8 * r, 0], 0) - 4 * r;
    Object.assign(row, { near, hinge: line(h), root, over: down, thick: down - up, r, out: Math.hypot(foot[0], foot[2]) });
  }
  if (s.on === 'trunk') {              // how far the bark is under its feet, straight into the wood, which is where it looks
    const look = own(H, H.x - Math.sin(s.yaw), H.gy, H.z - Math.cos(s.yaw)), bark = faces([H.geos[1]], H); row.bark = 0.3 * meets(bark, foot.map((m, i) => m - 0.1 * look[i]), look.map((m) => 0.3 * m), 0) - 0.1;
  }
  // Another of its kind beside it, and it again.
  const as = () => { const o = new THREE.Group(); o.userData = Object.assign({}, c.obj.userData); o.scale.copy(c.obj.scale); return o; }, spot = s.spot.clone(), come = (seed) => { const d = bird(name, app, [[p, [2, high, -3]]], seed, as()); perchesNow(); return d.perch.seat.spot.distanceTo(spot); };
  row.other = come(78); clear(); hosts.set(p, H); row.again = come(77);
  if (s.on === 'shoot' && p.height_m > 2.5 && p.height_m < 5) row.heights = [1, 2, 3, 4, 5, 6].map((seed) => { clear(); hosts.set(p, H); const d = bird(name, app, [[p, [2, high, -3]]], seed, as()); perchesNow(); return d.perch.seat.F.y; });
  out.rows.push(row);
}
// A shrub as Stylised draws it: lumps on a stem, that say nothing of twigs; in its leaves, and bare.
{
  const balls = [[0.3, 0, 0.7, 0], [0.24, 0.26, 0.45, 0.04], [0.24, -0.16, 0.42, 0.2]], join = (gs) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(gs.flatMap((q) => Array.from(q.attributes.position.array))), 3)); return g; };
  const lumps = join(balls.map(([r, x, y, z]) => new THREE.IcosahedronGeometry(r, 1).translate(x, y, z))), stem = new THREE.CylinderGeometry(0.015, 0.03, 0.66, 7, 3).translate(0, 0.33, 0), p = { plant_id: 7, common_name: 'Lumps', plant_type: 'shrub', height_m: 2.4, canopy_m: 2.2, x: 2, y: 3 };
  const H = { geos: [lumps, stem], x: 2, gy: 0, z: -3, sxz: 2.2, sy: 2.4, rotY: 0.7 }, [name, app] = PAIRS.find((r) => r[0] === 'Cedar Waxwing'); lastSceneObj = { plants: [p], month: 7 };
  out.lumps = [false, true].map((bare) => { BARE = bare; return Array.from({ length: 12 }, (_, seed) => {
    clear(); hosts.set(p, H); const c = bird(name, app, [[p, [2, 1.7, -3]]], seed); perchesNow(); const s = c.perch.seat, foot = own(H, s.F.x, s.F.y, s.F.z), hinge = own(H, s.hinge.x, s.hinge.y, s.hinge.z);
    const pts = coat(c, H);
    const deep = (q) => Math.max(...balls.map(([r, x, y, z]) => 1 - Math.hypot(q[0] / 2.2 - x, q[1] / 2.4 - y, q[2] / 2.2 - z) / r)), off = (q) => Math.hypot(q[0], q[2]);
    return { on: s.on, foot: deep(foot), hinge: deep(hinge), stem: [off(foot), off(hinge), foot[1]], seen: Math.max(...sides(faces(bare ? [stem] : H.geos, H), pts)) }; }); });
  BARE = false;
}
console.log(JSON.stringify(out));
"""


_MOVES = r"""
const out = {}, v = new THREE.Vector3(), q = new THREE.Vector3(), plant = (name) => structuredClone(PAIRS.find((r) => r[2].common_name === name)[2]), high = (p) => 0.72 * p.height_m;
const names = (c) => JSON.stringify([c.route.map((r) => r.toArray()), c.obj.userData.critterInfo.stops, c.obj.userData.critterInfo.onId]);
let searches = 0; { const look = _pcLeaves; _pcLeaves = (crown) => { searches++; return look(crown); }; }
const frame = (ms) => { _wildClock += ms === undefined ? 1000 * DT : ms; windUniforms.uTime.value = _wildClock / 1000; animateWildlife(_wildClock); wildlifeGroup.updateMatrixWorld(true); };
// A point of a shape, where it is in the yard; and which of them is the nearest to a place.
const point = (m, i) => v.fromBufferAttribute(m.geometry.attributes.position, i).applyMatrix4(m.matrixWorld), nearest = (m, to) => { let best = 0, d = 9; for (let i = 0; i < m.geometry.attributes.position.count; i++) { const e = point(m, i).distanceTo(to); if (e < d) { d = e; best = i; } } return best; };
const feet = (c, s) => q.copy(c.obj.position).sub(s.off), lowest = (m) => { let y = 9; for (let i = 0; i < m.geometry.attributes.position.count; i++) y = Math.min(y, point(m, i).y); return y; };

// ── a round of two shrubs, in the wind ──
{
  clear(); const a = grow(plant('Chokecherry'), 0, 0, 0.4), b = grow(plant('Silverberry'), 7, 1, 1.9); lastSceneObj = { plants: [a, b] }; buildCritterObstacles(); windUniforms.uWindAmp.value = 0.6;
  const c = bird('Cedar Waxwing', WAXWING, [[a, [0, high(a), 0]], [b, [7, high(b), 1]]], 5), was = names(c), r = out.round = { far: 0, turn: 0, tip: 0, gap: 0, root: 0, sways: 0, folded: true, spread: true, left: [], comes: [], calls: 0, twigs: 0 };
  const p0 = new THREE.Vector3(); let last = null, seat = null, tip = 0, root = 0, R0 = null, T0 = null, near = 0, yaw = 0, pitch = 0, lo = null, hi = null; perchesNow(); wildlifeGroup.updateMatrixWorld(true);
  for (let i = 0; i < 90 * 30; i++) {
    const before = searches; frame(); r.calls = Math.max(r.calls, searches - before);
    const g = c.perch, o = c.obj, sits = g.at === 'sit', s = g.seat; if (last) { r.far = Math.max(r.far, o.position.distanceTo(p0)); r.turn = Math.max(r.turn, Math.abs(Math.atan2(Math.sin(o.rotation.y - yaw), Math.cos(o.rotation.y - yaw)))); r.tip = Math.max(r.tip, Math.abs(o.rotation.x - pitch)); }
    p0.copy(o.position); yaw = o.rotation.y; pitch = o.rotation.x;
    if (sits && s !== seat) { seat = s; root = nearest(s.twig, s.hinge); tip = nearest(s.twig, feet(c, s)); R0 = null; lo = hi = null; r.left.push([c.ri, s.spot.toArray()]); if (last) r.comes.push((i - near) * DT); }
    if (sits) {                          // (the wood of its plant goes so far over where its twig leaves it: 21g-seats.js's copy of the shader)
      const to = windUniforms.uWindDir.value, a = swayNow(s.sways[1], s.sways[0], s.sways[2], 0.05, s.H.x, s.H.z) * s.H.sxz, over = new THREE.Vector3(a * to.x, 0, a * to.y);   // (the wind's way, however the shrub is turned: V5.44)
      if (!R0) { R0 = point(s.twig, root).clone().sub(s.hinge).sub(over); T0 = point(s.twig, tip).clone().sub(feet(c, s)); }
      r.root = Math.max(r.root, point(s.twig, root).sub(s.hinge).sub(over).distanceTo(R0)); r.gap = Math.max(r.gap, T0.length(), point(s.twig, tip).sub(feet(c, s)).distanceTo(T0));
      lo = lo ? lo.min(o.position) : o.position.clone(); hi = hi ? hi.max(o.position) : o.position.clone(); r.sways = Math.max(r.sways, hi.distanceTo(lo)); r.folded = r.folded && o.userData._flying === false;
    }
    else r.spread = r.spread && o.userData._flying === true;
    if (!sits && Math.hypot(s.spot.x - o.position.x, s.spot.z - o.position.z) > PERCHES.lands + 0.1) near = i;
    last = g.at; r.twigs = Math.max(r.twigs, wildlifeGroup.children.filter((m) => m.name === 'twig').length);
  }
  r.same = names(c) === was; windUniforms.uWindAmp.value = 0;
}

// ── from the trunk of one tree to another's, and a third right between them ──
{
  clear(); const a = grow(structuredClone(PAIRS.filter((r) => r[2].common_name === 'Paper Birch').pop()[2]), 0, 0, 0.4), b = Object.assign(structuredClone(a), { x: 12 }); hosts.set(b, Object.assign({}, hosts.get(a), { x: 12 }));
  lastSceneObj = { plants: [a, b, { plant_id: 998, plant_type: 'tree', height_m: 30, canopy_m: 1, x: 6, y: 0 }] }; buildCritterObstacles();
  const c = bird('Northern Flicker', FLICKER, [[a, [0, 2.5, 0]], [b, [12, 2.5, 0]]], 5), r = out.trunks = { far: 0, slow: 9, deep: 0, own: 9, on: [] }, p0 = new THREE.Vector3(), lately = []; c.bodyR = 0.25; perchesNow();
  for (let i = 0; i < 60 * 30; i++) {
    const sat = c.perch.at === 'sit'; p0.copy(c.obj.position); frame(); const o = c.obj.position; r.far = Math.max(r.far, o.distanceTo(p0)); r.deep = Math.max(r.deep, 0.32 + c.bodyR - Math.hypot(c.pos.x - 6, c.pos.z));
    if (c.perch.at === 'sit' && !sat) r.on.push(c.ri + c.perch.seat.on);
    if (c.perch.at !== 'air') { lately.length = 0; continue; }
    { const H = c.perch.old.H, s = c.perch.old.spot; r.own = Math.min(r.own, Math.hypot(c.pos.x - H.x, c.pos.z - H.z) - Math.hypot(s.x - H.x, s.z - H.z)); }      // (how much nearer to the middle of its own than it sat)
    lately.push(Math.hypot(o.x - p0.x, o.z - p0.z) / (_WILD_MOVE.perch.spd * c.speed * DT)); if (lately.length > 15) lately.shift(); if (lately.length === 15) r.slow = Math.min(r.slow, lately.reduce((s, k) => s + k) / 15);
  }
}

// ── three that come at once ──
{
  clear(); const a = grow(plant('Chokecherry'), 0, 0, 0.4); lastSceneObj = { plants: [a] }; const all = [1, 2, 3].map((k) => bird('Cedar Waxwing', WAXWING, [[a, [0, high(a), 0]]], 60 + k)), r = out.three = { calls: [], shown: [] };
  for (let i = 0; i < 8; i++) { const was = searches; frame(); r.calls.push(searches - was); r.shown.push(all.filter((c) => c.obj.visible).length); }
  r.apart = Math.min(...all.flatMap((c, i) => all.slice(i + 1).map((d) => c.obj.position.distanceTo(d.obj.position))));
  // Who has one perch stays on it, and looks for no other.
  const was = searches, at = all.map((c) => c.perch.seat); for (let i = 0; i < 60 * 30; i++) frame(); r.more = searches - was; r.stays = all.every((c, i) => c.perch.seat === at[i]);
}

// ── a plant of its round is not there; and one on which there is no place ──
{
  clear(); const a = grow(plant('Chokecherry'), 0, 0, 0.4), gone = Object.assign(plant('Silverberry'), { gone: true }), b = grow(plant('Silverberry'), 7, 1, 1.9); gone.plant_id = 999; gone.x = 4; gone.y = -6; lastSceneObj = { plants: [a, gone, b] };
  const c = bird('Cedar Waxwing', WAXWING, [[a, [0, high(a), 0]], [gone, [4, 1.9, 6]], [b, [7, high(b), 1]]], 5), r = out.gone = { sat: {} }; let was = searches;
  for (let i = 0; i < 150 * 30; i++) { frame(); if (c.perch.at === 'sit') { const k = c.ri; r.sat[k] = (r.sat[k] || 0) + 1; if (k === 1) { r.on = c.perch.seat.on; r.twig = c.obj.userData.sits.twig.visible; r.off = Math.max(r.off || 0, c.obj.position.distanceTo(c.route[1])); } } }
  r.searches = searches - was;
  // It has given up the way to one of them (18b-ways.js), and the next is the one that is not there.
  for (let i = 0; i < 60 * 30 && !(c.perch.at === 'air' && c.ri === 0); i++) frame();
  for (let i = 0; i < 15; i++) frame(); c.ri = 1; r.hangs = 0; r.gave = null;
  for (let i = 0; i < 20 * 30 && !r.gave; i++) { frame(); if (Math.hypot(c.pos.x - 4, c.pos.z - 6) < PERCHES.lands) r.hangs += DT; if (c.perch.at === 'sit') r.gave = [c.ri, c.perch.seat.on, c.obj.position.distanceTo(c.route[1])]; }
  clear(); const d = grow(plant('Chokecherry'), 0, 0, 0.4); lastSceneObj = { plants: [d] }; const best = _pcBest; _pcBest = () => null; const e = bird('Cedar Waxwing', WAXWING, [[d, [0, high(d), 0]]], 5); was = searches;
  for (let i = 0; i < 20 * 30; i++) frame(); _pcBest = best; r.none = searches - was; r.there = [e.perch.seat.on, e.obj.visible, e.obj.position.distanceTo(e.route[0])];
  for (let i = 0; i < 5 * 30; i++) frame(); r.then = e.perch.seat.on;           // (and when there is one, it takes it)
  clear(); const f = bird('Cedar Waxwing', WAXWING, [[null, [0, 1, 0]]], 5); Object.assign(f.obj.userData.critterInfo, { stops: [], onId: 0 }); frame(); r.nobody = [f.perch.seat && f.perch.seat.on, f.obj.visible];
}

// ── another body of the same plant: a year on ──
{
  clear(); const a = grow(plant('Chokecherry'), 0, 0, 0.4); lastSceneObj = { plants: [a] }; const c = bird('Cedar Waxwing', WAXWING, [[a, [0, high(a), 0]]], 5), r = out.year = { far: 0 }; for (let i = 0; i < 30; i++) frame();
  const was = c.obj.position.clone(), p0 = was.clone(); hosts.set(a, Object.assign({}, hosts.get(a), { sxz: 1.15 * hosts.get(a).sxz, sy: 1.1 * hosts.get(a).sy })); r.twig = c.perch.seat.twig;
  for (let i = 0; i < 90; i++) { frame(); r.far = Math.max(r.far, c.obj.position.distanceTo(p0)); p0.copy(c.obj.position); }
  r.moved = was.distanceTo(c.obj.position); r.on = [c.perch.at, c.perch.seat.on, c.perch.seat.H === hosts.get(a)]; r.twig = r.twig !== c.perch.seat.twig && wildlifeGroup.children.filter((m) => m.name === 'twig').length;
}

// ── a shrub half in the snow ──
{
  clear(); const a = grow(plant('Silverberry'), 0, 0, 0.4), r = out.snow = []; lastSceneObj = { plants: [a] };
  for (const deep of [0, 0.7, 2].map((k) => k * a.height_m)) { SNOW = deep; const at = [1, 2, 3, 4, 5, 6].map((seed) => { const c = bird('Cedar Waxwing', WAXWING, [[a, [0, high(a), 0]]], seed); perchesNow(); wildlifeCritters = []; return c.perch.seat; }); r.push([deep, Math.min(...at.map((s) => s.F.y)), at.map((s) => s.on)]); } SNOW = 0;
}

// ── a plant too low to sit in, and a shrub after it ──
{
  clear(); const low = { plant_id: 7, common_name: 'Woodland Strawberry', height_m: 0.15, canopy_m: 0.6, x: 3, y: -2 }, b = grow(plant('Chokecherry'), 0, 0, 0.4); lastSceneObj = { plants: [low, b] };
  const c = bird('American Robin', ROBIN, [[low, [3, 0, 2]], [b, [0, high(b), 0]]], 5), S = c.obj.userData.sits, r = out.ground = { shown: [] }, shows = () => [S.stands.mesh.visible, S.holds.visible, S.twig.visible, !!c.perch.seat.twig]; perchesNow(); wildlifeGroup.updateMatrixWorld(true);
  r.on = c.perch.seat.on; r.low = lowest(S.stands.mesh); r.coat = Math.min(...c.obj.children.flatMap((g) => (g.visible ? g.children.filter((m) => m.name === 'coat') : [])).map(lowest)); r.off = Math.hypot(c.obj.position.x - 3, c.obj.position.z - 2); r.shown.push(shows());
  for (let i = 0; i < 40 * 30 && !(c.ri === 1 && c.perch.at === 'sit'); i++) frame(); r.then = [c.perch.seat.on, c.ri]; r.shown.push(shows());
}
console.log(JSON.stringify(out));
"""


def _run(body: str) -> dict:
    return run_node("(async () => {\n" + _viewer() + body + "\n})().catch((e) => { console.error(e); process.exit(1); });")


@skip_without_node
class WhereItSits(unittest.TestCase):
    """Each tree and shrub that a bird has a record with, in the leaves of July, and a bird at it."""

    @classmethod
    def setUpClass(cls):
        cls.pairs = _pairs()
        got = _run("const PAIRS = %s;" % json.dumps(cls.pairs) + _PLACES)
        cls.rows, cls.lumps = got["rows"], got["lumps"]

    def _each(self, check, *on):
        rows = [row for row in self.rows if not on or row["on"] in on]
        for row in rows:
            with self.subTest(f"{row['name']} at {row['plant']}, {row['tall']:.1f} m"):
                check(row)
        return rows

    def test_what_was_tried(self):
        self.assertGreaterEqual(len(self.rows), 20)
        self.assertGreaterEqual(len({row["name"] for row in self.rows}), 15)
        self.assertEqual({row["on"] for row in self.rows}, {"shoot", "top", "trunk"}, "one of them is where Python has it")

    def test_at_the_end_of_a_shoot(self):
        def check(row):
            self.assertLess(row["near"], 0.2, "farther than a hand from any shoot")
            self.assertGreater(row["near"], 0.04, "in among its last leaves")
        self._each(check, "shoot", "top")

    def test_on_a_twig_that_leaves_that_shoot(self):
        """Until V5.41 it brought one that began in the air."""
        def check(row):
            self.assertLess(row["hinge"], 0.003, "its twig begins in the air")
            self.assertLess(row["root"], 1.8 * row["r"], "its twig does not get there")
            self.assertLess(abs(row["over"]), 0.005, "its feet are not on its twig")
            self.assertLess(row["thick"], 0.021 if row["on"] == "shoot" else 0.05, "a twig like a post")
        self._each(check, "shoot", "top")

    def test_it_is_seen(self):
        """From three metres off: most of it from one side at least. And where Python has its
        plant it would not be, or this proves nothing."""
        def check(row):
            self.assertGreaterEqual(max(row["seen"]), 0.75, [round(v, 2) for v in row["seen"]])
        best = [max(row["seen"]) for row in self._each(check)]
        self.assertGreater(sum(best) / len(best), 0.93, best)
        # … and from half of all sides.
        half = sorted(sorted(row["seen"])[6] for row in self.rows)
        self.assertGreater(half[len(half) // 2], 0.75, half)
        was = [max(row["middle"]) for row in self.rows if row["on"] == "shoot"]
        self.assertLess(sum(was) / len(was), 0.4, was)
        self.assertLess(sum(1 for v in was if v >= 0.75), 6, was)

    def test_no_higher_than_one_looks(self):
        def check(row):
            self.assertGreater(row["high"], 0.5 if row["tall"] > 1 else 0.3)
            self.assertLess(row["high"], 3.6 if row["tall"] < 12 else 5.5 if row["plant"] != "Lodgepole Pine" else 12)     # (whose lowest shoots are as high as that)
        self._each(check, "shoot", "trunk")

    def test_not_by_the_ground_and_not_over_ones_head(self):
        """Where a crown has shoots at every height, and six birds come."""
        rows = [row for row in self.rows if row.get("heights")]
        self.assertGreaterEqual(len(rows), 6)
        for row in rows:
            with self.subTest(f"{row['name']} at {row['plant']}, {row['tall']:.1f} m"):
                self.assertGreater(min(row["heights"]), 1.1, row["heights"])
                self.assertLess(max(row["heights"]), 2.7, row["heights"])

    def test_who_looks_out_has_the_top(self):
        rows = self._each(lambda row: self.assertGreater(row["high"], 0.9 * row["tall"]), "top")
        self.assertGreaterEqual(len(rows), 4)
        self.assertGreater(max(row["tall"] for row in rows), 15, "no grown tree among them")

    def test_a_woodpecker_is_on_the_bark(self):
        """And looks into it: what is measured is how far the wood is from its feet, straight ahead of it."""
        rows = self._each(lambda row: self.assertLess(abs(row["bark"]), 0.006), "trunk")
        self.assertGreaterEqual(len(rows), 1)

    def test_the_same_place_again_and_another_for_another(self):
        def check(row):
            self.assertLess(row["again"], 1e-9)
            if row["on"] != "top":               # (of which there is one)
                self.assertGreater(row["other"], 0.25, "two on one place")
        self._each(check)

    def test_on_a_crown_of_solid_lumps(self):
        """As Stylised has it: on a twig out of one of them, and bare on one out of its stem. Its
        lumps are not drawn then, and it does not sit where they would be."""
        green, bare = self.lumps
        for got in green + bare:
            self.assertEqual(got["on"], "shoot", got)
            self.assertGreaterEqual(got["seen"], 0.75, got)
        self.assertGreaterEqual(len({tuple(got["stem"]) for got in green}), 4, "always at the same place")
        for got in green:
            self.assertLess(got["foot"], -0.05, "its feet are in a lump")
            self.assertGreater(got["foot"], -0.8, "it hangs in the air beside it")
            self.assertGreater(got["hinge"], 0, "its twig begins in the air")
        for got in bare:
            foot, hinge, high = got["stem"]
            self.assertLess(foot, 0.25, "it sits at a lump that is not there")
            self.assertLess(hinge, 0.07, "its twig begins in the air")
            self.assertLess(high, 2.4 * 0.66 + 0.15)

    def test_what_a_search_costs(self):
        """No picture waits for one: so many lines through its crown, however large that is (and a few ms)."""
        self._each(lambda row: self.assertLess(row["looks"], 7500))


@skip_without_node
class HowItGoes(unittest.TestCase):
    """The animals' own loop (07-wildlife.js), thirty times a second."""

    @classmethod
    def setUpClass(cls):
        birds = {r["common_name"]: r for r in _rows("fauna_master.json")}
        cls.got = _run("const PAIRS = %s, WAXWING = %s, FLICKER = %s, ROBIN = %s;" % (
            json.dumps([q for q in _pairs() if q[2]["common_name"] in ("Chokecherry", "Silverberry", "Paper Birch")]),
            json.dumps(_app(birds["Cedar Waxwing"])), json.dumps(_app(birds["Northern Flicker"])), json.dumps(_app(birds["American Robin"], stands=True))) + _MOVES)

    def test_its_twig_goes_with_the_wind_and_it_with_its_twig(self):
        got = self.got["round"]
        self.assertGreater(got["sways"], 0.01, "no wind: this proves nothing")
        self.assertLess(got["root"], 0.003, "its twig has left the wood")
        self.assertLess(got["gap"], 0.008, "it does not go with its twig")

    def test_from_one_to_the_next(self):
        got = self.got["round"]
        self.assertGreaterEqual(len(got["left"]), 12, "it hardly got anywhere")
        self.assertEqual({k for k, _ in got["left"]}, {0, 1})
        # It is never somewhere else of a sudden, and it does not stand in the air before it comes down.
        self.assertLess(got["far"], 0.15)
        self.assertLess(got["turn"], 0.75)
        self.assertLess(got["tip"], 0.25)
        self.assertLess(max(got["comes"]), 1.0, "it hangs in the air where it is to sit")
        self.assertTrue(got["folded"] and got["spread"], got)
        self.assertEqual(got["twigs"], 2, "the twigs of its last places are left behind")          # (the one it left, until it is down)

    def test_from_a_trunk_to_a_trunk_and_past_a_third(self):
        """Off its own as fast as it flies and no faster, where it was put half a metre from it in one
        frame; not through that one, nor through the one between the two; and without a stop."""
        got = self.got["trunks"]
        self.assertGreaterEqual(len(got["on"]), 6, "it hardly got anywhere")
        self.assertEqual(set(got["on"]), {"0trunk", "1trunk"})
        self.assertLess(got["far"], 0.17, "it is somewhere else of a sudden")
        self.assertGreater(got["slow"], 0.7, "it hangs before the stem")
        self.assertLess(got["deep"], 0.01, "it goes through it")
        self.assertGreater(got["own"], -0.02, "it goes through its own")

    def test_not_always_on_the_same_shoot(self):
        """A small shrub has two or three that are seen as well as its best, a large one more."""
        many = []
        for k in (0, 1):
            at = [spot for q, spot in self.got["round"]["left"] if q == k]
            many.append(len([spot for i, spot in enumerate(at) if all(math.dist(spot, was) > 0.2 for was in at[:i])]))
        self.assertGreaterEqual(min(many), 2, many)
        self.assertGreaterEqual(max(many), 4, many)

    def test_what_is_said_of_it_stays(self):
        """The plants a card names, and the lines to them, are Python's."""
        self.assertTrue(self.got["round"]["same"])

    def test_one_search_to_a_picture(self):
        self.assertEqual(self.got["round"]["calls"], 1)
        three = self.got["three"]
        self.assertEqual((three["calls"], three["shown"]), ([1, 1, 1, 0, 0, 0, 0, 0], [1, 2, 3, 3, 3, 3, 3, 3]))
        self.assertGreater(three["apart"], 0.3, "two on one place")
        self.assertEqual((three["more"], three["stays"]), (0, True), "it looks for a place where it has one")

    def test_a_plant_that_is_not_there(self):
        """It waits a little for it, sits where Python has it, on a twig of its own, and goes on."""
        gone = self.got["gone"]
        self.assertEqual(sorted(gone["sat"]), ["0", "1", "2"], "it got no farther")
        self.assertEqual((gone["on"], gone["twig"]), ("stop", True))
        self.assertLess(gone["off"], 0.05)
        self.assertLess(gone["searches"], 40)
        self.assertEqual(gone["nobody"], ["stop", True], "one that names no plant waits for it")

    def test_it_gives_up_its_way_and_the_next_plant_is_not_there(self):
        gone = self.got["gone"]
        self.assertEqual(gone["gave"][:2], [1, "stop"])
        self.assertLess(gone["gave"][2], 0.05)
        self.assertLess(gone["hangs"], 1.2, "it beats its wings where it is to sit")

    def test_no_place_on_it(self):
        """Then it looks again before long, and not in every picture."""
        gone = self.got["gone"]
        self.assertLessEqual(gone["none"], 12)
        self.assertEqual(gone["there"][:2], ["stop", True])
        self.assertLess(gone["there"][2], 0.05)
        self.assertEqual(gone["then"], "shoot")

    def test_its_plant_is_drawn_anew(self):
        """The slider moved on a year: it is on the new one, by where it was, and was never away."""
        year = self.got["year"]
        self.assertEqual(year["on"], ["sit", "shoot", True])
        self.assertLess(year["far"], 0.1)
        self.assertTrue(0.005 < year["moved"] < 0.4, year)
        self.assertEqual(year["twig"], 1)

    def test_not_in_the_snow(self):
        bare, half, under = self.got["snow"]
        self.assertEqual([set(on) for _, _, on in (bare, half, under)], [{"shoot"}, {"shoot"}, {"stop"}])
        self.assertGreater(half[1], half[0] + 0.05)
        self.assertLess(bare[1], half[0], "they all sit that high without it: this proves nothing")

    def test_on_the_ground_by_a_low_plant(self):
        """On legs that stand, with no twig; and on a twig again at its next plant, a shrub."""
        low = self.got["ground"]
        self.assertEqual((low["on"], low["then"]), ("ground", ["shoot", 1]))
        self.assertEqual(low["shown"], [[True, False, False, False], [False, True, False, True]])
        self.assertLess(abs(low["low"]), 0.002, "its feet are not on the ground")
        self.assertGreater(low["coat"], 0, "its feathers are in the ground")
        self.assertLess(low["off"], 0.3 + 0.1)


#: After the yard of tests/test_come_to_it.py: everybody where it belongs, for a picture; and then a click on each name.
_BY_NAME = """
insectsNow(); const birds = () => wildlifeCritters.filter((c) => c.anim === 'perch'); out.now = birds().map((c) => [c.obj.userData.critterInfo.name, c.perch.at, c.obj.visible]);
for (const name of sc.who) {
  const c = animal(name), plants = JSON.stringify(c.route.map((p) => p.toArray())), to = new THREE.Vector3(); for (let i = 0; i < 600 && c.perch.at !== 'sit'; i++) tick(33.4);
  c.dwell = 30; click(name); await follow(3); to.subVectors(camera.position, c.obj.position).setY(0).normalize();        // (it stays there: what it does when it flies on is another test's)
  out.rows.push({ name, on: c.perch.seat.on, far: far(c), follows: following(), seen: seen(c.obj), faces: -to.x * Math.sin(c.perch.seat.yaw) - to.z * Math.cos(c.perch.seat.yaw), same: plants === JSON.stringify(c.route.map((p) => p.toArray())) });
}
return out;"""


@slow("one of the owner's yards in the real viewer")
class TestByItsName(unittest.TestCase):
    """Each bird of a yard in July, clicked in the list, from where the eye has come to."""

    @classmethod
    def setUpClass(cls):
        import datetime
        import render_yard as ry
        from tests.test_come_to_it import _THE_YARD
        from tests.test_quick_scene import _BUILT, _PAGE
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        ry.use_throwaway_database()
        from src import garden_list, scene_wildlife
        from src.project import load_project
        from src.scene_contract import build_scene
        from src.scene_dossier import build_dossier
        scene = build_scene(load_project(os.path.join(ROOT, "docs", "walks", "the-pond-and-the-year.perma.geojson")), year=5, when=datetime.datetime(2026, 7, 21, 13, 0))
        scene["animals"] = scene_wildlife.wildlife_for_scene(scene)
        scene["cards"], scene["garden"] = build_dossier(scene), garden_list.build(scene)
        cls.who = scene["who"] = [a["name"] for a in scene["animals"] if a["kind"] == "bird" and a["app"]["anim"] == "perch"]
        srv = ry.Server({"/__yard/yard.json": scene, "/__yard/perches.js": (_BUILT + _THE_YARD + _BY_NAME).encode(), "/__perches.html": (_PAGE % ("", "perches")).encode()})
        try:
            cls.said = ry.run_live(srv, "__perches.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def test_each_is_seen(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))
        self.assertGreaterEqual(len(self.who), 3)
        self.assertEqual(self.got["now"], [[name, "sit", True] for name in self.who], "not one of them is on its way in a picture")
        for row in self.got["rows"]:
            with self.subTest(row["name"]):
                self.assertTrue(row["follows"] and row["same"], row)
                self.assertNotEqual(row["on"], "stop", "where Python has it")
                self.assertLess(row["far"], 4)
                self.assertGreater(row["seen"], 0.7, row)
                if row["on"] != "trunk":                 # (who clings to one looks into the wood)
                    self.assertGreater(row["faces"], 0, "one comes to its back")
        self.assertGreater(sum(row["seen"] for row in self.got["rows"]) / len(self.who), 0.8, self.got["rows"])


if __name__ == "__main__":
    unittest.main()
