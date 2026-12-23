// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── A plate of small flowers and its berries, made by hand: the Red Osier
//    Dogwood and the two viburnums (V4.66, F369) ─────────────────────────────
//
// A shrub here is the body the app grows for it (03d-woody.js). This is the one
// part its model sets on that body's shoot ends (22k-woodyparts.js), through
// its year: **a cyme**, a stalk that forks and forks again and brings every end
// up to one shallow dome, the same stalks from bud to fruit. Built on
// 15j-byhand.js's pen from photographs (iNaturalist photo ids).
//
// **The Red Osier Dogwood**, *Cornus sericea* (the owner ticked every box for
// it and wrote no note):
//   * in flower (301866430, 302586019, 48219792): a creamy dome 4.5 to 6 cm
//     across and a third as high, on a stalk of its own clear of the last pair
//     of leaves. One flower is a star of four pointed petals 9 mm across, flat
//     and a little bent back, with four white stamens between them that stand
//     past it and carry small tan heads, a cream disc and a short stout style.
//     It opens unevenly: whole forks are still in bud, blunt cream eggs half a
//     flower long, beside forks in full flower;
//   * past flower (302586019, the same plant on the same day): a starburst of
//     dark red stalks with a dark knob on each, and one to a dozen green
//     berries among them. Some clusters are still in flower beside it;
//   * in fruit (221057288, 554377561, 561155284, 739074715): ten to fifteen
//     berries of 7 to 8 mm, green, then yellow-green, then a dull porcelain
//     white, each with a dark eye and the stub of its style, on stalks from
//     dark red to near black. One cluster holds green ones and white; the
//     flowers that set nothing are small knobs on their stalks among them.
//     Packed into a ball on one shoot and open on the next.
//
// **The Highbush Cranberry**, *Viburnum opulus* (the owner: *"Flowers have the
// distinct false flowers surrounding the actual much smaller flowers in the
// center of the cluster"*, and chose photograph 353432172):
//   * in flower (517977602, 133891304, 353432172): a plate 8 to 10 cm across on a
//     stalk well clear of the last leaves. The middle is a low mound, 5.5 to 6 cm
//     across, of well over a hundred true flowers 4 to 5 mm wide, cream five-lobed
//     cups in six or seven heads, their stamens standing out of them. Round it,
//     just past its edge on long stalks of their own, stand eight to ten false
//     ones, each a third of the mound across, 2 cm: five broad round lobes with a
//     slit between each and the next, flat, pure white, a tan speck at the middle
//     and nothing in it, looking outward as well as up;
//   * in its last month (353432172, 133891304) the ring is as white as before and
//     the true flowers have dropped their stamens and gone tan in the middle, some
//     more than others;
//   * then (211371732, 541793777) green berries, yellow and orange in July, and
//     (179640181, 51178525) clear glossy red ones of 9 mm, ten to twenty pressed
//     together in a bunch that hangs from its stalk;
//   * in winter (58344451, 167101616, 301071062, 252165656) the same bunches,
//     fewer berries to each, darker, some shrunken, on brown stalks.
//
// **The Low-bush Cranberry**, *Viburnum edule*:
//   * in flower (80761572, 134102149, 41787174, 510640660): no ring. A tight
//     cluster 2 to 2.5 cm across of ten to twenty white flowers 7 mm wide, five
//     round lobes lying flat with a gap between each and the next, five short pale
//     heads down in the throat and nothing standing out of it; round buds, tinged
//     pink or green, among them. On a stalk of 2 to 3 cm, red-brown or green,
//     between one pair of leaves, and one to most side shoots of a branch;
//   * in fruit (10080477, 88145260, 151539411, 308093629, 47314096): two to six
//     berries of 9 to 10 mm, amber and then a glossy red, pressed together at the
//     end of a bowed red stalk;
//   * in winter (354194520, 258275838): one to three left, on a bent brown stalk
//     with the dead forks of the cluster still on it.
//
// Estimates, stated (P9): how many of a shrub's shoot ends carry a cluster and
// how many flowers one holds (read off the photographs, where they can be
// counted), what share is still in bud, and every colour, read by eye. The
// catalogue's own flower and fruit colours are not changed. A berry's shine is
// painted, for the scene has no sky to reflect. Nothing is recorded held into
// winter for the dogwood, and nothing is shown; how many of the viburnum's
// bunches are left by January is a guess.

