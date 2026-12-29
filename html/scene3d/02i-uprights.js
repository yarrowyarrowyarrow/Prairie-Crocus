// html/scene3d/02i-uprights.js — what stands along a line: hedges, boards, stone (V4.82, F393).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// V4.81 made the ground of what it is made of, and what stood round it was still
// plain blocks: a hedge one flat green box, a raised bed a brown one, a board
// fence a panel with its own shadow in dots all over it. The same way of making
// a thing does for them: a square of leaves, of boards or of stones is BUILT once
// and photographed (02g-ground.js), and laid on the faces with its depth followed
// near the eye (02h-groundlook.js, `GD_FACE`).
//
// A hedge needs one thing more, since what says "box" is its outline. Its body is
// not a box: it narrows upward, is rounded over at the top and at its ends, goes
// round a corner in one piece and is not quite even. And it carries shoots: cut-out
// pictures of the same leaves, standing out of it all over, so its edge against the
// sky is leaves. With its leaves down there is no solid body: that same shape is a
// shell of twigs one sees through, with more stems stood up inside it.
//
//   buildHedge, uprightBox, uprightMat   called by 02c-site.js and 02d-kinds.js,
//                                        which draw the plain ones where these
//                                        cannot (Stylised, or no picture)
//
// Nothing here says more than the design does: a hedge is of the kind, the height
// and the width it was drawn with, and what each kind looks like is a stated
// estimate, as its green has been since V3.75.

// ── what each is made of ────────────────────────────────────────────────────

// Boards run along x, 15 cm each: every height a raised bed can have is a whole
// number of them. The square is one board long, eight feet, and each ends in its last
// quarter, no two in line: a side longer than a board is nailed up that way.
// A wall's courses come out even at the height a wall is given (WALL_HEIGHT_M).
Object.assign(GROUND_OF, {
  boards: { make: 'boards', laid: true, size: 2.4, px: 1024, deep: 0.022, each: 0.15, joint: 0.0024, fill: '#1d1712',
            tones: ['#a68a6c', '#9b7f61', '#b09474', '#93785b', '#a88f74'] },
  stones: { make: 'courses', laid: true, size: 2.4, tall: 1.2, px: 1024, deep: 0.05, fill: '#4a453d', heap: [560, 240, 110], rows: [0.1, 0.19], long: [0.18, 0.52],
            tones: ['#9a958c', '#8b867d', '#aba596', '#7f7b74', '#a39b8b', '#918f8a'] },
});

// A hedge by its kind: how a shoot carries its leaves. `green` the leaf's own, before
// any light (HEDGE_LOOK's is the plain block's, lit another way); `len`, `half` its
// length and half its width (m); `node` between one leaf and the next; `turn` round
// the shoot from leaf to leaf, or `pairs`; `each` between shoots; `form` its edge;
// `fall` what its leaves go to before they come down, a shoot at a time.
const HEDGE_LEAF = {
  cotoneaster: { green: 0x516a40, len: 0.03, half: 0.0095, node: 0.009, turn: 2.4, each: 0.046, form: 'oval', leaves: 11, fall: [0x9c3f25, 0xb2602c, 0x7d322b, 0x6d6833, 0x53683c, 0xb98439] },
  caragana: { green: 0x7b9156, len: 0.068, half: 0.004, node: 0.012, turn: 2.4, each: 0.066, form: 'feather', leaves: 8, pairs_of: 5, fall: [0x9c9b4e, 0xb2a650, 0x7e9055, 0xbfae58] },
  lilac: { green: 0x64804f, len: 0.068, half: 0.025, node: 0.03, pairs: true, each: 0.084, form: 'heart', leaves: 5, fall: [0x6b7d48, 0x818548, 0x60794b, 0x8e874a] },
  cedar: { green: 0x4d6044, len: 0.085, half: 0.0014, node: 0.02, turn: 2.4, each: 0.054, form: 'fan', leaves: 3 },
  other: { green: 0x607a4d, len: 0.045, half: 0.0135, node: 0.014, turn: 2.4, each: 0.062, form: 'oval', leaves: 8, fall: [0xa5873e, 0xb27031, 0x7c7e42, 0x617a4c, 0x97592f] },
};
const _UP_DEEP = 0.065, _UP_SPRIG = 0.24;         // how far one sees into a hedge; a shoot's picture, a side
for (const k in HEDGE_LEAF) for (const fall of HEDGE_LEAF[k].fall ? ['', '_fall'] : ['']) {
  GROUND_OF['hedge_' + k + fall] = { make: 'leaves', leaf: k, fall, size: 0.9, px: 1024, deep: _UP_DEEP, through: 0.35 };
  GROUND_OF['sprig_' + k + fall] = { make: 'sprigs', leaf: k, fall, laid: true, alone: true, size: 2 * _UP_SPRIG, px: 512, deep: 0.05, through: 0.4 };
}
// Its stems with no leaves on, from the ground to where they were clipped.
// A stem is round: `through` is the light one sees on it from its shaded side.
GROUND_OF.hedge_bare = { make: 'stems', laid: true, alone: true, size: 1.6, px: 1024, deep: 0.05, through: 0.35 };
GROUND_OF.sprig_bare = { make: 'sprigs', laid: true, alone: true, size: 2 * _UP_SPRIG, px: 512, deep: 0.05, through: 0.35 };

// Half a leaf's width along it, base to tip, as a share of its widest.
const _UP_FORM = { oval: [0.12, 0.76, 1, 0.74, 0.04], heart: [0.46, 0.96, 1, 0.86, 0.6, 0.3, 0.02], leaflet: [0.35, 0.95, 0.9, 0.3],
  // (Fallen ones, V5.12: nearly round as an aspen's, lobed as an oak's, cut deep as a maple's.)
  round: [0.42, 0.92, 1, 0.9, 0.6, 0.06], lobed: [0.1, 0.36, 0.2, 0.66, 0.36, 0.98, 0.52, 1, 0.5, 0.6, 0.12], cut: [0.3, 0.9, 0.4, 1, 0.32, 0.68, 0.24, 0.3, 0.02] };

// ── the pieces ──────────────────────────────────────────────────────────────

const _upAdd = (p, d, k) => [p[0] + d[0] * k, p[1] + d[1] * k, p[2] + d[2] * k];
const _upUnit = (v) => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
const _upCross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

