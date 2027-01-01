// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P5 (make the invisible ecology visible) and P9 — see
// docs/DESIGN_PHILOSOPHY.md
//
// ── What an insect is built with (V5.30, F173) ──────────────────────────────
//
// The plants are drawn petal by petal since V4.79, and the insects on them were
// balls of a hundred facets: every wasp, fly and hornet one of them with two discs,
// every bug, ant and grasshopper half a ball, a butterfly a black capsule on four
// circles. The owner, 31 December 2026: "start on improving the insects".
//
// Here is the kit, and 21c-insectforms.js has a body for every kind there is. **Which
// form an insect has, its colours, its length and how it holds its wings is Python's to
// say** (src/insect_forms.py, by genus, from the app's own photographs; `app.look`).
//
//   * **A solid** (inSolid) is rings down a line: a head, a thorax, an abdomen, a pair
//     of wing cases. Its colour goes with its points and changes at a ring, so a yellow
//     band has an edge; its light is smooth across that edge.
//   * **A limb** (inLimb) is one thin strip through its joints: a leg, an antenna.
//   * **Fur** (inFur) is a sliver to each hair, as plain as the rest, so a bumble bee and
//     her coat are one drawing.
//   * **A wing** (inWing) is a plate with a painted membrane. All of a figure's wings on
//     one side are one drawing, and both wings folded at rest are one.
//
// All that is plain is one shape in the look every figure wears (07d-figures.js), so an
// insect is four drawings in the air (its body, its trailing legs, a wing to each side)
// and three sitting (its body, the legs it stands on, its folded wings): _wingState
// (07-wildlife.js) shows the one set or the other.
//
// A form is built about one body length long, nose to −z, its feet at y = 0 when it
// stands. How large it is drawn is scaleCritterToLife's, by its body without its legs
// and antennae (`core`), which is how an insect is measured.

const INSECT = {
  lit: 0.13,                             // the light it gives of itself, or it is black against the sun (as _flyMat's)
  night: 2.4,                            // … times that after dusk (07-wildlife.js critterFigure)
  hair: 1,                               // share of the hairs drawn
};

// ── small sums ──────────────────────────────────────────────────────────────
const _inRgb = new Map();
function inRgb(hex) {                    // a colour as its three shares of light
  let c = _inRgb.get(hex);
  if (!c) { const k = new THREE.Color(hex); _inRgb.set(hex, c = [k.r, k.g, k.b]); }
  return c;
}
function inMix(a, b, t) { const k = Math.max(0, Math.min(1, t)); return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; }
function inShade(c, k) { return [c[0] * k, c[1] * k, c[2] * k]; }
function _inSub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
function _inCross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
function _inLen(a) { return Math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]); }
function _inUnit(a, or) { const l = _inLen(a); return l > 1e-9 ? [a[0] / l, a[1] / l, a[2] / l] : or || [0, 1, 0]; }
function inDice(seed) { let k = (seed || 7) >>> 0; return () => ((k = (k * 1664525 + 1013904223) >>> 0) / 4294967296); }

// ── the pen: one drawing of plain colour ────────────────────────────────────
function inPen() {
  const night = typeof sceneNight !== 'undefined' && sceneNight;
  return { pos: [], nor: [], col: [], glow: [], shine: [], idx: [], lit: INSECT.lit * (night ? INSECT.night : 1) };
}
function _inPut(P, p, n, c, s) {
  P.pos.push(p[0], p[1], p[2]); P.nor.push(n[0], n[1], n[2]); P.col.push(c[0], c[1], c[2]);
  P.glow.push(c[0] * P.lit, c[1] * P.lit, c[2] * P.lit); P.shine.push(s[0], s[1]);
  return P.pos.length / 3 - 1;
}
function inMesh(P, name) {
  const g = new THREE.BufferGeometry();
  for (const [key, list, size] of [['position', P.pos, 3], ['normal', P.nor, 3], ['color', P.col, 3], ['aGlow', P.glow, 3], ['aShine', P.shine, 2]]) g.setAttribute(key, new THREE.Float32BufferAttribute(list, size));
  g.setIndex(P.idx);
  const m = new THREE.Mesh(g, _figureLook({ side: THREE.FrontSide, flatShading: false, fog: true }));
  m.name = name || 'figure';
  return m;
}

const IN_MATT = [0.82, 0], IN_SILK = [0.5, 0], IN_GLOSS = [0.3, 0.05], IN_METAL = [0.27, 0.42], IN_EYE = [0.16, 0.1];

