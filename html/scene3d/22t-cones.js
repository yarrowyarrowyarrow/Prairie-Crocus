// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The conifers' cones and berries, made by hand (V4.65, F369) ─────────────
//
// The owner, on the reference page, of the Jack Pine: *"I'm not sure if the
// model includes cones"*. It did not. The branches are 22g-conifers.js's; this
// is what stands on them (22k-woodyparts.js), from photographs by their
// iNaturalist ids:
//
// **The White Spruce**, *Picea glauca* (145774062, 145863430, 134085727): cones
// of 4 to 5 cm hang in crowds from the ends of its upper branches, this year's
// lime-green to pinkish tan and shut, last year's open, red-brown and smooth
// edged, both at once in summer: the new ones out toward the twig's end, as many
// of the old ones, or more, behind them. (The owner ticked the first build's
// *fruit*, which had one old one in five, and clicked #743835 for a cone.)
// **The Black Spruce**, *P. mariana*: half as
// long, egg-shaped, crowded in the club at its top, where they stay for years.
// No photograph here shows one near: their size is the flora's and their
// colours are estimates.
//
// **The Jack Pine**, *Pinus banksiana* (250013190, 625855329, 261133829,
// 157275056): 3 to 5 cm, pressed forward along the branch and curved, one or
// two together behind the newest shoot. New ones are tan, each scale a small
// shield with a dark line round it; they stay shut for years and turn grey;
// one that has opened is red-brown within and tan at the scales' ends.
//
// **The Tamarack**, *Larix laricina* (207140293, 28898, 341232490, 259498477):
// 1.2 to 1.8 cm, a dozen or so round scales, sitting up along the twig among
// the needles. Wine-red in spring; salmon with a crimson foot in summer;
// orange-brown and open like a cup in fall, and greyer on the bare twigs.
//
// **The Common Juniper**, *Juniperus communis* (326823075, 250494100,
// 267513931): berries of 6 to 9 mm set close along last year's twigs, no stalk
// to be seen, the ripe ones powder-blue and the green ones paler still, both
// at once since each takes two or three years. **The Creeping Juniper**,
// *J. horizontalis* (112894772): 5 to 7 mm, fewer, the palest blue.
//
// Four more in V5.16 (F402). **The Lodgepole Pine**, *Pinus contorta*
// (45880976, 13533051, 158180638): cones shorter and rounder than the Jack
// Pine's and turned back along the branch, two together, each shield with a
// prickle; pinkish tan and shut, grey with the years, dark brown when open. In
// May and June a crowd of yellow pollen cones, rosy at the tip, stands round the
// foot of each new shoot. **The Douglas Fir**, *Pseudotsuga menziesii*
// (622247803, 466058437, 482637536, 34300450): 6 to 8 cm, hanging, its thin
// round scales with a three-pointed slip standing out from under each; pale
// orange pollen cones under the twigs. **The Balsam Fir**, *Abies balsamea*
// (12031941): cones like small barrels standing upright on the highest limbs,
// purple-brown, banded by the thin edges of their broad scales, white with pitch
// at the top. They come apart on the tree in the fall, so there are none from
// October on. **The Rocky Mountain Juniper**, *Juniperus scopulorum* (171263625,
// 359531306): crowds of dusty blue berries, 5 to 7 mm. A juniper is one sex or
// the other; all three kinds are drawn with berries, as they were.
//
// Three in V5.39 (F585), planted in every street. **The Colorado Blue Spruce**,
// *Picea pungens* (105695054, 97183607, 2462663, 70831032): 7 to 10 cm, long,
// hanging from the top of the tree, their thin scales wavy at the edge, a pale
// pinkish tan, brown and grey with the years. **The Scots Pine**, *Pinus
// sylvestris* (121412824, 136508288): egg-shaped and turned back along the
// branch, a dull grey-tan while shut, dark maroon within when open, each scale
// pale at its end; a crowd of small yellow pollen cones in June. **The Siberian
// Larch**, *Larix sibirica* (90010595, 90010179, 119245545, 121048909): twice
// the Tamarack's and egg-shaped, some thirty broad round scales, tan at the
// summer's end, dark brown and crowding the bare tree for years after.
//
// **Through the year** by woodyYear. A cone stays on its tree for years and a
// juniper's berry takes two or three, so they are `lasting`: there in every
// month, and what changes is how old this year's are, said by how long it is
// since the months the tree flowers in where none are recorded for its fruit.
// The catalogue is not changed.
//
// Estimates, stated (P9): how many a twig carries and what share of twigs do;
// how small a tree bears none (`young`, a share of its grown height); how far
// up a spruce its cones begin (`over`).

