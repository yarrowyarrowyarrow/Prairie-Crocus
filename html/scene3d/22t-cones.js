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
// (`shield`), on a shut pine cone, a shield raised in the middle. A catkin is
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
      continue;
    }
    const l = K.plate[0] * cell, w = K.plate[1] * cell / 2, out = _hdMul(f.n, -1);
    const a = _hdAdd(_hdAdd(q.at, _hdMul(f.r, rr * (L.open > 0.35 ? 0.42 : 0.86))), _hdMul(q.dir, -0.45 * l * Math.cos(L.open)));
    const on = (y, x, lift) => _hdAdd(_hdAdd(a, _hdMul(f.t, l * y)), _hdAdd(_hdMul(side, w * x), _hdMul(out, w * lift)));
    put(on(0, 0, 0), foot);
    if (!B.whole()) {
      put(on(0.62, 1, 0), face); put(on(1, 0, 0.12), edge); put(on(0.62, -1, 0), face);
      P.idx.push(b, b + 1, b + 2, b, b + 2, b + 3);
      continue;
    }
    put(on(0.5, 0.95, -0.12), handMix(foot, face, 0.75)); put(on(0.86, 0.72, 0), face); put(on(1, 0, 0.16), edge); put(on(0.86, -0.72, 0), face); put(on(0.5, -0.95, -0.12), handMix(foot, face, 0.75));
    put(on(0.6, 0, 0.22), face);
    for (let e = 0; e < 6; e++) P.idx.push(b + 6, b + e, b + (e + 1) % 6);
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
    'larix laricina': {
      len: 0.1, wid: 0.056, young: 0.25, spread: 1, along: true,
      cone: { len: 0.0155, rad: 0.0058, scales: 15, few: 8, skew: 0.8, blunt: 0.5, plate: [2.1, 1.5] },
      crowd: [[[0.014, 0.3, 1], [0.034, -0.5, 0.9], [0.05, 0.5, 1.1], [0.078, -0.2, 0.95]], [[0.02, -0.4, 1.05], [0.044, 0.4, 0.95], [0.066, -0.1, 1]],
              [[0.01, 0.5, 0.9], [0.024, -0.3, 1.05], [0.04, 0.2, 1], [0.062, -0.6, 0.95], [0.086, 0.3, 1.05]]],
      looks: { flower: { open: 0.1, small: 0.8, foot: '#4a1026', face: '#7c2340', edge: '#97405a' }, green: { open: 0.16, foot: '#b8404c', face: '#cb7d60', edge: '#c9a27c' },
               fruit: { open: 0.62, foot: '#5c2c18', face: '#b56c40', edge: '#d1976a' }, held: { open: 0.7, foot: '#3a2a20', face: '#876550', edge: '#a4866c' } },
      sit: { most: 500, share: 0.3, back: 1, ends: 0.24, twig: 'beside' },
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

  for (const name in KINDS) {
    const T = KINDS[name], sit = T.sit;
    WOODY_MODELS[name] = {
      key: name, makes: { flowers: false, fruit: true }, spread: T.spread || 1, over: T.over || 0,
      parts: [{
        name: T.berry ? 'berries' : 'cones', lasting: true, len: T.len, wid: T.wid, variants: T.berry ? T.many.length : T.crowd.length, tile: 128,
        stage(p, month) {
          const grown = p.drawn && p.drawn.mature_h;
          if ((p.opacity == null ? 1 : p.opacity) < 0.25 || (grown && p.height_m < T.young * grown)) return '';       // nearly gone, or too young to bear
          const y = woodyYear(p, month), b = y.bloom;
          if (T.berry) return y.fruit !== null && y.fruit >= 0 && y.fruit <= 1 ? 'fruit' : y.held ? 'held' : 'green';
          if (T.shields || b === null) return 'held';
          if (T.looks.flower) return b >= 0 && b <= 1 ? 'flower' : b > 1 && b <= 4 ? 'green' : b > 4 ? 'fruit' : 'held';
          return b > 1 && b <= 3 ? 'green' : b > 3 && b <= 5 ? 'fruit' : 'held';
        },
        sit: Object.assign({ how: T.hangs ? 'hang' : 'along' }, sit),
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
          const look = (stage) => T.looks[stage] || T.looks.held;
          T.crowd[o.v].forEach((c, i) => {
            const [y, side, size, turn, old] = c;
            if (T.hangs) {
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
              const a = side, out = [Math.cos(a), 0, Math.sin(a)];
              cone(B, _hdAdd([0, y + 0.016, 0], _hdMul(out, 0.004)), _hdUnit(_hdAdd(_hdMul(out, 0.85), [0, 0.7, 0])), T, T.looks[turn], a * 3, size, _hdAdd(_hdMul(out, -0.55), [0, 0.5, 0]));
            }
          });
        },
      }],
    };
  }
})();
