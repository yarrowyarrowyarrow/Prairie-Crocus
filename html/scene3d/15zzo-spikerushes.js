// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// The spike-rushes, made by hand (V4.88): sedges with no leaf at all. Every
// green thing in them is a round stem, and some of the stems end in one small
// pointed spikelet: no bract, no branch. One stem, one spikelet and one body
// (`build`) are shared; a row of KINDS says how many, how large and what colour.
//
// Creeping Spikerush (Eleocharis palustris). A loose stand from a creeping
// root, every shoot apart (47507807 a round clump on a shore, 697624941 in
// water, 284691259 leaning at an edge): stems 2 to 3 mm thick, 2 mm under the
// head, dark green (hue 76 to 90 in four photographs, bluer in a fifth; the
// catalogue's green is paler), 0.45 to 1 of the plant's height, the shorter ones outermost, one
// in twelve lolling. About four in ten carry a head (697624941).
// The head: four to four and a half times as long as wide (169132999,
// 307065274), 16 to 25 mm by 4.5 mm (measured on a finger in 401237651), widest
// a quarter of the way up and drawn to a point. Ten or eleven scales show down
// one edge, so sixty-eight in all; each 5 mm by 1.5, chestnut to nearly black
// with a pale tan edge, lapped by the one below, no two quite alike; the lowest
// three or four broad and orange and wrapped round the foot (169132999).
// Withered threads lie over them, curled, a few standing off the edge.
// In flower (401237651, 401237505, 499246042, 384104354) it opens from the foot
// up: cream anthers 2.6 mm long hang out every way below, thin white stigmas
// stand above them, and the scales are olive with cream edges. The catalogue
// calls the flower red (#d6453a): no photograph shows red, and none is drawn.
//
// Needle Spike-rush (Eleocharis acicularis). A carpet, never a tuft (309467845
// a sod, 546949230 a mat with tan spikelets, 571855956 on mud): some 2,200
// stems 0.3 to 0.5 mm thick and 4 to 10 cm tall, a dozen or so from each of 170
// small tufts (718554109, 309467599) spread evenly to an uneven edge, a few
// tufts beyond it. Yellow-green (hue 70 in the sod and the mat; 84 to 88 in a
// single stem, 571855543). Each stem is a ribbon of one colour across, dark at its
// foot where the mat shades itself, two triangles a
// step, turned as it goes: a hair covers its ground by number.
// One stem in fourteen carries a spikelet 4 to 5 mm long, three to four times
// as long as wide and a little flattened (567210865, 571855543, 571908329): nine
// scales, brown to purple-brown with a green-gold keel and pale edges; in
// flower a few white threads and one to four cream anthers (294450378, 513164922).
//
// Through the year. Both are green from their first shoots (April) to the end of
// their fruit; the heads close and slim the month before flowering, cream in
// flower, chestnut and shaggy in seed. The frost turns every stem to straw
// (viewer's dying back): the creeping one stands on with thinned heads, the
// needle one sinks by a quarter and lies under the viewer's snow all winter.
//
// Estimates: how many stems a plant of this width has (counted by eye against
// 47507807 and 309467845); the brown sheath at each foot, 14 to 42 mm (the
// photographs hide the foot; it is in every description of the plant); one stem
// in twenty dead among the green; April and winter, of which there is no photograph.
(function () {
  const Q = globalThis.handSedge, G = globalThis.handGrass;

  // `tufts` feet spread over `wide` of the width (`ragged` its uneven edge, `apart` the share beyond
  // it), `per` stems at each within `stray` m ([whole, light]); `tall` shares of the height (`mostly`
  // under 1: more tall ones; `fall` how much lower at the edge, `patch` here and there, `slump` in
  // winter, `over` how far one in twenty passes the rest); `lean` [any way at all, outward at the edge], `bow`, `loll` the share leaning twice as
  // far; `rad` at the foot and the tip, m; `sides` 0 a hair; `bears` the share with a spikelet, none
  // below `high` of the way up; `foot` and `end` the tint there
  // (`ramp` how far up the foot's goes), `vary` how unlike one another in brightness.
  // `say.card`: its far pictures taken finer than its kin's, or hairs run together there and read as leaves. `h`: the spikelet, in metres: `n`
  // scales, `flat` its depth to its width, `peak` where it is widest, `mess` how uneven, `rim` how pale
  // the scales' edges, `keel` how much of the keel's colour down their backs, `anther` [filament, length, width].
  const KINDS = {
    'eleocharis palustris': {
      green: '#5b7d2b', round: true, turns: true, build: build,
      tufts: [168, 88], per: [1, 1], wide: 0.41, ragged: 0.1, stray: 0.012,
      tall: [0.46, 1.03], mostly: 0.6, fall: 0.24, patch: 0, slump: 0.94, apart: 0, over: 1, lean: [0.15, 0.14], bow: 0.22, loll: 0.08,
      rad: [0.00145, 0.00085], sides: 5, steps: [5, 2],
      bears: 0.4, high: 0.42, dead: 0.05, sheath: [0.014, 0.042], foot: [1.0, 0.86, 0.7], ramp: 0.15, vary: 0.32, end: [1.12, 0.96, 0.7],
      h: { len: [0.0165, 0.025], wid: 0.0045, n: 68, scale: [0.005, 0.0015], flat: 1, peak: 0.28,
           mess: 0.34, rim: 0.72, keel: 0, hairs: 54, hair: 0.0027, wisp: 0.0003, anthers: 58, anther: [0.0006, 0.0026, 0.0005], curl: 0.8, stigmas: 16 },
      col: { dark: '#48190e', mid: '#b9633a', pale: '#efb58e', husk0: '#b4602f', wisp: '#dda27a',
             bloom: '#b5a168', keel: '#8f4a2a', anther: '#f8e8b0', stigma: '#eee4cc', sheath: '#5e3a2c', sheath1: '#7d7040' } },
    'eleocharis acicularis': {
      green: '#91a93b', round: true, turns: true, build: build, say: { card: { texel: 0.0012 } },
      tufts: [172, 48], per: [13, 7], wide: 0.5, ragged: 0.15, stray: 0.006,
      tall: [0.27, 0.7], mostly: 1, fall: 0.35, patch: 0.2, slump: 0.75, apart: 0.12, over: 1.15, lean: [0.42, 0.14], bow: 0.95, loll: 0.06,
      rad: [0.00023, 0.00016], sides: 0, steps: [5, 3],
      bears: 0.07, high: 0.6, dead: 0.07, foot: [0.62, 0.58, 0.5], ramp: 0.5, vary: 0.46, end: [1.16, 1.06, 0.84],
      h: { len: [0.0038, 0.0052], wid: 0.00138, n: 9, scale: [0.0025, 0.0011], flat: 0.7, peak: 0.36,
           mess: 0.2, rim: 0.55, keel: 0.25, hairs: 7, hair: 0.0013, wisp: 0.00018, anthers: 3, anther: [0.0005, 0.0013, 0.0003], curl: 0.3, stigmas: 5 },
      col: { dark: '#6e463a', mid: '#a4703e', pale: '#e0cf9e', husk0: '#a89a58', wisp: '#d6b28e',
             bloom: '#85583a', keel: '#a08a48', anther: '#f0da92', stigma: '#e6dcc2' } },
  };

  // How a spikelet looks at each stage: `long` and `fat` of its full size, and
  // what share of its withered threads, its anthers and its stigmas it shows.
  const LOOK = {
    young: { long: 0.74, fat: 0.72, hairs: 0, anthers: 0, stigmas: 0 },
    flower: { long: 0.95, fat: 0.94, hairs: 0, anthers: 1, stigmas: 1, open: 0.6 },
    green: { long: 1, fat: 1, hairs: 0.7, anthers: 0.15, stigmas: 0.2, open: 0.2 },
    ripe: { long: 1, fat: 1.04, hairs: 1, anthers: 0, stigmas: 0 },
    spent: { long: 0.94, fat: 0.88, hairs: 0.4, anthers: 0, stigmas: 0, fade: 0.55, lost: 0.3 },
  };

  // One stamen: a hair of a filament, then its anther, in one ribbon.
  function stamen(B, p, d, side, bend, q, col) {
    const part = B.pig, at = part.pos.length / 3, s = _hdUnit(_hdCross(d, side)), c = handLit(col, 0.6), l = q[0] + q[1];
    const m = _hdAdd(_hdAdd(p, _hdMul(d, q[0] + q[1] * 0.45)), _hdMul(side, bend * l)), e = _hdUnit(_hdAdd(_hdAdd(d, _hdMul(side, -2 * bend)), [0, -0.5, 0]));
    for (const [x, w] of [[p, 0.3], [m, 1], [_hdAdd(m, _hdMul(e, q[1] * 0.55)), 0.45]]) {
      _hdVert(part, _hdAdd(x, _hdMul(s, q[2] * 0.5 * w)), c, 9, 0);
      _hdVert(part, _hdSub(x, _hdMul(s, q[2] * 0.5 * w)), c, 9, 0);
    }
    part.idx.push(at, at + 2, at + 1, at + 1, at + 2, at + 3, at + 2, at + 4, at + 3, at + 3, at + 4, at + 5);
  }

  // The one spikelet both carry, from `at` along `ax`: a body widest below its
  // middle, closed by scales in a spiral, each lying on it and lapped by the
  // one below; the lowest is broad and wraps the foot.
  function spikelet(B, at, ax, S, rnd) {
    const h = Q.T.h, C = Q.colours(), K = LOOK[S.head] || LOOK.ripe, part = B.pig, open = K.open || 0, pk = h.peak * (1 - 0.3 * open);
    const L = (h.len[0] + (h.len[1] - h.len[0]) * rnd()) * K.long, R = h.wid * 0.5 * (0.88 + 0.24 * rnd()) * K.fat;
    const e0 = _hdTurn(_hdPerp(ax), ax, rnd() * 6.283), e1 = _hdCross(ax, e0), dusk = 0.1 + 0.8 * rnd();
    const body = (k) => (k < pk ? 0.36 + 0.64 * Math.sin(1.5708 * Math.max(0, k) / pk) : Math.pow(Math.max(0, 1 - Math.pow((k - pk) / (1.02 - pk), 2.1 - 0.7 * open)), 0.8));
    const out = (a) => _hdAdd(_hdMul(e0, Math.cos(a)), _hdMul(e1, Math.sin(a) * h.flat));
    const on = (k, a, more) => _hdAdd(_hdAdd(at, _hdMul(ax, k * L)), _hdMul(out(a), body(k) * R * (1 + more)));
    const age = (c) => (K.fade ? handMix(c, C.tan, K.fade) : c), hue = (t) => age(handMix(handMix(C.dark, C.mid, t), C.bloom, open));
    handTube(part, [0, 0.12, 0.35, 0.65, 0.94].map((k) => _hdAdd(at, _hdMul(ax, k * L))), (k) => body([0, 0.12, 0.35, 0.65, 0.94][Math.round(k * 4)]) * R * 0.84 * h.flat, h.n > 20 ? 5 : 4,
             handLit(_hdMul(hue(dusk * 0.7), 0.7), 0.2), 1);
    const n = h.n, turn = rnd() * 6.283;
    for (let i = 0; i < n; i++) {
      if (K.lost && rnd() < K.lost) continue;
      const g = i / (n - 1), first = i < 1 + n / 23, k0 = first ? -0.03 : -0.02 + 0.84 * g + (rnd() - 0.5) * 0.12 * h.mess, a = turn + i * 2.39996 + (rnd() - 0.5) * 2 * h.mess;
      const ls = h.scale[0] / L * (1 - 0.25 * g) * (1 + (rnd() - 0.5) * h.mess) * (first ? 0.72 : 1), base = part.pos.length / 3;
      const half = h.scale[1] * 0.5 * (first ? 1.9 : 1 - 0.25 * g), lift = 0.04 + 0.6 * h.mess * rnd() * rnd(), short = g > (open > 0.5 ? 0.25 : 0.6) || h.n < 20 && g > 0.4;
      // Its back: dark, chestnut, or now and then half as pale as its edge.
      const back = handMix(hue(Math.max(0, Math.min(1, dusk + (rnd() - 0.65) * 1.1))), age(C.pale), rnd() < 0.3 ? 0.5 * rnd() : 0);
      const husk = age(handMix(C.husk0, C.bloom, open)), mid = _hdMul(first ? husk : handMix(back, age(C.keel), h.keel), 0.8 + 0.4 * rnd());
      const edge = handMix(first ? mid : hue(dusk), age(handMix(C.pale, C.anther, open)), h.rim * (first ? 0.4 : 0.6 + 0.6 * rnd()));
      _hdVert(part, on(k0, a, -0.25), handLit(_hdMul(mid, 0.8), 0.3), 9, 0);
      for (const [x, w, up] of short ? [[0.5, 0.9, 0.04]] : [[0.38, 1, 0.02], [0.72, 0.58, 0.07]]) {
        const k = k0 + x * ls, da = Math.min(1.1, half * w / Math.max(0.0002, body(k) * R));
        _hdVert(part, on(k, a + da, up - 0.03), handLit(edge, 0.6), 9, 0);
        _hdVert(part, on(k, a, up + 0.1), handLit(mid, 0.3), 9, 0);
        _hdVert(part, on(k, a - da, up - 0.03), handLit(edge, 0.6), 9, 0);
      }
      _hdVert(part, on(k0 + ls, a, lift), handLit(edge, 0.6), 9, 0);
      part.idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
      if (!short) part.idx.push(base + 1, base + 4, base + 2, base + 2, base + 4, base + 5, base + 2, base + 5, base + 3, base + 3, base + 5, base + 6);
      const q = base + (short ? 1 : 4), top = q + 3;
      part.idx.push(q, top, q + 1, q + 1, top, q + 2);
    }
    // The flowers open from the foot up: anthers hang out below the front, white stigmas stand above it.
    const front = 0.5 + 0.45 * rnd(), many = (c, share) => Math.round(c * share * (0.8 + 0.4 * rnd()));
    for (let i = 0, m = many(h.anthers, K.anthers); i < m; i++) {
      const a = turn + i * 2.39996, d = out(a), t = _hdCross(ax, d);
      const way = _hdUnit(_hdAdd(_hdAdd(_hdMul(d, 0.8), _hdMul(ax, 0.6 - 1.3 * rnd())), _hdMul(t, (rnd() - 0.5) * 1.8)));
      stamen(B, on(0.04 + front * 0.86 * (i + rnd()) / m, a, 0), way, _hdTurn(t, d, (rnd() - 0.5) * 2.4), (rnd() - 0.5) * h.curl,
             [h.anther[0] * (0.4 + rnd()), h.anther[1] * (0.75 + 0.4 * rnd()), h.anther[2]], C.anther);
    }
    const wisp = (k, a, len, off, col) => {
      const d = out(a), t = _hdCross(ax, d), w = rnd() < 0.5 ? -1 : 1, l = len * (0.5 + 0.9 * rnd()), v = part.pos.length / 3, c = handLit(col, 0.5);
      const end = _hdUnit(_hdAdd(_hdAdd(_hdMul(d, 0.25 + off), _hdMul(t, w * (0.3 + 0.9 * rnd()))), _hdMul(ax, 0.7 - 1.3 * rnd())));
      const p = handPath(on(k, a, 0.05), _hdUnit(_hdAdd(ax, _hdMul(d, 0.3 + off))), end, l, 2, 1);
      for (const i of [0, 1]) { _hdVert(part, _hdAdd(p[i], _hdMul(t, h.wisp * 0.5)), c, 9, 0); _hdVert(part, _hdSub(p[i], _hdMul(t, h.wisp * 0.5)), c, 9, 0); }
      _hdVert(part, p[2], c, 9, 0);
      part.idx.push(v, v + 2, v + 1, v + 1, v + 2, v + 3, v + 2, v + 4, v + 3);
    };
    for (let i = 0, m = many(h.stigmas, K.stigmas); i < m; i++) wisp(front * 0.8 + (1 - front * 0.8) * (i + rnd()) / m * 0.96, rnd() * 6.283, h.hair * 1.2, 0.5, C.stigma);
    for (let i = 0, m = many(h.hairs, K.hairs); i < m; i++) {
      wisp(0.08 + 0.88 * (i + rnd()) / m, rnd() * 6.283, h.hair, 0.5 * rnd() * rnd(), handMix(age(handMix(C.wisp, C.stigma, 0.7 * rnd())), hue(dusk), 0.3 * rnd()));
    }
  }

  // A stem as fine as a hair: a ribbon of one colour, turned a little at every step so that it is never lost edge on.
  function hair(part, pts, wid, tint, rnd) {
    const n = pts.length, at = part.pos.length / 3, a0 = rnd() * 6.283, tw = 0.35 + 0.3 * rnd(), c = typeof tint === 'function' ? tint : () => tint;
    let s = _hdPerp(_hdUnit(_hdSub(pts[1], pts[0])));
    // (Its face to the sky at the middle of its length: the light one is shaded by that.)
    const mt = _hdUnit(_hdSub(pts[1], pts[0])), mw = _hdTurn(s, mt, a0 + tw * (n - 1) / 2), flip = _hdCross(mw, mt)[1] < 0 ? 3.1416 : 0;
    for (let i = 0; i < n; i++) {
      const tg = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)])), k = i / (n - 1);
      s = _hdUnit(_hdSub(s, _hdMul(tg, _hdDot(s, tg))));
      if (i === n - 1) { _hdVert(part, pts[i], c(k), 9, 0); break; }
      const w = _hdMul(_hdTurn(s, tg, a0 + flip + tw * i), wid(k));
      _hdVert(part, _hdAdd(pts[i], w), c(k), 9, 0);
      _hdVert(part, _hdSub(pts[i], w), c(k), 9, 0);
    }
    for (let i = 0; i < n - 2; i++) { const b = at + i * 2; part.idx.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); }
    part.idx.push(at + n * 2 - 4, at + n * 2 - 2, at + n * 2 - 3);
  }

  // The body both share: nothing but stems. Their feet are spread evenly over
  // a disc with an uneven edge, singly or a small tuft at a time.
  function build(B, o) {
    const T = Q.T, rnd = o.rnd, H = o.H, W = o.W, S = Q.STAGES[o.stage] || Q.STAGES.leaf, C = Q.colours(), whole = B.whole();
    const n = B.n(T.tufts[0], T.tufts[1]), per = B.n(T.per[0], T.per[1]), R = W * T.wide, p1 = rnd() * 6.283, p2 = rnd() * 6.283, thick = whole ? 1 : T.sides ? 1.3 : 2.4;
    for (let i = 0; i < n; i++) {
      const a = i * 2.39996 + (rnd() - 0.5) * 1.1, u = Math.sqrt((i + rnd()) / n) * (rnd() < T.apart ? 1.1 + 0.15 * rnd() : 1);
      const r = u * R * (1 + T.ragged * (Math.sin(3 * a + p1) + 0.6 * Math.sin(5 * a + p2)));
      for (let j = 0; j < per; j++) {
        const sa = rnd() * 6.283, sr = T.stray * Math.sqrt(rnd()), dead = S.dry || rnd() < T.dead;
        const headed = !!S.head && ((i * per + j) * 0.61803 + p1) % 1 < T.bears * (S.head === 'young' ? 0.7 : 1);
        const foot = [Math.cos(a) * r + Math.cos(sa) * sr, 0.0005, Math.sin(a) * r + Math.sin(sa) * sr];
        // Which way it leans: outward at the edge, out of its own tuft, and a little any way at all.
        const lo = T.lean[1] * u * u * (0.6 + 0.8 * rnd()), ls = T.lean[0] * (0.35 + 0.9 * rnd());
        const lx = Math.cos(a) * lo + Math.cos(sa) * ls, lz = Math.sin(a) * lo + Math.sin(sa) * ls, az = Math.atan2(lz, lx);
        let lean = Math.hypot(lx, lz) * (dead ? 1.7 : 1) * (rnd() < T.loll ? 2.2 : 1), t = Math.pow(rnd(), T.mostly);
        if (headed) t = T.high + (1 - T.high) * t;
        const len = H * (T.tall[0] + (T.tall[1] - T.tall[0]) * t) * (1 - T.fall * u * u) * (S.dry ? T.slump : dead ? 0.65 : 1) * (headed || rnd() > 0.05 ? 1 : T.over)
          * (1 + T.patch * Math.sin(foot[0] / W * 13 + p1) * Math.sin(foot[2] / W * 11 + p2));
        const ba = rnd() * 6.283;
        let pts, bw = T.bow * rnd();
        for (let k = 0; k < 9; k++) {
          const d1 = _hdUnit(_hdAdd(handDir(az, Math.max(0.2, 1.5708 - lean * 1.4)), [Math.cos(ba) * bw, 0, Math.sin(ba) * bw]));
          pts = handPath(foot, handDir(az, Math.max(0.3, 1.5708 - lean * 0.6)), d1, len, B.n(T.steps[0], T.steps[1]), 1.2);
          if (Math.hypot(pts[pts.length - 1][0], pts[pts.length - 1][2]) < 0.7 * W) break;
          lean *= 0.75; bw *= 0.75;
        }
        const v = 1 + T.vary * (rnd() - 0.5), y = (rnd() - 0.4) * 0.14, part = dead ? B.pig : B.leaf, straw = handLit(_hdMul(handMix(C.straw, C.tan, rnd()), 0.8 + 0.3 * rnd()), 0.2);
        const tint = dead ? straw : (k) => {
          const e = k < T.ramp ? handMix(T.foot, [1, 1, 1], k / T.ramp) : k > 0.8 && !headed ? handMix([1, 1, 1], T.end, (k - 0.8) / 0.2) : [1, 1, 1];
          return [e[0] * v * (1 + y), e[1] * v, e[2] * v * (1 - y)];
        };
        const wid = (k) => (T.rad[0] + (T.rad[1] - T.rad[0]) * k) * thick * (k > 0.99 && !headed ? 0.5 : 1);
        if (T.sides) handTube(part, pts, wid, B.n(T.sides, 3), tint, headed ? 0 : 2);
        else hair(part, pts, wid, tint, rnd);
        if (T.sheath && whole) {
          const f = (T.sheath[0] + (T.sheath[1] - T.sheath[0]) * rnd()) / len;
          handTube(B.pig, [0, 0.5, 1].map((k) => handAlong(pts, f * k).at), T.rad[0] * 1.28, T.sides, (k) => handLit(_hdMul(handMix(C.sheath, C.sheath1, k), v), 0.15));
        }
        if (!headed) continue;
        const e = handAlong(pts, 1);
        if (whole) spikelet(B, e.at, e.dir, S, rnd);
        else if (T.sides) handTube(B.pig, handPath(e.at, e.dir, e.dir, T.h.len[1] * 0.85, 2, 1), T.h.wid * 0.42, 3, handLit(C.mid, 0.2), 1);
      }
    }
  }

  HAND_MODELS['eleocharis palustris'] = Q.model('eleocharis palustris', KINDS['eleocharis palustris']);
  HAND_MODELS['eleocharis acicularis'] = Q.model('eleocharis acicularis', KINDS['eleocharis acicularis']);
})();
