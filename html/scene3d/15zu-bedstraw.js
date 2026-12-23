// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The bedstraws, made by hand (V4.80, F369) ───────────────────────────────
// Two plants of one build: a thin square stem that carries, joint by joint, a ring
// of leaves like the spokes of a wheel; flowers of four white petals, three or
// four millimetres across; fruit in pairs, two small balls side by side. One lies
// on the ground (`lies`), the other stands (`stands`). Every number is a row of
// `KINDS`, in metres where it is a length.
//
// **Sweet-scented bedstraw** (*Galium triflorum*). What each photograph
// (iNaturalist, by id) gave:
//   71056052   two rings of six on an upheld stem: a leaf three and a half times as
//              long as wide, widest just past its middle, a tiny sharp point; the
//              next ring one leaf's length down the stem.
//   342768632  a patch from above: rounder leaves (2.4 times as long as wide), dark
//              old rings under bright young ones; fruit on stalks 2 to 3 cm long
//              that reach out over the leaves, a ball or two at each end.
//   300006401  a lying stem: the wheels lie flat though the stem does, one and a
//              half leaf-lengths apart; white stars at the end of a side shoot.
//   98997795   a runner of five rings, the largest in its middle, forked at its end.
//   306561775  a runner of six over moss, the largest at its end.
//   435127408  the fruit: paired balls set with long pale hooked hairs, on a
//              stalk forked in three; flowers cream, each of four pointed petals.
//   (135415693, upright in garden mulch with one white bunch at each top, may be
//   another plant, sweet woodruff: nothing here was read from it.)
//
// **Northern bedstraw** (*Galium boreale*):
//   45491957   one stem: flowers over its top 45%, a pair of branches at each of six
//              joints, the joints close together near the top.
//   20324707   the branches: two or three centimetres long, forty degrees off the stem,
//              forked twice; the top a dense pyramid of a hundred and more flowers and
//              buds; petals oval with a point, buds round, cream and pink.
//   89483510   rings of four: a leaf six times as long as wide, blunt, with three
//              sunk dark nerves; old fruit tan-pink and black-brown over oval bracts.
//   95308101   autumn: leaves olive to yellow, short leafy shoots in the joints, the
//              heads black-brown.
//   248634153  the fruit: pairs of cream-white balls two millimetres across with short
//              white hairs, on forked green stalks.
//   317408691  young shoots, their leaves raised forty-five degrees.
//   (142627055, broad five-nerved leaves, is another plant.)
//
// Estimated, no photograph showing it: how many stems a grown plant has (twelve
// lying, ten standing), how long a lying stem is, both in winter, and the lying one's
// flowers to a stem.
//
// Triangles: a petal is 4, so a flower 16; a bud 12, a pair of fruits 56 to 60 with
// its hairs (fans on cards); a leaf 24 lying, 48 standing, where three dark nerves
// are columns of its mesh. In flower the lying one is 37,000, four fifths of it leaves;
// the standing one 59,000, half of it two thousand flowers, buds and their stalks.

