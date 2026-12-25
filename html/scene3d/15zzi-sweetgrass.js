// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Sweetgrass and fringed brome, made by hand (V4.88) ───────────────────────
//
// Two grasses on the shared grass kit (`handGrass`, 15zb-grasses.js), no kin
// of each other: each has a head and a stand of its own here, and shares the
// kit's blades, stem joints and stages. The owner has not reviewed either. The
// numbers are iNaturalist photo ids.
//
//   * **Sweetgrass** (*Anthoxanthum hirtum*): a loose stand, never a bunch. The
//     stems that flower are slim and all but leafless, one or two short blades
//     low on each; the leaves come up beside them on short shoots of their own,
//     three or four long blades to a shoot, 4 to 5 mm wide, shining, their tips
//     a hand below the lowest heads (694715441, a meadow of it: 14 to 18 heads
//     to a circle as wide as this plant; here 14 and 13).
//     The head (505521263, 7629418, 20532274): an open pyramid on an axis 5 to
//     7 cm long, six joints closer together as they go up, two or three
//     branches at each low one and one or two above; a branch is as fine as
//     thread, red-violet and green by turns, never straight, bare for its first
//     half, and its spikelets hang from the rest in a bunch that overlaps. 24
//     (676798275) to 67 (7629418) spikelets a head; here about 55.
//     The spikelet (281968550; 505521265, eight on a fingertip): 5 to 6 mm by
//     2.5, a plump closed egg, widest between a quarter and a half of its way
//     up, its foot narrowing into the stalk. Two thin glumes, each half of the
//     shell and each drawn out to one clean point, the two a little apart, and
//     the shorter point of a floret between them; pale and see-through nearly
//     all over, the green or the bronze at the foot and as a stripe up the
//     middle. In flower one in three hangs out a cream anther or two. Its white
//     feathery stigmas (505521265) are left out: this small they, and a second
//     point to a scale, look like torn paper.
//     Colour: most heads golden-cream over green (505521263, 694715441,
//     202073836), a few bronze and violet (7629418, 662118334). Ripe, gold
//     with paper margins on a stem still green (73192768, 202073836).
//
//   * **Fringed brome** (*Bromus ciliatus*): a few tall stems apart from one
//     another (630661508: seven or eight to a metre of ground; here 9 and 8),
//     upright for two thirds of their height and bending over above, leafy
//     nearly to the head. Blades flat, soft, 5.5 to 7.5 mm wide and up to
//     25 cm long, bending right over to hang (308093647, 217214544); shorter
//     shoots among the stems carry leaves only.
//     The head (410049803, 308093647, 327769775): its axis carries the stem's
//     own arch over to one side and down, 14 to 20 cm; six joints, one to three
//     threads at each, the lowest 8 to 12 cm, arching out and hanging, with one
//     to three spikelets each: 11 (410049803) to 25 (327769775) a head, here
//     about 22.
//     The spikelet (231797090, a herring-bone across a palm; 410049803):
//     flat, lance-shaped, 20 to 26 mm by 5 to 6. Two narrow glumes, then six or
//     seven florets left and right by turns, each 10 to 12 mm long and lapping
//     over the next on its side, a bristle of 3 to 5 mm at its tip, and white
//     silky hair a millimetre long down both its pale margins, its back bare
//     (281523895, 322926655); here ten hairs a floret, each drawn by itself and
//     toned toward the floret's own colour. Gold-green (410049803), which is
//     what shows a head against a lawn, about a third of the heads shaded with
//     violet-grey (231797090); ripe, cream, the florets drawn apart and the
//     dark grain showing between them (281523895).
//     Its winter (630661508, 630661534, 630661559): stems the colour of straw,
//     each joint a ring, black on some and tan on others; most leaves gone,
//     the rest narrow and curled; three to five florets left on a spikelet and
//     a third of the spikelets gone.
//
// Estimates, for no photograph shows them: Sweetgrass in winter (half its
// spikelets kept, its leaves limp and pale round the stems) and the foot of its
// shoots; how many leafy shoots either has; how the brome's head stands before
// it has opened; the grain's share of a ripe floret.
//
(function () {
  const G = globalThis.handGrass;

  // A line as fine as thread and never straight: from `o` along `d0`, turning to `d1` by its end,
  // swinging `off` to either side of its way, one swing every seven or eight millimetres.
  function wavy(o, d0, d1, len, n, off, rnd) {
    const way = _hdUnit(_hdAdd(d0, d1)), x = _hdPerp(way), y = _hdCross(way, x), a = rnd() * 6.283, b = rnd() * 6.283, turns = len / 0.0074 * 6.283 * (0.85 + 0.3 * rnd());
    return handPath(o, d0, d1, len, n).map((p, i) => {
      const k = i / n, w = off * Math.min(1, 3 * k);
      return _hdAdd(p, _hdAdd(_hdMul(x, w * Math.sin(a + turns * k)), _hdMul(y, w * Math.sin(b + 0.83 * turns * k))));
    });
  }

  // A line that leaves `o` along `d0` and turns evenly to `d1`, as a stalk arches over under what hangs from it.
  function arch(o, d0, d1, len, n) {
    const c = _hdCross(d0, d1), ax = _hdLen(c) > 1e-4 ? _hdUnit(c) : _hdPerp(d0), by = Math.acos(Math.max(-1, Math.min(1, _hdDot(d0, d1)))), pts = [o.slice()];
    for (let i = 0; i < n; i++) pts.push(_hdAdd(pts[i], _hdMul(_hdTurn(d0, ax, by * Math.pow((i + 0.5) / n, 0.8)), len / n)));
    return pts;
  }

  // A glume or a lemma: a boat, as half an almond's shell is one, drawn out to a single point. From `o` along `d`, its back `deep` out toward
  // `s` (and `gape` of its length more by its tip), its two margins `half` out toward `e` and away from it (and its tip `veer` that way);
  // `rings`: [how far up, how far out, how far round, corners to either side of its keel].
  const GLUME = [[0.08, 0.38, 1.6, 1], [0.26, 0.82, 1.66, 2], [0.53, 1, 1.64, 2], [0.82, 0.42, 1.5, 1]], LEMMA = [[0.1, 0.6, 1.7, 1], [0.35, 1, 2, 2], [0.68, 0.6, 1.8, 2]];
  function shell(B, rings, o, d, s, e, L, deep, half, gape, veer, col) {
    const part = B.pig;
    let low = null;
    for (const [x, r, phi, m] of [[0, 0, 0, 0], ...rings, [1, 0.08, 0, 0]]) {
      const row = [];
      for (let j = -m; j <= m; j++) {
        const a = m ? phi * j / m : 0;
        row.push(part.pos.length / 3);
        const at = _hdAdd(_hdMul(s, deep * r * Math.cos(a) + gape * L * x * x), _hdMul(e, half * r * Math.sin(a) + veer * L * x * x));
        _hdVert(part, _hdAdd(_hdAdd(o, _hdMul(d, L * x)), at), col(x, m ? j / m : 0), 9, 0);
      }
      // Sewn to the row under it, whatever corners each has.
      for (let i = 0, j = 0; low && (i < low.length - 1 || j < row.length - 1);) {
        if (i < low.length - 1 && (j === row.length - 1 || (i + 1) * (row.length - 1) <= (j + 1) * (low.length - 1))) { part.idx.push(low[i], low[i + 1], row[j]); i++; }
        else { part.idx.push(low[i], row[j + 1], row[j]); j++; }
      }
      low = row;
    }
  }
  // One spikelet, a plump closed egg on its stalk: two glumes, each drawn out to one point, and the point of a floret between theirs.
  // Pale and thin nearly all over; the green or the bronze is at its foot, and shows through as a stripe up its middle.
  function tulip(B, o, d, L, hue, rnd) {
    const T = G.T, S = G.S, C = G.colours(), s = _hdTurn(_hdPerp(d), d, rnd() * 6.283), e = _hdCross(d, s), v = 0.9 + 0.2 * rnd(), R = L * T.plump * 0.5 * (0.92 + 0.16 * rnd());
    const old = S.dry ? 1 : S.tone, body = _hdMul(handMix(handMix(C.h0, C.h1, hue), S.dry ? C.dry : C.seed, old), v);
    const foot = _hdMul(handMix(handMix(C.f0, C.f1, hue), S.dry ? _hdMul(C.dry, 0.8) : C.ripeFoot, old), v);
    const paper = _hdMul(handMix(C.paper, body, 0.12 + 0.12 * old), 0.95 + 0.1 * rnd()), gape = Math.max(S.open, 0.9 * S.tone) * (0.05 + 0.13 * rnd()) + 0.02 + 0.03 * S.tone;
    const thin = 0.5 + 0.4 * rnd(), flush = handMix(body, C.h2, rnd() < 0.2 + 0.5 * hue ? (0.2 + 0.4 * rnd()) * (1 - old) : 0);
    const col = (x, u) => {
      const a = Math.abs(u);
      if (x < 0.1) return handLit(handMix(foot, body, x ? 0.1 + 0.2 * a : 0), 0.5);
      if (x < 0.4) return handLit(handMix(foot, a === 1 ? handMix(body, paper, 0.25) : body, 0.25 + 0.6 * a), 0.5);
      return handLit(x < 0.7 ? handMix(a === 0.5 ? flush : body, paper, a === 1 ? 0.6 : 0.6 * thin - 0.2) : x < 0.9 ? handMix(body, paper, 0.55 + 0.4 * thin) : paper, x < 0.7 ? 0.6 : 0.85);
    };
    shell(B, GLUME, o, d, s, e, L, R * 0.92, R * 1.06, gape, 0.12 * (rnd() - 0.5), col);
    shell(B, GLUME, o, d, _hdMul(s, -1), e, L * (0.88 + 0.1 * rnd()), R * 0.87, R, gape * 0.8, 0.12 * (rnd() - 0.5), col);
    // The floret, in the gap between them on one side: its point a little short of theirs.
    const g = rnd() < 0.5 ? 1 : -1, at = _hdAdd(_hdAdd(o, _hdMul(d, L * 0.45)), _hdMul(e, g * R * 0.45));
    G.scale(B, at, _hdUnit(_hdAdd(d, _hdMul(e, g * (0.6 * gape - 0.06)))), _hdMul(e, g), L * (0.42 + 0.1 * rnd()), R * 0.8, handMix(body, paper, 0.45), paper, 0, 0.7);
    if (rnd() < S.anth * 0.35) {
      // In flower a few hang an anther or two out at the side of the mouth.
      const mouth = _hdAdd(_hdAdd(o, _hdMul(d, L * 0.8)), _hdMul(e, g * R * 0.4)), many = 1 + Math.floor(rnd() * 2);
      for (let i = 0; i < many; i++) {
        const t = _hdAdd(_hdAdd(_hdMul(d, 0.35), _hdMul(_hdTurn(e, d, (rnd() - 0.5) * 1.6), g)), [0, -0.4 - 0.6 * rnd(), 0]);
        G.scale(B, mouth, _hdUnit(t), s, L * (0.34 + 0.1 * rnd()), L * 0.075, C.anther, C.anther, 0, 0.6);
      }
    }
  }

  // The head: an open pyramid.
  function tulips(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), len = T.spike * (0.8 + 0.4 * rnd()) * (0.55 + 0.45 * S.grow), hue = Math.pow(rnd(), 1.8);
    const n = T.nodes, at = (j) => 1 - Math.pow(1 - j / n, 2.1), spread = S.grow < 1 ? 0.35 : 0.6 + 0.4 * S.open;
    const red = S.dry ? C.dry : handMix(C.branch, C.seed, S.tone * 0.25), green = S.dry ? 0 : 1 - 0.6 * S.tone, knot = S.dry ? C.dry : handMix(C.branch, C.seed, 0.35 + 0.4 * S.tone);
    const over = _hdUnit(_hdAdd(q.dir, _hdMul(handDir(az, -0.2), T.nod * S.nod))), ax = [q.at];
    const stalk = S.dry ? C.dry : handMix(C.culm, C.seed, S.tone * (1 - T.stays));
    for (let j = 1; j <= n; j++) {
      const t = _hdLerp(q.dir, over, j / n), side = handDir(az + j * 3.1416 + rnd(), 0);
      ax.push(_hdAdd(ax[j - 1], _hdMul(_hdUnit(_hdAdd(t, _hdMul(side, 0.16 * j / n))), len * (at(j) - at(j - 1)))));
    }
    // The light plant's: a line for the axis and a sliver for each branch, no wider than what they carry, or the head throws a bar on the ground.
    if (!B.whole()) {
      G.thread(B, ax, 0.0012, stalk, 0.6);
      for (let b = 0; b < 9; b++) {
        const j = Math.min(n - 1, b >> 1), f = handRing([0, 1, 0], b * 2.4 + az, 1.3), t = _hdUnit(_hdAdd(f.t, [0, -0.35, 0]));
        handSliver(B.pig, ax[j], t, _hdUnit(_hdCross(t, _hdAdd(f.r, [0, 1, 0]))), len * T.reach * (1 - 0.16 * j) * spread, 0.002, 1, handLit(red, 0.3), handLit(C.h1, 0.4));
      }
      return;
    }
    handTube(B.pig, ax, (k) => T.thick * 0.45 * (1 - 0.72 * k), 4, (k) => handLit(_hdMul(handMix(stalk, red, (k - 0.12) * 2.2), 1.25), 0.35));
    for (let j = 0; j < n; j++) G.scale(B, _hdAdd(ax[j], [0, -0.0009, 0]), [0, 1, 0], handDir(az + j, 0), 0.0021, T.thick * (1.35 - 0.8 * j / n), knot, knot, 0.5, 0.3);
    const sprig = (p, d0, d1, l, m) => {
      const bp = wavy(p, d0, d1, l, Math.max(3, Math.round(l / 0.0026)), 0.0005, rnd);
      const shift = rnd() * 6.283, some = green * (0.3 + 0.7 * rnd());
      handTube(B.pig, bp, (k) => 0.00014 * (1 - 0.3 * k), 3, (k) => handLit(handMix(red, C.twig, some * (0.5 + 0.5 * Math.sin(k * 9 + shift))), 0.3));
      for (let i = 0; i < m; i++) {
        if (S.dry && rnd() < 0.5) continue;
        const k = 1 - 0.5 * i / Math.max(1, m - 1) * (m > 2 ? 1 : 0.5), e = handAlong(bp, k), f = handRing(e.dir, i * 2.6 + rnd(), i ? 0.65 + 0.3 * rnd() : 0.05);
        const aim = _hdUnit(_hdAdd(_hdAdd(_hdMul(e.dir, 1), _hdMul(f.r, i ? 0.35 : 0)), [0, -0.5 * T.droop * (0.5 + rnd()), 0]));
        const st = i ? arch(e.at, f.t, aim, 0.0018 + 0.003 * rnd(), 2) : [e.at];
        if (i) G.thread(B, st, 0.00026, red, 0.9);
        tulip(B, st[st.length - 1], i ? aim : _hdUnit(_hdAdd(e.dir, [0, -0.15 * T.droop, 0])), T.grain * (0.88 + 0.24 * rnd()), Math.max(0, Math.min(1, hue + 0.4 * (rnd() - 0.5))), rnd);
      }
    };
    for (let j = 0; j < n; j++) {
      const k = j / n, w = k < 0.2 ? 2 + (rnd() < 0.4 ? 1 : 0) : k < 0.7 ? 2 : 1 + (rnd() < 0.3 ? 1 : 0), d = _hdUnit(_hdSub(ax[j + 1], ax[j]));
      for (let b = 0; b < w; b++) {
        const f = handRing(d, j * 1.8 + b * 6.283 / w + rnd() * 0.7, (1.15 - 0.4 * k) * spread * (0.75 + 0.45 * rnd()));
        const l = len * T.reach * (1 - 0.78 * k) * (0.7 + 0.5 * rnd());
        sprig(ax[j], f.t, _hdUnit(_hdAdd(_hdMul(f.r, 0.9), [0, 0.5 * k - T.droop * spread * (1.15 - k) * (0.5 + rnd()), 0])), l, Math.max(2, Math.round((6 - 4 * k) * (0.7 + 0.55 * rnd()))));
      }
    }
    sprig(ax[n], _hdUnit(_hdSub(ax[n], ax[n - 1])), over, len * 0.06, 3);
  }

  // A blade in winter: dry, narrow, bending over by `over` as it goes and curling round itself.
  function withered(B, o, az, el, len, over, rnd) {
    const C = G.colours(), sh = 0.8 + 0.3 * rnd(), turns = (rnd() < 0.5 ? -1 : 1) * (1 + 4 * rnd());
    while (len > 0.03 && Math.hypot(o[0] + Math.cos(az) * len, o[2] + Math.sin(az) * len) > G.LIM) len *= 0.85;
    handSheet(B.pig, o, handDir(az, el), handDir(az, el + 1.5708), {
      len: len, wid: G.T.blade.wid * 0.55 * B.n(1, 2), rows: B.n(11, 3), cols: 1, uv: 'par', profile: (x) => (x < 0.1 ? 0.5 + 5 * x : Math.pow(Math.max(0, 1 - x), 0.4)),
      bend: (x) => -over * x, twist: (x) => turns * x * x, col: (x) => handLit(_hdMul(handMix(C.thatch, C.pale, 0.6 * x), sh), 0.3),
    });
  }

  // The blade drawn since `from` in its own green: `y` over 1 yellower, under it bluer. No two leaves of a stand are the same.
  function tinted(B, from, y) {
    const c = B.leaf.col;
    for (let q = from; q < c.length; q += 3) { c[q] *= y; c[q + 2] *= 1.75 - y; }
  }
  // Its leaves come up apart from the stems that flower, on shoots of their own, scattered and leaning every way, one in
  // nine by itself out past the rest: a short stem of sheaths, and three or four long blades one above the other, to either side by turns.
  function stand(B, o) {
    const T = G.T, S = G.S, C = G.colours(), rnd = o.rnd, foot = o.W * T.foot, most = Math.min(T.blade.len, o.H * T.blade.most), n = B.n(T.tufts[0], T.tufts[1]);
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, az = i * 2.39996 + rnd() * 0.9, r = i % 9 === 4 ? o.W * (0.48 + 0.13 * rnd()) : foot * Math.sqrt(u) * (0.8 + 0.35 * rnd());
      const h = (0.05 + 0.08 * rnd()) * (S.dry ? 0.5 : 1), way = rnd() * 6.283, lean = 0.28 * rnd();
      const a = [Math.cos(az) * r, 0, Math.sin(az) * r], t = handDir(rnd() * 6.283, 1.57 - lean), per = B.n(3 + (rnd() < 0.5 ? 1 : 0), 2);
      if (B.whole()) handTube(B.pig, [a, _hdAdd(a, _hdMul(t, 0.012)), _hdAdd(a, _hdMul(t, h))], (k) => 0.0016 - 0.0006 * k, 3, (k) => handLit(k && !S.dry ? C.sheath : C.dry, 0.25));
      for (let b = 0; b < per; b++) {
        const k = b / (per - 1), at = _hdAdd(a, _hdMul(t, h * (0.25 + 0.72 * k))), to = (b % 2 ? way + 3.1416 : way) + rnd() - 0.5;
        const len = most * (0.55 + 0.4 * rnd() + 0.15 * k), from = B.leaf.col.length;
        if (S.dry) { const up = 0.35 + 0.75 * rnd(); if (rnd() < 0.75) withered(B, at, to, up, len * 0.65, up * (1.35 + 0.5 * rnd()), rnd); continue; }
        G.blade(B, at, to, 1.5 - lean * 0.5 - (0.06 + 0.36 * rnd()) * (1.15 - k), len, T.blade.arch * (0.25 + 1.2 * rnd()), rnd);
        G.pull(B.leaf, from, at, o.W * 0.77);               // (the light plant's, in fewer steps, arch out farther)
        tinted(B, from, 0.98 + 0.42 * rnd() * rnd() + 0.08 * rnd());
      }
    }
    if (S.head) G.build(B, o);
  }

  // ---- Fringed Brome ----
  // One spikelet, hanging along `d` with its flat side to `e` : two glumes, then six or seven florets left and right by
  // turns, each lapping over the next on its own side. Each floret: a lemma folded along its back, a bristle at its tip,
  // and white silky hair down both its margins, its back bare.
  function brome(B, o, d, s, L, dusk, rnd) {
    const T = G.T, S = G.S, C = G.colours(), e = _hdCross(d, s), v = 0.9 + 0.2 * rnd(), old = S.dry ? 1 : S.tone;
    const m = S.dry ? 3 + Math.floor(rnd() * 3) : S.open < 0.5 ? 5 : 6 + (rnd() < 0.5 ? 1 : 0), part = 0.025 + 0.025 * S.open + 0.08 * old, bow = 0.03 + 0.05 * old;
    const mix = (a, b, z) => _hdMul(S.dry ? z : handMix(a, b, old), v);
    const back = mix(handMix(C.h0, C.h3, dusk), C.seed, C.dry), edge = mix(C.h1, C.husk, C.pale), tip = mix(C.h2, C.husk, C.pale);
    for (const g of [1, -1]) {
      G.scale(B, _hdAdd(o, _hdMul(d, g > 0 ? 0 : 0.0008)), _hdUnit(_hdAdd(d, _hdMul(s, g * 0.07))), _hdMul(s, g), L * (g > 0 ? 0.36 : 0.27), L * 0.055, back, edge, 0.5, 0.5);
    }
    G.scale(B, _hdAdd(o, _hdMul(d, L * 0.06)), d, e, L * 0.62, L * 0.065, _hdMul(back, 0.62), _hdMul(back, 0.62), 0, 0.3);      // its inside, behind them all
    for (let i = 0; i < m; i++) {
      const g = i % 2 ? -1 : 1, out = _hdMul(s, g), at = _hdAdd(_hdAdd(o, _hdMul(d, L * (0.045 + 0.092 * i))), _hdMul(out, L * 0.01));
      const l = L * (0.47 - 0.017 * i) * (0.95 + 0.1 * rnd()), t = _hdUnit(_hdAdd(d, _hdMul(out, part * (0.8 + 0.5 * rnd()))));
      const deep = L * (0.047 - 0.002 * i), half = L * (0.041 - 0.0025 * i), shade = i > 1 ? 0.72 : 0.9;
      // Each darker where the one below laps over it, its margins pale, its tip dry.
      shell(B, LEMMA, at, t, out, e, l, deep, half, bow, 0, (x, u) => {
        const a = Math.abs(u);
        return handLit(x > 0.9 ? tip : _hdMul(handMix(a ? back : _hdMul(back, 0.86), edge, a === 1 ? 1 : x > 0.6 ? 0.2 : 0), x < 0.2 ? shade * 0.9 : x < 0.5 ? (1 + shade) / 2 : 1), 0.5);
      });
      const spot = (x, u, v) => _hdAdd(_hdAdd(at, _hdMul(t, l * x)), _hdAdd(_hdMul(out, u), _hdMul(e, v))), bristle = handLit(tip, 0.4);
      handSliver(B.pig, spot(0.97, l * 0.08, 0), _hdUnit(_hdAdd(t, _hdMul(out, 0.06))), e, L * (0.13 + 0.08 * rnd()), 0.0003, 0, bristle, bristle);
      // Ripe, it opens on its inner side and shows the dark grain.
      if (old > 0.6 && !S.dry && rnd() < 0.6) G.scale(B, spot(0.16, -L * 0.012, 0), t, e, l * 0.66, L * 0.075, C.grain, C.grain, 0, 0.2);
      // Its hair, one by one and as fine as they can be drawn: a texture's breaks up into dots this small.
      const silk = handLit(handMix(S.dry ? C.pale : C.hair, back, 0.22), 0.7);
      for (const f of [1, -1]) {
        const line = LEMMA.map(([x, r, phi]) => spot(x, deep * r * Math.cos(phi) + bow * l * x * x, f * half * r * Math.sin(phi)));
        for (let h = 0; h < 6; h++) {
          const w = _hdAdd(_hdAdd(_hdMul(e, f * (0.35 + 0.5 * rnd())), _hdMul(out, -0.35 - 0.6 * rnd())), _hdMul(t, 0.5 + 0.5 * rnd()));
          handSliver(B.pig, handAlong(line, (h + rnd()) / 5).at, _hdUnit(w), t, L * (0.03 + 0.024 * rnd()), 0.00018, 0, silk, silk);
        }
      }
    }
  }
  // The head: its axis carries the culm's own arch over to one side and down, and from each joint threads arch out and hang, each with one to three spikelets.
  function nodding(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), len = T.spike * (0.85 + 0.3 * rnd()) * (0.55 + 0.45 * S.grow), n = T.nodes, out = handDir(az + 1.1 * (rnd() - 0.5), 0);
    const nod = Math.min(1.2, 0.3 + 0.7 * S.nod), slack = 0.25 + 0.75 * Math.min(1, S.nod), dusk = Math.max(0, 1.4 * rnd() - 0.9), at = (j) => 1 - Math.pow(1 - j / n, 1.45);
    const ax = arch(q.at, q.dir, _hdUnit(_hdAdd(_hdMul(q.dir, 1 - nod), _hdMul(_hdAdd(_hdMul(out, 0.75), [0, -0.62, 0]), nod))), len, B.n(14, 9)), end = ax.length - 1;
    const stalk = S.dry ? C.straw : handMix(C.culm, C.seed, S.tone), line = S.dry ? handMix(C.straw, C.dry, 0.5) : handMix(C.branch, C.seed, S.tone);
    if (!B.whole()) {
      G.thread(B, ax, 0.0012, stalk, 0.6);
      for (let b = 0; b < 9; b++) {
        const l = 0.06 * (1 - b / 14), j = handAlong(ax, at(b * 0.6)), f = handRing(j.dir, b * 2.4, 0.9), p = _hdAdd(j.at, _hdMul(_hdUnit(_hdAdd(f.r, _hdMul(out, 0.6))), l));
        handSliver(B.pig, j.at, _hdUnit(_hdSub(p, j.at)), f.n, l, 0.0016, 0, handLit(line, 0.3), handLit(line, 0.3));
        handSliver(B.pig, p, [0, -1, 0], handDir(b * 1.9, 0), T.grain, 0.0032, 1, handLit(C.h0, 0.4), handLit(C.h0, 0.4));
      }
      return;
    }
    handTube(B.pig, ax, (k) => T.thick * 0.42 * (1 - 0.72 * k), 4, handLit(stalk, 0.2));
    const hang = (p, d0, away, l, m) => {
      const down = _hdAdd(_hdMul(away, (0.2 + 0.6 * rnd()) * (0.3 + 0.7 * S.open)), [0, -1, 0]);
      const d1 = _hdUnit(_hdAdd(_hdMul(d0, 1 - slack), _hdMul(down, slack))), last = Math.max(5, Math.min(10, Math.round(l / 0.0115))), bp = arch(p, d0, d1, l, last);
      handTube(B.pig, bp, (k) => 0.00026 * (1 - 0.35 * k), 3, handLit(line, 0.3));
      for (let i = 0; i < m; i++) {
        if (S.dry && rnd() < 0.35) continue;
        const e = handAlong(bp, i ? 0.62 - 0.24 * (i - 1) : 1);
        const st = i ? handPath(e.at, _hdUnit(_hdAdd(e.dir, _hdMul(handRing(e.dir, rnd() * 6.283, 1.5).t, 0.35))), d1, l * (0.26 + 0.2 * rnd()), 4) : [bp[last - 1], bp[last]];
        if (i) G.thread(B, st, 0.00042, line, 0.7);
        const end = st[st.length - 1], d = _hdUnit(_hdAdd(_hdUnit(_hdSub(end, st[st.length - 2])), [0, -0.15 * slack, 0]));
        brome(B, _hdSub(end, _hdMul(d, 0.0008)), d, _hdTurn(_hdPerp(d), d, rnd() * 6.283), T.grain * (0.86 + 0.22 * rnd()) * (S.grow < 1 ? 0.8 : 1), dusk, rnd);
      }
    };
    for (let j = 0; j < n; j++) {
      const k = j / n, p = handAlong(ax, at(j)), w = k < 0.2 ? 2 + (rnd() < 0.6 ? 1 : 0) : k < 0.55 ? 2 : 1;
      for (let b = 0; b < w; b++) {
        const f = handRing(p.dir, rnd() * 6.283, 1.57), r = _hdUnit(_hdAdd(f.t, _hdMul(out, 0.9)));
        const d0 = _hdUnit(_hdAdd(_hdMul(p.dir, 0.9), _hdMul(r, 0.14 + 0.24 * S.open + 0.42 * S.open * rnd()))), l = T.reach * len * (1 - 0.68 * k) * (0.5 + 0.7 * rnd());
        hang(p.at, d0, r, l, k < 0.2 ? 2 + (rnd() < 0.5 ? 1 : 0) : k < 0.6 ? 1 + (rnd() < 0.7 ? 1 : 0) : 1);
      }
    }
    hang(ax[end], _hdUnit(_hdSub(ax[end], ax[end - 1])), out, len * 0.12, 1);
  }

  // Its stems: few, each upright for two thirds of its way and then bending over, which its head carries on; leafy nearly to the head, the blades
  // long, flat and lax, bending right over; and among them shorter leafy shoots that carry no head.
  function lax(B, o) {
    const T = G.T, S = G.S, C = G.colours(), rnd = o.rnd, H = o.H, foot = o.W * T.foot, st = T.stem, low = !!S.dry;
    const heads = S.head ? B.n(o.v ? T.culms[1] : T.culms[0], T.culms[2]) : 0, bare = B.n(T.shoots, 5) + (S.head ? 0 : B.n(T.culms[0], T.culms[2])), n = heads + bare;
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, az = i * 2.39996 + 1 + rnd() * 0.6, r = foot * Math.sqrt(u), way = handDir(az + 1.6 * (rnd() - 0.5), 0);
      const shoot = Math.floor((i + 1) * bare / n) > Math.floor(i * bare / n);
      const up = H * (T.tall[0] + T.tall[1] * (1 - u) * (0.7 + 0.3 * rnd())), top = shoot ? H * (0.24 + 0.24 * rnd()) : Math.max(H * 0.2, (up - T.over * T.spike) * S.grow);
      const over = (shoot ? 0.03 : 0.05 + 0.05 * rnd()) * Math.min(1, top / 0.7), cp = [], steps = B.n(9, 4);
      for (let j = 0; j <= steps; j++) {
        const k = j / steps, q = r * (1 + 0.2 * k), a = over * k * k * k;
        cp.push([Math.cos(az) * q + way[0] * a, top * k, Math.sin(az) * q + way[2] * a]);
      }
      const cc = low ? C.straw : handMix(C.culm, C.seed, S.tone * (shoot ? 0.4 : 1));
      handTube(B.pig, cp, (k) => T.thick * B.n(shoot ? 0.95 : 1, 1.6) * (1 - 0.55 * k), B.n(5, 3), handLit(cc, 0.15));
      const nl = shoot ? B.n(5, 3) : B.n(st.n, 3), spin = rnd() * 6.283;
      for (let j = 0; j < nl; j++) {
        const k = shoot ? 0.3 + 0.68 * j / (nl - 1) : 0.12 + (st.to - 0.12) * j / (nl - 1), p = handAlong(cp, k), from = B.leaf.col.length, to = spin + j * 3.1416;
        if (B.whole() && !shoot) G.jacket(B, cp, Math.max(0.01, k - st.sheath), k, cc);
        if (low && rnd() < 0.62) continue;
        const len = Math.min(st.len, H * 0.3) * (0.62 + 0.5 * Math.sin(Math.PI * (0.25 + 0.6 * k))) * (0.75 + 0.4 * rnd());
        const el = Math.asin(Math.max(-1, Math.min(1, p.dir[1]))) - 0.3 - 0.35 * rnd();
        if (low) { withered(B, p.at, to + rnd() - 0.5, el * 0.5, Math.min(len * 0.75, p.at[1] * 0.9), Math.min(2.4, el * 0.5 + 0.9 + 0.7 * rnd()), rnd); continue; }
        G.blade(B, p.at, to + rnd() - 0.5, el, len, T.blade.arch * (0.65 + 0.6 * rnd()), rnd);
        tinted(B, from, 0.96 + 0.3 * rnd() * rnd());
      }
      if (shoot) continue;
      // In winter its joints are the darkest thing on it.
      const marks = low && B.whole() ? nl : 0;
      for (let j = 0; j < marks; j++) {
        const k = 0.12 + (st.to - 0.12) * j / (nl - 1) - st.sheath, p = handAlong(cp, Math.max(0.01, k)), q = _hdMul(p.dir, 0.0009);
        handTube(B.pig, [_hdSub(p.at, q), _hdAdd(p.at, q)], T.thick * (1 - 0.55 * k) * (st.knee + 0.12), 5, handLit(j % 2 ? C.joint : C.tan, 0.1));
      }
      const pig = B.pig.pos.length;
      nodding(B, cp, Math.atan2(way[2], way[0]), rnd);
      G.pull(B.pig, pig, cp[steps], o.W * 0.77);
    }
  }

  const KINDS = {
    'anthoxanthum hirtum': {
      green: '#6d922f', head: tulips, build: stand, say: { skin: 'glossy' }, foot: 0.45, spread: 0.45, tall: [0.72, 0.28], culms: [14, 13, 12], thick: 0.0011, tufts: [54, 28],
      blade: { n: 0, far: 0, len: 0.56, most: 0.64, wid: 0.0056, lean: 0.3, arch: 1.55, rows: 7, cols: 1, fat: 2.2 },
      stem: { n: 3, to: 0.52, len: 0.035, sheath: 0.12, wrap: 1.25, knee: 1.45 }, thatch: 0, spike: 0.06, over: 1, fling: 0.45, stays: 0.88,
      nodes: 6, reach: 0.46, droop: 0.5, nod: 0.12, grain: 0.0058, plump: 0.42,
      col: { culm: '#75893f', sheath: '#8d9d52', joint: '#6d5a3c', f0: '#767b2a', h0: '#b3ae58', f1: '#76532f', h1: '#b2965a', h2: '#5f2632', paper: '#f6efd8',
             branch: '#955550', twig: '#aca762', seed: '#cfab62', ripeFoot: '#a67439', dry: '#c0b195', pale: '#d8cdb6', thatch: '#b9a279', anther: '#efe3a0' } },
    'bromus ciliatus': {
      green: '#7ba45e', build: lax, stage: (p, month) => { const s = G.stage(p, month); return s === 'bud' ? 'leaf' : s; }, say: { skin: 'pubescent' }, foot: 0.25, tall: [0.8, 0.2], culms: [9, 8, 7], shoots: 9, thick: 0.0015,
      blade: { wid: 0.0066, arch: 1.9, rows: 11, cols: 2, fat: 1.8, heel: 0.35 }, stem: { n: 6, to: 0.84, len: 0.27, sheath: 0.12, wrap: 1.3, knee: 1.6 },
      spike: 0.17, over: 0.4, nodes: 6, reach: 0.62, grain: 0.0265,
      col: { culm: '#6f8a3a', sheath: '#8ba35c', joint: '#46362a', tan: '#8d745a', branch: '#66803a', h0: '#8d9c48', h1: '#dde2c2', h2: '#b9aa7c', h3: '#77697a',
             hair: '#f4f3e8', seed: '#c9b189', husk: '#e6dac2', grain: '#74502f', dry: '#c2b49c', pale: '#ddd6c9', thatch: '#c3b08a', straw: '#b0946c' } },
  };
  HAND_MODELS['anthoxanthum hirtum'] = G.model('anthoxanthum hirtum', KINDS['anthoxanthum hirtum']);
  HAND_MODELS['bromus ciliatus'] = G.model('bromus ciliatus', KINDS['bromus ciliatus']);
})();
