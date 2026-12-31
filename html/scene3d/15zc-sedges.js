// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Five sedges and two rushes, made by hand (V4.55, F369) ──────────────────
//
// One model: a tussock, or a stand of shoots apart on a creeping root; blades
// folded along a keel, or a rush's round leafless stems; three-sided stems on
// the sedges; and a head by kind (KINDS), each its own branch below. The
// owner reviewed two of the seven on the reference page, 21 December 2026,
// and each note is what its kind answers, word for word. The numbers are
// iNaturalist photo ids: the owner's picks for those two, and for the other
// five the first the reference page offers for each part.
//
//   * **Sprengel's sedge** (*Carex sprengelii*, in 40% of Plan My Yard's test
//     plans): *"Seed head is much more unique than currently represented."*
//     It was drawn as a grass's plume. In the photographs (2063546,
//     211333672, 520501047) the stem arches over as a fishing rod does and
//     three or four loose spikes hang from it on threads, each two dozen seed
//     sacs: a round shining green body drawn out into a pale beak as long as
//     itself, the beaks standing off all round. A slender male spike carries
//     the stem on. Gold in seed, the colour the owner clicked (#b9a827). The
//     plant (413297948, 293486040): a fountain of arching blades 4 mm wide.
//   * **Big-head rush** (*Juncus vaseyi*): *"The sprite seed head is a bulky
//     conglomeration when in reality the seed head is a group of individual
//     seeds"*. In both photographs (298736570, 178345750) a head is ten to
//     fifteen capsules, each apart at the end of its own branch, the branches
//     of unequal length and nearly upright: a blunt tan capsule (#ad8f5e, the
//     owner's click) a little longer than the six pointed tepals round its
//     foot, and a thread of a bract beside the head. No photograph shows the
//     tuft, so it is an estimate: thread stems and round leaves from one foot.
//   * **Water sedge** (*Carex aquatilis*; not reviewed): a stand of upright
//     shoots (299538384). One or two narrow dark male spikes at the stem's
//     tip, tawny with anthers in flower (284355884, 21137276); under them
//     three slender cylinders standing close to the stem, flat green sacs
//     each over a dark scale, so the spike is chequered (428971139,
//     545089451, 204755348; the sac, 299538942). A leafy bract from under the
//     lowest stands past the head. Straw and grey in winter (383304389).
//   * **Small bottle sedge** (*Carex utriculata*; not reviewed): a taller,
//     yellower stand of blades a centimetre wide (210601554, 47312810). Its
//     spikes are thick bottle-brushes, the sacs blown up, beaked and standing
//     out all round in eight ranks (301932213): yellow-green, then rust from
//     their tips (550167888, 47312810). They stand off the stem on short
//     stalks (136658256), thin tan male spikes above them (233845283).
//   * **Bebb's sedge** (*Carex bebbii*; not reviewed): a tussock; at each
//     stem's tip a tight head of five to eight egg-shaped spikes, rough with
//     the pale tips of their sacs (143728418; the sac, 414649465): green-gold
//     in flower, orange-brown in seed (404303584, 732740108; young, 541793324),
//     brown on straw stems after (318043064).
//   * **Wire rush** (*Juncus balticus*; not reviewed): no leaves, only round
//     dark stems coming up in lines along the creeping root (91356144,
//     390636530), brown-sheathed at the foot. The head breaks from the side
//     of the stem two thirds of the way up and the stem goes on past it to a
//     point (421805709, 46339870): a dozen flowers, each on a branch of its
//     own. A flower (398502759, 292848664, 143928661): six pointed chestnut
//     tepals, pale at their edges, open as a star, with six yellow anthers
//     and three pink twisted threads; then a dark shining capsule (19692523,
//     435604199).
//   * **Narrowleaf cotton-grass** (*Eriophorum angustifolium*; not reviewed):
//     shoots apart, channelled blades russet at their tips (221670066). Three
//     to five spikelets on thin stalks from between dark-footed bracts: dark,
//     pointed and upright in flower, with yellow anthers (191655707); then
//     the stalks nod (627392634) and each is a brush of white silk 4 cm long
//     with dark scales at its foot (400267272, 684447300, 220095877).
//
// **Through the year**, from the months recorded for each kind: the leaves;
// the stems up with young heads; in flower (anthers on the sedges, the wire
// rush's stars); the fruit green and full; ripe (gold, rust, chestnut, the
// cotton out); then the seed shed and the stems tan; and through the winter
// the whole plant dry and straw-coloured, still standing.
//
// Estimates, stated (P9): the blades of a tussock (170 to 210) and the shoots
// of a stand (28 to 72), judged from the photographs; the flowering stems are
// the catalogue's (12 to 30), but the big-head rush's 26 where it has 15 (a
// tuft of thread stems has to read as a plant); a blade's length, where no
// photograph shows a whole one; and every colour, read off the photographs
// by eye and by the owner's two clicks.
//
// **Their kin have chunks of their own** (V4.88): `handSedge`, at the end, is
// the body and the pieces above for them to build with. A row there says a head
// of its own as a function, and may say what none of these seven does: leaves up
// its flowering stems (`culm`), a round stem that dies back to straw (`turns`) or
// is drawn by its own hand (`wand`), a year of its own (`stages`, `stage`), and what the
// light build shows for a head broad enough to cast a shadow (`shade`).

