// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Four shrubs of the mountain slopes: the Western Mountain Ash, the
//    Alder-leaved Buckthorn, the Birch-leaved Spirea and the False Box
//    (V5.18, F402), and the Meadowsweet of the wet meadows (V5.19); and a
//    street's tree, the European Mountain Ash (V5.46, F588) ──────────────────
//
// The owner, 28 December 2026: *"Do the wild landscapes and the other crude
// trees"*. What stands on these four through the year:
//
//   * **the Mountain Ash's flowers**, a broad cream dome held over the leaves,
//     made of eight or ten rounded clumps: a hundred or more small flowers with
//     five round petals and a brush of long stamens, and round cream buds on
//     green-yellow stalks among them;
//   * **its berries**, on the same forks: two to four dozen, scarlet on most
//     bunches, orange on some, green with a blush on a few, each with the dark
//     dry star of its flower at the end;
//   * **the European Mountain Ash's**, the same dome and the same berries on a
//     tree: heads of 8 to 12 cm, over its leaves wherever it is in the sun; then
//     forty to a hundred berries of 8 to 9 mm whose weight turns the bunch over
//     and hangs it, yellow-green in July, orange in August, orange-red and then
//     red in fall, and dark red on the bare twigs under the snow till the birds
//     have them;
//   * **the Buckthorn's flowers**, hardly to be seen: two to six yellow-green
//     stars of five points together at the foot of each new leaf, no more than
//     three millimetres across;
//   * **its berries**, one to four at a leaf's foot on thin yellow-green stalks,
//     green, then orange-red, dark red and black on one twig;
//   * **the Spirea's flowers**, a flat dome as broad as a child's hand on the
//     end of every wand, made of seven or eight clumps of tiny white flowers
//     whose stamens stand out past their petals;
//   * **its seed heads**, the same dome in autumn: over a hundred stars of five
//     small upright beaked cases, golden with orange tips on one wand and rust
//     brown on the next, and a purple-brown star of sepals under each;
//   * **the Meadowsweet's spire**, the Birch-leaved Spirea's flower on another
//     frame: rounded clumps on side stalks round an upright axis, long at its foot
//     and short at its top, as tall as a hand is broad. White, its stamens standing
//     out pink-tipped, with round shut buds among them, most at its foot; in August
//     half of it is over and its cases are green; gold and rust in September over
//     leaves still green; dark brown on the bare wands all winter;
//   * **the False Box's flowers**, three to six at every joint of last year's
//     twig, half hidden by its leaves: four blunt petals of dark rose, a pale
//     disc and four cream anthers between them, four millimetres across;
//   * **its new shoots**, a bright yellow-green tip on nearly every twig while
//     it flowers, over leaves that are last year's and dark. An evergreen's
//     leaves are one green the summer through (22f-spraylook.js), so these are
//     a part of their own, and they are what a person sees first of it in June.
//
// Read off (iNaturalist, by number): the Ash's flowers 520527790, 159356,
// 82337659, its berries 331480622, 175472358, 310558482, 94548889, 175472592; the
// European one's flowers 526130014, 673149531, 384949899, its berries 410470014,
// 418600219, 725004865, in winter 177592705, 251494440, 456430683;
// the Buckthorn's flowers 608516675, 579604453, 389123864, its berries
// 8377177, 4219248; the Spirea's seed heads 92781087; the Meadowsweet's
// flowers 615314264 and 405535054, in bud 120726, its seed heads 52047556,
// 247869098 and 7973373, under snow 252165738; the False Box's flowers
// 665469095, 114904, 705281308, what they leave 50372957, 327251130, and its
// new shoots 449334185, 187620436.
//
// Estimates, stated (P9): the share of the shoots that carry any of these, and
// that each month of a season is one stage of it; how the Ash's and the
// Buckthorn's flowers look in the last of their months, the first in part over
// and the second setting small green fruit; the Spirea's flowers, of which no
// photograph here shows one (they are built on its own seed heads, a flower
// where each star of cases stands, white as its record says); that its dry
// heads stand all winter, as those of its kin do; how many of the False Box's
// flowers are over in the last of their months, and that its new shoots have
// greened by then.

