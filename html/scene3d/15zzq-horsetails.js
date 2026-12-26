// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V4.96, F369): the four horsetails. No leaves to speak of and no flowers: a
// horsetail is jointed green stems, a sheath of joined teeth round every joint, and a cone at the tip
// that sheds spores. So all four are one builder and a table (`KINDS`): what tells them apart is the
// joint (`JOINTS`), whether whorls of branches stand on it, and what bears the cone. Read from
// iNaturalist photographs (their ids in brackets); widths by the fingers in 717826190 and 369520826.
//
// COMMON HORSETAIL (Equisetum arvense), 0.4 m tall. A stand of soft green brushes.
// * The green stem: 3 mm thick, ribbed, with a whorl of 8 to 12 jointed branches a millimetre
//   thick at every joint, longest a third of the way up (5 to 12 cm) and shorter toward a bare tip.
//   Compact and rising in the sun (67583299, 500564923), long and bowed over in shade (22274097).
// * The spring stem comes first and has no green in it: flesh-coloured, a hand high, without a branch,
//   in two or three long swollen brown sheaths, black only at their teeth (189780073, 382035008). Its cone is 3 cm:
//   some ten rings of brick-tan shields with a pale fringe under each and the pale stalk between
//   (189779981). By May it has withered among the half-grown green ones (508963856, 171175104).
//
// SWAMP HORSETAIL (E. fluviatile), 1 m. A stand of smooth poles in shallow water.
// * 3 to 6 mm thick, bright yellow-green, a joint every 3 to 5 cm: a paler band edged with short
//   black teeth pressed to the stem (94317236). On three in four of them, from a third of the way up,
//   short whorls of upturned branches, longer lower down (59613366, 77161748); bare near the tip.
// * In June and July three in ten end in a blunt cone near 2 cm long, straw-yellow set with black
//   dots, in a cup of black teeth (172132181).
//
// COMMON SCOURING-RUSH (E. hyemale), 1.2 m, evergreen. A thicket of unbranched dark poles, 5 to 7 mm
//   thick. A joint every 4 to 8 cm: an ash-grey band between two black lines, the stem tan as it comes
//   out of it and green below the next (40383133, 96154808). The cone is 13 mm, black shields in a tan net, with a black point (157943232, 369520826).
//   Some grey dead sticks among them (64511598).
//
// VARIEGATED HORSETAIL (E. variegatum), 0.35 m, evergreen. A tuft of some three hundred wires, 2 mm and a little
//   over thick, a joint every 3 to 5 cm: a black band whose teeth are edged white (264115625), a small black
//   and white bud or a tiny brown cone at the tip (247984787, 717826190, 84274469).
//
// Through the year: the two that die back are green from April or May; what the frost leaves is brown
// canes, half of them broken over. The other two stand green all winter. Estimates: how many stems, how
// many bear a cone, how many are dead, the second year of a sheath. The owner has reviewed none of them.
(function () {
  const lit = (hex, through) => handLit(handRgb(hex), through == null ? 0.15 : through);
  const flat = (az) => [Math.cos(az), 0, Math.sin(az)];
  const between = (r, rnd) => r[0] + (r[1] - r[0]) * rnd();

  // Colours of their own; the greens are tints of the leaf's, which the season turns.
  const COL = {};
  const col = (hex, through) => COL[hex + through] || (COL[hex + through] = lit(hex, through));

  // A stem `len` long from `foot`, leaning `lean` toward `az`, its top bowed `bow` metres more toward `to`:
  // [place, direction] at `s` metres up it.
  function line(foot, len, az, lean, bow, to) {
    const d = handDir(az, 1.5708 - lean), o = _hdMul(flat(to), bow / (len * len));
    return (s) => [_hdAdd(foot, _hdAdd(_hdMul(d, s), _hdMul(o, s * s))), _hdUnit(_hdAdd(d, _hdMul(o, 2 * s)))];
  }

  // A tube by its rings: [[place, direction], radius, colour], and where its odd corners differ
  // (a tooth) how much lower those stand and what colour they are. `ribbed`: with the leaf
  // shader's straight lines down it (01c-leaves.js), seven round a stem, which want a seam.
  function rings(part, sides, turn, R, ribbed) {
    const base = part.pos.length / 3, u0 = _hdPerp(R[0][0][1]), m = sides + (ribbed ? 1 : 0);
    R.forEach(([[p, d], r, c, low, other], i) => {
      const u = _hdUnit(_hdSub(u0, _hdMul(d, _hdDot(u0, d)))), v = _hdCross(d, u);
      for (let j = 0; j < m; j++) {
        const a = turn + j / sides * 6.2832, odd = j % 2, q = _hdAdd(_hdMul(u, Math.cos(a) * r), _hdMul(v, Math.sin(a) * r));
        _hdVert(part, _hdAdd(p, odd && low ? _hdSub(q, _hdMul(d, low)) : q), (odd && other) || c, ribbed ? 2.8 * j / sides - 1.4 : 9, ribbed ? 2.1 + 0.8 * i / R.length : 0);
      }
    });
    for (let i = 0; i < R.length - 1; i++) for (let j = 0; j < sides; j++) {
      const a = base + i * m + j, b = base + i * m + (j + 1) % m;
      part.idx.push(a, b, a + m, b, b + m, a + m);
    }
  }
  const g = (a, b, c) => [a, b == null ? a : b, c == null ? a : c];      // a tint of the leaf's green

  // How a joint is made: [the sheath's rings, the part they go in, the stretch of stem above it]. `s` where the joint
  // is, `h` how tall its sheath, `e` where the next one is, `r` and `q` the stem's radius at both, `t` this stem's tone.
  // A fourth, where the teeth are too fine for the sheath's own corners: [part, from, how tall, how far out, how many, colour].
  const JOINTS = {
    // Ash between two black lines, the upper one what is left of the teeth; the stem comes out of it tan.
    ash: (at, s, h, e, r, q, t) => {
      const K = col('#17130f'), A = col('#9f9681'), A2 = col('#746c5d');
      return [[[at(s), r * 1.02, K], [at(s + h * 0.16), r * 1.12, A, 0, A2], [at(s + h * 0.8), r * 1.15, A, 0, A2], [at(s + h), r * 1.13, K, h * 0.13]], 'pig',
        [[at(s + h * 0.7), r * 0.98, g(1.8 * t, 1.12 * t, 1.25 * t)], [at(s + h + (e - s - h) * 0.16), r, g(1.02 * t, t, t)], [at(e), q, g(0.86 * t, 0.96 * t, 1.04 * t)]]];
    },
    // Black, and teeth edged white with a black middle.
    pied: (at, s, h, e, r, q, t) => {
      const K = col('#1a1a16'), W = col('#cbc9bb', 0.3);
      return [[[at(s), r * 1.05, K], [at(s + h * 0.62), r * 1.3, K]], 'pig',
        [[at(s + h * 0.5), r, g(1.05 * t), 0, g(0.8 * t)], [at(e), q, g(1.05 * t), 0, g(0.8 * t)]], ['pig', s + h * 0.45, h * 0.66, r * 1.3, 6, W]];
    },
    // The stem's own green, close about it, edged with a row of small black teeth. `f`: how far the water has browned it.
    close: (at, s, h, e, r, q, t, f) => {
      const K = g(0.07, 0.045, 0.08), M = (a, b, c) => g(a * t * (1 - 0.35 * f), b * t * (1 - 0.68 * f), c * t * (1 - 0.45 * f)), P = M(1.42, 1.2, 1.1);
      return [[[at(s), r * 0.97, M(0.5, 0.5, 0.5)], [at(s + h * 0.1), r * 1.06, P], [at(s + h * 0.9), r * 1.08, P]], 'leaf',
        [[at(s + h * 0.6), r * 0.98, M(1, 1, 1)], [at(e), q, M(1, 1, 1)]], ['leaf', s + h * 0.84, h * 0.4, r * 1.03, 12, K]];
    },
    // Pale green and wide, with dark brown pointed teeth standing off.
    loose: (at, s, h, e, r, q, t) => {
      const K = g(0.5, 0.2, 0.34), P = g(1.75 * t, 1.36 * t, 1.6 * t);
      return [[[at(s), r * 1.02, g(0.9 * t)], [at(s + h * 0.3), r * 1.3, P], [at(s + h * 0.62), r * 1.42, P], [at(s + h * 0.66), r * 1.45, K, h * 0.1, P], [at(s + h), r * 1.62, K, h * 0.36]], 'leaf',
        [[at(s + h * 0.4), r * 0.95, g(2.0 * t, 1.56 * t, 1.9 * t), 0, g(1.4 * t, 1.2 * t, 1.3 * t)], [at(e), q, g(1.9 * t, 1.5 * t, 1.8 * t), 0, g(1.35 * t, 1.18 * t, 1.25 * t)]]];
    },
  };
  // A jointed stem: joints at `S` (metres up `at`), `rad(k)` its radius.
  function cane(B, at, S, rad, T, tone, rnd) {
    const n = S.length - 1, turn = rnd() * 6.28;
    for (let i = 0; i < n; i++) {
      const r = rad(S[i] / S[n]), q = rad(S[i + 1] / S[n]), h = Math.min(T.sheath * 2 * r, (S[i + 1] - S[i]) * 0.55);
      const [sheath, part, stem, teeth] = JOINTS[T.joint](at, S[i], h, S[i + 1], r, q, tone, T.mud ? Math.max(0, 1 - S[i] / (S[n] * T.mud)) : 0);
      rings(B[part], T.sides, turn, sheath, T.ribs);
      if (teeth) {
        const [own, from, tall, out, m, c] = teeth, [p, d] = at(from);
        for (let j = 0; j < m; j++) { const w = handRing(d, turn + j / m * 6.2832, 1.5708); handSliver(B[own], _hdAdd(p, _hdMul(w.r, out)), d, _hdCross(w.r, d), tall, 6.2832 * out / m * 0.62, 0, c, c); }
      }
      if (T.few) stem.splice(1, 1);
      if (T.mud && S[i] < S[n] * T.mud) {
        const k = S[i] / (S[n] * T.mud), wet = handLit(_hdLerp(handRgb('#3a3222'), handRgb('#8a9a48'), Math.pow(k, 1.5)), 0.12), dim = handLit(_hdLerp(handRgb('#52482f'), handRgb('#93a552'), Math.pow(k, 1.5)), 0.12);
        for (const ring of sheath) ring[2] = dim;
        for (const ring of stem) ring[2] = wet;
        rings(B.pig, T.sides, turn, sheath, false); rings(B.pig, T.sides, turn, stem, false); continue;
      }
      if (T.olive) for (const ring of stem) ring[2] = [ring[2][0] * 1.35, ring[2][1] * 1.08, ring[2][2] * 0.9];
      rings(B.leaf, T.sides, turn, stem, T.ribs);
    }
  }
  // Where a stem `len` long has its joints: `n` stretches, the longest `at` of the way up, the last ones short.
  function joints(len, n, at, rnd) {
    const w = [];
    for (let i = 0; i < n; i++) { const k = (i + 0.5) / n; w.push((0.35 + 0.65 * Math.sin(Math.PI * Math.pow(k, Math.log(0.5) / Math.log(at)))) * (0.9 + 0.2 * rnd())); }
    const all = w.reduce((a, b) => a + b, 0), S = [0];
    for (const x of w) S.push(S[S.length - 1] + x / all * len);
    return S;
  }

  // A branch `len` long from `p`, setting out along `d0` and ending along `d1`: `n` joints, each a small trumpet
  // the next one stands in.
  function branch(B, p, d0, d1, len, r, n, t, rnd, plain) {
    const R = [], step = len / n; let c = p;
    if (plain) R.push([[p, d0], r, g(0.8 * t)]);
    for (let i = 0; i < n; i++) {
      const d = _hdUnit(_hdAdd(_hdLerp(d0, d1, (i + 0.5) / n), plain ? [plain * (rnd() - 0.5), plain * (rnd() - 0.5), plain * (rnd() - 0.5)] : [0, 0, 0])), k = 1 - 0.16 * i / n, e = _hdAdd(c, _hdMul(d, step));
      if (!plain) R.push([[c, d], r * k * 0.8, g(0.8 * t)]);
      R.push([[e, d], i === n - 1 ? r * 0.62 : r * k * (plain && i % 2 ? 0.86 : 1.34), i === n - 1 ? g(1.05 * t) : plain && i % 2 ? g(0.94 * t) : g(1.42 * t, 1.26 * t, 1.12 * t)]);
      c = e;
    }
    rings(B.leaf, 3, rnd() * 2, R);
  }

  // A cone: rings of six-sided shields standing off a stalk, each facing out. `C.tall`: how much of the way
  // to the next ring one covers. `C.sacs`: its thickness and what hangs beneath it, seen from close by.
  function cone(B, p, d, len, rad, C, rnd) {
    const n = C.rings, step = len / n, shape = (v) => rad * Math.pow(Math.sin(Math.PI * (C.low + (C.high - C.low) * v)), 0.55), core = col(C.core, 0.1), at = (y) => _hdAdd(p, _hdMul(d, y));
    rings(B.pig, 6, 0, [0, 0.12, 0.5, 0.88, 1].map((v) => [[at(len * v), d], Math.max(0.0002, shape(v) * (v < 1 ? C.stalk : 0.3)), core]));
    for (let i = 0; i < n; i++) {
      const v = (i + 0.5) / n, r = shape(v), m = Math.max(5, Math.round(6.2832 * r / C.wide)), w = C.wide * (C.broad || 0.52), h = step * 0.5 * C.tall;
      for (let j = 0; j < m; j++) {
        const q = handRing(d, (j + (i % 2) * 0.5 + 0.16 * (rnd() - 0.5)) / m * 6.2832, 1.5708), side = _hdCross(d, q.r), k = 0.84 + 0.32 * rnd();
        const up = _hdUnit(_hdAdd(d, _hdMul(q.r, 0.9 * (0.45 - v) - (C.hat || 0)))), c = _hdAdd(at(len * v), _hdMul(q.r, r * 1.04)), F = handLit(_hdMul(handRgb(C.face), k), 0.15), E = handLit(_hdMul(handRgb(C.edge), k), 0.15), base = B.pig.pos.length / 3;
        _hdVert(B.pig, c, F, 9, 0);
        for (const [x, y] of [[-1, 0], [-0.5, -1], [0.5, -1], [1, 0], [0.5, 1], [-0.5, 1]]) _hdVert(B.pig, _hdAdd(_hdAdd(c, _hdMul(q.r, -r * 0.07)), _hdAdd(_hdMul(side, x * w), _hdMul(up, y * h))), E, 9, 0);
        for (let e = 0; e < 6; e++) B.pig.idx.push(base, base + 1 + e, base + 1 + (e + 1) % 6);
        if (!C.sacs) continue;
        const under = col(C.sacs, 0.4), s0 = B.pig.pos.length / 3;
        for (const [x, y] of [[-1, 0], [-0.5, -1], [0.5, -1], [1, 0]]) { const o = _hdAdd(_hdAdd(c, _hdMul(q.r, -r * 0.07)), _hdAdd(_hdMul(side, x * w), _hdMul(up, y * h))); _hdVert(B.pig, o, E, 9, 0); _hdVert(B.pig, _hdAdd(o, _hdAdd(_hdMul(q.r, -r * 0.2), _hdMul(d, -h * 0.75))), under, 9, 0); }
        for (let e = 0; e < 3; e++) { const a = s0 + e * 2; B.pig.idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); }
      }
    }
    handStar(B.pig, at(len * 1.01), d, rnd(), 6, [shape(0.97) * 0.8, -shape(0.97) * 0.35], null, col(C.face), col(C.edge));
    if (C.point) handTube(B.pig, [at(len * 0.97), at(len + C.point)], (k) => rad * 0.28 * (1 - k) + 0.0001, 5, col(C.tip, 0.1), 0);
  }

  // The spring stem that bears it: flesh-coloured, without a branch, in two or three long swollen sheaths, brown, their pointed teeth black.
  function fertile(B, at, len, r, T, rnd, spent) {
    const K = col(spent ? '#5a3f2c' : '#2f1a12'), F = col(spent ? '#b08d62' : '#d9a67c', 0.3), S = col(spent ? '#94683f' : '#c98a58', 0.25), S2 = col(spent ? '#7d5533' : '#a8602f', 0.25), n = rnd() < 0.3 ? 3 : 2, turn = rnd() * 6;
    rings(B.pig, 8, turn, [0, 0.3, 0.6, 1].map((k) => [at(len * k), r * (1 - 0.25 * k), F]));
    for (let i = 0; i < n; i++) {
      const s = len * ((n === 2 ? 0.2 : 0.08) + 0.36 * i + 0.05 * rnd()), h = 0.0185 + 0.005 * rnd();
      rings(B.pig, 14, turn, [[at(s), r * 1.02, F], [at(s + h * 0.14), r * 1.25, S], [at(s + h * 0.6), r * 1.55, S2], [at(s + h * 0.63), r * 1.57, K, h * 0.14, S2], [at(s + h), r * 1.6, K, h * 0.36]]);
    }
    const [p, d] = at(len);
    if (!spent) cone(B, p, d, T.cone.len * (0.85 + 0.3 * rnd()), T.cone.rad, T.cone, rnd);
    else rings(B.pig, 6, 0, [[at(len), r * 1.1, F], [at(len + T.cone.len * 0.4), T.cone.rad * 0.7, K], [at(len + T.cone.len * 0.7), 0.0004, K]]);
  }

  const KINDS = {
    'equisetum arvense': {
      leaf: '#6a9a4c', joint: 'loose', sides: 6, ribs: true, sheath: 2.3, rad: [0.0017, 0.0007], stems: [14, 5], foot: 0.3, lean: [0.03, 0.2], tall: [0.72, 1], n: 14, long: 0.42,
      cone: { len: 0.031, rad: 0.0044, rings: 10, wide: 0.0021, broad: 0.72, tall: 0.56, hat: 0.45, low: 0.24, high: 0.93, stalk: 0.6, core: '#e3b498', face: '#c4705a', edge: '#d98f74', sacs: '#f0dcc6' },
    },
    'equisetum fluviatile': {
      leaf: '#83aa45', joint: 'close', sides: 4, ribs: true, sheath: 1.25, rad: [0.0042, 0.0013], stems: [54, 20], foot: 0.5, lean: [0.012, 0.09], tall: [0.55, 1], n: 26, long: 0.46, mud: 0.34, bears: 0.2,
      cone: { len: 0.0185, rad: 0.0043, rings: 10, wide: 0.0022, tall: 0.62, low: 0.2, high: 0.93, stalk: 0.96, core: '#e8d49a', face: '#1b1610', edge: '#4e3f24' },
    },
    'equisetum hyemale': {
      leaf: '#4b6b49', joint: 'ash', sides: 5, ribs: true, sheath: 1.35, rad: [0.0034, 0.0024], stems: [130, 34], foot: 0.38, lean: [0.015, 0.11], tall: [0.72, 1], n: 15, long: 0.4, bears: 0.36,
      cone: { len: 0.0165, rad: 0.0044, rings: 8, wide: 0.0028, broad: 0.55, tall: 0.96, low: 0.26, high: 0.97, stalk: 0.95, core: '#a5815a', face: '#17120e', edge: '#2e241b', point: 0.0024, tip: '#15110d' },
    },
    'equisetum variegatum': {
      leaf: '#507049', joint: 'pied', sides: 4, sheath: 2.0, rad: [0.00132, 0.00098], stems: [330, 90], foot: 0.36, lean: [0.02, 0.24], tall: [0.5, 1], n: 7, long: 0.42, bears: 0.14,
      cone: { len: 0.0062, rad: 0.0016, rings: 5, wide: 0.0014, tall: 0.86, low: 0.3, high: 0.97, stalk: 0.96, core: '#6f5a44', face: '#17120f', edge: '#2b2119', point: 0.0014, tip: '#15110d' },
    },
  };

  const OLIVE = Object.assign({}, KINDS['equisetum hyemale'], { olive: true });      // one stem in eight is yellower
  const PLAIN = Object.assign({}, KINDS['equisetum hyemale'], { sides: 4, few: true });      // three in four of the thicket stand among the others, and are cut from less

  // Where stem `i` of `n` stands, and how it leans.
  function stand(i, n, R, T, rnd) {
    const k = Math.sqrt((i + 0.5) / n), az = i * 2.39996 + 0.9 * (rnd() - 0.5), r = R * k * (0.85 + 0.3 * rnd());
    return { foot: [Math.cos(az) * r, 0, Math.sin(az) * r], k: k, az: az + 1.4 * (rnd() - 0.5), lean: T.lean[0] + T.lean[1] * k * (0.35 + 0.9 * rnd()), to: rnd() * 6.283 };
  }

  // Common Horsetail: soft brushes of ascending branches, the longest low down.
  function brushes(B, o, T) {
    const { rnd, H, W, stage } = o, whole = B.whole(), R = W * T.foot, young = stage === 'spring' || stage === 'cones';
    if (stage === 'cones' || stage === 'spring') {
      const n = whole ? (stage === 'cones' ? 12 : 7) : 5;
      for (let i = 0; i < n; i++) {
        const q = stand(i, n, R * 1.1, T, rnd), len = Math.min(0.42 * H, 0.17) * (0.62 + 0.38 * rnd()) * (stage === 'spring' ? 0.9 : 1), at = line(q.foot, len, q.az, q.lean * (stage === 'spring' ? 2 : 1), 0.012 * rnd(), q.to), r = 0.0019 + 0.0005 * rnd();
        if (whole) fertile(B, at, len, r, T, rnd, stage === 'spring');
        else rings(B.pig, 4, 0, [[at(0), r, col('#d9a67c', 0.3)], [at(len), r, col('#d9a67c', 0.3)], [at(len + 0.012), 0.004, col('#c0623c')], [at(len + 0.028), 0.001, col('#c0623c')]]);
      }
    }
    const size = stage === 'spring' ? 0.52 : 1, count = stage === 'cones' ? 0 : whole ? T.stems[0] : T.stems[1];   // the green ones come up as the others wither
    for (let i = 0; i < count; i++) {
      const q = stand(i, count, R, T, rnd), len = H * size * between(T.tall, rnd) * (1 - 0.14 * q.k), lax = young ? 0.1 : 0.35 + 0.65 * rnd();
      const at = line(q.foot, len, q.az, q.lean, 0.05 * len, q.to), n = Math.max(5, Math.round(T.n * (0.45 + 0.55 * size))), S = joints(len, n, T.long, rnd), tone = 0.88 + 0.24 * rnd(), rad = (k) => (T.rad[0] + (T.rad[1] - T.rad[0]) * k) * (0.8 + 0.2 * size);
      if (stage === 'rest') continue;
      if (whole) {
        cane(B, at, S, rad, T, tone, rnd);
        rings(B.leaf, 6, 0, [[at(len - 0.0004), rad(1), g(tone)], [at(len + 0.004), rad(1) * 0.9, g(1.2 * tone)], [at(len + 0.009), 0.0001, g(0.7 * tone)]]);
      }
      else rings(B.leaf, 3, 0, [[at(0), rad(0), g(1)], [at(len * 0.6), rad(0.6), g(1)], [at(len), rad(1), g(1)]]);
      for (let j = whole ? 2 : 3; j < n - 1; j += whole ? 1 : 2) {
        const k = S[j] / len, m = whole ? Math.round(8 + 4 * rnd()) : 5, [p, d] = at(S[j] + 0.0008), turn = rnd() * 6.283, r = rad(k);
        // The longest a third of the way up and arching over, and shorter to the tip, where one is as long as the stretch of stem above it.
        const reach = 0.114 * Math.min(1, H / 0.4) * Math.min(1, W / 0.3) * (0.3 + 0.7 * size) * (k < 0.34 ? 0.66 + 0.34 * k / 0.34 : 0.2 + 0.8 * Math.pow(1 - (k - 0.34) / 0.66, 1.5));
        for (let b = 0; b < m; b++) {
          const w = handRing(d, turn + (b + 0.7 * rnd()) / m * 6.283, (k < 0.5 ? 0.9 : 1.2) + 0.4 * rnd()), l = reach * (0.6 + 0.55 * rnd());
          const up = handRing(d, turn + b / m * 6.283, 0.42 + 0.45 * rnd()).t, out = _hdUnit(_hdAdd(w.r, [0, -0.2 - 1.1 * rnd(), 0]));
          if (whole) branch(B, _hdAdd(p, _hdMul(w.r, r)), w.t, _hdLerp(up, out, lax * Math.max(0.12, 1.1 - 1.4 * k)), l, 0.00064, Math.max(4, Math.min(8, Math.round(l / 0.011))), tone * (0.92 + 0.2 * rnd()), rnd, 0.26);
          else handSliver(B.leaf, p, _hdUnit(_hdAdd(w.t, _hdMul(w.r, 0.4))), _hdCross(d, w.r), l * 0.95, 0.0016, 0, g(1), g(1));
        }
      }
    }
    if (stage === 'rest') fallen(B, o, T);
  }

  // What the frost leaves of the two that die back: brown canes, some broken over.
  function fallen(B, o, T) {
    const { rnd, H, W } = o, n = B.n(Math.round(T.stems[0] * 0.7), 5);
    for (let i = 0; i < n; i++) {
      const q = stand(i, n, W * T.foot, T, rnd), len = H * (0.18 + 0.45 * rnd()), at = line(q.foot, len, q.az, Math.min(q.lean * 1.4 + 0.08 * rnd(), Math.max(0.02, (0.52 * W - _hdLen(q.foot)) / len)), 0.06 * len, q.to), c = col(['#6d5a40', '#8a7654', '#4d3f30', '#a08c66'][i % 4], 0.1), r = T.rad[0] * 0.75;
      if (!B.whole()) { rings(B.pig, 3, 0, [[at(0), r, c], [at(len), r, c]]); continue; }
      const S = joints(len, Math.max(3, Math.round(T.n * len / H)), 0.5, rnd), R = [];
      for (let j = 0; j < S.length - 1; j++) R.push([at(S[j]), r * 1.15, col('#2f261c', 0.1)], [at(S[j] + r * 1.5), r * 1.1, c], [at(S[j + 1] - 0.0004), r, c]);
      rings(B.pig, 5, 0, R);
      if (rnd() < 0.45) {                                    // its upper part hangs from the break
        const [p] = at(len), down = _hdUnit([Math.cos(q.az), -0.55 - 0.6 * rnd(), Math.sin(q.az)]), l = Math.max(0.01, Math.min(len * 0.9, W * 0.22, p[1] / -down[1] * 0.96, (0.76 * W - Math.hypot(p[0], p[2])) / Math.hypot(down[0], down[2])));
        rings(B.pig, 5, 0, [[[p, down], r, c], [[_hdAdd(p, _hdMul(down, l * 0.5)), down], r * 0.9, c], [[_hdAdd(p, _hdMul(down, l)), down], r * 0.5, c]]);
      }
    }
  }

  // The three that stand as bare poles: a thicket of stems, some with a cone at the tip, and on most of the swamp
  // horsetail's short whorls of branches.
  function poles(B, o, T) {
    const { rnd, H, W, stage } = o, whole = B.whole(), n = whole ? T.stems[0] : T.stems[1], swamp = T.joint === 'close';
    if (stage === 'rest' && swamp) return fallen(B, o, T);
    for (let i = 0; i < n; i++) {
      const q = stand((i * 0.618034 % 1) * n | 0, n, W * T.foot, T, rnd), dead = !swamp && rnd() < 0.07, len = H * between(T.tall, rnd) * (dead ? 0.4 + 0.5 * rnd() : 1) * (1 - 0.12 * q.k), over = T.joint !== 'pied' && rnd() < 0.3, bow = (T.joint === 'pied' ? 0.03 + 0.17 * rnd() : 0.02 + 0.05 * rnd()) * len;
      // (Three in ten of the two tall ones lean back across the others.)
      const at = line(q.foot, len, over ? q.az + 3.1416 : q.az, Math.min(q.lean * (dead ? 2.2 : over ? 1.5 : 1), Math.asin(Math.min(0.9, Math.max(0.03, (0.76 * W - _hdLen(q.foot) - bow) / len)))), bow, q.to);
      const bears = !dead && stage === 'cones' && (i * 0.7549 + 0.31) % 1 < (T.bears || 0.4), top = bears && swamp ? 0.0024 : T.rad[1];      // (a stem that bears one is stout to its tip)
      const thick = 0.78 + 0.4 * rnd(), rad = (k) => (T.rad[0] + (top - T.rad[0]) * Math.pow(k, swamp ? 1.6 : 1)) * thick, tone = 0.8 + 0.4 * rnd(), olive = T.joint === 'ash' && i % 8 === 3;
      if (!whole) { rings(B.leaf, 3, 0, [[at(0), rad(0), g(tone)], [at(len * 0.5), rad(0.5), g(tone)], [at(len), rad(1), g(tone)]]); continue; }
      const S = joints(len, Math.max(4, Math.round(T.n * (0.55 + 0.45 * len / H))), T.long, rnd);
      if (dead) {
        const c = col(['#9a8a70', '#7d6b52', '#b5a688'][i % 3], 0.1), R = [];
        for (let j = 0; j < S.length - 1; j++) R.push([at(S[j]), rad(0.3) * 1.12, col('#2a221a')], [at(S[j] + rad(0) * 1.6), rad(0.3) * 1.05, c], [at(S[j + 1] - 0.0004), rad(0.3) * 0.95, c]);
        rings(B.pig, 5, 0, R);
        continue;
      }
      cane(B, at, S, rad, olive ? OLIVE : T.joint === 'ash' && i % 4 ? PLAIN : T, tone, rnd);
      const [p, d] = at(len);
      if (bears) {
        const r = rad(1), K = col('#17130f'), big = 0.85 + 0.3 * rnd(), R = T.cone.rad * big;
        if (swamp) {                                         // on a short pale stalk, out of a sheath with black teeth, a yellow ring at its foot
          rings(B.leaf, 10, 0, [[at(len - 0.0012), r, g(1.1)], [at(len + 0.0024), r * 1.12, g(1.5, 1.3, 1.3)], [at(len + 0.003), r * 1.17, g(0.1, 0.07, 0.1), 0.0008, g(1.5, 1.3, 1.3)], [at(len + 0.0072), r * 1.32, g(0.1, 0.07, 0.1), 0.0034]]);
          rings(B.pig, 7, 0, [[at(len), r * 0.66, col('#c9c67c', 0.3)], [at(len + 0.0085), r * 0.68, col('#dcd596', 0.3)], [at(len + 0.0088), R * 0.62, col('#d9c25e', 0.3)], [at(len + 0.0102), R * 0.64, col('#cfae4a', 0.3)]]);
        } else if (T.joint === 'ash') rings(B.pig, 10, 0, [[at(len - 0.001), r * 1.04, K], [at(len + 0.0006), r * 1.2, col('#8d8473')], [at(len + 0.0026), R * 0.86, col('#6d5a4a')], [at(len + 0.0028), R * 0.9, K, 0.0008, col('#6d5a4a')], [at(len + 0.0056), R * 1.12, col('#2b1a14'), 0.0026, K]]);
        else rings(B.pig, 10, 0, [[at(len - 0.0008), r * 1.1, K], [at(len + 0.0004), r * 1.5, K], [at(len + 0.0012), R * 0.96, K, 0, col('#6d6a60')], [at(len + 0.0033), R * 1.16, col('#dcdacd', 0.3), 0.0012, K]]);
        cone(B, _hdAdd(p, _hdMul(d, swamp ? 0.0098 : T.joint === 'ash' ? 0.0016 : 0.0006)), d, T.cone.len * big, R, T.cone, rnd);
      } else {                                               // a stem without one ends in the closed teeth of its last joint
        const r = rad(1);
        rings(T.joint === 'pied' ? B.pig : B.leaf, T.joint === 'pied' ? 6 : 5, 0, T.joint === 'pied'      // (a spindle striped black and white lengthwise, 247984787)
          ? [[at(len - 0.0008), r * 1.15, col('#1a1a16')], [at(len + 0.0022), r * 1.5, col('#bfbcae', 0.2), 0, col('#1d1b17')], [at(len + 0.0046), r * 1.05, col('#bfbcae', 0.2), 0, col('#1d1b17')], [at(len + 0.0074), 0.0002, col('#3d392f')]]
          : [[at(len - 0.001), r * 1.05, g(0.2, 0.12, 0.2)], [at(len + r * 2), r * 0.9, g(0.5, 0.36, 0.4)], [at(len + r * 5), 0.0002, g(0.2, 0.12, 0.2)]]);
      }
      if (!swamp || bears || i % 4 === 1) continue;
      // Three in four of the rest are whorled from a third of the way up nearly to the tip, longest below.
      const from = 0.32 + 0.12 * rnd(), to = 0.95 + 0.04 * rnd(), long = 0.03 * (0.85 + 0.35 * rnd()) * Math.min(1, W / 0.3);
      for (let j = 1; j < S.length - 1; j++) {
        const k = S[j] / len;
        if (k < from || k > to) continue;
        const [c, e] = at(S[j] + 0.0006), m = Math.round(10 + 2 * rnd()), turn = rnd() * 6.283, l = long * (1.05 - 0.72 * (k - from) / (to - from));
        for (let b = 0; b < m; b++) {
          if (rnd() < 0.08) continue;
          const w = handRing(e, turn + (b + 0.25 * rnd()) / m * 6.283, 1.05 + 0.2 * rnd()), u = handRing(e, turn + b / m * 6.283, 0.55).t;
          branch(B, _hdAdd(c, _hdMul(w.r, rad(k))), w.t, u, l * (0.8 + 0.3 * rnd()), 0.00075, l > 0.031 ? 2 : 1, tone * 1.05, rnd, 0.16);
        }
      }
    }
  }

  function model(key) {
    const T = KINDS[key], brush = key === 'equisetum arvense', evergreen = T.joint === 'ash' || T.joint === 'pied';
    const stage = (p, month) => {
      if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
      if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
      const ph = handPhase(month, ...(brush ? [4, 5] : evergreen ? [5, 8] : [6, 7]));
      return ph < 0 || ph > 1 ? 'leaf' : brush && ph > 0.5 ? 'spring' : 'cones';
    };
    return {
      key: key, variants: 2, leaf: T.leaf, flowerless: true, skin: 'glaucous', stage: stage, card: { texel: 0.0016 }, rises: evergreen ? {} : { leaf: true },
      build: (B, o) => (brush ? brushes : poles)(B, o, T),
    };
  }
  HAND_MODELS['equisetum arvense'] = model('equisetum arvense');
  HAND_MODELS['equisetum fluviatile'] = model('equisetum fluviatile');
  HAND_MODELS['equisetum hyemale'] = model('equisetum hyemale');
  HAND_MODELS['equisetum variegatum'] = model('equisetum variegatum');
})();
