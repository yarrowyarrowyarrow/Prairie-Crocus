// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── A plant made by hand (V4.48, F369) ──────────────────────────────────────
//
// The road to 9.8 (docs/plans/V4.35-the-road-to-9.8-for-flowers.md) says where
// rules stop: *"a grammar of recorded characters, however rich, draws the
// flower a key describes. The last points are in what a key does not say."*
// Its step 8 is a model made for one species, for the plants the owner starred
// on the reference page. The owner, 21 December 2026, after reviewing 73
// plants: *"Start with the favourited ones... You can start with 5 plants and
// show me the before after."*
//
// So a species with an entry in HAND_MODELS is not drawn by the layers that
// draw every other plant (a leafy body, florets on its tips, a back, a card).
// Its own chunk builds the whole plant, part by part, from the photographs
// the owner picked for it: this leaf, this flower from the front and from
// behind, this bud, this seed head, and how many of each a clump holds in
// each month. This chunk is what those builders share:
//
//   * **the pen** (handPen): three bodies of geometry. `leaf` is lit as every
//     leaf is (01c-leaves.js: light through it, a midrib, veins and a fold
//     from where each vertex is on the blade) and takes the plant's colour
//     for the month. `pig` carries its own pigment (a petal, a red stem, an
//     anther), with how much light each vertex lets through in the colour's
//     fourth number. `fuzz` is hair: cards cut out by a painted texture of
//     silk or of a plume, for what is too fine to model (a crocus's coat, a
//     seed's feather);
//   * **the shapes**: a sheet with an outline, a bend along it, a cup across
//     it, a twist and a ruffle (a petal, a sepal, a leaf's lobe); a tube
//     along a line (a stem, a style, a floret's throat); a turned shape (a
//     bud, an urn, a disc); a line that turns as it goes (a nodding stalk);
//   * **the two distances**. A hand-made plant is ten to eighty thousand
//     triangles, and a design can hold hundreds. So each is built twice by
//     the same code, whole (`lod` 2) and light (`lod` 1: fewer steps round
//     and along, no hairs, no stamens), and the eye's distance says which is
//     drawn: the light one stands in every plant's place, and the plants
//     nearest the eye, within HAND_NEAR.reach and a budget of triangles, are
//     drawn whole in its place (stepHandModels, from the loop). It is
//     15h-clusters.js's arrangement: the light one is collapsed in its own
//     shader (`aGone`) and stays where every other chunk expects it, so it is
//     what a click picks, what the walker's brush leans and what the year
//     slider grows, and the whole one copies its matrix each frame. Since
//     V4.54 the light one is drawn as nothing at any distance, and beyond the
//     whole plants a plant is pictures of its own whole model on a card
//     (15ia-handcards.js): the light one is its shadow and its handle. Since
//     V4.90 the threads work the whole one out before the eye is there (28m-near.js).
//
// A model is built in metres at the species' own grown size and then put in
// units of that height, as every body is, so the wind's sway (which reads a
// vertex's height in those units) moves its leaves and its flowers together.
//
// What a model shows is read off photographs (each species' chunk names
// them). What nothing records is said there as an estimate (P9). Nothing
// here is a plant's use or meaning: a model is its botanical form (P12).

const HAND_MODELS = {};              // 'genus species' -> its model, set by the species' chunks
const HAND_PARTS = ['leaf', 'pig', 'fuzz'];
// They are drawn in that order, whichever's material was made first: where a stem is exactly as far off as a
// leaf the later is seen, and what is seen may not hang on what else the yard has, or was made ahead (V4.86).
const handOrder = (part) => 0.1 * HAND_PARTS.indexOf(part);
const HAND_NEAR = {
  reach: [0, 3.0, 5.0],              // metres from the eye a plant is drawn whole, by Detail
  tris: [0, 380000, 900000],         // triangles the whole plants may spend together (1.7 times as many since V5.32:
                                     // a plant that spreads is a patch of them)
  most: 96,                          // of one kind, stage and variant at once
  keep: 1.15,                        // one already whole stays to this share of the reach
  every: 180,                        // ms between choosing again
  cone: 0.33, beside: 6,             // as NEAR_BLOOMS: in front of the eye counts nearer
};
const HAND_WIND = 0.09;              // MAT_PRESETS.herbLeaf's: leaves and flowers sway as one

