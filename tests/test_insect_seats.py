"""
tests/test_insect_seats.py — an insect sits on the plant that is drawn (V5.30, F568;
docs/plans/V5.30-insects-with-bodies-of-their-own.md).

Until V5.30 it stopped in the air over the middle of its plant. Now a flower is found among
the points of the plant's own shape (``html/scene3d/21g-seats.js``) and the insect is where
that flower is in every frame (``21h-goings.js``). What could go wrong, and is held here:

* **The place.** On a daisy it is on top, on a spike it holds on to the side, in a cup it is
  over the middle, on a leaf it lies flat. Four shapes are made for it, in the numbers a
  plant's own shape is in.
* **The wind.** The graphics card bends a plant, and nobody can ask it where a flower went.
  So the sum is done twice, in the shader (``01b-surface.js``) and in ``seatNow``, and here
  the shader's own text is worked out beside it, for a plant however it is turned, for a flower
  on a shrub, and for one that reaches along its plant: the two drift otherwise, and a bee stays
  behind when its flower leans. The grass between them (``grassSways``) is worked out as well.
* **The round.** With ``--all`` a yard is put into the real viewer with one of every sort of
  insect, and is gone through frame by frame for half a minute of its own time.
"""

import json
import os
import pathlib
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tests._support import (run_node, skip_without_node, slow,  # noqa: E402
                            viewer_function)

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"
_CORE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.core.js"


def _chunk(name: str) -> str:
    return (_S3D / name).read_text(encoding="utf-8")


def _shader_wind() -> dict:
    """What ``01b-surface.js`` writes into a plant's program (``own``), into that of something that
    sits on one (``host``), of something that reaches along one (``bends``) and of the grass between
    them (``grass``), its GLSL turned into JavaScript: each word of it stands, and what is left to us
    is what the card's own functions do, and what it does to two numbers at once. And from where the
    shade on such a plant is looked up (``shade``), which it says once three.js has worked the place out."""
    chunk = _chunk("01b-surface.js")
    wind = chunk[chunk.index("function applyWindShader("):chunk.index("\n}\n", chunk.index("function _windSway(")) + 3]
    glsl = run_node("const windUniforms = {};\n" + wind + """
const text = (into, host) => { const s = { uniforms: {}, vertexShader: into }; applyWindShader(s, 0.1, 1, host, '', true); return s.vertexShader.split('\\n{\\n')[1].split('\\n}')[0]; };
const shade = (() => { const s = { uniforms: {}, vertexShader: '#include <worldpos_vertex>' }; applyWindShader(s, 0.1, 1, false, '', true); return s.vertexShader.split('#include <worldpos_vertex>')[1].replace(/#(ifdef USE_SHADOWMAP|endif)/g, ''); })();
console.log(JSON.stringify({ own: text('#include <begin_vertex>', false), host: text('#include <project_vertex>', true), bends: text('#include <project_vertex>', 'bends'),
  grass: grassSways('aAt.xz', 'tall', 'up').slice(2, -2), shade }));""")
    shade = glsl.pop("shade").strip()
    out = {"shade": re.sub(r"^worldPosition\.xyz -= mat3\((\w+)\) \* (\w+);$", r"{ const by = times(\1, \2); worldPosition.x -= by.x; worldPosition.y -= by.y; worldPosition.z -= by.z; }", shade)}
    for which, text in glsl.items():
        text = re.sub(r"#ifdef USE_INSTANCING\n(.*?)\n\s*#else\n.*?#endif", r"\1", text, flags=re.S)
        text = re.sub(r"#ifdef USE_INSTANCING\n(.*?)\n\s*#endif", r"\1", text, flags=re.S)
        text = re.sub(r"\(([\w.]+)\.xz - (\w+)\.xy\) / (\w+\.w)", r"less(xz(\1), \2, \3)", text)
        text = re.sub(r"\((\w+)\.xz\)\.", r"xz(\1).", text)
        text = re.sub(r"([\w\[\]]+)\.xz \+= (.*) \* uWindDir;", r"{ const go = \2; \1.x += go * uWindDir.x; \1.z += go * uWindDir.y; }", text)
        text = re.sub(r"(vec2\(dot\(.*?\)\)) / (max\(.*\));", r"less(\1, vec2(0, 0), \2);", text)
        text = re.sub(r"([\w\[\]]+)\.xz\b", r"xz(\1)", text).replace(".xyz", "")
        text = text.replace("transformed += windBy;", "transformed.x += windBy.x; transformed.y += windBy.y; transformed.z += windBy.z;")
        text = text.replace("mat3(instanceMatrix) * windBy", "times(instanceMatrix, windBy)")
        out[which] = re.sub(r"\b(float|vec[234]) (?=\w+ =)", "let ", text)
    return out