(function () {
  // What differs from kind to kind. len, wid: the box a cluster is built in (m).
  // spread, far, carry: as 22k-woodyparts.js and 22m-cherries.js have them (its
  // `ends`, where a crown's picture of a branch end carries more than its share).
  // tilt, side: radians the cluster's own axis has turned from its twig toward
  // the sky, and sideways, by variant, so that no three face one way.
  // flower, fruit: the cyme (`cyme`) in flower and in fruit: stem, its stalk; out
  // and up, how far its dome reaches and rises (m); fall, how much of that rise
  // it has lost at the rim; rays, how many heads it forks into; crowd, how wide a
  // head is by the dome; n, its ends by variant.
  // open: the flower: across (m), petals, how wide by the flower's radius, how
  // flat it lies and how it bends; its stamens [how many, how long, how far they
  // lean], and the head on each. shut: a bud's length and radius (m). heads:
  // the share of each head's flowers that are open, one number a head.
  // past: by variant, the share of a cluster that has finished in its last month.
  // set: berries by variant [in the last month of flower, in fruit]. berry: its
  // radius (m). mix: by variant, the share of its fruit still green, and turning.
  // A viburnum's: hang, its fruit hangs plumb, and drop, how far from it by
  // variant (radians); small, a true flower's width (m); stand, how far its
  // stamens stand out of it, by its radius; lobe, how wide one of its
  // lobes is by its length, where they lie flat and no stamen stands out of it
  // (without it, a cup with its stamens standing out); tan, by variant, how far
  // they have gone over in its last month; ring: the false flowers, how many by
  // variant, how wide (m), how far out they stand by the mound's own edge, how
  // wide a lobe is by its length and how far they lean out, null for none; set's
  // third is what winter leaves; amber, by variant, the share of its ripe berries
  // still orange; gloss, a berry's light [strength, from, width]; spot, how wide the
  // small bright point on a clear one is, by its radius.
  const KINDS = {
    'cornus sericea': {
      len: 0.056, wid: 0.086, spread: 1, far: 'plate', back: 0,
      tilt: [0.42, 0.12, 0.72], side: [-0.22, 0.26, 0.06],
      flower: { stem: 0.02, out: 0.0195, up: 0.017, fall: 0.62, rays: 6, crowd: 0.42, n: [68, 76, 60] },
      fruit: { stem: 0.018, out: 0.0155, up: 0.0185, fall: 0.75, rays: 5, crowd: 0.46, n: [34, 34, 40], wide: [1, 1.35, 1.15] },
      open: { across: 0.0096, petals: 4, wid: 0.45, lean: 1.5, bend: [0.14, -0.55], stamens: [4, 1, 0.8], head: [0.125, 0.042] },
      shut: [0.0052, 0.0016], heads: [0.96, 0.94, 0.5, 0.97, 0.88, 0.94],
      past: [1, 0.35, 1], set: [[4, 3, 11], [15, 11, 13]], berry: 0.0038, mix: [[0, 0], [0.1, 0.12], [0.25, 0.4]],
      carry: { bud: [0.36, 720], flower: [0.4, 800], late: [0.36, 720], fruit: [0.38, 760] },
      petal: '#fbf9ee', shade: '#e6e8cc', disc: '#ece3ae', anther: '#cfb27c', style: '#dfe2b0', bud: '#f3f0dc', young: '#cfdaa2', ovary: '#9fba6c',
      stalk: '#a3b765', stalk1: '#7d3038', wood: ['#4c2430', '#7b6250', '#96494e'], knob: '#9a4448', knob2: '#b5b452', stub: '#3a2426',
      unripe: '#a9c257', turning: '#d3d98a', ripe: '#e4e9ec', pale: '#ced8ce', eye: '#2b2023', glint: '#ffffff',
    },
    'viburnum opulus': {
      len: 0.08, wid: 0.112, spread: 1, far: 'plate', back: 0, hang: true,
      tilt: [0.35, 0.1, 0.65], side: [-0.22, 0.26, 0.05], drop: [0.12, 0.32, 0.05],
      flower: { stem: 0.044, out: 0.0275, up: 0.0135, fall: 0.62, rays: 7, crowd: 0.33, lean: 0.75, n: [138, 124, 146] },
      fruit: { stem: 0.03, out: 0.0118, up: 0.024, fall: 0.6, rays: 6, crowd: 0.5, lean: 0.6, n: [28, 21, 32] },
      small: 0.0044, stand: 1.12, shut: [0.0032, 0.0014], heads: [0.96, 0.9, 0.95, 0.84, 0.97, 0.93, 0.95], tan: [0.62, 0.34, 0.8],
      ring: { n: [9, 8, 10], across: 0.0195, far: 1.24, wid: 0.76, lean: 0.5 },
      set: [[0, 0, 0], [17, 12, 21], [11, 6, 14]], berry: 0.0045, gloss: [0.06, 0.4, 0.6], spot: 0.24,
      carry: { bud: [0.45, 760], flower: [0.5, 860], late: [0.5, 860], turn: [0.4, 680], fruit: [0.4, 680], held: [0.26, 420] },
      cream: '#f3ebc6', cream2: '#f8f2d6', petal: '#fbfcf8', shade: '#e9efdc', disc: '#e6dba0', tan1: '#c79a62', tan2: '#a8703e', anther: '#efe2ae', dot: '#cfa76a', bud: '#eef0cf', young: '#c3d192', ovary: '#a9bd72',
      stalk: '#93ab5c', stalk1: '#a4b35e', wood: ['#a83844', '#8c2f3a', '#9b3a3c'], dead: '#4d3a30', knob: '#8a4a3a', knob2: '#a9a45a', stub: '#3a2a22',
      unripe: '#b4cb3c', turning: '#e3a83e', blush: '#d65a2c', ripe: '#b9141a', deep: '#860c13', old: '#8a0f15', pale: '#c92f1c', eye: '#5a2a1c', glint: '#fff2ea',
    },
    'viburnum edule': {
      like: 'viburnum opulus', len: 0.05, wid: 0.056, far: 'cross',
      tilt: [0.4, 0.1, 0.7], side: [-0.25, 0.3, 0.05], drop: [0.5, 0.15, 0.8],
      flower: { stem: 0.026, out: 0.0102, up: 0.0085, fall: 0.6, rays: 5, crowd: 0.5, lean: 0.85, n: [18, 14, 21] },
      fruit: { stem: 0.02, out: 0.0068, up: 0.0115, fall: 0.5, rays: 3, crowd: 0.62, lean: 0.6, n: [7, 5, 8] },
      small: 0.0074, lobe: 0.58, shut: [0.0043, 0.0018], heads: [0.82, 0.92, 0.72, 0.86, 0.78], tan: [0.25, 0.1, 0.45], ring: null,
      set: [[0, 0, 0], [4, 3, 5], [2, 1, 3]], amber: [0.75, 0, 0.3], berry: 0.0048,
      carry: { bud: [0.55, 660], flower: [0.6, 760], late: [0.6, 760], turn: [0.45, 560], fruit: [0.45, 560], held: [0.24, 300], ends: { flower: 0.8, late: 0.8 } },
      petal: '#fdfdfb', shade: '#eceed6', anther: '#ecd98c', tan1: '#d3b08a', tan2: '#b08a5e', bud: '#f7d3c8', young: '#dde2a2', ovary: '#b98a72',
      stalk: '#9a5a48', stalk1: '#a8604e', wood: ['#96323a', '#8a4038', '#a03c40'], dead: '#54382c',
      unripe: '#aebf46', turning: '#d2742c', blush: '#cc4526', ripe: '#c3231f', deep: '#98141a', old: '#96161a', pale: '#d8452a', eye: '#4a2a1c',
    },
  };
  // What is not said of a kind that is `like` another is that one's.
  for (const key in KINDS) if (KINDS[key].like) KINDS[key] = Object.assign({}, KINDS[KINDS[key].like], KINDS[key]);
  let T = KINDS['cornus sericea'];             // the kind being built

  function colours() {
    if (!T.C) {
      T.C = {};
      for (const name in T) if (typeof T[name] === 'string' && T[name][0] === '#') T.C[name] = handRgb(T[name]);
      T.C.wood = T.wood.map(handRgb);
    }
    return T.C;
  }

  // ── small shapes ──────────────────────────────────────────────────────────
  // A bead of six triangles: an anther, a knob, a bud a metre off.
  function bead(part, o, ax, len, rad, c0, c1) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), at = part.pos.length / 3, mid = _hdAdd(o, _hdMul(ax, len * 0.5));
    _hdVert(part, o, c0, 9, 0);
    for (let j = 0; j < 3; j++) {
      _hdVert(part, _hdAdd(mid, _hdAdd(_hdMul(U, rad * Math.cos(j * 2.0944)), _hdMul(V, rad * Math.sin(j * 2.0944)))), c1 || c0, 9, 0);
    }
    _hdVert(part, _hdAdd(o, _hdMul(ax, len)), c1 || c0, 9, 0);
    for (let j = 0; j < 3; j++) part.idx.push(at, at + 1 + (j + 1) % 3, at + 1 + j, at + 4, at + 1 + j, at + 1 + (j + 1) % 3);
  }
  // One triangle: `wid` across at its foot, a point at its end.
  function dart(part, p, t, side, len, wid, c0, c1) {
    const at = part.pos.length / 3, h = _hdMul(side, wid / 2);
    _hdVert(part, _hdAdd(p, h), c0, 9, 0); _hdVert(part, _hdAdd(p, _hdMul(t, len)), c1 || c0, 9, 0); _hdVert(part, _hdSub(p, h), c0, 9, 0);
    part.idx.push(at, at + 1, at + 2);
  }
  // A stalk from `a` to `b`: a three-sided rod near the eye, one sliver further off.
  function stalk(B, a, b, rad, c) {
    if (B.whole()) handTube(B.pig, [a, b], rad, 3, c);
    else { const d = _hdSub(b, a); dart(B.pig, b, _hdMul(_hdUnit(d), -1), _hdPerp(_hdUnit(d)), _hdLen(d), rad * 3.2, c); }
  }

  // ── the cyme ──────────────────────────────────────────────────────────────
  // From `foot` along `ax`: rays to a few heads, one in the middle and the rest
  // round it, each head's ends in threes on a fork of their own. Its stalks are
  // drawn here, `thick` at the ends. Back come the ends: where each is (`at`),
  // the way it faces (`dir`), how far out it is (`k`: 0 the middle, 1 the rim)
  // and which head it is of.
  function cyme(B, foot, ax, F, n, wood, thick, rnd) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), spin = rnd() * 6.283, ends = [], grow = F.grow || 1;
    const out = F.out * grow, up = F.up * grow;
    const on = (x, y) => {                                     // a point of the dome, from its place on the flat
      const q = Math.hypot(x, y);
      return _hdAdd(foot, _hdAdd(_hdAdd(_hdMul(U, x * out), _hdMul(V, y * out)), _hdMul(ax, up * (1 - F.fall * q * q))));
    };
    let left = n;
    for (let h = 0; h < F.rays; h++) {
      const az = spin + (h - 1) * 6.2832 / (F.rays - 1) + 0.3 * (rnd() - 0.5), far = h ? 0.62 + 0.1 * (rnd() - 0.5) : 0.06;
      const cx = Math.cos(az) * far, cy = Math.sin(az) * far, m = Math.round(left / (F.rays - h)), turn = rnd() * 6.283, mine = [];
      left -= m;
      for (let j = 0; j < m; j++) {
        const q = F.crowd * Math.sqrt((j + 0.45) / m) * (0.9 + 0.2 * rnd()), a = turn + j * 2.39996;
        const x = cx + q * Math.cos(a), y = cy + q * Math.sin(a), k = Math.hypot(x, y), at = _hdAdd(on(x, y), _hdMul(ax, up * 0.16 * (rnd() - 0.5)));
        const away = k > 1e-3 ? _hdAdd(_hdMul(U, x / k), _hdMul(V, y / k)) : U, lean = Math.min(1.25, k * (F.lean || 0.95)) + 0.24 * (rnd() - 0.5);
        mine.push({ at: at, dir: _hdUnit(_hdAdd(_hdMul(ax, Math.cos(lean)), _hdMul(away, Math.sin(lean)))), k: k, head: h, r: rnd(), a: Math.atan2(y - cy, x - cx) });
      }
      // The ray, bowed up; then threes of its ends, neighbours, on forks of their own.
      const top = on(cx, cy), fork = _hdLerp(_hdAdd(foot, _hdMul(ax, up * 0.06 * (h % 3))), top, 0.46);
      const mid = _hdAdd(_hdLerp(foot, fork, 0.5), _hdMul(_hdAdd(_hdMul(U, cx), _hdMul(V, cy)), out * 0.12));
      if (B.whole()) handTube(B.pig, [foot, mid, fork], (k) => thick * (1.9 - 0.4 * k), 3, wood);
      else stalk(B, foot, top, thick * 1.8, wood);
      mine.sort((p, q) => p.a - q.a);
      for (let j = 0; j < mine.length; j += 3) {
        const three = mine.slice(j, j + 3);
        let c = [0, 0, 0];
        for (const e of three) c = _hdAdd(c, _hdMul(e.at, 1 / three.length));
        const f2 = _hdAdd(_hdLerp(fork, c, 0.42), _hdMul(ax, -up * 0.03));
        if (B.whole()) stalk(B, fork, f2, thick * 1.25, wood);
        for (const e of three) { e.from = f2; ends.push(e); }
      }
    }
    return ends;
  }
  // Which of the ends set fruit: `count` of them, more of the outer than of the
  // inner. Berries press each other aside, so those nearer than `gap` are moved
  // apart until they no more than touch.
  function setFruit(ends, count, gap) {
    const took = ends.slice().sort((a, b) => (b.k + 0.9 * b.r) - (a.k + 0.9 * a.r)).slice(0, count);
    for (let turn = 0; turn < 16; turn++) {
      for (let i = 0; i < took.length; i++) {
        for (let j = 0; j < i; j++) {
          const way = _hdSub(took[i].at, took[j].at), d = _hdLen(way);
          if (d >= gap || d < 1e-7) continue;
          const push = _hdMul(way, (gap - d) / d * 0.5);
          took[i].at = _hdAdd(took[i].at, push); took[j].at = _hdSub(took[j].at, push);
        }
      }
    }
    return new Set(took);
  }

  // ── the dogwood's flower ──────────────────────────────────────────────────
  // A spearhead: widest a third of the way along, drawn to a point.
  const SPEAR = (x) => (x < 0.36 ? 0.5 + 0.5 * Math.sin(1.5708 * x / 0.36) : Math.pow(Math.max(0, 1 - (x - 0.36) / 0.64), 0.8));

  function star(B, o, ax, d, turn) {
    const C = colours(), F = T.open, P = B.pig, r = d / 2, n = F.petals, step = 6.2832 / n;
    if (!B.whole()) {
      for (let k = 0; k < n; k++) {
        const f = handRing(ax, turn + k * step, F.lean + 0.15 * Math.sin(turn * 5 + k * 2.3));
        dart(P, _hdSub(o, _hdMul(f.t, r * 0.05)), f.t, _hdCross(f.t, f.n), r * 0.96, r * F.wid * 1.15, handLit(handMix(C.disc, C.petal, 0.62), 0.7), handLit(C.petal, 0.8));
      }
      return;
    }
    for (let k = 0; k < n; k++) {
      const a = Math.sin(turn * 7 + k * 2.1), b = Math.sin(turn * 11 + k * 3.7), f = handRing(ax, turn + (k + 0.05 * b) * step, F.lean + 0.14 * a);
      handSheet(P, _hdAdd(o, _hdMul(f.r, r * 0.1)), f.t, f.n, {
        len: r * 0.93, wid: r * F.wid, rows: 3, cols: 1, profile: SPEAR, bend: [F.bend[0], F.bend[1] + 0.3 * b], twist: (x) => 0.35 * b * x,
        col: (x) => handLit(handMix(C.shade, C.petal, 0.3 + x * 1.9), 0.8) });
    }
    // The square cream disc, the style, and the stamens between the petals.
    const at = P.pos.length / 3;
    _hdVert(P, _hdAdd(o, _hdMul(ax, r * 0.1)), handLit(C.disc, 0.4), 9, 0);
    for (let k = 0; k < n; k++) _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(handRing(ax, turn + (k + 0.5) * step, 1.5708).r, r * 0.24), _hdMul(ax, r * 0.05))), handLit(handMix(C.disc, C.ovary, 0.25), 0.4), 9, 0);
    for (let k = 0; k < n; k++) P.idx.push(at, at + 1 + k, at + 1 + (k + 1) % n);
    handTube(P, [o, _hdAdd(o, _hdMul(ax, r * 0.5))], (k) => r * (0.055 + 0.025 * k), 3, handLit(C.style, 0.4));
    for (let k = 0; k < F.stamens[0]; k++) {
      const a = Math.sin(turn * 9 + k * 2.7), f = handRing(ax, turn + (k + 0.5 + 0.08 * a) * step, F.stamens[2] + 0.2 * a), side = _hdCross(ax, f.r);
      const e = handSheet(P, _hdAdd(o, _hdMul(f.r, r * 0.16)), f.t, k % 2 ? side : f.n, { len: r * F.stamens[1], wid: r * 0.055, rows: 1, cols: 1, profile: () => 1, col: () => handLit(C.petal, 0.6) });
      // A tan head lying across its end.
      handSheet(P, _hdSub(e.at, _hdMul(side, r * F.head[0])), side, f.n, { len: r * F.head[0] * 2, wid: r * F.head[1] * 2.2, rows: 1, cols: 1, profile: () => 1, col: () => handLit(C.anther, 0.3) });
    }
  }

  // A bud: a blunt egg on the green ovary under it.
  function bud(B, o, ax, len, rad, young) {
    const C = colours(), white = handMix(C.bud, C.young, young);
    if (!B.whole()) { bead(B.pig, o, ax, len * 0.95, rad, handLit(C.ovary, 0.3), handLit(white, 0.6)); return; }
    handLathe(B.pig, o, ax, [[0, rad * 0.45], [len * 0.2, rad * 0.72], [len * 0.3, rad * 0.66], [len * 0.55, rad], [len * 0.82, rad * 0.86], [len, 0]], 5,
              (k) => handLit(k < 0.35 ? C.ovary : handMix(white, C.young, k > 0.9 ? 0.25 : 0), 0.45));
  }

  // A flower that set nothing, or has only just: a small knob on its stalk, the style still on it.
  function knob(B, o, ax, rad, c) {
    const C = colours();
    if (!B.whole()) { dart(B.pig, _hdAdd(o, _hdMul(ax, rad * 2.2)), _hdMul(ax, -1), _hdPerp(ax), rad * 2.6, rad * 2, handLit(c, 0.2)); return; }
    bead(B.pig, o, ax, rad * 2.3, rad, handLit(c, 0.2));
    dart(B.pig, _hdAdd(o, _hdMul(ax, rad * 2)), ax, _hdPerp(ax), rad * 1.8, rad * 0.6, handLit(C.stub, 0.1));
  }

  // A berry at `o` along `ax`, `r` its radius: paler toward the light and
  // greener at its stalk, a soft point of light on it, and at its far end a dark
  // eye with the stub of the style.
  function berry(B, o, ax, r, col, foot, sun, rnd) {
    const C = colours(), U = _hdPerp(ax), V = _hdCross(ax, U), whole = B.whole();
    handLathe(B.pig, o, ax, handEgg(r * 1.94, r, B.n(7, 3), 1, 0.54), B.n(10, T.small ? 4 : 5), (k, a) => {
      const t = 2 * k - 1, s = Math.sqrt(Math.max(0, 1 - t * t));
      const d = _hdDot(_hdAdd(_hdMul(ax, t), _hdAdd(_hdMul(U, Math.cos(a) * s), _hdMul(V, Math.sin(a) * s))), sun);
      const body = handMix(foot, col, 0.35 + k * 1.5), g = T.gloss || [0.55, 0.78, 0.2];
      return handLit(handMix(body, C.glint, whole ? g[0] * Math.max(0, Math.min(1, (d - g[1]) / g[2])) : 0), 0.25);
    });
    if (whole && T.spot) {                                   // a clear one's small bright point, soft at its edge, laid on it
      const at = B.pig.pos.length / 3, mid = _hdAdd(o, _hdMul(ax, r * 0.97)), p = _hdPerp(sun), q = _hdCross(sun, p), edge = handLit(handMix(col, C.glint, 0.12), 0.25);
      _hdVert(B.pig, _hdAdd(mid, _hdMul(sun, r * 1.03)), handLit(C.glint, 0.2), 9, 0);
      for (let j = 0; j < 6; j++) _hdVert(B.pig, _hdAdd(_hdAdd(mid, _hdMul(sun, r)), _hdAdd(_hdMul(p, Math.cos(j * 1.0472) * r * T.spot), _hdMul(q, Math.sin(j * 1.0472) * r * T.spot * 1.4))), edge, 9, 0);
      for (let j = 0; j < 6; j++) B.pig.idx.push(at, at + 1 + j, at + 1 + (j + 1) % 6);
    }
    const end = _hdAdd(o, _hdMul(ax, r * 1.9));
    if (!whole) { if (!T.small) dart(B.pig, _hdSub(end, _hdMul(ax, r * 0.02)), ax, U, r * 0.35, r * 0.55, handLit(C.eye, 0.05)); return; }
    handLathe(B.pig, end, ax, [[-r * 0.05, r * 0.23], [r * 0.06, r * 0.17], [r * 0.03, 0]], 6, () => handLit(C.eye, 0.05));
    if (!T.small) dart(B.pig, end, _hdUnit(_hdAdd(ax, _hdMul(U, 0.5 * (rnd() - 0.5)))), V, r * 0.5, r * 0.16, handLit(C.eye, 0.05));
  }

  // ── the viburnums' flowers ────────────────────────────────────────────────
  // A true one, `d` across: a little five-lobed cup, its stamens standing out of
  // it, cream when it opens and tan once it is `old` (0 to 1).
  function cup(B, o, ax, d, turn, old) {
    const C = colours(), P = B.pig, r = d / 2, U = _hdPerp(ax), V = _hdCross(ax, U), whole = B.whole(), at = P.pos.length / 3;
    const rim = handLit(handMix(whole ? C.cream2 : C.cream, C.tan1, old * (whole ? 0.3 : 0.45)), 0.7), mid = handLit(handMix(C.disc, C.tan2, 0.15 + 0.85 * old), 0.4);
    const on = (a, k, up) => _hdAdd(o, _hdAdd(_hdMul(ax, r * up), _hdAdd(_hdMul(U, Math.cos(a) * r * k), _hdMul(V, Math.sin(a) * r * k))));
    if (!whole) {                                            // a metre off: a four-cornered speck
      for (let j = 0; j < 4; j++) _hdVert(P, on(turn + j * 1.5708, 1, 0.3), j % 2 ? rim : handMix(rim, mid, 0.5), 9, 0);
      P.idx.push(at, at + 1, at + 2, at, at + 2, at + 3);
      return;
    }
    // Gone over, it has dropped its stamens, and a tan bowl shows inside the lobes.
    const gone = old >= 0.4, on1 = at + (gone ? 6 : 1);
    _hdVert(P, on(0, 0, 0), mid, 9, 0);
    for (let k = 0; gone && k < 5; k++) _hdVert(P, on(turn + k * 1.2566, 0.42, 0.13), handMix(rim, mid, 0.8), 9, 0);
    for (let j = 0; j < 15; j++) _hdVert(P, on(turn + (Math.floor(j / 3) + [0, 0.22, 0.78][j % 3]) * 1.2566, j % 3 ? 1 : 0.58, j % 3 ? 0.42 : 0.2), j % 3 ? rim : handMix(rim, mid, 0.55), 9, 0);
    for (let j = 0; !gone && j < 15; j++) P.idx.push(at, on1 + j, on1 + (j + 1) % 15);
    for (let k = 0; gone && k < 5; k++) {
      const a = at + 1 + k, b = at + 1 + (k + 1) % 5, e = on1 + 3 * k;
      P.idx.push(at, a, b, a, e, e + 1, a, e + 1, e + 2, a, e + 2, b, b, e + 2, on1 + (3 * k + 3) % 15);
    }
    for (let k = 0; !gone && k < 5; k++) {
      const f = handRing(ax, turn + (k + 0.02) * 1.2566, 0.5 + 0.18 * Math.sin(turn * 7 + k * 2.9)), foot = _hdAdd(o, _hdMul(f.r, r * 0.12)), long = r * T.stand;
      const thread = handLit(handMix(C.cream2, C.tan1, 0.5 * old), 0.6), side = _hdCross(ax, f.r);
      dart(P, _hdAdd(foot, _hdMul(f.t, long)), _hdMul(f.t, -1), side, long, r * 0.12, thread);
      dart(P, _hdSub(_hdAdd(foot, _hdMul(f.t, long)), _hdMul(side, r * 0.17)), side, f.t, r * 0.36, r * 0.3, handLit(handMix(C.anther, C.tan2, 0.8 * old), 0.3));
    }
  }
  // Five round lobes lying flat, `wid` how wide one is by its length, `cols` how
  // many pieces across: the false flower's, and the Low-bush Cranberry's small one.
  function lobes(B, o, ax, d, turn, white, foot, wid, cols, rnd) {
    const P = B.pig, r = d / 2, whole = B.whole(), rows = whole ? 2 : 1;
    for (let k = 0; k < 5; k++) {
      const b = rnd() - 0.5, f = handRing(ax, turn + (k + 0.06 * b) * 1.2566, 1.5 + 0.3 * (rnd() - 0.5)), side = _hdCross(f.n, f.t), L = r * (0.96 + 0.1 * b), at = P.pos.length / 3;
      _hdVert(P, _hdAdd(o, _hdMul(f.r, r * (whole ? 0.03 : -0.12))), handLit(foot, 0.8), 9, 0);
      for (let i = 1; i <= rows; i++) {
        for (let j = 0; j <= cols; j++) {
          const a = -1 + 2 * j / cols, th = a * (whole ? 1.45 : 0.75), out = i / rows * Math.cos(th), y = Math.pow(out * Math.cos(th), 0.7), x = out * Math.sin(th) * wid * (whole ? 1.05 : 1.2);
          const lift = 0.1 * y * y + 0.18 * b * x + 0.05 * y * Math.sin(a * 4 + k * 2.3 + turn);
          _hdVert(P, _hdAdd(o, _hdAdd(_hdAdd(_hdMul(f.t, L * y), _hdMul(side, L * x)), _hdMul(f.n, L * lift))), handLit(handMix(foot, white, 0.25 + 1.2 * y), 0.8), 9, 0);
        }
      }
      for (let j = 0; j < cols; j++) P.idx.push(at, at + 1 + j, at + 2 + j);
      for (let i = 1; i < rows; i++) for (let j = 0; j < cols; j++) { const p = at + 1 + (i - 1) * (cols + 1) + j, q = p + cols + 1; P.idx.push(p, q, p + 1, p + 1, q, q + 1); }
    }
  }
  // A false one, `d` across: a slit between each lobe and the next, pure white,
  // with a speck at the middle and nothing in it.
  function blank(B, o, ax, d, turn, young, rnd) {
    const C = colours(), r = d / 2;
    lobes(B, o, ax, d, turn, handMix(C.petal, C.young, young), handMix(C.shade, C.young, young), T.ring.wid, B.whole() ? 7 : 2, rnd);
    if (B.whole()) bead(B.pig, _hdAdd(o, _hdMul(ax, r * 0.02)), ax, r * 0.1, r * 0.06, handLit(C.dot, 0.2));
  }
  // A true one with nothing standing out of it: lobes with a gap between each and
  // the next, and five short pale heads in the throat.
  function small(B, o, ax, d, turn, old, rnd) {
    const C = colours(), r = d / 2;
    lobes(B, o, ax, d, turn, handMix(C.petal, C.tan1, 0.6 * old), handMix(C.shade, C.tan2, 0.6 * old), T.lobe, B.whole() ? 6 : 2, rnd);
    for (let k = 0; B.whole() && k < 5; k++) {
      const f = handRing(ax, turn + (k + 0.5) * 1.2566, 1.3);
      dart(B.pig, _hdAdd(_hdAdd(o, _hdMul(f.t, r * 0.34)), _hdMul(ax, r * 0.1)), _hdMul(f.t, -1), _hdCross(ax, f.r), r * 0.3, r * 0.26, handLit(handMix(C.anther, C.tan2, 0.8 * old), 0.5), handLit(C.shade, 0.6));
    }
  }

  // A viburnum's part: the plate in flower, or the bunch it leaves, hanging.
  function plate(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % 3, fruit = st === 'fruit' || st === 'green' || st === 'turn' || st === 'held', bare = st === 'held';
    const F = Object.assign({}, fruit ? T.fruit : T.flower, { grow: st === 'bud' ? 0.6 : 1 }), lean = fruit ? T.drop[v] : T.tilt[v];
    const wood = handLit(bare ? C.dead : fruit ? C.wood[v] : handMix(C.stalk, C.stalk1, rnd()), 0.18), thin = T.thin || 0.00034;
    const to = _hdUnit([Math.sin(T.side[v]) * (fruit ? 0.6 : 1), Math.cos(lean), Math.sin(lean)]);
    const stem = handPath([0, 0, 0], [0, 1, 0], to, F.stem * F.grow, B.n(4, 1), 1), foot = stem[stem.length - 1];
    handTube(B.pig, stem, (k) => thin * (3 - 0.5 * k), B.n(5, 3), wood);
    const ends = cyme(B, foot, to, F, F.n[v], wood, thin, rnd), sun = _hdUnit(T.hang && fruit ? [0.35, -0.6, 0.72] : [0.3, 0.55, 0.75]);
    if (fruit) {
      const set = setFruit(ends, T.set[bare ? 2 : 1][v], T.berry * 1.96);
      for (const e of ends) {
        const y = rnd(), x = rnd();
        if (!set.has(e)) {                                   // set nothing: a stub of its stalk
          const at = _hdLerp(e.from, e.at, 0.6);
          stalk(B, e.from, at, thin * 0.9, wood);
          if (y > 0.5) knob(B, at, e.dir, T.berry * 0.17, handMix(C.knob, bare ? C.stub : C.knob2, 0.6 * x));
          continue;
        }
        const poor = bare && x > 0.8, r = T.berry * (0.92 + 0.16 * y) * (st === 'turn' ? 0.92 : st === 'green' ? 0.7 : poor ? 0.72 : bare ? 0.95 : 1);
        const col = st === 'green' ? C.unripe : st === 'turn' ? handMix(handMix(C.unripe, C.turning, Math.min(1, x * 1.5)), C.blush, Math.max(0, x - 0.72) * 1.4) : bare ? handMix(C.old, C.deep, poor ? 1 : 0.6 * x) : T.amber && x < T.amber[v] ? handMix(C.turning, C.blush, 0.6 * y) : handMix(C.ripe, x > 0.85 ? C.blush : C.deep, x > 0.85 ? 0.45 : 0.3 * y);
        const under = st === 'green' || st === 'turn' ? C.unripe : bare ? C.deep : C.pale;
        stalk(B, e.from, e.at, thin * 1.05, wood);
        berry(B, _hdSub(e.at, _hdMul(e.dir, r * 0.1)), e.dir, r, col, under, sun, rnd);
      }
      return;
    }
    for (const e of ends) {
      const x = rnd(), y = rnd(), open = st !== 'bud' && y <= T.heads[(e.head + v * 2) % T.heads.length];
      const own = _hdSub(e.from, e.at);                        // its own stalk, a sliver, and none a metre off
      if (B.whole()) dart(B.pig, e.at, _hdUnit(own), _hdPerp(_hdUnit(own)), _hdLen(own), thin * 2, wood);
      if (!open && st === 'bud' && !B.whole()) { dart(B.pig, _hdAdd(e.at, _hdMul(e.dir, T.shut[0])), _hdMul(e.dir, -1), _hdPerp(e.dir), T.shut[0], T.shut[1] * 2, handLit(handMix(C.bud, C.young, 0.6), 0.6), handLit(C.ovary, 0.3)); continue; }
      if (!open && st === 'bud') { bead(B.pig, e.at, e.dir, T.shut[0] * (0.7 + 0.2 * x), T.shut[1] * 0.8, handLit(C.ovary, 0.3), handLit(handMix(C.bud, C.young, 0.6), 0.6)); continue; }
      if (!open) { const k = 0.9 + 0.3 * x; bud(B, e.at, e.dir, T.shut[0] * k, T.shut[1] * k, 0.3 * x); continue; }
      const old = st === 'late' ? Math.max(0, Math.min(1, T.tan[v] + 1.1 * (x - 0.5))) : 0.1 * x;
      if (T.lobe) small(B, e.at, e.dir, T.small * (0.88 + 0.24 * x), x * 6.283, old, rnd); else cup(B, e.at, e.dir, T.small * (0.88 + 0.24 * x), x * 6.283, old);
    }
    if (!T.ring) return;
    // The ring of false flowers, each on a long stalk of its own from an outer
    // ray, past the edge of the plate, looking out as well as up.
    const U = _hdPerp(to), V = _hdCross(to, U), R = T.ring, n = R.n[v], spin = rnd() * 6.283;
    for (let i = 0; i < n; i++) {
      const az = spin + (i + 0.55 * (rnd() - 0.5)) * 6.2832 / n, away = _hdAdd(_hdMul(U, Math.cos(az)), _hdMul(V, Math.sin(az)));
      const far = F.out * F.grow * R.far * (0.9 + 0.22 * rnd()), high = F.up * F.grow * (0.55 + 0.5 * rnd()), at = _hdAdd(foot, _hdAdd(_hdMul(away, far), _hdMul(to, high)));
      const tip = R.lean + 0.7 * (rnd() - 0.4), dir = _hdUnit(_hdAdd(_hdMul(to, Math.cos(tip)), _hdMul(away, Math.sin(tip)))), from = _hdAdd(foot, _hdAdd(_hdMul(away, far * 0.35), _hdMul(to, high * 0.45)));
      if (B.whole()) handTube(B.pig, [foot, from, _hdSub(at, _hdMul(dir, far * 0.08)), at], thin * 1.2, 3, wood); else stalk(B, foot, at, thin * 1.4, wood);
      blank(B, at, dir, R.across * (st === 'bud' ? 0.45 : 0.86 + 0.3 * rnd()), rnd() * 6.283, st === 'bud' ? 0.6 : 0, rnd);
    }
  }

  // ── through the year ──────────────────────────────────────────────────────
  function build(B, o) {
    if (T.small) { plate(B, o); return; }
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % 3, fruit = st === 'fruit' || st === 'green' || st === 'turn' || st === 'held';
    const G = fruit ? T.fruit : T.flower, done = st === 'late' ? T.past[v] : 0;
    const F = Object.assign({}, G, { grow: st === 'bud' ? 0.62 : 1, out: G.out * (G.wide ? G.wide[v] : 1) });
    // A cluster that has finished shows its stalks, and they have turned red.
    const wood = handLit(fruit ? C.wood[v] : done > 0.9 ? C.stalk1 : handMix(C.stalk, C.stalk1, 0.3 * done), 0.18);
    const to = _hdUnit([Math.sin(T.side[v]), Math.cos(T.tilt[v]), Math.sin(T.tilt[v])]);
    const stem = handPath([0, 0, 0], [0, 1, 0], to, F.stem * F.grow, B.n(4, 1), 1), foot = stem[stem.length - 1];
    handTube(B.pig, stem, (k) => 0.00095 - 0.00015 * k, B.n(5, 3), wood);
    const ends = cyme(B, foot, to, F, F.n[v], wood, 0.00032, rnd), sun = _hdUnit([0.3, 0.55, 0.75]);
    const set = fruit || done ? setFruit(ends, T.set[fruit ? 1 : 0][v], T.berry * (fruit ? 1.96 : 1.5)) : new Set();
    for (const e of ends) {
      const x = e.r, y = rnd();
      if (set.has(e) && (fruit || x < done)) {
        const m = T.mix[v], unripe = !fruit || x < m[0], turning = !unripe && x < m[0] + m[1];
        const r = T.berry * (0.92 + 0.16 * y) * (fruit ? (unripe ? 0.86 : 1) : 0.62 + 0.2 * y), col = unripe ? handMix(C.unripe, C.turning, 0.35 * y) : turning ? handMix(C.turning, C.ripe, y * 0.6) : C.ripe;
        stalk(B, e.from, e.at, 0.0004, wood);
        berry(B, _hdSub(e.at, _hdMul(e.dir, r * 0.1)), e.dir, r, col, unripe || turning ? C.unripe : C.pale, sun, rnd);
        continue;
      }
      if (fruit || x < done) {
        // Set nothing: shorter than the rest, for nothing has pulled it out.
        const at = _hdLerp(e.from, e.at, fruit ? 0.72 : 0.8);
        stalk(B, e.from, at, 0.0003, wood);
        knob(B, at, e.dir, 0.00085 + 0.0004 * y, handMix(C.knob, fruit && y > 0.55 ? C.knob2 : C.stub, fruit ? 0.7 * y : 0.4));
        continue;
      }
      stalk(B, e.from, e.at, 0.00028, wood);
      if (st === 'bud' || rnd() > T.heads[(e.head + v * 2) % T.heads.length]) {
        const s = st === 'bud' ? 0.62 : 0.86 + 0.24 * y;
        bud(B, e.at, e.dir, T.shut[0] * s, T.shut[1] * s, st === 'bud' ? 0.75 : 0.45 * rnd());
      } else star(B, e.at, e.dir, T.open.across * (0.9 + 0.2 * y), rnd() * 6.283);
    }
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
        name: 'cyme', len: K.len, wid: K.wid, variants: 3, far: K.far || 'cross', tile: 128, stage: stage,
        sit: { share: (s) => (K.carry[s] || [0, 0])[0], most: (s) => (K.carry[s] || [0, 0])[1], ends: (s) => (K.carry.ends && K.carry.ends[s]) || (K.carry[s] || [0, 0])[0],
               how: (s) => (K.hang && (s === 'green' || s === 'turn' || s === 'fruit' || s === 'held') ? 'hang' : 'along'), back: K.back },
        build: (B, o) => { T = K; build(B, o); },
      }],
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, KINDS: KINDS };
})();
