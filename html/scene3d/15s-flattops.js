// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Four flat tops and a plume, made by hand (V4.50, V4.51; F369) ───────────
//
// Boreal yarrow, stiff goldenrod, Joe-Pye weed and pink pussytoes: four of
// the plants the owner starred, and four whose flowers are one thing, many
// small heads crowded at the ends of branches that all reach one level. The
// owner's notes, 21 December 2026, are about that crowd:
//
//   * yarrow: *"The flower head could be more dense."*
//   * stiff goldenrod: *"Flower structure is very different from actual. The
//     flowers ought to be more dense and the pistils ought to be coming out
//     of the flowers too."*
//   * Joe-Pye weed: *"This one looks mostly right. The flowers come from an
//     individual stalk though some stalks are lumped together for the whole
//     plant structure. Flower could be slightly more dense. The leaves come
//     off the stem of the stalk individually. (the pisque island county photo
//     may be the best representative)"*
//   * pink pussytoes: *"The leaves part of the plant does lay low but not
//     entirely flat against the gorund. The stems also have some thin leaves
//     rather than being bare. The leave are green but also silvery."*
//
// One model with four sets of numbers (KINDS), built on 15j-byhand.js's pen
// from the photographs the owner picked (iNaturalist photo ids):
//
//   * **yarrow** (742029447, 143722126, 214441910; leaves 586855591,
//     594533140): a white lace cap of small heads touching one another, each
//     five round rays about a cream middle; leaves cut twice into a feather,
//     grey-green, up a woolly stem and longer at the ground;
//   * **stiff goldenrod** (220516823, 417645951, 710934; 441445007): a domed
//     gold top of heads, each a few short rays about a bristle of florets and
//     styles; stiff grey oval leaves climbing a stout stem, large stalked
//     ones at the ground; a tan brush in seed (430833961, 13478372);
//   * **Joe-Pye weed** (250898204, the one the owner names; 424593258,
//     310074313): one dark stem a stalk, each with whorls of four toothed
//     lance leaves, and a wide domed top of dusty pink heads, each a narrow
//     cup of bracts with threads standing out of it;
//   * **pink pussytoes** (410492566, 77936898, 285828363; 83025575): a
//     silver mat of small spoon leaves held just off the ground; woolly stems
//     a hand high carrying a few narrow leaves and a knot of heads, each an
//     egg of papery bracts, rose below and white at the tip, a tuft showing.
//
// **The elegant goldenrod** (*Solidago lepida*, V4.51) is the stiff one's head
// carried another way. The owner: *"The flower layout needs work."* From its
// picks (47120870, 148982091, 471946224; in seed 561106820): not a flat top
// but a plume, the stem's last hand-span set all round with branches, long
// below and short above, each arching out and lined with small gold heads
// along its upper side; and lance leaves, toothed, crowded up the whole stem.
//
// **The prairie goldenrod** (V4.52), *Solidago missouriensis*, in 40% of the
// plans, is another plume. The owner: *"Leaves ought to be thinner and more
// sparse as the climb the stem."* From its picks (85686988, 354898222,
// 299038323, 231248976; the leaves 690074443, 78054071): a shorter, narrower
// plume than the elegant one's, its branches lined with heads along their
// upper side, on a smooth stem; and the leaves long, narrow and three-nerved,
// most of them in a tuft at the ground and on the stem's lowest third, few
// and small above.
//
// **Through the year**, each from the months recorded for it: leafy stems (a
// mat, for the pussytoes); buds; flower; the last heads among the first gone
// to seed; seed; and the dry stems holding their tops through the winter.
//
// Estimates, stated (P9): each kind's stems (KINDS: the catalogue's count for
// the yarrow, the goldenrod and Joe-Pye weed, fewer for the pussytoes), the
// heads drawn in a top (about a hundred, of several hundred on a yarrow), and
// every colour
// here, read off the photographs by eye and by the owner's clicks.

