// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Eight grasses, made by hand (V4.55, F369; slender wheatgrass, V4.84) ─────
//
// One model: a tussock of blades, culms through it, and a seed head by kind
// (KINDS). The owner reviewed six of the seven on the reference page, 21
// December 2026, and each note is what its kind answers, word for word. The
// numbers are iNaturalist photo ids, the owner's picks.
//
//   * **Canada wild rye** (*Elymus canadensis*): *"Seed heads should be closer
//     to leaves. Robbie Hannawackers photo is the best representation."* In
//     that photograph (53028467) the culms lean out all round a mound of
//     arching blades and each spike nods back down toward it. So the outer
//     culms are the shorter, leaves go four fifths of the way up every culm,
//     and the heads hang from the top of the plant down to its leaves. The
//     spike (135541963, 9444150): two spikelets at each joint, every floret
//     drawn out into an awn 3 cm long; pale blue-green in flower with pale
//     anthers; straw after, its awns curving out. The blade (437407915):
//     flat, a centimetre wide.
//   * **Purple oat grass** (*Schizachne purpurascens*): *"Seed head is not
//     just purple but also has green and white. The lacombe county pic best
//     represents this"* (515490609; 521762075): each spikelet 2 cm long,
//     purple at its foot, where its two glumes are, green along its florets
//     and white at their tips, an awn to each floret. Five to eight hang on
//     thread stalks from a culm that leans over at its tip (488172537, in
//     winter, the awns bent out). The tuft (280218783): narrow dark blades,
//     a third as tall as the culms.
//   * **Rocky Mountain fescue** (*Festuca saximontana*): *"Grass leaves and
//     seed heads should be on a more simlar level. Seed head could be a
//     little smaller relatively."* So the thread blades reach three quarters
//     of its height, the outer heads stand among their tips and only the
//     middle ones clear them, each under 4 cm (the catalogue's 5), on culms
//     that fan out as a shuttlecock's feathers do (14391814): 46 of them,
//     where the catalogue has 25. The panicle (14391815, 496400788): narrow,
//     purple-grey in flower, gold in seed.
//   * **Blue grama** (*Bouteloua gracilis*): *"This one is pretty well done.
//     Just missing the little dangly part that leaves the purple seed head
//     (best shown in the clareview road photo)"* (552106035): the anthers,
//     cream, a dozen or more hanging on threads under each comb while it
//     flowers. The comb (742545731): a flat axis with two rows of dusty
//     purple spikelets along its under side, pale at their tips; one to three
//     to a culm, held out like flags (84747016, 442459298) over a tuft of
//     curling blades half the plant's height.
//   * **Bluejoint** (*Calamagrostis canadensis*): *"Doesn't bend as
//     dramatically as the graphic shows. The blades might bend a bit but the
//     seed head is upright."* The culms and their panicles stand straight
//     (228811542, 144506094) and the blades arch, from the foot and from
//     the culms. The panicle (80168258, 439247243): whorls of thread
//     branches, open and purplish in flower, drawn in against the axis and
//     tan in seed.
//   * **Tall manna grass** (*Glyceria grandis*; ticked for its cluster, habit
//     and leaves, no note): a few stout culms, leafy up to the panicle with
//     blades over a centimetre wide (402866817, 223084658), and a panicle
//     30 cm long of thread branches that spread and hang, strung with small
//     purple-brown spikelets (9671436, 306422126, 382744002, 530984758).
//   * **Rough fescue** (*Festuca hallii*; not reviewed, and two photographs,
//     both of dry culms: 233887754, 488173104): a dense tussock of stiff
//     thread blades; a narrow panicle of a few large pale spikelets, leaning
//     at its tip.
//   * **Slender wheatgrass** (*Elymus trachycaulus*, V4.84; not reviewed): a
//     tight bunch of stiff stems two millimetres thick, upright from a foot a
//     sixth of its height across (152701898, a bunch of some 24 in seed on bare
//     clay; 554999975, a bigger one, 30 to 45). Leaves only in the lower half,
//     four or five to a stem, 13 to 16 cm by 4 or 5 mm, blue-green and nearly
//     straight, most standing out at 20 to 30 degrees above level. The spike
//     (356424755, one across a palm; 110058844, three close): a spikelet
//     13 by 2.6 mm at every joint, 5 or 6 mm apart, left and right by turns and
//     pressed to the axis, so that the whole is under 5 mm wide and each hides
//     half of the next. Green with cream anthers in flower (141359832); straw
//     after, some with purple margins (439282016). Its bristles are drawn a
//     millimetre or two long, as five of the seven photographs have them: the
//     dry spikes of 461542743 have them as long as the spikelets. More than four
//     fifths of its triangles are its spikes', about 1,000 to one.
//
// **Through the year**, from each plant's recorded months: the tussock; the
// heads coming up shut on shorter culms; in flower, the anthers hanging;
// turning; tan in seed; tan stems holding their heads through the winter.
// The evergreen fescue keeps its green under last year's stems.
//
// **The light plant** (the shadow, and what a click picks) is each kind's
// outline and no wider: fewer blades, none more than four times its own
// width, and a head as a ribbon, a sliver or a spray. A head drawn as a solid
// cast a dark diamond on the ground and on the plant.
//
// Estimates, stated (P9): every count (culms, blades, spikelets: each about
// twice the catalogue's, as the photographs show); the Rocky Mountain
// fescue's blades, twice the catalogue's 8 cm, as 14391814 shows them
// against its heads; the rough fescue's fresh colours, which neither
// photograph shows; how a dry comb curls; the wheatgrass's 40 stems, between
// its two bunches, its spring and its winter, which no photograph shows whole;
// and every colour, read off the photographs by eye and by the owner's clicks.
//
// **Its kin have chunks of their own** (V4.88): `handGrass`, at the end, is the
// body and the pieces above for them to build with. A row there says a head of
// its own as a function, and may say what none of these eight does: joints and
// sheaths up its culms (`stem.sheath`), stems apart from a creeping root
// (`apart`), a year of its own (`stages`, `stage`).

