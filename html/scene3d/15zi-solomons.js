// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The false Solomon's seals, made by hand (V4.60, F369) ──────────────────
//
// *Maianthemum amplexicaule*: an arching, unbranched stem with broad pleated
// leaves in two rows, and a plume of tiny white stars at its end that turns
// into a hanging bunch of red berries. The first of its family; kin are rows
// of the same table (KINDS): a head with no side arms, as the star-flowered
// one's, is arms one flower long. Built on 15j-byhand.js's pen from the
// owner's picked photographs (iNaturalist photo ids).
//
// The owner, on the reference page, 21 December 2026: *"The real flower is
// more delicate and lacey, less blobby than the visual"*. (No part ticked.)
//
//   * **the flower** (531803747, 689939500, enlarged): what is seen is not
//     petals but six white stamens, flat, broad in the middle and narrow at
//     both ends, three millimetres long, spread as a star six across with a
//     cream dot at each tip. Six narrower sepals lie between them, two thirds
//     as long; in the middle a round greenish ovary, pink in the older flowers;
//   * **the plume** (531803747, 206722958): six centimetres by five, on a pale
//     green axis, a dozen side arms counted from one side (fourteen are drawn),
//     the lowest the longest, a flower every two millimetres along each: about
//     115 counted from one side in the first photograph. Each star stands on
//     its own stalk of a millimetre or two, clear of the next, so that the leaf
//     behind shows through: that is the lace. It opens from its foot up and
//     from each arm's foot out; the buds are creamy beads (206722958);
//   * **the leaf** (413067836, 615025924, 219447642): ten or eleven to a stem,
//     left and right by turns, seventeen centimetres by seven, two and a half
//     times as long as wide, broadest below the middle, its round foot clasping
//     the stem with no stalk, its tip drawn out; pleated lengthwise in three to
//     five deep folds with finer lines between; held level or a little up and
//     arched over, the upper ones smaller;
//   * **the plant** (280519953, 232653302, 206722958): stems from a creeping
//     root, a hand's breadth or two apart, bare for the lowest quarter, leaning
//     and arching over at the top, all of them a little one way;
//   * **the fruit** (413067836, 219447642, 4111124, 320075380): some forty
//     round berries (twenty-seven counted from one side) seven millimetres
//     across on the plume's own arms, which turn wine-red; bronze speckled with
//     red, then red, then a clear dark red; the head hangs over with their
//     weight.
//
// **Through the year**, from the months recorded (in flower May and June, in
// fruit August and September): furled shoots in April; the plume opening from
// its foot in May; all of it out in June, the oldest hearts pink; green
// berries in July, one for every three flowers; bronze and red ones through
// the fruiting months; in winter dry stems, a few leaves hanging.
//
// Estimates, stated (P9): how many stems a grown plant has (seven, five of
// them in flower; the catalogue records three) and which way they lean, that a
// third of the flowers set fruit, that a head's berries are of every ripeness
// at once in both months, how the shoots stand in April (none is
// photographed), that any stem still stands in winter, and every colour, read
// off the photographs by eye and by the owner's clicks. The photographs carry
// no scale: lengths are read against the recorded height. The speckles, a fifth
// of a millimetre, are drawn as blotches.

