// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P5 (make the invisible ecology visible) and P9 — see
// docs/DESIGN_PHILOSOPHY.md
//
// ── A bird's body (V5.38, F118) ─────────────────────────────────────────────
//
// Nine baked builds stood for 49 birds. Each is built here now, from what src/bird_forms.py
// says of it (`app.look`), every length of it in centimetres. This file knows no species.
//
//   * **The skin** (birdSkin) is the bird's outline as one sees it from the side: a row of
//     stations from the bill to the tail, each a point of its back, one of its belly and how
//     wide it is there. Sitting, that is the bird as it sits. In the air the same stations
//     are drawn out along a line, so neck, head and trunk keep their lengths, and a feather
//     its place.
//   * **Two poses, one sheet.** At rest: the coat, the wings folded against it feather by
//     feather, the tail closed, and the legs on what it sits on. In the air: the coat drawn
//     out, the tail spread, the feet drawn up or trailing, and a wing to each side on its own
//     joint. Both wear the one sheet (21i-birdplumage.js). All that is not feather (bill,
//     eyes, legs, the twig) is one drawing in the look every figure wears (21b-insects.js).
//     So a bird is two drawings at rest and four in the air.
//   * **Its width is its span.** The spread wings reach exactly as far as `look.span` says,
//     and that is what it is sized by (07-wildlife.js scaleCritterToLife).
//
// It is built as it is seen, and turned back by the angle a bird on a perch is tipped by
// (app.perch_pitch), for the viewer tips it again. In what follows `f` is forward and `y` up;
// the model's own z runs back.

const BIRD = { rows: 42, round: 12, fluff: 1,
  flap: { base: -0.55, amp: 1.7, speed: 0.22, hold: 0.0 },       // the downstroke goes under the level and the upstroke well over it (V2.45b)
  hover: { base: 0, amp: 1.1, speed: 0.4 } };