// A leaf from `q` along `d`, its upper face toward `m`: folded along its middle,
// drooping toward its tip.
function _upLeaf(P, q, d, m, len, half, form, col, light, droop) {
  const s = _upCross(m, d), w = _UP_FORM[form], n = w.length - 1; let was = -1;
  for (let k = 0; k <= n; k++) {
    const t = k / n, b = half * w[k], at = _upAdd(_upAdd(q, d, len * t), m, -droop * len * t * t), up = 0.35 * b, l = light * (0.94 + 0.12 * t);
    const e0 = _upAdd(_upAdd(at, s, b), m, up), e1 = _upAdd(_upAdd(at, s, -b), m, up);
    const put = (p, side, shade) => P.at(p[0], p[1], p[2], m[0] - s[0] * side + d[0] * droop * t, m[1] - s[1] * side + d[1] * droop * t, m[2] - s[2] * side + d[2] * droop * t, col, shade, t, side);
    const i = put(e0, 0.34, l); put(at, 0.34, l * 1.05); put(at, -0.34, l * 1.05); put(e1, -0.34, l * 0.97);
    if (was >= 0) for (const j of [0, 2]) { P.tri(was + j, was + j + 1, i + j); P.tri(was + j + 1, i + j + 1, i + j); }
    was = i;
  }
}
// A twig or a stem from `q` to `r`, round to the light.
function _upTwig(P, q, r, half, col, light) {
  const d = _upUnit([r[0] - q[0], r[1] - q[1], r[2] - q[2]]), s = _upUnit([d[1], -d[0], 0.0001]), n = _upUnit(_upCross(s, d)), z = n[2] < 0 ? -1 : 1;
  const put = (p, e, w) => P.at(p[0] + s[0] * e * w, p[1] + s[1] * e * w, p[2], s[0] * e * 0.8 + n[0] * z * 0.6, s[1] * e * 0.8 + n[1] * z * 0.6, n[2] * z * 0.6 + 0.05, col, light, 0, e);
  const i = put(q, -1, half); put(q, 1, half); put(r, -1, half * 0.6); put(r, 1, half * 0.6);
  P.tri(i, i + 1, i + 2); P.tri(i + 1, i + 3, i + 2);
}
// A flat spray of scales, as a cedar's: a stem, side branches by turns, theirs.
function _upFan(P, q, d, m, len, half, col, light, rng) {
  const s = _upCross(m, d), n = 9, dir = (a) => _upUnit([d[0] * Math.cos(a) + s[0] * Math.sin(a), d[1] * Math.cos(a) + s[1] * Math.sin(a), d[2] * Math.cos(a) + s[2] * Math.sin(a)]);
  _upTwig(P, q, _upAdd(q, d, len), half * 1.2, col, light * 0.9);
  for (let k = 1; k <= n; k++) {
    const t = k / (n + 1), side = k % 2 ? 1 : -1, b = _upAdd(q, d, len * t * 0.95), l = len * 0.5 * Math.sin(Math.min(1, t + 0.28) * Math.PI) * (0.8 + rng() * 0.35) + 0.006, a = side * (0.72 + rng() * 0.12), v = dir(a);
    _upTwig(P, b, _upAdd(_upAdd(b, v, l), m, -l * 0.18), half, col, light * (0.92 + rng() * 0.2));
    for (let j = 1; j <= 3; j++) { const c = _upAdd(b, v, l * j / 3.6), f = dir(a + (j % 2 ? 0.62 : -0.62)); _upTwig(P, c, _upAdd(c, f, l * (0.42 - 0.07 * j) + 0.003), half, col, light * (0.95 + rng() * 0.25)); }
  }
}

// A shoot: its tip, which way it points, and its leaves back along it. Young ones
// at the tip, small, paler and held close; old ones wide open.
function _upShoot(P, L, tip, axis, tones, bark, rng, light) {
  const b = _upUnit(_upCross(axis, Math.abs(axis[1]) > 0.8 ? [1, 0, 0] : [0, 1, 0])), c = _upCross(axis, b), start = rng() * 6.28, n = L.leaves, col = tones[Math.floor(rng() * tones.length)];
  _upTwig(P, tip, _upAdd(tip, axis, -L.node * n), 0.0011 + L.half * 0.03, bark, 0.8);
  for (let k = 0; k < n; k++) for (const side of L.pairs ? [0, Math.PI] : [0]) {
    const a = start + side + k * (L.pairs ? Math.PI / 2 : L.turn) + (rng() - 0.5) * 0.4, old = Math.min(1, (k + 0.6) / (n * 0.55)), open = 0.35 + 0.95 * old + (rng() - 0.5) * 0.35;
    const out = [b[0] * Math.cos(a) + c[0] * Math.sin(a), b[1] * Math.cos(a) + c[1] * Math.sin(a), b[2] * Math.cos(a) + c[2] * Math.sin(a)], co = Math.cos(open), si = Math.sin(open);
    const d = _upUnit([axis[0] * co + out[0] * si, axis[1] * co + out[1] * si, axis[2] * co + out[2] * si]), m = _upUnit([axis[0] * si - out[0] * co, axis[1] * si - out[1] * co, axis[2] * si - out[2] * co]);
    const q = _upAdd(tip, axis, -L.node * (k + 0.2)), big = (0.5 + 0.5 * old) * (0.82 + rng() * 0.32), own = light * (1.16 - 0.24 * old) * (0.9 + rng() * 0.2), droop = 0.1 + 0.22 * old;
    if (L.form === 'fan') _upFan(P, q, d, m, L.len * big, L.half, col, own, rng);
    else if (L.form === 'feather') {
      // A rib with leaflets down both its sides, and none at its end.
      const s = _upCross(m, d), len = L.len * big;
      _upTwig(P, q, _upAdd(q, d, len), 0.0006, col, own * 0.9);
      for (let j = 1; j <= L.pairs_of; j++) for (const e of [-1, 1]) {
        const v = _upUnit([d[0] * 0.55 + s[0] * e, d[1] * 0.55 + s[1] * e, d[2] * 0.55 + s[2] * e]);
        _upLeaf(P, _upAdd(q, d, len * (j + 0.3) / (L.pairs_of + 0.4)), v, m, L.half * 3.6 * (0.8 + rng() * 0.25), L.half, 'leaflet', col, own * (0.94 + rng() * 0.14), 0.12);
      }
    } else _upLeaf(P, _upAdd(q, d, L.len * 0.1), d, m, L.len * big, L.half * big, L.form, col, own, droop);
  }
}
// A bare shoot: a twig, and the short ones off it.
function _upBare(P, tip, axis, len, bark, rng) {
  const foot = _upAdd(tip, axis, -len), light = 0.75 + rng() * 0.5;
  _upTwig(P, foot, tip, 0.0017, bark, light);
  for (let k = 0; k < 4; k++) {
    const q = _upAdd(foot, axis, len * (0.2 + 0.19 * k + rng() * 0.08)), a = rng() * 6.28, v = _upUnit([axis[0] * 0.8 + Math.cos(a) * 0.6, axis[1] * 0.8 + Math.sin(a) * 0.6, axis[2] * 0.8]);
    _upTwig(P, q, _upAdd(q, v, len * (0.22 + rng() * 0.25)), 0.001, bark, light * (0.9 + rng() * 0.25));
  }
}

