// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P5 (make the invisible ecology visible) — see docs/DESIGN_PHILOSOPHY.md
//
// ── A butterfly's wings, painted (V5.30, F173) ──────────────────────────────
//
// The butterfly one flies as has had painted wings since V4.34, all from one of seven
// patterns in two colours, the same above and below. The ones in the yard had four flat
// circles. Both wear these now. A wing is its outline (_lepOutline, by the recorded
// shape), a ground of scales, and **marks** laid on it (_lepBrush): veins, a border, rows
// of spots between the veins, a band along the edge, eyes. A pattern (LEP_TOP, LEP_UNDER)
// is a few marks, and is what people tell a family by: a fritillary's rows, a blue's white
// fringe and ringed dots, an admiral's band, a sphinx's stripe.
//
// **Which pattern a species has, and its colours, is Python's to say** (src/lep_looks.py,
// by genus, read off the app's own photographs; what the record says of a species comes
// first): `wings` and `under` name two patterns, `fore`, `hind`, `edge`, `spot`,
// `under_fore`, `under_hind` and `under_edge` their colours. A scene that names none is
// painted by its `wing_pattern` and `eyespots` as before.
//
// All four wings of a look are one sheet: above in its upper half, below in its lower, the
// fore wing left and the hind right. The material turns to the lower half for a wing seen
// from below, so each side has its own and a pair of wings is still one drawing.

const LEP_SHEET = { px: 256, most: 30 };   // a wing's width, and how many looks are kept

// A wing's outline in a unit square, x out from the body and y back (0 the front), its
// root the first point. The fore wing: the front edge out to the apex, the outer edge down
// to the hind corner, the hind edge home.
function _lepOutline(shape, moth) {
  const S = shape || (moth ? 'broad' : 'rounded');
  const fore = {
    rounded: [[0.02, 0.62], [0.3, 0.2], [0.7, 0.04], [0.92, 0.1], [0.99, 0.3], [0.9, 0.62],
              [0.68, 0.86], [0.36, 0.9], [0.1, 0.78]],
    broad:   [[0.02, 0.62], [0.28, 0.16], [0.66, 0.02], [0.95, 0.06], [1.0, 0.34], [0.94, 0.7],
              [0.7, 0.94], [0.34, 0.95], [0.1, 0.8]],
    narrow:  [[0.02, 0.6], [0.34, 0.3], [0.74, 0.14], [0.97, 0.16], [0.99, 0.3], [0.84, 0.5],
              [0.56, 0.7], [0.3, 0.76], [0.1, 0.72]],
    angular: [[0.02, 0.62], [0.3, 0.2], [0.72, 0.03], [0.99, 0.04], [0.9, 0.3], [0.96, 0.46],
              [0.8, 0.7], [0.62, 0.82], [0.34, 0.9], [0.1, 0.78]],
    falcate: [[0.02, 0.62], [0.3, 0.2], [0.7, 0.03], [1.0, 0.0], [0.9, 0.2], [0.86, 0.46],
              [0.82, 0.7], [0.62, 0.86], [0.34, 0.9], [0.1, 0.78]],
  };
  fore.tailed = fore.angular;
  const hind = {
    rounded: [[0.02, 0.2], [0.3, 0.06], [0.62, 0.08], [0.86, 0.26], [0.92, 0.52], [0.8, 0.8],
              [0.56, 0.96], [0.3, 0.92], [0.12, 0.7], [0.04, 0.4]],
    broad:   [[0.02, 0.18], [0.32, 0.04], [0.68, 0.06], [0.92, 0.24], [0.98, 0.54], [0.84, 0.84],
              [0.56, 0.98], [0.28, 0.94], [0.1, 0.7], [0.03, 0.4]],
    narrow:  [[0.02, 0.24], [0.3, 0.12], [0.6, 0.14], [0.8, 0.28], [0.82, 0.5], [0.66, 0.72],
              [0.44, 0.82], [0.24, 0.76], [0.1, 0.58], [0.04, 0.4]],
    angular: [[0.02, 0.2], [0.3, 0.06], [0.62, 0.08], [0.88, 0.22], [0.86, 0.46], [0.94, 0.6],
              [0.76, 0.78], [0.62, 0.98], [0.44, 0.88], [0.28, 0.9], [0.12, 0.7], [0.04, 0.4]],
    tailed:  [[0.02, 0.2], [0.3, 0.06], [0.62, 0.08], [0.86, 0.24], [0.9, 0.5], [0.8, 0.7],
              [0.72, 0.8], [0.74, 1.0], [0.62, 0.98], [0.58, 0.84], [0.4, 0.86], [0.2, 0.78],
              [0.08, 0.56], [0.03, 0.36]],
  };
  hind.falcate = hind.rounded;
  return { fore: fore[S] || fore.rounded, hind: hind[S] || hind.rounded };
}

// How far back the front edge and the hind edge of a fore wing lie on its sheet: what comes down to
// the leaf when it is folded, and what meets the other's along the back.
function lepHems(shape, moth) {
  const p = _lepOutline(shape, moth).fore, m = p.map((a, i) => (a[1] + p[(i + 1) % p.length][1]) / 2);      // (the curve goes through the middles of its points)
  return [Math.min(...m), Math.max(...m)];
}

function _lepPath(g, pts, W, H) {
  g.beginPath();
  const n = pts.length;
  // A closed smooth curve through the points (midpoint quadratics), which
  // keeps a corner where the points crowd and a curve where they do not.
  const mx = (a, b) => [(a[0] + b[0]) / 2 * W, (a[1] + b[1]) / 2 * H];
  const m0 = mx(pts[n - 1], pts[0]);
  g.moveTo(m0[0], m0[1]);
  for (let i = 0; i < n; i++) {
    const p = pts[i], m = mx(p, pts[(i + 1) % n]);
    g.quadraticCurveTo(p[0] * W, p[1] * H, m[0], m[1]);
  }
  g.closePath();
}

