// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P5 (make the invisible ecology visible) and P9 — see
// docs/DESIGN_PHILOSOPHY.md
//
// ── A bird's feathers, painted (V5.38, F118) ────────────────────────────────
//
// The 49 birds wore three flat colours, picked by a word in the name. Each wears a sheet
// of its own now, painted once to a look, feather by feather, and both its poses and both
// its wings are cut from it:
//
//   * **the coat** (the sheet's upper part): half a body unrolled, bill to tail from left
//     to right and back to belly from the top down. Its feathers are laid from the tail to
//     the head, so each covers the root of the one behind it, and each takes the colour of
//     the place it grows from. So the edge of a chickadee's cap is the edge of its
//     feathers, and nowhere a drawn line.
//   * **the quills** (the lower part): one of each sort of feather of wing and tail, from
//     above and from below, its root at the top and its leading edge to the left.
//
// **Which colour is where is Python's to say** (src/bird_forms.py, `app.look.paint`): a
// list of marks, each an outline on the head (seen from the side, in heads) or on the body
// (how far from the neck to the tail, and how high between belly and back), with a colour,
// and with what is on each feather inside it: a streak, a spot, bars, a pale edge. Nothing
// here knows a cap from a bib.
//
// The sheet is worked out in numbers and not with a canvas: it is the same on every
// machine, and a test can read it.

const PLUME = { w: 512, coat: 304, pad: 6, h: 512, quill: 32, most: 28, wait: 16, lit: 0.18, night: 1.8 };   // the sheet, in dots (`pad`: painted past back and belly, so that nothing beside them shows); how many are kept; its own light, and times that after dusk
const QUILLS = { primary: 0, primary_under: 1, secondary: 2, secondary_under: 3, tertial: 4, greater: 5, median: 6, scapular: 7, tail: 8,
  tail_mid: 9, tail_outer: 10, tail_under: 11, tail_outer_under: 12, under_covert: 13, lesser: 14 };      // (the lesser coverts' piece is two wide, above and below)

// ── small sums ──────────────────────────────────────────────────────────────
const _plSoft = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a || 1e-9))); return t * t * (3 - 2 * t); };
const _plRgb = new Map();
function plRgb(hex) { let c = _plRgb.get(hex); if (!c) { const n = parseInt(hex.slice(1), 16); _plRgb.set(hex, c = [n >> 16 & 255, n >> 8 & 255, n & 255]); } return c; }
function plMix(a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }
// A number of its own, 0 to 1, for each whole number.
function plHash(n) { let k = Math.imul(n ^ (n >>> 15), 0x2c1b3c6d); k = Math.imul(k ^ (k >>> 12), 0x297a2d39); return ((k ^ (k >>> 15)) >>> 0) / 4294967296; }

// How far inside an outline a point lies (over 0), or outside (under 0).
function plInside(poly, x, y) {
  let d = Infinity, inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [ax, ay] = poly[i], [bx, by] = poly[j], ex = bx - ax, ey = by - ay;
    const t = Math.max(0, Math.min(1, ((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey || 1e-9)));
    const px = ax + ex * t - x, py = ay + ey * t - y;
    d = Math.min(d, px * px + py * py);
    if ((ay > y) !== (by > y) && x < (bx - ax) * (y - ay) / (by - ay) + ax) inside = !inside;
  }
  return inside ? Math.sqrt(d) : -Math.sqrt(d);
}

const _plBoxes = new WeakMap();
function _plBox(poly) {
  let b = _plBoxes.get(poly);
  if (!b) { const X = poly.map((p) => p[0]), Y = poly.map((p) => p[1]); _plBoxes.set(poly, b = [Math.min(...X), Math.max(...X), Math.min(...Y), Math.max(...Y)]); }
  return b;
}