// Five shades of one green, some toward yellow and some toward blue; or what it turns to.
const _upTone = (hex) => [(hex >> 16 & 255) / 255, (hex >> 8 & 255) / 255, (hex & 255) / 255];
function _upTones(L, fall) {
  if (fall) return L.fall.map(_upTone);
  const [r, g, b] = _upTone(L.green);
  return [[1.02, 1, 1], [1.2, 1.1, 0.92], [0.86, 0.92, 1.02], [1.1, 1.14, 1.0], [0.94, 0.98, 0.9]].map(([x, y, z]) => [Math.min(1, r * x * 1.12), Math.min(1, g * y * 1.12), Math.min(1, b * z * 1.12)]);
}
const _UP_BARK = [0.4, 0.37, 0.32];

Object.assign(GROUND_MAKE, {
  boards: (P, of, rng) => {
    const S = of.size, n = Math.round(S / of.each), w = S / n, j = of.joint, tones = of.tones.map(_gdRgb), knot = _gdRgb('#5f4630');
    P.grain = [0, 0, 1]; _gdFloor(P, 4, () => 0, _gdRgb(of.fill), () => 1);
    for (let b = 0; b < n; b++) {
      const y = b * w, e = 0.001, x = 0 * rng(), tone = tones[Math.floor(rng() * tones.length)], light = 0.9 + rng() * 0.22;
      P.grain = [0, 0, 2.4];
      _gdSlab(P, [[x + e, y + j], [x + S - e, y + j], [x + S - e, y + w - j], [x + e, y + w - j]], of.deep * (0.8 + rng() * 0.12), 0.0045, 0, (rng() - 0.5) * 0.03, tone, light, 0);
      P.grain = [0, 0, 1];
      for (let k = rng() < 0.55 ? 1 : 0; k > 0; k--) _gdLump(P, S * (0.08 + rng() * 0.84), y + w * (0.25 + rng() * 0.5), of.deep * 0.86, 0.006 + rng() * 0.007, 0.12, knot, 0.9, rng, 9);
    }
  },
  // Stones laid in courses, each course its own height and no two joints in line.
  courses: (P, of, rng) => {
    const S = of.size, tones = of.tones.map(_gdRgb), rows = []; let y = 0;
    P.grain = [0, 0, 3]; _gdFloor(P, 8, () => 0, _gdRgb(of.fill), () => 1);
    for (let part = Math.round(S / of.tall); part > 0; part--) {
      const some = []; let sum = 0; while (sum < of.tall - of.rows[0] * 0.7) { const h = _gdBetween(rng, of.rows); some.push(h); sum += h; }
      rows.push(...some.map((h) => h * of.tall / sum));
    }
    P.grain = [0, 0, 5];
    for (const h of rows) {
      const x0 = rng() * S, long = []; let x = 0;
      while (x < S - of.long[0] * 0.6) { const l = _gdBetween(rng, of.long); long.push(l); x += l; }
      const k = S / x; let at = x0;
      for (const l0 of long) {
        const l = l0 * k, g = 0.004 + rng() * 0.004, ring = [], r = 0.012 + rng() * 0.012, sink = rng() * 0.02;
        const corner = [[at + g, y + g], [at + l - g, y + g], [at + l - g, y + h - g], [at + g, y + h - g]];
        corner.forEach(([cx, cy], v) => {
          const [nx, ny] = corner[(v + 1) % 4], len = Math.hypot(nx - cx, ny - cy), ux = (nx - cx) / len, uy = (ny - cy) / len;
          for (const t of [r / len * 0.35, r / len * 1.4, 0.35, 0.66, 1 - r / len * 1.4, 1 - r / len * 0.35]) { const d = t < 0.05 || t > 0.95 ? r * 0.3 : (rng() - 0.3) * 0.005; ring.push([cx + ux * len * t - uy * d, cy + uy * len * t + ux * d]); }
        });
        _gdSlab(P, ring.map(([px, py]) => [px, py]), of.deep * 0.95 - sink, 0.011 + rng() * 0.006, (rng() - 0.5) * 0.12, (rng() - 0.5) * 0.12, tones[Math.floor(rng() * tones.length)], 0.88 + rng() * 0.26, rng() * 0.3);
        at += l; if (at > S) at -= S;
      }
      y += h;
    }
  },
  // A hedge looked into: shoots standing toward the eye, leaning up and every way.
  leaves: (P, of, rng) => {
    const S = of.size, L = HEDGE_LEAF[of.leaf], deep = of.deep, tones = _upTones(L, of.fall), side = Math.round(S / L.each);
    P.grain = [0, 0, 0.5]; _gdFloor(P, 6, () => 0, tones[2].map((v) => v * 0.4), () => 1);
    P.grain = [0, 0, 0.55];
    for (let layer = 0; layer < 2; layer++) for (let i = 0; i < side * side; i++) {
      const [x, y] = _gdPlace(i, side, S, rng), a = rng() * 6.28, lean = 0.15 + rng() * 0.75, z = deep * (layer ? 0.62 + 0.38 * Math.sqrt(rng()) : 0.25 + 0.4 * rng()), n0 = P.n, t0 = P.t;
      const axis = _upUnit([Math.cos(a) * lean, Math.sin(a) * lean + 0.35, 1]);
      _upShoot(P, L, [x, y, z], axis, tones, _UP_BARK, rng, layer ? 1 : 0.8);
      P.wrap(n0, t0, x, y, L.len + L.node * L.leaves);
    }
  },
  // Stems up from the ground, forking as they go, thickest with twigs where shears
  // have been at them.
  stems: (P, of, rng) => {
    const S = of.size, n = 30;
    P.strip = true; P.grain = [0, 0, 0.5]; let cut = S;
    const grow = (q, dir, len, r, left, light) => {
      let at = q, d = dir; const parts = 3;
      for (let k = 0; k < parts; k++) {
        d = _upUnit([d[0] + (rng() - 0.5) * 0.22, d[1] + 0.05, d[2]]);
        const to = _upAdd(at, d, len / parts); if (to[1] > cut) return;
        to[2] = Math.min(0.048, Math.max(0.003, to[2])); _upTwig(P, at, to, r * (1 - 0.1 * k), _UP_BARK, light); at = to;
        if (left < 4 && rng() < 0.75) { const e = rng() < 0.5 ? -1 : 1, v = _upUnit([d[0] + e * (0.5 + rng() * 0.6), d[1] * (0.5 + rng() * 0.5), 0]); _upTwig(P, at, _upAdd(at, v, 0.03 + rng() * 0.07), Math.max(0.0011, r * 0.5), _UP_BARK, light * 1.05); }
      }
      if (!left) return;
      const kids = rng() < 0.35 ? 3 : 2;
      for (let k = 0; k < kids; k++) {
        const e = kids === 3 ? k - 1 : k * 2 - 1, a = e * (0.2 + rng() * 0.42), c = Math.cos(a), s = Math.sin(a);
        grow(at, _upUnit([d[0] * c + d[1] * s, d[1] * c - d[0] * s, (rng() - 0.5) * 0.2]), len * (0.68 + rng() * 0.24), Math.max(0.0012, r * 0.66), left - 1, light * (0.92 + rng() * 0.2));
      }
    };
    for (let i = 0; i < n; i++) {
      const x = (i + rng()) / n * S, n0 = P.n, t0 = P.t; cut = S * (0.9 + 0.09 * rng());
      grow([x, -0.01, 0.004 + rng() * 0.036], _upUnit([(rng() - 0.5) * 0.4, 1, 0]), S * (0.2 + rng() * 0.1), 0.0035 + rng() * 0.0025, 5, 0.7 + rng() * 0.45);
      P.wrap(n0, t0, x, 0, S * 0.45);
    }
  },
  // The same shoots lying down, four of them, for what stands out of a hedge.
  sprigs: (P, of, rng) => {
    const L = HEDGE_LEAF[of.leaf], c = of.size / 2, tones = L ? _upTones(L, of.fall) : null;
    P.grain = [0, 0, 0.55];
    for (let i = 0; i < 4; i++) {
      const x = (i % 2 + 0.5) * c, y = (i >> 1) * c, n = L ? (L.form === 'heart' ? 6 : 9) : 8;
      for (let k = 0; k < n; k++) {
        // One up the middle to the top, the others off it by turns, lower and lower.
        const lean = k ? (k % 2 ? 1 : -1) * (0.3 + rng() * 0.75) : (rng() - 0.5) * 0.2, high = c * (0.86 - 0.62 * k / n - 0.06 * rng()), axis = _upUnit([Math.sin(lean), Math.cos(lean), 0.15 + rng() * 0.4]);
        const tip = [x + Math.sin(lean) * c * (0.14 + 0.2 * rng()), y + high, 0.024 + rng() * 0.014], fork = [x + (rng() - 0.5) * 0.006, y + Math.max(0, high * 0.45 - 0.01), 0.012];
        _upTwig(P, [x, y, 0.01], fork, 0.0014, _UP_BARK, 0.75);
        if (L) { _upTwig(P, fork, _upAdd(tip, axis, -L.node * Math.min(L.leaves, 6)), 0.0011, _UP_BARK, 0.7); _upShoot(P, L, tip, axis, tones, _UP_BARK, rng, 0.9 + 0.12 * high / c); }
        else { _upTwig(P, fork, tip, 0.0012, _UP_BARK, 0.9); _upBare(P, tip, axis, c * (0.26 + rng() * 0.24), _UP_BARK, rng); }
      }
    }
  },
});