(function () {
  const rgb = woodyHue, span = (r, x) => r[0] + (r[1] - r[0]) * x, clip = (x) => Math.max(0, Math.min(1, x));
  const none = (p, young) => (p.opacity == null ? 1 : p.opacity) < 0.25 || !!(p.drawn && p.drawn.mature_h && p.height_m < young * p.drawn.mature_h);

  // A stalk along `line`: a rod near the eye, one sliver further off.
  function stalk(B, line, rad, c0, c1, sides) {
    if (B.whole()) { handTube(B.pig, line, rad, sides || 3, (k) => handLit(handMix(c0, c1, k), 0.25)); return; }
    const a = line[0], b = line[line.length - 1], d = _hdUnit(_hdSub(b, a)), r = typeof rad === 'function' ? rad(0.5) : rad;
    handSliver(B.pig, a, d, _hdPerp(d), _hdLen(_hdSub(b, a)), r * 3, 1, handLit(c0, 0.25), handLit(c1, 0.25));
  }

  // The stalk of one flower of a hundred: two slivers crossed, so that it is there from every side.
  function thread(P, a, b, wide, c0, c1) {
    const d = _hdSub(b, a), t = _hdUnit(d), s = _hdPerp(t);
    for (const side of [s, _hdCross(t, s)]) handSliver(P, a, t, side, _hdLen(d), wide, 1, handLit(c0, 0.3), handLit(c1, 0.3));
  }

  // A round petal, three triangles: `t` the way it goes, `s` across it, `n` its face; `hol`, how far its sides stand up.
  function petal(P, o, t, s, n, L, W, hol, c0, c1) {
    const at = P.pos.length / 3, on = (x, y, z) => _hdAdd(o, _hdAdd(_hdAdd(_hdMul(s, x * W), _hdMul(t, y * L)), _hdMul(n, z * W)));
    _hdVert(P, o, c0, 9, 0); _hdVert(P, on(-0.5, 0.56, hol), c1, 9, 0); _hdVert(P, on(-0.27, 0.97, hol * 0.8), c1, 9, 0); _hdVert(P, on(0.27, 0.97, hol * 0.8), c1, 9, 0); _hdVert(P, on(0.5, 0.56, hol), c1, 9, 0);
    P.idx.push(at, at + 1, at + 2, at, at + 2, at + 3, at, at + 3, at + 4);
  }

  // A small flower as the lighter build has it, square to `ax`: five corners and three triangles. (As a kite each, a head of
  // them two steps away was a handful of paper squares.)
  function plate(P, o, ax, turn, r, c0, c1) {
    const u = _hdPerp(ax), v = _hdCross(ax, u), at = P.pos.length / 3;
    for (let j = 0; j < 5; j++) _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(u, Math.cos(turn + j * 1.2566) * r), _hdMul(v, Math.sin(turn + j * 1.2566) * r))), j % 2 ? c1 : c0, 9, 0);
    P.idx.push(at, at + 1, at + 2, at, at + 2, at + 3, at, at + 3, at + 4);
  }

  // A broad head of many small ones at the end of a stem along `line`: `F.heads` rounded clumps over one low dome, each on a
  // ray that leaves the stem the lower the further out it goes, and in each clump its `n` ends share one point. The stalks are
  // drawn here. Back come the ends: where each is, the way it looks, how far out its clump is, and a number of its own.
  function clumps(B, line, F, n, thick, c0, c1, q) {
    const top = handAlong(line, 1), ax = top.dir, U = _hdPerp(ax), V = _hdCross(ax, U), spin = q() * 6.283, ends = [];
    let left = n;
    for (let h = 0; h < F.heads; h++) {
      const k = Math.sqrt(h / (F.heads - 0.4)), az = spin + h * 2.39996 + 0.25 * (q() - 0.5), away = _hdAdd(_hdMul(U, Math.cos(az)), _hdMul(V, Math.sin(az))), big = 0.88 + 0.26 * q();
      const lean = _hdUnit(_hdAdd(ax, _hdMul(away, F.lean * k))), c = _hdAdd(top.at, _hdAdd(_hdMul(away, (F.out - 0.8 * F.each) * k), _hdMul(ax, F.up * (1 - F.fall * k * k) * (0.92 + 0.16 * q()))));
      const base = _hdSub(c, _hdMul(lean, F.deep)), from = handAlong(line, 1 - F.low * k).at, m = Math.round(left / (F.heads - h)), u = _hdPerp(lean), v = _hdCross(lean, u), turn = q() * 6.283;
      left -= m;
      const mid = _hdAdd(_hdLerp(from, base, 0.55), _hdMul(away, 0.12 * F.out * k));
      stalk(B, [from, mid, base], (t) => thick * (1.7 - 0.5 * t), c0, c1);
      for (let j = 0; j < m; j++) {
        const s = Math.sqrt((j + 0.5) / m), a = turn + j * 2.39996, out = _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a)));
        const at = _hdAdd(c, _hdAdd(_hdMul(out, s * F.each * big), _hdMul(lean, -F.bulge * s * s + 0.18 * F.bulge * (q() - 0.5))));
        ends.push({ at: at, dir: _hdUnit(_hdAdd(lean, _hdMul(out, 0.95 * s))), from: base, k: k, r: q(), a: a });
      }
    }
    return ends;
  }
  // A spire of many small ones up a stem along `line`: `arms` side stalks round it, long at its foot and short at its top, and at
  // the end of each a rounded clump. Back come the ends as `clumps` gives them; those by its foot are the likelier to be shut.
  function spire(B, line, F, n, arms, thick, c0, c1, q) {
    const ends = [], spin = q() * 6.283, load = (h) => 1 - F.less * h;
    let sum = 0;
    for (let i = 0; i < arms; i++) sum += load(i / (arms - 1));
    for (let i = 0; i < arms; i++) {
      const h = i / (arms - 1), at = handAlong(line, F.from + (1 - F.from) * Math.pow(h, 0.85)), f = handRing(at.dir, spin + i * 2.39996 + 0.5 * (q() - 0.5), F.lean * (1 - 0.85 * h * h));
      const size = (1 - F.taper * h) * (0.84 + 0.32 * q()), lean = _hdUnit(_hdAdd(f.t, _hdMul(at.dir, 0.3))), c = _hdAdd(at.at, _hdMul(f.t, F.out * size)), base = _hdSub(c, _hdMul(lean, F.deep * size)), u = _hdPerp(lean), v = _hdCross(lean, u), turn = q() * 6.283;
      stalk(B, [at.at, base], (t) => thick * (1.6 - 0.5 * t), c0, c1);
      for (let j = 0, m = Math.max(2, Math.round(n * load(h) / sum)); j < m; j++) {
        const s = Math.sqrt((j + 0.5) / m), a = turn + j * 2.39996, out = _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a)));
        const p = _hdAdd(c, _hdAdd(_hdMul(out, s * F.each * (1 - 0.3 * h)), _hdMul(lean, -F.bulge * s * s + 0.3 * F.bulge * (q() - 0.5))));
        ends.push({ at: p, dir: _hdUnit(_hdAdd(lean, _hdMul(out, 0.95 * s))), from: base, k: 1 - h, r: 0.8 * q() + 0.2 * (1 - h), a: a });
      }
    }
    return ends;
  }
  // Those of the ends that set a berry, `count` of them, pressed aside until no two are nearer than `gap`.
  function setting(ends, count, gap) {
    const took = ends.slice().sort((a, b) => a.r - b.r).slice(0, count);
    for (let t = 0; t < 14; t++) for (let i = 1; i < took.length; i++) for (let j = 0; j < i; j++) {
      const way = _hdSub(took[i].at, took[j].at), d = _hdLen(way);
      if (d >= gap || d < 1e-7) continue;
      const push = _hdMul(way, (gap - d) / d * 0.5);
      took[i].at = _hdAdd(took[i].at, push); took[j].at = _hdSub(took[j].at, push);
    }
    return took;
  }

  // A berry whose foot is at `o`, `r` its radius: its colour deeper at its foot and under it, a soft light on its upper side.
  // (`hung`: in a bunch that hangs, whose own up is the ground's.)
  function berry(B, o, ax, r, top, low, long, shine, sides, rings, few, hung) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), sun = [0.28, hung ? -0.7 : 0.7, 0.66];
    woodyBall(B.pig, o, ax, 2 * r * long, r, B.n(sides || 8, few ? 4 : 5), B.n(rings || 4, few ? 1 : 2), (k, a) => {
      const t = 2 * k - 1, s = Math.sqrt(Math.max(0, 1 - t * t)), d = _hdDot(_hdAdd(_hdMul(ax, t), _hdAdd(_hdMul(U, Math.cos(a) * s), _hdMul(V, Math.sin(a) * s))), sun);
      const c = handMix(low, top, clip(0.62 + 0.55 * d));
      return handLit(B.whole() ? handMix(c, [1, 1, 1], shine * Math.pow(clip(d), 6)) : c, 0.18);
    });
  }

  // ── the Western Mountain Ash ──────────────────────────────────────────────
  const ASH = {
    young: 0.3, len: 0.105, wid: 0.115,
    flower: { stem: 0.050, out: 0.045, up: 0.025, fall: 0.85, lean: 0.8, heads: 8, each: 0.0158, bulge: 0.0125, deep: 0.017, low: 0.42, n: [96, 84, 104, 90, 100] },
    fruit: { stem: 0.044, out: 0.036, up: 0.022, fall: 0.85, lean: 0.75, heads: 7, each: 0.0165, bulge: 0.011, deep: 0.015, low: 0.42, n: [58, 50, 64, 46, 60], set: [34, 24, 44, 19, 38] },
    tilt: [0.3, 0.05, 0.5, 0.2, 0.65], bow: [0.6, 0.95, 0.4, 0.75, 1.05], thick: 0.00062,
    petal: [0.0041, 0.0041], stamens: 14, reach: [0.0046, 0.0066], shut: [0.0049, 0.0022], open: [0.86, 0.6, 0.94, 0.72, 0.9],
    white: '#faf6e4', shade: '#ebe4c4', eye: '#c3c070', thread: '#f4ecca', head: ['#d2a75e', '#e2c88c', '#bb8c46'], bud: '#f8f2d8', budlow: '#c6bd5e', stem: '#a9ab58', stem2: '#c0c070',
    set: '#a3a55a', spent: '#9a6f40', berry: 0.0043,
    // By variant, what its bunches are: s scarlet, o orange, g green with a blush.
    ripe: ['s', 'o', 's', 'g', 's'], hue: { s: [['#dd2a22', '#c91f24', '#e2411f'], '#96111a'], o: [['#ee7f22', '#e8962c', '#e0601c'], '#b4481a'], g: [['#b9ab52', '#c69a4c', '#d08a48'], '#7f8040'] },
    wood: '#7a4a3a', wood2: '#96604a', star: '#3f2a22', star2: '#6b4a38',
  };
  // A tree's, the European: broader heads, and bunches that hang, by stage: [what hues, how big a berry, what share are left].
  const ROWAN = Object.assign({}, ASH, {
    young: 0.25, len: 0.165, wid: 0.165, hangs: true,
    flower: { stem: 0.102, out: 0.068, up: 0.036, fall: 0.85, lean: 0.85, heads: 10, each: 0.0196, bulge: 0.0135, deep: 0.021, low: 0.3, n: [106, 94, 112, 99, 108] },
    fruit: { stem: 0.074, out: 0.050, up: 0.040, fall: 1.05, lean: 1.0, heads: 9, each: 0.0195, bulge: 0.017, deep: 0.02, low: 0.4, n: [92, 78, 100, 68, 86], set: [88, 74, 96, 64, 82] },
    tilt: [0.2, 0.05, 0.35, 0.15, 0.45], bow: [0.15, 0.3, 0.05, 0.22, 0.1], white: '#fdfbf1', shade: '#f4efda', berry: 0.0046,
    year: { green: ['g', 0.8, 1], turn: ['o', 0.94, 1], fruit: ['s', 1, 1], held: ['w', 0.94, 0.66] },
    hue: { g: [['#a9b552', '#b9b856', '#9aa94a'], '#7c8c3c'], o: [['#e38b30', '#dd762a', '#d9a043'], '#b25f22'], s: [['#d8431f', '#cb321f', '#e05a27'], '#96201a'], w: [['#a92c1e', '#8f231a', '#b53f26'], '#5c1612'] },
    stems: { g: ['#9aa055', '#a9ad62'], o: ['#8f7a4a', '#a08a58'], s: ['#7d4f38', '#93614a'], w: ['#5d463a', '#6f5548'] },
  });

  // One flower: five round petals laid open, a green-yellow eye and a brush of stamens. `old`: its petals dropped, its threads tan.
  function ashFlower(B, e, T, old, q) {
    const P = B.pig, ax = e.dir, turn = e.a, z = 0.9 + 0.2 * e.r, white = handLit(_hdMul(rgb(T.white), 0.95 + 0.06 * q()), 0.7), shade = handLit(rgb(T.shade), 0.6);
    if (!B.whole()) { plate(P, e.at, ax, turn, (old ? 0.0027 : 0.0047) * z, old ? handLit(rgb(T.spent), 0.3) : shade, old ? handLit(rgb(T.set), 0.3) : white); return; }
    for (let k = 0; !old && k < 5; k++) {
      const f = handRing(ax, turn + k * 1.2566 + 0.2 * (q() - 0.5), 1.42 + 0.35 * (q() - 0.4));
      petal(P, _hdAdd(e.at, _hdMul(f.r, 0.0007)), f.t, _hdCross(ax, f.r), f.n, T.petal[0] * z, T.petal[1] * z, 0.16, shade, white);
    }
    if (old) woodyBall(P, _hdSub(e.at, _hdMul(ax, 0.001)), ax, 0.0036 * z, 0.0017 * z, 5, 2, (k) => handLit(_hdMul(rgb(T.set), 0.8 + 0.3 * k), 0.3));
    else handStar(P, _hdAdd(e.at, _hdMul(ax, 0.0009)), ax, turn, 5, [0.0013, -0.0006], null, handLit(rgb(T.eye), 0.4), handLit(rgb(T.eye), 0.4));
    for (let i = 0; i < T.stamens - (old ? 4 : 0); i++) {
      const f = handRing(ax, turn + i * 2.39996, 0.35 + 0.62 * ((i * 0.618) % 1)), side = _hdCross(ax, f.r), long = span(T.reach, q()) * z * (old ? 0.7 : 1), foot = _hdAdd(e.at, _hdMul(f.r, 0.0011));
      const c = rgb(old ? T.spent : T.head[i % 3]), thread = old ? handLit(rgb(T.spent), 0.3) : handLit(rgb(T.thread), 0.6);
      handSliver(P, foot, f.t, i % 2 ? side : f.n, long, 0.00026, 0, thread, thread);
      handSliver(P, _hdSub(_hdAdd(foot, _hdMul(f.t, long)), _hdMul(side, 0.00055)), side, f.t, 0.00125, 0.0010, 1, handLit(c, 0.35), handLit(c, 0.35));
    }
  }
  function ashHead(B, o, T) {
    const own = woodyOwn(o), r = own(0), v = o.v % 5, late = o.stage === 'late', tilt = T.tilt[v], F = T.flower, side = 0.5 * (r() - 0.5);
    const line = handPath([0, 0, 0], [0, 1, 0], _hdUnit([side, Math.cos(tilt), Math.sin(tilt)]), F.stem, 4, 1), c0 = rgb(T.stem), c1 = rgb(T.stem2);
    stalk(B, line, (k) => T.thick * (2.6 - 0.5 * k), c0, c0, 5);
    const ends = clumps(B, line, F, F.n[v], T.thick, c0, c1, r);
    ends.forEach((e, i) => {
      const q = own(i + 1), open = e.r < T.open[v], over = late && q() < 0.62;
      if (B.whole()) thread(B.pig, e.from, e.at, T.thick * 1.7, c0, c1);
      if (open || late) { ashFlower(B, e, T, over, q); return; }
      const z = 0.75 + 0.35 * q(), white = rgb(T.bud), low = rgb(T.budlow);
      woodyBall(B.pig, _hdSub(e.at, _hdMul(e.dir, 0.0022)), e.dir, T.shut[0] * z, T.shut[1] * z, B.n(6, 3), B.n(3, 1), (k) => handLit(handMix(low, white, clip(k * 2.6 - 0.35)), 0.45));
    });
  }
  function ashBunch(B, o, T) {
    const own = woodyOwn(o), r = own(0), v = o.v % 5, Y = T.year && T.year[o.stage], few = Y ? Y[2] : o.stage === 'late' ? 0.58 : 1, bow = T.bow[v], F = T.fruit, kind = Y ? Y[0] : o.stage === 'late' ? 's' : T.ripe[v], H = T.hue[kind];
    // Its weight bows the stem over, out from the plant.
    const line = handPath([0, 0, 0], _hdUnit([0.2 * (r() - 0.5), 1, 0.25]), _hdUnit([0.5 * (r() - 0.5), Math.cos(bow), Math.sin(bow)]), F.stem, 5, 1), wood = rgb(Y ? T.stems[kind][0] : kind === 'g' ? T.stem : T.wood), wood2 = rgb(Y ? T.stems[kind][1] : T.wood2);
    stalk(B, line, (k) => T.thick * (2.7 - 0.5 * k), wood, wood, 5);
    const ends = clumps(B, line, F, F.n[v], T.thick, wood, wood2, r), size = Y ? Y[1] : kind === 'g' ? 0.8 : 1, took = new Set(setting(ends, Math.round(T.fruit.set[v] * few * (!Y && kind === 'g' ? 1.7 : 1)), 1.93 * T.berry * size));
    // Of a tree's hundred those that hang inside are plain ones, and the lighter build has none of them.
    const inside = new Set();
    if (T.hangs) {
      const all = [...took], mid = _hdMul(all.reduce((s, e) => _hdAdd(s, e.at), [0, 0, 0]), 1 / all.length), far = (e) => _hdLen(_hdSub(e.at, mid));
      all.sort((a, b) => far(a) - far(b)).slice(0, Math.max(0, all.length - B.n(66, 58))).forEach((e) => (B.whole() ? inside.add(e) : took.delete(e)));
    }
    ends.forEach((e, i) => {
      const q = own(i + 1), rad = T.berry * size * (0.88 + 0.22 * q()), d = _hdSub(e.at, e.from), way = _hdUnit(d);
      if (!took.has(e)) { if (B.whole() && i % 3 === 0) stalk(B, [e.from, _hdLerp(e.from, e.at, 0.6)], T.thick * 0.7, wood, wood2); return; }
      const foot = _hdSub(e.at, _hdMul(way, rad)), top = rgb(H[0][Math.floor(q() * 3) % 3]), own1 = 0.9 + 0.18 * q();
      if (B.whole() || !T.hangs) stalk(B, [e.from, foot], T.thick * 0.85, wood, wood2);
      const face = _hdUnit(_hdAdd(way, _hdMul(e.dir, 0.5)));
      berry(B, _hdSub(e.at, _hdMul(face, rad)), face, rad, _hdMul(top, own1), _hdMul(rgb(H[1]), own1), 0.98, 0.3, inside.has(e) ? 4 : Y ? 7 : 8, inside.has(e) ? 2 : 4, true, T.hangs);
      if (!B.whole() || inside.has(e)) return;
      // The dry star its flower has left at the end, dark, its five lobes folded in.
      const end = _hdAdd(e.at, _hdMul(face, rad * 0.93));
      handStar(B.pig, _hdAdd(end, _hdMul(face, 0.0001)), face, q() * 6.283, 5, [rad * 0.42, rad * 0.06], [rad * 0.2, rad * 0.08], handLit(rgb(T.star), 0.05), handLit(rgb(T.star2), 0.05));
    });
  }

  // ── at the joints of a twig ───────────────────────────────────────────────
  // Where a leaf stands on the last of a twig: `K.nodes` by variant, [how far along it, how many there]. Each gets `make`.
  function joints(B, o, K, make) {
    const own = woodyOwn(o), r = own(0), scale = Math.min(1, o.H / K.len), turn = r() * 6.283, L = Math.min(0.97 * o.H, K.reach * scale);
    const pts = [0, 0.33, 0.66, 1].map((k) => [K.crook * Math.sin(5 * k + turn), L * k, K.crook * Math.cos(4 * k + turn)]);
    if (K.wood) handTube(B.pig, pts, (k) => span(K.rad, k), B.n(5, 3), (k) => handLit(handMix(rgb(K.wood[0]), rgb(K.wood[1]), k), 0.08), 0.4);
    K.nodes[Math.floor(o.v / woodySlopes().length) % K.nodes.length].forEach(([y, many], i) => {
      const at = handAlong(pts, y);
      for (let j = 0; j < many; j++) make(at, i, j, many, own(20 * i + j + 1), turn);
    });
  }

  // ── the Alder-leaved Buckthorn ────────────────────────────────────────────
  const BUCK = {
    young: 0.3, len: 0.085, wid: 0.04, reach: 0.078, crook: 0.0009, rad: [0.0014, 0.0011],
    nodes: [[[0.08, 7], [0.27, 8], [0.46, 6], [0.66, 5], [0.86, 3]], [[0.14, 8], [0.36, 6], [0.58, 7], [0.8, 4]], [[0.06, 6], [0.22, 8], [0.4, 7], [0.56, 5], [0.74, 5]]],
    stalk: [0.0030, 0.0062], cup: 0.0011, lobe: [0.0022, 0.0016], green: '#ccd169', tip: '#e6e592', eye: '#a9b04a', head: '#e8d274', stem: '#b6c062',
    berries: { len: 0.085, wid: 0.044, reach: 0.078, crook: 0.0009, rad: [0.0014, 0.0011], stalk: [0.0055, 0.0095], r: 0.0037,
               nodes: [[[0.1, 2], [0.32, 3], [0.55, 1], [0.78, 2]], [[0.18, 3], [0.46, 2], [0.7, 1]], [[0.08, 1], [0.26, 3], [0.5, 2], [0.72, 1]]] },
    set: ['#93ab48', '#6f8a34'], hue: [['#2c1c26', '#150d14'], ['#371a22', '#180c12'], ['#a4281f', '#6c1518'], ['#c8562a', '#8f2f1c'], ['#33202c', '#160e15']], dry: '#8a7a4a',
  };

  function buckStars(B, o, T) {
    const late = o.stage === 'late', plumb = woodyPlumb(o.v), P = B.pig;
    joints(B, o, T, (at, i, j, many, q, turn) => {
      const f = handRing(at.dir, turn + i * 2.39996 + (j - (many - 1) / 2) * 0.62, 0.95 + 0.35 * (q() - 0.5)), foot = _hdAdd(at.at, _hdMul(f.r, 0.0011));
      const way = _hdUnit(_hdAdd(f.t, _hdMul(plumb, 0.5 + 0.5 * q()))), end = _hdAdd(foot, _hdMul(_hdUnit(_hdAdd(f.t, way)), span(T.stalk, q()))), z = 0.9 + 0.25 * q(), green = rgb(T.green), tip = rgb(T.tip);
      stalk(B, [foot, end], 0.00028, rgb(T.stem), rgb(T.stem));
      if (late && q() < 0.6) { berry(B, end, way, 0.0014 * z, rgb(T.set[0]), rgb(T.set[1]), 1.05, 0.15, 6, 2); return; }
      if (!B.whole()) { handKite(P, _hdSub(end, _hdMul(f.r, 0.0018 * z)), f.r, _hdCross(way, f.r), 0.0036 * z, 0.0036 * z, 0.5, handLit(green, 0.5), handLit(tip, 0.5)); return; }
      handPod(P, _hdSub(end, _hdMul(way, 0.0009 * z)), way, 0.0017 * z, T.cup * z, 0.7, handLit(rgb(T.stem), 0.3), handLit(green, 0.4), handLit(rgb(T.eye), 0.4));
      for (let k = 0; k < 5; k++) {
        const g = handRing(way, turn + j + k * 1.2566, 1.2 + 0.3 * q()), side = _hdCross(way, g.r);
        handKite(P, _hdAdd(end, _hdMul(g.r, 0.0006 * z)), g.t, side, T.lobe[0] * z, T.lobe[1] * z, 0.3, handLit(green, 0.5), handLit(tip, 0.5));
        const h = handRing(way, turn + j + (k + 0.5) * 1.2566, 0.7);
        handSliver(P, _hdAdd(end, _hdMul(h.r, 0.0006 * z)), h.t, _hdCross(way, h.r), 0.0012 * z, 0.0006 * z, 0, handLit(rgb(T.stem), 0.4), handLit(rgb(T.head), 0.4));
      }
    });
  }
  function buckBerries(B, o, T) {
    const K = T.berries, green = o.stage === 'green', plumb = woodyPlumb(o.v);
    joints(B, o, K, (at, i, j, many, q, turn) => {
      if (o.stage === 'late' && q() < 0.4) return;
      const f = handRing(at.dir, turn + i * 2.39996 + (j - (many - 1) / 2) * 0.95, 1.05 + 0.3 * (q() - 0.5)), foot = _hdAdd(at.at, _hdMul(f.r, 0.0011)), long = span(K.stalk, q()) * (green ? 0.8 : 1);
      const line = handPath(foot, f.t, _hdUnit(_hdAdd(f.t, _hdMul(plumb, 0.8))), long, B.n(3, 1), 1), end = handAlong(line, 1), z = K.r * (green ? 0.74 : 1) * (0.9 + 0.2 * q());
      stalk(B, line, 0.00036, rgb(T.stem), rgb(T.stem));
      const dir = _hdUnit(_hdAdd(f.t, _hdMul(plumb, 0.8))), H = green ? T.set : T.hue[Math.floor(q() * 5) % 5];
      berry(B, end.at, dir, z, rgb(H[0]), rgb(H[1]), 0.98, green ? 0.18 : 0.34, 9, 5);
      if (B.whole()) {                                        // its cup's dry rim at its foot, and the point of its style
        handStar(B.pig, _hdSub(end.at, _hdMul(dir, 0.0002)), dir, turn, 5, [0.0015, 0.0004], null, handLit(rgb(T.stem), 0.2), handLit(rgb(T.dry), 0.2));
        handSliver(B.pig, _hdAdd(end.at, _hdMul(dir, 1.94 * z)), dir, _hdPerp(dir), 0.0008, 0.0005, 0, handLit(rgb(T.dry), 0.1), handLit(rgb(T.dry), 0.1));
      }
    });
  }

  // ── the Birch-leaved Spirea ───────────────────────────────────────────────
  const SPIREA = {
    young: 0.3, len: 0.08, wid: 0.095,
    F: { stem: 0.045, out: 0.036, up: 0.022, fall: 0.85, lean: 0.75, heads: 7, each: 0.0148, bulge: 0.0085, deep: 0.0125, low: 0.5, n: [142, 116, 152, 104, 132] },
    bloom: { out: 0.0325, up: 0.019, each: 0.0138, bulge: 0.0075, n: [156, 134, 164, 126, 148] },              // (in flower: smaller, and closer)
    tilt: [0.1, 0.3, 0.02, 0.4, 0.2], thick: 0.00042,
    petal: [0.0026, 0.0025], stamens: 9, reach: [0.0030, 0.0042], open: [0.92, 0.8, 0.95, 0.66, 0.88], shut: 0.0011,
    white: '#fbfaf4', shade: '#e6e6d2', eye: '#cfd08a', thread: '#fbfaf0', head: ['#ece4cb', '#f6f1e2', '#dccba4'], bud: '#f4efe4', stem: '#a4a05a', stem2: '#b3ad66', tan: '#b99266',
    // By variant, the colour of a head's cases: golden, or gone to rust. [body, foot, tip]
    ripe: [['#d9b035', '#b3922e', '#d4862e'], ['#c9782c', '#9a5a22', '#b0501f'], ['#ddb83c', '#b8993a', '#d8902f'], ['#bb5f2c', '#8c4620', '#9c4220'], ['#d0a534', '#a78a2e', '#cb7a2c']],
    held: [['#8a6340', '#5e4230', '#6b452e'], ['#7d543a', '#543a2c', '#5f3c2a'], ['#90694a', '#634834', '#70492f'], ['#74492f', '#4e3325', '#573523'], ['#866042', '#5b412f', '#684430']],
    set: [['#a9b05a', '#8a9440', '#c08a50'], ['#a2a854', '#838c3c', '#b87c48']], pod: [0.0046, 0.00105], sepal: '#6d3a44', wood: '#8f4a34', wood2: '#a5613c', dead: '#6b4a38',
  };

  // The Meadowsweet's: the same flower, larger, its heads a spire.
  const SWEET = Object.assign({}, SPIREA, {
    len: 0.135, wid: 0.075, arms: [11, 9, 13, 8, 10], stems: [0.104, 0.084, 0.12, 0.07, 0.096],
    F: { from: 0.14, out: 0.0225, each: 0.0112, lean: 1.0, taper: 0.62, less: 0.5, bulge: 0.0052, deep: 0.0085, n: [126, 98, 146, 80, 112] },
    bloom: { out: 0.0165, each: 0.0092, lean: 1.08, bulge: 0.0058, deep: 0.007, n: [128, 98, 146, 78, 112] },
    tilt: [0.06, 0.16, 0.02, 0.24, 0.1], thick: 0.00046,
    petal: [0.0031, 0.0032], stamens: 9, reach: [0.0033, 0.0046], open: [0.8, 0.66, 0.86, 0.42, 0.74], shut: 0.0016, plate: 0.0038,
    white: '#fdfbf7', shade: '#f0e6de', eye: '#d6b25c', thread: '#fbf5ee', head: ['#d9b9a0', '#f2e6d8', '#c49c86'], bud: '#f6f1e8', stem: '#8b8a4c', stem2: '#a5ab62',
    // Olive gold on one wand and rust on the next (52047556, 247869098, 7973373), then dark brown (252165738).
    ripe: [['#b3aa5e', '#8f8a48', '#b0935a'], ['#b08f56', '#8a6e42', '#a27448'], ['#abab64', '#878a4c', '#a8935a'], ['#a87a50', '#82603e', '#95643f'], ['#b39f5c', '#8e7f48', '#aa8752']],
    held: [['#84624f', '#5e453a', '#6b4d3e'], ['#74553f', '#523c30', '#5e4333'], ['#8c6b54', '#66503f', '#735643'], ['#684b3c', '#4a372e', '#553f33'], ['#7e5f4c', '#5b4538', '#674c3d']],
    set: [['#a3b05a', '#84943f', '#b9925a'], ['#9aaa52', '#7c8c3a', '#ad8850']], pod: [0.0043, 0.0011], sepal: '#6f5a34', wood: '#8a4630', wood2: '#9c5a38', dead: '#5f3b28',
  });

  function spireaHead(B, o, T) {
    const own = woodyOwn(o), r = own(0), v = o.v % 5, s = o.stage, cases = s === 'fruit' || s === 'held', F = cases ? T.F : Object.assign({}, T.F, T.bloom), tilt = T.tilt[v], P = B.pig;
    const line = handPath([0, 0, 0], [0, 1, 0], _hdUnit([(T.arms ? 0.15 : 0.4) * (r() - 0.5), Math.cos(tilt), Math.sin(tilt)]), T.arms ? T.stems[v] : F.stem, 4, 1), c0 = rgb(s === 'held' ? T.dead : cases ? T.wood : T.stem), c1 = rgb(s === 'held' ? T.dead : cases ? T.wood2 : T.stem2);
    stalk(B, line, (k) => T.thick * (2.6 - 0.6 * k), c0, c0, 5);
    const n = Math.round(F.n[v] * (cases ? 0.92 : 1)), ends = T.arms ? spire(B, line, F, n, T.arms[v], T.thick, c0, c1, r) : clumps(B, line, F, n, T.thick, c0, c1, r);
    ends.forEach((e, i) => {
      const q = own(i + 1), z = 0.88 + 0.24 * q(), late = s === 'late' && q() < 0.5;
      if (B.whole()) thread(P, e.from, e.at, T.thick * 1.5, c0, c1);
      if (cases || late) { fiveCases(B, e, T, late ? T.set[v % 2] : s === 'held' ? T.held[v] : T.ripe[v], s === 'held' ? 0.42 : 0.3, late ? 0.6 : s === 'held' ? 0.88 : 1, z, q); return; }
      if (e.r > T.open[v]) { woodyBall(P, _hdSub(e.at, _hdMul(e.dir, T.shut * 0.5)), e.dir, T.shut * 2 * z, T.shut * z, B.n(5, 3), B.n(2, 1), (k) => handLit(handMix(rgb(T.eye), rgb(T.bud), clip(k * 2)), 0.45)); return; }
      const white = handLit(_hdMul(rgb(T.white), 0.94 + 0.08 * q()), 0.7), shade = handLit(rgb(T.shade), 0.6);
      if (!B.whole()) { plate(P, e.at, e.dir, e.a, (T.plate || 0.0034) * z, shade, white); return; }
      for (let k = 0; k < 5; k++) {
        const f = handRing(e.dir, e.a + k * 1.2566, 1.3 + 0.3 * (q() - 0.5));
        handKite(P, _hdAdd(e.at, _hdMul(f.r, 0.0004)), f.t, _hdCross(e.dir, f.r), T.petal[0] * z, T.petal[1] * z, 0.62, shade, white);
      }
      handStar(P, _hdAdd(e.at, _hdMul(e.dir, 0.0004)), e.dir, e.a, 4, [0.0008, -0.0003], null, handLit(rgb(T.eye), 0.4), handLit(rgb(T.eye), 0.4));
      for (let j = 0; j < T.stamens; j++) {
        const f = handRing(e.dir, e.a + j * 2.39996, 0.3 + 0.75 * ((j * 0.618) % 1)), side = _hdCross(e.dir, f.r), long = span(T.reach, q()) * z, c = handLit(rgb(T.head[j % 3]), 0.4);
        handSliver(P, _hdAdd(e.at, _hdMul(f.r, 0.0006)), f.t, j % 2 ? side : f.n, long, 0.00016, 1, handLit(rgb(T.thread), 0.6), c);
        handSliver(P, _hdSub(_hdAdd(e.at, _hdMul(f.t, long)), _hdMul(side, 0.00022)), side, f.t, 0.0005, 0.00045, 1, c, c);
      }
    });
  }
  // What a flower leaves: five small cases standing in a ring, each drawn out into a beak, on the star of its sepals.
  function fiveCases(B, e, T, C, splay, size, z, q) {
    const P = B.pig, own = 0.88 + 0.24 * e.r, body = _hdMul(rgb(C[0]), own), foot = _hdMul(rgb(C[1]), own), tip = _hdMul(rgb(C[2]), own), L = T.pod[0] * size * z, R = T.pod[1] * size * z, o = _hdSub(e.at, _hdMul(e.dir, L * 0.45));
    if (!B.whole()) {
      const u = _hdPerp(e.dir);
      handKite(P, o, e.dir, u, L, L * 0.95, 0.5, handLit(foot, 0.2), handLit(body, 0.25));
      handSliver(P, _hdAdd(o, _hdMul(e.dir, L * 0.45)), e.dir, _hdCross(e.dir, u), L * 0.6, L * 0.5, 0, handLit(body, 0.2), handLit(tip, 0.2));
      return;
    }
    handStar(P, _hdSub(o, _hdMul(e.dir, 0.0002)), e.dir, e.a + 0.6, 5, [0.0015 * z, -0.0006], null, handLit(rgb(T.sepal), 0.15), handLit(rgb(T.sepal), 0.15));
    for (let k = 0; k < 5; k++) {
      const f = handRing(e.dir, e.a + k * 1.2566, splay + 0.1 * (q() - 0.5));
      handPod(P, _hdAdd(o, _hdMul(f.r, R * 0.75)), f.t, L * (0.92 + 0.16 * q()), R, 0.4, handLit(foot, 0.15), handLit(body, 0.25), handLit(tip, 0.2));
    }
  }

  // ── the False Box ─────────────────────────────────────────────────────────
  const BOX = {
    young: 0.3, len: 0.05, wid: 0.026, reach: 0.047, crook: 0.0004, rad: [0.0009, 0.0007],
    // Its joints are in pairs, each a quarter turn on from the last: how many flowers there, both sides together.
    nodes: [[[0.05, 5], [0.23, 7], [0.41, 6], [0.59, 4], [0.77, 2]], [[0.1, 7], [0.28, 5], [0.46, 7], [0.64, 4], [0.82, 2]], [[0.06, 4], [0.24, 7], [0.42, 5], [0.6, 6], [0.78, 3]]],
    stalk: [0.0012, 0.0026], petal: [0.0021, 0.0017], rose: ['#a52c47', '#93223b', '#b43c55'], edge: '#c55c6d', disc: '#cfa784', deep: '#a8564f', head: '#efe2ac', shut: ['#8a2438', '#b04a52'], stem: '#a8925c',
    dry: ['#b7946a', '#8a6646'], case: ['#a4603c', '#6e3a28'],
    // Its new shoot: how long, its pairs of leaves [how far up, how long a leaf, how far off the shoot it stands], and by stage how far
    // out it is and its leaves' colours, foot and tip.
    tip: { len: 0.046, wid: 0.042, stem: 0.029, pairs: [[0.12, 0.0150, 1.0], [0.42, 0.0178, 0.9], [0.72, 0.0170, 0.66], [1, 0.0135, 0.32]], broad: 0.62, stalk: '#a9ad58',
           bud: [0.6, '#a8c452', '#c8e082'], flower: [1, '#93c04c', '#b6da70'], late: [1.04, '#769d4a', '#96ba60'] },
  };

  // One of its young leaves: blunt, a few teeth on its upper half, hollow along a pale midrib. `o` its foot, `t` its way, `n` its face.
  const boxShape = handOutline(0.58, 0.14, 0.5, 0.75);
  function boxLeaf(P, o, t, n, L, W, c0, c1) {
    const pale = handMix(c1, [1, 1, 1], 0.16);
    handSheet(P, o, t, n, { len: L, wid: W, rows: 8, cols: 2, cup: 0.75, bend: [0.12, -0.3], profile: (x) => boxShape(x) * (x > 0.4 && Math.round(8 * x) % 2 === 0 ? 0.9 : 1),
      col: (x, u) => handLit(u ? handMix(c0, c1, 0.25 + 0.75 * x) : handMix(pale, c1, x), 0.6), back: (x) => _hdMul(handMix(c0, pale, 0.3 + 0.4 * x), 0.94) });
  }
  // The same as the lighter build has it, six triangles: round-shouldered, and hollow along its midrib. (Two triangles made a
  // kite of it, and the shoots at the top of a plant an arm's length off were cut paper.)
  function boxPlain(P, o, t, n, L, W, c0, c1) {
    const at = P.pos.length / 3, s = _hdUnit(_hdCross(t, n)), on = (x, y, z) => _hdAdd(o, _hdAdd(_hdAdd(_hdMul(s, x * W), _hdMul(t, y * L)), _hdMul(n, z * W)));
    const foot = handLit(c0, 0.6), rim = handLit(c1, 0.6), rib = handLit(_hdMul(handMix(c0, c1, 0.5), 0.9), 0.6);
    [[0, 0, 0, foot], [0, 0.55, 0, rib], [0.03, 1, 0.02, rim], [-0.5, 0.48, 0.17, rim], [-0.36, 0.84, 0.13, rim], [0.5, 0.48, 0.17, rim], [0.36, 0.84, 0.13, rim]].forEach((v) => _hdVert(P, on(v[0], v[1], v[2]), v[3], 9, 0));
    P.idx.push(at, at + 3, at + 1, at + 3, at + 4, at + 1, at + 4, at + 2, at + 1, at, at + 1, at + 5, at + 5, at + 1, at + 6, at + 6, at + 1, at + 2);
  }
  function boxTip(B, o, T) {
    const own = woodyOwn(o), r = own(0), K = T.tip, S = K[o.stage] || K.flower, z = S[0] * (0.88 + 0.24 * r()), P = B.pig, turn = r() * 6.283, sway = 0.24 * (r() - 0.5);
    const line = handPath([0, 0, 0], [0, 1, 0], _hdUnit([sway, 1, 0.22 * (r() - 0.3)]), K.stem * z, 3, 1), foot = rgb(S[1]), tip = rgb(S[2]);
    stalk(B, line, 0.00065, rgb(K.stalk), rgb(K.stalk));
    K.pairs.forEach(([y, L, off], i) => {
      const at = handAlong(line, Math.min(0.99, y)), q = own(i + 1);
      for (let j = 0; j < 2; j++) {
        const f = handRing(at.dir, turn + i * 1.5708 + j * 3.1416 + 0.24 * (q() - 0.5), off + 0.2 * (q() - 0.5)), long = L * z * (0.9 + 0.2 * q()), own1 = 0.94 + 0.12 * q(), c0 = _hdMul(foot, own1), c1 = _hdMul(tip, own1);
        if (B.whole()) boxLeaf(P, at.at, f.t, f.n, long, long * K.broad, c0, c1);
        else boxPlain(P, at.at, f.t, f.n, long, long * K.broad, c0, c1);
      }
    });
  }

  function boxFlowers(B, o, T) {
    const s = o.stage, P = B.pig;
    joints(B, o, T, (at, i, j, many, q, turn) => {
      // Half of them at the one leaf of a pair and half at the other, spread in a small fan.
      const sideOf = j % 2, row = (j - sideOf) / 2, half = Math.ceil(many / 2), f = handRing(at.dir, turn + i * 1.5708 + sideOf * 3.1416 + (row - (half - 1) / 2) * 0.72 + 0.3 * (q() - 0.5), 0.75 + 0.6 * q());
      const foot = _hdAdd(at.at, _hdMul(f.r, 0.0008)), end = _hdAdd(foot, _hdMul(f.t, span(T.stalk, q()))), z = 0.88 + 0.24 * q(), way = _hdUnit(_hdAdd(f.t, [0, 0.35 * (q() - 0.2), 0.3 * q()]));
      stalk(B, [foot, end], 0.0003, rgb(T.stem), rgb(T.shut[1]));
      const shut = s === 'bud' ? q() < 0.66 : s === 'flower' ? q() < 0.2 : false, over = s === 'late' && q() < 0.62;
      if (shut) { woodyBall(P, _hdSub(end, _hdMul(way, 0.0004)), way, 0.0021 * z, 0.001 * z, B.n(6, 3), B.n(2, 1), (k) => handLit(handMix(rgb(T.shut[0]), rgb(T.shut[1]), k), 0.25)); return; }
      const rose = _hdMul(rgb(over ? T.dry[0] : T.rose[Math.floor(q() * 3) % 3]), 0.92 + 0.16 * q()), edge = over ? rgb(T.dry[1]) : handMix(rose, rgb(T.edge), 0.5);
      if (!B.whole()) { handKite(P, _hdSub(end, _hdMul(f.r, 0.0021 * z)), f.r, _hdCross(way, f.r), 0.0042 * z, 0.0042 * z, 0.5, handLit(rose, 0.35), handLit(rose, 0.35)); return; }
      const spin = q() * 6.283;
      for (let k = 0; k < 4; k++) {
        const g = handRing(way, spin + k * 1.5708, over ? 1.0 : 1.35 + 0.25 * (q() - 0.5)), side = _hdCross(way, g.r);
        petal(P, _hdAdd(end, _hdMul(g.r, 0.0003)), g.t, side, g.n, T.petal[0] * z * (over ? 0.8 : 1), T.petal[1] * z * (over ? 0.6 : 1), over ? 0.4 : 0.1, handLit(rose, 0.35), handLit(k % 2 ? edge : handMix(rose, edge, 0.6), 0.4));
      }
      if (over && q() < 0.4) { handPod(P, end, way, 0.0046 * z, 0.0013 * z, 0.4, handLit(rgb(T.case[1]), 0.15), handLit(rgb(T.case[0]), 0.2), handLit(rgb(T.case[1]), 0.15)); return; }
      handStar(P, _hdAdd(end, _hdMul(way, 0.0005)), way, spin + 0.785, 4, [0.0009 * z, -0.0002], null, handLit(rgb(over ? T.dry[1] : T.deep), 0.3), handLit(rgb(over ? T.dry[0] : T.disc), 0.35));
      for (let k = 0; !over && k < 4; k++) {
        const g = handRing(way, spin + (k + 0.5) * 1.5708, 0.8);
        woodyBall(P, _hdAdd(end, _hdAdd(_hdMul(g.r, 0.0009 * z), _hdMul(way, 0.0004))), g.t, 0.0006, 0.0003, 3, 1, () => handLit(rgb(T.head), 0.4));
      }
    });
  }

  // ── through the year ──────────────────────────────────────────────────────
  // Flowers, the last of their months half over.
  const flowering = (young) => (p, month) => {
    if (none(p, young)) return '';
    const b = woodyYear(p, month).bloom;
    return b !== null && b >= 0 && b <= 1 ? (b < 0.6 ? 'flower' : 'late') : '';
  };
  // Berries, green from when the flowers are over (where a model has them so), fewer in the last of their months.
  const fruiting = (young, green) => (p, month) => {
    if (none(p, young)) return '';
    const y = woodyYear(p, month), f = y.fruit, b = y.bloom;
    if (f === null || (b !== null && b >= 0 && b <= 1)) return '';
    if (f >= 0 && f <= 1) return f === 1 && p.fruit_end !== p.fruit_start ? 'late' : 'fruit';
    return green && f < 0 && b > 1 && !y.bare ? 'green' : '';
  };
  // A tree's: green, orange in the month before they are ripe, red, and dark on the bare twigs as long as they are held.
  function rowanYear(p, month) {
    if (none(p, ROWAN.young)) return '';
    const y = woodyYear(p, month), f = y.fruit, b = y.bloom;
    if (f === null || (b !== null && b >= 0 && b <= 1)) return '';
    if (f >= 0 && f <= 1) return 'fruit';
    return y.held ? 'held' : f < 0 && b > 1 && !y.bare ? (f > -1.5 ? 'turn' : 'green') : '';
  }
  // The Spirea's one head: white, golden, then brown on the bare wand until its new leaves come. (A Meadowsweet's has no month of
  // fruit on record: it is in seed from when it is over.)
  function spireaYear(p, month) {
    if (none(p, SPIREA.young)) return '';
    const y = woodyYear(p, month), b = y.bloom, f = y.fruit;
    if (b !== null && b >= 0 && b <= 1) return b < 0.6 ? 'flower' : 'late';
    if (f !== null ? f >= 0 && f <= 1 : b > 1 && !y.bare) return 'fruit';
    return y.bare ? 'held' : '';
  }
  // The False Box's three months: mostly shut, open, going over.
  function boxYear(p, month) {
    if (none(p, BOX.young)) return '';
    const b = woodyYear(p, month).bloom;
    return b !== null && b >= 0 && b <= 1 ? (b < 0.3 && p.bloom_end !== p.bloom_start ? 'bud' : b < 0.8 ? 'flower' : 'late') : '';
  }

  // Each kind's model: its parts, dealt over all of its shoots (`spread`).
  const model = (key, parts, over) => ({ key: key, makes: { flowers: true, fruit: true }, spread: 1, over: over || 0, parts: parts }), SLOPES = woodySlopes().length;
  WOODY_MODELS['sorbus scopulina'] = model('sorbus scopulina', [
    { name: 'dome', len: ASH.len, wid: ASH.wid, variants: 5, far: 'plate', tile: 176, stage: flowering(ASH.young), build: (B, o) => ashHead(B, o, ASH),
      sit: { share: 0.64, most: 190, ends: 0.58, how: 'up', back: 0 } },
    { name: 'bunch', len: ASH.len, wid: ASH.wid, variants: 5, far: 'plate', tile: 160, stage: fruiting(ASH.young, false), build: (B, o) => ashBunch(B, o, ASH),
      sit: { share: (s) => (s === 'late' ? 0.26 : 0.4), most: 120, ends: (s) => (s === 'late' ? 0.26 : 0.4), how: 'up', back: 0 } }]);
  WOODY_MODELS['sorbus aucuparia'] = model('sorbus aucuparia', [
    { name: 'dome', len: ROWAN.len, wid: ROWAN.wid, variants: 5, far: 'cross', tile: 144, stage: flowering(ROWAN.young), build: (B, o) => ashHead(B, o, ROWAN),
      sit: { share: 0.96, most: 900, ends: 0.92, how: 'up', back: 0 } },
    { name: 'bunch', len: ROWAN.len, wid: ROWAN.wid, variants: 5, far: 'cross', tile: 144, stage: rowanYear, build: (B, o) => ashBunch(B, o, ROWAN),
      sit: { share: (s) => (s === 'held' ? 0.5 : 0.66), most: (s) => (s === 'held' ? 480 : 620), ends: (s) => (s === 'held' ? 0.4 : 0.5), how: 'hang', back: 0 } }]);
  WOODY_MODELS['endotropis alnifolia'] = model('endotropis alnifolia', [
    { name: 'stars', len: BUCK.len, wid: BUCK.wid, variants: 3 * SLOPES, slopes: woodySlopes(), tile: 176, stage: flowering(BUCK.young), build: (B, o) => buckStars(B, o, BUCK),
      sit: { share: 0.75, most: 420, ends: 0.8, how: 'along', back: 1.15, twig: 'beside' } },
    { name: 'berries', len: BUCK.berries.len, wid: BUCK.berries.wid, variants: 3 * SLOPES, slopes: woodySlopes(), tile: 160, stage: fruiting(BUCK.young, true), build: (B, o) => buckBerries(B, o, BUCK),
      sit: { share: 0.6, most: 340, ends: 0.65, how: 'along', back: 1.1, twig: 'beside' } }]);
  WOODY_MODELS['spiraea betulifolia'] = model('spiraea betulifolia', [
    { name: 'head', len: SPIREA.len, wid: SPIREA.wid, variants: 5, far: 'plate', tile: 176, keeps: true, stage: spireaYear, build: (B, o) => spireaHead(B, o, SPIREA),
      sit: { share: (s) => (s === 'held' ? 0.55 : 0.74), most: 170, ends: (s) => (s === 'held' ? 0.45 : 0.66), how: 'up', back: 0 } }]);
  WOODY_MODELS['spiraea alba'] = model('spiraea alba', [
    { name: 'spire', len: SWEET.len, wid: SWEET.wid, variants: 5, far: 'cross', tile: 176, keeps: true, stage: spireaYear, build: (B, o) => spireaHead(B, o, SWEET),
      sit: { share: (s) => (s === 'held' ? 0.55 : 0.9), most: (s) => (s === 'held' ? 130 : 240), ends: (s) => (s === 'held' ? 0.1 : 0.7), how: 'up', back: 0 } }], 0.5);     // (a wand flowers at its top)
  WOODY_MODELS['paxistima myrsinites'] = model('paxistima myrsinites', [
    { name: 'flowers', len: BOX.len, wid: BOX.wid, variants: 3 * SLOPES, slopes: woodySlopes(), tile: 176, stage: boxYear, build: (B, o) => boxFlowers(B, o, BOX),
      sit: { share: 0.8, most: 420, ends: 0.36, how: 'along', back: 1.2, twig: 'beside' } },
    { name: 'tips', len: BOX.tip.len, wid: BOX.tip.wid, variants: 4, far: 'cross', tile: 128, stage: boxYear, build: (B, o) => boxTip(B, o, BOX),
      sit: { share: 1, most: 480, ends: 0.66, how: 'along', back: 0.42 } }]);
})();