_SHAPES = """
const PETAL = [0.9, 0.85, 0.95, 1], GREEN = [0.2, 0.5, 0.15, 0], LEAF = [0.25, 0.55, 0.2, 1];
const body = () => ({ pos: [], nor: [], col: [], w: 4 });
const dab = (b, p, n, c) => { b.pos.push(...p); b.nor.push(...n); b.col.push(...c); };
const stem = (b, x, z, h) => { for (let i = 0; i <= 60; i++) for (let k = 0; k < 6; k++) dab(b, [x + 0.002 * Math.cos(k), h * i / 60, z + 0.002 * Math.sin(k)], [Math.cos(k), 0, Math.sin(k)], GREEN); };
// A daisy: its petals lie flat round its middle.
const daisy = (b, x, z, h, r) => { stem(b, x, z, h); for (let i = 1; i <= 12; i++) for (let k = 0; k < 40; k++) { const a = 2 * Math.PI * k / 40; dab(b, [x + r * i / 12 * Math.cos(a), h, z + r * i / 12 * Math.sin(a)], [0, 1, 0], PETAL); } };
// A spike: florets all round its stem, `from` to `to`.
const spike = (b, x, z, from, to, r) => { stem(b, x, z, to); for (let y = from; y <= to; y += 0.004) for (let k = 0; k < 14; k++) { const a = 2 * Math.PI * k / 14 + y * 40; dab(b, [x + r * Math.cos(a), y, z + r * Math.sin(a)], [Math.cos(a), 0.1, Math.sin(a)], PETAL); } };
// A cup, open at the top.
const cup = (b, x, z, h, r, deep) => { stem(b, x, z, h); for (let i = 1; i <= 14; i++) for (let k = 0; k < 30; k++) { const t = i / 14, a = 2 * Math.PI * k / 30; dab(b, [x + r * Math.sqrt(t) * Math.cos(a), h + deep * t, z + r * Math.sqrt(t) * Math.sin(a)], [-0.7 * Math.cos(a), 0.7, -0.7 * Math.sin(a)], PETAL); } };
// A leaf, `s` 1 or -1: whichever side its points say is out.
const leaf = (b, y, n, s) => { const u = new THREE.Vector3(...n).normalize(), e = new THREE.Vector3(1, 0, 0).cross(u).normalize(), f = new THREE.Vector3().crossVectors(u, e);
  for (let i = -10; i <= 10; i++) for (let k = -10; k <= 10; k++) { const p = e.clone().multiplyScalar(0.004 * i).addScaledVector(f, 0.004 * k); dab(b, [p.x, y + p.y, p.z], [s * u.x, s * u.y, s * u.z], LEAF); } };
const seats = (b, want, m) => seatsIn(seatPoints([b], want), m || 1, want);
const out = {};
let b = body(); daisy(b, 0.1, -0.05, 0.4, 0.016); out.daisy = seats(b, 'flower');
b = body(); spike(b, 0, 0, 0.3, 0.55, 0.011); out.spike = seats(b, 'flower');
b = body(); cup(b, 0, 0, 0.3, 0.026, 0.03); out.cup = seats(b, 'flower');
b = body(); stem(b, 0, 0, 0.4); out.stem = seats(b, 'flower'); out.tip = seats(b, 'tip');
const tilted = [0.5, 0.8, 0.2]; out.leaf = [1, -1].map((s) => { const q = body(); leaf(q, 0.2, tilted, s); return seats(q, 'leaf')[0]; }); out.tilted = new THREE.Vector3(...tilted).normalize().toArray();
b = body(); for (let i = 0; i < 9; i++) daisy(b, 0.0037 + 0.06 * (i %% 3), 0.0053 + 0.06 * Math.floor(i / 3), 0.3071 + 0.03 * i, 0.016); out.many = seats(b, 'flower');
// The same in a shape's own units, of which one is 0.4 m.
const small = body(); small.pos = b.pos.map((v) => v / 0.4); small.nor = b.nor; small.col = b.col; out.scaled = seats(small, 'flower', 0.4).map((s) => s.map((v, i) => (i < 3 ? v * 0.4 : v)));
// A plant that has no model of its own: its faces, and nothing above `top`.
const g = new THREE.BufferGeometry(), P = []; for (let i = 0; i < 60; i++) P.push(0.01, 0.03 * i, 0, 0.02, 0.03 * i, 0.01, 0, 0.03 * i, 0.02); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => (i %% 3 === 1 ? 1 : 0)), 3));
out.faces = [Math.max(...seatFaces(g, 1.6).map((q) => q[1])), Math.max(...seatFaces(g, 0.1).map((q) => q[1]))];

// ── the wind ──
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), sin = Math.sin, max = Math.max, vec2 = (x, y) => ({ x, y }), vec4 = (...a) => { const [x, y, z, w] = a.length > 1 ? a : a[0]; return { x, y, z, w }; };
const COLS = 7, ROWS = 5, keep = Uint8Array.from({ length: COLS * ROWS }, (_, i) => (i * 53 + 17) %% 256);
// A card's look into a sheet of one byte to a place, `LinearFilter` and held at its edge: of the four places round the point, each by its nearness.
const texture2D = (_, uv) => { let r = 0; for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) {
  const near = (at, k, n) => { const u = clamp(at * n - 0.5, 0, n - 1); return Math.max(0, 1 - Math.abs(u - k)); }; r += near(uv.x, i, COLS) * near(uv.y, j, ROWS) * keep[j * COLS + i] / 255; } return { r }; };
const vec3 = (x, y, z) => ({ x, y, z }), cos = Math.cos, abs = Math.abs, card = (body) => (...a) => { const u = windUniforms, r = u.uShelterRect.value;
  return body({ uTime: u.uTime.value, uWindAmp: u.uWindAmp.value, uWindLean: u.uWindLean.value, uWindDir: u.uWindDir.value, uGust: u.uGust.value, uHasShelter: u.uHasShelter.value, uShelter: 0, uShelterRect: { x: r.x, y: r.y, z: r.z, w: r.w } }, ...a); };
const xz = (v) => (Array.isArray(v) ? { x: v[0], y: v[2] } : { x: v.x, y: v.z }), dot = (a, b) => a.x * b.x + a.y * b.y, length = (v) => Math.hypot(v[0], v[1], v[2]), less = (a, b, by) => ({ x: (a.x - b.x) / by, y: (a.y - b.y) / by });
const times = (m, v) => ({ x: m[0][0] * v.x + m[1][0] * v.y + m[2][0] * v.z, y: m[0][1] * v.x + m[1][1] * v.y + m[2][1] * v.z, z: m[0][2] * v.x + m[1][2] * v.y + m[2][2] * v.z });
// A point of a plant, in the plant's own frame: where the program has it, and how far that is in the yard's. And a flower's point
// on a crown, and one of something that reaches along its plant, in the yard's; and a point of the grass between them.
const own = card(({ uTime, uWindAmp, uWindLean, uWindDir, uGust, uHasShelter, uShelter, uShelterRect }, position, uSway, uNod, instanceMatrix) => { const transformed = { ...position }; let windMoved;
  %(own)s
  return [transformed, windMoved]; });
const host = card(({ uTime, uWindAmp, uWindLean, uWindDir, uGust, uHasShelter, uShelter, uShelterRect }, mvPosition, aHost, aAt) => {
  %(host)s
  return mvPosition; });
const bends = card(({ uTime, uWindAmp, uWindLean, uWindDir, uGust, uHasShelter, uShelter, uShelterRect }, mvPosition, aHost, aAt) => {
  %(bends)s
  return mvPosition; });
const grass = card(({ uTime, uWindAmp, uWindLean, uWindDir, uGust, uHasShelter, uShelter, uShelterRect }, transformed, aAt, tall, up, uSway) => {
  %(grass)s
  return transformed; });
const shade = (worldPosition, windMoved, modelMatrix) => {
  %(shade)s
  return worldPosition; };
const rows = (e) => [0, 4, 8, 12].map((o) => e.slice(o, o + 4)), some = mulberry32(530), lean = (by) => by * (some() - 0.5);
const numbers = (...list) => ({ getX: (i) => list[i][0], getY: (i) => list[i][1], getZ: (i) => list[i][2], getW: (i) => list[i][3] }), M = new THREE.Matrix4(), other = new THREE.Matrix4(), HOST = [0, 0, 0, 0], AT = [0, 0, 0, 0];
const s = { mesh: { instanceMatrix: { array: null }, geometry: { attributes: { aHost: numbers([0, 0, 0, 0], HOST), aAt: numbers([0, 0, 0, 0], AT) } } }, i: 1 };
// A moment of some wind, and a plant that stands somewhere, turned and stretched and leaning a little, with a point on it.
const wind = (n) => { const a = 7 * some(), u = windUniforms; u.uTime.value = 400 * some(); u.uWindAmp.value = 0.45 + some(); u.uGust.value = some(); u.uWindLean.value = n %% 3 ? 1 : 0; u.uWindDir.value.set(Math.sin(a), Math.cos(a));
  u.uHasShelter.value = n %% 2; u.uShelter.value = { image: { data: keep, width: COLS, height: ROWS } }; u.uShelterRect.value.set(-8, -6, 15, 11); return [Math.sin(a), Math.cos(a)]; };
const stands = () => { M.compose(new THREE.Vector3(24 * some() - 12, lean(1), 24 * some() - 12), new THREE.Quaternion().setFromEuler(new THREE.Euler(lean(0.3), 7 * some(), lean(0.3))), new THREE.Vector3(0.6 + some(), 0.6 + some(), 0.6 + some())); s.mesh.instanceMatrix.array = [...other.elements, ...M.elements]; };
const at = (x, y, z, u, more) => Object.assign(s, { x, y, z, ux: u[0], uy: u[1], uz: u[2], k: 0, nods: false, host: false }, more);
const A = new THREE.Vector3(), U = new THREE.Vector3(), V = new THREE.Vector3(), still = new THREE.Vector3(), W = new THREE.Vector3(), apart = (p, q) => Math.hypot(p.x - q.x, p.y - q.y, p.z - q.z);
const off = { plant: 0, nods: 0, crown: 0, bends: 0, grass: 0, along: 0, moved: 0, shade: 0 }, far = { plant: 0, nods: 0, crown: 0, bends: 0, grass: 0, along: 0 }; let lee = 0, down = 0, turned = 0;
for (let n = 0; n < 4000; n++) {
  const to = wind(n), sheltered = n %% 2, k = 0.2 * some(), nods = (n >> 1) %% 2; stands(); const e = M.elements; if (leeAt(e[12], e[14]) < 0.99) lee++;
  // … a plant that is drawn by its own row: one that nods (a wildflower's model) and one that does not.
  at(0.6 * lean(1), 1.5 * some() + 0.02, 0.6 * lean(1), [0, 1, 0], { k, nods: !!nods }); still.set(s.x, s.y, s.z); const [q, moved] = own(still, k, nods, rows(e)), name = nods ? 'nods' : 'plant';
  seatNow(s, A, U); const there = W.copy(q).applyMatrix4(M), was = V.copy(still).applyMatrix4(M); off[name] = Math.max(off[name], apart(A, there)); off.moved = Math.max(off.moved, Math.hypot(there.x - was.x - moved.x, there.y - was.y - moved.y, there.z - was.z - moved.z));
  // (Its shade is looked up where it is at rest, as the sun's shadow was drawn of it, whatever turn the yard it stands in has.)
  { const G = new THREE.Matrix4().compose(new THREE.Vector3(lean(9), lean(1), lean(9)), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 7 * some(), 0)), new THREE.Vector3(1, 1, 1));
    off.shade = Math.max(off.shade, apart(shade(there.clone().applyMatrix4(G), moved, rows(G.elements)), was.clone().applyMatrix4(G))); }
  far[name] = Math.max(far[name], apart(there, was)); if (nods) down = Math.max(down, (was.y - there.y) / Math.max(1e-3, Math.hypot(there.x - was.x, there.z - was.z)));
  // … a flower that sits on a crown, and one that reaches along the plant it is on.
  HOST.splice(0, 4, 24 * some() - 12, 24 * some() - 12, 7 * some(), 0.5 + some());
  for (const which of ['crown', 'bends']) {
    AT.splice(0, 4, ...(which === 'crown' ? [1.4 * some(), lean(1), lean(1), k] : [lean(1), 0.5 + some(), 0, k])); at(0.3 * lean(1), some(), 0.3 * lean(1), [0, 1, 0], { host: which === 'crown' ? true : 'bends' });
    const p = new THREE.Vector3(s.x, s.y, s.z).applyMatrix4(M), r = (which === 'crown' ? host : bends)(p.clone(), vec4(HOST), vec4(AT)); off[which] = Math.max(off[which], apart(seatNow(s, A), r)); far[which] = Math.max(far[which], apart(p, r));
  }
  // … and the grass that is no plant of anybody's: as a plant that stands there and gives as much.
  { const foot = { x: 24 * some() - 12, z: 24 * some() - 12 }, tall = 0.1 + some(), up = some(), g = grass({ x: 0, y: 0, z: 0 }, foot, tall, up, 0.11), go = tall * swayNow(up, 0, 0, 0.11, foot.x, foot.z);
    off.grass = Math.max(off.grass, Math.hypot(g.x - go * to[0], g.z - go * to[1])); far.grass = Math.max(far.grass, Math.hypot(g.x, g.z)); }
  // … and what is drawn by itself on a plant without a model of its own (a flower, its back, its stalk) goes, at each point, as the plant does there.
  { const it = {}, x = 24 * some() - 12, z = 24 * some() - 12, gy = lean(1), turn = 7 * some(), wide = 0.5 + some(), high = 0.5 + some(); noteBloomBody(it, null, x, gy, z, wide, high, turn, k);
    const B = new THREE.Matrix4().compose(new THREE.Vector3(x, gy, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), turn), new THREE.Vector3(wide, high, wide)), its = ridesOn(new THREE.BufferGeometry(), [{}, it]).attributes, row = (a) => Array.from(a.array.slice(4, 8));
    const p = new THREE.Vector3(0.6 * lean(1), some(), 0.6 * lean(1)), rest = p.clone().applyMatrix4(B), goes = new THREE.Vector3().copy(own(p, k, 0, rows(B.elements))[0]).applyMatrix4(B), r = bends(rest.clone(), vec4(row(its.aHost)), vec4(row(its.aAt)));
    off.along = Math.max(off.along, apart(goes, r)); far.along = Math.max(far.along, apart(rest, r)); }
}
out.wind = { off, far, lee, down };

// ── and which way is up there: as a flower's face is that lies square to it, its four corners moved each by itself ──
let tilt = 0, stood = 0;
for (let n = 0; n < 1500; n++) {
  wind(3 * n + 1); stands(); const u = new THREE.Vector3(lean(0.8), 1, lean(0.8)).normalize(), e1 = new THREE.Vector3(1, 0, 0).cross(u).normalize(), e2 = new THREE.Vector3().crossVectors(u, e1);
  at(0.25 * lean(1), 0.45 + 0.4 * some(), 0.25 * lean(1), u.toArray(), { k: 0.09, nods: true }); still.set(s.x, s.y, s.z);
  const go = (a, b) => { const p = still.clone().addScaledVector(e1, a * 1e-4).addScaledVector(e2, b * 1e-4); return p.copy(own(p, 0.09, 1, rows(M.elements))[0]).applyMatrix4(M); };
  const face = go(1, 0).sub(go(-1, 0)).cross(go(0, 1).sub(go(0, -1))).normalize(); seatNow(s, A, U); if (face.dot(U) < 0) face.negate(); tilt = Math.max(tilt, Math.acos(Math.min(1, face.dot(U))));
  seatNow(Object.assign(s, { k: 0 }), A, V); stood = Math.max(stood, Math.acos(Math.min(1, Math.abs(face.dot(V)))));
}
out.up = [tilt, stood];

// ── all of one yard go one way, and none stands alone ──
windUniforms.uHasShelter.value = 0; windUniforms.uWindLean.value = 1; windUniforms.uWindAmp.value = 1.2; windUniforms.uGust.value = 0.5; windUniforms.uWindDir.value.set(0.6, 0.8);
{ const T = Array.from({ length: 240 }, (_, i) => i * 0.25), hears = (x, z) => T.map((t) => { windUniforms.uTime.value = t; return swayNow(0.8, 0, 0, 0.09, x, z); }), mean = (a) => a.reduce((p, q) => p + q, 0) / a.length;
  const like = (a, b) => { const p = mean(a), q = mean(b); return a.reduce((v, x, i) => v + (x - p) * (b[i] - q), 0) / Math.sqrt(a.reduce((v, x) => v + (x - p) ** 2, 0) * b.reduce((v, x) => v + (x - q) ** 2, 0)); };
  const all = Array.from({ length: 60 }, (_, i) => hears(0.4 * (i %% 10), 0.5 * Math.floor(i / 10))), slow = (a) => a.map((_, i) => mean(a.slice(Math.max(0, i - 3), i + 4)));
  out.together = { back: Math.max(...all.map((a) => a.filter((v) => v < 0).length / a.length)), mean: mean(all.map(mean)), beside: mean(all.slice(1).map((a, i) => like(slow(a), slow(all[i])))), same: Math.max(...all.slice(1).map((a, i) => like(a, all[i]))) };
  // Where nobody knows the wind it swings about upright, as it did.
  windUniforms.uWindLean.value = 0; out.together.nobody = mean(all.map((_, i) => mean(hears(0.4 * (i %% 10), 0.5 * Math.floor(i / 10))))); windUniforms.uWindLean.value = 1;
  // A gust goes over the yard with the wind: when it is heard a metre further on, by the sway a second long.
  const long = (x, z) => Array.from({ length: 1200 }, (_, i) => { windUniforms.uTime.value = i * 0.1; const g = windUniforms.uGust.value, v = swayNow(0.8, 0, 0, 0.09, x, z); return v; }), smooth = (a) => a.map((_, i) => mean(a.slice(Math.max(0, i - 8), i + 9)));
  const here = smooth(long(0, 0)), on = smooth(long(0.6 * 3, 0.8 * 3)); let best = [-2, 0]; for (let lag = -40; lag <= 40; lag++) { const c = like(here.slice(60, 1100), on.slice(60 + lag, 1100 + lag)); if (c > best[0]) best = [c, lag / 10]; } out.together.goes = best; }

// ── the same chance for the same three, and a stay that is a number ──
out.chance = [seatChance(7, 3, 1) === seatChance(7, 3, 1), new Set(Array.from({ length: 200 }, (_, n) => seatChance(1000, n, 1))).size, Math.min(...Array.from({ length: 200 }, (_, n) => seatChance(n, 2, 1))), Math.max(...Array.from({ length: 200 }, (_, n) => seatChance(n, 2, 1)))];
out.goes = Object.entries(GOES).map(([k, g]) => [k, Number.isFinite(g.stay * 1.4 + (g.flowers[1] - 1) * g.stay) && Number.isFinite(0 * g.stay), g.flowers[0] >= 1 && g.flowers[1] >= g.flowers[0]]);
out.after = [[{ form: 'dragonfly' }, 'nectar'], [{ form: 'damselfly' }, 'cover'], [{ form: 'bumble' }, 'nectar'], [{ form: 'bumble' }, 'pollen'], [{ form: 'moth' }, 'larval_host'], [{ form: 'ladybeetle' }, 'cover'], [{ form: 'aphids', anim: 'still' }, 'nectar']].map(([c, rel]) => _goesFor(c, rel));
console.log(JSON.stringify(out));
"""