const _bdLerp = (a, b, t) => a + (b - a) * t;
const _bdAdd = (a, b, k) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
const _bdDot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// ── the skin ────────────────────────────────────────────────────────────────
// `look.rest`: [f, y of its back, f, y of its belly, half its width, where the widest lies between belly 0 and back 1]. Past the
// last of them its coverts run on over the tail's root, above and below, and thin out on it (`look.tail.cover`, how far).
function _bdCoverts(look) {
  const t = look.tail, a = look.rest[look.rest.length - 1], d = t.dir || 0, M = [(a[0] + a[2]) / 2, (a[1] + a[3]) / 2], deep = Math.hypot(a[0] - a[2], a[1] - a[3]) / 2, low = bdRoof(t) * t.half;
  return [[0.5, 1], [0.84, 0.88], [1, 0.34]].map(([q, wide]) => {                                  // (and end in a tongue)
    const s = t.cover * q, k = _plSoft(0, 1.15, q), T = _bdLerp(deep, 0.1 * t.half, k), B = _bdLerp(deep, 0.5 * low, k), c = [M[0] - Math.cos(d) * s, M[1] + Math.sin(d) * s], up = [Math.sin(d), Math.cos(d)];
    return [c[0] + up[0] * T, c[1] + up[1] * T, c[0] - up[0] * B, c[1] - up[1] * B, _bdLerp(a[4], 0.9 * t.half, k) * wide, 0.5];
  });
}
function birdSkin(look) {
  const end = look.rest.length - 1, R = look.rest.concat(_bdCoverts(look)), n = R.length - 1, K = 200, neck = look.neck, tab = [];
  const val = (s) => {
    const i = Math.max(0, Math.min(n - 1, Math.floor(s))), t = s - i, a = R[Math.max(0, i - 1)], b = R[i], c = R[i + 1], d = R[Math.min(n, i + 2)];
    return b.map((v, k) => 0.5 * (2 * v + (c[k] - a[k]) * t + (2 * a[k] - 5 * v + 4 * c[k] - d[k]) * t * t + (3 * v - a[k] - 3 * c[k] + d[k]) * t * t * t));
  };
  let L = 0, U = 0, was = null;
  for (let k = 0; k <= K; k++) {
    const s = k / K * n, v = val(s), T = [v[0], v[1]], B = [v[2], v[3]], M = [(T[0] + B[0]) / 2, (T[1] + B[1]) / 2];
    if (was) {
      const d = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]), mid = d(M, was.M);
      L += mid; U += Math.max(mid, (d(T, was.T) + d(B, was.B)) / 2) * _bdLerp(1.9, 1, _plSoft(neck - 0.6, neck + 0.6, s));
    }
    tab.push(was = { s: s, T: T, B: B, M: M, w: Math.max(0.01, v[4]), m: Math.max(0.2, Math.min(0.8, v[5])), deep: Math.hypot(T[0] - B[0], T[1] - B[1]) / 2, L: L, U: U });
  }
  for (let k = 0; k <= K; k++) {         // how deep it is across its own line: a station leans where the neck bends
    const a = tab[Math.max(0, k - 6)].M, b = tab[Math.min(K, k + 6)].M, q = tab[k], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    q.girth = Math.max(0.6 * q.deep, Math.abs((b[0] - a[0]) * (q.T[1] - q.B[1]) - (b[1] - a[1]) * (q.T[0] - q.B[0])) / d / 2);
  }
  const long = tab.find((q) => q.s >= end - 1e-6).L, whereNeck = tab.find((q) => q.s >= neck).L;
  // In the air a face that is flat, an owl's (`look.dome`, how round), is the front of a dome: the farther out from its bill, the
  // farther back. What comes after moves back with it, and has made most of that up by the tail: it is as long as its kind.
  const out = (q) => Math.sqrt(q.w * q.girth), R0 = Math.max(...tab.filter((q) => q.s <= neck - 1).map(out)), back = (q) => (look.dome || 0) * R0 * (1 - Math.sqrt(Math.max(0, 1 - Math.pow(out(q) / R0, 2))));
  tab.reduce((late, q) => {
    if (q.s <= neck) return (q.late = Math.max(late, back(q) - back(tab[0]) - q.L));
    q.late = late * _bdLerp(1, 0.4, Math.min(1, (q.L - whereNeck) / (long - whereNeck))); return late;
  }, 0);
  const between = (key, x) => {          // the row of the table where `key` is x
    let lo = 0, hi = K;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (tab[m][key] <= x) lo = m; else hi = m; }
    const a = tab[lo], b = tab[hi], t = Math.max(0, Math.min(1, (x - a[key]) / (b[key] - a[key] || 1e-9))), mix = (p, q) => [_bdLerp(p[0], q[0], t), _bdLerp(p[1], q[1], t)];
    return { s: _bdLerp(a.s, b.s, t), T: mix(a.T, b.T), B: mix(a.B, b.B), M: mix(a.M, b.M), w: _bdLerp(a.w, b.w, t), m: _bdLerp(a.m, b.m, t), deep: _bdLerp(a.deep, b.deep, t), girth: _bdLerp(a.girth, b.girth, t), L: _bdLerp(a.L, b.L, t), U: _bdLerp(a.U, b.U, t), late: _bdLerp(a.late, b.late, t) };
  };
  const ofS = (s) => between('s', s), shoulder = neck + 1.4, root = ofS(shoulder).L;
  // A ring of it: where its back and its belly are, in that pose.
  const ring = (q, flying) => {
    if (!flying || look.hover) return { T: q.T, B: q.B, w: q.w, m: q.m };
    const f = root - q.L - q.late, slim = _bdLerp(0.94, 0.8, _plSoft(neck - 1, neck + 1, q.s)), d = q.girth * slim, trunk = _plSoft(neck - 0.5, neck + 1, q.s);         // (its feathers laid close)
    const low = _bdLerp(Math.min(d, 1.15 * q.w), d, trunk), high = _bdLerp(Math.min(2 * d - low, 1.3 * q.w), d, trunk);                                   // (and its crest laid back: what stands over the head is no throat)
    return { T: [f, high], B: [f, -low], w: q.w * (1 - (1 - slim) * 0.6), m: q.m };
  };
  const ofU = (u) => between('U', Math.max(0, Math.min(1, u)) * U);
  // The point of it `u` of the way from bill to tail and `a` round from its back (0) over its right side to its belly (π).
  const point = (u, a, flying, side) => {
    const q = ring(ofU(u), flying), c = Math.cos(a), M = [_bdLerp(q.B[0], q.T[0], q.m), _bdLerp(q.B[1], q.T[1], q.m)], E = c > 0 ? q.T : q.B, k = Math.abs(c);
    return [(side || 1) * q.w * Math.sin(a), M[1] + (E[1] - M[1]) * k, -(M[0] + (E[0] - M[0]) * k)];
  };
  const normal = (u, a, flying, side) => {
    const e = 0.01, p = point(Math.min(1, u + e), a, flying, side), q = point(Math.max(0, u - e), a, flying, side), r = point(u, a + e * 3, flying, side), s = point(u, a - e * 3, flying, side);
    const v = _inUnit(_inCross(_inSub(p, q), _inSub(r, s)), [0, 1, 0]), m = ring(ofU(u), flying), out = [(side || 1) * Math.sin(a), Math.cos(a) * (m.T[1] - m.B[1]), -Math.cos(a) * (m.T[0] - m.B[0])];
    return _bdDot(v, out) < 0 ? [-v[0], -v[1], -v[2]] : v;
  };
  // … and the one that is at (f, y) as one sees it from the side: {u, a, x}, or null where there is none.
  const aside = (f, y, from) => {
    let p = null;
    for (const q of tab) {
      if (q.s < (from == null ? neck - 0.5 : from)) continue;
      const g = (q.T[0] - q.B[0]) * (y - q.B[1]) - (q.T[1] - q.B[1]) * (f - q.B[0]);
      if (p && p.g * g <= 0) {
        const t = p.g / (p.g - g || 1e-9), r = ofS(_bdLerp(p.q.s, q.s, t)), ex = r.T[0] - r.B[0], ey = r.T[1] - r.B[1], k = ((f - r.B[0]) * ex + (y - r.B[1]) * ey) / (ex * ex + ey * ey);
        const c = Math.max(-1, Math.min(1, k > r.m ? (k - r.m) / (1 - r.m) : (k - r.m) / r.m));
        return { u: r.U / U, a: Math.acos(c), x: r.w * Math.sqrt(1 - c * c), k: k, s: r.s };
      }
      p = { q: q, g: g };
    }
    return null;
  };
  // … and the first one from the bill that is so far from the middle line, at that height: a place on a flat face.
  const front = (x, y) => {
    for (const q of tab) {
      const M = _bdLerp(q.B[1], q.T[1], q.m), c = (y - M) / ((y > M ? q.T[1] : q.B[1]) - M || 1e-9);
      if (c >= 0 && c < 1 && q.w * Math.sqrt(1 - c * c) >= x) return { u: q.U / U, a: Math.acos(y > M ? c : -c), x: x, s: q.s };
    }
    return null;
  };
  const head = look.head, girth = (q) => Math.PI * Math.sqrt((q.w * q.w + q.girth * q.girth) / 2);       // half round it
  const body = Math.max(...tab.map((q) => q.deep)), fh = (look.paint.feather || {}).head || 0.13, fb = (look.paint.feather || {}).body || 0.17;
  return {
    ofS: ofS, ofU: ofU, ring: ring, point: point, normal: normal, aside: aside, front: front, shoulder: shoulder, root: root, long: long, body: body, U: U, neck: whereNeck, end: end,
    u: (s) => ofS(s).U / U,
    // for the painter: where a place on the sheet is, and how large its dots are
    at: (u, a) => { const q = ofU(u), p = point(u, a * Math.PI); return { hx: (-p[2] - head[0]) / head[2], hy: (p[1] - head[1]) / head[2], hz: Math.abs(p[0]) / head[2], p: Math.min(1, (q.L - whereNeck) / (long - whereNeck)), h: (1 + Math.cos(a * Math.PI)) / 2 }; },
    along: (u) => { const a = ofU(Math.max(0, u - 0.01)), b = ofU(Math.min(1, u + 0.01)); return Math.max(1e-4, (Math.hypot(a.T[0] - b.T[0], a.T[1] - b.T[1]) + Math.hypot(a.B[0] - b.B[0], a.B[1] - b.B[1])) / 2 / (0.02 * PLUME.w)); },
    round: (u) => Math.max(1e-4, girth(ofU(u)) / (PLUME.coat - 2 * PLUME.pad)),
    step: (u) => { const q = ofU(u); return _bdLerp(head[2] * fh * (0.55 + 0.45 * _plSoft(0, 1.6, q.s)), body * fb, _plSoft(neck - 0.8, neck + 1.4, q.s)); },
    fluff: (u, a) => { const q = ofU(u); return _bdLerp(0.62, 0.35 + 0.65 * _plSoft(0.3, 0.75, a), _plSoft(neck - 2, neck + 1.5, q.s)); },
  };
}

