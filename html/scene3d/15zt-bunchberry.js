// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Bunchberry, made by hand (V4.79, F369) ──────────────────────────────
// A patch of some nineteen short stems, each with one ring of leaves at its top:
// six on a stem that flowers, four on most that do not. Over a ring of six
// stands what looks like one white flower: four bracts round a button of tiny
// ones. Then a tight bunch of scarlet berries, and the leaves go plum from the
// edge in. Every number is a row of `KINDS`, in metres where it is a length.
//
// What each photograph (iNaturalist, by id) gave:
//   398925403  one stem from above: six leaves, three large and three smaller by
//              turns, one and a third to one and a half times as long as wide; the
//              midrib and three veins a side, leaving it in its lower quarter and
//              curving to the tip, sunk and darker; the flower three eighths of the
//              ring across, its outer bracts a fifth the larger, a green point on
//              each; the button a third of the flower, some fourteen black styles
//              among cream and as many green buds.
//   398941903  a patch from above, fourteen rings in some 40 by 50 cm, half of
//              them in flower, lying over each other at different heights.
//   573613762  rings of four, broader leaves, still green among fallen ones.
//   235574162  bunches of three to seven berries on stalks 2 to 3 cm long, each
//              berry a seventh of a leaf across with a dark point; a brush of dark
//              stubs beside them; leaves plum at the tip and the edge.
//   120876101  leaves turned all through, olive to plum.
//   428327467  a ring of six with one berry, scarlet.
//
// Estimated, no photograph showing it: the stems' height and how they stand (seen
// only from above), the young ring in spring, the green berries, and its winter:
// drawn as brown rings hanging, though some keep plum leaves under the snow.
//
// Triangles (V4.79): a leaf is 250 and its six veins 80; a flower 1,030, a
// berry 100. In flower a plant is 40,000, seven tenths of it leaves.

