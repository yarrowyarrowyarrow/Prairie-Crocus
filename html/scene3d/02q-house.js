// html/scene3d/02q-house.js — what your own house is made of (V5.12, F431).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// 02c-site.js says what shape a building has: its walls, its roof, its windows by
// rule (src/scene_house.py), its eavestroughs. Until V5.12 it was drawn in that shape
// alone: a brown sheet for a roof, stripes for siding, a flat blue square for glass.
// A building inside the outline now wears what a building wears, in its own paint:
//
//   * its roof is shingles, laid in courses from the eave up, with caps along the
//     ridge, a board along each gable and an underside;
//   * its walls are lapped boards down to a strip of foundation;
//   * a window is a casing with a sill, a sash set back in it, and glass, which has
//     the sky and the trees in it as the door's does (thingMat, 02m-things.js);
//   * an eavestrough is a trough.
//
// Boards and shingles are squares built and photographed as every ground is
// (02g-ground.js) and laid on the faces with their depth followed near the eye
// (`GD_FACE`, as a hedge and a wall: 02i-uprights.js). No more is said of the house
// than was: nothing here is a record of anybody's (P9). A neighbour's stays quiet and a
// house with no outline round it plain (F331), and Stylised keeps the plain one of all.
//
//   houseDressed(group, look, parts, snow)   false where it cannot be, and the caller draws it plain
//
// The squares are arithmetic alone, so that a background thread can build them (chunks.js, SCENE3D_THREAD).

Object.assign(GROUND_OF, {
  // Twelve courses to a square. White, near enough: each house tints it.
  laps: { make: 'laps', laid: true, size: 2.16, px: 1024, deep: 0.024, each: 0.18, tones: ['#e4e4e2', '#e0e0de', '#e8e8e6'] },
  // Fourteen courses of laminated shingles: a strap, and tabs of every width on it.
  shingles: { make: 'shingles', laid: true, size: 2, px: 1024, deep: 0.016, each: 2 / 14, tab: [0.07, 0.24], gap: [0.03, 0.17],
              tones: ['#c0bbb5', '#bcb8b2', '#b5b0aa', '#beb8b0', '#b0aba5', '#c2bdb6', '#b9b3ae'] },
});
Object.assign(UPRIGHT_LOOK, {
  laps: { vary: [0.02, 0.06, 0.05], shine: 0.03, glow: 0, face: true, lap: [0.18, 0.0135] },
  shingles: { vary: [0.05, 0.12, 0.06], shine: 0.03, glow: 0, face: true },
  concrete: { vary: [0.05, 0.14, 0.05], shine: 0.02, glow: 0, face: true },
});
Object.assign(GROUND_MAKE, {
  laps: (P, of, rng) => {
    const S = of.size, n = Math.round(S / of.each), w = S / n, high = of.deep * 0.96, low = of.deep * 0.3, tones = of.tones.map(_gdRgb), lip = 0.0035;
    const slab = (x0, x1, y, tone, light) => {
      // Its face leans out toward its foot, and is not quite true along its length.
      const cut = 10, i0 = P.n, wob = Array.from({ length: cut + 1 }, () => (rng() - 0.5) * 0.0012);
      for (let k = 0; k <= cut; k++) {
        const x = x0 + (x1 - x0) * k / cut, z = high + wob[k], tilt = (high - low) / w;
        P.at(x, y + lip, z, 0, tilt, 1, tone, light, x, y); P.at(x, y + w, low, 0, tilt, 1, tone, light * 1.02, x, y + w);
        P.at(x, y + lip, z, 0, -1.6, 1, tone, light * 0.86, x, y); P.at(x, y, z - 0.004, 0, -1, 0.1, tone, light * 0.5, x, y);
      }
      for (let k = 0; k < cut; k++) { const a = i0 + k * 4, b = a + 4; P.tri(a, b, a + 1); P.tri(a + 1, b, b + 1); P.tri(a + 3, b + 3, a + 2); P.tri(a + 2, b + 3, b + 2); }
    };
    P.grain = [0, 0, 0.16];
    for (let b = 0; b < n; b++) {
      // Two courses in the square end a board somewhere along it.
      const y = b * w, at = b % 6 === 1 ? S * (0.15 + 0.7 * rng()) : S, tone = () => tones[Math.floor(rng() * tones.length)];
      slab(0, at, y, tone(), 0.98 + rng() * 0.04);
      if (at < S) { slab(at, S, y, tone(), 0.98 + rng() * 0.04); const i = P.at(at - 0.0012, y, high + 0.001, 0, 0, 1, tones[1], 0.42, 0, 0); P.at(at + 0.0012, y, high + 0.001, 0, 0, 1, tones[1], 0.42, 0, 0); P.at(at + 0.0012, y + w, low + 0.001, 0, 0, 1, tones[1], 0.42, 0, 0); P.at(at - 0.0012, y + w, low + 0.001, 0, 0, 1, tones[1], 0.42, 0, 0); P.tri(i, i + 1, i + 2); P.tri(i, i + 2, i + 3); }
    }
  },
  shingles: (P, of, rng) => {
    const S = of.size, n = Math.round(S / of.each), w = S / n, d = of.deep, tones = of.tones.map(_gdRgb);
    // A piece of felt lying from its lower edge up under the next course.
    const lay = (x0, x1, y, foot, head, tone, light, thick) => {
      const n0 = P.n, t0 = P.t, e = 0.0012 * (rng() - 0.5), tilt = (foot - head) / w, y0 = y + e, lip = 0.0045, c = (xx, yy, z, nx, ny, nz, l) => P.at(xx, yy, z, nx, ny, nz, tone, l, xx, yy);
      let i = P.n; const ym = y + w * 0.8, mid = foot + (head - foot) * 0.8;
      // The shade of the course above it lies along its head: at a street's distance that is what says it is laid in rows.
      for (const [yy, z, l] of [[y0 + lip, foot, light], [ym, mid, light * 0.97], [y + w, head, light * 0.52]]) { c(x0, yy, z, 0, tilt, 1, l); c(x1, yy, z, 0, tilt, 1, l); }
      for (const k of [i, i + 2]) { P.tri(k, k + 1, k + 3); P.tri(k, k + 3, k + 2); }
      // Its edge toward the eave, and its two sides.
      i = c(x0, y0, foot - thick, 0, -1, 0.25, light * 0.42); c(x1, y0, foot - thick, 0, -1, 0.25, light * 0.42); c(x1, y0 + lip, foot, 0, -1, 0.7, light * 0.7); c(x0, y0 + lip, foot, 0, -1, 0.7, light * 0.7); P.tri(i, i + 1, i + 2); P.tri(i, i + 2, i + 3);
      for (const [x, s] of [[x0, -1], [x1, 1]]) { i = c(x, y0, foot, s, 0, 0.4, light * 0.6); c(x + s * 0.0025, y0, foot - thick, s, 0, 0.2, light * 0.45); c(x + s * 0.0025, y + w, head - thick, s, 0, 0.2, light * 0.45); c(x, y + w, head, s, 0, 0.4, light * 0.6); P.tri(i, i + 1, i + 2); P.tri(i, i + 2, i + 3); }
      P.wrap(n0, t0, (x0 + x1) / 2, y + w / 2, Math.max(w, (x1 - x0) / 2) + 0.01);
    };
    P.grain = [0, 0, 4.7];
    for (let b = 0; b < n; b++) {
      const y = b * w;
      for (let x = 0; x < S - 0.001; x += S / 4) lay(x, x + S / 4, y, d * 0.6, d * 0.12, tones[Math.floor(rng() * tones.length)], 0.86 + rng() * 0.07, d * 0.5);
      // Tabs and the gaps between them come out even at the square's side.
      const run = []; let sum = 0; while (sum < S - of.tab[0]) { const t = _gdBetween(rng, of.tab), g = _gdBetween(rng, of.gap); run.push([t, g]); sum += t + g; }
      let x = rng() * S; for (const [t, g] of run) { const k = S / sum; lay(x, x + t * k, y, d * 0.98, d * 0.5, tones[Math.floor(rng() * tones.length)], 0.95 + rng() * 0.09, d * 0.38); x += (t + g) * k; if (x > S) x -= S; }
    }
  },
});

