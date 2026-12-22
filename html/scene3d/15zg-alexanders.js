// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The umbels, made by hand: the Heart-leaved Alexanders (V4.60, F369) ────
//
// *Zizia aptera*, the first made of the umbels: a stem's end sends out a ring
// of straight rays, each ray ends in a knot of small flowers, and the knots
// stand together as one head. The water parsnip and the smooth sweet cicely
// are to be rows of the same table (KINDS). Built on 15j-byhand.js's pen from
// the photographs the owner picked (iNaturalist photo ids).
//
// The owner, on the reference page, 21 December 2026: *"The clustering of the
// model is good but the individual flowers are not. They model flowers appear
// more open than they should be."* (Ticked as most wrong: petals, size,
// leaves, habit.)
//
//   * **the flower** (477080681, 20327298): two and a half millimetres across
//     and nearly as deep, on a stalk of its own as long again. Five yellow
//     petals, each folded along its middle and its tip tucked in over the
//     flower, so that it stays all but shut: a five-cornered ball, a cleft
//     between each two corners, and never a star. Under it the green ovary;
//     out of one in a few, a stamen or two;
//   * **the head** (477080681, 20327298; from the side 392857972): fifteen to
//     seventeen rays, straight, pale green, a millimetre thick; at the end of
//     each a knot of twelve to twenty flowers a centimetre and a quarter
//     across, with room between one knot and the next; the whole a low dome
//     six to seven centimetres wide;
//   * **the leaf** at the ground (392857972, 324606085): one heart on a long
//     stalk, eight to eleven centimetres, broadest a third of the way up,
//     blunt at the tip, its edge in fine even teeth, its veins leaving low
//     and running forward; leathery, a greyed blue-green. On the stem
//     (75570337) three smaller hearts to a leaf, folded, a yellower green;
//   * **the plant** (392857972, 84557703): the leaves stand in a clump half as
//     high as the plant; above them smooth stout stems, each with two or three
//     leaves, forking from the upper ones into smaller, lower, later heads;
//   * **in fruit** (534967976, green; 416802106 and 546649580, ripe): each
//     knot a burst of small green fruits on their stalks, then a tight bunch
//     of ribbed grains, straw yellow, brown at the tip.
//
// **Through the year**, from the months recorded for it (flowering May to
// July; none are recorded for its fruit): the clump comes up in April with its
// heads in bud; in May the first head of each stem is in flower and the side
// ones are still shut; in June all are; in July the first are in green fruit
// and the side ones in their last flowers; ripe fruit until the frost; in
// winter dry stems, the rays standing bare or with a few grains, over the
// clump's leaves gone flat.
//
// Estimates, stated (P9): the stems (eight; the catalogue records twelve
// flowering stems, and with their side heads these carry twenty), the leaves
// at the ground (twenty-seven, by the fourteen that show in 392857972), the
// flowers of a knot (thirteen, drawn three millimetres across where they are
// two and a half, so that they fill a knot as eighteen do), that the side
// heads run a month behind, that the bare rays outlast the autumn, and every
// colour, read off the photographs by eye and by the owner's clicks.