(function () {
  const KINDS = {
    'cornus canadensis': {
      green: '#5a9136', under: ['#93bd62', 0.6], stem: ['#8a7350', '#a3b566'], dead: ['#4e3a2e', '#745842', '#93795c'],
      // What a leaf goes to from its edge in: green, olive, plum, dark plum.
      turned: ['#7fae4e', '#8c8a50', '#84565a', '#623c42'],
      // A leaf (m), its half outline [how far along, how wide]; its side veins, from
      // the midrib out: [how far across, where along the midrib it leaves].
      leaf: { long: 0.046, wide: { 4: 0.8, 6: 0.74 }, edge: [[0, 0.05], [0.06, 0.24], [0.15, 0.58], [0.27, 0.87], [0.4, 1], [0.53, 0.97], [0.66, 0.81], [0.78, 0.55], [0.89, 0.27], [1, 0]], veins: [[0.27, 0.22], [0.53, 0.09], [0.78, 0.01]] },
      // A flower (m): its bracts (outer pair, inner pair), the button in their middle.
      flower: { bract: [0.0155, 0.0132], wide: [0.0135, 0.0108], white: '#ffffff', shade: '#e3ebe6', tip: '#a8c46a', line: '#cdd8d6', button: 0.0049, florets: 32, cream: '#f8f3dc', style: '#2b1520', stamen: '#efe3a0', bud: '#c9cf7d', stalk: 0.017 },
      berry: { r: 0.0034, many: [3, 8], skin: ['#e3302c', '#a3141c'], green: ['#8fb35a', '#6d8f45'], eye: '#3a1218', stub: '#6b3546', glint: '#ffd8d0' },
      grow: { stems: [19, 16], tall: [0.4, 0.84], bloom: 0.58, six: 0.2 },
    },
  };
  let T = KINDS['cornus canadensis'];           // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's
  const square = (up, d) => _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d))));
  const ladder = (cols, x) => { const f = Math.max(0, Math.min(0.9999, x)) * (cols.length - 1), i = Math.floor(f); return handMix(C(cols[i]), C(cols[i + 1]), f - i); };

  // ── the leaf ────────────────────────────────────────────────────────────────
  // From `at` along `dir`, its face toward `up`: a broad oval with a small point,
  // three veins a side leaving the midrib low down and curving with the edge to
  // the tip, sunk, the blade puffed between them. The mesh's own columns follow
  // the veins. o: {len, wide, rise, hang (radians up at its foot, down at its
  // tip), turned (0 green to 1 plum), dead, tint}.
  function leaf(B, at, dir, up, o, q) {
    const E = T.leaf, whole = B.whole(), own2 = o.turned != null || o.dead, part = own2 ? B.pig : B.leaf, side = _hdUnit(_hdCross(up, dir)), base = part.pos.length / 3, half = 0.5 * o.len * o.wide * (whole ? 1 : 1.08), rows = whole ? E.edge : E.edge.filter((e, i) => i === 0 || i === 2 || i === 4 || i === 7 || i === 9), ph = q() * 6.283, fold = 0.05 + 0.05 * q(), wave = 0.03 + 0.05 * q(), tint = o.tint || [1, 1, 1], blot = 0.25 * (q() - 0.5);
    up = _hdCross(dir, side);
    const lines = [[], [], [], [], [], []];
    let c = at, x0 = 0, n = 0;
    rows.forEach(([x, w], i) => {
      const a = o.rise - (o.rise + o.hang) * Math.pow((x + x0) / 2, 1.2), l = o.len * (x - x0);
      c = _hdAdd(c, _hdAdd(_hdMul(dir, Math.cos(a) * l), _hdMul(up, Math.sin(a) * l))); x0 = x;
      const nrm = _hdSub(_hdMul(up, Math.cos(a)), _hdMul(dir, Math.sin(a)));
      // Across: the midrib, then ridge, vein, ridge, vein, ridge, vein, edge: [u, height, light].
      const cols = [[0, -0.05, 0.94]];
      if (whole) { let p = 0; E.veins.forEach(([full, from], k) => { const u = full * Math.pow(Math.max(0, Math.min(1, (x - from) / 0.3)), 0.65); cols.push([(p + u) / 2, 0.11 * (u - p) - 0.01, 1.03], [u, -0.035 * Math.min(1, u / 0.2), 0.92]); p = u; }); }
      cols.push([1, 0, 1]);
      n = 2 * cols.length - 1;
      for (let j = 0; j < n; j++) {
        const s = j < cols.length - 1 ? -1 : 1, [u, h, m] = cols[Math.abs(j - cols.length + 1)], y = half * w;
        const p = _hdAdd(c, _hdAdd(_hdMul(side, s * u * y), _hdMul(nrm, y * (h + fold * u - 0.1 * u * u + (u > 0.6 ? wave * Math.sin(ph + x * 9 + s) : 0)))));
        p[1] = Math.max(0.002, p[1]);
        let col, bk = null;
        if (o.dead) { const g = _hdMul(ladder(T.dead, 0.2 + 0.6 * u * q() + 0.2 * x), m); col = handLit(g, 0.3); }
        else if (own2) { const in2 = Math.max(0, Math.min(1, o.turned * 1.7 - 1.05 * (1 - Math.max(Math.pow(u, 1.6), Math.pow(x, 1.4))) + blot)); col = handLit(_hdMul(ladder(T.turned, in2 * 0.9), m), 0.45); bk = _hdMul(handMix(C(T.under[0]), ladder(T.turned, in2), 0.5), 0.9); }
        else { const g = m * (1 + 0.1 * x); col = [g * tint[0], g * tint[1], g * tint[2]]; }
        _hdVert(part, p, col, own2 ? 9 : s * u, own2 ? 0 : 0.77 + 0.38 * u, bk);
        if (whole && !o.dead && x > 0 && x < 0.95) { const k = Math.abs(j - cols.length + 1); if (k && k % 2 === 0 && u > 0.05) lines[(k / 2 - 1) * 2 + (s > 0 ? 1 : 0)].push([p, nrm, _hdMul(col, 0.62), s * u, x]); }
      }
      if (i) for (let j = 0; j < n - 1; j++) { const e = base + i * n + j, a1 = e - n; part.idx.push(a1, e, a1 + 1, a1 + 1, e, e + 1); }
    });
    // The veins themselves, a thin dark line lying in each valley.
    for (const l of lines) for (let i = 0, b = part.pos.length / 3; i < l.length; i++) {
      const [p, nrm, col, u, x] = l[i], w = 0.00028 * (1.1 - x);
      for (const s of [-1, 1]) _hdVert(part, _hdAdd(p, _hdAdd(_hdMul(side, s * w), _hdMul(nrm, 0.00022))), own2 ? handLit(col, 0.3) : col, own2 ? 9 : u, own2 ? 0 : 0.77 + 0.38 * Math.abs(u));
      if (i) { const e = b + 2 * i; part.idx.push(e - 2, e, e - 1, e - 1, e, e + 1); }
    }
  }

  // ── the flower ──────────────────────────────────────────────────────────────
  // At `o`, facing `ax`: four broad white bracts in two pairs, and in their
  // middle a button of tiny cream flowers, a black style standing in each, with
  // round green buds among them. `open`: how far the bracts have come (1 all).
  function flower(B, o, ax, q, open) {
    const F = T.flower, P = B.pig, whole = B.whole(), spin = q() * 6.283;
    for (let j = 0; j < 4; j++) {
      const k = j % 2, f = handRing(ax, spin + j * 1.5708 + 0.16 * (q() - 0.5), 1.5708), len = F.bract[k] * open * (0.93 + 0.14 * q()), wid = F.wide[k] * open * (0.93 + 0.14 * q()), dip = 0.12 + 0.3 * q(), n = _hdUnit(ax), foot = _hdAdd(o, _hdAdd(_hdMul(f.r, 0.0016), _hdMul(ax, k ? 0.0002 : -0.0004)));
      const col = (x, u) => handLit(_hdMul(handMix(handMix(C(F.white), C(F.shade), x < 0.2 ? 0.7 : 0.18 * Math.abs(u)), C(F.tip), Math.max(1 - open, x > 0.95 ? 0.9 : x < 0.12 ? 0.3 : 0)), 1.07), 0.85);
      const e = handSheet(P, foot, _hdUnit(_hdAdd(f.r, _hdMul(ax, 0.12))), n, { len: len, wid: wid, rows: B.n(10, 2), cols: B.n(4, 1), profile: (x) => (x < 0.5 ? 0.36 + 0.64 * Math.pow(Math.sin(Math.PI / 2 * x / 0.5), 0.9) : Math.pow(Math.max(0, Math.cos(Math.PI / 2 * (x - 0.5) / 0.5)), 0.74)), bend: [0.02, -dip], cup: 0.16 * (q() - 0.2), wave: whole ? { amp: 0.05, k: 1.2, ph: q() * 6.283 } : null, col: col });
      if (whole) handKite(P, _hdSub(e.at, _hdMul(e.dir, 0.0007)), _hdUnit(_hdAdd(e.dir, _hdMul(ax, 0.25))), _hdUnit(_hdCross(ax, e.dir)), 0.0013, 0.0007, 0.4, handLit(C(F.tip), 0.4), handLit(C(F.tip), 0.4));
      if (whole && open > 0.8) for (const s of [-1, 0, 1]) { const d = _hdUnit(_hdAdd(f.r, _hdAdd(_hdMul(_hdCross(ax, f.r), 0.34 * s), _hdMul(ax, 0.06)))); handSliver(P, _hdAdd(foot, _hdAdd(_hdMul(f.r, len * 0.2), _hdMul(ax, 0.0005))), d, _hdCross(ax, d), len * 0.42, 0.0004, 0, handLit(C(F.line), 0.7), handLit(C(F.white), 0.7)); }
    }
    const R = F.button * (0.55 + 0.45 * open), dome = (r) => 0.0024 * (1 - (r / R) * (r / R)) + 0.0006;
    handLathe(P, o, ax, [[0, R * 0.95], [0.0012, R * 0.7], [0.0026, R * 0.3], [0.003, 0]], B.n(8, 5), (k) => handLit(k < 0.9 || whole ? C(F.bud) : C(F.cream), 0.3));
    if (!whole) return;
    const u = _hdPerp(ax), v = _hdCross(ax, u);
    for (let i = 0; i < F.florets; i++) {
      const r = R * Math.sqrt((i + 0.5) / F.florets), a = i * 2.39996 + spin, out = _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a))), p = _hdAdd(o, _hdAdd(_hdMul(out, r), _hdMul(ax, dome(r) + 0.0007 * q()))), t = _hdUnit(_hdAdd(ax, _hdMul(out, 0.75 * r / R))), shut = q() < (open < 0.8 ? 1 : 0.32);
      if (shut) { handLathe(P, p, t, [[0, 0.0003], [0.0007, 0.00062], [0.0013, 0.0005], [0.0016, 0]], 5, (k) => handLit(handMix(C(F.bud), C(F.cream), 0.5 * k), 0.35)); continue; }
      handStar(P, _hdAdd(p, _hdMul(t, 0.0009)), t, q() * 6.283, 4, [0.0017, -0.0002], [0.0006, 0], handLit(C(F.bud), 0.4), handLit(C(F.cream), 0.6), 0);
      if (q() < 0.7) handPod(P, _hdAdd(p, _hdMul(t, 0.0009)), t, 0.0012, 0.00026, 0.6, handLit(C(F.style), 0.1), handLit(C(F.style), 0.1), handLit(C(F.style), 0.1));
      for (let k = 0; k < 3; k++) { const f = handRing(t, k * 2.0944 + a, 0.55 + 0.3 * q()); handSliver(P, _hdAdd(p, _hdMul(t, 0.001)), f.t, _hdCross(f.t, f.r), 0.0021, 0.0008, 1, handLit(C(F.cream), 0.5), handLit(handMix(C(F.cream), C(F.stamen), 0.6), 0.6)); }
    }
  }

  // ── the berries ─────────────────────────────────────────────────────────────
  // A tight bunch about `o` at its stalk's end, `n` of them, `size` of what they
  // will be, and the brush of stubs left by the flowers that set none.
  function berries(B, o, ax, n, size, ripe, q) {
    const K = T.berry, P = B.pig, whole = B.whole(), cols = ripe ? K.skin : K.green, spin = q() * 6.283, r = K.r * size;
    for (let i = 0; i < (whole ? 14 : 0); i++) { const f = handRing(ax, i * 2.39996, 0.25 + 1.1 * Math.sqrt((i + 0.5) / 14)); handSliver(P, o, f.t, _hdCross(f.t, f.r), 0.0052 + 0.0026 * q(), 0.001, 1, handLit(C(K.stub), 0.2), handLit(C(ripe ? K.eye : K.stub), 0.2)); }
    for (let i = 0; i < n; i++) {
      const f = handRing(ax, spin + (n < 6 ? i * 4.4 / n : i * 2.39996), n < 2 ? 0.7 : 0.35 + 1.15 * Math.sqrt((i + 0.4) / n)), rr = r * (0.85 + 0.3 * q()), c = _hdAdd(o, _hdMul(f.t, rr * (1.25 + 0.5 * (n > 4 ? Math.sqrt(i / n) : 0)))), shade = 0.35 * q(), skin = handMix(C(cols[0]), C(cols[1]), shade);
      handLathe(P, c, f.t, handEgg(rr * 2.05, rr, whole ? 6 : 3, 1, 0.5).map(([a, b]) => [a - rr, b]), whole ? 8 : 5, (k) => handLit(k > 0.97 ? C(K.eye) : handMix(C(cols[1]), skin, Math.min(1, 0.35 + 1.1 * k)), 0.2));
      if (!whole) continue;
      handStar(P, _hdAdd(c, _hdMul(f.t, rr * 1.02)), f.t, q() * 6, 5, [rr * 0.26, 0.0001], null, handLit(C(K.eye), 0.1), handLit(C(K.eye), 0.1), 0);
      const sun = _hdUnit([0.35, 0.86, 0.36]); handStar(P, _hdAdd(c, _hdMul(sun, rr * 1.03)), sun, q() * 6, 5, [rr * 0.18, -rr * 0.012], null, handLit(C(K.glint), 0.2), handLit(handMix(C(K.glint), skin, 0.75), 0.2), 0.3);
    }
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  // By stage: how tall and how large in leaf (of what it will be), how far its
  // leaves are raised; its bracts; its berries (the share of bunches left, their
  // size, whether red); how far its leaves have turned.
  const STAGES = {
    leaf:   { tall: 0.6, size: 0.55, rise: 0.75 },
    budded: { tall: 0.8, size: 0.8, rise: 0.45, open: 0.45 },
    flower: { tall: 1, size: 1, rise: 0.22, open: 1 },
    green:  { tall: 1, size: 1.03, rise: 0.18, left: 1, berry: 0.6, ripe: 0 },
    fruit:  { tall: 1, size: 1.03, rise: 0.15, left: 0.9, berry: 1, ripe: 1 },
    over:   { tall: 0.98, size: 1, rise: 0.12, left: 0.4, berry: 0.95, ripe: 1, turned: 0.62 },
    turned: { tall: 0.95, size: 0.97, rise: 0.05, left: 0.12, berry: 0.9, ripe: 1, turned: 1 },
    dry:    { tall: 0.8, size: 0.9, rise: -0.25, dead: 1 },
  };

  function build(B, o) {
    const G = T.grow, L = T.leaf, F = T.flower, rnd = o.rnd, H = o.H, W = o.W, whole = B.whole(), S = STAGES[o.stage] || STAGES.leaf, unit = Math.min(1.25, Math.max(0.6, W / 0.3)), N = G.stems[o.v ? 1 : 0], spin = rnd() * 6.283;
    for (let i = 0; i < N; i++) {
      // Where its ring stands, in a sunflower's order; those that flower are the taller,
      // and the outermost never do: the patch comes down to the ground at its edge.
      const q = own(rnd), az = spin + i * 2.39996 + 0.5 * (q() - 0.5), rr = W * 0.41 * Math.sqrt((i + 0.35) / N), blooms = i < 0.74 * N && ((i * 0.618034 + 0.2) % 1) < G.bloom, six = blooms || q() < G.six, tall = H * S.tall * (1 - (blooms ? 0.2 : 0.45) * (rr * rr) / (0.168 * W * W)) * (G.tall[0] + (G.tall[1] - G.tall[0]) * (blooms ? 0.65 + 0.35 * q() : 0.1 + 0.6 * q())), lean = 0.1 + 0.25 * q(), way = az + (q() - 0.5) * 2.5;
      const pts = handPath([Math.cos(az) * rr - Math.cos(way) * tall * lean * 0.6, 0.001, Math.sin(az) * rr - Math.sin(way) * tall * lean * 0.6], handDir(way, 1.5708 - lean), handDir(way, 1.5708 - lean * 0.4), tall, B.n(5, 2), 1), top = handAlong(pts, 1), ink = (k) => handLit(S.dead ? ladder(T.dead, 0.4 * k) : handMix(C(T.stem[0]), C(T.stem[1]), k), 0.15);
      handTube(B.pig, pts, (k) => 0.0009 * unit * (1.1 - 0.3 * k), B.n(5, 3), ink);
      if (whole) for (const s of [1, -1]) { const m = handAlong(pts, 0.55), f = handRing(m.dir, way + s * 1.5708, 0.5); handKite(B.pig, m.at, f.t, _hdCross(f.t, f.r), 0.007 * unit, 0.0026 * unit, 0.45, ink(1), ink(0.6)); }
      // Its one ring of leaves; at the patch's edge it leans to the light and its
      // outer leaves hang, over the stems behind.
      const n = six ? 6 : 4, a0 = q() * 6.283, turn = S.turned ? Math.max(0.15, Math.min(1, S.turned + 0.5 * (q() - 0.5))) : null, edge = Math.min(1, rr / (0.41 * W)), out = [Math.cos(az), 0, Math.sin(az)], ring = _hdUnit(_hdAdd(top.dir, [0.7 * edge * edge * out[0], 1.2, 0.7 * edge * edge * out[2]])), sag = 0.25 * q();
      for (let j = 0; j < n; j++) {
        const f = handRing(ring, a0 + j * 6.2832 / n + 0.2 * (q() - 0.5), 1.5708), big = n === 6 ? (j % 2 ? 0.86 : 1) : 1.04, v = 0.86 + 0.26 * q(), y = 0.12 * (q() - 0.5);
        if (S.dead && q() < 0.3) continue;
        leaf(B, _hdAdd(top.at, _hdAdd(_hdMul(f.r, 0.0022), _hdMul(ring, 0.0014 * (j % 2)))), f.r, square(_hdAdd(ring, _hdMul(_hdCross(ring, f.r), 0.2 + 0.08 * (q() - 0.5))), f.r),
          { len: L.long * unit * S.size * big * (0.9 + 0.2 * q()), wide: L.wide[n] * (0.94 + 0.12 * q()) * (S.dead ? 0.6 : 1), rise: S.rise + (n === 6 && j % 2 ? 0.13 : 0) + 0.08 * (q() - 0.5), hang: (S.dead ? 1.0 : 0.34 + 0.5 * edge * edge * Math.max(0, _hdDot(f.r, out))) + sag + 0.12 * q(), turned: turn == null ? null : turn + 0.2 * (q() - 0.5), dead: S.dead, tint: [v * (1 + y), v, v * (1 - y)] }, q);
      }
      if (!blooms || S.dead || !(S.open || (S.left && q() < S.left))) continue;
      // Its flower or its berries, on a stalk over the ring.
      const stalk = handPath(top.at, _hdUnit(_hdAdd(ring, handDir(way, 0))), _hdUnit(_hdAdd(ring, _hdMul(handDir(way + q() * 3, 0), 0.3))), F.stalk * unit * (0.8 + 0.5 * q()) * (S.open ? 0.5 + 0.5 * S.open : 1.25), B.n(3, 1), 1), e = handAlong(stalk, 1), face = _hdUnit(_hdAdd(e.dir, [0.3 * (q() - 0.5), 0.8, 0.3 * (q() - 0.5) + 0.12]));
      handTube(B.pig, stalk, 0.0006 * unit, B.n(4, 3), (k) => handLit(handMix(C(T.stem[1]), C(T.stem[0]), S.open ? 0.2 : 0.8), 0.15));
      if (S.open) flower(B, e.at, face, q, S.open); else berries(B, e.at, face, Math.max(1, Math.round((T.berry.many[0] + (T.berry.many[1] - T.berry.many[0]) * q()) * (S.left > 0.5 ? 1 : 0.5))), S.berry, S.ripe, q);
    }
  }

  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    if (diedBack(p, month)) return 'dry';
    const k = handPhase(month, p.bloom_start, p.bloom_end), f = p.fruit_start ? handPhase(month, p.fruit_start, p.fruit_end) : k - 2;
    if (k < 0) return k >= -1 ? 'budded' : 'leaf';
    if (k <= 1) return 'flower';
    if (f < 0) return 'green';
    if (f <= 1) return 'fruit';
    return f <= 2 ? 'over' : 'turned';
  }

  for (const key in KINDS) HAND_MODELS[key] = {
    key: key, variants: 2, leaf: KINDS[key].green, under: KINDS[key].under, rises: { leaf: true, budded: true }, card: { texel: 0.002 },
    stage: stage, build(B, o) { T = KINDS[key]; build(B, o); } };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS, leaf, flower, berries, name: 'bunchberry' };
})();