const _WC_HUES = new Map();
function woodyHue(hex) {
  let c = _WC_HUES.get(hex);
  if (!c) _WC_HUES.set(hex, c = handRgb(hex));
  return c;
}

// A small round body of few triangles, from `o` along `ax`: `rings` rings of
// `sides` between its two poles.
function woodyBall(part, o, ax, len, rad, sides, rings, col) {
  const U = _hdPerp(ax), V = _hdCross(ax, U), at = part.pos.length / 3;
  _hdVert(part, o, col(0, 0), 9, 0);
  for (let i = 1; i <= rings; i++) {
    const k = i / (rings + 1), r = rad * Math.sqrt(1 - Math.pow(2 * k - 1, 2)) * (rings === 1 ? 1 : 1.06), c = _hdAdd(o, _hdMul(ax, len * k));
    for (let j = 0; j < sides; j++) {
      const a = (j + 0.5 * (i % 2)) / sides * 6.2832;
      _hdVert(part, _hdAdd(c, _hdAdd(_hdMul(U, Math.cos(a) * r), _hdMul(V, Math.sin(a) * r))), col(k, a), 9, 0);
    }
  }
  _hdVert(part, _hdAdd(o, _hdMul(ax, len)), col(1, 0), 9, 0);
  const end = at + 1 + rings * sides, ring = (i, j) => at + 1 + i * sides + j % sides;
  for (let j = 0; j < sides; j++) {
    part.idx.push(at, ring(0, j + 1), ring(0, j), end, ring(rings - 1, j), ring(rings - 1, j + 1));
    for (let i = 0; i < rings - 1; i++) part.idx.push(ring(i, j), ring(i, j + 1), ring(i + 1, j), ring(i, j + 1), ring(i + 1, j + 1), ring(i + 1, j));
  }
}