// ── faces that know their place ─────────────────────────────────────────────

const _hsKey = (v) => Math.round(v.x * 200) + ',' + Math.round(v.y * 200) + ',' + Math.round(v.z * 200);
// Every triangle of `geos` (sheets, or boxes: 02c-site.js) that `keep(normal)` keeps, a sheet turned to face up:
// [[three corners], normal].
function _hsTris(geos, keep, up) {
  const out = [], e = new THREE.Vector3();
  for (const geo of geos) {
    const p = geo.attributes.position, idx = geo.index, count = idx ? idx.count : p.count;
    for (let i = 0; i < count; i += 3) {
      const v = [0, 1, 2].map((k) => new THREE.Vector3().fromBufferAttribute(p, idx ? idx.getX(i + k) : i + k)), n = new THREE.Vector3().subVectors(v[1], v[0]).cross(e.subVectors(v[2], v[0]));
      if (n.lengthSq() < 1e-10) continue;
      n.normalize(); if (up && n.y < 0) { v.reverse(); n.negate(); }
      if (keep(n)) out.push([v, n]);
    }
  }
  return out;
}
class _HsFaces {
  constructor() { this.pos = []; this.nor = []; this.face = []; this.tan = []; }
  // Three corners, which way they face, where each lies on the square, which way its x runs, how high over the ground.
  tri(v, n, at, t, high) { v.forEach((p, k) => { this.pos.push(p.x, p.y, p.z); this.nor.push(n.x, n.y, n.z); this.face.push(at[k][0], at[k][1], high ? high(p) : 9, 0); this.tan.push(t.x, t.y, t.z); }); }
  geo() {
    const g = new THREE.BufferGeometry(), n = this.pos.length / 3;
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(n * 2), 2));
    g.setAttribute('aFace', new THREE.Float32BufferAttribute(this.face, 4)); g.setAttribute('aTan', new THREE.Float32BufferAttribute(this.tan, 3));
    return g;
  }
}
const _HS_UP = new THREE.Vector3(0, 1, 0);

// Courses that run level on a slope and up it from its own eave; on a wall, up from `base`.
function _hsCourses(tris, base, high) {
  const out = new _HsFaces(), planes = new Map();
  for (const [v, n] of tris) {
    const key = n.toArray().map((q) => Math.round(q * 50)).join() + '|' + (base == null ? Math.round(n.dot(v[0]) * 10) : ''), a = new THREE.Vector3().crossVectors(_HS_UP, n);
    if (a.lengthSq() < 1e-4) a.set(1, 0, 0); a.normalize();
    const b = new THREE.Vector3().crossVectors(n, a);
    if (!planes.has(key)) planes.set(key, { a, b, n, tris: [], low: Infinity, off: planes.size * 0.77 });
    const pl = planes.get(key); pl.tris.push(v); if (base == null) for (const p of v) pl.low = Math.min(pl.low, p.dot(b)); else pl.low = base;
  }
  for (const { a, b, n, tris: t, low, off } of planes.values()) for (const v of t) out.tri(v, n, v.map((p) => [p.dot(a) + off, base == null ? p.dot(b) - low : p.y - low]), a, high);
  return out.geo();
}

// The edges of a roof: those of one sheet alone, and those where two slopes meet, [from, to, normal, the other's normal].
function _hsEdges(tris) {
  const sides = new Map();
  for (const [v, n] of tris) for (const [i, j, k] of [[0, 1, 2], [1, 2, 0], [2, 0, 1]]) {
    const key = [_hsKey(v[i]), _hsKey(v[j])].sort().join('|'), had = sides.get(key);
    if (had) had.push(n); else sides.set(key, [v[i], v[j], v[k], n]);
  }
  return [...sides.values()];
}

// ── the parts ───────────────────────────────────────────────────────────────

