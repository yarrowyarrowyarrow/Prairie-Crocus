// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The cherries' raceme, made by hand: the Chokecherry (V4.57, F369) ───────
//
// *Prunus virginiana*. The owner, on the reference page, 21 December 2026:
// *"The flowers appear in large dense clusters. The berries are also in
// clusters but more sparse. Fruit develops from green to red to black. The
// berries are shiny rather than matte black so this should be reflected."*
//
// The shrub itself is the body the app grows for it (03d-woody.js). This is
// the one part its model sets on that body's shoot ends (22k-woodyparts.js),
// through its year: **a raceme**, the same axis from blossom to dried fruit.
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **in blossom** (76751529, 503698506, 503699005): a dense cylinder about
//     as long as a leaf and 2 to 3 cm through, some forty flowers standing all
//     round one green axis on stalks of their own, the last of them at the
//     tip still shut as round cream buds (it opens from the foot). It ends a
//     short leafy shoot and carries on the way the shoot runs, upright, level
//     or arching, with a small leaf or two at its foot;
//   * **one flower** (208731123): a centimetre across; five white petals,
//     each nearly round on a narrow foot, a little cupped; a gold cup in the
//     middle (the owner clicked its colour) with the green pistil in it; a
//     brush of white stamens with pale yellow heads round the rim;
//   * **in fruit** (146282565, 309667527, 429186404): the axis hangs, and it
//     and the berries' stalks are red; of forty flowers eight to twenty set
//     fruit, so the string is sparse, each berry clear of the next on its
//     stalk; 8 to 10 mm, round and glossy, a point of light on each. Green,
//     then orange and crimson a few at a time, then black, with red ones
//     still among the black;
//   * **in winter** (332919099): the dried berries, smaller and dull, held in
//     their bunches on the bare twigs.
//
// **Through the year**, from the months recorded for it (flowering May to
// June, fruit August to September, held until November), by woodyYear: in
// blossom; the petals gone and the fruit setting; green fruit with the first
// red in the month before its fruit; ripe; dried and held on the bare twigs.
// The stages a kin may need and the chokecherry's own months never reach
// (`bud`: the raceme shut, the month before flowering on a plant in leaf;
// `green`: a month of green fruit before any turns) are built too.
//
// Kin are rows of KINDS (the Saskatoon, the Pin Cherry, the Round-leaved
// Hawthorn): each number that could differ is in the table.
//
// Estimates, stated (P9): how many flowers a raceme holds (38 to 50; the
// photographs show 35 to 60 and the catalogue records 30), how many set fruit
// (9 to 20), how many dried berries are left (5 to 11), the share of the
// shrub's shoot ends that carry a raceme, and every colour here, read off the
// photographs by eye and by the owner's clicks (a white clicked in shade is a
// grey: the petals are white). The catalogue's flower and fruit colours are
// not changed. A berry's shine is a painted point of light and a pale band of
// sky on its upper side: the scene has no sky for it to reflect.

