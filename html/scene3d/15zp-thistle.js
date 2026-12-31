// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Prairie Thistle, made by hand (V4.79, F369) ─────────────────────────
// Two or three white-woolly stems out of a ring of long leaves, forking near
// the top to three or four heads each. A head is an urn of overlapping scales,
// each with a pale ridge down it and a spine at its point, and out of its
// mouth a dome of some 160 florets. Every number is a row of `KINDS`, in
// metres where it is a length, so that another thistle is another row.
//
// What each photograph (iNaturalist, by id) gave:
//   416813542  a head from the side: the dome 3.6 to 4 urns wide and 2.2 over
//              its mouth, about 75 of its thin violet ends to be counted on the
//              side that is seen, so twice that on the whole of it; each
//              floret's five lobes ending in a dark point well inside them; ten
//              scales across the urn's front, pale ridge, purple-brown point.
//   416815657  another: the dome 3 urns wide, the urn near black, its spines
//              straw-gold and a third of its width long, square off it; the
//              narrow folded upper leaves, a spine every 6 mm.
//   44774301   a third, 2.4 urns wide; blue-green leaves with a white midrib,
//              white felt where a lobe turns over, stems 4 mm thick.
//   211881729  a young plant from above: a leaf's four or five lobes a side, as
//              long as they are apart, each with two points and a round gap
//              between, and a plain end a third of the leaf; shut heads.
//   29412056   a whole plant: three stems, nine heads, white down on one and
//              golden-brown withered florets on others, their urns still green.
//   91956238   gone over: cream down standing up out of a straw urn, an emptied
//              head a burr of thrown-back scales.
// The dome is drawn three urns wide; the brief said two, and the photographs
// say 2.4 to 4.
//
// Estimated, no photograph showing it: the head's true size (its florets are
// taken as 4 cm long with their threads), how many stems and heads a grown
// plant has beyond 29412056's, the ring of leaves about its foot (thirteen),
// and all of its winter: straw stems, burrs, half its leaves hanging dead.
//
// Triangles (V4.79): an open head is 4,700 (its florets 24 each, its urn 830),
// a head in down 1,060, a lobed leaf 115. In flower a plant is 57,000, four
// fifths of it the ten open heads.