// What grows at a place: `at` is {hx, hy} on the head, seen from the side and in heads from its middle, {hz, hy} on a face
// seen from the front (only past `from` of hx), and {p, h} on the body. The marks in order, each over the last (`plain`: nothing of the earlier ones' stays on its feathers; `shine`: its
// gloss, [rough, metal]); `dice` is that feather's own number, which frays an edge.
function plFeather(marks, at, dice) {
  let c = [128, 128, 128], on = null, shine = null;
  for (const m of marks) {
    const x = m.on === 'head' ? at.hx : m.on === 'face' ? at.hz : at.p, y = m.on === 'body' ? at.h : at.hy;
    if (m.on === 'face' && at.hx < m.from) continue;
    let k = 1;
    if (m.poly) {
      const soft = m.soft == null ? 0.04 : m.soft, fray = m.fray == null ? 0.03 : m.fray, b = _plBox(m.poly), far = soft + fray;
      if (x < b[0] - far || x > b[1] + far || y < b[2] - far || y > b[3] + far) continue;         // (most places are far from most marks)
      const d = plInside(m.poly, x, y) + (dice - 0.5) * 2 * fray;
      if (d <= -soft) continue;
      k = soft > 0 ? _plSoft(-soft, soft, d) : 1;
    }
    if (m.k != null) k *= m.k;
    if (m.c) { c = plMix(c, plRgb(m.c), k); if (k > 0.5) { shine = m.shine || null; if (m.plain) on = null; } }
    if (m.each && k > 0.5) on = Object.assign({}, on, m.each);
  }
  return { c: c, each: on, shine: shine };
}