// ── a solid ─────────────────────────────────────────────────────────────────
//   t         where its rings are, 0 to 1 down its line
//   at(t)     [x, y, z, lean]: a ring's middle, and how far it leans with a line that falls
//   girth(t)  [half width, half height, half height below its middle (else the same)]
//   relief(t, a)   how far out the skin is there, 1 for none of it
//   colour(t, a)   at the angle `a` round it: 0 its right side, a quarter turn its back
//   box       under 1 squarer, over 1 sharper along its sides
function _inSpot(o, t, a) {
  const [x, y, z, lean] = o.at(t), [w, h, u] = o.girth(t), k = o.relief ? o.relief(t, a) : 1, q = o.box || 1;
  const pw = (v) => (q === 1 ? v : Math.sign(v) * Math.pow(Math.abs(v), q));
  const c = pw(Math.cos(a)) * w * k, s = pw(Math.sin(a)), up = s * (s > 0 || u == null ? h : u) * k;
  return [x + c, y + up * Math.cos(lean || 0), z + up * Math.sin(lean || 0)];
}
function _inLine(o, t) {
  const A = o.at(Math.max(0, t - 0.01)), B = o.at(Math.min(1, t + 0.01));
  return _inUnit([B[0] - A[0], B[1] - A[1], B[2] - A[2]], [0, 0, 1]);
}
function inSolid(P, o) {
  const T = o.t, n = T.length, k = o.seg || 16, tau = Math.PI * 2, X = [];
  for (const t of T) for (let i = 0; i < k; i++) X.push(_inSpot(o, t, (i / k) * tau));
  const at = (r, i) => X[r * k + (i + k) % k], N = [];
  for (let r = 0; r < n; r++) for (let i = 0; i < k; i++) {
    const across = _inSub(at(r, i + 1), at(r, i - 1)), along = _inSub(at(Math.min(n - 1, r + 1), i), at(Math.max(0, r - 1), i));
    const line = _inLine(o, T[r]);
    N.push(_inUnit(_inCross(across, along), r ? line : [-line[0], -line[1], -line[2]]));
  }
  const shine = typeof o.shine === 'function' ? o.shine : () => o.shine || IN_SILK;
  const ring = (r, d) => {
    const t = Math.max(0, Math.min(1, T[r] + d)), from = P.pos.length / 3;
    for (let i = 0; i < k; i++) { const a = (i / k) * tau; _inPut(P, at(r, i), N[r * k + i], o.colour(t, a), shine(t, a)); }
    return from;
  };
  const turns = (r) => {                 // does the colour change at this ring?
    for (let i = 0; i < k; i += 2) {
      const a = (i / k) * tau, c = o.colour(T[r] - 1e-4, a), d = o.colour(T[r] + 1e-4, a);
      if (Math.abs(c[0] - d[0]) + Math.abs(c[1] - d[1]) + Math.abs(c[2] - d[2]) > 0.02) return true;
    }
    return false;
  };
  let was = ring(0, 1e-4);
  for (let r = 1; r < n; r++) {
    const now = ring(r, -1e-4);
    for (let i = 0; i < k; i++) {
      const j = (i + 1) % k;
      P.idx.push(was + i, was + j, now + i, was + j, now + j, now + i);
    }
    was = r < n - 1 && turns(r) ? ring(r, 1e-4) : now;
  }
  return o;
}
// An egg, `r` its half width, half height and half length, its long axis down z and leaning.
function inEgg(c, r, lean, rows) {
  const n = rows || 9, l = lean || 0;
  return {
    t: Array.from({ length: n }, (_, i) => i / (n - 1)),
    at: (t) => { const s = -Math.cos(Math.PI * t) * r[2]; return [c[0], c[1] - Math.sin(l) * s, c[2] + Math.cos(l) * s, l]; },
    girth: (t) => { const s = Math.max(0, Math.sin(Math.PI * t)); return [r[0] * s, r[1] * s]; },
  };
}
function inBall(P, c, r, colour, shine, lean, seg) {
  const k = seg || 10;
  return inSolid(P, Object.assign(inEgg(c, r, lean, Math.max(5, k * 0.7 | 0)), { seg: k, shine: shine, colour: typeof colour === 'function' ? colour : () => colour }));
}
// The point of a solid's skin there, and the way out of it.
function inOn(o, t, a) {
  const e = 0.02, p = _inSpot(o, t, a);
  const across = _inSub(_inSpot(o, t, a + e), _inSpot(o, t, a - e)), along = _inSub(_inSpot(o, Math.min(1, t + e), a), _inSpot(o, Math.max(0, t - e), a));
  return [p, _inUnit(_inCross(across, along))];
}
// A round mark on it, `r` across in the solid's own measure: a lady beetle's spot.
function inMark(P, o, t, a, r, colour, shine, long) {
  const [p, n] = inOn(o, t, a), u = _inUnit(_inCross([0, 0, 1], n), [1, 0, 0]), v = _inCross(n, u), k = 9, lift = r * 0.12;
  const from = _inPut(P, [p[0] + n[0] * lift, p[1] + n[1] * lift, p[2] + n[2] * lift], n, colour, shine || IN_GLOSS);
  const len = Math.max(1e-6, _inLen(_inSub(o.at(1), o.at(0)))), [w, h] = o.girth(t);
  for (let i = 0; i < k; i++) {
    const b = (i / k) * Math.PI * 2, x = Math.cos(b) * r, z = Math.sin(b) * r * (long || 1);
    const [q, m] = inOn(o, Math.max(0.01, Math.min(0.99, t + z / len)), a - x / Math.max(0.02, Math.abs(Math.sin(a)) * w + Math.abs(Math.cos(a)) * h));
    _inPut(P, [q[0] + m[0] * lift, q[1] + m[1] * lift, q[2] + m[2] * lift], m, colour, shine || IN_GLOSS);
  }
  const way = _inCross(_inSub([P.pos[3 * from + 3], P.pos[3 * from + 4], P.pos[3 * from + 5]], p), _inSub([P.pos[3 * from + 6], P.pos[3 * from + 7], P.pos[3 * from + 8]], p));
  const out = way[0] * n[0] + way[1] * n[1] + way[2] * n[2] > 0;
  for (let i = 0; i < k; i++) { const b = from + 1 + i, c = from + 1 + (i + 1) % k; P.idx.push(from, out ? b : c, out ? c : b); }
  return v;
}