// ── vectors, as plain [x, y, z] ─────────────────────────────────────────────
function _hdAdd(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
function _hdSub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
function _hdMul(a, s) { return [a[0] * s, a[1] * s, a[2] * s]; }
function _hdDot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function _hdCross(a, b) {
  return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
}
// (Math.hypot, to the last bit, as this browser works it out: scaled by the largest, and summed with what each sum
// lost put back. Asked for by name it costs ten times as much.)
function _hdLen(a) {
  const x = Math.abs(a[0]), y = Math.abs(a[1]), z = Math.abs(a[2]), m = x > y ? (x > z ? x : z) : y > z ? y : z;
  if (!(m > 0)) return x + y + z;
  const p = x / m, q = y / m, r = z / m, pp = p * p, qq = q * q, s = pp + qq;
  return Math.sqrt(s + (r * r - ((s - pp) - qq))) * m;
}
function _hdUnit(a) { const l = _hdLen(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
function _hdLerp(a, b, t) {
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
}
// Any unit vector square to `t`.
function _hdPerp(t) {
  const a = Math.abs(t[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  return _hdUnit(_hdCross(a, t));
}
// `v` turned by `ang` about the unit `axis`.
function _hdTurn(v, axis, ang) {
  const c = Math.cos(ang), s = Math.sin(ang), d = _hdDot(axis, v), x = _hdCross(axis, v);
  return [v[0] * c + x[0] * s + axis[0] * d * (1 - c),
          v[1] * c + x[1] * s + axis[1] * d * (1 - c),
          v[2] * c + x[2] * s + axis[2] * d * (1 - c)];
}
// The level direction at `az` radians round the plant, raised by `el`.
function handDir(az, el) {
  const c = Math.cos(el || 0);
  return [Math.cos(az) * c, Math.sin(el || 0), Math.sin(az) * c];
}

// Round an axis: the way out from it at `az` radians (`r`), a direction
// leaning `lean` radians off the axis that way (`t`: a petal's, a leaf's), and
// the face such a sheet turns to the axis (`n`).
function handRing(ax, az, lean) {
  const U = _hdPerp(ax), V = _hdCross(ax, U);
  const r = _hdAdd(_hdMul(U, Math.cos(az)), _hdMul(V, Math.sin(az)));
  return { r: r,
           t: _hdAdd(_hdMul(ax, Math.cos(lean)), _hdMul(r, Math.sin(lean))),
           n: _hdSub(_hdMul(ax, Math.sin(lean)), _hdMul(r, Math.cos(lean))) };
}

// ── colour ──────────────────────────────────────────────────────────────────
// A hex as the linear [r, g, b] a vertex carries.
function handRgb(hex) { const c = new THREE.Color(hex); return [c.r, c.g, c.b]; }
function handMix(a, b, t) { return _hdLerp(a, b, Math.max(0, Math.min(1, t))); }
// With the share of light it lets through: a petal 0.8, a stem 0.1.
function handLit(rgb, through) { return [rgb[0], rgb[1], rgb[2], through]; }

// ── the pen ─────────────────────────────────────────────────────────────────
// (`room`: a list to write each of these in, where they are not to be plain ones: 15id-handgeo.js.)
function handPen(lod, room) {
  const L = room || (() => []);
  return {
    lod: lod,
    leaf: { pos: L(), col: L(), uv: L(), idx: L(), w: 3 },
    pig: { pos: L(), col: L(), back: L(), idx: L(), w: 4 },
    fuzz: { pos: L(), col: L(), back: L(), uv: L(), idx: L(), w: 4 },
    // How many steps: `near` on the whole plant, `far` on the light one.
    n(near, far) { return this.lod >= 2 ? near : far; },
    whole() { return this.lod >= 2; },
  };
}
// `bk`: the colour of its other face (a sepal's outside), where that differs.
function _hdVert(part, p, c, u, v, bk) { _hdPoint(part, p[0], p[1], p[2], c, u, v, bk); }
// (A plain list has grown by what is written past its end, and a room is told.)
function _hdPoint(part, x, y, z, c, u, v, bk) {
  const P = part.pos, C = part.col, n = P.length, m = C.length, w = part.w === 3 ? 3 : 4, B = part.back, U = part.uv;
  P[n] = x; P[n + 1] = y; P[n + 2] = z;
  if (P.length !== n + 3) P.length = n + 3;
  C[m] = c[0]; C[m + 1] = c[1]; C[m + 2] = c[2];
  if (w !== 3) C[m + 3] = c.length > 3 ? c[3] : 0.5;
  if (C.length !== m + w) C.length = m + w;
  if (B) { const k = bk || c; B[n] = k[0]; B[n + 1] = k[1]; B[n + 2] = k[2]; if (B.length !== n + 3) B.length = n + 3; }
  if (U) { const i = U.length; U[i] = u; U[i + 1] = v; if (U.length !== i + 2) U.length = i + 2; }
}

// A width along a sheet, 0 to 1 of its widest: `peak` where it is widest,
// `foot` its width where it starts, `tip` and `base` how fast it closes (under
// 1 blunt and rounded, over 1 drawn out to a point).
function handOutline(peak, foot, tip, base) {
  return (x) => x < peak
    ? foot + (1 - foot) * Math.pow(Math.sin(Math.PI / 2 * x / peak), base == null ? 1 : base)
    : Math.pow(Math.max(0, Math.cos(Math.PI / 2 * (x - peak) / (1 - peak))), tip == null ? 0.8 : tip);
}

// A sheet: a petal, a sepal, a bract, a leaf's lobe. From `o` along `t`, its
// upper face toward `n`. sp: {len, wid, rows, cols, profile(x), bend (radians
// it has turned toward its upper face at x: a number pair [start, end] or a
// function), cup (radians its edges rise by; negative rolls them under),
// twist, wave {amp, k, ph} (a ruffle at the edge), col(x, u) -> [r, g, b(, a)],
// back(x, u) the colour of its under face where that differs,
// uv: 'leaf' | 'par' | [u0, u1] (a strip of the fuzz texture)}.
// Returns where it ends: {at, dir, up}.
function handSheet(part, o, t, n, sp) {
  const rows = Math.max(1, sp.rows | 0), cols = Math.max(1, sp.cols | 0);
  t = _hdUnit(t);
  let s = _hdCross(n, t);
  s = _hdLen(s) < 1e-6 ? _hdPerp(t) : _hdUnit(s);
  const m = _hdCross(t, s);
  const fn = (v, d) => (typeof v === 'function' ? v : () => (v == null ? d : v));
  const bend = Array.isArray(sp.bend)
    ? (x) => sp.bend[0] + (sp.bend[1] - sp.bend[0]) * x : fn(sp.bend, 0);
  const cup = fn(sp.cup, 0), twist = fn(sp.twist, 0);
  const prof = sp.profile || handOutline(0.5, 0, 0.8, 0.8);
  const base = part.pos.length / 3, seg = sp.len / rows, uv = sp.uv, strip = Array.isArray(uv), wave = sp.wave;
  const dirAt = (x) => { const a = bend(x); return _hdAdd(_hdMul(t, Math.cos(a)), _hdMul(m, Math.sin(a))); };
  let c = o.slice(), d = dirAt(0), up = m, sd = s;
  for (let i = 0; i <= rows; i++) {
    const x = i / rows;
    if (i) c = _hdAdd(c, _hdMul(dirAt(x - 0.5 / rows), seg));
    const a = bend(x), tw = twist(x), ct = Math.cos(tw), st = Math.sin(tw);
    d = dirAt(x);
    const flat = _hdAdd(_hdMul(t, -Math.sin(a)), _hdMul(m, Math.cos(a)));
    sd = _hdAdd(_hdMul(s, ct), _hdMul(flat, st));
    up = _hdSub(_hdMul(flat, ct), _hdMul(s, st));
    const w = sp.wid * 0.5 * prof(x), ph = cup(x), curved = Math.abs(ph) > 1e-4;
    for (let j = 0; j <= cols; j++) {
      const u = -1 + 2 * j / cols;
      let across = w * u, rise = 0;
      if (curved) { across = w * Math.sin(u * ph) / ph; rise = w * (1 - Math.cos(u * ph)) / ph; }
      if (wave) {
        rise += wave.amp * w * Math.pow(Math.abs(u), 1.5)
          * Math.sin(6.2832 * wave.k * x + (wave.ph || 0) + u * 0.9);
      }
      _hdPoint(part, c[0] + (sd[0] * across + up[0] * rise), c[1] + (sd[1] * across + up[1] * rise), c[2] + (sd[2] * across + up[2] * rise),
               sp.col(x, u), strip ? uv[0] + (uv[1] - uv[0]) * (u * 0.5 + 0.5) : u, uv === 'par' ? 2 + x : x, sp.back ? sp.back(x, u) : null);
    }
  }
  for (let i = 0; i < rows; i++) {
    for (let j = 0; j < cols; j++) {
      const a = base + i * (cols + 1) + j, b = a + 1, e = a + cols + 1, f = e + 1;
      part.idx.push(a, e, b, b, e, f);
    }
  }
  return { at: c, dir: d, up: up };
}

// A simple leaf: a stalk and one blade, from `at` along `dir`, its upper face
// to `up`. o: {len, wid, stalk, peak (where it is widest), foot, tip (over 1
// drawn to a point), teeth (a side, drawn on the whole plant only), rise and
// droop (radians it lifts from its stalk and hangs at its tip), fold, wave,
// veins ('leaf' net-veined, 'par' along it), shade (a number, or a tint [r, g, b]), rows, cols}.
function handLeaf(B, at, dir, up, o) {
  const sh = Array.isArray(o.shade) ? o.shade : [0, 1, 2].fill(o.shade == null ? 1 : o.shade);
  let from = at, d = dir, u = up;
  if (o.stalk > 0) {
    const e = handSheet(B.leaf, at, dir, up, {
      len: o.stalk, wid: Math.max(0.0012, o.wid * 0.08), rows: 1, cols: 1, profile: () => 1,
      uv: 'par', col: () => [sh[0] * 0.84, sh[1] * 0.88, sh[2] * 0.76] });
    from = e.at; d = e.dir; u = e.up;
  }
  const teeth = B.whole() && o.teeth ? Math.round(o.teeth) : 0;
  const rows = teeth ? Math.max(B.n(o.rows || 8, 2), 2 * teeth) : B.n(o.rows || 8, 2);
  const out = handOutline(o.peak || 0.35, o.foot == null ? 0.15 : o.foot, o.tip == null ? 1.2 : o.tip, 0.85);
  return handSheet(B.leaf, from, d, u, {
    len: o.len, wid: o.wid, rows: rows, cols: B.n(o.cols || 4, 1),
    profile: teeth ? (x) => out(x) * (1 + 0.075 * Math.cos(Math.PI * rows * x) * Math.min(1, x * 6)) : out,
    bend: [o.rise || 0, -(o.droop == null ? 0.4 : o.droop)], cup: o.fold == null ? 0.35 : o.fold,
    twist: o.twist ? (x) => o.twist * x : 0, wave: o.wave, uv: o.veins || 'leaf',
    col: (x, w) => { const v = 0.9 + 0.12 * x; return [sh[0] * v * 0.97, sh[1] * v, sh[2] * v * 0.9]; } });
}

// A leaflet whose veins are sunk and whose blade rises between them (the
// brambles', V4.58, the raspberry's, V4.70): from `at` along `dir`, its face to
// `up`, a vein straight to each main tooth, the blade folded along every vein,
// a valley on the vein and a ridge between two. 01c-leaves.js draws a leaf's
// veins from where each vertex says it is on the blade, so each row says what
// puts the drawn vein in its valley. L, the species' numbers: {veins (a side),
// wide (of its length), peak, foot, tip, bite (how deep its teeth), slant (how
// far a vein leans forward), pleat (how deep the folds), hang: [least, more]
// (how far its end hangs), asym, edge (its margin's tint)}. o: {len, side (-1
// and 1 for a side leaflet, the broader on its outer half), shade (a number,
// or a tint [r, g, b]), flat (withered, on the ground), rnd, fine (4: a small
// tooth between each two; 2: none), light (rows on the light plant)}.
function handPleat(B, at, dir, up, L, o) {
  const part = B.leaf, side = _hdUnit(_hdCross(up, dir)), base = part.pos.length / 3, fine = o.fine || 4, rnd = o.rnd;
  const rows = B.n(fine * L.veins, o.light || 3), out = handOutline(L.peak, L.foot, L.tip, 0.9), hw = o.len * L.wide * 0.5;
  const droop = o.flat ? 0 : L.hang[0] + L.hang[1] * rnd(), fold = o.flat ? 0.05 : 0.12 + 0.13 * rnd(), rise = o.flat ? 0.1 : 0.14;
  const per = fine * (typeof LEAF_VEINS !== 'undefined' ? LEAF_VEINS : 6.5), hue = Array.isArray(o.shade) ? o.shade : [o.shade, o.shade, o.shade];
  for (let i = 0; i <= rows; i++) {
    // -1: a vein and its tooth; 1: half way to the next; 0: the notches beside a small tooth.
    const x = i / rows, ph = i % fine, fan = !B.whole() ? 0 : 2 * ph === fine ? -1 : ph === 0 ? 1 : 0;
    const tooth = !B.whole() || !i || i === rows ? 1 : fan < 0 ? 1 + L.bite : fan > 0 && fine > 2 ? 1 + L.bite * 0.3 : 1 - L.bite * 0.7;
    const v = (0.9 + 0.12 * x) * (1 + 0.07 * fan);
    for (let j = -1; j <= 1; j++) {
      const a = Math.abs(j), w = hw * out(x) * tooth * (1 + L.asym * o.side * j), X = x * o.len + L.slant * a * w, xn = X / o.len;
      const Z = (fold + fan * L.pleat) * a * w + o.len * (rise * xn - droop * xn * xn), tint = a ? L.edge : [1, 1, 1];
      _hdVert(part, _hdAdd(at, _hdAdd(_hdMul(dir, X), _hdAdd(_hdMul(side, j * w), _hdMul(up, Z)))),
              [hue[0] * v * 0.97 * tint[0], hue[1] * v * tint[1], hue[2] * v * 0.9 * tint[2]], j, (B.whole() ? i / per : x * 0.8) + 0.38 * a);
    }
  }
  for (let i = 0; i < rows; i++) {
    for (let j = 0; j < 2; j++) {
      const a = base + i * 3 + j, b = a + 1, e = a + 3, f = e + 1;
      part.idx.push(a, e, b, b, e, f);
    }
  }
}

// Leaves up a stem. o: {n (nodes), from and to (how far along `pts` the first
// and last stand), per (leaves a node: 1 alone, 2 a pair, more a whorl), turn
// (radians from one node to the next: the golden angle for single leaves, a
// quarter turn for pairs, where it does not say), lean (radians off the stem,
// a number or a function of how far up), and either leaf(k, i) giving
// handLeaf's options for the leaf at height k, or draw(B, at, dir, up, k) to
// draw its own}.
function handLeaves(B, pts, o, rnd) {
  const per = o.per || 1, spin = rnd() * 6.283;
  const turn = o.turn == null ? (per === 1 ? 2.39996 : Math.PI / per) : o.turn;
  for (let j = 0; j < o.n; j++) {
    const k = o.from + (o.to - o.from) * (o.n > 1 ? j / (o.n - 1) : 0), q = handAlong(pts, k);
    const lean = typeof o.lean === 'function' ? o.lean(k) : (o.lean == null ? 1.0 : o.lean);
    for (let i = 0; i < per; i++) {
      const f = handRing(q.dir, spin + j * turn + i * 6.2832 / per + (rnd() - 0.5) * 0.25, lean + (rnd() - 0.5) * 0.2);
      if (o.draw) o.draw(B, q.at, f.t, f.n, k);
      else handLeaf(B, q.at, f.t, f.n, o.leaf(k, i));
    }
  }
}

// A line that turns as it goes: from `o` along `d0`, facing `d1` by its end,
// `len` long in `n` steps. `ease` over 1 keeps it straight and turns it late
// (a nodding stalk); under 1 turns it early.
function handPath(o, d0, d1, len, n, ease) {
  const pts = [o.slice()];
  let c = o.slice();
  for (let i = 0; i < n; i++) {
    const x = Math.pow((i + 0.5) / n, ease || 1);
    c = _hdAdd(c, _hdMul(_hdUnit(_hdLerp(d0, d1, x)), len / n));
    pts.push(c);
  }
  return pts;
}
// The point `k` (0 to 1) of the way along a line, and the way it heads there.
function handAlong(pts, k) {
  const f = Math.max(0, Math.min(1, k)) * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(f));
  return { at: _hdLerp(pts[i], pts[i + 1], f - i), dir: _hdUnit(_hdSub(pts[i + 1], pts[i])) };
}

// Hair standing off a line (a stem's coat seen against the light): a ribbon
// from `pts` out along `out` (a unit vector, or a function of how far along),
// `wide` across (a number, or a function of how far along) and swept `lean` of
// that toward the line's end. `strip` is the
// run of the silk it shows, mirrored from one step to the next so it never
// tears. Into the pen's `fuzz`.
function handFringe(part, pts, out, wide, col, strip, lean) {
  const n = pts.length, base = part.pos.length / 3;
  const of = typeof out === 'function' ? out : () => out;
  const cf = typeof col === 'function' ? col : () => col;
  for (let i = 0; i < n; i++) {
    const k = i / (n - 1), c = cf(k), u = strip[i % 2], far = typeof wide === 'function' ? wide(k) : wide;
    const tg = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]));
    _hdVert(part, pts[i], c, u, 0);
    _hdVert(part, _hdAdd(pts[i], _hdAdd(_hdMul(of(k), far), _hdMul(tg, far * (lean || 0)))), c, u, 1);
  }
  for (let i = 0; i < n - 1; i++) {
    const a = base + i * 2;
    part.idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3);
  }
}

