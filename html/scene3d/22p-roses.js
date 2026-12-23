// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── One open flower among the leaves, and what it leaves, made by hand: the
//    Shrubby Cinquefoil and three wild roses (V4.66, F369) ──────────────────
//
// A shrub here is the body the app grows for it (03d-woody.js). This is the one
// part its model sets on that body's shoot ends (22k-woodyparts.js), through its
// year: **a spray**, one to a few flowers, buds and seed cups on stalks of their
// own from the end of a leafy shoot. Built on 15j-byhand.js's pen from
// photographs (iNaturalist photo ids).
//
// **The Shrubby Cinquefoil**, *Dasiphora fruticosa* (the owner: *"Petals should
// be more round than pointy."*):
//   * in flower (89356357, 86982931, 22186391, 470443938): 2.4 to 3 cm across,
//     five petals as wide as they are long and round, their shoulders just
//     touching, bright yellow, in a very shallow cup; some twenty-odd stamens
//     with yellow stalks and orange-brown heads in a ring round a domed, hairy,
//     green-yellow middle; five green pointed sepals and five narrower bracts
//     behind. An old flower is orange-yellow and crumpled. One to three open at a
//     shoot's end, with buds and shut cups beside them, turned every way but
//     mostly up and out, all over the plant (102915988: some hundred to be seen
//     on a dome 70 cm across);
//   * past flower (470443938, 235572426, 435120696): the sepals fold over again
//     into a pleated ball 8 to 10 mm across, green, then tan and pink, the narrow
//     bracts standing out between them;
//   * in winter (373766261, 348172800, 350547125, 59750605): the cups open
//     brown, a five-pointed star round a fuzzy tan button, in bunches of three to
//     nine on the bare twig ends until spring. Nothing is recorded as fruit for
//     it, so this is the part at `rest` and no month is called its fruit.
//
// **Woods' Rose**, *Rosa woodsii* (the owner: *"This one is pretty decent."*):
//   * in flower (316891188, 4560367, 390167645, 210895098, 578675782): 4 to 5 cm
//     across, five petals as wide as they are long, broadest near the end, with a
//     shallow notch, their edges a little crumpled, mauve-pink to magenta-pink
//     and nearly white at the very foot; sixty to eighty stamens in a ring a
//     third of the flower across, pale stalks and golden heads that go brown,
//     round a low yellow dome. One to three to a leafy side shoot, the older ones
//     paler, with long pointed buds, deep pink showing between sepals longer than
//     the bud;
//   * going over (612289177, 40080674): the petals drop and leave a small green
//     hip, five long sepals spread, and a tan tuft of dead stamens;
//   * in fruit (25139074, 237519799, 51899346): a round, glossy, orange-red hip
//     10 to 12 mm through, drawn in to a short neck, its dried sepals pinched
//     together at the end like a beak; one to five on red stalks;
//   * in winter (60276002, 474196270): the same, dark, wrinkled, its sepals brown.
//
// **The Prickly Wild Rose**, *Rosa acicularis*: one flower to a shoot, 5 to 6 cm,
// deeper, cerise to magenta, hardly paler at its foot (675787297, 680107685,
// 511773154); one hip to a shoot, 18 to 20 mm long and 12 through, orange-red,
// drawn to a neck, its dried sepals red-brown, hanging from an arched stalk
// (23130255, 340748542, 416346067), and so all winter, red or grey-brown and
// shrunken (617351335, 334178706, 604317891).
//
// **The Prairie Rose**, *Rosa arkansana*: low; flowers of 4.5 to 5 cm in ones to
// threes, pink that whitens to the middle, notched deeper, some streaked
// (20623605, 78054420, 398505607, 417645045); round hips of 11 to 13 mm, their
// sepals spread wide like a star, not shut to a beak (627886672, 22766736,
// 25088350); in winter dark red, wrinkled, the sepals near black (174917758,
// 103892973).
//
// Estimates, stated (P9): what share of a shrub's shoot ends carry a spray, how
// many buds and cups stand beside a flower, and every colour, read off the
// photographs by eye. The catalogue's colours are not changed.

