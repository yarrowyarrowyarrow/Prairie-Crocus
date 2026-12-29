// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The rose family's blossom and berries, made by hand: the Chokecherry ────
//    (V4.57, F369); the Saskatoon Berry, the Pin Cherry and the Round-leaved
//    Hawthorn (V4.62)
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
// **The kin** are rows of KINDS: every number that differs is in the table, and
// where a shape does, the table names it (`form`, `open`, `crown`, `mix`) and a
// small branch builds it. Nothing of the Chokecherry's is touched by them.
//
// **The Saskatoon Berry**, *Amelanchier alnifolia* (the owner ticked *"flower
// habit, flower size, flower count, flower cluster"*), from the photographs the
// owner picked and others beside them:
//   * in blossom (129855499, 381573038, 507075410, Edmonton): a short upright
//     raceme of six to twelve flowers at the end of a leafy shoot, each 2 to
//     2.5 cm across: five straps, narrow at the foot and three times as long as
//     they are wide, set well apart, curving and twisting; a shallow cup, the
//     yellow of brass, with some twenty short stamens crowded in it, their
//     heads small and tan; the pointed grey-green calyx behind;
//   * in fruit (415606419, 307195210, 552933810): it hangs on a pink-red axis
//     and stalks, green, rose-red and dusty blue-purple berries of 1.1 cm at
//     once, each with the calyx kept on its end as a little crown. Green ones
//     are flushed red at that end (41709199), under withered brown crowns;
//   * in winter (595528162): two to four dried black ones a bunch. The
//     catalogue records none held, so no yard shows them until it does.
//
// **The Pin Cherry**, *Prunus pensylvanica*:
//   * in blossom (503052596, Edmonton; 508124159; 8278424): umbels, four to
//     seven flowers on thin green stalks of 1.5 to 2.5 cm from one point in a
//     cup of brown bud scales, on short spurs along the end of a branch, a
//     half-open leaf or two at each; a flower 1.2 to 1.5 cm, its petals like
//     the bowls of spoons, clear of each other, round a small green eye, and
//     fine white stamens as long as they are, a gold head on each. (The owner,
//     of the first build, whose umbels touched all along and whose eyes were
//     brass: *"Bark and flowers need improvement"*, over 284062946, 41619346
//     and 3808757 as well.);
//   * in fruit (85548572, 212167734): cherries of 7 to 8 mm hanging on long
//     stalks from one point, yellow-green, then orange-red, shining, with the
//     light coming through them. No photograph here shows one ripe: its bright
//     red is the catalogue's and an estimate, and so is how many a twig holds.
//
// **The Round-leaved Hawthorn**, *Crataegus chrysocarpa*:
//   * in blossom (509452467, 526455939): a branched, flat-topped cluster 5 cm
//     across, five to twelve flowers of 1.8 cm, their petals broad, cupped,
//     crinkled and overlapping, cream-white; ten stamens with heads cream to
//     pinkish brown; three or four stout styles;
//   * in fruit (424841988): two to six haws of 1.1 cm, orange-red to red (not
//     dark red), each with a big dark withered crown on its end. They stand
//     out on stiff stalks every way and do not hang. Held on the bare twigs to
//     November, darker, as recorded for it.
//
// **The Black Hawthorn**, *Crataegus douglasii* (V5.19):
//   * in blossom (382618488, 276419218; going over, 75847219): domed clusters of
//     eight to fifteen, a flower 1.4 cm, its petals round and flat, pure white,
//     round a yellow-green cup; long white stamens, their heads pinkish;
//   * in fruit (45568354, 354837452, 151641387): three to seven haws of a
//     centimetre **hanging** on red-brown stalks, wine-red, then black under a blue
//     bloom, each with a withered crown. None is held into the winter.
//
// Estimates, stated (P9): how many flowers a raceme holds (38 to 50; the
// photographs show 35 to 60 and the catalogue records 30), how many set fruit
// (9 to 20), how many dried berries are left (5 to 11), the share of the
// shrub's shoot ends that carry a raceme, and every colour here, read off the
// photographs by eye and by the owner's clicks (a white clicked in shade is a
// grey: the petals are white). The catalogue's flower and fruit colours are
// not changed. A berry's shine is a painted point of light and a pale band of
// sky on its upper side: the scene has no sky for it to reflect. The kin's are
// the same, and with them how many umbels a branch's end carries (twelve in
// flower, two or three in fruit), what share of a cluster is still in bud or
// in flower, how many berries of each colour hang together, and the haws'
// colour once held.