// A tube round a line: a stem, a stalk, a style. `rad` and `col` are numbers
// or functions of how far along (0 to 1); `cap` closes its end to a point.
function handTube(part, pts, rad, sides, col, cap) {
  const n = pts.length, base = part.pos.length / 3;
  const r = typeof rad === 'function' ? rad : () => rad;
  const cf = typeof col === 'function' ? col : () => col;
  let nrm = null, tg = [0, 1, 0];
  for (let i = 0; i < n; i++) {
    tg = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]));
    nrm = nrm ? _hdUnit(_hdSub(nrm, _hdMul(tg, _hdDot(nrm, tg)))) : _hdPerp(tg);
    const bn = _hdCross(tg, nrm), k = i / (n - 1), rr = r(k), c = cf(k), at = pts[i];
    for (let j = 0; j < sides; j++) {
      const an = j / sides * 6.2832, x = Math.cos(an) * rr, y = Math.sin(an) * rr;
      _hdPoint(part, at[0] + (nrm[0] * x + bn[0] * y), at[1] + (nrm[1] * x + bn[1] * y), at[2] + (nrm[2] * x + bn[2] * y), c, 9, 0);
    }
  }
  for (let i = 0; i < n - 1; i++) {
    for (let j = 0; j < sides; j++) {
      const a = base + i * sides + j, b = base + i * sides + (j + 1) % sides;
      part.idx.push(a, b, a + sides, b, b + sides, a + sides);
    }
  }
  if (cap) {
    const tip = part.pos.length / 3, last = base + (n - 1) * sides;
    _hdVert(part, _hdAdd(pts[n - 1], _hdMul(tg, r(1) * cap)), cf(1), 9, 0);
    for (let j = 0; j < sides; j++) part.idx.push(last + j, last + (j + 1) % sides, tip);
  }
}

