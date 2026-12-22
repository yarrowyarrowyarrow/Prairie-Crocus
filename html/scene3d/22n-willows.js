// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The willows' catkin twig, made by hand: the Pussy Willow (V4.59, F369) ──
//
// *Salix discolor*. The owner, on the reference page, 21 December 2026:
// *"This one is unqiue in that it has buds that progressively open then turn
// into green fruit/seed heads. The white buds are the most distinct part of
// the pussy willow which i selected the colours for as a flower."*
// A willow is male or female, plant by plant. Asked which to draw, the owner
// answered, 22 December 2026: *"get both sexes made and mix them"*. So the
// model names two kinds, and a plant in a yard is one or the other by where
// it stands (22k-woodyparts.js woodyKindOf).
//
// The shrub itself is the body the app grows for it (03d-woody.js). This is
// the one part its model sets on that body's twig ends (22k-woodyparts.js),
// through its year: **a length of last year's twig with a catkin at every
// bud**, lying along the body's own twig and ending where it ends. Built on
// 15j-byhand.js's pen, from the photographs the owner picked (iNaturalist
// photo ids):
//
//   * **in bud** (49108731, 245558131): the catkins come before the leaves.
//     Each is a silver-white furry oval a centimetre to a centimetre and a
//     half long, sitting out of a dark bud scale that stays as a cup round
//     its foot, close against the twig and pointing along it; one at every
//     bud, turn and turn about round the twig, eight to ten on its last
//     quarter metre. The twig is slender and yellow-brown to red-brown, and
//     its last buds are small leaf buds;
//   * **a male's in flower** (63688620, the cluster photograph): two to four
//     centimetres long and standing off the twig, a brush of pale threads
//     each ending in a yellow anther, round a core that is still silver at
//     its tip; silver ones not yet open on the same twig. It drops when it
//     is spent;
//   * **a female's in flower** (372421342, 197480442): a grey-green cylinder
//     lengthening to three or four centimetres, its fur set all over with
//     small pale green flasks, each ending in a yellow-green stigma, dark
//     tips of scales between them; silver ones on the same twig;
//   * **a female's in seed** (499068171, the colour the owner clicked for
//     fruit): four to six centimetres long on a short stalk with two or three
//     small leaves, rows of narrow green flask-shaped seed cases standing out
//     all round a woolly axis, among the young leaves (387166551, 672623985);
//   * **asleep** (the scales in 49108731 and 245558131): from leaf fall until
//     it flowers each of those buds is shut in its one dark scale.
//
// **Through the year**, from the months recorded for it (flowering March to
// April; no fruit months, nothing held), by woodyYear: silver buds in its
// first month of flower; in its last the catkins open, two in three of them,
// among silver ones; the month after, a female carries green seed heads
// among the young leaves, and a male carries nothing; in full leaf neither
// carries anything; and from leaf fall the buds are asleep on the bare
// twigs. "Progressively" is two states on one twig in one month: the view
// has twelve pictures a year.
//
// Kin are rows of KINDS (Bebb's, the Basket and the Sandbar Willow): each
// number that could differ is in the table, where a catkin sits and how it
// stands by stage among them.
//
// Estimates, stated (P9): how many buds a quarter metre of twig carries (8
// to 10; nine or ten on some 30 cm in 49108731), the share open in the last
// month of flower, that a catkin opens from its foot toward its tip, how
// many stamens and flasks a catkin holds (far fewer are drawn than it has),
// how many catkins of a twig set seed, a sleeping bud's size (no photograph
// here shows one shut), the share of the shrub's twig ends that carry a twig
// of catkins, an even share of male and female plants, and every colour,
// read off the photographs by eye and by the owner's clicks (a white clicked
// in shade is a grey: the buds are silver-white). The catalogue's flower
// colour is not changed. Three things are drawn otherwise than they are,
// each for a reason given where it is done: in seed, the heads stand along
// the foot of a leafy shoot and their own twig is left out (build); asleep,
// only the buds of a twig's last decimetre are drawn (build); and the white
// cotton the seed cases let go is not drawn at all. Nothing records a
// plant's sex, and nothing is added to record it.