(function () {
  // What differs from kind to kind. len, wid: the box a spray is built in (m).
  // spread, far, carry: as 22k-woodyparts.js and 22m-cherries.js have them (by
  // stage, [share, most]; `ends`, a crown's picture of a branch end: a rose's shows
  // two or three shoots besides the part's own, so 0.3 is one and under a sixth is
  // none). like: the kind it is, but for what its row says.
  // stem: the end of the shoot the spray stands on, clear of its last leaves (m).
  // sprays: by stage, by variant, what stands on the shoot's end, each [what, the
  // way it leans (radians round the shoot, from the card's side toward the sky),
  // how far it leans from the shoot, its stalk (m)]. No two lean alike, for a
  // flower seen only from its edge is a line.
  // open: the flower: across (m); petal, its outline (`petal` below); lean,
  // how flat it lies; hollow, how far its end rises, and roll, how far its rim
  // turns back again; crumple, how much its edge waves; pale [from, how fast] its
  // foot's colour gives way to its own; shade, how far one petal's tone is from
  // the next's; tuck, how dark it is where the next lies over it; streak, by
  // variant, how strongly its veins are coloured; old [lean, crumple] of one gone
  // over; stamens [how many, how long, how far out they stand, how far they lean, the
  // head's length, how uneven their lengths]; middle [radius, height]; sepal [length, width, how far back]:
  // all by the flower's radius. bud [how long, how thick]; hip: how long, how
  // thick, how much of it is neck, and its beak [length, width, how far it opens]
  // (m): a rose's; cups: a cinquefoil's, which closes its sepals over again.
  const KINDS = {
    'dasiphora fruticosa': {
      len: 0.05, wid: 0.09, spread: 1, back: 0, stem: 0, cups: true,
      sprays: {
        bud: [[['bud', 0.4, 0.5, 0.008], ['bud', 3.4, 0.7, 0.006]], [['bud', 2.6, 0.5, 0.009]], [['bud', 1.6, 0.4, 0.008], ['bud', 4.6, 0.8, 0.006]]],
        flower: [[['flower', 0.4, 1.0, 0.017], ['bud', 3.6, 0.55, 0.011]],
                 [['flower', 2.75, 1.0, 0.018], ['flower', 0.7, 0.62, 0.021], ['cup', 4.7, 0.95, 0.011]],
                 [['flower', 1.6, 0.85, 0.018], ['cup', 4.3, 0.75, 0.013], ['bud', 5.6, 0.6, 0.009]]],
        late: [[['flower', 0.5, 0.95, 0.017], ['cup', 3.3, 0.5, 0.014], ['cup', 4.8, 1.0, 0.011]],
               [['cup', 2.8, 0.55, 0.015], ['cup', 0.6, 0.75, 0.013], ['cup', 4.6, 0.7, 0.011]],
               [['old', 1.8, 0.8, 0.017], ['cup', 4.2, 0.6, 0.014], ['cup', 5.8, 0.8, 0.01]]],
        rest: [[['star', 0.4, 0.75, 0.012], ['star', 2.3, 0.6, 0.015], ['star', 3.9, 0.9, 0.01], ['star', 5.2, 0.55, 0.014]],
               [['star', 2.9, 0.8, 0.013], ['star', 0.9, 0.7, 0.012], ['star', 4.8, 0.7, 0.011]],
               [['star', 1.5, 0.7, 0.014], ['star', 0.1, 1.0, 0.011], ['star', 3.2, 0.95, 0.011], ['star', 4.6, 0.8, 0.013], ['star', 1.0, 0.15, 0.018]]],
      },
      open: { across: 0.027, petal: { wid: 0.88, round: 0.98, far: 0.86, notch: [0.02, 0.3] }, lean: 1.36, hollow: 0.16, crumple: 0.03, roll: 0, shade: 0.05, pale: [0.15, 2.2], old: [-0.3, 5],
              stamens: [26, 0.27, 0.13, 0.75, 0.095], middle: [0.15, 0.13], sepal: [0.6, 0.27, 1.75] },
      cup: 0.0044, star: 0.0056, thread: 0.00042,
      carry: { bud: [0.24, 420], flower: [0.22, 420], late: [0.24, 420], rest: [0.3, 420], ends: { bud: 0.24, flower: 0.2, late: 0.24, rest: 0.16 } },
      petal: ['#ffda00', '#ffd200', '#ffde08'], base: '#efbe00', edge: '#ffe628', old: '#d29a20', stamen: '#f2cf20', anther: '#c08022',
      middle: '#c6b840', middle2: '#a9ac3e', sepal: '#8fa552', sepal2: '#b0b860', bract: '#86a04e', stalk: '#a56a4c',
      cup1: '#aeb95a', cup2: '#c9cc82', tan: '#cfa98a', anther2: '#744629', star1: '#a4683a', star2: '#58331f', bract2: '#674433', button: '#a98a55', wood: '#6f5546',
    },
    'rosa woodsii': {
      len: 0.088, wid: 0.12, spread: 0.7, back: 0, stem: 0.026,
      sprays: {
        bud: [[['bud', 0.5, 0.4, 0.012], ['bud', 3.5, 0.6, 0.01]], [['bud', 2.6, 0.5, 0.012]], [['bud', 1.6, 0.35, 0.013], ['bud', 4.4, 0.7, 0.009]]],
        flower: [[['flower', 0.45, 0.95, 0.022], ['bud', 3.5, 0.5, 0.018]],
                 [['flower', 2.7, 0.95, 0.023], ['flower', 0.8, 0.6, 0.029], ['bud', 4.7, 0.8, 0.016]],
                 [['old', 1.65, 0.85, 0.024], ['bud', 4.3, 0.45, 0.02], ['gone', 5.6, 0.95, 0.016]]],
        late: [[['gone', 0.6, 0.7, 0.02], ['gone', 3.4, 0.6, 0.018]],
               [['old', 2.6, 0.95, 0.023], ['gone', 0.6, 0.6, 0.022], ['green', 4.7, 0.9, 0.017]],
               [['green', 1.8, 0.6, 0.021], ['gone', 4.4, 0.85, 0.018]]],
        fruit: [[['hip', 0.3, 0.75, 0.017], ['hip', 2.9, 0.65, 0.019], ['hip', 4.4, 0.95, 0.016], ['hip', 5.5, 0.35, 0.023]],
                [['hip', 4.2, 1.35, 0.022], ['hip', 5.3, 1.2, 0.02]],
                [['hip', 1.2, 0.45, 0.02], ['hip', 3.9, 0.8, 0.018], ['hip', 5.6, 0.95, 0.016]]],
        held: [[['dry', 0.3, 0.75, 0.017], ['dry', 2.9, 0.65, 0.019], ['dry', 4.7, 0.95, 0.016]],
               [['dry', 4.2, 1.35, 0.022], ['dry', 5.3, 1.2, 0.02]],
               [['dry', 1.2, 0.45, 0.02], ['dry', 4.4, 0.8, 0.018]]],
      },
      open: { across: 0.045, petal: { wid: 0.76, wedge: 0.5, notch: [0.09, 0.3], torn: 0.03 }, lean: 1.22, hollow: 0.3, crumple: 0.07, roll: 0.7, shade: 0.13, tuck: 0.22,
              pale: [0.05, 2.9], old: [0.28, 2.2], stamens: [76, 0.29, 0.08, 0.9, 0.078, 0.66], middle: [0.11, 0.1], sepal: [0.74, 0.17, 1.8] },
      bud: [0.0185, 0.0042], hip: { len: 0.0122, rad: 0.0056, neck: 0.13, beak: [0.0082, 0.0022, 0.1] }, thread: 0.0006,
      carry: { bud: [0.22, 300], flower: [0.22, 300], late: [0.22, 300], fruit: [0.27, 340], held: [0.26, 320], ends: { bud: 0.3, flower: 0.3, late: 0.3 } },
      petal: ['#cf60d8', '#c956cc', '#d67fde'], base: '#fae8fa', edge: '#c550cc', old: '#dba2e2', stamen: '#f6d25c', anther: '#eaa826', anther2: '#96692a',
      middle: '#f0c850', middle2: '#d8ae3e', sepal: '#7c9a55', sepal2: '#a3b375', budpink: '#c8408f', stalk: '#8b8a4e', stalk2: '#8c4448', wood: '#7d3f40',
      green: '#86a558', tuft: '#c79a52', tuft2: '#8b6533', ripe: ['#cb2c1c', '#bf2420', '#d23a20'], shade: '#861a12', glint: '#ffb49c', beak: '#c29a6c', beak2: '#8f6640',
      dry: ['#5c2411', '#6e2a16', '#4a2012'], beakdry: '#6b5236',
    },
    'rosa acicularis': {
      like: 'rosa woodsii', len: 0.09, wid: 0.13, stem: 0.028,
      sprays: {
        bud: [[['bud', 0.5, 0.35, 0.016]], [['bud', 2.6, 0.5, 0.014]], [['bud', 1.6, 0.3, 0.018]]],
        flower: [[['flower', 0.5, 0.9, 0.024]], [['flower', 2.65, 0.65, 0.028], ['bud', 5.0, 0.8, 0.018]], [['flower', 1.65, 1.0, 0.024]]],
        late: [[['gone', 0.6, 0.6, 0.023]], [['old', 2.6, 0.9, 0.024]], [['green', 1.8, 0.55, 0.023]]],
        fruit: [[['hip', 4.5, 2.1, 0.027]], [['hip', 5.4, 1.55, 0.024]], [['hip', 3.7, 1.85, 0.028]]],
        held: [[['dry', 4.5, 2.2, 0.027]], [['dry', 5.4, 1.8, 0.024]], [['dry', 3.7, 2.0, 0.028]]],
      },
      open: { across: 0.054, petal: { wid: 0.84, wedge: 0.48, notch: [0.09, 0.3], torn: 0.025 }, lean: 1.28, hollow: 0.24, shade: 0.16, tuck: 0.26, pale: [0.2, 3], stamens: [88, 0.31, 0.08, 0.96, 0.074, 0.7], sepal: [0.8, 0.15, 1.8] },
      bud: [0.021, 0.0046], hip: { len: 0.0195, rad: 0.0059, neck: 0.17, beak: [0.0125, 0.0026, 0.12] },
      carry: { bud: [0.28, 380], flower: [0.3, 400], late: [0.28, 380], fruit: [0.3, 380], held: [0.24, 300], ends: { bud: 0.3, flower: 0.3, late: 0.3 } },
      petal: ['#d946b0', '#d044b8', '#de62c2'], base: '#f0bfe4', edge: '#cc38a4', old: '#e2a0d4', budpink: '#c22a88',
      ripe: ['#dc4327', '#cf3520', '#e0522e'], shade: '#9a2716', beak: '#a9694d', beak2: '#7d4236', dry: ['#9a2f24', '#4b3a3c', '#662a1e'], beakdry: '#5f463a',
    },
    'rosa arkansana': {
      like: 'rosa woodsii', len: 0.072, wid: 0.126, stem: 0.017,
      sprays: {
        bud: [[['bud', 0.5, 0.4, 0.016], ['bud', 3.6, 0.55, 0.012]], [['bud', 2.6, 0.35, 0.018]], [['bud', 1.6, 0.4, 0.016], ['bud', 4.6, 0.6, 0.012]]],
        flower: [[['flower', 0.5, 0.85, 0.021], ['bud', 3.6, 0.45, 0.022]],
                 [['flower', 2.65, 0.9, 0.021], ['flower', 0.7, 0.55, 0.028]],
                 [['flower', 1.7, 0.8, 0.023], ['old', 4.0, 0.95, 0.02], ['bud', 5.6, 0.5, 0.018]]],
        late: [[['gone', 0.6, 0.7, 0.019], ['green', 3.4, 0.6, 0.017]], [['flower', 2.6, 0.85, 0.022], ['gone', 0.6, 0.6, 0.02]], [['old', 1.8, 0.8, 0.021], ['green', 4.4, 0.7, 0.017]]],
        fruit: [[['hip', 0.5, 0.75, 0.016], ['hip', 2.8, 0.6, 0.018], ['hip', 4.4, 0.75, 0.014]], [['hip', 1.6, 0.4, 0.019]], [['hip', 1.0, 0.75, 0.017], ['hip', 4.0, 0.6, 0.017]]],
        held: [[['dry', 0.5, 0.75, 0.016], ['dry', 3.4, 0.7, 0.016]], [['dry', 1.6, 0.4, 0.019]], [['dry', 1.0, 1.3, 0.018], ['dry', 4.0, 0.9, 0.017]]],
      },
      open: { across: 0.047, petal: { wid: 0.82, wedge: 0.46, notch: [0.12, 0.32], torn: 0.04 }, pale: [-0.16, 2.5], streak: [0.15, 0, 0.6], stamens: [70, 0.29, 0.08, 0.95, 0.076, 0.66] },
      bud: [0.02, 0.0043], hip: { len: 0.0116, rad: 0.006, neck: 0.08, beak: [0.0125, 0.0028, 1.0] },
      carry: { bud: [0.4, 300], flower: [0.45, 320], late: [0.4, 300], fruit: [0.4, 280], held: [0.36, 260], ends: { bud: 0.3, flower: 0.3, late: 0.3 } },
      petal: ['#df72c6', '#d864b8', '#e694d6'], base: '#fff5fc', edge: '#d04eb0', old: '#e8b8e0', budpink: '#d03c92',
      ripe: ['#cf3a26', '#bd2a22', '#d65a38'], beak: '#c08a68', beak2: '#a8604e', dry: ['#74202e', '#862833', '#542029'], beakdry: '#46322c',
    },
  };
  // What is not said of a kind that is `like` another is that one's.
  for (const key in KINDS) {
    const K = KINDS[key], L = KINDS[K.like];
    if (L) KINDS[key] = Object.assign({}, L, K, { open: Object.assign({}, L.open, K.open) });
  }
  let T = KINDS['dasiphora fruticosa'];        // the kind being built

  function colours() {
    if (!T.C) {
      T.C = {};
      for (const name in T) {
        if (typeof T[name] === 'string' && T[name][0] === '#') T.C[name] = handRgb(T[name]);
        else if (Array.isArray(T[name]) && typeof T[name][0] === 'string') T.C[name] = T[name].map(handRgb);
      }
    }
    return T.C;
  }

  // ── small shapes ──────────────────────────────────────────────────────────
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
  function dart(part, p, t, side, len, wid, c0, c1, bk) {
    const at = part.pos.length / 3, h = _hdMul(side, wid / 2);
    _hdVert(part, _hdAdd(p, h), c0, 9, 0, bk); _hdVert(part, _hdAdd(p, _hdMul(t, len)), c1 || c0, 9, 0, bk); _hdVert(part, _hdSub(p, h), c0, 9, 0, bk);
    part.idx.push(at, at + 1, at + 2);
  }

  // A broad petal: a fan from its foot at `o`, along `f.t`, its face to `f.n`,
  // `L` long. S: `wid`, its width by its length. A round one (the cinquefoil's):
  // `round`, 1 a circle that passes through its foot, more a narrower foot; `far`,
  // under 1 its widest part further out. A `wedge` (a rose's): straight sides from
  // its foot, and a broad end, the broader the nearer 0 it is. `notch` [how deep,
  // how wide] at the middle of its end; `torn`, how uneven its rim is, `from` where
  // in that wave it starts.
  // lift(y, x, a): how far it stands off its own plane, all by its length;
  // col(y, a): its colour, y along it and a from one edge (-1) to the other (1).
  function petal(P, o, f, L, S, rows, cols, lift, col, back) {
    const side = _hdCross(f.n, f.t), at = P.pos.length / 3;
    _hdVert(P, o, col(0, 0), 9, 0, back);
    for (let i = 1; i <= rows; i++) {
      for (let j = 0; j <= cols; j++) {
        const a = -1 + 2 * j / cols, th = a * 1.46, s = i / rows;
        const out = s * Math.pow(Math.cos(th), S.wedge || S.round) * (1 - S.notch[0] * Math.exp(-th * th / (S.notch[1] * S.notch[1]))) * (1 + (S.torn || 0) * Math.sin(a * 11 + S.from));
        const y = S.wedge ? out : Math.pow(out * Math.cos(th), S.far), x = out * Math.sin(th) * S.wid;
        _hdVert(P, _hdAdd(o, _hdAdd(_hdAdd(_hdMul(f.t, L * y), _hdMul(side, L * x)), _hdMul(f.n, L * lift(y, x, a)))), col(y, a), 9, 0, back);
      }
    }
    for (let j = 0; j < cols; j++) P.idx.push(at, at + 1 + j, at + 2 + j);
    for (let i = 1; i < rows; i++) {
      for (let j = 0; j < cols; j++) {
        const a = at + 1 + (i - 1) * (cols + 1) + j, e = a + cols + 1;
        P.idx.push(a, e, a + 1, a + 1, e, e + 1);
      }
    }
  }

  // The sepals behind a flower or round a bud: `n` pointed leaves of the calyx.
  function sepals(B, o, ax, r, turn, S, n, c, tip) {
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, turn + k * 6.2832 / n, S[2] + 0.12 * Math.sin(turn * 3 + k * 2.4));
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, r * 0.07)), f.t, f.n, { len: r * S[0], wid: r * S[1], rows: B.n(3, 1), cols: B.n(2, 1), cup: 0.5,
        profile: (x) => (x < 0.3 ? 0.75 + 0.25 * x / 0.3 : Math.pow(Math.max(0, 1 - (x - 0.3) / 0.7), 0.75)), bend: [0, -0.3],
        col: (x) => handLit(handMix(c, tip, x), 0.35) });
    }
  }

  // ── an open flower ────────────────────────────────────────────────────────
  // At `o`, facing along `ax`. `old`: its petals crumpled and gone over.
  function flower(B, o, ax, turn, v, old, rnd) {
    const C = colours(), F = Object.assign({ cups: T.cups }, T.open), P = B.pig, r = F.across / 2 * (0.93 + 0.14 * rnd()), whole = B.whole(), hue = old ? C.old : C.petal[v];
    const rows = whole ? 3 : 1, cols = whole ? (F.cups ? 10 : 12) : 4, streak = F.streak && whole ? F.streak[v] : 0;
    const clip = (x) => Math.max(0, Math.min(1, x));
    for (let k = 0; k < 5; k++) {
      const a = Math.sin(turn * 7 + k * 2.1), b = Math.sin(turn * 11 + k * 3.7), f = handRing(ax, turn + (k + 0.05 * b) * 1.2566, F.lean + 0.1 * a + (old ? F.old[0] * (1 + 0.8 * b) : 0));
      const wave = F.crumple * (old ? F.old[1] : 1), tone = 1 - F.shade * (0.5 + 0.5 * b);
      // Hollow, one edge laid over the next petal's, and its margin waved.
      const lift = (y, x, q) => F.hollow * y * y - F.roll * Math.max(0, y - 0.6) * Math.max(0, y - 0.6) - 0.1 * x + wave * y * y * Math.sin(q * 6 + k * 2 + turn * 3) + (old ? 0.25 * x * x * y : 0);
      // Its own colour from a little way out; the edge's down both sides, or along
      // the veins of a streaked one; and in the shade of the petal laid over it.
      const col = (y, q) => {
        // (The lighter build has no row between foot and rim: its foot is not the pale one.)
        const own = handMix(C.base, hue, clip(F.pale[0] + (whole ? y : 0.35 + 0.65 * y) * F.pale[1]));
        const rim = old ? 0 : F.cups ? 0.35 * Math.max(0, y - 0.6) * (1 - q * q) : Math.max(0.55 * q * q, streak * y * Math.max(0, Math.sin(q * 8.5 + k * 4 + turn)));
        const under = 1 - (F.tuck || 0) * clip(y * 1.6) * clip((q - 0.3) / 0.7), vein = whole ? 1 - (F.cups ? 0.04 : 0.09) * (0.5 + 0.5 * Math.cos(q * 22)) : 1;
        return handLit(_hdMul(handMix(own, C.edge, rim), tone * vein * under), 0.85);
      };
      petal(P, _hdAdd(o, _hdMul(f.r, r * 0.05)), f, r * 0.96 * (1 + 0.03 * a), Object.assign({}, F.petal, { wid: F.petal.wid * (1 + 0.4 * F.shade * b), from: turn * 5 + k * 2.6 }), rows, cols, lift, col);
    }
    const M = F.middle, S = F.stamens;
    if (!whole) {
      handLathe(P, o, ax, [[r * 0.03, r * (S[2] + S[1] * 0.62)], [r * 0.12, r * 0.12], [r * 0.14, 0]], 5, (k) => handLit(handMix(C.anther, C.middle, k * 1.6), 0.4));
      return;
    }
    handLathe(P, o, ax, [[r * 0.01, r * M[0]], [r * M[1] * 0.6, r * M[0] * 0.86], [r * M[1], r * M[0] * 0.4], [r * M[1] * 1.06, 0]], 7, (k, a) => handLit(handMix(C.middle2, C.middle, 0.3 + 0.7 * k + 0.2 * Math.sin(a * 3)), 0.4));
    for (let i = 0; i < S[0]; i++) {
      const ring = (i * 5 % 7) / 6, f = handRing(ax, turn + i * 2.39996, S[3] + 0.45 * (ring - 0.5) + (old ? -0.3 : 0));
      const foot = _hdAdd(o, _hdAdd(_hdMul(f.r, r * S[2] * (0.9 + 0.35 * ring)), _hdMul(ax, r * 0.02))), long = r * S[1] * (1.14 - (S[5] || 0.32) * (1 - ((i * 3) % 5) / 4)), side = _hdCross(ax, f.r);
      dart(P, _hdAdd(foot, _hdMul(f.t, long)), _hdMul(f.t, -1), i % 2 ? side : f.n, long, r * 0.03, handLit(C.stamen, 0.6), handLit(C.stamen, 0.6));
      bead(P, _hdAdd(foot, _hdMul(f.t, long * 0.97)), _hdUnit(_hdAdd(f.t, _hdMul(side, i % 2 ? 0.7 : -0.7))), r * S[4], r * S[4] * 0.36, handLit(old ? C.anther2 : C.anther, 0.3));
    }
    sepals(B, o, ax, r, turn + 0.6283, F.sepal, 5, C.sepal, C.sepal2);
    if (T.cups) sepals(B, o, ax, r, turn, [F.sepal[0] * 0.9, F.sepal[1] * 0.5, F.sepal[2] + 0.1], 5, C.bract, C.sepal);
  }

  // ── the cinquefoil's cups ─────────────────────────────────────────────────
  // Its five sepals folded shut, a pleated ball of radius `r`: a bud with the
  // yellow at its tip, or the cup a flower has dropped from, green going tan
  // (`ripe` 0 to 1). Five narrow bracts stand out between the pleats.
  function ball(B, o, ax, r, turn, ripe, yellow) {
    const C = colours(), P = B.pig, whole = B.whole(), U = _hdPerp(ax), V = _hdCross(ax, U), n = whole ? 10 : 5, at = P.pos.length / 3;
    const rings = whole ? [[0, 0.25], [0.28, 0.78], [0.72, 1], [1.2, 0.9], [1.55, 0.5], [1.68, 0.02]] : [[0, 0.35], [0.7, 1], [1.62, 0.1]];
    const c1 = handMix(C.cup1, C.tan, ripe), c2 = handMix(C.cup2, C.sepal, 0.5 * (1 - ripe));
    rings.forEach((q, i) => {
      const k = i / (rings.length - 1);
      for (let j = 0; j < n; j++) {
        // Each sepal's edge laid over the next, drawn round as it closes.
        const a = turn + j * 6.2832 / n + 0.9 * k * k, fold = whole && j % 2 ? 0.86 : 1;
        const p = _hdAdd(o, _hdAdd(_hdMul(ax, r * q[0]), _hdAdd(_hdMul(U, r * q[1] * fold * Math.cos(a)), _hdMul(V, r * q[1] * fold * Math.sin(a)))));
        const c = whole ? (j % 2 ? _hdMul(c1, 0.6) : c2) : handMix(c1, c2, 0.5);
        _hdVert(P, p, handLit(yellow && k > 0.78 ? handMix(c, C.petal[0], yellow) : k < 0.2 ? handMix(c, C.stalk, 0.3) : c, 0.3), 9, 0);
      }
    });
    for (let i = 0; i < rings.length - 1; i++) for (let j = 0; j < n; j++) { const a = at + i * n + j, b = at + i * n + (j + 1) % n; P.idx.push(a, b, a + n, b, b + n, a + n); }
    for (let k = 0; k < (whole ? 5 : 3); k++) {
      const f = handRing(ax, turn + (k + 0.5) * 6.2832 / (whole ? 5 : 3), 0.75 + 0.25 * Math.sin(k * 2.7 + turn));
      if (whole) handSheet(P, _hdAdd(o, _hdMul(f.r, r * 0.45)), f.t, f.n, { len: r * 1.7, wid: r * 0.42, rows: 2, cols: 1, profile: (x) => (x < 0.5 ? 0.8 + 0.4 * x : 1.6 - 1.4 * x), bend: [-0.2, 0.5], col: (x) => handLit(handMix(C.bract, C.cup2, 0.6 * x), 0.3) });
      else dart(P, _hdAdd(o, _hdMul(f.r, r * 0.3)), f.t, _hdCross(ax, f.r), r * 1.8, r * 0.5, handLit(C.bract, 0.3));
    }
  }

  // The same cup dried and open, as it stands all winter: a brown star round a
  // fuzzy tan button.
  function star(B, o, ax, r, turn, rnd) {
    const C = colours(), P = B.pig, whole = B.whole(), open = 0.62 + 0.34 * rnd(), warm = rnd();
    const inside = handLit(handMix(C.star1, C.star2, 0.45 * warm), 0.3), outside = handMix(C.star2, C.bract2, warm);
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, turn + k * 1.2566, open + 0.15 * Math.sin(k * 3.1 + turn));
      if (whole) {
        handSheet(P, _hdAdd(o, _hdMul(f.r, r * 0.16)), f.t, f.n, { len: r * 1.12, wid: r * 0.84, rows: 3, cols: 2, cup: 0.8, bend: [0.35, -0.65],
          profile: (x) => (x < 0.4 ? 0.62 + 0.38 * x / 0.4 : Math.pow(Math.max(0, 1 - (x - 0.4) / 0.6), 0.8)),
          // Lit along its middle and dark at its foot and its edges, as a dry cup is.
          col: (x, u) => handLit(handMix(handMix(C.star2, inside, Math.min(1, 0.2 + 2.4 * x)), C.star2, 0.6 * u * u + 0.3 * x * x), 0.3), back: () => outside });
        const g = handRing(ax, turn + (k + 0.5) * 1.2566, open + 0.35);
        dart(P, _hdAdd(o, _hdMul(g.r, r * 0.3)), g.t, _hdCross(ax, g.r), r * 0.85, r * 0.26, handLit(outside, 0.15));
      } else dart(P, o, f.t, _hdCross(ax, f.r), r * 1.12, r * 0.95, inside, handLit(outside, 0.2), outside);
    }
    if (whole) handLathe(P, _hdAdd(o, _hdMul(ax, r * 0.08)), ax, [[0, r * 0.26], [r * 0.16, r * 0.3], [r * 0.29, r * 0.17], [r * 0.32, 0]], 7, (k, a) => handLit(handMix(C.star2, C.button, 0.35 + 0.45 * k + 0.35 * Math.sin(a * 3 + 9 * k)), 0.2));
    else dart(P, _hdAdd(o, _hdMul(ax, r * 0.3)), _hdPerp(ax), _hdCross(ax, _hdPerp(ax)), r * 0.35, r * 0.6, handLit(C.button, 0.2));
  }

  // ── the rose's bud, what a flower leaves, and the hip ─────────────────────
  // A little urn: the hip to be, under a bud or a flower that has dropped.
  function urn(B, o, ax, L, R, c) {
    handLathe(B.pig, o, ax, B.whole() ? [[0, R * 0.25], [L * 0.2, R * 0.8], [L * 0.5, R], [L * 0.8, R * 0.72], [L, R * 0.5]] : [[0, R * 0.3], [L * 0.5, R], [L, R * 0.5]], B.n(8, 4), (k) => handLit(_hdMul(c, 0.82 + 0.25 * k), 0.25));
  }
  // Five narrow sepals from the rim of the urn, `lean` from its axis, `bend` more
  // at their ends, their tips long and drawn out.
  function calyx(B, o, ax, R, turn, len, wid, lean, bend, c, tip, loose, rnd) {
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, turn + k * 1.2566, lean + loose * (rnd() - 0.5)), foot = _hdAdd(o, _hdMul(f.r, R)), long = len * (0.88 + 0.24 * rnd());
      if (!B.whole()) { if (k % 2 === 0) dart(B.pig, foot, f.t, _hdCross(ax, f.r), long, wid * 1.3, handLit(c, 0.3), handLit(tip, 0.3)); continue; }
      handSheet(B.pig, foot, f.t, f.n, { len: long, wid: wid, rows: 4, cols: 1, bend: [0, bend + loose * (rnd() - 0.5)],
        profile: (x) => (x < 0.22 ? 0.75 + 1.1 * x : x < 0.75 ? 1 - 1.35 * (x - 0.22) : 0.28 * (1 - (x - 0.75) * 2.4)), col: (x) => handLit(handMix(c, tip, x), 0.35) });
    }
  }
  function roseBud(B, o, ax, turn, big, rnd) {
    const C = colours(), L = T.bud[0] * big, R = T.bud[1] * big, up = _hdAdd(o, _hdMul(ax, L * 0.27));
    urn(B, o, ax, L * 0.3, R * 0.68, C.sepal);
    // The petals rolled up, their colour seen from half way between the sepals and
    // at the tip; below that it is green.
    handLathe(B.pig, up, ax, B.whole() ? [[0, R * 0.6], [L * 0.16, R], [L * 0.36, R * 0.8], [L * 0.56, R * 0.38], [L * 0.7, 0]] : [[0, R * 0.7], [L * 0.24, R], [L * 0.7, 0]], B.n(8, 4),
              (k) => handLit(handMix(C.sepal, handMix(C.budpink, C.petal[0], 0.35 * k), Math.max(0, Math.min(1, 4 * k - 1))), 0.5));
    calyx(B, up, ax, R * 0.55, turn, L * 0.98, R * 1.9, 0.38, 0.72, C.sepal, C.sepal2, 0.18, rnd);
  }
  // Dropped: a small green hip, its sepals spread, a tuft of dead stamens.
  function gone(B, o, ax, turn, big, tuft, rnd) {
    const C = colours(), H = T.hip, L = H.len * 0.62 * big, R = H.rad * 0.68 * big, end = _hdAdd(o, _hdMul(ax, L));
    urn(B, o, ax, L, R, C.green);
    calyx(B, end, ax, R * 0.42, turn, T.open.across * 0.36, T.open.across * 0.075, 1.25, -0.25, C.sepal, C.sepal2, 0.7, rnd);
    if (!tuft) return;
    for (let i = 0; i < B.n(26, 4); i++) {
      const f = handRing(ax, turn + i * 2.39996, 0.25 + 0.75 * ((i * 7) % 11) / 10), long = T.open.across * (0.1 + 0.07 * rnd());
      dart(B.pig, _hdAdd(end, _hdMul(f.r, R * 0.3)), f.t, i % 2 ? _hdCross(ax, f.r) : f.n, long, long * B.n(0.24, 1.1), handLit(C.tuft, 0.4), handLit(i % 3 ? C.tuft2 : C.tuft, 0.4));
    }
  }
  // A hip from its stalk at `o`, along `ax`: round, glossy and red, or (`dry`)
  // what the winter leaves of it: dark, wrinkled, its beak brown.
  function hip(B, o, ax, turn, v, dry, rnd) {
    const C = colours(), H = T.hip, P = B.pig, whole = B.whole(), big = 0.9 + 0.2 * rnd(), L = H.len * big * (dry ? 0.94 : 1), R = H.rad * big * (dry ? 0.9 : 1);
    const U = _hdPerp(ax), V = _hdCross(ax, U), n = whole ? 10 : 5, body = 1 - H.neck, at = P.pos.length / 3, sun = _hdUnit([0.3, 0.55, 0.75]);
    const rings = whole ? [[0, 0.18], [0.06, 0.55], [0.21, 0.88], [0.43, 1], [0.66, 0.94], [0.85, 0.7], [1, 0.42]].map((q) => [q[0] * body, q[1]]).concat([[1 - H.neck * 0.4, 0.31], [1, 0.3]]) : [[0, 0.2], [0.45 * body, 1], [1, 0.36]];
    const col = dry ? C.dry[Math.floor(rnd() * 2.99)] : C.ripe[v], wr = dry && whole ? 0.075 : 0;
    rings.forEach((q, i) => {
      for (let j = 0; j < n; j++) {
        const a = j * 6.2832 / n, d = _hdAdd(_hdMul(U, Math.cos(a)), _hdMul(V, Math.sin(a))), rr = R * q[1] * (1 + wr * Math.sin(i * 2.3 + j * 3.9 + turn * 5));
        const face = _hdUnit(_hdAdd(d, _hdMul(ax, (q[0] / body - 0.45) * 1.7))), lit = Math.max(0, Math.min(1, (_hdDot(face, sun) - 0.8) / 0.17));
        const c = handMix(handMix(C.shade, col, dry ? 0.75 : 0.45 + 0.8 * q[1]), C.glint, whole ? lit * (dry ? 0.16 : 0.5) : 0);
        _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(ax, L * q[0]), _hdMul(d, rr))), handLit(i > rings.length - 3 && whole ? handMix(c, C.beak, 0.25) : c, 0.25), 9, 0);
      }
    });
    for (let i = 0; i < rings.length - 1; i++) for (let j = 0; j < n; j++) { const a = at + i * n + j, b = at + i * n + (j + 1) % n; P.idx.push(a, b, a + n, b, b + n, a + n); }
    calyx(B, _hdAdd(o, _hdMul(ax, L * 0.99)), ax, R * 0.26, turn, H.beak[0] * big, H.beak[1], H.beak[2], dry ? -0.12 : 0.05, dry ? C.beakdry : C.beak2, dry ? C.beakdry : C.beak, 0.5, rnd);
  }

  // ── through the year ──────────────────────────────────────────────────────
  function build(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % 3, all = T.sprays[st] || T.sprays.fruit || T.sprays.flower, dry = st === 'rest' || st === 'held', red = st === 'fruit';
    // The end of the shoot: the flowers stand clear of the last leaves on it.
    const top = [0.12 * T.stem * Math.cos(v * 2.1), T.stem, 0.12 * T.stem * Math.sin(v * 2.1)];
    if (T.stem) {
      const c = handLit(dry ? C.wood : red ? C.stalk2 : handMix(C.stalk, C.sepal, 0.4), 0.12);
      if (B.whole()) handTube(B.pig, handPath([0, 0, 0], [0, 1, 0], _hdUnit(top), T.stem, 3, 1), (k) => T.thread * (1.9 - 0.5 * k), 5, c);
      else dart(B.pig, [0, 0, 0], _hdUnit(top), [1, 0, 0], T.stem * 1.2, T.thread * 4, c);
    }
    all[v].forEach((one, i) => {
      const [what, az, lean, long] = one, tilt = lean + 0.16 * (rnd() - 0.5), way = az + 0.3 * (rnd() - 0.5);
      const d1 = [Math.cos(way) * Math.sin(tilt), Math.cos(tilt), Math.sin(way) * Math.sin(tilt)], d0 = _hdUnit(_hdAdd(d1, [0, 1.3, 0]));
      const pts = handPath(T.stem ? top : [0, 0, 0], d0, d1, long * (0.92 + 0.16 * rnd()), B.n(4, 1), 1), end = pts[pts.length - 1];
      const wood = handLit(dry ? C.wood : red ? C.stalk2 : i ? C.stalk : handMix(C.stalk, C.sepal, 0.3), 0.12);
      if (B.whole()) handTube(B.pig, pts, (k) => T.thread * (1.3 - 0.3 * k), 4, wood);
      else dart(B.pig, end, _hdMul(d1, -1), _hdPerp(d1), long, T.thread * 3, wood);
      const turn = rnd() * 6.283;
      if (what === 'flower' || what === 'old') flower(B, end, d1, turn, v, what === 'old', rnd);
      else if (what === 'bud' && !T.cups) roseBud(B, end, d1, turn, (st === 'bud' ? 0.62 : 0.85) + 0.2 * rnd(), rnd);
      else if (what === 'gone' || what === 'green') gone(B, end, d1, turn, what === 'green' ? 1.25 : 0.9 + 0.2 * rnd(), what === 'gone', rnd);
      else if (what === 'hip' || what === 'dry') hip(B, end, d1, turn, v, what === 'dry', rnd);
      else if (what === 'bud') ball(B, end, d1, T.cup * (st === 'bud' ? 0.62 : 0.72 + 0.2 * rnd()), turn, 0, st === 'bud' ? 0.15 : 0.75);
      else if (what === 'cup') ball(B, end, d1, T.cup * (0.94 + 0.16 * rnd()), turn, st === 'late' ? 0.25 + 0.6 * rnd() : 0.1, 0);
      else if (what === 'star') star(B, end, d1, T.star * (0.88 + 0.24 * rnd()), turn, rnd);
    });
  }

  // The cinquefoil's year: in flower for as long as is recorded, its last month
  // with more cups than flowers, and its cups at rest on it until it is in leaf again.
  function cupYear(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return '';       // nearly gone, it carries none
    const y = woodyYear(p, month);
    if (y.bloom === null) return '';
    if (y.bloom >= 0 && y.bloom <= 1) return y.bloom < 1 ? 'flower' : 'late';
    return y.bloom < 0 && y.bloom > -1.5 && !y.bare ? 'bud' : 'rest';
  }

  // A rose's: as the cherries' (22m-cherries.js).
  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return '';
    const y = woodyYear(p, month), within = (x) => x !== null && x >= 0 && x <= 1;
    if (within(y.bloom)) return y.bloom < 1 ? 'flower' : 'late';
    if (within(y.fruit)) return 'fruit';
    if (y.held) return 'held';
    // Between its flowering and its fruit: green, and turning in the month before.
    if (y.bloom !== null && y.bloom > 1 && y.fruit !== null && y.fruit < 0) return y.fruit > -1.5 ? 'turn' : 'green';
    if (y.bloom !== null && y.bloom < 0 && y.bloom > -1.5 && !y.bare) return 'bud';
    return '';
  }

  for (const key in KINDS) {
    const K = KINDS[key];
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: K.spread,
      parts: [{
        name: 'spray', len: K.len, wid: K.wid, variants: 3, far: K.far || 'cross', tile: 128, stage: K.cups ? cupYear : stage,
        sit: { share: (s) => (K.carry[s] || [0, 0])[0], most: (s) => (K.carry[s] || [0, 0])[1], ends: (s) => (K.carry.ends[s] || 0),
               how: 'along', back: K.back },
        build: (B, o) => { T = K; build(B, o); },
      }],
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, cupYear: cupYear, KINDS: KINDS };
})();