(function () {
  const KINDS = {
    'cirsium flodmanii': {
      green: '#698a67', under: ['#e4e7dd', 0.85], dead: ['#6e5f42', '#a8966a', '#c9b98d'],
      stem: ['#c0c8aa', '#e4e8d8'], straw: ['#8f815d', '#c4b68e'], thick: [0.0042, 0.0021], rib: '#d3dac6',
      // The urn (m): how wide, how high; its scales, one scale's length and width, its spine.
      urn: { wid: 0.015, high: 0.0155, scales: 100, scale: [0.0050, 0.0025], spine: 0.0037,
             open: [[0, 0.4], [0.07, 0.74], [0.24, 0.95], [0.48, 1], [0.78, 0.95], [1, 0.87]], shut: [[0, 0.4], [0.07, 0.72], [0.26, 0.96], [0.48, 1], [0.7, 0.93], [0.88, 0.68], [1, 0.34]],
             live: ['#1e200d', '#333a1c', '#aeb594', '#3c1a12'], gone: ['#5b4426', '#7d5f38', '#c9ae7e', '#6d4d2a'], button: '#6e4024', spines: ['#dcc994', '#b48a45'] },
      // The brush of florets: how many, how far it stands out to the side and over the urn's mouth (m).
      brush: { n: 158, out: 0.0185, up: 0.0265, lean: 1.72, lobe: 0.0010, tube: 0.00036, glow: 1.75,
               heart: ['#9a34b4', '#8c2a98', '#d04ae2'], pale: '#ea86fb', pink: '#d842f8', dot: '#9c1fc2', stick: ['#cf84f0', '#9c5acc', '#7d479e'], old: '#b566ee', thread: ['#cc48f0', '#da62fa'], over: ['#76583a', '#aa885e', '#ccb189'] },
      down: { n: 60, silk: 20, len: 0.023, hair: ['#f3e6c8', '#fff8e4'], core: '#efdfb8' },
      husk: { n: 110, len: [0.0075, 0.0125], col: ['#7a5f3b', '#b3946a', '#dac69e'] },
      // A leaf: how wide each half is (of its length), how deep its gaps go, how long a spine is (m).
      leaf: { wide: 0.16, cut: 0.6, spine: 0.0048, spines: ['#d9d0a4', '#b98544'] },
      grow: { stems: [3, 2], tall: [1, 0.86, 0.72], lean: 0.13, nodes: 15, size: [0.2, 0.05], heads: [4, 4, 3], arm: [0.085, 0.06], rosette: [13, 11], blade: 0.25 },
    },
  };
  let T = KINDS['cirsium flodmanii'];           // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const three = (cols, x) => (x < 0.5 ? handMix(C(cols[0]), C(cols[1]), x * 2) : handMix(C(cols[1]), C(cols[2]), x * 2 - 1));
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's
  const square = (up, d) => _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d))));

  // A spine: one long triangle, turned so that it is seen from the side and from above.
  function spine(B, p, d, len, wid, cols, across) {
    handSliver(B.pig, p, d, _hdUnit(_hdAdd(_hdCross(d, across), _hdMul(across, 0.6))), len, wid, 0, handLit(C(cols[0]), 0.3), handLit(C(cols[1]), 0.3));
  }

  // ── the head ────────────────────────────────────────────────────────────────
  // The urn's outline `k` of the way up it: [how high, how wide] in metres.
  // Past its mouth (a scale's tip) it goes on the way it was going.
  function wall(k, shut) {
    const U = T.urn, at = (P) => {
      const x = Math.min(1, Math.max(0, k)); let i = 0;
      while (i < P.length - 2 && P[i + 1][0] < x) i++;
      const a = P[i], b = P[i + 1], t = (x - a[0]) / (b[0] - a[0]);
      return a[1] + (b[1] - a[1]) * t;
    };
    return [k * U.high, U.wid * 0.5 * (at(U.open) + (at(U.shut) - at(U.open)) * shut)];
  }
  // The urn from `o` along `ax`: a dark wall, and over it its scales in a
  // sunflower's order, each a lozenge with a pale ridge down it and a spine at
  // its point. `shut`: 1 a bud, its scales closed over the top; `gone`: straw,
  // its scales spread.
  function urn(B, o, ax, shut, rnd, size, gone) {
    const U = T.urn, s = size || 1, spin = rnd() * 6.283, tone = 0.82 + 0.36 * rnd(), rings = shut > 0.5 ? [0, 0.08, 0.3, 0.7, 0.9, 1] : [0, 0.08, 0.3, 0.75, 1], K = gone ? U.gone : U.live;
    const lit = (c, m) => handLit(_hdMul(c, m), 0.12), put = (k, az, lift) => _hdAdd(o, _hdAdd(_hdMul(ax, s * k * U.high), _hdMul(handRing(ax, az, 1.5708).r, s * (wall(k, shut)[1] + lift))));
    handLathe(B.pig, o, ax, rings.map((k) => { const w = wall(k, shut); return [w[0] * s, w[1] * s * 0.97]; }), B.n(9, 5), (k) => lit(C(K[B.whole() && k > 0.3 ? 0 : 1]), 1));
    if (!B.whole()) return;
    const N = U.scales, L = U.scale[0] / U.high, half = U.scale[1] / 2;
    for (let i = 0; i < N; i++) {
      const k = -0.03 + (shut > 0.5 ? 0.74 : 0.86) * Math.pow((i + 0.5) / N, 0.94), az = spin + i * 2.39996, P = B.pig, base = P.pos.length / 3, v = tone * (0.85 + 0.3 * rnd()), thrown = gone ? 0.0009 + 0.0014 * rnd() : 0;
      const wide = half * Math.min(1, 0.62 + 3 * Math.max(0, k)) * (shut > 0.5 && k > 0.6 ? 1 - 1.1 * (k - 0.6) : 1);
      for (const [x, w, lift] of [[0, 0.7, 0], [0.5, 1, 0.0001 + 0.4 * thrown]]) {
        const r = Math.max(0.002, wall(k + L * x, shut)[1]);
        for (const u of [-1, 0, 1]) _hdVert(P, put(k + L * x, az + u * w * wide / r, lift + (u ? 0 : 0.0005)), lit(C(u ? K[1] : K[2]), v * (u ? 1 : 0.7 + 0.5 * x)), 9, 0);
      }
      const tip = put(k + L, az, 0.0005 + thrown);
      _hdVert(P, tip, lit(C(K[3]), 1), 9, 0);
      for (const j of [0, 1]) P.idx.push(base + j, base + 3 + j, base + 1 + j, base + 1 + j, base + 3 + j, base + 4 + j, base + 3 + j, base + 6, base + 4 + j);
      const f = handRing(ax, az + 0.5 * (rnd() - 0.5), 1.5708), up = -0.15 + 0.6 * k + 0.6 * (rnd() - 0.5);
      spine(B, tip, _hdUnit(_hdAdd(f.r, _hdMul(ax, up))), s * U.spine * (0.55 + 0.6 * rnd()) * (k > 0.8 && shut > 0.5 ? 0.6 : 1), 0.0007, U.spines, ax);
    }
  }

  // The brush from the urn's mouth `o`, facing `ax`. Each floret is five pale
  // lobes, each ending in a dark magenta point; out of them the violet tube of
  // its anthers, and out of that its style, a pink thread. So a brush is a
  // dense ball with dark points and a ring of thin sticks past it. `open`: how
  // far it has spread, 0.3 a shaving brush, 1 a dome; `over`: gone brown.
  function brush(B, o, ax, open, over, rnd, size) {
    const G = T.brush, s = size || 1, P = B.pig, whole = B.whole(), n = Math.round((whole ? G.n : 16) * (over ? 0.8 : 0.55 + 0.45 * open)), wide = over ? 0.45 : 0.2 + 0.8 * open, lean = G.lean * wide, spin = rnd() * 6.283;
    const mouth = T.urn.wid * 0.5 * 0.8, dead = (x) => three(G.over, x), reach = s * G.up * (0.55 + 0.45 * open) * (over ? 0.7 : 1);
    // Its heart, what shows between the florets: their pale tubes low down, and shadow at the top.
    const side = Math.max(mouth * 1.05 * s, reach * 0.3 * Math.min(1, wide * 1.1)), ribs = B.n(26, 5);
    handLathe(P, o, ax, [[-0.0015 * s, mouth * s], [reach * 0.13, side], [reach * 0.26, side * 0.9], [reach * 0.33, side * 0.5], [reach * 0.34, 0]], ribs, (k, an) => {
      const rib = Math.round(an / 6.2832 * ribs) % 2;
      return handLit(over ? dead(rib ? 0.05 : 0.6 - 0.4 * k) : _hdMul(handMix(C(G.heart[rib ? 1 : 2]), C(G.heart[0]), Math.min(1, 1.5 * k)), G.glow), 0.5);
    });
    for (let i = 0; i < n; i++) {
      const k = (i + 0.5) / n, th = lean * Math.pow(k, 0.72), az = spin + i * 2.39996 + 0.2 * (rnd() - 0.5), a = handRing(ax, az, th * (k < 0.8 ? 0.2 : 0.5)), b = handRing(ax, az, th * 1.03 + 0.14 * (rnd() - 0.5) + (over ? 0.4 * (rnd() - 0.5) : 0));
      const L = s * (G.up - (G.up - G.out) * Math.pow(th / G.lean, 1.4)) * (0.55 + 0.45 * open) * (over ? 0.62 + 0.3 * rnd() : 0.9 + 0.2 * rnd()), foot = _hdAdd(o, _hdMul(a.r, s * mouth * Math.sqrt(k)));
      const p1 = _hdAdd(foot, _hdMul(_hdUnit(_hdAdd(a.t, _hdMul(b.t, k < 0.85 ? 0.4 : 1))), L * 0.33)), d = b.t, v = (over ? 1 : G.glow) * (0.9 + 0.18 * rnd()), pink = over ? dead(0.3 + 0.5 * rnd()) : handMix(C(G.pink), C(G.pale), 0.5 * rnd());
      if (!whole) { handSliver(P, foot, d, _hdCross(d, b.r), L * 0.8, 0.005, 1, handLit(pink, 0.4), handLit(pink, 0.4)); continue; }
      const paint = (c, t) => handLit(_hdMul(c, v), t);
      if (k > 0.25) { const t = _hdUnit(_hdSub(p1, foot)); handKite(P, foot, t, _hdUnit(_hdCross(t, b.r)), L * 0.4, G.tube * 2.6 * s, 0.7, paint(over ? dead(0.6) : C(G.pale), 0.7), paint(pink, 0.7)); }
      // Its five lobes.
      const turn = rnd() * 6.283, long = L * (0.29 + 0.05 * rnd());
      for (let j = 0; j < 5; j++) {
        const f = handRing(d, turn + j * 1.2566, (over ? 0.3 : 0.15) + 0.13 * rnd());
        handKite(P, p1, f.t, _hdUnit(_hdCross(d, f.r)), long * (0.9 + 0.2 * rnd()), G.lobe * s, 0.8, paint(pink, 0.95), handLit(over ? dead(0.1) : C(G.dot), 0.6));
      }
      // The tube of its anthers, dark in the young ones in the middle, pale in the outer ones that are over; and its style.
      const young = !over && k < 0.4 && rnd() < 0.5, at = (x) => _hdAdd(p1, _hdMul(d, L * (x - 0.33))), stick = young ? 0.82 : 0.74, wave = _hdMul(_hdUnit([rnd() - 0.5, rnd() - 0.3, rnd() - 0.5]), L * 0.1 * rnd());
      const end = young ? [at(stick), at(stick + 0.06)] : [at(stick), _hdAdd(at(1.02), wave)], R = young ? [0.0003, 0.00036, 0.00014] : [0.00036, 0.00034, 0.00025];
      const cols = over ? [dead(0.4), dead(0.2), dead(0.8)] : young ? [C(G.stick[0]), handMix(C(G.stick[1]), C(G.stick[2]), rnd()), C(G.stick[2])] : [C(G.old), C(G.thread[0]), C(G.thread[1])];
      handTube(P, [at(0.42)].concat(end), (x) => s * R[Math.round(x * 2)], 3, (x) => paint(cols[Math.round(x * 2)], 0.8));
    }
  }

  // The down, out of the urn's mouth `o`: a soft cream brush, solid at its foot
  // and frayed at its end, standing up and a little to one side. `share`: how
  // much of it has not blown yet.
  function down(B, o, ax, rnd, size, share) {
    const D = T.down, s = size || 1, much = share || 1, R = T.urn.wid * 0.5 * s, blown = _hdMul(handRing(ax, rnd() * 6.283, 1.5708).r, 0.28), up = _hdUnit(_hdAdd(ax, blown)), len = s * D.len * (0.7 + 0.3 * much);
    handLathe(B.pig, _hdAdd(o, _hdMul(ax, -0.002 * s)), up, [[0, R * 0.8 * much], [len * 0.3, R * 1.08 * much], [len * 0.5, R * 1.12 * much], [len * 0.66, R * 0.72 * much], [len * 0.7, 0]], B.n(9, 5), (k) => handLit(handMix(C(D.core), C(D.hair[1]), 0.8 * k), 0.75));
    const n = Math.round(B.n(D.n, 9) * much), silk = Math.round(B.n(D.silk, 3) * much);
    for (let i = 0; i < n; i++) {
      const k = (i + 0.5) / n, f = handRing(up, i * 2.39996 + 0.4 * rnd(), 0.08 + 0.9 * Math.pow(k, 0.6) + 0.25 * (rnd() - 0.5) + (k > 0.9 ? 0.4 * rnd() : 0)), foot = _hdAdd(o, _hdMul(f.r, R * 0.8 * much * Math.sqrt(k))), v = 0.94 + 0.1 * rnd(), l = len * (0.7 + 0.42 * rnd()) * (1 - 0.2 * k);
      handKite(B.pig, foot, f.t, _hdUnit(_hdCross(f.t, _hdAdd(f.r, _hdMul(f.n, rnd() - 0.5)))), l, s * 0.0008 * B.n(1, 6), 0.55, handLit(_hdMul(C(D.hair[0]), v), 0.9), handLit(_hdMul(C(D.hair[1]), v), 0.95));
    }
    for (let i = 0; i < silk; i++) {                                         // its hairs, too fine to draw one at a time
      const k = (i + 0.5) / silk, f = handRing(up, i * 2.39996 + rnd(), 0.1 + 0.5 * k), foot = _hdAdd(o, _hdMul(f.r, R * 0.95 * much * Math.sqrt(k)));
      handSheet(B.fuzz, foot, f.t, f.r, { len: len * (0.9 + 0.3 * rnd()), wid: len * (0.6 + 0.25 * k), rows: 2, cols: 1, profile: (x) => 0.75 + 0.5 * x, bend: [0, -0.5 * k], uv: handRun(HAND_SILK, 0.6, rnd()),
                                      col: (x) => handLit(handMix(C(D.hair[0]), C(D.hair[1]), x), 0.95) });
    }
  }

  // What a head leaves: a burr of straw, its scales thrown wide on every side.
  function husk(B, o, ax, rnd, size) {
    const K = T.husk, s = size || 1, n = B.n(K.n, 12), R = T.urn.wid * 0.5 * s, high = T.urn.high * s * 0.7, mid = _hdAdd(o, _hdMul(ax, high * 0.55));
    handLathe(B.pig, o, ax, [[0, R * 0.35], [high * 0.25, R * 0.62], [high * 0.6, R * 0.66], [high * 0.8, 0]], B.n(8, 5), () => handLit(_hdMul(C(K.col[0]), 0.7), 0.2));
    for (let i = 0; i < n; i++) {
      const k = (i + 0.5) / n, up = Math.cos(2.3 - 2.0 * k), f = handRing(ax, i * 2.39996 + 0.3 * rnd(), Math.acos(up) + 0.4 * (rnd() - 0.5)), len = s * (K.len[0] + (K.len[1] - K.len[0]) * k) * (0.75 + 0.5 * rnd()), v = 0.8 + 0.4 * rnd();
      const from = _hdAdd(mid, _hdAdd(_hdMul(f.r, R * (0.62 - 0.3 * Math.max(0, up))), _hdMul(ax, high * 0.42 * up)));
      handKite(B.pig, from, f.t, _hdUnit(_hdCross(ax, f.r)), len, 0.0019 * s * B.n(1, 2.4), 0.35, handLit(_hdMul(three(K.col, 0.2 + 0.5 * rnd()), v), 0.3), handLit(_hdMul(three(K.col, 0.55 + 0.45 * rnd()), v), 0.4));
    }
  }

  // A head at `o`, its stalk come along `ax`: what it is doing by its state.
  function head(B, o, ax, state, rnd, size) {
    const s = size || 1, mouth = _hdAdd(o, _hdMul(ax, T.urn.high * s * 0.97));
    if (state === 'husk') { husk(B, o, ax, rnd, s); if (rnd() < 0.3) down(B, _hdAdd(o, _hdMul(ax, T.urn.high * s * 0.5)), ax, rnd, s * 0.8, 0.35); return; }
    if (state === 'down') { urn(B, o, ax, 0, rnd, s, true); down(B, _hdAdd(o, _hdMul(ax, T.urn.high * s * 0.9)), ax, rnd, s); return; }
    if (state === 'bud') {
      urn(B, o, ax, 1, rnd, s);
      handLathe(B.pig, _hdAdd(o, _hdMul(ax, T.urn.high * s * 0.96)), ax, [[0, T.urn.wid * 0.17 * s], [T.urn.wid * 0.1 * s, T.urn.wid * 0.12 * s], [T.urn.wid * 0.13 * s, 0]], B.n(7, 4), (k) => handLit(handMix(C(T.urn.live[3]), C(T.urn.button), k), 0.1));
      return;
    }
    urn(B, o, ax, state === 'opening' ? 0.45 : 0, rnd, s);
    brush(B, mouth, ax, state === 'opening' ? 0.3 : 1, state === 'over', rnd, s);
  }

  // ── the leaf ────────────────────────────────────────────────────────────────
  // A blade from `at` along `dir`, its face to `up`: a white midrib, and down
  // each side lobes that narrow to it and spread at their ends, a round gap
  // between, each ending in two points and each point in a spine; then a long
  // plain end. o: {len, wide (a half, of its length), lobes (a side), foot (its
  // width where it starts, of its widest), bare (how far along the first lobe
  // stands), tip (how much of it is the plain end), rise and hang (radians),
  // fold, shade (a tint), dead, rnd}. `u` is the distance from the one midrib
  // the whole way out, and a side vein runs up the middle of each lobe.
  function blade(B, at, dir, up, o) {
    const E = T.leaf, rnd = o.rnd, dead = o.dead, part = dead ? B.pig : B.leaf, side = _hdUnit(_hdCross(up, dir)), M = 8, L = o.len, hw = L * o.wide * (dead ? 0.6 : 1), line = [[0, 0]], turn = (x) => o.rise - (o.rise + o.hang) * Math.pow(Math.max(0, x), 1.2);
    up = _hdCross(dir, side);
    for (let i = 0; i < M; i++) { const a = turn((i + 0.5) / M), q = line[i]; line.push([q[0] + Math.cos(a) * L / M, q[1] + Math.sin(a) * L / M]); }
    const spot = (x, w, z) => {
      const f = Math.min(M - 1e-6, Math.max(0, x * M)), i = Math.floor(f), g = f - i, a = turn(x), X = line[i][0] + (line[i + 1][0] - line[i][0]) * g - z * Math.sin(a), Y = line[i][1] + (line[i + 1][1] - line[i][1]) * g + z * Math.cos(a);
      const p = _hdAdd(at, _hdAdd(_hdMul(dir, X), _hdAdd(_hdMul(up, Y), _hdMul(side, w)))); p[1] = Math.max(0.003, p[1]); return p;
    };
    const h = o.shade, lobed = 1 - o.tip;
    if (!B.whole()) {
      const e = _hdSub(spot(1, 0, 0), at);
      handSheet(part, at, _hdUnit(e), square(up, _hdUnit(e)), { len: _hdLen(e), wid: hw * 1.45, rows: 2, cols: 1, profile: handOutline(0.45, 0.6, 0.5, o.foot), bend: [0, 0], uv: 'par', col: () => (dead ? handLit(three(T.dead, 0.4), 0.2) : h) });
      return;
    }
    const wide = (x) => (x < 0.4 ? o.foot + (1 - o.foot) * Math.sin(1.5708 * x / 0.4) : 1 - 0.45 * Math.pow((x - 0.4) / 0.6, 1.4)), fold = (w) => o.fold * Math.abs(w), inner = (x) => hw * wide(x) * (1 - E.cut);
    // One vertex: how far along, how far from the midrib, how high; `vein`: 0.5 on its lobe's own vein, 0 or 1 in the gaps.
    const lit = (x, w, z, vein) => {
      const k = 0.9 + 0.16 * Math.abs(w) / hw, u = Math.max(-1, Math.min(1, w / hw));
      return _hdVert(part, spot(x, w, z), dead ? handLit(_hdMul(three(T.dead, 0.3 + 0.4 * Math.abs(u) + 0.2 * rnd()), h[1]), 0.3) : [h[0] * k, h[1] * k, h[2] * k * 0.95], u, (3 + vein) / 6.5 + 0.38 * Math.abs(u));
    };
    const n = o.lobes, step = (lobed - o.bare) / n, sp = E.spine * Math.min(1, 0.5 + L / 0.2), ends = [];
    for (const s of [1, -1]) {
      const tri = (a, b, c) => (s > 0 ? part.idx.push(a, b, c) : part.idx.push(a, c, b)), jit = () => 0.84 + 0.32 * rnd();
      let base = part.pos.length / 3, rib = base, last = base + 1;
      lit(0, 0, 0, 0); lit(0, s * hw * o.foot * 0.55, fold(hw * o.foot * 0.55), 0);       // the foot
      for (let j = 0; j < n; j++) {
        const x0 = o.bare + step * (j + (s > 0 ? 0 : 0.34) + 0.2 * (rnd() - 0.5)), out = hw * wide(x0 + 0.5 * step), wa = inner(x0 + 0.1 * step), wb = inner(x0 + step), bump = dead ? 1.1 : 0.75, l1 = bump * (rnd() - 0.42), l2 = bump * (rnd() - 0.42), o1 = out * 0.84 * jit(), o2 = out * jit(), on = out * 0.66;
        base = part.pos.length / 3;
        const zz = (w, l) => fold(w) + l * (Math.abs(w) - wa) * 0.7;
        lit(x0 + 0.45 * step, 0, 0, 0.5);                                                           // 0: the midrib
        lit(x0 + 0.2 * step, s * wa, fold(wa), 0.15);                                               // 1: where it leaves the blade
        lit(x0 + 0.2 * step, s * out * 0.56, zz(out * 0.56, l1), 0.2);                              // 2: its near shoulder
        const xa = x0 + (-0.1 + 0.16 * rnd()) * step, xb = x0 + (1.0 + 0.2 * rnd()) * step;
        lit(xa, s * o1, zz(o1, l1), 0.3);                                                           // 3: its near point
        lit(x0 + 0.52 * step, s * on, zz(on, 0.5 * (l1 + l2)), 0.5);                                // 4: the notch between
        lit(xb, s * o2, zz(o2, l2), 0.7);                                                           // 5: its far point
        lit(x0 + 0.76 * step, s * out * 0.52, zz(out * 0.52, l2), 0.8);                              // 6: its far shoulder
        lit(x0 + 0.76 * step, s * wb, fold(wb), 0.85);                                              // 7: where it comes back
        tri(rib, base, last); tri(base, base + 1, last);
        tri(base, base + 7, base + 1); tri(base + 1, base + 7, base + 6); tri(base + 1, base + 6, base + 2); tri(base + 2, base + 6, base + 4); tri(base + 2, base + 4, base + 3); tri(base + 6, base + 5, base + 4);
        rib = base; last = base + 7;
        ends.push([xa, s * o1, zz(o1, l1), x0 + 0.3 * step], [xb, s * o2, zz(o2, l2), x0 + 0.62 * step]);
      }
      // Its plain end: a lance, its edge waved, with a tooth or two.
      const m = o.tip > 0.4 ? 5 : 4, broad = hw * wide(lobed) * (0.4 + 0.4 * o.tip);
      for (let j = 0; j <= m; j++) {
        const t = j / m, x = lobed + o.tip * (0.12 + 0.88 * t), w = j === m ? 0 : broad * (j ? Math.pow(1 - t, 0.8) * (j % 2 ? 1.2 : 0.85) : 0.8), z = fold(w) + 0.3 * w * (rnd() - 0.5);
        base = part.pos.length / 3;
        lit(x, 0, 0, 0); if (j < m) lit(x, s * w, z, 0);
        tri(rib, base, last); if (j < m) tri(base, base + 1, last);
        rib = base; last = base + 1;
        if (j && j < m) ends.push([x, s * w, z, x - 0.05]);
      }
    }
    // Its spines, each going on the way its point does.
    for (const [x, w, z, from] of ends.concat([[1, 0, 0, 0.9]])) {
      const p = spot(x, w, z), d = _hdUnit(_hdAdd(_hdUnit(_hdSub(p, spot(from, w * 0.4, z * 0.4))), _hdMul(up, 0.3 * (rnd() - 0.3))));
      spine(B, p, d, sp * (0.6 + 0.7 * rnd()), 0.0008, dead ? [T.dead[1], T.dead[2]] : E.spines, up);
    }
    if (dead) return;
    // The midrib, white with wool.
    const P = B.pig, b0 = P.pos.length / 3, c = handLit(C(T.rib), 0.3);
    for (let i = 0; i <= 5; i++) { const x = 0.94 * i / 5, w = Math.max(0.0003, L * 0.0065 * (1 - 0.8 * x)); for (const s of [-1, 1]) _hdVert(P, spot(x, s * w, 0.0004 + o.fold * w), c, 9, 0); }
    for (let i = 0; i < 5; i++) { const a = b0 + i * 2; P.idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }

  // A leaf's own green: no two alike, the upper ones paler and greyer with wool.
  function green(k, q) {
    const s = 0.86 + 0.24 * q(), y = 0.12 * (q() - 0.5);
    return [s * (1 + 0.4 * k + y), s * (1 + 0.2 * k), s * (1 + 0.5 * k - y)];
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  // By stage: how tall its stems stand (of what they will), and what the head
  // `h` of stem `i` is doing: 0 the one at its end, which opens first, then its arms' from the top down.
  const STAGES = {
    leaf:   { tall: 0.45 },
    budded: { tall: 0.8, what: () => 'bud' },
    bud:    { tall: 0.96, what: (h, i) => (h ? 'bud' : i ? 'opening' : 'open') },
    flower: { tall: 1, what: (h, i) => (h === 0 ? (i === 2 ? 'over' : 'open') : h < 3 ? 'open' : h === 3 ? (i ? 'bud' : 'opening') : 'bud') },
    late:   { tall: 1, what: (h, i) => (h === 0 ? 'down' : h === 1 ? (i ? 'over' : 'down') : h === 2 ? 'open' : h === 3 ? 'open' : 'opening') },
    seed:   { tall: 1, what: (h, i) => (h === 0 ? (i ? 'husk' : 'down') : h === 3 ? 'over' : 'down') },
    dry:    { tall: 0.97, dry: 1, what: () => 'husk' },
  };

  function build(B, o) {
    const G = T.grow, E = T.leaf, rnd = o.rnd, H = o.H, W = o.W, v = o.v ? 1 : 0, whole = B.whole(), S = STAGES[o.stage] || STAGES.leaf, dry = S.dry, unit = Math.min(1, H / 0.9), spin = rnd() * 6.283;
    const wool = (k) => handLit(dry ? handMix(C(T.straw[0]), C(T.straw[1]), k * 1.3) : handMix(C(T.stem[0]), C(T.stem[1]), k * 1.6), 0.12);
    // The leaves about its foot.
    const nr = whole ? G.rosette[v] : 7;
    for (let i = 0; i < nr; i++) {
      const q = own(rnd), az = spin + i * 2.39996 + 0.4 * (q() - 0.5), len = Math.min(G.blade * unit, W * 0.42) * (0.72 + 0.4 * q()) * (dry ? 0.7 : 1);
      if (dry && i % 2) continue;
      blade(B, [Math.cos(az) * 0.012, 0.006, Math.sin(az) * 0.012], handDir(az, 0), [0, 1, 0], { len: len, wide: E.wide * (0.85 + 0.3 * q()), lobes: i % 3 ? 4 : 5, foot: 0.3, bare: 0.14, tip: 0.28 + 0.08 * q(), rise: dry ? 0.12 : 0.35 + 0.65 * (1 - i / nr), hang: dry ? 0.05 : 0.35 + 0.3 * q(), fold: dry ? 0.5 : 0.2 + 0.2 * q(), shade: green(0.1, q), dead: dry, rnd: q });
    }
    const ns = G.stems[v];
    for (let i = 0; i < ns; i++) {
      const q = own(rnd), az = spin + 0.7 + i * 6.2832 / ns + 0.5 * (q() - 0.5), out = G.lean * (i ? 1 + 0.5 * q() : 0.35), tall = H * S.tall * G.tall[i] * (0.97 + 0.05 * q()) - T.urn.high - (S.what ? T.brush.up * 0.8 : 0);
      const d0 = handDir(az, 1.5708 - out), pts = handPath([Math.cos(az) * 0.012 * i, 0.002, Math.sin(az) * 0.012 * i], d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.5)), tall, B.n(12, 4), 1);
      if (whole) for (let j = 1; j < pts.length - 1; j++) pts[j] = _hdAdd(pts[j], [0.003 * (q() - 0.5), 0, 0.003 * (q() - 0.5)]);
      handTube(B.pig, pts, (k) => unit * (T.thick[0] + (T.thick[1] - T.thick[0]) * k), B.n(6, 3), wool);
      const nodes = whole ? G.nodes : 5, a0 = q() * 6.283, arms = S.what ? G.heads[i] - 1 : 0;
      for (let j = 0; j < nodes; j++) {
        const k = 0.03 + 0.94 * Math.pow(j / (nodes - 1), 0.9), at = handAlong(pts, k), f = handRing(at.dir, a0 + j * 2.39996 + 0.3 * (q() - 0.5), dry ? 1.9 + 0.7 * q() : 1.0 - 0.35 * k + 0.2 * (q() - 0.5)), len = unit * (G.size[0] + (G.size[1] - G.size[0]) * Math.pow(k, 0.85)) * (0.85 + 0.3 * q());
        if (dry && j % 2) continue;
        blade(B, at.at, f.t, f.n, { len: len * (dry ? 0.75 : 1), wide: E.wide * (1.05 + 0.25 * q()) * (1 - 0.35 * k), lobes: Math.round(4.4 - 2 * k), foot: 0.6, bare: 0.03, tip: 0.3 + 0.26 * k, rise: 0.12, hang: dry ? 0.9 : 0.75 - 0.35 * k + 0.3 * q(), fold: dry ? 0.8 : 0.18 + 0.3 * q(), shade: green(k, q), dead: dry, rnd: q });
      }
      if (!S.what) continue;
      const last = pts.length - 1, face = _hdUnit(_hdAdd(_hdUnit(_hdSub(pts[last], pts[last - 1])), [0.3 * (q() - 0.5), 0, 0.3 * (q() - 0.5)]));
      bracts(B, pts[last], face, dry, q);
      head(B, pts[last], face, S.what(0, i), q, unit * (0.95 + 0.1 * q()));
      // Its arms, from the top down, each longer than the last and each ending in a head.
      for (let h = 1; h <= arms; h++) {
        const at = handAlong(pts, 0.94 - 0.105 * h), r = handRing(at.dir, a0 + 1 + h * 2.39996, 0.75), long = H * (G.arm[0] + G.arm[1] * h) * (0.85 + 0.3 * q()), line = handPath(at.at, r.t, _hdUnit(_hdAdd(_hdMul(r.t, 0.35), [0, 1, 0])), long, B.n(6, 2), 0.8), e = line[line.length - 1], state = S.what(h, i);
        handTube(B.pig, line, (k) => unit * T.thick[1] * (0.85 - 0.15 * k), B.n(5, 3), () => wool(1));
        for (let m = 0; m < B.n(3, 1); m++) {
          const w = handAlong(line, 0.12 + 0.3 * m), f = handRing(w.dir, q() * 6.283, dry ? 1.8 : 0.8);
          if (!dry || m === 1) blade(B, w.at, f.t, f.n, { len: unit * (0.062 - 0.011 * m) * (0.8 + 0.4 * q()), wide: 0.14, lobes: 2, foot: 0.6, bare: 0.04, tip: 0.55, rise: 0.1, hang: 0.4, fold: 0.4, shade: green(1, q), dead: dry, rnd: q });
        }
        const up = _hdUnit(_hdAdd(_hdUnit(_hdSub(e, line[line.length - 2])), [0.3 * (q() - 0.5), 0, 0.3 * (q() - 0.5)]));
        bracts(B, e, up, dry, q);
        head(B, e, up, state, q, unit * (state === 'bud' ? 0.62 + 0.3 * q() : 0.86 + 0.18 * q()));
      }
    }
  }
  // Two or three small spiny leaves close under a head.
  function bracts(B, at, ax, dry, q) {
    if (!B.whole()) return;
    for (let m = 0; m < (dry ? 1 : 3); m++) {
      const f = handRing(ax, m * 2.2 + q() * 2, dry ? 1.7 : 0.85 + 0.3 * q());
      blade(B, _hdAdd(at, _hdMul(ax, -0.002 - 0.006 * m)), f.t, f.n, { len: 0.017 + 0.014 * q(), wide: 0.12, lobes: 1, foot: 0.7, bare: 0.04, tip: 0.62, rise: 0.2, hang: -0.1, fold: 0.5, shade: green(1, q), dead: dry, rnd: q });
    }
  }

  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    if (diedBack(p, month)) return 'dry';
    const k = handPhase(month, p.bloom_start, p.bloom_end), months = (p.bloom_end - p.bloom_start + 12) % 12;
    if (k < 0) return k >= -1 ? 'budded' : 'leaf';
    if (k > 1) return 'seed';
    return k > 0.99 && months ? 'late' : k > 0 || months < 2 ? 'flower' : 'bud';
  }

  for (const key in KINDS) HAND_MODELS[key] = {
    key: key, variants: 2, leaf: KINDS[key].green, under: KINDS[key].under, rises: { leaf: true, budded: true },
    stage: stage, build(B, o) { T = KINDS[key]; build(B, o); } };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS, head, blade, urn, brush, down, husk, green, name: 'thistle' };
})();
