// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Ostrich Fern, made by hand (V4.83, F369) ────────────────────────────
// Nine or eight fronds in one ring from a stout crown, upright and then arching
// out, dark and open in the middle: a vase. A frond is a stalk with some
// forty-six side leaves down each side, short at its foot, longest two thirds
// of the way up, closing quickly to its tip; a side leaf is a midrib with a
// row of blunt lobes down each side, cut nearly to it.
// It has no flowers (`flowerless`) and no months are recorded for it, so what
// it is doing comes from the season alone: coils, crooks, the vase, rust.
// Every number is a row of `KINDS`, in metres where it is a length.
//
// What each photograph (iNaturalist, by id) gave:
//   394351700  a colony from in front: fronds upright, the last third leaning
//              out; thirty-four side leaves a side to be seen, set a seventh of
//              their length apart with a dark gap between; they lean forward,
//              arch, and hang by their ends; the frond at seven tenths of its
//              width a tenth from its tip.
//   110148247  side leaves close: five times as long as wide, twenty to
//              twenty-four lobes a side, leaning forward, a narrow V between
//              two, a vein down each; straight-sided for half their length and
//              then drawn out to a thin tail; yellow-green with light through.
//   71285147   the first hoops, a hand high: smooth shining stalks as thick as
//              a finger's tip, leaning out and bent back over the middle, a wad
//              of crumpled leaf under each bend; orange-brown papery scales
//              round the stump they come out of.
//   128130784  knee high: five crooks, the coil a palm across and rolled toward
//              the middle, its rolled side leaves lying on its flank like
//              spokes; below it pairs of small side leaves, still curled.
//   451226292  autumn: the stalk tan, the side leaves standing off it like the
//              teeth of a comb, each curled, its lobes shrunk to thorns; rust.
//
// Estimated, no photograph showing it: the fertile fronds that stand through
// the winter (stiff, dark brown, knee high), the fallen ones round them, the
// whole of one vase from the side, and how many fronds a crown bears.
//
// Triangles (V4.83): counted before it was built, since nine fronds of ninety
// side leaves of up to forty lobes are 22,800 lobes. A lobe is 3 near the stalk
// and 2 in the tail, a side leaf 65 on average, a frond 6,200; a plant in leaf
// is 57,000, going to rust 33,000, in crooks 12,000, in winter 8,000.