// ── the pen: one drawing of painted feathers ────────────────────────────────
function bdPen() { return { pos: [], nor: [], uv: [], shine: [], idx: [] }; }
function _bdPut(P, p, n, u, v, s) { P.pos.push(p[0], p[1], p[2]); P.nor.push(n[0], n[1], n[2]); P.uv.push(u, v); P.shine.push(s[0], s[1]); return P.pos.length / 3 - 1; }
// A face, turned so that it is seen from where its first corner looks.
function _bdFace(P, a, b, c) {
  const at = (i) => [P.pos[3 * i], P.pos[3 * i + 1], P.pos[3 * i + 2]], A = at(a), n = _inCross(_inSub(at(b), A), _inSub(at(c), A));
  if (n[0] * P.nor[3 * a] + n[1] * P.nor[3 * a + 1] + n[2] * P.nor[3 * a + 2] < 0) P.idx.push(a, c, b); else P.idx.push(a, b, c);
}
function _bdQuad(P, a, b, c, d) { _bdFace(P, a, b, c); _bdFace(P, b, d, c); }
function bdMesh(P, mat, name) {
  const g = new THREE.BufferGeometry();
  for (const [key, list, size] of [['position', P.pos, 3], ['normal', P.nor, 3], ['uv', P.uv, 2], ['aShine', P.shine, 2]]) g.setAttribute(key, new THREE.Float32BufferAttribute(list, size));
  g.setIndex(P.idx);
  const m = new THREE.Mesh(g, mat);
  m.name = name;
  return m;
}
const _BD_COAT = (u, a) => [u, (PLUME.pad + a * (PLUME.coat - 2 * PLUME.pad)) / PLUME.h];                                   // a place of the coat on the sheet
// A place on a quill: `q` −1 its leading edge, 1 the other, `t` root to tip.
function _bdQuill(slot, q, t) { return [(slot + 0.5 + q * 0.45) * PLUME.quill / PLUME.w, (PLUME.coat + 2 + t * (PLUME.h - PLUME.coat - 4)) / PLUME.h]; }

const _bdGloss = (look, skin, u, a) => plFeather(look.paint.marks, skin.at(u, a), 0.5).shine;
// The coat itself, from the bill to where the tail comes out.
function bdCoat(P, skin, flying, look) {
  const N = BIRD.rows, k = BIRD.round, sides = k * 2, from = P.pos.length / 3, matt = [0.78, 0], gloss = (u, a) => _bdGloss(look, skin, u, a) || matt;
  for (let r = 0; r <= N; r++) for (let j = 0; j < sides; j++) {
    const a = j / k * Math.PI, right = a <= Math.PI, b = right ? a : 2 * Math.PI - a, side = right ? 1 : -1, u = r / N, [x, v] = _BD_COAT(u, b / Math.PI);
    _bdPut(P, skin.point(u, b, flying, side), skin.normal(u, b, flying, side), x, v, gloss(u, b / Math.PI));
  }
  for (let r = 0; r < N; r++) for (let j = 0; j < sides; j++) { const i = (j + 1) % sides, a = from + r * sides; _bdQuad(P, a + j, a + i, a + sides + j, a + sides + i); }
  for (const [r, way] of [[0, 1], [N, -1]]) {                    // closed at the bill and at the tail
    const q = skin.ring(skin.ofU(r / N), flying), c = [0, (q.T[1] + q.B[1]) / 2, -(q.T[0] + q.B[0]) / 2], m = _bdPut(P, c, [0, 0, -way], r / N, 0.3, matt);
    for (let j = 0; j < sides; j++) { const a = from + r * sides + j, b = from + r * sides + (j + 1) % sides; _bdFace(P, m, a, b); }
  }
}
// Loose tips that stand off it a little, so that its outline is feathers and not a line.
function bdFluff(P, skin, flying, look, many, seed, bare) {
  const roll = inDice(seed), f = look.paint.feather || {};
  for (let i = 0; i < many * BIRD.fluff; i++) {
    const u = 0.06 + 0.92 * roll(), a = roll() * Math.PI, side = roll() < 0.5 ? 1 : -1;
    const p = skin.point(u, a, flying, side), n = skin.normal(u, a, flying, side);
    if (bare && bare(p, u, a)) continue;
    const gloss = _bdGloss(look, skin, u, a / Math.PI) || [0.85, 0], q = skin.point(Math.min(1, u + 0.02), a, flying, side), back = _inUnit(_inSub(q, p), [0, 0, 1]), step = skin.step(u), L = step * (1.1 + 0.9 * roll()) * (0.7 + 0.5 * skin.fluff(u, a / Math.PI)), w = step * 0.3;
    const across = _inUnit(_inCross(n, back)), d = _inUnit(_bdAdd(back, n, 0.1 + 0.11 * roll())), root = _bdAdd(p, n, -0.02 * step), tip = _bdAdd(root, d, L), [x, v] = _BD_COAT(u, a / Math.PI);
    const [x2, v2] = _BD_COAT(Math.min(1, u + 0.02 * L / (_inLen(_inSub(q, p)) || L)), a / Math.PI);      // (as long on the sheet as it is: painted as what it lies over, it shows at the outline and nowhere else)
    const ia = _bdPut(P, _bdAdd(root, across, w), n, x, v - 0.004, gloss), ib = _bdPut(P, _bdAdd(root, across, -w), n, x, v + 0.004, gloss), ic = _bdPut(P, tip, n, x2, v2, gloss);
    P.idx.push(ia, ib, ic, ib, ia, ic);
  }
}