// A turned shape: rings round `axis` from `o`. `prof` is [[along, radius], …]
// in metres (a radius of 0 closes an end); col(k, a) is a colour by how far
// along (0 to 1) and how far round (radians).
function handLathe(part, o, axis, prof, sides, col) {
  axis = _hdUnit(axis);
  const nrm = _hdPerp(axis), bn = _hdCross(axis, nrm), base = part.pos.length / 3, n = prof.length;
  for (let i = 0; i < n; i++) {
    const c = _hdAdd(o, _hdMul(axis, prof[i][0])), rr = prof[i][1];
    for (let j = 0; j < sides; j++) {
      const an = j / sides * 6.2832, x = Math.cos(an) * rr, y = Math.sin(an) * rr;
      _hdPoint(part, c[0] + (nrm[0] * x + bn[0] * y), c[1] + (nrm[1] * x + bn[1] * y), c[2] + (nrm[2] * x + bn[2] * y), col(i / (n - 1), an), 9, 0);
    }
  }
  for (let i = 0; i < n - 1; i++) {
    for (let j = 0; j < sides; j++) {
      const a = base + i * sides + j, b = base + i * sides + (j + 1) % sides;
      part.idx.push(a, b, a + sides, b, b + sides, a + sides);
    }
  }
}
// The profile of an egg `len` long and `rad` at its widest, in `n` rings:
// `skew` under 1 puts the widest part nearer its foot, `p` under 1 makes it
// blunter at both ends.
function handEgg(len, rad, n, skew, p) {
  const out = [];
  for (let i = 0; i <= n; i++) {
    const v = i / n;
    out.push([len * v, rad * Math.pow(Math.sin(Math.PI * Math.pow(v, skew || 1)), p || 1)]);
  }
  return out;
}

// ── small things, by the hundred (V4.71: the willows' until the other catkins wanted them) ──

// Two triangles, a point at each end and widest `belly` of the way along.
function handKite(part, p, t, side, len, wid, belly, c0, c1) {
  const at = part.pos.length / 3, m = _hdAdd(p, _hdMul(t, len * belly)), h = _hdMul(side, wid / 2);
  _hdVert(part, p, c0, 9, 0); _hdVert(part, _hdAdd(m, h), c0, 9, 0);
  _hdVert(part, _hdAdd(p, _hdMul(t, len)), c1, 9, 0); _hdVert(part, _hdSub(m, h), c0, 9, 0);
  part.idx.push(at, at + 1, at + 2, at, at + 2, at + 3);
}

// One triangle, `wid` across at one end and a point at the other: `out` 1
// widens away from its foot (a thread, with its anther), 0 narrows to its tip
// (a seed case as the lighter build draws it).
function handSliver(part, p, t, side, len, wid, out, c0, c1) {
  const at = part.pos.length / 3, end = _hdAdd(p, _hdMul(t, len)), h = _hdMul(side, wid / 2), w = out ? end : p, q = out ? p : end;
  _hdVert(part, q, out ? c0 : c1, 9, 0); _hdVert(part, _hdAdd(w, h), out ? c1 : c0, 9, 0); _hdVert(part, _hdSub(w, h), out ? c1 : c0, 9, 0);
  part.idx.push(at, at + 1, at + 2);
}

// A flower's face in one piece, for heads a few millimetres across: `n` points
// about its middle at `c`, their ends and the notches between them each [how far
// out, how far up `ax`]. With no notches it is a cone or a dome of `n` sides.
// `vary`: how unlike in length its points are, a share.
function handStar(part, c, ax, turn, n, tip, notch, c0, c1, vary) {
  const u = _hdPerp(ax), v = _hdCross(ax, u), at = part.pos.length / 3, m = notch ? 2 * n : n;
  _hdVert(part, c, c0, 9, 0);
  for (let j = 0; j < m; j++) {
    const a = turn + j / m * 6.2832, q = notch && j % 2 ? notch : tip, r = q[0] * (vary && q === tip ? 1 + vary * Math.sin(j * 5.3 + turn * 7) : 1);
    _hdVert(part, _hdAdd(c, _hdAdd(_hdMul(ax, q[1]), _hdAdd(_hdMul(u, Math.cos(a) * r), _hdMul(v, Math.sin(a) * r)))), q === tip ? c1 : c0, 9, 0);
  }
  for (let j = 0; j < m; j++) part.idx.push(at, at + 1 + j, at + 1 + (j + 1) % m);
}

// The hair of a stem or a stalk, each one a sliver that stands off it, all round and all along (V5.47, F570): hair
// painted on a strip (`handFringe`) is two rows of white dashes beside a stem. `rad`: how thick the stem is by how far
// along. o: {per (to a metre of stem), len (m), wid (at its foot), lean (radians off the stem: 1.5 is straight out,
// 0.1 lies up it), c0 and c1 (at its foot and its point: mostly the stem's own colour, or it is a white dash again), spin}.
function handHairs(part, pts, rad, o) {
  let far = 0;
  for (let i = 1; i < pts.length; i++) far += _hdLen(_hdSub(pts[i], pts[i - 1]));
  for (let j = 0, n = Math.round(far * o.per); j < n; j++) {
    const k = (j + (j * 0.618034) % 1) / n, q = handAlong(pts, k), f = handRing(q.dir, j * 2.39996 + (o.spin || 0), o.lean + 0.15 * ((j * 0.755) % 1));
    handSliver(part, _hdAdd(q.at, _hdMul(f.r, 0.9 * rad(k))), f.t, _hdCross(f.t, f.n), o.len * (0.6 + 0.8 * ((j * 0.57) % 1)), o.wid, 0, o.c0, o.c1);
  }
}

// One seed case in the round: a point at its foot, fat `belly` of the way
// along, drawn out to a long beak.
function handPod(part, p, t, len, rad, belly, c0, c1, c2) {
  const n = _hdPerp(t), b = _hdCross(t, n), at = part.pos.length / 3, sides = 3;
  _hdVert(part, p, c0, 9, 0);
  for (let j = 0; j < sides; j++) {
    const a = j / sides * 6.2832;
    _hdVert(part, _hdAdd(p, _hdAdd(_hdMul(t, len * belly), _hdAdd(_hdMul(n, Math.cos(a) * rad), _hdMul(b, Math.sin(a) * rad)))), c1, 9, 0);
  }
  _hdVert(part, _hdAdd(p, _hdMul(t, len)), c2, 9, 0);
  for (let j = 0; j < sides; j++) {
    const a = at + 1 + j, d = at + 1 + (j + 1) % sides;
    part.idx.push(at, d, a, a, d, at + 1 + sides);
  }
}