// ── laying a feather ────────────────────────────────────────────────────────
// What changes along a feather and not across it is worked out once to a feather: [how wide it is there, how far it has
// faded, how light it is, how much of each mark], a number to a dot.
const _plWide = new Float32Array(PLUME.w * 2), _plFade = new Float32Array(PLUME.w * 2), _plTone = new Float32Array(PLUME.w * 2), _plSeen = new Float32Array(PLUME.w * 2);
// Onto the coat at dot (x, y), its root, running to the right. `long` and `half`: its length and half its width in dots;
// `hide`: how much of it, from the root, lies under the next one in front; `fluff` 0 crisp to 1 loose; `at` what grows there.
function _plLay(px, x, y, long, half, hide, got, seed, fluff, grain) {
  const W = PLUME.w, H = PLUME.coat, x0 = Math.max(0, Math.floor(x + long * (hide - 0.24))), x1 = Math.min(W - 1, Math.ceil(x + long)), y0 = Math.max(0, Math.floor(y - half)), y1 = Math.min(H - 1, Math.ceil(y + half));
  if (x1 < x0 || y1 < y0) return;
  const e = got.each || {}, c = got.c, tone = 1 + (plHash(seed * 7 + 3) - 0.5) * 0.5 * grain, soft = 0.16 + 0.44 * fluff, hairy = plHash(seed * 3 + 1) < fluff * 1.15, dim = 0.19 - 0.13 * fluff;
  const streak = e.streak && plRgb(e.streak[0]), spot = e.spot && plRgb(e.spot[0]), edge = e.edge && plRgb(e.edge[0]), bar = e.bar && plRgb(e.bar[0]), tip = e.tip && plRgb(e.tip[0]);
  const sw = streak ? e.streak[1] * (0.7 + 0.55 * plHash(seed * 5 + 2)) : 0, sk = (streak && e.streak[2] != null ? e.streak[2] : 1) * Math.min(1, 0.3 + 1.1 * plHash(seed * 9 + 4)),          // (no two streaks are alike)
     sr = spot ? e.spot[1] : 0, sp = spot && e.spot[2] != null ? e.spot[2] : 0.55, sq = spot && e.spot[3] || 1, ew = edge ? e.edge[1] : 0, ek = edge && e.edge[2] != null ? e.edge[2] : 1, tw = tip ? e.tip[1] : 0;
  const bn = bar ? e.bar[1] : 0, bw = bar && e.bar[2] != null ? e.bar[2] : 0.45, bk = bar && e.bar[3] != null ? e.bar[3] : 1, shaft = 0.05 * (1 - fluff) * 46, fade = 0.35 + 0.5 * fluff;
  for (let i = x0; i <= x1; i++) {
    const p = (i - x) / long, k = i - x0, v = p < 0.5 ? 0 : (p - 0.5) * 2, seen = (p - hide) / (1 - hide);
    _plWide[k] = p < 0 || p > 1 ? -1 : Math.sqrt(Math.max(0, 1 - v * v)); _plFade[k] = p; _plTone[k] = tone * (1 - dim + dim * _plSoft(-0.15, 0.45, seen)); _plSeen[k] = seen;
  }
  for (let j = y0; j <= y1; j++) {
    const q = (j - y) / half, aq = q < 0 ? -q : q, turn = seed * 101 + (q < 0 ? 17 : 0), off = hairy ? aq * half * 1.15 + 400 : 400 - aq * half * 0.85;
    if (aq >= 1) continue;
    for (let i = x0, k = 0; i <= x1; i++, k++) {
      const round = _plWide[k];
      if (aq > round) continue;
      // the barb this dot is on: barbs leave the shaft forward, so a barb is a V; a loose feather's lie along it, like hair
      const barb = plHash(Math.floor(hairy ? off - (i - x) * 0.3 : off + i - x) * 31 + turn), lim = round * (1 - 0.18 * barb * fluff);
      if (aq > lim) continue;
      let a = (lim - aq) * half * 0.9;
      if (a > 1) a = 1;
      a *= 1 - _plSoft(1 - soft, 1.02, _plFade[k] + 0.12 * (barb - 0.5)) * fade;
      if (a <= 0.01) continue;
      const seen = _plSeen[k];
      let r = c[0], g = c[1], b = c[2], t;
      if (bar) { const u = (seen * bn + 8 + 0.12 * aq) % 1; t = _plSoft(0, 0.12, u) * (1 - _plSoft(bw, bw + 0.12, u)) * bk; r += (bar[0] - r) * t; g += (bar[1] - g) * t; b += (bar[2] - b) * t; }
      if (streak) { t = (1 - _plSoft(sw * 0.7, sw * 1.25, aq * (1 + 0.35 * barb) / (0.45 + 0.9 * Math.max(0, Math.min(1, seen + 0.25))))) * sk * (1 - _plSoft(0.9, 1.05, seen)); r += (streak[0] - r) * t; g += (streak[1] - g) * t; b += (streak[2] - b) * t; }
      if (edge) { t = Math.max(_plSoft(1 - ew * 1.3, 1 - ew * 0.5, aq / Math.max(0.2, round)), _plSoft(1 - ew * 1.1, 1 - ew * 0.3, seen)) * ek; r += (edge[0] - r) * t; g += (edge[1] - g) * t; b += (edge[2] - b) * t; }
      if (tip) { t = _plSoft(1 - tw * 1.2, 1 - tw * 0.7, seen + 0.1 * (barb - 0.5)); r += (tip[0] - r) * t; g += (tip[1] - g) * t; b += (tip[2] - b) * t; }
      if (spot) { const dx = (seen - sp) * (1 - hide) * long / half; t = 1 - _plSoft(sr * 0.82, sr * 1.1, Math.sqrt(dx * dx * sq + q * q)); r += (spot[0] - r) * t; g += (spot[1] - g) * t; b += (spot[2] - b) * t; }
      // the light on it: in the shade of the one in front, a hair's light and dark to each barb, the shaft a hair's line
      const line = (barb - 0.5) * grain, lift = line * 23 + (aq * half < 1.1 ? shaft : 0), m = _plTone[k] * (1 + line), o = (j * W + i) * 4;
      r = r * m + lift; g = g * m + lift; b = b * m + lift;
      px[o] += ((r > 255 ? 255 : r) - px[o]) * a; px[o + 1] += ((g > 255 ? 255 : g) - px[o + 1]) * a; px[o + 2] += ((b > 255 ? 255 : b) - px[o + 2]) * a;
    }
  }
}