// The small feathers that run forward over the root of its bill, so that the bill comes out of the face and is not set on it.
function bdBristles(P, skin, flying, look) {
  const b = look.bill, h = look.head[2], roll = inDice(5), n = b.bristles == null ? 34 : b.bristles, dip = b.dip || 0, S = [0.85, 0];
  for (let i = 0; i < n; i++) for (const side of [1, -1]) {
    const a = (i + 0.2 + 0.6 * roll()) / n * Math.PI, u = 0.008 + 0.022 * roll(), p = skin.point(u, a, flying, side), m = skin.normal(u, a, flying, side), [x, v] = _BD_COAT(u, a / Math.PI);      // (each in the colour of where it grows)
    const L = (Math.min(b.long, 1.3 * b.deep) * 0.17 + 0.06 * h) * (a < 1.9 ? 1.1 : 0.85) * (0.7 + 0.6 * roll()), w = h * 0.036;
    const d = _inUnit([-p[0] * 0.55 / (L || 1), -Math.sin(dip) + (a < 1.5 ? -0.3 : 0.2), -Math.cos(dip)]), e = _inUnit(_inCross(d, m), [1, 0, 0]), root = _bdAdd(p, m, -0.015 * h);
    _bdFace(P, _bdPut(P, _bdAdd(root, e, -w), m, x, v, S), _bdPut(P, _bdAdd(root, e, w), m, x, v, S), _bdPut(P, _bdAdd(_bdAdd(p, m, 0.02 * h), d, 1.15 * L), m, x, v, S));
  }
}
// The ridge over a hawk's eye: a roof of feathers from before it to behind it. `look.eye.brow`: how far it stands out, in heads.
function bdBrow(P, skin, flying, look, side) {
  const e = look.eye, h = look.head, r = e.r / h[2], from = P.pos.length / 3, N = 6, S = [0.8, 0], at = (x, y) => skin.aside(h[0] + x * h[2], h[1] + y * h[2], 0);
  const rows = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N, x = e.at[0] + r * (2.1 - 4.4 * t), y = e.at[1] + r * (0.55 + 0.75 * t), top = at(x - 0.3 * r, y + 1.5 * r), eave = at(x, y), back = at(x, y - 0.1 * r);
    if (!top || !eave || !back) return;
    const q = skin.point(eave.u, eave.a, flying, side), m = skin.normal(eave.u, eave.a, flying, side), out = e.brow * h[2] * Math.sin(Math.PI * Math.min(1, 0.16 + 0.84 * t) * 0.96);
    rows.push([[skin.point(top.u, top.a, flying, side), skin.normal(top.u, top.a, flying, side), top], [_bdAdd(q, m, out * 0.8), _inUnit(_bdAdd(m, [0, 1, 0], 0.5)), eave], [_bdAdd(_bdAdd(q, m, out), [0, -1, 0], 0.25 * e.r), _inUnit(_bdAdd(m, [0, -1, 0], 0.2)), eave], [_bdAdd(skin.point(back.u, back.a, flying, side), m, -0.1 * e.r), _inUnit(_bdAdd(m, [0, -1, 0], 2)), back]]);
  }
  for (const row of rows) for (const [p, n, c] of row) { const [x, v] = _BD_COAT(c.u, c.a / Math.PI); _bdPut(P, p, n, x, v, S); }
  for (let i = 0; i < N; i++) for (let j = 0; j < 3; j++) { const a = from + i * 4 + j; _bdQuad(P, a, a + 1, a + 4, a + 5); }
}
// Feathers that stand off it: a crest, an owl's ears, a crane's bustle. `look.plumes`, one to a bunch: s [from, to] the
// stations they root at, a [from, to] how far round from the back, many to a side, long, half, go [back, up, out] the way
// they run, bend how far they droop, point, quill (or they wear the coat where they root), rest (only while it sits or stands).
function bdPlumes(P, skin, flying, look) {
  (look.plumes || []).forEach((q, b) => {
    if (flying && q.rest) return;
    const roll = inDice(31 + b), n = q.many || 5;
    for (let i = 0; i < n; i++) for (const side of [1, -1]) {
      const o = n > 1 ? i / (n - 1) : 0, u = skin.u(_bdLerp(q.s[0], q.s[1], o)), a = _bdLerp(q.a[0], q.a[1], o) + (roll() - 0.5) * 0.12, p = skin.point(u, a, flying, side), m = skin.normal(u, a, flying, side);
      const long = q.long * (0.82 + 0.3 * roll()) * (q.even ? 1 : 1 - 0.35 * o), d = _inUnit([side * (q.go[2] + (roll() - 0.5) * 0.12), q.go[1] * (flying ? 0.35 : 1) + (roll() - 0.5) * 0.1, q.go[0] + (flying ? 0.6 * Math.abs(q.go[1]) : 0)]), e = _inUnit(_inCross(d, m), [1, 0, 0]), up = _inUnit(_inCross(e, d)), n2 = _bdDot(up, m) < 0 ? [-up[0], -up[1], -up[2]] : up;
      const root = _bdAdd(p, m, -0.1 * q.half), rows = [0, 0.3, 0.6, 0.85, 1].map((t) => { const k = _bdWide(t, 1 - (q.point == null ? 0.7 : q.point), 0), c = _bdAdd(_bdAdd(root, d, long * t), [0, -1, 0], (q.bend || 0) * long * t * t), w = q.half * k; return { l: _bdAdd(c, e, w), c: c, r: _bdAdd(c, e, -w), n: n2, t: t, k: k }; });
      if (q.quill) { bdFeather(P, rows, QUILLS[q.quill], QUILLS[q.quill], look.wing.shine); continue; }
      for (const way of [1, -1]) {
        const from = P.pos.length / 3, N = way > 0 ? n2 : [-n2[0], -n2[1], -n2[2]];
        for (const r of rows) for (const [x, j] of [[r.l, -1], [r.c, 0], [r.r, 1]]) { const [U, V] = _BD_COAT(Math.min(1, u + 0.03 * r.t), Math.max(0, a / Math.PI + 0.012 * j)); _bdPut(P, x, N, U, V, [0.8, 0]); }
        for (let r = 0; r + 1 < rows.length; r++) for (let j = 0; j < 2; j++) { const k = from + r * 3 + j; _bdQuad(P, k, k + 1, k + 3, k + 4); }
      }
    }
  });
}