// A cone from `at` along `axis`: a core, and its scales over it in the
// spirals of 137.5 degrees, evenly over its face. `K`: len, rad (its widest),
// scales and few (how many, full and in the lighter build), skew and blunt (its
// outline, handEgg's), plate (a scale's length and width, by the size of the
// patch of cone it covers). `L`: open (how far a scale stands off the cone,
// radians), and its colours from a scale's foot to its edge. `bow`: the way its
// end turns. A scale is a rounded plate, dark where it goes under the next; or
// (`shield`), on a shut pine cone, a shield raised in the middle; `K.prickle`: a
// spine that long on it; `K.bract` {len, col, tip}: the three-pointed slip under
// each scale (a Douglas fir's); `K.pitch`: what runs white down one. A catkin is
// the same thing longer (22x-catkins.js, V4.71).
function woodyCone(B, at, axis, K, L, turn, size, bow, shield) {
  const P = B.pig, len = K.len * size * (L.small || 1), R = K.rad * size * (L.small || 1), n = B.n(K.scales, K.few), shut = shield && !L.open;
  const pts = handPath(at, axis, _hdUnit(bow ? _hdAdd(axis, bow) : axis), len, 5, 1);
  const wide = (k) => Math.pow(Math.max(0, Math.sin(Math.PI * Math.pow(0.05 + 0.95 * k, K.skew))), K.blunt), sums = [0];
  for (let i = 1; i <= 24; i++) sums.push(sums[i - 1] + wide((i - 0.5) / 24) / 24);
  const cell = Math.sqrt(6.2832 * R * len * sums[24] / n), foot = woodyHue(L.foot), face = woodyHue(L.face), edge = woodyHue(L.edge);
  handTube(P, pts, (k) => Math.max(0.0005, R * (shut ? 0.96 : L.open > 0.35 ? 0.45 : 0.8) * wide(k)), B.n(7, 4), handLit(foot, 0.1), 0.3);
  for (let i = 0; i < n; i++) {
    // Where up it: as many to a square millimetre at its waist as at its end.
    const s = (i + 0.5) / n * sums[24];
    let j = 1;
    while (sums[j] < s) j++;
    const k = (j - 1 + (s - sums[j - 1]) / (sums[j] - sums[j - 1])) / 24, q = handAlong(pts, k), rr = R * wide(k);
    const f = handRing(q.dir, turn + i * 2.39996, shut ? 0 : L.open * (0.8 + 0.4 * (1 - k))), side = _hdCross(q.dir, f.r), own = 0.86 + 0.28 * ((i * 0.618) % 1);
    const put = (p, c) => _hdVert(P, p, handLit(_hdMul(c, own), 0.12), 9, 0), b = P.pos.length / 3, o = _hdAdd(q.at, _hdMul(f.r, rr));
    if (shut) {
      const w = 0.66 * cell, h = 0.56 * cell;
      put(_hdAdd(o, _hdMul(f.r, 0.24 * cell)), edge);
      for (const [x, y] of [[0, h], [w, 0], [0, -h], [-w, 0]]) {
        // (Round the cone with it, so that its corners lie on the face and not off it.)
        put(_hdAdd(_hdAdd(o, _hdMul(q.dir, y)), _hdAdd(_hdMul(side, x), _hdMul(f.r, -0.3 * x * x / Math.max(rr, 0.002)))), foot);
      }
      for (let e = 0; e < 4; e++) P.idx.push(b, b + 1 + e, b + 1 + (e + 1) % 4);
      if (K.prickle && B.whole()) {
        const c = P.pos.length / 3, tip = _hdAdd(_hdAdd(o, _hdMul(f.r, 0.24 * cell + K.prickle * size)), _hdMul(q.dir, 0.5 * K.prickle * size));
        put(_hdAdd(_hdAdd(o, _hdMul(f.r, 0.2 * cell)), _hdMul(side, 0.09 * cell)), foot); put(tip, face); put(_hdAdd(_hdAdd(o, _hdMul(f.r, 0.2 * cell)), _hdMul(side, -0.09 * cell)), foot);
        P.idx.push(c, c + 1, c + 2);
      }
      continue;
    }
    const l = K.plate[0] * cell, w = K.plate[1] * cell / 2, out = _hdMul(f.n, -1);
    const a = _hdAdd(_hdAdd(q.at, _hdMul(f.r, rr * (L.open > 0.35 ? 0.42 : 0.86))), _hdMul(q.dir, -0.45 * l * Math.cos(L.open)));
    const on = (y, x, lift) => _hdAdd(_hdAdd(a, _hdMul(f.t, l * y)), _hdAdd(_hdMul(side, w * x), _hdMul(out, w * lift)));
    if (K.bract && k > 0.06) {
      // Out from under it, laid along the cone and standing a little off it: a strap with three points, the middle one long.
      const t = K.bract, c = P.pos.length / 3, u = _hdUnit(_hdAdd(f.t, _hdMul(f.r, 0.42))), h = t.len * size, z = _hdAdd(a, _hdMul(f.t, 0.62 * l)), hue = woodyHue(t.col), end = woodyHue(t.tip);
      const to = (y, x) => _hdAdd(_hdAdd(z, _hdMul(u, h * y)), _hdMul(side, h * x));
      put(to(0, 0.13), hue); put(to(0, -0.13), hue); put(to(1, 0), end);
      P.idx.push(c, c + 2, c + 1);
      if (B.whole()) { put(to(0.45, 0.12), hue); put(to(0.68, 0.26), end); put(to(0.45, -0.12), hue); put(to(0.68, -0.26), end); P.idx.push(c, c + 3, c + 4, c, c + 4, c + 2, c + 1, c + 2, c + 6, c + 1, c + 6, c + 5); }
    }
    const drip = K.pitch && k > 0.55 && ((i * 0.618) % 1) < 1.5 * (k - 0.55) ? woodyHue(K.pitch) : null;
    put(on(0, 0, 0), foot);
    if (!B.whole()) {
      const e = P.pos.length / 3 - 1;
      put(on(0.62, 1, 0), drip || face); put(on(1, 0, 0.12), drip || edge); put(on(0.62, -1, 0), drip || face);
      P.idx.push(e, e + 1, e + 2, e, e + 2, e + 3);
      continue;
    }
    const e0 = P.pos.length / 3 - 1;
    put(on(0.5, 0.95, -0.12), handMix(foot, face, 0.75)); put(on(0.86, 0.72, 0), drip || face); put(on(1, 0, 0.16), drip || edge); put(on(0.86, -0.72, 0), drip || face); put(on(0.5, -0.95, -0.12), handMix(foot, face, 0.75));
    put(on(0.6, 0, 0.22), drip || face);
    for (let e = 0; e < 6; e++) P.idx.push(e0 + 6, e0 + e, e0 + (e + 1) % 6);
  }
}