// A mark of any shape, its corners `pts` in order, [t, a] each, cut fine enough to lie on what it is on.
function inPatch(P, o, pts, colour, shine, lift) {
  const up = lift == null ? 0.004 : lift, S = shine || IN_SILK, n = pts.length, c = [0, 0], rim = [];
  let area = 0;
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    c[0] += a[0] / n; c[1] += a[1] / n; area += a[1] * b[0] - b[1] * a[0];
    rim.push(a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]);
  }
  if (area < 0) rim.reverse();
  const put = (t, a) => { const [p, v] = inOn(o, Math.max(0.005, Math.min(0.995, t)), a); return _inPut(P, [p[0] + v[0] * up, p[1] + v[1] * up, p[2] + v[2] * up], v, colour, S); };
  const k = rim.length, mid = put(c[0], c[1]), rings = [0.5, 1].map((r) => rim.map(([t, a]) => put(c[0] + (t - c[0]) * r, c[1] + (a - c[1]) * r)));
  for (let i = 0; i < k; i++) {
    const j = (i + 1) % k, [A, B] = rings;
    P.idx.push(mid, A[i], A[j], A[i], B[i], A[j], A[j], B[i], B[j]);
  }
}
// A stripe on it from [t, a] to [t, a], `wide` in the solid's own measure.
function inStripe(P, o, from, to, wide, colour, shine, lift) {
  const len = Math.max(1e-6, _inLen(_inSub(o.at(1), o.at(0)))), k = 7, S = shine || IN_SILK, up = lift == null ? 0.004 : lift;
  const turn = (t, a) => { const [w, h] = o.girth(t); return Math.max(0.015, Math.abs(Math.sin(a)) * w + Math.abs(Math.cos(a)) * h); };
  const dx = (to[1] - from[1]) * turn((from[0] + to[0]) / 2, (from[1] + to[1]) / 2), dz = (to[0] - from[0]) * len, L = Math.hypot(dx, dz) || 1, rows = [];
  for (let i = 0; i <= k; i++) {
    const u = i / k, t = from[0] + (to[0] - from[0]) * u, a = from[1] + (to[1] - from[1]) * u, r = turn(t, a);
    rows.push([1, -1].map((s) => {
      const [p, v] = inOn(o, Math.max(0.005, Math.min(0.995, t - s * wide * 0.5 * dx / L / len)), a + s * wide * 0.5 * dz / L / r);
      return _inPut(P, [p[0] + v[0] * up, p[1] + v[1] * up, p[2] + v[2] * up], v, colour, S);
    }));
  }
  for (let i = 0; i < k; i++) { const [a, b] = rows[i], [c, d] = rows[i + 1]; P.idx.push(b, a, c, b, c, d); }
}