// Two ribbons crossed along a line, their edges in and out by turns: a string
// of flowers or of beads as the lighter build draws it, ragged from every side.
function handFrill(part, line, rad, rows, col) {
  for (const turn of [0, 1]) {
    const at = part.pos.length / 3;
    let d = null;
    for (let i = 0; i <= rows; i++) {
      const k = i / rows, q = handAlong(line, k), w = rad(k) * (i % 2 ? 1 : 0.5);
      d = d ? _hdUnit(_hdSub(d, _hdMul(q.dir, _hdDot(d, q.dir)))) : _hdPerp(q.dir);
      const u = turn ? _hdCross(q.dir, d) : d;
      for (const e of [-1, 1]) _hdVert(part, _hdAdd(q.at, _hdMul(u, w * e)), col(k, i % 2, e), 9, 0);
    }
    for (let i = 0; i < rows; i++) { const a = at + 2 * i; part.idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }
}

// ── hair ────────────────────────────────────────────────────────────────────
// One painted sheet, four strips, read as a cut-out. **Silk**: hairs rising
// close together from the foot of the card, each to its own length, leaning a
// little (a stalk's coat seen edge on, where only a narrow run shows).
// **Coat**: the same, a quarter as many and longer (the hair lying on a
// sepal's back, where the whole strip covers the whole sheet and the colour
// under it must show through). A **tuft**: hairs fanning from one point at
// the foot (a seed's parachute). A **plume**: a narrow strip, a shaft with
// short barbs leaving it to both sides and sweeping up (a feathered style,
// drawn 3 or 4 mm wide). A hair is two or three texels wide so it survives
// being drawn small.
const HAND_SILK = [0.006, 0.296], HAND_COAT = [0.310, 0.600], HAND_TUFT = [0.614, 0.874],
      HAND_PLUME = [0.900, 0.990];
let _HAND_FUZZ = null;
function handFuzzTexture() {
  if (_HAND_FUZZ) return _HAND_FUZZ;
  const W = 1024, S = 512, cv = document.createElement('canvas');
  cv.width = W; cv.height = S;
  const g = cv.getContext('2d'), rnd = mulberry32(977);
  g.fillStyle = '#000'; g.fillRect(0, 0, W, S);
  g.strokeStyle = '#fff'; g.lineCap = 'round';
  const within = (strip, draw) => {
    const x0 = strip[0] * W, x1 = strip[1] * W;
    g.save(); g.beginPath(); g.rect(x0, 0, x1 - x0, S); g.clip();
    draw(x0, x1);
    g.restore();
  };
  const hairs = (count, lean, least) => (x0, x1) => {
    for (let i = 0; i < count; i++) {
      const x = x0 + 4 + rnd() * (x1 - x0 - 8), dx = (rnd() - 0.5) * lean;
      const len = S * (least + (1 - least) * rnd());
      g.lineWidth = 1.5 + rnd() * 1.6;
      g.beginPath(); g.moveTo(x, S);
      g.quadraticCurveTo(x + dx * 0.25, S - len * 0.55, x + dx, S - len);
      g.stroke();
    }
  };
  within(HAND_SILK, hairs(110, 56, 0.4));
  within(HAND_COAT, hairs(32, 70, 0.55));
  within(HAND_TUFT, (x0, x1) => {
    const cx = (x0 + x1) / 2, half = (x1 - x0) / 2 - 4;
    for (let i = 0; i < 46; i++) {
      const a = (rnd() - 0.5) * 2.3, len = S * (0.6 + 0.38 * rnd());
      g.lineWidth = 1.6 + rnd() * 1.4;
      g.beginPath(); g.moveTo(cx, S);
      g.lineTo(cx + Math.max(-half, Math.min(half, Math.sin(a) * len * 0.5)), S - Math.cos(a) * len);
      g.stroke();
    }
  });
  within(HAND_PLUME, (x0, x1) => {
    const cx = (x0 + x1) / 2, half = (x1 - x0) / 2 - 3;
    g.lineWidth = 5; g.beginPath(); g.moveTo(cx, S); g.lineTo(cx, 0); g.stroke();
    for (let i = 0; i < 64; i++) {
      const y = S - 6 - (S - 14) * (i / 64), side = i % 2 ? 1 : -1;
      const len = half * (0.55 + 0.45 * rnd()) * (0.6 + 0.4 * Math.sin(Math.PI * Math.min(1, (S - y) / S + 0.1)));
      g.lineWidth = 2 + rnd() * 0.8;
      g.beginPath(); g.moveTo(cx, y); g.lineTo(cx + side * len, y - len * 0.75);
      g.stroke();
    }
  });
  const t = new THREE.CanvasTexture(cv);
  t.minFilter = THREE.LinearFilter; t.magFilter = THREE.LinearFilter;
  t.generateMipmaps = false;         // a hair averaged away is a card with nothing on it
  _HAND_FUZZ = t;
  return t;
}
// A run of a strip: `w` of its width, starting `at` of the way across what is left.
function handRun(strip, w, at) {
  const span = strip[1] - strip[0], u0 = strip[0] + span * (1 - w) * Math.max(0, Math.min(1, at));
  return [u0, u0 + span * w];
}

// ── materials ───────────────────────────────────────────────────────────────
// Light through a vertex by its own share (the colour's fourth number): a
// petal glows from behind, a stem does not. 01c-leaves.js's applyLeafLight,
// with the share read per vertex.
function _hdLight(shader) {
  shader.vertexShader = 'attribute float aDeep;\nvarying float vHandT, vHandDeep;\n' + shader.vertexShader.replace(
    '#include <color_vertex>',
    ['#include <color_vertex>',
     'vHandT = 0.0; vHandDeep = aDeep;',
     '#ifdef USE_COLOR_ALPHA',
     '  vHandT = color.a; vColor.a = 1.0;',
     '#endif'].join('\n'));
  shader.fragmentShader = 'varying float vHandT, vHandDeep;\n' + HAND_PASS + shader.fragmentShader.replace(
    '#include <lights_physical_pars_fragment>',
    ['#include <lights_physical_pars_fragment>',
     'void RE_Direct_Hand( const in IncidentLight directLight, const in vec3 geometryPosition,',
     '    const in vec3 geometryNormal, const in vec3 geometryViewDir,',
     '    const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material,',
     '    inout ReflectedLight reflectedLight ) {',
     '  RE_Direct_Physical( directLight, geometryPosition, geometryNormal, geometryViewDir,',
     '                      geometryClearcoatNormal, material, reflectedLight );',
     '  float dotNLb = saturate( dot( - geometryNormal, directLight.direction ) );',
     '  reflectedLight.directDiffuse += vHandT * dotNLb * directLight.color',
     '                                  * BRDF_Lambert( material.diffuseColor );',
     '}',
     '#undef RE_Direct',
     '#define RE_Direct RE_Direct_Hand'].join('\n'),
  ).replace(
    '#include <lights_fragment_begin>',
    ['#include <lights_fragment_begin>',
     '#if defined( RE_IndirectDiffuse ) && ( NUM_HEMI_LIGHTS > 0 )',
     '  irradiance += vHandT * getHemisphereLightIrradiance( hemisphereLights[ 0 ],',
     '                                                       - geometryNormal );',
     '#endif'].join('\n'),
  ).replace('#include <aomap_fragment>', '#include <aomap_fragment>\nvec3 hdLeft = hdPass( diffuseColor.rgb, vHandT, vHandDeep );\n'
    + 'reflectedLight.indirectDiffuse *= hdLeft;\nreflectedLight.directDiffuse *= mix( vec3( 1.0 ), hdLeft, ' + BAKE_ON_SUN.toFixed(3) + ' );');
}

// A sheet's under face in its own colour (`aBack`): a crocus's sepal is pale
// inside and violet outside, and it is one sheet.
function _hdBack(shader) {
  shader.vertexShader = 'attribute vec3 aBack;\nvarying vec3 vHandBack;\n' + shader.vertexShader.replace(
    '#include <color_vertex>',
    ['#include <color_vertex>',
     'vHandBack = aBack;',
     '#ifdef USE_INSTANCING_COLOR',
     '  vHandBack *= instanceColor.xyz;',
     '#endif'].join('\n'));
  shader.fragmentShader = 'varying vec3 vHandBack;\n' + shader.fragmentShader.replace(
    '#include <color_fragment>',
    '#include <color_fragment>\nif ( ! gl_FrontFacing ) diffuseColor.rgb = diffuse * vHandBack;');
}

const _HAND_MATS = {};
// `host` (V4.57): the same material for a part that sits on a tree or a shrub
// (22k-woodyparts.js): it is moved as the point of that plant it sits on is,
// in place of a sway of its own (01b-surface.js applyWindShader), and its
// geometry carries that plant and that point (`aHost`, `aAt`).
// `how` (V4.70), a model's own word on two things: `under`, [a colour, how much
// of it], what lies over its leaves' under faces (a raspberry's white felt: so
// much of the felt and the rest the leaf's own colour, which goes on turning
// with the season under it), and `wind`, how far it gives to the wind where it
// is stiffer than a herb.
function handMaterial(kind, surf, host, how) {
  const under = kind === 'leaf' && how && how.under, wind = (how && how.wind) || HAND_WIND, afloat = !!(how && how.afloat);      // (what floats is no darker inside: 15ib-handdepth.js)
  const own = (under ? '|u' + under.join(',') : '') + (wind !== HAND_WIND ? '|w' + wind : '') + (afloat ? '|f' : '');
  const key = kind + '|' + (kind === 'leaf' ? surf || 'matte' : '') + (host ? '|host' : '') + own;
  if (_HAND_MATS[key]) return _HAND_MATS[key];
  let mat;
  if (kind === 'leaf') {
    mat = plantMaterial(Object.assign({}, MAT_PRESETS.herbLeaf, {
      vertexColors: true, detail: '', skin: surf || 'matte', roughness: (LEAF_SKIN[surf] || LEAF_SKIN.matte).rough, wind: wind,
      translucency: LEAF_TRANSLUCENCY.herbLeaf, relief: true, bare: afloat ? 1 : LEAF_BARE, host: !!host, nods: true }));
  } else {
    mat = plantMaterial({ roughness: kind === 'fuzz' ? 0.72 : 0.5, vertexColors: true,
                          doubleSide: true, wind: wind, host: !!host, nods: true });
    if (kind === 'fuzz') { mat.alphaMap = handFuzzTexture(); mat.alphaTest = 0.3; }
  }
  const inner = mat.onBeforeCompile, innerKey = mat.customProgramCacheKey;
  mat.onBeforeCompile = (shader) => {
    if (inner) inner(shader);
    // The light plant, where the whole one is drawn in its place.
    shader.vertexShader = 'attribute float aGone;\n' + shader.vertexShader.replace(
      '#include <begin_vertex>', '#include <begin_vertex>\ntransformed *= 1.0 - aGone;');
    if (kind !== 'leaf') { _hdLight(shader); _hdBack(shader); }
    if (!host && typeof handCrowdLit === 'function') handCrowdLit(shader, kind === 'leaf');
    if (kind === 'leaf') {                   // what lies over its under face, none of it on most: a number, so that they are all one program
      shader.uniforms.uHandUnder = { value: under ? handRgb(under[0]).map((c) => Number(c.toFixed(4))).concat(Number(under[1].toFixed(3))) : [0, 0, 0, 0] };
      shader.fragmentShader = 'uniform vec4 uHandUnder;\n' + shader.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n'
        + 'if ( ! gl_FrontFacing ) diffuseColor.rgb = mix( diffuseColor.rgb, uHandUnder.rgb, uHandUnder.a );');
    }
  };
  mat.customProgramCacheKey = () => (innerKey ? innerKey.call(mat) : '') + '|hand-' + kind;
  _HAND_MATS[key] = mat;
  return mat;
}