const _HS_FOUND = 0.24, _HS_SMALL = 0.1, _HS_IN = 0.02;             // the foundation a house shows, and a shed; how far it stands back under the siding: estimates
// A flat colour through a sheet of the things': what to multiply it by.
function _hsTone(hex, look) {
  const of = (THINGS.told && THINGS.told.looks[look]) || {}, m = of.mean || [200, 200, 200], c = new THREE.Color(hex), w = new THREE.Color(m[0] / 255, m[1] / 255, m[2] / 255).convertSRGBToLinear();
  return [c.r / w.r / 2, c.g / w.g / 2, c.b / w.b / 2].map((v) => Math.min(1, v));
}
// Boxes as the things' materials want them: a sheet laid in metres on every side, and a colour whose fourth is the sky it sees.
function _hsBox(w, h, d, x, y, z, tone, sees) {
  const g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv, n = uv.count, col = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { const s = i >> 2, [a, b] = s < 2 ? [d, h] : s < 4 ? [w, d] : [w, h]; uv.setXY(i, uv.getX(i) * a + x * 1.7, uv.getY(i) * b + y); col.set([...tone, sees], i * 4); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 4)); g.translate(x, y, z);
  return g;
}
// A window, [x, y, nx, ny, width, sill, head] from src/scene_house.py: its casing and sash, and its glass.
function _hsWindow(w, lo, trim, wood, glass, bare, lamp, snow) {
  const [x, y, nx, ny, wide, sill, head] = w, h = head - sill, c = 0.085, s = 0.042, two = wide >= 1, put = (g) => { g.rotateY(Math.atan2(nx, -ny)); g.translate(x, lo + sill, -y); return g; };
  const bar = (a, b, x0, y0, z0, z1, sees = 1) => wood.push(put(_hsBox(a, b, z1 - z0, x0, y0, (z0 + z1) / 2, trim, sees)));
  for (const e of [-1, 1]) { bar(c, h + 0.01, e * (wide / 2 + c / 2), h / 2, 0, 0.062); bar(s, h, e * (wide / 2 - s / 2), h / 2, 0, 0.044, 0.8); }
  bar(wide + 2 * c + 0.03, c + 0.02, 0, h + c / 2 + 0.01, 0, 0.066); bar(wide + 2 * c + 0.07, 0.018, 0, h + c + 0.028, 0, 0.09);      // its head, and the drip cap on it
  bar(wide + 2 * c + 0.08, 0.036, 0, -0.018, 0, 0.115); bar(wide + 2 * c, 0.06, 0, -0.066, 0, 0.05);                                    // its sill, and the board under it
  bar(wide - 2 * s, s, 0, h - s / 2, 0, 0.044, 0.7); bar(wide - 2 * s, s * 1.3, 0, s * 0.65, 0, 0.044, 0.9);
  if (two) bar(0.06, h - 2 * s, 0, h / 2, 0, 0.05, 0.9);
  if (snow) wood.push(put(_hsBank(wide + 2 * c + 0.06, 0.034, 0.108, 0, x)), put(_hsBank(wide + 2 * c + 0.05, 0.026, 0.083, h + c + 0.037, y)));
  glass.push(put(_hsPane(wide - s, h - s, h / 2, 0.028, bare ? 0.99 : _hsOwn(x, y), lamp)));
}
function _hsOwn(x, y, k = 1) { return Math.abs(Math.sin(x * 12.9898 * k + y * 78.233) * 43758.5453) % 1; }
// The snow on a sill and on a window's head, `y` up: a little bank, round along its front and uneven along its length. What it lies on is kept dry
// (houseDressed): the things' own snow lifts a face that looks up, and a board's top is a sheet of its own, which hung four
// centimetres over it with the wall seen under it (until V5.49).
function _hsBank(wide, high, deep, y, own) {
  const g = new THREE.BoxGeometry(wide, high, deep, 6, 1, 3), p = g.attributes.position, n = p.count, col = new Float32Array(n * 4), white = _hsTone('#f2f5fa', 'paint');
  g.setIndex([0, 1, 2, 4].flatMap((k) => Array.from(g.index.array.slice(g.groups[k].start, g.groups[k].start + g.groups[k].count)))); g.clearGroups();     // (not what lies on the board, nor what is at the wall)
  for (let i = 0; i < n; i++) {
    const a = p.getX(i), b = p.getZ(i) / deep + 0.5, up = p.getY(i) > 0, end = Math.min(1, (wide / 2 - Math.abs(a)) / 0.05);
    if (up) p.setY(i, high / 2 - high * (0.55 * Math.max(0, (b - 0.45) / 0.55) ** 2 + 0.3 * (1 - end) ** 2 + 0.12 * (1 + Math.sin(a * 7 + own * 9))));
    col.set([...white, 1], i * 4);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 4)); g.computeVertexNormals(); g.translate(0, y + high / 2, deep / 2 + 0.001);
  return g;
}
// Which of a house's windows have a lamp on behind them when it is dark, and when it is put on (`houseLamps`, 01-core.js): a
// number for each, nought for none. Somewhat more than half, by rule and never from a record (P9); but on a wall of several never none, and never
// all: a house with every window lit is a party.
function _hsLamps(windows) {
  const out = windows.map(([x, y]) => _hsOwn(x, y, 1.7)), walls = new Map();
  windows.forEach((w, i) => { const key = Math.round(w[2] * 50) + ',' + Math.round(w[3] * 50); if (!walls.has(key)) walls.set(key, []); walls.get(key).push(i); });
  for (const on of walls.values()) {
    on.sort((a, b) => out[a] - out[b]);
    const some = on.filter((i) => out[i] < 0.58).length, n = on.length > 1 ? Math.max(1, Math.min(on.length - 1, some)) : some;
    on.forEach((i, k) => { out[i] = k < n ? 0.15 + 0.85 * (k + 0.5) / n : 0; });
  }
  return out;
}
// A pane, and what its shader asks: which one of all windows it is, how wide, how high, and its lamp; and on it, metres from its lower left.
function _hsPane(w, h, y, z, own, lamp = 0) {
  const g = new THREE.PlaneGeometry(w, h), uv = g.attributes.uv, n = uv.count, of = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { uv.setXY(i, uv.getX(i) * w, uv.getY(i) * h); of.set([own, w, h, lamp], i * 4); }
  g.setAttribute('aPane', new THREE.BufferAttribute(of, 4)); g.translate(0, y, z);
  return g;
}
// And what it throws on the yard (06f-lamplight.js): where it is, which way it looks, when it is on, and how strong it is by how much of it is covered.
// (`deck`: a raised deck before it keeps its light off the ground under the boards. How high the window's middle is over that floor, and how far
// the floor goes from it: out, and to each side.)
function _hsShines(group, [x, y, nx, ny, wide, sill, head], lo, at, bare) {
  if (!at) return;
  const mid = lo + (sill + head) / 2, on = (out, along) => deckFloorAt([..._drAt([x, y, nx, ny], along, out), nx, ny], lastTerrain), floor = on(0, 0);
  const far = (a, b) => { let m = 0; while (m < 9 && on(a * m, b * m) !== null) m += 0.1; return m; }, deck = floor === null || floor > mid ? null : [mid - floor, far(1, 0) + 0.3, far(0, 1), far(0, -1)];
  if (bare === undefined) { const own = _hsOwn(x, y); bare = own < 0.42 ? 0.45 : own < 0.84 ? 0.8 : 1; }
  (group.userData.lamps = group.userData.lamps || []).push({ x: x + nx * 0.03, y: mid, z: -(y + ny * 0.03), nx: nx, nz: -ny, at: at, strong: bare * wide * (head - sill), deck: deck });
}
// The room behind a window with a lamp on (V5.49): a box with a ceiling, a floor and three walls, seen through the pane from wherever the eye is, with
// one lamp under its ceiling. So one looks in from below at the ceiling and from the side along a wall, and nothing of it is drawn but the pane.
// `p`: a place on the pane, metres from its lower left, and nought behind it; `d`: which way the eye looks, the third of it into the room; `px`: a dot's width there.
const _HS_ROOM = `uniform float uHsLamps;
const vec3 HS_LAMP = vec3( 1.0, 0.66, 0.34 );
vec3 hsLampAt( vec4 pane ) { return vec3( pane.y * 0.5 + 0.9 * ( fract( pane.x * 71.3 ) - 0.5 ), pane.z + 0.12, 1.7 ); }
vec3 hsRoom( vec3 p, vec3 d, vec4 pane, vec2 px ) {
  // A tall pane is a door's and stands on the floor; a window's sill is nine tenths of a metre up.
  float foot = pane.z > 1.5 ? - 0.14 : - 0.9, own = fract( pane.x * 53.7 );
  vec3 lo = vec3( - 0.7 - 1.3 * own, foot, 0.0 ), hi = vec3( pane.y + 2.0 - 1.3 * own, pane.z + 0.38, 3.6 ), q = mix( lo, hi, step( 0.0, d ) );
  vec3 t = ( q - p ) / ( abs( d ) + 1e-4 ) * sign( d + 1e-6 );
  float far = min( t.x, min( t.y, t.z ) ); vec3 at = p + d * far, n, of;
  if ( far == t.z ) {
    n = vec3( 0.0, 0.0, - 1.0 ); of = vec3( 0.78, 0.72, 0.62 );
    // On its back wall a picture, or the doorway to a dark hall.
    vec2 on = at.xy - vec2( mix( lo.x, hi.x, 0.25 + 0.5 * fract( pane.x * 29.1 ) ), foot ), edge = px * ( 1.0 + far / max( distance( cameraPosition, vTgW ), 0.3 ) ) + 0.012;
    if ( own < 0.5 ) { vec2 s = smoothstep( edge, - edge, abs( on - vec2( 0.0, 1.55 ) ) - vec2( 0.42, 0.28 ) ); of = mix( of, vec3( 0.2, 0.24, 0.27 ), s.x * s.y ); }
    else { vec2 s = smoothstep( edge, - edge, abs( on - vec2( 0.0, 1.02 ) ) - vec2( 0.42, 1.02 ) ); of = mix( of, vec3( 0.11, 0.1, 0.09 ), s.x * s.y ); }
  } else if ( far == t.y ) { n = vec3( 0.0, - sign( d.y ), 0.0 ); of = d.y > 0.0 ? vec3( 0.82, 0.8, 0.76 ) : vec3( 0.26, 0.17, 0.1 ); }
  else { n = vec3( - sign( d.x ), 0.0, 0.0 ); of = vec3( 0.74, 0.69, 0.6 ); }
  vec3 to = hsLampAt( pane ) - at; float r2 = dot( to, to );
  return HS_LAMP * of * ( 0.16 + 1.5 * max( dot( n, to ) / sqrt( r2 ), 0.0 ) / ( r2 + 0.55 ) );
}
// And how much of it comes through what hangs before it: the most where the lamp stands behind.
vec3 hsGlow( vec2 p, vec4 pane ) { vec3 to = hsLampAt( pane ) - vec3( p, 0.06 ); return HS_LAMP * ( 0.25 + 2.2 / ( dot( to, to ) + 0.6 ) ); }
`;
// What a window shows from outside: what is in front of it, over a dark room. The sky's own two colours, a line of
// trees and the ground, as a thing's varnish has (_TG_SKY), but as much of them as two panes send back.
// And behind it, a hand in, what hangs there: in some a blind let down a way, in some curtains, in some nothing, and in a shed's never. By rule, as
// the windows themselves are; every one the same black (until this) was a house with nobody in it.
function _hsGlass() {
  const key = 'house-glass'; if (SITE_MATS[key]) return SITE_MATS[key];
  const mat = SITE_MATS[key] = new THREE.MeshStandardMaterial({ color: 0x20272c, roughness: 0.06, metalness: 0 });
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { uTgSnow: SNOW_ON, uTgZen: skyU.uZenith, uTgHor: skyU.uHorizon, uHsLamps: houseLamps });
    shader.vertexShader = 'varying vec3 vTgW; varying vec3 vTgN; attribute vec4 aPane; varying vec4 vHsPane; varying vec2 vHsAt;\n' + shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvHsPane = aPane; vHsAt = uv; vTgN = normalize( mat3( modelMatrix ) * objectNormal ); vTgW = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
    shader.fragmentShader = 'varying vec4 vHsPane; varying vec2 vHsAt;\n' + _TG_SKY + _HS_ROOM + shader.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
{ vec3 hsN = normalize( vTgN ), hsV = normalize( cameraPosition - vTgW ), hsT = normalize( cross( vec3( 0.0, 1.0, 0.0 ), hsN ) );
  float hsOwn = vHsPane.x, hsHangs = 0.0, hsFold = 1.0, hsTone = fract( hsOwn * 91.7 );
  vec2 hsPx = fwidth( vHsAt ), hsAt = vHsAt - vec2( dot( hsV, hsT ), hsV.y ) / max( dot( hsV, hsN ), 0.15 ) * 0.06;
  if ( hsOwn < 0.42 ) {
    float hsFoot = vHsPane.z * ( 0.86 - 0.5 * fract( hsOwn * 37.7 ) ), hsSlat = fract( hsAt.y / 0.026 );
    hsHangs = smoothstep( hsFoot - hsPx.y, hsFoot + hsPx.y, hsAt.y );
    hsFold = mix( 0.7 + 0.42 * hsSlat, 0.91, clamp( hsPx.y / 0.013, 0.0, 1.0 ) ) * ( 1.0 - 0.3 * smoothstep( 0.03 + hsPx.y, 0.02, hsAt.y - hsFoot ) );
  } else if ( hsOwn < 0.84 ) {
    float hsWide = vHsPane.y * ( 0.13 + 0.13 * fract( hsOwn * 53.1 ) ), hsSide = min( hsAt.x, vHsPane.y - hsAt.x ) + 0.014 * sin( hsAt.y * 4.0 + hsOwn * 40.0 );
    hsHangs = 1.0 - smoothstep( hsWide - hsPx.x, hsWide + hsPx.x, hsSide );
    hsFold = mix( 0.7 + 0.3 * sin( hsSide / 0.0135 + 1.5 * sin( hsSide * 29.0 + hsOwn * 9.0 ) ), 0.7, clamp( hsPx.x / 0.03, 0.0, 1.0 ) );
  }
  vec3 hsCloth = hsTone < 0.4 ? vec3( 0.46, 0.44, 0.39 ) : hsTone < 0.75 ? vec3( 0.47, 0.47, 0.46 ) : vec3( 0.33, 0.34, 0.35 );
  // The light that gets in lies on the floor: a room is darkest above.
  diffuseColor.rgb = mix( mix( vec3( 0.045, 0.047, 0.045 ), vec3( 0.012, 0.014, 0.016 ), smoothstep( 0.0, 0.75, hsAt.y / vHsPane.z ) ), hsCloth * hsFold, hsHangs );
  float hsLamp = vHsPane.w > 0.0 ? smoothstep( vHsPane.w - 0.1, vHsPane.w, uHsLamps ) : 0.0;
  if ( hsLamp > 0.0 ) totalEmissiveRadiance += hsLamp * mix( hsRoom( vec3( vHsAt, 0.0 ), vec3( dot( - hsV, hsT ), - hsV.y, max( dot( hsV, hsN ), 0.02 ) ), vHsPane, hsPx ), hsGlow( vHsAt, vHsPane ) * hsCloth * ( 0.55 + 0.5 * hsFold ), hsHangs ); }`).replace('#include <aomap_fragment>', `#include <aomap_fragment>
{ vec3 hsV = normalize( cameraPosition - vTgW ), hsN = normalize( vTgN );
  // No pane is quite flat: what is in it bends a little.
  hsN = normalize( hsN + 0.006 * vec3( sin( vTgW.y * 9.0 + vTgW.x * 3.0 ), sin( vTgW.x * 7.0 + vTgW.z * 7.0 ), sin( vTgW.y * 8.0 + 1.0 ) ) );
  vec3 hsR = reflect( - hsV, hsN ); float hsF = 0.16 + 0.84 * pow( 1.0 - clamp( dot( hsV, hsN ), 0.0, 1.0 ), 5.0 );
  // What lies before the house, where the ray comes down on it: dim in a pane, and never one flat tone.
  float hsFar = clamp( vTgW.y / max( - hsR.y, 0.02 ), 0.0, 40.0 ); vec2 hsAt = vTgW.xz + hsR.xz * hsFar;
  float hsMix = 0.5 + 0.25 * sin( hsAt.x * 1.3 + 1.7 * sin( hsAt.y * 0.7 ) ) + 0.25 * sin( hsAt.y * 1.9 + 1.3 * sin( hsAt.x * 0.9 + 2.0 ) );
  vec3 hsLand = ( hemisphereLights[ 0 ].groundColor * 0.13 + hemisphereLights[ 0 ].skyColor * vec3( 0.026, 0.034, 0.02 ) ) * mix( 0.62, 1.3, mix( hsMix, 0.55, smoothstep( 3.0, 11.0, hsFar ) ) );
  reflectedLight.indirectSpecular += hsF * 1.9 * tgSky( normalize( hsR + vec3( 0.0, 0.05, 0.0 ) ), 0.12, hsLand ); }`);
  };
  mat.customProgramCacheKey = () => 'house-glass';
  return mat;
}
// An eavestrough along one of _EAVES (02c-site.js): a trough, open above.
const _HS_TROUGH = [[-0.06, 0.06], [-0.06, -0.05], [0.018, -0.05], [0.042, -0.022], [0.05, 0.022], [0.06, 0.044], [0.06, 0.06], [0.051, 0.06], [0.05, 0.046], [0.041, 0.024], [0.034, -0.016], [0.014, -0.041], [-0.051, -0.041], [-0.051, 0.06]];
const _HS_TROUGH_END = [[-0.06, 0.06], [-0.06, -0.05], [0.018, -0.05], [0.042, -0.022], [0.05, 0.022], [0.06, 0.044], [0.06, 0.06]];
function _hsTrough(e, tone) {
  const run = Math.hypot(e.bx - e.ax, e.by - e.ay) || 0.01, l = Math.hypot(e.wx, e.wy) || 1, ox = e.wx / l, oz = -e.wy / l, ax = (e.bx - e.ax) / run, az = -(e.by - e.ay) / run;
  const along = (outline, from, to) => { const q = new THREE.ExtrudeGeometry(new THREE.Shape(outline.map(([a, b]) => new THREE.Vector2(a, b))), { depth: to - from, bevelEnabled: false }); q.translate(0, 0, from); return q.index ? q.toNonIndexed() : q; };
  const g = mergeGeometries([along(_HS_TROUGH, 0, run), along(_HS_TROUGH_END, -0.004, 0), along(_HS_TROUGH_END, run, run + 0.004)], false), n = g.attributes.position.count, col = new Float32Array(n * 4);
  // Its shape's x is out from the house and what it is drawn along runs from one end to the other; mirrored where those two are left-handed.
  const flip = oz * ax - ox * az > 0 ? 1 : -1, m = new THREE.Matrix4().set(ox, 0, flip * ax, flip > 0 ? e.ax : e.bx, 0, 1, 0, e.h, oz, 0, flip * az, -(flip > 0 ? e.ay : e.by), 0, 0, 0, 1);
  const p = g.attributes.position; for (let i = 0; i < n; i++) col.set([...tone, p.getX(i) < 0.045 && p.getX(i) > -0.055 && p.getY(i) > -0.045 ? 0.35 : 1], i * 4);
  g.applyMatrix4(m); g.setAttribute('color', new THREE.BufferAttribute(col, 4));
  return g;
}
// A board along a sloping edge from q to r, `h` deep, standing `t` out toward (ox, oz). `tail`: how deep it is at its foot, where
// it is sawn off level behind the eavestrough's end: as deep as the rest of it, a tongue of it hung out under the trough.
function _hsRake(q, r, ox, oz, h, t, tone, tail) {
  const P = [], at = (p, up, out) => [p.x + ox * out, p.y + up, p.z + oz * out], s = (r.x - q.x) * oz - (r.z - q.z) * ox > 0, [a, b] = s ? [q, r] : [r, q], low = a.y < b.y ? a : b, high = low === a ? b : a;
  const k = tail && tail < h ? (h - tail) / Math.max(1e-6, high.y - low.y) : 1, saw = k < 0.9 ? low.clone().lerp(high, k) : null;      // where its lower edge comes down to the cut
  // Its outline, from outside and against the clock: [where along it, how far under its top].
  const line = [[a, 0], ...(saw && low === a ? [[a, -tail], [saw, -h]] : [[a, -h]]), ...(saw && low === b ? [[saw, -h], [b, -tail]] : [[b, -h]]), [b, 0]], put = (i, out) => at(line[i][0], line[i][1], out), n_ = line.length;
  for (let i = 1; i + 1 < n_; i++) { P.push(...put(0, t), ...put(i, t), ...put(i + 1, t)); P.push(...put(0, -0.01), ...put(i + 1, -0.01), ...put(i, -0.01)); }
  for (let i = 0; i < n_; i++) { const j = (i + 1) % n_; P.push(...put(i, t), ...put(i, -0.01), ...put(j, -0.01), ...put(i, t), ...put(j, -0.01), ...put(j, t)); }
  const g = new THREE.BufferGeometry(), n = P.length / 3; g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals();
  const uv = new Float32Array(n * 2), col = new Float32Array(n * 4); for (let i = 0; i < n; i++) { uv[2 * i] = Math.hypot(P[3 * i] - a.x, P[3 * i + 2] - a.z); uv[2 * i + 1] = P[3 * i + 1]; col.set([...tone, 0.95], i * 4); }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.BufferAttribute(col, 4));
  return g;
}

// The boards on the corner at `ring[i]`, one on each wall, nailed over the siding: from the foundation to where the roof
// comes down over them. One piece, or the wall behind it showed in a line down the corner. (Until V5.12 a post stood on
// every corner, half in and half out, and hung in the air under the wall.)
const _HS_BOARD = 0.095, _HS_PROUD = 0.024;
function _hsCorner(ring, i, from, to, tone) {
  const n = ring.length, p = ring[i], turns = ring.reduce((a, c, k) => { const d = ring[(k + 1) % n]; return a + c[0] * d[1] - d[0] * c[1]; }, 0) > 0 ? 1 : -1;
  const way = [ring[(i + n - 1) % n], ring[(i + 1) % n]].map((c) => { const l = Math.hypot(c[0] - p[0], c[1] - p[1]) || 1; return [(c[0] - p[0]) / l, (c[1] - p[1]) / l]; });
  // Out of the wall that comes here, and out of the one that goes on.
  const off = [[-turns * way[0][1], turns * way[0][0]], [turns * way[1][1], -turns * way[1][0]]], in_ = way[0][0] * off[1][0] + way[0][1] * off[1][1] > 0.2;
  const k = 1 / Math.max(0.35, 1 + off[0][0] * off[1][0] + off[0][1] * off[1][1]), t = _HS_PROUD, b = in_ ? 0.05 : _HS_BOARD, at = (a, u, c, v) => [p[0] + a[0] * u + c[0] * v, p[1] + a[1] * u + c[1] * v];
  // Seen from above, from one wall round to the other.
  const line = [at(way[0], b, off[0], 0), at(way[0], b, off[0], t), [p[0] + (off[0][0] + off[1][0]) * t * k, p[1] + (off[0][1] + off[1][1]) * t * k], at(way[1], b, off[1], t), at(way[1], b, off[1], 0), p];
  const pos = [], uv = [], put = (q, h, u, v) => { pos.push(q[0], h, -q[1]); uv.push(u, v); };
  let run = i * 0.61;
  for (let e = 0; e < 4; e++) {
    let q = line[e], r = line[e + 1]; const l = Math.hypot(r[0] - q[0], r[1] - q[1]); if (turns < 0) [q, r] = [r, q];
    put(q, from, run, from); put(r, from, run + l, from); put(r, to, run + l, to); put(q, from, run, from); put(r, to, run + l, to); put(q, to, run, to); run += l;
  }
  for (const [a, c, d] of [[0, 1, 2], [0, 2, 5], [5, 2, 3], [5, 3, 4]]) for (const q of turns < 0 ? [a, c, d] : [a, d, c]) put(line[q], from, line[q][0], line[q][1]);      // its foot
  const g = new THREE.BufferGeometry(), m = pos.length / 3, col = new Float32Array(m * 4); for (let c = 0; c < m; c++) col.set([...tone, 1], c * 4);
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.BufferAttribute(col, 4)); g.computeVertexNormals();
  return g;
}

// ── the whole of it ─────────────────────────────────────────────────────────

// `ring` drawn in by `d`, its corners mitred.
function _hsInset(ring, d) {
  const n = ring.length, out = ring.reduce((a, p, i) => { const q = ring[(i + 1) % n]; return a + p[0] * q[1] - q[0] * p[1]; }, 0) > 0 ? 1 : -1;
  const away = ring.map((p, i) => { const q = ring[(i + 1) % n], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return [out * (q[1] - p[1]) / l, -out * (q[0] - p[0]) / l]; });
  return ring.map(([x, y], i) => { const a = away[(i + n - 1) % n], b = away[i], k = d / Math.max(0.4, 1 + a[0] * b[0] + a[1] * b[1]); return [x - (a[0] + b[0]) * k, y - (a[1] + b[1]) * k]; });
}

// Whether a wall's sheet (its corners, and the way it is wound to face) looks into the house: a gable's end may be wound
// either way. One that rises out of another part's roof has the house on both sides of it, and is wound as it faces.
function _hsFacesIn(v, n, ring) {
  const x = (v[0].x + v[1].x + v[2].x) / 3, z = (v[0].z + v[1].z + v[2].z) / 3, inside = (d) => _inRing(x + n.x * d, -(z + n.z * d), ring);
  return inside(0.05) && !inside(-0.05);
}

// `look`: _lookOf's (02c-site.js). `parts`: {walls, roofs} as they are shaped there, `eaves` this look's of _EAVES, and
// `houses`, [{ring, lo, hi, top, small, windows}] each. Every name is the one its plain mesh has.
function houseDressed(group, look, parts, snow) {
  if (typeof QUALITY === 'undefined' || QUALITY === 0 || !look.lap || !THINGS.told || typeof uprightMat !== 'function') return false;
  const linear = (hex, of) => { const c = new THREE.Color(hex), t = GROUND_OF[of].tones.map((x) => new THREE.Color(x)).reduce((a, q) => a.add(q), new THREE.Color(0, 0, 0)).multiplyScalar(1 / GROUND_OF[of].tones.length); return [c.r / t.r, c.g / t.g, c.b / t.b]; };
  const laps = uprightMat('laps', 'laps', linear(look.siding, 'laps'), snow), felt = uprightMat('shingles', 'shingles', linear(look.roof, 'shingles'), snow), stone = uprightMat('sidewalk', 'concrete', [0.92, 0.9, 0.86], snow);
  if (!laps || !felt || !stone) return false;
  const paint = thingMat('paint'), trim = _hsTone(look.trim, 'paint'), dark = _hsTone(look.roof, 'paint').map((v) => v * 0.6), wood = [], glass = [], add = (geos, mat, name, casts = true) => {
    if (!geos.length) return null;
    const plain = geos.map((g) => (g.index ? g.toNonIndexed() : g)), mesh = new THREE.Mesh(plain.length === 1 ? plain[0] : mergeGeometries(plain, false), mat);
    mesh.name = name; mesh.castShadow = casts; mesh.receiveShadow = true; group.add(mesh);
    return mesh;
  };
  // What is seen from below has all its light from the ground: off a lawn white paint would look green there, off snow violet.
  const below = [[1.5, 1.32, 1.75], [1.25, 1.25, 1.25]][snow ? 1 : 0].map((v, i) => Math.min(1, trim[i] * v));
  const walls = [], found = [], doors = typeof doorsDressed === 'function';
  for (const h of parts.houses) {
    const base = h.hi + (h.small ? _HS_SMALL : _HS_FOUND), high = (p) => p.y - h.lo, side = _hsTris(h.walls, (n) => Math.abs(n.y) < 0.5, false), out = [];
    for (const [v, n] of side) {
      if (_hsFacesIn(v, n, h.ring)) { v.reverse(); n.negate(); }
      out.push([v.map((p) => new THREE.Vector3(p.x, Math.max(h.pitched && Math.abs(p.y - h.wallTop) < 0.02 ? h.wallTop - 0.02 : p.y, base), p.z)), n]);
    }
    if (out.length) walls.push(_hsCourses(out, base, high));
    if (doors) doorsDressed(h, group, { trim, below, wood, glass, stone: found });       // V5.36, 02qa-doors.js
    if (h.open) continue;                                             // a porch: that is all there is of it under its roof
    // (The siding is the wall as it is drawn on the map: a door and a tap stand against it. Under it the foundation stands back.)
    const under = _hsInset(h.ring, _HS_IN);
    for (let i = 0; i < under.length; i++) {
      const [ax, ay] = under[i], [bx, by] = under[(i + 1) % under.length], l = Math.hypot(bx - ax, by - ay); if (l < 1e-6) continue;
      let nx = (by - ay) / l, ny = -(bx - ax) / l; if (_inRing((ax + bx) / 2 + nx * 0.05, (ay + by) / 2 + ny * 0.05, h.ring)) { nx = -nx; ny = -ny; }
      const V = (x, y, z) => new THREE.Vector3(x, z, -y), n = new THREE.Vector3(nx, 0, -ny), t = new THREE.Vector3().crossVectors(_HS_UP, n), f = new _HsFaces(), q = [V(ax, ay, h.lo - 0.1), V(bx, by, h.lo - 0.1), V(bx, by, base + 0.1), V(ax, ay, base + 0.1)];      // (up behind the siding: the light came in between)
      if (t.x * (bx - ax) + t.z * -(by - ay) < 0) q.splice(0, 4, q[1], q[0], q[3], q[2]);
      const at = (p) => [p.dot(t) * 1, p.y - h.lo]; f.tri([q[0], q[1], q[2]], n, [at(q[0]), at(q[1]), at(q[2])], t, high); f.tri([q[0], q[2], q[3]], n, [at(q[0]), at(q[2]), at(q[3])], t, high);
      found.push(f.geo());
    }
    for (let i = 0; i < h.ring.length; i++) { const from = houseCorner(h, i, base - 0.015); if (from !== null) wood.push(_hsCorner(h.ring, i, from, h.wallTop - 0.05, trim)); }
    // And where a low part's wall comes up against the house's (V5.36): two sheets that only meet let a line of sun in.
    for (const [x, y, ux, uy, vx, vy, up] of (h.bld && h.bld.nooks) || []) wood.push(_hsCorner([[x + ux, y + uy], [x, y], [x + vx, y + vy], [x - 3 * (ux + vx), y - 3 * (uy + vy)]], 1, base - 0.015, h.hi + up - 0.05, trim));
    const lamps = h.small || (h.bld && h.bld.outbuilding) ? [] : _hsLamps(h.windows || []);      // (none in a garage or a shed: src/scene_house.py)
    (h.windows || []).forEach((w, i) => { _hsWindow(w, h.hi, trim, wood, glass, h.small, lamps[i] || 0, snow); _hsShines(group, w, h.hi, lamps[i]); });
  }
  add(walls, laps, 'buildings'); add(found, stone, 'foundations');
  // The roofs: their slopes, their caps and their boards; the flat ones a skin of the road's own felt.
  const slopes = _hsTris(parts.roofs, (n) => n.y > 0.2 && n.y < 0.995, true), slabs = parts.roofs.filter((g) => g.type === 'ExtrudeGeometry');
  if (slopes.length) {
    const caps = new _HsFaces(), under = [];
    for (const [p, q, third, n, other] of _hsEdges(slopes)) {
      const e = new THREE.Vector3().subVectors(q, p), l = e.length(); if (l < 0.02) continue; e.normalize();
      if (!other) {
        if (Math.abs(e.y) < 0.05 || l < 0.2) continue;                                // an eave: its trough covers it. (Or a hand's breadth of one roof past the next)
        const o = new THREE.Vector3(e.z, 0, -e.x).normalize(); if (o.dot(new THREE.Vector3().subVectors(third, p)) > 0) o.negate();
        // The board stands in under the shingles' edge, which is seen past it: the other way about, the far gable's
        // board showed over the roof as a row of white dots.
        const in_ = (v) => new THREE.Vector3(v.x - o.x * 0.036, v.y - 0.008, v.z - o.z * 0.036);
        wood.push(_hsRake(in_(p), in_(q), o.x, o.z, 0.17, 0.024, trim, 0.098), _hsRake(p.clone().setY(p.y - 0.001), q.clone().setY(q.y - 0.001), o.x, o.z, 0.011, 0.001, dark));
      } else if (n.dot(other) < 0.98 && new THREE.Vector3().subVectors(third, p).dot(other) < 0) for (const m of [n, other]) {      // (a valley, where two slopes rise from their edge, has none: V5.13)
        // A cap down each side of it, its courses across the ridge.
        const d = new THREE.Vector3().crossVectors(e, m).normalize(); if (d.y > 0) d.negate();
        const lift = m.clone().multiplyScalar(0.009), a = p.clone().add(lift), b = q.clone().add(lift), a2 = a.clone().addScaledVector(d, 0.15), b2 = b.clone().addScaledVector(d, 0.15), up = new THREE.Vector3().crossVectors(m, d), at = (v) => [v.dot(d) + 0.4, v.dot(up)];
        for (let t of [[a, b, b2], [a, b2, a2]]) { if (new THREE.Vector3().subVectors(t[1], t[0]).cross(new THREE.Vector3().subVectors(t[2], t[0])).dot(m) < 0) t = t.slice().reverse(); caps.tri(t, m, t.map(at), d); }
      }
    }
    add([_hsCourses(slopes, null)], felt, 'roofs');
    if (caps.pos.length) add([caps.geo()], uprightMat('shingles', 'shingles', linear(look.roof, 'shingles').map((v) => v * 1.22), snow) || felt, 'roof-caps', false);      // bleached a little: it lies the flattest to the sun
    // Seen from below, and what casts: the slopes themselves are lit from above and would shade themselves.
    for (const [v, n] of slopes) for (const p of v.slice().reverse()) under.push(p.x - n.x * 0.02, p.y - 0.03, p.z - n.z * 0.02);
    const g = new THREE.BufferGeometry(), n = under.length / 3, uv = new Float32Array(n * 2), col = new Float32Array(n * 4); g.setAttribute('position', new THREE.Float32BufferAttribute(under, 3)); g.computeVertexNormals();
    for (let i = 0; i < n; i++) { uv[2 * i] = under[3 * i] + under[3 * i + 2]; uv[2 * i + 1] = under[3 * i + 1]; col.set([...below, 0.9], i * 4); }
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.BufferAttribute(col, 4));
    add([g], paint, 'roof-under');
  }
  if (slabs.length) {
    // Its two faces cast as one thing: what is under a slab was lit through its own edge. (Drawn once before it is only its
    // shadow, castsOnly, 01f-still.js: so it draws nothing, or a flat roof was white in a picture taken at once.)
    const cast = new THREE.Mesh(slabs.length === 1 ? slabs[0].clone() : mergeGeometries(slabs.map((g) => g.clone()), false), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, shadowSide: THREE.DoubleSide, colorWrite: false, depthWrite: false }));
    cast.name = 'roof-shade'; cast.castShadow = true; group.add(castsOnly(cast) || cast);
    const top = _hsTris(slabs, (n) => n.y > 0.5, false), rim = _hsTris(slabs, (n) => n.y <= 0.5, false), flat = uprightMat('road', 'concrete', linearRoad(look.roof), snow), g = new _HsFaces();
    if (flat) add([_hsCourses(top, null)], flat, slopes.length ? 'roofs-flat' : 'roofs');
    const tone = trim; for (const [v, n] of rim) g.tri(v, n, v.map(() => [0, 0]), _HS_UP);
    const sheet = g.geo(), n = sheet.attributes.position.count, col = new Float32Array(n * 4), p = sheet.attributes.position, uv = sheet.attributes.uv; for (let i = 0; i < n; i++) { col.set([...tone, sheet.attributes.normal.getY(i) < -0.5 ? 0.6 : 1], i * 4); uv.setXY(i, p.getX(i) + p.getZ(i), p.getY(i)); }
    sheet.deleteAttribute('aFace'); sheet.deleteAttribute('aTan'); sheet.setAttribute('color', new THREE.BufferAttribute(col, 4)); wood.push(sheet);
  }
  add((parts.eaves || []).map((e) => _hsTrough(e, trim)), paint, 'eavestroughs');
  const boards = add(wood, paint, 'window-trim'); add(glass, _hsGlass(), 'windows', false);
  if (boards) boards.geometry.setAttribute('aDry', new THREE.BufferAttribute(new Uint8Array(boards.geometry.attributes.position.count).fill(255), 1, true));
  return true;
}
function linearRoad(hex) { const c = new THREE.Color(hex), t = new THREE.Color('#7d7a77'); return [c.r / t.r, c.g / t.g, c.b / t.b]; }