// The coat. `skin` says of a place on the sheet (u from bill to tail, a from back to belly, both 0 to 1) where it is:
// at(u, a) → {hx, hy, p, h}, and how large a dot is there: along(u), round(u), in centimetres.
function plCoat(px, look, skin) {
  const W = PLUME.w, H = PLUME.coat, marks = look.paint.marks, f = look.paint.feather || {}, grain = f.grain == null ? 0.2 : f.grain;
  const round = (y) => Math.min(1, Math.abs((y - PLUME.pad) / (H - 2 * PLUME.pad))), B = 8;
  for (let j = 0; j < H; j += B) for (let i = 0; i < W; i += B) {         // the down under them, in their own colour
    const c = plFeather(marks, skin.at((i + B / 2) / W, round(j + B / 2)), 0.5).c;
    for (let y = j; y < Math.min(H, j + B); y++) for (let x = i, o = (y * W + i) * 4; x < i + B; x++, o += 4) { px[o] = c[0] * 0.93; px[o + 1] = c[1] * 0.93; px[o + 2] = c[2] * 0.93; px[o + 3] = 255; }
  }
  for (let x = W + 6, row = 0; x > -14; row++) {                          // row by row, from the tail to the head
    const u = Math.max(0, Math.min(1, x / W)), step = skin.step(u), sx = step / skin.along(u), long = sx * 2.6, hide = 0.6, half = Math.max(1.6, step * 0.78 / skin.round(u));
    const n = Math.max(3, Math.round(H / (half * 1.18))), g = H / n, shift = (row % 2) * 0.5;
    for (let k = 0; k <= n; k++) {
      const seed = row * 977 + k * 13 + 5, y = (k + shift) * g + (plHash(seed) - 0.5) * g * 0.5, root = x - long * hide + (plHash(seed + 1) - 0.5) * sx * 0.45, a = round(y);
      // it has the colour of the middle of what is seen of it
      const got = plFeather(marks, skin.at(Math.max(0, Math.min(1, (root + long * 0.8) / W)), a), plHash(seed + 2));
      _plLay(px, root, y, long * (0.92 + 0.16 * plHash(seed + 3)), half, hide, got, seed, skin.fluff(u, a), grain);
    }
    x -= sx;
  }
}

// ── a quill ─────────────────────────────────────────────────────────────────
// One flight feather in its strip: root at the top, the leading (outer) web to the left. `s`, from Python:
//   c, and over it: `inner` the inner web's own colour, `root` [colour, to where, slant], `bands` [[colour, from, to]…] across
//   it, `bars` [colour, how many, how wide, from, to], `spots` [colour, how many, size, shifted by], `edge` [colour, width] the outer
//   web's rim, `rim` [colour, width] the inner's, `tip` [colour, length], `shaft` its colour
function plQuill(px, at, s) {
  const W = PLUME.w, x0 = at * PLUME.quill, w = PLUME.quill, y0 = PLUME.coat, h = PLUME.h - y0, c = plRgb(s.c), inner = s.inner && plRgb(s.inner);
  const shaft = s.shaft ? plRgb(s.shaft) : plMix(c, c[0] + c[1] + c[2] > 330 ? [90, 80, 66] : [150, 140, 124], 0.5);
  const bands = (s.bands || []).map(([k, a, b]) => [plRgb(k), a, b]), rgb = (o) => o && plRgb(o[0]), cs = [rgb(s.root), rgb(s.bars), rgb(s.spots), rgb(s.edge), rgb(s.rim), rgb(s.tip)];
  let r, g, b;
  const put = (o, k) => { if (k > 0) { if (k > 1) k = 1; r += (o[0] - r) * k; g += (o[1] - g) * k; b += (o[2] - b) * k; } };
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const p = (j + 0.5) / h, q = ((i + 0.5) / w - 0.5) * 2.16, aq = q < 0 ? -q : q;       // (a dot more on each side, so that no edge shows what is beside it)
    const barb = plHash(Math.floor(j - aq * w * 0.62 + 300) * 31 + (q < 0 ? 17 : 0) + at * 911), fray = barb - 0.5;
    r = c[0]; g = c[1]; b = c[2];
    if (inner && q > 0.06) put(inner, _plSoft(0.06, 0.3, q));
    if (s.root) put(cs[0], 1 - _plSoft(s.root[1] - 0.05, s.root[1] + 0.05, p + 0.05 * fray + (s.root[2] || 0) * q));
    for (const [k, from, to] of bands) put(k, _plSoft(from - 0.012, from + 0.012, p - 0.03 * aq) * (1 - _plSoft(to - 0.012, to + 0.012, p - 0.03 * aq)));
    if (s.bars && p > (s.bars[3] || 0) && p < (s.bars[4] == null ? 1 : s.bars[4])) { const u = (p * s.bars[1] - 0.18 * aq + 4) % 1; put(cs[1], _plSoft(0, 0.1, u) * (1 - _plSoft(s.bars[2], s.bars[2] + 0.1, u))); }
    if (s.spots && p < 0.94) { const u = ((p * s.spots[1] + (s.spots[3] || 0) + 4) % 1 - 0.5) / s.spots[1] * h / (w / 2), v = aq - 0.72; put(cs[2], 1 - _plSoft(s.spots[2] * 0.8, s.spots[2] * 1.15, Math.sqrt(u * u + v * v))); }
    if (s.edge) put(cs[3], _plSoft(1 - s.edge[1] * 1.25, 1 - s.edge[1] * 0.75, -q + 0.06 * fray) * (s.edge[2] == null ? 1 : s.edge[2]));
    if (s.rim) put(cs[4], _plSoft(1 - s.rim[1] * 1.25, 1 - s.rim[1] * 0.75, q + 0.06 * fray) * (s.rim[2] == null ? 1 : s.rim[2]));
    if (s.tip) put(cs[5], _plSoft(1 - s.tip[1] * 1.15, 1 - s.tip[1] * 0.85, p + 0.05 * aq * aq + 0.03 * fray));
    const mid = Math.abs(q + 0.14) * w / 2.16;                                            // the shaft, a little toward the leading edge
    if (mid < 1.05) put(shaft, (1.05 - mid) * 0.7 * (1 - 0.5 * p));
    const k = (1 - 0.16 * _plSoft(0.55, 1.0, aq)) * (1 + fray * 0.13), o = ((y0 + j) * W + x0 + i) * 4;
    px[o] = r * k + fray * 5; px[o + 1] = g * k + fray * 5; px[o + 2] = b * k + fray * 5; px[o + 3] = 255;
  }
}