@skip_without_node
class TestWhereAnInsectSits(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        code = viewer_function("mulberry32", "01-core.js") + _chunk("21g-seats.js") + _chunk("21h-goings.js") + "const window = {}, _BLOOM_BODY = new Map();\n" + "".join(
            viewer_function(name, "15b-anchors.js") for name in ("noteBloomBody", "swayFrame", "ridesOn"))
        cls.out = run_node(
            "(async () => {\nconst THREE = await import(%s);\n"
            "const windUniforms = { uTime: { value: 0 }, uWindDir: { value: new THREE.Vector2(0.82, 0.57) }, uWindAmp: { value: 1 }, uWindLean: { value: 1 }, uGust: { value: 0.35 }, uShelter: { value: null }, uShelterRect: { value: new THREE.Vector4(0, 0, 1, 1) }, uHasShelter: { value: 0 } };\n"
            "%s\n%s\n})().catch((e) => { console.error(e); process.exit(1); });"
            % (json.dumps(_CORE.as_uri()), code, _SHAPES % _shader_wind()))

    def test_on_top_of_a_daisy(self):
        for x, y, z, ux, uy, uz, _ in self.out["daisy"]:
            self.assertAlmostEqual(y, 0.4, delta=0.004, msg="it is not on the petals")
            self.assertGreater(uy, 0.9, "its back is not to the sky")
            self.assertLess(((x - 0.1) ** 2 + (z + 0.05) ** 2) ** 0.5, 0.017)
        self.assertGreaterEqual(len(self.out["daisy"]), 1)

    def test_on_the_side_of_a_spike(self):
        """There is more of the spike over it, so it holds on beside it, and not all on one side."""
        seats = self.out["spike"]
        self.assertGreaterEqual(len(seats), 4)
        low = [s for s in seats if s[1] < 0.52]
        self.assertGreaterEqual(len(low), 3)
        for x, y, z, ux, uy, uz, _ in low:
            far = (x * x + z * z) ** 0.5
            self.assertAlmostEqual(far, 0.011, delta=0.005, msg=f"{y:.3f} up it is {far * 1000:.0f} mm from the stem")
            self.assertGreater((ux * x + uz * z) / far, 0.6, "its back is not turned outward")
            self.assertLess(abs(uy), 0.75)
        self.assertGreater(len({(x > 0, z > 0) for x, _, z, *_ in seats}), 1, "all of them on one side")

    def test_over_the_middle_of_a_cup(self):
        x, y, z, ux, uy, uz, _ = self.out["cup"][0]
        self.assertLess((x * x + z * z) ** 0.5, 0.013, "nearer the side of it than the middle")
        self.assertTrue(0.3 <= y <= 0.335, y)
        self.assertGreater(uy, 0.85)

    def test_flat_on_a_leaf(self):
        """Whichever side of it the model calls out, its back is to the sky."""
        for seat in self.out["leaf"]:
            self.assertGreater(sum(a * b for a, b in zip(seat[3:6], self.out["tilted"])), 0.98)

    def test_a_stem_is_no_flower(self):
        self.assertEqual(self.out["stem"], [])
        self.assertGreater(self.out["tip"][0][1], 0.38, "a lookout is at the top")

    def test_two_are_two_places(self):
        seats = self.out["many"]
        self.assertGreaterEqual(len(seats), 9, "nine daisies")
        for i, a in enumerate(seats):
            for b in seats[:i]:
                self.assertGreater(sum((p - q) ** 2 for p, q in zip(a[:3], b[:3])) ** 0.5, 0.0279)
        self.assertEqual([s[6] for s in seats], sorted((s[6] for s in seats), reverse=True), "the best first")

    def test_a_shape_in_units_of_its_own(self):
        """A hand-made model is one unit high, whatever the plant's height."""
        self.assertEqual(len(self.out["scaled"]), len(self.out["many"]))
        for a, b in zip(self.out["scaled"], self.out["many"]):
            for p, q in zip(a[:6], b[:6]):
                self.assertAlmostEqual(p, q, delta=1e-3)

    def test_a_tree_is_sat_on_low_down(self):
        high, low = self.out["faces"]
        self.assertLessEqual(high, 1.6)
        self.assertGreater(high, 1.5)
        self.assertGreater(low, 1.7, "too little of it is that low: then wherever there is any")

    def test_it_goes_with_the_wind_as_the_shader_has_it(self):
        wind = self.out["wind"]
        for what, by in wind["off"].items():             # (what rides along a plant has its place in the card's own short numbers)
            self.assertLess(by, 1e-4 if what == "along" else 1e-9, "a plant that leans is shaded as if it stood elsewhere" if what == "shade"
                            else f"{what}: 01b-surface.js bends a plant one way and 21g-seats.js its insects another")
        for what, far in wind["far"].items():
            self.assertGreater(far, 0.05, f"{what}: there was no wind to go with")
        self.assertGreater(wind["lee"], 300, "none of it was behind a windbreak")
        self.assertRegex(_chunk("01b-surface.js"), r"_SHELTER_TEX\.magFilter = THREE\.LinearFilter")
        self.assertGreater(wind["down"], 0.1, "a stem that goes over does not take its head down")

    def test_its_back_goes_over_with_the_flower(self):
        """A head dips as its stem goes over, and who sits on it is tilted as the face of it is."""
        apart, stood = self.out["up"]
        self.assertGreater(stood, 0.12, "nothing tilted")
        self.assertLess(apart, 0.35 * stood, "the insect's back is not as the flower under it lies")

    def test_one_wind_over_the_yard(self):
        """V5.44 (F367): until then no two plants went the same way, and none the wind's."""
        yard = self.out["together"]
        self.assertGreater(yard["mean"], 0.01, "they do not lean with the wind")
        self.assertLess(yard["back"], 0.12, "one leans into the wind for more than a moment")
        self.assertGreater(yard["beside"], 0.5, "a gust that one plant has its neighbour has not")
        self.assertLess(yard["same"], 0.998, "two of them move as one")
        self.assertAlmostEqual(yard["nobody"], 0, delta=0.1 * yard["mean"], msg="a lean where nobody knows the wind")
        like, later = yard["goes"]
        self.assertGreater(like, 0.5)
        self.assertTrue(0.5 <= later <= 3.0, f"three metres downwind a gust is there {later} s later")

    def test_it_is_the_same_every_time(self):
        """A film of a yard is the same film twice, and two windows show one yard."""
        same, many, least, most = self.out["chance"]
        self.assertTrue(same)
        self.assertGreater(many, 190)
        self.assertLess(least, 0.1)
        self.assertGreater(most, 0.9)
        for name in ("21g-seats.js", "21h-goings.js"):
            self.assertNotRegex(_chunk(name), r"Math\.random|Date\.now|new Date", name)

    def test_how_it_goes_its_round(self):
        self.assertEqual([row for row in self.out["goes"] if row[1:] != [True, True]], [],
                         "a stay that is no number (0 times for ever is none)")
        self.assertEqual(self.out["after"], ["tip", "tip", "flower", "flower", "leaf", "leaf", "leaf"])


# ── a yard of them in the real viewer ────────────────────────────────────────

_ROUNDS = """
permaSetQuality(1); permaAdaptHold(); renderer.setAnimationLoop(null);
const sc = await get('rounds'), LIST = sc.animals; permaSetScene(sc); await until(() => permaModelsReady(), 'its plants');
permaSetWildlife(LIST, null);
const F = 16, P = new THREE.Vector3(), Q = new THREE.Vector3(), N = new THREE.Vector3(), out = { rows: [] };
const S = wildlifeCritters.map((c) => ({ kind: c.obj.userData.critterInfo.kind, form: c.form, in: {}, bad: 0, step: 0, turn: 0, plants: 0, feet: 0, disc: 0, wings: 0, on: {}, hovers: 0, hidden: 0, own: null, mids: 0, seats: 0 }));
const was = S.map(() => null), rested = S.map(() => 0); let t = performance.now();
// How far one's seat is from the nearest point that is drawn of its plant, or of its flower where each is a thing by itself (the air is still while this is asked).
const nearest = (c) => {
  const s = c.goes.seat, k = _hand.items.findIndex((it) => it.b.ref === s.mesh && it.i === s.i), b = k < 0 ? null : _hand.items[k].b, whole = b && _hand.shown.has(k) && handGeoPeek(handGeoKey(b.model, b.stage, b.v, 2, b.mh, b.mw));
  const m = new THREE.Matrix4().fromArray(s.mesh.instanceMatrix.array, 16 * s.i); seatNow(s, P); let d = 9;
  const own = () => { const spec = (s.mesh.userData.specs || [])[s.i]; return [spec ? clusterGeometry(spec) : s.mesh.geometry]; };
  for (const geo of !b ? own() : whole ? HAND_PARTS.map((part) => whole[part]).filter(Boolean) : Object.values(b.far).map((q) => q.geometry)) { const g = geo.attributes.position, green = !b && geo.attributes.color; for (let i = 0; i < g.count; i++) if (!green || green.itemSize < 4 || green.getW(i) > 0.5) d = Math.min(d, N.fromBufferAttribute(g, i).applyMatrix4(m).distanceTo(P)); }
  return d;
};
const calmly = (ask) => { const u = windUniforms.uWindAmp, blows = u.value; u.value = 0; const told = ask(); u.value = blows; return told; };
const shown = (list) => (list || []).map((o) => (o.pivot || o).visible), all = (a, v) => a.every((x) => x === v);
const step = (n, each) => { for (let i = 0; i < n; i++) { t += F; windUniforms.uTime.value += F / 1000; animateWildlife(t); if (each) wildlifeCritters.forEach((c, k) => each(c, k, S[k])); } };
const look = (c, k, s) => {
  const g = c.goes, o = c.obj, U = o.userData; if (!g) return;
  s.in[g.at] = (s.in[g.at] || 0) + F / 1000; if (!o.visible) { s.hidden += F / 1000; return; }
  if (![...o.position.toArray(), o.quaternion.x, o.quaternion.w, c.dwell].every(Number.isFinite)) s.bad++;
  const w = was[k], up = g.at !== 'sit' || g.hovers;
  if (w) { s.step = Math.max(s.step, w.p.distanceTo(o.position)); s.turn = Math.max(s.turn, 2 * Math.acos(Math.min(1, Math.abs(w.q.dot(o.quaternion))))); if (w.ri !== c.ri) s.plants++; }
  rested[k] = g.at === 'sit' ? rested[k] + 1 : 0;
  if (rested[k] > 40 && g.seat) { s.on[g.seat.on] = 1; const d = seatNow(g.seat, Q).distanceTo(o.position) / g.L; if (g.hovers) s.hovers = Math.max(s.hovers, d); else s.feet = Math.max(s.feet, d); }
  if (rested[k] === 41 && g.seat && g.seat.host !== true && !g.seat.k) { s.own = Math.max(s.own || 0, calmly(() => nearest(c))); s.mids += g.seat.mesh.userData.disc ? 1 : 0; s.seats++; }      // (a flower that is a thing by itself)
  const disc = c.shadow.scale.x > 0; if (disc !== up) s.disc++;
  if (U.wings && U.wings.length && U.folds && !all(shown(U.wings), up || !!U.pose)) s.wings++;
  if (U.folds && !all(shown(U.folds), !up)) s.wings++; if (U.air && !all(shown(U.air), up)) s.wings++;
  was[k] = { p: o.position.clone(), q: o.quaternion.clone(), ri: c.ri };
};
step(1, look); out.first = wildlifeCritters.map((c) => [c.goes.at, c.obj.visible]);
step(30 * 1000 / F, look);

out.rows = JSON.parse(JSON.stringify(S));
out.byhand = wildlifeCritters.map((c) => _hand.items.some((it) => it.b.ref.userData.pickId[it.i] === _goesStop(c).id));

// Where each one's feet are, with the air still: on a point that is drawn.
const amp = windUniforms.uWindAmp.value, blows = (a) => { windUniforms.uWindAmp.value = a; for (const c of wildlifeCritters) insectGoes(c, 0, _wildClock); };
blows(0); out.touches = wildlifeCritters.map((c) => (c.goes.at === 'sit' && c.goes.seat && c.goes.seat.host !== true ? nearest(c) : null));
// A wind comes up, and the page stands still otherwise: each goes as far as its flower does.
const at = () => wildlifeCritters.map((c) => [c.obj.position.clone(), c.goes.seat ? seatNow(c.goes.seat, new THREE.Vector3()) : null]), calm = at();
blows(2.5); out.blown = at().map(([p, s], k) => (wildlifeCritters[k].goes.at === 'sit' && s && calm[k][1] ? [s.distanceTo(calm[k][1]), p.clone().sub(calm[k][0]).distanceTo(s.clone().sub(calm[k][1])) / wildlifeCritters[k].goes.L] : null));
blows(amp);

// Somebody goes up to one that sits on a plant made by hand: the plant is drawn whole from there, and it sits on that one.
// (To the one that has longest to sit: from a flower that is now more than 12 cm off it flies over, and that takes a while.)
{ const stays = (c, i) => (out.byhand[i] && c.goes.at === 'sit' && !c.goes.hovers && c.goes.seat && !c.goes.seat.host ? c.goes.left : 0), k = wildlifeCritters.reduce((b, c, i, all) => (stays(c, i) > stays(all[b], b) ? i : b), 0);
  const c = wildlifeCritters[k], old = c.goes.seat, p = c.obj.position.clone(), L = c.goes.L, up = (q) => { camera.position.set(q.x + 0.17, q.y + 0.08, q.z + 0.17); camera.lookAt(q); camera.updateMatrixWorld(); };
  up(p); handNearNow(); const gone = !old.stands();
  for (const s of S) { s.step = 0; s.turn = 0; } step(1, look); const sat = c.goes.seat; step(30, look); for (let i = 0; i < 120 && c.goes.at === 'land'; i++) step(1, look);
  up(c.obj.position); step(1, look); const now = c.goes.seat;
  out.near = { long: [L, c.goes.L], feet: now && c.goes.at === 'sit' ? seatNow(now, Q).distanceTo(c.obj.position) / c.goes.L : null, gone, same: c.goes.seat === old, step: S[k].step, off: p.distanceTo(c.obj.position), stands: !!(sat && sat.stands()), at: c.goes.at }; }
// And for a picture all of them are somewhere at once.
permaSetWildlife(LIST, null); _SEATS_KEPT.clear(); insectsNow(); out.still = wildlifeCritters.map((c) => [c.goes.at, c.obj.visible]);
out.names = LIST.map((l) => l.name); return out;
"""

#: (the kind of plant, whose young or whose nectar) under each animal.
_ROWS = (("Wild Bergamot", "nectar"), ("Giant Hyssop", "nectar"), ("Fireweed", "nectar"), ("Boreal Yarrow", "nectar"),
         ("Shrubby Cinquefoil", "pollen"), ("Wild Bergamot", "larval_host"), ("Fireweed", "cover"), ("Wild Blue Flax", "nectar"),
         # … and four that have no model of their own, for they do not grow round Edmonton: flowers with a middle, a spike that
         # is a picture from a distance, a plant with one flower, and flowers that hang.
         ("Prairie Coneflower", "nectar"), ("Mountain Hollyhock", "nectar"), ("Ball Cactus", "pollen"), ("Red Columbine", "nectar"))


@slow("a yard in the real viewer, drawn in software")
class TestTheirRounds(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.test_figures import _as_told, _insect
        from tests.test_quick_scene import _BUILT, _PAGE
        import render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        ry.use_throwaway_database()
        from src.db.plants import get_all_plants
        from src.permadesign_api import Project
        kinds = {p["common_name"]: p for p in get_all_plants()}
        who = [_as_told("bee", "Bombus ternarius", 0.045), _as_told("bee", "Agapostemon virescens", 0.034),
               _as_told("lepidoptera", "Danaus plexippus", 0.08), _as_told("lepidoptera", "Epargyreus clarus", 0.055, lep="skipper"),
               _as_told("lepidoptera", "Hyles lineata", 0.06, lep="moth"), _as_told("lepidoptera", "Pyrrharctia isabella", 0.05, lep="moth"),
               _insect("hoverfly", "Syrphus ribesii", 0.034), _insect("bee_fly", "Bombylius major", 0.038), _insect("odonata", "Anax junius", 0.07),
               _insect("social_wasp", "Vespula alascensis", 0.034), _insect("lady_beetle", "Hippodamia convergens", 0.033),
               _insect("bug", "Cosmopepla lintneriana", 0.033), _insect("grasshopper", "Melanoplus bivittatus", 0.046),
               _insect("ant", "Formica obscuripes", 0.033), _insect("bug", "Macrosiphum albifrons", 0.03),
               _as_told("bee", "Megachile frigida", 0.034), _insect("hoverfly", "Eristalis tenax", 0.04), _as_told("bee", "Bombus ternarius", 0.045),
               _as_told("lepidoptera", "Hyles lineata", 0.06, lep="moth"), _as_told("bee", "Agapostemon virescens", 0.034), _as_told("bee", "Bombus ternarius", 0.045)]
        #: Which row of plants each is on: a flower for who drinks, and a leaf for who does not.
        rows = [0, 1, 2, 7, 0, 5, 3, 1, 2, 3, 6, 6, 5, 7, 5, 4, 8, 9, 9, 10, 11]
        lat, lng, north, east = ry.LAT0, ry.LNG0, 1 / ry.KY, 1 / ry.KX
        corner = lambda e, n: (lat + n * north, lng + e * east)                                     # noqa: E731
        design = Project.create("rounds", boundary=[corner(-3, -3), corner(9, -3), corner(9, 24), corner(-3, 24)])
        for n, (kind, _) in enumerate(_ROWS):
            for k in range(2):
                design.place_plant(kinds[kind]["id"], *corner(2.4 * k, 1.8 * n))
        scene = ry.scene(design.as_dict(), 5, 7, 13)
        placed, animals = scene["plants"], []
        for n, ((kind, app, size), row) in enumerate(zip(who, rows)):
            two = placed[2 * row:2 * row + 2]
            route = [[p["x"], p["y"], round(min(p["height_m"], 1.6) * 0.9, 2)] for p in two]
            animals.append({"kind": kind, "app": app, "size": {"m": size, "true_m": size / 3, "near_m": size / 3, "axis": "z", "boost": 3}, "name": f"{n} {kind}", "on": two[0]["common_name"],
                            "on_id": two[0]["plant_id"], "rel": _ROWS[row][1], "seed": 1000 + 77 * n, "x": route[0][0], "y": route[0][1], "h": route[0][2], "route": route,
                            "stops": [{"id": p["plant_id"], "name": p["common_name"], "rel": _ROWS[row][1]} for p in two]})
        scene["animals"] = animals
        cls.rels, cls.on = [_ROWS[row][1] for row in rows], [_ROWS[row][0] for row in rows]
        srv = ry.Server({"/__yard/rounds.json": scene, "/__yard/rounds.js": (_BUILT + _ROUNDS).encode(), "/__rounds.html": (_PAGE % ("", "rounds")).encode()})
        try:
            cls.said = ry.run_live(srv, "__rounds.html")
        finally:
            srv.stop()
        cls.reports, cls.got = srv.csp_reports, cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def each(self):
        return zip(self.got["names"], self.rels, self.got["rows"])

    def test_the_page_kept_to_its_policy(self):
        self.assertEqual(self.reports, [])

    def test_they_sit_and_they_fly(self):
        """Everybody sits for a while; who flies goes to the other plant and back; an ant and a crowd of aphids stay."""
        for name, _, s in self.each():
            with self.subTest(name):
                self.assertEqual(s["bad"], 0, "a place that is no number")
                self.assertLess(s["hidden"], 1.0, "it was not to be seen for so long")
                self.assertGreater(s["in"].get("sit", 0), 2)
                if s["kind"] == "ant" or s["form"] == "aphids":
                    self.assertEqual(set(s["in"]) - {"new"}, {"sit"})
                    self.assertEqual(s["plants"], 0)
                elif s["kind"] in ("bee", "wasp", "fly"):
                    self.assertGreaterEqual(s["plants"], 1)
                    self.assertGreater(s["in"].get("air", 0), 0.5)

    def test_nothing_jumps(self):
        """From one frame to the next: 4 cm is two and a half metres a second."""
        for name, _, s in self.each():
            with self.subTest(name):
                self.assertLess(s["step"], 0.06)
                self.assertLess(s["turn"], 0.6, "it was turned about in one frame")

    def test_its_feet_are_on_the_plant(self):
        for (name, _, s), touches in zip(self.each(), self.got["touches"]):
            with self.subTest(name):
                self.assertLess(s["feet"], 0.15, "of its own length from its seat")
                if touches is not None:
                    self.assertLess(touches, 0.02, "no part of the plant is drawn there")
        self.assertGreater(sum(t is not None for t in self.got["touches"]), 5)

    def test_what_it_sits_on(self):
        for name, rel, s in self.each():
            with self.subTest(name):
                if s["form"] == "dragonfly":
                    self.assertEqual(set(s["on"]), {"tip"})
                elif rel in ("nectar", "pollen") and s["form"] != "aphids":
                    self.assertEqual(set(s["on"]), {"flower"}, "its plant is in flower")
                else:
                    self.assertEqual(set(s["on"]), {"leaf"})

    def test_a_plant_without_a_model_of_its_own(self):
        """Each of its flowers is a thing by itself, or a picture of several that is its flowers from near by, and it goes with its plant."""
        rows = [(on, s) for on, byhand, (_, _, s) in zip(self.on, self.got["byhand"], self.each()) if not byhand and on != "Shrubby Cinquefoil"]
        self.assertEqual([on for on, _ in rows], ["Prairie Coneflower", "Mountain Hollyhock", "Mountain Hollyhock", "Ball Cactus", "Red Columbine"])
        for on, s in rows:
            with self.subTest(on, form=s["form"]):
                self.assertEqual(set(s["on"]), {"flower"})
                self.assertIsNotNone(s["own"], "it never sat on one")
                self.assertLess(s["own"], 0.015, "no part of the flower is drawn there")
                if on == "Prairie Coneflower":
                    self.assertEqual(s["mids"], s["seats"], "it has a middle, and is sat on there")

    def test_who_drinks_in_the_air(self):
        """A hawk moth and a bee fly hang before the flower, their length off it."""
        for name, _, s in self.each():
            with self.subTest(name):
                if s["form"] in ("hawkmoth", "beefly"):
                    self.assertTrue(0.6 < s["hovers"] < 1.4, s["hovers"])
                else:
                    self.assertEqual(s["hovers"], 0)

    def test_wings_and_shadow(self):
        """Folded and no disc under it while it sits; out, and a disc, while it does not."""
        for name, _, s in self.each():
            with self.subTest(name):
                self.assertEqual((s["wings"], s["disc"]), (0, 0), "frames in which its wings, or its shadow, were the other way")

    def test_it_goes_with_its_flower(self):
        blown = [b for b in self.got["blown"] if b]
        self.assertGreater(len(blown), 5)
        self.assertGreater(max(moved for moved, _ in blown), 0.004, "the wind moved no flower")
        for _, behind in blown:
            self.assertLess(behind, 0.02, "of its own length behind")

    def test_somebody_comes_near(self):
        """The plant is drawn whole from near by, with its flowers in other places."""
        near = self.got["near"]
        self.assertTrue(near["gone"], "the plant stayed the light one: this proves nothing")
        self.assertFalse(near["same"])
        self.assertTrue(near["stands"])
        self.assertLess(near["step"], 0.02, "it jumped")
        # … and the insect is as large as it is from there, its feet where they were (V5.31).
        afar, here = near["long"]
        self.assertAlmostEqual(here, afar / 3, places=6)
        self.assertEqual(near["at"], "sit")
        self.assertLess(near["feet"], 0.15, "of its own length from its seat")

    def test_they_are_there_from_the_start(self):
        """In the first frame, and in a picture that waits for nobody."""
        for what in ("first", "still"):
            self.assertEqual([p for p in self.got[what] if p[0] == "new" and p[1]], [], "it was seen before it had a place")
        self.assertEqual([p for p in self.got["still"] if not p[1]], [])


if __name__ == "__main__":
    unittest.main()
