// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The heaths: Labrador Tea's heads of white flowers and hung capsules, and
//    the blueberry's bells and berries, made by hand (V4.73, F369) ──────────
//
// What the app drew: for one a flat card of five white petals, for the other a
// pink bell with nothing round it, and for both one bunch of dots. In the
// photographs (iNaturalist photo ids):
//
//   * **Labrador Tea**, *Ledum groenlandicum*: a head 4 to 5 cm across at the
//     shoot's end, 16 to 30 white flowers all leaving from one place on pale
//     green stalks, over a dome and a little under it (401453944, 44570815,
//     14124095). A flower is a centimetre across: five blunt narrow petals
//     bent a little back, a green bead in the middle, and six or seven white
//     threads half as long again as the petals, a tan head on each
//     (316086135). Its stalks then grow, arch over, and hang a tan capsule
//     each, its dead style like a tail (235573647); they stay on the shrub
//     brown and split (191027376). Beside them, from late summer until it
//     flowers, a fat bud of pink and rust scales sits in the topmost leaves
//     (235573647);
//   * **Velvet-leaf Blueberry**, *Vaccinium myrtilloides*: three to seven
//     bells hung from one short stalk under the first leaves (387266168). A
//     bell is 6 mm long, rose with a paler seam between its five lobes, their
//     points cream and turned out, in a green cup with five broad pink-edged
//     teeth; wine-red scales at the cluster's foot (394259470). In fruit two
//     to six berries of 8 mm, blue under a pale bloom, darker where that is
//     rubbed, each with a dark five-pointed crown on its end; some still green
//     and pink among them (473424791).
//
// Their leaves are rows of 22c-leafrows.js: the tea's rolled under at the
// margin, rust-woolled beneath, and in the cold hung straight down
// (257798890, 253556757).
//
// Estimates, stated (P9): the share of a shrub's shoots that carry one; how
// many old heads a winter leaves; what share of a cluster is still unripe.