// ── one feather ─────────────────────────────────────────────────────────────
// `rows`, root to tip: {l, c, r: its leading edge, its shaft, its other edge; n: the way it looks; t; k: how much of its
// width it has there}. `under`: its other side is drawn too, off that quill.
function bdFeather(P, rows, slot, under, shine) {
  const S = shine || [0.62, 0];
  for (const [quill, way] of under == null ? [[slot, 1]] : [[slot, 1], [under, -1]]) {
    const at = rows.map((o) => {
      const e = _inUnit(_inSub(o.r, o.l), [1, 0, 0]), n = way > 0 ? o.n : [-o.n[0], -o.n[1], -o.n[2]], lean = (k) => _inUnit(_bdAdd(n, e, 0.34 * k));
      const put = (p, m, q) => { const [u, v] = _bdQuill(quill, q * o.k, o.t); return _bdPut(P, p, m, u, v, S); };
      return [put(o.l, lean(-1), -1), put(o.c, n, 0), put(o.r, lean(1), 1)];
    });
    for (let i = 0; i + 1 < at.length; i++) { const [a, b, c] = at[i], [d, e, f] = at[i + 1]; _bdQuad(P, a, b, d, e); _bdQuad(P, b, c, e, f); }
  }
}
// How wide a feather is along itself, 1 at its widest: `blunt` 1 round, 0 drawn out to a point; `cut` narrowed toward its tip, as a hawk's fingers are.
function _bdWide(t, blunt, cut) {
  const from = 0.34 + 0.36 * blunt, x = Math.max(0, (t - from) / (1 - from));
  return Math.max(0.05, (0.72 + 0.28 * _plSoft(0, 0.3, t)) * Math.pow(Math.max(0, 1 - Math.pow(x, 1.5 + 1.3 * blunt)), 0.62)) * (1 - (cut || 0) * _plSoft(0.42, 0.62, t));
}
const _BD_ALONG = [0, 0.3, 0.55, 0.74, 0.88, 0.96, 1];