// ── a limb: a thin tube through its joints ──────────────────────────────────
// `rad`: how thick at each; `colour`: one, or one to each length between two joints.
function inLimb(P, pts, rad, sides, colour, shine) {
  const n = pts.length, k = sides || 4, many = Array.isArray(colour[0]), S = shine || IN_SILK;
  const dir = [];
  for (let i = 0; i < n - 1; i++) dir.push(_inUnit(_inSub(pts[i + 1], pts[i]), [0, -1, 0]));
  let u = Math.abs(dir[0][1]) > 0.9 ? [1, 0, 0] : [0, 1, 0];
  const ring = (i, c) => {
    const t = _inUnit([(dir[i - 1] || dir[i])[0] + (dir[i] || dir[i - 1])[0], (dir[i - 1] || dir[i])[1] + (dir[i] || dir[i - 1])[1], (dir[i - 1] || dir[i])[2] + (dir[i] || dir[i - 1])[2]], dir[Math.min(i, n - 2)]);
    const d = u[0] * t[0] + u[1] * t[1] + u[2] * t[2];
    u = _inUnit([u[0] - d * t[0], u[1] - d * t[1], u[2] - d * t[2]], [1, 0, 0]);
    const v = _inCross(t, u), from = P.pos.length / 3;
    for (let j = 0; j < k; j++) {
      const a = (j / k) * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a), m = [u[0] * ca + v[0] * sa, u[1] * ca + v[1] * sa, u[2] * ca + v[2] * sa];
      _inPut(P, [pts[i][0] + m[0] * rad[i], pts[i][1] + m[1] * rad[i], pts[i][2] + m[2] * rad[i]], m, c, S);
    }
    return from;
  };
  const tint = (i) => (many ? colour[Math.min(colour.length - 1, i)] : colour);
  let was = ring(0, tint(0));
  for (let i = 1; i < n; i++) {
    const now = ring(i, tint(i - 1));
    for (let j = 0; j < k; j++) { const q = (j + 1) % k; P.idx.push(was + j, was + q, now + j, was + q, now + q, now + j); }
    was = many && i < n - 1 && tint(i) !== tint(i - 1) ? ring(i, tint(i)) : now;
  }
  if (rad[n - 1] > 0.008) {                   // a blunt end is closed; a fine one is too fine to see into
    const d = dir[n - 2], r = rad[n - 1] * 0.7, tip = P.pos.length / 3, e = pts[n - 1];
    _inPut(P, [e[0] + d[0] * r, e[1] + d[1] * r, e[2] + d[2] * r], d, tint(n - 2), S);
    for (let j = 0; j < k; j++) P.idx.push(was + j, was + (j + 1) % k, tip);
  }
}

// ── fur ─────────────────────────────────────────────────────────────────────
// `n` hairs over a solid, each a sliver seen from both sides, out from the skin and laid
// back toward the tail, dark at the root and pale at the tip. It takes the light as the
// skin under it does. `colourAt(t, a)`: null leaves a place bare.
function inFur(P, o, n, len, wide, colourAt, seed, back) {
  const roll = inDice(seed || 11), many = Math.round(n * INSECT.hair);
  let widest = 1e-6;
  for (let i = 0; i <= 12; i++) { const [w, h] = o.girth(i / 12); widest = Math.max(widest, w + h); }
  for (let i = 0, tries = 0; i < many && tries < many * 6; tries++) {
    const t = roll(), [w, h] = o.girth(t);
    if (roll() * widest > w + h) continue;
    i++;
    const a = roll() * Math.PI * 2, c = colourAt(t, a);
    if (!c) continue;
    const [p, m] = inOn(o, t, a);
    const d = _inUnit([m[0] + (roll() - 0.5) * 0.5, m[1] + (roll() - 0.5) * 0.4, m[2] + (back == null ? 0.55 : back) + (roll() - 0.5) * 0.4]);
    const s = _inUnit(_inCross(d, [roll() - 0.5, roll() - 0.5, roll() - 0.5]), [1, 0, 0]), L = len * (0.65 + 0.7 * roll()), k = 0.85 + 0.3 * roll(), b = wide * 0.5;
    const root = inShade(c, 0.5 * k), tip = inShade(c, 1.12 * k);
    const from = _inPut(P, [p[0] - s[0] * b, p[1] - s[1] * b, p[2] - s[2] * b], m, root, IN_MATT);
    _inPut(P, [p[0] + s[0] * b, p[1] + s[1] * b, p[2] + s[2] * b], m, root, IN_MATT);
    _inPut(P, [p[0] + d[0] * L, p[1] + d[1] * L, p[2] + d[2] * L], m, tip, IN_MATT);
    P.idx.push(from, from + 1, from + 2, from + 1, from, from + 2);
  }
}

