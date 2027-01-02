// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The trees whose catkins hang (V4.71, F369) ──────────────────────────────
//
// Paper Birch and Water Birch, Green and Thinleaf Alder, Beaked Hazelnut and
// Trembling Aspen. None has a petal, and the catalogue rightly says so
// (`flower_form` 'none'), so until now they flowered as brown dots and bore
// nothing. What a person sees on them through the year is this:
//
//   * **tassels**, the male catkins: made in the summer before, shut and stiff
//     at the twig ends all winter, then long, loose and gold for two weeks
//     before the leaves (a hazel's hang all along its twigs);
//   * **cones**, the female ones: a birch's one or two at a twig's end, green,
//     then tan, then papery on the bare twigs; an alder's a bunch of small
//     woody ones that outlast the winter and are the surest way to know it;
//   * a hazel's **nuts**, each in a bristly husk drawn out into a beak, and in
//     April the red threads of its female flowers, five millimetres of them;
//   * an aspen's **catkins**, grey fur on a male tree and on a female one,
//     and by May a female's hang in green strings and let their cotton go.
//     Male and female stand apart, so both are made and mixed, as the owner
//     asked of the willows (22n-willows.js; Balsam Poplar is there).
//
// A thing that hangs hangs plumb whatever way its twig runs. Measured on the
// six bodies (V4.71), a twig may run at any slope from straight down to
// straight up and a quarter of an aspen's dip: so what hangs from the twig's
// end is set there plumb (`how: 'hang'`), and what hangs along a length of
// twig is built for five slopes of it (WOODY_RISE; `slopes`, 22k-woodyparts.js), and
// each twig takes the nearest.
//
// Read off (iNaturalist, by number): Paper Birch 230578240 (the owner's pick)
// and 149514833, green cones; 74028416, 651403988, winter. Water Birch
// 642171877, tassels with the first leaves; 13534078, green cones; 110645241,
// cones in snow. Green Alder 504508395, tassels; 317702219, 310546132, next
// year's; 39194930, 249569635, 479458308, cones. Thinleaf Alder 481612836,
// 182515891, tassels; 84274123, 351740509, green cones; 45810766, autumn;
// 623449339, old cones. Beaked Hazelnut 479499721, tassels; 172129973,
// 261285789, winter; 25729, the red threads; 461542739, 141313270, 154688990,
// 711303244, husks. Trembling Aspen 492512289, male; 276832270, 71026720,
// female; 666246901, 473874339, in seed.
//
// Estimates, stated (P9): what share of twig ends carry any, and how many a
// twig has; how small a tree bears none (`young`, a share of its grown
// height); a Paper Birch's open tassels, which none of its photographs shows
// (they are the Water Birch's, slimmer); and an aspen's female catkins in
// April, in fur with a red stigma to each flower, from what they are in May.

// ── what hangs from a twig whatever way it runs (the elm's and the oak's too: 22za-elmoak.js) ──
// The slopes of a twig, radians up from level, that something hanging along it is built for.
const WOODY_RISE = [-0.75, -0.2, 0.3, 0.75, 1.2];
const _wrAt = (v) => WOODY_RISE[v % WOODY_RISE.length];
function woodySlopes() { return WOODY_RISE; }
// Straight down, in the frame of a part that lies along its twig.
function woodyPlumb(v) { return [0, -Math.sin(_wrAt(v)), -Math.cos(_wrAt(v))]; }
// How long the twig is, of a part `H` long, so that a thing `long` hung off its end is in the part's
// own box: on one that dips, short of it by as far as that thing reaches on. And whether one hung from
// `y` along it would reach back past the part's foot, as on a twig that stands: it goes bare there.
// (One cut to a shoot of a branch end's picture, shorter than its `own` length, has a third more room.)
function woodyTwig(v, H, long, own) { return Math.min(0.96 * H, (H < 0.9 * own ? 1.3 : 1.05) * H - Math.max(0, -Math.sin(_wrAt(v))) * long); }
function woodyPast(v, H, y, long) { return y - Math.sin(_wrAt(v)) * long < -0.07 * H; }
// The numbers of the `j`th thing on a part, the same in both its builds, so that the lighter one's hangs where the full one's does.
function woodyOwn(o) { const seed = Math.floor(o.rnd() * 1e6); return (j) => mulberry32(seed + 7919 * j); }

// A rod along `line`, every other corner of it standing out and the rest `deep`
// in: `col(k, up)`, up being 1 on what stands out.
function woodyCob(part, line, rad, sides, rings, deep, col) {
  const at = part.pos.length / 3;
  let n = null;
  for (let i = 0; i <= rings; i++) {
    const k = i / rings, q = handAlong(line, k), tip = i === rings;
    n = n ? _hdUnit(_hdSub(n, _hdMul(q.dir, _hdDot(n, q.dir)))) : _hdPerp(q.dir);
    const b = _hdCross(q.dir, n);
    for (let j = 0; j < sides; j++) {
      const up = (i + j) % 2, a = (j + 0.3 * (i % 4)) / sides * 6.2832, r = tip ? 0 : rad(k) * (up ? 1 : 1 - deep);
      _hdVert(part, _hdAdd(q.at, _hdAdd(_hdMul(n, Math.cos(a) * r), _hdMul(b, Math.sin(a) * r))), col(k, up), 9, 0);
    }
  }
  for (let i = 0; i < rings; i++) for (let j = 0; j < sides; j++) {
    const a = at + i * sides + j, d = at + i * sides + (j + 1) % sides;
    part.idx.push(a, d, a + sides, d, d + sides, a + sides);
  }
}