// A patch of small coverts, as on the shoulder: rows of little feathers in one strip, the same from either side of it, each
// with its `edge` [colour, width, how much] or a `bar` [colour, width] across it; `lead` [colour, how deep] the front of the patch.
function plPatch(px, at, wide, from, to, c, each, seed) {
  const W = PLUME.w, x0 = at * PLUME.quill, w = PLUME.quill * wide, y0 = PLUME.coat + from, h = to - from, rgb = plRgb(c), e = each && each.edge && plRgb(each.edge[0]), ek = e && each.edge[2] != null ? each.edge[2] : 0.8, bar = each && each.bar && plRgb(each.bar[0]), bw = bar ? each.bar[1] : 0, lead = each && each.lead && plRgb(each.lead[0]), rows = 8, n = 7;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    let tone = 0.86, rim = 0, on = 0;
    const v = j / h * rows, row = Math.floor(v);
    for (let r = row + 1; r >= row - 1; r--) {                               // the row nearer the front lies over the one behind
      const cx = i / w * n + (r % 2 ? 0.5 : 0), k = Math.floor(cx), q = (cx - k - 0.5) * 2, p = (v - r + 1) / 2, d = p < 0.45 ? 0 : (p - 0.45) / 0.55, lim = Math.sqrt(Math.max(0, 1 - d * d));
      if (p >= 0 && p <= 1 && Math.abs(q) < lim) { tone = (0.86 + 0.18 * _plSoft(0.3, 0.95, p)) * (0.96 + 0.08 * plHash(r * 31 + k * 7 + seed)); rim = Math.max(_plSoft(0.74, 0.95, p), _plSoft(0.72, 0.98, Math.abs(q) / lim)); on = _plSoft(0.72 - bw / 2 - 0.05, 0.72 - bw / 2 + 0.05, p) * (1 - _plSoft(0.72 + bw / 2 - 0.05, 0.72 + bw / 2 + 0.05, p)); }
    }
    const k = tone * (1 + (plHash(Math.floor(j - Math.abs((i % 10) - 5) * 0.8) * 31 + i * 3 + seed) - 0.5) * 0.12), o = ((y0 + j) * W + x0 + i) * 4, m = e ? rim * ek : 0;
    const first = lead ? 1 - _plSoft(each.lead[1] - 0.1, each.lead[1] + 0.05, j / h + 0.1 * (plHash(i * 7 + row) - 0.5)) : 0;
    for (let z = 0; z < 3; z++) { let v = rgb[z] + (e ? (e[z] - rgb[z]) * m : 0); v += lead ? (lead[z] - v) * first : 0; px[o + z] = (bar ? v + (bar[z] - v) * on : v) * k; }
    px[o + 3] = 255;
  }
}