// ── the folded wing ─────────────────────────────────────────────────────────
// It lies on the body: a plate from the bend at the breast to the tips over the tail, as wide out as the body is under it.
// `look.wing.fold`: front [f, y] the bend, top [f, y] the shoulder, tip [f, y], wide (at the tip), low and up (how full its
// lower and its upper edge are).
function bdPlate(look, skin) {
  const q = look.wing.fold, NS = 28, NW = 8, dir = _inUnit([q.tip[0] - q.front[0], q.tip[1] - q.front[1], 0]), out = [-dir[1], dir[0]];        // out: up and off the lower edge
  const up = out[1] > 0 ? out : [-out[0], -out[1]], half = (q.wide || 0.4) / 2, D = skin.body;
  const bow = (A, B, k, s) => { const C = [(A[0] + B[0]) / 2 + up[0] * k, (A[1] + B[1]) / 2 + up[1] * k], r = 1 - s; return [r * r * A[0] + 2 * r * s * C[0] + s * s * B[0], r * r * A[1] + 2 * r * s * C[1] + s * s * B[1]]; };
  const edges = (s, w) => { const a = bow(q.front, [q.tip[0] - up[0] * half, q.tip[1] - up[1] * half], -(q.low || 0), s), b = bow(q.top, [q.tip[0] + up[0] * half, q.tip[1] + up[1] * half], q.up || 0, s); return [_bdLerp(a[0], b[0], w), _bdLerp(a[1], b[1], w)]; };
  let most = [];                       // no higher than the back under it, where there is a back under it
  for (let i = 0; i <= NS; i++) {
    const on = (w) => { const [f, y] = edges(i / NS, w), r = skin.aside(f, y); return !!r && r.k < 0.9; };
    let lo = 0, hi = 1;
    if (!on(0)) { most.push(i ? most[i - 1] : 1); continue; }
    if (on(1)) { most.push(1); continue; }
    for (let n = 0; n < 7; n++) { const m = (lo + hi) / 2; if (on(m)) lo = m; else hi = m; }
    most.push(Math.max(0.5, lo));
  }
  for (let n = 0; n < 3; n++) most = most.map((v, i) => Math.min(v, (most[Math.max(0, i - 1)] + 2 * v + most[Math.min(NS, i + 1)]) / 4));
  const side = (s, w) => { const a = Math.max(0, Math.min(NS, s * NS)), i = Math.min(NS - 1, a | 0); return edges(s, w * _bdLerp(most[i], most[i + 1], a - i)); };
  const X = [];
  for (let j = 0; j <= NW; j++) {
    const row = []; let last = -1;
    for (let i = 0; i <= NS; i++) { const [f, y] = side(i / NS, j / NW), r = skin.aside(f, y); if (r && (last === i - 1)) { row.push(r.x); last = i; } else row.push(null); }
    const end = 0.1 * D;
    for (let i = last + 1; i <= NS; i++) { const t = (i - last) / (NS - last || 1); row[i] = _bdLerp(last < 0 ? D * 0.5 : row[last], end, _plSoft(0, 1, t)); }
    X.push(row);
  }
  for (let n = 0; n < 3; n++) for (const row of X) { const r = row.slice(); for (let i = 1; i < NS; i++) row[i] = (r[i - 1] + 2 * r[i] + r[i + 1]) / 4; }
  const x = (s, w) => { const a = Math.max(0, Math.min(NS, s * NS)), b = Math.max(0, Math.min(NW, w * NW)), i = Math.min(NS - 1, a | 0), j = Math.min(NW - 1, b | 0), t = a - i, v = b - j; return _bdLerp(_bdLerp(X[j][i], X[j][i + 1], t), _bdLerp(X[j + 1][i], X[j + 1][i + 1], t), v); };
  // under the breast's feathers at the bend, under the flank's along its lower edge, and over the back
  const tuck = (s, w) => _plSoft(0, 0.18, s) * _plSoft(-0.02, 0.15, w) * (1 - 0.72 * _plSoft(0.8, 1.02, w)) * (1 - _plSoft(1.0, 1.12, w));
  // and past the coverts it lies down on the tail, a little aslant: on edge the two were black lines on it
  const t = look.tail, e = skin.ring(skin.ofS(skin.end), false), R = [(e.T[0] + e.B[0]) / 2, (e.T[1] + e.B[1]) / 2], cd = Math.cos(t.dir || 0), sd = Math.sin(t.dir || 0);
  const lies = (p, w) => {
    const v = p[1] - R[1], z = p[2] + R[0], along = v * sd + z * cd, k = _plSoft(0.45 * t.cover, 1.1 * t.cover, along);
    if (k <= 0) return p;
    const high = _bdLerp(v * cd - z * sd, _bdLerp(-0.08, 0.36, w) * t.half, k);
    return [_bdLerp(p[0], _bdLerp(1.3, 0.2, w) * t.half, k), R[1] + along * sd + high * cd, along * cd - high * sd - R[0]];
  };
  const bare = (s, w0) => {             // (a feather that hangs over its upper edge turns down onto the back, and ends in its feathers)
    const w = w0 > 0.96 ? 0.96 + 0.4 * (w0 - 0.96) : w0, [f, y] = side(s, w), r = w0 > 0.6 && skin.aside(f, y), X0 = x(s, w);
    return lies([r ? _bdLerp(X0, Math.min(X0, r.x + 0.1 * D * (1 - _plSoft(0.92, 1.1, w0))), Math.max(_plSoft(0.8, 0.95, r.k), _plSoft(0.86, 1.04, w0))) : X0, y, -f], w);
  };
  const at = (s, w, above, sign) => {
    const p = bare(s, w), n = _inUnit(_inCross(_inSub(bare(Math.min(1, s + 0.03), w), bare(Math.max(0, s - 0.03), w)), _inSub(bare(s, Math.min(1, w + 0.06)), bare(s, Math.max(0, w - 0.06)))), [1, 0, 0]), m = n[0] < 0 ? [-n[0], -n[1], -n[2]] : n, h = D * ((0.05 + (above || 0)) * tuck(s, w) - 0.022);
    return { p: [(p[0] + m[0] * h) * sign, p[1] + m[1] * h, p[2] + m[2] * h], n: [m[0] * sign, m[1], m[2]] };
  };
  const wide = (s) => { const a = side(s, 0), b = side(s, 1); return Math.max(0.05, Math.hypot(a[0] - b[0], a[1] - b[1])); };
  return { at: at, wide: wide, side: side };
}
function bdFold(P, look, skin, plate, sign) {
  const f = look.wing.feathers || {}, chord = plate.wide(0.3), cut = look.wing.cut || 0, as = (name) => QUILLS[(f.as || {})[name] || name];
  // a feather from (s, w) to (s, w) on the plate, half so wide (of the wing's depth)
  const lay = (a, b, half, slot, above, o) => {
    const q = o || {}, rows = _BD_ALONG.map((t) => {
      const s = _bdLerp(a[0], b[0], t), w = _bdLerp(a[1], b[1], t) + (q.bow || 0) * Math.sin(t * Math.PI), k = _bdWide(t, q.blunt == null ? 0.75 : q.blunt, q.cut), hw = half * chord * k / plate.wide(s);
      const up = above + (q.rise || 0) * t, C = plate.at(s, w, up + 0.006 * k, sign), A = plate.at(s, w - hw, up, sign), B = plate.at(s, w + hw, up, sign);
      return { l: A.p, c: C.p, r: B.p, n: C.n, t: (q.from || 0) + (1 - (q.from || 0)) * t, k: k };
    });
    bdFeather(P, rows, slot, q.under, look.wing.shine);
  };
  const np = 7, ns = 6, reach = 0.64, pace = 0.045;
  // the primaries: the longest lowest, each next one shorter and over it
  for (let i = 0; i < np; i++) lay([0.34, 0.14 + 0.055 * i], [1 - pace * Math.pow(i, 1.12), 0.24 + 0.085 * i], 0.15, QUILLS.primary, 0.002 + 0.0055 * i, { blunt: look.wing.blunt == null ? 0.35 : look.wing.blunt, under: QUILLS.primary_under, cut: cut * 0.5 });
  for (let i = 0; i < ns; i++) lay([0.24, 0.16 + 0.09 * i], [reach + 0.012 * i, 0.2 + 0.1 * i], 0.14, as('secondary'), 0.044 + 0.005 * i, { blunt: 0.7 });
  for (let i = 0; i < 3; i++) lay([0.18, 0.72 + 0.05 * i], [reach + 0.1 - 0.085 * i, 0.72 + 0.1 * i], 0.19, QUILLS.tertial, 0.074 + 0.007 * i, { blunt: 0.8 });
  const g = 8, m = 7;
  for (let i = 0; i < g; i++) lay([0.1, 0.1 + 0.82 * i / (g - 1)], [0.385 + 0.013 * i, 0.1 + 0.8 * i / (g - 1)], 0.66 / g, as('greater'), 0.092 + 0.003 * i, { blunt: 0.85, from: 0.25 });
  for (let i = 0; i < m; i++) lay([0.045, 0.1 + 0.86 * i / (m - 1)], [0.196 + 0.012 * i, 0.09 + 0.86 * i / (m - 1)], 0.74 / m, as('median'), 0.114 + 0.0025 * i, { blunt: 0.9, from: 0.35 });
  // the lesser coverts, small and close, over the shoulder, and over the roots of the next
  const from = P.pos.length / 3, S = [0, 0.03, 0.06, 0.09, 0.118], nv = 14;
  for (const s of S) for (let j = 0; j <= nv; j++) { const w = 1.02 * j / nv, last = s === S[4], q = plate.at(last ? s + 0.018 * (j % 2) - 0.008 : s, w, 0.138 - 0.01 * _plSoft(0.06, 0.12, s), sign); _bdPut(P, q.p, q.n, (as('lesser') + 0.06 + (f.as && f.as.lesser ? 0.88 : 1.88) * Math.min(1, w)) * PLUME.quill / PLUME.w, (PLUME.coat + 3 + 98 * s / 0.118) / PLUME.h, look.wing.shine || [0.7, 0]); }
  for (let i = 0; i + 1 < S.length; i++) for (let j = 0; j < nv; j++) { const a = from + i * (nv + 1) + j; _bdQuad(P, a, a + 1, a + nv + 1, a + nv + 2); }
  // and the scapulars, off the back and down over its upper edge
  const many = f.scapulars == null ? 7 : f.scapulars;
  for (let i = 0; i < many; i++) lay([0.02 + 0.055 * i, 1.0 - 0.015 * i], [0.2 + 0.062 * i, 0.8 + 0.022 * i], 0.16, QUILLS.scapular, 0.142 + 0.003 * (many - i), { blunt: 0.9, from: 0.3 });
}