(function () {
  // What differs between the grasses, each read off its own photographs.
  // `green`: the blades. `foot`, `spread`: how wide the tussock's foot is and
  // how far out its heads stand (of the plant's width). `tall`: how high the
  // outermost culms carry their heads, and how much higher the middle ones do
  // (of its height), and V4.88 `jag`, how much shorter one may be than the next.
  // `culms`: those with a head (whole plant, its other
  // variant, light). `thick`: a culm's radius at the ground (m). `blade`: how
  // many (whole, light), how long (m, and at most this share of the height),
  // how wide (m; at its foot 0.55 of that, or V4.88 the share `heel` says), how
  // far the outer ones lean, how far they arch, rows and columns, how much
  // wider on the light plant, and V4.88 `wind`: how far they all lean one way,
  // as a tuft in the open does,
  // and `gone`: the share of them that are straw (`col.straw`) by the time the heads
  // are ripe, more of the low ones. In the pig part: the season turns the leaf part. And
  // V5.34 `mix`: how far (radians) the blades of the middle go any way and not outward,
  // or a tuft that hangs has a V of nothing in it; and `slump`: how much further one of
  // last year's hangs in winter (1.5 where it does not say). `stem`: the leaves up each
  // culm (how many, how far up, how long; how far `out` from it they stand and
  // how `uneven` their places are; V4.88: `sheath`, the share of the culm each
  // is wrapped round below its blade, `wrap` and `knee` how much thicker than
  // the culm that and its joint are, coloured `col.sheath` and `col.joint`).
  // `shoots`: leafy stems with no head (`apart`: how far out they stand of what
  // a culm with one does, 0.7 where it does not say, 1 on a creeping root).
  // `thatch`: last year's blades lying round the foot (`shed`: how short).
  // `spike`: a head's length (m), `over` the share of it that stands above the
  // culm's end, `fling` how far it reaches sideways. `stays`: how much of its
  // green a culm keeps under a ripe head. Then each head's own numbers, and
  // `col`: the culm (`low`, near the ground), the head's fresh colours (h0 to
  // h2), its straw in seed, its grey in winter, its anthers.
  const KINDS = {
    'elymus canadensis': {
      green: '#66796a', head: 'rye', foot: 0.2, spread: 0.5, tall: [0.55, 0.45], culms: [26, 23, 7], thick: 0.0019,
      blade: { n: 64, far: 26, len: 0.34, most: 0.3, wid: 0.011, mix: 5, lean: 0.6, arch: 1.3, cols: 2, fat: 1.5 },
      stem: { n: 6, to: 0.78, len: 0.27 }, shoots: 8, thatch: 18, spike: 0.155, over: 0.3, fling: 0.75, awn: 0.032, awns: 4,
      col: { culm: '#93a47a', h0: '#8fb088', h1: '#b4cc9c', awn: '#a3bb8c', seed: '#cdbf95', dry: '#bdb8aa', anther: '#e8dc98' } },
    'schizachne purpurascens': {
      green: '#4f7a3e', head: 'oat', foot: 0.13, spread: 0.4, tall: [0.6, 0.4], culms: [16, 14, 6], thick: 0.0009,
      blade: { n: 150, far: 44, len: 0.31, most: 0.36, wid: 0.003, mix: 5, slump: 1.2, lean: 0.45, arch: 0.55, fat: 2.5 },
      thatch: 24, spike: 0.09, over: 0.25, fling: 1.0, grains: [5, 4],
      grain: { len: 0.02, wid: 0.004, n: 4, glume: 0.42, lem: 0.55, fan: 0.14, awn: 0.013, keel: 0.5, cap: 0.4 },
      col: { culm: '#8fa66a', h0: '#6d2b4a', h1: '#6f9d48', h2: '#eef0df', seed: '#d9cfae', dry: '#ddd6c2', anther: '#e9dc8c' } },
    'festuca saximontana': {
      green: '#788c78', head: 'narrow', evergreen: true, foot: 0.15, spread: 0.46, tall: [0.6, 0.4], culms: [46, 40, 9], thick: 0.00045,
      blade: { n: 420, far: 64, len: 0.22, most: 0.78, wid: 0.0014, mix: 5, lean: 0.85, arch: 0.5, rows: 4, fat: 4 },
      thatch: 40, spike: 0.038, over: 1, fling: 0.4, grains: [11, 6], gape: 0.45,
      grain: { len: 0.0062, wid: 0.0017, n: 4, glume: 0.5, lem: 0.56, fan: 0.28, awn: 0.0016 },
      col: { culm: '#93a27e', h0: '#7d6a80', h1: '#98a384', h2: '#b9b29c', seed: '#c9aa6a', dry: '#cdb98c', anther: '#e6d98a' } },
    'bouteloua gracilis': {
      green: '#7f946c', head: 'comb', foot: 0.2, spread: 0.5, tall: [0.62, 0.38], culms: [30, 26, 8], thick: 0.0005,
      blade: { n: 230, far: 56, len: 0.2, most: 0.7, wid: 0.0018, mix: 5, slump: 1.2, lean: 0.8, arch: 1.2, curl: 4, rows: 5, fat: 3 },
      thatch: 24, spike: 0.034, over: 0.3, fling: 1.1, tooth: 0.0062, anthers: 14,
      col: { culm: '#9aa878', h0: '#74485f', h1: '#c2ac9f', h2: '#e8e6c6', seed: '#cbb88a', dry: '#c9b993', anther: '#ebe6a2' } },
    'festuca hallii': {
      green: '#7c8f74', head: 'narrow', foot: 0.16, spread: 0.42, tall: [0.7, 0.3], culms: [24, 21, 7], thick: 0.0007,
      blade: { n: 280, far: 60, len: 0.36, most: 0.62, wid: 0.0014, mix: 5, slump: 1.1, lean: 0.45, arch: 0.7, rows: 5, fat: 3.5 },
      thatch: 50, spike: 0.09, over: 1, fling: 0.5, grains: [8, 5], gape: 0.3, nod: 0.3,
      grain: { len: 0.0098, wid: 0.0034, n: 3, glume: 0.85, lem: 0.68, fan: 0.2, awn: 0, keel: 0.3 },
      col: { culm: '#97a57e', h0: '#c0c5a4', h1: '#9aab7c', h2: '#a58a98', seed: '#d6cdb0', dry: '#d9d3c0', anther: '#e6d98a' } },
    'calamagrostis canadensis': {
      green: '#6c9a48', head: 'plume', foot: 0.26, spread: 0.36, tall: [0.74, 0.26], culms: [30, 26, 8], thick: 0.0015,
      blade: { n: 150, far: 46, len: 0.6, most: 0.42, wid: 0.006, mix: 5, lean: 0.5, arch: 1.2, rows: 5, fat: 1.6 },
      stem: { n: 5, to: 0.7, len: 0.3 }, shoots: 22, thatch: 20, spike: 0.17, over: 1, fling: 0.4,
      nodes: 9, whorl: [3, 2], reach: 0.36, out: 0.85, droop: 0.12, shut: 1.3, per: 500, bare: 0.25, nod: 0.06,
      grain: { len: 0.0052, wid: 0.0017 },
      col: { culm: '#93a862', h0: '#8a6878', h1: '#a59684', h2: '#b5ae8c', seed: '#c9ae78', dry: '#cdb98f', anther: '#e2d58a' } },
    'glyceria grandis': {
      green: '#668a2c', head: 'plume', foot: 0.2, spread: 0.3, tall: [0.8, 0.2], culms: [10, 9, 5], thick: 0.0038,
      blade: { n: 36, far: 18, len: 0.4, most: 0.24, wid: 0.012, mix: 5, lean: 0.6, arch: 1.2, cols: 2, fat: 1.3 },
      stem: { n: 8, to: 0.82, len: 0.36 }, shoots: 9, thatch: 8, spike: 0.3, over: 1, fling: 0.55,
      nodes: 10, whorl: [3, 3], reach: 0.5, out: 1.15, droop: 1.0, shut: 0.5, per: 225, bare: 0.3, twigs: 3, nod: 0.15,
      grain: { len: 0.0062, wid: 0.0023 },
      col: { culm: '#9db85e', h0: '#7c554d', h1: '#6a4a5c', h2: '#a3a070', seed: '#a88a68', dry: '#bfa98a', anther: '#e6da90' } },
    'elymus trachycaulus': {
      green: '#7a9759', head: 'braid', foot: 0.2, spread: 0.5, tall: [0.6, 0.4], culms: [40, 36, 9], thick: 0.0013,
      blade: { n: 48, far: 24, len: 0.27, most: 0.34, wid: 0.006, mix: 5, slump: 1.2, lean: 0.7, arch: 0.3, cols: 2, fat: 1.7 },
      stem: { n: 3, to: 0.5, len: 0.24, out: 0.68, uneven: 0.16 }, shoots: 9, thatch: 40, shed: 0.55, spike: 0.135, over: 1, fling: 0.25, joint: 0.0058, stays: 0.65,
      col: { culm: '#8aa468', low: '#a08a72', h0: '#7f9a54', h1: '#bccf8e', h2: '#6b3848', seed: '#cdb686', dry: '#cbb898', anther: '#f0ead0' } },
  };
  let T = KINDS['elymus canadensis'], S = null, LIM = 1;   // the kind and the stage being built; how far out a blade may reach (m)
  // Every build begins here, whatever was built before it: a background thread builds them in any order.
  function begin(row, o) { T = row; S = (T.stages || STAGES)[o.stage] || STAGES.leaf; LIM = o.W * 0.74; }
  function colours() {
    if (!T.C) {
      T.C = { thatch: handRgb('#b9a983') };
      for (const k in T.col) T.C[k] = handRgb(T.col[k]);
    }
    return T.C;
  }
  // A fresh colour as this stage has it: toward the kind's straw as its seed
  // ripens, and its winter grey after.
  function aged(c) { const C = colours(); return S.dry ? C.dry : handMix(c, C.seed, S.tone); }

  // What a stage does to a culm and its head: whether there is a `head`; the
  // share of its height the culm has reached (`grow`); how far the head has
  // spread (`open`) and leaned over (`nod`); how far it has gone from its
  // fresh colours to straw (`tone`); the share of its anthers out (`anth`).
  const STAGES = {
    leaf:   { head: 0, grow: 0.55, open: 0, nod: 0, tone: 0, anth: 0 },
    bud:    { head: 1, grow: 0.8, open: 0.15, nod: 0.25, tone: 0, anth: 0 },
    flower: { head: 1, grow: 1, open: 1, nod: 1, tone: 0, anth: 1 },
    late:   { head: 1, grow: 1, open: 0.8, nod: 1.1, tone: 0.5, anth: 0.2 },
    seed:   { head: 1, grow: 1, open: 0.5, nod: 1.25, tone: 1, anth: 0 },
    dry:    { head: 1, grow: 1, open: 0.45, nod: 1.3, tone: 1, anth: 0, dry: 1 },
  };

  // A blade from `o`, rising at `el` round `az` and arching over by `arch`
  // radians toward its tip. Where it would end in the ground it arches less
  // (its own foot, 4 mm up, is no such end: until V4.88 it was taken for one, and until
  // V5.34 in eight kinds, and no blade of a tuft bent),
  // and where it would leave the plant's width it is shorter. Its face is
  // turned about its own length, so a tuft is never all edge from one side.
  // `dead`: last year's, in its own tan (the thatch round a tussock's foot).
  function blade(B, o, az, el, len, arch, rnd, dead) {
    const bl = T.blade, C = colours();
    if (bl.wind) { const d = _hdUnit(_hdAdd(handDir(az, el), [bl.wind, 0, bl.wind * 0.6])); az = Math.atan2(d[2], d[0]); el = Math.asin(d[1]); }
    for (let t = 0; t < 6; t++) {
      let y = o[1], low = 1, run = 0;
      for (let i = 0; i < 8; i++) {
        const e = el - arch * Math.pow((i + 0.5) / 8, 1.6);
        y += len / 8 * Math.sin(e); run += len / 8 * Math.cos(e); low = Math.min(low, y);
      }
      const far = Math.hypot(o[0] + Math.cos(az) * run, o[2] + Math.sin(az) * run);
      if (low > 0.004 && far < LIM) break;
      if (low <= 0.004) arch *= 0.7;
      if (far >= LIM) len *= 0.85;
    }
    const gone = !dead && bl.gone && S.tone > 0.5 && rnd() < bl.gone * (1.4 - o[1]);
    const roll = (rnd() - 0.5) * 1.8, tw = (rnd() - 0.5) * (bl.curl || 1.2), sh = 0.8 + 0.3 * rnd();
    const heel = bl.heel == null ? 0.55 : bl.heel, broad = bl.heel == null ? 4.5 : (1 - heel) * 10;
    handSheet(dead || gone ? B.pig : B.leaf, o, handDir(az, el), handDir(az, el + 1.5708), {
      len: len, wid: bl.wid * B.n(1, bl.fat), rows: B.n(dead ? 3 : bl.rows || 6, 3), cols: B.n(dead ? 1 : bl.cols || 1, 1),
      profile: (x) => (x < 0.1 ? heel + broad * x : x < 0.5 ? 1 : Math.pow(Math.max(0, (1 - x) / 0.5), 0.75)),
      bend: (x) => -arch * Math.pow(x, 1.6), cup: 0.45, twist: (x) => roll + tw * x, uv: 'par',
      col: dead ? () => handLit(_hdMul(C.thatch, sh), 0.3) : gone ? (x) => handLit(_hdMul(C.straw, sh * (0.9 + 0.15 * x)), 0.4) : (x) => { const v = sh * (0.86 + 0.2 * x); return [v * 0.97, v, v * 0.9]; } });
  }

  // A thread (an awn, a stalk, a panicle's branch): a ribbon along `pts` that
  // turns `turn` radians a step, so some of it faces every side. A tube as
  // fine would cost three times the triangles. `side`: the way its width
  // lies at its foot, where that matters.
  function thread(B, pts, wid, rgb, turn, side) {
    const part = B.pig, base = part.pos.length / 3, n = pts.length, c = handLit(rgb, 0.3);
    for (let i = 0; i < n; i++) {
      const tg = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]));
      side = side ? _hdUnit(_hdSub(side, _hdMul(tg, _hdDot(side, tg)))) : _hdPerp(tg);
      const s = _hdMul(turn ? _hdTurn(side, tg, turn * i) : side, wid * 0.5);
      _hdVert(part, _hdAdd(pts[i], s), c, 9, 0);
      _hdVert(part, _hdSub(pts[i], s), c, 9, 0);
    }
    for (let i = 0; i < n - 1; i++) { const a = base + i * 2; part.idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }

  // A scale (a glume, a floret's lemma, a comb's tooth, an anther, a small
  // spikelet whole): a pointed lozenge from `o` along `d`, its back to `n`,
  // coloured `c0` at its foot and `c1` at its tip. `keel` folds it along its
  // middle, as a lemma is folded.
  function scale(B, o, d, n, len, wid, c0, c1, keel, through) {
    const part = B.pig, base = part.pos.length / 3, s = _hdMul(_hdUnit(_hdCross(n, d)), wid * 0.5);
    const mid = _hdAdd(o, _hdMul(d, len * 0.42)), a = handLit(c0, through || 0.5);
    _hdVert(part, o, a, 9, 0); _hdVert(part, _hdAdd(mid, s), a, 9, 0); _hdVert(part, _hdSub(mid, s), a, 9, 0);
    _hdVert(part, _hdAdd(o, _hdMul(d, len)), handLit(c1, through || 0.5), 9, 0);
    if (keel && B.whole()) {
      _hdVert(part, _hdAdd(mid, _hdMul(n, wid * keel)), handLit(handMix(c0, c1, 0.3), through || 0.5), 9, 0);
      part.idx.push(base, base + 1, base + 4, base, base + 4, base + 2, base + 1, base + 3, base + 4, base + 4, base + 3, base + 2);
    } else part.idx.push(base, base + 1, base + 2, base + 1, base + 3, base + 2);
  }
  // An anther hanging from `at`.
  function anther(B, at, n, len, rnd) {
    const C = colours();
    scale(B, at, _hdUnit([0.5 * (rnd() - 0.5), -1, 0.5 * (rnd() - 0.5)]), n, len, len * 0.27, C.anther, C.anther, 0.3, 0.6);
  }

  // A spikelet of several florets (the oat grass's, the fescues'): two glumes
  // at its foot, then the florets to one side and the other in turn up a
  // short axis, each a scale, each with its awn where the kind has one.
  function spikelet(B, o, d, rnd) {
    const C = colours(), g = T.grain, L = g.len * (0.85 + 0.3 * rnd()), s0 = _hdTurn(_hdPerp(d), d, rnd() * 6.283);
    if (!B.whole()) { scale(B, o, d, s0, L * 1.4, g.wid * 1.5, aged(C.h1), aged(C.h1)); return; }
    const gape = 0.06 + g.fan * S.open, dark = aged(C.h0), green = aged(C.h1), pale = aged(C.h2);
    for (let i = 0; i < 2 + g.n; i++) {
      const s = _hdMul(s0, i % 2 ? -1 : 1), fl = i - 2;                 // the first two are the glumes
      const at = fl < 0 ? o : _hdAdd(o, _hdMul(d, L * (1 - g.lem) * (fl + 1) / g.n));
      const dd = _hdUnit(_hdAdd(d, _hdMul(s, fl < 0 ? gape * 0.6 : gape)));
      const ll = fl < 0 ? L * g.glume * (i ? 1 : 0.8) : L * g.lem, tip = _hdAdd(at, _hdMul(dd, ll));
      if (fl < 0) { scale(B, at, dd, s, ll, g.wid, dark, handMix(dark, pale, 0.3), g.keel, 0.5); continue; }
      // A floret: green to pale, or (`cap`) green, its end the glumes' colour and a white tip over that.
      scale(B, at, dd, s, ll, g.wid, green, g.cap ? handMix(green, dark, 0.6) : pale, g.keel, 0.5);
      if (g.cap) scale(B, _hdAdd(at, _hdMul(dd, ll * (1 - g.cap))), dd, s, ll * g.cap, g.wid * 0.8, pale, pale, g.keel, 0.6);
      if (g.awn) {
        // Straight on while it flowers; bent out from the floret once it is dry.
        const out = _hdUnit(_hdAdd(dd, _hdMul(s, 0.15 + 1.3 * S.tone * (0.4 + 0.6 * rnd()))));
        thread(B, handPath(tip, dd, out, g.awn * (0.8 + 0.4 * rnd()), g.awn > 0.005 ? 2 : 1, 0.8), g.awn > 0.005 ? 0.0006 : 0.0003,
               g.cap ? handMix(dark, pale, 0.55) : pale, 0.8);
      }
      if (rnd() < 0.4 * S.anth) anther(B, _hdLerp(at, tip, 0.6), s, g.len * 0.3, rnd);
    }
  }

  // Canada wild rye: a thick spike that nods over, two spikelets at every
  // joint and each drawn out into awns, which curve away from it as it dries.
  function rye(B, cp, az, rnd) {
    const C = colours(), q = handAlong(cp, 1), len = T.spike * (0.75 + 0.5 * rnd()) * (0.5 + 0.5 * S.grow);
    const sp = handPath(q.at, q.dir, handDir(az + (rnd() - 0.5) * 1.3, 0.9 - 1.6 * S.nod - 0.2 * rnd()), len, B.n(8, 3), 1.15);
    if (!B.whole()) {
      handTube(B.pig, sp, (k) => 0.003 + 0.006 * Math.sin(3.1416 * k), 4, handLit(aged(C.h0), 0.4), 1);
      return;
    }
    handTube(B.pig, sp, 0.001, 3, handLit(aged(C.culm), 0.2));
    const joints = Math.round(len / 0.0065), awn = T.awn * (S.grow < 1 ? 0.5 : 1);
    for (let j = 0; j < joints; j++) {
      const p = handAlong(sp, (j + 0.5) / (joints + 0.3));
      for (let s = 0; s < 2; s++) {
        const f = handRing(p.dir, j * 2.39996 + s * 3.1416 + rnd() * 0.6, 0.25 + 0.22 * S.open + 0.1 * rnd());
        const sl = 0.017 * (0.8 + 0.4 * rnd()) * (0.6 + 0.4 * Math.sin(3.1416 * (j + 0.5) / joints)), tip = _hdAdd(p.at, _hdMul(f.t, sl));
        scale(B, p.at, f.t, f.r, sl, 0.005, aged(C.h0), aged(C.h1), 0, 0.4);
        scale(B, p.at, f.t, _hdCross(f.r, f.t), sl, 0.005, aged(C.h0), aged(C.h1), 0, 0.4);
        for (let a = 0; a < T.awns; a++) {
          const d0 = _hdUnit(_hdAdd(f.t, _hdMul(f.r, 0.3 * (rnd() - 0.3))));
          const d1 = _hdUnit(_hdAdd(d0, _hdMul(f.r, 0.2 + 1.1 * S.tone * rnd())));
          thread(B, handPath(_hdLerp(p.at, tip, 1 - 0.25 * a), d0, d1, awn * (0.65 + 0.6 * rnd()), 2, 1), 0.0005, aged(C.awn), 0.7);
        }
        if (rnd() < 0.45 * S.anth) anther(B, _hdLerp(p.at, tip, 0.6), f.r, 0.0045, rnd);
      }
    }
  }

  // Slender wheatgrass: a thin spike of two ranks. At each joint one spikelet,
  // left and right by turns, pressed to the axis with its flat side to it: from
  // one side a braid of spindles is seen, from the other the florets between
  // two glumes. A **boat** (a glume, a floret's lemma): from `o` along `d`,
  // folded along its back, which it turns to `n`; its margins `edge`, its back
  // `mid`. `full`: a glume's, two rows of corners, so that it is a spindle.
  function boat(B, o, d, n, len, wid, mid, edge, tip, full) {
    const part = B.pig, at = part.pos.length / 3, s = _hdUnit(_hdCross(n, d)), rows = full ? [[0.22, 0.8], [0.58, 1]] : [[0.4, 1]];
    _hdVert(part, o, handLit(mid, 0.4), 9, 0);
    for (const [k, w] of rows) {
      const m = _hdAdd(o, _hdMul(d, len * k)), h = wid * 0.5 * w;
      _hdVert(part, _hdAdd(m, _hdMul(s, h)), handLit(edge, 0.5), 9, 0);
      _hdVert(part, _hdAdd(m, _hdMul(n, h * 0.9)), handLit(mid, 0.4), 9, 0);
      _hdVert(part, _hdSub(m, _hdMul(s, h)), handLit(edge, 0.5), 9, 0);
    }
    _hdVert(part, _hdAdd(o, _hdMul(d, len)), handLit(tip, 0.5), 9, 0);
    part.idx.push(at, at + 1, at + 2, at, at + 2, at + 3);
    if (full) for (const e of [1, 2]) part.idx.push(at + e, at + e + 3, at + e + 1, at + e + 1, at + e + 3, at + e + 4);
    const l = at + rows.length * 3 - 2;
    part.idx.push(l, l + 3, l + 1, l + 1, l + 3, l + 2);
  }
  function braid(B, cp, az, rnd) {
    const C = colours(), q = handAlong(cp, 1), len = T.spike * (0.75 + 0.45 * rnd()) * (0.5 + 0.5 * S.grow);
    const over = _hdUnit(_hdAdd(q.dir, _hdMul(handDir(az + rnd() - 0.5, -0.3), 0.22 * rnd() * S.nod)));
    const sp = handPath(q.at, q.dir, over, len, B.n(6, 2), 1.4), blush = rnd(), pale = _hdMul(aged(C.h1), 1 + 0.15 * S.tone), green = _hdMul(aged(C.h0), 1 - 0.35 * S.tone);
    // The light plant's is a ribbon as wide as the spike.
    if (!B.whole()) { thread(B, sp, 0.0045, aged(C.h0), 0.8); return; }
    // Its margins: purple as it ripens, on some spikes far more than on others (110058844, 439282016).
    const purple = S.dry ? _hdMul(green, 0.75) : handMix(green, C.h2, (blush < 0.35 ? 0.9 : 0.45) * (0.45 + 0.55 * S.tone)), face = rnd() * 6.283, joints = Math.round(len / T.joint), axis = [];
    for (let j = 0; j < joints; j++) {
      const k = j / joints, p = handAlong(sp, k), f = handRing(p.dir, face + (j % 2) * 3.1416, 0.06 + 0.07 * S.open + 0.05 * rnd());
      const w = _hdCross(p.dir, f.r), L = 0.0142 * (0.88 + 0.22 * rnd()) * (0.75 + 0.25 * Math.sin(3.1416 * Math.min(1, 0.25 + k * 0.85)));
      // The axis goes from side to side, behind each spikelet in its turn.
      axis.push(_hdSub(p.at, _hdMul(f.r, 0.0007)));
      const o = p.at, v = 0.85 + 0.3 * rnd(), mid = _hdMul(pale, v), body = _hdMul(green, v);
      for (let g = -1; g <= 1; g += 2) {
        const n = _hdUnit(_hdAdd(_hdMul(w, g), _hdMul(f.r, 0.3)));
        boat(B, _hdAdd(o, _hdMul(w, g * 0.0003)), _hdUnit(_hdAdd(f.t, _hdMul(w, g * 0.06))), n, L * 0.8, 0.0024, mid, purple, purple, true);
      }
      for (let i = 0; i < 4; i++) {
        const g = i % 2 ? 1 : -1, d = _hdUnit(_hdAdd(f.t, _hdMul(w, g * (0.06 + 0.08 * S.open))));
        const at = _hdAdd(o, _hdMul(f.t, L * (0.08 + 0.11 * i))), l = L * 0.6, tip = _hdAdd(at, _hdMul(d, l));
        boat(B, at, d, _hdUnit(_hdAdd(_hdMul(w, g), _hdMul(f.r, 0.7))), l, 0.0022, body, handMix(purple, mid, 0.6), mid);
        handSliver(B.pig, _hdLerp(at, tip, 0.92), _hdUnit(_hdAdd(d, _hdMul(f.r, 0.1))), f.r, 0.0026, 0.0003, 0, handLit(mid, 0.4), handLit(purple, 0.4));
      }
      // Its anthers hang out beside it.
      for (let i = 0; i < 2; i++) {
        if (rnd() < 0.8 * S.anth) anther(B, _hdAdd(_hdAdd(o, _hdMul(f.t, L * (0.3 + 0.4 * rnd()))), _hdMul(w, (i ? 1 : -1) * 0.0018)), f.r, 0.0026, rnd);
      }
    }
    handTube(B.pig, axis, 0.0005, 3, handLit(handMix(purple, green, 0.5), 0.2));
  }

  // Purple oat grass: the culm's tip leans over and a few spikelets hang from
  // it, each on a stalk as fine as thread.
  function oat(B, cp, az, rnd) {
    const C = colours(), q = handAlong(cp, 1), len = T.spike * (0.8 + 0.4 * rnd()) * (0.5 + 0.5 * S.grow);
    const way = az + (rnd() - 0.5) * 1.2, ax = handPath(q.at, q.dir, handDir(way, 0.5 - S.nod), len, B.n(6, 2), 1.1);
    thread(B, ax, 0.0007 * B.n(1, 3), aged(C.culm), 0.9);
    const n = B.n(T.grains[0] + Math.floor(rnd() * T.grains[1]), 3);
    for (let j = 0; j < n; j++) {
      const last = j === n - 1, p = handAlong(ax, last ? 1 : 0.15 + 0.85 * j / (n - 1));
      const hang = handDir(way + (rnd() - 0.5) * 2, -0.3 - 0.8 * rnd() * Math.min(1, S.nod));
      const st = handPath(p.at, last ? p.dir : handRing(p.dir, j * 2.6 + rnd(), 0.45).t, hang,
                          (last ? 0.006 : 0.012 + 0.024 * rnd()) * (0.4 + 0.6 * S.open), 2, 1.2);
      if (B.whole()) thread(B, st, 0.00035, aged(C.culm), 1.1);
      const e = handAlong(st, 1);
      spikelet(B, e.at, e.dir, rnd);
    }
  }

  // The fescues: a narrow panicle, its short branches held up against the
  // axis with a spikelet on each. It opens a little while it flowers.
  function narrow(B, cp, az, rnd) {
    const C = colours(), q = handAlong(cp, 1), len = T.spike * (0.7 + 0.5 * rnd()) * (0.5 + 0.5 * S.grow);
    const ax = handPath(q.at, q.dir, _hdUnit(_hdAdd(q.dir, _hdMul(handDir(az, -0.3), (T.nod || 0) * S.nod))), len, B.n(5, 2), 1.6);
    // The light plant's is the axis alone, as wide as a spikelet is long: a narrow head's shadow is a line.
    thread(B, ax, B.n(0.0005, T.grain.len * 0.9), aged(B.whole() ? C.culm : C.h1), 0.8);
    if (!B.whole()) return;
    const n = T.grains[0] + Math.floor(rnd() * T.grains[1]);
    for (let j = 0; j < n; j++) {
      const k = (j + 0.4) / n, p = handAlong(ax, k);
      const f = handRing(p.dir, j * 2.39996 + rnd() * 0.6, 0.14 + T.gape * S.open * (1 - 0.6 * k));
      const e = _hdAdd(p.at, _hdMul(f.t, T.grain.len * (0.25 + 1.5 * (1 - k) * rnd())));   // the lower stalks are the longer
      thread(B, [p.at, e], 0.0003, aged(C.culm), 0);
      spikelet(B, e, _hdUnit(_hdLerp(f.t, p.dir, 0.35)), rnd);
    }
  }

  // Blue grama: one to three combs to a culm, each held out to the side like
  // a flag: a flat axis with two rows of spikelets along its under side, the
  // teeth of the comb. Shut against the culm in bud; while it flowers the
  // anthers hang beneath it on threads; dry, its tip curls up.
  function comb(B, cp, az, rnd) {
    const C = colours(), L = _hdLen(_hdSub(cp[cp.length - 1], cp[0])), side0 = rnd() * 6.283;
    const count = 1 + (rnd() < 0.78 ? 1 : 0) + (rnd() < 0.24 ? 1 : 0);
    for (let c = 0; c < count; c++) {
      const q = handAlong(cp, 1 - c * 0.019 / L), a = side0 + c * (3.1416 + (rnd() - 0.5));
      const len = T.spike * (0.75 + 0.45 * rnd()) * (0.6 + 0.4 * S.grow), e0 = S.grow < 1 ? 1.15 : 0.05 + 0.6 * rnd();
      const hz = handDir(a, 0), sd = [-hz[2], 0, hz[0]], rgb = aged(C.h0);
      const rp = handPath(q.at, handDir(a, e0), handDir(a, e0 + 0.12 + S.tone * (0.5 + 0.5 * rnd())), len, B.n(6, 2), 1);
      if (!B.whole()) { scale(B, q.at, handDir(a, e0), sd, len, T.tooth * 1.2, rgb, rgb); continue; }
      // Along the comb: where, which way it heads, and which way is under it.
      const at = (t) => { const p = handAlong(rp, t); return { at: p.at, tg: p.dir, dn: handDir(a, Math.atan2(p.dir[1], _hdDot(p.dir, hz)) - 1.5708) }; };
      thread(B, rp, 0.001, aged(handMix(C.culm, C.h0, 0.5)), 0, at(0).dn);
      for (let k = 0; k < 30; k++) {
        const t = 0.04 + 0.94 * (k + 0.5) / 30, fr = at(t), tl = T.tooth * (0.5 + 0.5 * Math.sin(3.1416 * (0.1 + 0.8 * t)));
        for (let r = -1; r <= 1; r += 2) {
          const d = _hdUnit(_hdAdd(_hdAdd(_hdMul(fr.dn, 0.82), _hdMul(fr.tg, 0.57)), _hdMul(sd, r * 0.3)));
          scale(B, fr.at, d, _hdMul(sd, r), tl * (0.9 + 0.2 * rnd()), 0.0015, rgb, aged(C.h1), 0, 0.5);
        }
      }
      const na = Math.round(T.anthers * S.anth * (0.6 + 0.8 * rnd())), zone = 0.25 + 0.5 * rnd();
      for (let i = 0; i < na; i++) {
        const fr = at(Math.max(0.06, Math.min(0.95, zone + (rnd() - 0.5) * 0.6)));
        const from = _hdAdd(fr.at, _hdAdd(_hdMul(fr.dn, T.tooth * 0.8), _hdMul(sd, (rnd() - 0.5) * 0.003)));
        const to = _hdAdd(from, [(rnd() - 0.5) * 0.002, -0.002 - 0.004 * rnd(), (rnd() - 0.5) * 0.002]);
        thread(B, [from, to], 0.0002, C.h2, 0);
        anther(B, to, sd, 0.0042, rnd);
      }
    }
  }

  // The spikelets strung along a panicle's branch `lb` long, from `bare` of
  // the way out to its end: each a single scale.
  function grains(B, bp, lb, bare, rnd) {
    const C = colours(), g = T.grain, n = Math.max(2, Math.round(lb * (1 - bare) * T.per));
    for (let s = 0; s < n; s++) {
      const p = handAlong(bp, bare + (1 - bare) * (s + rnd()) / n), f = handRing(p.dir, s * 2.39996 + rnd(), 0.25 + 0.35 * rnd());
      const len = g.len * (0.8 + 0.4 * rnd());
      scale(B, p.at, f.t, f.r, len, g.wid, aged(handMix(C.h0, C.h1, rnd())), aged(C.h2), 0, 0.55);
      if (rnd() < 0.12 * S.anth) anther(B, _hdAdd(p.at, _hdMul(f.t, len * 0.6)), f.r, g.len * 0.4, rnd);
    }
  }
  // Bluejoint and tall manna grass: a large panicle, thread branches in
  // whorls up a straight axis, the longest lowest. `out` is how far they
  // stand off it when open and `droop` how far they then hang; `shut` how
  // much of that is drawn back in once the flowering is over.
  function plume(B, cp, az, rnd) {
    const C = colours(), q = handAlong(cp, 1), len = T.spike * (0.75 + 0.45 * rnd()) * (0.45 + 0.55 * S.grow);
    const ax = handPath(q.at, q.dir, _hdUnit(_hdAdd(q.dir, _hdMul(handDir(az, -0.2), T.nod * S.nod))), len, B.n(6, 2), 1.5);
    const sp = S.grow < 1 ? 0.2 : Math.max(0.15, 1 - (1 - S.open) * T.shut);
    if (!B.whole()) {
      // The light plant's: its axis and six of its branches as ribbons, so the shadow is a spray's and not a solid's.
      thread(B, ax, 0.004, aged(C.h0), 0.8);
      for (let b = 0; b < 6; b++) {
        const p = handAlong(ax, 0.06 + 0.14 * b), f = handRing(p.dir, b * 2.4, T.out * sp);
        thread(B, [p.at, _hdAdd(p.at, _hdAdd(_hdMul(f.t, len * T.reach * (1 - 0.12 * b)), [0, -len * T.reach * 0.3 * T.droop * sp, 0]))],
               0.003 + len * 0.03, aged(C.h0), 0);
      }
      return;
    }
    handTube(B.pig, ax, (k) => T.thick * 0.42 * (1 - 0.7 * k), 3, handLit(aged(C.culm), 0.2));
    for (let j = 0; j < T.nodes; j++) {
      const k = j / T.nodes, p = handAlong(ax, 0.03 + 0.9 * k), w = k > 0.75 ? 2 : T.whorl[0] + Math.floor(rnd() * T.whorl[1]);
      for (let b = 0; b < w; b++) {
        const f = handRing(p.dir, j * 1.9 + b * 6.2832 / w + rnd() * 0.5, T.out * sp * (0.75 + 0.4 * rnd()));
        const lb = len * T.reach * (1 - 0.82 * k) * (0.55 + 0.6 * rnd()), hang = T.droop * sp;
        const bp = handPath(p.at, f.t, _hdUnit(_hdAdd(f.t, [0, -hang * (0.6 + 0.8 * rnd()), 0])), lb, 3, 1.4);
        thread(B, bp, 0.00045, aged(C.culm), 1.2);
        grains(B, bp, lb, T.bare, rnd);
        for (let t = 0; t < (lb > 0.05 ? T.twigs || 0 : 0); t++) {
          const pb = handAlong(bp, 0.28 + 0.5 * (t + rnd()) / T.twigs), f2 = handRing(pb.dir, t * 2.4 + rnd() * 2, 0.35 + 0.5 * sp * rnd());
          const lt = lb * (0.25 + 0.3 * rnd()), tp = handPath(pb.at, f2.t, _hdUnit(_hdAdd(f2.t, [0, -hang * 0.5, 0])), lt, 2, 1);
          thread(B, tp, 0.0003, aged(C.culm), 1.2);
          grains(B, tp, lt, 0.15, rnd);
        }
      }
    }
  }
  const HEADS = { rye: rye, braid: braid, oat: oat, narrow: narrow, comb: comb, plume: plume };
  // A head that would leave the plant's width (`lim` from its middle) is drawn
  // in level toward its culm's end `c` until it stands inside it: all of
  // `part` from `from` on.
  function pull(part, from, c, lim) {
    let f = 1;
    for (let i = from; i < part.pos.length; i += 3) {
      const x = part.pos[i], z = part.pos[i + 2];
      if (x * x + z * z <= lim * lim) continue;
      const dx = x - c[0], dz = z - c[2], a = dx * dx + dz * dz, b = c[0] * dx + c[2] * dz;
      f = Math.min(f, (Math.sqrt(Math.max(0, b * b - a * (c[0] * c[0] + c[2] * c[2] - lim * lim))) - b) / a);
    }
    for (let i = from; f < 1 && i < part.pos.length; i += 3) {
      part.pos[i] = c[0] + (part.pos[i] - c[0]) * f; part.pos[i + 2] = c[2] + (part.pos[i + 2] - c[2]) * f;
    }
  }

  // A culm from `a` to `b`: upright at its foot, leaning out as it rises.
  function bow(a, b, n) {
    const c = [a[0] + (b[0] - a[0]) * 0.2, a[1] + (b[1] - a[1]) * 0.55, a[2] + (b[2] - a[2]) * 0.2], pts = [];
    for (let i = 0; i <= n; i++) pts.push(_hdLerp(_hdLerp(a, c, i / n), _hdLerp(c, b, i / n), i / n));
    return pts;
  }

  // What a culm wears below each of its blades (V4.88, where a kind's `stem`
  // says `sheath`): a joint, at `a` of the way up it, and from there to `b`,
  // where the blade leaves, the leaf's own foot rolled round it. One tube, from
  // under the culm's skin out round the joint, up the sheath and in again at its
  // mouth, so that neither end is a cut one. `cc`: the culm.
  function jacket(B, cp, a, b, cc) {
    const C = colours(), st = T.stem, L = _hdLen(_hdSub(cp[cp.length - 1], cp[0])) || 1, j = 0.0012 / L, wrap = st.wrap || 1.3, knee = st.knee || 1.6;
    const up = [a - 1.4 * j, a - 0.6 * j, a + 0.7 * j, a + 2 * j, b, b + 0.8 * j].map((k) => Math.max(0, Math.min(1, k))), out = [0.6, knee, knee, wrap, wrap * 1.12, 0.7];
    const skin = handLit(S.dry ? cc : handMix(C.sheath || C.culm, C.seed, S.tone * (1 - (T.stays || 0))), 0.25);
    const knot = handLit(S.dry ? _hdMul(cc, 0.8) : handMix(C.joint || C.culm, C.seed, S.tone * 0.5), 0.15);
    const i = (k) => Math.round(k * 5);
    handTube(B.pig, up.map((k) => handAlong(cp, k).at), (k) => T.thick * (1 - 0.55 * up[i(k)]) * out[i(k)], 5, (k) => (i(k) < 3 ? knot : skin));
  }

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, C = colours(), bl = T.blade, foot = W * T.foot;
    // In winter a tussock that dies back is lower: fewer blades stand, and those hang.
    const low = !!S.dry && !T.evergreen, most = Math.min(bl.len, H * bl.most);
    // The tussock, in a sunflower's order: the inner blades upright, the outer leaning out.
    const nb = Math.round(B.n(bl.n, bl.far) * (low ? 0.7 : 1));
    for (let i = 0; i < nb; i++) {
      const u = (i + 0.5) / nb, az = i * 2.39996 + rnd() * 0.5, r = foot * Math.sqrt(u);
      blade(B, [Math.cos(az) * r, 0.004, Math.sin(az) * r], az + (rnd() - 0.5) * (0.9 + (bl.mix || 0) * (1 - Math.sqrt(u))),
            (1.5 - bl.lean * Math.sqrt(u) * (0.6 + 0.6 * rnd())) * (low ? 0.8 : 1),
            most * (0.5 + 0.6 * rnd()), bl.arch * (0.4 + rnd()) * (low ? bl.slump || 1.5 : 1), rnd);
    }
    for (let i = 0; i < (B.whole() ? T.thatch : 0); i++) {
      const az = i * 2.39996 + 2, r = foot * (0.4 + 0.6 * rnd());
      blade(B, [Math.cos(az) * r, 0.004, Math.sin(az) * r], az + (rnd() - 0.5), 0.12 + 0.5 * rnd(), most * (0.35 + 0.4 * rnd()) * (T.shed || 1), 0.5 * rnd(), rnd, true);
    }
    // The culms, each placed by where its head stands and run back to the
    // foot. A kind that is leafy up its culms has them before it has heads,
    // and keeps some that never carry one (`shoot`).
    const heads = S.head ? B.n(o.v ? T.culms[1] : T.culms[0], T.culms[2]) : 0;
    const bare = !T.stem ? 0 : S.head ? B.n(T.shoots || 0, Math.ceil((T.shoots || 0) / 3)) : B.n(T.culms[0], T.culms[2]);
    const n = heads + bare, room = Math.max(0.02, Math.min(W * T.spread, W * 0.76 - T.fling * T.spike));
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, az = i * 2.39996 + 1 + rnd() * 0.5, shoot = Math.floor((i + 1) * bare / n) > Math.floor(i * bare / n);
      const up = H * (T.tall[0] + T.tall[1] * (1 - u) * (0.7 + 0.3 * rnd())) * (T.jag ? 1 - T.jag * rnd() : 1);
      const top = shoot ? up * (0.5 + 0.15 * rnd()) : Math.max(H * 0.2, (up - T.over * T.spike) * S.grow);
      const r0 = foot * 0.85 * Math.sqrt(u), r1 = room * Math.sqrt(u) * (shoot ? T.apart || 0.7 : 1);
      const cp = bow([Math.cos(az) * r0, 0, Math.sin(az) * r0], [Math.cos(az) * r1, top, Math.sin(az) * r1], B.n(8, 3));
      const cc = S.dry ? C.dry : handMix(C.culm, C.seed, (shoot ? S.tone * 0.4 : S.tone) * (1 - (T.stays || 0)));
      handTube(B.pig, cp, (k) => T.thick * B.n(1, 2) * (1 - 0.55 * k), B.n(T.thick > 0.001 ? 4 : 3, 3),
               C.low && !S.dry ? (k) => handLit(handMix(C.low, cc, k * 3), 0.15) : handLit(cc, 0.15));
      const st = T.stem, nl = st ? B.n(st.n, 2) : 0, spin = rnd() * 6.283;
      for (let j = 0; j < nl; j++) {
        const k = 0.1 + (st.to - 0.1) * j / Math.max(1, nl - 1) + (st.uneven ? st.uneven * (rnd() - 0.5) : 0), p = handAlong(cp, k);
        if (st.sheath && B.whole()) jacket(B, cp, Math.max(0.01, k - st.sheath), k, cc);
        if (low && rnd() < 0.4) continue;
        blade(B, p.at, spin + j * 3.1416 + (rnd() - 0.5) * 0.9, Math.asin(Math.max(-1, Math.min(1, p.dir[1]))) - (st.out || 0.45) - 0.4 * rnd(),
              Math.min(st.len, H * 0.5) * (1 - 0.35 * k) * (0.7 + 0.5 * rnd()), bl.arch * (0.5 + 0.9 * rnd()) * (low ? 1.6 : 1), rnd);
      }
      if (shoot) continue;
      const from = B.pig.pos.length;
      (typeof T.head === 'function' ? T.head : HEADS[T.head])(B, cp, az, rnd);
      pull(B.pig, from, cp[cp.length - 1], W * 0.77);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 7, p.bloom_end || 8);
    // An evergreen tussock never dies back: last year's stems stand over it
    // until the new ones are on their way.
    if (ph < -2.5) return p.foliage_type === 'evergreen' ? 'dry' : 'leaf';
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'bud';
    if (ph < 0.75) return 'flower';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  // The model a row makes. `say`: what else its model says of itself (15j-byhand.js: `skin`, `rises`).
  function model(key, row) {
    return Object.assign({
      key: key, variants: 2, leaf: row.green, stage: row.stage || stage,
      build: (B, o) => { begin(row, o); (row.build || build)(B, o); },
      rises: { leaf: true, bud: true },
      // Blades a millimetre or two wide: its far pictures are taken finer (15ia-handcards.js, V4.56).
      card: { texel: 0.0025 },
    }, row.say);
  }
  for (const key in KINDS) {
    HAND_MODELS[key] = model(key, KINDS[key]);
  }
  // For its kin's chunks (V4.88), each a closed function of its own. `T`, `S` and `LIM` are the
  // row, the stage's numbers and the reach of what is being built: read them inside a head, not before.
  globalThis.handGrass = {
    get T() { return T; }, get S() { return S; }, get LIM() { return LIM; },
    model: model, build: build, begin: begin, stage: stage, STAGES: STAGES, HEADS: HEADS,
    colours: colours, aged: aged, blade: blade, thread: thread, scale: scale, boat: boat, anther: anther,
    spikelet: spikelet, grains: grains, bow: bow, pull: pull, jacket: jacket,
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();
