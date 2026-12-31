// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Eight grasses of the wild landscapes, made by hand (V5.15, F501) ─────────
//
// The grasses that stand in the seven walks (src/reference_ecosystem.py) and had the general body: a green tuft with a cream card
// for a head. The owner, 28 December 2026: "Do the wild landscapes and the other crude trees." All are on the shared grass kit
// (`handGrass`, 15zb-grasses.js); what is here is their rows and three heads. None has been reviewed. The numbers are
// iNaturalist photo ids; what no photograph settles is called an estimate.
//
//   * **Bluebunch fescue** (*Festuca idahoensis*, `panicle`): a dense ball of thread blades, blue-green over their own grey straw
//     (592777511, 329339853), and stiff bare culms well clear of it, thirty or so to a good clump (15395). In flower the panicle is
//     open: four or five thin branches going up at a slant, two to four pale green spikelets 12 mm long toward the end of each,
//     dark anthers under them (296515636). It closes after, and is a straw line (696962004, 599384901).
//   * **Foothills rough fescue** (*Festuca campestris*, `panicle`): the big tussock of the foothills, stiff blue-green blades 1.5 mm
//     wide among as many dead ones (211255560, 611708093), its culms red-purple at the foot (157445974). The head is narrow from first to last,
//     12 to 15 cm, wine-purple in June (202113422), straw later (149261197).
//   * **Western fescue** (*Festuca occidentalis*, `panicle`): a tuft of curling hair-fine blades 15 cm high and a few wire culms four
//     times as tall, each bent over at its end with a loose panicle hanging to one side, every floret with an awn as long as itself
//     (1708018, a pressed plant with its ruler; 211652087).
//   * **Spike trisetum** (*Koeleria spicata*, `brush`): a dense tuft with a fan of thirty and more heads over it (960943, 552641279), each a close
//     column 5 to 8 cm long, dark wine with shining edges and a fuzz of bent awns (14190852, 960942); straw from August (318353019, 174407585).
//   * **Alpine bluegrass** (*Poa alpina*, `panicle`): a low turf of short broad blunt blades, 3 to 4 mm wide (533111307), and panicles like
//     small firs, 4 to 6 cm, of plump spikelets purple below and cream at the tips (170388064, 535536555, 552539747).
//   * **Sandberg bluegrass** (*Poa secunda*, `panicle`): fine blades no more than a hand high, soon dry, and straight thin culms with a narrow
//     head, green and purple in May (172485685, 261555001) and all of it gold by July (27723700, 110059577).
//   * **Tufted tall manna grass** (*Glyceria elata*, `panicle`): soft broad blades all up tall culms (457357066), and a wide airy panicle whose
//     branches droop, strung with small green spikelets of five or six blunt florets (8653912, 34358, 237283589).
//   * **Sideoats grama** (*Bouteloua curtipendula*, `sideoats`): what names it is the head: thirty to forty short spikes hung down one side of
//     a thin axis 20 cm long, each three to five spikelets like a shut claw. Purple with orange-red anthers in July (306289339,
//     46904110), golden by September (12747484), pale and half fallen in winter (14334199). Blades at the foot, curling as they dry (411937751).
//
// Estimates: every count; the spring and the winter of all eight; the western fescue's fresh colours, which only a pressed plant shows whole.
//
(function () {
  const G = globalThis.handGrass, add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit;
  const straw = (c) => { const S = G.S, C = G.colours(); return S.dry ? C.dry : handMix(c, C.seed, S.tone); };

  // ── the panicle: thread branches up an axis, their spikelets toward their ends ──
  // A row's `pan`: `nodes`, joints up it; `whorl`, branches at one (the least, and how many more there may be); `reach`, the lowest one's
  // length by the head's; `out`, how far they stand off the axis shut and open (radians); `droop`, how far they hang then; `bare`, the
  // share of a branch with nothing on it; `per`, spikelets to a metre of branch; `twigs`, side branches of a long one; `foot`, a
  // spikelet's stalk (m); `side`, how far round the axis they go (the whole way without it); `sink`, how far a spikelet hangs its head.
  function panicle(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), P = T.pan, q = handAlong(cp, 1), len = T.spike * (0.76 + 0.44 * rnd()) * (0.5 + 0.5 * S.grow), way = az + 1.8 * (rnd() - 0.5);
    const over = unit(add(q.dir, mul(handDir(way, -0.35), (T.nod || 0) * S.nod * (0.5 + rnd())))), ax = handPath(q.at, q.dir, over, len, B.n(7, 2), 1.4);
    const wide = P.out[0] + (P.out[1] - P.out[0]) * (S.grow < 1 ? 0 : S.open);
    if (!B.whole()) {
      // Its shadow: the axis, and a few of its branches as ribbons where it stands open.
      G.thread(B, ax, P.out[1] < 0.6 ? T.grain.len * 0.8 : 0.0025, G.aged(C.h1), 0.8);
      for (let b = 0; b < (wide > 0.5 ? 5 : 0); b++) {
        const p = handAlong(ax, 0.04 + 0.17 * b), f = handRing(p.dir, b * 2.4, wide), l = len * P.reach * (1 - 0.17 * b);
        G.thread(B, [p.at, add(p.at, add(mul(f.t, l), [0, -l * 0.4 * P.droop * S.open, 0]))], T.grain.len * 0.55, G.aged(C.h1), 0);
      }
      return;
    }
    const line = straw(C.axis || C.culm), hang = P.droop * S.open, sink = (P.sink || 0) * S.nod;
    handTube(B.pig, ax, (k) => T.thick * 0.5 * (1 - 0.65 * k), 3, handLit(line, 0.2));
    const ear = (at, d) => G.spikelet(B, at, unit(add(d, [0, -sink * (0.6 + 0.8 * rnd()), 0])), rnd);
    const string = (bp, lb, bare) => {
      const n = Math.max(1, Math.round(lb * (1 - bare) * P.per * (0.8 + 0.4 * rnd())));
      for (let i = 0; i < n; i++) {
        const last = i === n - 1, e = handAlong(bp, last ? 1 : bare + (1 - bare) * (i + 0.3 * rnd()) / n), g = handRing(e.dir, i * 2.4 + rnd(), last ? 0.05 : 0.25 + 0.35 * rnd() + 0.3 * S.open);
        const at = last ? e.at : add(e.at, mul(g.t, P.foot * (0.4 + rnd())));
        if (!last && P.foot > 0.0006) G.thread(B, [e.at, at], 0.0003, line, 0);
        ear(at, g.t);
      }
    };
    for (let j = 0; j < P.nodes; j++) {
      const k = j / P.nodes, p = handAlong(ax, 0.02 + 0.95 * k), w = k > 0.7 ? 1 : P.whorl[0] + Math.floor(rnd() * (P.whorl[1] + 1));
      for (let b = 0; b < w; b++) {
        const turn = P.side ? way + (rnd() - 0.5) * P.side + (j % 2 ? 0.6 : -0.6) * P.side * 0.5 : j * 2.4 + b * 6.283 / w + 0.6 * (rnd() - 0.5);
        const f = P.side ? { t: unit(add(mul(p.dir, Math.cos(wide)), mul(handDir(turn, 0), Math.sin(wide) * (0.75 + 0.5 * rnd())))) } : handRing(p.dir, turn, wide * (0.75 + 0.45 * rnd()));
        const lb = Math.max(0.004, len * P.reach * Math.pow(1 - 0.92 * k, 0.8) * (b ? 0.45 + 0.35 * rnd() : 0.8 + 0.4 * rnd()));
        const bp = handPath(p.at, f.t, unit(add(f.t, [0, -hang * (0.5 + 0.9 * rnd()), 0])), lb, lb > 0.03 ? 4 : 2, 1.3);
        G.thread(B, bp, 0.00045, line, 1.1);
        string(bp, lb, P.bare);
        for (let t = 0; t < (lb > 0.045 ? P.twigs || 0 : 0); t++) {
          const e = handAlong(bp, 0.25 + 0.5 * (t + rnd()) / P.twigs), g = handRing(e.dir, t * 2.4 + 2 * rnd(), 0.35 + 0.4 * rnd()), lt = lb * (0.22 + 0.3 * rnd());
          const tp = handPath(e.at, g.t, unit(add(g.t, [0, -hang * 0.6, 0])), lt, 2, 1);
          G.thread(B, tp, 0.0003, line, 1.1);
          string(tp, lt, 0.2);
        }
      }
    }
    const e = handAlong(ax, 1);
    ear(e.at, e.dir);
  }

  // ── spike trisetum: a close column of shining scales, with a bent awn out of each ──
  function brush(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), len = T.spike * (0.72 + 0.56 * rnd()) * (0.5 + 0.5 * S.grow);
    const ax = handPath(q.at, q.dir, unit(add(q.dir, mul(handDir(az + 2 * (rnd() - 0.5), -0.2), 0.3 * rnd() * S.nod))), len, B.n(7, 3), 1.3);
    const wide = (k) => (k < 0.2 ? 0.55 + 2.25 * k : Math.pow(Math.max(0, 1 - (k - 0.2) / 0.82), 0.6)), own = 0.88 + 0.24 * rnd();
    if (!B.whole()) { handTube(B.pig, ax, (k) => T.arm * 1.05 * wide(k), 4, handLit(G.aged(C.h0), 0.35), 1); return; }
    handTube(B.pig, ax, (k) => 0.0006 - 0.0003 * k, 3, handLit(straw(C.culm), 0.2));
    const n = Math.round(len / T.pitch), dark = G.aged(C.h0), mid = G.aged(C.h1), pale = G.aged(C.h2), awn = G.aged(C.awn);
    for (let i = 0; i < n; i++) {
      // Lower down it is in tufts, with a glimpse of the axis between two of them.
      const x = (i + rnd()) / n, k = x < 0.3 ? 0.3 * (Math.floor(x / 0.06) + 0.72 * ((x / 0.06) % 1)) * 0.2 : x, p = handAlong(ax, k), v = own * (0.86 + 0.28 * rnd());
      const f = handRing(p.dir, i * 2.39996 + 0.5 * rnd(), (0.3 + 0.3 * S.open) * (0.7 + 0.6 * rnd())), at = add(p.at, mul(f.r, T.arm * 0.45 * wide(k) * rnd()));
      const L = T.grain.len * (0.85 + 0.3 * rnd()) * (0.75 + 0.25 * wide(k)), side = _hdCross(f.t, f.n);
      for (const e of [1, -1]) {
        const d = unit(add(f.t, mul(side, e * (0.08 + 0.12 * S.open))));
        G.scale(B, at, d, unit(add(mul(f.n, -1), mul(side, e * 0.6))), L * (e > 0 ? 1 : 0.86), T.grain.wid, mul(dark, v), mul(e > 0 ? mid : pale, v), 0.4, 0.5);
      }
      // The awn: straight at first, then bent out and a little down.
      const tip = add(at, mul(f.t, L * 0.72)), out = unit(add(mul(f.t, 0.55), add(mul(f.r, 0.75), [0, -0.25 * rnd(), 0])));
      G.thread(B, [tip, add(tip, mul(f.t, L * 0.4)), add(add(tip, mul(f.t, L * 0.4)), mul(out, L * (0.4 + 0.35 * rnd())))], 0.00026, mul(awn, v), 0.5, _hdTurn(f.n, f.t, 3.2 * rnd()));
      if (rnd() < 0.3 * S.anth) G.anther(B, add(at, mul(f.t, L * 0.8)), side, 0.0024, rnd);
    }
  }

  // ── sideoats grama: short spikes hung along one side of a thin axis ──
  function sideoats(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), O = T.oats, q = handAlong(cp, 1), len = T.spike * (0.75 + 0.45 * rnd()) * (0.5 + 0.5 * S.grow), way = az + 1.4 * (rnd() - 0.5);
    const ax = handPath(q.at, q.dir, unit(add(q.dir, mul(handDir(way, -0.15), 0.4 * S.nod * (0.4 + rnd())))), len, B.n(9, 3), 1.6), n = Math.round(len / O.gap);
    const line = straw(C.axis || C.culm), dark = G.aged(C.h0), mid = G.aged(C.h1), pale = G.aged(C.h2);
    if (!B.whole()) {
      G.thread(B, ax, 0.0012, line, 0.5);
      for (let i = 0; i < 12; i++) { const p = handAlong(ax, 0.04 + 0.08 * i), d = unit(add(mul(handDir(way + (i % 2 ? 0.7 : -0.7), 0), 0.6), [0, -0.8, 0])); handKite(B.pig, p.at, d, _hdCross(d, p.dir), O.len * 1.2, 0.0035, 0.5, handLit(dark, 0.4), handLit(mid, 0.4)); }
      return;
    }
    handTube(B.pig, ax, (k) => T.thick * 0.55 * (1 - 0.6 * k), 4, handLit(line, 0.2));
    for (let i = 0; i < n; i++) {
      if (S.shed && rnd() < S.shed * (1.3 - i / n)) continue;
      const k = (i + 0.35 * rnd()) / n, p = handAlong(ax, k), size = (1 - 0.35 * k * k) * (0.85 + 0.3 * rnd()), side = way + (i % 2 ? 0.75 : -0.75) + 0.7 * (rnd() - 0.5);
      // Shut against the axis in bud; hanging in flower; stiff and standing out once it is dry.
      const lift = S.grow < 1 ? 1.1 : -0.95 + 0.75 * S.tone + 0.35 * (rnd() - 0.5), d = unit(add(mul(handDir(side, lift), 1), mul(p.dir, S.grow < 1 ? 1.2 : 0)));
      const foot = add(p.at, mul(unit(add(mul(p.dir, 0.6), handDir(side, 0))), 0.0011)), m = O.n[0] + Math.floor(rnd() * (O.n[1] + 1)), u = _hdPerp(d), v = 0.85 + 0.3 * rnd();
      G.thread(B, [p.at, foot], 0.0005, line, 0);
      for (let s = 0; s < m; s++) {
        // One spikelet: a dark glume along its back, and its floret, paler, past that with a bristle at its tip.
        const f = handRing(d, s * 6.283 / m + rnd() * 0.5, (0.1 + 0.1 * S.tone) * (0.6 + 0.8 * rnd())), L = O.len * size * (0.82 + 0.3 * rnd()), at = add(foot, mul(d, O.len * 0.12 * (s % 3) * size));
        G.scale(B, at, f.t, f.r, L * 0.86, O.wid, mul(dark, v), mul(mid, v), 0.45, 0.45);
        G.scale(B, add(at, mul(f.t, L * 0.2)), unit(add(f.t, mul(f.r, 0.06))), _hdCross(f.t, f.r), L * 0.8, O.wid * 0.85, mul(mid, v), mul(pale, v), 0.3, 0.5);
        handSliver(B.pig, add(at, mul(f.t, L * 0.94)), unit(add(f.t, mul(f.r, 0.15))), u, L * 0.24, 0.0004, 0, handLit(mul(pale, v), 0.4), handLit(mul(pale, v), 0.4));
      }
      // Its anthers: orange, as long as a grain of rice is thick, out of the end of it.
      for (let s = 0; s < 3; s++) if (rnd() < O.anthers * S.anth) {
        const f = handRing(d, s * 2.1 + rnd(), 0.35 + 0.4 * rnd()), at = add(foot, mul(d, O.len * size * (0.75 + 0.2 * rnd()))), c = handLit(C.anther, 0.6), w = unit(add(f.t, [0, -0.5 * rnd(), 0]));
        for (const g of [f.n, _hdCross(f.n, w)]) handKite(B.pig, at, w, g, 0.0036, 0.0009, 0.5, c, c);
      }
    }
  }

  // The kit's year, for a panicle that closes once it has flowered, for one that stays open, and for a head whose spikes drop.
  const Y = G.STAGES, closes = Object.assign({}, Y, { late: Object.assign({}, Y.late, { open: 0.4, nod: 1 }), seed: Object.assign({}, Y.seed, { open: 0.12, nod: 1 }), dry: Object.assign({}, Y.dry, { open: 0.15, nod: 1.1 }) });
  const stays = Object.assign({}, Y, { late: Object.assign({}, Y.late, { open: 0.95 }), seed: Object.assign({}, Y.seed, { open: 0.8 }), dry: Object.assign({}, Y.dry, { open: 0.7 }) });
  const drops = Object.assign({}, Y, { late: Object.assign({}, Y.late, { tone: 0.45, shed: 0 }), seed: Object.assign({}, Y.seed, { shed: 0.08 }), dry: Object.assign({}, Y.dry, { shed: 0.45 }) });

  const KINDS = {
    'festuca idahoensis': {
      green: '#76886a', head: panicle, stages: closes, foot: 0.17, spread: 0.46, tall: [0.66, 0.34], jag: 0.14, culms: [32, 28, 9], thick: 0.0006,
      blade: { n: 560, far: 72, hang: true, len: 0.33, most: 0.58, wid: 0.0011, lean: 1.0, arch: 0.7, rows: 5, fat: 4.5, gone: 0.35 },
      thatch: 90, spike: 0.1, over: 1, fling: 0.35, nod: 0.3, stays: 0.2,
      pan: { nodes: 9, whorl: [1, 0], reach: 0.46, out: [0.14, 0.62], droop: 0.12, bare: 0.38, per: 66, foot: 0.003 },
      grain: { len: 0.0122, wid: 0.0021, n: 4, glume: 0.44, lem: 0.62, fan: 0.1, awn: 0.0032, keel: 0.4 },
      col: { culm: '#94a87e', h0: '#aaa688', h1: '#b4c290', h2: '#e6e9cd', seed: '#cdb482', dry: '#c9b68c', straw: '#bfae88', anther: '#5e3d4c' } },
    'festuca campestris': {
      green: '#6b8068', head: panicle, stages: closes, foot: 0.2, spread: 0.44, tall: [0.7, 0.3], jag: 0.16, culms: [25, 22, 9], thick: 0.0009,
      blade: { n: 600, far: 74, hang: true, len: 0.52, most: 0.6, wid: 0.0016, lean: 0.98, arch: 0.85, rows: 5, fat: 3.6, gone: 0.4 },
      thatch: 130, spike: 0.145, over: 1, fling: 0.35, nod: 0.4, stays: 0.25,
      pan: { nodes: 21, whorl: [1, 1], reach: 0.25, out: [0.06, 0.15], droop: 0, bare: 0.1, per: 84, foot: 0.0012 },
      grain: { len: 0.0128, wid: 0.0034, n: 3, glume: 0.7, lem: 0.66, fan: 0.08, awn: 0, keel: 0.4 },
      col: { culm: '#8fa07a', low: '#8a3d4e', h0: '#553044', h1: '#7a5564', h2: '#b19aa2', seed: '#cdb78a', dry: '#c8b791', straw: '#c0b08a', anther: '#d9c98a' } },
    'festuca occidentalis': {
      green: '#6d9550', head: panicle, stages: closes, foot: 0.15, spread: 0.46, tall: [0.72, 0.28], jag: 0.2, culms: [17, 15, 6], thick: 0.0005,
      blade: { n: 460, far: 64, hang: true, len: 0.25, most: 0.44, wid: 0.0008, lean: 1.1, arch: 1.35, curl: 3, rows: 6, fat: 5 },
      thatch: 50, spike: 0.13, over: 0.75, fling: 0.7, nod: 1.7, stays: 0.2,
      pan: { nodes: 7, whorl: [1, 1], reach: 0.42, out: [0.22, 0.7], droop: 0.8, bare: 0.38, per: 58, foot: 0.003, sink: 0.8 },
      grain: { len: 0.0092, wid: 0.0022, n: 4, glume: 0.42, lem: 0.6, fan: 0.16, awn: 0.0068, keel: 0.35 },
      col: { culm: '#8da560', h0: '#8c7a72', h1: '#93ab66', h2: '#cdd6a4', seed: '#c6ab74', dry: '#c3b087', anther: '#e0d28a' } },
    'koeleria spicata': {
      green: '#7e9a5c', head: brush, foot: 0.17, spread: 0.5, tall: [0.66, 0.34], jag: 0.16, culms: [42, 37, 12], thick: 0.0009,
      blade: { n: 300, far: 60, hang: true, len: 0.22, most: 0.46, wid: 0.0021, lean: 1.05, arch: 0.7, rows: 5, fat: 2.6, gone: 0.35 },
      stem: { n: 1, to: 0.35, len: 0.09 }, thatch: 46, spike: 0.064, over: 1, fling: 0.35, arm: 0.0066, pitch: 0.00076, stays: 0.3,
      grain: { len: 0.0066, wid: 0.0019 },
      col: { culm: '#95a578', h0: '#5c3a48', h1: '#957f66', h2: '#ddd7b2', awn: '#96767a', seed: '#cda566', dry: '#bfa67c', straw: '#c2ab7c', anther: '#e8dca0' } },
    'poa alpina': {
      green: '#6a8a48', head: panicle, stages: stays, foot: 0.3, spread: 0.5, tall: [0.68, 0.32], jag: 0.24, culms: [27, 24, 9], thick: 0.0009,
      blade: { n: 230, far: 50, hang: true, len: 0.086, most: 0.34, wid: 0.0042, heel: 0.85, lean: 1.28, arch: 0.75, rows: 5, cols: 2, fat: 1.7, gone: 0.25 },
      stem: { n: 2, to: 0.45, len: 0.05 }, thatch: 60, spike: 0.058, over: 1, fling: 0.7, nod: 0.3, stays: 0.3,
      pan: { nodes: 9, whorl: [2, 0], reach: 0.42, out: [0.3, 0.95], droop: 0.1, bare: 0.28, per: 230, foot: 0.0012 },
      grain: { len: 0.0066, wid: 0.0027, n: 4, glume: 0.66, lem: 0.62, fan: 0.22, awn: 0, keel: 0.45 },
      col: { culm: '#8d8a68', axis: '#7a5562', h0: '#5a3350', h1: '#8a6474', h2: '#e2d6b6', seed: '#b89a72', dry: '#b9a27c', straw: '#b8a878', anther: '#e8dc9c' } },
    'poa secunda': {
      green: '#84965c', head: panicle, stages: closes, foot: 0.17, spread: 0.42, tall: [0.66, 0.34], jag: 0.18, culms: [26, 23, 9], thick: 0.0006,
      blade: { n: 210, far: 50, hang: true, len: 0.12, most: 0.3, wid: 0.0015, lean: 1.15, arch: 0.95, curl: 2, rows: 5, fat: 3.4, gone: 0.75 },
      stem: { n: 1, to: 0.3, len: 0.05 }, thatch: 46, spike: 0.088, over: 1, fling: 0.3, nod: 0.3,
      pan: { nodes: 11, whorl: [2, 1], reach: 0.25, out: [0.12, 0.36], droop: 0, bare: 0.2, per: 150, foot: 0.0012 },
      grain: { len: 0.0068, wid: 0.0018, n: 3, glume: 0.6, lem: 0.62, fan: 0.12, awn: 0, keel: 0.3 },
      col: { culm: '#a3a868', h0: '#8b7a72', h1: '#9db07a', h2: '#cbbfa2', seed: '#d9b873', dry: '#cdb688', straw: '#cdb27a', anther: '#e6d98a' } },
    'glyceria elata': {
      green: '#5f9440', head: panicle, stages: stays, foot: 0.24, spread: 0.42, tall: [0.72, 0.28], jag: 0.2, culms: [13, 11, 5], thick: 0.0026,
      blade: { n: 40, far: 18, hang: true, len: 0.44, most: 0.26, wid: 0.011, lean: 0.85, arch: 1.7, rows: 7, cols: 2, fat: 1.3 },
      stem: { n: 8, to: 0.8, len: 0.34, out: 0.5, sheath: 0.07 }, shoots: 12, thatch: 14, spike: 0.29, over: 1, fling: 0.6, nod: 0.5, stays: 0.4,
      pan: { nodes: 9, whorl: [2, 1], reach: 0.45, out: [0.25, 1.15], droop: 0.8, bare: 0.32, per: 74, foot: 0.0022, twigs: 3, sink: 0.35 },
      grain: { len: 0.006, wid: 0.0026, n: 4, glume: 0.34, lem: 0.42, fan: 0.24, awn: 0 },
      col: { culm: '#8fb05c', sheath: '#8aa95a', joint: '#7b8f4a', h0: '#93a062', h1: '#a3b56c', h2: '#d3d8ae', seed: '#b59a68', dry: '#bba883', anther: '#e6da90' } },
    'bouteloua curtipendula': {
      green: '#7f9568', head: sideoats, stages: drops, foot: 0.16, spread: 0.42, tall: [0.72, 0.28], jag: 0.16, culms: [28, 25, 9], thick: 0.0011,
      blade: { n: 190, far: 46, hang: true, len: 0.3, most: 0.44, wid: 0.0034, lean: 0.95, arch: 1.25, curl: 2.4, rows: 6, fat: 2, gone: 0.6 },
      stem: { n: 4, to: 0.5, len: 0.17, out: 0.55 }, shoots: 4, thatch: 34, spike: 0.2, over: 1, fling: 0.35, stays: 0.2,
      oats: { gap: 0.0062, len: 0.0118, wid: 0.0025, n: [3, 2], anthers: 0.45 },
      col: { culm: '#94a874', h0: '#743c58', h1: '#a97c8a', h2: '#cdbab2', seed: '#d8ab58', dry: '#d6c49a', straw: '#cfa873', anther: '#e4552c' } },
  };

  HAND_MODELS['festuca idahoensis'] = G.model('festuca idahoensis', KINDS['festuca idahoensis']);
  HAND_MODELS['festuca campestris'] = G.model('festuca campestris', KINDS['festuca campestris']);
  HAND_MODELS['festuca occidentalis'] = G.model('festuca occidentalis', KINDS['festuca occidentalis']);
  HAND_MODELS['koeleria spicata'] = G.model('koeleria spicata', KINDS['koeleria spicata']);
  HAND_MODELS['poa alpina'] = G.model('poa alpina', KINDS['poa alpina']);
  HAND_MODELS['poa secunda'] = G.model('poa secunda', KINDS['poa secunda']);
  HAND_MODELS['glyceria elata'] = G.model('glyceria elata', KINDS['glyceria elata']);
  HAND_MODELS['bouteloua curtipendula'] = G.model('bouteloua curtipendula', KINDS['bouteloua curtipendula']);
})();