(function () {
  const KINDS = {
    'galium triflorum': {
      green: '#76aa50', under: ['#a9cd90', 0.5], stem: ['#80944e', '#9ec46c'], dead: ['#4f4030', '#7a6448', '#a08c68'], turned: ['#a9b45c', '#c2b069', '#a58a58'],
      // A leaf: its length, its breadth of that, its outline [how far along, how
      // wide], how many to a ring; how far off the stem (radians) and how far it falls.
      leaf: { long: 0.0245, wide: 0.39, ring: 6, edge: [[0, 0.1], [0.26, 0.55], [0.54, 1], [0.76, 0.93], [0.9, 0.62], [0.965, 0.26], [1, 0]], lean: 1.42, fall: 0.3, nerves: 1 },
      flower: { r: 0.002, wide: 0.66, white: '#fbfdf0', shade: '#e2ebc0', eye: '#c6d68c', bud: ['#c9d98e', '#eaf0cc'] },
      fruit: { r: 0.0012, long: 1.15, skin: ['#6b9638', '#93bc58'], old: ['#6d5a3c', '#9a8258'], hair: [1.95, 3.1, 3], white: '#eef4da', sets: 0.72 },
      // Its lying stems: how many (whole, its other variant, light), how long, how
      // far between joints, side shoots to a stem.
      lies: { stems: [12, 11, 5], long: [0.19, 0.27], step: 0.031, shoots: 2, stalk: [0.013, 0.026] },
    },
    'galium boreale': {
      green: '#5d8048', under: ['#8fae78', 0.4], stem: ['#7d6a3c', '#8bab58'], dead: ['#3e3026', '#6b5642', '#94805f'], turned: ['#8b9a4a', '#c0ad4e', '#8f7440'],
      leaf: { long: 0.033, wide: 0.165, ring: 4, edge: [[0, 0.4], [0.2, 0.9], [0.5, 1], [0.84, 0.8], [1, 0.3]], lean: 1.02, fall: 0.35, nerves: 3 },
      flower: { r: 0.0021, wide: 0.72, white: '#ffffff', shade: '#e4eac8', bud: ['#b3c178', '#efd3cc'] },
      fruit: { r: 0.00105, long: 0.95, skin: ['#c0ca8c', '#ecd6c0'], old: ['#33251e', '#a67f66'], hair: [1.35, 2.3, 2], white: '#fbfaf0', sets: 0.24 },
      // Its standing stems; the share of the plant's width they come up in; how tall
      // each (of the plant's height); rings below the flowers; the joints that carry
      // branches [how far up, the branch's length, its flowers]; the end's own.
      stands: { stems: [10, 9, 5], out: 0.3, tall: [0.74, 0.98], rings: 6, shoot: 0.5, joint: '#8c5c40',
                tops: [[0.55, 0.025, 9], [0.65, 0.031, 14], [0.76, 0.033, 18], [0.855, 0.03, 22], [0.915, 0.023, 18], [0.958, 0.016, 12]], end: 13 },
    },
  };
  let T = KINDS['galium triflorum'];           // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's
  const ladder = (cols, x) => { const f = Math.max(0, Math.min(0.9999, x)) * (cols.length - 1), i = Math.floor(f); return handMix(C(cols[i]), C(cols[i + 1]), f - i); };

  // ── the leaf ────────────────────────────────────────────────────────────────
  // From `at` along `dir`, its face toward `up`, cut to its kind's outline: one pale
  // midrib, or three dark nerves sunk in it. o: {len, rise, fall, tint, turned
  // (0 green to 1), dead}.
  function blade(B, at, dir, up, o) {
    const E = T.leaf, whole = B.whole() && !o.small, own2 = o.turned || o.dead, part = own2 ? B.pig : B.leaf, side = _hdUnit(_hdCross(up, dir)), base = part.pos.length / 3;
    const rows = whole ? E.edge : [E.edge[0], E.edge[2], E.edge[E.edge.length - 1]], three = whole && E.nerves === 3, us = three ? [-1, -0.52, -0.26, 0, 0.26, 0.52, 1] : [-1, 0, 1], half = 0.5 * o.len * E.wide * (whole ? 1 : 1.25), n = us.length;
    up = _hdCross(dir, side);
    let c = at, x0 = 0;
    rows.forEach(([x, w], i) => {
      const a = o.rise - (o.rise + o.fall) * (x + x0) / 2, l = o.len * (x - x0);
      c = _hdAdd(c, _hdAdd(_hdMul(dir, Math.cos(a) * l), _hdMul(up, Math.sin(a) * l))); x0 = x;
      const nrm = _hdSub(_hdMul(up, Math.cos(a)), _hdMul(dir, Math.sin(a)));
      for (const u of us) {
        const p = _hdAdd(c, _hdAdd(_hdMul(side, u * half * w), _hdMul(nrm, 0.22 * Math.abs(u) * half * w)));
        p[1] = Math.max(0.0015, p[1]);
        const m = o.tint * (three ? [0.62, 1.08, 0.68, 1.14][Math.round(Math.abs(u) * 3.4)] : 0.94 + 0.12 * Math.abs(u) + 0.05 * x);
        const col = o.dead ? handLit(_hdMul(ladder(T.dead, 0.3 + 0.5 * x), m), 0.2) : own2 ? handLit(_hdMul(handMix(C(T.green), ladder(T.turned, o.turned), Math.min(1, o.turned * 1.6 * (0.45 + 0.55 * x))), m), 0.4) : [m * 0.98, m, m * 0.92];
        _hdVert(part, p, col, own2 || three ? 9 : u, own2 ? 0 : 0.77 + 0.38 * Math.abs(u));
      }
      if (i) for (let j = 0; j < n - 1; j++) { const e = base + i * n + j, b = e - n; part.idx.push(b, e, b + 1, b + 1, e, e + 1); }
    });
  }

  // A ring of them round `ax` at `at`, the first at `spin`, `lean` off it.
  function ring(B, at, ax, n, spin, len, lean, S, q, small) {
    const L = T.leaf;
    for (let j = 0; j < n; j++) {
      const f = handRing(ax, spin + j * 6.2832 / n + 0.16 * (q() - 0.5), lean + 0.12 * (q() - 0.5));
      if (S.dead && q() < 0.45) continue;
      blade(B, _hdAdd(at, _hdMul(f.r, 0.0008)), f.t, f.n, { len: len * (0.86 + 0.26 * q()), rise: 0.1, fall: (S.dead ? 1.3 : L.fall) * (0.6 + 0.8 * q()), tint: (S.tone || 1) * (0.86 + 0.24 * q()), turned: S.turned ? Math.max(0.05, S.turned * (0.6 + 0.6 * q())) : 0, dead: S.dead, small: small });
    }
  }

  // ── what a stalk ends in ────────────────────────────────────────────────────
  // A bead: `sides` round, fullest once (a bud) or twice (a fruit's ball).
  function bead(part, o, ax, len, r, sides, rings, c0, c1) {
    const u = _hdPerp(ax), v = _hdCross(ax, u), b = part.pos.length / 3;
    _hdVert(part, o, c0, 9, 0);
    for (let i = 0; i < rings; i++) for (let j = 0; j < sides; j++) {
      const a = (j + 0.5 * i) / sides * 6.2832, x = rings === 1 ? 0.5 : 0.24 + 0.5 * i;
      _hdVert(part, _hdAdd(o, _hdAdd(_hdMul(ax, len * x), _hdAdd(_hdMul(u, Math.cos(a) * r), _hdMul(v, Math.sin(a) * r)))), i ? c1 : c0, 9, 0);
    }
    _hdVert(part, _hdAdd(o, _hdMul(ax, len)), c1, 9, 0);
    const top = b + 1 + rings * sides, last = top - sides;
    for (let j = 0; j < sides; j++) {
      const k = (j + 1) % sides;
      part.idx.push(b, b + 1 + k, b + 1 + j, last + j, last + k, top);
      if (rings === 2) part.idx.push(b + 1 + j, b + 1 + k, last + j, b + 1 + k, last + k, last + j);
    }
  }

  // Four pointed petals, a little hollow, about a pale eye.
  function flower(B, o, ax, q) {
    const F = T.flower, r = F.r * (0.88 + 0.24 * q()), spin = q() * 6.283, white = handLit(C(F.white), 0.7), shade = handLit(handMix(C(F.shade), C(F.white), 0.5 * q()), 0.7);
    if (!B.whole()) { handStar(B.pig, o, ax, spin, 4, [r * 1.5, 0], null, white, white); return; }
    for (let j = 0; j < 4; j++) {
      // A petal: an oval drawn to a point, its two edges a little raised.
      const f = handRing(ax, spin + j * 1.5708, 1.26 + 0.34 * q()), s = _hdCross(f.n, f.t), at = B.pig.pos.length / 3;
      for (const [x, w] of [[0, 0], [0.3, 0.38], [0.64, 0.46], [1, 0], [0.64, -0.46], [0.3, -0.38]]) {
        _hdVert(B.pig, _hdAdd(o, _hdAdd(_hdMul(f.t, r * x), _hdAdd(_hdMul(s, r * F.wide * w), _hdMul(f.n, r * 0.12 * Math.abs(w))))), x < 0.5 ? shade : white, 9, 0);
      }
      for (let k = 1; k < 5; k++) B.pig.idx.push(at, at + k, at + k + 1);
    }
    if (F.eye) handStar(B.pig, _hdAdd(o, _hdMul(ax, r * 0.1)), ax, spin + 0.785, 4, [r * 0.24, -r * 0.04], null, handLit(C(F.eye), 0.5), shade);
  }

  // Two balls side by side across the stalk's end, set with hairs.
  function pair(B, o, ax, S, q) {
    const K = T.fruit, r = K.r * (0.85 + 0.3 * q()), f = handRing(ax, q() * 6.283, 1.5708), old = S.dead || S.turned, cols = old ? K.old : K.skin, k = q();
    const c0 = handLit(handMix(C(cols[0]), C(cols[1]), old ? k * k : 0.2 * k), 0.25), c1 = handLit(handMix(C(cols[0]), C(cols[1]), old ? k * k : 0.75 + 0.25 * k), 0.3);
    if (!B.whole()) { handStar(B.pig, _hdAdd(o, _hdMul(ax, r)), ax, k * 6, 4, [r * 1.8, 0], null, c0, c1); return; }
    const one = old && q() < 0.4, [long, wide, cards] = K.hair, down = handLit(handMix(C(K.white), C(cols[1]), old ? 0.6 : 0), 0.6);
    for (const s of one ? [0] : [-1, 1]) {
      const c = _hdAdd(o, _hdMul(f.r, s * r * 0.84)), mid = _hdAdd(c, _hdMul(ax, r * K.long));
      bead(B.pig, c, ax, 2 * r * K.long, r, 6, 2, c0, c1);
      // Its hairs: fans of them from its middle, crossed, out past its skin on every side but the other ball's.
      for (let i = 0; i < cards; i++) {
        const out = _hdUnit(i === 0 ? _hdAdd(ax, _hdMul(f.r, 0.7 * s)) : i === 1 ? _hdAdd(_hdMul(f.r, s || 1), _hdMul(ax, -0.4)) : _hdAdd(_hdMul(f.r, 0.6 * s), _hdCross(ax, f.r)));
        handSheet(B.fuzz, mid, out, i === 0 ? _hdCross(ax, f.r) : i === 1 ? _hdCross(out, _hdCross(ax, f.r)) : ax, { len: r * long, wid: r * wide, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => down });
      }
    }
  }

  // The head due next, at `o` facing `ax`: a bud, a flower or a pair of fruits, by
  // the stage's shares. A flower that sets nothing leaves its bare stalk.
  let _h = 0;
  function put(B, o, ax, S, q) {
    const u = (_h++ * 0.618034) % 1, F = T.flower, r = F.r;
    if (u < S.heads[0]) {
      if (B.whole()) bead(B.pig, o, ax, r * 0.98, r * 0.42, 6, 1, handLit(handMix(C(F.bud[0]), C(F.white), 0.3 * q()), 0.3), handLit(handMix(C(F.white), C(F.bud[1]), 0.45 + 0.55 * q()), 0.4));
      else handStar(B.pig, o, ax, u * 6, 4, [r * 0.8, 0], null, handLit(C(F.bud[1]), 0.5), handLit(C(F.bud[0]), 0.5));
    } else if (u < S.heads[0] + S.heads[1]) flower(B, o, ax, q);
    else if ((u - S.heads[0] - S.heads[1]) / S.heads[2] < T.fruit.sets) pair(B, o, ax, S, q);
  }

  const ink = (S, k) => handLit(S.dead ? ladder(T.dead, 0.2 + 0.6 * k) : handMix(C(T.stem[0]), C(T.stem[1]), k), 0.15);
  // A bunch at `at`: `n` stalks spread about `dir`, `long` the longest, a head on each.
  function bunch(B, at, dir, n, long, wide, S, q) {
    const m = B.n(n, 1), spin = q() * 6.283;
    for (let i = 0; i < m; i++) {
      const f = handRing(dir, spin + i * 2.39996, m < 2 ? 0 : wide * Math.sqrt((i + 0.35) / m)), l = long * (0.65 + 0.35 * q()), e = _hdAdd(at, _hdMul(f.t, l));
      if (B.whole()) handKite(B.pig, at, f.t, _hdCross(f.t, f.n), l * 1.02, 0.0005, 0.5, ink(S, 0.8), ink(S, 1));
      put(B, e, _hdUnit(_hdAdd(f.t, [0, 0.45, 0])), S, q);
    }
  }

  // ── how they grow ───────────────────────────────────────────────────────────
  // By stage: how tall and how large in leaf; the shares of heads in bud, in flower
  // and in fruit; how far its leaves have turned.
  const STAGES = {
    leaf:   { tall: 0.7, size: 0.75 },
    budded: { tall: 0.9, size: 0.9, heads: [1, 0, 0] },
    flower: { tall: 1, size: 1, heads: [0.45, 0.55, 0] },
    late:   { tall: 1, size: 1, heads: [0.08, 0.44, 0.48] },
    fruit:  { tall: 1, size: 1, heads: [0, 0, 1] },
    turned: { tall: 1, size: 0.96, heads: [0, 0, 1], turned: 0.8 },
    dry:    { tall: 0.92, size: 0.8, heads: [0, 0, 1], dead: true },
  };

  // Lying: stems from one root, each up and over and then along the ground, its end
  // a little raised, with side shoots; its wheels turn their faces up.
  function lying(B, o, S) {
    const G = T.lies, L = T.leaf, H = o.H, unit = o.W / 0.45, rnd = o.rnd, whole = B.whole(), N = B.n(G.stems[o.v ? 1 : 0], G.stems[2]), spin = rnd() * 6.283, flat = S.dead ? 0.25 : 1;
    const run = (at, az, len, high, end, r, big, q, deep) => {
      const n = B.n(Math.max(5, Math.round(len / 0.022)), 4), pts = [at], bend = (q() - 0.5) * 1.5, y0 = at[1];
      let c = at;
      for (let i = 1; i <= n; i++) {
        const x = i / n, a = az + bend * x;
        c = [c[0] + Math.cos(a) * len / n, 0, c[2] + Math.sin(a) * len / n];
        pts.push([c[0], Math.max(0.0025, flat * (0.004 + y0 * Math.pow(1 - x, 2) + high * Math.sin(3.1416 * Math.min(1, x * 1.5)) + end * Math.pow(Math.max(0, (x - 0.5) / 0.5), 1.5))), c[2]]);
      }
      handTube(B.pig, pts, (k) => r * (1.1 - 0.5 * k), B.n(4, 3), (k) => ink(S, 0.2 + 0.8 * k));
      const joints = Math.max(2, Math.round(len / (G.step * unit)));
      for (let j = 0; j < joints; j++) {
        // Small by the root, largest past the middle, small and half shut at the growing end.
        const x = Math.min(1, (j + 0.75 + 0.2 * (q() - 0.5)) / joints), e = handAlong(pts, x), size = big * (x < 0.55 ? 0.62 + 0.38 * x / 0.55 : 1 - 0.4 * Math.pow((x - 0.55) / 0.45, 2)), tip = j === joints - 1;
        const ax = _hdUnit(_hdAdd(_hdLerp(e.dir, [0, 1, 0], tip ? 0.6 : 0.84), [0.3 * (q() - 0.5), 0, 0.3 * (q() - 0.5)]));
        // The old rings dark, the young ones bright.
        S.tone = whole ? 0.66 + 0.38 * x + 0.16 * (q() - 0.5) : 1;
        ring(B, e.at, ax, L.ring + (q() < 0.15 ? 1 : 0), q() * 6.283, L.long * unit * S.size * size, L.lean - (tip ? 0.4 : 0), S, q);
        if (!deep && G.shoots && j > 0 && j < joints - 2 && whole && ((j * 0.618034 + bend) % 1 + 1) % 1 < G.shoots / Math.max(1, joints - 3)) {
          run(e.at, az + bend * x + (q() < 0.5 ? -1 : 1) * (0.7 + 0.5 * q()), len * (0.34 + 0.2 * q()), high * 0.5, end * (0.5 + 0.7 * q()), r * 0.75, big * 0.82, q, true);
        }
        if (!S.heads || x < 0.4 || (S.dead && q() < 0.5)) continue;
        // Its flowers: one or two thin stalks out of the ring, forked in three.
        for (let k = q() < 0.45 && whole ? 2 : 1; k > 0; k--) {
          const d = handDir(q() * 6.283, tip ? 1.1 : 0.55 + 0.6 * q()), l = (G.stalk[0] + (G.stalk[1] - G.stalk[0]) * q()) * unit * flat, st = handPath(e.at, d, _hdUnit(_hdAdd(d, [0, 0.3, 0])), l, B.n(2, 1), 1), top = handAlong(st, 1);
          handTube(B.pig, st, 0.00032, 3, ink(S, 1));
          bunch(B, top.at, top.dir, 3, 0.0052 * unit, 0.95, S, q);
          if (whole && !S.dead) ring(B, top.at, top.dir, 2, q() * 6, 0.005 * unit, 1.1, S, q, true);
        }
      }
    };
    for (let i = 0; i < N; i++) {
      const q = own(rnd), az = spin + i * 2.39996 + 0.4 * (q() - 0.5), x = (i + 0.5) / N;
      run([Math.cos(az) * 0.006, 0.002, Math.sin(az) * 0.006], az, (G.long[0] + (G.long[1] - G.long[0]) * q()) * unit * S.tall * (0.72 + 0.28 * x), H * (0.12 + 0.3 * (1 - x)), H * (0.12 + 0.42 * q()), 0.00085 * unit, 1, q, false);
    }
  }

  // Standing: a patch of stiff stems, a ring of leaves at each joint, each ring turned
  // half a leaf from the last; and over the top half, at every joint, two branches
  // set crosswise, forked and forked again, each fork ending in a bunch.
  function standing(B, o, S) {
    const G = T.stands, L = T.leaf, H = o.H, W = o.W, unit = H / 0.5, rnd = o.rnd, whole = B.whole(), N = B.n(G.stems[o.v ? 1 : 0], G.stems[2]), spin = rnd() * 6.283;
    for (let i = 0; i < N; i++) {
      const q = own(rnd), az = spin + i * 2.39996, far = Math.sqrt((i + 0.3) / N), rr = W * G.out * far, tall = H * S.tall * (G.tall[0] + (G.tall[1] - G.tall[0]) * q()) * (S.heads ? 1 : 0.8), way = az + 1.2 * (q() - 0.5), lean = 0.03 + 0.17 * far;
      const d0 = handDir(way, 1.5708 - lean), pts = handPath([Math.cos(az) * rr, 0, Math.sin(az) * rr], d0, _hdUnit(_hdLerp(d0, [0.1 * (q() - 0.5), 1, 0.1 * (q() - 0.5)], 0.5)), tall, B.n(8, 4), 1);
      handTube(B.pig, pts, (k) => 0.00105 * unit * (1.1 - 0.5 * k), B.n(4, 3), (k) => ink(S, Math.min(1, 0.1 + 1.3 * k)));
      const rings = S.heads ? G.rings : G.rings + 4, reach = S.heads ? G.tops[0][0] : 1;
      for (let j = 0; j < rings; j++) {
        const x = 0.07 + (reach - 0.07 - (S.heads ? 0.06 : 0)) * Math.pow((j + 0.5) / rings, 0.92), e = handAlong(pts, x), up = j / rings, size = (0.72 + 0.28 * Math.sin(3.1416 * Math.min(0.9, 0.2 + up))) * (S.heads ? 1 : 1 - 0.45 * up * up);
        ring(B, e.at, e.dir, L.ring, j * 0.785 + i, L.long * unit * S.size * size, L.lean * (S.heads ? 1 : 0.92 - 0.4 * up), S, q);
        // Short leafy shoots in the joints.
        if (j > 0 && whole && !S.dead && q() < G.shoot) for (const s of q() < 0.5 ? [1, -1] : [1]) {
          const f = handRing(e.dir, j * 0.785 + i + (s > 0 ? 0 : 3.1416), 0.6 + 0.2 * q()), sh = handPath(e.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.5)), (0.022 + 0.03 * q()) * unit, 3, 1);
          handTube(B.pig, sh, 0.0005 * unit, 3, ink(S, 1));
          for (const x2 of [0.5, 1]) { const g = handAlong(sh, x2); ring(B, g.at, g.dir, 4, x2 * 1.6, L.long * unit * 0.44 * (1.2 - 0.35 * x2), 0.85, S, q, true); }
        }
      }
      if (!S.heads) continue;
      G.tops.forEach(([x, bl, n], j) => {
        const e = handAlong(pts, x), up = j / G.tops.length;
        if (whole && !S.dead) bead(B.pig, _hdSub(e.at, _hdMul(e.dir, 0.0013 * unit)), e.dir, 0.0026 * unit, 0.00115 * unit, 6, 1, handLit(C(G.joint), 0.15), handLit(C(G.joint), 0.15));
        ring(B, e.at, e.dir, up > 0.6 ? 2 : 4, j * 1.5708 + i, L.long * unit * (0.56 - 0.38 * up), 1.05, S, q, up > 0.3);
        for (const s of [0, 1]) branch(B, e.at, e.dir, j * 1.5708 + i + s * 3.1416 + 0.3 * (q() - 0.5), bl * unit * (0.82 + 0.36 * q()), Math.max(3, Math.round(n * (0.75 + 0.45 * q()))), S, q);
      });
      const top = handAlong(pts, 1);
      bunch(B, top.at, top.dir, G.end, 0.0065 * unit, 1.15, S, q);
    }
  }

  // One branch of the standing kind's spray, `n` flowers on it: the end's bunch, and
  // at two forks a pair of branchlets with a bunch each.
  function branch(B, at, ax, az, len, n, S, q) {
    const f = handRing(ax, az, 0.62 + 0.16 * q()), pts = handPath(at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.35)), len, B.n(3, 1), 1), unit = len / 0.03, end = handAlong(pts, 1);
    handTube(B.pig, pts, (k) => 0.00055 - 0.0002 * k, 3, ink(S, 1));
    if (!B.whole()) { bunch(B, end.at, end.dir, 1, 0.004, 0, S, q); return; }
    const forks = n > 11 ? [0.45, 0.74] : n > 6 ? [0.55] : [], each = Math.max(2, Math.round(n * 0.62 / (2 * forks.length || 1)));
    let left = n;
    for (const k of forks) {
      const e = handAlong(pts, k), turn = q() * 6.283;
      ring(B, e.at, e.dir, 2, turn, 0.0055, 1.05, S, q, true);
      for (const s of [0, 3.1416]) {
        const g = handRing(e.dir, turn + s, 0.7 + 0.2 * q()), l = Math.min(0.013, len * 0.36) * (1.25 - 0.5 * k), t = _hdUnit(_hdLerp(g.t, [0, 1, 0], 0.2)), p = _hdAdd(e.at, _hdMul(t, l));
        handKite(B.pig, e.at, t, _hdPerp(t), l * 1.03, 0.0007, 0.4, ink(S, 0.9), ink(S, 1));
        bunch(B, p, t, each, 0.0047, 1.2, S, q);
        left -= each;
      }
    }
    bunch(B, end.at, end.dir, Math.max(4, left), 0.0052, 1.15, S, q);
  }

  function build(B, o) {
    const S = Object.assign({}, STAGES[o.stage] || STAGES.leaf);
    _h = 0;
    if (T.lies) lying(B, o, S); else standing(B, o, S);
  }

  // Leaves, buds, flowers; then flowers and young fruit together; then the fruit, for
  // its recorded months, or two after the flowers where none are recorded; then the
  // leaves turn. Died back, it is brown stems.
  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    const k = handPhase(month, p.bloom_start || 6, p.bloom_end || 8), f = p.fruit_start ? handPhase(month, p.fruit_start, p.fruit_end) : k - 2;
    if (k < 0) return k >= -1 ? 'budded' : 'leaf';
    if (k < 0.7) return 'flower';
    if (k <= 1) return 'late';
    return f <= 1 ? 'fruit' : 'turned';
  }

  for (const key in KINDS) HAND_MODELS[key] = {
    key: key, variants: 2, leaf: KINDS[key].green, under: KINDS[key].under, rises: { leaf: true, budded: true }, card: { texel: 0.002 },
    stage: stage, build(B, o) { T = KINDS[key]; build(B, o); } };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS, name: 'bedstraw' };
})();