// (A model's geometry, built once a kind, stage, variant and distance: 15id-handgeo.js.)
// What a scene's rebuild must not free (05-flowers.js disposeDesignGroup).
function handShared() {
  const cards = typeof handCardsShared === 'function' ? handCardsShared() : { geos: [], mats: [] };
  return { geos: handGeoShared().concat(cards.geos), mats: Object.values(_HAND_MATS).concat(cards.mats) };
}

// The model a plant is drawn by, or null: none made for it; Stylised, which
// is a diagram all the way down (01b-surface.js); or `by_rule` on the plant
// (V4.53), which only a probe and a picture tool set and build_scene never
// does. It has a made species drawn by the general layers: a test of those
// layers needs a subject that stays theirs, and a picture of "before" needs
// the plant as it was.
function handModelFor(p) {
  if (!p || p.by_rule || (typeof STYLISED !== 'undefined' && STYLISED)) return null;
  return HAND_MODELS[(p.species || '').toLowerCase()] || null;
}

// Where a month falls in a window of months that may run past December:
// 0 at its first month, 1 at its last, under 0 before it, over 1 after.
function handPhase(month, start, end) {
  if (!start) return -1;
  const span = (end - start + 12) % 12, at = (month - start + 12) % 12;
  if (at <= span) return span ? at / span : 0.5;
  return at - span <= (12 - span) / 2 ? 1 + (at - span) : -(12 - at);
}

// ── the layer ───────────────────────────────────────────────────────────────
// {group, items: [{b, i, x, y, z, leafCol, pigCol}], buckets, shown, at, last}
let _hand = null;
const _HD_WHITE = new THREE.Color(1, 1, 1);
const _hdM = new THREE.Matrix4(), _hdF = new THREE.Vector3();

// A light geometry of this mesh's own: the model's buffers, and which of its
// plants are drawn whole instead.
function _hdOwn(master, count, gone0, crowd) {
  const g = geoOwn(master);                                     // 15b-anchors.js
  const gone = new THREE.InstancedBufferAttribute(new Float32Array(count).fill(gone0 || 0), 1);
  gone.setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('aGone', gone);
  if (crowd) g.setAttribute('aCrowd', crowd);               // how hemmed in each is (15ib-handdepth.js)
  return g;
}

// How large a plant is drawn and which way it is turned: [across, tall, turn].
// A young one is the grown one smaller, flowers and all, never under six
// tenths; a herb coming up in spring (`rises`) is shorter more than narrower.
// (`canopy_m` is the circle that one which spreads has filled. It does so with shoots
// as large as itself, 15ie-patch.js: until V5.32 it grew taller for it.)
function _hdStand(p, mh, mw, rises) {
  const grown = Math.max(0.6, Math.min(1.25, Math.sqrt(
    Math.max(0.05, (+p.height_m || mh) / mh) * Math.max(0.05, (+p.canopy_m || mw) / (+p.patch ? p.spread_factor || 1 : 1) / mw))));
  const up = rises ? seasonUp(p) : 1, own = ownLook(p);                          // (01d-season.js)
  return [mh * grown * (0.55 + 0.45 * up) * own.wide, mh * grown * up * own.tall, (indHash(p) % 628) / 100];
}
// A plant's grown size, as its model is built to: [tall, across].
function _hdGrown(p) {
  return [Math.max(0.05, +p.mature_height_m || +p.height_m || 0.3), Math.max(0.1, +p.mature_canopy_m || +p.canopy_m || 0.3)];
}