// ── the material ────────────────────────────────────────────────────────────

// How each takes the light, as GROUND_LOOK's rows. Wood is worn grey by the sun a
// step at a time; `flat` is a cut-out, which has no depth to follow.
// The bark of each with its leaves down, over the stems as built, and a cedar bronzed.
const HEDGE_BARE = { cotoneaster: [0.92, 0.84, 0.85], caragana: [1.2, 1.2, 0.95], lilac: [1.25, 1.22, 1.18], other: [1, 1, 1], cedar: [1.0, 0.72, 0.8] };
const UPRIGHT_LOOK = {
  boards: { vary: [0.05, 0.14, 0.12], shine: 0.02, glow: 0, face: true },
  stones: { vary: [0.05, 0.1, 0.06], shine: 0.02, glow: 0, face: true },
  leaves: { vary: [0.07, 0.16, 0.12], shine: 0.012, glow: 0.1, face: true },
  sprigs: { vary: [0.07, 0.16, 0.12], shine: 0.012, glow: 0.12, face: true, flat: true },
};
// New leaves' green over its own: a stated estimate, like its green.
const HEDGE_YOUNG = { cotoneaster: [1.25, 1.25, 0.9], caragana: [1.1, 1.16, 0.95], lilac: [1.15, 1.2, 0.9], cedar: [1.05, 1.05, 0.95], other: [1.2, 1.22, 0.9] };

// The material for faces of `square`, or null where it cannot be photographed.
function uprightMat(square, look, tint, snow) {
  if (typeof QUALITY === 'undefined' || QUALITY === 0 || typeof groundSquare !== 'function') return null;
  const key = 'upright|' + square + '|' + look + '|' + (tint || []).join() + (snow ? '|w' : '') + QUALITY;
  if (SITE_MATS[key]) return SITE_MATS[key];
  const made = groundSquare(square);
  if (!made) return null;
  // Only what faces from the sun casts: what faces it is not in its own shade.
  // (Shoots are cut out; grass, `fine`, is there by the share of a pixel it covers, as the plants' own cards are: 15ia-handcards.js.)
  const how = UPRIGHT_LOOK[look], opts = Object.assign({ shadowSide: THREE.BackSide }, how.far ? { vertexColors: true } : {}, how.flat ? Object.assign({ side: THREE.DoubleSide }, how.fine ? { alphaToCoverage: _hdCardSoft() } : { alphaTest: 0.42 }) : {});
  const mat = groundLit(new THREE.MeshStandardMaterial(Object.assign({ roughness: 1 }, opts)), made, how, 0, false);
  mat.userData.ground.uGdSnow = { value: snow ? 1 : 0 };
  mat.userData.look = square;
  if (tint) mat.color.setRGB(...tint);
  return SITE_MATS[key] = mat;
}

// ── boards and stones: a box whose faces know their place ───────────────────

// `_boxBetween`'s box with `aFace`, where each corner lies on the square (metres
// along the boards and across them, metres over the ground, and whether it stands
// inside something), and `aTan`, which way the boards run. `stand` for boards on end, as a fence's. `from` starts it
// elsewhere on the square, so no two sides are the same boards.
function uprightBox(ax, ay, bx, by, terrain, up, h, w, stand, from, on) {
  const at = on || groundHeightAt, geo = _boxBetween(ax, ay, bx, by, terrain, up, h, w, 0, at), ga = at(ax, ay, terrain), gb = at(bx, by, terrain);
  const run = Math.hypot(bx - ax, by - ay) || 1e-6, L = Math.hypot(run, gb - ga), k = run / L;
  const ex = [(bx - ax) / run * k, (gb - ga) / L, -(by - ay) / run * k], ez = [(by - ay) / run, 0, (bx - ax) / run], ey = _upCross(ez, ex);
  const neg = (v) => [-v[0], -v[1], -v[2]];
  // BoxGeometry's six faces, four corners each: how wide, how tall, which way its own u runs, and up it.
  const faces = [[w, h, neg(ez), ey], [w, h, ez, ey], [L, w, ex, neg(ez)], [L, w, ex, ez], [L, h, ex, ey], [L, h, neg(ex), ey]];
  const uv = geo.attributes.uv, n = uv.count, face = new Float32Array(n * 4), tan = new Float32Array(n * 3), f0 = from || 0;
  for (let i = 0; i < n; i++) {
    const side = i >> 2, [wide, tall, u, v] = faces[side], a = uv.getX(i) * wide, b = uv.getY(i) * tall, on = stand && side !== 2 && side !== 3;
    const t = on ? v : u, foot = side < 2 || side > 3 ? up + b : side === 2 ? up + h : up;
    face.set(on ? [b, Math.round(f0 / 0.15) * 0.15 + Math.min(0, wide - 0.15) / 2 - a, foot, 0] : [a, b + Math.round(f0) * 0.15 + (side === 5 ? 0.6 : 0), foot, 0], i * 4);
    tan.set(t, i * 3);
  }
  geo.setAttribute('aFace', new THREE.BufferAttribute(face, 4)); geo.setAttribute('aTan', new THREE.BufferAttribute(tan, 3));
  return geo;
}

