// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The peas, made by hand (V4.78, F369) ────────────────────────────────────
//
// The pea family's herbs, one model: a row each (KINDS), built on
// 15j-byhand.js's pen from photographs (iNaturalist photo ids; the Golden
// Bean's are the owner's own picks). What they share: a flower of one
// **banner** (the broad upper petal, notched, its halves folded back), two
// **wings** reaching forward either side of the **keel** (a boat), out of a
// cup of five teeth; leaves of several leaflets with a pair of ears at the
// stalk's foot; and a pod, which is each one's own.
//
// **Golden Bean**, *Thermopsis rhombifolia*. The owner, on the reference page:
// *"Leaves and structure need improvement Flowers too"*.
//
//   * **the flower** (78053609 from the side and from the front, 390142235,
//     397459704): 24 mm from the foot of its cup to the tips of its wings. The
//     cup is a third of that, silky grey-green. The banner stands straight up
//     out of it, as wide as the wings are long, two broad ovals either side of
//     a groove, split a quarter of the way down, a few brown dashes at its
//     foot; the wings are pillows, blunt at the end and 11 mm deep, their tips
//     together over the keel. Over, it crumples and goes orange (397459704);
//   * **the head** (390142235, 703114): 17 or so open flowers in 7 cm, tier over
//     tier, each on a short stalk with a small oval bract; the topmost still
//     grey-green buds (381572822 from above);
//   * **the leaf** (25665964, 439255897, 533121131): three leaflets of 34 to 42
//     mm, half as wide as long, blunt, folded along the middle and held up like
//     a cupped hand, on a stalk half as long; and at its foot two ears nearly
//     as large and broader. Grey-green, a pale silky edge, a pale net of veins;
//   * **the plant** (439255897, 703114): zig-zag yellow-green stems, six or
//     seven leaves to one and a short leafy side shoot from the lower turns;
//     some ten heads in 45 cm of a hillside;
//   * **the pod** (25665965 young, 310399840, 510816924, 90718723): flat, 5 to 7
//     cm along the curve, bent into a half or a whole ring; a dozen to a head
//     with dead petals among them. Pale grey-green on one plant (310399840, the
//     owner's #b6b689), green-black and shining on another (510816924): here a
//     head is one or the other. Then brown-black and twisted (90718723).
//
//     How many stems have no flower, and how many side shoots: estimates.
//
// **Canada Milk Vetch**, *Astragalus canadensis*.
//
//   * **the head** (14189968, four of them): 3.5 to 4 cm across, five or six
//     tiers of six flowers, on a bare pale stalk of 10 to 14 cm from an upper
//     leaf's foot. The first to open is the lowest, the lowest are tan while
//     the top still opens, and a brown tuft of bracts ends it. Greener when
//     they first open (138912015);
//   * **the flower** (14189968): a slim horn 15 mm long standing out level, two
//     fifths of it a pale greenish cup with small teeth; the banner turns up
//     from its middle, the wings are two thin tongues past it. A bud curves up;
//   * **the leaf**: 10 to 15 cm, eight to twelve pairs of round-ended leaflets,
//     2.4 cm by 1.1 (14189968) or narrower (138912015), dark above and grey
//     beneath, standing up off the rib;
//   * **the plant** (14186277, 427010539): stout stems, red at the foot;
//   * **the pod** (418365696, 317353733): plump, 12 mm, drawn to a point,
//     upright; green-gold, then a dark brown spike of some forty that stands
//     all winter, brown and cream ones on one plant (14186277).
//
//     How many stems to a clump, and two heads to a stem: estimates.
//
// **Wild Vetch**, *Vicia americana*.
//
//   * **the flower** (71578389, 398511194): 19 mm; a third is a dull red-brown
//     cup, toothed; the banner is a long tube whose end lifts half way, magenta
//     going to violet, the wings broad and paler, lilac; the youngest, at the
//     top, the darkest. Five to eight to a stalk (71578389 has seven), all to
//     one side;
//   * **the leaf** (398511194, 399961358): ten to twelve oval leaflets of 2 to
//     3.5 cm, a third as wide, not quite in pairs, then a thread that forks in
//     three and coils; two small toothed ears at its foot (183452506);
//   * **the pod** (8834023): flat, 3 to 3.5 cm by 9 mm, bright green, hanging by
//     the dried neck of its flower; straw-coloured and still there in snow
//     (345426569);
//   * **the plant**: a tangle. 398511194 shows leaf over leaf and few stems. How
//     many stems, and how it stands with nothing by it: estimates.
//
(function () {
  const KINDS = {
    'thermopsis rhombifolia': {
      green: '#66805a', under: ['#b4c2a4', 0.45], dry: '#5c5044', stem: ['#8c9f5c', '#a6ba7c'], dead: '#77654f', thick: [0.0023, 0.0015],
      // The flower, all of it in shares of `F`, from the foot of its cup to the tips of its wings.
      flower: {
        F: 0.0235,
        cup: { len: 0.27, rad: [0.05, 0.12, 0.135], tooth: 0.12, slant: 0.03, bow: 0.03, col: ['#8d9c62', '#a8b680', '#8b9a64'], through: 0.25 },
        banner: { from: 0.1, len: 0.92, wid: 0.95, at: 0.28, up: 1.5, back: 0.25, notch: 0.22, shoulder: 0.36, claw: 0.26, peak: 0.62, crease: 0.42, roll: -1.35,
                  col: ['#d0a41a', '#e4c022', '#efe041'], mark: '#7d4a12' },
        wings: { from: 0.12, len: 0.9, wid: 0.56, down: 0.06, out: 0.34, close: -0.76, roll: -1.7, foot: 0.34, peak: 0.62, blunt: 0.17, tip: 0.9, sag: 0.05, col: ['#d6ae1c', '#e8c823', '#efde3c'] },
        keel: { from: 0.14, len: 0.72, wid: 0.4, low: 0.15, down: 0.14, rise: 0.6, foot: 0.35, peak: 0.6, blunt: 0.2, col: ['#c4a518', '#d6b422', '#e0c434'] },
        old: ['#b5771f', '#c98d3a'],
      },
      // A head: how many flowers, how long it is, a tier's own, the stalk of each; how they are held at its foot and at its top.
      head: { n: [19, 17], len: 0.06, tier: 4, stalk: [0.0075, 0.004], hold: [-0.12, 0.75], bract: [0.009, 0.0045] },
      leaflet: { wide: 0.52, rows: [[0.13, 0.3], [0.33, 0.74], [0.56, 1], [0.78, 0.88], [0.94, 0.48]], fold: [0.16, 0.5], hang: [0.06, 0.3], edge: [1.35, 1.28, 1.75] },
      ear: { wide: 0.76, rows: [[0.08, 0.5], [0.3, 0.98], [0.58, 0.94], [0.85, 0.55]], fold: [0.1, 0.4], hang: [0.05, 0.35], edge: [1.35, 1.28, 1.75] },
      pod: { kind: 'ring', len: [0.052, 0.07], wid: 0.0068, thick: 0.0026, turn: [3.6, 6.0], seeds: 8 },
    },
    'astragalus canadensis': {
      green: '#526f42', under: ['#b9c6a6', 0.5], dry: '#7a6650', stem: ['#96664c', '#a3b56e'], dead: '#6a5646', thick: [0.0036, 0.0019],
      flower: {
        F: 0.0155, cut: 'small',
        cup: { len: 0.41, at: [0, 0.14, 1], rad: [0.05, 0.108, 0.104], tooth: 0.05, slant: 0.02, bow: -0.02, col: ['#b9c582', '#d9ddac', '#8d9c58'], through: 0.35 },
        banner: { from: 0.22, len: 0.84, wid: 0.62, at: 0.36, up: 0.8, back: 0.7, notch: 0.05, shoulder: 0.24, close: 0.34, claw: 0.42, peak: 0.6, crease: 0.3, roll: -1.7, col: ['#d6d592', '#ebe4b6', '#f2eac6'] },
        wings: { from: 0.34, len: 0.66, wid: 0.2, down: 0.08, out: 0.12, close: -0.06, roll: -1.2, foot: 0.5, peak: 0.7, blunt: 0.05, tip: 0.86, sag: 0, col: ['#dcdba0', '#e9e4b4', '#f1ebc8'] },
        keel: { from: 0.34, len: 0.48, wid: 0.22, low: 0.35, down: 0.06, rise: 0.4, foot: 0.6, peak: 0.6, blunt: 0.2, col: ['#d6d592', '#e2dcae', '#d3c2a4'] },
        old: ['#c0a068', '#d6be88'], hook: 1.1, shut: '#ced48e', tinge: '#a4826c',
      },
      head: { n: [31, 28], len: 0.05, tier: 6, stalk: [0.0022, 0.0014], hold: [-0.3, 0.3], top: ['#a8b070', '#9a7f52'] },
      leaflet: { flat: 1, wide: 0.43, rows: [[0.12, 0.58], [0.36, 0.98], [0.7, 0.98], [0.92, 0.6]], hang: [0.0, 0.2] },
      leaf: { pairs: [10, 9], len: 0.15, bare: 0.12, each: 0.0245, taper: [0.82, 0.6], fan: [1.35, 1.0], lift: [0.1, 0.75], arch: 0.6, ear: 0.007 },
      grow: { stems: [8, 7, 7], foot: 0.09, reach: 0.22, short: 0.4, set: 0.95, over: 0.1, nodes: [9, 8, 5], from: 0.08, lean: 0.9, size: [0.85, 1.12, 0.7], heads: [2, 2, 1], stalk: [0.085, 0.06], shoots: 3 },
      pod: { kind: 'plump', len: 0.0135, rad: 0.0031, beak: 0.28, stand: [0.45, 0.72], more: 1.35, col: { pod: ['#a3a84c', '#b8b25c', '#8f7a3a'], dead: ['#4f3d33', '#64513f', '#3b2e26'] } },
      what: {
        bud: (k) => (k < 0.55 ? 'open' : 'bud'),
        flower: (k, i, s) => (s % 4 === 3 ? (k < 0.4 ? 'old' : 'open') : k > 0.9 ? 'bud' : 'open'),
        late: (k, i, s) => (s % 3 === 1 ? 'pod' : s % 3 === 2 ? (k < 0.85 ? 'old' : 'open') : k < 0.45 ? 'old' : 'open'),
        seed: (k, i, s) => (s % 3 === 1 ? 'dead' : 'pod'), dry: () => 'dead',
      },
    },
    'vicia americana': {
      green: '#557a4c', under: ['#93ab86', 0.4], dry: '#9c8462', stem: ['#6f8a48', '#7d9c50'], dead: '#a58a62', thick: [0.0018, 0.0011],
      flower: {
        F: 0.0195, cut: 'mid',
        cup: { len: 0.3, at: [0, 0.25, 1], rad: [0.055, 0.105, 0.1], tooth: 0.13, slant: -0.05, bow: -0.02, flare: 0.94, col: ['#7a4a50', '#955f66', '#6b3c44'], through: 0.25 },
        banner: { from: 0.16, len: 0.92, wid: 0.72, at: 0.5, up: 0.85, back: 0.5, notch: 0.07, shoulder: 0.26, close: 0.24, claw: 0.36, peak: 0.66, crease: 0.35, roll: -1.35, col: ['#c65cc0', '#b768cc', '#a889de'] },
        wings: { from: 0.2, len: 0.84, wid: 0.42, down: 0.1, out: 0.3, close: -0.3, roll: -1.3, foot: 0.36, peak: 0.7, blunt: 0.12, tip: 0.84, sag: 0.05, col: ['#b45fc2', '#b48fe0', '#c4b2ee'] },
        keel: { from: 0.24, len: 0.6, wid: 0.24, low: 0.3, down: 0.12, rise: 0.6, foot: 0.5, peak: 0.6, blunt: 0.2, col: ['#b87cc4', '#c8a8dc', '#cdbce8'] },
        old: ['#7a5a96', '#8f86b8'], young: '#a03c98', hook: 0.5, shut: '#a8788c', tinge: '#96478a',
      },
      head: { n: [6, 5], len: 0.042, spiral: 1, side: 0.5, stalk: [0.0036, 0.002], hold: [-0.3, 0.35], bare: ['#6d5444', '#6e7a48'] },
      leaflet: { flat: 1, wide: 0.37, rows: [[0.14, 0.62], [0.4, 1], [0.7, 0.9], [0.92, 0.5]], hang: [0.0, 0.25] },
      leaf: { pairs: [6, 5], len: 0.085, bare: 0.1, each: 0.027, taper: [1.0, 0.62], fan: [1.25, 0.8], lift: [-0.15, 0.8], arch: 0.55, ear: 0.0085, odd: 0.28, tendril: 0.045, rib: 0.0007, bends: 3 },
      ear: { flat: 1, wide: 0.5, rows: [[0.2, 1], [0.4, 0.4]], hang: [0, 0.2] },
      grow: { how: 'tangle', stems: [15, 14, 7], shoots: [6, 6, 2], nodes: [11, 11, 4], foot: 0.16, reach: 0.45, short: 0.7, low: 0.3, wind: 1.6, wave: 0.028, size: [1.0, 1.1, 0.62], heads: [3, 3, 2], stalk: 0.05, over: 0.01 },
      pod: { kind: 'blade', len: 0.034, wid: 0.0088, thick: 0.0028, neck: 0.005, hang: 1.5, col: { pod: ['#7f8448', '#72a03c', '#93bd58'], dead: ['#8f7048', '#a88657', '#bd9e6e'] } },
      what: {
        flower: (k, i, s) => (s % 5 === 4 ? 'bud' : k > 0.92 ? 'bud' : 'open'),
        late: (k, i, s) => (s % 3 === 1 ? (i % 3 === 2 ? '' : 'pod') : s % 3 === 2 && k < 0.5 ? 'old' : 'open'),
        seed: (k, i, s) => (i % 3 === 2 ? '' : s % 4 === 3 ? 'dead' : 'pod'), dry: (k, i) => (i % 3 === 2 ? '' : 'dead'),
      },
    },
  };
  let T = KINDS['thermopsis rhombifolia'];      // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const three = (cols, x) => (x < 0.5 ? handMix(C(cols[0]), C(cols[1]), x * 2) : handMix(C(cols[1]), C(cols[2]), x * 2 - 1));
  const square = (up, d) => _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d))));
  const step = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's

  // A leaf's own green, `k` of the way up its stem: deeper and bluer low down,
  // fresher and yellower at the top, and no two alike.
  function green(k, q) {
    const s = 0.8 + 0.12 * k + 0.2 * q(), y = 0.1 * (k - 0.5) + 0.14 * (q() - 0.5);
    return [s * (1 + 1.2 * y), s * (1 + 0.2 * y), s * (1 - y)];
  }

  // ── the pea flower ──────────────────────────────────────────────────────────
  // A petal: a sheet cut to an outline of its own. From `o` along `t`, its face
  // to `n`. q: {len, wid (its widest), xs and us (where its rows and columns
  // stand, 0 to 1 and -1 to 1), half(x) (how wide it is there, of that), end(a)
  // (how far it reaches at |u| = a, of its length: a notch, a round end),
  // turn(x) (radians it has turned toward its face), crease(x) and roll(x)
  // (how steeply each half stands beside its middle, and how much more by its
  // edge: radians, toward its face), sag(x) (how far its middle is moved across,
  // of half its width), col(x, u), back(x, u)}.
  function petal(part, o, t, n, q) {
    const s = _hdUnit(_hdCross(n, t)), m = _hdCross(t, s), base = part.pos.length / 3, N = 14, line = [[0, 0]], cols = q.us.length;
    for (let i = 0; i < N; i++) { const a = q.turn((i + 0.5) / N), l = line[i]; line.push([l[0] + Math.cos(a) / N, l[1] + Math.sin(a) / N]); }
    for (const x of q.xs) for (const u of q.us) {
      const a = Math.abs(u), y = x * q.end(a), f = y * N, i = Math.min(N - 1, Math.floor(f)), g = f - i, w = q.wid * 0.5 * q.half(x), c = q.crease(x), r = q.roll(x) || 1e-4, an = q.turn(y);
      const across = w * ((Math.sin(c + r * a) - Math.sin(c)) / r * (u < 0 ? -1 : 1) + (q.sag ? q.sag(x) : 0)), lift = w * (Math.cos(c) - Math.cos(c + r * a)) / r;
      const X = (line[i][0] + (line[i + 1][0] - line[i][0]) * g) * q.len - lift * Math.sin(an), Y = (line[i][1] + (line[i + 1][1] - line[i][1]) * g) * q.len + lift * Math.cos(an);
      _hdVert(part, _hdAdd(o, _hdAdd(_hdMul(t, X), _hdAdd(_hdMul(m, Y), _hdMul(s, across)))), q.col(x, u), 9, 0, q.back ? q.back(x, u) : null);
    }
    for (let i = 0; i < q.xs.length - 1; i++) for (let j = 0; j < cols - 1; j++) {
      const a = base + i * cols + j, e = a + cols;
      part.idx.push(a, e, a + 1, a + 1, e, e + 1);
    }
  }
  // How finely each is cut: [rows, columns] of a petal, and the cup's sides.
  const CUTS = {
    big: { cup: 10, banner: [[0, 0.24, 0.38, 0.66, 1], [-1, -0.82, -0.52, -0.2, 0, 0.2, 0.52, 0.82, 1]], wing: [[0, 0.22, 0.5, 0.8, 1], [-1, -0.55, 0, 0.55, 1]], keel: [[0, 0.6, 1], [-1, -0.45, 0, 0.45, 1]] },
    mid: { cup: 8, banner: [[0, 0.35, 0.55, 0.78, 1], [-1, -0.5, 0, 0.5, 1]], wing: [[0, 0.35, 0.72, 1], [-1, 0, 1]], keel: [[0, 0.6, 1], [-1, 0, 1]] },
    small: { cup: 6, banner: [[0, 0.42, 0.7, 1], [-1, -0.5, 0, 0.5, 1]], wing: [[0, 0.6, 1], [-1, 0, 1]], keel: [[0, 1], [-1, 0, 1]] },
  };

  // The cup, from `o` along `ax`: rings, the last of them going in and out by
  // turns, which is its teeth: with ten sides five, two on the banner's side
  // and three below.
  function cup(P, o, ax, up, F, K, n, cols) {
    const side = _hdCross(ax, up), base = P.pos.length / 3, m = K.rad.length, on = K.at || [0, 0.5, 1];
    for (let i = 0; i < m; i++) for (let j = 0; j < n; j++) {
      const an = j * 6.2832 / n, c = Math.cos(an), s = Math.sin(an), k = on[i], rim = i === m - 1, tooth = rim && j % 2;
      const along = F * (K.len * k - (rim ? K.slant * c : 0) + (tooth ? K.tooth : 0)), r = F * K.rad[i] * (tooth ? K.flare || 1.08 : 1);
      const p = _hdAdd(o, _hdAdd(_hdMul(ax, along), _hdAdd(_hdMul(up, r * c + F * K.bow * k * k), _hdMul(side, r * s))));
      _hdVert(P, p, handLit(three(cols || K.col, tooth ? 1 : k * 0.62), K.through || 0.2), 9, 0);
    }
    for (let i = 0; i < m - 1; i++) for (let j = 0; j < n; j++) {
      const a = base + i * n + j, b = base + i * n + (j + 1) % n;
      P.idx.push(a, b, a + n, b, b + n, a + n);
    }
  }

  // A flower: the foot of its cup at `o`, its mouth toward `ax`, its banner on
  // the side of `up`. `age`: under 1 still opening, 1 open, 2 over.
  function flower(B, o, ax, up, age, rnd, size) {
    const P = B.pig, E = T.flower, F = E.F * (size || 1), G = E.banner, W = E.wings, K = E.keel, X = CUTS[E.cut || 'big'], over = Math.max(0, age - 1), open = Math.min(1, age);
    up = square(up, ax);
    const side = _hdCross(ax, up), v = 0.92 + 0.16 * rnd(), rust = 0.85 * over, old = (c, k) => (over ? handMix(c, C(E.old[k > 0.5 ? 1 : 0]), Math.min(1, rust * (0.7 + 0.6 * k))) : E.young && open < 1 ? handMix(c, C(E.young), 1.6 * (1 - open)) : c);
    const paint = (cols, x, through, m) => handLit(_hdMul(old(three(cols, x), x), v * (m || 1)), through);
    cup(P, o, ax, up, F, E.cup, X.cup);
    // The banner: up out of the cup, then back, its two halves arched and folded away from each other.
    const at = G.at / G.len, stand = G.up * (0.35 + 0.65 * open) * (1 - 0.35 * over) * (0.94 + 0.12 * rnd()), lean = 0.16 * (rnd() - 0.5), curl = G.back * (1 + 3 * over);
    petal(P, _hdAdd(o, _hdAdd(_hdMul(ax, F * G.from), _hdMul(up, F * E.cup.rad[1] * 0.75))), ax, _hdTurn(_hdMul(up, -1), ax, lean), {
      len: F * G.len * (1 - 0.2 * over), wid: F * G.wid * (0.5 + 0.5 * open) * (1 - 0.35 * over), xs: X.banner[0], us: X.banner[1],
      half: (x) => (x < G.peak ? G.claw + (1 - G.claw) * step(0.1, 1, x / G.peak) : 1 - (G.close || 0.16) * Math.pow((x - G.peak) / (1 - G.peak), 2)),
      end: (a) => (a < 0.5 ? 1 - G.notch * Math.pow(1 - a / 0.5, 1.8) : 1 - G.shoulder * Math.pow((a - 0.5) / 0.5, 2)),
      turn: (x) => -stand * step(at - 0.14, at + 0.16, x) - curl * Math.max(0, x - at),
      crease: (x) => { const k = step(at - 0.05, at + 0.25, x); return (0.15 * (1 - k) + G.crease * k) * (1 - over); },
      roll: (x) => { const k = step(at - 0.05, at + 0.25, x); return 1.1 * (1 - k) + (G.roll - 1.2 * (1 - open) - 1.0 * over) * k; },
      col: (x, u) => { const a = Math.abs(u), dash = G.mark && x > at + 0.05 && x < at + 0.2 && a < 0.3 && a > 0.1; return dash ? handLit(handMix(C(G.col[0]), C(G.mark), 0.5), 0.4) : paint(G.col, step(at - 0.1, 0.95, x), 0.55, 0.95 + 0.1 * a); },
      back: (x, u) => _hdMul(old(three(G.col, 0.3 + 0.6 * x), x), v * 0.94) });
    // The wings, either side of the keel: pillows, convex outward, their tips together.
    for (const s of [-1, 1]) {
      const w = 0.9 + 0.2 * rnd(), n = _hdMul(side, s), t = _hdTurn(ax, side, -W.down - 0.12 * over + 0.08 * (rnd() - 0.5));
      petal(P, _hdAdd(o, _hdAdd(_hdMul(ax, F * W.from), _hdMul(n, F * 0.05))), t, _hdTurn(n, t, s * 0.12), {
        len: F * W.len * (0.8 + 0.2 * open) * (1 - 0.15 * over), wid: F * W.wid * (0.75 + 0.25 * open) * (1 - 0.3 * over), xs: X.wing[0], us: X.wing[1],
        half: (x) => (x < W.peak ? W.foot + (1 - W.foot) * Math.sin(1.5708 * step(0, 1, x / W.peak)) : 1 - (1 - W.tip) * Math.pow((x - W.peak) / (1 - W.peak), 2.2)),
        end: (a) => 1 - W.blunt * a * a, turn: (x) => W.out * w * (0.5 + 0.5 * open) + W.close * 1.5 * x * x, sag: (x) => -s * W.sag * 2 * step(0.2, 0.7, x),
        crease: () => 0.25, roll: (x) => W.roll * (0.6 + 0.4 * x) - 0.8 * over, col: (x, u) => paint(W.col, x, 0.55, 1.02 - 0.1 * Math.abs(u)) });
    }
    // The keel between them, a boat turned up at its end.
    petal(P, _hdAdd(o, _hdAdd(_hdMul(ax, F * K.from), _hdMul(up, -F * E.cup.rad[1] * K.low))), _hdTurn(ax, side, -K.down), up, {
      len: F * K.len, wid: F * K.wid, xs: X.keel[0], us: X.keel[1], half: (x) => (x < K.peak ? K.foot + (1 - K.foot) * Math.sin(1.5708 * x / K.peak) : 1 - 0.5 * Math.pow((x - K.peak) / (1 - K.peak), 2)),
      end: (a) => 1 - K.blunt * (1 - a), turn: (x) => K.rise * x * x, crease: () => 0.5, roll: () => 0.95, col: (x) => paint(K.col, x, 0.5) });
  }
  // One still shut: its cup, and out of it the folded banner, `k` of the way to
  // opening, bent toward its upper side by `hook` radians in the vetches.
  function bud(B, o, ax, up, k, rnd, size) {
    const P = B.pig, E = T.flower, F = E.F * (size || 1) * (0.5 + 0.45 * k), K = E.cup, G = E.banner, X = CUTS[E.cut || 'big'], v = 0.92 + 0.16 * rnd(), small = X.cup < 10;
    up = square(up, ax);
    cup(P, o, ax, up, F, Object.assign({}, K, { rad: [K.rad[0], K.rad[1] * 1.12, K.rad[2] * 0.95], len: K.len * 1.3, tooth: K.tooth * 1.5, flare: 0.75 }), X.cup);
    const at = _hdAdd(o, _hdMul(ax, F * K.len * 0.9)), len = F * ((E.hook ? 0.35 : 0.28) + 0.5 * k), c = three(G.col, 0.75), shut = E.shut ? C(E.shut) : c, hook = (E.hook || 0.15) * (0.4 + 0.6 * k), n = small ? 3 : 4;
    const line = handPath(at, ax, _hdUnit(_hdAdd(_hdMul(ax, Math.cos(hook)), _hdMul(up, Math.sin(hook)))), len, n, 0.9), fat = F * K.rad[2];
    handTube(P, line, (x) => fat * (0.8 + 1.1 * x * (1 - x)) * (x > 0.99 ? 0.45 : 1), small ? 4 : 6, (x) => handLit(_hdMul(handMix(handMix(shut, c, 0.25 + 0.75 * k), C(E.tinge || E.shut || G.col[1]), E.tinge ? 0.6 * step(0.35, 0.8, x) : 0), v * (0.86 + 0.18 * x)), 0.45), 0.9);
  }

  // ── the leaves ──────────────────────────────────────────────────────────────
  // A leaflet from `at` along `dir`, its face to `up`: a point at its foot, a
  // row at each place L names (how far along, how wide of its widest) and a
  // point at its end, folded along its middle. o: {shade (a tint), dead (its
  // colour, withered), slim, rnd}.
  function leaflet(B, at, dir, up, len, L, o) {
    const dead = o.dead && C(o.dead), part = dead ? B.pig : B.leaf, side = _hdUnit(_hdCross(up, dir)), rnd = o.rnd, base = part.pos.length / 3, rows = B.whole() ? L.rows : L.far || [[0.55, 1]], n = rows.length;
    const hw = len * L.wide * 0.5 * (dead ? 0.45 : o.slim || 1), fold = L.flat ? 0 : dead ? 0.9 : L.fold[0] + (L.fold[1] - L.fold[0]) * rnd(), hang = (L.hang[0] + (L.hang[1] - L.hang[0]) * rnd()) * (dead ? 3 : 1), rise = 0.1, h = o.shade, e = L.edge || [1, 1, 1];
    const put = (x, w, u) => {
      const a = Math.abs(u), p = _hdAdd(at, _hdAdd(_hdMul(dir, len * x), _hdAdd(_hdMul(side, u * w), _hdMul(up, fold * a * w + len * (rise * x - hang * x * x))))), k = 0.88 + 0.14 * x;
      p[1] = Math.max(0.003, p[1]);
      if (dead) _hdVert(part, p, handLit(_hdMul(dead, k * h[1] * (a ? 0.85 : 1.1)), 0.25), 9, 0);
      else _hdVert(part, p, a ? [h[0] * k * 0.97 * e[0], h[1] * k * e[1], h[2] * k * 0.9 * e[2]] : [h[0] * k * 0.97, h[1] * k, h[2] * k * 0.9], u, x * 0.94 + 0.25 * a * x);
    };
    put(0, 0, 0);
    if (L.flat) {                                      // a small one: a flat strip, which 01c-leaves.js's light folds along its middle
      for (const [x, w] of rows) for (const u of [-1, 1]) put(x, w * hw, u);
      put(1, 0, 0);
      part.idx.push(base, base + 1, base + 2);
      for (let i = 0; i < n - 1; i++) { const a = base + 1 + i * 2; part.idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
      part.idx.push(base + 2 * n - 1, base + 2 * n + 1, base + 2 * n);
      return;
    }
    for (const [x, w] of rows) for (let u = -1; u <= 1; u++) put(x, w * hw, u);
    put(1, 0, 0);
    const tip = base + 1 + 3 * n;
    for (const j of [0, 1]) {
      part.idx.push(base, base + 1 + j, base + 2 + j);
      for (let i = 0; i < n - 1; i++) { const a = base + 1 + i * 3 + j, b = a + 3; part.idx.push(a, b, a + 1, a + 1, b, b + 1); }
      part.idx.push(tip - 3 + j, tip, tip - 2 + j);
    }
  }

  // Three broad leaflets on one stalk, from `at` on a stem heading `up`, out at
  // `az`: and, at the stalk's foot, its two ears. o: {len, stalk, el (how high
  // the blade is held), ears (their length, of a leaflet's), shade, dead, rnd}.
  function threes(B, at, stem, az, o) {
    const rnd = o.rnd, d = handDir(az, o.el), side = [-Math.sin(az), 0, Math.cos(az)], pts = handPath(at, _hdUnit(_hdAdd(handDir(az, 0.2), stem)), d, o.stalk, B.n(3, 1), 1), e = pts[pts.length - 1];
    handTube(B.pig, pts, 0.0007, B.n(4, 3), handLit(o.dead ? C(o.dead) : C(T.stem[1]), 0.15));
    const up = _hdTurn(square([0, 1, 0], d), d, 0.5 * (rnd() - 0.5)), say = (k) => ({ shade: _hdMul(o.shade, 0.93 + 0.14 * rnd()), dead: o.dead, rnd: rnd, k: k });
    leaflet(B, e, d, up, o.len, T.leaflet, say(0));
    for (const s of [-1, 1]) {
      const t = _hdUnit(_hdAdd(_hdTurn(d, up, s * (0.68 + 0.3 * rnd())), _hdMul(up, 0.1 + 0.22 * rnd())));
      leaflet(B, e, t, square(_hdAdd(up, _hdMul(_hdTurn(d, up, s * 1.571), -0.25)), t), o.len * (0.86 + 0.14 * rnd()), T.leaflet, say(1));
      if (!o.ears || !B.whole()) continue;
      const g = _hdUnit(_hdAdd(_hdMul(side, -s), _hdAdd(_hdMul(stem, 0.5 + 0.7 * rnd()), _hdMul(handDir(az, 0), 0.35))));
      leaflet(B, at, g, square(_hdAdd(stem, _hdMul(side, s * 0.6)), g), o.len * o.ears * (0.85 + 0.3 * rnd()), T.ear, say(2));
    }
  }

  // A feather leaf from `at` on a stem heading `stem`, out at `az`: its rib
  // `len` long, arching, bare for its first part, then its leaflets in pairs
  // and one (or a tendril) at the end. No two leaflets lie in one plane: they
  // stand up off the rib by as much as `lift` says. o: {len, el (how it sets
  // off, radians above level), sag (how much lower it is heading by its end),
  // pairs, shade, dead, rnd}.
  function feather(B, at, stem, az, o) {
    const E = T.leaf, rnd = o.rnd, d0 = handDir(az, o.el), d1 = handDir(az + 0.5 * (rnd() - 0.5), o.el - o.sag), whole = B.whole(), pts = handPath(at, d0, d1, o.len, B.n(E.bends || 5, 2), 1);
    for (const p of pts) p[1] = Math.max(0.004, p[1]);
    const roll = 0.6 * (rnd() - 0.5), dead = o.dead && C(o.dead);
    handTube(B.pig, pts, (k) => (E.rib || 0.0009) * (1 - 0.55 * k), B.n(3, 3), handLit(dead || handMix(C(T.stem[1]), C(T.green), E.greener || 0.3), 0.15));
    if (!whole) {                                      // the light plant's: one blade as broad as they reach
      const f = _hdUnit(_hdSub(pts[pts.length - 1], pts[0]));
      handSheet(dead ? B.pig : B.leaf, pts[0], f, square([0, 1, 0], f), { len: _hdLen(_hdSub(pts[pts.length - 1], pts[0])), wid: E.each * o.size * (dead ? 0.7 : 1.5), rows: 2, cols: 2, profile: (x) => (x < 0.4 ? 0.3 + 1.7 * x : 1 - 0.4 * x), cup: 0.4, uv: 'par', col: () => (dead ? handLit(dead, 0.2) : _hdMul(o.shade, 0.9)) });
      return;
    }
    const n = o.pairs, say = () => ({ shade: _hdMul(o.shade, 0.9 + 0.2 * rnd()), dead: o.dead, rnd: rnd });
    for (let i = 0; i < n; i++) {
      const x = (i + 0.3) / n, q = handAlong(pts, E.bare + (1 - E.bare) * x), up = _hdTurn(square([0, 1, 0], q.dir), q.dir, roll), side = _hdCross(q.dir, up);
      const L = E.each * o.size * (x < 0.4 ? E.taper[0] + (1 - E.taper[0]) * x / 0.4 : 1 - (1 - E.taper[1]) * (x - 0.4) / 0.6), fan = E.fan[0] + (E.fan[1] - E.fan[0]) * x;
      for (const s of [-1, 1]) {
        const a = fan * (0.9 + 0.2 * rnd()), high = dead ? -0.8 + 0.5 * rnd() : E.lift[0] + (E.lift[1] - E.lift[0]) * rnd();
        const out = _hdAdd(_hdMul(side, s * Math.cos(high)), _hdMul(up, Math.sin(high))), t = _hdUnit(_hdAdd(_hdMul(q.dir, Math.cos(a)), _hdMul(out, Math.sin(a))));
        const where = E.odd ? handAlong(pts, E.bare + (1 - E.bare) * Math.min(1, x + s * E.odd / n)).at : q.at;
        leaflet(B, where, t, square(_hdAdd(up, _hdMul(side, -s * Math.tan(Math.min(1.2, Math.max(-1.2, high))) * 1)), t), L * (0.9 + 0.2 * rnd()), T.leaflet, say());
      }
    }
    const e = handAlong(pts, 1), up = _hdTurn(square([0, 1, 0], e.dir), e.dir, roll);
    if (E.tendril && !dead) tendril(B, e.at, e.dir, up, E.tendril * o.size * (0.7 + 0.6 * rnd()), rnd);
    else leaflet(B, e.at, e.dir, up, E.each * o.size * E.taper[1] * 1.05, T.leaflet, say());
    if (E.ear && !dead) for (const s of [-1, 1]) {
      const w = [-Math.sin(az) * s, 0, Math.cos(az) * s], t = _hdUnit(_hdAdd(_hdMul(w, 0.8), _hdAdd(_hdMul(stem, 0.7), _hdMul(handDir(az, 0), 0.4))));
      leaflet(B, at, t, square(_hdAdd(stem, _hdMul(w, -0.5)), t), E.ear * (0.8 + 0.4 * rnd()), T.ear || EAR, say());
    }
  }
  const EAR = { wide: 0.45, rows: [[0.3, 1]], fold: [0.1, 0.3], hang: [0, 0.2] };
  // The thread a climber's leaf ends in: straight a while, then coiling, and
  // from part way up it two more, each to its own side.
  function tendril(B, o, dir, up, len, rnd) {
    const col = handLit(handMix(C(T.stem[1]), [1, 1, 0.75], 0.12), 0.35), side = _hdCross(dir, up), spin = rnd() < 0.5 ? 1 : -1;
    const thread = (from, d, long, curl, n) => {       // a ribbon a thread wide, turning over as it goes so that some of it always faces the eye
      const pts = [from], P = B.pig, base = P.pos.length / 3; let c = from, t = d;
      for (let i = 0; i <= n; i++) {
        const r = _hdMul(_hdTurn(_hdPerp(t), t, 1.1 * i), 0.00048 * (1 - 0.35 * i / n));
        for (const s of [-1, 1]) _hdVert(P, _hdAdd(c, _hdMul(r, s)), col, 9, 0);
        if (i) P.idx.push(base + 2 * i - 2, base + 2 * i - 1, base + 2 * i, base + 2 * i - 1, base + 2 * i + 1, base + 2 * i);
        t = _hdTurn(_hdTurn(t, up, curl * Math.min(1, 2 * i / n) * 1.25 / n), side, 0.12 * curl / n); c = _hdAdd(c, _hdMul(t, long / n)); c[1] = Math.max(0.004, c[1]); pts.push(c);
      }
      return pts;
    };
    const main = thread(o, dir, len, spin * (6 + 5 * rnd()), 11);
    for (const s of [-1, 1]) thread(main[3], _hdUnit(_hdAdd(dir, _hdMul(side, 0.8 * s))), len * (0.5 + 0.3 * rnd()), s * (4 + 4 * rnd()), 6);
  }

  // ── the pods ────────────────────────────────────────────────────────────────
  // A flat pod along `pts`, its broad side facing `flat`: two sheets back to
  // back, `wid` from seam to seam and `thick` through (each by how far along),
  // which stay flat to the light where a tube would be a cord. col(k, a): `a` 0
  // down the middle of a side, 1 at a seam.
  function husk(P, pts, flat, wid, thick, col) {
    const n = pts.length;
    for (const s of [1, -1]) {
      const base = P.pos.length / 3;
      for (let i = 0; i < n; i++) {
        const k = i / (n - 1), tg = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)])), b = _hdMul(square(typeof flat === 'function' ? flat(k) : flat, tg), s), r = _hdCross(b, tg), w = wid(k) / 2, t = thick(k) / 2;
        for (const u of [-1, 0, 1]) _hdVert(P, _hdAdd(pts[i], u ? _hdMul(r, u * w) : _hdMul(b, t)), col(k, Math.abs(u)), 9, 0);
      }
      for (let i = 0; i < n - 1; i++) for (const j of [0, 1]) { const a = base + i * 3 + j, e = a + 3; P.idx.push(a, a + 1, e, a + 1, e + 1, e); }
    }
  }
  // The golden bean's: out of its old cup and round, down and back in, half a
  // ring to nearly a whole one. `ripe`: 0 green and small, 1 full, 2 dead and split.
  const POD = { young: ['#4c5c2c', '#6f8040', '#8d9a56'], pale: ['#8f9462', '#adae7c', '#bcbd92'], dark: ['#1b2415', '#46552b', '#6f7c46'], dead: ['#211b18', '#38302b', '#6b5b49'] };
  function ring(B, o, ax, up, ripe, tone, rnd) {
    const D = T.pod, P = B.pig, whole = B.whole(), side = _hdCross(ax, up), grown = Math.min(1, 0.45 + 0.55 * ripe), len = (D.len[0] + (D.len[1] - D.len[0]) * rnd()) * grown, turn = (D.turn[0] + (D.turn[1] - D.turn[0]) * rnd()) * grown, n = whole ? 2 * D.seeds : 4;
    const drift = 0.35 * (rnd() - 0.5), late = 0.85 + 0.8 * rnd(), oval = 0.35 * (rnd() - 0.4), pts = [o]; let c = o;
    for (let i = 0; i < n; i++) {
      const x = (i + 0.5) / n, a = -turn * (Math.pow(x, late) + oval * 0.16 * Math.sin(6.2832 * x));
      c = _hdAdd(c, _hdMul(_hdAdd(_hdAdd(_hdMul(ax, Math.cos(a)), _hdMul(up, Math.sin(a))), _hdMul(side, drift)), len / n));
      pts.push([c[0], Math.max(0.004, c[1]), c[2]]);
    }
    const twist = ripe > 1 ? 1.6 * (rnd() - 0.5) : 0.3 * (rnd() - 0.5);
    husk(P, pts, (k) => _hdTurn(side, _hdUnit(_hdSub(pts[Math.min(n, Math.round(k * n) + 1)], pts[Math.max(0, Math.round(k * n) - 1)])), twist * k), (k) => D.wid * (ripe < 1 ? 0.62 * grown : 1) * Math.min(1, 0.3 + 5 * k, 0.08 + 5 * (1 - k)),
         (k) => D.thick * grown * (ripe > 1 ? 0.6 : 1) * Math.min(1, 0.4 + 4 * k, 0.1 + 5 * (1 - k)) * (1 - 0.35 * Math.cos(6.2832 * k * D.seeds)),
         (k, a) => handLit(three(POD[tone], a ? 0.05 : 0.5 - 0.16 * Math.cos(6.2832 * k * D.seeds)), 0.12));
  }
  // A plump one drawn out to a beak, upright and crowded (the milk vetch's).
  function plump(B, o, ax, tone, rnd) {
    const D = T.pod, cols = D.col[tone], L = D.len * (0.85 + 0.3 * rnd()), R = D.rad * (0.9 + 0.2 * rnd()), v = 0.86 + 0.28 * rnd(), b = 1 - D.beak;
    handLathe(B.pig, o, ax, [[0, R * 0.35], [L * b * 0.3, R], [L * b * 0.72, R * 0.86], [L * b, R * 0.24], [L, R * 0.05]], 5, (k, a) => handLit(_hdMul(three(cols, k * 0.98), v * (0.92 + 0.12 * Math.cos(a))), 0.15));
  }
  // A flat one hanging by the dried neck of its flower, pointed at both ends;
  // dead, it has split and twisted (the vetch's and the peavines').
  function blade(B, o, ax, tone, rnd) {
    const D = T.pod, P = B.pig, cols = D.col[tone], dead = tone === 'dead', L = D.len * (0.78 + 0.4 * rnd()), v = 0.9 + 0.2 * rnd(), d = _hdUnit(_hdAdd(ax, [0, -D.hang * (0.7 + 0.6 * rnd()), 0])), neck = _hdAdd(o, _hdMul(d, D.neck));
    const f = square(_hdTurn(square([0, 1, 0], ax), ax, 1.571 + 0.8 * (rnd() - 0.5)), d), bow = _hdCross(f, d), pts = handPath(neck, _hdUnit(_hdAdd(d, _hdMul(bow, 0.2))), _hdUnit(_hdAdd(d, _hdMul(bow, -0.25))), L, 7, 1), twist = dead ? (rnd() < 0.5 ? -1 : 1) * (1.2 + 2.2 * rnd()) : 0;
    for (const p of pts) p[1] = Math.max(0.004, p[1]);
    handTube(P, [o, neck], (k) => 0.0009 - 0.0003 * k, 3, handLit(C(dead ? T.dead : '#cfc9c0'), 0.2));
    husk(P, pts, (k) => _hdTurn(f, d, twist * k), (k) => D.wid * (dead ? 0.8 : 1) * Math.pow(Math.max(0, Math.sin(3.1416 * Math.min(0.985, Math.max(0.03, Math.pow(k, 0.9))))), 0.62), (k) => D.thick * (dead ? 0.35 : 0.55 + 0.45 * Math.sin(3.1416 * k)),
         (k, a) => handLit(_hdMul(three(cols, a ? 0.12 : 0.62 + 0.3 * Math.cos(6.2832 * 3.5 * k)), v), 0.3));
  }
  // What is left of a flower where its pod came out, crumpled.
  function rag(B, o, ax, size, cols, rnd) {
    for (let i = 0; i < 2; i++) { const f = handRing(ax, rnd() * 6.283, 0.3 + 1.2 * rnd()), w = 1.5 * (rnd() - 0.5); handSheet(B.pig, o, f.t, f.n, { len: size * (0.7 + 0.6 * rnd()), wid: size * (0.5 + 0.4 * rnd()), rows: 3, cols: 2, profile: handOutline(0.6, 0.3, 0.7, 1), bend: (x) => w * x + 0.7 * Math.sin(7 * x + 5 * w), cup: 1.5 * (rnd() - 0.4), twist: (x) => w * x, col: (x, u) => handLit(handMix(C(cols[0]), C(cols[1]), 0.25 + 0.6 * x * Math.abs(u)), 0.35) }); }
  }

  // ── a head ──────────────────────────────────────────────────────────────────
  // Flowers up the line from `a` to `b`, tier over tier (or winding, `spiral`):
  // `say(k, i)` is what stands `k` of the way up it: 'bud', 'open', 'old',
  // 'young' or 'pod', 'dead', or nothing.
  // Where the table says `side` they all face one way, `face`, within that many radians.
  const HELD = { pod: 1, young: 1, dead: 1 };
  function head(B, a, b, n, say, rnd, dry, face) {
    const E = T.head, P = B.pig, spin = rnd() * 6.283, tiers = Math.ceil(n / E.tier), axis = _hdUnit(_hdSub(b, a)), high = _hdLen(_hdSub(b, a)), F = T.flower.F, D = T.pod;
    if (!B.whole()) {                                  // the light plant's: one lump as large as they are
      const c = say(0.5, 1), w = HELD[c] ? (D.kind === 'ring' ? 1.05 * F : 0.8 * F) : F * 1.05;
      if (c) handLathe(P, a, axis, [[-F * 0.2, 0.004], [high * 0.35, w], [high * 0.8, w * 0.75], [high + F * 0.3, 0]], 5, () => handLit(HELD[c] ? C(D.far || (D.col ? D.col[c === 'dead' ? 'dead' : 'pod'][1] : '#5a5f38')) : three(c === 'old' ? [T.flower.old[0], T.flower.old[1], T.flower.old[1]] : T.flower.wings.col, 0.6), 0.4));
      return;
    }
    if (E.top && !dry) handLathe(P, _hdAdd(b, _hdMul(axis, -0.002)), axis, [[0, 0.0012], [0.003, 0.0026], [0.0065, 0.0004]], 5, (k) => handLit(handMix(C(E.top[0]), C(E.top[1]), k), 0.2));
    for (let i = 0; i < n; i++) {
      const q = own(rnd), tier = Math.floor(i / E.tier), k = E.spiral ? i / (n - 1) : Math.min(1, (tier + 0.5 * q()) / Math.max(1, tiers - 0.5)), what = say(k, i);
      const az = E.spiral ? spin + i * 2.39996 : spin + tier * (E.tier === 6 ? 0.52 : 2.3) + (i % E.tier) * 6.2832 / E.tier + 0.5 * (q() - 0.5), at = _hdLerp(a, b, k);
      if (!what) continue;
      const el = E.hold[0] + (E.hold[1] - E.hold[0]) * k + 0.3 * (q() - 0.5), out = E.side && face ? _hdTurn(square(face, axis), axis, 2 * E.side * (q() - 0.5)) : handRing(axis, az, 1.5708).r, long = (E.stalk[0] + (E.stalk[1] - E.stalk[0]) * k) * (0.8 + 0.4 * q());
      const ax = _hdUnit(_hdAdd(_hdMul(out, Math.cos(el)), _hdMul(axis, Math.sin(el)))), foot = _hdAdd(at, _hdAdd(_hdMul(out, long * 0.75), _hdMul(axis, long * 0.6)));
      if (long > 0.0025) handTube(P, [at, _hdAdd(at, _hdAdd(_hdMul(out, long * 0.35), _hdMul(axis, long * 0.42))), foot], 0.0006, 3, handLit(C(dry ? T.dead : T.stem[1]), 0.15));
      if (E.bract && !dry) { const t = _hdUnit(_hdAdd(out, _hdMul(axis, 0.5 + 0.5 * k))); handSheet(P, at, t, square(axis, t), { len: E.bract[0] + (E.bract[1] - E.bract[0]) * k, wid: 0.005, rows: 2, cols: 1, profile: handOutline(0.4, 0.5, 1, 1), bend: [0.2, -0.4], col: (x) => handLit(three(T.flower.cup.col, 0.3 + 0.5 * x), 0.25) }); }
      if (what === 'bud') bud(B, foot, _hdUnit(_hdAdd(ax, _hdMul(axis, T.flower.hook ? 0.1 + 0.8 * k : 0.5))), axis, 1 - 0.9 * step(0.62, 1, k), q);
      else if (!HELD[what]) flower(B, foot, ax, axis, what === 'old' ? 1.5 + 0.5 * q() : T.flower.young ? 1 - 0.55 * step(0.35, 1, k + 0.25 * (q() - 0.5)) : 1, q, 0.92 + 0.16 * q());
      else fruit(B, foot, ax, square(axis, ax), axis, what, k, dry, q);
    }
  }
  // The pod, where a flower stood, and what is left of the flower.
  function fruit(B, foot, ax, up, axis, what, k, dry, q) {
    const F = T.flower.F, K = T.flower.cup, D = T.pod, P = B.pig;
    if (D.kind === 'ring') {
      const ripe = what === 'pod' ? 1 : what === 'young' ? 0.25 + 0.6 * (1 - k) : 2;
      cup(P, foot, ax, up, F * 0.86, K, 6, dry ? ['#4a3c30', '#5d4d3e', '#75634f'] : ['#76863f', '#8f9f58', '#a3a070']);
      ring(B, _hdAdd(foot, _hdMul(ax, F * K.len * 0.7)), ax, up, ripe, ripe > 1 ? 'dead' : ripe < 1 ? 'young' : T.tone, q);
      if (what === 'pod' && k > 0.55) rag(B, _hdAdd(foot, _hdMul(ax, F * 0.25)), ax, 0.011, ['#946a42', '#dcc096'], q);
    } else if (D.kind === 'blade') {
      cup(P, foot, ax, up, F * 0.7, K, 6, dry || what === 'dead' ? ['#7a6142', '#947650', '#a88a5c'] : ['#8a5a4a', '#a8806c', '#8a7a86']);
      blade(B, _hdAdd(foot, _hdMul(ax, F * 0.24)), ax, what === 'dead' ? 'dead' : 'pod', q);
    } else { const st = D.stand[what === 'dead' ? 1 : 0] + 0.35 * k * k; plump(B, foot, _hdUnit(_hdAdd(_hdMul(ax, 1 - st), _hdMul(axis, st))), what === 'dead' ? 'dead' : 'pod', q); }
  }

  // ── the plant, by stage ─────────────────────────────────────────────────────
  // `tall`: how tall its stems stand, of what they will; `what(k, i, s)`: what a
  // head carries `k` of the way up it (`s`: which head it is).
  const STAGES = {
    leaf:   { tall: 0.8 },
    budded: { tall: 0.88, what: () => 'bud' },
    bud:    { tall: 0.96, what: (k) => (k < 0.5 ? 'open' : 'bud') },
    flower: { tall: 1, what: (k, i, s) => (k > 0.86 - 0.12 * (s % 3) ? 'bud' : 'open') },
    late:   { tall: 1, what: (k, i, s) => (s % 3 === 1 ? (k < 0.12 ? 'old' : 'open') : k < 0.62 - 0.12 * (s % 2) ? 'young' : k < 0.7 && i % 2 ? 'old' : 'open') },
    seed:   { tall: 1, what: (k, i) => ((i * 7) % 10 < 7 ? 'pod' : '') },
    dry:    { tall: 0.92, dry: 1, what: (k, i) => ((i * 7) % 10 < 5 ? 'dead' : '') },
  };

  // Stems one by one from the ground, zig-zag, a leaf at each turn (the golden bean).
  function colony(B, o, S) {
    const rnd = o.rnd, H = o.H, W = o.W, v = o.v ? 1 : 0, whole = B.whole(), flowering = whole ? [9, 10][v] : 9, total = flowering + (S.dry ? 0 : 7), dry = S.dry;
    const stalk = (k) => handLit(dry ? C(T.dead) : handMix(C(T.stem[0]), C(T.stem[1]), k), 0.12);
    for (let i = 0; i < total; i++) {
      const q = own(rnd), bears = i < flowering && S.what, az = i * 2.39996 + 0.5 * q(), r = W * 0.27 * Math.sqrt((i + 0.4) / total), lean = 0.13 + 0.12 * q(), E = T.head;
      const tall = H * S.tall * (i < flowering ? 1 - 0.36 * ((i * 5) % flowering) / flowering : 0.42 + 0.2 * q()), body = bears ? tall - E.len * 1.0 - 0.012 : tall * 0.94, n = whole ? (bears ? 6 : 5) : 3;
      const foot = [Math.cos(az) * r, 0.002, Math.sin(az) * r], run = az + 0.9 * (q() - 0.5), to = _hdAdd(foot, [Math.cos(run) * body * Math.tan(lean), body, Math.sin(run) * body * Math.tan(lean)]);
      const across = [-Math.sin(run), 0, Math.cos(run)], pts = [foot], a0 = q() * 6.283;
      // (Each piece of a stem sets off a little the other way from the last.)
      for (let j = 1; j <= n; j++) { const t = j / n, f = Math.pow(t, 1.15), zig = (j % 2 ? 1 : -1) * 0.0045 * (j < n ? 1 : 0); pts.push(_hdAdd(_hdLerp(foot, to, f), _hdMul(across, zig))); }
      const last = pts[n], d = _hdUnit(_hdSub(last, pts[n - 1])), way = _hdUnit(_hdLerp(d, [0, 1, 0], 0.4)), line = bears ? handPath(last, d, way, 0.02 + E.len * (0.86 + 0.28 * q()), B.n(4, 1)) : null;
      handTube(B.pig, line ? pts.concat(line.slice(1)) : pts, (k) => T.thick[0] + (T.thick[1] - T.thick[0]) * k, B.n(5, 3), stalk);
      T.tone = !dry && q() < 0.45 ? 'pale' : 'dark';
      if (line) head(B, line[Math.min(1, line.length - 1)], line[line.length - 1], Math.max(6, T.head.n[v] - Math.round(5 * q())), (k, m) => S.what(k, m, i), q, dry);
      for (let j = 1; j <= n; j++) {
        if (dry && (j + i) % 2) continue;
        const k = j / n, at = pts[j], up = _hdUnit(_hdSub(pts[Math.min(n, j + 1)], pts[j - 1])), a = a0 + j * 2.7 + 0.5 * (q() - 0.5), end = !bears && j === n;
        const big = (0.74 + 0.8 * k - 0.56 * k * k) * (end ? 0.7 : 1) * (dry ? 0.8 : 1) * B.n(1, 1.25);
        threes(B, at, up, a, { len: 0.042 * big * (0.88 + 0.24 * q()), stalk: 0.019 * big * (0.8 + 0.4 * q()), el: dry ? -0.7 : 0.25 + 0.55 * k + 0.35 * (q() - 0.5), ears: dry ? 0 : 0.72, shade: green(k, q), dead: dry ? T.dry : '', rnd: q });
        // From the lower turns a side shoot, two or three leaves on it.
        if (!whole || dry || j > 3 || (j + i) % 3 === 0) continue;
        const long = 0.05 + 0.06 * q(), b = a + 0.5, twig = handPath(at, handDir(b, 0.75), handDir(b, 1.15), long, 3), many = 2 + (q() < 0.5 ? 1 : 0);
        handTube(B.pig, twig, 0.0011, 4, stalk(0.8), 1);
        for (let m = 0; m < many; m++) { const at2 = handAlong(twig, 1 - 0.42 * m); threes(B, at2.at, at2.dir, b + (m % 2 ? 1.6 : -0.4) + m, { len: 0.032 * (0.8 + 0.3 * q()), stalk: 0.012, el: 0.5 + 0.3 * q(), ears: 0.6, shade: green(0.6, q), rnd: q }); }
      }
    }
  }

  // A line from `a`, setting off along `da`, to `b`: a stem to where its top is wanted.
  function arc(a, da, b, n) {
    const m = _hdAdd(a, _hdMul(da, _hdLen(_hdSub(b, a)) * 0.5)), out = [];
    for (let i = 0; i <= n; i++) { const t = i / n; out.push(_hdLerp(_hdLerp(a, m, t), _hdLerp(m, b, t), t)); }
    return out;
  }

  // A clump of stems that rise from one foot, a feather leaf at each turn and
  // its heads on bare stalks from the uppermost of them (the milk vetch).
  function clump(B, o, S) {
    const G = T.grow, E = T.leaf, rnd = o.rnd, H = o.H, W = o.W, v = o.v ? 1 : 0, whole = B.whole(), many = whole ? G.stems[v] : G.stems[2], n = whole ? G.nodes[v] : G.nodes[2], dry = S.dry, spin = rnd() * 6.283;
    const stalk = (k) => handLit(dry ? C(T.dead) : handMix(C(T.stem[0]), C(T.stem[1]), k * 2.2), 0.12);
    let heads = 0;
    for (let i = 0; i < many + (dry ? 0 : G.shoots || 0); i++) {
      const q = own(rnd), bears = i < many && S.what, az = spin + i * 2.39996 + 0.5 * (q() - 0.5), s = Math.sqrt((i + 0.5) / many), foot = [Math.cos(az) * W * G.foot * s, 0.002, Math.sin(az) * W * G.foot * s];
      const tall = H * S.tall * (i < many ? 1 - G.short * Math.pow(((i * 5 + 2) % many) / many, 1.4) : 0.35 + 0.2 * q()) - (bears ? G.over : 0), r = W * G.reach * s * (0.8 + 0.4 * q());
      const to = [Math.cos(az) * r, Math.max(0.04, tall), Math.sin(az) * r], pts = arc(foot, handDir(az, G.set), to, whole ? n : 3), a0 = q() * 6.283;
      if (whole) for (let j = 1; j < n; j++) pts[j] = _hdAdd(pts[j], _hdMul([-Math.sin(az), 0, Math.cos(az)], (j % 2 ? 1 : -1) * (G.zig || 0.003)));
      handTube(B.pig, pts, (k) => T.thick[0] + (T.thick[1] - T.thick[0]) * k, B.n(5, 3), stalk, 1);
      for (let j = 0; j < n; j++) {
        const k = G.from + (1 - G.from) * (whole ? j / (n - 1) : (j + q()) / n), at = handAlong(pts, k), az2 = a0 + j * 2.39996 + 0.4 * (q() - 0.5), size = (k < 0.5 ? G.size[0] + (G.size[1] - G.size[0]) * 2 * k : G.size[1] + (G.size[2] - G.size[1]) * (2 * k - 1)) * (0.88 + 0.24 * q()) * (i < many ? 1 : 0.8);
        if (!dry || (i + j * 3) % 4 === 1) feather(B, at.at, at.dir, az2, { len: E.len * size, size: size * (dry ? 0.8 : 1), el: dry ? -0.2 : G.lean * (0.45 + 0.55 * k) + 0.3 * (q() - 0.5), sag: E.arch * (0.6 + 0.9 * q()) * (dry ? 2 : 1), pairs: Math.max(3, E.pairs[v] - (k > 0.85 ? 2 : 0) - Math.round(1.6 * q())), shade: green(k, q), dead: dry ? T.dry : '', rnd: q });
        // Its head stands from the same turn as the leaf.
        const h = n - 1 - j;
        if (!bears || h >= (whole ? G.heads[v] : G.heads[2])) continue;
        const long = (G.stalk[0] + (G.stalk[1] - G.stalk[0]) * h / Math.max(1, G.heads[v])) * (0.8 + 0.4 * q()), len = T.head.len * (0.75 + 0.5 * q()) * (h ? 0.85 : 1), out = _hdUnit(_hdAdd(handDir(az2, 0.8), at.dir));
        const line = handPath(at.at, out, _hdUnit(_hdAdd(out, [0, 1.6, 0])), long + len, B.n(5, 2), 0.7), m = handAlong(line, long / (long + len)), id = heads++;
        handTube(B.pig, line, (k2) => T.thick[1] * (0.72 - 0.3 * k2), B.n(4, 3), stalk(1));
        head(B, m.at, line[line.length - 1], Math.round(T.head.n[v] * len / T.head.len * (0.95 + 0.1 * q()) * (T.pod.more && HELD[S.what(0.5, 1, id)] ? T.pod.more : 1)), (x, m2) => S.what(x, m2, id), q, dry);
      }
    }
  }

  // A tangle (the three that climb): thin stems from one root, leaning out and
  // over and across one another, highest in the middle, a leaf with its tendril
  // at every turn and the flowers from the upper ones, facing out. `low`: with
  // no tree or shrub beside it to hold, it lies as low as 22-vines.js lays one.
  function tangle(B, o, S) {
    const G = T.grow, E = T.leaf, rnd = o.rnd, W = o.W, v = o.v ? 1 : 0, whole = B.whole(), dry = S.dry, H = S.low ? Math.min(o.H, G.low) : o.H, spin = rnd() * 6.283;
    const at3 = whole ? v : 2, many = G.stems[at3], total = many + (dry ? 0 : G.shoots[at3]), all = whole ? Math.max(5, Math.round(G.nodes[v] * (S.low ? 0.66 : 1))) : G.nodes[2], stalk = (k) => handLit(dry ? C(T.dead) : handMix(C(T.stem[0]), C(T.stem[1]), k), 0.18);
    let heads = 0;
    for (let i = 0; i < total; i++) {
      // (The last few are short ones from the foot, all leaf.)
      const leafy = i >= many, n = leafy ? Math.max(3, Math.round(all * 0.55)) : all, q = own(rnd), az = spin + i * 2.39996 + 0.6 * (q() - 0.5), s = leafy ? 0.45 + 0.5 * q() : Math.sqrt((i + 0.5) / many), r0 = W * G.foot * s, r = W * G.reach * (S.low ? 1.1 : 1) * (0.2 + 0.8 * s) * (0.8 + 0.35 * q());
      const tall = H * S.tall * (leafy ? 0.3 + 0.25 * q() : 1 - G.short * s * s * (0.6 + 0.8 * q())) - G.over, wind = G.wind * (q() < 0.5 ? -1 : 1) * (0.4 + 0.8 * q()), ph = 6.283 * q(), bend = 1.15 + 0.3 * q(), pts = [];
      for (let j = 0; j <= n; j++) {
        const k = j / n, a = az + wind * k, w = G.wave * Math.sin(8 * k + ph) * (k > 0 ? 1 : 0), rr = r0 + (r - r0) * Math.pow(k, 1.15);
        pts.push([Math.cos(a) * rr - Math.sin(a) * w, Math.max(0.003, tall * Math.sin(1.5708 * bend * k)), Math.sin(a) * rr + Math.cos(a) * w]);
      }
      handTube(B.pig, pts, (k) => T.thick[0] + (T.thick[1] - T.thick[0]) * k, B.n(4, 3), stalk, 1);
      for (let j = 1; j <= n; j++) {
        const k = j / n, at = pts[j], up = _hdUnit(_hdSub(pts[Math.min(n, j + 1)], pts[j - 1])), out = Math.atan2(at[2], at[0]), az2 = out + (j % 2 ? 1 : -1) * (0.5 + 0.9 * q()) + (k < 0.35 ? 2.5 * (q() - 0.5) : 0);
        const size = (k < 0.5 ? G.size[0] + (G.size[1] - G.size[0]) * 2 * k : G.size[1] + (G.size[2] - G.size[1]) * (2 * k - 1)) * (0.86 + 0.28 * q());
        if (!dry || (i + j * 3) % 5 < 1) feather(B, at, up, az2, { len: E.len * size, size: size * (dry ? 0.8 : 1), el: dry ? -0.5 : 0.35 + 0.4 * k + 0.5 * (q() - 0.5), sag: E.arch * (0.5 + 0.9 * q()) * (dry ? 2 : 1), pairs: Math.max(2, E.pairs[v] - (q() < 0.4 ? 1 : 0) - (k > 0.9 ? 1 : 0)), shade: green(k, q), dead: dry ? T.dry : '', rnd: q });
        const h = n - 1 - j;
        if (!S.what || leafy || h < 0 || h >= G.heads[at3]) continue;
        const az3 = out + 0.9 * (q() - 0.5), face = handDir(az3, 0), long = G.stalk * (0.7 + 0.6 * q()), len = T.head.len * (0.8 + 0.4 * q()), way = _hdUnit(_hdAdd(handDir(az3, 0.75), _hdMul(up, 0.35))), line = handPath(at, way, _hdUnit(_hdAdd(_hdMul(way, 0.7), [0, 1, 0])), long + len, B.n(5, 2), 0.8), m = handAlong(line, long / (long + len)), id = heads++;
        handTube(B.pig, line, (k2) => T.thick[1] * (0.75 - 0.3 * k2), B.n(4, 3), T.head.bare && !dry ? (k2) => handLit(handMix(C(T.head.bare[1]), C(T.head.bare[0]), k2 * 1.4), 0.15) : stalk(1));
        head(B, m.at, line[line.length - 1], Math.max(3, Math.round(T.head.n[v] * (0.75 + 0.5 * q()))), (x, m2) => S.what(x, m2, id), q, dry, face);
      }
    }
  }

  const HABITS = { clump, tangle };
  function build(B, o) {
    const low = /low$/.test(o.stage), name = low ? o.stage.slice(0, -3) : o.stage, S = Object.assign({ low: low }, STAGES[name] || STAGES.leaf), said = T.what && T.what[name];
    if (said) S.what = said;
    (T.grow ? HABITS[T.grow.how || 'clump'] : colony)(B, o, S);
  }
  // A vine beside a tree or a shrub stands as high as it can climb; one with
  // nothing to hold lies low (the scene's own word for each: 22-vines.js).
  function stage(p, month) {
    const said = grown(p, month), lies = { 'leaf': 'leaflow', 'budded': 'buddedlow', 'bud': 'budlow', 'flower': 'flowerlow', 'late': 'latelow', 'seed': 'seedlow', 'dry': 'drylow' };
    return p.drawn && p.drawn.habit === 'sprawling' ? lies[said] : said;
  }
  function grown(p, month) {
    if (p.opacity < 0.25) return 'leaf';
    if (diedBack(p, month) || (p.season && p.season.look === 'bare')) return 'dry';
    const k = handPhase(month, p.bloom_start, p.bloom_end), months = (p.bloom_end - p.bloom_start + 12) % 12;
    if (k < 0) return k >= -1 ? 'budded' : 'leaf';
    if (k > 1) return 'seed';
    return k > 0.99 && months ? 'late' : k > 0 || months < 2 ? 'flower' : 'bud';
  }
  for (const key in KINDS) HAND_MODELS[key] = {
    key: key, variants: 2, leaf: KINDS[key].green, under: KINDS[key].under, rises: { leaf: true, budded: true, leaflow: true, buddedlow: true },
    stage: stage, build(B, o) { T = KINDS[key]; build(B, o); } };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, flower, bud, threes, feather, ring, head, KINDS, green };
})();
