// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The prairie crocus, made by hand (V4.48, F369) ──────────────────────────
//
// *Pulsatilla nuttalliana*, the plant the app is named for. The owner, on the
// reference page, 21 December 2026: *"The leaves are unique and should be
// matched/reflected. The colour needs to be adjsuted and the centre of the
// flower needs to be more bulbous. The seed head is also distinct and gives
// the plant it's nicknames. This is the namessake of the app and deserves as
// close to 10/10 as possible. As for the shape the plant does not get quite
// so tall above the foliage in flower."*
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the flower** (119163762, 283687109): a goblet of five to seven
//     sepals, each a pointed oval about 3 cm long, near white inside and
//     shading to lavender at the tip, violet and silky outside; open nearly
//     flat in full sun. At its middle a tall crowded boss of yellow anthers
//     round a pale tuft of styles. It stands on a short, thick, furry stalk,
//     among its neighbours: an old clump is a posy at the ground;
//   * **the ruff**: a whorl of bracts cut into narrow fingers and silver with
//     hair, hugging the bud, under the open flower, and left part way down
//     the stalk as it lengthens in seed;
//   * **the bud** (372298306): an egg of grey fur with lilac at its tip;
//   * **the seed head** (284063369, 199174120): each seed's style grown to a
//     3 cm feather, pink at the foot and silver at the tip, a shaggy globe on
//     a stalk now two or three times as long;
//   * **the leaf** (43628190, 381845393, 304150211): long-stalked, cut three
//     ways, each part again, and those into narrow pointed fingers; the
//     leaves come as the flowers go and make a low mound through the summer.
//
// **Through the year**, from the months recorded for it (flowering March to
// May, in seed to June): buds and the first flowers through the snow, no
// leaves; full flower with the leaves just showing; the last flowers among
// young seed heads; ripe seed over the full mound; then the leaves alone, and
// last year's flat and dry in winter.
//
// Estimates, stated (P9): how many flowers a grown clump holds (eleven, or
// nine: the owner's cluster photograph holds about forty on an old one, the
// catalogue records eight), how far each stalk leans, how many anthers are
// drawn (58 of about 150), and every colour here, which is read off a
// photograph by eye and by the owner's clicks, in one light.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = {
        in0: handRgb('#ece7f6'), in1: handRgb('#bfb2e4'),        // a sepal inside: foot, tip
        out0: handRgb('#9783cc'), out1: handRgb('#b3a2de'),      // and outside
        anther: handRgb('#f6cc38'), anther2: handRgb('#e0a81c'), boss: handRgb('#8f6f18'),
        style: handRgb('#d6cbe8'), silk: handRgb('#f2f3ee'), coat: handRgb('#e4e0ee'),
        ruff: handRgb('#dde2d6'),
        bract: handRgb('#8b9b78'), stem0: handRgb('#7d7176'), stem1: handRgb('#96a385'),
        bud0: handRgb('#a7a79c'), bud1: handRgb('#8f7cc0'),
        plume0: handRgb('#b0688f'), plume1: handRgb('#efe6ec'), achene: handRgb('#7c5a66'),
      };
    }
    return K;
  }
  const ring = (ax, U, V, az, lean) => {
    const r = _hdAdd(_hdMul(U, Math.cos(az)), _hdMul(V, Math.sin(az)));
    return { r: r,
             t: _hdAdd(_hdMul(ax, Math.cos(lean)), _hdMul(r, Math.sin(lean))),      // out from the axis
             n: _hdSub(_hdMul(ax, Math.sin(lean)), _hdMul(r, Math.cos(lean))) };    // its face to the axis
  };

  // One flower on the top of its stalk: `o` where the sepals join, `ax` the
  // way it faces, `open` from 0 (a goblet nearly shut) to 1 (flat in the sun),
  // `L` a sepal's length.
  function flower(B, o, ax, open, L, rnd) {
    const C = colours(), U = _hdPerp(ax), V = _hdCross(ax, U);
    const n = [6, 6, 5, 6, 7, 6][Math.floor(rnd() * 6)], spin = rnd() * 6.283;
    // Shut, it is a tulip: out from the foot, then in over the boss. Open, a bowl.
    const foot = 0.78 + 0.44 * open, curl = 0.98 - 0.62 * open;
    for (let k = 0; k < n; k++) {
      const inner = k % 2;
      const f = ring(ax, U, V, spin + k / n * 6.2832 + (rnd() - 0.5) * 0.14,
                     foot * (inner ? 0.9 : 1) + (rnd() - 0.5) * 0.1);
      const len = L * (0.92 + 0.16 * rnd()), wid = len * (inner ? 0.42 : 0.48);
      const tw = (rnd() - 0.5) * 0.3, flare = 0.4 * (0.4 + 0.6 * open) * (0.7 + 0.6 * rnd());
      const sp = {
        len: len, wid: wid, rows: B.n(7, 3), cols: B.n(4, 2),
        profile: handOutline(0.45, 0.62, 0.95, 0.9),
        // It rises from its foot, cups in toward the others, and its tip turns out.
        bend: (x) => curl * Math.sin(Math.min(1, x / 0.65) * Math.PI / 2)
          - flare * Math.pow(Math.max(0, x - 0.6) / 0.4, 2),
        cup: 0.55, twist: (x) => tw * x, wave: { amp: 0.05, k: 1.3, ph: k * 2.1 },
        col: (x, u) => {
          const c = handMix(C.in0, C.in1, Math.pow(x, 1.25));
          const v = 1 - 0.06 * (0.5 + 0.5 * Math.cos(u * 15.7)) * (1 - 0.5 * x);    // fine veins
          return [c[0] * v, c[1] * v, c[2] * v, 0.85];
        },
        back: (x, u) => {
          const c = handMix(C.out0, C.out1, x), v = 1 - 0.14 * Math.exp(-u * u * 9);
          return [c[0] * v, c[1] * v, c[2] * v];
        },
      };
      const at = _hdAdd(o, _hdMul(f.r, L * 0.06));
      handSheet(B.pig, at, f.t, f.n, sp);
      if (B.whole()) {
        // Its coat: silk lying on its back and standing past its edge.
        handSheet(B.fuzz, _hdSub(at, _hdMul(f.n, L * 0.025)), f.t, f.n, Object.assign({}, sp, {
          len: len * 0.98, wid: wid * 1.22, rows: 4, cols: 2, wave: null, back: null,
          uv: handRun(HAND_COAT, 0.8, rnd()), col: () => handLit(C.coat, 0.9) }));
      }
    }
    // The boss: anthers crowded over a dome, the styles' pale tuft at its middle.
    const R = L * (0.15 + 0.06 * open), T = L * 0.29;
    handLathe(B.pig, o, ax, [[0, R * 0.5], [T * 0.3, R], [T * 0.62, R * 0.97], [T * 0.9, R * 0.6], [T, 0]],
              B.n(10, 6), (k) => handLit(handMix(C.boss, C.anther, B.whole() ? k * 0.6 : 0.55 + 0.45 * k), 0.25));
    if (!B.whole()) return;
    const N = 92, mid = _hdAdd(o, _hdMul(ax, T * 0.5));
    for (let i = 0; i < N; i++) {
      const th = 0.22 + 1.0 * Math.sqrt((i + 0.5) / N), ph = i * 2.39996 + rnd() * 0.4;
      const d = ring(ax, U, V, ph, th).t;
      const al = L * 0.075 * (0.8 + 0.4 * rnd()), c = handLit(rnd() < 0.3 ? C.anther2 : C.anther, 0.35);
      handLathe(B.pig, _hdAdd(mid, _hdMul(d, R * (0.9 + 0.22 * rnd()) * (1 + 0.25 * Math.cos(th)))),
                _hdUnit(_hdAdd(d, _hdMul(ax, 0.5))), [[0, 0], [al * 0.5, al * 0.36], [al, 0]], 4, () => c);
    }
    for (let j = 0; j < 2; j++) {
      handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, T * 0.8)), ax, _hdTurn(U, ax, spin + j * 1.571), {
        len: L * 0.2, wid: L * 0.22, rows: 1, cols: 1, profile: (x) => 0.5 + 0.5 * x,
        uv: handRun(HAND_SILK, 0.3, 0.2 + 0.5 * j), col: () => handLit(C.style, 0.9) });
    }
  }

  // The ruff: narrow green fingers round the stalk at `q`, each in its silk.
  // `spread` is how far they stand off the stalk, in radians.
  function ruff(B, q, ax, len, spread, rnd) {
    const C = colours(), U = _hdPerp(ax), V = _hdCross(ax, U), n = B.n(11, 6), spin = rnd() * 6.283;
    for (let k = 0; k < n; k++) {
      const f = ring(ax, U, V, spin + k / n * 6.2832 + (rnd() - 0.5) * 0.3, spread * (0.75 + 0.5 * rnd()));
      const l = len * (0.75 + 0.5 * rnd());
      handSheet(B.pig, q, f.t, f.n, {
        len: l, wid: l * 0.11, rows: B.n(3, 1), cols: 1, profile: handOutline(0.3, 0.65, 1.3, 1),
        bend: [0, 0.4], col: (x) => handLit(handMix(C.bract, C.silk, 0.2 + 0.35 * x), 0.4) });
      if (B.whole()) {
        handSheet(B.fuzz, q, f.t, f.n, {
          len: l * 1.15, wid: l * 0.5, rows: 2, cols: 1, profile: (x) => 0.3 + 0.7 * x,
          bend: [0, 0.4], uv: handRun(HAND_SILK, 0.22, rnd()), col: () => handLit(C.ruff, 0.9) });
      }
    }
  }

  // A stalk and its coat.
  function stalk(B, pts, r0, r1, rnd) {
    const C = colours();
    handTube(B.pig, pts, (k) => r0 + (r1 - r0) * k, B.n(6, 3), (k) => {
      const c = handMix(C.stem0, C.stem1, Math.min(1, k * 1.7)), v = 0.62 + 0.38 * Math.min(1, k * 3);
      return [c[0] * v, c[1] * v, c[2] * v, 0.1];
    });
    if (!B.whole()) return;
    // Silk all round it, close and short, and as much again long (V5.47: strips of it were a bottle brush). A stalk that
    // has shot up in seed has the hairs it had in flower, further apart.
    let spin = 0, far = 0;
    for (let j = 0; j < 8; j++) spin += rnd();
    for (let i = 1; i < pts.length; i++) far += _hdLen(_hdSub(pts[i], pts[i - 1]));
    const rad = (k) => r0 + (r1 - r0) * k, apart = Math.min(1, 0.075 / far);
    const coat = { per: 5200 * apart, len: 0.0032, wid: 0.0003, lean: 1.0, spin: spin, c0: handLit(handMix(C.stem1, C.silk, 0.4), 0.5), c1: handLit(C.silk, 0.95) };
    handHairs(B.pig, pts, rad, coat);
    handHairs(B.pig, pts, rad, Object.assign({}, coat, { per: 4400 * apart, len: 0.0054, wid: 0.00028, lean: 1.25, spin: spin + 1 }));
  }

  // A bud: an egg of fur, lilac where the sepals show at its tip.
  function bud(B, o, ax, len, rnd) {
    const C = colours(), rad = len * 0.34, U = _hdPerp(ax);
    handLathe(B.pig, o, ax, handEgg(len, rad, B.n(6, 3), 0.8, 0.8), B.n(8, 5),
              (k) => handLit(handMix(C.bud0, C.bud1, Math.pow(k, 1.4)), 0.15));
    if (!B.whole()) return;
    for (let j = 0; j < 6; j++) {
      const r = _hdTurn(U, ax, j * 1.047 + rnd()), pts = [];
      for (let i = 0; i <= 4; i++) {
        const v = 0.06 + 0.86 * i / 4;
        pts.push(_hdAdd(o, _hdAdd(_hdMul(ax, len * v),
          _hdMul(r, rad * 0.85 * Math.pow(Math.sin(Math.PI * Math.pow(v, 0.8)), 0.8)))));
      }
      handFringe(B.fuzz, pts, r, len * 0.2, handLit(C.silk, 0.9), handRun(HAND_SILK, 0.3, rnd()), 0.9);
    }
  }

  // The seed head: every style a thin feather, waving. A brush while young, a
  // globe ripe.
  function seedHead(B, o, ax, len, ripe, rnd) {
    const C = colours(), U = _hdPerp(ax), V = _hdCross(ax, U);
    handLathe(B.pig, o, ax, handEgg(len * 0.16, len * 0.085, 3, 1, 0.8), B.n(6, 4), () => handLit(C.achene, 0.1));
    const n = B.n(ripe ? 120 : 60, ripe ? 36 : 20), reach = ripe ? 2.45 : 0.85;
    for (let i = 0; i < n; i++) {
      const d = ring(ax, U, V, i * 2.39996 + rnd() * 0.5, 0.05 + reach * Math.sqrt((i + 0.5) / n)).t;
      const l = len * (0.75 + 0.4 * rnd()), tw = (rnd() - 0.5) * 2.4, sway = (rnd() - 0.4) * 1.5;
      handSheet(B.fuzz, _hdAdd(o, _hdMul(d, len * 0.09)), d, _hdTurn(_hdPerp(d), d, rnd() * 6.283), {
        len: l, wid: Math.max(0.0042, l * 0.13) * B.n(1, 1.8), rows: B.n(4, 2), cols: 1, profile: () => 1,
        bend: (x) => sway * x * x + 0.25 * Math.sin(x * 7 + i), twist: (x) => tw * x, uv: HAND_PLUME,
        col: (x) => handLit(handMix(C.plume0, C.plume1, Math.pow(x, ripe ? 1.1 : 1.6)), 0.95) });
    }
  }

  // A leaf's blade: cut three ways, each part again, and those into fingers.
  function cut(B, at, dir, up, len, depth, wide, shade, rnd) {
    if (!depth) {
      for (let k = -1; k <= 1; k++) {
        const d = _hdTurn(dir, up, k * (0.42 + 0.2 * rnd()));
        const v = shade * (0.9 + 0.2 * rnd());
        handSheet(B.leaf, at, d, up, {
          len: len * (k ? 1.1 : 1.45) * (0.85 + 0.3 * rnd()), wid: wide, rows: B.n(3, 1), cols: B.n(2, 1),
          profile: handOutline(0.3, 0.75, 1.3, 1), bend: [0.1, -0.3 - 0.4 * rnd()], cup: 0.35,
          uv: 'par', col: (x) => [v * (0.9 + 0.16 * x), v * (0.93 + 0.14 * x), v * (0.86 + 0.1 * x)] });
      }
      return;
    }
    for (let k = -1; k <= 1; k++) {
      const d = _hdTurn(_hdTurn(dir, up, k * (0.8 + 0.2 * rnd())), _hdCross(dir, up), Math.abs(k) * 0.2);
      const e = handSheet(B.leaf, at, d, up, {
        len: len * (k ? 0.5 : 0.7), wid: wide * 0.85, rows: 1, cols: 1, profile: () => 1,
        uv: 'par', col: () => [shade * 0.88, shade * 0.92, shade * 0.8] });
      cut(B, e.at, e.dir, e.up, len * 0.8, depth - 1, wide, shade, rnd);
    }
  }
  // One leaf from the crown at `c0`, out toward `az`. `rank` is its place in
  // the mound, 0 at its middle (held up) to 1 at its rim (leaning out); `lie`
  // 1 is last year's, flat on the ground.
  function leaf(B, c0, az, W, size, rank, lie, rnd) {
    const shade = 0.82 + 0.24 * rnd();
    const e0 = (1.4 - 0.35 * rank) * (1 - 0.6 * lie), e1 = (1.0 - 0.7 * rank) * (1 - 0.9 * lie);
    const pts = handPath(c0, handDir(az, e0), handDir(az + (rnd() - 0.5) * 0.5, e1),
                         W * (0.08 + 0.09 * rank + 0.04 * rnd()) * size, B.n(4, 2), 1);
    handTube(B.leaf, pts, 0.001 * Math.max(0.7, size), B.n(4, 3),
             (k) => { const v = shade * (0.55 + 0.35 * Math.min(1, k * 2)); return [v, v * 1.02, v * 0.9]; });
    // The blade is held like a hand: level, a little dished, tipped out at the rim.
    const end = handAlong(pts, 1), flat = handDir(az, 0.25 - 0.35 * rank - 0.2 * lie);
    const dir = _hdUnit(_hdLerp(end.dir, flat, 0.6)), side = _hdUnit(_hdCross([0, 1, 0], dir));
    cut(B, end.at, dir, _hdCross(dir, side), W * 0.05 * size, B.n(2, 1),
        Math.max(0.0032, W * 0.0095) * (0.7 + 0.3 * size) * B.n(1, 1.5), shade, rnd);
  }

  // What each stalk of the clump is doing in each stage, and how the leaves stand.
  const STAGES = {
    bud:    { stalks: (i) => (i < 2 ? 'open' : 'bud'), leaves: 0, size: 0, lie: 0 },
    flower: { stalks: (i) => (i % 6 === 4 ? 'bud' : 'open'), leaves: 8, size: 0.45, lie: 0 },
    late:   { stalks: (i) => (i % 3 === 0 ? 'open' : 'young'), leaves: 16, size: 0.75, lie: 0 },
    seed:   { stalks: () => 'ripe', leaves: 24, size: 1, lie: 0 },
    leaf:   { stalks: () => '', leaves: 30, size: 1, lie: 0 },
    rest:   { stalks: () => '', leaves: 8, size: 0.8, lie: 1 },
  };
  // The stalk under each: its length as a share of the plant's height, how far
  // it leans (a share of the lean its place in the clump gives it), and where
  // the ruff sits along it.
  const STALK = {
    bud:   { len: [0.07, 0.15], lean: 0.6, ruff: 0.8, spread: 0.3 },
    open:  { len: [0.22, 0.42], lean: 1, ruff: 0.84, spread: 0.8 },
    young: { len: [0.45, 0.65], lean: 0.75, ruff: 0.6, spread: 1.0, wilt: 0.8 },
    ripe:  { len: [0.7, 1.05], lean: 0.55, ruff: 0.45, spread: 1.1, wilt: 0.65 },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf;
    const L = Math.max(0.026, Math.min(0.036, H * 0.16));          // a sepal: 3.2 cm on a 20 cm plant
    const N = o.v ? 9 : 11, crown = Math.min(0.06, W * 0.12);
    for (let i = 0; i < N; i++) {
      const what = S.stalks(i);
      if (!what) continue;
      const K = STALK[what], az = i * 2.39996 + rnd() * 0.6, out = Math.sqrt((i + 0.5) / N);
      const c0 = [Math.cos(az) * crown * out, 0, Math.sin(az) * crown * out];
      const lean = (0.12 + 0.6 * out) * K.lean;
      const len = H * (K.len[0] + (K.len[1] - K.len[0]) * rnd());
      const pts = handPath(c0, handDir(az, 1.571 - lean), handDir(az, 1.571 - lean * 0.35), len, B.n(5, 2), 1);
      stalk(B, pts, 0.0018, 0.0014, rnd);
      const top = handAlong(pts, 1), ax = _hdUnit(_hdLerp(top.dir, handDir(az, 1.571 - lean * 1.2), 0.5));
      const q = handAlong(pts, K.ruff);
      ruff(B, q.at, q.dir, L * 0.72 * (K.wilt || 1), K.spread, rnd);
      if (what === 'bud') bud(B, top.at, ax, L * 0.72, rnd);
      else if (what === 'open') {
        // One in three wide open to the sun, the rest goblets.
        flower(B, top.at, ax, o.stage === 'bud' ? 0.12 * rnd() : i % 3 === 1 ? 0.7 + 0.3 * rnd() : 0.1 + 0.5 * rnd(), L, rnd);
      }
      else seedHead(B, top.at, top.dir, L * (what === 'ripe' ? 1.05 : 0.62), what === 'ripe', rnd);
    }
    const leaves = B.n(S.leaves, Math.ceil(S.leaves * 0.7));
    for (let i = 0; i < leaves; i++) {
      const az = i * 2.39996 + 1 + rnd() * 0.7, rank = Math.sqrt((i + 0.5) / leaves), rr = crown * rank;
      leaf(B, [Math.cos(az) * rr, 0, Math.sin(az) * rr], az, W, S.size * (0.8 + 0.4 * rnd()), rank, S.lie, rnd);
    }
  }

  // The stage for a month: by how far through its recorded flowering it is.
  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 3, p.bloom_end || 5);
    if (ph >= 0 && ph < 0.34) return 'bud';
    if (ph >= 0.34 && ph < 0.84) return 'flower';
    if (ph >= 0.84 && ph <= 1) return 'late';
    if (ph > 1 && ph < 2.5) return 'seed';
    return typeof diedBack === 'function' && diedBack(p, month) ? 'rest' : 'leaf';
  }

  HAND_MODELS['pulsatilla nuttalliana'] = {
    key: 'pulsatilla nuttalliana', variants: 2, leaf: '#7d9a52', stage: stage, build: build,
    // The first leaves are grey with their own hair, not a seedling's lime.
    leafAt: { flower: '#8c9a78', late: '#84996a' },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();