// Boards or stones along a line, a side at a time: at each corner one side runs over
// the end of the next, as boards are nailed.
function uprightRun(pts, terrain, h, w) {
  const out = [], n = pts.length - 1, shut = n > 2 && Math.hypot(pts[0][0] - pts[n][0], pts[0][1] - pts[n][1]) < 0.01;
  for (let i = 0; i < n; i++) {
    const [ax, ay] = pts[i], [bx, by] = pts[i + 1], l = Math.hypot(bx - ax, by - ay) || 1e-6, ux = (bx - ax) / l * w / 2, uy = (by - ay) / l * w / 2, first = i || shut ? 1 : 0, last = i + 1 < n || shut ? 1 : 0;
    if (l > w) out.push(uprightBox(ax + ux * first, ay + uy * first, bx + ux * last, by + uy * last, terrain, 0, h, w, false, i * 3 + 1));
  }
  return out;
}

// A stone wall is one wall where it turns (V5.12): its faces meet in a line at each corner and
// its courses go on round it, where two boxes left a notch.
function uprightWall(pts, terrain, h, w) {
  const n = pts.length, shut = n > 3 && Math.hypot(pts[0][0] - pts[n - 1][0], pts[0][1] - pts[n - 1][1]) < 0.01, P = (shut ? pts.slice(0, -1) : pts).filter((p, i, all) => !i || Math.hypot(p[0] - all[i - 1][0], p[1] - all[i - 1][1]) > 1e-4), m = P.length, runs = shut ? m : m - 1;
  const way = Array.from({ length: runs }, (_, i) => { const a = P[i], b = P[(i + 1) % m], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1e-6; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; }), g = P.map((p) => groundHeightAt(p[0], p[1], terrain));
  // Where the face on side `s` (1 the left of the way it runs) stands at corner i: the two sides' normals, mitred.
  const at = (i, s) => { const u = way[shut ? (i + m - 1) % m : Math.max(0, i - 1)], v = way[shut ? i : Math.min(runs - 1, i)], nx = -(u[1] + v[1]), ny = u[0] + v[0], k = w * s / Math.max(0.5, nx * nx + ny * ny); return [P[i][0] + nx * k, P[i][1] + ny * k]; };
  const pos = [], nor = [], face = [], tan = [], ix = [];
  // Four corners from the foot round to the top, the way x runs on the square, and where each lies on it.
  const quad = (c, nv, t, f) => { const o = pos.length / 3; c.forEach((q, k) => { pos.push(q[0], q[2], -q[1]); nor.push(...nv); face.push(f[k][0], f[k][1], f[k][2], 0); tan.push(...t); }); ix.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  for (const s of [1, -1]) {
    let along = s * 0.6;
    for (let i = 0; i < runs; i++) {
      const j = (i + 1) % m, a = at(i, s), b = at(j, s), l = Math.hypot(b[0] - a[0], b[1] - a[1]), [dx, dy] = way[i], [p, q, gp, gq] = s > 0 ? [b, a, g[j], g[i]] : [a, b, g[i], g[j]], x0 = s > 0 ? -(along + l) : along, L = Math.hypot(l, gq - gp) || 1e-6;
      quad([[...p, gp - 0.02], [...q, gq - 0.02], [...q, gq + h], [...p, gp + h]], [-dy * s, 0, -dx * s], [(q[0] - p[0]) / L, (gq - gp) / L, -(q[1] - p[1]) / L], [[x0, 0, 0], [x0 + l, 0, 0], [x0 + l, h, h], [x0, h, h]]);
      along += l;
    }
  }
  for (let i = 0; i < runs; i++) { const j = (i + 1) % m, a = at(i, -1), b = at(j, -1), c = at(j, 1), d = at(i, 1), [dx, dy] = way[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]); quad([[...a, g[i] + h], [...b, g[j] + h], [...c, g[j] + h], [...d, g[i] + h]], [0, 1, 0], [dx, 0, -dy], [[i, 0.3, h], [i + l, 0.3, h], [i + l, 0.3 + w, h], [i, 0.3 + w, h]]); }
  if (!shut) for (const [i, s] of [[0, 1], [m - 1, -1]]) {
    const [dx, dy] = way[i ? runs - 1 : 0], a = at(i, s), b = at(i, -s);
    quad([[...a, g[i] - 0.02], [...b, g[i] - 0.02], [...b, g[i] + h], [...a, g[i] + h]], [-dx * s, 0, dy * s], [(b[0] - a[0]) / w, 0, -(b[1] - a[1]) / w], [[0.37, 0, 0], [0.37 + w, 0, 0], [0.37 + w, h, h], [0.37, h, h]]);
  }
  const geo = new THREE.BufferGeometry(), put = (name, all, size) => geo.setAttribute(name, new THREE.Float32BufferAttribute(all, size));
  put('position', pos, 3); put('normal', nor, 3); put('uv', new Float32Array(pos.length / 3 * 2), 2); put('aFace', face, 4); put('aTan', tan, 3); geo.setIndex(ix);
  return geo;
}

// What the app's own wood colours are to the boards as they were built: a raised
// bed's frame, a board fence and its posts, a rail fence gone grey.
const UP_WOOD = { frame: [0.9, 0.81, 0.7], panel: [0.82, 0.8, 0.75], post: [0.7, 0.67, 0.61], rail: [1.25, 1.5, 1.7], deck: [0.92, 0.87, 0.81] };

// ── a chain link fence ──────────────────────────────────────────────────────

