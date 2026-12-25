// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V4.88): two bulrushes, tall stands of leafless stems with their brown
// spikelets at or near the top. They share one spikelet and one stand; each has a stem and a
// head of its own. Read from iNaturalist photographs (their ids in brackets), sizes by a finger
// (17 mm), or by the stem under a head.
//
// GREAT BULRUSH (Schoenoplectus acutus), 2.5 m tall and 0.9 m across.
// * The stand: 45 to 60 round, smooth poles from a few tight crowns on a creeping root, leaning a
//   little apart (58440637: some 45, 129548389: 45 with 35 heads and 7 pale broken stubs of last
//   year's). Each 1.5 cm through at the foot, 5 mm under its head, dull blue-green above and
//   yellow-green in its lower third (58440637), a brown sheath round its foot. Leafless; one in
//   two has no head and is drawn out to a point. Heads stand from two thirds of the height up.
// * The head: at the pole's end, on rays of unequal length up to 3 or 4 cm (5 in 461551085),
//   each ending in a knot of 2 to 4, with a bigger knot in the middle: 20 to 26 spikelets in all
//   (28 counted in 213732685, 25 in 307737806, 22 in 376510705), 4 to 6 cm across. Beside it one
//   stiff bract of 2 to 5 cm carries the pole's line on, brown toward its tip (209566649,
//   307737806). Papery brown scales hold the rays' feet (206423136).
// * The spikelet: an egg 9.5 to 14 mm by 6, closed, ragged (307737806, 376510705).
// * The year: new poles in April, brown-green buds in May; in June and July dark brown
//   with a white fringe of stigmas (213732685), some with cream anthers (206423136); in August
//   rust brown with curled brown threads (461551085); in September and October pinkish tan and
//   frayed (308580073); in winter straw-coloured, a third of the poles laid over in hoops down to
//   the snow and some snapped and hanging (61977296).
// * Estimates: how many of the poles are laid over, how many crowns, the sheaths' length, the bud.
//
// THREE-SQUARE BULRUSH (Schoenoplectus pungens), 1.0 m tall and 0.75 m across.
// * The stand: 76 single stems a hand or less apart along a creeping root, never a tuft, some
//   half as tall as others (305849288: 70 stems and 12 heads; 112109086: nearer half with heads).
// * The stem: three flat, hollowed faces and sharp edges, 5 mm a face at the foot and 3 at the head
//   (54109049, 610503583, 305848662), grey-green; above the head it goes on 5 to 10 cm to a sharp
//   point, gone yellow or tan while the stem is green (610503583, 24992, 104742959). One or two
//   narrow leaves low on it, 12 to 34 cm by 4 mm.
// * The head: one to five spikelets, two or three as a rule, without stalks, tight together on one
//   side of the stem and fanned out (54109049 four, 610503583 and 24992 three, 305848662 two,
//   99144 and 679745696 one). Each 9 to 13 mm by 4.4, some thirty scales, their edges torn.
// * The year: stems in April and May; in June dark maroon brown, white stigmas curling back
//   at the spikelets' ends (54109049) or cream anthers (99144); by August browner, then tan
//   (305848662); from October orange tan to straw (61885268), some snapped.
// * Estimates: leaves a stem has, how many stems stand in a plant this wide, the snapped ones.
//
// A spikelet is a dark egg shingled with scales: some 60 triangles in the great bulrush (some 700
// spikelets a plant), 290 in the three-square (about 100).
//
(function () {
  const Q = globalThis.handSedge, BLACK = [0, 0, 0];

  const KINDS = {
    'schoenoplectus acutus': {
      green: '#788f74', tall: 2.5, shoots: [60, 22], heads: [29, 28, 16], lines: 7, foot: 0.33, run: [0.07, 0.06], lean: [0.02, 0.13], reach: 0.6,
      top: [0.68, 1], low: [0.5, 0.92], rings: 9, stubs: 7, hoop: 0.34, fold: 0.18, bent: 0.04, stem: pole, rad: [0.0075, 0.0023], sides: 7, bract: [0.02, 0.035],
      head: tuft, h: { rays: [5, 3], ray: 0.028, per: [2, 4], len: [0.0095, 0.0138], wid: 0.0058, n: 20, threads: [11, 4], fray: 6 },
      col: { young: '#7d6a3c', flower: '#5a3827', green: '#84563a', ripe: '#9e765c', spent: '#82705c', pale: '#d2b496', stigma: '#e6e6da', anther: '#d9c98c', frizz: '#a87f52',
             ray: '#8f9c52', paper: '#9c6245', bract: '#86705a', sheath: '#7a654a', lip: '#a3a468', stub: '#b3a68a', straw: '#aea183', husk: '#857860' } },
    'schoenoplectus pungens': {
      green: '#7f8f6d', tall: 1.0, shoots: [76, 28], heads: [36, 34, 14], lines: 5, foot: 0.2, run: [0.31, 0.03], lean: [0.01, 0.13], reach: 0.55,
      top: [0.66, 1], low: [0.36, 0.95], rings: 7, stubs: 5, hoop: 0.06, fold: 0.2, bent: 0.03, stem: wand, rad: [0.0031, 0.0018], bract: [0.05, 0.05],
      leaves: { n: 2, len: [0.12, 0.34], wid: 0.004 },
      head: knot, h: { fray: 0, many: [1, 3, 2, 3, 4, 2, 3, 1, 3, 5, 2, 4], len: [0.0092, 0.013], wid: 0.0044, n: 32, fine: true, threads: [9, 3] },
      col: { young: '#5a5a34', flower: '#46221f', green: '#542e28', ripe: '#6d4536', spent: '#8c7254', pale: '#c6a07c', stigma: '#e2e6dc', anther: '#e8ddb4', frizz: '#b98d5a',
             bract: '#c0a25a', sheath: '#8f7a5a', lip: '#98a06c', stub: '#b3a380', autumn: '#b58a55', straw: '#b5a583', husk: '#857860' } },
  };

  // ── the spikelet both share ───────────────────────────────────
  // A dark egg shingled with scales up a spiral, each one's tip standing a hair off over the
  // foot of the next: closed, round-backed, ragged in outline. `cc`: its colours.
  // `fine`: scales of six triangles and a frayed edge (seen near), not two.
  function spikelet(B, at, ax, len, wid, n, fine, cc, rnd) {
    const P = B.pig, u = _hdPerp(ax), v = _hdCross(ax, u), R = wid / 2, spin = rnd() * 6.283;
    const r = (k) => R * Math.max(0.12, Math.pow(Math.max(0, Math.sin(Math.PI * Math.pow(Math.min(1, Math.max(0, k)), 0.72))), 0.66));
    const put = (k, a, m, c, s) => {
      const w = r(k) * m, x = Math.cos(a) * w, y = Math.sin(a) * w, i = P.pos.length / 3, l = len * k;
      _hdVert(P, [at[0] + ax[0] * l + u[0] * x + v[0] * y, at[1] + ax[1] * l + u[1] * x + v[1] * y, at[2] + ax[2] * l + u[2] * x + v[2] * y], handLit(_hdMul(c, s),
          0.35), 9, 0);
      return i;
    };
    const sides = fine ? 7 : 4, rings = fine ? [0.1, 0.32, 0.64, 0.88] : [0.2, 0.68], foot = put(0, 0, 0, cc.core, 1);
    rings.forEach((k) => { for (let j = 0; j < sides; j++) put(k, spin + j * 6.2832 / sides, 0.95, cc.core, 1); });
    const top = put(1, 0, 0, cc.core, 1);
    for (let i = 0; i <= rings.length; i++) {
      for (let j = 0; j < sides; j++) {
        const h = (j + 1) % sides, lo = foot + 1 + (i - 1) * sides, up = lo + sides;
        if (!i) P.idx.push(foot, up + h, up + j);
        else if (i === rings.length) P.idx.push(lo + j, lo + h, top);
        else P.idx.push(lo + j, lo + h, up + j, lo + h, up + h, up + j);
      }
    }
    const share = fine ? 0.27 : 0.36, wide = fine ? 0.6 : 0.66;
    for (let j = 0; j < n; j++) {
      const k0 = 0.02 + 0.76 * Math.pow(j / (n - 1), 0.95), a = spin + j * 2.39996 + 0.3 * (rnd() - 0.5), s = 0.72 + 0.56 * rnd(), l = share * (0.78 + 0.44 * rnd()),
          w = wide * (k0 > 0.6 ? 1.15 : 1);
      const x0 = put(k0, a - w, 1.0, cc.mid, s * 0.68), m0 = put(k0, a, 1.09, cc.mid, s * 0.74), x1 = put(k0, a + w, 1.0, cc.mid, s * 0.68);
      if (!fine) { const t = put(k0 + l, a + 0.7 * (rnd() - 0.5), 1.05 + 0.24 * rnd(), cc.tip, s); P.idx.push(x0, m0, t, m0, x1, t); continue; }
      const y0 = put(k0 + 0.6 * l, a - 0.85 * w, 1.05, cc.edge, s), m1 = put(k0 + 0.6 * l, a, 1.15, cc.mid, s), y1 = put(k0 + 0.6 * l, a + 0.85 * w, 1.05, cc.edge, s);
      const t = put(k0 + l * 1.05, a, 1.16 + 0.24 * rnd(), cc.tip, s);
      P.idx.push(x0, m0, y0, m0, m1, y0, m0, x1, m1, x1, y1, m1, y0, m1, t, m1, y1, t);
      // Its edge frays.
      const g = rnd() < 0.5 ? -1 : 1, e = put(k0 + l * (0.95 + 0.25 * rnd()), a + g * w * 0.8, 1.18 + 0.25 * rnd(), cc.tip, s);
      if (g < 0) P.idx.push(y0, m1, e); else P.idx.push(m1, y1, e);
    }
  }
  // A thread from `p` along `d`, curling toward `to` by `turn` radians: two triangles, or five.
  function curl(B, p, d, to, len, wid, turn, fine, col) {
    const P = B.pig, n = fine ? 3 : 2, n0 = _hdUnit(_hdCross(d, to)), base = P.pos.length / 3; let at = p;
    for (let i = 0; i <= n; i++) {
      const g = turn * i / n, f = _hdAdd(_hdMul(d, Math.cos(g)), _hdMul(to, Math.sin(g))), w = _hdMul(_hdUnit(_hdAdd(_hdMul(n0, 0.75), _hdMul(_hdCross(f, n0), 0.66))),
          wid / 2);
      if (i === n || (!i && !fine)) _hdVert(P, at, col, 9, 0);
      else { _hdVert(P, _hdAdd(at, w), col, 9, 0); _hdVert(P, _hdSub(at, w), col, 9, 0); }
      at = _hdAdd(at, _hdMul(f, len / n));
    }
    if (fine) P.idx.push(base, base + 1, base + 2, base + 1, base + 3, base + 2, base + 2, base + 3, base + 4, base + 3, base + 5, base + 4, base + 4, base + 5, base + 6);
    else P.idx.push(base, base + 1, base + 2, base + 1, base + 3, base + 2);
  }
  // What stands off a spikelet: white stigmas curling back or cream anthers while it flowers, brown threads after.
  function threads(B, at, ax, len, wid, n, from, rgb, long, turn, fine, rnd) {
    const col = handLit(rgb, 0.5);
    for (let j = 0; j < n; j++) {
      const k = from + (0.98 - from) * (j + rnd()) / n, f = handRing(ax, j * 2.39996 + rnd(), 0.25 + 0.75 * rnd());
      const p = _hdAdd(_hdAdd(at, _hdMul(ax, len * k)), _hdMul(f.r, wid * 0.5 * (k < 0.75 ? 0.95 : 0.5)));
      curl(B, p, f.t, _hdUnit(_hdSub(f.r, _hdMul(ax, 0.3))), long * (0.7 + 0.5 * rnd()), fine ? 0.0003 : 0.0005, turn * (0.7 + 0.6 * rnd()), fine, col);
    }
  }
  // Ripe, its scales tear: pale shreds lying up the egg, one triangle each.
  function shreds(B, at, ax, len, wid, n, col, rnd) {
    for (let j = 0; j < n; j++) {
      const k = 0.15 + 0.75 * (j + rnd()) / n, f = handRing(ax, j * 2.39996 + rnd() * 2, 0.15 + 0.35 * rnd());
      handSliver(B.pig, _hdAdd(_hdAdd(at, _hdMul(ax, len * k)), _hdMul(f.r, wid * (k < 0.7 ? 0.52 : 0.3))), f.t, _hdUnit(_hdCross(f.t, f.r)), 0.0022 + 0.0018 * rnd(),
          0.0008, 0, col, col);
    }
  }
  function tones(S) {
    const C = Q.colours(), mid = C[S.head];
    return { core: handMix(mid, BLACK, 0.3), mid: mid, edge: handMix(mid, C.pale, 0.2), tip: handMix(mid, C.pale, 0.55) };
  }
  // One, with what it carries at this stage. `d` its direction.
  function flowering(B, at, d, S, rnd, size, cc) {
    const h = Q.T.h, C = Q.colours(), len = (h.len[0] + (h.len[1] - h.len[0]) * rnd()) * size, wid = h.wid * size * (0.9 + 0.2 * rnd());
    // (Where white threads cover them, fewer scales do.)
    spikelet(B, at, d, len, wid, S.head === 'flower' && !h.fine ? h.n - 4 : h.n, h.fine, cc, rnd);
    if (S.head === 'flower') {
      if (rnd() < 0.7) threads(B, at, d, len, wid, h.threads[0], h.fine ? 0.8 : 0.3, C.stigma, 0.0031, 2, h.fine, rnd);
      else threads(B, at, d, len, wid, h.threads[0], 0.35, C.anther, 0.0027, 0.7, h.fine, rnd);
    } else if (S.head === 'green') threads(B, at, d, len, wid, h.threads[1], 0.3, C.frizz, 0.0023, 1.6, h.fine, rnd);
    else if (S.head !== 'young') shreds(B, at, d, len, wid, h.fray, handLit(cc.tip, 0.5), rnd);
  }
  const lean = (up, side, turn, tilt) => _hdUnit(_hdAdd(_hdMul(up, Math.cos(tilt)), _hdMul(_hdTurn(side, up, turn), Math.sin(tilt))));

  // ── the great bulrush's head ──────────────────────────────────
  // Rays of unequal length from one point, the short ones upright and the long ones out,
  // each ending in a knot of spikelets.
  function tuft(B, at, up, side, S, rnd, size) {
    const T = Q.T, C = Q.colours(), h = T.h, cc = tones(S), big = size * (0.88 + 0.44 * rnd()) * (S.head === 'young' ? 0.6 : 1), n = h.rays[0] + Math.floor(rnd() * h.rays[1]);
    const wire = handLit(S.tan ? C.lip : S.head === 'ripe' ? handMix(C.ray, C.lip, 0.5) : C.ray, 0.2), sink = S.head === 'ripe' || S.tan ? 0.2 : 0.08;
    for (let j = 0; j < 3; j++) {
      const d = lean(up, side, (j - 1) * 1.1, 0.45 + 0.3 * rnd());
      handSheet(B.pig, at, d, _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d)))), { len: (0.011 + 0.006 * rnd()) * big, wid: 0.0048, rows: 2, cols: 2,
          profile: handOutline(0.35, 0.5, 1.3), cup: 0.8,
                                                                               col: (x, u) => handLit(handMix(C.paper, C.lip, 0.5 * x), 0.4) });
    }
    for (let j = 0; j < n; j++) {
      const far = j / (n - 1), long = h.ray * big * Math.pow(far, 1.4) * (0.65 + 0.6 * rnd()), turn = (((j * 0.618 + 0.3) % 1) - 0.5) * 4;
      const d = lean(up, side, turn, 0.15 + 0.7 * ((j * 0.618 + 0.55) % 1) + 0.25 * far), pts = handPath(at, d, _hdUnit(_hdLerp(d, [0, -1, 0], sink * far)),
          0.004 + long, 3, 1), end = handAlong(pts, 1);
      handTube(B.pig, pts, 0.0006, 3, wire);
      const many = h.per[0] + Math.floor(rnd() * (h.per[1] - h.per[0] + 1)) + (j ? 0 : 4), spin = rnd() * 6.283;
      for (let i = 0; i < many; i++) {
        const f = handRing(end.dir, spin + i * 2.39996, i ? 0.35 + 0.6 * rnd() : 0.1);
        flowering(B, _hdAdd(end.at, _hdMul(f.t, 0.0008)), f.t, S, rnd, big > 1 ? 1 : big, cc);
      }
      if (long < 0.02) continue;
      const mid = handAlong(pts, 0.55 + 0.2 * rnd());
      for (let i = 0; i < 2; i++) flowering(B, mid.at, handRing(mid.dir, spin + i * 2.4, 0.7).t, S, rnd, 0.95 * size, cc);
    }
  }
  // ── the three-square's ────────────────────────────────────────
  // One to five, stalkless, fanned out from one point of the stem's side.
  function knot(B, at, up, side, S, rnd, size) {
    const h = Q.T.h, cc = tones(S), n = h.many[Math.floor(rnd() * h.many.length)], big = size * (S.head === 'young' ? 0.62 : 1);
    for (let j = 0; j < n; j++) {
      const d = lean(up, side, n > 1 ? ((j % 2) * 2 - 1) * (0.2 + 0.5 * rnd()) : 0, n > 1 ? 0.3 + 1.1 * j / (n - 1) + 0.2 * (rnd() - 0.5) : 0.4 + 0.3 * rnd());
      flowering(B, _hdAdd(at, _hdMul(side, 0.0011)), d, S, rnd, big, cc);
    }
  }

  // 1 below `a` of the way up, 0 above `b`.
  const low = (k, a, b) => { const x = Math.min(1, Math.max(0, (b - k) / (b - a))); return x * x * (3 - 2 * x); };

  // ── stems ─────────────────────────────────────────────────────
  // Each draws the stem along `pts` and gives back where its head sits: { at, up, side }.
  // `q.node`: the ring the head sits at (the stem goes on past it); none on a stem without one.
  // The great bulrush: a smooth round pole; its bract goes on where it ends.
  function pole(B, pts, S, rnd, q) {
    const T = Q.T, C = Q.colours(), end = pts.length - 1, v = 0.86 + 0.28 * rnd(), up = _hdUnit(_hdSub(pts[end], pts[end - 1])), side = _hdTurn(_hdPerp(up), up, rnd() * 6.283);
    const rad = (k) => q.rad * (T.rad[0] + (T.rad[1] - T.rad[0]) * (0.6 * k + 0.4 * k * k)) * (q.head ? 1 : Math.min(1, 0.12 + (1 - k) / 0.22));
    if (S.tan) {
      const c = handMix(C.straw, C.husk, 0.7 * rnd());
      handTube(B.pig, pts, rad, B.n(T.sides, 3), (k) => handLit(_hdMul(c, v * (0.8 + 0.3 * k)), 0.15), 1);
    } else {
      // Yellow-green in its lower third, where it stood in the shade of the others.
      handTube(B.leaf, pts, rad, B.n(T.sides, 3), (k) => { const y = low(k, 0.1, 0.4); return [v * (1 + 1.1 * y), v * (1 + 0.5 * y), v * (1 - 0.25 * y)]; }, 1);
    }
    if (!B.whole()) return { at: pts[end], up: up, side: side };
    const tall = (0.05 + 0.09 * rnd()) * q.size, foot = pts[0], s = handAlong(pts, Math.min(0.5, tall / pts[end][1])).at;
    handTube(B.pig, [foot, _hdLerp(foot, s, 0.55), s], (k) => q.rad * T.rad[0] * (1.14 - 0.06 * k), 6, (k) => handLit(handMix(C.sheath, S.tan ? C.straw : C.lip,
        Math.pow(k, 0.8)), 0.2));
    if (q.head) {
      const d = _hdUnit(_hdSub(up, _hdMul(side, 0.12))), long = (T.bract[0] + T.bract[1] * rnd()) * q.size, green = S.tan ? C.straw : handMix(handRgb(T.green), C.bract, 0.35);
      handTube(B.pig, handPath(_hdSub(pts[end], _hdMul(up, 0.002)), up, d, long, 5, 1), (k) => q.rad * T.rad[1] * (1.1 - 1.3 * k + 0.3 * k * k), 7,
          (k) => handLit(handMix(green, C.bract, Math.min(1, 0.1 + 2 * k)), 0.2), 1);
    }
    return { at: pts[end], up: up, side: side };
  }
  // The three-square: three hollowed faces that meet in sharp edges, each with corners of its own.
  function wand(B, pts, S, rnd, q) {
    const T = Q.T, C = Q.colours(), n = pts.length, part = S.tan || q.old ? B.pig : B.leaf, v = 0.86 + 0.28 * rnd(), spin = rnd() * 6.283, turn = (rnd() - 0.5) * 0.9,
        ends = [];
    const at = q.node == null ? 1 : q.node / (n - 1), gold = handMix(C.straw, C.autumn, rnd() * (S.dry ? 0.35 : 0.9));
    let nrm = null, out = null;
    for (let i = 0; i < n; i++) {
      const k = i / (n - 1), tg = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]));
      nrm = nrm ? _hdUnit(_hdSub(nrm, _hdMul(tg, _hdDot(nrm, tg)))) : _hdPerp(tg);
      const r = q.rad * (k < at ? T.rad[0] + (T.rad[1] - T.rad[0]) * k / at : T.rad[1] * (1.02 - 0.9 * (k - at) / (1 - at || 1))) * (q.node == null ? Math.min(1,
          0.12 + (1 - k) / 0.25) : 1);
      ends.push([0, 1, 2].map((f) => _hdMul(_hdTurn(nrm, tg, spin + turn * k + f * 2.0944), r)));
      if (i === q.node) out = { at: pts[i], up: tg, side: _hdTurn(nrm, tg, spin + turn * k + 1.0472) };
    }
    const tint = (k, f) => {
      const s = v * [1, 0.84, 1.1][f] * (0.9 + 0.14 * k);
      if (part === B.pig) return handLit(_hdMul(q.old ? C.stub : gold, s), 0.2);
      // Its bract goes yellow while the stem is green.
      const y = Math.max(0, Math.min(1, (k - at - 0.02) / 0.1)) * (q.node == null ? 0 : 0.75);
      const g = low(k, 0.03, 0.24);
      return [s * (1 + 1.1 * y + 0.8 * g), s * (1 + 0.35 * y + 0.3 * g), s * (1 - 0.2 * y - 0.1 * g)];
    };
    for (let f = 0; f < 3; f++) {
      const base = part.pos.length / 3;
      for (let i = 0; i < n; i++) {
        const a = ends[i][f], b = ends[i][(f + 1) % 3], c = tint(i / (n - 1), f);
        _hdVert(part, _hdAdd(pts[i], a), c, 9, 0);
        _hdVert(part, _hdAdd(pts[i], _hdMul(_hdAdd(a, b), 0.36)), [c[0] * 0.82, c[1] * 0.84, c[2] * 0.82, c[3]], 9, 0);
        _hdVert(part, _hdAdd(pts[i], b), c, 9, 0);
        if (!i) continue;
        for (let j = 0; j < 2; j++) { const p = base + (i - 1) * 3 + j; part.idx.push(p, p + 1, p + 3, p + 1, p + 4, p + 3); }
      }
    }
    if (!B.whole() || q.old) return out;
    handTube(B.pig, [pts[0], _hdLerp(pts[0], pts[1], 0.1), _hdLerp(pts[0], pts[1], 0.2 + 0.2 * rnd())], (k) => q.rad * T.rad[0] * (1.05 - 0.1 * k), 5,
        (k) => handLit(handMix(C.sheath, S.tan ? gold : C.lip, k), 0.15));
    const L = T.leaves, dead = S.tan;
    for (let j = 0, m = Math.round(L.n * Math.sqrt(rnd())); j < m; j++) {
      const len = (L.len[0] + (L.len[1] - L.len[0]) * rnd()) * q.size, az = rnd() * 6.283, c = handLit(handMix(C.straw, C.tan, rnd()), 0.35), s = v * (0.9 + 0.25 * rnd());
      Q.blade(B, dead ? B.pig : B.leaf, _hdLerp(pts[0], pts[1], 0.15 + 0.5 * rnd()), az, dead ? 0.9 : 1.35 - 0.2 * rnd(), len, L.wid, dead ? 1.6 : 0.3 + 0.8 * rnd(),
              dead ? () => c : (x) => [s * (1 + 0.3 * x), s * (1.04 + 0.1 * x), s * 0.85], rnd);
    }
    return out;
  }

  // ── the stand both make ───────────────────────────────────────
  // Stems come up from a creeping root: the great bulrush's in crowns, the three-square's in lines.
  function build(B, o) {
    const T = Q.T, C = Q.colours(), S = Q.STAGES[o.stage] || Q.STAGES.leaf, rnd = o.rnd, H = o.H, W = o.W, whole = B.whole(), size = Math.min(1, 0.3 + 0.7 * H / T.tall);
    const n = B.n(T.shoots[0], T.shoots[1]), nf = B.n(T.heads[o.v ? 1 : 0], T.heads[2]), lim = W * T.reach, stubs = whole ? T.stubs : 0;
    const room = (p, az) => { const d = p[0] * Math.cos(az) + p[2] * Math.sin(az); return Math.sqrt(Math.max(0, d * d + lim * lim - p[0] * p[0] - p[2] * p[2])) - d; };
    for (let i = 0; i < n + stubs; i++) {
      const l = i % T.lines, la = l * 2.39996 + 0.6, lr = W * T.foot * Math.sqrt((l + 0.3) / T.lines), da = la + 1.3 + l * 0.8;
      const s = (2 * (Math.floor(i / T.lines) + rnd()) / Math.ceil(n / T.lines) - 1) * T.run[0] * W * (i < n ? 1 : rnd()), w = (rnd() - 0.5) * T.run[1] * W;
      const foot = [Math.cos(la) * lr + Math.cos(da) * s - Math.sin(da) * w, 0, Math.sin(la) * lr + Math.sin(da) * s + Math.cos(da) * w];
      const old = i >= n, flowers = !old && !!S.head && Math.floor((i + 1) * nf / n) > Math.floor(i * nf / n), span = flowers ? T.top : T.low;
      const tall = H * (old ? 0.12 + 0.4 * rnd() * rnd() : span[0] + (span[1] - span[0]) * rnd()), q = { head: flowers, size: size, rad: size * (0.85 + 0.3 * rnd()),
          old: old };
      let az = Math.atan2(foot[2], foot[0]) + (rnd() - 0.5) * 2.6, pts = [];
      // The shares of its length its rings stand at, one of them under the head where the stem goes on.
      const at = flowers && T.stem === wand ? 1 - (T.bract[0] + T.bract[1] * rnd()) * size / tall : 1, m = whole ? T.rings : 3, ks = [];
      for (let j = 0; j <= m; j++) ks.push(at * (T.stem === wand ? j / m : 1 - Math.pow(1 - j / m, 1.25)));
      if (at < 1) { if (whole) ks.push(at + 0.03, (1 + at) / 2); ks.push(1); q.node = m; }
      const luck = rnd(), hoop = S.dry ? T.hoop : 0, fold = S.dry ? T.fold : T.bent, bow = (rnd() - 0.5) * 0.05 * tall;
      if (!old && luck < hoop) {
        // Laid over by the snow in a hoop, from the root down to the ground.
        az = Math.atan2(-foot[2], -foot[0]) + (rnd() - 0.5) * 1.8;
        const a = 0.5 * Math.min(room(foot, az), tall * (0.3 + 0.2 * rnd())), turn = Math.PI * (0.8 + 0.17 * rnd()), b = Math.sqrt(Math.max(a * a * 0.5,
            2 * Math.pow(tall / turn, 2) - a * a));
        pts = ks.map((k) => [foot[0] + Math.cos(az) * a * (1 - Math.cos(turn * k)), b * Math.sin(turn * k), foot[2] + Math.sin(az) * a * (1 - Math.cos(turn * k))]);
      } else {
        const out = Math.min(room(foot, az), tall * (T.lean[0] + T.lean[1] * rnd()));
        pts = ks.map((k) => { const e = out * (0.6 * k + 0.4 * k * k), b = bow * k * (1 - k) * 4; return [foot[0] + Math.cos(az) * e - Math.sin(az) * b, tall * k,
            foot[2] + Math.sin(az) * e + Math.cos(az) * b]; });
        if (!old && luck < hoop + fold) {
          // Snapped, and hanging from the fold.
          const f = Math.max(1, Math.round((ks.length - 1) * (0.45 + 0.25 * rnd()))), K = pts[f], el = 0.6 + 0.7 * rnd(), rest = tall * (1 - ks[f]),
              run = Math.min(Math.cos(el) * rest, room(K, az));
          for (let j = f + 1; j < pts.length; j++) {
            const e = (ks[j] - ks[f]) / (1 - ks[f]);
            pts[j] = [K[0] + Math.cos(az) * run * e, Math.max(0.01, K[1] - Math.sin(el) * rest * e), K[2] + Math.sin(az) * run * e];
          }
        }
      }
      if (old && T.stem === pole) {
        handTube(B.pig, pts.slice(0, 5), q.rad * T.rad[0], 6, handLit(_hdMul(C.stub, 0.8 + 0.3 * rnd()), 0.15), 0.3);
        continue;
      }
      const node = T.stem(B, pts, S, rnd, q);
      if (!flowers) continue;
      if (whole) T.head(B, node.at, node.up, node.side, S, rnd, size);
      else handLathe(B.pig, node.at, _hdUnit(_hdAdd([node.up[0], Math.abs(node.up[1]), node.up[2]], node.side)), T.stem === pole ? [[0, 0], [0.025, 0.02], [0.05,
          0]] : [[0, 0], [0.006, 0.004], [0.012, 0]], 3, () => handLit(C.ripe, 0.2));
    }
  }

  for (const key in KINDS) KINDS[key].build = build;
  HAND_MODELS['schoenoplectus acutus'] = Q.model('schoenoplectus acutus', KINDS['schoenoplectus acutus']);
  HAND_MODELS['schoenoplectus pungens'] = Q.model('schoenoplectus pungens', KINDS['schoenoplectus pungens']);
})();
