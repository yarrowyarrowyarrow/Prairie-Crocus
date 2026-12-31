// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// The spike-rushes, made by hand (V4.91): sedges with no leaf at all. Every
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
// The head: four and a half to six times as long as wide (169132999, 307065274,
// and a finger in 401237651), here 17 to 25 mm by 3.8, widest below its middle
// and drawn to a point. Ten or eleven scales show down one edge, so sixty-eight
// in all; each 5 mm by 1.5, chestnut to nearly black with an edge nearly cream
// (from a step away the head is chequered, never one colour), lapped by the one
// below, no two quite alike; the lowest three or four broad and orange and
// wrapped round the foot (169132999).
// Withered threads lie over them, curled, a few standing off the edge.
// In flower (401237651, 401237505, 499246042, 384104354) it opens from the foot
// up: cream anthers 2.6 mm long hang out every way below, thin white stigmas
// stand above them, and the scales are olive with cream edges. The catalogue
// called the flower red until V5.08: no photograph shows red, and none is drawn.
//
// Needle Spike-rush (Eleocharis acicularis). A carpet, never a tuft (309467845
// a sod, 546949230 a mat with tan spikelets, 571855956 on mud): some 2,200
// stems 0.3 to 0.5 mm thick and 4 to 10 cm tall, a dozen or so from each of 170
// small tufts (718554109, 309467599), further apart toward an uneven edge, a few
// tufts beyond it, and a tuft bowed over together, nearly the way its neighbours
// go (546949230). Yellow-green (hue 70 in the sod and the mat; 84 to 88 in a
// single stem, 571855543). Each stem is a ribbon of one colour across, dark at its
// foot where the mat shades itself, two triangles a
// step, turned as it goes: a hair covers its ground by number.
// One stem in fourteen carries a spikelet 4 to 5 mm long, three to four times
// as long as wide and a little flattened (567210865, 571855543, 571908329): eleven
// scales held close, brown to purple-brown with a green keel and pale edges; in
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
//
// Knotted Rush (Juncus nodosus; V4.91). A rush, not a sedge, with a body of its
// own (`rush`): an open stand from creeping roots, every shoot apart (314907502
// on mud, 571577697 on a hand, 22858829 a small one against the light). Eight
// crossing roots carry 104 shoots. Three in ten are a flowering stem 0.46 to
// 0.92 of the plant's height, 2.3 mm thick at the foot and 1.6 under the balls
// (2 mm on the fingers of 571577697, a fifth of a ball in 289155119), with one
// to three round leaves up it, 1.7 mm thick, each parting from a short sheath
// and held up beside the stem, the upper one reaching or passing the balls. The
// other shoots are one to three such leaves from the ground. Each is bent twice
// its own way and ends in a brown hair of a point; one in eleven is dead, tan or
// thin and dark (22858829, where a quarter of the lines are).
// The head: a ball or two sitting in the stem's last joint, the rest on stalks
// up to 3 cm long, from the joint or from one another's stalks, all to one side
// of a round bract that goes on up past them as the stem would (228042011,
// 446469376, 171785083); two to ten balls, five or so, close together
// or apart.
// The ball: up to 11 mm across (a ruler in 314907534), a burst of 5 to 18 flowers
// from one middle: a small one is a half-globe that opens upward (289155119,
// 531622558), a big one goes nearly all the way round (228042011, 171785083). A
// flower is 5 mm long and a star of its own: three inner tepals closed on the seed
// case, three outer ones standing open round them, each 1 mm wide, gold at the
// foot, one edge pale and the other dark. In flower they are red with pale pink
// edges (531622558, 289155119); then golden to green-brown (228042011,
// 171785083); ripe dark purple-brown, a flower here and there still yellow-green
// (550043411, 743260677, 22858829); in winter tan-brown and shaggy on straw
// (445551730, 314907517). The swollen green spindle on the heads of 732179208, 732179390 and
// 732179403 looks like a gall: it is not drawn.
// Its year: leaves alone in April and May, in June the stems four fifths grown
// with small gold-green balls, straw from the frost on, standing out of the snow.
// Estimates: how many shoots and how the roots run (by eye, against 314907502),
// the sheaths, June's young balls, April and May (no photograph has them).
(function () {
  const Q = globalThis.handSedge, G = globalThis.handGrass;

  // `tufts` feet spread over `wide` of the width (`ragged` its uneven edge, `apart` the share beyond
  // it, `thin` how much further apart they stand at the edge, `common` how far a whole tuft leans its
  // neighbours' way), `per` stems at each within `stray` m ([whole, light]); `tall` shares of the height (`mostly`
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
      tall: [0.46, 1.03], mostly: 0.6, fall: 0.24, patch: 0, slump: 0.94, apart: 0, over: 1, lean: [0.15, 0.14], bow: 0.42, loll: 0.08,
      rad: [0.00145, 0.00085], sides: 5, steps: [5, 2],
      bears: 0.4, high: 0.42, dead: 0.05, sheath: [0.014, 0.042], foot: [1.0, 0.86, 0.7], ramp: 0.15, vary: 0.32, end: [1.12, 0.96, 0.7],
      h: { len: [0.0172, 0.0255], wid: 0.0038, n: 68, scale: [0.005, 0.0015], flat: 1, peak: 0.38,
           mess: 0.3, rim: 0.9, keel: 0, hairs: 54, hair: 0.0027, wisp: 0.0003, anthers: 58, anther: [0.0006, 0.0026, 0.0005], curl: 0.8, stigmas: 16 },
      col: { dark: '#2e100b', mid: '#93461f', pale: '#f2c69a', husk0: '#a4562b', wisp: '#dfab86',
             bloom: '#7f683e', keel: '#6e3018', anther: '#f8e8b0', stigma: '#eee4cc', sheath: '#5e3a2c', sheath1: '#7d7040' } },
    'eleocharis acicularis': {
      green: '#91a93b', round: true, turns: true, build: build, say: { card: { texel: 0.0012 } },
      tufts: [172, 48], per: [13, 7], wide: 0.43, ragged: 0.12, stray: 0.006, thin: 0.2, common: 0.34,
      tall: [0.27, 0.7], mostly: 1, fall: 0.14, patch: 0.24, slump: 0.75, apart: 0.12, over: 1.15, lean: [0.26, 0], bow: 1.3, loll: 0.06,
      rad: [0.00023, 0.00016], sides: 0, steps: [5, 3],
      bears: 0.07, high: 0.6, dead: 0.07, foot: [0.62, 0.58, 0.5], ramp: 0.5, vary: 0.46, end: [1.16, 1.06, 0.84],
      h: { len: [0.0038, 0.0051], wid: 0.0018, n: 11, scale: [0.0026, 0.0017], flat: 0.75, peak: 0.4,
           mess: 0.12, rim: 0.6, keel: 0.6, hairs: 7, hair: 0.0013, wisp: 0.00018, anthers: 3, anther: [0.0005, 0.0013, 0.0003], curl: 0.3, stigmas: 5 },
      col: { dark: '#6a4030', mid: '#a06a3a', pale: '#ece0b8', husk0: '#a89a58', wisp: '#d6b28e',
             bloom: '#a08a4c', keel: '#94a048', anther: '#f0da92', stigma: '#e6dcc2' } },
    'juncus nodosus': {
      green: '#768730', round: true, turns: true, build: rush,
      shoots: [104, 30], wide: 0.43, roots: 8, bears: 0.3, dead: 0.09,
      tall: [0.46, 0.92], leaves: [0.34, 0.8], lean: [0.16, 0.17], bow: 0.4, loll: 0.13,
      rad: [0.00115, 0.0008], reed: [0.00085, 0.00022],
      h: { balls: [3, 10], n: [5, 18], long: 0.0052, fat: 0.0009, stalk: [0.007, 0.03], twig: 0.00045, bract: [0.03, 0.1] },
      col: { straw: '#cbad7e', tan: '#a5855a', dusk: '#5a4636', sheath: '#a89a62', core: '#8a8338',
             young0: '#8f9a3c', young1: '#9aa046', young2: '#cfcf92', young3: '#8a6a34',
             flower0: '#c99a34', flower1: '#ab4838', flower2: '#fbd0bc', flower3: '#6e1d14',
             green0: '#a08c46', green1: '#74402a', green2: '#e2b488', green3: '#4a1c10',
             ripe0: '#8f7c42', ripe1: '#653a2a', ripe2: '#b0866a', ripe3: '#301712',
             spent0: '#553018', spent1: '#8a5630', spent2: '#e4b886', spent3: '#482814' } },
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
      const a = i * 2.39996 + (rnd() - 0.5) * 1.1, u0 = Math.sqrt((i + rnd()) / n) * (rnd() < T.apart ? 1.1 + 0.15 * rnd() : 1), u = u0 + (T.thin || 0) * Math.pow(Math.min(1, u0), 4);
      // Which way its whole tuft lies, nearly its neighbours' way.
      const ta = T.common ? p1 + 2.2 * (rnd() - 0.5) : 0, tl = T.common ? T.common * (0.3 + 1.2 * rnd()) : 0;
      const r = u * R * (1 + T.ragged * (Math.sin(3 * a + p1) + 0.6 * Math.sin(5 * a + p2)));
      for (let j = 0; j < per; j++) {
        const sa = rnd() * 6.283, sr = T.stray * Math.sqrt(rnd()), dead = S.dry || rnd() < T.dead;
        const headed = !!S.head && ((i * per + j) * 0.61803 + p1) % 1 < T.bears * (S.head === 'young' ? 0.7 : 1);
        const foot = [Math.cos(a) * r + Math.cos(sa) * sr, 0.0005, Math.sin(a) * r + Math.sin(sa) * sr];
        // Which way it leans: outward at the edge, out of its own tuft, and a little any way at all.
        const lo = T.lean[1] * u * u * (0.6 + 0.8 * rnd()), ls = T.lean[0] * (0.35 + 0.9 * rnd());
        const lx = Math.cos(a) * lo + Math.cos(sa) * ls + Math.cos(ta) * tl, lz = Math.sin(a) * lo + Math.sin(sa) * ls + Math.sin(ta) * tl, az = Math.atan2(lz, lx);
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

  // ---- The rush: round stems and round leaves, and near the tips balls of pointed flowers. ----

  // A ball at each stage: its flowers' length and width to their full size (`long`, `fat`), how far round it they go from its
  // top (`reach`, radians: a small one is only its upper half), how far a flower's three inner points have parted and how far
  // its three outer ones stand open (`gape`, `open`, of their length), what share of its flowers it has (`many`), how many are
  // still gold-green among the brown (`pied`), how dark one edge of a tepal is (`seam`), how far the gold of its foot runs up
  // it (`glow`), how far the inner three show the seed case they close on (`core`), how much further on than the rest a ball
  // may be (`old`), how pale the edges are (`rim`).
  const BALL = {
    young: { long: 0.62, fat: 0.85, reach: 1.45, gape: 0.02, open: 0.09, many: 0.75, pied: 0.6, seam: 0.85, glow: 0.5, core: 0, old: 0, rim: 0.7 },
    flower: { long: 0.95, fat: 1, reach: 2.1, gape: 0.13, open: 0.37, many: 0.95, pied: 0.12, seam: 0.8, glow: 0.3, core: 0.12, old: 0.3, rim: 0.72 },
    green: { long: 1, fat: 1, reach: 2.3, gape: 0.05, open: 0.36, many: 1, pied: 0.25, seam: 0.78, glow: 0.32, core: 0.75, old: 0.5, rim: 0.7 },
    ripe: { long: 1.03, fat: 1, reach: 2.35, gape: 0.06, open: 0.36, many: 1, pied: 0.12, seam: 0.7, glow: 0.2, core: 0.6, old: 0.7, rim: 0.55 },
    spent: { long: 1, fat: 0.95, reach: 2.45, gape: 0.1, open: 0.4, many: 1, pied: 0, seam: 0.45, glow: 0, core: 0, old: 0.5, rim: 0.75 },
  };

  // One ball round `at`, its top toward `ax`, `big` 0 to 1: pointed flowers from one middle, each a little star of six tepals,
  // three closed on the seed case and three standing open round them, gold at the foot, one edge pale and the other dark.
  function ball(B, at, ax, big, S, rnd) {
    const h = Q.T.h, C = Q.colours(), st = BALL[S.head] ? S.head : 'ripe', K = BALL[st], part = B.pig, dusk = 0.86 + 0.24 * rnd(), old = K.old * rnd() * rnd();
    const n = Math.max(3, Math.round((h.n[0] + (h.n[1] - h.n[0]) * big) * K.many)), low = 1 - Math.cos(K.reach * (0.52 + 0.48 * big)), size = 0.8 + 0.2 * big;
    const e0 = _hdTurn(_hdPerp(ax), ax, rnd() * 6.283), e1 = _hdCross(ax, e0);
    // Its heart, so that one never sees through it.
    const o = part.pos.length / 3, heart = handLit(_hdMul(handMix(C[st + 0], C[st + 1], 0.45), 0.7 * dusk), 0.3), m = h.long * K.long * size * 0.27;
    for (const p of [ax, e0, e1]) for (const f of [m, -m]) _hdVert(part, _hdAdd(at, _hdMul(p, f)), heart, 9, 0);
    for (const x of [0, 1]) for (const y of [2, 3]) for (const z of [4, 5]) part.idx.push(o + x, o + ((x + y + z) % 2 ? z : y), o + ((x + y + z) % 2 ? y : z));
    for (let i = 0; i < n; i++) {
      const c = 1 - low * (i + 0.5) / n, s = Math.sqrt(Math.max(0, 1 - c * c)), a = i * 2.39996 + (rnd() - 0.5) * 0.5;
      const d = _hdUnit(_hdAdd(_hdAdd(_hdMul(ax, c + (rnd() - 0.5) * 0.25), _hdMul(e0, s * Math.cos(a))), _hdMul(e1, s * Math.sin(a))));
      const L = h.long * K.long * size * (0.84 + 0.28 * rnd()), R = h.fat * K.fat * (0.88 + 0.24 * rnd()), u = _hdTurn(_hdPerp(d), d, rnd() * 6.283), v = _hdCross(d, u);
      const gold = rnd() < K.pied ? 0.55 + 0.35 * rnd() : 0.2 * rnd(), lit = dusk * (0.78 + 0.4 * rnd()), foot = C[st + 0], back = handMix(handMix(C[st + 1], C[st + 3], old), foot, gold);
      const tip = handMix(C[st + 3], back, 0.08 + 0.4 * gold), base = handLit(_hdMul(foot, lit), 0.5);
      for (let j = 0; j < 6; j++) {
        const b = j * 1.0472 + (rnd() - 0.5) * 0.35, r = _hdAdd(_hdMul(u, Math.cos(b)), _hdMul(v, Math.sin(b))), t = _hdCross(d, r), out = j % 2;
        const q = part.pos.length / 3, w = lit * (0.84 + 0.32 * rnd()), g = (out ? K.open : K.gape) * L / R * (0.5 + rnd());
        const P = (k, x, y) => _hdAdd(_hdAdd(_hdAdd(at, _hdMul(d, k * L)), _hdMul(r, x * R)), _hdMul(t, y * R));
        const tilt = (rnd() - 0.5) * 0.5, in_ = out ? 0.75 : 0.5, skin = out ? handMix(back, C[st + 3], 0.25) : handMix(back, C.core, K.core);
        const pale = handMix(skin, C[st + 2], (K.rim - 0.35 * gold) * (out ? 0.65 : 0.6)), k = out ? 0.52 : 0.46;
        _hdVert(part, P(0.05, 0, 0), base, 9, 0);
        _hdVert(part, P(k, in_ + k * g, tilt + 0.56), handLit(_hdMul(handMix(pale, foot, K.glow * 0.4), w), 0.5), 9, 0);
        _hdVert(part, P(k - 0.06, (in_ + k * g) * 0.92, tilt - 0.52), handLit(_hdMul(handMix(skin, foot, K.glow * (out ? 0.7 : 1)), w * K.seam), 0.4), 9, 0);
        _hdVert(part, P(out ? 0.84 + 0.2 * rnd() : 0.86 + 0.2 * rnd(), g, tilt * 2), handLit(_hdMul(tip, w), 0.4), 9, 0);
        part.idx.push(q, q + 1, q + 2, q + 1, q + 3, q + 2);
      }
    }
  }

  // A head, from the stem's last joint `N` heading `D`: a ball or two sitting in the joint, the rest on stalks of unequal
  // length from it or from one another's stalks, all to one side of a bract that goes on up past them as the stem would.
  function knots(B, N, D, S, rnd, most, wire) {
    const h = Q.T.h, nb = Math.max(1, Math.round(most)), az = rnd() * 6.283, wide = 0.45 + 0.75 * rnd(), seats = [], lines = [];
    for (let i = 0; i < nb; i++) {
      let line, end, len;
      for (let k = 0; k < 8; k++) {
        const on = i > 2 && lines.length && rnd() < 0.5 ? lines[Math.floor(rnd() * lines.length)] : null;
        const from = on ? handAlong(on, 0.4 + 0.5 * rnd()) : { at: N, dir: D };
        const f = handRing(from.dir, az + (rnd() - 0.5) * (i ? 3.6 : 1.5), on ? 0.5 + 0.6 * rnd() : i ? wide * (0.35 + 0.75 * rnd()) : 0.8);
        len = i === 0 ? 0.0046 : on ? 0.005 + 0.008 * rnd() : i === 1 ? 0.007 + 0.005 * rnd() : h.stalk[0] + (h.stalk[1] - h.stalk[0]) * rnd();
        line = handPath(from.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.15)), len, 3, 1);
        end = handAlong(line, 1);
        if (seats.every((q) => _hdLen(_hdSub(q, end.at)) > h.long * 1.7)) break;
      }
      seats.push(end.at);
      if (!B.whole()) {
        const blob = [-0.004, 0.001, 0.005].map((y) => _hdAdd(end.at, _hdMul(D, y)));
        handTube(B.pig, blob, (k) => 0.0045 * (1 - Math.abs(2 * k - 1)) + 0.0004, 3, handLit(Q.colours().green1, 0.2));
        continue;
      }
      if (len > 0.005) { lines.push(line); wire(line, h.twig); }
      ball(B, end.at, end.dir, i < 2 ? 0.5 + 0.5 * rnd() : 0.9 * rnd(), S, rnd);
    }
  }

  // The stand: shoots set singly along creeping roots, some a flowering stem with leaves up it, the rest a leaf or three from the ground.
  function rush(B, o) {
    const T = Q.T, h = T.h, rnd = o.rnd, H = o.H, W = o.W, S = Q.STAGES[o.stage] || Q.STAGES.leaf, C = Q.colours(), whole = B.whole(), up = S.head === 'young' ? 0.8 : 1;
    const n = B.n(T.shoots[0], T.shoots[1]), R = W * T.wide, p1 = rnd() * 6.283, fat = whole ? 1 : 1.7, roots = [];
    let all = 0;
    for (let l = 0; l < T.roots; l++) {
      const off = R * 0.86 * Math.sqrt((l + 0.3) / T.roots), az = p1 + l * 2.39996, half = Math.sqrt(R * R - off * off);
      roots.push({ x: Math.cos(az), z: Math.sin(az), off: off, half: half, from: all, w: rnd() * 6.283 });
      all += 2 * half;
    }
    // A round stem or leaf: green, a little brown at its very point, or withered (`how` 1), or dead and dark (2).
    const reed = (pts, r0, r1, sides, how, v, wilt) => {
      const y = (rnd() - 0.5) * 0.16, dead = handLit(_hdMul(how === 2 ? handMix(C.dusk, C.tan, 0.2 + 0.6 * rnd()) : handMix(C.straw, C.tan, rnd()), 0.85 + 0.3 * rnd()), 0.2);
      const tint = how ? dead : (k) => {
        const e = k < 0.2 ? handMix([0.9, 0.82, 0.8], [1, 1, 1], k * 5) : k > wilt ? handMix([1, 1, 1], [1.35, 0.92, 1.1], Math.min(1, 1.6 * (k - wilt) / (1.02 - wilt))) : [1, 1, 1];
        return [e[0] * v * (1 + y), e[1] * v, e[2] * v * (1 - y)];
      };
      handTube(how ? B.pig : B.leaf, pts, (k) => (r0 + (r1 - r0) * k) * fat * (how === 2 ? 0.6 : 1), B.n(sides, 3), tint, r1 < 0.0005 ? 2 : 0);
    };
    // Its line: from `p` along `d`, bent twice, each its own way (`bow`), by `over` toward `d1`; held inside `most` of the plant's width.
    const line = (p, d, d1, len, bow, steps, most) => {
      const a = rnd() * 6.283, b = a + 1.5 + 2.5 * rnd(), w = bow * (0.3 + rnd());
      const by = (g, x, y) => [Math.cos(g) * w * x, y, Math.sin(g) * w * x];
      let pts;
      for (let k = 0; k < 9; k++) {
        const q = 1 - k * 0.11, m = _hdUnit(_hdAdd(_hdLerp(d, d1, 0.5 * q), by(a, q, 0))), e = _hdUnit(_hdAdd(_hdLerp(d, d1, q), by(b, q, k * 0.15)));
        const s = handPath(p, d, m, len * 0.5, steps / 2, 1);
        pts = s.concat(handPath(s[s.length - 1], m, e, len * 0.5, steps / 2, 1).slice(1));
        const t = pts[pts.length - 1];
        if (Math.hypot(t[0], t[2]) < most * W && t[1] > 0.01) break;
        len *= 0.94;
      }
      pts = pts.map((t, i) => {
        const g = Math.min(1, (most + 0.03) * W / Math.max(0.001, Math.hypot(t[0], t[2])));
        return [t[0] * g, Math.max(0.0005 + 0.0004 * i, t[1]), t[2] * g];
      });
      // (Its corners rounded: where it was held off the ground, and where its two bends meet.)
      for (let k = 0; k < 2; k++) pts = pts.map((t, i) => (i && i < pts.length - 1 ? _hdLerp(t, _hdLerp(pts[i - 1], pts[i + 1], 0.5), 0.5) : t));
      return pts;
    };
    const steps = B.n(12, 2), few = B.n(8, 2);
    for (let i = 0; i < n; i++) {
      const s = all * (i + 0.5 + (rnd() - 0.5) * 0.8) / n;
      let l = T.roots - 1;
      while (l > 0 && s < roots[l].from) l--;
      const q = roots[l], z = s - q.from - q.half, w = q.off + 0.012 * Math.sin(z * 45 + q.w) + (rnd() - 0.5) * 0.01;
      const foot = [q.x * w - q.z * z, 0.0005, q.z * w + q.x * z];
      const a = Math.atan2(foot[2], foot[0]), u = Math.hypot(foot[0], foot[2]) / R, sa = rnd() * 6.283;
      const lo = T.lean[1] * u * u * (0.3 + 1.1 * rnd()), ls = T.lean[0] * (0.2 + rnd());
      const lx = Math.cos(a) * lo + Math.cos(sa) * ls, lz = Math.sin(a) * lo + Math.sin(sa) * ls, az = Math.atan2(lz, lx);
      const lean = Math.hypot(lx, lz) * (rnd() < T.loll ? 2.2 : 1);
      const headed = !!S.head && (i * 0.61803 + p1) % 1 < T.bears, v = 0.8 + 0.4 * rnd(), gone = S.dry ? 1 : 0;
      if (headed) {
        const t = Math.pow(rnd(), 0.75), len = H * up * (T.tall[0] + (T.tall[1] - T.tall[0]) * t) * (1 - 0.1 * u);
        const pts = line(foot, handDir(az, 1.5708 - lean * 1.2), handDir(az, 1.5708 - lean * 0.7), len, T.bow, steps, 0.57), end = handAlong(pts, 1), turn = rnd() * 6.283;
        reed(pts, T.rad[0], T.rad[1], 5, gone, v, 2);
        for (let j = 0, nl = B.n(1 + Math.floor(rnd() * 2.6), 1); j < nl; j++) {
          const k = [0.18, 0.5, 0.74][j] + (rnd() - 0.5) * 0.16, at = handAlong(pts, k), f = handRing(at.dir, turn + j * 3.1416 + (rnd() - 0.5) * 1.2, 0.14 + 0.3 * rnd());
          const out = rnd() < 0.25 ? 1.5 : 0.35 * rnd(), long = j ? len * (1 - k) * (0.8 + 0.7 * rnd()) + 0.03 : H * (0.26 + 0.24 * rnd());
          const ends = _hdUnit(_hdAdd(_hdLerp(f.t, at.dir, 0.5), _hdMul(f.r, out - 0.15)));
          reed(line(at.at, f.t, ends, long, T.bow, few, 0.7), T.reed[0], T.reed[1], 3, gone || (rnd() < T.dead ? 2 : 0), v, 0.7 + 0.28 * rnd());
          const sheath = [handAlong(pts, k - 0.05).at, _hdAdd(at.at, _hdMul(f.r, 0.0004))];
          if (whole) handTube(gone ? B.pig : B.leaf, sheath, (x) => T.rad[0] * (1.12 + 0.2 * x), 5, gone ? handLit(C.sheath, 0.2) : [v * 1.08, v, v * 0.9]);
        }
        const bract = _hdUnit(_hdAdd(end.dir, [(rnd() - 0.5) * 0.3, 0, (rnd() - 0.5) * 0.3]));
        const on = H * 2 * (h.bract[0] + (h.bract[1] - h.bract[0]) * rnd()) * up, many = (h.balls[0] + (h.balls[1] - h.balls[0]) * Math.pow(rnd(), 1.4)) * (0.7 + 0.3 * t);
        if (whole) reed(handPath(end.at, end.dir, bract, on, 4, 1), T.rad[1], T.reed[1], 4, gone, v, 0.55 + 0.3 * rnd());
        knots(B, end.at, end.dir, S, rnd, whole ? many : 3, (p, r) => reed(p, r, r, 3, gone, v * 1.05, 2));
        continue;
      }
      for (let j = 0, nl = B.n(1 + Math.floor(rnd() * 2.7), 2); j < nl; j++) {
        const how = gone || (rnd() < T.dead ? 1 + Math.floor(rnd() * 2) : 0), b = az + (rnd() - 0.5) * 2.4, e = lean * (0.6 + 0.8 * rnd()) + 0.09 * j;
        const over = (how || rnd() < 0.3 ? 0.95 : 0.15) * rnd(), long = H * (T.leaves[0] + (T.leaves[1] - T.leaves[0]) * rnd()) * (how ? 0.7 : 1);
        const pts = line([foot[0] + 0.002 * j, foot[1], foot[2]], handDir(b, 1.5708 - e), handDir(b, 1.5708 - e - over), long, T.bow, few, 0.7);
        reed(pts, T.reed[0] * 1.1, T.reed[1], 3, how, v, 0.7 + 0.28 * rnd());
      }
    }
  }

  HAND_MODELS['eleocharis palustris'] = Q.model('eleocharis palustris', KINDS['eleocharis palustris']);
  HAND_MODELS['eleocharis acicularis'] = Q.model('eleocharis acicularis', KINDS['eleocharis acicularis']);
  HAND_MODELS['juncus nodosus'] = Q.model('juncus nodosus', KINDS['juncus nodosus']);
})();