// A round pole from `a` to `b`, in the viewer's own metres.
function uprightPole(a, b, r) {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), l = d.length(), g = new THREE.CylinderGeometry(r, r, l, 10, 1);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()));
  g.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2);
  return g;
}
// Wire woven in diamonds 7 cm across. Its picture is mostly nothing: near, the wires;
// from across a yard a thin grey veil, which is what the mean of it comes to.
const _WIRE_M = 0.07;
let _WIRE = null;
function wireMat(colour) {
  if (!_WIRE) {
    const N = 128, d = new Uint8Array(N * N * 4), thick = 0.0016 / _WIRE_M * Math.SQRT2;
    for (let y = 0, i = 0; y < N; y++) for (let x = 0; x < N; x++, i += 4) {
      const u = (x + 0.5) / N, v = (y + 0.5) / N, p = Math.abs(((u + v) % 1) - 0.5), q = Math.abs(((u - v + 1) % 1) - 0.5), near = Math.min(p, q), a = Math.max(0, Math.min(1, (thick - near) * N / 1.4 + 0.5));
      d[i] = d[i + 1] = d[i + 2] = 175 + 80 * Math.max(0, 1 - near / thick); d[i + 3] = 255 * a;
    }
    _WIRE = _gdTexture(d, N, N, true, true, 4);
  }
  return new THREE.MeshStandardMaterial({ color: colour, map: _WIRE, roughness: 0.55, metalness: 0.4, transparent: true, depthWrite: false, side: THREE.DoubleSide });
}
// A panel's picture laid in metres, on its two broad faces and on none of its edges.
function uprightWire(geo, long, tall) {
  const uv = geo.attributes.uv;
  for (let i = 0; i < uv.count; i++) { const side = i >> 2; if (side === 4) uv.setXY(i, uv.getX(i) * long / _WIRE_M, uv.getY(i) * tall / _WIRE_M); else uv.setXY(i, 0.5 / 64, 0.25); }
  return geo;
}

// ── a hedge ─────────────────────────────────────────────────────────────────

// Half its width at each height, both shares: clipped, and left to grow.
const _HEDGE_CUT = [[0.86, 0], [0.95, 0.06], [1, 0.14], [0.98, 0.28], [0.95, 0.5], [0.91, 0.72], [0.87, 0.85], [0.8, 0.93], [0.68, 0.975], [0.45, 0.995], [0, 1]];
const _HEDGE_WILD = [[0.74, 0], [0.9, 0.16], [0.99, 0.36], [1, 0.54], [0.94, 0.7], [0.82, 0.82], [0.63, 0.92], [0.36, 0.98], [0, 1]];
const _HEDGE_GROWS = { caragana: 1, lilac: 1 };

// Where its body is cut across: every 40 cm and at every corner, and closer at its two
// ends, which are rounded over a length of `end`.
const _hedgeEnd = (w) => Math.max(0.3, w * 0.28);
function _hedgeStops(pts, end) {
  const at = _stops(pts, 0.4), near = [0.1, 0.3, 0.57, 0.9].map((v) => v * end);
  for (const back of [false, true]) {
    if (back) at.reverse();
    const [a, b] = at, l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    at.splice(1, 0, ...near.filter((d) => d < l * 0.9).map((d) => [a[0] + (b[0] - a[0]) * d / l, a[1] + (b[1] - a[1]) * d / l]));
  }
  return at.reverse();
}
// A hedge along `pts`: its body, and where shoots stand out of it. The body lies
// `inset` within the size it was drawn at, which its shoots reach.
function hedgeShape(pts, h, w, key, terrain, inset) {
  // The left side up to the ridge, then the ridge again and the right side down: on
  // both the leaves' picture stands the right way up.
  const wild = _HEDGE_GROWS[key], half = (wild ? _HEDGE_WILD : _HEDGE_CUT), H = half.length, ring = half.concat(half.slice().reverse().map(([a, b]) => [-a, b])), N = ring.length;
  const end = _hedgeEnd(w), at = _hedgeStops(pts, end), n = at.length, wide = Math.max(0.12, w / 2 - inset), tall = Math.max(0.15, h - (inset > 0.1 ? inset : 0.015)), rough = wild ? 0.22 : 0.1;
  const lump = groundWave(907, 9);
  const slow = groundWave(911, 4);
  const ways = at.slice(1).map((p, i) => { const l = Math.hypot(p[0] - at[i][0], p[1] - at[i][1]) || 1; return [(p[0] - at[i][0]) / l, (p[1] - at[i][1]) / l, l]; });
  const pos = [], face = [], idx = [], P = (r, j) => { const k = (r * N + j) * 3; return [pos[k], pos[k + 1], pos[k + 2]]; };
  const sofar = [0]; for (const v of ways) sofar.push(sofar[sofar.length - 1] + v[2]);
  const total = sofar[n - 1], rounded = (s) => { const e = Math.min(1, Math.max(0, Math.min(s, total - s)) / end); return 0.78 + 0.22 * Math.sqrt(1 - (1 - e) * (1 - e)); };
  // How high it stands at each stop: nowhere over the height it was drawn with, and that somewhere.
  const crest = at.map((_, i) => (rounded(sofar[i]) * 0.5 + 0.5) * (1 + rough * 0.45 * (slow(sofar[i] / 7, 0.3) - 1))), top = Math.max(...crest) * half[H - 1][1];
  // Its rings, [stop, the way it faces along]: two at a corner, one for each side, since
  // clippers leave an edge there, and light bent round it would bend the leaves with it.
  const rings = []; at.forEach((_, i) => { const a = Math.max(0, i - 1), b = Math.min(ways.length - 1, i); if (a !== b && ways[a][0] * ways[b][0] + ways[a][1] * ways[b][1] < 0.96) rings.push([i, a]); rings.push([i, b]); });
  // Each line of corners measures its own way along: the outside of a bend is longer.
  const gone = new Array(N).fill(0), R = rings.length;
  for (let r0 = 0; r0 < R; r0++) {
    const i = rings[r0][0], along = sofar[i], a = ways[Math.max(0, i - 1)], b = ways[Math.min(ways.length - 1, i)]; let nx = -a[1] - b[1], ny = a[0] + b[0]; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
    const miter = Math.min(1.5, 1 / Math.max(0.4, nx * -b[1] + ny * b[0]));
    // Rounded at its two ends, as clippers leave it. How far up its side each corner lies
    // is by the plain shape, so the picture is not pulled about by the lumps.
    const round = rounded(along);
    for (let j = 0; j < N; j++) {
      const [q, t] = ring[j], left = j < H, bump = 1 + rough * (lump(along / 5, Math.min(j, N - 1) / N) + slow(along / 9, j / N) - 1), x = at[i][0] + nx * q * wide * round * miter * bump, y = at[i][1] + ny * q * wide * round * miter * bump;
      const z = t ? t * tall * crest[i] / top : -0.1; let r = t ? 0 : -0.1;      // its foot is in the ground, and so is its picture's
      for (let k = left ? 1 : N - 2, was = left ? ring[0] : ring[N - 1]; left ? k <= j : k >= j; k += left ? 1 : -1) { r += Math.hypot((ring[k][0] - was[0]) * wide, (ring[k][1] - was[1]) * tall); was = ring[k]; }
      if (r0) { const k = pos.length - N * 3, dx = x - pos[k], dy = y + pos[k + 2]; gone[j] += Math.hypot(dx, dy) * (dx * a[0] + dy * a[1] < 0 ? -1 : 1); }
      pos.push(x, groundHeightAt(at[i][0], at[i][1], terrain) + z, -y); face.push(left ? -gone[j] : gone[j], r, z, 0);
    }
  }
  for (let r = 0; r + 1 < R; r++) if (rings[r][0] !== rings[r + 1][0]) for (let j = 0; j + 1 < N; j++) if (j !== H - 1) { const a = r * N + j, b = a + N; idx.push(a, a + 1, b, a + 1, b + 1, b); }
  const geo = new THREE.BufferGeometry();
  // Its two ends: the last ring drawn in to a middle, a little farther out.
  for (const [i, out] of [[0, -1], [n - 1, 1]]) {
    const v = ways[out < 0 ? 0 : ways.length - 1], m = pos.length / 3, g = groundHeightAt(at[i][0], at[i][1], terrain), first = m, r = out < 0 ? 0 : R - 1;
    for (let j = 0; j < N; j++) { const [x, y, z] = P(r, j), k = r * N + j; pos.push(x, y, z); face.push(((x - at[i][0]) * -v[1] + (-z - at[i][1]) * v[0]) * out, y - g, face[k * 4 + 2], 0); }
    const c = pos.length / 3; pos.push(at[i][0] + v[0] * out * 0.05, g + tall * 0.46, -(at[i][1] + v[1] * out * 0.05)); face.push(0, tall * 0.46, tall * 0.46, 0);
    for (let j = 0; j < N; j++) { const a = first + j, b = first + (j + 1) % N; idx.push(...(out < 0 ? [c, b, a] : [c, a, b])); }
  }
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2));
  geo.setAttribute('aFace', new THREE.Float32BufferAttribute(face, 4)); geo.setIndex(idx); geo.computeVertexNormals();
  const tan = new Float32Array(pos.length), M = R * N, nor = geo.attributes.normal;
  // The ridge is one line, though each side has its own of it.
  for (let r = 0; r < R; r++) { const a = (r * N + H - 1) * 3, b = a + 3, m = _upUnit([0, 1, 2].map((q) => nor.array[a + q] + nor.array[b + q])); nor.array.set(m, a); nor.array.set(m, b); }
  // Which way its leaves' picture runs: along the hedge, and across it at its ends.
  for (let k = 0; k < pos.length / 3; k++) {
    if (k < M) { const v = ways[rings[Math.floor(k / N)][1]], o = k % N < H ? -1 : 1; tan.set([v[0] * o, 0, -v[1] * o], k * 3); }
    else { const v = k < M + N + 1 ? ways[0] : ways[ways.length - 1], o = k < M + N + 1 ? -1 : 1; tan.set([-v[1] * o, 0, -v[0] * o], k * 3); }
  }
  geo.setAttribute('aTan', new THREE.BufferAttribute(tan, 3));
  return { geo, pos, idx, nor, face, tan, tall, side: M, ridge: face[(H - 1) * 4 + 1] };
}