(function () {
  // What differs between the willows, each read off its own photographs.
  // twig: the narrowest the body's own twigs are drawn (m). len, wid: the box
  // the part is built in. wood: the part's own twig, its radius at its foot
  // and at its tip; red: by variant, how far from yellow-brown to red-brown
  // it is. nodes: catkins along it, by variant, from `from` to `to` of its
  // length, each `turn` radians round it from the last. bud: a silver bud's
  // length and radius; cup: the share of it its scale covers; hairs: the hairs
  // standing off it (the nearest only). lean: by stage, radians a catkin
  // stands off the twig. open: by variant, the share of a twig's catkins open
  // in its last month of flower. male, female: an open catkin's shortest and
  // longest; core: its radius without its stamens or flasks; stamens, stamen:
  // how many are drawn and how long; pistils, pistil: the same of a female's
  // flasks in flower. heads: by variant, how many of a twig's catkins set
  // seed; span: the share of the twig's length they stand along; head: a seed
  // head's shortest and longest; flasks, flask: its seed cases, and one's
  // length and radius; stalk: its own stalk. rest: a bud asleep in winter, its
  // length and radius; tips: the share of the twig's length, from its tip,
  // that is drawn then (build, below). frame: by stage, how far from the twig
  // the part's picture reaches at the least (framed, below). sit: by stage,
  // the share of the shrub's twig ends that carry one, how many at the most,
  // and how far back from the twig's end its foot is, in its own lengths (1
  // lays it along the twig, ending where the twig ends; more, and it starts
  // where the twig starts).
  const KINDS = {
    'salix discolor': {
      twig: 0.007, len: 0.25, wid: 0.25, tips: 0.4, frame: { rest: 0.03, bud: 0.125, flower: 0.125 },
      wood: [0.0016, 0.001], red: [0.15, 0.6, 0.35], nodes: [9, 8, 10], from: 0.05, to: 0.92, turn: 2.5133,
      rest: [0.008, 0.0021], bud: [0.0145, 0.0036], cup: 0.3, hairs: 30, lean: { bud: 0.4, flower: 0.95, green: 1.2 },
      open: [0.67, 0.75, 0.6], male: [0.024, 0.036], female: [0.026, 0.04], core: 0.0034,
      stamens: 110, stamen: 0.0062, pistils: 90, pistil: 0.003,
      heads: [5, 4, 5], span: 0.58, head: [0.042, 0.056], flasks: 76, flask: [0.0095, 0.0017], stalk: 0.005,
      sit: { rest: [0.95, 900, 0.4], bud: [0.95, 900, 1], flower: [0.95, 900, 1], green: [0.4, 700, 9] },
      twigA: '#927647', twigB: '#7a5238', scale: '#231712', rim: '#4a2c1e', furFoot: '#96949a', silver: '#e6e6ea',
      filament: '#f2ecc6', anther: '#ecc92e', spent: '#d9cfa6', ovary: '#a6b98a', stigma: '#d2dba2', tip: '#2a231c',
      green: '#8aa544', greenFoot: '#b9c77a', beak: '#6a7d28', wool: '#a9b98a', rachis: '#8a9a5a', bract: '#8fa544',
    },
  };
  let T = KINDS['salix discolor'];             // the kind being built
  let Y0 = 0;                                  // how far along the twig the part's own foot is, metres (build)
  const NAMES = ['twigA', 'twigB', 'scale', 'rim', 'furFoot', 'silver', 'filament', 'anther', 'spent', 'ovary', 'stigma', 'tip',
                 'green', 'greenFoot', 'beak', 'wool', 'rachis', 'bract'];
  // What a plant carries the month after its flowering, by its kind: a
  // female's catkins have set seed, a male's have dropped.
  const AFTER = { female: 'green' };

  function colours() {
    if (!T.C) {
      T.C = {};
      for (const name of NAMES) T.C[name] = handRgb(T[name]);
    }
    return T.C;
  }

  // Where each bud of the twig is, the same for every stage and both builds
  // (the picture across a yard is of the full one, and the lighter one stands
  // in its place): how far along, which way round, and three numbers of its
  // own that the stages read (which open first, how long, how it stands).
  function layout(o) {
    const rnd = o.rnd, n = T.nodes[o.v % 3], spin = rnd() * 6.283, out = [];
    for (let j = 0; j < n; j++) {
      out.push({ k: T.from + (T.to - T.from) * (j + 0.2 + 0.6 * rnd()) / n, az: spin + j * T.turn + (rnd() - 0.5) * 0.5,
                 a: rnd(), b: rnd(), c: rnd(), seed: 1 + Math.floor(rnd() * 1e6) });
    }
    // Its place among them by `a`: the first so many open.
    for (const nd of out) nd.rank = out.filter((q) => q.a < nd.a).length;
    return out;
  }

  // A catkin's foot on the twig's bark, `k` of the way along it and `az`
  // round it, the way out from the twig there (`lift` turns it toward the
  // sky's side, +z), and its own axis, `lean` radians off the twig.
  function seat(k, az, L, lean, lift) {
    const rr = T.wood[0] + (T.wood[1] - T.wood[0]) * k;
    const r = _hdUnit([Math.sin(az), 0, Math.cos(az) + (lift || 0)]);
    return { at: [r[0] * rr, k * L - Y0, r[2] * rr], r: r,
             t: _hdUnit([r[0] * Math.sin(lean), Math.cos(lean), r[2] * Math.sin(lean)]) };
  }

  // The twig itself, from Y0 to `L` of it: straight, as the body's own twig
  // under it is, thinner toward its tip, and the small leaf buds of its last
  // centimetres.
  function wood(B, o, L) {
    const C = colours(), col = handMix(C.twigA, C.twigB, T.red[o.v % 3]), along = (k) => (Y0 + k * (L - Y0)) / L;
    handTube(B.pig, handPath([0, 0, 0], [0, 1, 0], [0, 1, 0], L - Y0, B.n(5, 1), 1),
             (k) => T.wood[0] + (T.wood[1] - T.wood[0]) * along(k), B.n(6, 3),
             (k) => handLit(handMix(col, C.twigB, 0.35 * along(k)), 0.08), 1.5);
    if (!B.whole()) return;
    for (let i = 0; i < 3; i++) {
      const s = i < 2 ? seat(0.945 + 0.03 * i, 1.3 + i * T.turn, L, 0.3, 0) : { at: [0, L - Y0 - 0.0004, 0], t: [0, 1, 0] };
      handLathe(B.pig, s.at, s.t, handEgg(0.0034, 0.0009, 3, 0.7, 0.8), 5, (k) => handLit(handMix(C.twigB, C.rim, k), 0.08));
    }
  }

  // How wide a catkin `rad` at its widest is, `v` of the way along it: an
  // egg, widest nearer its foot (handEgg's own rule, for what sits ON it).
  const girth = (rad, v, skew, p) => rad * Math.pow(Math.sin(Math.PI * Math.pow(v, skew)), p);

  // A catkin in bud: the silver oval, the dark scale it has come out of as a
  // cup round its foot, and (the nearest only) its fur standing off its edge.
  function pussy(B, at, ax, len, rad, seed) {
    const C = colours();
    handLathe(B.pig, at, ax, handEgg(len, rad, B.n(7, 3), 0.75, 0.62), B.n(8, 5),
              (k, a) => handLit(_hdMul(handMix(C.furFoot, C.silver, Math.min(1, 0.1 + 1.35 * k)), 0.965 + 0.035 * Math.sin(a * 7)), 0.45));
    const cup = [];
    for (const v of (B.whole() ? [0, 0.08, 0.2, T.cup] : [0.02, T.cup])) cup.push([len * v - 0.0003, girth(rad, v, 0.75, 0.62) + 0.00015]);
    handLathe(B.pig, at, ax, cup, B.n(8, 5), (k) => handLit(handMix(C.scale, C.rim, k * k), 0.05));
    if (!B.whole()) return;
    const rnd = mulberry32(seed);
    for (let i = 0; i < T.hairs; i++) {
      const v = T.cup + (0.96 - T.cup) * (i + rnd()) / T.hairs, f = handRing(ax, i * 2.39996 + rnd(), 0.45);
      handSheet(B.pig, _hdAdd(at, _hdAdd(_hdMul(ax, len * v), _hdMul(f.r, girth(rad, v, 0.75, 0.62) * 0.9))), f.t, _hdCross(ax, f.r),
                { len: 0.0012 + 0.0007 * rnd(), wid: 0.0004, rows: 1, cols: 1, profile: (x) => 1 - 0.85 * x,
                  col: () => handLit(C.silver, 0.85) });
    }
  }

  // A bud asleep on the bare twig, from leaf fall until it flowers: one dark
  // scale, close against the twig.
  function asleep(B, at, ax, len, rad) {
    const C = colours();
    handLathe(B.pig, at, ax, handEgg(len, rad, B.n(4, 2), 0.7, 0.75), B.n(6, 4),
              (k) => handLit(handMix(C.scale, C.rim, 0.2 + 0.8 * k), 0.05));
  }

  // An open catkin's outline for the lighter build, blunt at both ends: the
  // kit's egg in three rings comes to a point, and read as a small leaf.
  const blunt = (len, rad) => [[0, rad * 0.45], [len * 0.14, rad * 0.9], [len * 0.58, rad], [len * 0.9, rad * 0.66], [len, 0]];
  // And eight flat points standing off it, `long` each, from `col0` to `col1`
  // at their tips: enough for a brush's or a bristly cylinder's outline.
  function tuft(B, at, ax, len, rad, long, col0, col1, seed) {
    const rnd = mulberry32(seed);
    for (let i = 0; i < 8; i++) {
      const k = 0.12 + 0.8 * (i + rnd()) / 8, f = handRing(ax, i * 2.39996 + rnd(), 1.1);
      handSheet(B.pig, _hdAdd(at, _hdAdd(_hdMul(ax, len * k), _hdMul(f.r, rad * 0.8))), f.t, _hdCross(ax, f.r),
                { len: long, wid: long * 0.3, rows: 1, cols: 1, profile: (x) => 0.5 + 0.5 * x, col: (x) => handLit(handMix(col0, col1, x), 0.6) });
    }
  }

  // A male's catkin, `open` of it in flower from its foot: a puff of pale
  // threads with a yellow anther on each, round a core still silver at its
  // tip. A real one has some hundreds of stamens and the pen draws a hundred
  // or so, which alone were a bare brush you could see the core through
  // (and nothing like the lighter build beside it): so the crowd of them is
  // one pale body half a thread deep, mottled with the anthers' yellow, and
  // the drawn threads stand out of that. The lighter build is that body a
  // little fuller, in the colour the two make together.
  function staminate(B, at, ax, len, open, seed) {
    const C = colours(), rnd = mulberry32(seed), part = Math.min(1, open);
    const crowd = (k, a, deep) => handMix(C.filament, C.anther, deep + 0.2 * Math.sin(a * 5 + k * 23));
    if (!B.whole()) {
      handLathe(B.pig, at, ax, blunt(len * 1.04, T.core + T.stamen * 0.62), 6,
                (k, a) => handLit(k > open + 0.1 ? C.silver : crowd(k, a, 0.36), 0.6));
      tuft(B, at, ax, len * part, T.core + T.stamen * 0.62, T.stamen * 0.6, C.filament, C.anther, seed);
      return;
    }
    handLathe(B.pig, at, ax, handEgg(len, T.core, 6, 0.9, 0.55), 8, (k) => handLit(k > open ? C.silver : C.spent, 0.4));
    handLathe(B.pig, at, ax, blunt(len * part, T.core + T.stamen * 0.5), 8, (k, a) => handLit(crowd(k, a, 0.24), 0.6));
    const n = Math.round(T.stamens * open);
    for (let i = 0; i < n; i++) {
      const k = 0.04 + (open - 0.07) * (i + 0.5) / n, f = handRing(ax, i * 2.39996 + rnd() * 0.6, 1.05 + 0.5 * (rnd() - 0.5));
      const face = i % 2 ? _hdCross(ax, f.r) : f.n, ripe = rnd() < 0.85 ? C.anther : C.spent;
      const e = handSheet(B.pig, _hdAdd(at, _hdAdd(_hdMul(ax, len * k), _hdMul(f.r, girth(T.core, k, 0.9, 0.55) * 0.9))), f.t, face,
                          { len: T.stamen * (0.7 + 0.5 * rnd()), wid: 0.00045, rows: 1, cols: 1, profile: () => 1,
                            col: () => handLit(C.filament, 0.8) });
      handSheet(B.pig, e.at, f.t, face, { len: 0.0018, wid: 0.0014, rows: 1, cols: 1, profile: (x) => 1 - 0.3 * x,
                                         col: () => handLit(ripe, 0.5) });
    }
  }

  // A female's catkin in flower: a grey-green cylinder of fur set all over
  // with small flasks, a pale stigma on each and the dark tip of a scale under
  // every third. The lighter build is the cylinder alone.
  function pistillate(B, at, ax, len, seed) {
    const C = colours(), rnd = mulberry32(seed), rc = T.core * 1.1;
    if (!B.whole()) {
      handLathe(B.pig, at, ax, blunt(len, rc + T.pistil * 0.6), 6,
                (k, a) => handLit(handMix(C.ovary, C.stigma, 0.35 + 0.3 * Math.sin(a * 3 + k * 9)), 0.5));
      tuft(B, at, ax, len, rc + T.pistil * 0.6, T.pistil, C.ovary, C.stigma, seed);
      return;
    }
    handLathe(B.pig, at, ax, handEgg(len, rc, 6, 0.95, 0.45), 8, () => handLit(handMix(C.furFoot, C.ovary, 0.6), 0.45));
    for (let i = 0; i < T.pistils; i++) {
      const k = 0.04 + 0.93 * (i + 0.5) / T.pistils, az = i * 2.39996 + rnd() * 0.5;
      const f = handRing(ax, az, 0.95 + 0.4 * (rnd() - 0.5));
      const p = _hdAdd(at, _hdAdd(_hdMul(ax, len * k), _hdMul(f.r, girth(rc, k, 0.95, 0.45) * 0.9)));
      handSheet(B.pig, p, f.t, i % 2 ? _hdCross(ax, f.r) : f.n,
                { len: T.pistil * (0.8 + 0.4 * rnd()), wid: 0.0014, rows: 1, cols: 1, profile: (x) => 1 - 0.7 * x,
                  col: (x) => handLit(handMix(C.ovary, C.stigma, x), 0.5) });
      if (i % 3 === 0) {
        handSheet(B.pig, p, handRing(ax, az, 0.45).t, f.n, { len: 0.0014, wid: 0.001, rows: 1, cols: 1, profile: (x) => 1 - 0.6 * x,
                                                             col: (x) => handLit(handMix(C.ovary, C.tip, 0.3 + 0.7 * x), 0.2) });
      }
    }
  }

  // A female's catkin in seed, from `at` along `dir`: its short stalk and the
  // small leaves on it, a woolly axis arching toward the ground (-z) with its
  // weight, and the seed cases standing out all round it: narrow green flasks,
  // pale at the foot and drawn out to a beak. The lighter build is the mass of
  // them as one green spindle, with four in ten of them as flat points.
  function seedHead(B, at, dir, len, seed) {
    const C = colours(), rnd = mulberry32(seed), whole = B.whole(), sk = T.stalk / (len + T.stalk);
    const ax = handPath(at, dir, _hdUnit(_hdAdd(dir, [0, 0.1, -0.55])), len + T.stalk, B.n(6, 2), 1.2);
    const fat = whole ? T.core * 0.65 : T.flask[0] * 0.42;
    handTube(B.pig, ax, (k) => (k < sk ? 0.0009 : 0.0005 + girth(fat, (k - sk) / (1 - sk), 0.85, 0.5)), B.n(6, 4),
             (k) => handLit(k < sk ? C.rachis : handMix(C.wool, C.green, whole ? 0.45 + 0.25 * Math.sin(k * 50) : 0.8), 0.4));
    if (whole) {
      for (let i = 0; i < 3; i++) {
        const f = handRing(dir, 0.8 + i * 2.2 + rnd(), 0.9 + 0.3 * rnd());
        handSheet(B.pig, _hdAdd(at, _hdMul(dir, T.stalk * (0.3 + 0.2 * i))), f.t, f.n,
                  { len: 0.008 + 0.004 * rnd(), wid: 0.004, rows: 3, cols: 1, profile: handOutline(0.4, 0.2, 1.1, 0.85), bend: [0, -0.4],
                    col: (x) => handLit(handMix(C.bract, C.greenFoot, 0.3 * x), 0.5) });
      }
    }
    const n = whole ? T.flasks : Math.round(T.flasks * 0.4);
    for (let i = 0; i < n; i++) {
      const q = handAlong(ax, sk + (1 - sk) * (0.03 + 0.94 * (i + 0.5) / n));
      const f = handRing(q.dir, i * 2.39996 + rnd() * 0.5, 1.1 + 0.3 * (rnd() - 0.5));
      // The last toward the tip are the youngest, and smaller.
      const long = T.flask[0] * (0.8 + 0.35 * rnd()) * (1 - 0.35 * Math.pow((i + 0.5) / n, 3)), p = _hdAdd(q.at, _hdMul(f.r, 0.001));
      if (whole) {
        handLathe(B.pig, p, f.t, [[0, T.flask[1] * 0.55], [long * 0.26, T.flask[1]], [long, T.flask[1] * 0.12]], 3,
                  (k) => handLit(k < 0.3 ? C.greenFoot : k < 0.8 ? C.green : C.beak, 0.35));
      } else {
        handSheet(B.pig, p, f.t, _hdCross(q.dir, f.r), { len: long, wid: T.flask[1] * 2.2, rows: 1, cols: 1, profile: (x) => 1 - 0.88 * x,
                                                        col: (x) => handLit(handMix(C.green, C.beak, x), 0.35) });
      }
    }
  }

  // A part's picture is framed by how far the part reaches from its own axis
  // (15ia-handcards.js _hdCardBounds), and a twig in bud reaches a centimetre
  // on a length of twenty-five. Framed so, its picture's smaller copies smear
  // every bud along the twig: from a metre the twig was a straw-coloured blade
  // with no bud on it, and from four the crown was beige. One point of no size
  // out at `far` has the picture taken as wide as it is long, and a bud stays
  // a dot across the yard. (A twig of sleeping buds wants the narrow frame: a
  // line a texel wide is lost in a wide one.)
  function framed(B, far) {
    const at = B.pig.pos.length / 3;
    for (let i = 0; i < 3; i++) _hdVert(B.pig, [far, 0, 0], [0, 0, 0, 0], 9, 0);
    B.pig.idx.push(at, at + 1, at + 2);
  }

  // The twig in one stage: `rest`, its buds asleep in their scales; `bud`,
  // every catkin silver; `flower`, the first of them open (a male's or a
  // female's, as the plant is) among silver ones; `green`, a female's seed
  // heads along the foot of the leafy shoot her twig has become. Anything else
  // is the twig and the empty scales.
  //
  // Asleep, only the twig's tip is drawn (`tips` of it, the part's foot that
  // far back from the twig's end): a bare plant's pictures grow with distance
  // so that its catkins are seen across a yard, a picture's smaller copies keep
  // a line a texel wide however thin the twig, and the whole quarter metre on
  // every twig end made the winter crown a dark mop from ten metres.
  function build(B, o) {
    const C = colours(), L = T.len * 0.97, st = o.stage, v = o.v % 3, nodes = layout(o), n = nodes.length;
    const male = o.kind === 'male', opened = Math.round(T.open[v] * n);
    Y0 = st === 'rest' ? L * (1 - T.tips) : 0;
    if (st === 'green' && !male) {
      // In leaf the twig lies along a leafy shoot, which has its own stem: only the seed heads are drawn.
      const h = Math.min(n, T.heads[v]);
      for (let j = 0; j < h; j++) {
        const nd = nodes[j], s = seat(T.span * (0.08 + 0.9 * (j + 0.2 + 0.6 * nd.c) / h), nd.az, L, T.lean.green + 0.35 * (nd.a - 0.5), 0.5);
        seedHead(B, s.at, s.t, T.head[0] + (T.head[1] - T.head[0]) * nd.b, nd.seed);
      }
      return;
    }
    wood(B, o, L);
    if (T.frame[st]) framed(B, T.frame[st]);
    for (const nd of nodes) {
      if (st === 'rest') {
        if (nd.k * L < Y0 + 0.004) continue;
        const s = seat(nd.k, nd.az, L, T.lean.bud * 0.7, 0);
        asleep(B, s.at, s.t, T.rest[0] * (0.8 + 0.4 * nd.b), T.rest[1] * (0.9 + 0.2 * nd.c));
      } else if (st === 'bud' || (st === 'flower' && nd.rank >= opened)) {
        // Still in its fur; in the month the others open it has grown a little.
        const s = seat(nd.k, nd.az, L, T.lean.bud + 0.15 * (nd.c - 0.5) + (st === 'flower' ? 0.12 : 0), 0);
        const big = (st === 'flower' ? 1.12 : 1) * (0.84 + 0.32 * nd.b);
        pussy(B, s.at, s.t, T.bud[0] * big, T.bud[1] * (0.92 + 0.16 * nd.c) * Math.sqrt(big), nd.seed);
      } else if (st === 'flower') {
        const s = seat(nd.k, nd.az, L, T.lean.flower + 0.3 * (nd.c - 0.5), 0), span = male ? T.male : T.female;
        const len = span[0] + (span[1] - span[0]) * nd.b;
        // The first to open are open to their tips; the last only at the foot.
        if (male) staminate(B, s.at, s.t, len, Math.min(1, 0.55 + 0.6 * (1 - nd.rank / Math.max(1, opened))), nd.seed);
        else pistillate(B, s.at, s.t, len, nd.seed);
      } else {
        const s = seat(nd.k, nd.az, L, T.lean.bud, 0);
        handLathe(B.pig, s.at, s.t, [[-0.0003, 0.0006], [0.0012, 0.0013], [0.0026, 0.0011]], B.n(6, 4),
                  (k) => handLit(handMix(C.scale, C.rim, k), 0.05));
      }
    }
  }

  // Its year, from the plant's own months (22k-woodyparts.js woodyYear): in
  // bud in its first month of flower, open in its last (a single month is
  // open), what its kind carries in the month after, and its buds asleep on
  // the bare twigs from leaf fall until then.
  function stage(p, month, kind) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return '';       // nearly gone, it carries none
    const y = woodyYear(p, month);
    if (y.bloom === null) return '';
    if (y.bloom >= 0 && y.bloom <= 1) return y.bloom < 0.5 ? 'bud' : 'flower';
    if (y.bloom > 1 && y.bloom < 2.5) return AFTER[kind] || '';
    return y.bare ? 'rest' : '';
  }

  for (const key in KINDS) {
    const K = KINDS[key];
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, twig: K.twig, kinds: ['female', 'male'],
      parts: [{
        name: 'catkins', len: K.len, wid: K.wid, variants: 3, far: 'cross', tile: 128, stage: stage,
        alike: ['rest', 'bud'],            // asleep and in bud a male's twig is a female's: built and pictured once
        sit: { share: (s) => (K.sit[s] || K.sit.bud)[0], most: (s) => (K.sit[s] || K.sit.bud)[1], how: 'along',
               back: (s) => (K.sit[s] || K.sit.bud)[2] },
        build: (B, o) => { T = K; build(B, o); },
      }],
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, KINDS: KINDS };
})();