(function () {
  const KINDS = {
    'matteuccia struthiopteris': {
      green: '#55843c', under: ['#9dbb74', 0.4],
      // A frond: how long of the plant's height, how steep at its foot and how flat at its end (radians), the bare foot of its stalk, how thick that is.
      frond: { many: [9, 8], pairs: 46, long: [1.0, 1.14], foot: [1.38, 0.14], end: [-0.3, 0.35], bare: 0.06, thick: [0.0055, 0.0011] },
      // Its side leaves: the longest, of the frond's length; how wide, of their own; how far apart their lobes; how far a lobe leans on.
      side: { long: 0.13, wide: 0.185, pitch: 0.0099, slant: 0.42 },
      stalk: { live: ['#7f7a3e', '#8fa84a', '#a9c46a'], rust: ['#7d5644', '#c08c74', '#cb9c86'], coil: ['#6d8f3a', '#4f8f2a', '#5f9a34'], bloom: '#9fb088' },
      rust: ['#86463a', '#b66b57', '#d69e8e'], gold: ['#a7a03c', '#c4ab4c', '#b98a4a'],
      young: ['#7d9a44', '#9ab65a', '#b6cc7a'], wad: ['#4f8428', '#7fb040'],
      crown: { r: 0.036, tall: 0.03, dark: '#3b2a1e', scale: ['#8a5630', '#b9804e', '#d3a67c'] },
      plume: { many: [4, 3], long: [0.34, 0.48], rows: 23, dark: ['#33231a', '#5b3d28', '#7a5638'] },
    },
  };
  let T = KINDS['matteuccia struthiopteris'];           // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const three = (cols, x) => (x < 0.5 ? handMix(C(cols[0]), C(cols[1]), x * 2) : handMix(C(cols[1]), C(cols[2]), x * 2 - 1));
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's
  const square = (up, d) => _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d))));
  const UP = [0, 1, 0], VEIN = typeof LEAF_VEINS !== 'undefined' ? LEAF_VEINS : 6.5;

  // ── a side leaf ─────────────────────────────────────────────────────────────
  // How wide it is along its length: straight-sided, then drawn out to a tail.
  const breadth = (x) => (x < 0.2 ? 0.62 + 1.9 * x : x < 0.45 ? 1 : 1 - 0.95 * Math.pow((x - 0.45) / 0.55, 1.12));

  // From the stalk at `at`, out along `d0`, its face to `face`; `on` is the way
  // the frond goes. A midrib, and down each side of it a row of lobes, a V
  // between two: three triangles each, its vein a ridge, and in the tail, where
  // they are small, two. o: {long, wide (of its length),
  // sweep (how far its end turns on), fall (how far it hangs), roll (its end
  // curls up toward its face), hook (its last quarter bent right over), pitch, shade, tint (its own colours: a leaf that has
  // turned), thorn (its lobes shrunk to points), least (lobes at the fewest)}.
  function sideLeaf(B, at, d0, face, on, o) {
    const K = T.side, part = o.tint ? B.pig : B.leaf, m = Math.max(o.least || 3, Math.round(o.long / (o.pitch || K.pitch))), step = o.long / m, hw = 0.5 * o.long * (o.wide || K.wide), line = [];
    let c = at;
    for (let i = 0; i <= m; i++) {
      const x = i / m, d = _hdUnit(_hdAdd(_hdAdd(d0, _hdMul(on, o.sweep * x * x)), _hdAdd([0, -o.fall * x * x, 0], _hdMul(face, (o.roll || 0) * x * x + (o.hook || 0) * Math.pow(x, 6))))), n = square(face, d);
      if (i) c = _hdAdd(c, _hdMul(d, step));
      line.push([c, d, n, _hdCross(n, d)]);
    }
    const base = part.pos.length / 3, s = o.shade;
    const paint = o.tint ? (x, u) => handLit(_hdMul(three(o.tint, Math.min(1, 0.15 + 0.35 * x + 0.45 * u)), s), 0.45) : (x, u) => { const v = s * (0.86 + 0.16 * u + 0.06 * x); return [v * 1.02, v, v * 0.92]; };
    line.forEach(([p], i) => _hdVert(part, p, paint(i / m, 0), 0, (i % 2) / VEIN));
    for (let i = 0; i < m; i++) {
      const [p, d, n, r] = line[i], w = hw * breadth((i + 0.5) / m), odd = i % 2, x = (i + 0.5) / m;
      for (const j of [1, -1]) {
        const out = part.pos.length / 3, few = !o.thorn && x > 0.42;
        // Of a lobe: its hinder corner, its end, its fore corner: [along from its foot, out, how light, how high]. It leans
        // on, so its end is only round if the corner behind stands further out than the one before.
        for (const [f, u, l, h] of o.thorn ? [[0.75, 1, 1, 0]] : few ? [[0.1, 0.8, 0.8, -0.06], [0.6, 0.96, 1.08, 0.04]] : [[0.04, 0.88, 0.8, -0.09], [0.48, 0.99, 1.1, 0.05], [0.95, 0.76, 0.95, -0.08]]) {
          const c = paint(x, u);
          _hdVert(part, _hdAdd(p, _hdAdd(_hdMul(d, step * f + K.slant * (o.thorn ? 2.2 : 1) * u * w), _hdAdd(_hdMul(r, j * u * w), _hdMul(n, ((o.lift || 0.1) * u * u + h) * w)))),
                  _hdMul(c, l), j * u, (odd ? 1 - f : f) / VEIN + 0.38 * u);
        }
        const a = base + i, z = a + 1;
        if (o.thorn) { if (j > 0) part.idx.push(a, z, out); else part.idx.push(a, out, z); }
        else if (few) { if (j > 0) part.idx.push(a, out + 1, out, a, z, out + 1); else part.idx.push(a, out, out + 1, a, out + 1, z); }
        else if (j > 0) part.idx.push(a, out + 1, out, a, out + 2, out + 1, a, z, out + 2);
        else part.idx.push(a, out, out + 1, a, out + 1, out + 2, a, out + 2, z);
      }
    }
  }

  // ── a frond ─────────────────────────────────────────────────────────────────
  // How long its side leaves are, of the longest, from its foot (0) to its tip.
  const outline = (k) => (k < 0.62 ? 0.1 + 0.9 * Math.pow(Math.sin(Math.PI / 2 * k / 0.62), 1.15) : Math.pow(Math.max(0, Math.cos(Math.PI / 2 * Math.pow((k - 0.62) / 0.38, 1.75))), 0.62));

  // From the crown at `at`, out toward `az`: `long` metres of stalk, `el0`
  // steep at its foot and `el1` at its end. how: '' green, 'gold' or 'rust'.
  function frond(B, at, az, long, el0, el1, how, q) {
    const F = T.frond, K = T.side, whole = B.whole(), rust = how === 'rust', pts = [at], steps = B.n(16, 5), sag = 1.5 + 0.5 * q();
    for (let i = 0; i < steps; i++) pts.push(_hdAdd(pts[i], _hdMul(handDir(az, el0 + (el1 - el0) * Math.pow((i + 0.5) / steps, sag)), long / steps)));
    const across = [-Math.sin(az), 0, Math.cos(az)], roll = 0.35 * (q() - 0.5), lit = 0.9 + 0.2 * q(), tint = how ? T[how] : null, tones = rust ? T.stalk.rust : T.stalk.live, thin = Math.min(1, long / 1.2);
    // Its face looks up and in toward the middle of the vase; it is turned a little about its stalk, more toward its end.
    const frame = (k) => { const p = handAlong(pts, k), n = _hdTurn(square(UP, p.dir), p.dir, roll * k), s = _hdTurn(square(across, p.dir), p.dir, roll * k); return [p.at, p.dir, n, s]; };
    if (!whole) {
      // From far off, and as its shadow: its outline alone.
      const part = tint ? B.pig : B.leaf, base = part.pos.length / 3, n = 5;
      for (let i = 0; i <= n; i++) { const k = i / n, [p, , up, s] = frame(F.bare + (1 - F.bare) * k), w = long * K.long * 0.92 * outline(Math.min(0.97, k)); for (const j of [-1, 1]) _hdVert(part, _hdAdd(p, _hdAdd(_hdMul(s, j * w), _hdMul(up, -0.12 * w))), tint ? handLit(C(tint[1]), 0.4) : [lit, lit, lit * 0.94], 9, 0); }
      for (let i = 0; i < n; i++) { const a = base + 2 * i; part.idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
      return;
    }
    handTube(B.pig, pts, (k) => thin * (F.thick[1] + (F.thick[0] - F.thick[1]) * Math.pow(1 - k, 1.25)), 5, (k) => handLit(_hdMul(three(tones, Math.min(1, k * 3.2)), lit), 0.2));
    for (let i = 0; i < F.pairs; i++) {
      const k = (i + 0.4) / F.pairs, size = long * K.long * outline(k);
      for (const j of [1, -1]) {
        const [p, d, n, s] = frame(F.bare + (1 - F.bare) * Math.min(0.998, k + (j > 0 ? 0.006 : 0))), r = q(), l = Math.max(0.006, size * (0.93 + 0.12 * q())), on = 0.16 + 0.2 * k + 0.5 * Math.pow(k, 9) - 0.3 * Math.pow(1 - k, 4) + 0.07 * Math.sin(i * 0.7 + j * 1.3 + sag * 9) + (rust ? 0.35 : 0.14) * (q() - 0.5);
        if (rust && q() < 0.06) continue;
        const d0 = _hdUnit(_hdAdd(_hdMul(s, j * Math.cos(on)), _hdAdd(_hdMul(d, Math.sin(on)), _hdMul(n, rust ? 0.3 + 0.8 * r : 0.02 + 0.22 * r))));
        sideLeaf(B, p, d0, _hdUnit(_hdAdd(_hdMul(n, 0.85), _hdMul(UP, 0.4 + 0.25 * r))), d, {
          long: l * (rust ? 0.9 : 1), wide: rust ? K.wide * 0.85 : K.wide, sweep: rust ? 1.5 * q() - 0.1 : 0.4 + 0.65 * r, fall: (rust ? 0.1 : 0.36) + 0.5 * q() + 0.3 * Math.pow(1 - k, 2), roll: rust ? 0.3 + 1.1 * r : 0, hook: rust ? 3.4 * q() - 0.7 : 0,
          shade: lit * (0.9 + 0.2 * r), tint: tint, thorn: rust, lift: rust ? 0.7 : 0.1 });
      }
    }
  }

  // ── the crown ───────────────────────────────────────────────────────────────
  // A dark stump wrapped in papery scales, last year's stalks cut off round it.
  function crown(B, q) {
    const K = T.crown, whole = B.whole();
    handLathe(B.pig, [0, -0.01, 0], UP, [[0, K.r * 1.08], [K.tall * 0.8, K.r], [K.tall * 1.2, K.r * 0.7], [K.tall * 1.4, 0.004]], B.n(9, 5), (k, a) => handLit(_hdMul(C(K.dark), 0.7 + 0.25 * Math.sin(a * 7)), 0.1));
    if (!whole) return;
    // The lowest scales lie out over the ground, the next lean, the inmost stand among the stalks.
    for (let i = 0; i < 110; i++) {
      const az = i * 2.39996, k = i / 110, low = k < 0.4, r = K.r * (low ? 1.12 : 1.15 - 0.95 * (k - 0.4)), at = [Math.cos(az) * r, low ? 0.001 + 0.016 * q() : K.tall * (0.35 + 1.1 * (k - 0.4)), Math.sin(az) * r], d = handDir(az + 1.5 * (q() - 0.5), low ? -0.05 + 0.75 * q() : 1.3 - 0.7 * q() * q()), tone = three(K.scale, q());
      handKite(B.pig, at, d, _hdUnit(_hdAdd([-Math.sin(az), 0, Math.cos(az)], [0.6 * (q() - 0.5), 0.6 * (q() - 0.5), 0.6 * (q() - 0.5)])), 0.014 + 0.02 * q(), 0.011 + 0.009 * q(), 0.5, handLit(_hdMul(tone, 0.5 + 0.3 * q()), 0.5), handLit(_hdMul(tone, 0.75 + 0.2 * q()), 0.6));
    }
    for (let i = 0; i < 7; i++) { const az = i * 0.9 + q(), at = [Math.cos(az) * K.r, 0.004, Math.sin(az) * K.r]; handTube(B.pig, [at, _hdAdd(at, _hdMul(handDir(az, 0.35 + 0.5 * q()), 0.018 + 0.02 * q()))], 0.0034, 6, handLit(_hdMul(C(K.dark), 1.1 + 0.8 * q()), 0.1), 0.2); }
  }

  // ── coming up ───────────────────────────────────────────────────────────────
  // One crook: `tall` metres of stalk from `at`, leaning out toward `az`, then a
  // coil `r` in radius and `turns` round, rolled back toward the middle. Pairs
  // of small side leaves up the stalk, still curled, the longest under the coil
  // (`side`); the rolled ones on the coil's flank, lying in toward its middle.
  function crook(B, at, az, el, tall, r, turns, thick, side, q) {
    const whole = B.whole(), out = [Math.cos(az), 0, Math.sin(az)], across = [-Math.sin(az), 0, Math.cos(az)], pts = [at], way = (a) => _hdAdd(_hdMul(out, Math.cos(a)), [0, Math.sin(a), 0]), n0 = B.n(5, 2), n1 = B.n(Math.round(13 * turns), 5), wad = T.wad.map(C);
    for (let i = 0; i < n0; i++) pts.push(_hdAdd(pts[pts.length - 1], _hdMul(way(el + 0.12 * i / n0), tall / n0)));
    let a = el + 0.12;
    const turn = 6.2832 * turns, radius = (k) => r * (1 - 0.8 * Math.pow(k, 0.8)), start = pts.length - 1, coil = [];
    for (let i = 0; i < n1; i++) { const k = (i + 0.5) / n1, da = turn / n1; a += da / 2; pts.push(_hdAdd(pts[pts.length - 1], _hdMul(way(a), radius(k) * da))); a += da / 2; coil.push([pts[pts.length - 1], a, radius(k), k]); }
    const last = pts.length - 1, fat = (i) => (i <= start ? 1 - 0.18 * i / start : 0.82 * (1 - 0.72 * Math.pow((i - start) / (last - start), 0.8)));
    handTube(B.pig, pts, (k) => thick * fat(k * last), B.n(7, 3), (k) => handLit(three(T.stalk.coil, Math.min(1, k * 1.2)), 0.25), 0.6);
    if (!whole) { const [p, , rr] = coil[Math.floor(n1 / 3)]; handSliver(B.pig, _hdAdd(p, [0, -rr, 0]), UP, across, rr * 1.5, rr * 1.6, 1, handLit(wad[0], 0.4), handLit(wad[1], 0.4)); return; }
    // Its back has a pale bloom.
    const dull = handLit(C(T.stalk.bloom), 0.2), back = [];
    for (let i = 0; i <= start + Math.floor(n1 * 0.45); i++) { const d = _hdUnit(_hdSub(pts[Math.min(last, i + 1)], pts[Math.max(0, i - 1)])), h = _hdUnit(_hdCross(d, across)), n = _hdMul(h, _hdDot(h, out) >= 0 || i > start ? 1 : -1); back.push([_hdAdd(pts[i], _hdMul(i > start ? _hdMul(way(coil[i - start - 1][1] - 1.5708), 1) : n, thick * fat(i) * 1.02)), thick * fat(i)]); }
    const b0 = B.pig.pos.length / 3;
    for (const [p, w] of back) for (const j of [-1, 1]) _hdVert(B.pig, _hdAdd(p, _hdMul(across, j * w * 0.42)), dull, 9, 0);
    for (let i = 0; i < back.length - 1; i++) { const e = b0 + 2 * i; B.pig.idx.push(e, e + 2, e + 1, e + 1, e + 2, e + 3); }
    // Up the stalk.
    const line = pts.slice(0, start + 1), many = side ? Math.round(tall / 0.021) : 0;
    for (let i = 0; i < many; i++) {
      const k = 0.16 + 0.84 * (i + 0.5) / many, l = side * (0.16 + 0.84 * Math.pow(k, 1.5));
      for (const j of [1, -1]) {
        const p = handAlong(line, Math.min(0.999, k + (j > 0 ? 0.01 : 0))), n = _hdUnit(_hdAdd(_hdMul(out, -1), [0, 0.2, 0])), r2 = q();
        sideLeaf(B, _hdAdd(p.at, _hdMul(across, j * thick * 0.7)), _hdUnit(_hdAdd(_hdMul(across, j), _hdAdd(_hdMul(p.dir, 0.25 + 0.5 * r2), _hdMul(n, 0.35)))), n, p.dir, { long: l * (0.85 + 0.3 * q()), wide: 0.34, least: 4, pitch: 0.0072, sweep: 0.5 * r2, fall: 0.35 * q(), roll: 0.9 + 0.9 * q(), shade: 0.9 + 0.2 * r2, tint: T.young, lift: 0.25 });
      }
    }
    // On the coil's flanks, lying in from its rim.
    for (let i = 0; i < coil.length; i += 1) {
      const [p, h, rr, k] = coil[i], inn = way(h + 1.5708), on = way(h);
      if (k > 0.85) break;
      for (const j of [1, -1]) sideLeaf(B, _hdAdd(p, _hdMul(across, j * thick * fat(start + i) * 0.75)), _hdUnit(_hdAdd(inn, _hdAdd(_hdMul(across, j * (0.32 + 0.2 * q())), _hdMul(on, 0.35)))), _hdMul(across, j), on, { long: rr * (1.0 + 0.2 * q()), wide: 0.42, least: 4, sweep: 0.5, fall: 0, roll: -0.35, shade: 1, tint: q() < 0.5 ? T.wad.concat([T.young[1]]) : [T.wad[0], T.young[1], T.wad[1]], lift: 0.3 });
    }
  }

  // ── what stands through the winter ──────────────────────────────────────────
  // A fertile frond: a stiff dark plume, its side leaves rolled to strings of
  // beads that stand up close to its stalk.
  function plume(B, at, az, el, long, q) {
    const K = T.plume, whole = B.whole(), pts = handPath(at, handDir(az, el), handDir(az, el - 0.25), long, B.n(7, 2), 1), across = [-Math.sin(az), 0, Math.cos(az)], tone = 0.85 + 0.3 * q();
    handTube(B.pig, pts, (k) => 0.0032 - 0.0018 * k, B.n(5, 3), (k) => handLit(_hdMul(three(K.dark, 0.35 + 0.3 * k), tone), 0.1));
    if (!whole) { const p = handAlong(pts, 0.42); handKite(B.pig, p.at, p.dir, across, long * 0.6, 0.06, 0.6, handLit(C(K.dark[1]), 0.1), handLit(C(K.dark[1]), 0.1)); return; }
    for (let i = 0; i < K.rows; i++) for (const j of [1, -1]) {
      const k = (i + 0.5 + (j > 0 ? 0.3 : 0)) / (K.rows + 1), p = handAlong(pts, 0.34 + 0.65 * k), l = long * 0.105 * Math.pow(Math.sin(Math.PI * (0.1 + 0.82 * k)), 0.7) * (0.85 + 0.3 * q()), n = square(UP, p.dir);
      const d = _hdUnit(_hdAdd(_hdMul(across, j * 0.62), _hdAdd(p.dir, _hdMul(n, 0.25 * (q() - 0.2))))), string = handPath(p.at, d, _hdUnit(_hdAdd(p.dir, _hdMul(across, j * 0.12))), l, 5, 1);
      handTube(B.pig, string, (x) => 0.0019 + 0.0007 * Math.sin(x * 15.7 + i), 3, (x) => handLit(_hdMul(three(K.dark, 0.25 + 0.6 * ((x * 5) % 1)), tone * (0.8 + 0.35 * q())), 0.08), 0.8);
    }
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  // By the season: what stands, and how much of it has turned.
  const STAGES = {
    leaf:  { fronds: 1 },
    coil:  { coils: [6, 5], tall: [0.045, 0.09], el: [1.0, 1.3] },
    crook: { coils: [7, 6], tall: [0.12, 0.44], el: [1.16, 1.42], side: 0.062 },
    rust:  { fronds: 0.9, turned: 0.7, plumes: 1 },
    dry:   { plumes: 1, fallen: 4 },
  };

  function build(B, o) {
    const F = T.frond, rnd = o.rnd, H = o.H, W = o.W, v = o.v ? 1 : 0, whole = B.whole(), S = STAGES[o.stage] || STAGES.leaf, spin = rnd() * 6.283, small = Math.min(1, H / 1.4), K = T.crown;
    const rim = (az, r, y) => [Math.cos(az) * r, y, Math.sin(az) * r];
    crown(B, own(rnd));
    if (S.fronds) for (let i = 0, n = Math.round(F.many[v] * S.fronds); i < n; i++) {
      const q = own(rnd), az = spin + (i + 0.35 * (q() - 0.5)) * 6.2832 / n, flat = (i * 0.618 + 0.3) % 1, how = S.turned ? (flat < S.turned ? 'rust' : 'gold') : '', low = how === 'rust' ? 0.35 : 0;
      const long = H * (F.long[0] + (F.long[1] - F.long[0]) * q()) * (how === 'rust' ? 0.95 : 1), el0 = F.foot[0] - F.foot[1] * q() - low * 0.3, el1 = F.end[0] + (F.end[1] - F.end[0]) * flat - low;
      // No wider than the plant: a frond that would reach past it stands steeper.
      let up = 0, reach = 9;
      const far = (e) => { let x = 0; for (let j = 0; j < 12; j++) x += Math.cos(el0 + up * 0.4 + (e + up - el0 - up * 0.4) * Math.pow((j + 0.5) / 12, 1.75)) * long / 12; return x; };
      while (up < 1.2 && (reach = far(el1)) > W * 0.52) up += 0.05;
      frond(B, rim(az, K.r * 0.62, K.tall * 0.8), az, long, Math.min(1.53, el0 + up * 0.4), el1 + up, how, q);
    }
    if (S.coils) for (let i = 0, n = S.coils[v]; i < n; i++) {
      const q = own(rnd), az = spin + (i + 0.3 * (q() - 0.5)) * 6.2832 / n, k = (i * 0.618 + 0.15) % 1, tall = small * (S.tall[0] + (S.tall[1] - S.tall[0]) * k);
      crook(B, rim(az, K.r * 0.6, K.tall * 0.75), az, S.el[0] + (S.el[1] - S.el[0]) * (0.7 * k + 0.3 * q()), tall, small * (S.side ? 0.031 + 0.007 * q() : 0.023 + 0.005 * q()), S.side ? 1.55 : 1.3, S.side ? 0.0056 : 0.0052, S.side ? S.side * (0.55 + 0.6 * k) * small : 0, q);
    }
    if (S.plumes) for (let i = 0; i < T.plume.many[v]; i++) {
      const q = own(rnd), az = spin + 1 + i * 2.39996, P = T.plume;
      plume(B, rim(az, K.r * 0.3, K.tall * 0.9), az, 1.42 - 0.16 * q(), Math.min(H * 0.4, small * (P.long[0] + (P.long[1] - P.long[0]) * q())), q);
    }
    // Last year's fronds, down: bare tan stalks with a few rags on them.
    if (S.fallen) for (let i = 0; i < S.fallen; i++) {
      const q = own(rnd), az = spin + 0.5 + i * 2.1 + 0.8 * q(), long = Math.min(W * 0.5, H * (0.2 + 0.3 * q())), pts = handPath(rim(az, K.r * 0.8, K.tall * 0.4), handDir(az, 0.2 + 0.5 * q()), handDir(az + 1.4 * (q() - 0.5), -0.3), long, B.n(7, 3), 0.6), across = [-Math.sin(az), 0, Math.cos(az)];
      for (const p of pts) p[1] = Math.max(0.008, p[1]);
      handTube(B.pig, pts, (k) => 0.0042 - 0.0026 * k, B.n(5, 3), handLit(_hdMul(three(T.stalk.rust, 0.2 + 0.4 * q()), 0.8), 0.15));
      if (whole) for (let j = 0; j < 14; j++) { const p = handAlong(pts, 0.35 + 0.045 * j), side = j % 2 ? 1 : -1; sideLeaf(B, p.at, _hdUnit(_hdAdd(_hdMul(across, side), _hdAdd(_hdMul(p.dir, 0.5), [0, 0.35 * q(), 0]))), UP, p.dir, { long: 0.05 + 0.05 * q(), wide: 0.13, sweep: 0.9 * q(), fall: 0.6, roll: 0.5 * q(), shade: 0.6 + 0.3 * q(), tint: T.rust, thorn: true, lift: 0.5 }); }
    }
  }

  // No months are recorded for it: what the season says is all there is to go by.
  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    if (diedBack(p, month)) return 'dry';
    const s = p.season || {};
    if (s.t != null && s.up != null && s.up < 0.8) return s.up < 0.3 ? 'coil' : 'crook';
    return s.t != null && s.up == null ? 'rust' : 'leaf';
  }

  for (const key in KINDS) HAND_MODELS[key] = {
    key: key, variants: 2, leaf: KINDS[key].green, under: KINDS[key].under, flowerless: true,
    stage: stage, build(B, o) { T = KINDS[key]; build(B, o); } };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS, sideLeaf, frond, crook, plume, crown, name: 'ostrichfern' };
})();