// A bare hedge: [its shape as a shell of twigs, their picture drawn from the ground to
// its ridge; and what is inside it, the same picture stood up three times along it and
// across it every half metre]. As tall as the hedge, it is as much wider: a tall one's stems are
// the thicker. Those inside (`aFace`'s fourth is 1) are lit as a thicket is and not by
// which way each card faces, or one along the sun's way is a dark slot. Seen edge on a
// picture is nothing (`GD_FLAT`).
function hedgeStems(shape, pts, w, terrain, size, seed) {
  const { pos, idx, nor, face, tan, tall: high, ridge } = shape, at = _hedgeStops(pts, _hedgeEnd(w)), n = at.length, rng = mulberry32(seed), lump = groundWave(907, 9), k = size * 0.95 / ridge;
  const ways = at.slice(1).map((p, i) => { const l = Math.hypot(p[0] - at[i][0], p[1] - at[i][1]) || 1; return [(p[0] - at[i][0]) / l, (p[1] - at[i][1]) / l, l]; });
  const make = (P, N, T, F, ix) => {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(F.filter((_, i) => i % 4 < 2).map((v) => v / size), 2));
    geo.setAttribute('aFace', new THREE.Float32BufferAttribute(F, 4)); geo.setAttribute('aTan', new THREE.Float32BufferAttribute(T, 3)); geo.setIndex(ix);
    return geo;
  };
  const shell = make(pos, nor.array, tan, face.map((v, i) => i % 4 < 2 ? v * k : v), idx), P = [], N = [], T = [], F = [], ix = [], total = ways.reduce((s, v) => s + v[2], 0);
  const put = (x, y, up, tall, u, tx, ty) => { P.push(x, groundHeightAt(x, y, terrain) + up, -y); N.push(ty, 0, tx); T.push(tx, 0, -ty); F.push(u * size * 0.97 / tall, up > 0 ? size * 0.97 : 0, up, 1); return P.length / 3 - 1; };
  const wall = (was, k2) => ix.push(was, k2, was + 1, was + 1, k2, k2 + 1);
  for (const q of [-0.4, 0, 0.4]) {
    const from = rng() * size, off = q * w / 2, end = 0.12 + Math.abs(q) * 0.3, tall = high * (q ? 0.82 : 0.9); let along = 0, was = -1;
    for (let i = 0; i < n; i++) {
      const a = ways[Math.max(0, i - 1)], b = ways[Math.min(ways.length - 1, i)]; let nx = -a[1] - b[1], ny = a[0] + b[0]; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
      const out = (off + (lump(along / 3, q * 0.5 + 0.5) - 0.5) * 0.1 * w) * Math.min(1.5, 1 / Math.max(0.4, nx * -b[1] + ny * b[0]));
      if (along >= end && along <= total - end) { const c = put(at[i][0] + nx * out, at[i][1] + ny * out, -0.02, tall, from + along, b[0], b[1]); put(at[i][0] + nx * out, at[i][1] + ny * out, tall, tall, from + along, b[0], b[1]); if (was >= 0) wall(was, c); was = c; }
      if (i < ways.length) along += ways[i][2];
    }
  }
  let next = 0.34, along = 0;
  for (let i = 0; i < ways.length; i++) {
    const [ux, uy, l] = ways[i];
    for (; next < along + l && next < total - 0.3; next += 0.42 + rng() * 0.16) {
      const s = next - along, cx = at[i][0] + ux * s, cy = at[i][1] + uy * s, from = rng() * size, turn = (rng() - 0.5) * 1.9, tx = -uy * Math.cos(turn) + ux * Math.sin(turn), ty = ux * Math.cos(turn) + uy * Math.sin(turn); let was = -1;
      for (const q of [-0.27, 0, 0.27]) { const o = q * w, c = put(cx + tx * o, cy + ty * o, -0.02, high * 0.8, from + o, tx, ty); put(cx + tx * o, cy + ty * o, high * (q ? 0.74 : 0.87), high * 0.8, from + o, tx, ty); if (was >= 0) wall(was, c); was = c; }
    }
    along += l;
  }
  return [shell, make(P, N, T, F, ix)];
}