// Where a plant stands: on the ground, or on the water it lives in, which in a
// pond is an opaque sheet above it (src/pond_habit.py). And it is not drawn at
// all once that is frozen: 23-pond.js's two rules for a plant of the water,
// for one that is made by hand (V4.75, the ivy-leaved duckweed the first).
function handFoot(p, x, y, terrain) {
  return terrainHeightAt(x, y, terrain) + ((p.drawn && p.drawn.water_m) || 0);
}
function handSunk(p, month) {
  const body = p.drawn && p.drawn.body;
  return (body === 'floating' || body === 'submerged') && diedBack(p, month);
}

// A shrub made whole (`woody` on its model, V4.70) is what a vine beside it
// climbs, as every other shrub is: told to 22-vines.js before the vines are
// built (04-quality.js), by its light plant and where that stands.
function noteHandHosts(list, month, terrain) {
  if (typeof noteVineHost !== 'function') return;
  for (const p of list || []) {
    const model = handModelFor(p);
    if (!model || !model.woody) continue;
    const [mh, mw] = _hdGrown(p), g = handGeometry(model, model.stage(p, month), indHash(p) % (model.variants || 2), 1, mh, mw);
    const [sxz, sy, turn] = _hdStand(p, mh, mw, false);
    noteVineHost(p, [g.leaf, g.pig], p.x, terrainHeightAt(p.x, p.y, terrain), -p.y, sxz, sy, turn);
  }
}

// How far over a soft vine's top goes to the shrub it holds (22-vines.js), or null.
function _hdHolds(p, tall, x, y, all, terrain) {
  return p.drawn && p.drawn.habit === 'climbing' && typeof vineLean === 'function'
    ? vineLean(p, tall, x, y, all, terrain) : null;
}
// One plant's matrix, leaning: its top `over` metres [x, z] from upright.
function _hdLean(mesh, i, over) {
  mesh.getMatrixAt(i, _hdM);
  _hdM.elements[4] += over[0]; _hdM.elements[6] += over[1];
  mesh.setMatrixAt(i, _hdM);
}

function handClimbs(p) { return !!p.drawn && p.drawn.habit === 'climbing'; }
function handLaid(p) {
  const q = Object.create(p);
  q.drawn = Object.assign({}, p.drawn, { habit: 'sprawling' });
  return q;
}

// The kinds of made plant in `list` this month: {model, stage, v, mh, mw, surf, plants}
// by key. One geometry each, one mesh, one sheet of pictures. (28g-ahead.js asks
// too, for a scene that is not built yet: `either`, for how its shrubs reach is not known.)
function handBuckets(list, month, all, terrain, either) {
  const by = new Map();
  if (either) list = list.concat(list.filter(handClimbs).map(handLaid));
  for (let p of list) {
    if (handSunk(p, month)) continue;
    const model = handModelFor(p);
    const [mh, mw] = _hdGrown(p);
    // A vine whose shrub is past its reach has nothing to hold, and lies down.
    if (!either && handClimbs(p) && !_hdHolds(p, _hdStand(p, mh, mw)[1], p.x, p.y, all, terrain)) p = handLaid(p);
    const stage = model.stage(p, month);
    const v = indHash(p) % (model.variants || 2);
    // Its leaves' surface is the catalogue's, and where that is blank what its photographs show (`skin`, on the model).
    const surf = p.leaf_surface ? leafSurfaceFor(p) : model.skin || 'matte';
    const key = [model.key, stage, v, mh.toFixed(2), mw.toFixed(2), surf].join('|');
    let b = by.get(key);
    if (!b) by.set(key, b = { model, stage, v, mh, mw, surf, plants: [] });
    b.plants.push(p);
  }
  return by;
}
// The leaf colour of this month its pictures are taken in: a plant's in full health.
function handSheetColour(b, month) {
  const tint = Object.create(b.plants[0]);
  tint.color = (b.model.leafAt && b.model.leafAt[b.stage]) || b.model.leaf || tint.color;
  tint.health = 1; tint.opacity = 1;
  return kindColor(tint, month);
}

function buildHandLayer(list, month, year, terrain, all) { atOnce(handLayerSteps(list, month, year, terrain, all)); }      // 04-quality.js
function* handLayerSteps(list, month, year, terrain, all) {
  _hand = null;
  if (!list || !list.length) return;
  const by = handBuckets(list, month, all, terrain);
  const H = { group: plantsGroup, items: [], buckets: [], shown: new Set(), at: [], last: -1e9 };
  const crowd = typeof handCrowds === 'function' ? handCrowds(all, month, patchThick) : null;
  const feet = patchFeet(all), casts = patchCasts(all), nth = new Map(all.map((p, i) => [p, i]));
  for (const b of by.values()) {
    yield;
    const far = handGeometry(b.model, b.stage, b.v, 1, b.mh, b.mw);
    const bodies = patchBodies(b.plants, year, feet), total = bodies.length;
    b.count = total; b.far = {}; b.near = b.ref = b.card = null; b.from = H.items.length;
    b.crowd = crowd && !b.model.afloat ? new THREE.InstancedBufferAttribute(new Float32Array(2 * total), 2) : null;
    for (const part of HAND_PARTS) {
      if (!far[part]) continue;
      const mesh = instancedMesh(_hdOwn(far[part], total, 0, b.crowd), total, handMaterial(part, b.surf, false, b.model),
                                 part !== 'fuzz');
      mesh.userData.part = 'hand_' + part; mesh.renderOrder = handOrder(part);
      b.far[part] = mesh;
      b.ref = b.ref || mesh;
    }
    if (!b.ref) continue;
    const names = new Array(total), ids = new Array(total), own = new Int32Array(total), shoot = new Int8Array(total);
    const rises = !!(b.model.rises && b.model.rises[b.stage]);
    const each = b.plants.map((p) => {
      const as = Object.create(p);
      as.color = (b.model.leafAt && b.model.leafAt[b.stage]) || b.model.leaf || p.color;
      return { stand: _hdStand(p, b.mh, b.mw, rises), leafCol: bodyColor(as, month), pigCol: ownTone(p, fadeColor(witherColor(_HD_WHITE, p.health), p.opacity)),
               at: nth.has(p) ? nth.get(p) : nth.get(Object.getPrototypeOf(p)) };                    // (one that is laid down is a copy)
    });
    for (let idx = 0; idx < total; idx++) {
      if (idx % 400 === 399) yield;
      const pl = bodies[idx], p = b.plants[pl.nth], { stand: [sxz, sy, rot0], leafCol, pigCol, at } = each[pl.nth];
      const m = pl.mul, x = p.x + pl.dx, wy = p.y + pl.dz;
      const gy = handFoot(p, x, wy, terrain);
      for (const part of HAND_PARTS) {
        if (b.far[part]) {
          setInst2(b.far[part], idx, x, gy, -wy, sxz * m, sy * m, sxz * m, rot0 + pl.turn,
                   part === 'leaf' ? leafCol : pigCol);
        }
      }
      if (b.crowd) b.crowd.setXY(idx, ...crowd(p, x, wy, sy * m));
      const over = _hdHolds(p, sy * m, x, wy, all, terrain);
      if (over) for (const mesh of Object.values(b.far)) _hdLean(mesh, idx, over);
      names[idx] = p.common_name || '';
      ids[idx] = p.plant_id; own[idx] = at; shoot[idx] = pl.k;
      H.items.push({ b, i: idx, x, y: gy + sy * m * 0.6, z: -wy, leafCol, pigCol });
    }
    const cast = bodies.filter((s) => s.k <= casts).length;
    for (const part of HAND_PARTS) {
      const mesh = b.far[part];
      if (!mesh) continue;
      mesh.instanceMatrix.needsUpdate = true;
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      Object.assign(mesh.userData, { pick: names, pickId: ids, own, shoot });
      if (cast < total) castsFirst(mesh, cast);
      plantsGroup.add(mesh);
    }
    H.buckets.push(b);
    // From a distance: pictures of the whole plant on a card (15ia-handcards.js handCardOn), in the leaf colour of this
    // month; or, in a month that stands without some of them yet, the light plant until they come (28o-late.js). What
    // floats has none: a card faces the eye, and half of it would be under the water.
    if (typeof lateSheet === 'function' && !b.model.afloat) lateSheet(H, b, handSheetColour(b, month));
  }
  if (H.items.length) _hand = H;
}