(function () {
  // What differs from one umbel to the next, each read off its own photographs;
  // a pair of numbers is a length in metres and as a share of the plant's
  // height, and the smaller is drawn. The stems: how many (whole, the other
  // variant, light), how far apart their feet stand (of the width), how far the
  // outermost leans, how much shorter the shortest, how thick at foot and tip
  // (m). `ground`: the leaves of the clump, how many, a blade's length, how
  // high the middle ones are held and how far out they stand (of the height;
  // of the width), their tone (of the plant's leaf colour) and outline
  // (`E`, below at edge()). `cauline`: a stem's leaves, of three leaflets, how
  // far up they stand. `main`, `side`: a stem's own head and those that fork
  // from it: how far its rays reach, how many (whole, light), the flowers of a
  // knot. Then a ray's thickness (m), a flower's own stalk, its size, a fruit's length.
  const KINDS = {
    'zizia aptera': {
      green: '#7c9c62',
      stems: [8, 7, 8], foot: 0.05, lean: 0.3, short: 0.3, thick: [0.0024, 0.0014],
      ground: { n: [27, 25, 12], blade: [0.108, 0.18], high: 0.44, reach: 0.24, stalk: 0.0013, tone: [0.84, 0.93, 0.98],
                E: { off: 0.37, long: 0.5, half: 0.39, notch: 0.34, egg: 0.3, point: 0.05, sharp: 12, teeth: 18, bite: 0.022,
                     cup: 0.45, fold: 0.1, droop: 0.16, vein: 0.6 } },
      cauline: { at: [0.36, 0.62, 0.8], blade: [0.054, 0.09], stalk: [0.03, 0.05], tone: [1.06, 1.05, 0.86],
                 E: { off: 0.4, long: 0.5, half: 0.33, notch: 0.24, egg: 0.45, point: 0.08, sharp: 14, teeth: 14, bite: 0.028,
                      cup: 0, fold: 0.42, droop: 0.2, vein: 0.45 } },
      main: { rad: [0.028, 0.0467], rays: [15, 6], knot: 13 }, side: { rad: [0.0185, 0.031], rays: [9, 3], knot: 8 },
      ray: 0.0006, own: [0.0034, 0.0057], size: [0.003, 0.005], fruit: [0.0034, 0.0057],
      col: { petal: '#f8f01c', gap: '#b8aa1c', ovary: '#a3b64a', thread: '#ece05a', bud: '#c3c545', bud1: '#dfd03a',
             ray: '#a6bf50', stem0: '#8ea861', stem1: '#a3bb62', fr0: '#9cc152', fr1: '#cdcb68', crown: '#a07a40', dry: '#8d7857' } },
  };
  let T = KINDS['zizia aptera'];       // the kind being built
  function colours() {
    if (!T.C) { T.C = {}; for (const k in T.col) T.C[k] = handRgb(T.col[k]); }
    return T.C;
  }
  const sz = (v, m) => Math.min(v[0], m * v[1]);

  // How far a blade's edge is from where its stalk joins, by the angle from its
  // tip (in blade lengths): an oval set forward of the stalk's end (`off`; its
  // half length `long`, its half width `half`), a little drawn out at the tip
  // (`point`, `sharp`), a notch straight back (`notch`). blade() makes it
  // broader low down (`egg`) and cuts its teeth (`teeth` a side, `bite` deep).
  function edge(th, E) {
    const c = Math.cos(th), s = Math.sin(th), A = E.long * E.long, W = E.half * E.half;
    const a2 = c * c / A + s * s / W, b2 = -2 * c * E.off / A, c2 = E.off * E.off / A - 1;
    const r = (-b2 + Math.sqrt(b2 * b2 - 4 * a2 * c2)) / (2 * a2);
    return (r + (c > 0 ? E.point * Math.pow(c, E.sharp) : 0)) * (1 - Math.exp(-Math.pow((3.1416 - Math.abs(th)) / E.notch, 2)));
  }
  // A blade `L` long, from `at` (where its stalk ends) heading `dir`, its face
  // to `up`: a fan round the stalk's end, with a ring within where it cups
  // (`cup` its edges lifted in a curve, `fold` along a crease; `droop` its tip).
  function blade(B, at, dir, up, L, E, tone, shade) {
    const part = B.leaf, side = _hdUnit(_hdCross(up, dir)), whole = B.whole(), n = whole ? 4 * E.teeth : 8;
    const rings = whole && E.cup ? [0.55, 1] : [1], base = part.pos.length / 3;
    const put = (k, share) => {
      const th = -3.1416 + 6.2832 * k / n, tooth = whole && share === 1 ? (k % 2 ? 1 : -1) : 0;
      const r = edge(th, E) * share * (1 + E.bite * tooth * Math.min(1, (3.1416 - Math.abs(th)) * 2.5)), a = r * Math.cos(th);
      const b = r * Math.sin(th) * (1 + E.egg * (0.4 - a));
      const lift = E.cup * b * b + E.fold * Math.abs(b) - E.droop * Math.max(0, a) * Math.max(0, a);
      const p = _hdAdd(at, _hdAdd(_hdMul(dir, a * L), _hdAdd(_hdMul(side, b * L), _hdMul(up, lift * L))));
      const v = shade * (0.9 + 0.12 * Math.max(0, a) + (tooth > 0 ? 0.08 : 0));
      p[1] = Math.max(0.002, p[1]);
      // The leaf shader's veins, fewer and further forward than its own: four a side, from low on the midrib.
      _hdVert(part, p, [v * tone[0], v * tone[1], v * tone[2]], Math.max(-1, Math.min(1, b / (E.half * 1.15))), E.vein * Math.max(0, Math.min(1, (a + 0.14) / 1.02)));
    };
    put(n / 2, 0);
    for (const share of rings) for (let k = 0; k <= n; k++) put(k, share);
    for (let k = 0; k < n; k++) {
      const i0 = base + 1 + k;
      part.idx.push(base, i0, i0 + 1);
      if (rings.length > 1) part.idx.push(i0, i0 + n + 1, i0 + 1, i0 + 1, i0 + n + 1, i0 + n + 2);
    }
  }

  // A small round thing with few faces, a flower, a bud or a fruit: from `o`
  // along `ax`, `foot` the colour of its lower end (none: that end is left
  // open, where nothing sees it), then rings of `n` points, each [how far
  // along, how far out, colour], every second one turned by half a step, and
  // the `top` they close to. The kit's turned shape spends a third more.
  function bead(part, o, ax, n, foot, rings, top, spin) {
    const U0 = _hdPerp(ax), V0 = _hdCross(ax, U0), b = part.pos.length / 3;
    if (foot) _hdVert(part, o, foot, 9, 0);
    const r0 = b + (foot ? 1 : 0);
    rings.forEach((g, i) => {
      for (let j = 0; j < n; j++) {
        // A ring of two sorts (six numbers) alternates: a petal's keel, the cleft beside it.
        const an = spin + (j + 0.5 * i) * 6.2832 / n, q = g.length > 3 && j % 2 ? 3 : 0;
        _hdVert(part, _hdAdd(o, _hdAdd(_hdMul(ax, g[q]), _hdAdd(_hdMul(U0, Math.cos(an) * g[q + 1]), _hdMul(V0, Math.sin(an) * g[q + 1])))), g[q + 2], 9, 0);
      }
    });
    const t = part.pos.length / 3, last = r0 + (rings.length - 1) * n, two = rings[0].length > 3;
    _hdVert(part, _hdAdd(o, _hdMul(ax, top[0])), top[1], 9, 0);
    for (let j = 0; j < n; j++) {
      const k = (j + 1) % n;
      if (foot && !two) part.idx.push(b, r0 + k, r0 + j);
      else if (foot && j % 2 === 0) part.idx.push(b, r0 + (j + 2) % n, r0 + j);      // from keel to keel: the cleft is a hair outside
      for (let i = 0; i + 1 < rings.length; i++) {
        const a = r0 + i * n;
        part.idx.push(a + j, a + k, a + n + j, a + k, a + n + k, a + n + j);
      }
      part.idx.push(last + j, last + k, t);
    }
  }
  // A thread too thin to be a tube: one flat strip, turned any way.
  function strip(part, a, b, w, ca, cb, rnd) {
    const d = _hdUnit(_hdSub(b, a)), s = _hdMul(_hdTurn(_hdPerp(d), d, rnd() * 3.14), w * 0.5), i = part.pos.length / 3;
    _hdVert(part, _hdSub(a, s), ca, 9, 0); _hdVert(part, _hdAdd(a, s), ca, 9, 0);
    _hdVert(part, _hdSub(b, s), cb, 9, 0); _hdVert(part, _hdAdd(b, s), cb, 9, 0);
    part.idx.push(i, i + 1, i + 2, i + 1, i + 3, i + 2);
  }

  // One flower at the end of its stalk, all but shut: five folded petals, the
  // corners, a cleft between each two, their tips met over the middle.
  function flower(B, o, ax, s, tint, under, rnd) {
    const C = colours(), lit = (c, t) => [c[0] * tint, c[1] * tint, c[2] * tint, t], spin = rnd() * 6.283;
    bead(B.pig, o, ax, 10, under ? lit(C.ovary, 0.3) : null,
         [[s * 0.52, s * 0.54, lit(C.petal, 0.8), s * 0.48, s * 0.465, lit(C.gap, 0.5)]], [s * 0.9, lit(handMix(C.petal, C.gap, 0.35), 0.6)], spin);
    // Stamens stand out of one in five, on the knot's outer side.
    for (let j = 0, d; under && j < 2 && rnd() < 0.4; j++) {
      d = handRing(ax, spin + 0.6 + j * 2.5, 0.5 + 0.4 * rnd()).t;
      const a = _hdAdd(o, _hdMul(ax, s * 0.7)), e = _hdAdd(a, _hdMul(d, s * 0.62));
      strip(B.pig, a, e, s * 0.07, lit(C.thread, 0.5), lit(C.thread, 0.5), rnd);
      bead(B.pig, e, d, 3, null, [[0, s * 0.09, lit(C.thread, 0.5)]], [s * 0.15, lit(C.thread, 0.5)], 0);
    }
  }

  // The knot at a ray's end `o`: `m` flowers (`what`: open, bud, or the fruit
  // green, ripe or dry), each on a stalk of its own, set out over the knot's
  // round top in a sunflower's order. `fine`: a fruit is blunt, not a spindle.
  function knot(B, o, up, what, m, H, rnd, fine) {
    const C = colours(), s = sz(T.size, H), own = sz(T.own, H), fl = sz(T.fruit, H), spin = rnd() * 6.283;
    const wide = what === 'open' ? 1.5 : what === 'green' ? 1.35 : what === 'ripe' ? 1.05 : 1.3;
    const l0 = own * (what === 'open' ? 1 : what === 'green' ? 1 : what === 'ripe' ? 0.75 : 0.3);
    for (let i = 0; i < m; i++) {
      const lean = wide * Math.sqrt((i + 0.5) / m), f = handRing(up, i * 2.39996 + spin, lean), tint = what === 'open' ? 1.14 + 0.2 * rnd() : 0.9 + 0.16 * rnd();
      const e = _hdAdd(o, _hdMul(f.t, l0 * (0.72 + 0.2 * lean + 0.25 * rnd()))), under = lean > 1;
      const ax = _hdUnit(_hdAdd(f.t, _hdMul(up, 0.35)));
      if (lean > 0.45 && what !== 'bud') strip(B.pig, o, e, 0.0003, handLit(C.ray, 0.2), handLit(C.ovary, 0.2), rnd);
      if (what === 'open') flower(B, e, ax, s * (0.9 + 0.2 * rnd()), tint, under, rnd);
      else if (what === 'bud') {
        bead(B.pig, e, ax, 4, handLit(C.ovary, 0.2), [[s * 0.4, s * 0.36, handLit(C.bud, 0.3)]], [s * 0.75, handLit(C.bud1, 0.3)], i);
      } else {
        const c = (what === 'green' ? C.fr0 : what === 'ripe' ? C.fr1 : C.dry).map((v) => v * tint), top = what === 'green' ? C.fr0 : handMix(c, C.crown, 0.5);
        const l = fl * (what === 'green' ? 0.8 : 1), w = l * (what === 'green' ? 0.2 : 0.24);
        bead(B.pig, e, ax, what === 'green' ? 4 : 5, handLit(c, 0.2),
             fine ? [[l * 0.3, w, handLit(c, 0.25)], [l * 0.82, w * 0.85, handLit(c, 0.25)]] : [[l * 0.55, w * 1.1, handLit(c, 0.25)]],
             [l, handLit(top, 0.2)], i);
      }
    }
  }

  // A head: its rays from the stem's end `at` to where the knots stand, which
  // are set out over a low dome, so none is crowded and the middle is not bare.
  function umbel(B, at, ax, U, what, H, rnd, fine) {
    const C = colours(), grow = what === 'bud' ? 0.42 : 1, R = sz(U.rad, H) * grow, n = B.n(U.rays[0], U.rays[1]), spin = rnd() * 6.283;
    const ray = what === 'dry' ? C.dry : what === 'ripe' ? handMix(C.ray, C.fr1, 0.6) : C.ray;
    for (let k = 0; k < n; k++) {
      const s = Math.sqrt((k + 0.5) / n), r = handRing(ax, k * 2.39996 + spin + (rnd() - 0.5) * 0.3, 1.571).t;
      const tip = _hdAdd(at, _hdAdd(_hdMul(ax, R * (0.95 - 0.42 * s * s + 0.12 * (rnd() - 0.5))), _hdMul(r, R * s * (1 + 0.12 * (rnd() - 0.5)))));
      const up = _hdUnit(_hdLerp(ax, _hdUnit(_hdSub(tip, at)), 0.55));
      if (!B.whole()) {
        // The light plant is the shadow: a bead where each knot stands.
        strip(B.pig, at, tip, 0.0014, handLit(ray, 0.2), handLit(ray, 0.2), rnd);
        const w = sz(T.own, H) * 1.7 * grow;
        bead(B.pig, _hdSub(tip, _hdMul(up, w * 0.5)), up, 3, handLit(ray, 0.2), [[w * 0.8, w, handLit(C.petal, 0.3)]], [w * 1.5, handLit(C.petal, 0.3)], k);
        continue;
      }
      handTube(B.pig, [at, tip], (x) => T.ray * (1 - 0.25 * x) * (what === 'bud' ? 0.8 : 1), 3, (x) => handLit(handMix(C.stem1, ray, 0.3 + 0.7 * x), 0.25));
      if (what === 'dry' && k % 3) continue;
      knot(B, tip, up, what, Math.round(U.knot * (0.8 + 0.3 * s) * (what === 'dry' ? 0.4 : 1)), H, rnd, fine);
    }
  }

  // A stem's leaf: three leaflets, the middle one on a short stalk.
  function stemLeaf(B, at, dir, up, L, stalk, shade, rnd) {
    const Q = T.cauline, end = _hdAdd(at, _hdMul(dir, stalk)), t = [shade * 0.95, shade, shade * 0.7];
    if (B.whole()) handTube(B.leaf, [at, end], 0.0009, 3, t);
    for (let k = -1; k <= 1; k++) {
      const d = _hdTurn(dir, up, k * (1.1 + 0.2 * rnd())), e = k ? end : _hdAdd(end, _hdMul(dir, L * 0.16));
      if (!k && B.whole()) handTube(B.leaf, [end, e], 0.0007, 3, t);
      blade(B, e, d, _hdTurn(up, d, (rnd() - 0.5) * 0.7), L * (k ? 0.88 : 1) * (0.92 + 0.16 * rnd()), Q.E, Q.tone, shade);
    }
  }

  // By stage: the share of the clump's leaves, whether they lie flat, how tall
  // the stems stand, and what their own heads and the side ones carry (`slow`:
  // one side head in three is behind).
  const STAGES = {
    leaf:   { leaves: 1 },
    budded: { leaves: 1, tall: 0.8, main: 'bud', side: 'bud' },
    flower: { leaves: 1, tall: 1, main: 'open', side: 'bud' },
    full:   { leaves: 1, tall: 1, main: 'open', side: 'open' },
    late:   { leaves: 1, tall: 1, main: 'green', side: 'open' },
    seed:   { leaves: 1, tall: 1, main: 'ripe', side: 'ripe', slow: 'green' },
    dry:    { leaves: 0.4, lie: 1, tall: 1, main: 'dry', side: '' },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, C = colours(), lie = S.lie || 0, G = T.ground;
    // The clump: blades set out in a sunflower's order, the middle ones highest and most upright.
    const nl = Math.max(3, Math.round(B.n(G.n[o.v ? 1 : 0], G.n[2]) * S.leaves));
    for (let i = 0; i < nl; i++) {
      const az = i * 2.39996 + rnd() * 0.5, rr = Math.sqrt((i + 0.5) / nl), shade = 0.8 + 0.26 * rnd();
      const L = sz(G.blade, H) * (0.72 + 0.4 * rnd()) * (lie ? 0.8 : 1), hy = Math.min(H * G.high, W * 0.45) * (1 - 0.6 * rr * rr) * (0.7 + 0.4 * rnd()) * (lie ? 0.12 : 1);
      const foot = [Math.cos(az) * 0.01, 0.003, Math.sin(az) * 0.01], to = [Math.cos(az) * W * G.reach * rr, hy + 0.006, Math.sin(az) * W * G.reach * rr];
      const mid = _hdLerp(foot, to, 0.5), n = B.n(5, 2), pts = [];
      mid[1] += hy * 0.16;
      for (let j = 0; j <= n; j++) pts.push(_hdLerp(_hdLerp(foot, mid, j / n), _hdLerp(mid, to, j / n), j / n));
      handTube(B.leaf, pts, G.stalk * B.n(1, 1.4), B.n(4, 3), [shade * 0.95, shade * 0.98, shade * 0.72]);
      const be = lie ? 0 : 0.95 - 0.6 * rr + (rnd() - 0.5) * 0.6, a2 = az + (rnd() - 0.5) * 1.3, dir = handDir(a2, be);
      blade(B, to, dir, _hdTurn(handDir(a2, be + 1.571), dir, (rnd() - 0.5) * (lie ? 0.4 : 1.2)), L, G.E, G.tone, shade);
    }
    if (!S.main) return;
    const dry = !!lie, ns = Math.max(1, Math.round(B.n(T.stems[o.v ? 1 : 0], T.stems[2]) * (dry ? 0.7 : 1))), top = sz(T.main.rad, H) * 0.95;
    const sc = (k) => handLit(dry ? C.dry : handMix(C.stem0, C.stem1, k), 0.15);
    for (let i = 0; i < ns; i++) {
      // The first stem stands in the middle and is the tallest.
      const az = i * 2.39996 + 1 + rnd() * 0.5, out = Math.sqrt(i / ns), d0 = handDir(az, 1.571 - 0.03 - T.lean * out);
      const tall = (H * (1 - T.short * (i / Math.max(1, ns - 1))) * (0.97 + 0.05 * rnd()) - top) * S.tall;
      const pts = handPath([Math.cos(az) * W * T.foot * out, 0, Math.sin(az) * W * T.foot * out], d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.55)), tall, B.n(7, 3), 1);
      handTube(B.pig, pts, (k) => T.thick[0] + (T.thick[1] - T.thick[0]) * k, B.n(6, 3), sc);
      const tip = handAlong(pts, 1);
      umbel(B, tip.at, tip.dir, T.main, S.main, H, rnd, true);
      T.cauline.at.forEach((k0, j) => {
        const k = k0 + 0.06 * (rnd() - 0.5), q = handAlong(pts, k), a2 = az + 2 + j * 2.6 + rnd() * 0.5, f = handRing(q.dir, a2, 0.95);
        if (!dry) stemLeaf(B, q.at, f.t, f.n, sz(T.cauline.blade, H) * (1 - 0.22 * j), sz(T.cauline.stalk, H) * (1 - 0.35 * j), 0.88 + 0.2 * rnd(), rnd);
        // From the second leaf of every stem, and the third of every other, a side head.
        if (!j || !S.side || (j === 2 && i % 2)) return;
        const g = handRing(q.dir, a2 + 0.3, 0.55), len = tall * (1 - k) * (j === 1 ? 0.82 : 1.02) * (0.85 + 0.25 * rnd());
        const bp = handPath(q.at, g.t, _hdUnit(_hdLerp(g.t, [0, 1, 0], 0.7)), len, B.n(4, 2), 1);
        handTube(B.pig, bp, (x) => T.thick[1] * (0.85 - 0.25 * x), B.n(5, 3), sc(1));
        const e = handAlong(bp, 1);
        umbel(B, e.at, e.dir, T.side, S.slow && i % 3 === 0 ? S.slow : S.side, H, rnd, false);
      });
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 7);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.34) return 'flower';
    if (ph < 0.84) return 'full';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      // Coming up in spring it is the summer's plant, shorter.
      rises: { leaf: true, budded: true },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();
