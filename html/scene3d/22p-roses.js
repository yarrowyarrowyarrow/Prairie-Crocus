// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── One open flower among the leaves, and what it leaves, made by hand: the
//    Shrubby Cinquefoil (V4.66, F369) ───────────────────────────────────────
//
// A shrub here is the body the app grows for it (03d-woody.js). This is the one
// part its model sets on that body's shoot ends (22k-woodyparts.js), through its
// year: **a spray**, one to a few flowers, buds and seed cups on stalks of their
// own from the end of a leafy shoot. Built on 15j-byhand.js's pen from
// photographs (iNaturalist photo ids).
//
// **The Shrubby Cinquefoil**, *Dasiphora fruticosa* (the owner: *"Petals should
// be more round than pointy."*):
//   * in flower (89356357, 86982931, 22186391, 470443938): 2.4 to 3 cm across,
//     five petals as wide as they are long and round, their shoulders just
//     touching, bright yellow, in a very shallow cup; some twenty-odd stamens
//     with yellow stalks and orange-brown heads in a ring round a domed, hairy,
//     green-yellow middle; five green pointed sepals and five narrower bracts
//     behind. An old flower is orange-yellow and crumpled. One to three open at a
//     shoot's end, with buds and shut cups beside them, turned every way but
//     mostly up and out, all over the plant (102915988: some hundred to be seen
//     on a dome 70 cm across);
//   * past flower (470443938, 235572426, 435120696): the sepals fold over again
//     into a pleated ball 8 to 10 mm across, green, then tan and pink, the narrow
//     bracts standing out between them;
//   * in winter (373766261, 348172800, 350547125, 59750605): the cups open
//     brown, a five-pointed star round a fuzzy tan button, in bunches of three to
//     nine on the bare twig ends until spring. Nothing is recorded as fruit for
//     it, so this is the part at `rest` and no month is called its fruit.
//
// Estimates, stated (P9): what share of a shrub's shoot ends carry a spray, how
// many buds and cups stand beside a flower, and every colour, read off the
// photographs by eye. The catalogue's colours are not changed.