// ── the tail ────────────────────────────────────────────────────────────────
// Six feathers to a side, the middle ones on top. `look.tail`: long (out of the coat), half (a feather's width), shape (how
// much longer the outermost is than the middle one, as a share: under 0 it is rounded, over 0 notched), point, fan.
const _BD_FALL = 0.19;                       // shut, each feather lies so much lower than the one on it, in half its width
function bdRoof(t) { return _BD_FALL * ((t.feathers || 6) - 1) + 0.58; }       // … and so low is its lowest edge
function bdTail(P, look, root, back, up, open) {
  const t = look.tail, right = _inUnit(_inCross(back, up)), n = t.feathers || 6, barred = !!look.paint.quills.tail_mid.bars, spread = open ? (t.fan == null ? 0.34 : t.fan) : 0.05;
  for (let i = n - 1; i >= 0; i--) for (const side of [1, -1]) {
    const o = i / (n - 1), a = side * (0.12 / n + spread * (i + 0.3) / (n - 0.7)), d = [0, 1, 2].map((k) => back[k] * Math.cos(a) + right[k] * Math.sin(a)), e = [0, 1, 2].map((k) => right[k] * Math.cos(a) - back[k] * Math.sin(a));
    const long = t.long * (1 + (t.shape || 0) * Math.pow(o, t.grade || 1.4)), g = barred ? long / t.long : 1, half = t.half * (1 - 0.12 * o), low = -(0.014 * i + 0.003 * (side > 0 ? 1 : 0)) * t.half * 2, out = side * (open ? 0.1 : 0.16) * t.half * i;
    const roof = open ? 0.12 * o : 0.62 * Math.pow(o, 0.8) + 0.04, fall = open ? 0.05 * i : _BD_FALL * i;         // shut, it is a roof: the outer ones lie lower, and lean
    const rows = _BD_ALONG.map((s) => {
      const out2 = _plSoft(0.18, 0.5, s), k = _bdWide(s, t.point == null ? 0.72 : 1 - t.point, 0) * (0.6 + 0.4 * _plSoft(0.05, 0.3, s)), p = [0, 1, 2].map((m) => root[m] + d[m] * long * s + up[m] * (low - fall * t.half * out2) + right[m] * out * (0.4 + 0.6 * out2)), w = half * k, lean = roof * out2;
      return { l: _bdAdd(_bdAdd(p, e, side * w), up, -lean * w), c: _bdAdd(p, up, 0.05 * w), r: _bdAdd(_bdAdd(p, e, -side * w), up, 0.3 * lean * w), n: _inUnit(_bdAdd(up, right, side * (0.1 + lean))), t: s < 0.7 ? s * g : _bdLerp(0.7 * g, 1, (s - 0.7) / 0.3), k: k };         // (bars run on from one feather to the next)
    });
    bdFeather(P, rows, i === 0 ? QUILLS.tail : i < n - 2 ? QUILLS.tail_mid : QUILLS.tail_outer, i < n - 2 ? QUILLS.tail_under : QUILLS.tail_outer_under, t.shine || look.wing.shine);
  }
}