// ── wings ───────────────────────────────────────────────────────────────────
// A pen of their own, for they are painted. `sheet`'s upper half is the fore wing and its
// lower half the hind, root at the left and tip at the right, the front edge up.
function inWingPen() { return { pos: [], nor: [], uv: [], idx: [] }; }
function inWingMesh(W, sheet, name) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(W.pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(W.nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(W.uv, 2));
  g.setIndex(W.idx);
  const m = new THREE.Mesh(g, sheet);
  m.name = name || 'wing';
  return m;
}
// One wing, `len` long and `wid` from front to back. `side` 1 the right, −1 the left, a mirror of it.
//   root      where it is hinged
//   yaw       how far its tip is swept back from straight out (a quarter turn: along the body)
//   roll      its front edge down (a roof), in radians about its own length
//   rise      its tip up
//   cup       how far it bows; `half` 0 the fore wing of the sheet, 1 the hind, or `box` its own place there
function inWing(W, side, o) {
  const { root, len, wid } = o, yaw = o.yaw || 0, roll = o.roll || 0, rise = o.rise || 0, cup = o.cup == null ? 0.05 : o.cup, m = 5, n = 2, from = W.pos.length / 3;
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cr = Math.cos(roll), sr = Math.sin(roll), cz = Math.cos(rise), sz = Math.sin(rise);
  const turn = (x, y, z) => {
    // about its own length, then its tip up, then swept back
    const y1 = y * cr + z * sr, z1 = z * cr - y * sr;
    const x2 = x * cz - y1 * sz, y2 = x * sz + y1 * cz;
    return [(x2 * cy - z1 * sy) * side, y2, x2 * sy + z1 * cy];
  };
  const up = turn(0, 1, 0), hinge = o.hinge == null ? 0.5 : o.hinge, B = o.box || [0, o.half ? 0.5 : 0, 1, o.half ? 1 : 0.5];
  for (let j = 0; j <= n; j++) for (let i = 0; i <= m; i++) {
    const u = i / m, v = j / n, x = u * len, z = (v - hinge) * wid, y = cup * len * u * u - (o.sag || 0) * wid * Math.pow(2 * v - 1, 2);
    const p = turn(x, y, z);
    W.pos.push(root[0] * side + p[0], root[1] + p[1], root[2] + p[2]); W.nor.push(up[0], up[1], up[2]);
    W.uv.push(B[0] + (B[2] - B[0]) * u, 1 - B[1] - (B[3] - B[1]) * v);
  }
  for (let j = 0; j < n; j++) for (let i = 0; i < m; i++) {
    const a = from + j * (m + 1) + i, b = a + 1, c = a + m + 1, d = c + 1;
    if (side > 0) W.idx.push(a, c, b, b, c, d); else W.idx.push(a, b, c, b, d, c);
  }
}

// How steep a roof of wings may be, its ridge `up` above the middle of a body half `w` wide and half
// `h` high, before it cuts into that body; and how steep before its eaves, `wid` from the ridge, come
// lower than `fall` below it.
function inRoof(up, w, h, fall, wid) {
  return Math.min(Math.atan(Math.sqrt(Math.max(0, up * up - h * h)) / w), Math.asin(Math.max(0, Math.min(0.95, fall / wid))));
}