(function () {
  // What differs from kind to kind. len, wid: the box a spray is built in (m).
  // spread, far, carry: as 22k-woodyparts.js and 22m-cherries.js have them.
  // sprays: by stage, by variant, what stands on the shoot's end, each [what, the
  // way it leans (radians round the shoot, from the card's side toward the sky),
  // how far it leans from the shoot, its stalk (m)]. No two lean alike, for a
  // flower seen only from its edge is a line.
  // open: the flower: across (m); petal, its outline (`petal`): width by its
  // length, how round, how far out it is widest, its notch [depth, width]; lean,
  // how flat it lies; hollow, how far its end rises; crumple, how much its edge
  // waves; stamens [how many, how long, how far out they stand, how far they lean,
  // the head's length]; middle [radius, height]; sepal [length, width, how far
  // back]: all by the flower's radius.
  const KINDS = {
    'dasiphora fruticosa': {
      len: 0.05, wid: 0.09, spread: 1, back: 0, cups: true,
      sprays: {
        bud: [[['bud', 0.4, 0.5, 0.008], ['bud', 3.4, 0.7, 0.006]], [['bud', 2.6, 0.5, 0.009]], [['bud', 1.6, 0.4, 0.008], ['bud', 4.6, 0.8, 0.006]]],
        flower: [[['flower', 0.4, 1.0, 0.017], ['bud', 3.6, 0.55, 0.011]],
                 [['flower', 2.75, 1.0, 0.018], ['flower', 0.7, 0.62, 0.021], ['cup', 4.7, 0.95, 0.011]],
                 [['flower', 1.6, 0.85, 0.018], ['cup', 4.3, 0.75, 0.013], ['bud', 5.6, 0.6, 0.009]]],
        late: [[['flower', 0.5, 0.95, 0.017], ['cup', 3.3, 0.5, 0.014], ['cup', 4.8, 1.0, 0.011]],
               [['cup', 2.8, 0.55, 0.015], ['cup', 0.6, 0.75, 0.013], ['cup', 4.6, 0.7, 0.011]],
               [['old', 1.8, 0.8, 0.017], ['cup', 4.2, 0.6, 0.014], ['cup', 5.8, 0.8, 0.01]]],
        rest: [[['star', 0.4, 0.75, 0.012], ['star', 2.3, 0.6, 0.015], ['star', 3.9, 0.9, 0.01], ['star', 5.2, 0.55, 0.014]],
               [['star', 2.9, 0.8, 0.013], ['star', 0.9, 0.7, 0.012], ['star', 4.8, 0.7, 0.011]],
               [['star', 1.5, 0.7, 0.014], ['star', 0.1, 1.0, 0.011], ['star', 3.2, 0.95, 0.011], ['star', 4.6, 0.8, 0.013], ['star', 1.0, 0.15, 0.018]]],
      },
      open: { across: 0.027, petal: { wid: 0.88, round: 0.98, far: 0.86, notch: [0.02, 0.3] }, lean: 1.36, hollow: 0.16, crumple: 0.03,
              stamens: [26, 0.27, 0.13, 0.75, 0.095], middle: [0.15, 0.13], sepal: [0.6, 0.27, 1.75] },
      cup: 0.0044, star: 0.0056, thread: 0.00042,
      carry: { bud: [0.24, 420], flower: [0.22, 420], late: [0.24, 420], rest: [0.3, 420], ends: { bud: 0.24, flower: 0.2, late: 0.24, rest: 0.16 } },
      petal: ['#ffda00', '#ffd200', '#ffde08'], base: '#efbe00', edge: '#ffe628', old: '#d29a20', stamen: '#f2cf20', anther: '#c08022',
      middle: '#c6b840', middle2: '#a9ac3e', sepal: '#8fa552', sepal2: '#b0b860', bract: '#86a04e', stalk: '#a56a4c',
      cup1: '#aeb95a', cup2: '#c9cc82', tan: '#cfa98a', star1: '#b57656', star2: '#6c402c', bract2: '#674433', button: '#b28c5e', wood: '#6f5546',
    },
  };
  let T = KINDS['dasiphora fruticosa'];        // the kind being built

  function colours() {
    if (!T.C) {
      T.C = {};
      for (const name in T) {
        if (typeof T[name] === 'string' && T[name][0] === '#') T.C[name] = handRgb(T[name]);
        else if (Array.isArray(T[name]) && typeof T[name][0] === 'string') T.C[name] = T[name].map(handRgb);
      }
    }
    return T.C;
  }

  // ── small shapes ──────────────────────────────────────────────────────────
  // A bead of six triangles: an anther, the same from any side.
  function bead(part, o, ax, len, rad, c) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), at = part.pos.length / 3, mid = _hdAdd(o, _hdMul(ax, len * 0.5));
    _hdVert(part, o, c, 9, 0);
    for (let j = 0; j < 3; j++) {
      _hdVert(part, _hdAdd(mid, _hdAdd(_hdMul(U, rad * Math.cos(j * 2.0944)), _hdMul(V, rad * Math.sin(j * 2.0944)))), c, 9, 0);
    }
    _hdVert(part, _hdAdd(o, _hdMul(ax, len)), c, 9, 0);
    for (let j = 0; j < 3; j++) part.idx.push(at, at + 1 + (j + 1) % 3, at + 1 + j, at + 4, at + 1 + j, at + 1 + (j + 1) % 3);
  }
  // One triangle: `wid` across at its foot, a point at its end.
  function dart(part, p, t, side, len, wid, c0, c1, bk) {
    const at = part.pos.length / 3, h = _hdMul(side, wid / 2);
    _hdVert(part, _hdAdd(p, h), c0, 9, 0, bk); _hdVert(part, _hdAdd(p, _hdMul(t, len)), c1 || c0, 9, 0, bk); _hdVert(part, _hdSub(p, h), c0, 9, 0, bk);
    part.idx.push(at, at + 1, at + 2);
  }

  // A broad petal: a fan from its foot at `o`, along `f.t`, its face to `f.n`,
  // `L` long. S: `wid`, its width by its length; `round`, 1 a circle that passes
  // through its foot, more a narrower foot; `far`, under 1 its widest part
  // further out; `notch` [how deep, how wide] at the middle of its end.
  // lift(y, x, a): how far it stands off its own plane, all by its length;
  // col(y, a): its colour, y along it and a from one edge (-1) to the other (1).
  function petal(P, o, f, L, S, rows, cols, lift, col, back) {
    const side = _hdCross(f.n, f.t), at = P.pos.length / 3;
    _hdVert(P, o, col(0, 0), 9, 0, back);
    for (let i = 1; i <= rows; i++) {
      for (let j = 0; j <= cols; j++) {
        const a = -1 + 2 * j / cols, th = a * 1.46, s = i / rows;
        const out = s * Math.pow(Math.cos(th), S.round) * (1 - S.notch[0] * Math.exp(-th * th / (S.notch[1] * S.notch[1])));
        const y = Math.pow(out * Math.cos(th), S.far), x = out * Math.sin(th) * S.wid;
        _hdVert(P, _hdAdd(o, _hdAdd(_hdAdd(_hdMul(f.t, L * y), _hdMul(side, L * x)), _hdMul(f.n, L * lift(y, x, a)))), col(y, a), 9, 0, back);
      }
    }
    for (let j = 0; j < cols; j++) P.idx.push(at, at + 1 + j, at + 2 + j);
    for (let i = 1; i < rows; i++) {
      for (let j = 0; j < cols; j++) {
        const a = at + 1 + (i - 1) * (cols + 1) + j, e = a + cols + 1;
        P.idx.push(a, e, a + 1, a + 1, e, e + 1);
      }
    }
  }

  // The sepals behind a flower or round a bud: `n` pointed leaves of the calyx.
  function sepals(B, o, ax, r, turn, S, n, c, tip) {
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, turn + k * 6.2832 / n, S[2] + 0.12 * Math.sin(turn * 3 + k * 2.4));
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, r * 0.07)), f.t, f.n, { len: r * S[0], wid: r * S[1], rows: B.n(3, 1), cols: B.n(2, 1), cup: 0.5,
        profile: (x) => (x < 0.3 ? 0.75 + 0.25 * x / 0.3 : Math.pow(Math.max(0, 1 - (x - 0.3) / 0.7), 0.75)), bend: [0, -0.3],
        col: (x) => handLit(handMix(c, tip, x), 0.35) });
    }
  }

  // ── an open flower ────────────────────────────────────────────────────────
  // At `o`, facing along `ax`. `old`: its petals crumpled and gone over.
  function flower(B, o, ax, turn, v, old, rnd) {
    const C = colours(), F = T.open, P = B.pig, r = F.across / 2 * (0.93 + 0.14 * rnd()), whole = B.whole(), hue = old ? C.old : C.petal[v];
    const rows = whole ? 3 : 1, cols = whole ? 10 : 4;
    for (let k = 0; k < 5; k++) {
      const a = Math.sin(turn * 7 + k * 2.1), b = Math.sin(turn * 11 + k * 3.7), f = handRing(ax, turn + (k + 0.05 * b) * 1.2566, F.lean + 0.1 * a - (old ? 0.3 + 0.25 * b : 0));
      const wave = F.crumple * (old ? 5 : 1), tone = 1 - 0.05 * (0.5 + 0.5 * b);
      petal(P, _hdAdd(o, _hdMul(f.r, r * 0.05)), f, r * 0.96 * (1 + 0.03 * a), F.petal, rows, cols,
            // Hollow, one edge laid over the next petal's, and its margin waved.
            (y, x, q) => F.hollow * y * y - 0.1 * x + wave * y * y * Math.sin(q * 6 + k * 2 + turn * 3) + (old ? 0.25 * x * x * y : 0),
            (y, q) => handLit(_hdMul(handMix(handMix(C.base, hue, 0.15 + y * 2.2), C.edge, old ? 0 : 0.35 * Math.max(0, y - 0.6) * (1 - q * q)), tone * (1 - 0.04 * (0.5 + 0.5 * Math.cos(q * 22)) * (whole ? 1 : 0))), 0.85));
    }
    const M = F.middle, S = F.stamens;
    if (!whole) {
      handLathe(P, o, ax, [[r * 0.03, r * (S[2] + S[1] * 0.62)], [r * 0.12, r * 0.12], [r * 0.14, 0]], 5, (k) => handLit(handMix(C.anther, C.middle, k * 1.6), 0.4));
      return;
    }
    handLathe(P, o, ax, [[r * 0.01, r * M[0]], [r * M[1] * 0.6, r * M[0] * 0.86], [r * M[1], r * M[0] * 0.4], [r * M[1] * 1.06, 0]], 7, (k, a) => handLit(handMix(C.middle2, C.middle, 0.3 + 0.7 * k + 0.2 * Math.sin(a * 3)), 0.4));
    for (let i = 0; i < S[0]; i++) {
      const ring = (i * 5 % 7) / 6, f = handRing(ax, turn + i * 2.39996, S[3] + 0.45 * (ring - 0.5) + (old ? -0.3 : 0));
      const foot = _hdAdd(o, _hdAdd(_hdMul(f.r, r * S[2] * (0.9 + 0.35 * ring)), _hdMul(ax, r * 0.02))), long = r * S[1] * (0.82 + 0.32 * ((i * 3) % 5) / 4), side = _hdCross(ax, f.r);
      dart(P, _hdAdd(foot, _hdMul(f.t, long)), _hdMul(f.t, -1), i % 2 ? side : f.n, long, r * 0.03, handLit(C.stamen, 0.6), handLit(C.stamen, 0.6));
      bead(P, _hdAdd(foot, _hdMul(f.t, long * 0.97)), _hdUnit(_hdAdd(f.t, _hdMul(side, i % 2 ? 0.7 : -0.7))), r * S[4], r * S[4] * 0.36, handLit(old ? C.star2 : C.anther, 0.3));
    }
    sepals(B, o, ax, r, turn + 0.6283, F.sepal, 5, C.sepal, C.sepal2);
    if (T.cups) sepals(B, o, ax, r, turn, [F.sepal[0] * 0.9, F.sepal[1] * 0.5, F.sepal[2] + 0.1], 5, C.bract, C.sepal);
  }

  // ── the cinquefoil's cups ─────────────────────────────────────────────────
  // Its five sepals folded shut, a pleated ball of radius `r`: a bud with the
  // yellow at its tip, or the cup a flower has dropped from, green going tan
  // (`ripe` 0 to 1). Five narrow bracts stand out between the pleats.
  function ball(B, o, ax, r, turn, ripe, yellow) {
    const C = colours(), P = B.pig, whole = B.whole(), U = _hdPerp(ax), V = _hdCross(ax, U), n = whole ? 10 : 5, at = P.pos.length / 3;
    const rings = whole ? [[0, 0.25], [0.28, 0.78], [0.72, 1], [1.2, 0.9], [1.55, 0.5], [1.68, 0.02]] : [[0, 0.35], [0.7, 1], [1.62, 0.1]];
    const c1 = handMix(C.cup1, C.tan, ripe), c2 = handMix(C.cup2, C.sepal, 0.5 * (1 - ripe));
    rings.forEach((q, i) => {
      const k = i / (rings.length - 1);
      for (let j = 0; j < n; j++) {
        // Each sepal's edge laid over the next, drawn round as it closes.
        const a = turn + j * 6.2832 / n + 0.9 * k * k, fold = whole && j % 2 ? 0.86 : 1;
        const p = _hdAdd(o, _hdAdd(_hdMul(ax, r * q[0]), _hdAdd(_hdMul(U, r * q[1] * fold * Math.cos(a)), _hdMul(V, r * q[1] * fold * Math.sin(a)))));
        const c = whole ? (j % 2 ? _hdMul(c1, 0.6) : c2) : handMix(c1, c2, 0.5);
        _hdVert(P, p, handLit(yellow && k > 0.78 ? handMix(c, C.petal[0], yellow) : k < 0.2 ? handMix(c, C.stalk, 0.3) : c, 0.3), 9, 0);
      }
    });
    for (let i = 0; i < rings.length - 1; i++) for (let j = 0; j < n; j++) { const a = at + i * n + j, b = at + i * n + (j + 1) % n; P.idx.push(a, b, a + n, b, b + n, a + n); }
    for (let k = 0; k < (whole ? 5 : 3); k++) {
      const f = handRing(ax, turn + (k + 0.5) * 6.2832 / (whole ? 5 : 3), 0.75 + 0.25 * Math.sin(k * 2.7 + turn));
      if (whole) handSheet(P, _hdAdd(o, _hdMul(f.r, r * 0.45)), f.t, f.n, { len: r * 1.7, wid: r * 0.42, rows: 2, cols: 1, profile: (x) => (x < 0.5 ? 0.8 + 0.4 * x : 1.6 - 1.4 * x), bend: [-0.2, 0.5], col: (x) => handLit(handMix(C.bract, C.cup2, 0.6 * x), 0.3) });
      else dart(P, _hdAdd(o, _hdMul(f.r, r * 0.3)), f.t, _hdCross(ax, f.r), r * 1.8, r * 0.5, handLit(C.bract, 0.3));
    }
  }

  // The same cup dried and open, as it stands all winter: a brown star round a
  // fuzzy tan button.
  function star(B, o, ax, r, turn, rnd) {
    const C = colours(), P = B.pig, whole = B.whole(), open = 0.75 + 0.3 * rnd(), warm = rnd();
    const inside = handLit(handMix(C.star1, C.star2, 0.45 * warm), 0.3), outside = handMix(C.star2, C.bract2, warm);
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, turn + k * 1.2566, open + 0.15 * Math.sin(k * 3.1 + turn));
      if (whole) {
        handSheet(P, _hdAdd(o, _hdMul(f.r, r * 0.16)), f.t, f.n, { len: r * 1.12, wid: r * 0.74, rows: 3, cols: 2, cup: 0.7, bend: [0.35, -0.65],
          profile: (x) => (x < 0.4 ? 0.62 + 0.38 * x / 0.4 : Math.pow(Math.max(0, 1 - (x - 0.4) / 0.6), 0.8)),
          col: (x) => handLit(handMix(inside, C.button, 0.35 * (1 - x)), 0.3), back: () => outside });
        const g = handRing(ax, turn + (k + 0.5) * 1.2566, open + 0.35);
        dart(P, _hdAdd(o, _hdMul(g.r, r * 0.3)), g.t, _hdCross(ax, g.r), r * 0.85, r * 0.26, handLit(outside, 0.15));
      } else dart(P, o, f.t, _hdCross(ax, f.r), r * 1.12, r * 0.95, inside, handLit(outside, 0.2), outside);
    }
    if (whole) handLathe(P, _hdAdd(o, _hdMul(ax, r * 0.08)), ax, [[0, r * 0.3], [r * 0.2, r * 0.36], [r * 0.36, r * 0.2], [r * 0.4, 0]], 7, (k, a) => handLit(handMix(C.star2, C.button, 0.4 + 0.5 * k + 0.25 * Math.sin(a * 3)), 0.2));
    else dart(P, _hdAdd(o, _hdMul(ax, r * 0.3)), _hdPerp(ax), _hdCross(ax, _hdPerp(ax)), r * 0.35, r * 0.6, handLit(C.button, 0.2));
  }

  // ── through the year ──────────────────────────────────────────────────────
  function build(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % 3, all = T.sprays[st] || T.sprays.flower, dry = st === 'rest';
    all[v].forEach((one, i) => {
      const [what, az, lean, long] = one, tilt = lean + 0.16 * (rnd() - 0.5), way = az + 0.3 * (rnd() - 0.5);
      const d1 = [Math.cos(way) * Math.sin(tilt), Math.cos(tilt), Math.sin(way) * Math.sin(tilt)], d0 = _hdUnit(_hdAdd(d1, [0, 1.3, 0]));
      const pts = handPath([0, 0, 0], d0, d1, long * (0.92 + 0.16 * rnd()), B.n(4, 1), 1), end = pts[pts.length - 1];
      const wood = handLit(dry ? C.wood : i ? C.stalk : handMix(C.stalk, C.sepal, 0.3), 0.12);
      if (B.whole()) handTube(B.pig, pts, (k) => T.thread * (1.3 - 0.3 * k), 4, wood);
      else dart(B.pig, end, _hdMul(d1, -1), _hdPerp(d1), long, T.thread * 3, wood);
      const turn = rnd() * 6.283;
      if (what === 'flower' || what === 'old') flower(B, end, d1, turn, v, what === 'old', rnd);
      else if (what === 'bud') ball(B, end, d1, T.cup * (st === 'bud' ? 0.62 : 0.72 + 0.2 * rnd()), turn, 0, st === 'bud' ? 0.15 : 0.75);
      else if (what === 'cup') ball(B, end, d1, T.cup * (0.94 + 0.16 * rnd()), turn, st === 'late' ? 0.25 + 0.6 * rnd() : 0.1, 0);
      else if (what === 'star') star(B, end, d1, T.star * (0.88 + 0.24 * rnd()), turn, rnd);
    });
  }

  // The cinquefoil's year: in flower for as long as is recorded, its last month
  // with more cups than flowers, and its cups at rest on it until it is in leaf again.
  function cupYear(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return '';       // nearly gone, it carries none
    const y = woodyYear(p, month);
    if (y.bloom === null) return '';
    if (y.bloom >= 0 && y.bloom <= 1) return y.bloom < 1 ? 'flower' : 'late';
    return y.bloom < 0 && y.bloom > -1.5 && !y.bare ? 'bud' : 'rest';
  }

  for (const key in KINDS) {
    const K = KINDS[key];
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: K.spread,
      parts: [{
        name: 'spray', len: K.len, wid: K.wid, variants: 3, far: K.far || 'cross', tile: 128, stage: cupYear,
        sit: { share: (s) => (K.carry[s] || [0, 0])[0], most: (s) => (K.carry[s] || [0, 0])[1], ends: (s) => (K.carry.ends[s] || 0),
               how: 'along', back: K.back },
        build: (B, o) => { T = K; build(B, o); },
      }],
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: cupYear, KINDS: KINDS };
})();