(function () {
  const UP = [0, 1, 0], DOWN = [0, -1, 0];
  // What a kind is made of. A pair of numbers that is a length is metres, and
  // a share of the plant's height: the smaller is drawn.
  // `stems`: how many, how many of them flower, how far from the middle their
  //   feet stand (of the width), how much they all lean one way (against 1
  //   outward), how far they lean at the foot and at the top (radians, the
  //   middle one and the outermost), how much shorter the last is than the
  //   first, how thick at foot and tip, how far each joint steps aside (m).
  // `leaf`: how many, between what shares of the stem, their length, width (of
  //   their length), size at the foot, the middle and the top; how far off the
  //   stem they stand at foot and top; how far they turn their face up; how
  //   far they rise and then droop (radians); how deep they are pleated.
  // `head`: its length, its side arms, the lowest one's length, the way from a
  //   flower to the next, a flower's own stalk, the axis's thickness (m).
  // `star`: a stamen's length, width (of its length), how far it spreads
  //   (radians), its dot and the ovary (m), a sepal's length (of a stamen's).
  // `berry`: its radius, and the share of the flowers that set one.
  const KINDS = {
    'maianthemum amplexicaule': {
      green: '#5f9646',
      stems: { n: 7, heads: 5, foot: 0.23, sweep: 0.55, lean: [0.06, 0.2], arch: [0.55, 0.9], short: 0.4, thick: [0.0029, 0.0014], zig: 0.0016 },
      leaf: { n: 11, from: 0.22, to: 0.965, len: [0.172, 0.215], wide: 0.42, size: [0.72, 1, 0.6], off: [1.08, 0.62], flat: 0.7, rise: 0.3, droop: 0.75, pleat: 0.09 },
      head: { long: [0.064, 0.08], arms: 14, arm: [0.023, 0.0288], gap: 0.00175, stalk: 0.0017, thick: 0.0011 },
      star: { len: [0.0031, 0.0039], wide: 0.33, spread: 1.2, dot: 0.00036, heart: 0.00052, small: 0.68 },
      berry: { rad: [0.0033, 0.0041], set: 0.34 },
      col: { stem0: '#98a862', stem1: '#b4cb78', axis: '#d3e4ae', arm: '#dce8c4', star: '#fbfcf9', small: '#e3ead4', dot: '#eedf98', heart: '#dce6c4', pink: '#e0a196',
             bud: '#e6e6a2', green: '#93b45a', tan: '#a5814c', red: '#b03a28', ripe: '#a6121c', wine: '#7c3446', dry: '#9c8560' } },
  };
  let T = KINDS['maianthemum amplexicaule'];     // the kind being built
  function colours() {
    if (!T.C) { T.C = {}; for (const k in T.col) T.C[k] = handRgb(T.col[k]); }
    return T.C;
  }
  const sz = (v, m) => Math.min(v[0], m * v[1]);
  const lit = (c, t, k) => [c[0] * k, c[1] * k, c[2] * k, t];

  // ── the leaf ──
  // A blade from `o` on the stem along `dir`, its face to `up`: pleated along
  // its length, arched over, its foot curled round the stem. Its lines are the
  // leaf shader's parallel ones; the first number, stretched to 1.45 at the
  // edge, gives eight of them for four.
  const OUT = handOutline(0.42, 0.1, 1.12, 0.5);
  function blade(B, o, dir, up, len, wid, rise, droop, shade, rnd) {
    const part = B.leaf, rows = B.n(11, 3), cols = B.n(8, 2), ph = rnd() * 6.283, b = part.pos.length / 3, t = _hdUnit(dir);
    const s = _hdUnit(_hdCross(up, t)), m = _hdCross(t, s), turn = (x) => rise - (rise + droop) * Math.pow(x, 1.15), P = T.leaf.pleat;
    let c = o.slice();
    for (let i = 0; i <= rows; i++) {
      const x = Math.pow(i / rows, 1.5), a = turn(x), f = _hdAdd(_hdMul(t, -Math.sin(a)), _hdMul(m, Math.cos(a))), w = 0.5 * wid * OUT(x);
      if (i) { const x0 = Math.pow((i - 1) / rows, 1.5), g = turn((x + x0) / 2); c = _hdAdd(c, _hdMul(_hdAdd(_hdMul(t, Math.cos(g)), _hdMul(m, Math.sin(g))), len * (x - x0))); }
      for (let j = 0; j <= cols; j++) {
        const u = -1 + 2 * j / cols, ridge = cols > 2 && j % 2 ? 1 : 0;
        const z = -0.2 * u * u + P * ridge + 0.1 * Math.abs(u) * Math.sin(8 * x + ph + u) + 0.9 * u * u * Math.max(0, 1 - x / 0.12);
        const v = shade * (0.9 + 0.14 * x) * (ridge ? 1.05 : u && Math.abs(u) < 1 ? 0.9 : 1);
        _hdVert(part, _hdAdd(c, _hdAdd(_hdMul(s, w * u), _hdMul(f, w * z))), [v * 0.98, v, v * 0.95], 1.45 * u, 2 + x);
      }
    }
    for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) {
      const a = b + i * (cols + 1) + j, e = a + cols + 1;
      part.idx.push(a, e, a + 1, a + 1, e, e + 1);
    }
  }

  // ── the flowers and the fruit ──
  // A stalk too thin to be round: one flat strip from `a` to `e`.
  function ribbon(part, a, e, w, c, turn) {
    const d = _hdUnit(_hdSub(e, a)), s = _hdMul(_hdTurn(_hdPerp(d), d, turn), w * 0.5), b = part.pos.length / 3;
    for (const p of [a, e]) { _hdVert(part, _hdSub(p, s), c, 9, 0); _hdVert(part, _hdAdd(p, s), c, 9, 0); }
    part.idx.push(b, b + 1, b + 2, b + 1, b + 3, b + 2);
  }
  // A bead: a foot, a ring round its middle, a tip.
  function bead(part, o, ax, len, wid, sides, c, ct) {
    const U0 = _hdPerp(ax), V0 = _hdCross(ax, U0), b = part.pos.length / 3, m = _hdAdd(o, _hdMul(ax, len * 0.5));
    _hdVert(part, o, c, 9, 0); _hdVert(part, _hdAdd(o, _hdMul(ax, len)), ct || c, 9, 0);
    for (let j = 0; j < sides; j++) {
      const an = j * 6.2832 / sides;
      _hdVert(part, _hdAdd(m, _hdAdd(_hdMul(U0, Math.cos(an) * wid), _hdMul(V0, Math.sin(an) * wid))), c, 9, 0);
    }
    for (let j = 0; j < sides; j++) { const p = b + 2 + j, q = b + 2 + (j + 1) % sides; part.idx.push(b, q, p, p, q, b + 1); }
  }
  // One flower facing `ax`: six flat stamens in a star, each creased along its
  // middle, a dot at its tip; six sepals between them; the round ovary, as
  // pink as `old` (0 to 1). `shut`: just opening, its stamens up in a cup.
  function star(B, o, ax, H, shut, old, rnd) {
    const F = T.star, C = colours(), part = B.pig, L = sz(F.len, H) * (0.9 + 0.2 * rnd()) * (shut ? 0.75 : 1), spin = rnd() * 6.283, tint = 0.93 + 0.12 * rnd(), g = L / F.len[0];
    for (let k = 0; k < 6; k++) {
      const f = handRing(ax, spin + k * 1.0472 + 0.25 * (rnd() - 0.5), shut ? 0.45 : F.spread + 0.4 * (rnd() - 0.5)), s = _hdCross(f.n, f.t), b = part.pos.length / 3;
      const v = tint * (1.1 + 0.2 * rnd()), w = L * F.wide * 0.5, c = lit(C.star, 0.5, v), l = L * (0.92 + 0.16 * rnd());
      const put = (a, u, z, q) => _hdVert(part, _hdAdd(o, _hdAdd(_hdMul(f.t, a), _hdAdd(_hdMul(s, u), _hdMul(f.n, z)))), q, 9, 0);
      put(0.05 * l, 0, 0, c); put(0.54 * l, -w, -0.5 * w, c); put(l, 0, 0, c); put(0.54 * l, w, -0.5 * w, c);
      const d = F.dot * g, y = lit(C.dot, 0.4, v);
      put(l - d, 0, 0.1 * d, y); put(l, -d, 0.5 * d, y); put(l + d, 0, 0.1 * d, y); put(l, d, 0.5 * d, y);
      part.idx.push(b, b + 2, b + 1, b, b + 3, b + 2, b + 4, b + 6, b + 5, b + 4, b + 7, b + 6);
      if (!shut) {
        const h = handRing(ax, spin + (k + 0.5) * 1.0472, F.spread + 0.25), r = _hdCross(h.n, h.t), e = part.pos.length / 3, q = lit(C.small, 0.5, v), sl = F.small * L;
        _hdVert(part, _hdSub(o, _hdMul(r, 0.7 * w)), q, 9, 0); _hdVert(part, _hdAdd(o, _hdMul(r, 0.7 * w)), q, 9, 0); _hdVert(part, _hdAdd(o, _hdMul(h.t, sl)), q, 9, 0);
        part.idx.push(e, e + 1, e + 2);
      }
    }
    const r = F.heart * g * (old ? 1.2 : 1), c = old ? handMix(C.heart, C.pink, old) : C.heart;
    bead(part, _hdSub(o, _hdMul(ax, 0.1 * r)), ax, 2.3 * r, r, 5, lit(c, 0.3, 1), lit(c, 0.3, 1.08));
  }
  // A berry of radius `r` on its stalk's end: green (`red` under 0), or from bronze (0) to dark red (1), blotched.
  function berry(B, o, ax, r, red, rnd) {
    const C = colours(), far = handMix(C.red, C.ripe, 2 * red - 1);
    handLathe(B.pig, o, ax, handEgg(2 * r, r, 5, 1, 0.42), 8, () =>
      lit(red < 0 ? C.green : handMix(C.tan, far, 2.2 * red + 0.9 * (rnd() - 0.4)), 0.15, 0.92 + 0.16 * rnd()));
  }

  // The head: its axis from `o` along `d`, side arms round it, flowers close
  // along each. In fruit the arms are the same, with a berry where one set.
  function plume(B, o, d, S, H, rnd) {
    const P = T.head, C = colours(), k = sz(P.long, H) / P.long[0], kind = S.head;
    const len = P.long[0] * k * (kind === 'bud' ? 0.7 : 1) * (0.9 + 0.2 * rnd()), n = P.arms, spin = rnd() * 6.283;
    const wine = kind === 'ripe' ? 0.85 : kind === 'green' ? 0.15 : 0;
    const ca = kind === 'dry' ? C.dry : handMix(C.axis, C.wine, wine), cb = kind === 'dry' ? C.dry : handMix(C.arm, C.wine, wine);
    const ax = handPath(o, d, _hdUnit(_hdLerp(d, S.sag ? DOWN : UP, S.sag ? 0.55 : 0.4)), len, B.n(6, 2), 1);
    handTube(B.pig, ax, (x) => (x ? P.thick * k * (1 - 0.55 * x) : T.stems.thick[1] * Math.min(1, H / 0.6)), B.n(6, 3),
             (x) => lit(kind === 'dry' ? ca : handMix(C.stem1, ca, 3 * x), 0.3, 1), 1);
    for (let i = 0; i < n; i++) {
      const x = i / (n - 1), q = handAlong(ax, 0.06 + 0.92 * x), l = P.arm[0] * k * (kind === 'bud' ? 0.62 : 1) * (1 - 0.72 * Math.pow(x, 1.6)) * (0.8 + 0.35 * rnd());
      const f = handRing(q.dir, spin + i * 2.39996 + 0.4 * (rnd() - 0.5), 1.2 - 0.5 * x);
      const arm = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, S.sag ? DOWN : q.dir, 0.3)), l, B.n(3, 1), 1);
      if (!B.whole()) {
        const c = lit(wine > 0.5 ? C.red : kind === 'green' ? C.green : C.star, 0.4, 0.95);
        if (kind !== 'dry') for (const g of [1, 0.45]) bead(B.pig, handAlong(arm, g).at, f.t, 0.0055 * k, 0.0032 * k, 3, c);
        continue;
      }
      handTube(B.pig, arm, (y) => P.thick * k * (0.42 - 0.12 * y), 3, lit(cb, 0.35, 1));
      if (kind === 'dry') continue;
      const m = Math.max(1, Math.round(l / (P.gap * k) * (kind === 'bud' ? 1.4 : 1))), turn = rnd() * 6.283;
      for (let j = 0; j < m; j++) {
        const y = (j + 1) / m, s = handAlong(arm, 0.1 + 0.9 * y), g = handRing(s.dir, turn + j * 2.39996, j === m - 1 ? 0.15 : 1.25 - 0.3 * y).t;
        const when = 0.55 * x + 0.45 * y + 0.16 * (rnd() - 0.5);
        const set = rnd() < T.berry.set, e = _hdAdd(s.at, _hdMul(g, P.stalk * k * (0.7 + 0.6 * rnd())));
        if ((kind === 'green' || kind === 'ripe') && !set) continue;
        ribbon(B.pig, s.at, e, 0.0005 * k, lit(cb, 0.35, 1), j);
        if (kind === 'green') berry(B, e, g, sz(T.berry.rad, H) * (0.5 + 0.15 * rnd()), -1, rnd);
        else if (kind === 'ripe') berry(B, e, g, sz(T.berry.rad, H) * (0.85 + 0.25 * rnd()), 0.15 + 0.85 * rnd(), rnd);
        else if (kind === 'bud' || when > S.open + 0.12) {
          const z = k * (kind === 'bud' ? 0.8 : 1);
          bead(B.pig, e, g, 0.0025 * z, 0.0012 * z, 5, lit(C.bud, 0.4, 0.9 + 0.2 * rnd()));
        }
        else star(B, e, g, H, when > S.open, when < S.old ? 0.5 + 0.5 * rnd() : 0, rnd);
      }
    }
  }

  // By stage: the share of the leaves, what the head carries, how far up and out
  // it has opened (`open`) and grown old (`old`), whether the berries weigh it
  // down (`sag`), how far a shoot's leaves are unrolled (`furl`).
  const STAGES = {
    leaf:   { leaves: 1 },
    budded: { leaves: 1, head: 'bud', open: 0, furl: 0.55 },
    flower: { leaves: 1, head: 'open', open: 0.62, old: 0 },
    full:   { leaves: 1, head: 'open', open: 0.95, old: 0.3 },
    late:   { leaves: 1, head: 'green' },
    seed:   { leaves: 1, head: 'ripe', sag: 1 },
    dry:    { leaves: 0.4, head: 'dry', sag: 1, dry: 1 },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, C = colours(), Q = T.stems, G = T.leaf, tops = [], furl = S.furl || 1;
    const L = sz(G.len, H), ns = Q.n - (S.dry ? 2 : 0), spin = rnd() * 6.283;
    for (let i = 0; i < ns; i++) {
      // It leans out from the middle, and all of them a little one way.
      const g = i / (Q.n - 1), a2 = spin + 1.2 + i * 2.39996, r2 = i ? W * Q.foot * (0.45 + 0.55 * Math.sqrt(g)) : 0;
      const az = i ? Math.atan2(Math.sin(a2) + Q.sweep * Math.sin(spin), Math.cos(a2) + Q.sweep * Math.cos(spin)) + 0.5 * (rnd() - 0.5) : spin;
      const right = [-Math.sin(az), 0, Math.cos(az)];
      const l0 = Q.lean[0] + (Q.lean[1] - Q.lean[0]) * Math.sqrt(g), l1 = Q.arch[0] + (Q.arch[1] - Q.arch[0]) * Math.sqrt(g) + 0.1 * (rnd() - 0.5);
      const d0 = handDir(az, 1.571 - l0), d1 = handDir(az, 1.571 - l1), tall = H * (1 - Q.short * g) * (0.97 + 0.03 * rnd()) * (S.dry ? 0.8 : 1), has = i < Q.heads;
      const over = has ? sz(T.head.long, H) : 0, up = handPath([0, 0, 0], d0, d1, 1, 24, 1.25), len = (tall - over * Math.cos(l1)) / Math.max(0.3, up[24][1]);
      // The first and tallest carries its head near the middle, a little short of it, for in fruit it hangs past:
      // its foot stands behind that by as much as it leans.
      const back = i ? 0 : Math.hypot(up[24][0], up[24][2]) * len + 0.85 * over, foot = [Math.cos(a2) * r2 - Math.cos(az) * back, Math.sin(a2) * r2 - Math.sin(az) * back];
      // The berries' weight bends a stem lower, and a shoot stands nearly straight; neither is longer for it, nor moves its foot.
      const one = S.sag ? handPath([0, 0, 0], d0, handDir(az, 1.571 - l1 - 0.15), 1, 24, 1.25)
        : S.furl ? handPath([0, 0, 0], handDir(az, 1.571 - 0.35 * l0), handDir(az, 1.571 - 0.35 * l1), 1, 24, 1.25) : up;
      const pts = one.map((p, j) => _hdAdd([foot[0] + p[0] * len, p[1] * len, foot[1] + p[2] * len], _hdMul(right, Q.zig * (j % 4 < 2 ? 1 : -1) * Math.min(1, j / 8))));
      // The light plant is the shadow: the same stems and leaves, plainer.
      const line = B.whole() ? pts.filter((p, j) => j % 2 === 0) : pts.filter((p, j) => j % 8 === 0), shade = 0.88 + 0.2 * rnd();
      handTube(B.pig, line, (k) => (Q.thick[0] + (Q.thick[1] - Q.thick[0]) * k) * Math.min(1, H / 0.6), B.n(6, 3),
               (k) => lit(S.dry ? C.dry : handMix(C.stem0, C.stem1, k), 0.15, 1));
      for (let j = 0; j < G.n; j++) {
        const y = j / (G.n - 1), r1 = rnd(), r2 = rnd(), r3 = rnd(), r4 = rnd(), q = handAlong(pts, G.from + (G.to - G.from) * y), sd = j % 2 ? 1 : -1;
        const a = (G.off[0] + (G.off[1] - G.off[0]) * y) * furl * furl + 0.24 * (r1 - 0.5), across = _hdMul(right, sd);
        const dir = _hdUnit(_hdAdd(_hdMul(q.dir, Math.cos(a)), _hdMul(across, Math.sin(a))));
        const face = _hdUnit(_hdLerp(_hdSub(_hdMul(q.dir, Math.sin(a)), _hdMul(across, Math.cos(a))), UP, G.flat));
        const size = y < 0.4 ? G.size[0] + (G.size[1] - G.size[0]) * y / 0.4 : G.size[1] + (G.size[2] - G.size[1]) * (y - 0.4) / 0.6;
        const l = L * size * (0.92 + 0.16 * r2);
        if (S.dry && r3 > S.leaves) { rnd(); continue; }
        blade(B, q.at, S.dry ? _hdUnit(_hdLerp(dir, DOWN, 0.6)) : dir, _hdTurn(face, dir, 0.5 * (r4 - 0.5)),
              l * (S.dry ? 0.7 : 1), l * G.wide * (1.06 - 0.2 * y) * (S.dry ? 0.35 : furl),
              G.rise * (1 - y * y) + 0.2 * (r3 - 0.5), G.droop * (1.2 - 0.5 * y) * furl * furl + (S.sag ? 0.5 : 0) + 0.4 * (r2 - 0.5), shade * (0.92 + 0.16 * r4), rnd);
      }
      if (has && S.head) tops.push(handAlong(pts, 1));
    }
    for (const e of tops) plume(B, e.at, e.dir, S, H, rnd);
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 6);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.6) return 'flower';
    if (ph <= 1) return 'full';
    // The berries: green until the months recorded for them, ripening through those.
    return p.fruit_start && handPhase(month, p.fruit_start, p.fruit_end || p.fruit_start) < 0 ? 'late' : 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      // Coming up in spring it is the summer's plant, shorter.
      rises: { leaf: true, budded: true }, leafAt: { dry: '#97805a' }, card: { texel: 0.0025 },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();
