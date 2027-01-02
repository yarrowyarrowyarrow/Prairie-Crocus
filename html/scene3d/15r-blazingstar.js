// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Two blazingstars, made by hand: the meadow one (V4.49, F369) and, at the
//    end of the file, the dotted one (V5.15, F501) ───────────────────────────
//
// *Liatris ligulistylis*. The owner, on the reference page, 21 December 2026:
// *"The flower is quite intricate. Celina Waldrens is the best
// representation. THe body of the plant is really a single stalk with leaves
// coming off"*. Drawn until now as a green plume of fern with no flower to
// speak of.
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the head** (418567551, 415207196, 544162146): a button 3 cm across.
//     It opens from its rim inward: at the rim pale lilac tubes, each letting
//     out two long thread-like style branches, bright purple, curling every
//     way, a shaggy fringe; at the middle the florets still shut, dark
//     maroon beads in a spiral. Under it a round cup of broad blunt bracts,
//     green with dark red ragged edges; shut, the head is a maroon ball;
//   * **the spire** (463464304, 415192197): the heads stand off the top
//     third of the stem on short thick stalks, the topmost the largest and
//     the first to open, the ones below it following;
//   * **the plant** (26394767, 152259635, 158435147): one stout stem, red
//     and hairy, crowded all round with narrow leaves that are long at the
//     ground and shorter and shorter upward;
//   * **in seed** (324602683, 415200711): each head a tan puff.
//
// **Through the year**, from the months recorded for it (flowering August and
// September): the leafy stem coming up; maroon buds in July; the upper heads
// open in August; in September the upper heads in seed and the lower open;
// all puffs in October; the bare stem holding them in winter.
//
// Estimates, stated (P9): the stems of a grown plant (two, or one: the owner
// says a single stalk, the catalogue records three), the heads on a stem
// (nine), the florets drawn open on a head (36), and every colour here, read
// off the photographs by eye and by the owner's clicks.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = {
        style0: handRgb('#a556e0'), style1: handRgb('#c88cf0'), tube: handRgb('#e2d0f0'),
        shut0: handRgb('#34102c'), shut1: handRgb('#7c3aa8'),
        bract0: handRgb('#748c50'), bract1: handRgb('#6a2244'), ball: handRgb('#7a2c4a'),
        stem0: handRgb('#7c4658'), stem1: handRgb('#8b9a68'), hair: handRgb('#f0ede8'),
        puff: handRgb('#d9c7a6'), spent: handRgb('#8f6f7c'), dry: handRgb('#6f5f50'),
      };
    }
    return K;
  }

  // The cup of bracts under a head: broad, blunt, green with dark red edges.
  function cup(B, o, ax, R, dry) {
    const C = colours();
    handLathe(B.pig, o, ax, [[0, R * 0.35], [R * 0.35, R * 0.88], [R * 0.8, R], [R * 1.05, R * 0.86]], B.n(8, 5),
              (k) => handLit(dry ? C.dry : handMix(C.bract0, C.bract1, 0.2 + 0.5 * k), 0.15));
    if (!B.whole() || dry) return;
    for (let row = 0; row < 3; row++) {
      for (let j = 0; j < 7; j++) {
        const f = handRing(ax, j * 0.898 + row * 0.45, 0.5 - 0.12 * row);
        const at = _hdAdd(o, _hdAdd(_hdMul(ax, R * (0.12 + 0.3 * row)), _hdMul(f.r, R * (0.72 + 0.12 * row))));
        handSheet(B.pig, at, f.t, f.n, {
          len: R * 0.62, wid: R * 0.62, rows: 2, cols: 2, profile: handOutline(0.62, 0.75, 0.45, 1), bend: [0, -0.5],
          col: (x, u) => handLit(handMix(C.bract0, C.bract1, Math.min(1, Math.pow(x, 1.6) + 0.5 * u * u * x)), 0.3) });
      }
    }
  }

  // A head at `o` facing `ax`. `state`: 'bud' (a maroon ball), 'open' with
  // `share` of its florets out (from the rim inward), 'spent', or 'seed'.
  function head(B, o, ax, R, state, share, dry, rnd) {
    const C = colours();
    if (state === 'bud') {
      handLathe(B.pig, o, ax, handEgg(R * 1.7, R * 0.82, B.n(5, 3), 0.85, 0.7), B.n(8, 5),
                (k, an) => handLit(handMix(C.bract0, C.ball, Math.min(1, 0.35 + 0.8 * k + 0.15 * Math.sin(an * 4 + k * 9))), 0.15));
      return;
    }
    cup(B, o, ax, R, dry);
    const top = _hdAdd(o, _hdMul(ax, R * 1.0));
    if (state === 'seed') {
      for (let j = 0; j < B.n(10, 4); j++) {
        const f = handRing(ax, j * 2.39996, 0.1 + 0.9 * (j / 10));
        handSheet(B.fuzz, top, f.t, f.n, { len: R * 1.5, wid: R * 1.8, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
                                           col: () => handLit(dry ? handMix(C.puff, C.dry, 0.35) : C.puff, 0.95) });
      }
      return;
    }
    const spent = state === 'spent';
    // The middle: florets still shut, dark, beaded.
    handLathe(B.pig, top, ax, [[-R * 0.1, R * 0.86], [R * 0.2, R * 0.74], [R * 0.36, R * 0.4], [R * 0.42, 0]], B.n(8, 5),
              (k) => handLit(spent ? C.spent : handMix(C.shut0, C.shut1, 0.15 * k), 0.15));
    const shut = spent ? 0 : Math.round(16 * (1 - share));
    if (B.whole()) {
      for (let i = 0; i < shut; i++) {
        const d = handRing(ax, i * 2.39996, 0.08 + 0.8 * Math.sqrt((i + 0.5) / 16)).t;
        handLathe(B.pig, _hdAdd(top, _hdMul(d, R * 0.36)), _hdUnit(_hdAdd(d, ax)), [[0, R * 0.07], [R * 0.09, R * 0.085], [R * 0.2, 0]], 4,
                  () => handLit(C.shut1, 0.2));
      }
    }
    // The open florets, from the rim in: a pale tube and its two curling threads.
    const n = Math.max(4, Math.round(B.n(36, 12) * (spent ? 0.8 : share)));
    for (let i = 0; i < n; i++) {
      const th = 1.25 - 0.95 * (i / n) * (spent ? 1 : share), d = handRing(ax, i * 2.39996 + rnd() * 0.4, th).t;
      const from = _hdAdd(top, _hdMul(d, R * 0.5));
      if (B.whole()) {
        handTube(B.pig, [from, _hdAdd(from, _hdMul(d, R * 0.45))], R * 0.045, 3, handLit(spent ? C.spent : C.tube, 0.6));
      }
      const c0 = spent ? C.spent : C.style0, c1 = spent ? handMix(C.spent, C.puff, 0.4) : C.style1;
      for (let j = 0; j < B.n(2, 1); j++) {
        const curl = (rnd() - 0.5) * (spent ? 5 : 3.2), tw = (rnd() - 0.5) * 5;
        handSheet(B.pig, _hdAdd(from, _hdMul(d, R * 0.4)), _hdUnit(_hdAdd(d, _hdMul(handRing(d, rnd() * 6.283, 1.571).t, 0.35))),
                  handRing(d, rnd() * 6.283, 1.571).t, {
          len: R * (spent ? 0.8 : 1.3 + 0.7 * rnd()), wid: R * 0.06 * B.n(1, 3.2), rows: B.n(5, 2), cols: 1, profile: () => 1,
          bend: (x) => curl * x * x, twist: (x) => tw * x,
          col: (x) => handLit(handMix(c0, c1, B.whole() ? x : 0.25 * x), B.whole() ? 0.7 : 0.4) });
      }
    }
  }

  // What the heads are doing by stage, from the top one (0) down: the topmost
  // opens first.
  const STAGES = {
    leaf:   null,
    budded: () => ['bud', 0],
    flower: (t) => (t < 0.25 ? ['open', 1] : t < 0.6 ? ['open', 0.55] : ['bud', 0]),
    late:   (t) => (t < 0.3 ? ['seed', 0] : t < 0.5 ? ['spent', 0] : ['open', 0.9]),
    seed:   () => ['seed', 0],
    dry:    () => ['seed', 0],
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const what = STAGES[st], dry = st === 'dry', R = 0.0105 * B.n(1, 1.25);     // the cup's radius
    const stems = o.v ? 1 : 2;
    for (let i = 0; i < stems; i++) {
      const az = i * 2.6 + rnd() * 3, c0 = i ? [Math.cos(az) * W * 0.12, 0, Math.sin(az) * W * 0.12] : [0, 0, 0];
      const len = H * (i ? 0.72 + 0.12 * rnd() : 0.92 + 0.06 * rnd()) - R * 2;
      const d0 = handDir(az, 1.571 - 0.05 - 0.1 * i);
      const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.7)), len, B.n(9, 4), 1);
      handTube(B.pig, pts, (k) => 0.004 - 0.0018 * k, B.n(6, 3), (k) => {
        const c = dry ? C.dry : handMix(C.stem0, C.stem1, 0.25 + 0.5 * k), v = 0.65 + 0.35 * Math.min(1, k * 5);
        return [c[0] * v, c[1] * v, c[2] * v, 0.1];
      });
      if (B.whole() && !dry) {
        handHairs(B.pig, pts, (k) => 0.004 - 0.0018 * k, { per: 1100, len: 0.0017, wid: 0.00036, lean: 1.2, spin: rnd() + rnd() + rnd(),
          c0: handLit(handMix(C.stem1, C.hair, 0.15), 0.3), c1: handLit(handMix(C.stem1, C.hair, 0.6), 0.5) });
      }
      // The leaves: long at the ground, shorter and shorter up the stem.
      const foot = what ? 0.64 : 0.94;
      if (!dry) {
        const n = B.n(60, 24);
        for (let j = 0; j < n; j++) {
          const t = j / (n - 1), k = 0.015 + foot * Math.pow(t, 1.05), q = handAlong(pts, k);
          const f = handRing(q.dir, j * 2.39996 + i, 0.75 + 0.5 * rnd() + (t < 0.15 ? 0.25 : 0));
          const l = Math.min(0.18, H * 0.2) * (0.36 + 0.64 * Math.pow(1 - t, 1.1)) * (0.85 + 0.3 * rnd());
          handLeaf(B, q.at, f.t, f.n, { len: l, wid: Math.max(0.007, l * 0.11) * B.n(1, 1.8), stalk: 0, peak: 0.45, foot: 0.5,
                                        tip: 1.4, rise: 0.25, droop: 0.3 + 0.35 * rnd(), fold: 0.35, veins: 'par',
                                        shade: 0.8 + 0.25 * rnd(), rows: 5, cols: 2 });
        }
      }
      if (!what) continue;
      // The heads: the topmost at the tip, the rest down the top third on short stalks.
      const heads = i ? 5 : 9;
      for (let h = 0; h < heads; h++) {
        const t = h / heads, s = what(t);
        if (!h) { const tip = handAlong(pts, 1); head(B, tip.at, tip.dir, R * 1.15, s[0], s[1], dry, rnd); continue; }
        const q = handAlong(pts, 1 - 0.34 * t - 0.02), f = handRing(q.dir, h * 2.39996 + i, 0.85 + 0.2 * rnd());
        const sp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.45)), 0.012 + 0.02 * rnd(), 2, 1);
        handTube(B.pig, sp, 0.0016, B.n(4, 3), handLit(dry ? C.dry : handMix(C.stem0, C.stem1, 0.4), 0.1));
        const e = handAlong(sp, 1);
        head(B, e.at, e.dir, R * (0.82 + 0.2 * rnd()), s[0], s[1], dry, rnd);
        if (!dry && B.whole()) {
          const g = handRing(q.dir, h * 2.39996 + i + 0.2, 1.0);
          handLeaf(B, q.at, g.t, g.n, { len: 0.03, wid: 0.004, stalk: 0, peak: 0.4, foot: 0.5, tip: 1.4, droop: 0.4,
                                        veins: 'par', shade: 0.9, rows: 3, cols: 1 });
        }
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 8, p.bloom_end || 9);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.75) return 'flower';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  // ── The dotted one (*Liatris punctata*), of the dry prairie walk ────────────
  //
  // Another flower altogether: no buttons on stalks but a wand of slim heads
  // packed along the stem, each a green vase with four to six florets in it.
  // From photographs (iNaturalist ids):
  //
  //   * **a floret** (133683): a star of five narrow pointed lobes 6 mm long,
  //     lilac-pink, crimson lines down its pale throat, two thread-like style
  //     branches 11 mm long curling out of it;
  //   * **the wand** (417498580, 417632940): thirty and more heads round the
  //     upper half of a stem, nearly touching, a narrow leaf under each standing
  //     out past it; the topmost open first;
  //   * **the plant** (530292862, 391664355): two or three stiff pale stems from
  //     one root, set all round with stiff narrow leaves, grey-green, a hair-fine
  //     white fringe on each edge, half folded, 10 cm at the foot and shorter up;
  //   * **in seed and winter** (111618191): each vase open, dark brown, a shaving
  //     brush of tan bristles 11 mm long out of it, on a bare stem.
  //
  // Estimates (P9): the stems (three), the heads on each (thirty), five florets
  // to a head, and the colours, read by eye.
  let D = null;
  function dotted() {
    if (!D) {
      D = {
        lobe0: handRgb('#d9b6e6'), lobe1: handRgb('#b45fd2'), style: handRgb('#a94fcb'), eye: handRgb('#8d2f5e'), shut: handRgb('#a24a93'),
        cup0: handRgb('#7f9660'), cup1: handRgb('#7c4a52'), stem: handRgb('#b3bd86'), hair: handRgb('#eef0e2'),
        spent: handRgb('#a58a96'), brush: handRgb('#cbb893'), dry: handRgb('#5f4c3e'), husk: handRgb('#6d5542'),
      };
    }
    return D;
  }
  // A floret: a throat and five lobes bent flat from its mouth `m`, facing `ax`, and its two long styles.
  function floret(B, m, ax, s, old, rnd) {
    const C = dotted(), U = _hdPerp(ax), V = _hdCross(ax, U), spin = rnd() * 6.283, part = B.pig, v = 0.88 + 0.24 * rnd();
    const tint = (c, q) => handLit(_hdMul(old ? handMix(c, C.spent, old) : c, v), q);
    const base = part.pos.length / 3, tip = tint(C.lobe1, 0.7), mid = tint(handMix(C.lobe0, C.lobe1, 0.55), 0.65), foot = tint(handMix(C.lobe0, C.eye, 0.35), 0.5);
    _hdVert(part, _hdSub(m, _hdMul(ax, s * 0.16)), tint(C.eye, 0.3), 9, 0);
    for (let j = 0; j < 5; j++) {
      const a = spin + j * 1.2566 + 0.25 * (rnd() - 0.5), r = _hdAdd(_hdMul(U, Math.cos(a)), _hdMul(V, Math.sin(a))), w = _hdMul(_hdCross(ax, r), s * 0.15), back = 0.1 + 0.5 * rnd();
      const at = (k, up) => _hdAdd(m, _hdAdd(_hdMul(r, s * k), _hdMul(ax, s * up)));
      const i0 = part.pos.length / 3;
      _hdVert(part, _hdAdd(at(0.16, 0.05), _hdMul(w, 0.8)), foot, 9, 0); _hdVert(part, _hdSub(at(0.16, 0.05), _hdMul(w, 0.8)), foot, 9, 0);
      _hdVert(part, _hdAdd(at(0.55, 0.12), w), mid, 9, 0); _hdVert(part, _hdSub(at(0.55, 0.12), w), mid, 9, 0);
      _hdVert(part, at(1, 0.12 - 0.35 * back), tip, 9, 0);
      part.idx.push(base, i0, i0 + 1, i0, i0 + 2, i0 + 1, i0 + 1, i0 + 2, i0 + 3, i0 + 2, i0 + 4, i0 + 3);
    }
    if (!B.whole()) return;
    for (let j = 0; j < 2; j++) {
      const a = spin + j * 3.1416 + rnd(), d = _hdUnit(_hdAdd(ax, _hdMul(_hdAdd(_hdMul(U, Math.cos(a)), _hdMul(V, Math.sin(a))), 0.4 + 0.5 * rnd()))), curl = (rnd() - 0.4) * 2.8;
      handSheet(part, m, d, handRing(d, rnd() * 6.283, 1.571).t, { len: s * (1.5 + 0.7 * rnd()), wid: s * 0.095, rows: 4, cols: 1, profile: (x) => 1 - 0.25 * x, bend: (x) => curl * x * x,
                                                                    twist: (x) => 1.4 * x, col: (x) => tint(handMix(C.lobe0, C.style, 0.4 + 0.6 * x), 0.6) });
    }
  }
  // A head at `o` along `ax`, its vase `L` long: 'bud', 'open' (`share` of its florets out), 'spent' or 'seed'.
  function vase(B, o, ax, L, state, share, dry, rnd) {
    const C = dotted(), shut = state === 'bud', seed = state === 'seed', wide = L * (seed ? 0.3 : 0.23), v = 0.85 + 0.3 * rnd(), old = dry ? 1 : seed ? 0.7 : state === 'spent' ? 0.3 : 0;
    const hue = (k) => handLit(_hdMul(handMix(handMix(C.cup0, C.cup1, 0.1 + 0.75 * k), dry ? C.dry : C.husk, old), v), 0.2);
    handLathe(B.pig, o, ax, shut ? [[0, wide * 0.4], [L * 0.35, wide], [L * 0.7, wide * 0.8], [L, 0]] : [[0, wide * 0.4], [L * 0.35, wide * 0.92], [L * 0.86, wide]], B.n(6, 4), hue);
    // Its scales, pointed and pressed to it, their tips a little off it; wide open once the seed is out.
    for (let j = 0; B.whole() && j < 7; j++) {
      const up = j < 3 ? 0.08 : 0.36, f = handRing(ax, j * 2.4 + v * 9, seed ? 0.5 : 0.12);
      handSheet(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, L * up), _hdMul(f.r, wide * (0.72 + 0.6 * up)))), f.t, f.n, {
        len: L * 0.6, wid: L * 0.26, rows: 2, cols: 1, profile: (x) => (x < 0.6 ? 0.85 + 0.15 * x : 1 - x), bend: [0, -0.25], col: (x) => (x > 0.8 ? handLit(handMix(C.cup1, old ? C.dry : C.shut, 0.4), 0.3) : hue(0.5 * x)) });
    }
    const mouth = _hdAdd(o, _hdMul(ax, L * 0.86));
    if (seed) {
      for (let j = 0; j < B.n(5, 2); j++) {
        const f = handRing(ax, j * 2.4 + 5 * v, 0.12 + 0.12 * j);
        handSheet(B.fuzz, mouth, f.t, f.n, { len: L * (0.95 + 0.2 * rnd()), wid: L * B.n(0.62, 0.9), rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => handLit(_hdMul(dry ? handMix(C.brush, C.dry, 0.25) : C.brush, v), 0.9) });
      }
      return;
    }
    if (shut) return;
    const n = B.n(5, 2), out = Math.max(1, Math.round(n * share));
    for (let j = 0; j < n; j++) {
      const f = handRing(ax, j * 6.2832 / n + 3 * v, n > 2 && !j ? 0.1 : 0.55 + 0.25 * rnd()), at = _hdAdd(mouth, _hdMul(f.r, wide * 0.5));
      if (j < out) floret(B, _hdAdd(at, _hdMul(f.t, L * (0.32 + 0.14 * rnd()))), f.t, 0.0062 * B.n(1, 1.7), state === 'spent' ? 0.55 + 0.4 * rnd() : 0, rnd);
      else handLathe(B.pig, at, f.t, [[0, L * 0.05], [L * 0.22, L * 0.07], [L * 0.38, 0]], 4, () => handLit(C.shut, 0.4));
      if (j < out && B.whole()) handTube(B.pig, [at, _hdAdd(at, _hdMul(f.t, L * 0.34))], L * 0.05, 3, handLit(handMix(C.lobe0, C.eye, 0.25), 0.5));
    }
  }
  function buildDotted(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = dotted(), what = STAGES[st], dry = st === 'dry';
    const stems = B.n(o.v ? 2 : 3, 2), size = Math.min(1, H / 0.32), narrow = (at, f, l, w, shade) => handLeaf(B, at, f.t, f.n, { len: l, wid: w * B.n(1, 1.9), stalk: 0, peak: 0.4, foot: 0.72, tip: 1.1, rise: 0.16,
      droop: 0.08 + 0.32 * rnd(), fold: 0.7, veins: 'par', shade: shade, rows: 5, cols: 2 });
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + rnd() * 2, r = i ? W * 0.06 : 0, len = H * (i ? 0.68 + 0.2 * rnd() : 0.97) - 0.014, d0 = handDir(az, 1.571 - 0.06 - 0.16 * (i ? 1 : 0.3));
      const pts = handPath([Math.cos(az) * r, 0, Math.sin(az) * r], d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.55)), len, B.n(9, 4), 1);
      handTube(B.pig, pts, (k) => 0.0021 - 0.0008 * k, B.n(6, 3), (k) => handLit(_hdMul(dry ? C.dry : C.stem, 0.65 + 0.35 * Math.min(1, k * 5)), 0.12));
      // Stiff leaves all round it; among the heads each is the small one a head sits over.
      const low = what ? 0.5 : 1, n = dry ? 0 : B.n(what ? 34 : 46, what ? 14 : 20);
      for (let j = 0; j < n; j++) {
        const t = j / n, k = 0.01 + low * 0.98 * Math.pow(t, 1.1), q = handAlong(pts, k), f = handRing(q.dir, j * 2.39996 + i, 0.62 + 0.4 * rnd() + (t < 0.2 ? 0.25 : 0));
        const l = size * (0.105 - 0.062 * Math.pow(k, 0.8)) * (0.75 + 0.4 * rnd());
        narrow(q.at, f, l, 0.0042, 0.78 + 0.3 * rnd());
        // (Stiff hairs off the two edges of its foot, turn about.)
        const edge = _hdCross(f.t, f.n), at = B.whole() && j % 2 === 0 ? rnd() : 0;
        for (let e = 0; at && e < 10; e++) {
          const x = (e + at) / 22, s = e % 2 ? 1 : -1;
          handSliver(B.pig, _hdAdd(q.at, _hdAdd(_hdMul(f.t, l * x), _hdAdd(_hdMul(f.n, l * 0.05 * x), _hdMul(edge, s * 0.0015)))), _hdUnit(_hdAdd(_hdMul(edge, s), _hdMul(f.t, 0.4))), f.t, 0.0012 + 0.0008 * ((e * 0.57) % 1), 0.0003, 0,
                     handLit(handMix(C.stem, C.hair, 0.2), 0.3), handLit(handMix(C.stem, C.hair, 0.65), 0.5));
        }
      }
      if (!what) continue;
      const heads = B.n(i ? 24 : 32, 12);
      for (let h = 0; h < heads; h++) {
        const t = h / (heads - 1), s = what(t * 0.95), q = handAlong(pts, 1 - 0.46 * Math.pow(t, 1.08)), f = handRing(q.dir, h * 2.39996 + i, (h ? 0.62 + 0.25 * rnd() : 0.05)), L = size * (0.0115 - 0.0022 * (h < 3 ? 1 - h / 3 : 0)) * (0.9 + 0.2 * rnd());
        const o1 = _hdAdd(q.at, _hdMul(f.r, 0.0012));
        if (dry && rnd() < 0.25) continue;
        vase(B, o1, f.t, L * B.n(1, 1.25), s[0], s[1], dry, rnd);
        if (!dry && B.whole()) narrow(q.at, handRing(q.dir, h * 2.39996 + i + 0.12, 0.95 + 0.2 * rnd()), size * (0.016 + 0.026 * t) * (0.8 + 0.4 * rnd()), 0.0033, 0.86 + 0.24 * rnd());
      }
    }
  }
  HAND_MODELS['liatris punctata'] = {
    key: 'liatris punctata', variants: 2, leaf: '#7e9a66', skin: 'pubescent', stage: stage, build: buildDotted,
    rises: { leaf: true, budded: true },
  };

  HAND_MODELS['liatris ligulistylis'] = {
    key: 'liatris ligulistylis', variants: 2, leaf: '#728f52', stage: stage, build: build,
    rises: { leaf: true, budded: true },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();