(function () {
  const KINDS = {
    'picea glauca': {
      // `cone`: its length, its widest radius, how many scales show and how many in the lighter build;
      // `skew`, `blunt`: its outline (handEgg's); `plate`: a scale's length and width, by the size of the
      // patch of cone it covers; `crowd`: by variant, each cone [where along the twig it hangs from, to which side, how long, how it swings,
      // and whether it is one of last year's].
      len: 0.105, wid: 0.236, hangs: true, over: 0.5, young: 0.3,
      cone: { len: 0.046, rad: 0.0082, scales: 40, few: 12, skew: 0.86, blunt: 0.5, plate: [2.0, 1.55] },
      crowd: [[[0, 0.1, 1, 0.2], [-0.013, -0.7, 0.9, 1.7], [-0.024, 0.75, 1.05, 3.1], [-0.037, -0.25, 0.95, 4.4], [-0.052, 0.7, 1, 5.6, 1], [-0.064, -0.65, 1.05, 0.7, 1], [-0.081, 0.1, 0.95, 2.4, 1], [-0.098, 0.6, 0.9, 3.9, 1]],
              [[-0.004, -0.3, 1.05, 0.9, 1], [-0.02, 0.65, 0.95, 2.6, 1], [-0.034, -0.75, 1, 4.1, 1], [-0.05, 0.2, 1.05, 5.3, 1], [-0.069, -0.5, 0.9, 1.4, 1]],
              [[0, 0.4, 0.95, 5.1], [-0.014, -0.6, 1.05, 0.4], [-0.028, 0.1, 1, 2.2], [-0.041, 0.8, 0.9, 3.6], [-0.056, -0.45, 1, 1.2], [-0.075, 0.5, 1.05, 4.8, 1], [-0.092, -0.3, 0.95, 0.1, 1]]],
      looks: { green: { open: 0.12, foot: '#66733a', face: '#8f9b4a', edge: '#b7a672' }, fruit: { open: 0.4, foot: '#54301f', face: '#a56f4d', edge: '#c69670' },
               held: { open: 0.72, foot: '#2f1610', face: '#6c3a2b', edge: '#95604a' } },
      sit: { most: 640, share: 0.8 },
    },
    'picea mariana': {
      len: 0.046, wid: 0.115, hangs: true, over: 0.7, young: 0.3,
      cone: { len: 0.023, rad: 0.0072, scales: 28, few: 11, skew: 0.8, blunt: 0.6, plate: [1.9, 1.5] },
      crowd: [[[0, 0.2, 1, 0.2], [-0.012, -0.7, 0.9, 1.7], [-0.02, 0.6, 1.05, 3.1], [-0.031, -0.4, 0.95, 4.4], [-0.041, 0.5, 0.9, 5.6]],
              [[-0.002, -0.5, 1.05, 0.9], [-0.014, 0.6, 0.95, 2.6], [-0.028, -0.2, 1, 4.1], [-0.038, 0.8, 0.9, 5]],
              [[0, 0.5, 0.95, 5.1], [-0.01, -0.6, 1.05, 0.4], [-0.024, 0.2, 1, 2.2]]],
      looks: { green: { open: 0.12, foot: '#3d2830', face: '#6a4650', edge: '#8a636a' }, fruit: { open: 0.3, foot: '#38241c', face: '#7a5645', edge: '#97725c' },
               held: { open: 0.5, foot: '#2b221c', face: '#6f5e50', edge: '#8e7d6d' } },
      sit: { most: 420, share: 0.5 },
    },
    'pinus banksiana': {
      len: 0.068, wid: 0.095, shields: true, young: 0.2, spread: 1,
      cone: { len: 0.041, rad: 0.0105, scales: 58, few: 24, skew: 0.62, blunt: 0.72, plate: [2.3, 1.5] },
      crowd: [[[0, 0.9, 1, 'tan'], [0.004, 3.7, 0.92, 'tan']], [[0, 2.4, 1.05, 'grey']], [[0, -0.6, 1.08, 'gaping']], [[0, 4.2, 0.95, 'tan']], [[0, 1.2, 0.95, 'grey'], [0.003, -1.7, 1.02, 'grey']]],
      looks: { tan: { foot: '#4c3520', face: '#b08a57', edge: '#c9a672' }, grey: { foot: '#57524b', face: '#aaa59b', edge: '#c9c4b9' },
               gaping: { open: 1.12, foot: '#4d1d12', face: '#8a4a30', edge: '#c9a273' } },
      sit: { most: 260, share: 0.16, back: 1.2, ends: 0.16 },
    },
    'pinus contorta': {
      len: 0.075, wid: 0.105, shields: true, young: 0.2, spread: 1, lean: -0.55,
      cone: { len: 0.043, rad: 0.0138, scales: 50, few: 22, skew: 0.74, blunt: 0.62, plate: [2.3, 1.6], prickle: 0.0026 },
      crowd: [[[0, 0.9, 1, 'tan'], [0.003, 3.8, 0.94, 'tan']], [[0, 2.4, 1.04, 'grey'], [0.002, -1.3, 0.96, 'grey']], [[0, -0.6, 1.05, 'gaping']], [[0, 4.2, 0.98, 'tan'], [0.002, 1.3, 1.02, 'grey']], [[0, 1.2, 0.95, 'tan']]],
      looks: { tan: { foot: '#6b4a3a', face: '#b98d74', edge: '#cda891' }, grey: { foot: '#544c45', face: '#a1978c', edge: '#bdb3a8' },
               gaping: { open: 1.0, foot: '#2e1a12', face: '#5f3d2c', edge: '#a98068' } },
      sit: { most: 300, share: 0.2, back: 1.2, ends: 0.18 },
      pollen: { len: 0.042, wid: 0.05, egg: [0.011, 0.0032], many: [15, 11, 18], from: 0.1, rise: 0.75, hue: ['#c98f3a', '#dcb35a', '#a8484a'], sit: { most: 420, share: 0.34, back: 1, ends: 0.34 } },
    },
    'pseudotsuga menziesii': {
      len: 0.15, wid: 0.23, hangs: true, over: 0.3, young: 0.25, recorded: true,
      cone: { len: 0.072, rad: 0.0135, scales: 34, few: 11, skew: 0.84, blunt: 0.5, plate: [1.75, 1.75], bract: { len: 0.017, col: '#8a5238', tip: '#b98a5e' } },
      crowd: [[[0, 0.15, 1, 0.3], [-0.035, -0.75, 0.92, 1.9]], [[0, -0.2, 1.05, 0.9], [-0.045, 0.7, 0.95, 2.6], [-0.085, -0.5, 1, 4.1, 1]], [[-0.005, 0.3, 0.97, 5.1]]],
      looks: { green: { open: 0.1, foot: '#5f6038', face: '#87894f', edge: '#a98f62' }, fruit: { open: 0.32, foot: '#4a2a1c', face: '#8f5d42', edge: '#b58260' },
               held: { open: 0.85, foot: '#36211a', face: '#7a5140', edge: '#9c7560' } },
      sit: { most: 360, share: 0.26 },
      pollen: { len: 0.05, wid: 0.046, egg: [0.015, 0.0036], many: [6, 5, 8], from: 0.05, rise: -0.35, hue: ['#b5562a', '#e0a865', '#e8bd82'], sit: { most: 420, share: 0.4, back: 1, ends: 0.32 } },
    },
    'abies balsamea': {
      len: 0.085, wid: 0.17, up: true, over: 0.78, young: 0.4,
      cone: { len: 0.066, rad: 0.0118, scales: 56, few: 18, skew: 1, blunt: 0.3, plate: [1.25, 2.6], pitch: '#e9ebe6' },
      crowd: [[[0, 0.1, 1, 0.2], [-0.045, -0.75, 0.9, 2.1]], [[0, -0.3, 1.04, 1.2], [-0.03, 0.8, 0.94, 3], [-0.062, -0.6, 0.98, 4.6]], [[-0.004, 0.4, 0.96, 5.1]]],
      looks: { green: { open: 0.02, foot: '#3a3036', face: '#5f5058', edge: '#80727a' }, fruit: { open: 0.05, foot: '#3a2c28', face: '#665150', edge: '#94817c' } },
      sit: { most: 90, share: 0.6 },
    },
    'larix laricina': {
      len: 0.1, wid: 0.056, young: 0.25, spread: 1, along: true,
      cone: { len: 0.0155, rad: 0.0058, scales: 15, few: 8, skew: 0.8, blunt: 0.5, plate: [2.1, 1.5] },
      crowd: [[[0.014, 0.3, 1], [0.034, -0.5, 0.9], [0.05, 0.5, 1.1], [0.078, -0.2, 0.95]], [[0.02, -0.4, 1.05], [0.044, 0.4, 0.95], [0.066, -0.1, 1]],
              [[0.01, 0.5, 0.9], [0.024, -0.3, 1.05], [0.04, 0.2, 1], [0.062, -0.6, 0.95], [0.086, 0.3, 1.05]]],
      looks: { flower: { open: 0.1, small: 0.8, foot: '#4a1026', face: '#7c2340', edge: '#97405a' }, green: { open: 0.16, foot: '#b8404c', face: '#cb7d60', edge: '#c9a27c' },
               fruit: { open: 0.62, foot: '#5c2c18', face: '#b56c40', edge: '#d1976a' }, held: { open: 0.7, foot: '#3a2a20', face: '#876550', edge: '#a4866c' } },
      sit: { most: 500, share: 0.3, back: 1, ends: 0.24, twig: 'beside' },
    },
    'picea pungens': {
      len: 0.125, wid: 0.27, hangs: true, over: 0.62, young: 0.35,
      cone: { len: 0.079, rad: 0.0122, scales: 54, few: 21, skew: 0.96, blunt: 0.4, plate: [2.15, 1.35] },
      crowd: [[[-0.014, 0.1, 1, 0.2], [-0.036, -0.75, 0.92, 1.7], [-0.062, 0.65, 1.03, 3.1], [-0.094, -0.4, 0.95, 4.4, 1]],
              [[-0.015, -0.3, 1.03, 0.9], [-0.044, 0.7, 0.95, 2.6], [-0.08, -0.6, 1, 4.1, 1]],
              [[-0.013, 0.4, 0.95, 5.1], [-0.034, -0.6, 1.03, 0.4], [-0.07, 0.3, 1, 2.2, 1], [-0.104, -0.5, 0.96, 3.8, 1]]],
      looks: { green: { open: 0.08, foot: '#73705a', face: '#a09a7e', edge: '#c9b596' }, fruit: { open: 0.3, foot: '#7d5a40', face: '#b9957a', edge: '#d5b79b' },
               held: { open: 0.6, foot: '#523a2b', face: '#a07c5e', edge: '#bf9b7c' } },
      sit: { most: 420, share: 0.5 },
    },
    'pinus sylvestris': {
      len: 0.078, wid: 0.11, shields: true, young: 0.2, spread: 1, lean: -0.5,
      cone: { len: 0.045, rad: 0.0122, scales: 54, few: 22, skew: 0.68, blunt: 0.62, plate: [2.3, 1.6] },
      crowd: [[[0, 0.9, 1, 'tan'], [0.003, 3.8, 0.94, 'tan']], [[0, 2.4, 1.02, 'gaping']], [[0, -0.6, 1.04, 'gaping'], [0.002, 2.2, 0.95, 'gaping']], [[0, 4.2, 0.98, 'tan']], [[0, 1.2, 0.95, 'grey']]],
      looks: { tan: { foot: '#665642', face: '#a5987e', edge: '#bdb097' }, grey: { foot: '#544c45', face: '#9c9388', edge: '#b9b0a5' },
               gaping: { open: 1.0, foot: '#33191a', face: '#663c33', edge: '#c0a68c' } },
      sit: { most: 320, share: 0.22, back: 1.2, ends: 0.2 },
      pollen: { len: 0.036, wid: 0.044, egg: [0.0075, 0.0029], many: [18, 13, 22], from: 0.1, rise: 0.7, hue: ['#c29a34', '#e0c04e', '#dcae62'], sit: { most: 420, share: 0.34, back: 1, ends: 0.34 } },
    },
    'larix sibirica': {
      len: 0.12, wid: 0.1, young: 0.25, spread: 1, along: true,
      cone: { len: 0.031, rad: 0.0116, scales: 28, few: 12, skew: 0.8, blunt: 0.5, plate: [1.9, 1.6] },
      crowd: [[[0.018, 0.3, 1], [0.052, -0.5, 0.92], [0.09, 0.4, 1.04]], [[0.03, -0.4, 1.04], [0.072, 0.4, 0.95]], [[0.014, 0.5, 0.94], [0.044, -0.3, 1.04], [0.082, 0.2, 1]]],
      looks: { flower: { open: 0.1, small: 0.5, foot: '#5a2a3a', face: '#a2485f', edge: '#c98d86' }, green: { open: 0.12, foot: '#6f6a44', face: '#a39a68', edge: '#c6a982' },
               fruit: { open: 0.34, foot: '#63402a', face: '#b58055', edge: '#d2a57b' }, held: { open: 0.55, foot: '#2a1f19', face: '#574439', edge: '#75624f' } },
      sit: { most: 560, share: 0.3, back: 1, ends: 0.2, twig: 'beside' },
    },
    'juniperus communis': {
      len: 0.09, wid: 0.035, spread: 1, young: 0.35, berry: 0.0038, many: [11, 8, 14], ripe: [0.62, 0.8, 0.5], early: 0.28,
      looks: { blue: ['#475a80', '#7d92b6', '#b3c4de'], green: ['#7d9670', '#a6b996', '#cfd8bf'] },
      sit: { most: 420, share: 0.32, back: 1, ends: 0.3, twig: 'beside' },
    },
    'juniperus horizontalis': {
      len: 0.03, wid: 0.03, spread: 1, young: 0.35, berry: 0.003, many: [2, 3, 2], ripe: [0.8, 0.7, 0.9], early: 0.35,
      looks: { blue: ['#5d7096', '#8ea3c6', '#b4c5de'], green: ['#728a68', '#93a886', '#b4c2a4'] },
      sit: { most: 260, share: 0.09, back: 1, ends: 0.07, twig: 'beside' },
    },
    'juniperus scopulorum': {
      len: 0.06, wid: 0.04, spread: 1, young: 0.35, keeps: true, berry: 0.0033, many: [7, 11, 5], ripe: [0.85, 0.7, 0.9], early: 0.5,
      looks: { blue: ['#33425e', '#6680a4', '#a9bcd6'], green: ['#6f8a68', '#93a98c', '#c0cdb8'] },
      sit: { most: 640, share: 0.34, back: 1, ends: 0.28, twig: 'beside' },
    },
  };

  const rgb = woodyHue;
  const cone = (B, at, axis, T, L, turn, size, bow) => woodyCone(B, at, axis, T.cone, L, turn, size, bow, T.shields);

  // A juniper's berry on `at`, `ax` the way out from its twig: a round thing
  // with a pale dust on it, thickest to the sky (+z here), and a small dark
  // seam at its far end.
  function berry(B, at, ax, rad, hue) {
    const [deep, body, dust] = hue.map(rgb), prof = handEgg(2 * rad, rad, B.n(5, 3), 0.96, 0.62), sides = B.n(8, 5);
    const U = _hdPerp(ax), V = _hdCross(ax, U);
    handLathe(B.pig, at, ax, prof, sides, (k, a) => {
      const up = Math.sin(Math.PI * k) * (U[2] * Math.cos(a) + V[2] * Math.sin(a)) - Math.cos(Math.PI * k) * ax[2];
      return handLit(k > 0.99 ? deep : handMix(handMix(deep, body, Math.min(1, 1.1 + up)), dust, Math.max(0, up) * 0.85), 0.2);
    });
  }

  // Pollen cones round the foot of a new shoot: eggs close together, each on its scales' ends, darker at the tip
  // (a pine's), or hanging under the twig (`rise` under 0).
  function pollen(B, o, N) {
    const n = Math.max(3, Math.round(N.many[o.v] * B.n(1, 0.75))), [foot, body, tip] = N.hue.map(rgb), [len, rad] = N.egg;
    for (let i = 0; i < n; i++) {
      const a = i * 2.39996 + o.rnd() * 0.5, up = N.rise, k = (i + 0.3 + 0.5 * o.rnd()) / n;
      const out = up < 0 ? _hdUnit([Math.cos(a) * 0.8, 0, Math.sin(a) * 0.5 - 0.75]) : [Math.cos(a), 0, Math.sin(a)], ax = _hdUnit([out[0], up < 0 ? 0.15 : up, out[2]]);
      const l = len * (0.8 + 0.35 * o.rnd()), at = _hdAdd([0, o.H * (N.from + (0.82 - N.from) * k), 0], _hdMul(out, 0.002));
      handLathe(B.pig, at, ax, handEgg(l, rad, B.n(6, 3), 0.9, 0.55), B.n(7, 4), (s, q) => handLit(handMix(handMix(foot, body, Math.min(1, 0.3 + 2.4 * s)), tip, up < 0 ? 0.4 * s : Math.max(0, 1.7 * s - 0.75) * (0.7 + 0.5 * Math.cos(3 * q))), 0.35));
    }
  }

  for (const name in KINDS) {
    const T = KINDS[name], sit = T.sit;
    WOODY_MODELS[name] = {
      key: name, makes: { flowers: !!T.pollen, fruit: true }, spread: T.spread || 1, over: T.over || 0,
      parts: [{
        name: T.berry ? 'berries' : 'cones', lasting: !T.up, len: T.len, wid: T.wid, variants: T.berry ? T.many.length : T.crowd.length, tile: 128,
        stage(p, month) {
          const grown = p.drawn && p.drawn.mature_h;
          if ((p.opacity == null ? 1 : p.opacity) < 0.25 || (grown && p.height_m < T.young * grown)) return '';       // nearly gone, or too young to bear
          const y = woodyYear(p, month), b = y.bloom;
          const ripe = y.fruit !== null && y.fruit >= 0 && y.fruit <= 1;
          if (T.berry) return ripe ? 'fruit' : y.held || (T.keeps && b < 0) ? 'held' : 'green';          // `keeps`: blue all winter (171263625)
          if (T.recorded && ripe) return 'fruit';
          if (T.up) return b > 1 && b <= 3 ? 'green' : b > 3 && b <= 4 ? 'fruit' : '';             // a fir's come apart where they stand
          if (T.shields || b === null) return 'held';
          if (T.looks.flower) return b >= 0 && b <= 1 ? 'flower' : b > 1 && b <= 4 ? 'green' : b > 4 ? 'fruit' : 'held';
          return b > 1 && b <= 3 ? 'green' : b > 3 && b <= 5 ? 'fruit' : 'held';
        },
        sit: Object.assign({ how: T.hangs ? 'hang' : T.up ? 'up' : 'along' }, sit),
        build(B, o) {
          const rnd = o.rnd;
          if (T.berry) {
            const n = Math.max(2, Math.round(T.many[o.v] * o.H / T.len)), share = o.stage === 'green' ? T.early : T.ripe[o.v];
            for (let i = 0; i < n; i++) {
              const a = i * 2.39996 + rnd(), out = [Math.cos(a), 0, Math.sin(a)], r = T.berry * (0.85 + 0.3 * rnd()), blue = rnd() < share;
              berry(B, _hdAdd([0, o.H * (0.06 + 0.86 * (i + 0.2 + 0.6 * rnd()) / n), 0], _hdMul(out, 0.0012)), _hdUnit(_hdAdd(out, [0, 0.35 * (rnd() - 0.3), 0])), blue ? r : 0.9 * r, blue ? T.looks.blue : T.looks.green);
            }
            return;
          }
          const look = (stage) => T.looks[stage] || T.looks.held || T.looks.fruit;
          T.crowd[o.v].forEach((c, i) => {
            const [y, side, size, turn, old] = c;
            if (T.up) {
              // Up from the last of the twig, on a short thick stalk.
              const x = 0.02 * side;
              handTube(B.pig, [[x, 0, y], [x, 0.009, y]], 0.0022, 4, handLit(rgb('#7a5a40'), 0.1));
              cone(B, [x, 0.008, y], _hdUnit([0.12 * side, 1, 0.06 * Math.sin(turn * 3)]), T, look(o.stage), turn, size);
            } else if (T.hangs) {
              // Down from under the last of the twig, which runs out from the plant (-z here is back along it).
              const last = o.stage === 'green' && (old || T.crowd[0].length < 6 && i % 5 === 3), axis = _hdUnit([0.32 * side, 1, 0.22 * Math.sin(turn * 3)]);
              handTube(B.pig, [[0.004 * side, -0.004, y], [0.006 * side, 0.004, y]], 0.0011, 3, handLit(rgb('#7a5638'), 0.1));
              cone(B, [0.006 * side, 0.002, y], axis, T, look(last ? 'held' : o.stage), turn, size);
            } else if (T.along) {
              if (y > o.H - 0.008) return;
              const out = _hdUnit([Math.sin(side), 0.3, Math.cos(side)]);
              // Last year's, open, among this year's.
              cone(B, _hdMul(out, 0.0022).map((v, k) => v + (k === 1 ? y : 0)), out, T, look(i % 4 === 2 && o.stage !== 'fruit' ? 'held' : o.stage), side * 5 + i, size);
            } else {
              // Pressed forward along the branch, or (`lean` under 0) back along it.
              const a = side, out = [Math.cos(a), 0, Math.sin(a)], lean = T.lean || 0.7, back = lean < 0;
              cone(B, _hdAdd([0, y + (back ? 0.047 : 0.016), 0], _hdMul(out, 0.004)), _hdUnit(_hdAdd(_hdMul(out, 0.85), [0, lean, 0])), T, T.looks[turn], a * 3, size, _hdAdd(_hdMul(out, -0.55), [0, back ? -0.4 : 0.5, 0]));
            }
          });
        },
      }].concat(T.pollen ? [{
        name: 'pollen', len: T.pollen.len, wid: T.pollen.wid, variants: T.pollen.many.length, tile: 128,
        stage(p, month) {
          const grown = p.drawn && p.drawn.mature_h, b = woodyYear(p, month).bloom;
          return (p.opacity == null ? 1 : p.opacity) < 0.25 || (grown && p.height_m < T.young * grown) || !(b >= 0 && b <= 1) ? '' : 'flower';
        },
        sit: Object.assign({ how: 'along' }, T.pollen.sit),
        build: (B, o) => pollen(B, o, T.pollen),
      }] : []),
    };
  }
})();