// What a clear wing looks like: a membrane, and the veins of its order. One sheet to each
// kind, tint and mark there is, kept (its `dispose` does nothing): the card has it once.
const _inSheets = new Map();
const IN_TINTS = {                       // [the membrane, its cover, the veins]
  clear: ['214,226,232', 0.2, '46,34,24'], smoky: ['74,62,50', 0.5, '40,30,22'], amber: ['196,150,74', 0.42, '92,58,26'],
  dark: ['38,34,48', 0.74, '20,16,22'], brown: ['112,78,46', 0.6, '52,34,20'], milky: ['236,238,232', 0.42, '120,110,92'],
  green: ['206,230,178', 0.26, '96,150,62'], rust: ['190,98,40', 0.55, '90,44,18'],
};
function inSheet(kind, tint, mark) {
  const night = typeof sceneNight !== 'undefined' && !!sceneNight, key = [kind, tint || 'clear', mark || '', night].join('|');
  let mat = _inSheets.get(key);
  if (mat) return mat;
  const tex = new THREE.CanvasTexture((_IN_PAINT[kind] || _IN_PAINT.bee)(IN_TINTS[tint] || IN_TINTS.clear, mark || ''));
  if ('colorSpace' in tex) tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4; tex.dispose = () => {};
  mat = new THREE.MeshStandardMaterial({ map: tex, transparent: true, alphaTest: 0.02, side: THREE.DoubleSide, forceSinglePass: true,
    depthWrite: false, roughness: 0.92, metalness: 0, envMapIntensity: 0.4, emissive: 0x9fb4c4, emissiveIntensity: 0.06 * (night ? INSECT.night : 1) });
  mat.userData.kept = true; mat.dispose = () => {};
  _inSheets.set(key, mat);
  return mat;
}
// One of each look a wing has, these and the scaled ones (06ca-lepwings.js), for 28ga-links.js to ask the card for.
let _wingLooks = null;
function wingLooks() {
  return _wingLooks || (_wingLooks = [inSheet('bee'), lepWingLook({ map: inSheet('bee').map, transparent: true, alphaTest: 0.4 }, 0)]);
}
// A sheet of two wings, `fore` and `hind` each painting a W × H box whose outline it gives: {out(g), veins: [[width, x, y, …], …]}.
const IN_SHEET = { w: 256, h: 96 };
function _inPainted(parts, tint, over) {
  const W = IN_SHEET.w, H = IN_SHEET.h, cv = document.createElement('canvas');
  cv.width = W; cv.height = H * 2;
  const g = cv.getContext('2d');
  parts.forEach((part, half) => {
    if (!part) return;
    g.save(); g.translate(0, half * H); g.beginPath(); g.rect(0, 0, W, H); g.clip();
    const path = () => { g.beginPath(); part.out(g, W, H); g.closePath(); };
    path(); g.fillStyle = 'rgba(' + tint[0] + ',' + tint[1] + ')'; g.fill();
    g.save(); path(); g.clip();
    const sheen = g.createLinearGradient(0, 0, W, H);                       // as a wing in the sun has
    for (const [at, c] of [[0, '255,255,255,0'], [0.45, '255,255,255,0.16'], [0.6, '190,230,255,0.1'], [1, '255,255,255,0']]) sheen.addColorStop(at, 'rgba(' + c + ')');
    g.fillStyle = sheen; g.fillRect(0, 0, W, H);
    if (over) over(g, W, H, half);                                          // what is painted on it, over the sheen: a mark is no window
    g.strokeStyle = 'rgba(' + tint[2] + ',0.92)'; g.lineCap = 'round'; g.lineJoin = 'round';
    for (const v of part.veins) {
      g.lineWidth = v[0]; g.beginPath(); g.moveTo(v[1] * W, v[2] * H);
      for (let i = 3; i < v.length; i += 2) g.lineTo(v[i] * W, v[i + 1] * H);
      g.stroke();
    }
    if (part.spot) { g.fillStyle = 'rgba(' + tint[2] + ',0.95)'; for (const [x, y, a, b] of part.spot) { g.beginPath(); g.ellipse(x * W, y * H, a * W, b * H, -0.1, 0, 7); g.fill(); } }
    g.restore();
    path(); g.strokeStyle = 'rgba(' + tint[2] + ',0.55)'; g.lineWidth = 1.2; g.stroke();
    g.restore();
  });
  return cv;
}
// Curves through a path's points, [x, y] in shares of the box.
function _inPath(pts) {
  return (g, W, H) => {
    const n = pts.length, mid = (a, b) => [(a[0] + b[0]) / 2 * W, (a[1] + b[1]) / 2 * H], m = mid(pts[n - 1], pts[0]);
    g.moveTo(m[0], m[1]);
    for (let i = 0; i < n; i++) { const e = mid(pts[i], pts[(i + 1) % n]); g.quadraticCurveTo(pts[i][0] * W, pts[i][1] * H, e[0], e[1]); }
  };
}
const _IN_PAINT = {
  // A bee's or a wasp's: a long fore wing with its dark spot and closed cells, a short hind one (06c-flyer.js's drawing of it).
  bee(tint, mark) {
    const fore = { out: _inPath([[0.0, 0.5], [0.2, 0.36], [0.55, 0.1], [0.86, 0.04], [1.0, 0.26], [0.97, 0.62], [0.8, 0.92], [0.5, 0.96], [0.22, 0.76], [0.06, 0.6]]),
      veins: [[3.4, 0.02, 0.5, 0.3, 0.3, 0.6, 0.12, 0.84, 0.1], [2.2, 0.02, 0.52, 0.3, 0.42, 0.52, 0.34, 0.66, 0.3], [2, 0.02, 0.54, 0.26, 0.6, 0.44, 0.66, 0.6, 0.74],
        [1.6, 0.3, 0.42, 0.34, 0.6], [1.6, 0.44, 0.37, 0.46, 0.66], [1.6, 0.52, 0.34, 0.6, 0.5, 0.6, 0.74], [1.5, 0.66, 0.3, 0.74, 0.44, 0.7, 0.62, 0.6, 0.74],
        [1.5, 0.66, 0.3, 0.8, 0.26, 0.9, 0.3], [1.4, 0.74, 0.44, 0.86, 0.42, 0.9, 0.3], [1.4, 0.6, 0.5, 0.74, 0.44], [1.4, 0.46, 0.5, 0.6, 0.5]],
      spot: [[0.64, 0.13, 0.045, 0.05]] };
    const hind = { out: _inPath([[0.0, 0.5], [0.24, 0.26], [0.6, 0.12], [0.86, 0.24], [0.98, 0.48], [0.86, 0.78], [0.58, 0.96], [0.26, 0.84], [0.06, 0.6]]),
      veins: [[2.8, 0.02, 0.5, 0.3, 0.32, 0.62, 0.2, 0.82, 0.28], [1.9, 0.02, 0.52, 0.34, 0.5, 0.56, 0.52, 0.76, 0.6], [1.7, 0.02, 0.54, 0.28, 0.66, 0.5, 0.76],
        [1.4, 0.34, 0.5, 0.36, 0.34], [1.4, 0.56, 0.52, 0.6, 0.24], [1.3, 0.34, 0.5, 0.4, 0.7]] };
    const tip = mark === 'tipped' && ((g, W, H) => { const k = g.createLinearGradient(W * 0.6, 0, W * 0.95, 0); k.addColorStop(0, 'rgba(40,30,26,0)'); k.addColorStop(1, 'rgba(40,30,26,0.75)'); g.fillStyle = k; g.fillRect(0, 0, W, H); });
    return _inPainted([fore, hind], tint, tip || null);
  },
  // A fly's: one pair, broad behind, its long veins running out to the edge; and what is painted on it.
  fly(tint, mark) {
    const fore = { out: _inPath([[0.0, 0.42], [0.16, 0.26], [0.5, 0.08], [0.84, 0.1], [1.0, 0.36], [0.92, 0.7], [0.66, 0.94], [0.34, 0.96], [0.14, 0.8], [0.08, 0.6]]),
      veins: [[3.2, 0.02, 0.42, 0.2, 0.25, 0.5, 0.11, 0.82, 0.12], [1.9, 0.03, 0.44, 0.3, 0.27, 0.62, 0.13], [1.8, 0.1, 0.42, 0.4, 0.3, 0.72, 0.2, 0.9, 0.18],
        [1.8, 0.12, 0.45, 0.45, 0.42, 0.75, 0.38, 0.97, 0.38], [1.7, 0.1, 0.48, 0.4, 0.58, 0.68, 0.62, 0.9, 0.52], [1.6, 0.1, 0.5, 0.32, 0.7, 0.56, 0.88],
        [1.4, 0.44, 0.42, 0.46, 0.59], [1.4, 0.68, 0.62, 0.6, 0.84], [1.3, 0.06, 0.52, 0.18, 0.74]] };
    const dark = 'rgba(38,28,22,0.86)';
    const over = {
      half: (g, W, H) => { g.fillStyle = dark; g.beginPath(); g.moveTo(0, 0); g.lineTo(W, 0); g.lineTo(W * 0.98, H * 0.3); g.bezierCurveTo(W * 0.7, H * 0.34, W * 0.62, H * 0.56, W * 0.44, H * 0.5); g.bezierCurveTo(W * 0.3, H * 0.62, W * 0.2, H * 0.9, 0, H); g.fill(); },
      spots: (g, W, H) => { g.fillStyle = dark; for (const [x, y, r] of [[0.2, 0.34, 0.05], [0.36, 0.26, 0.05], [0.5, 0.16, 0.05], [0.66, 0.14, 0.05], [0.84, 0.2, 0.05], [0.32, 0.56, 0.045], [0.5, 0.44, 0.05], [0.7, 0.4, 0.04], [0.5, 0.68, 0.05], [0.7, 0.64, 0.045], [0.88, 0.46, 0.035], [0.3, 0.8, 0.04]]) { g.beginPath(); g.ellipse(x * W, y * H, r * W, r * W * 0.8, 0, 0, 7); g.fill(); } },
      bands: (g, W, H) => { g.fillStyle = dark; for (const [x, w, k] of [[0.2, 0.09, 0.05], [0.46, 0.12, 0.08], [0.76, 0.15, 0.1]]) { g.beginPath(); g.moveTo(x * W, 0); g.lineTo((x + w) * W, 0); g.lineTo((x + w - k) * W, H); g.lineTo((x - k) * W, H); g.fill(); } },
      net: (g, W, H) => { g.fillStyle = dark; g.fillRect(0, 0, W, H); const roll = inDice(5); g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 120; i++) { g.beginPath(); g.arc(roll() * W, roll() * H, 2 + roll() * 5, 0, 7); g.fill(); } g.globalCompositeOperation = 'source-over'; },
      root: (g, W, H) => { const k = g.createRadialGradient(0, H * 0.45, 2, 0, H * 0.45, W * 0.34); k.addColorStop(0, 'rgba(214,132,30,0.95)'); k.addColorStop(1, 'rgba(214,132,30,0)'); g.fillStyle = k; g.fillRect(0, 0, W, H); },
      white: (g, W, H) => { g.fillStyle = 'rgba(24,18,26,0.94)'; g.fillRect(0, 0, W, H); g.strokeStyle = 'rgba(240,238,230,0.95)'; g.lineWidth = 6; for (const x of [0.34, 0.56, 0.78]) { g.beginPath(); g.moveTo(x * W, 0); g.lineTo((x + 0.1) * W, H); g.stroke(); } },
    }[mark];
    return _inPainted([fore, null], tint, over || null);
  },
  // A dragonfly's: two long narrow pairs, netted, with the notch half way and the spot near the tip.
  glass(tint, mark) {
    const net = (fore) => { const v = []; for (let i = 0; i < 16; i++) { const x = 0.1 + i * 0.055; v.push([0.9, x, 0.2, x + 0.02, 0.8]); } for (const y of [0.34, 0.46, 0.58, 0.7]) v.push([1, 0.06, 0.46, 0.3, y, 0.95, y * 0.9 + 0.04]); v.push([3, 0.0, 0.42, 0.3, 0.26, 0.9, 0.2], [2, 0.02, 0.46, 0.4, 0.34, 0.93, 0.28]); return v; };
    const fore = { out: _inPath([[0, 0.45], [0.14, 0.32], [0.5, 0.2], [0.88, 0.16], [1.0, 0.36], [0.93, 0.66], [0.6, 0.8], [0.28, 0.72], [0.06, 0.56]]), veins: net(true), spot: [[0.84, 0.22, 0.04, 0.045]].concat(mark === 'spots' ? [[0.48, 0.28, 0.035, 0.09], [0.1, 0.46, 0.06, 0.12]] : []) };
    const hind = { out: _inPath([[0, 0.42], [0.12, 0.26], [0.5, 0.16], [0.88, 0.16], [1.0, 0.38], [0.9, 0.7], [0.55, 0.86], [0.2, 0.94], [0.04, 0.66]]), veins: net(false), spot: [[0.84, 0.22, 0.04, 0.045]].concat(mark === 'spots' ? [[0.48, 0.26, 0.035, 0.09], [0.1, 0.5, 0.08, 0.24]] : []) };
    return _inPainted([fore, hind], tint, null);
  },
  // A lacewing's, a cicada's, a tree cricket's: broad, and laid over its back.
  lace(tint, mark) {
    const v = [[3, 0, 0.46, 0.2, 0.2, 0.6, 0.06, 0.94, 0.2], [2, 0.02, 0.5, 0.4, 0.26, 0.95, 0.3]];
    for (let i = 0; i < 9; i++) v.push([1.3, 0.1 + i * 0.05, 0.44 - i * 0.02, 0.3 + i * 0.08, 0.95 - i * 0.07]);
    for (let i = 0; i < 10; i++) v.push([1, 0.18 + i * 0.075, 0.12, 0.2 + i * 0.075, 0.32]);
    if (mark !== 'sparse') for (let i = 0; i < 8; i++) v.push([1, 0.2 + i * 0.09, 0.5, 0.26 + i * 0.09, 0.6]);
    const out = _inPath([[0, 0.5], [0.14, 0.24], [0.5, 0.04], [0.86, 0.1], [1.0, 0.42], [0.88, 0.78], [0.56, 0.97], [0.22, 0.86], [0.05, 0.64]]);
    return _inPainted([{ out: out, veins: v }, { out: out, veins: v }], tint, null);
  },
};