(function () {
  // `top`: its radius and how far it domes (a share of the radius), the
  // branches under it and the heads on it (each: whole, light), one head's
  // size (m), how far down the stem the branches leave it.
  // `stems`: whole, its other variant, light. `out`, `lean`: how far apart the
  // stems stand (a share of the width) and lean.
  const KINDS = {
    'achillea borealis': {
      head: 'yarrow', green: '#6f9066', stems: [7, 6, 4], out: 0.24, lean: 0.14, thick: 0.0018,
      top: { rad: 0.036, dome: 0.28, branches: [12, 4], heads: [112, 7], size: 0.0034, reach: 0.12 },
      ray: '#f8f8f1', mid: '#d6cea2', bud: '#c8d0b0', seed: '#b8a682', dry: '#6c5b47', stem: '#8ba07c' },
    'solidago rigida': {
      head: 'goldenrod', green: '#7f9a76', stems: [4, 3, 2], out: 0.18, lean: 0.08, thick: 0.0032,
      top: { rad: 0.05, dome: 0.45, branches: [12, 4], heads: [100, 7], size: 0.0054, reach: 0.14 },
      ray: '#f5c91f', mid: '#dfa618', bud: '#b4c45c', seed: '#d6cfbc', dry: '#4e4338', stem: '#8c9c7c' },
    'eutrochium maculatum': {
      head: 'joepye', green: '#5f9440', stems: [5, 4, 3], out: 0.3, lean: 0.05, thick: 0.0045,
      top: { rad: 0.075, dome: 0.55, branches: [14, 4], heads: [130, 9], size: 0.007, reach: 0.1 },
      ray: '#dc9cb6', mid: '#f1dbe4', bud: '#a85c80', seed: '#cdbca8', dry: '#5d4a40', stem: '#5c3248' },
    'antennaria rosea': {
      head: 'pussytoes', green: '#8ea37f', stems: [8, 7, 5], out: 0.34, lean: 0.12, thick: 0.0009,
      top: { rad: 0.008, dome: 0.4, branches: [1, 1], heads: [7, 3], size: 0.006, reach: 0.05 },
      ray: '#d65870', mid: '#f6efe8', bud: '#c8687c', seed: '#eadfc8', dry: '#8f8672', stem: '#b9c2ae' },
  };
  // The elegant goldenrod (V4.51) is the stiff one's head on a plume, not a
  // flat top: `plume` is its length (m, and never more than a fifth of the
  // plant), its branches (whole, light) and the heads on its longest.
  KINDS['solidago lepida'] = {
    head: 'goldenrod', lite: true, green: '#6d964e', stems: [6, 5, 4], out: 0.3, lean: 0.07, thick: 0.0028,
    top: { rad: 0, dome: 0, branches: [1, 1], heads: [1, 1], size: 0.0046, reach: 0.1 },
    plume: { len: 0.19, branches: [16, 6], heads: 15 },
    ray: '#f2c41c', mid: '#dca818', bud: '#b6c65c', seed: '#d8d0bc', dry: '#4e4338', stem: '#7f9a5c' };
  // The prairie goldenrod (V4.52): a narrower plume (`spread` its branches'
  // length, `share` its own of the stem, `lean` how far they stand off), and `sparse`:
  // narrow leaves, the longest at the ground, few and small up the stem.
  KINDS['solidago missouriensis'] = {
    head: 'goldenrod', lite: true, sparse: true, green: '#789a56', stems: [5, 4, 3], out: 0.26, lean: 0.1, thick: 0.0022,
    top: { rad: 0, dome: 0, branches: [1, 1], heads: [1, 1], size: 0.0046, reach: 0.1 },
    plume: { len: 0.15, branches: [14, 5], heads: 14, spread: 0.6, share: 0.3, lean: 0.75 },
    ray: '#f3cf12', mid: '#d2ac05', bud: '#bcc85a', seed: '#d8d0bc', dry: '#51463a', stem: '#93a064' };
  let T = KINDS['achillea borealis'];
  function colours() {
    if (!T.C) {
      T.C = { ray: handRgb(T.ray), mid: handRgb(T.mid), bud: handRgb(T.bud), seed: handRgb(T.seed),
              dry: handRgb(T.dry), stem: handRgb(T.stem), cup: handRgb('#9fae62'), wool: handRgb('#f2f2ec') };
    }
    return T.C;
  }

  // One head at `o` facing `ax`, `s` its size. `state`: 'bud', 'open',
  // 'spent' or 'seed'.
  function head(B, o, ax, s, state, dry, rnd, knob) {
    const C = colours(), kind = T.head, whole = B.whole();
    const gone = state === 'seed' || state === 'spent';
    const body = dry ? C.dry : gone ? C.seed : state === 'bud' ? C.bud : C.ray;
    if (!whole) {
      // Far off the heads are a few knobs of their colour that fill the top.
      handLathe(B.pig, o, ax, [[-knob * 0.3, knob * 0.6], [0, knob], [knob * 0.5, 0]], 5, () => handLit(body, 0.3));
      return;
    }
    if (kind === 'pussytoes') {
      // An egg of papery bracts, rose below and white at the tip; a tuft on top.
      handLathe(B.pig, o, ax, handEgg(s, s * 0.38, 4, 0.8, 0.8), 6,
                (k) => handLit(dry ? C.dry : gone ? handMix(C.seed, C.mid, k) : handMix(C.ray, C.mid, Math.pow(k, 1.3)), 0.4));
      for (let j = 0; j < 6; j++) {
        const f = handRing(ax, j * 1.047 + rnd(), 0.5);
        handSheet(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, s * 0.5), _hdMul(f.r, s * 0.3))), f.t, f.n, {
          len: s * 0.5, wid: s * 0.3, rows: 1, cols: 1, profile: handOutline(0.4, 0.8, 0.8, 1),
          col: () => handLit(dry ? C.dry : C.mid, 0.6) });
      }
      if (state !== 'bud') {
        handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, s * 0.8)), ax, _hdPerp(ax), {
          len: s * (gone ? 1.1 : 0.45), wid: s * (gone ? 1.3 : 0.6), rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
          col: () => handLit(dry ? C.seed : C.mid, 0.9) });
      }
      return;
    }
    if (kind === 'joepye') {
      // A narrow cup of bracts, threads standing out of it.
      handLathe(B.pig, o, ax, [[0, s * 0.14], [s * 0.3, s * 0.27], [s * 0.9, s * 0.25], [s, s * 0.1]], 5,
                (k) => handLit(dry ? C.dry : gone ? C.seed : handMix(C.bud, C.ray, 0.3 + 0.7 * k), 0.35));
      if (state !== 'bud') {
        for (let j = 0; j < 2; j++) {
          handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, s * 0.8)), ax, _hdTurn(_hdPerp(ax), ax, rnd() * 6 + j * 1.571), {
            len: s * (gone ? 1.3 : 1.1), wid: s * (gone ? 1.9 : 1.7), rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
            col: () => handLit(dry ? C.seed : gone ? C.seed : handMix(C.ray, C.mid, 0.55), 0.9) });
        }
      }
      return;
    }
    if (state === 'bud' || gone) {
      // Shut, a bead; gone to seed, the bead and its brush.
      handLathe(B.pig, o, ax, handEgg(s * (kind === 'yarrow' ? 1.0 : 1.3), s * 0.42, 3, 0.8, 0.8), 4, () => handLit(dry ? C.dry : body, 0.3));
      if (gone && kind === 'goldenrod') {
        handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, s * 0.9)), ax, _hdPerp(ax), {
          len: s * 1.5, wid: s * 2, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => handLit(dry ? C.dry : C.seed, 0.9) });
      }
      return;
    }
    if (kind === 'yarrow') {
      // Five round rays about a cream middle.
      for (let j = 0; j < 5; j++) {
        const f = handRing(ax, j * 1.2566 + rnd() * 0.3, 1.3);
        handSheet(B.pig, o, f.t, f.n, { len: s, wid: s * 1.3, rows: 1, cols: 1, profile: handOutline(0.62, 0.55, 0.4, 1),
                                        col: () => handLit(C.ray, 0.75) });
      }
      handLathe(B.pig, o, ax, [[0, s * 0.36], [s * 0.3, s * 0.38], [s * 0.5, 0]], 4, () => handLit(C.mid, 0.3));
      return;
    }
    // Goldenrod: a small cup, a few short rays, and a bristle of florets and styles.
    handLathe(B.pig, o, ax, [[0, s * 0.2], [s * 0.9, s * 0.45], [s * 1.15, s * 0.4]], 4, (k) => handLit(handMix(C.cup, C.ray, k), 0.3));
    const top = _hdAdd(o, _hdMul(ax, s * 1.1));
    const nr = T.lite ? 6 : 9, nf = T.lite ? 2 : 5;
    for (let j = 0; j < nr; j++) {
      const f = handRing(ax, j * 6.2832 / nr + rnd() * 0.3, 1.1 + 0.3 * rnd());
      handSheet(B.pig, top, f.t, f.n, { len: s * (0.85 + 0.3 * rnd()), wid: s * 0.4, rows: 1, cols: 1,
                                        profile: handOutline(0.5, 0.6, 0.6, 1), col: () => handLit(C.ray, 0.7) });
    }
    for (let j = 0; j < nf; j++) {
      const d = handRing(ax, j * 2.39996, 0.15 + 0.4 * (j / 5)).t;
      handLathe(B.pig, top, d, [[0, s * 0.1], [s * 0.45, s * 0.12], [s * 0.6, 0]], 3, () => handLit(C.mid, 0.4));
      handSheet(B.pig, _hdAdd(top, _hdMul(d, s * 0.5)), d, _hdPerp(d), { len: s * 0.55, wid: s * 0.07, rows: 1, cols: 1,
                                                                        profile: () => 1, col: () => handLit(C.ray, 0.5) });
    }
  }

  // A top: heads set close over one dome, in a sunflower's order so none is
  // crowded and none alone; under them the branches that leave the stem's last
  // stretch, each head on a short stalk from the nearest. `scale` under 1 is a
  // smaller side top.
  function top(B, pts, scale, what, dry, rnd) {
    const C = colours(), P = T.top, tip = handAlong(pts, 1), ax = tip.dir, rad = P.rad * scale;
    const twig = dry ? C.dry : handMix(C.stem, C.ray, T.head === 'joepye' ? 0.5 : 0.15);
    const nb = Math.max(1, Math.round(B.n(P.branches[0], P.branches[1]) * (scale < 1 ? 0.6 : 1)));
    const ends = [];
    for (let b = 0; b < nb; b++) {
      const rr = nb > 1 ? rad * 0.92 * Math.sqrt((b + 0.5) / nb) : 0, r = handRing(ax, b * 2.39996 + 1, 1.571).t;
      const share = rad ? rr / rad : 0;
      const end = _hdAdd(tip.at, _hdAdd(_hdMul(r, rr), _hdMul(ax, rad * (0.3 - P.dome * share * share))));
      const from = handAlong(pts, 1 - P.reach * (0.2 + 0.8 * share)).at;
      const mid = _hdAdd(_hdLerp(from, end, 0.5), _hdAdd(_hdMul(r, rr * 0.3), _hdMul(ax, -rad * 0.12)));
      const bp = [];
      for (let i = 0; i <= B.n(3, 1); i++) {
        const x = i / B.n(3, 1);
        bp.push(_hdLerp(_hdLerp(from, mid, x), _hdLerp(mid, end, x), x));
      }
      handTube(B.pig, bp, T.thick * 0.42, 3, handLit(twig, 0.15));
      ends.push(end);
    }
    const n = Math.max(1, Math.round(B.n(P.heads[0], P.heads[1]) * scale * scale));
    const knob = rad / Math.sqrt(n) * 1.25;
    for (let i = 0; i < n; i++) {
      const rr = rad * Math.sqrt((i + 0.5) / n), g = handRing(ax, i * 2.39996 + rnd() * 0.3, 1.571).t;
      const share = rad ? rr / rad : 0;
      const at = _hdAdd(tip.at, _hdAdd(_hdMul(g, rr), _hdMul(ax, rad * (0.55 - P.dome * share * share) + P.size * 0.5 * rnd())));
      if (B.whole() && n > 1) {
        let best = ends[0], bd = Infinity;
        for (const e of ends) { const dd = _hdLen(_hdSub(e, at)); if (dd < bd) { bd = dd; best = e; } }
        handTube(B.pig, [best, at], T.thick * 0.2, 3, handLit(twig, 0.15));
      }
      head(B, at, _hdUnit(_hdAdd(ax, _hdMul(g, 0.45 * share))), P.size * (0.88 + 0.24 * rnd()), what(i), dry, rnd, knob);
    }
  }

  // A plume: the stem's top carries side branches all the way up it, longest
  // low down and shorter to the tip, each arching out and lined with heads
  // along its upper side.
  function plume(B, pts, what, dry, rnd) {
    const C = colours(), P = T.plume, tip = handAlong(pts, 1), twig = dry ? C.dry : handMix(C.stem, C.ray, 0.25);
    const long = Math.min(P.len, _hdLen(_hdSub(tip.at, pts[0])) * (P.share || 0.24)), nod = handDir(rnd() * 6.283, 0.7);
    const axis = handPath(tip.at, tip.dir, _hdUnit(_hdLerp(tip.dir, nod, 0.3)), long, B.n(6, 3), 1.6);
    handTube(B.pig, axis, T.thick * 0.5, 3, handLit(twig, 0.15));
    const nb = B.n(P.branches[0], P.branches[1]);
    let n = 0;
    for (let b = 0; b < nb; b++) {
      const t = (b + 0.5) / nb, q = handAlong(axis, t * 0.94), f = handRing(q.dir, b * 2.39996, (P.lean || 0.95) - 0.4 * t);
      const bl = long * (0.14 + 0.4 * Math.pow(1 - t, 0.8)) * (P.spread || 1);
      const bp = handPath(q.at, f.t, _hdUnit(_hdAdd(f.r, [0, -0.15, 0])), bl, B.n(4, 2), 1.2);
      handTube(B.pig, bp, T.thick * 0.28, 3, handLit(twig, 0.15));
      if (!B.whole()) {
        // Far off a branch is one long knob of its colour.
        for (let i = 0; i < 2; i++) {
          head(B, handAlong(bp, 0.35 + 0.45 * i).at, [0, 1, 0], T.top.size, what(n++), dry, rnd, bl * 0.28);
        }
        continue;
      }
      const per = Math.max(3, Math.round(P.heads * bl / (long * 0.48 * (P.spread || 1))));
      for (let i = 0; i < per; i++) {
        const at = handAlong(bp, (i + 0.8) / (per + 0.3)), side = _hdCross(at.dir, [0, 1, 0]);
        const p = _hdAdd(at.at, _hdAdd([0, T.top.size * 0.7, 0], _hdMul(side, (i % 2 ? 1 : -1) * T.top.size * (0.6 + 0.5 * rnd()))));
        head(B, p, _hdUnit(_hdAdd([0, 1, 0], _hdMul(side, (rnd() - 0.5) * 0.8))), T.top.size * (0.85 + 0.3 * rnd()), what(n++), dry, rnd, 0);
      }
    }
  }

  // A yarrow's leaf: a feather, cut twice.
  function feather(B, at, dir, up, len, shade) {
    const side = _hdCross(up, dir), n = B.n(11, 4);
    handSheet(B.leaf, at, dir, up, { len: len, wid: len * 0.03, rows: B.n(3, 1), cols: 1, profile: () => 1, bend: [0.1, -0.5],
                                     uv: 'par', col: () => [shade * 0.9, shade * 0.93, shade * 0.82] });
    for (let j = 0; j < n; j++) {
      const x = 0.12 + 0.86 * (j / (n - 1)), l = len * 0.13 * Math.sin(Math.PI * Math.pow(x, 0.7)) + len * 0.02;
      const p = _hdAdd(at, _hdAdd(_hdMul(dir, len * x * Math.cos(0.3 * x)), _hdMul(up, -len * x * x * 0.2)));
      for (let s = -1; s <= 1; s += 2) {
        handSheet(B.leaf, p, _hdUnit(_hdAdd(_hdMul(side, s), _hdMul(dir, 0.55))), up, {
          len: l, wid: l * 0.55 * B.n(1, 1.6), rows: B.n(2, 1), cols: 1, profile: handOutline(0.45, 0.4, 1.2, 1),
          bend: [0.2, -0.3], uv: 'par', col: (u) => [shade * (0.9 + 0.1 * u), shade, shade * 0.88] });
      }
    }
  }

  // The leaves of each kind up one stem, and at the ground.
  function leaves(B, pts, H, base, rnd) {
    const kind = T.head, shade = () => 0.8 + 0.25 * rnd();
    if (kind === 'yarrow') {
      handLeaves(B, pts, { n: B.n(12, 6), from: 0.06, to: 0.86, lean: (k) => 0.95 - 0.25 * k,
                           draw: (b, at, d, up, k) => feather(b, at, d, up, Math.min(0.11, H * 0.22) * (1 - 0.5 * k), shade()) }, rnd);
      for (let i = 0; i < (base ? B.n(4, 2) : 0); i++) {
        const az = rnd() * 6.283, el = 0.5 + 0.4 * rnd();
        feather(B, pts[0], handDir(az, el), handDir(az, el + 1.571), Math.min(0.13, H * 0.26), shade());
      }
    } else if (T.sparse) {
      // The prairie goldenrod: narrow and three-nerved, the longest on the
      // stem's lowest third and at the ground, few and small above.
      const one = (k) => {
        const l = Math.min(0.1, H * 0.17) * Math.pow(1 - 0.7 * k, 1.1) * (0.85 + 0.3 * rnd());
        return { len: l, wid: Math.max(0.0022, l * 0.1) * B.n(1, 1.8), stalk: 0, peak: 0.5, foot: 0.3, tip: 1.4, rise: 0.1,
                 droop: 0.3 + 0.3 * rnd(), fold: 0.35, veins: 'par', shade: shade(), rows: 4, cols: 1 };
      };
      handLeaves(B, pts, { n: B.n(8, 4), from: 0.04, to: 0.38, lean: 0.6, leaf: one }, rnd);
      handLeaves(B, pts, { n: B.n(6, 3), from: 0.46, to: 0.9, lean: 0.45, leaf: one }, rnd);
      for (let i = 0; i < (base ? B.n(5, 3) : 0); i++) {
        const az = rnd() * 6.283, el = 0.75 + 0.45 * rnd(), l = Math.min(0.14, H * 0.24) * (0.75 + 0.4 * rnd());
        handLeaf(B, [pts[0][0], 0.004, pts[0][2]], handDir(az, el), handDir(az, el + 1.571), {
          len: l, wid: l * 0.13 * B.n(1, 1.5), stalk: l * 0.25, peak: 0.55, foot: 0.25, tip: 1.3, droop: 0.5, fold: 0.35,
          veins: 'par', shade: shade(), rows: 5, cols: 2 });
      }
    } else if (T.plume) {
      // The elegant goldenrod: lance leaves, toothed, crowded all the way up.
      handLeaves(B, pts, { n: B.n(26, 12), from: 0.05, to: 0.97, lean: (k) => 1.05 - 0.3 * k, leaf: (k) => {
        const l = Math.min(0.11, H * 0.12) * (0.55 + 0.45 * Math.sin(Math.PI * Math.min(1, 0.15 + k))) * (0.85 + 0.3 * rnd());
        return { len: l, wid: l * 0.17 * B.n(1, 1.7), stalk: 0, peak: 0.4, foot: 0.3, tip: 1.5, teeth: 5, rise: 0.15,
                 droop: 0.35 + 0.35 * rnd(), fold: 0.3, shade: shade(), rows: 5, cols: 2 };
      } }, rnd);
    } else if (kind === 'goldenrod') {
      handLeaves(B, pts, { n: B.n(18, 9), from: 0.06, to: 0.86, lean: 0.62, leaf: (k) => {
        const l = Math.min(0.075, H * 0.075) * (1 - 0.55 * k);
        return { len: l, wid: l * 0.42 * B.n(1, 1.3), stalk: 0, peak: 0.45, foot: 0.45, tip: 0.9, rise: 0.15, droop: 0.15,
                 fold: 0.35, shade: shade(), rows: 4, cols: 2 };
      } }, rnd);
      for (let i = 0; i < (base ? B.n(3, 2) : 0); i++) {
        const az = rnd() * 6.283, el = 0.55 + 0.4 * rnd(), l = Math.min(0.14, H * 0.15);
        handLeaf(B, pts[0], handDir(az, el), handDir(az, el + 1.571), {
          len: l, wid: l * 0.36, stalk: l * 0.5, peak: 0.45, foot: 0.25, tip: 0.85, droop: 0.45, fold: 0.3, shade: shade(), rows: 5, cols: 2 });
      }
    } else if (kind === 'joepye') {
      handLeaves(B, pts, { n: B.n(7, 5), from: 0.14, to: 0.86, per: 4, turn: 0.785, lean: 1.05, leaf: (k) => {
        const l = Math.min(0.17, H * 0.115) * (0.65 + 0.35 * Math.sin(Math.PI * Math.min(1, k + 0.2)));
        return { len: l, wid: l * 0.27 * B.n(1, 1.3), stalk: l * 0.07, peak: 0.38, foot: 0.2, tip: 1.5, teeth: 9, rise: 0.15,
                 droop: 0.35 + 0.3 * rnd(), fold: 0.3, shade: shade(), rows: 6, cols: 2 };
      } }, rnd);
    } else {
      // Pussytoes: a few narrow leaves held to the stem.
      handLeaves(B, pts, { n: B.n(5, 2), from: 0.12, to: 0.8, lean: 0.5, leaf: () => ({
        len: 0.014, wid: 0.0028 * B.n(1, 1.6), stalk: 0, peak: 0.4, foot: 0.6, tip: 1.2, droop: 0.1, fold: 0.3, veins: 'par',
        shade: shade(), rows: 2, cols: 1 }) }, rnd);
    }
  }

  // What the heads of a top are doing, by stage: the head's number in.
  const STAGES = {
    leaf:   null,
    budded: () => 'bud',
    flower: (i) => (i % 6 === 0 ? 'bud' : 'open'),
    late:   (i) => (i % 5 < 2 ? 'spent' : 'open'),
    seed:   () => 'seed',
    dry:    () => 'seed',
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const what = STAGES[st], dry = st === 'dry', mat = T.head === 'pussytoes';
    if (mat) {
      // The mat: small rosettes of spoon leaves, held just off the ground.
      const n = B.n(30, 14);
      for (let i = 0; i < n; i++) {
        const az = i * 2.39996 + rnd(), rr = W * 0.42 * Math.sqrt((i + 0.5) / n);
        const c = [Math.cos(az) * rr, 0.007, Math.sin(az) * rr];
        for (let j = 0; j < B.n(9, 5); j++) {
          const a = j * 2.39996 + i, el = 0.3 + 0.45 * rnd(), l = Math.min(0.028, W * 0.085) * (0.7 + 0.5 * rnd());
          handLeaf(B, c, handDir(a, el), handDir(a, el + 1.571), {
            len: l, wid: l * 0.46 * B.n(1, 1.5), stalk: 0, peak: 0.68, foot: 0.25, tip: 0.6, droop: 0.3, fold: 0.3,
            shade: 0.72 + 0.25 * rnd(), rows: 5, cols: 2 });
        }
      }
    }
    if (mat && !what) return;
    const stems = B.n(o.v ? T.stems[1] : T.stems[0], T.stems[2]);
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + rnd() * 0.6, out = Math.sqrt((i + 0.5) / stems);
      const c0 = [Math.cos(az) * W * T.out * out, 0, Math.sin(az) * W * T.out * out];
      const d0 = handDir(az, 1.571 - 0.04 - T.lean * out);
      const len = H * (mat ? 0.55 + 0.4 * rnd() : T.plume ? 0.66 + 0.14 * rnd() : 0.8 + 0.17 * rnd()) - T.top.rad * 0.6;
      const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.7)), Math.max(0.03, len), B.n(7, 3), 1);
      handTube(B.pig, pts, (k) => T.thick * (1 - 0.45 * k), B.n(5, 3), (k) => {
        const c = dry ? C.dry : C.stem, v = 0.68 + 0.32 * Math.min(1, k * 4);
        return [c[0] * v, c[1] * v, c[2] * v, 0.12];
      });
      if (B.whole() && !dry && (mat || T.head === 'yarrow')) {
        // Wool on the stem.
        handFringe(B.fuzz, pts, _hdPerp(handAlong(pts, 0.5).dir), T.thick * 2.2, handLit(C.wool, 0.9),
                   handRun(HAND_COAT, 0.5, rnd()), 0.2);
      }
      if (!dry) leaves(B, pts, H, i < 3, rnd);
      if (!what) continue;
      if (T.plume) { plume(B, pts, what, dry, rnd); continue; }
      top(B, pts, 1, what, dry, rnd);
      // Joe-Pye weed: two smaller tops beside the first, from the last whorl.
      for (let s = 0; s < (T.head === 'joepye' ? 2 : 0); s++) {
        const q = handAlong(pts, 0.86), f = handRing(q.dir, s * 3.1416 + i, 0.55);
        const sp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.6)), len * 0.13, B.n(3, 2), 1);
        handTube(B.pig, sp, T.thick * 0.5, B.n(4, 3), handLit(dry ? C.dry : C.stem, 0.12));
        top(B, sp, 0.55, what, dry, rnd);
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 7, p.bloom_end || 8);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.75) return 'flower';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      // The tall ones come up with the spring; a mat is at the ground all year.
      rises: KINDS[key].head === 'pussytoes' ? {} : { leaf: true, budded: true },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();