(function () {
  const rgb = woodyHue, RISE = WOODY_RISE, SLOPES = RISE.length, plumb = woodyPlumb, twigOf = woodyTwig, past = woodyPast, ownOf = woodyOwn, cob = woodyCob;
  const span = (r, x) => r[0] + (r[1] - r[0]) * x;

  const KINDS = {
    'betula papyrifera': {
      young: 0.3,
      tassels: {
        len: 0.085, wid: 0.085, each: [2, 3, 2, 3, 1], again: 4, spring: ['bud', 'flower'], splay: 0.38, nod: 0.12, stem: 0.003, wood: '#5a4238',
        shut: { len: 0.026, rad: 0.0023, scales: 62, skew: 0.8, blunt: 0.32, plate: [2.0, 1.5] },
        looks: { rest: { open: 0.05, foot: '#473a2a', face: '#7d6c52', edge: '#a0906e' }, bud: { open: 0.1, long: 1.55, foot: '#5a4a30', face: '#948256', edge: '#b5a273' } },
        open: { len: [0.052, 0.074], rad: 0.0039, flowers: 88, gold: '#cdb873', scale: '#75593a', rim: '#a68f5e', axis: '#8a905a' },
        sit: { rest: [0.3, 420, 0.3], bud: [0.35, 460, 0.35], flower: [0.35, 460, 0.35] },
      },
      cones: {
        len: 0.16, wid: 0.1, each: [1, 2, 1, 1, 2], ripe: 5, held: [1, 2, 1, 2, 1], crowd: [1, 1, 2, 1], stalk: 0.011, twig: '#6b4c42',
        cone: { len: 0.034, rad: 0.0042, scales: 78, skew: 0.8, blunt: 0.34, plate: [2.0, 1.55] },
        worn: { len: 0.028, rad: 0.0031, scales: 40, skew: 0.66, blunt: 0.36, plate: [2.1, 1.4] },
        looks: { flower: { open: 0.1, small: 0.5, foot: '#7f8f3c', face: '#a9b85a', edge: '#c08a5a' }, green: { open: 0.12, foot: '#7c8b40', face: '#aab35c', edge: '#c9c480' },
                 fruit: { open: 0.24, foot: '#7a5a30', face: '#b1935c', edge: '#cfb47e' }, held: { open: 0.5, foot: '#4a3828', face: '#86704f', edge: '#a8926e' } },
        sit: { flower: [0.12, 150, 0.1], green: [0.4, 440, 0.3], fruit: [0.4, 440, 0.35], held: [0.16, 220, 0.1] },
      },
    },
    'betula occidentalis': {
      young: 0.25,
      tassels: {
        len: 0.085, wid: 0.085, each: [2, 2, 3, 2, 1], again: 4, spring: ['bud', 'flower'], splay: 0.36, nod: 0.12, stem: 0.003, wood: '#5b3a2a',
        shut: { len: 0.026, rad: 0.0025, scales: 62, skew: 0.8, blunt: 0.32, plate: [2.0, 1.5] },
        looks: { rest: { open: 0.05, foot: '#43301f', face: '#77604a', edge: '#98806a' }, bud: { open: 0.1, long: 1.5, foot: '#553a24', face: '#8e6f48', edge: '#b0935f' } },
        open: { len: [0.05, 0.066], rad: 0.0042, flowers: 96, gold: '#c2a070', scale: '#6b4427', rim: '#9c7148', axis: '#7a6240' },
        sit: { rest: [0.3, 340, 0.26], bud: [0.34, 360, 0.28], flower: [0.34, 360, 0.28] },
      },
      cones: {
        len: 0.16, wid: 0.11, each: [1, 2, 1, 2, 1], ripe: 5, held: [2, 3, 2, 3, 2], crowd: [1, 2, 1, 1, 3], stalk: 0.006, stiff: true, twig: '#4f3a2f',
        cone: { len: 0.031, rad: 0.0047, scales: 84, skew: 0.8, blunt: 0.36, plate: [2.1, 1.35] },
        looks: { flower: { open: 0.12, small: 0.5, foot: '#6c8a34', face: '#93ac50', edge: '#c08a5a' }, green: { open: 0.24, foot: '#58722f', face: '#829a4a', edge: '#aebd74' },
                 fruit: { open: 0.42, foot: '#6e4a2c', face: '#a9835a', edge: '#cdab82' }, held: { open: 0.62, foot: '#54402e', face: '#94785a', edge: '#b29a7c' } },
        sit: { flower: [0.15, 140, 0.12], green: [0.45, 440, 0.35], fruit: [0.45, 440, 0.4], held: [0.22, 220, 0.08] },
      },
    },
    // The Dwarf Birch (V5.16), the same smaller on a shrub no higher than a person: a tan tassel of two or three centimetres
    // (215880829), and stubby cones that stand in twos and threes among the leaves, yellow-green in summer (411973876,
    // 473821003), red-brown and rough on the grey twigs all winter (345425200, 111394471).
    'betula glandulosa': {
      young: 0.3,
      tassels: {
        len: 0.05, wid: 0.05, each: [1, 2, 1, 2, 1], again: 4, spring: ['bud', 'flower'], splay: 0.3, nod: 0.1, stem: 0.002, wood: '#6f4a3c',
        shut: { len: 0.015, rad: 0.0019, scales: 40, skew: 0.8, blunt: 0.32, plate: [2.0, 1.5] },
        looks: { rest: { open: 0.05, foot: '#43301f', face: '#77604a', edge: '#98806a' }, bud: { open: 0.1, long: 1.5, foot: '#553a24', face: '#8e6f48', edge: '#b0935f' } },
        open: { len: [0.022, 0.032], rad: 0.0033, flowers: 54, gold: '#c9a873', scale: '#74502f', rim: '#a37c52', axis: '#84704a' },
        sit: { rest: [0.28, 300, 0.26], bud: [0.32, 320, 0.28], flower: [0.32, 320, 0.28] },
      },
      cones: {
        len: 0.13, wid: 0.085, each: [2, 3, 2, 3, 2], ripe: 5, held: [2, 3, 2, 2, 3], crowd: [1, 2, 1, 1, 3], stalk: 0.005, stiff: true, twig: '#77706a',
        cone: { len: 0.02, rad: 0.0044, scales: 60, skew: 0.8, blunt: 0.42, plate: [2.1, 1.45] },
        looks: { flower: { open: 0.12, small: 0.5, foot: '#6c8a34', face: '#93ac50', edge: '#b98a5a' }, green: { open: 0.26, foot: '#6d8a2c', face: '#a3bd4a', edge: '#cdd98c' },
                 fruit: { open: 0.4, foot: '#6e4a2c', face: '#a9835a', edge: '#cdab82' }, held: { open: 0.62, foot: '#3a2a22', face: '#7a5a48', edge: '#9d7d67' } },
        sit: { flower: [0.2, 200, 0.14], green: [0.34, 360, 0.26], fruit: [0.34, 360, 0.28], held: [0.15, 150, 0.07] },
      },
    },
    'alnus alnobetula': {
      young: 0.3,
      tassels: {
        len: 0.095, wid: 0.095, each: [3, 4, 2, 3, 4], again: 3, green: true, spring: ['flower', 'late'], stalk: 0.022, splay: 0.42, nod: 0.3, stem: 0.004, wood: '#8a7a5c',
        shut: { len: 0.024, rad: 0.0033, scales: 66, skew: 0.78, blunt: 0.34, plate: [1.9, 1.6] },
        looks: { bud: { open: 0.05, foot: '#6f4a3c', face: '#7f8c42', edge: '#9da05a' }, rest: { open: 0.05, foot: '#45302a', face: '#7b6353', edge: '#9d8570' } },
        open: { len: [0.046, 0.064], rad: 0.004, flowers: 88, gold: '#d2c765', scale: '#8a7d42', rim: '#b8ab60', axis: '#a3a562' },
        late: { len: [0.044, 0.058], rad: 0.003, flowers: 60, gold: '#ab9763', scale: '#675037', rim: '#8e764c', axis: '#7a6444' },
        sit: { bud: [0.2, 300, 0.2], rest: [0.4, 340, 0.35], flower: [0.5, 440, 0.45], late: [0.15, 150, 0.15] },
      },
      cones: {
        len: 0.075, wid: 0.09, each: [5, 7, 4, 6, 8], bunch: 0.036, stem: [0.011, 0.019], old: 4, wood: '#8a7257', fresh: '#93a35a',
        cone: { len: 0.0135, rad: 0.0046, scales: 40, skew: 0.88, blunt: 0.46, plate: [1.7, 1.75] },
        looks: { flower: { open: 1.0, foot: '#2a1a12', face: '#4c3322', edge: '#8a6c4c' }, green: { open: 0.06, foot: '#57702c', face: '#8aa446', edge: '#b9c67a' },
                 fruit: { open: 0.5, foot: '#40281a', face: '#7a5636', edge: '#cbb48e' }, held: { open: 0.95, foot: '#2c1a10', face: '#6c4a2e', edge: '#c39c6a' } },
        sit: { flower: [0.13, 120, 0.1], green: [0.26, 380, 0.24], fruit: [0.3, 400, 0.28], held: [0.34, 320, 0.3] },
      },
    },
    'alnus incana': {
      young: 0.3,
      tassels: {
        len: 0.1, wid: 0.1, each: [4, 3, 5, 3, 4], again: 3, green: true, spring: ['flower', 'late'], stalk: 0.03, splay: 0.4, nod: 0.35, stem: 0.005, wood: '#7d7068', small: '#6e2028',
        shut: { len: 0.022, rad: 0.0029, scales: 58, skew: 0.78, blunt: 0.34, plate: [1.9, 1.6] },
        looks: { bud: { open: 0.05, foot: '#5f5038', face: '#87834e', edge: '#a59a68' }, rest: { open: 0.05, foot: '#3f2923', face: '#735448', edge: '#937568' } },
        open: { len: [0.048, 0.07], rad: 0.0044, flowers: 100, gold: '#c8b06e', scale: '#66482f', rim: '#9a7b4e', axis: '#8c7d50' },
        late: { len: [0.048, 0.064], rad: 0.0031, flowers: 62, gold: '#947a52', scale: '#4d3524', rim: '#77603f', axis: '#6b533a' },
        sit: { bud: [0.2, 300, 0.2], rest: [0.45, 380, 0.35], flower: [0.6, 500, 0.5], late: [0.15, 150, 0.15] },
      },
      cones: {
        len: 0.075, wid: 0.09, each: [4, 6, 3, 5, 7], bunch: 0.034, stem: [0.006, 0.013], old: 4, wood: '#7c6f68', fresh: '#8f9f4a', ripe: 4, shield: true,
        cone: { len: 0.0128, rad: 0.0048, scales: 44, skew: 0.88, blunt: 0.46, plate: [1.7, 1.75] },
        looks: { flower: { open: 0.9, foot: '#17100c', face: '#33231b', edge: '#4c382c' }, green: { foot: '#6b7f22', face: '#a9bc3c', edge: '#c3d15e' },
                 fruit: { open: 0.34, foot: '#4a2620', face: '#80503f', edge: '#a2705c' }, held: { open: 0.85, foot: '#170f0b', face: '#35251d', edge: '#544032' } },
        sit: { flower: [0.13, 120, 0.1], green: [0.28, 400, 0.26], fruit: [0.3, 400, 0.28], held: [0.36, 320, 0.32] },
      },
    },
    'corylus cornuta': {
      young: 0.4,
      along: {
        len: 0.22, wid: 0.19, nodes: 6, again: 5, spring: ['flower', 'late'], twigA: '#7d6650', twigB: '#8f6b4c', budFoot: '#5e4632', bud: '#a5805a',
        many: [1, 0, 2, 1, 0, 1, 1, 0], shutMany: [2, 1, 0, 3, 1, 0, 2, 0],
        shut: { len: 0.021, rad: 0.0026, scales: 54, skew: 0.8, blunt: 0.33, plate: [1.9, 1.5] },
        looks: { rest: { open: 0.05, foot: '#5d4a37', face: '#8d775a', edge: '#ab9674' } },
        open: { len: [0.042, 0.062], rad: 0.0037, flowers: 88, gold: '#d6cb80', scale: '#a5905a', rim: '#c9ba84', axis: '#ada467' },
        late: { len: [0.04, 0.056], rad: 0.0028, flowers: 58, gold: '#b39c6c', scale: '#775f40', rim: '#a0875c', axis: '#877050' },
        thread: '#dd1f68', threadTip: '#f0508c', scaleBud: '#8f9a45',
        sit: { rest: [0.6, 520, 0.55], flower: [0.68, 560, 0.6], late: [0.2, 200, 0.2] },
      },
      nuts: {
        len: 0.085, wid: 0.12, each: [1, 2, 1, 2, 2], stalk: 0.013, bulb: 0.0085, beak: [0.024, 0.036], wood: '#7f8f4c',
        looks: { green: { deep: '#4f6a2c', face: '#7f9c48', rib: '#a3b96a', hair: '#b4c684', end: '#84904c' }, fruit: { deep: '#6f5230', face: '#a3865a', rib: '#c6ae80', hair: '#cdb98c', end: '#866640' } },
        sit: { green: [0.1, 240, 0.12], fruit: [0.1, 240, 0.12] },
      },
    },
    'populus tremuloides': {
      young: 0.3,
      fur: {
        len: 0.17, wid: 0.2, nodes: [0.16, 0.4, 0.63, 0.83, 1], many: [[0, 1, 2, 3, 0], [1, 0, 2, 2, 0], [0, 2, 1, 4, 0], [1, 1, 0, 3, 0], [0, 1, 3, 2, 0]],
        twigA: '#857f70', twigB: '#5f4a3f', scale: '#451a10', rim: '#7f3d22', tip: '#b9b264', leaf: '#a9b86a',
        side: [0.0072, 0.0022], full: [0.0085, 0.0036], end: [0.0095, 0.0025],
        male: { len: [0.026, 0.044], core: 0.0027, fur: 0.0056, bract: '#3b2a26', red: '#7a2b36', silver: '#c4c1bd' },
        female: { len: [0.03, 0.05], core: 0.0021, fur: 0.0043, bract: '#4a382f', red: '#9c3a48', silver: '#c6c7bd' },
        strings: { len: [0.055, 0.085], axis: '#b4c27a', pods: 58, pod: [0.0062, 0.0015], green: '#9ab84c', pale: '#c3d482', stigma: '#d8dba0', bract: '#6a5440' },
        seed: { open: [0, 0.45, 0, 0.6, 0.25], cotton: '#f4f2ec', husk: '#a79c5c', husked: '#7d6a3c' },
        sit: { rest: [0.9, 900, 0], flower: [0.62, 860, 0.55], green: [0.4, 860, 0.4] },
      },
    },
  };

  // The Swedish Columnar Aspen (V5.39, F585): a garden's own aspen, and one male tree many times over. His tassels are half as long again.
  const ASPEN = KINDS['populus tremuloides'].fur;
  KINDS['populus tremula'] = { young: 0.3, sexes: ['male'], fur: Object.assign({}, ASPEN, { twigA: '#8f8a7c', twigB: '#6f5d48', scale: '#4a2a1a', rim: '#8a5a34',
    male: Object.assign({}, ASPEN.male, { len: [0.04, 0.068], core: 0.0031, fur: 0.0062, red: '#8a3a44' }) }) };

  // Nearly gone, or too young to bear any.
  const none = (p, T) => (p.opacity == null ? 1 : p.opacity) < 0.25 || !!(p.drawn && p.drawn.mature_h && p.height_m < T.young * p.drawn.mature_h);

  // ── the catkins ──

  // One open tassel down `line`: a hundred small flowers in close spirals, each
  // three anthers under a shield that stands off a little at its lower edge. It
  // is loose, so between the shields the gold shows. The lighter build is a cob
  // of four corners, in and out by turns (two crossed ribbons, a poplar's, are
  // cheaper, and from a metre and a half were flat and wavy-edged).
  function tassel(B, line, S, rnd) {
    const gold = rgb(S.gold), scale = rgb(S.scale), rim = rgb(S.rim), round = (k) => S.rad * Math.min(1, 0.62 + 5 * k) * (k > 0.9 ? 1 - 5.5 * (k - 0.9) : 1);
    if (!B.whole()) {
      cob(B.pig, line, (k) => round(k) * 1.06, 4, 7, 0.3, (k, up) => handLit(up ? handMix(gold, rim, 0.35) : handMix(gold, scale, 0.75), 0.3));
      return;
    }
    handTube(B.pig, line, (k) => round(k) * 0.4, 4, handLit(rgb(S.axis), 0.2), 0.5);
    for (let i = 0; i < S.flowers; i++) {
      const k = 0.012 + 0.98 * (i + 0.5) / S.flowers, q = handAlong(line, k), f = handRing(q.dir, i * 2.39996 + 0.35 * rnd(), 1.5708), r = round(k);
      const side = _hdCross(q.dir, f.r), own = 0.78 + 0.4 * rnd();
      for (let j = -1; j < 2; j++) {
        const a = j * 0.8 + 0.6 * (rnd() - 0.5), t = _hdUnit(_hdAdd(_hdMul(f.r, Math.cos(a)), _hdAdd(_hdMul(side, Math.sin(a)), _hdMul(q.dir, 0.25 + 0.5 * rnd()))));
        const c = _hdMul(gold, own * (0.85 + 0.3 * rnd())), u = _hdCross(t, _hdAdd(q.dir, _hdMul(side, 0.8 * (rnd() - 0.5))));
        handKite(B.pig, _hdAdd(q.at, _hdMul(f.r, r * 0.3)), t, _hdUnit(u), r * 0.66, r * 0.36, 0.7, handLit(_hdMul(c, 0.62), 0.3), handLit(c, 0.4));
      }
      const t = _hdUnit(_hdAdd(q.dir, _hdMul(f.r, 0.28 + 0.3 * rnd()))), wide = r * (0.62 + 0.18 * rnd());
      handKite(B.pig, _hdAdd(q.at, _hdAdd(_hdMul(f.r, r * 0.84), _hdMul(q.dir, -0.3 * wide))), t, side, wide * 1.15, wide, 0.5, handLit(_hdMul(scale, own), 0.12), handLit(_hdMul(rim, own), 0.2));
    }
  }

  // A cone or a shut catkin: every scale of it (22t-cones.js woodyCone); in the
  // lighter build a studded rod in their colours. (A dozen large scales instead,
  // as a spruce's lighter cone has, made a thing of two centimetres a folded leaf.)
  function scaly(B, at, ax, K, L, turn, size, bow, shield) {
    if (B.whole()) { woodyCone(B, at, ax, K, L, turn, size, bow, shield); return; }
    const big = size * (L.small || 1), open = L.open || 0, foot = rgb(L.foot), face = rgb(L.face), edge = rgb(L.edge);
    cob(B.pig, handPath(at, ax, _hdUnit(bow ? _hdAdd(ax, bow) : ax), K.len * big, 4, 1),
        (k) => K.rad * big * (1 + 0.4 * open) * Math.pow(Math.max(0, Math.sin(Math.PI * Math.pow(0.05 + 0.95 * k, K.skew))), K.blunt), 5, K.len > 0.02 ? 5 : 4, 0.08 + 0.3 * Math.min(1, open),
        (k, up) => handLit(up ? handMix(face, edge, 0.4) : handMix(foot, face, 0.5), 0.15));
  }

  // One shut, as it stands from the summer before until it flowers.
  function shut(B, at, ax, S, L, own, bow) { scaly(B, at, ax, S.shut, L, own() * 6.28, (0.84 + 0.32 * own()) * (L.long || 1), bow); }

  // A birch's or an alder's, at a twig's end. Shut, they stand stiff off its
  // tip. Open, they hang from it: a birch's from the tip itself, an alder's
  // from a bare stalk that goes on from the twig and bends over (`stalk`), with
  // its small dark-red female ones at the stalk's foot (`small`).
  function tips(B, o, S) {
    const own = ownOf(o), first = own(0), n = S.each[o.v % S.each.length], open = o.stage === 'flower' || o.stage === 'late', spin = first() * 6.283;
    const wood = handLit(rgb(S.wood), 0.1), lean = 0.5 * (first() - 0.5);
    const root = S.stalk ? handPath([0, 0, 0], open ? [lean, 0.15, 0.9] : [lean, 1, 0], open ? [lean * 0.4, 1, 0.1] : [lean, 0.8, -0.55], S.stalk, B.n(5, 2), 0.7) : null;
    if (root) handTube(B.pig, root, (k) => 0.0011 - 0.0004 * k, B.n(5, 3), wood, 0.6);
    for (let j = 0; j < n; j++) {
      const r = own(j + 1), q = root ? handAlong(root, 1 - 0.8 * j / Math.max(1, n)) : { at: [0, 0, 0], dir: [0, 1, 0] }, a = spin + (root ? j * 2.39996 : j * 6.2832 / n) + 0.5 * (r() - 0.5);
      if (open) {
        const S1 = o.stage === 'late' ? S.late : S.open, c = Math.cos(a), s = Math.sin(a), sway = o.stage === 'late' ? 0.5 : 0.16;
        tassel(B, handPath(q.at, _hdUnit([0.95 * c, 0.3, 0.95 * s]), _hdUnit([0.07 * c + sway * (r() - 0.5), 1, 0.07 * s + sway * (r() - 0.5)]), span(S1.len, r()), B.n(9, 5), 0.42), S1, r);
        continue;
      }
      const f = handRing(q.dir, a, j || !root ? S.splay + 0.3 * (r() - 0.5) : 0.12), ax = _hdUnit(_hdAdd(f.t, [0, 0, -S.nod])), foot = _hdAdd(q.at, _hdMul(ax, S.stem));
      handTube(B.pig, [q.at, foot], 0.0007, B.n(4, 3), wood);
      shut(B, foot, ax, S, S.looks[o.stage] || S.looks.rest, r, [0, 0, -0.2]);
    }
    if (!S.small || o.stage !== 'flower') return;
    for (let j = 0; j < 3; j++) {
      const q = handAlong(root, 0.12 + 0.16 * j), f = handRing(q.dir, spin + 1.3 + j * 2.2, 0.9), ax = _hdUnit(_hdAdd(f.t, [0, -0.7, 0]));
      handTube(B.pig, [q.at, _hdAdd(q.at, _hdMul(ax, 0.005))], 0.0005, 3, wood);
      handLathe(B.pig, _hdAdd(q.at, _hdMul(ax, 0.0048)), ax, handEgg(0.0055, 0.0011, B.n(5, 2), 0.8, 0.7), B.n(5, 3), (k, an) => handLit(_hdMul(rgb(S.small), 0.8 + 0.35 * Math.sin(k * 14 + an * 2)), 0.25));
    }
  }

  // The hazel's: a length of its bare twig, a bud at each bend of it, catkins
  // under some of them, and in flower a tuft of red threads out of others.
  function strung(B, o, S) {
    const own = ownOf(o), open = o.stage !== 'rest', L = twigOf(o.v, o.H, open ? S.open.len[1] : S.shut.len, S.len), dn = plumb(o.v), n = Math.max(3, Math.round(S.nodes * o.H / S.len));
    const pts = [[0, 0, 0]], r0 = own(0);
    for (let i = 1; i <= n; i++) pts.push([(i % 2 ? 1 : -1) * 0.0024, L * i / n, 0.003 * (r0() - 0.5)]);
    handTube(B.pig, pts, (k) => 0.0016 - 0.0006 * k, B.n(6, 3), (k) => handLit(handMix(rgb(S.twigA), rgb(S.twigB), k), 0.08), 1);
    for (let i = 1; i <= n; i++) {
      const r = own(i), at = pts[i], end = i === n, out = _hdUnit([(i % 2 ? 1 : -1) * (end ? 0.15 : 1), end ? 1 : 0.7, 0.5 * (r() - 0.5)]), few = open ? S.many : S.shutMany, of = Math.round(i * S.nodes / n);
      const m = (o.stage === 'late' && (2 * of + o.v) % 5 === 1) || past(o.v, o.H, at[1], open ? S.open.len[1] : S.shut.len) ? 0 : few[(of + o.v * 3) % few.length], red = o.stage === 'flower' && !m && r() < 0.75;
      const bud = red ? [rgb(S.budFoot), rgb(S.scaleBud)] : [rgb(S.budFoot), rgb(S.bud)], size = 0.0048 * (0.85 + 0.35 * r());
      handLathe(B.pig, _hdAdd(at, _hdMul(out, 0.0004)), out, handEgg(size, size * 0.32, B.n(5, 2), 0.85, 0.8), B.n(6, 3), (k, a) => handLit(handMix(bud[0], bud[1], 0.25 + 0.6 * k + 0.2 * Math.sin(a * 3 + k * 9)), 0.12));
      if (red) {
        const from = _hdAdd(at, _hdMul(out, size * 0.9));
        for (let j = 0, many = B.n(11, 4); j < many; j++) {
          const f = handRing(out, j * 2.39996 + r(), 0.35 + 0.75 * (j + 0.5) / many);
          handSheet(B.pig, from, f.t, f.r, { len: 0.0046 * (0.75 + 0.5 * r()), wid: B.n(0.0006, 0.0012), rows: B.n(2, 1), cols: 1, profile: (x) => 1 - 0.55 * x, bend: [0.3 * (r() - 0.5), 0.9 * (r() - 0.5)],
                                             col: (x) => handLit(handMix(rgb(S.thread), rgb(S.threadTip), x), 0.55) });
        }
      }
      for (let j = 0; j < m; j++) {
        const q = own(100 * i + j), a = (j - (m - 1) / 2) * 0.55 + 0.25 * (q() - 0.5);
        const off = _hdUnit([(i % 2 ? 1 : -1) * Math.cos(a) * 0.8, 0.5 + Math.sin(a), 0.4 * (q() - 0.5)]), from = _hdAdd(at, _hdMul(off, 0.0014));
        if (open) {
          const S1 = o.stage === 'late' ? S.late : S.open, sway = o.stage === 'late' ? 0.45 : 0.14;
          tassel(B, handPath(from, _hdUnit(_hdAdd(_hdMul(off, 0.8), _hdMul(dn, 0.6))), _hdUnit(_hdAdd(dn, [sway * (q() - 0.5), sway * (q() - 0.5), sway * (q() - 0.5)])), span(S1.len, q()), B.n(9, 5), 0.42), S1, q);
        } else {
          const ax = _hdUnit(_hdAdd(_hdMul(off, 0.75), _hdMul(dn, 0.55)));
          handTube(B.pig, [from, _hdAdd(from, _hdMul(ax, 0.003))], 0.0006, B.n(4, 3), handLit(rgb(S.twigB), 0.1));
          shut(B, _hdAdd(from, _hdMul(ax, 0.003)), ax, S, S.looks.rest, q, _hdMul(dn, 0.25));
        }
      }
    }
  }

  // ── the cones ──

  // A birch's. In flower a slender green one or two standing up; from then one
  // or two at a leafy shoot's end, hanging (or, `stiff`, standing out from it);
  // and once the leaves are off, along the last of the bare twig, plumb.
  function birchCones(B, o, S) {
    const own = ownOf(o), L = S.looks[o.stage], st = o.stage, r0 = own(0), wood = handLit(rgb(S.twig), 0.1), K = (st === 'held' && S.worn) || S.cone;
    if (st === 'held') {
      const dn = plumb(o.v), n = S.held[o.v % S.held.length];
      for (let i = 0; i < n; i++) {
        const y = twigOf(o.v, o.H, K.len, S.len) * (0.14 + 0.84 * (i + 0.25 + 0.5 * r0()) / n), m = past(o.v, o.H, y, K.len) ? 0 : S.crowd[(i + o.v) % S.crowd.length], spin = r0() * 6.283;
        for (let j = 0; j < m; j++) {
          const r = own(10 * i + j + 1), a = spin + j * 2.2, out = [Math.cos(a), 0, Math.sin(a)];
          const from = [0, y + 0.004 * j, 0], foot = _hdAdd(from, _hdMul(_hdUnit(_hdAdd(out, _hdMul(dn, 0.9))), S.stalk * (0.8 + 0.4 * r())));
          handTube(B.pig, [from, foot], 0.0007, B.n(4, 3), wood);
          scaly(B, foot, _hdUnit(_hdAdd(dn, _hdAdd(_hdMul(out, 0.22), [0.2 * (r() - 0.5), 0.2 * (r() - 0.5), 0.2 * (r() - 0.5)]))), K, L, r() * 6.28, 0.8 + 0.4 * r());
        }
      }
      return;
    }
    const n = st === 'flower' ? 1 + o.v % 2 : S.each[o.v % S.each.length], spin = r0() * 6.283;
    for (let j = 0; j < n; j++) {
      const r = own(j + 1), a = spin + j * 2.4, c = Math.cos(a), s = Math.sin(a), y = 0.018 * j * (0.7 + 0.5 * r());
      const up = st === 'flower' ? [0.35 * c, 0.75, 0.65] : S.stiff ? [0.95 * c, 0.6, 0.45 + 0.5 * s] : [0.75 * c, 0.5, 0.75 * s];
      const line = handPath([0, y, 0], _hdUnit(up), st === 'flower' || S.stiff ? _hdUnit(up) : _hdUnit([0.12 * c, 1, 0.12 * s]), S.stalk * (st === 'flower' ? 0.4 : 1) * (0.8 + 0.4 * r()), B.n(4, 2), 0.8), end = handAlong(line, 1);
      handTube(B.pig, line, 0.0007, B.n(5, 3), handLit(handMix(rgb(S.twig), rgb(L.face), 0.45), 0.2));
      scaly(B, end.at, st === 'flower' || S.stiff ? _hdUnit(up) : _hdUnit(_hdAdd(end.dir, [0, 0.6, 0])), K, L, r() * 6.28, 0.84 + 0.32 * r(), S.stiff && st !== 'flower' ? [0, 0, -0.35] : null);
    }
  }

  // An alder's: a bunch on a forked woody stalk at the twig's end, each cone on
  // a stem of its own. One twig in five still has last year's among this
  // year's green ones (`old`), and all that is there in flower is last year's.
  function alderCones(B, o, S) {
    const own = ownOf(o), r0 = own(0), n = S.each[o.v % S.each.length], old = o.stage === 'green' && o.v % 5 === S.old, L = S.looks[old ? 'held' : o.stage], spin = r0() * 6.283;
    const fresh = o.stage === 'green' && !old, wood = handLit(rgb(fresh ? S.fresh : S.wood), fresh ? 0.3 : 0.1), lean = 0.7 * (r0() - 0.5);
    const main = handPath([0, 0, 0], _hdUnit([lean, 0.5, 0.75]), _hdUnit([lean * 0.5, 0.9, 0.3]), S.bunch * (0.6 + 0.05 * n), B.n(5, 3), 0.8);
    handTube(B.pig, main, (k) => 0.0013 - 0.0006 * k, B.n(5, 3), wood, 0.6);
    for (let j = 0; j < n; j++) {
      const r = own(j + 1), last = j === n - 1, q = handAlong(main, 0.22 + 0.78 * (j + 0.6) / n), f = handRing(q.dir, spin + j * 2.39996 + 0.5 * (r() - 0.5), last ? 0.15 : 0.85 + 0.3 * (r() - 0.5));
      const stem = handPath(q.at, f.t, _hdUnit(_hdAdd(f.t, [0, 0.45, 0])), span(S.stem, r()) * (last ? 0.5 : 1), B.n(3, 1), 1), end = handAlong(stem, 1);
      handTube(B.pig, stem, 0.0007, B.n(4, 3), wood);
      scaly(B, end.at, end.dir, S.cone, L, r() * 6.28, 0.82 + 0.34 * r(), null, S.shield);
    }
  }

  // ── the hazel's nuts ──

  // A ring carried along `pts`: `rad` and `col` by how far along it is and by which way round.
  function sweep(part, pts, rad, sides, col) {
    const base = part.pos.length / 3, n = pts.length;
    let u = null;
    for (let i = 0; i < n; i++) {
      const k = i / (n - 1), t = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]));
      u = u ? _hdUnit(_hdSub(u, _hdMul(t, _hdDot(u, t)))) : _hdPerp(t);
      const w = _hdCross(t, u);
      for (let j = 0; j < sides; j++) {
        const a = j / sides * 6.2832, r = rad(k, a);
        _hdVert(part, _hdAdd(pts[i], _hdAdd(_hdMul(u, Math.cos(a) * r), _hdMul(w, Math.sin(a) * r))), col(k, a), 9, 0);
      }
    }
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < sides; j++) {
      const a = base + i * sides + j, b = base + i * sides + (j + 1) % sides;
      part.idx.push(a, b, a + sides, b, b + sides, a + sides);
    }
  }

  // One husk from `at`: close over a round nut, then drawn out beyond it into a
  // narrow ribbed tube that opens in a few ragged teeth, and all of it in
  // bristles, longest over the nut.
  function husk(B, at, dir, S, L, r) {
    const beak = span(S.beak, r()), R = S.bulb * (0.92 + 0.16 * r()), long = 2 * R + beak, nut = 2 * R / long, whole = B.whole();
    const pts = handPath(at, dir, _hdUnit(_hdAdd(dir, [0.5 * (r() - 0.5), 0.35, 0.5 * (r() - 0.5)])), long, B.n(16, 6), 1.4);
    const deep = rgb(L.deep), face = rgb(L.face), rib = rgb(L.rib), end = rgb(L.end), neck = 0.38, turn = r() * 6;
    const out = (k) => {
      const s = k / nut, ball = s < 1 ? Math.sqrt(Math.max(0, 1 - Math.pow(2 * s - 0.96, 2) * 0.98)) : 0, tube = neck - 0.12 * Math.min(1, Math.max(0, k - nut) / (1 - nut) * 1.6) + 0.2 * Math.pow(k, 14);
      return R * Math.max(ball, k > 0.5 * nut ? tube : 0.12);
    };
    sweep(B.pig, pts, (k, a) => out(k) * (1 + (k > nut * 0.8 ? 0.09 : 0.03) * Math.cos(9 * a + turn)), whole ? 18 : 5, (k, a) => {
      const line = 0.5 + 0.5 * Math.cos(9 * a + turn + 2 * k), c = handMix(handMix(deep, face, 0.35 + 0.65 * line), rib, line * line * (k > nut * 0.7 ? 0.55 : 0.25));
      return handLit(k > 0.86 ? handMix(c, end, (k - 0.86) * 5) : c, 0.3);
    });
    const tip = handAlong(pts, 1), foot = handAlong(pts, 0);
    for (let i = 0, n = B.n(7, 3); i < n; i++) {
      const f = handRing(tip.dir, turn + i * 6.2832 / n, 0.2 + 0.35 * r());
      handSliver(B.pig, _hdAdd(tip.at, _hdMul(f.r, out(1) * 0.8)), f.t, _hdCross(tip.dir, f.r), beak * (0.12 + 0.16 * r()), R * 0.3, 0, handLit(face, 0.3), handLit(end, 0.3));
    }
    if (!whole) return;
    // Two green bracts where the husk leaves its stalk.
    for (let i = 0; i < 2; i++) {
      const f = handRing(foot.dir, turn + 1 + i * 3, 1.0);
      handSheet(B.pig, foot.at, f.t, f.n, { len: 0.009, wid: 0.0035, rows: 3, cols: 1, profile: handOutline(0.4, 0.5, 1, 0.8), bend: [0.2, 0.7], col: (x) => handLit(handMix(deep, face, x), 0.3) });
    }
    for (let i = 0; i < 9; i++) {
      const a = turn + i * 0.698, edge = [];
      for (let j = 0; j <= 11; j++) {
        const k = 0.03 + 0.9 * j / 11, q = handAlong(pts, k);
        edge.push(_hdAdd(q.at, _hdMul(handRing(q.dir, a, 1.5708).r, out(k) * 0.96)));
      }
      handFringe(B.fuzz, edge, (k) => handRing(handAlong(pts, k).dir, a, 1.25).t, (k) => 0.0024 - 0.0012 * k, () => handLit(rgb(L.hair), 0.7), handRun(HAND_COAT, 0.75, r()), 0.35);
    }
  }

  // One at a shoot's end, or two back to back with their beaks apart.
  function nuts(B, o, S) {
    const own = ownOf(o), r0 = own(0), n = S.each[o.v % S.each.length], L = S.looks[o.stage], a = r0() * 3.1416, lean = 0.4 * (r0() - 0.5);
    const line = handPath([0, 0, 0], _hdUnit([lean, 0.5, 0.6]), [0, 1, 0], S.stalk * (0.8 + 0.5 * r0()), B.n(4, 2), 0.8), end = handAlong(line, 1);
    handTube(B.pig, line, 0.0009, B.n(5, 3), handLit(rgb(S.wood), 0.25), 0.5);
    for (let j = 0; j < n; j++) {
      const r = own(j + 1), s = n === 1 ? 0 : j ? -1 : 1, down = n === 1 ? 1 : o.v % 5 === 4 ? 0.9 : 0.4;
      const dir = _hdUnit([s * Math.cos(a) + 0.4 * (r() - 0.5), down, s * Math.sin(a) + 0.4 * (r() - 0.5)]);
      husk(B, _hdAdd(end.at, _hdMul(dir, 0.0015)), dir, S, L, r);
    }
  }

  // ── the aspen's ──

  // One in fur down `line`: its silk so close that what a person sees is a grey
  // body, mottled where the dark bracts and the red of its anthers (or, a
  // female's, of its stigmas) come through, and hair standing off its edge.
  // (Hair alone over a red core was a red rod in white specks.)
  function furred(B, line, S, r) {
    const silver = rgb(S.silver), bract = rgb(S.bract), red = rgb(S.red), round = (k) => Math.min(1, 0.7 + 4 * k) * Math.pow(Math.max(0.02, 1 - Math.pow(k, 7)), 0.5), turn = r() * 6.283;
    if (!B.whole()) {
      cob(B.pig, line, (k) => (S.core + S.fur * 0.55) * round(k), 5, 6, 0.24, (k, up) => handLit(up ? silver : handMix(silver, handMix(bract, red, 0.3), 0.55), 0.5));
      return;
    }
    const body = (k) => (S.core + S.fur * 0.3) * round(k);
    cob(B.pig, line, body, 9, 13, 0.16, (k, up) => handLit(up ? _hdMul(silver, 0.86) : handMix(silver, r() < 0.4 ? red : bract, 0.35 + 0.35 * r()), 0.45));
    for (let i = 0; i < 40; i++) {
      const k = 0.03 + 0.95 * (i + 0.5) / 40, q = handAlong(line, k), f = handRing(q.dir, turn + i * 2.39996 + 0.4 * r(), 0.75 + 0.3 * r()), at = _hdAdd(q.at, _hdMul(f.r, body(k) * 0.82));
      if (i % 3) handSliver(B.pig, at, f.t, _hdCross(q.dir, f.r), S.fur * (0.4 + 0.25 * r()), 0.0011, 0, handLit(handMix(bract, silver, 0.2), 0.2), handLit(bract, 0.2));
      else handKite(B.pig, at, f.t, _hdCross(q.dir, f.r), S.fur * (0.3 + 0.2 * r()), 0.0011, 0.65, handLit(_hdMul(red, 0.85), 0.25), handLit(red, 0.35));
    }
    for (let j = 0; j < 9; j++) {
      const a = turn + j * 0.698, wide = (k) => (S.core + S.fur * (0.6 + 0.3 * r())) * round(k);
      handFringe(B.fuzz, line, (k) => handRing(handAlong(line, k).dir, a, 1.15 - 0.35 * k).t, wide, () => handLit(_hdMul(silver, 0.9 + 0.14 * r()), 0.6), handRun(HAND_SILK, 0.75, r()), 0);
    }
    for (let j = 0; j < 22; j++) {
      const k = 0.04 + 0.94 * (j + r()) / 22, q = handAlong(line, k), f = handRing(q.dir, turn + j * 2.39996, 0.85 + 0.3 * r());
      handSheet(B.fuzz, _hdAdd(q.at, _hdMul(f.r, S.core * 0.7 * round(k))), f.t, _hdUnit(_hdAdd(f.r, _hdMul(_hdCross(q.dir, f.r), 1.4 * (r() - 0.5)))),
                { len: S.fur * (0.95 + 0.4 * r()), wid: S.fur * 1.2, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => handLit(silver, 0.6) });
    }
  }

  // A female's in May: seed cases like small flasks close along a string. Where
  // they have opened (`burst`, how far down it) they are curled and dry in white cotton.
  function string(B, line, S, seed, burst, r) {
    const whole = B.whole(), green = rgb(S.green), pale = rgb(S.pale), cotton = rgb(seed.cotton), turn = r() * 6.283;
    if (!whole) {
      handFrill(B.pig, line, (k) => (k < burst ? 0.0085 : 0.0056) * (1 - 0.35 * k * k), 9, (k, out) => handLit(k < burst ? (out ? cotton : handMix(cotton, rgb(seed.husk), 0.5)) : handMix(green, pale, out ? 0.7 : 0.1), 0.45));
      return;
    }
    handTube(B.pig, line, (k) => 0.0008 * (1 - 0.4 * k), 4, handLit(rgb(S.axis), 0.3));
    for (let i = 0; i < S.pods; i++) {
      const x = (i + 0.5) / S.pods, q = handAlong(line, 0.03 + 0.96 * x), f = handRing(q.dir, turn + i * 2.39996 + 0.3 * r(), 1.0 - 0.3 * x + 0.2 * (r() - 0.5)), small = (1 - 0.35 * x * x) * (0.88 + 0.24 * r());
      const from = _hdAdd(q.at, _hdMul(f.r, 0.0006));
      if (x < burst) {
        if (i % 2) continue;
        for (const s of [-1, 1]) handKite(B.pig, from, _hdUnit(_hdAdd(f.t, _hdMul(_hdCross(q.dir, f.r), 0.7 * s))), f.r, S.pod[0] * small, 0.0021, 0.5, handLit(rgb(seed.husk), 0.4), handLit(rgb(seed.husked), 0.3));
        continue;
      }
      const c = handLit(handMix(green, pale, r()), 0.4);
      handPod(B.pig, from, f.t, S.pod[0] * small, S.pod[1] * small, 0.34, handLit(pale, 0.4), c, handLit(rgb(S.stigma), 0.45));
      if (i % 3 === 0) handSliver(B.pig, from, handRing(q.dir, turn + i * 2.39996 + 0.5, 1.3).t, q.dir, 0.0032, 0.0014, 0, handLit(rgb(S.bract), 0.2), handLit(rgb(S.bract), 0.2));
    }
    if (!burst) return;
    const part = line.map((_, i) => handAlong(line, burst * i / (line.length - 1)).at);
    cob(B.pig, part, (k) => 0.0052 * Math.pow(Math.sin(Math.PI * (0.08 + 0.84 * k)), 0.6) * (0.8 + 0.35 * r()), 7, 7, 0.28, (k, up) => handLit(_hdMul(cotton, up ? 0.92 : 0.68), 0.7));
    for (let j = 0; j < 7; j++) handFringe(B.fuzz, part, (k) => handRing(handAlong(part, k).dir, turn + j * 0.8976, 1.4).t, (k) => 0.0062 * (0.6 + 0.8 * r()) * (0.6 + 0.4 * Math.sin(3.1 * k)), () => handLit(cotton, 0.85), handRun(HAND_SILK, 0.7, r()), 0);
    for (let j = 0; j < 14; j++) {
      const q = handAlong(part, (j + r()) / 14), f = handRing(q.dir, turn + j * 2.39996, 0.6 + 0.8 * r());
      handSheet(B.fuzz, q.at, f.t, _hdCross(q.dir, f.r), { len: 0.009 * (0.9 + 0.5 * r()), wid: 0.012, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => handLit(cotton, 0.85) });
    }
  }

  // The end of an aspen's twig: its shining buds; in flower, what has come out
  // of the fat ones, hanging; and in May a female's strings under the first leaves.
  function aspen(B, o, S) {
    const own = ownOf(o), st = o.stage, male = o.kind === 'male', M = male ? S.male : S.female, L = twigOf(o.v, o.H, st === 'rest' ? 0.012 : (st === 'green' ? S.strings : M).len[1], S.len), dn = plumb(o.v), cut = o.H / S.len;
    const nodes = cut > 0.7 ? S.nodes : S.nodes.slice(2).map((k) => 1 - (1 - k) * 1.6), many = S.many[o.v % 5].slice(cut > 0.7 ? 0 : 2), scale = rgb(S.scale), rim = rgb(S.rim), r0 = own(0);
    const pts = [[0, 0, 0]].concat(nodes.map((k, i) => [(i % 2 ? 1 : -1) * 0.0016 * (k < 1 ? 1 : 0), L * k - (k < 1 ? 0 : S.end[0]), 0.0014 * (r0() - 0.5)]));
    handTube(B.pig, pts, (k) => 0.0021 - 0.0007 * k, B.n(7, 3), (k) => handLit(handMix(rgb(S.twigA), rgb(S.twigB), Math.min(1, 0.2 + 1.1 * k)), 0.08), 0.4);
    const bud = (at, ax, size) => handLathe(B.pig, at, ax, handEgg(size[0], size[1], B.n(6, 3), 0.62, 0.85), B.n(7, 4), (k, a) => handLit(handMix(scale, rim, 0.15 + 0.5 * k + 0.35 * Math.max(0, Math.sin(a * 2 + 5 * k))), 0.12));
    nodes.forEach((k, i) => {
      const r = own(i + 1), at = pts[i + 1], end = i === nodes.length - 1, az = i * 2.5133 + 0.5 * (r() - 0.5), side = [Math.sin(az), 0, Math.cos(az)];
      const ax = _hdUnit(end ? [0, 1, 0] : _hdAdd(_hdMul(side, 0.45), [0, 1, 0])), foot = _hdAdd(at, _hdMul(end ? [0, 0, 0] : side, 0.0014)), m = past(o.v, o.H, at[1], (st === 'green' ? S.strings : M).len[1]) ? 0 : many[i], size = 0.88 + 0.24 * r();
      if (st === 'rest' || !m) {
        if (end && st === 'green') {
          for (let j = 0, n = B.n(5, 3); j < n; j++) {
            const f = handRing(ax, j * 2.39996 + i, 0.22 + 0.09 * j);
            handLeaf(B, _hdAdd(foot, _hdMul(ax, 0.001)), f.t, f.n, { len: 0.017 - 0.001 * j, wid: 0.0105, peak: 0.42, foot: 0.3, tip: 1.1, rows: 4, cols: 2, fold: 1.0, droop: 0.2, shade: 1.25 });
          }
        }
        bud(foot, ax, (end ? S.end : m ? S.full : S.side).map((x) => x * size));
        return;
      }
      // What it came out of: three or four shining scales standing off round it.
      const out = _hdUnit(_hdAdd(_hdMul(side, 0.9), _hdMul(dn, 0.35)));
      for (let j = 0, n = B.n(4, 2); j < n; j++) {
        const f = handRing(out, j * 6.2832 / n + r(), 0.75 + 0.3 * r());
        handSheet(B.pig, foot, f.t, f.n, { len: S.full[0] * (0.75 + 0.35 * r()), wid: 0.0066, rows: B.n(4, 2), cols: B.n(2, 1), profile: handOutline(0.45, 0.5, 1.1, 0.8), cup: 1.1, bend: [0.25, -0.3], col: (x) => handLit(handMix(scale, rim, 0.1 + 0.75 * x), 0.14) });
      }
      for (let j = 0; j < m; j++) {
        const q = own(100 * (i + 1) + j), f = handRing(out, j * 6.2832 / m + q(), m > 1 ? 0.75 : 0.2), S1 = st === 'green' ? S.strings : M, long = span(S1.len, q());
        const to = _hdUnit(_hdAdd(dn, _hdAdd(_hdMul(f.r, 0.14), [0.16 * (q() - 0.5), 0.16 * (q() - 0.5), 0.16 * (q() - 0.5)])));
        const line = handPath(_hdAdd(foot, _hdMul(f.t, 0.0025)), _hdUnit(_hdAdd(f.t, _hdMul(dn, 0.35))), to, long, B.n(8, 5), 0.45);
        if (st === 'green') string(B, line, S.strings, S.seed, j % 2 ? 0 : S.seed.open[o.v % 5], q); else furred(B, line, M, q);
      }
    });
  }

  // ── their year ──

  // The tassels': made the summer before (`again` months after their last
  // month in flower: green among the leaves at first, where `green`), shut all
  // winter, and `spring` in the first and the last of the months they flower.
  const tasselYear = (T, S) => (p, month) => {
    if (none(p, T)) return '';
    const y = woodyYear(p, month), b = y.bloom;
    if (b === null) return '';
    if (b >= 0 && b <= 1) return b < 0.5 ? S.spring[0] : S.spring[1];
    if (b > 1 && b < S.again) return '';
    return S.green && !y.bare ? 'bud' : 'rest';
  };
  // The cones', which are there all the year: in flower, green, ripe in the
  // months the catalogue records or `ripe` months after flowering, and old.
  const coneYear = (T, S) => (p, month) => {
    if (none(p, T)) return '';
    const y = woodyYear(p, month), b = y.bloom;
    if (y.fruit !== null) { if (y.fruit >= 0 && y.fruit <= 1) return 'fruit'; } else if (b !== null && b >= S.ripe) return 'fruit';
    // Once its recorded months are past, a cone is an old one, and brown.
    return b === null || b < 0 ? 'held' : b <= 1 ? 'flower' : y.fruit > 1 ? 'held' : 'green';
  };
  // An aspen's: her seed is out the month after they flower, and his are gone.
  const aspenYear = (T) => (p, month, kind) => {
    if (none(p, T)) return '';
    const y = woodyYear(p, month), b = y.bloom;
    if (b !== null && b >= 0 && b <= 1) return 'flower';
    if (b !== null && b > 1 && b < 2.5) return kind === 'male' ? '' : 'green';
    return y.bare ? 'rest' : '';
  };
  const nutYear = (T) => (p, month) => {
    if (none(p, T)) return '';
    const y = woodyYear(p, month);
    return y.fruit === null ? '' : y.fruit >= 0 && y.fruit <= 1 ? 'fruit' : y.fruit < 0 && y.bloom > 1 ? 'green' : '';
  };

  const sit = (S, how, back, twig) => ({ share: (s) => (S.sit[s] || [0])[0], most: (s) => (S.sit[s] || [0, 0])[1], ends: (s) => (S.sit[s] || [0, 0, 0])[2], how: how, back: back, twig: twig });
  for (const key in KINDS) {
    const T = KINDS[key], parts = [];
    if (T.tassels) parts.push({ name: 'tassels', len: T.tassels.len, wid: T.tassels.wid, variants: 5, tile: 128, stage: tasselYear(T, T.tassels),
                                sit: sit(T.tassels, (s) => (s === 'flower' || s === 'late' ? 'hang' : 'along'), 0), build: (B, o) => tips(B, o, T.tassels) });
    if (T.along) parts.push({ name: 'catkins', len: T.along.len, wid: T.along.wid, variants: 2 * SLOPES, slopes: RISE, tile: 192, stage: tasselYear(T, T.along),
                              sit: sit(T.along, 'along', 1, 'whole'), build: (B, o) => strung(B, o, T.along) });
    if (T.cones) {
      const alder = !!T.cones.bunch;
      parts.push(Object.assign({ name: 'cones', lasting: true, len: T.cones.len, wid: T.cones.wid, variants: alder ? 5 : 2 * SLOPES, tile: 128, stage: coneYear(T, T.cones),
                                 sit: sit(T.cones, (s) => (alder || s !== 'held' && s !== 'flower' && !T.cones.stiff ? 'hang' : 'along'), (s) => (s === 'held' && !alder ? 1 : 0)),
                                 build: (B, o) => (alder ? alderCones : birchCones)(B, o, T.cones) }, alder ? {} : { slopes: RISE }));
    }
    if (T.nuts) parts.push({ name: 'nuts', len: T.nuts.len, wid: T.nuts.wid, variants: 5, tile: 128, stage: nutYear(T), sit: sit(T.nuts, 'hang', 0), build: (B, o) => nuts(B, o, T.nuts) });
    if (T.fur) parts.push({ name: 'catkins', len: T.fur.len, wid: T.fur.wid, variants: 2 * SLOPES, slopes: RISE, tile: 192, stage: aspenYear(T), alike: ['rest'],
                            sit: sit(T.fur, 'along', 1, (s) => (s === 'rest' ? '' : 'whole')), build: (B, o) => aspen(B, o, T.fur) });
    WOODY_MODELS[key] = Object.assign({ key: key, makes: { flowers: true, fruit: true }, spread: 1, parts: parts }, T.fur ? { kinds: T.sexes || ['female', 'male'] } : {});
  }
})();