(function () {
  // What differs between the cherries, each read off its own photographs.
  // len, wid: the box a raceme is built in (m). flowers, berries, held: how
  // many it carries, by variant. buds: the share of the flowers, from the tip,
  // still shut. flower: one flower's width; stalk: its own stalk; bare: the
  // share of the axis below the first flower; arch: radians the axis has
  // turned toward the ground by its tip, by variant. berry: a ripe berry's
  // radius; red: the share of the ripe still red. carry: by stage, the share of
  // the shrub's shoot ends that carry one, and how many at the most (not every
  // raceme sets fruit, and the birds and the wind leave fewer still by winter).
  const KINDS = {
    'prunus virginiana': {
      twig: 0.007, len: 0.095, wid: 0.06,
      flowers: [44, 50, 38], buds: 0.14, flower: 0.012, stalk: 0.011, bare: 0.16, arch: [0.3, 0.5, 0.12],
      berries: [14, 20, 9], held: [8, 11, 5], berry: 0.0045, red: 0.18,
      carry: { bud: [0.5, 700], flower: [0.5, 700], late: [0.5, 700], green: [0.34, 480], turn: [0.34, 480],
               fruit: [0.34, 480], held: [0.2, 260] },
      petal: '#f8f6ef', shade: '#dfe3d2', cup: '#e9bd24', pistil: '#9dba4e', anther: '#efe6a4', green: '#7d9a52', bud: '#eef0d8',
      unripe: '#87a646', pale: '#b7b24c', turning: '#cc5a2c', crimson: '#a5222b', wine: '#5b1422',
      ripe: '#17131b', sky: '#9fb0c8', glint: '#f4f7fb', stalk1: '#8d2c2e', dried: '#1e1817', stalk2: '#4e3c36',
    },
  };
  let T = KINDS['prunus virginiana'];          // the kind being built
  // The stages in which the axis hangs from its shoot; in the others it runs on along it.
  const HANGS = { green: true, turn: true, fruit: true, held: true };

  function colours() {
    if (!T.C) {
      T.C = {};
      for (const name of ['petal', 'shade', 'cup', 'pistil', 'anther', 'green', 'bud', 'unripe', 'pale', 'turning', 'crimson',
                          'wine', 'ripe', 'sky', 'glint', 'stalk1', 'dried', 'stalk2']) T.C[name] = handRgb(T[name]);
    }
    return T.C;
  }

  // A petal's outline: a narrow foot, widest past the middle, a round end
  // (the sheet stops at half its width, which at this size reads as round).
  const ROUND = (x) => (x < 0.55 ? 0.3 + 0.7 * Math.sin(1.5708 * x / 0.55)
    : 0.5 + 0.5 * Math.sqrt(Math.max(0, 1 - Math.pow((x - 0.55) / 0.45, 2))));

  // One open flower at `o` facing along `ax`, `d` across: five round petals
  // with air between them at the foot, the gold cup with the pistil in it,
  // and the stamens standing round its rim. The lighter build is five broad
  // two-triangle petals, warm where they meet.
  function flower(B, o, ax, d, turn) {
    const C = colours(), r = d / 2;
    for (let k = 0; k < 5; k++) {
      // No two petals of a flower lie quite alike.
      const f = handRing(ax, turn + k * 1.2566, 1.2 + 0.13 * Math.sin(turn * 7 + k * 2.1)), tone = k % 2 ? 0.2 : 0;
      handSheet(B.pig, o, f.t, f.n, {
        len: r * B.n(1, 1.08), wid: r * B.n(0.9, 1.12), rows: B.n(3, 1), cols: B.n(2, 1),
        profile: B.whole() ? ROUND : (x) => 0.45 + 0.55 * x, bend: [0.1, -0.12], cup: 0.4,
        col: (x) => handLit(B.whole() ? handMix(C.shade, C.petal, Math.min(1, 0.35 + x * 1.6 - tone * (1 - x)))
          : handMix(C.cup, C.petal, x > 0.5 ? 1 : 0.72), 0.8) });
    }
    if (!B.whole()) return;
    handLathe(B.pig, o, ax, [[0, r * 0.3], [r * 0.06, r * 0.24], [r * 0.12, 0]], 6,
              (k) => handLit(k > 0.75 ? C.pistil : C.cup, 0.9));
    for (let i = 0; i < 6; i++) {
      const f = handRing(ax, turn + i * 2.39996, 0.3 + 0.22 * (i % 3) / 2);
      handTube(B.pig, [_hdAdd(o, _hdMul(f.r, r * 0.22)), _hdAdd(o, _hdAdd(_hdMul(f.r, r * 0.22), _hdMul(f.t, r * 0.5)))],
               r * 0.034, 3, (k) => handLit(k > 0.5 ? C.anther : C.petal, 0.5));
    }
  }

  // A bud still shut, or a fruit just set: a small egg on its stalk's end (in
  // the lighter build a two-triangle card of it).
  function knob(B, o, ax, len, rad, col0, col1) {
    if (!B.whole()) {
      handSheet(B.pig, o, ax, _hdPerp(ax), { len: len, wid: rad * 2, rows: 1, cols: 1, profile: (x) => 0.7 + 0.3 * x,
                                             col: () => handLit(col1, 0.45) });
      return;
    }
    handLathe(B.pig, o, ax, handEgg(len, rad, 4, 1, 0.62), 6, (k) => handLit(k < 0.3 ? col0 : col1, 0.45));
  }

  // The small leaves at a raceme's foot: it ends a leafy shoot.
  function footLeaves(B, ax, rnd) {
    for (let i = 0; i < 2; i++) {
      const q = handAlong(ax, 0.03 + 0.06 * i), f = handRing(q.dir, 1.9 + i * 2.6 + rnd() * 0.5, 0.95);
      handLeaf(B, q.at, f.t, f.n, { len: T.len * (0.3 - 0.05 * i), wid: T.len * 0.15, stalk: 0.003, peak: 0.55, foot: 0.2,
                                    tip: 1.1, rows: 4, cols: 2, droop: 0.35, fold: 0.3, shade: 1.04 });
    }
  }

  // The raceme running on along its shoot: in bud, in blossom, or with the
  // petals gone (`late`). -z is the ground's side, and it arches that way.
  function blossom(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % 3;
    const n = Math.round(T.flowers[v] * (st === 'bud' ? 0.8 : 1));
    // With its petals gone it has begun to hang.
    const len = T.len * (st === 'bud' ? 0.62 : 0.97), arch = st === 'late' ? Math.min(0.55, T.arch[v] + 0.2) : T.arch[v];
    const ax = handPath([0, 0, 0], [0, 1, 0], [0, Math.cos(arch), -Math.sin(arch)], len, B.n(8, 3), 1.3);
    handTube(B.pig, ax, (k) => 0.0009 * (1 - 0.45 * k), B.n(4, 3), handLit(C.green, 0.15));
    footLeaves(B, ax, rnd);
    const spin = rnd() * 6.283, shut = st === 'bud' ? 1 : T.buds;
    for (let j = 0; j < n; j++) {
      const k = T.bare + (0.985 - T.bare) * (j + 0.5) / n, tipward = (j + 0.5) / n;
      const isBud = tipward > 1 - shut;
      const q = handAlong(ax, k), f = handRing(q.dir, spin + j * 2.39996, isBud ? 0.85 : 1.2 + 0.2 * (rnd() - 0.5));
      // A stalk shortens toward the tip, where the flowers are youngest.
      const sl = T.stalk * (isBud ? 0.55 : 1) * (1 - 0.25 * tipward) * (0.9 + 0.2 * rnd());
      const end = _hdAdd(q.at, _hdMul(f.t, sl));
      if (B.whole()) handTube(B.pig, [q.at, end], 0.00038, 3, handLit(C.green, 0.15));
      if (isBud) { knob(B, end, f.t, T.flower * 0.42, T.flower * 0.2, C.green, C.bud); continue; }
      if (st !== 'late') { flower(B, end, f.t, T.flower * (1 - 0.12 * tipward) * (0.94 + 0.12 * rnd()), rnd() * 6.283); continue; }
      // The petals gone: the last flowers open at the tip, a fruit set on two stalks in three below.
      if (tipward > 0.8) flower(B, end, f.t, T.flower * 0.9, rnd() * 6.283);
      else if (j % 3 !== 2) knob(B, end, f.t, T.flower * 0.36, T.flower * 0.15, C.green, C.unripe);
    }
  }

  // A berry at `o`, hanging along `ax`, of radius `r`. `shine` 0 to 1: how
  // much of the sky it shows, as a pale band on the side toward `sun` and a
  // point of light at its middle.
  function berry(B, o, ax, r, col, shine, sun, rnd) {
    const C = colours(), U = _hdPerp(ax), V = _hdCross(ax, U);        // handLathe's own frame
    // The point's cosine, how soft its edge is, how white, and how much of the
    // sky's band: the lighter build has a corner or two to show them with, and
    // a pale corner on a four-sided berry reads as a grey block, so it has less.
    const near = B.whole() ? [0.9, 0.07, 1, 0.11] : [0.72, 0.2, 0.28, 0.04];
    handLathe(B.pig, o, ax, handEgg(r * 2, r, B.n(8, 3), shine ? 1 : 0.8 + 0.4 * rnd(), shine ? 0.52 : 0.62), B.n(12, 4),
              (k, a) => {
                if (!shine) return handLit(col, 0.05);
                const t = 2 * k - 1, s = Math.sqrt(Math.max(0, 1 - t * t));
                const d = _hdDot(_hdAdd(_hdMul(ax, t), _hdAdd(_hdMul(U, Math.cos(a) * s), _hdMul(V, Math.sin(a) * s))), sun);
                const band = handMix(col, C.sky, near[3] * shine * Math.max(0, Math.min(1, (d + 0.15) / 1.1)));
                return handLit(handMix(band, C.glint, shine * near[2] * Math.max(0, Math.min(1, (d - near[0]) / near[1]))), 0.1);
              });
  }

  // The same axis in fruit: it hangs (+y is down, +z the way out from the
  // shrub), sparse, each berry on its own stalk. Green; turning; ripe, with
  // red ones among the black; dried.
  function fruit(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % 3, dry = st === 'held';
    // Before the birds and the wind have had any, a string holds a few more.
    const n = dry ? T.held[v] : st === 'fruit' ? T.berries[v] : Math.min(21, T.berries[v] + 3);
    // A slow curve, out from the shrub and back under its own weight, never a plumb line.
    const lean = 0.1 + 0.22 * rnd(), side = (rnd() - 0.5) * 0.3;
    const ax = handPath([0, 0, 0], [side, 1, lean], [-side, 1, -0.5 * lean], T.len * (0.9 + 0.08 * rnd()), B.n(8, 3), 1);
    const wood = dry ? C.stalk2 : st === 'green' ? C.green : st === 'turn' ? handMix(C.green, C.stalk1, 0.55) : C.stalk1;
    handTube(B.pig, ax, (k) => 0.00075 * (1 - 0.45 * k), B.n(4, 3), handLit(wood, 0.12));
    const sun = _hdUnit([0.25, -0.8, 0.55]), spin = rnd() * 6.283;
    for (let j = 0; j < n; j++) {
      const q = handAlong(ax, 0.13 + 0.75 * (j + 0.15 + 0.7 * rnd()) / n);
      const f = handRing(q.dir, spin + j * 2.39996 + (rnd() - 0.5), 1.0 + 0.35 * rnd());
      const sl = T.stalk * (1.0 + 0.35 * rnd());
      // Its stalk leaves the axis and sags with the berry's weight.
      const sag = _hdUnit(_hdAdd(f.t, [0, 0.7, 0])), sp = handPath(q.at, f.t, sag, sl, 2, 1), end = sp[2];
      if (B.whole()) handTube(B.pig, sp, 0.00036, 3, handLit(wood, 0.12));
      else handSheet(B.pig, q.at, _hdUnit(_hdSub(end, q.at)), f.r, { len: sl, wid: 0.0011, rows: 1, cols: 1,
                                                                   profile: () => 1, col: () => handLit(wood, 0.12) });
      let col = C.dried, r = T.berry * 0.66, shine = 0;
      if (st === 'green') { col = handMix(C.unripe, C.pale, 0.5 * rnd()); r = T.berry * 0.62; shine = 0.45; }
      else if (st === 'turn') {
        const red = rnd() < 0.3;
        col = red ? handMix(C.turning, C.crimson, rnd()) : handMix(C.unripe, C.pale, rnd());
        r = T.berry * (red ? 0.82 : 0.72); shine = 0.6;
      } else if (st === 'fruit') {
        const red = rnd() < T.red;
        col = red ? handMix(C.crimson, C.wine, rnd()) : C.ripe;
        r = T.berry * (red ? 0.9 : 1); shine = 1;
      }
      berry(B, end, sag, r * (0.92 + 0.16 * rnd()), col, shine, sun, rnd);
    }
    // The stalks of flowers that set none, still on the axis (the whole one only).
    if (B.whole() && !dry) {
      for (let j = 0; j < 5; j++) {
        const q = handAlong(ax, 0.22 + 0.7 * rnd()), f = handRing(q.dir, rnd() * 6.283, 1.1);
        handTube(B.pig, [q.at, _hdAdd(q.at, _hdMul(f.t, T.stalk * 0.45))], 0.0003, 3, handLit(wood, 0.12));
      }
    }
  }

  function build(B, o) {
    if (HANGS[o.stage]) fruit(B, o); else blossom(B, o);
  }

  // Its year, from the plant's own months (22k-woodyparts.js woodyYear).
  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return '';       // nearly gone, it carries none
    const y = woodyYear(p, month), within = (x) => x !== null && x >= 0 && x <= 1;
    if (within(y.bloom)) return y.bloom < 1 ? 'flower' : 'late';
    if (within(y.fruit)) return 'fruit';
    if (y.held) return 'held';
    // Between its flowering and its fruit: green, and turning in the month before.
    if (y.bloom !== null && y.bloom > 1 && y.fruit !== null && y.fruit < 0) return y.fruit > -1.5 ? 'turn' : 'green';
    // The month before it flowers, if it is in leaf by then.
    if (y.bloom !== null && y.bloom < 0 && y.bloom > -1.5 && !y.bare) return 'bud';
    return '';
  }

  for (const key in KINDS) {
    const K = KINDS[key];
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, twig: K.twig,
      parts: [{
        name: 'raceme', len: K.len, wid: K.wid, variants: 3, far: 'cross', tile: 128, stage: stage,
        sit: { share: (s) => K.carry[s][0], most: (s) => K.carry[s][1], how: (s) => (HANGS[s] ? 'hang' : 'along'),
               back: (s) => (HANGS[s] ? 0 : 0.08) },
        build: (B, o) => { T = K; build(B, o); },
      }],
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, KINDS: KINDS };
})();