// ── the spread wing ─────────────────────────────────────────────────────────
// The right one, its joint at the origin, out to x = `reach`; the left is its mirror. `look.wing`: chord (root to hind edge),
// hand (the share of its length that is primaries), round (how much shorter the outermost primary is than the longest),
// sweep (how far its tip lies behind its bend), cut (fingers), primaries, secondaries.
function bdWing(P, look, reach, sign) {
  const W = look.wing, c = W.chord, hand = W.hand || 0.56, np = W.primaries || 9, ns = W.secondaries || 9, blunt = W.blunt == null ? 0.35 : W.blunt, S = W.shine || [0.62, 0];
  const wristX = reach * (1 - hand) * 0.92, wristZ = -c * (W.bend == null ? 0.2 : W.bend), tipX = wristX + reach * 0.13, tipZ = wristZ * 0.72;
  const list = [];
  for (let i = 0; i < ns; i++) { const o = i / ns; list.push({ x: _bdLerp(0, wristX, o + 0.02), z: _bdLerp(0.0, wristZ * 0.8, o) + c * 0.1, a: 0.02 + 0.2 * o, long: c * (0.86 + 0.06 * Math.sin(o * 3)), half: wristX / ns * 1.3, arm: 1, o: o }); }
  const far = (W.sweep || 0) * c;
  for (let i = 0; i < np; i++) {
    const o = i / (np - 1), x = _bdLerp(wristX, tipX, o), z = _bdLerp(wristZ * 0.8 + c * 0.1, tipZ + c * 0.02, o), a = 0.24 + (1.18 + 0.14 * (1 - Math.min(1, (W.sweep || 0) * 0.6))) * Math.pow(o, 0.82);
    const peak = W.peak == null ? 0.78 : W.peak, best = (reach - tipX) / Math.sin(1.25), near = c * 0.92, k = o < peak ? Math.pow(o / peak, 1.1) : 1 - (W.round || 0.12) * Math.pow((o - peak) / (1 - peak), 1.3);
    list.push({ x: x, z: z, a: a, long: o < peak ? _bdLerp(near, best, k) : best * k, half: reach * (W.broad || 0.05) * (1 + 0.25 * (1 - o)), arm: 0, o: o, far: far });
  }
  // out to the span, to the hair
  let most = 0;
  for (const q of list) most = Math.max(most, q.x + Math.sin(q.a) * q.long);
  const fit = reach / most, deep = c * 0.035, place = (q, t) => { const s = q.long * t, x = (q.x + Math.sin(q.a) * s) * fit, z = q.z + Math.cos(q.a) * s + (q.far || 0) * Math.pow(Math.max(0, (x - wristX) / (reach - wristX)), 2) * t; return [x, 0.07 * c * Math.sin(Math.min(1, Math.max(0, z / c + 0.25)) * Math.PI) - 0.02 * c * (x / reach) + (W.curl || 0) * reach * Math.pow(Math.max(0, x / reach - 0.55), 2), z]; };
  const n = list.length, lies = (q, i) => deep * ((0.5 - i / n) * 0.9 - (q.arm ? 0 : 0.3));              // each under the one inside it, the hand's under the arm's
  list.forEach((q, i) => {
    const rows = _BD_ALONG.map((t) => {
      const p = place(q, t), d = _inUnit(_inSub(place(q, Math.min(1, t + 0.05)), place(q, Math.max(0, t - 0.05)))), e = _inUnit(_inCross(d, [0, 1, 0])), k = _bdWide(t, q.arm ? 0.78 : blunt, q.arm ? 0 : (W.cut || 0) * _plSoft(0.25, 0.6, q.o)), w = q.half * k, y = lies(q, i);
      const at = (s) => [sign * (p[0] + e[0] * w * s), p[1] + e[1] * w * s + y + (s ? 0 : 0.06 * w), p[2] + e[2] * w * s];
      return { l: at(1), c: at(0), r: at(-1), n: _inUnit([0, 1, 0]), t: t, k: k };
    });
    bdFeather(P, rows, q.arm ? (q.o < 0.2 ? QUILLS.tertial : QUILLS.secondary) : QUILLS.primary, q.arm ? QUILLS.secondary_under : QUILLS.primary_under, S);
  });
  // the greater coverts over their roots, above and below
  list.forEach((q, i) => {
    if (i % 1) return;
    for (const way of [1, -1]) {
      const long = (q.arm ? 0.44 : 0.3) * (q.arm ? 1 : 1.1) * c, r = { ...q, long: long }, rows = [0, 0.4, 0.72, 0.92, 1].map((t) => {
        const p = place(r, t), d = [Math.sin(q.a), 0, Math.cos(q.a)], e = _inCross(d, [0, 1, 0]), k = _bdWide(t, 0.9, 0), w = q.half * 1.02 * k, y = way * deep * (0.9 - 0.3 * t) + lies(q, i);
        const at = (s) => [sign * (p[0] + e[0] * w * s), p[1] + y + (s ? 0 : way * 0.06 * w), p[2] + e[2] * w * s];
        return { l: at(1), c: at(0), r: at(-1), n: [0, way, 0], t: 0.25 + 0.75 * t, k: k };
      });
      bdFeather(P, rows, way > 0 ? QUILLS.greater : QUILLS.under_covert, null, S);
    }
  });
  // the arm and the hand in their small coverts: thick in front, thin behind
  const NX = 9, Z = [0, 0.1, 0.3, 0.6, 1];
  for (const way of [1, -1]) {
    const from = P.pos.length / 3;
    for (let i = 0; i <= NX; i++) {
      const o = i / NX, x = o * (wristX + reach * 0.23), past = Math.max(0, (x - wristX) / (reach * 0.23)), lead = (x < wristX ? _bdLerp(-c * 0.06, wristZ, _plSoft(0, 1, x / wristX)) : wristZ + (W.sweep || 0) * c * 0.25 * past * past), wide = c * (x < wristX ? 0.42 : _bdLerp(0.42, 0.015, Math.pow(past, 0.8))), thick = (c * 0.075 * (1 - 0.72 * o) + deep * 0.5) * (1 - 0.7 * past * past);
      for (const z of Z) { const y = way * thick * Math.sqrt(Math.max(0, z < 0.3 ? 1 - Math.pow((0.3 - z) / 0.3, 2) : 1 - 0.62 * Math.pow((z - 0.3) / 0.7, 1.4))), p = [x * fit, 0, lead + wide * z], hump = 0.07 * c * Math.sin(Math.min(1, Math.max(0, p[2] / c + 0.25)) * Math.PI); _bdPut(P, [sign * p[0], hump + y, p[2]], _inUnit([0, way * (0.35 + z), z < 0.3 ? -(0.6 - 2 * z) : 0.15]), (QUILLS.lesser + 0.08 + 1.84 * Math.abs((o * 3 + 1) % 2 - 1)) * PLUME.quill / PLUME.w, (PLUME.coat + (way > 0 ? 3 : 107) + 96 * z) / PLUME.h, S); }
    }
    for (let i = 0; i < NX; i++) for (let j = 0; j + 1 < Z.length; j++) { const a = from + i * Z.length + j; _bdQuad(P, a, a + 1, a + Z.length, a + Z.length + 1); }
  }
}