// The whole plants of one bucket: a pool of each part, filled by the step.
function _hdPool(H, b) {
  const near = handGeometry(b.model, b.stage, b.v, 2, b.mh, b.mw), pool = {};
  const cap = Math.min(b.count, HAND_NEAR.most), own = near.own || (near.own = {});
  if (b.crowd && !own.crowd) {              // kept with the model, as it is: a rebuild frees what is not (handShared)
    own.crowd = new THREE.InstancedBufferAttribute(new Float32Array(2 * HAND_NEAR.most), 2);
    for (const part of HAND_PARTS) if (near[part]) own[part] = _hdOwn(near[part], HAND_NEAR.most, 0, own.crowd);
  }
  for (const part of HAND_PARTS) {
    if (!near[part]) continue;
    const mesh = new THREE.InstancedMesh(own[part] || near[part], handMaterial(part, b.surf, false, b.model), cap);
    mesh.castShadow = false;               // the light one still casts for it
    mesh.receiveShadow = true;
    mesh.frustumCulled = false;            // its plants change under it
    mesh.count = 0;
    mesh.userData.part = 'hand_near'; mesh.renderOrder = handOrder(part);
    H.group.add(mesh);
    pool[part] = mesh;
  }
  pool.cap = cap; pool.used = 0; pool.crowd = own.crowd;
  return pool;
}

// From the loop, each frame (08-modes.js, typeof-guarded). Chooses every
// HAND_NEAR.every ms; between, only copies each whole plant's matrix from the
// light one it stands in for, so a leaning or growing plant goes with it.
// `still`: for a picture, every far plant shows its picture at once (15ia-handcards.js).
function stepHandModels(t, still) {
  const H = _hand;
  if (typeof HAND_CLOCK !== 'undefined') HAND_CLOCK.value = t / 1000;
  if (!H || H.group !== plantsGroup) { _hand = null; return; }
  const q = Math.max(0, Math.min(2, QUALITY));
  if (t - H.last >= HAND_NEAR.every) {
    const again = H.last < 0;              // it has just come to stand, and may have stood before (28k-kept.js): what its pools share with another month's is that one's
    H.last = t;
    const reach = HAND_NEAR.reach[q], e = camera.position, d2 = new Float32Array(H.items.length);
    camera.getWorldDirection(_hdF);
    for (let i = 0; i < H.items.length; i++) {
      const it = H.items[i], dx = it.x - e.x, dy = it.y - e.y, dz = it.z - e.z;
      const dd = dx * dx + dy * dy + dz * dz, along = dx * _hdF.x + dy * _hdF.y + dz * _hdF.z;
      d2[i] = along > 0 && along * along > HAND_NEAR.cone * dd ? dd : dd * HAND_NEAR.beside;
    }
    if (typeof handCardsTurn === 'function') handCardsTurn(H.buckets, e, t, still);
    const pick = reach > 0
      ? nearChoice(d2, H.shown, reach, HAND_NEAR.keep, H.items.length) : [];   // 15h-clusters.js
    const grown = still || typeof nearGrown !== 'function' ? () => true : nearGrown;       // 28m-near.js: not there yet, it stays its picture
    const order = [], now = new Set();
    let spent = 0;
    for (const b of H.buckets) if (b.near) b.near.used = 0;
    for (const i of pick) {
      const b = H.items[i].b;
      if (!grown(b)) continue;
      const cost = handGeometry(b.model, b.stage, b.v, 2, b.mh, b.mw).tris;
      if (order.length && spent + cost > HAND_NEAR.tris[q]) break;
      if (!b.near) b.near = _hdPool(H, b);
      if (b.near.used >= b.near.cap) continue;
      b.near.used++; spent += cost; order.push(i); now.add(i);
    }
    if (!still && reach > 0 && typeof nearRound === 'function') nearRound(H.items, reach);
    let same = !again && now.size === H.shown.size;
    if (same) for (const i of now) if (!H.shown.has(i)) { same = false; break; }
    if (!same) {
      const touched = new Set();
      const gone = (it, v) => {
        if (it.b.card) {                     // the light plant is drawn as nothing already
          it.b.card.geometry.attributes.aGone.setX(it.i, v); touched.add(it.b.card);
          return;
        }
        for (const part of HAND_PARTS) {
          const mesh = it.b.far[part];
          if (mesh) { mesh.geometry.attributes.aGone.setX(it.i, v); touched.add(mesh); }
        }
      };
      for (const i of H.shown) if (!now.has(i)) gone(H.items[i], 0);
      for (const b of H.buckets) {
        if (b.near) for (const part of HAND_PARTS) if (b.near[part]) b.near[part].count = 0;
      }
      H.at = [];
      for (const i of order) {
        const it = H.items[i], pool = it.b.near;
        let slot = 0;
        for (const part of HAND_PARTS) {
          if (!pool[part]) continue;
          slot = pool[part].count++;
          pool[part].setColorAt(slot, part === 'leaf' ? it.leafCol : it.pigCol);
        }
        if (pool.crowd && it.b.crowd) { pool.crowd.setXY(slot, it.b.crowd.getX(it.i), it.b.crowd.getY(it.i)); pool.crowd.needsUpdate = true; }
        H.at.push({ it, slot });
        if (!H.shown.has(i)) gone(it, 1);
      }
      for (const mesh of touched) mesh.geometry.attributes.aGone.needsUpdate = true;
      for (const b of H.buckets) {
        if (!b.near) continue;
        for (const mesh of HAND_PARTS.map((part) => b.near[part])) {
          if (mesh && (mesh.visible = mesh.count > 0) && mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
        }
      }
      H.shown = now;
    }
  }
  if (!H.at.length) return;
  for (const w of H.at) {
    w.it.b.ref.getMatrixAt(w.it.i, _hdM);
    for (const part of HAND_PARTS) {
      const pool = w.it.b.near[part];
      if (pool) { pool.setMatrixAt(w.slot, _hdM); pool.instanceMatrix.needsUpdate = true; }
    }
  }
}

// For a still and a probe: choose now, whatever the clock says.
function handNearNow() {
  if (_hand) { _hand.last = -1e9; stepHandModels(performance.now(), true); }
  return _hand ? { plants: _hand.items.length, whole: _hand.shown.size,
                   cards: _hand.buckets.reduce((n, b) => n + (b.card ? b.count : 0), 0) } : null;
}

if (typeof window !== 'undefined') {
  window.handModelFor = handModelFor;
  window.buildHandLayer = buildHandLayer;
  window.noteHandHosts = noteHandHosts;
  window.stepHandModels = stepHandModels;
  window.handNearNow = handNearNow;
  window.handShared = handShared;
}
if (typeof module !== 'undefined') {
  module.exports = { handPen, handSheet, handTube, handLathe, handPath, handAlong, handEgg, handFringe, handHairs,
                     handOutline, handPhase, handDir, handRun, handRing, handLeaf, handLeaves, handPleat, HAND_NEAR, HAND_MODELS };
}