// ── colours, as they are painted (sRGB) ─────────────────────────────────────
function _lepHex(c) { const n = parseInt(c.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
function lepMix(a, b, t) { const p = _lepHex(a), q = _lepHex(b); return '#' + p.map((v, i) => Math.round(v + (q[i] - v) * t).toString(16).padStart(2, '0')).join(''); }
function _lepLum(c) { const [r, g, b] = _lepHex(c); return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255; }

// ── the marks ───────────────────────────────────────────────────────────────
// Every length is a share of the wing's box, and a place on a wing is how far out it lies
// from the root (0) to the outer edge (1), toward one of the points its veins end at.
function _lepBrush(g, which, shape, moth, seed, W, H) {
  const pts = _lepOutline(shape, moth)[which], root = pts[0], fore = which === 'fore', ends = pts.slice(2, pts.length - 1);
  let k = seed >>> 0;
  const rnd = () => ((k = (k * 1664525 + 1013904223) >>> 0) / 4294967296);
  const cell = [root[0] + (fore ? 0.3 : 0.26), root[1] + (fore ? -0.12 : 0.14)], low = [cell[0] - 0.06, cell[1] + (fore ? 0.16 : -0.14)];
  const out = (q, f) => [root[0] + (q[0] - root[0]) * f, root[1] + (q[1] - root[1]) * f];
  // The outer edge alone, from just before the apex to just past the hind corner: what bands and rows follow.
  const half = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2], last = pts.length - 3, rim = [half(pts[2], pts[3])].concat(pts.slice(3, last + 1), [half(pts[last], pts[last + 1])]);
  const along = (u, f) => { const x = u * (rim.length - 1), i = Math.min(rim.length - 2, Math.floor(x)), t = x - i; return out([rim[i][0] + (rim[i + 1][0] - rim[i][0]) * t, rim[i][1] + (rim[i + 1][1] - rim[i][1]) * t], f); };
  const draw = (c, a, w) => { g.globalAlpha = a == null ? 1 : a; g.strokeStyle = c; g.fillStyle = c; if (w) g.lineWidth = w * W; };
  const spot = (c, x, y, rx, ry, turn, a) => { draw(c, a); g.beginPath(); g.ellipse(x * W, y * H, rx * W, ry * H, turn || 0, 0, 7); g.fill(); };
  const edge = (f) => {                                       // that edge drawn in toward the root, and on to the wing's front and back
    const q = rim.map((p) => out(p, f)), n = q.length, go = f < 0.97;
    if (go) { q.unshift([q[0][0] - 0.03, -0.04]); q.push(fore ? [q[n][0] - 0.04, 1.04] : [q[n][0] - 0.16, q[n][1] - 0.02]); }
    g.beginPath(); g.moveTo(q[0][0] * W, q[0][1] * H);
    for (let i = 1; i < q.length - 1; i++) g.quadraticCurveTo(q[i][0] * W, q[i][1] * H, (q[i][0] + q[i + 1][0]) / 2 * W, (q[i][1] + q[i + 1][1]) / 2 * H);
    g.lineTo(q[q.length - 1][0] * W, q[q.length - 1][1] * H);
  };
  const B = {
    fore: fore, rnd: rnd, spot: spot,
    ring(f, w, c, a) { draw(c, a, w); g.lineJoin = 'round'; g.lineCap = 'butt'; edge(f); g.stroke(); },
    front(c, w, a) {
      draw(c, a == null ? 0.9 : a, w); g.beginPath(); g.moveTo(pts[0][0] * W, pts[0][1] * H);
      g.quadraticCurveTo(pts[1][0] * W, pts[1][1] * H, pts[2][0] * W, pts[2][1] * H); g.lineTo(pts[3][0] * W, pts[3][1] * H); g.stroke();
    },
    veins(c, w, a) {
      g.lineCap = 'round';
      const line = (p, q, s) => { draw(c, a, w * s); g.beginPath(); g.moveTo(p[0] * W, p[1] * H); g.lineTo(q[0] * W, q[1] * H); g.stroke(); };
      line(root, cell, 1.1); line(root, low, 1.1); line(cell, low, 0.8);
      ends.forEach((e, i) => line(i < ends.length / 2 ? cell : low, e, 0.75 + 0.25 * (i % 2)));
    },
    // rows of marks, one to each gap between the veins; `o`: {ring, long, jit, n, from, to}
    rows(c, fs, r, o) {
      const q = o || {}, n = q.n || rim.length * 2 - 2;
      for (const f of fs) for (let i = 0; i < n; i++) {
        const u = (i + 0.5) / n; if (u < (q.from || 0) || u > (q.to == null ? 1 : q.to)) continue;
        const j = q.jit || 0, [x, y] = along(u, f * (1 + 0.1 * j * (rnd() - 0.5))), s = r * (1 + j * (rnd() - 0.5)), t = Math.atan2(y - root[1], x - root[0]);
        if (q.ring) spot(q.ring, x, y, s * 1.75, s * 1.75, t, 0.95);
        spot(c, x, y, s * (q.long || 1), s, t, q.a == null ? 0.95 : q.a);
      }
    },
    crescents(c, f, w, a) { const n = rim.length * 2 - 2; g.lineCap = 'round'; for (let i = 0; i < n; i++) { const p = along((i + 0.12) / n, f), m = along((i + 0.5) / n, f * 0.95), q = along((i + 0.88) / n, f); draw(c, a, w); g.beginPath(); g.moveTo(p[0] * W, p[1] * H); g.quadraticCurveTo(m[0] * W, m[1] * H, q[0] * W, q[1] * H); g.stroke(); } },
    tip(c, r, a) {                                            // (a faint one has no edge to it)
      const p = pts[3], x = p[0] * W, y = (p[1] - 0.02) * H; draw(c, a);
      if (a < 0.8) { const q = g.createRadialGradient(x, y, r * W * 0.5, x, y, r * W * 1.1); q.addColorStop(0, c); q.addColorStop(1, 'rgba(' + _lepHex(c).join(',') + ',0)'); g.fillStyle = q; }
      g.beginPath(); g.ellipse(p[0] * W, (p[1] - 0.02) * H, r * W, r * 1.15 * H, 0.5, 0, 7); g.fill(); },
    stripe(c, x, w, reach, lean) { draw(c, 0.95, w); g.lineCap = 'round'; g.beginPath(); g.moveTo(x * W, 0); g.lineTo((x - (lean == null ? 0.1 : lean)) * W, reach * H); g.stroke(); },
    lines(c, fs, w, a, wave) {
      g.lineJoin = 'round';
      fs.forEach((f, j) => { draw(c, a, w); g.beginPath(); for (let i = 0; i <= 40; i++) { const t = -1.6 + (i / 40) * 3.2, s = f * (1 + (wave == null ? 0.05 : wave) * Math.sin(i * 1.15 + j * 2.3)), x = (root[0] + Math.cos(t) * s) * W, y = (root[1] + Math.sin(t) * s * 0.95) * H; if (i) g.lineTo(x, y); else g.moveTo(x, y); } g.stroke(); });
    },
    bark(c, n, a) { for (let i = 0; i < n; i++) { const t = -1.5 + rnd() * 3, f = Math.sqrt(rnd()); spot(c, root[0] + Math.cos(t) * f, root[1] + Math.sin(t) * f * 0.9, 0.012 + rnd() * 0.05, 0.006 + rnd() * 0.022, t + 1.57 + rnd() * 0.6, a * (0.5 + rnd())); } },
    streaks(c, n, w, a) { g.lineCap = 'round'; for (let i = 0; i < n; i++) { const u = (i + 0.5) / n, p = along(u, 0.24 + 0.2 * rnd()), q = along(u, 0.86 + 0.12 * rnd()); draw(c, a, w * (0.6 + 0.8 * rnd())); g.beginPath(); g.moveTo(p[0] * W, p[1] * H); g.lineTo(q[0] * W, q[1] * H); g.stroke(); } },
    eye(u, f, r, rim, mid) { const [x, y] = along(u, f); spot(rim || '#f0d890', x, y, r, r); spot(mid || '#14100e', x, y, r * 0.66, r * 0.66); spot('#cfe2f4', x - r * 0.15, y - r * 0.15, r * 0.22, r * 0.22); },
    at: along,
    base(c, r, a) { const q = g.createRadialGradient(root[0] * W, root[1] * H, 0, root[0] * W, root[1] * H, r * W); g.globalAlpha = a == null ? 0.85 : a; q.addColorStop(0, c); q.addColorStop(1, 'rgba(' + _lepHex(c).join(',') + ',0)'); g.fillStyle = q; g.fillRect(0, 0, W, H); },
    clear(a) { g.globalCompositeOperation = 'destination-out'; draw('#000', a); g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'source-over'; },
  };
  return Object.assign(B, { pts: pts });
}
// The ground: the wing's colour, a shade deeper toward the body and brighter in its middle, and the scales' grain.
let _lepGrain = null;
function _lepGround(g, c, root, W, H) {
  const rx = root[0] * W, ry = root[1] * H, q = g.createRadialGradient(rx, ry, 4, rx, ry, W * 1.02);
  q.addColorStop(0, lepMix(c, '#000000', 0.2)); q.addColorStop(0.28, c); q.addColorStop(0.62, lepMix(c, '#ffffff', 0.1)); q.addColorStop(1, c);
  g.globalAlpha = 1; g.fillStyle = q; g.fillRect(0, 0, W, H);
  if (!_lepGrain) {
    _lepGrain = document.createElement('canvas'); _lepGrain.width = _lepGrain.height = 64;
    const t = _lepGrain.getContext('2d'); let k = 9; const rnd = () => ((k = (k * 1664525 + 1013904223) >>> 0) / 4294967296);
    for (let i = 0; i < 620; i++) { t.fillStyle = rnd() < 0.5 ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.075)'; t.fillRect(rnd() * 64, rnd() * 64, 1.5, 1.5); }
  }
  g.fillStyle = g.createPattern(_lepGrain, 'repeat'); g.fillRect(0, 0, W, H);
}

// ── the patterns ────────────────────────────────────────────────────────────
// `b` the brush, `c` the colours: base, edge, spot (the third), pale; `n` the recorded count of eyes.
const _LEP_BLUE = '#4f7fd0', _LEP_CREAM = '#fff6e2';
const _lepHindMoth = (b, c) => { b.ring(1, 0.3, c.edge, 0.34); b.veins(c.edge, 0.006, 0.3); b.ring(1, 0.03, lepMix(c.base, '#ffffff', 0.4), 0.7); };
const LEP_TOP = {
  plain: (b, c) => { b.veins(c.edge, 0.006, 0.3); b.ring(1, 0.03, c.edge, 0.4); },
  // ── butterflies
  monarch: (b, c) => { if (b.fore) b.tip(c.edge, 0.34, 0.94); b.veins(c.edge, 0.022, 0.95); b.front(c.edge, 0.06); b.ring(1, 0.19, c.edge, 0.97); b.rows(_LEP_CREAM, [0.93, 0.975], 0.012, { n: 14 }); if (b.fore) b.rows(c.spot || _LEP_CREAM, [0.76], 0.024, { n: 12, to: 0.4 }); },
  tiger: (b, c) => {
    if (b.fore) for (const [x, w, r] of [[0.2, 0.075, 0.95], [0.43, 0.06, 0.8], [0.61, 0.05, 0.5], [0.77, 0.045, 0.34]]) b.stripe(c.edge, x, w, r); else b.stripe(c.edge, 0.3, 0.05, 0.8, -0.14);
    b.ring(1, 0.24, c.edge, 0.97); b.crescents(c.base, 0.94, 0.03, 0.95); b.front(c.edge, 0.05); b.veins(c.edge, 0.009, 0.7);
    if (!b.fore) { b.rows(_LEP_BLUE, [0.84], 0.026, { from: 0.3 }); b.spot('#d8542a', 0.46, 0.8, 0.045, 0.03); }
  },
  swallowtail: (b, c) => { b.ring(1, 0.34, c.edge, 0.97); b.crescents(c.base, 0.93, 0.03, 0.95); b.base(c.edge, 0.34, 1); b.veins(c.edge, 0.014, 0.92); b.front(c.edge, 0.08); if (b.fore) { for (const x of [0.48, 0.64]) b.stripe(c.edge, x, 0.05, 0.34); } else { b.rows(_LEP_BLUE, [0.82], 0.032); b.spot('#d0482a', 0.44, 0.84, 0.05, 0.035); } },
  blackswallowtail: (b, c) => { b.rows(c.spot, [0.66], 0.034, { long: 1.4 }); b.rows(c.spot, [0.93], 0.022); b.veins('#000000', 0.008, 0.5); if (!b.fore) { b.rows(_LEP_BLUE, [0.8], 0.032); b.spot('#d8642a', 0.44, 0.86, 0.045, 0.035); } },
  parnassian: (b, c) => { b.ring(1, 0.2, '#8d9398', 0.55); b.veins('#5a5e62', 0.007, 0.5); b.base(c.edge, 0.3, 0.7); if (b.fore) for (const [x, y] of [[0.3, 0.3], [0.45, 0.24], [0.64, 0.24], [0.72, 0.16]]) b.spot(c.edge, x, y, 0.032, 0.05, 0.3, 0.9); else for (const [x, y] of [[0.56, 0.3], [0.34, 0.52]]) { b.spot(c.edge, x, y, 0.066, 0.062); b.spot(c.spot || '#d8402a', x, y, 0.044, 0.04); } },
  white: (b, c) => { b.base(c.edge, 0.22, 0.6); b.veins(c.edge, 0.005, 0.28); if (b.fore) { b.tip(c.edge, 0.2, 0.6); b.spot(c.edge, 0.64, 0.44, 0.035, 0.035, 0, 0.55); } },
  pinewhite: (b, c) => { b.veins(c.edge, 0.008, 0.6); if (b.fore) { b.front(c.edge, 0.09); b.tip(c.edge, 0.3, 0.92); b.rows(c.base, [0.9], 0.024, { to: 0.45, long: 1.6 }); } else b.ring(1, 0.03, c.edge, 0.7); },
  checkwhite: (b, c) => { b.base(c.edge, 0.2, 0.6); if (b.fore) { b.spot(c.edge, 0.47, 0.34, 0.05, 0.07, 0.2, 0.85); b.rows(c.edge, [0.72, 0.95], 0.034, { jit: 0.5, a: 0.8 }); } else b.rows(c.edge, [0.94], 0.02, { a: 0.5 }); },
  orangetip: (b, c) => { b.base(c.edge, 0.22, 0.6); if (b.fore) { b.tip(c.edge, 0.47, 0.95); b.spot(c.spot, 0.76, 0.24, 0.13, 0.16, 0.5, 1); b.spot(c.edge, 0.5, 0.36, 0.022, 0.07, 0.2, 0.95); } else b.rows(c.edge, [0.97], 0.012, { a: 0.5 }); },
  marble: (b, c) => { b.base(c.edge, 0.24, 0.6); if (b.fore) { b.tip(c.edge, 0.3, 0.75); b.rows(c.base, [0.88], 0.02, { to: 0.4 }); b.spot(c.edge, 0.52, 0.36, 0.022, 0.08, 0.2, 0.9); } },
  sulphur: (b, c) => { b.veins(c.edge, 0.004, 0.2); b.base(c.edge, 0.2, 0.35); b.ring(1, b.fore ? 0.3 : 0.16, c.edge, 0.95); b.ring(1, 0.022, c.fringe || '#e88a9a', 1); if (b.fore) b.spot(c.edge, 0.52, 0.38, 0.026, 0.034); else b.spot('#ee9a2a', 0.5, 0.4, 0.035, 0.035); },
  blue: (b, c) => { b.veins(c.edge, 0.005, 0.4); b.base(lepMix(c.base, '#ffffff', 0.25), 0.4, 0.4); b.ring(1, 0.1, c.edge, 0.85); b.ring(1, 0.034, '#eef2f6', 1); if (!b.fore) { b.rows(c.edge, [0.9], 0.014); if (c.spot) b.crescents(c.spot, 0.87, 0.02, 0.9); } },
  copper: (b, c) => { b.veins(c.edge, 0.006, 0.5); b.ring(1, 0.13, c.edge, 0.85); b.ring(1, 0.026, '#efe4d4', 1); if (b.fore) b.rows(c.edge, [0.4, 0.58, 0.76], 0.024, { jit: 0.3, n: 8 }); else { b.rows(c.edge, [0.5, 0.7], 0.02, { n: 8 }); if (c.spot) b.ring(0.88, 0.07, c.spot, 0.9); } },
  hairstreak: (b, c) => { b.veins(c.edge, 0.006, 0.4); b.ring(1, 0.06, c.edge, 0.6); b.ring(1, 0.018, '#e8e0d2', 0.9); if (!b.fore && c.spot) { b.spot(c.spot, 0.54, 0.84, 0.06, 0.035); b.spot('#1a1412', 0.54, 0.88, 0.016, 0.014); } },
  fritillary: (b, c) => { b.veins(c.edge, 0.01, 0.6); b.base(lepMix(c.edge, c.base, 0.35), 0.36, 0.8); b.rows(c.edge, b.fore ? [0.3, 0.44, 0.58, 0.74] : [0.42, 0.58, 0.75], 0.025, { jit: 0.5, long: 0.65 }); b.crescents(c.edge, 0.88, 0.022, 0.9); b.ring(1, 0.065, c.edge, 0.92); },
  regal: (b, c) => { if (b.fore) LEP_TOP.fritillary(b, c); else { b.base('#14101c', 1.1, 0.95); b.rows(c.spot, [0.66, 0.87], 0.032, { n: 9 }); } },
  checker: (b, c) => { b.veins(c.edge, 0.016, 0.9); for (const f of [0.3, 0.45, 0.6, 0.75]) b.ring(f, 0.032, c.edge, 0.85); if (c.spot) b.rows(c.spot, [0.525, 0.68, 0.82], 0.024, { n: 10 }); b.ring(1, 0.17, c.edge, 0.96); b.rows(_LEP_CREAM, [0.94], 0.015, { n: 10 }); b.base(c.edge, 0.34, 0.85); },
  crescent: (b, c) => { b.veins(c.edge, 0.009, 0.6); b.ring(1, 0.24, c.edge, 0.95); if (b.fore) { b.tip(c.edge, 0.24, 0.7); for (const [x, y] of [[0.34, 0.34], [0.52, 0.3], [0.5, 0.66], [0.68, 0.46]]) b.spot(c.edge, x, y, 0.03, 0.06, 0.4, 0.85); } else { b.rows(c.edge, [0.76], 0.018, { n: 8 }); b.ring(0.5, 0.02, c.edge, 0.55); } b.base(c.edge, 0.34, 0.85); },
  tortoise: (b, c) => { b.ring(0.74, 0.24, c.spot, 1); b.ring(0.64, 0.05, lepMix(c.spot, '#f4d060', 0.6), 0.8); b.ring(1, 0.11, c.edge, 1); b.rows(_LEP_BLUE, [0.95], 0.014); if (b.fore) for (const [x, y] of [[0.34, 0.34], [0.5, 0.22]]) b.spot('#c8501e', x, y, 0.05, 0.05); },
  cloak: (b, c) => { b.veins('#000000', 0.006, 0.35); b.ring(0.84, 0.1, '#1a1010', 0.8); b.rows(_LEP_BLUE, [0.85], 0.018, { n: 11 }); b.ring(1, 0.19, c.spot, 1); b.bark('#6a4a2a', 0, 0); },
  comma: (b, c) => { b.base(lepMix(c.edge, c.base, 0.45), 0.34, 0.7); if (b.fore) for (const [x, y, r] of [[0.34, 0.36, 0.045], [0.48, 0.24, 0.05], [0.66, 0.2, 0.05], [0.44, 0.62, 0.04], [0.6, 0.6, 0.045], [0.62, 0.42, 0.035]]) b.spot(c.edge, x, y, r, r * 1.15, 0.3, 0.95); else for (const [x, y, r] of [[0.46, 0.3, 0.045], [0.4, 0.5, 0.035], [0.62, 0.44, 0.03]]) b.spot(c.edge, x, y, r, r, 0, 0.9); b.ring(1, 0.17, lepMix(c.edge, c.base, 0.24), 0.95); b.crescents(c.spot || '#e8b45a', 0.91, 0.02, 0.85); },
  redadmiral: (b, c) => { if (b.fore) { b.stripe(c.spot, 0.56, 0.1, 0.78, -0.3); for (const [x, y, r] of [[0.72, 0.2, 0.05], [0.84, 0.16, 0.024], [0.87, 0.26, 0.022], [0.85, 0.36, 0.018]]) b.spot('#f6f4ee', x, y, r, r * 0.9); } else { b.ring(0.99, 0.22, c.spot, 1); b.rows('#1a1210', [0.92], 0.018, { n: 8 }); } b.ring(1, 0.02, '#e8e2d6', 0.7); },
  lady: (b, c) => { b.base(lepMix(c.edge, c.base, 0.4), 0.34, 0.7); if (b.fore) { b.tip(c.edge, 0.42, 0.96); for (const [x, y, r] of [[0.7, 0.18, 0.045], [0.84, 0.15, 0.022], [0.87, 0.25, 0.022], [0.84, 0.35, 0.02]]) b.spot('#f6f2ea', x, y, r, r * 0.9); for (const [x, y] of [[0.36, 0.34], [0.5, 0.3], [0.48, 0.6], [0.62, 0.56]]) b.spot(c.edge, x, y, 0.04, 0.062, 0.4, 0.9); } else { b.rows(c.edge, [0.72], 0.022, { n: 6 }); b.crescents(c.edge, 0.9, 0.018, 0.9); } b.ring(1, 0.06, c.edge, 0.9); },
  admiral: (b, c) => { b.ring(0.64, 0.15, c.spot, 1); b.veins(c.base, 0.016, 1); b.crescents(_LEP_BLUE, 0.93, 0.018, 0.95); b.rows('#b8582a', [0.84], 0.012, { n: 9 }); if (b.fore && c.tip) b.tip(c.tip, 0.22, 0.95); b.ring(1, 0.018, '#dfe4e8', 0.7); },
  satyr: (b, c, n) => { b.base(lepMix(c.base, '#000000', 0.35), 0.5, 0.5); b.veins(c.edge, 0.005, 0.25); if (c.spot) { if (b.fore) b.ring(0.76, 0.24, c.spot, 0.9); else if (c.both) b.ring(0.78, 0.14, c.spot, 0.8); } b.ring(1, 0.09, lepMix(c.base, '#000000', 0.3), 0.8); if (n) { const r = c.small ? 0.03 : 0.06; if (b.fore) { b.eye(0.22, 0.77, r, c.rim, null); if (n > 1) b.eye(0.72, 0.77, r, c.rim, null); } else if (n > 2) for (const u of [0.45, 0.6]) b.eye(u, 0.78, r * 0.6, c.rim, null); } },
  skipper: (b, c) => { b.veins(c.edge, 0.009, 0.6); b.ring(1, b.fore ? 0.28 : 0.4, c.edge, 0.85); b.base(c.edge, 0.3, 0.6); if (b.fore) { b.spot(c.edge, 0.46, 0.5, 0.11, 0.022, 0.5, 0.95); b.rows(c.base, [0.8], 0.02, { n: 9, to: 0.5, long: 1.5 }); } b.ring(1, 0.03, lepMix(c.base, '#ffffff', 0.3), 0.8); },
  dusky: (b, c) => { b.bark(lepMix(c.base, '#000000', 0.5), 30, 0.5); if (b.fore) { b.lines(lepMix(c.base, '#d8d0c0', 0.35), [0.5, 0.8], 0.02, 0.4, 0.05); b.rows(c.spot || '#e8e2d4', [0.68], 0.012, { n: 12, to: 0.4 }); } else b.rows(c.spot || '#b8a890', [0.72, 0.9], 0.012, { a: 0.6 }); b.ring(1, 0.025, lepMix(c.base, '#d8c8b0', 0.4), 0.8); },
  checkskip: (b, c) => { b.rows(c.spot, b.fore ? [0.36, 0.52, 0.7, 0.85] : [0.36, 0.58, 0.82], 0.034, { jit: 0.5, n: 7 }); b.rows(c.spot, [1], 0.014, { n: 16 }); b.base(c.base, 0.3, 0.8); },
  silverspot: (b, c) => { b.veins(c.edge, 0.005, 0.3); if (b.fore) { b.spot(c.spot, 0.52, 0.42, 0.1, 0.13, 0.5); b.spot(c.spot, 0.7, 0.3, 0.05, 0.03, 0.4); } b.ring(1, 0.03, '#cfc2a8', 0.8); },
  // ── moths
  bark: (b, c) => { if (!b.fore) return _lepHindMoth(b, c); b.bark(c.edge, 34, 0.3); b.bark(lepMix(c.base, '#ffffff', 0.3), 18, 0.25); b.lines(c.edge, [0.3, 0.55, 0.8], 0.014, 0.65); b.lines(lepMix(c.base, '#ffffff', 0.35), [0.33, 0.83], 0.01, 0.5); for (const [x, y, r] of [[0.36, 0.5, 0.032], [0.54, 0.46, 0.042]]) { b.spot(c.edge, x, y, r * 1.3, r * 1.35, 0, 0.7); b.spot(c.spot || lepMix(c.base, '#ffffff', 0.3), x, y, r, r, 0, 0.85); } b.rows(c.edge, [0.96], 0.012, { a: 0.6, n: 12 }); },
  hook: (b, c) => { LEP_TOP.bark(b, c); if (b.fore) { b.spot('#f2f4f2', 0.46, 0.6, 0.036, 0.022, 0.5); b.spot('#f2f4f2', 0.55, 0.66, 0.018, 0.016); } },
  streaked: (b, c) => { if (!b.fore) return _lepHindMoth(b, c); b.streaks(c.edge, 11, 0.02, 0.75); if (c.spot) b.streaks(c.spot, 6, 0.022, 0.85); b.veins(c.edge, 0.006, 0.4); },
  lined: (b, c) => { b.lines(c.edge, b.fore ? [0.34, 0.66] : [0.5], 0.014, 0.8, 0.03); b.lines(c.edge, [0.9], 0.008, 0.5, 0.06); b.spot(c.edge, 0.5, b.fore ? 0.4 : 0.44, 0.014, 0.018, 0, 0.8); b.ring(1, 0.022, c.edge, 0.5); },
  waved: (b, c) => { for (let i = 0; i < 10; i++) b.lines(c.edge, [0.2 + i * 0.082], 0.014, 0.75, 0.04); },
  carpet: (b, c) => { b.base(c.edge, 0.34, 0.9); if (b.fore) { b.ring(0.6, 0.2, c.edge, 0.85); b.lines(c.base, [0.6], 0.01, 0.7); } else b.lines(c.edge, [0.55, 0.7], 0.012, 0.5); b.ring(1, 0.17, c.edge, 0.7); b.lines(c.base, [0.92], 0.01, 0.8, 0.06); },
  halfdark: (b, c) => { b.base(c.edge, 0.44, 1); b.ring(1, 0.13, c.edge, 0.9); b.spot(c.edge, 0.78, b.fore ? 0.2 : 0.3, 0.07, 0.05, 0.3, 0.9); },
  dotted: (b, c) => { b.rows(c.edge, b.fore ? [0.42, 0.72] : [0.62], 0.014, { jit: 0.9, n: b.fore ? 5 : 3 }); },
  forester: (b, c) => { b.veins('#000000', 0.006, 0.4); if (b.fore) { b.spot(c.spot, 0.34, 0.46, 0.075, 0.1, 0.3); b.spot(c.spot, 0.68, 0.4, 0.065, 0.1, 0.2); if (c.many) { b.rows(c.spot, [0.88], 0.024, { n: 7, long: 1.6 }); b.spot(c.spot, 0.5, 0.7, 0.1, 0.03, 0.3); } } else { b.spot(c.spot, 0.36, 0.36, 0.09, 0.1, 0.2); b.spot(c.spot, 0.62, 0.56, 0.065, 0.065); } },
  whiteband: (b, c) => { if (b.fore) b.ring(0.7, 0.08, c.spot, 1); b.ring(1, 0.02, lepMix(c.base, '#ffffff', 0.4), 0.7); },
  halves: (b, c) => { const [x, y] = b.pts[0]; b.ring(0.6, 3, c.edge, 1); if (b.fore) b.spot(c.base, x, y, 0.56, 0.7); else b.spot(c.base, x, y, 0.5, 0.6); if (c.spot) b.ring(0.68, 0.05, c.spot, 0.8); },
  tussock: (b, c) => { if (!b.fore) return _lepHindMoth(b, Object.assign({}, c, { edge: lepMix(c.base, c.edge, 0.3) })); for (const f of [0.28, 0.48, 0.68, 0.88]) b.rows(c.edge, [f], 0.04, { n: 8, jit: 0.4, a: 0.75 }); b.lines(c.edge, [0.38, 0.58, 0.78], 0.01, 0.6); },
  silk: (b, c, n) => { b.lines(c.edge, [0.34], 0.022, 0.8, 0.03); b.ring(0.8, 0.045, c.spot || '#e8d8c8', 0.9); b.ring(0.84, 0.03, c.edge, 0.8); b.ring(1, 0.1, lepMix(c.base, '#d8ccb8', 0.5), 0.8); if (n !== 0) { const y = b.fore ? 0.4 : 0.42; b.spot('#1c1a22', 0.5, y, b.fore ? 0.045 : 0.1, b.fore ? 0.05 : 0.11); b.spot('#e8c84a', 0.5, y, b.fore ? 0.032 : 0.055, b.fore ? 0.036 : 0.06); b.spot('#f4f0e4', 0.5, y, 0.018, 0.02); } if (b.fore) b.spot('#1a1418', 0.9, 0.16, 0.03, 0.035); },
  buck: (b, c) => { b.ring(1, 0.34, c.edge, 0.85); b.veins(c.edge, 0.008, 0.5); b.spot(c.edge, 0.5, 0.42, 0.045, 0.06); b.base(c.edge, 0.26, 0.9); },
  sphinx: (b, c) => { if (!b.fore) { b.base('#1c1614', 0.3, 1); b.ring(0.6, 0.34, c.spot || '#e08a8a', 0.95); b.ring(0.86, 0.12, '#1c1614', 0.9); b.ring(1, 0.06, lepMix(c.base, '#ffffff', 0.2), 1); return; } b.ring(1, 0.2, lepMix(c.base, '#b8b0a0', 0.5), 0.9); if (c.pale) { b.spot(c.pale, 0.5, 0.46, 0.5, 0.045, -0.62); b.veins(c.pale, 0.012, 0.9); } else { b.lines(c.edge, [0.4, 0.6, 0.78], 0.02, 0.6); b.bark(c.edge, 16, 0.3); } },
  twinspot: (b, c) => { if (b.fore) { b.lines(c.edge, [0.34, 0.5, 0.74], 0.03, 0.6); b.ring(0.94, 0.06, lepMix(c.base, '#ffffff', 0.3), 0.6); b.bark(c.edge, 14, 0.3); return; } b.ring(0.5, 0.5, c.spot || '#d87a6a', 0.8); b.spot('#14141c', 0.52, 0.62, 0.12, 0.11); b.spot('#5a8ad0', 0.47, 0.62, 0.035, 0.075, 0.2); b.spot('#5a8ad0', 0.58, 0.62, 0.035, 0.075, -0.2); },
  underwing: (b, c) => { if (b.fore) return LEP_TOP.bark(b, c); b.base(lepMix(c.spot, '#3a2a24', 0.4), 0.3, 0.7); b.ring(0.54, 0.13, '#16100f', 0.97); b.ring(0.88, 0.2, '#16100f', 0.97); b.ring(1, 0.04, '#efe6da', 1); },
  clear: (b, c) => { b.clear(0.82); b.veins(c.edge, 0.012, 0.9); b.ring(1, b.fore ? 0.14 : 0.08, c.edge, 0.95); b.front(c.edge, 0.09, 0.95); if (b.fore) b.spot(c.edge, 0.62, 0.3, 0.02, 0.1, 0.1); b.base(c.spot || c.edge, 0.3, 0.95); },
  grass: (b, c) => { if (!b.fore) return _lepHindMoth(b, c); b.streaks(c.edge, 9, 0.014, 0.5); b.spot(c.spot || '#f2f0e8', 0.46, 0.44, 0.4, 0.045, 0.02); b.lines(lepMix(c.edge, '#c8842a', 0.5), [0.84], 0.016, 0.8, 0.02); },
  micro: (b, c) => { if (!b.fore) return _lepHindMoth(b, c); b.ring(0.42, 0.06, c.spot, 0.95); b.ring(0.72, 0.06, c.spot, 0.95); b.bark(c.edge, 8, 0.3); },
};
// What the seven recorded patterns are painted as, where no kin of the species has one of its own.
const _LEP_SAID = {
  butterfly: { veined: 'monarch', banded: 'tiger', checkered: 'crescent', spotted: 'fritillary', mottled: 'comma', eyespots: 'satyr', plain: 'sulphur' },
  moth: { veined: 'sphinx', banded: 'carpet', checkered: 'tussock', spotted: 'dotted', mottled: 'bark', eyespots: 'silk', plain: 'plain' },
};
// The wing from below, and how it is where nothing is said: the same marks, fainter.
const LEP_UNDER = {
  silver: (b, c) => { if (b.fore) { b.rows(c.edge, [0.3, 0.45, 0.6, 0.76], 0.024, { jit: 0.4 }); b.tip(c.hind, 0.2, 0.6); return; } b.ring(0.84, 0.1, lepMix(c.base, '#e8c070', 0.6), 0.8); b.rows(c.spot || '#f2f2ec', [0.36, 0.54, 0.72], 0.036, { jit: 0.3, n: 8 }); b.rows(c.spot || '#f2f2ec', [0.95], 0.026, { n: 9 }); },
  dots: (b, c) => { b.veins(c.edge, 0.004, 0.25); b.rows('#1c1a1e', b.fore ? [0.5, 0.72, 0.9] : [0.44, 0.68, 0.9], 0.015, { ring: '#fbf9f2', n: 8 }); b.spot('#1c1a1e', b.fore ? 0.48 : 0.42, 0.4, 0.014, 0.022); if (c.lune && !b.fore) { b.crescents(c.lune, 0.9, 0.032, 0.95); b.rows('#1c1a1e', [0.955], 0.011, { n: 10 }); } b.ring(1, 0.022, '#f6f4ee', 1); },
  hairline: (b, c) => { b.veins(c.edge, 0.004, 0.2); b.ring(0.68, 0.02, c.spot || '#1c1612', 0.9); b.ring(0.705, 0.012, '#f6f2e8', 0.95); if (!b.fore && c.lune) { b.crescents(c.lune, 0.9, 0.032, 0.95); b.spot('#1c1a1e', 0.56, 0.88, 0.018, 0.016); b.spot('#6a90d0', 0.46, 0.9, 0.035, 0.02); } b.ring(1, 0.016, '#efe8da', 0.9); },
  bark: (b, c) => { b.bark(c.edge, 50, 0.35); b.bark(lepMix(c.base, '#ffffff', 0.35), 26, 0.25); b.lines(c.edge, [0.34, 0.62, 0.86], 0.016, 0.6, 0.06); if (!b.fore) b.ring(0.62, 0.1, lepMix(c.base, '#e8dcc8', 0.35), 0.35); },
  lady: (b, c, n) => { LEP_UNDER.bark(b, c); if (b.fore) { b.ring(0.5, 0.3, c.fore || '#d8804a', 0.5); return; } for (const u of [0.25, 0.42, 0.6, 0.78]) b.eye(u, 0.82, 0.032, '#e0c47a', '#2a3a5a'); },
  marbled: (b, c) => { if (b.fore) { b.tip(c.edge, 0.24, 0.5); b.spot('#1e1c1a', 0.52, 0.38, 0.016, 0.06, 0.2, 0.9); return; } b.veins(c.edge, 0.07, 0.8); b.rows(c.edge, [0.5, 0.8], 0.035, { jit: 0.7, a: 0.7 }); },
  greyveined: (b, c) => { b.veins(c.edge, 0.03, b.fore ? 0.3 : 0.62); if (b.fore) b.tip(lepMix(c.base, '#e8e0a0', 0.4), 0.22, 0.7); },
  rosy: (b, c) => { b.veins(c.edge, 0.004, 0.25); b.ring(1, 0.026, c.fringe || '#e88a9a', 1); if (b.fore) b.spot('#2a2420', 0.52, 0.4, 0.016, 0.022); else { b.spot('#d8607a', 0.46, 0.42, 0.038, 0.036); b.spot('#f6f4f0', 0.46, 0.42, 0.024, 0.022); b.rows(c.edge, [0.8], 0.008, { a: 0.5 }); } },
  grasswing: (b, c, n) => { b.lines(c.edge, [0.42, 0.66], 0.018, 0.5, 0.05); b.bark(c.edge, 40, 0.22); if (c.spot) b.ring(0.76, b.fore ? 0.24 : 0.08, c.spot, 0.7); if (n) { if (b.fore) { b.eye(0.22, 0.77, c.small ? 0.03 : 0.055, c.rim); if (n > 1) b.eye(0.72, 0.77, c.small ? 0.03 : 0.055, c.rim); } else if (!c.small) for (const u of [0.3, 0.5, 0.7]) b.eye(u, 0.82, 0.026, c.rim); } b.ring(1, 0.03, c.edge, 0.5); },
  skipper: (b, c) => { b.veins(c.edge, 0.005, 0.25); b.rows(c.spot || '#f2ead0', b.fore ? [0.72] : [0.42, 0.7], 0.028, { n: 7, jit: 0.3, a: 0.9 }); b.ring(1, 0.03, lepMix(c.base, c.edge, 0.4), 0.7); },
  silverspot: (b, c) => { if (!b.fore) b.spot('#f4f6f4', 0.5, 0.46, 0.17, 0.12, 0.3); else b.spot(c.spot, 0.55, 0.42, 0.09, 0.12, 0.5, 0.8); b.ring(1, 0.1, lepMix(c.base, '#b8a0c0', 0.3), 0.5); },
  green: (b, c) => { b.ring(1, 0.03, lepMix(c.base, '#a07850', 0.6), 0.9); if (c.spot) b.ring(0.7, 0.012, c.spot, 0.9); },
};

// Paints one wing into a W × H box of `g`, whose corner is where the context stands.
function lepPaint(g, which, under, app, W, H) {
  const moth = app.kind === 'moth', fore = which === 'fore', said = _LEP_SAID[moth ? 'moth' : 'butterfly'];
  const top = { fore: app.fore || (moth ? '#b8a274' : '#e6912f'), hind: app.hind || app.fore || (moth ? '#9c8763' : '#d8701f') }, edge = app.edge || (moth ? '#5c4a30' : '#2a1c10');
  const dull = (c) => lepMix(c, '#b3a68c', moth ? 0.4 : 0.45);
  const base = under ? (fore ? app.under_fore || dull(top.fore) : app.under_hind || app.under_fore || dull(top.hind)) : top[which];
  const c = { base: base, edge: under ? app.under_edge || lepMix(edge, base, app.under ? 0 : 0.35) : edge, spot: under ? app.under_spot || (app.under ? null : app.spot) : app.spot,
    pale: app.pale, fringe: app.fringe, rim: app.rim, both: app.both_wings, small: app.small_eyes, many: app.many, tip: app.tip, lune: app.lune, fore: top.fore, hind: app.under_hind || dull(top.hind) };
  // Of the two recorded colours the darker is the ground of a banded wing whose record is an admiral's, not a tiger's.
  let name = app.wings || said[app.wing_pattern] || (moth ? 'bark' : 'crescent');
  if (!app.wings && name === 'tiger' && _lepLum(c.base) < _lepLum(edge)) { name = 'admiral'; c.spot = c.spot || edge; }
  const paint = (under && LEP_UNDER[app.under]) || LEP_TOP[name] || LEP_TOP.plain;
  let k = 7; const says = which + under + base + edge + name; for (let i = 0; i < says.length; i++) k = (k * 31 + says.charCodeAt(i)) >>> 0;
  const b = _lepBrush(g, which, app.wing_shape, moth, k, W, H);
  g.save(); g.beginPath(); g.rect(0, 0, W, H); g.clip();
  _lepPath(g, b.pts, W, H); g.clip();
  _lepGround(g, base, b.pts[0], W, H);
  const eyes = app.eyespots == null ? (name === 'satyr' || name === 'silk' ? 2 : 0) : app.eyespots | 0;
  paint(b, c, eyes);
  if (name !== 'clear') b.base(app.fur || (moth ? lepMix(base, edge, 0.3) : lepMix(edge, base, 0.3)), 0.2, moth ? 0.7 : 0.6);   // the body's fur runs onto the wing at its root
  g.restore(); g.globalAlpha = 1;
}

// ── a look's sheet, and what wears it ───────────────────────────────────────
const _LEP_SAYS = ['kind', 'fore', 'hind', 'edge', 'spot', 'pale', 'fringe', 'rim', 'tip', 'lune', 'fur', 'many', 'both_wings', 'small_eyes', 'wings', 'under', 'under_fore', 'under_hind', 'under_edge', 'under_spot', 'wing_pattern', 'wing_shape', 'eyespots'];
const _lepSheets = new Map();             // the look asked for last is the last
function lepSheetCanvas(app) {
  const s = LEP_SHEET.px, cv = document.createElement('canvas');
  cv.width = cv.height = s * 2;
  const g = cv.getContext('2d');
  [['fore', false, 0, 0], ['hind', false, s, 0], ['fore', true, 0, s], ['hind', true, s, s]].forEach(([which, under, x, y]) => { g.save(); g.translate(x, y); lepPaint(g, which, under, app, s, s); g.restore(); });
  return cv;
}
function lepSheet(app) {
  const night = typeof sceneNight !== 'undefined' && !!sceneNight, key = JSON.stringify([_LEP_SAYS.map((k) => app[k]), night]);
  let mat = _lepSheets.get(key);
  if (mat) { _lepSheets.delete(key); _lepSheets.set(key, mat); return mat; }
  const tex = new THREE.CanvasTexture(lepSheetCanvas(app)), gone = tex.dispose.bind(tex);
  if ('colorSpace' in tex) tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4; tex.dispose = () => {};                             // the animals that wear it do not take it with them
  const glass = app.wings === 'clear';
  mat = lepWingLook({ map: tex, transparent: true, alphaTest: glass ? 0.05 : 0.4, depthWrite: !glass, roughness: 0.82, metalness: 0 }, 0.14 * (night ? 2.4 : 1));
  mat.userData.kept = true; mat.dispose = () => {};
  _lepSheets.set(key, mat);
  for (const [k, m] of _lepSheets) { if (_lepSheets.size <= LEP_SHEET.most) break; _lepSheets.delete(k); if (m.map.userData.gone) m.map.userData.gone(); }
  tex.userData = { gone: gone };                                          // (lets the card's copy go; one still worn is sent again)
  return mat;
}
// Two sides of a wing off one sheet, and a little light of its own, in its colours.
function lepWingLook(o, lit) {
  const mat = new THREE.MeshStandardMaterial(Object.assign({ side: THREE.DoubleSide, forceSinglePass: true }, o));
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uLit = { value: lit };
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float uLit;')
      .replace('#include <map_fragment>', 'diffuseColor *= texture2D( map, vMapUv - vec2( 0.0, gl_FrontFacing ? 0.0 : 0.5 ) );')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance = diffuseColor.rgb * uLit;');
  };
  mat.customProgramCacheKey = () => 'lepwing';
  const like = mat.clone.bind(mat);
  mat.clone = () => { const m = like(); m.onBeforeCompile = mat.onBeforeCompile; m.customProgramCacheKey = mat.customProgramCacheKey; m.userData = {}; return m; };   // (18-flight.js thins a beating wing)
  return mat;
}