// The whole sheet, as numbers: four to a dot.
function plSheet(look, skin) {
  const px = new Uint8ClampedArray(PLUME.w * PLUME.h * 4), q = look.paint.quills, half = (PLUME.h - PLUME.coat) / 2;
  plCoat(px, look, skin);
  for (const name of Object.keys(QUILLS)) if (name !== 'lesser') plQuill(px, QUILLS[name], q[name]);
  plPatch(px, QUILLS.lesser, 2, 0, half, q.lesser.c, q.lesser, 3); plPatch(px, QUILLS.lesser, 2, half, 2 * half, q.under_covert.c, q.under_covert, 11);
  return new Uint8Array(px.buffer);
}

// ── what wears it ───────────────────────────────────────────────────────────
const _plSheets = new Map();             // name -> {tex, wear: by day and by night}, the one asked for last the last
const _plPainted = new Map();            // name -> what a thread has painted (28p-animals.js), until the bird that wears it is made
function birdCoatName(look) { return JSON.stringify([look.paint, look.rest, look.head, look.tail]); }      // all that decides what is on the sheet
function birdCoatThere(look) { const name = birdCoatName(look); return _plPainted.has(name) || _plSheets.has(name); }
function birdPainted(look, px) {
  _plPainted.set(birdCoatName(look), px);
  for (const k of _plPainted.keys()) { if (_plPainted.size <= PLUME.wait) break; _plPainted.delete(k); }      // (of a month that was left before they were worn)
}
function birdCoat(look, skin) {
  const night = typeof sceneNight !== 'undefined' && !!sceneNight ? 1 : 0, name = birdCoatName(look);
  let it = _plSheets.get(name);
  _plSheets.delete(name);
  if (!it) {
    const tex = new THREE.DataTexture(_plPainted.get(name) || plSheet(look, skin), PLUME.w, PLUME.h, THREE.RGBAFormat), gone = tex.dispose.bind(tex);
    _plPainted.delete(name);
    tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter;
    tex.anisotropy = 4; tex.dispose = () => {}; tex.needsUpdate = true;                   // the birds that wear it do not take it with them
    it = { tex: tex, gone: gone, wear: [null, null] };
  }
  _plSheets.set(name, it);
  for (const [k, old] of _plSheets) { if (_plSheets.size <= PLUME.most) break; _plSheets.delete(k); old.gone(); }      // (the card's copy goes; one still worn is sent again)
  if (!it.wear[night]) {
    const mat = it.wear[night] = plumeLook({ map: it.tex }, PLUME.lit * (night ? PLUME.night : 1));
    mat.userData.kept = true; mat.dispose = () => {};
  }
  return it.wear[night];
}
// Painted feathers under the yard's light, a little light of their own, and a gloss that goes with the points (aShine).
function plumeLook(o, lit) {
  const mat = new THREE.MeshStandardMaterial(Object.assign({ side: THREE.FrontSide, roughness: 0.8, metalness: 0 }, o));
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uLit = { value: lit };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec2 aShine; varying vec2 vShine;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvShine = aShine;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float uLit; varying vec2 vShine;')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vShine.x;')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vShine.y;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance = diffuseColor.rgb * uLit;');
  };
  mat.customProgramCacheKey = () => 'plume';
  const like = mat.clone.bind(mat);
  mat.clone = () => { const m = like(); m.onBeforeCompile = mat.onBeforeCompile; m.customProgramCacheKey = mat.customProgramCacheKey; m.userData = {}; return m; };   // (18-flight.js thins a beating wing)
  return mat;
}