// Shoots over a hedge's body, `per` to a square metre where its outline is, along its
// top and at its ends, and `FACE_SHARE` of that on its sides, where the body's own leaves
// are looked into. Each is a card with one of the square's four, `into` of its length in
// the hedge, leaning out of it and up. None lower than `above`, a share of the way up to
// its ridge.
const FACE_SHARE = 0.5, _UP_AMONG = 0.6;        // and how far each is lit as the hedge is, whichever way its own card is turned (V5.12): edge on to the sun one was black
function hedgeShoots(shape, size, per, seed, into, above) {
  const { pos, idx, nor, face: face0, side } = shape, rng = mulberry32(seed), out = [], nrm = [], face = [], tan = [], ix = [], c = size / 2;
  const V = (k) => [pos[k * 3], pos[k * 3 + 1], pos[k * 3 + 2]]; let owed = 0;
  for (let t = 0; t < idx.length; t += 3) {
    const a = V(idx[t]), b = V(idx[t + 1]), d = V(idx[t + 2]), e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], x = _upCross(e, f), area = Math.hypot(x[0], x[1], x[2]) / 2;
    owed += area * per * (idx[t] < side && face0[idx[t] * 4 + 1] < shape.ridge * 0.8 ? FACE_SHARE : 1);
    for (; owed > rng(); owed--) {
      let u = rng(), v = rng(); if (u + v > 1) { u = 1 - u; v = 1 - v; }
      if (above && face0[idx[t] * 4 + 1] < shape.ridge * (above + 0.2 * rng())) continue;
      const n = _upUnit([0, 1, 2].map((q) => nor.array[idx[t] * 3 + q])), at = [0, 1, 2].map((q) => a[q] + e[q] * u + f[q] * v), k = 0.72 + rng() * 0.5;
      // Up and out, and a little to one side; the card's face is as near the hedge's as that allows.
      const go = _upUnit([n[0] * 0.75 + (rng() - 0.5) * 0.9, n[1] * 0.75 + 0.62 + (rng() - 0.5) * 0.5, n[2] * 0.75 + (rng() - 0.5) * 0.9]);
      let s = _upCross(go, n); if (Math.hypot(s[0], s[1], s[2]) < 0.2) { const w = rng() * 6.28; s = _upCross(go, [Math.cos(w), 0, Math.sin(w)]); }
      s = _upUnit(s); const spin = (rng() - 0.5) * 1.6, m = _upCross(s, go); let T = _upUnit([0, 1, 2].map((q) => s[q] * Math.cos(spin) + m[q] * Math.sin(spin))), N = _upCross(T, go);
      if (N[0] * n[0] + N[1] * n[1] + N[2] * n[2] < 0) { T = T.map((q) => -q); N = N.map((q) => -q); }
      const cell = Math.floor(rng() * 4), foot = _upAdd(at, go, -c * k * into), i0 = out.length / 3, lit = _upUnit([N[0] * 0.7 + n[0], N[1] * 0.7 + n[1] + 0.1, N[2] * 0.7 + n[2]]);
      for (const [p, q] of [[-0.5, 0], [0.5, 0], [0.5, 1], [-0.5, 1]]) {
        const w = _upAdd(_upAdd(foot, T, p * c * k), go, q * c * k);
        // (One that stands up out of the top is in the open sun, and lit as grass that stands is: lit as the hedge's side they were black cut-outs.)
        const up = n[1] > 0.6;
        out.push(...w); nrm.push(...lit); tan.push(...T); face.push((cell % 2 + 0.5 + p * 0.98) * c, ((cell >> 1) + 0.01 + q * 0.98) * c, up ? 0.72 + 0.28 * q : face0[idx[t] * 4 + 2] + 0.1, up ? 1.8 : _UP_AMONG);
      }
      ix.push(i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3);
    }
  }
  if (!ix.length) return null;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(out, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(out.length / 3 * 2), 2)); geo.setAttribute('aFace', new THREE.Float32BufferAttribute(face, 4)); geo.setAttribute('aTan', new THREE.Float32BufferAttribute(tan, 3)); geo.setIndex(ix);
  return geo;
}

// Which of the squares above a hedge is drawn with this month: 'hedge_' and 'sprig_' of it.
function hedgeOf(key, month) {
  const turning = typeof sceneSeason === 'object' && sceneSeason && sceneSeason.leaves === 'turning';
  return !HEDGE_LOOK[key].evergreen && seasonLeavesDown(month) ? 'bare' : key + (turning && HEDGE_LEAF[key].fall ? '_fall' : '');
}

// Every hedge of one kind, [points, height, width] each. False where it cannot be
// drawn this way, and the caller draws its plain box.
function buildHedge(group, key, hedges, terrain, month) {
  const of = hedgeOf(key, month), bare = of === 'bare', snow = seasonSnow(month), leaves = typeof sceneSeason === 'object' && sceneSeason && sceneSeason.leaves;
  const tint = seasonLeavesDown(month) ? HEDGE_BARE[key] : leaves === 'young' ? HEDGE_YOUNG[key] : null;
  const body = uprightMat('hedge_' + of, bare ? 'sprigs' : 'leaves', tint, snow), sprig = body && uprightMat('sprig_' + of, 'sprigs', tint, snow);
  if (!sprig) return false;
  const shapes = hedges.map(([pts, h, w]) => hedgeShape(pts, h, w, key, terrain, bare ? Math.min(0.12, w * 0.12) : 0.035));
  // Clipped, they stand a finger's length out of it; let grow, a hand's.
  const shoots = shapes.map((s, i) => hedgeShoots(s, 2 * _UP_SPRIG, bare ? 70 : 46, 5003 + i * 97, bare ? 0.45 : _HEDGE_GROWS[key] ? 0.45 : 0.66, bare ? 0.4 : 0)).filter(Boolean);
  const add = (geos, mat, name, casts) => {
    if (!geos.length) return;
    const mesh = new THREE.Mesh(geos.length === 1 ? geos[0] : mergeGeometries(geos, false), mat);
    mesh.name = name; mesh.castShadow = casts; mesh.receiveShadow = true; group.add(mesh);
    // Its shoots after it, so what it hides of them is not worked out. Never before the
    // ground: a lawn is tried nearer the eye than it lies (_SITE_PULL, 02c-site.js), and
    // over a hedge drawn first it climbed eight pixels.
    if (mat === sprig) mesh.renderOrder = 1;
  };
  const stems = bare ? hedges.map(([pts, h, w], i) => hedgeStems(shapes[i], pts, w, terrain, GROUND_OF.hedge_bare.size, 709 + i * 31)) : [];
  add(bare ? stems.map((s) => s[0]) : shapes.map((s) => s.geo), body, 'hedges:' + key, true);
  // Inside, some would shade the far side of the shell and some not, in patches.
  add(stems.map((s) => s[1]).filter((g) => g.index.count), body, 'hedge-stems:' + key, false);
  add(shoots, sprig, 'hedge-shoots:' + key, false);
  return true;
}