(function () {
  const rgb = woodyHue;
  const span = (r, x) => r[0] + (r[1] - r[0]) * x;
  // The numbers of the `j`th thing on a part, the same in both its builds.
  const ownOf = (o) => { const seed = Math.floor(o.rnd() * 1e6); return (j) => mulberry32(seed + 7919 * j); };
  const UP = [0, 1, 0];
  const YOUNG = 0.35;                                 // of its grown height, how small a shrub bears none
  const grown = (p) => !((p.opacity == null ? 1 : p.opacity) < 0.25 || (p.drawn && p.drawn.mature_h && p.height_m < YOUNG * p.drawn.mature_h));

  // ── Labrador Tea ──────────────────────────────────────────────────────────
  const TEA = {
    many: [17, 29], stalk: [0.013, 0.0205], open: 1.75, rise: 1.15, neck: 0.0095,   // flowers; metres; how far over from the top the last of them lean, and in fruit; how high they leave from
    petal: [0.0052, 0.0027], ovary: 0.0012, thread: [0.0062, 0.0082], threads: 6,
    pod: [0.005, 0.0018], tail: 0.005, arch: 1.25,                  // a capsule and its tail; how much longer its stalk has grown
    stalkA: '#a9bd6c', stalkB: '#c4cf94', white: '#f8f9f5', shade: '#dde5cf', back: '#eef1e6', bead: '#a3bd68', beadB: '#c8d69c', head: '#d2b274', scale: '#a8683c',
    set: '#a4b86a', green: '#a7a56c', tan: '#c3a988', blush: '#cfa595', dry: '#8b6746', split: '#4a3426', stem: '#cdb383', stemDry: '#97795a', dead: '#a98a62',
  };

  // One flower at `at`, its face to `ax`. A metre and more off, a star of five
  // and three threads.
  function star(B, at, ax, turn, r) {
    const [long, wide] = TEA.petal, size = 0.9 + 0.2 * r(), white = rgb(TEA.white), shade = rgb(TEA.shade), back = handLit(rgb(TEA.back), 0.6), whole = B.whole(), back0 = 0.12 + 0.25 * r();
    if (!whole) {
      const P = B.pig, base = P.pos.length / 3;
      _hdVert(P, at, handLit(handMix(rgb(TEA.bead), shade, 0.55), 0.5), 9, 0, back);
      for (let k = 0; k < 10; k++) {
        const f = handRing(ax, turn + Math.floor(k / 2) * 1.2566 + (k % 2 ? 0.3 : -0.3), 1.45 + back0);
        _hdVert(P, _hdAdd(at, _hdMul(f.t, long * size)), handLit(white, 0.6), 9, 0, back);
        if (k % 2) P.idx.push(base, base + k, base + k + 1);
      }
      for (let k = 0; k < 3; k++) {
        const f = handRing(ax, turn + 0.5 + k * 2.0944, 0.5);
        handSliver(P, at, f.t, _hdCross(f.t, f.n), span(TEA.thread, 0.5), 0.0007, 1, handLit(white, 0.6), handLit(handMix(white, rgb(TEA.head), 0.35), 0.5));
      }
      return;
    }
    for (let k = 0; k < 5; k++) {
      const x = Math.sin(turn * 3 + k * 2.3), y = Math.sin(turn * 5 + k * 3.9), f = handRing(ax, turn + k * 1.2566 + 0.12 * y, 1.4 + 0.1 * x);
      handSheet(B.pig, _hdAdd(at, _hdMul(f.r, TEA.ovary * 0.55)), f.t, f.n, {
        len: long * size, wid: wide * size, rows: 3, cols: 2, profile: handOutline(0.6, 0.34, 0.42, 0.9), cup: 0.45 + 0.2 * y, bend: (u) => -(back0 + 0.25 * x) * u, twist: 0.2 * y,
        col: (u, v) => handLit(handMix(shade, white, Math.min(1, 0.15 + 2 * u) * (1 - 0.1 * (1 - Math.abs(v)))), 0.6), back: () => back,
      });
    }
    const bead = rgb(TEA.bead), beadB = rgb(TEA.beadB);
    handLathe(B.pig, at, ax, [[-0.0004, TEA.ovary * 0.5], [0.0008, TEA.ovary], [0.0018, TEA.ovary * 0.85], [0.0024, 0]], 6, (k, a) => handLit(handMix(bead, beadB, 0.7 * k + 0.2 * Math.cos(5 * a)), 0.4));
    handSliver(B.pig, _hdAdd(at, _hdMul(ax, 0.0021)), ax, _hdPerp(ax), 0.004, 0.0004, 0, handLit(beadB, 0.5), handLit(beadB, 0.5));
    // Its threads, bowed out and in again, each with its head.
    for (let k = 0; k < TEA.threads; k++) {
      const f = handRing(ax, turn + 0.4 + k * 6.2832 / TEA.threads + 0.35 * (r() - 0.5), 0.55 + 0.35 * r()), t1 = _hdUnit(_hdAdd(f.t, _hdMul(ax, 0.55))), long1 = span(TEA.thread, r());
      const line = handPath(_hdAdd(at, _hdMul(f.r, TEA.ovary * 0.8)), f.t, t1, long1, 2, 1), side = _hdCross(t1, f.r), tip = line[2];
      const w = _hdMul(_hdUnit(side), 0.00019), P = B.pig, b = P.pos.length / 3, c = handLit(white, 0.6);
      for (const q of line) { _hdVert(P, _hdAdd(q, w), c, 9, 0); _hdVert(P, _hdSub(q, w), c, 9, 0); }
      P.idx.push(b, b + 1, b + 2, b + 1, b + 3, b + 2, b + 2, b + 3, b + 4, b + 3, b + 5, b + 4);
      handKite(P, _hdSub(tip, _hdMul(t1, 0.0003)), t1, _hdUnit(side), 0.0011, 0.0008, 0.5, handLit(rgb(TEA.head), 0.4), handLit(rgb(TEA.head), 0.4));
    }
  }

  // A capsule hung from its stalk's end at `at` along `ax`: ribbed, its style
  // on its end. `dry`: split up from its foot into its five leaves.
  function capsule(B, at, ax, c, dry, r) {
    const [long, fat] = TEA.pod, size = 0.85 + 0.3 * r(), end = _hdAdd(at, _hdMul(ax, long * size * 0.98)), dead = handLit(rgb(TEA.dead), 0.2);
    if (!B.whole()) {
      handPod(B.pig, at, ax, long * size, fat * size, 0.4, handLit(_hdMul(c, 0.85), 0.3), handLit(c, 0.35), handLit(_hdMul(c, 0.9), 0.3));
      handSliver(B.pig, end, ax, _hdPerp(ax), TEA.tail, 0.0006, 0, dead, dead);
      return;
    }
    if (dry) {
      for (let k = 0; k < 5; k++) {
        const f = handRing(ax, k * 1.2566 + r(), 0.5 + 0.35 * r());
        handSheet(B.pig, at, f.t, f.n, { len: long * size, wid: 0.0019, rows: 2, cols: 2, profile: handOutline(0.35, 0.5, 0.9, 0.7), cup: 0.8, bend: (u) => 0.9 * u, col: (u) => handLit(handMix(c, rgb(TEA.split), 0.35 * u), 0.2), back: () => handLit(rgb(TEA.split), 0.15) });
      }
    } else {
      handLathe(B.pig, at, ax, handEgg(long * size, fat * size, 5, 0.85, 0.75), 10, (k, a) => handLit(_hdMul(c, (0.86 + 0.2 * k) * (Math.round(a / 0.62832) % 2 ? 0.86 : 1.06)), 0.35));
    }
    handTube(B.pig, handPath(end, ax, _hdUnit(_hdAdd(ax, _hdMul(_hdPerp(ax), 0.5 * (r() - 0.5)))), TEA.tail * (0.7 + 0.5 * r()), 2, 1), (k) => 0.00025 * (1 - 0.4 * k), 3, dead);
  }

  function teaHead(B, o) {
    const st = o.stage, own = ownOf(o), r0 = own(0), whole = B.whole(), n = Math.round(span(TEA.many, r0())), spin = r0() * 6.283, lop = [0.25 * (r0() - 0.5), 0, 0.25 * (r0() - 0.5)];
    const inFruit = st === 'fruit' || st === 'rest', dry = st === 'rest', stem = handLit(rgb(dry ? TEA.stemDry : inFruit ? TEA.stem : TEA.stalkA), 0.35), end = handLit(rgb(dry ? TEA.stemDry : inFruit ? TEA.stem : TEA.stalkB), 0.4);
    // What it stands on, and the rust scales it broke from.
    handTube(B.pig, [[0, -0.001, 0], [0, TEA.neck, 0]], (k) => 0.0012 - 0.0002 * k, B.n(5, 3), (k) => handLit(k > 0.5 ? stem : rgb(dry ? TEA.stemDry : TEA.scale), 0.25), 1);
    if (whole) for (let k = 0; k < 6; k++) {
      const f = handRing(UP, k * 1.0472 + r0(), 0.75 + 0.5 * r0());
      handKite(B.pig, [0, TEA.neck * 0.3, 0], f.t, _hdCross(f.t, f.n), 0.005, 0.0028, 0.5, handLit(rgb(TEA.scale), 0.25), handLit(_hdMul(rgb(TEA.scale), 0.75), 0.25));
    }
    for (let j = 0; j < n; j++) {
      const q = own(j + 1), x = (j + 0.5) / n, over = Math.acos(1 - x * (1 - Math.cos(inFruit ? TEA.rise : TEA.open))), f = handRing(UP, spin + j * 2.39996 + 0.4 * (q() - 0.5), over + 0.14 * (q() - 0.5));
      const away = _hdUnit(_hdAdd(f.t, lop)), from = [0, TEA.neck - 0.0045 * x, 0], long = span(TEA.stalk, q());
      if (inFruit) {
        if (dry && q() < 0.35) continue;                              // some have dropped by then
        const down = _hdUnit(_hdAdd(_hdMul(f.r, 0.35), [0, -1, 0])), line = handPath(from, _hdUnit(_hdAdd(away, [0, 0.55, 0])), down, long * TEA.arch, B.n(5, 3), 1.5), on = handAlong(line, 1), tone = q();
        if (whole) handTube(B.pig, line, 0.00032, 3, (k) => handLit(handMix(stem, handLit(rgb(TEA.set), 0.35), dry ? 0 : 0.5 * (1 - k)), 0.35));
        else ribbon(B.pig, line, 0.0008, stem);
        const c = dry ? _hdMul(rgb(TEA.dry), 0.8 + 0.4 * tone) : tone < 0.3 ? handMix(rgb(TEA.green), rgb(TEA.tan), tone * 2) : handMix(rgb(TEA.tan), rgb(TEA.blush), q());
        capsule(B, line[line.length - 1], on.dir, c, dry, q);
        continue;
      }
      const line = handPath(from, _hdUnit(_hdAdd(away, [0, 0.3, 0])), away, long, B.n(3, 1), 1), at = line[line.length - 1];
      if (whole) handTube(B.pig, line, 0.00033, 3, (k) => handLit(handMix(stem, end, k), 0.4));
      else handSliver(B.pig, from, away, _hdCross(away, f.r), long, 0.0009, 1, stem, end);
      const ax = _hdUnit(_hdAdd(away, _hdAdd([0, 0.12, 0], [0.3 * (q() - 0.5), 0.2 * (q() - 0.5), 0.3 * (q() - 0.5)])));
      // Its last month half have set: a green bead, its style, and a petal or none.
      if (st === 'late' && q() < 0.5) capsule(B, _hdSub(at, _hdMul(ax, 0.0004)), ax, handMix(rgb(TEA.set), rgb(TEA.beadB), 0.6 * q()), false, q);
      else star(B, at, ax, q() * 6.283, q);
    }
  }

  // A ribbon along a line, for the lighter build's bent stalks.
  function ribbon(P, line, wide, c) {
    const b = P.pos.length / 3, side = _hdUnit(_hdCross(_hdSub(line[line.length - 1], line[0]), [0.2, 0.3, 1])), w = _hdMul(side, wide / 2);
    line.forEach((q) => { _hdVert(P, _hdAdd(q, w), c, 9, 0); _hdVert(P, _hdSub(q, w), c, 9, 0); });
    for (let i = 0; i + 1 < line.length; i++) P.idx.push(b + 2 * i, b + 2 * i + 1, b + 2 * i + 2, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2);
  }

  // The bud next year's flowers are in: a fat egg of pressed scales, pink at
  // their middles and rust at their margins.
  const BUD = { len: 0.0088, rad: 0.0036, pink: '#d497ae', green: '#b9bd84', rust: '#a4653c' };
  function teaBud(B, o) {
    const own = ownOf(o), r = own(0), size = 0.75 + 0.35 * r(), long = BUD.len * size, rad = BUD.rad * size, pink = rgb(BUD.pink), green = rgb(BUD.green), rust = rgb(BUD.rust), hue = r();
    const base = handMix(pink, green, hue < 0.35 ? 0.6 : 0.15), at = [0, -0.0008, 0];
    if (!B.whole()) { woodyBall(B.pig, at, UP, long, rad, 4, 2, (k) => handLit(handMix(base, rust, k < 0.1 ? 1 : 0.2 + 0.3 * k), 0.3)); return; }
    handLathe(B.pig, at, UP, handEgg(long, rad, 7, 0.82, 0.62), 10, (k) => handLit(handMix(_hdMul(base, 0.72), rust, 0.35 * (1 - k)), 0.25));
    for (let i = 0; i < 18; i++) {                                    // its scales, in a spiral, each over the foot of the next
      const k = 0.02 + 0.8 * i / 18, w = rad * Math.pow(Math.sin(Math.PI * Math.pow(0.06 + 0.9 * k, 0.82)), 0.62), f = handRing(UP, i * 2.39996 + r() * 0.3, 0.42 - 0.95 * k);
      handSheet(B.pig, _hdAdd(at, _hdAdd([0, long * k, 0], _hdMul(f.r, w * 1.02))), f.t, _hdMul(f.n, -1), {
        len: 0.0034 * size * (1 - 0.35 * k), wid: 0.0036 * size * (1 - 0.35 * k), rows: 3, cols: 2, profile: handOutline(0.4, 0.8, 0.5, 0.9), cup: -0.75, bend: (u) => 0.5 * u,
        col: (u, v) => handLit(handMix(base, rust, Math.max(0, Math.max(1.6 * (u - 0.62), 1.5 * (Math.abs(v) - 0.72)))), 0.3), back: () => handLit(rust, 0.2),
      });
    }
  }

  // Its year, from the plant's own months (22k-woodyparts.js woodyYear).
  function teaYear(p, month) {
    if (!grown(p)) return '';
    const y = woodyYear(p, month), b = y.bloom, f = y.fruit;
    if (b === null) return '';
    if (b >= 0 && b <= 1) return b < 1 ? 'flower' : 'late';
    if (f !== null && f >= 0 && f <= 1) return 'fruit';
    return f !== null ? (b > 1 && f < 0 ? 'green' : 'rest') : '';           // (its dried heads stay on till it flowers again)
  }
  function teaBuds(p, month) {
    const y = woodyYear(p, month);
    return grown(p) && y.bloom !== null && !(y.bloom >= 0 && y.bloom <= 1) ? 'rest' : '';
  }

  WOODY_MODELS['ledum groenlandicum'] = {
    key: 'ledum groenlandicum', makes: { flowers: true, fruit: true }, spread: 1,
    parts: [{
      name: 'head', len: 0.038, wid: 0.062, variants: 4, tile: 128, stage: teaYear,
      sit: { share: (s) => (s === 'rest' ? 0.16 : s === 'fruit' ? 0.4 : 0.5), most: (s) => (s === 'rest' ? 170 : 480), ends: (s) => (s === 'rest' ? 0.12 : s === 'fruit' ? 0.32 : 0.42), how: 'up', back: 0 },
      build: teaHead,
    }, {
      name: 'bud', len: 0.0105, wid: 0.0115, variants: 3, tile: 64, stage: teaBuds,
      sit: { share: 0.42, most: 420, ends: 0.35, how: 'along', back: 0 },
      build: teaBud,
    }],
  };

  // ── the blueberry ─────────────────────────────────────────────────────────
  // By species, so that its kin are a row each.
  const KINDS = {
    'vaccinium myrtilloides': {
      len: 0.026, wid: 0.036,
      F: { many: [3, 7], stem: [0.005, 0.01], stalk: [0.0025, 0.0045], bell: [0.0062, 0.0025], cup: [0.0024, 0.0017], tooth: [0.0016, 0.0019],
           rose: '#cf4f6c', deep: '#a8364c', seam: '#dcd3a4', cream: '#ece7c6', green: '#a3b872', edge: '#c98a83', scale: '#5a1720', axis: '#8f6a4a' },
      R: { many: [2, 6], stalk: [0.003, 0.005], r: 0.0039, flat: 0.93, crown: [0.0014, 0.0014],
           ripe: '#3f649c', bloom: '#8fb3dd', rubbed: '#22365c', green: '#9ab35f', pink: '#b88a93', plum: '#5e5478', dish: '#1b2238', axis: '#8f7a52' },
      sit: { flower: [0.5, 640, 0.4], late: [0.5, 640, 0.4], fruit: [0.45, 560, 0.34] },
    },
    // The Low Bilberry, Vaccinium myrtillus (V5.16): one flower under a leaf, not a cluster, a rosy egg pale green at its foot
    // and round its small mouth, in a cup with hardly a tooth (475679375, 283006627); and one berry, 7 to 8 mm, blue under a
    // thin bloom, a flat ring at its end (563057987, 45113787).
    'vaccinium myrtillus': {
      len: 0.024, wid: 0.024,
      F: { many: [1, 1], stem: [0.0012, 0.002], stalk: [0.0042, 0.0065], bell: [0.0062, 0.0031], cup: [0.0013, 0.0017], tooth: [0.0005, 0.0012], mouth: 0.46, bare: true,
           rose: '#c64c66', deep: '#a5324e', seam: '#d39186', cream: '#c3c07a', green: '#a9bd6a', edge: '#b5b070', scale: '#a8885a', axis: '#8fa356' },
      R: { many: [1, 1], stalk: [0.0035, 0.005], r: 0.0039, flat: 0.92, crown: [0.0017, 0.0004],
           ripe: '#2f4568', bloom: '#6f92c2', rubbed: '#1d2844', green: '#93ad58', pink: '#a86a78', plum: '#4e3c5c', dish: '#1b2238', axis: '#8fa356' },
      sit: { flower: [0.34, 520, 0.26], late: [0.34, 520, 0.26], fruit: [0.32, 480, 0.24] },
    },
    // The Bog Blueberry, Vaccinium uliginosum (V5.18): two to five little urns at the end of last year's twig, under its new
    // leaves, white flushed with rose and most of it down the ribs, 4 to 5 mm long, out of a ring of brown bud scales (114556200,
    // 64720729, and 49527980 beside a millimetre grid); one to four berries of 9 mm, powder blue all over with a dark ring at the
    // end, on long pink-purple stalks, and a pale green one among them (56453133, 176323848).
    'vaccinium uliginosum': {
      len: 0.038, wid: 0.034,
      F: { many: [2, 5], stem: [0.0028, 0.0045], stalk: [0.0042, 0.0070], bell: [0.0050, 0.0022], cup: [0.0013, 0.0013], tooth: [0.0009, 0.0011], mouth: 0.6,
           rose: '#dd6d84', deep: '#c74c68', seam: '#f4ddd8', cream: '#f7ecdc', green: '#a9b27c', edge: '#c07f78', scale: '#a8684a', axis: '#b4645e' },
      R: { many: [1, 4], stalk: [0.0046, 0.0072], r: 0.0046, flat: 0.97, crown: [0.0018, 0.0006],
           ripe: '#4d72a0', bloom: '#93b5da', rubbed: '#2e466a', green: '#b7d088', pink: '#b08a94', plum: '#5e5478', dish: '#2b2a48', axis: '#92596c' },
      sit: { flower: [0.45, 620, 0.36], late: [0.45, 620, 0.36], fruit: [0.4, 520, 0.32] },
    },
  };

  // A bell from `at` along `ax`: its green cup and five teeth, the bell, and the
  // five points of its mouth turned out.
  function bell(B, at, ax, F, size, spin, shut) {
    const rose = rgb(F.rose), deep = rgb(F.deep), seam = rgb(F.seam), cream = rgb(F.cream), green = rgb(F.green), [cup, cr] = F.cup.map((v) => v * size), [long, rad] = F.bell.map((v) => v * size * (shut ? 0.82 : 1));
    const foot = _hdAdd(at, _hdMul(ax, cup * 0.85));
    if (!B.whole()) {
      const b = B.pig, base = b.pos.length / 3, U = _hdPerp(ax), V = _hdCross(ax, U);
      [[0, 0.0006 * size, green], [cup, cr * 1.15, green], [cup + long * 0.45, rad, rose], [cup + long * (shut ? 0.95 : 0.98), rad * (shut ? 0.3 : 0.86), shut ? deep : cream]].forEach(([y, w, c]) => {
        for (let j = 0; j < 4; j++) { const a = spin + j * 1.5708; _hdVert(b, _hdAdd(_hdAdd(at, _hdMul(ax, y)), _hdAdd(_hdMul(U, Math.cos(a) * w), _hdMul(V, Math.sin(a) * w))), handLit(c, 0.5), 9, 0); }
      });
      for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) { const a = base + 4 * i + j, d = base + 4 * i + (j + 1) % 4; b.idx.push(a, d, a + 4, d, d + 4, a + 4); }
      return;
    }
    handLathe(B.pig, at, ax, [[0, 0.0005], [cup * 0.4, cr * 0.72], [cup, cr]], 10, (k) => handLit(_hdMul(green, 0.85 + 0.2 * k), 0.4));
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + 0.6283 + k * 1.2566, 0.95);
      handSheet(B.pig, _hdAdd(at, _hdAdd(_hdMul(ax, cup * 0.9), _hdMul(f.r, cr * 0.8))), f.t, f.n, { len: F.tooth[0] * size, wid: F.tooth[1] * size, rows: 2, cols: 2, profile: handOutline(0.1, 0.95, 0.9, 1), cup: 0.4, bend: (u) => -0.5 * u,
        col: (u, v) => handLit(handMix(green, rgb(F.edge), Math.max(0, 1.4 * Math.max(u - 0.3, Math.abs(v) - 0.5))), 0.45), back: () => handLit(green, 0.4) });
    }
    // Rose down the middle of each lobe, the seams between them pale, and paler to the mouth.
    const face = (k, a) => {
      const rib = 0.5 + 0.5 * Math.cos(5 * (a - spin)), mouth = shut ? 0 : Math.max(0, (k - 0.72) / 0.28);
      return handLit(handMix(handMix(handMix(seam, rose, 0.35 + 0.65 * Math.sqrt(rib)), deep, 0.35 * rib * Math.max(0, 1 - Math.abs(k - 0.45) * 2.4)), cream, mouth * (1 - 0.72 * rib)), 0.55);
    };
    const mouth = F.mouth || 0.955, slit = F.mouth ? 1.2 * mouth : 1.16, throat = F.mouth ? 0.9 * mouth : 0.86;       // how wide it is there: a bell's, or an egg's that draws in to it
    const wall = shut ? [[0, 0.62], [0.12, 0.86], [0.35, 1], [0.6, 0.92], [0.82, 0.62], [0.96, 0.25], [1, 0]] : F.mouth ? [[0, 0.56], [0.1, 0.84], [0.28, 1], [0.5, 0.96], [0.7, 0.76], [0.86, mouth]] : [[0, 0.62], [0.1, 0.86], [0.3, 1], [0.55, 1.02], [0.78, 0.94], [0.86, 0.96]];
    handLathe(B.pig, foot, ax, wall.map(([y, w]) => [y * long, w * rad]), 15, face);
    if (shut) return;
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + k * 1.2566, 0.12);
      handSheet(B.pig, _hdAdd(foot, _hdAdd(_hdMul(ax, long * 0.84), _hdMul(f.r, rad * mouth))), f.t, _hdMul(f.n, -1), { len: long * (F.mouth ? 0.14 : 0.27), wid: rad * slit, rows: 3, cols: 2, profile: handOutline(0.05, 1, 0.75, 1), cup: -0.55, bend: (u) => -0.9 * u * u,
        col: (u, v) => handLit(handMix(handMix(rose, cream, 0.35 * u), cream, Math.max(0, 1.6 * Math.max(u - 0.45, Math.abs(v) - 0.42))), 0.55), back: () => handLit(cream, 0.5) });
    }
    // The dark of its throat.
    handLathe(B.pig, _hdAdd(foot, _hdMul(ax, long * 0.72)), ax, [[0.0002, rad * throat], [-0.0006, 0]], 5, () => handLit(handMix(deep, seam, 0.25), 0.3));
  }

  // One berry, its five-pointed crown at its far end. The bloom is thick to the
  // sky and thin where leaves have rubbed it.
  function blueberry(B, at, ax, R, rad, ripe, r) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), whole = B.whole(), sky = _hdUnit([0.3, -0.8, 0.5]), rub = r() * 6.283, long = 2 * rad * R.flat;     // (it is built hanging: up is -y)
    const own = ripe > 0.75 ? handMix(rgb(R.ripe), rgb(R.rubbed), 0.3 * r()) : ripe > 0.45 ? handMix(rgb(R.plum), rgb(R.pink), r()) : handMix(rgb(R.green), rgb(R.pink), 0.35 * r() * r());
    const skin = (k, a) => {
      const t = 2 * k - 1, s = Math.sqrt(Math.max(0, 1 - t * t)), n = _hdAdd(_hdMul(ax, t), _hdAdd(_hdMul(U, Math.cos(a) * s), _hdMul(V, Math.sin(a) * s))), d = _hdDot(n, sky), worn = Math.max(0, Math.sin(2 * a + rub) * Math.sin(5 * k + rub));
      const c = ripe > 0.75 ? handMix(own, rgb(R.bloom), Math.max(0.12, Math.min(0.85, 0.5 + 0.42 * d)) * (1 - 0.55 * worn)) : handMix(own, [0.8, 0.86, 0.7], 0.12 * Math.max(0, d));
      return handLit(_hdMul(c, 0.8 + 0.2 * Math.max(0, d)), ripe > 0.75 ? 0.12 : 0.3);
    };
    const end = _hdAdd(at, _hdMul(ax, long)), dish = rgb(R.dish), rim = R.crown[0], C = B.pig;
    if (!whole) {
      woodyBall(C, at, ax, long, rad, 5, 2, skin);
      const b = C.pos.length / 3, dark = handLit(ripe > 0.75 ? dish : handMix(own, dish, 0.5), 0.2);
      for (let k = 0; k < 3; k++) { const f = handRing(ax, rub + k * 2.0944, 1.5708); _hdVert(C, _hdAdd(end, _hdAdd(_hdMul(f.r, rim * 1.5), _hdMul(ax, 0.0004))), dark, 9, 0); }
      C.idx.push(b, b + 1, b + 2);
      return;
    }
    handLathe(C, at, ax, handEgg(long, rad, 8, 1, 0.5), 11, skin);
    handLathe(C, _hdSub(end, _hdMul(ax, 0.0002)), ax, [[0.0004, rim], [0.0001, 0]], 6, () => handLit(dish, 0.15));
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, rub + k * 1.2566, 0.55 + 0.3 * r());
      handSheet(C, _hdAdd(_hdSub(end, _hdMul(ax, 0.0004)), _hdMul(f.r, rim * 0.9)), f.t, f.n, { len: R.crown[1], wid: rim * 1.25, rows: 2, cols: 1, profile: handOutline(0.05, 1, 0.9, 1), bend: (u) => -0.4 * u,
        col: (u) => handLit(handMix(own, dish, 0.35 + 0.4 * u), 0.2), back: () => handLit(ripe > 0.75 ? handMix(own, rgb(R.bloom), 0.35) : own, 0.25) });
    }
  }

  // A cluster, hung: +y is down.
  function cluster(B, o, T) {
    const st = o.stage, own = ownOf(o), r0 = own(0), whole = B.whole(), ripe = st === 'fruit', F = T.F, R = T.R, n = Math.round(span(ripe ? R.many : F.many, r0())), spin = r0() * 6.283;
    const lean = r0() * 0.9, way = spin * 1.7, line = handPath([0, -0.001, 0], _hdUnit([Math.cos(way), 0.6, Math.sin(way)]), _hdUnit([0.4 * Math.cos(way), 1, 0.4 * Math.sin(way)]), span(F.stem, r0()), B.n(3, 1), 0.7);
    handTube(B.pig, line, (k) => 0.00055 * (1 - 0.3 * k), B.n(5, 3), handLit(rgb(ripe ? R.axis : F.axis), 0.3), 1);
    if (whole && !ripe && !F.bare) for (let k = 0; k < 5; k++) {                 // the scales it broke from
      const f = handRing(UP, k * 1.2566 + spin, 0.7 + 0.5 * r0());
      handSheet(B.pig, handAlong(line, 0.12 * k).at, f.t, f.n, { len: 0.0042, wid: 0.0026, rows: 2, cols: 2, profile: handOutline(0.45, 0.6, 0.7, 0.9), cup: 0.7, bend: (u) => 0.6 * u, col: (u) => handLit(handMix(rgb(F.scale), rgb(F.rose), 0.5 * u * u), 0.35), back: () => handLit(rgb(F.scale), 0.3) });
    }
    for (let j = 0; j < n; j++) {
      const q = own(j + 1), on = handAlong(line, n < 2 ? 1 : 0.2 + 0.8 * j / (n - 1)), out = handRing(UP, spin + j * 2.39996 + 0.5 * (q() - 0.5), ripe ? 1.15 + 0.5 * (q() - 0.5) : 0.75 + 0.45 * (q() - 0.5)), long = span(ripe ? R.stalk : F.stalk, q());
      const end = _hdAdd(on.at, _hdMul(out.t, long)), c = handLit(rgb(ripe ? R.axis : F.green), 0.35);
      if (whole) handTube(B.pig, [on.at, _hdAdd(on.at, _hdAdd(_hdMul(out.t, long * 0.55), [0, -long * 0.08, 0])), end], 0.00036, 3, c); else handSliver(B.pig, on.at, out.t, _hdCross(UP, out.r), long, 0.0009, 1, c, c);
      if (!ripe) {
        const ax = _hdUnit(_hdAdd(_hdMul(out.t, 0.4 + lean * 0.4), [0, 0.8, 0])), age = q();
        // Its last month near half have dropped their bells, and the green berry is left.
        if (st === 'late' && age < 0.45) blueberry(B, end, ax, R, R.r * (0.5 + 0.15 * q()), 0, q);
        else bell(B, end, ax, F, 0.88 + 0.22 * q(), q() * 6.283, st !== 'late' && age > 0.8);
        continue;
      }
      const x = q(), ready = x < 0.8 ? 1 : x < 0.92 ? 0.6 : 0.2;
      blueberry(B, end, _hdUnit(_hdAdd(_hdMul(out.t, 0.85), [0, 0.3 - 0.6 * q(), 0])), R, R.r * (0.84 + 0.26 * q()) * (ready < 0.5 ? 0.82 : 1), ready, q);
    }
  }

  function berryYear(p, month) {
    if (!grown(p)) return '';
    const y = woodyYear(p, month), b = y.bloom, f = y.fruit;
    if (b !== null && b >= 0 && b <= 1) return b < 1 ? 'flower' : 'late';
    return f !== null && f >= 0 && f <= 1 ? 'fruit' : '';
  }

  for (const key in KINDS) {
    const T = KINDS[key];
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: 1,
      parts: [{
        name: 'cluster', len: T.len, wid: T.wid, variants: 5, tile: 128, stage: berryYear,
        sit: { share: (s) => T.sit[s][0], most: (s) => T.sit[s][1], ends: (s) => T.sit[s][2], how: 'hang', back: 0.1 },
        build: (B, o) => cluster(B, o, T),
      }],
    };
  }
})();