(function () {
  // What differs between the kinds, each read off its own photographs. `form`:
  // a tussock (every leaf and stem from one foot) or a stand (shoots apart on
  // a creeping root: `shoots`, the blades `per` shoot, `rows` where they come
  // up in lines). `blades`: how many (whole, light). A blade: `len` (of the
  // plant's height, least and most), `wid` (m), the angle it leaves the ground
  // at and how far it arches over (`el`, `arch`: in the middle of the plant, at
  // its edge), `round` where a leaf is a round stem (the rushes), `tip` where
  // its point is another colour, `thatch` (last year's blades lying round the
  // foot). The flowering stems: how many (whole, the other variant, light),
  // `sides` (three on a sedge), `rad` (m), how high their tips stand (`top`, of
  // the height) and how far out (`reach`, of the width; a stand's `lean`),
  // `rise` (over 1 a stem arches over and nods). `head`: which head, and `h`
  // its numbers in metres. `col`: its colours. Since V4.88 also `culm`, the
  // leaves up a flowering stem in three ranks: {n, from, to (of the stem), len
  // (of the plant's height, the lowest's and the topmost's), out (radians off
  // the stem), arch, wide}.
  const KINDS = {
    'carex sprengelii': {
      green: '#73a746', form: 'tussock', blades: [210, 80], len: [0.45, 0.95], wid: 0.004, el: [1.45, 1.0], arch: [0.8, 2.4], thatch: 12,
      stems: [15, 13, 6], sides: 3, rad: 0.001, top: [0.95, 0.72], reach: [0.24, 0.52], rise: 1.15, head: 'hang',
      h: { spikes: 3, sacs: [19, 8], sac: [0.0058, 0.0013] },
      col: { thread: '#9aa85a', sac: '#9dbd4c', ripe: '#b9a827', beak: '#d3c98a', tip: '#96763f', scale: '#dfe4b4', male: '#c9b47c', anther: '#efe7a6' } },
    'juncus vaseyi': {
      green: '#6f9a5a', form: 'tussock', blades: [56, 20], len: [0.5, 0.85], wid: 0.0016, el: [1.52, 1.35], arch: [0.1, 0.35], round: true, thatch: 8,
      stems: [26, 23, 8], sides: 5, rad: 0.0009, top: [0.98, 0.84], reach: [0.03, 0.34], rise: 0.62, head: 'few',
      h: { pod: [0.0048, 0.001], tepal: 0.0037, gape: 0.2, n: [5, 3], open: 0.3, blunt: true },
      col: { twig: '#8aa052', pod: '#ad8f5e', seam: '#7d5f35', young: '#9fb764', mid: '#9a8450', edge: '#d3c08f', mid0: '#7fa258', edge0: '#d9dcae' } },
    'carex aquatilis': {
      green: '#6b9861', form: 'stand', shoots: [30, 14], per: 8, len: [0.5, 0.9], wid: 0.0056, el: [1.5, 1.25], arch: [0.3, 1.2], thatch: 10,
      stems: [15, 13, 6], sides: 3, rad: 0.0014, top: [0.82, 1.0], lean: 0.1, rise: 0.5, head: 'spikes',
      h: { male: [2, 0.034, 0.0015], fem: [3, 0.045, 0.0013], gap: 0.04, lean: 0.16, stalk: 0.003, ranks: 8, pitch: 0.0021, sac: [0.0032, 0.0019, 0.5], flat: true, bract: 0.24 },
      col: { core: '#33262b', sac: '#a3bb6a', ripe: '#b7bd62', deep: '#8c8a4a', male: '#4a2f2c', anther: '#d8b45c' } },
    'carex utriculata': {
      green: '#88ad48', form: 'stand', shoots: [36, 12], per: 7, len: [0.6, 0.95], wid: 0.0105, el: [1.52, 1.3], arch: [0.3, 1.1], thatch: 8,
      stems: [12, 11, 5], sides: 3, rad: 0.002, top: [0.8, 0.97], lean: 0.08, rise: 0.5, head: 'spikes',
      h: { male: [2, 0.04, 0.0015], fem: [3, 0.06, 0.0012], gap: 0.045, lean: 0.4, stalk: 0.008, ranks: 8, pitch: 0.0037, sac: [0.007, 0.0016, 1.1], bract: 0.3 },
      col: { core: '#8a9a4a', sac: '#b9cf52', ripe: '#cf9f42', deep: '#b06a28', male: '#a8824e', anther: '#e2cf8a' } },
    'carex bebbii': {
      green: '#7d9c48', form: 'tussock', blades: [170, 70], len: [0.55, 0.95], wid: 0.0034, el: [1.5, 1.1], arch: [0.25, 1.3], thatch: 12,
      stems: [25, 22, 8], sides: 3, rad: 0.0009, top: [1.0, 0.8], reach: [0.04, 0.4], rise: 0.62, head: 'eggs',
      h: { n: [5, 4], egg: [0.008, 0.003], scale: [0.003, 0.0016] },
      col: { sac: '#b7bd4c', gold: '#cdb245', ripe: '#bf8a30', tip: '#e3cf8a' } },
    'juncus balticus': {
      green: '#477a44', form: 'stand', shoots: [72, 24], per: 0, rows: 5, len: [0.7, 1.0], wid: 0.0024, el: [1.5, 1.5], arch: [0, 0], round: true,
      stems: [30, 27, 24], sides: 5, rad: 0.0012, top: [0.72, 1.0], lean: 0.11, rise: 0.5, head: 'side',
      h: { at: 0.68, pod: [0.004, 0.0009], tepal: 0.0046, gape: 0.35, n: [5, 2], len: [0.007, 0.034], open: 0.6, star: true },
      col: { twig: '#7d9648', sheath: '#6b4a30', pod: '#3a1d16', seam: '#2a1410', young: '#6e7a3c', mid: '#5b2f22', edge: '#a88a62', mid0: '#4a2318', edge0: '#8a5f3c',
             pink: '#e8929a', anther: '#d9dc7a' } },
    'eriophorum angustifolium': {
      green: '#6c9448', form: 'stand', shoots: [30, 12], per: 6, len: [0.5, 0.85], wid: 0.0045, el: [1.48, 1.1], arch: [0.4, 1.5], tip: [1.7, 0.3, 0.4], thatch: 8,
      stems: [15, 13, 6], sides: 6, rad: 0.0009, top: [0.84, 1.0], lean: 0.08, rise: 0.5, head: 'cotton',
      h: { n: [3, 3], tuft: [0.04, 0.013], spikelet: [0.013, 0.0019], stalk: [0.008, 0.03] },
      col: { twig: '#9db24c', scale: '#4b4743', pale: '#a9a595', cotton: '#f7f5ee', anther: '#d9c36a', bract: '#2b2622' } },
  };
  const DRY = { straw: '#c2ad7c', tan: '#a08a5e', husk: '#77634a' };
  const LIM = 0.74;                            // no leaf further than this share of the plant's width from its middle
  let T = KINDS['carex sprengelii'];           // the kind being built, said by `model` before every build
  function colours() {
    if (!T.C) {
      T.C = {};
      for (const k in DRY) T.C[k] = handRgb(DRY[k]);
      for (const k in T.col) T.C[k] = handRgb(T.col[k]);
    }
    return T.C;
  }

  // A blade from `at`, leaving `el` above level toward `az` and arched over by
  // `arch` radians at its tip: narrow, folded along its keel, drawn out to a
  // point, a little twisted. `tint`: its colour by how far along. `waist`:
  // where it leaves a sheath up a stem, the share of its width its foot has.
  const OUT = handOutline(0.18, 0.7, 0.7, 1);
  function blade(B, part, at, az, el, len, wid, arch, tint, rnd, waist) {
    const tw = (rnd() - 0.5) * 1.4;
    handSheet(part, at, handDir(az, el), handDir(az, el + 1.5708), {
      len: len, wid: wid * B.n(1, 3), rows: B.n(Math.max(4, Math.min(11, Math.round(len / 0.1 + arch * 3))), 3), cols: B.n(2, 1),
      profile: waist ? (x) => OUT(x) * Math.min(1, waist + (1 - waist) * x * 9) : OUT,
      bend: (x) => -arch * Math.pow(x, 2.2), cup: 0.55, twist: (x) => tw * x * x, uv: 'par', col: tint });
  }
  // A stem from `foot` to `tip` in `n` steps: upright out of the ground, and
  // with `rise` over 1 leaning out, arching past its tip's height and nodding
  // down to it, as a fishing rod does.
  function arc(foot, tip, rise, n) {
    const out = rise > 1 ? 0.42 : 0.25;
    const c = [foot[0] + (tip[0] - foot[0]) * out, tip[1] * rise, foot[2] + (tip[2] - foot[2]) * out], pts = [];
    for (let i = 0; i <= n; i++) {
      // Where it arches, the steps are closer together toward its tip: that is where it turns.
      const s = rise > 1 ? 1 - Math.pow(1 - i / n, 1.6) : i / n, a = (1 - s) * (1 - s), b = 2 * s * (1 - s), e = s * s;
      pts.push([a * foot[0] + b * c[0] + e * tip[0], a * foot[1] + b * c[1] + e * tip[1], a * foot[2] + b * c[2] + e * tip[2]]);
    }
    return pts;
  }
  // A seed sac, blown up (V4.88): from `o` along `d`, its back to `n`, open
  // beneath, where it sits on its spike. q: {len, wid, belly (how far along it
  // is widest), neck (how far along its beak begins, and how wide there), full
  // (how far its back stands out, of half its width), teeth (how long the two
  // points of its beak are, m; none where nought), gape (radians they part by),
  // col: [foot, back, side, beak]}. Eight triangles, and one a tooth.
  function sac(B, o, d, n, q) {
    const part = B.pig, at = part.pos.length / 3, s = _hdUnit(_hdCross(n, d)), c = q.col, h = q.wid * 0.5, neck = q.neck || [0.66, 0.36];
    _hdVert(part, o, handLit(c[0], 0.35), 9, 0);
    for (const [k, w, i] of [[q.belly || 0.36, 1, 1], [neck[0], neck[1], 3]]) {
      const m = _hdAdd(o, _hdMul(d, q.len * k)), side = handLit(i === 3 ? c[3] : c[2], 0.4), back = handLit(i === 3 ? c[3] : c[1], 0.4);
      _hdVert(part, _hdAdd(m, _hdMul(s, h * w)), side, 9, 0);
      _hdVert(part, _hdAdd(m, _hdMul(n, h * w * (q.full || 1))), back, 9, 0);
      _hdVert(part, _hdSub(m, _hdMul(s, h * w)), side, 9, 0);
    }
    const tip = _hdAdd(o, _hdMul(d, q.len));
    _hdVert(part, tip, handLit(c[3], 0.45), 9, 0);
    part.idx.push(at, at + 1, at + 2, at, at + 2, at + 3);
    for (const e of [1, 2]) part.idx.push(at + e, at + e + 3, at + e + 1, at + e + 1, at + e + 3, at + e + 4);
    part.idx.push(at + 4, at + 7, at + 5, at + 5, at + 7, at + 6);
    for (let e = -1; q.teeth && e <= 1; e += 2) {
      const g = q.gape == null ? 0.35 : q.gape, t = _hdUnit(_hdAdd(_hdMul(d, Math.cos(g)), _hdMul(s, e * Math.sin(g))));
      handSliver(part, tip, t, n, q.teeth, h * 0.3, 0, handLit(c[3], 0.45), handLit(c[3], 0.45));
    }
  }
  // Anthers out of a spike in flower: thin pale straps standing off its length.
  function anthers(B, at, ax, len, n, col, rnd) {
    for (let i = 0; i < n; i++) {
      const f = handRing(ax, i * 2.39996, 0.7 + 0.6 * rnd());
      handSheet(B.pig, _hdAdd(at, _hdMul(ax, len * (0.1 + 0.85 * (i + 0.5) / n))), f.t, f.n, {
        len: 0.002 + 0.002 * rnd(), wid: 0.0006, rows: 1, cols: 1, profile: () => 1, col: () => handLit(col, 0.6) });
    }
  }

  // ── the heads: each takes the stem's line, the stage and the stem's length ──

  // Sprengel's sedge: loose spikes hanging on thread stalks from the arching
  // stem, each seed sac a round body drawn out into a beak as long as itself,
  // a pale pointed scale beside it; a slender male spike carries the stem on.
  function hang(B, pts, S, rnd) {
    const C = colours(), h = T.h, st = S.head, young = st === 'young', spent = st === 'spent';
    const k = young ? 0.5 : st === 'flower' ? 0.8 : 1, L = h.sac[0] * k, r = h.sac[1] * k;
    const body = spent ? C.husk : st === 'ripe' ? C.ripe : C.sac, wire = handLit(S.tan ? C.tan : C.thread, 0.2);
    const beak = st === 'ripe' ? handMix(C.beak, C.ripe, 0.45) : C.beak, n = h.spikes + (rnd() < 0.5 ? 1 : 0);
    for (let j = 0; j < n; j++) {
      const q = handAlong(pts, 0.44 + 0.41 * j / n + 0.03 * rnd()), az = Math.atan2(q.dir[2], q.dir[0]) + (rnd() - 0.5) * 2.4;
      // The thread leaves the stem upward and falls over; the spike goes on down from it.
      const th = handPath(q.at, _hdUnit(_hdAdd(q.dir, [0, 0.6, 0])), handDir(az, young ? 0.5 : -1.4), young ? 0.01 : 0.024 + 0.03 * rnd(), 5, 0.7);
      const end = handAlong(th, 1), ra = handPath(end.at, end.dir, handDir(az, young ? 0.2 : -1.5), (0.021 + 0.013 * rnd()) * (young ? 0.5 : 1), 3, 1);
      handTube(B.pig, th.concat(ra.slice(1)), 0.00024, 3, wire);
      const np = Math.round((h.sacs[0] + h.sacs[1] * rnd()) * (spent ? 0.3 : young ? 0.6 : 1));
      for (let p = 0; p < np; p++) {
        const g = handAlong(ra, 0.05 + 0.93 * (p + 0.5 * rnd()) / np), f = handRing(g.dir, p * 2.39996 + j, 0.6 + 0.45 * rnd());
        handLathe(B.pig, g.at, f.t, [[0, r * 0.45], [L * 0.14, r], [L * 0.32, r * 0.92], [L * 0.46, r * 0.28], [L, r * 0.09]], 3,
                  (v) => handLit(v < 0.6 ? handMix(body, C.scale, v > 0.4 ? 0.2 : 0) : handMix(beak, spent ? C.husk : C.tip, v > 0.9 ? 0.8 : 0.05), 0.35));
        const s = handRing(g.dir, p * 2.39996 + j + 0.7, 0.75 + 0.3 * rnd());
        handSheet(B.pig, g.at, s.t, s.n, { len: L * 0.55, wid: 0.001, rows: 1, cols: 1, profile: (x) => 1 - 0.92 * x,
                                           col: () => handLit(spent ? C.straw : handMix(C.scale, body, st === 'ripe' ? 0.5 : 0.3), 0.7) });
      }
    }
    const tip = handAlong(pts, 1), ml = young ? 0.009 : 0.016 + 0.008 * rnd();
    handLathe(B.pig, tip.at, tip.dir, handEgg(ml, 0.0012, 4, 0.8, 0.7), 4, () => handLit(S.tan ? C.tan : C.male, 0.4));
    if (st === 'flower') anthers(B, tip.at, tip.dir, ml, 7, C.anther, rnd);
  }

  // The water sedge's and the bottle sedge's: narrow male spikes at the tip,
  // and under them cylinders of seed sacs in ranks, each over a leafy bract.
  // The water sedge's sacs are flat and lie close, green against dark scales;
  // the bottle sedge's are blown up, beaked, and stand out all round.
  function spikes(B, pts, S, rnd, len, leaf) {
    const C = colours(), h = T.h, st = S.head, young = st === 'young', spent = st === 'spent', k = young ? 0.5 : 1;
    const at = (d) => handAlong(pts, 1 - d / Math.max(0.05, len));
    for (let m = 0; m < h.male[0]; m++) {
      const q = at(m ? 0.01 + 0.012 * m : 0), d = m ? handRing(q.dir, m * 2.4 + len * 40, 0.14).t : q.dir;
      const ml = h.male[1] * k * (m ? 0.6 : 1) * (0.8 + 0.4 * rnd());
      handLathe(B.pig, q.at, d, handEgg(ml, h.male[2], 5, 0.7, 0.6), 5,
                (v) => handLit(S.tan ? C.husk : st === 'flower' ? handMix(C.male, C.anther, 0.55) : handMix(C.male, C.straw, 0.25 * Math.round(v * 5) % 2), 0.3));
      if (st === 'flower') anthers(B, q.at, d, ml, 14, C.anther, rnd);
    }
    const sac = spent ? handMix(C.deep, C.husk, 0.8) : st === 'ripe' ? C.ripe : C.sac;
    for (let j = 0; j < h.fem[0]; j++) {
      const q = at(0.012 * h.male[0] + 0.012 + h.gap * k * (j + 0.3 * rnd())), turn = j * 2.39996 + len * 31;
      const d = handRing(q.dir, turn, h.lean * (0.6 + 0.8 * rnd())).t, fl = h.fem[1] * k * (0.75 + 0.45 * rnd());
      // Its bract: a leaf from under the spike; the lowest stands past the head.
      if (!S.dry) leaf(q.at, Math.atan2(d[2], d[0]) + 0.5, 1.2 + 0.2 * rnd(), h.bract * (j === h.fem[0] - 1 ? 1 : 0.4) * (0.7 + 0.5 * rnd()), 0.6);
      const stalk = handPath(q.at, d, _hdUnit(_hdLerp(d, q.dir, 0.4)), h.stalk * (1 + j), 2, 1), e = handAlong(stalk, 1);
      const ax = handPath(e.at, e.dir, _hdUnit(_hdLerp(e.dir, [0, 1, 0], 0.3)), fl, B.n(5, 2), 1);
      handTube(B.pig, stalk.concat(ax.slice(1)), (v) => h.fem[2] * (v < 0.15 ? 0.5 : 1 - 0.5 * v * v), 5,
               handLit(spent ? C.husk : young ? C.sac : st === 'ripe' && !h.flat ? handMix(C.core, C.deep, 0.7) : C.core, 0.2), 2);
      const n = Math.round(fl / h.pitch);
      for (let a = 0; a < h.ranks; a++) {
        for (let i = 0; i < n; i++) {
          if (spent && !h.flat && (i * 7 + a * 3) % 5 < 2) continue;      // some have dropped
          const v = (i + 0.5 * (a % 2)) / n, g = handAlong(ax, v * 0.97), f = handRing(g.dir, a / h.ranks * 6.2832 + v * 1.6 + j, h.sac[2] * (1.2 - 0.4 * v));
          const o = _hdAdd(g.at, _hdMul(f.r, h.fem[2] * 0.8)), L = h.sac[0] * k * (0.9 + 0.2 * rnd()), r = h.sac[1] * k;
          if (h.flat) {
            // A dark scale below, the green sac showing past it.
            handSheet(B.pig, o, f.t, f.n, { len: L, wid: r, rows: 1, cols: 1, profile: (x) => 1 - 0.65 * x,
                                            col: (x) => handLit(x < 0.5 ? (spent ? C.husk : C.core) : st === 'flower' ? handMix(sac, C.straw, 0.5) : sac, 0.3) });
          } else {
            handLathe(B.pig, o, f.t, [[0, r], [L, r * 0.1]], 3,
                      (w) => handLit(w > 0.9 ? handMix(sac, C.deep, st === 'flower' ? 0.1 : 0.85) : handMix(sac, C.deep, st === 'ripe' ? ((i * 5 + a) % 4) * 0.22 : 0), 0.35));
          }
        }
      }
    }
  }

  // Bebb's sedge: at the stem's tip a tight head of small egg-shaped spikes,
  // crowded and overlapping, each rough with the pale tips of its seed sacs.
  function eggs(B, pts, S, rnd) {
    const C = colours(), h = T.h, st = S.head, k = st === 'young' ? 0.55 : 1, tip = handAlong(pts, 1);
    const body = st === 'spent' ? C.husk : st === 'ripe' ? C.ripe : st === 'green' ? C.gold : C.sac;
    const point = st === 'spent' ? C.tan : C.tip, n = h.n[0] + Math.floor(rnd() * h.n[1]), EL = h.egg[0] * k, ER = h.egg[1] * k;
    for (let j = 0; j < n; j++) {
      const f = handRing(tip.dir, j * 2.39996, j === n - 1 ? 0 : 0.45 + 0.25 * rnd()), o = _hdAdd(tip.at, _hdMul(tip.dir, -(n - 1 - j) * EL * 0.3));
      handLathe(B.pig, o, f.t, handEgg(EL, ER, 4, 0.8, 0.7), 5, (v) => handLit(handMix(body, C.husk, 0.3 * (1 - v)), 0.3));
      for (let i = 0; i < 30; i++) {
        const v = (i + 0.5) / 30, s = handRing(f.t, i * 2.39996 + j, 0.4 - 0.3 * v);
        const at = _hdAdd(o, _hdAdd(_hdMul(f.t, EL * v), _hdMul(s.r, ER * 0.85 * Math.pow(Math.sin(3.1416 * Math.pow(v, 0.8)), 0.7))));
        handSheet(B.pig, at, s.t, s.n, { len: h.scale[0] * k, wid: h.scale[1] * k, rows: 1, cols: 1, profile: (x) => 1 - 0.93 * x,
                                         col: (x) => handLit(handMix(handMix(body, C.husk, 0.2), point, x), 0.4) });
      }
    }
  }

  // A rush's flower at `at` along `ax`: six pointed tepals round a capsule.
  // `what`: 'bud' (shut), 'open' (a star, six anthers, three pink threads) or
  // 'pod' (the capsule filling it).
  function floret(B, at, ax, what, S, rnd) {
    const C = colours(), h = T.h, L = h.pod[0], r = h.pod[1], spin = rnd() * 6.283, st = S.head;
    const fresh = st === 'young' || st === 'flower' || st === 'green', mid = st === 'spent' ? C.husk : fresh ? C.mid0 : C.mid;
    const edge = st === 'spent' ? C.tan : fresh ? C.edge0 : C.edge, lean = what === 'open' ? 1.05 : what === 'bud' ? 0.08 : h.gape;
    for (let k = 0; k < 6; k++) {
      const f = handRing(ax, spin + k * 1.0472, lean + (k % 2) * 0.1);
      handSheet(B.pig, _hdAdd(at, _hdMul(f.r, r * 0.45)), f.t, f.n, {
        len: h.tepal * (k % 2 ? 0.92 : 1), wid: r * 1.5, rows: 1, cols: 2, profile: (x) => 1 - 0.9 * x * x, cup: 0.5,
        col: (x, u) => handLit(handMix(mid, edge, Math.abs(u)), 0.4) });
    }
    if (what === 'bud') return;
    if (what === 'open') {
      handLathe(B.pig, at, ax, [[0, r * 0.4], [L * 0.25, r * 0.6], [L * 0.5, 0]], 3, () => handLit(C.young, 0.3));
      for (let k = 0; k < 6; k++) {
        const f = handRing(ax, spin + k * 1.0472 + 0.52, 0.55);
        handSheet(B.pig, at, f.t, f.n, { len: 0.002, wid: 0.0006, rows: 1, cols: 1, profile: () => 1, col: () => handLit(C.anther, 0.5) });
      }
      for (let k = 0; k < 3; k++) {
        const f = handRing(ax, spin + k * 2.0944, 0.7);
        handSheet(B.pig, _hdAdd(at, _hdMul(ax, L * 0.4)), f.t, f.n, { len: 0.0032, wid: 0.0006, rows: 3, cols: 1, profile: () => 1, bend: [0, 0.9],
                                                                      twist: (x) => 4 * x, col: () => handLit(C.pink, 0.7) });
      }
      return;
    }
    const pod = st === 'spent' ? handMix(C.pod, C.husk, 0.5) : fresh ? C.young : C.pod;
    // Blunt where the kind's is: the outline stops at more than half its width, then shuts.
    handLathe(B.pig, at, ax, h.blunt ? [[0, r * 0.55], [L * 0.22, r], [L * 0.78, r], [L * 0.95, r * 0.62], [L, 0]]
      : [[0, r * 0.5], [L * 0.3, r], [L * 0.65, r * 0.9], [L * 0.9, r * 0.35], [L, 0]], 4,
              (v) => handLit(handMix(pod, C.seam, v > 0.8 ? 0.6 : 0.15 * v), 0.3));
  }
  // A branch of a rush's head from `at` heading `d`: a flower at its end and
  // one or two beside it on stalks of their own. `mix(i)`: what flower `i` is.
  function sprig(B, at, d, len, S, rnd, i, mix) {
    const C = colours(), wire = handLit(S.tan ? C.tan : C.twig, 0.2);
    const pts = handPath(at, d, _hdUnit(_hdLerp(d, [0, 1, 0], 0.25)), len, 3, 1), end = handAlong(pts, 1);
    handTube(B.pig, pts, 0.00028, 3, wire);
    floret(B, end.at, end.dir, mix(i), S, rnd);
    const more = len > 0.012 ? 1 + (rnd() < 0.6 ? 1 : 0) : rnd() < 0.5 ? 1 : 0;
    for (let s = 0; s < more; s++) {
      const q = handAlong(pts, 0.5 + 0.3 * s + 0.1 * rnd()), f = handRing(q.dir, s * 2.6 + i, T.h.open * (0.8 + 0.5 * rnd()));
      const e = _hdAdd(q.at, _hdMul(f.t, 0.003 + 0.004 * rnd()));
      handTube(B.pig, [q.at, e], 0.00022, 3, wire);
      floret(B, e, f.t, mix(i + s + 1), S, rnd);
    }
  }
  const MIX = {
    young: () => 'bud',
    flower: (i) => (T.h.star ? ['open', 'open', 'bud', 'open', 'pod', 'bud', 'open'][i % 7] : 'pod'),
    green: (i) => (T.h.star && i % 5 === 0 ? 'open' : 'pod'),
    ripe: () => 'pod', spent: () => 'pod',
  };
  // The wire rush: a loose tuft from the side of the round stem, which goes on
  // past it as a pointed bract; each flower apart on its own branch.
  function side(B, pts, S, rnd) {
    const h = T.h, node = handAlong(pts, h.at + 0.08 * rnd()), az = rnd() * 6.283, n = h.n[0] + Math.floor(rnd() * h.n[1]);
    for (let b = 0; b < n; b++) {
      const far = (b + 0.5) / n, f = handRing(node.dir, az + (rnd() - 0.5) * 1.5, 0.15 + 0.85 * far);
      sprig(B, node.at, f.t, h.len[0] + (h.len[1] - h.len[0]) * far * (0.6 + 0.4 * rnd()), S, rnd, b * 3, MIX[S.head]);
    }
  }
  // The big-head rush: at the stem's tip a few branches of unequal length,
  // every capsule apart on its own; a thread of a bract beside them.
  function few(B, pts, S, rnd) {
    const C = colours(), h = T.h, tip = handAlong(pts, 1), n = h.n[0] + Math.floor(rnd() * h.n[1]);
    handTube(B.pig, handPath(tip.at, handRing(tip.dir, rnd() * 6, 0.25).t, tip.dir, 0.012 + 0.02 * rnd(), 2, 1), (k) => 0.0003 * (1 - 0.7 * k), 3,
             handLit(S.tan ? C.tan : C.twig, 0.2));
    for (let b = 0; b < n; b++) {
      const f = handRing(tip.dir, b * 2.39996, b ? 0.1 + 0.3 * rnd() : 0.04);
      sprig(B, tip.at, f.t, 0.003 + 0.016 * rnd(), S, rnd, b * 3, MIX[S.head]);
    }
  }

  // The cotton-grass: spikelets on thin stalks from between dark-footed
  // bracts; dark and upright in flower, then each a nodding tuft of white
  // cotton: a white body with silk standing off it.
  function cotton(B, pts, S, rnd) {
    const C = colours(), h = T.h, st = S.head, tip = handAlong(pts, 1), n = h.n[0] + Math.floor(rnd() * h.n[1]);
    const nod = st === 'ripe' || st === 'spent' ? 1 : st === 'green' ? 0.7 : st === 'flower' ? 0.25 : 0;
    const size = st === 'ripe' ? 1 : st === 'green' ? 0.75 : st === 'spent' ? 0.4 : 0, wire = handLit(S.tan ? C.tan : C.twig, 0.2);
    for (let b = 0; b < 2; b++) {
      const f = handRing(tip.dir, b * 2.6 + 1, 0.25 + 0.5 * b);
      handSheet(B.pig, tip.at, f.t, f.n, { len: b ? 0.014 : 0.03, wid: 0.003, rows: 2, cols: 1, profile: (x) => 1 - 0.9 * x, cup: 0.6,
                                           col: (x) => handLit(handMix(C.bract, S.tan ? C.tan : C.twig, Math.min(1, x * 1.6)), 0.3) });
    }
    for (let j = 0; j < n; j++) {
      const d0 = handRing(tip.dir, j * 2.39996 + rnd(), 0.3 + 0.45 * rnd()).t, az = Math.atan2(d0[2], d0[0]);
      const sp = handPath(tip.at, d0, handDir(az, 0.9 - 2.3 * nod), (h.stalk[0] + (h.stalk[1] - h.stalk[0]) * rnd()) * (0.45 + 0.55 * nod), 5, 1.3);
      handTube(B.pig, sp, 0.0003, 3, wire);
      const e = handAlong(sp, 1);
      if (!size) {
        // In flower: a narrow dark spikelet, its scales pale at their edges.
        handLathe(B.pig, e.at, e.dir, handEgg(h.spikelet[0], h.spikelet[1], 5, 0.7, 0.75), 5,
                  (v) => handLit(handMix(C.scale, C.pale, Math.round(v * 5) % 2 ? 0.55 : 0.05), 0.3));
        if (st === 'flower') anthers(B, e.at, e.dir, h.spikelet[0], 8, C.anther, rnd);
        continue;
      }
      if (st === 'spent' && j % 2) continue;                              // the wind has had these
      const Lc = h.tuft[0] * size * (0.85 + 0.3 * rnd()), Rc = h.tuft[1] * Math.sqrt(size);
      for (let s = 0; s < 4; s++) {
        const f = handRing(e.dir, s * 1.571 + j, 0.45);
        handSheet(B.pig, e.at, f.t, f.n, { len: 0.006, wid: 0.003, rows: 1, cols: 1, profile: (x) => 1 - 0.8 * x, col: () => handLit(S.tan ? C.husk : C.scale, 0.3) });
      }
      // A slim white heart, and round it the silk: an inner ring of cards lying
      // close and an outer one that stands off and curls back in, so the brush
      // is widest two thirds of the way along and ragged at its end.
      if (st !== 'spent') {
        handLathe(B.pig, e.at, e.dir, [[0.003, 0.0012], [Lc * 0.35, Rc * 0.4], [Lc * 0.7, Rc * 0.36], [Lc * 0.9, 0]], 5, () => handLit(C.cotton, 0.9));
      }
      for (let c = 0, nc = st === 'ripe' ? 16 : st === 'green' ? 12 : 6; c < nc; c++) {
        const inner = c % 2, f = handRing(e.dir, c * 2.39996 + j, inner ? 0.12 + 0.12 * rnd() : 0.36 + 0.2 * rnd());
        handSheet(B.fuzz, _hdAdd(e.at, _hdMul(e.dir, 0.003)), f.t, f.n, {
          len: Lc * (inner ? 1 + 0.15 * rnd() : 0.8 + 0.2 * rnd()), wid: Rc * (inner ? 1.3 : 1.7), rows: 3, cols: 1,
          profile: (x) => 0.25 + 0.75 * Math.min(1, x / 0.4), bend: inner ? [0, 0.1] : [-0.05, 0.45],
          uv: handRun(HAND_SILK, 0.5, rnd()), col: () => handLit(C.cotton, 0.95) });
      }
    }
  }
  const HEADS = { hang: hang, spikes: spikes, eggs: eggs, side: side, few: few, cotton: cotton };

  // What the stems carry by stage (`head`: '' none, 'young', 'flower', 'green'
  // with the fruit filling, 'ripe', 'spent'), the share of their height they
  // have reached (`up`), and whether they are dead and tan (`tan`) and the
  // leaves with them (`dry`).
  const STAGES = {
    leaf:   { head: '', up: 0 },
    bud:    { head: 'young', up: 0.7 },
    flower: { head: 'flower', up: 1 },
    late:   { head: 'green', up: 1 },
    seed:   { head: 'ripe', up: 1 },
    rest:   { head: 'spent', up: 1, tan: true },
    dry:    { head: 'spent', up: 1, tan: true, dry: true },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = (T.stages || STAGES)[o.stage] || STAGES.leaf, C = colours(), tussock = T.form === 'tussock';
    const U = tussock ? Math.min(H, 1.15 * W) : H, R0 = Math.min(0.05, W * 0.1);
    // One leaf from `foot` toward `az`; `t` is 0 in the middle of the plant and
    // 1 at its edge. A folded blade, or a rush's round one. `len` and `wide`
    // where the caller says (a bract).
    // How far a leaf from `foot` may run toward `az` before it passes the
    // plant's own width (LIM of it from the middle: 0.5 is its edge).
    const room = (foot, az) => {
      const dx = Math.cos(az), dz = Math.sin(az), fd = foot[0] * dx + foot[2] * dz;
      return Math.sqrt(Math.max(0, fd * fd + LIM * LIM * W * W - foot[0] * foot[0] - foot[2] * foot[2])) - fd;
    };
    const leaf = (foot, az, el, len, wide, arch, waist) => {
      // A plant stands inside its own width: a leaf that would pass it is stood
      // up, arched less and shortened, a little of each until it fits.
      for (let k = 0, most = room(foot, az); k < 9; k++) {
        let run = 0;
        for (let i = 0; i < 6; i++) run += Math.cos(el - arch * Math.pow((i + 0.5) / 6, T.round ? 1.6 : 2.2)) / 6;
        if (run * len <= most) break;
        if (k < 8) { el += (1.5 - el) * 0.25; arch *= 0.88; len *= 0.95; } else len = most / run;
      }
      const sh = 0.8 + 0.28 * rnd(), tip = T.tip;
      const tint = (x) => {
        const v = sh * (0.84 + 0.22 * x), q = tip ? Math.max(0, (x - 0.7) / 0.3) : 0;
        return tip ? [v * (0.97 + (tip[0] - 0.97) * q), v * (1 + (tip[1] - 1) * q), v * (0.9 + (tip[2] - 0.9) * q)] : [v * 0.97, v, v * 0.9];
      };
      if (T.round) {
        handTube(B.leaf, handPath(foot, handDir(az, el), handDir(az, el - arch), len, B.n(5, 2), 1.6), (k) => T.wid * 0.5 * (1 - 0.65 * k), B.n(4, 3), tint, 1.5);
      } else blade(B, B.leaf, foot, az, el, len, T.wid * (wide || 1), arch, tint, rnd, waist);
    };
    const grown = (foot, az, t) => {
      const el = T.el[0] + (T.el[1] - T.el[0]) * t + (rnd() - 0.5) * 0.16;
      leaf(foot, az, el, U * (T.len[0] + (T.len[1] - T.len[0]) * rnd()) * (S.dry ? 0.9 : 1), 1,
           Math.min(el + 1.0, (T.arch[0] + (T.arch[1] - T.arch[0]) * t) * (0.7 + 0.6 * rnd()) * (S.dry ? 1.3 : 1)));
    };
    // A flowering stem from `foot` to `tip`, and its head.
    const stem = (foot, tip, flowers) => {
      const pts = arc(foot, tip, T.rise, B.n(T.rise > 1 ? 14 : 8, 3)), tan = S.tan && (!T.round || T.turns);
      if (T.wand && B.whole()) T.wand(B, pts, S, rnd, flowers);
      // A rush's stem is drawn out to a point; a sedge's only thins.
      else handTube(tan ? B.pig : B.leaf, pts, (k) => T.rad * (!T.round ? 1 - 0.5 * k : k < 0.7 ? 1 - 0.3 * k : 0.79 * (1 - 0.9 * Math.pow((k - 0.7) / 0.3, 2))),
                    B.n(T.sides, 3), tan ? handLit(C.straw, 0.15) : [0.82, 0.86, 0.76], T.round ? 2 : 0);
      const cl = flowers && T.culm, nl = cl ? B.n(cl.n, Math.ceil(cl.n / 2)) : 0, spin = cl ? rnd() * 6.283 : 0;
      for (let j = 0; j < nl; j++) {
        const k = nl > 1 ? j / (nl - 1) : 0, q = handAlong(pts, cl.from + (cl.to - cl.from) * k);
        leaf(q.at, spin + j * 2.0944 + (rnd() - 0.5) * 0.6, Math.asin(Math.max(-1, Math.min(1, q.dir[1]))) - (cl.out || 0.4) * (0.7 + 0.6 * rnd()),
             H * (cl.len[0] + (cl.len[1] - cl.len[0]) * k) * (0.8 + 0.4 * rnd()), cl.wide || 1, (cl.arch || 0.9) * (0.6 + 0.8 * rnd()) * (S.dry ? 1.3 : 1), cl.waist);
      }
      if (T.col.sheath && B.whole()) {
        handTube(B.pig, [foot, _hdAdd(foot, [0, 0.02 + 0.02 * rnd(), 0])], T.rad * 1.25, 5, handLit(C.sheath, 0.15));
      }
      if (flowers && S.head && B.whole()) {
        (typeof T.head === 'function' ? T.head : HEADS[T.head])(B, pts, S, rnd, tip[1], (at, az, el, len, wide, arch) => leaf(at, az, el, len * U, wide, arch == null ? 0.5 : arch));
      } else if (flowers && S.head && T.shade) T.shade(B, pts, S);
    };
    const stems = B.n(o.v ? T.stems[1] : T.stems[0], T.stems[2]), up = T.round ? 1 : S.up;
    const high = (t) => H * (T.top[0] + (T.top[1] - T.top[0]) * t) * (tussock ? 0.93 + 0.1 * rnd() : 1) * up;
    // Last year's blades, straw, lying round the foot.
    const old = (foot, az) => {
      const el = 0.5 + 0.5 * rnd();
      blade(B, B.pig, foot, az + rnd() * 1.2, el, Math.min(U * T.len[0] * (0.3 + 0.35 * rnd()), room(foot, az + 0.6) * 0.8), T.round ? 0.0012 : T.wid * 0.8, 1,
            () => handLit(handMix(C.straw, C.tan, rnd()), 0.35), rnd);
    };
    if (tussock) {
      const nb = B.n(T.blades[0], T.blades[1]);
      for (let i = 0; i < nb; i++) {
        const t = Math.sqrt((i + 0.5) / nb), az = i * 2.39996 + rnd() * 0.7;
        grown([Math.cos(az) * R0 * t, 0.004, Math.sin(az) * R0 * t], az, t);
      }
      for (let i = 0; i < B.n(T.thatch || 0, 0); i++) { const az = i * 2.39996 + 0.4; old([Math.cos(az) * R0, 0.006, Math.sin(az) * R0], az); }
      // The stems, each to where its head stands: spread over the plant, the middle ones the tallest.
      for (let i = 0; up && i < stems; i++) {
        const t = Math.sqrt((i + 0.5) / stems), az = i * 2.39996 + 0.8 + rnd() * 0.5, r = W * (T.reach[0] + (T.reach[1] - T.reach[0]) * t);
        stem([Math.cos(az) * R0 * 0.5, 0, Math.sin(az) * R0 * 0.5], [Math.cos(az) * r, high(t), Math.sin(az) * r], true);
      }
      return;
    }
    const ns = B.n(T.shoots[0], T.shoots[1]), R = W * 0.4, per = B.n(T.per, Math.ceil(T.per / 2));
    for (let i = 0; i < ns; i++) {
      let foot;
      if (T.rows) {
        // Along a creeping root: the stems come up in lines.
        const l = i % T.rows, ca = l * 2.39996, cr = R * 0.5 * Math.sqrt((l + 0.5) / T.rows), da = l * 1.94 + 0.4;
        const s = (2 * (Math.floor(i / T.rows) + 0.6 * rnd()) / Math.ceil(ns / T.rows) - 1) * Math.sqrt(R * R - cr * cr) * 0.95, w = (rnd() - 0.5) * 0.016;
        foot = [Math.cos(ca) * cr + Math.cos(da) * s - Math.sin(da) * w, 0, Math.sin(ca) * cr + Math.sin(da) * s + Math.cos(da) * w];
      } else {
        const t = Math.sqrt((i + 0.5) / ns), az = i * 2.39996 + rnd() * 0.9;
        foot = [Math.cos(az) * R * t, 0, Math.sin(az) * R * t];
      }
      // Its leaves sheathe one another into a short column and part from it one above another.
      if (!T.round && B.whole()) {
        handTube(B.leaf, [foot, [foot[0], U * 0.07, foot[2]], [foot[0], U * 0.14, foot[2]]], (k) => T.wid * (0.5 - 0.25 * k), 5, [0.7, 0.74, 0.62]);
      }
      for (let j = 0; j < per; j++) {
        const az = j * 2.39996 + rnd() * 6.283;
        grown([foot[0] + Math.cos(az) * 0.006, 0.004 + (T.round ? 0 : U * 0.12 * j / per), foot[2] + Math.sin(az) * 0.006], az, rnd());
      }
      if (i < B.n(T.thatch || 0, 0)) old([foot[0], 0.006, foot[2]], i * 2.39996);
      // The flowering stems evenly among the rest.
      const flowers = Math.floor((i + 1) * stems / ns) > Math.floor(i * stems / ns);
      if (!(T.round || (flowers && up))) continue;
      // Leaning a little, and more often out of the stand than into it.
      const az = Math.atan2(foot[2], foot[0]) + (rnd() - 0.5) * 3, y = high(rnd()) * (flowers || !T.round ? 1 : 0.75 + 0.25 * rnd()), out = y * T.lean * rnd();
      stem(foot, [foot[0] + Math.cos(az) * out, y, foot[2] + Math.sin(az) * out], flowers);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 7);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'bud';
    if (ph < 0.75) return 'flower';
    if (ph <= 1) return 'late';
    // In seed through its recorded months of fruit (two months, where none is
    // recorded); then at rest, the seed shed, until the frost dries it.
    const f = p.fruit_start ? handPhase(month, p.fruit_start, p.fruit_end || p.fruit_start) : (ph - 1.5) / 2;
    return f >= 0 && f <= 1 ? 'seed' : 'rest';
  }

  // The model a row makes. `say`: what else its model says of itself (15j-byhand.js: `skin`, `rises`).
  function model(key, row) {
    return Object.assign({
      key: key, variants: 2, leaf: row.green, stage: row.stage || stage,
      build: (B, o) => { T = row; (row.build || build)(B, o); },
      rises: { leaf: true, bud: true },
      // Blades a millimetre or two wide: its far pictures are taken finer (15ia-handcards.js, V4.56).
      card: { texel: 0.0025 },
    }, row.say);
  }
  for (const key in KINDS) {
    HAND_MODELS[key] = model(key, KINDS[key]);
  }
  // For their kin's chunks (V4.88), each a closed function of its own. `T` is the row of what is
  // being built: read it inside a head, not before.
  globalThis.handSedge = {
    get T() { return T; }, LIM: LIM,
    model: model, build: build, stage: stage, STAGES: STAGES, HEADS: HEADS,
    colours: colours, blade: blade, arc: arc, sac: sac, anthers: anthers, floret: floret, sprig: sprig, MIX: MIX,
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();