(function () {
  // What differs between the cherries, each read off its own photographs.
  // len, wid: the box a raceme is built in (m). flowers, berries, held: how
  // many it carries, by variant. buds: the share of the flowers, from the tip,
  // still shut. flower: one flower's width; stalk: its own stalk; bare: the
  // share of the axis below the first flower; arch: radians the axis has
  // turned toward the ground by its tip, by variant. berry: a ripe berry's
  // radius; red: the share of the ripe still red. carry: by stage, the share of
  // the shrub's shoot ends that carry one, and how many at the most (not every
  // raceme sets fruit, and the birds and the wind leave fewer still by winter);
  // a third, the share in the crown's own pictures where that is another.
  //
  // The kin's own. spread: the share of the crown they are dealt evenly over
  // (22k-woodyparts.js). far: 'plate' where a cluster is flat-topped, so that
  // its picture from a few metres off is one of its side and one from above.
  // form: 'umbel' or 'corymb' where it is no raceme (`cluster`). open: the
  // flower (`bloom`): its petal's outline, width by the flower's radius, how
  // far open (radians), how unlike two of them lie, how it bends and is
  // hollowed, how much darker its edges are (so that one shows against the
  // next); the cup, the calyx [length, width, how far back], the stamens (how
  // many, how long, how far they spread; head: the length and radius of the
  // head on each), the styles; `slight` where a flower is so small and a
  // cluster so many that each is a few dozen triangles (`floret`). shut: a
  // bud's length and radius. rise, reach: how much a flower turns up along its
  // shoot by the tip, and how much of the box the axis takes. last: the share
  // still in flower when the rest have dropped their petals. hang, set: the
  // axis in fruit, and where along it the first berry is and how much of it
  // they take. mix: by variant, the shares green and reddening in its fruit
  // months. crown: the calyx kept on a fruit [length, width, spread]. dust: a
  // waxy bloom in place of a shine; glare, glow: how bright the point of light,
  // and how much light comes through; blush: how red the far end of a green
  // one. round: rings and sides of a berry a metre off. knots: an umbel's
  // flowering points, [how far along the twig, how many flowers, how long a
  // spur], and hung: its umbels in fruit, [how far below the middle of that
  // twig, how far out along it, how many]; sway: how far that twig bows. dome,
  // haws: a corymb's top in flower and in fruit (`cluster`), about: how far its
  // outermost flowers look aside and not up (radians); stands: its fruit
  // does not hang; spur: the twig it brings with it on a bare plant. back: as
  // `sit` has it.
  const KINDS = {
    'prunus virginiana': {
      len: 0.095, wid: 0.06,
      flowers: [44, 50, 38], buds: 0.14, flower: 0.012, stalk: 0.011, bare: 0.16, arch: [0.3, 0.5, 0.12],
      berries: [14, 20, 9], held: [8, 11, 5], berry: 0.0045, red: 0.18,
      carry: { bud: [0.5, 700], flower: [0.5, 700], late: [0.5, 700], green: [0.34, 480], turn: [0.34, 480],
               fruit: [0.34, 480], held: [0.2, 260] },
      petal: '#f8f6ef', shade: '#dfe3d2', cup: '#e9bd24', pistil: '#9dba4e', anther: '#efe6a4', green: '#7d9a52', bud: '#eef0d8',
      unripe: '#87a646', pale: '#b7b24c', turning: '#cc5a2c', crimson: '#a5222b', wine: '#5b1422',
      ripe: '#17131b', sky: '#9fb0c8', glint: '#f4f7fb', stalk1: '#8d2c2e', dried: '#1e1817', stalk2: '#4e3c36',
    },
    'amelanchier alnifolia': {
      len: 0.056, wid: 0.056, spread: 1,
      flowers: [10, 12, 8], buds: 0.1, flower: 0.0235, stalk: 0.0085, bare: 0.2, arch: [0.22, 0.4, 0.08], rise: 0.8, reach: 0.76,
      shut: [0.0075, 0.0021],
      open: { shape: 'strap', wid: 0.31, lean: 1.22, loose: 1.25, bend: [0.22, -0.3], hollow: 0.45, edge: 0.16, cup: 0.23,
              sepal: [0.36, 0.17, 1.85], stamens: 24, stamen: 0.2, spread: [-0.1, 0.6], head: [0.075, 0.038], styles: 0.17 },
      last: 0.1, berries: [9, 8, 7], held: [3, 2, 4], berry: 0.0055, hang: 0.74, set: [0.24, 0.8], round: [4, 5], glare: 0.6,
      mix: [[0, 0.06], [0.04, 0.18], [0.12, 0.32]], crown: [0.8, 0.6, 0.62], dust: 0.62, blush: 0.75,
      carry: { bud: [0.65, 900], flower: [0.65, 900], late: [0.65, 900], green: [0.5, 900], turn: [0.5, 900],
               fruit: [0.5, 900], held: [0.12, 160] },
      petal: '#f7f7f4', shade: '#d3dccb', cup: '#b9ac50', pistil: '#9aac4c', anther: '#c89550', green: '#8fa373', bud: '#e9ecdc',
      unripe: '#93b062', pale: '#c3c58e', turning: '#cc4f62', crimson: '#a92846', wine: '#5a2140',
      ripe: '#28254a', sky: '#7580a8', glint: '#f3f2f4', stalk1: '#b04a45', dried: '#211a1c', stalk2: '#5b423a',
      sepal: '#93a86c', crown1: '#7a2836', crown2: '#4e2526', withered: '#7a5a48', foot: '#9c6a40',
    },
    'prunus pensylvanica': {
      len: 0.125, wid: 0.1, spread: 0.5, form: 'umbel', back: 0.5,
      knots: [[[0.12, 5, 0.014], [0.3, 6, 0.013], [0.47, 5, 0.015], [0.64, 6, 0.012], [0.79, 5, 0.014], [0.87, 7]],
              [[0.2, 6, 0.016], [0.36, 5, 0.01], [0.53, 6, 0.014], [0.7, 6, 0.013], [0.87, 7]],
              [[0.1, 5, 0.012], [0.26, 6, 0.015], [0.43, 5, 0.012], [0.58, 6, 0.014], [0.74, 5, 0.012], [0.87, 7]]],
      sway: [0.16, 0.26, 0.08], buds: 0.12, flower: 0.0148, stalk: 0.0175, thread: 0.00045, shut: [0.0055, 0.0024],
      open: { slight: true, wid: 0.66, lean: 1.3, loose: 0.7, hollow: 0.12, cup: 0.17, stamens: 14, stamen: 0.86, spread: [0.3, 0.75], head: 0.14 },
      last: 0, held: [2, 3, 2], berry: 0.0038, round: [3, 6], glare: 0.9, glow: 0.45,
      hung: [[[-0.007, 0.028, 5], [0.005, -0.003, 4], [0.017, -0.031, 5]], [[-0.005, 0.022, 6], [0.014, -0.024, 5]],
             [[-0.008, 0.03, 4], [0.001, 0.008, 5], [0.013, -0.021, 4]]],
      mix: [[0, 0.1], [0, 0.22], [0, 0.14]], blush: 0,
      carry: { bud: [0.5, 900], flower: [0.5, 900], late: [0.5, 900], green: [0.5, 900], turn: [0.5, 900],
               fruit: [0.5, 900], held: [0.1, 120] },
      petal: '#f8f7f3', shade: '#dfe5d2', cup: '#c2b04c', pistil: '#93a646', anther: '#dba943', green: '#84a352', bud: '#f1f1e6',
      unripe: '#9cb655', pale: '#dcc46e', turning: '#e07a3a', crimson: '#d8432e', wine: '#b01a26',
      ripe: '#d01f2a', sky: '#f3b9a4', glint: '#fbf4ef', stalk1: '#a2603f', dried: '#5a1c1c', stalk2: '#6a4638',
      sepal: '#9ab062', scale: '#7a4a34', rod: '#5f3f38',
    },
    'crataegus chrysocarpa': {
      len: 0.05, wid: 0.066, spread: 1, form: 'corymb', far: 'plate', stands: true, back: 0.1,
      flowers: [9, 12, 7], buds: 0.12, flower: 0.0178, dome: [0.0185, 0.03, 0.34], thread: 0.0006, shut: [0.0068, 0.0033],
      open: { shape: 'broad', wid: 0.98, lean: 1.12, loose: 0.8, bend: [0.4, -0.2], hollow: 0.75, edge: 0.3, cup: 0.24, rows: 4, cols: 4,
              wave: 0.2, sepal: [0.42, 0.2, 2.1], stamens: 10, stamen: 0.52, spread: [0.15, 0.5], head: [0.1, 0.055], styles: 0.42 },
      last: 0.3, berries: [4, 6, 3], held: [3, 4, 2], berry: 0.0056, haws: [0.021, 0.025, 1.15], spur: 0.014, round: [4, 6], glare: 0.5,
      mix: [[0, 0.4], [0, 0.22], [0, 0.55]], crown: [0.95, 0.42, 0.95], blush: 0,
      carry: { bud: [0.55, 900], flower: [0.55, 900], late: [0.55, 900], green: [0.42, 820], turn: [0.42, 820],
               fruit: [0.42, 820], held: [0.42, 460] },
      petal: '#f8f6ec', shade: '#e2e3ca', cup: '#c3c46a', pistil: '#b9c45a', anther: '#ead3ad', anther2: '#b9776c', green: '#8aa558', bud: '#f0eedb',
      unripe: '#87a04c', pale: '#c9b253', turning: '#d8632f', crimson: '#c8452b', wine: '#9c211d',
      ripe: '#bd3022', sky: '#e7a184', glint: '#f8ebe2', stalk1: '#8f7046', dried: '#7c1d1b', stalk2: '#6b5140',
      sepal: '#8fa65a', crown1: '#6a4630', crown2: '#3c2a22', withered: '#8a7450',
    },
    'crataegus douglasii': {
      len: 0.05, wid: 0.068, spread: 1, form: 'corymb', far: 'plate', back: 0.1,
      flowers: [12, 15, 9], buds: 0.1, flower: 0.0142, dome: [0.0225, 0.036, 0.62], about: 1.35, thread: 0.00055, shut: [0.0056, 0.0028],
      open: { shape: 'broad', wid: 1.0, lean: 1.2, loose: 0.5, bend: [0.3, -0.12], hollow: 0.55, edge: 0.2, cup: 0.27, rows: 4, cols: 3,
              wave: 0.08, sepal: [0.4, 0.2, 2.1], stamens: 13, stamen: 0.62, spread: [0.25, 0.6], head: [0.09, 0.05], styles: 0.36 },
      last: 0.4, berries: [5, 7, 3], held: [2, 3, 2], berry: 0.0052, haws: [0.019, 0.032, 0.8], spur: 0.014, round: [4, 6], glare: 0.4, dust: 0.45,
      mix: [[0, 0.3], [0, 0.12], [0, 0.5]], crown: [0.7, 0.45, 0.8], blush: 0,
      carry: { bud: [0.6, 900, 0.36], flower: [0.6, 900, 0.36], late: [0.6, 900, 0.36], green: [0.4, 780], turn: [0.4, 780], fruit: [0.4, 780], held: [0.1, 120] },
      petal: '#f8f8f4', shade: '#dfe4d2', cup: '#c4bd5c', pistil: '#a9bb5c', anther: '#ecd2ba', anther2: '#c98f7e', green: '#8aa558', bud: '#eff0e2',
      unripe: '#7f9a50', pale: '#a68f58', turning: '#a5483c', crimson: '#8a2832', wine: '#5a1a2a',
      ripe: '#241a24', sky: '#868eac', glint: '#f0eef2', stalk1: '#9a5342', dried: '#2a1d1e', stalk2: '#5e4036',
      sepal: '#8fa65a', crown1: '#5a3530', crown2: '#3a2526', withered: '#8a7450',
    },
  };
  let T = KINDS['prunus virginiana'];          // the kind being built
  // The stages in which the axis hangs from its shoot; in the others it runs on along it.
  const HANGS = { green: true, turn: true, fruit: true, held: true };

  function colours() {
    if (!T.C) {
      T.C = {};
      for (const name in T) if (typeof T[name] === 'string' && T[name][0] === '#') T.C[name] = handRgb(T[name]);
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

  // The kin's petals: round on a narrow claw, so there is air between them at
  // the foot; a strap, narrow for two thirds of its length and round at its
  // end; broad, on a short foot and as wide as it is long.
  const OUTLINE = {
    claw: (x) => (x < 0.62 ? 0.16 + 0.84 * Math.pow(Math.sin(1.5708 * x / 0.62), 1.25)
      : 0.46 + 0.54 * Math.sqrt(Math.max(0, 1 - Math.pow((x - 0.62) / 0.38, 2)))),
    strap: (x) => (x < 0.72 ? 0.3 + 0.7 * Math.pow(Math.sin(1.5708 * x / 0.72), 1.6)
      : 0.54 + 0.46 * Math.sqrt(Math.max(0, 1 - Math.pow((x - 0.72) / 0.28, 2)))),
    broad: (x) => (x < 0.45 ? 0.34 + 0.66 * Math.sin(1.5708 * x / 0.45)
      : 0.62 + 0.38 * Math.sqrt(Math.max(0, 1 - Math.pow((x - 0.45) / 0.55, 2)))),
  };

  // A bead of six triangles: an anther, the same from any side.
  function bead(part, o, ax, len, rad, c) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), at = part.pos.length / 3, mid = _hdAdd(o, _hdMul(ax, len * 0.5));
    _hdVert(part, o, c, 9, 0);
    for (let j = 0; j < 3; j++) {
      _hdVert(part, _hdAdd(mid, _hdAdd(_hdMul(U, rad * Math.cos(j * 2.0944)), _hdMul(V, rad * Math.sin(j * 2.0944)))), c, 9, 0);
    }
    _hdVert(part, _hdAdd(o, _hdMul(ax, len)), c, 9, 0);
    for (let j = 0; j < 3; j++) part.idx.push(at, at + 1 + (j + 1) % 3, at + 1 + j, at + 4, at + 1 + j, at + 1 + (j + 1) % 3);
  }

  // One triangle: `wid` across at its foot, a point at its end.
  function dart(part, p, t, side, len, wid, c0, c1) {
    const at = part.pos.length / 3, h = _hdMul(side, wid / 2);
    _hdVert(part, _hdAdd(p, h), c0, 9, 0); _hdVert(part, _hdAdd(p, _hdMul(t, len)), c1, 9, 0); _hdVert(part, _hdSub(p, h), c0, 9, 0);
    part.idx.push(at, at + 1, at + 2);
  }

  // A small flower, one of dozens in its cluster (`open.slight`). Near the eye
  // five petals, each a shallow cup of six triangles on a narrow claw; the green
  // calyx with the gold cup in it; and the stamens, as long as the petals, a halo
  // of fine points. The lighter build is five petals of one triangle, the wide
  // end out, warm where they meet. `spent`: its petals have dropped.
  function floret(B, o, ax, d, turn, spent) {
    const C = colours(), F = T.open, P = B.pig, r = d / 2;
    if (!B.whole() && !spent) {
      const at = P.pos.length / 3;
      _hdVert(P, o, handLit(handMix(C.cup, C.petal, 0.4), 0.7), 9, 0);
      for (let k = 0; k < 10; k++) {
        const f = handRing(ax, turn + Math.floor(k / 2) * 1.2566 + (k % 2 ? 0.5 : -0.5), 1.35 + 0.12 * Math.sin(turn * 7 + Math.floor(k / 2) * 2.1));
        _hdVert(P, _hdAdd(o, _hdMul(f.t, r)), handLit(C.petal, 0.75), 9, 0);
        if (k % 2) P.idx.push(at, at + k, at + k + 1);
      }
      return;
    }
    for (let k = 0; k < (spent ? 0 : 5); k++) {
      const at = P.pos.length / 3, a = Math.sin(turn * 7 + k * 2.1), b = Math.sin(turn * 11 + k * 3.7);
      const f = handRing(ax, turn + k * 1.2566 + 0.12 * F.loose * b, F.lean + 0.2 * F.loose * a), side = _hdCross(f.t, f.n);
      // Its hollow, then round its edge: the claw, two shoulders, the end, two more.
      [[0.58, 0, -1, 0.8], [0.12, 0, 0, 0], [0.5, 0.37, 0.3, 0.9], [0.84, 0.46, 0.3 + b, 1], [1, 0, a, 1], [0.84, -0.46, 0.3 - b, 1], [0.5, -0.37, 0.3, 0.9]].forEach((q) => {
        _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(f.t, r * q[0]), _hdAdd(_hdMul(side, r * F.wid * q[1]), _hdMul(f.n, r * F.hollow * q[2])))),
                handLit(handMix(C.shade, C.petal, q[3]), 0.8), 9, 0);
      });
      for (let j = 0; j < 6; j++) P.idx.push(at, at + 1 + j, at + 1 + (j + 1) % 6);
    }
    const at = P.pos.length / 3, rim = r * F.cup;
    _hdVert(P, _hdSub(o, _hdMul(ax, r * 0.28)), handLit(C.green, 0.4), 9, 0);
    _hdVert(P, _hdAdd(o, _hdMul(ax, r * 0.03)), handLit(handMix(C.cup, C.pistil, 0.6), 0.6), 9, 0);
    for (let k = 0; k < 10; k++) {
      const q = _hdAdd(o, _hdAdd(_hdMul(handRing(ax, turn + (k % 5) * 1.2566, 1.5708).r, rim), _hdMul(ax, r * 0.06)));
      _hdVert(P, q, handLit(k < 5 ? C.sepal : C.cup, 0.5), 9, 0);
    }
    for (let k = 0; k < 5; k++) P.idx.push(at, at + 2 + (k + 1) % 5, at + 2 + k, at + 1, at + 7 + k, at + 7 + (k + 1) % 5);
    for (let i = 0; i < (B.whole() ? F.stamens : 5); i++) {
      const f = handRing(ax, turn + i * 2.39996, F.spread[0] + F.spread[1] * ((i * 5) % 7) / 6), side = _hdCross(ax, f.r);
      const foot = _hdAdd(o, _hdMul(f.r, rim * 0.7)), long = r * F.stamen * (0.8 + 0.3 * ((i * 3) % 5) / 4), c = handLit(C.anther, 0.4);
      const head = _hdAdd(foot, _hdMul(f.t, long));
      dart(P, head, _hdMul(f.t, -1), i % 2 ? side : f.n, long, r * 0.06, handLit(handMix(C.petal, C.shade, 0.7), 0.55), handLit(handMix(C.cup, C.petal, 0.35), 0.5));
      dart(P, _hdSub(head, _hdMul(f.t, r * 0.04)), f.t, i % 2 ? side : f.n, r * 1.1 * F.head, r * F.head, c, c);
    }
  }

  // An open flower of a kin, by its row's `open`: petals of that outline, no
  // two lying alike, set round a shallow cup; the points of the calyx showing
  // between them; the styles in the cup and a ring of stamens, a thread and an
  // anther each. `spent`: its petals have dropped. The lighter build is its
  // petals, two triangles each, and the cup.
  function bloom(B, o, ax, d, turn, spent) {
    const C = colours(), F = T.open, r = d / 2, whole = B.whole(), rim = r * F.cup;
    if (F.slight) { floret(B, o, ax, d, turn, spent); return; }
    for (let k = 0; k < (spent ? 0 : 5); k++) {
      const a = Math.sin(turn * 7 + k * 2.1), b = Math.sin(turn * 11 + k * 3.7), tone = 0.5 + 0.5 * b;
      const f = handRing(ax, turn + k * 1.2566 + 0.12 * F.loose * b, F.lean + 0.22 * F.loose * a);
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, rim * 0.7)), f.t, f.n, {
        len: r - rim * 0.7, wid: r * F.wid * (whole ? 1 : 1.15), rows: B.n(F.rows || 5, 2), cols: B.n(F.cols || 2, 1),
        profile: whole ? OUTLINE[F.shape] : (x) => (x < 0.25 ? 0.42 : x < 0.75 ? 1 : 0.6),
        bend: [F.bend[0] + 0.2 * F.loose * b, F.bend[1] + 0.3 * F.loose * a], cup: F.hollow, twist: (x) => 0.55 * F.loose * a * x,
        wave: F.wave && whole ? { amp: F.wave, k: 1.5, ph: k * 2 + turn } : undefined,
        col: (x, u) => handLit(_hdMul(handMix(C.shade, C.petal, whole ? Math.min(1, 0.2 + x * 1.9 - 0.25 * tone) : 0.45 + 0.6 * x),
                                      whole ? 1 - F.edge * u * u * (u < 0 ? 1 : 0.4) : 1), 0.8) });
    }
    if (!whole) {
      handLathe(B.pig, o, ax, [[r * 0.05, rim * 0.95], [r * 0.12, 0]], 3, () => handLit(handMix(C.cup, C.anther, 0.3), 0.6));
      return;
    }
    if (F.sepal) {
      for (let k = 0; k < 5; k++) {
        const f = handRing(ax, turn + 0.6283 + k * 1.2566, F.sepal[2]);
        handSheet(B.pig, _hdAdd(o, _hdMul(f.r, rim * 0.8)), f.t, f.n, { len: r * F.sepal[0], wid: r * F.sepal[1], rows: 2, cols: 1,
          profile: (x) => 1 - x * 0.96, bend: [0, -0.3], col: (x) => handLit(handMix(C.sepal, C.green, x), 0.35) });
      }
    }
    handLathe(B.pig, o, ax, [[-r * 0.05, rim * 0.6], [r * 0.07, rim], [r * 0.045, rim * 0.62], [r * 0.02, 0]], 8,
              (k) => handLit(k < 0.3 ? C.green : handMix(C.cup, C.pistil, k > 0.8 ? 0.7 : 0.1), 0.6));
    for (let i = 0; i < 4; i++) {
      const f = handRing(ax, turn + i * 1.6, 0.3);
      handSheet(B.pig, o, f.t, _hdCross(ax, f.r), { len: r * F.styles * (1 + 0.15 * (i % 2)), wid: r * 0.05, rows: 1, cols: 1, profile: () => 1,
                                                    col: (x) => handLit(handMix(C.pistil, C.cup, x), 0.5) });
    }
    for (let i = 0; i < F.stamens; i++) {
      const f = handRing(ax, turn + i * 2.39996, F.spread[0] + F.spread[1] * ((i * 5) % 7) / 6);
      const foot = _hdAdd(o, _hdAdd(_hdMul(f.r, rim * (0.55 + 0.4 * ((i * 3) % 4) / 3)), _hdMul(ax, r * 0.05)));
      const e = handSheet(B.pig, foot, f.t, i % 2 ? _hdCross(ax, f.r) : f.n,
        { len: r * F.stamen * (0.8 + 0.3 * ((i * 3) % 5) / 4), wid: r * 0.04, rows: 1, cols: 1, profile: () => 1, col: () => handLit(C.petal, 0.6) });
      bead(B.pig, e.at, f.t, r * F.head[0], r * F.head[1], handLit(i % 3 || !C.anther2 ? C.anther : C.anther2, 0.4));
    }
  }

  // The five points of a calyx kept on the end of a fruit (`at`, facing along
  // `ax`), standing off it and curling out: a Saskatoon's, a haw's. crown:
  // [a point's length, its width at the foot, how far they spread], by the
  // fruit's radius `r`.
  function crown(B, at, ax, r, dried) {
    const C = colours(), W = T.crown, whole = B.whole(), n = whole ? 5 : 3, foot = dried || C.crown1, tip = dried || C.crown2;
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, k * 6.2832 / n + 0.4, W[2]);
      handSheet(B.pig, _hdAdd(at, _hdMul(f.r, r * 0.26)), f.t, f.n, {
        len: r * W[0] * (whole ? 0.85 + 0.3 * ((k * 3) % 5) / 4 : 1.05), wid: r * W[1] * (whole ? 1 : 1.5), rows: whole ? 3 : 1, cols: 1,
        profile: (x) => 1 - 0.92 * x, bend: whole ? [0.2, -1.1] : 0, twist: whole ? 0.4 : 0,
        col: (x) => handLit(handMix(foot, tip, x), 0.15) });
    }
    if (whole) handLathe(B.pig, at, ax, [[0, r * 0.34], [r * 0.06, r * 0.28], [-r * 0.02, 0]], 6, () => handLit(tip, 0.05));
  }

  // A bud still shut, or a fruit just set: a small egg on its stalk's end (in
  // the lighter build a two-triangle card of it).
  function knob(B, o, ax, len, rad, col0, col1) {
    if (!B.whole()) {
      handSheet(B.pig, o, ax, _hdPerp(ax), { len: len, wid: rad * 2, rows: 1, cols: 1, profile: (x) => 0.7 + 0.3 * x,
                                             col: () => handLit(col1, 0.45) });
      return;
    }
    const few = T.open && T.open.slight ? 1 : 0;
    handLathe(B.pig, o, ax, handEgg(len, rad, 4 - few, 1, 0.62), 6 - few, (k) => handLit(k < 0.3 ? col0 : col1, 0.45));
  }

  // The small leaves at a raceme's foot: it ends a leafy shoot.
  function footLeaves(B, ax, rnd) {
    for (let i = 0; i < 2; i++) {
      const q = handAlong(ax, 0.03 + 0.06 * i), f = handRing(q.dir, 1.9 + i * 2.6 + rnd() * 0.5, 0.95);
      handLeaf(B, q.at, f.t, f.n, { len: T.len * (0.3 - 0.05 * i), wid: T.len * 0.15, stalk: 0.003, peak: 0.55, foot: 0.2,
                                    tip: 1.1, rows: 4, cols: 2, droop: 0.35, fold: 0.3, shade: 1.04 });
    }
  }

  // What stands at the end of a kin's flower stalk, `k` its place among its
  // cluster's from the oldest (0) to the youngest (1): a bud, a flower, or
  // (`late`) the fruit its petals have dropped from, green already, the calyx
  // drying on its end.
  function kin(B, at, ax, k, st, rnd) {
    const C = colours(), late = st === 'late';
    if (st === 'bud' || (!late && k > 1 - T.buds)) { knob(B, at, ax, T.shut[0], T.shut[1], C.green, C.bud); return; }
    if (!late || k > 1 - T.last) { bloom(B, at, ax, T.flower * (0.94 + 0.12 * rnd()), rnd() * 6.283, false); return; }
    if (T.form && k < 0.3) { bloom(B, at, ax, T.flower, rnd() * 6.283, true); return; }      // petals gone, nothing set yet
    const r = T.berry * (0.5 + 0.14 * rnd());
    berry(B, at, ax, r, C.unripe, 0.35, _hdUnit([0.2, 0.75, 0.6]), rnd, T.blush ? C.wine : null);
    if (T.crown) crown(B, _hdAdd(at, _hdMul(ax, r * 1.94)), ax, r * 1.3, C.withered);
  }

  // The raceme running on along its shoot: in bud, in blossom, or with the
  // petals gone (`late`). -z is the ground's side, and it arches that way.
  function blossom(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % 3;
    const n = Math.round(T.flowers[v] * (st === 'bud' ? 0.8 : 1));
    // With its petals gone it has begun to hang.
    const len = T.len * (st === 'bud' ? 0.62 : 0.97) * (T.reach || 1), arch = st === 'late' ? Math.min(0.55, T.arch[v] + 0.2) : T.arch[v];
    const ax = handPath([0, 0, 0], [0, 1, 0], [0, Math.cos(arch), -Math.sin(arch)], len, B.n(8, 3), 1.3);
    handTube(B.pig, ax, (k) => 0.0009 * (1 - 0.45 * k), B.n(4, 3), handLit(C.green, 0.15));
    if (!T.open) footLeaves(B, ax, rnd);
    const spin = rnd() * 6.283, shut = st === 'bud' ? 1 : st === 'late' && T.open ? 0 : T.buds;
    for (let j = 0; j < n; j++) {
      const k = T.bare + (0.985 - T.bare) * (j + 0.5) / n, tipward = (j + 0.5) / n;
      const isBud = tipward > 1 - shut;
      const q = handAlong(ax, k);
      const f = handRing(q.dir, spin + j * 2.39996, (isBud ? 0.85 : 1.2 + 0.2 * (rnd() - 0.5)) - (T.rise ? T.rise * tipward : 0));
      // A stalk shortens toward the tip, where the flowers are youngest.
      const sl = T.stalk * (isBud ? 0.55 : 1) * (1 - 0.25 * tipward) * (0.9 + 0.2 * rnd());
      const end = _hdAdd(q.at, _hdMul(f.t, sl));
      if (B.whole()) handTube(B.pig, [q.at, end], 0.00038, 3, handLit(C.green, 0.15));
      if (T.open) { kin(B, end, f.t, tipward, st, rnd); continue; }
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
  // (A kin's may be flushed at its far end, `flush`, a colour, and let light
  // through it, `glow`.)
  function berry(B, o, ax, r, col, shine, sun, rnd, flush) {
    const C = colours(), U = _hdPerp(ax), V = _hdCross(ax, U);        // handLathe's own frame
    // The point's cosine, how soft its edge is, how white, and how much of the
    // sky's band: the lighter build has a corner or two to show them with, and
    // a pale corner on a four-sided berry reads as a grey block, so it has less.
    const near = B.whole() ? [0.9, 0.07, T.glare || 1, 0.11] : [0.72, 0.2, 0.28, 0.04], far = T.round && r > T.berry * 0.7 ? T.round : [3, 4], glow = T.glow || 0.1;
    const own = col;
    handLathe(B.pig, o, ax, handEgg(r * 2, r, B.n(8, far[0]), shine ? 1 : 0.8 + 0.4 * rnd(), shine ? 0.52 : 0.62), B.n(12, far[1]),
              (k, a) => {
                if (!shine) return handLit(col, 0.05);
                if (flush) col = handMix(own, flush, T.blush * Math.pow(k, 1.6));
                const t = 2 * k - 1, s = Math.sqrt(Math.max(0, 1 - t * t));
                const d = _hdDot(_hdAdd(_hdMul(ax, t), _hdAdd(_hdMul(U, Math.cos(a) * s), _hdMul(V, Math.sin(a) * s))), sun);
                // A waxy bloom lies all over the side toward the sky, uneven, and no point of light on it.
                if (shine < 0) return handLit(handMix(col, C.sky, -shine * Math.max(0, Math.min(1, (d + 0.55) / 1.5)) * (0.85 + 0.15 * Math.sin(a * 3 + k * 9))), glow);
                const band = handMix(col, C.sky, near[3] * shine * Math.max(0, Math.min(1, (d + 0.15) / 1.1)));
                return handLit(handMix(band, C.glint, shine * near[2] * Math.max(0, Math.min(1, (d - near[0]) / near[1]))), glow);
              });
  }

  // One fruit of a kin on its stalk's end. In its fruit months a cluster holds
  // the green, the reddening and the ripe at once, each variant its own share
  // of the first two (`mix`); in the month before, the green and the first to
  // turn; green all of them before that; and dried or dulled where it is held.
  function kinFruit(B, at, ax, st, v, sun, rnd) {
    const C = colours(), x = rnd(), y = rnd(), dry = st === 'held', big = 0.92 + 0.16 * rnd();
    const m = dry ? [0, 0] : st === 'fruit' ? T.mix[v] : st === 'turn' ? [0.68, 0.32] : [1, 0];
    let col = handMix(C.ripe, C.wine, 0.7 * y * y), r = T.berry, shine = T.dust ? -T.dust : 1, flush = null;
    if (dry) { col = C.dried; r *= T.stands ? 0.92 : 0.72; shine = T.stands ? 0.5 : 0; }
    else if (x < m[0]) { col = handMix(C.unripe, C.pale, st === 'green' ? 0.3 * y : y); r *= st === 'green' ? 0.68 : 0.8; shine = 0.4; flush = T.blush ? C.wine : null; }
    else if (x < m[0] + m[1]) { col = handMix(C.turning, C.crimson, y); r *= 0.9; shine = 0.7; }
    berry(B, at, ax, r * big, col, shine, sun, rnd, flush);
    if (T.crown) crown(B, _hdAdd(at, _hdMul(ax, r * big * 1.94)), ax, r * big, dry ? C.crown2 : null);
  }

  // A cluster that is no raceme. An **umbel**: its flowers or its fruit on
  // long stalks of their own from one point, and in flower a few such points
  // along the twig's last centimetres (`knots`: where, and how many at each),
  // for every bud of last year's opens one. A **corymb**: a short axis that
  // branches, all of it brought up to one shallow dome (`dome` in flower,
  // `haws` in fruit: how far out it reaches, how high, and what share of that
  // height its rim falls by).
  function cluster(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % 3, ripe = HANGS[st], hangs = ripe && !T.stands, spin = rnd() * 6.283;
    const wood = st === 'held' ? C.stalk2 : st === 'fruit' ? C.stalk1 : st === 'turn' ? handMix(C.green, C.stalk1, 0.45) : C.green;
    const sun = hangs ? _hdUnit([0.25, -0.8, 0.55]) : _hdUnit([0.25, 0.45, 0.8]), thick = T.thread * (ripe ? 1.15 : 1);
    const end = (at, ax, k) => (ripe ? kinFruit(B, at, ax, st, v, sun, rnd) : kin(B, at, ax, k, st, rnd));
    const stalk = (pts) => { handTube(B.pig, pts, (k) => thick * (1.25 - 0.4 * k), 3, handLit(wood, 0.2)); return handAlong(pts, 1).dir; };
    if (T.form === 'umbel') {
      const hung = st === 'held' ? [[0, 0, T.held[v]]] : T.hung[v];
      const knots = hangs ? hung.map((q) => [0, q[2]]) : T.knots[v], tip = knots[knots.length - 1][0], bow = T.sway[v];
      // The twig they stand along, bowed a little toward the ground. In fruit the umbels hang from it, so there it
      // is a level piece of twig with its outer end up, near enough whichever way its shoot runs.
      const rod = hangs ? hung.map((q) => [0, q[0], q[1]]) : handPath([0, 0, 0], [0, Math.cos(bow), Math.sin(bow)], [0, Math.cos(bow), -Math.sin(bow)], tip * T.len, B.n(5, 2), 1);
      if (B.whole() && rod.length > 1) handTube(B.pig, rod, (k) => 0.0009 - 0.0003 * (hangs ? 1 - k : k), 4, handLit(C.rod, 0.05));
      knots.forEach((knot, i) => {
        const on = hangs ? { at: rod[i], dir: [0, 1, 0] } : handAlong(rod, knot[0] / tip), last = i === knots.length - 1, turn = rnd() * 6.283;
        const out = hangs || last ? on.dir : handRing(on.dir, spin + i * 2.6, 0.95).t, n = st === 'late' ? Math.floor(knot[1] * 0.35) : knot[1];
        const at = hangs || last ? on.at : _hdAdd(on.at, _hdMul(out, knot[2]));         // on a spur of its own
        if (!hangs && !last && B.whole()) handTube(B.pig, [on.at, at], 0.0005, 3, handLit(C.rod, 0.05));
        else if (!hangs && !last) dart(B.pig, on.at, out, _hdPerp(out), knot[2], 0.0018, handLit(C.rod, 0.05), handLit(C.rod, 0.05));
        // The bud scales it came out of, and its stalks fanning from them, the outer ones widest.
        if (B.whole()) handLathe(B.pig, at, out, [[-0.0012, 0.0008], [0.0008, 0.0017], [0.0026, 0.0012]], hangs ? 6 : 3, (k) => handLit(handMix(C.scale, C.green, 0.5 * k), 0.1));
        for (let j = 0; j < n; j++) {
          const wide = Math.sqrt((j + 0.4) / n), f = handRing(out, turn + j * 2.39996 + 0.4 * (rnd() - 0.5), hangs ? 0.2 + 0.75 * wide : 0.2 + 1.05 * wide);
          const to = _hdUnit(_hdAdd(f.t, hangs ? [0, 0.9, 0] : [0, 0.12, -0.18])), l = T.stalk * (0.84 + 0.3 * rnd());
          const pts = handPath(at, f.t, to, l, hangs ? B.n(4, 1) : 1, 1), tipAt = pts[pts.length - 1];
          if (B.whole()) { end(tipAt, stalk(pts), rnd()); continue; }
          // A metre off, a stalk is one sliver.
          const d = handAlong(pts, 1).dir;
          dart(B.pig, tipAt, _hdMul(d, -1), f.r, l * 0.95, thick * 3, handLit(wood, 0.2), handLit(wood, 0.2));
          end(tipAt, d, rnd());
        }
      });
      return;
    }
    const n = (st === 'held' ? T.held : ripe ? T.berries : T.flowers)[v], D = ripe ? T.haws : T.dome;
    // On a bare twig it brings the last of that twig with it: the body's own has tapered to nothing by its end.
    const foot = st === 'held' ? T.spur : 0, main = foot + D[1] * 0.42;
    if (foot) handTube(B.leaf, [[0, 0, 0], [0, foot, 0]], (k) => 0.0016 - 0.0003 * k, B.n(5, 3), [0.9, 0.9, 0.9]);
    handTube(B.pig, [[0, foot, 0], [0, main, 0]], thick * 1.5, B.n(5, 3), handLit(wood, 0.15));
    const mids = [];
    for (let j = 0; j < n; j++) {
      const wide = Math.sqrt((j + 0.3) / n), az = spin + j * 2.39996 + 0.35 * (rnd() - 0.5), out = [Math.sin(az), 0, Math.cos(az)];
      const to = [out[0] * D[0] * wide, foot + D[1] * (1 - D[2] * wide * wide) * (0.95 + 0.1 * rnd()), out[2] * D[0] * wide];
      // The outermost stand on branches of their own; the rest fork from the nearest of those.
      let from = [0, foot + (main - foot) * (1 - 0.55 * wide), 0];
      if (j < n - 4) {
        let d = 1e9;
        for (const m of mids) { const e = _hdLen(_hdSub(m, to)); if (e < d) { d = e; from = m; } }
      }
      const run = _hdSub(to, from), rise = _hdUnit(_hdAdd(_hdMul(_hdUnit(run), 1), [0, ripe ? 0.25 : 0.7, 0]));
      const mid = _hdAdd(from, _hdAdd(_hdMul(run, 0.5), _hdMul(_hdSub(_hdMul(rise, _hdLen(run)), run), -0.18)));
      mids.push(mid);
      stalk([from, mid, to]);
      const turn = wide * (ripe ? 1.5 : T.about || 0.95), face = _hdUnit(_hdAdd(_hdMul(out, Math.sin(turn)), [0, Math.cos(turn), 0]));
      end(to, face, rnd());
    }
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
    const ax = handPath([0, 0, 0], [side, 1, lean], [-side, 1, -0.5 * lean], T.len * (0.9 + 0.08 * rnd()) * (T.hang || 1), B.n(8, 3), 1);
    const wood = dry ? C.stalk2 : st === 'green' ? C.green : st === 'turn' ? handMix(C.green, C.stalk1, 0.55) : C.stalk1;
    handTube(B.pig, ax, (k) => 0.00075 * (1 - 0.45 * k), B.n(4, 3),
             C.foot && !dry ? (k) => handLit(handMix(C.foot, wood, k * 2.5), 0.12) : handLit(wood, 0.12));
    const sun = _hdUnit([0.25, -0.8, 0.55]), spin = rnd() * 6.283;
    for (let j = 0; j < n; j++) {
      const q = handAlong(ax, (T.set ? T.set[0] : 0.13) + (T.set ? T.set[1] : 0.75) * (j + 0.15 + 0.7 * rnd()) / n);
      const f = handRing(q.dir, spin + j * 2.39996 + (rnd() - 0.5), 1.0 + 0.35 * rnd());
      const sl = T.stalk * (1.0 + 0.35 * rnd());
      // Its stalk leaves the axis and sags with the berry's weight.
      const sag = _hdUnit(_hdAdd(f.t, [0, 0.7, 0])), sp = handPath(q.at, f.t, sag, sl, 2, 1), end = sp[2];
      if (B.whole()) handTube(B.pig, sp, 0.00036, 3, handLit(wood, 0.12));
      else handSheet(B.pig, q.at, _hdUnit(_hdSub(end, q.at)), f.r, { len: sl, wid: 0.0011, rows: 1, cols: 1,
                                                                   profile: () => 1, col: () => handLit(wood, 0.12) });
      if (T.mix) { kinFruit(B, end, sag, st, v, sun, rnd); continue; }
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
    if (T.form) cluster(B, o); else if (HANGS[o.stage]) fruit(B, o); else blossom(B, o);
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
      key: key, makes: { flowers: true, fruit: true }, spread: K.spread,
      parts: [{
        name: 'raceme', len: K.len, wid: K.wid, variants: 3, far: K.far || 'cross', tile: 128, stage: stage,
        sit: { share: (s) => K.carry[s][0], most: (s) => K.carry[s][1], ends: (s) => K.carry[s][2] || K.carry[s][0], how: (s) => (HANGS[s] && !K.stands ? 'hang' : 'along'),
               back: (s) => (HANGS[s] && !K.stands ? (K.hung ? 0.25 : 0) : K.back == null ? 0.08 : K.back) },
        build: (B, o) => { T = K; build(B, o); },
      }],
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, KINDS: KINDS };
})();
