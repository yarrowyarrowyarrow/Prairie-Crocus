// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Bog Cranberry, made by hand (V4.79, F369) ───────────────────────────
// A mat a few centimetres deep: some two hundred short shoots crowded with
// small leathery leaves, and long threads running over and through them. Out of
// some shoots' ends stand thin red stalks with a flower nodding on each, four
// pink petals swept back off a gold beak; then berries as large as a leaf is
// long, let down to the ground. It keeps its leaves all winter.
// Every number is a row of `KINDS`, in metres where it is a length.
//
// What each photograph (iNaturalist, by id) gave:
//   697503146  two flowers from the side, both from one shoot's end: petals
//              half as wide again as the beak, white-pink, deep pink where they
//              fold; a maroon collar, brown-gold anthers as long again, the pale
//              style beyond; stalks four petals tall with two small bracts
//              half-way.
//   67645158   a mat from above, seventeen flowers in it: the petals curling in
//              to a lantern; a petal longer than a leaf; olive leaves, one in
//              eight orange-bronze.
//   8289105    one thread close to: a leaf every seven to ten tenths of its own
//              length, blunt, lifted off the thread, a white band beneath
//              between green edges rolled under. A leaf here has no edge of its
//              own beneath, so its underside is the mean of the two, a pale
//              grey-green: all white, the mat looked frosted across a yard.
//   345784030  berries dark red, one hard white glint on each, a four-pointed
//              scar; two leaves across; leaves edged bronze.
//   352545465  a berry a leaf and a half across on a stalk as long again, ice
//              about it, the leaves a dull dark grey-green, none of some twenty
//              bronze. The brief has them bronze in the cold: one in five is.
//   475351     a mat from above, red threads crossing every leaf or two. Two
//              plants grow in it: the round pale leaves are not this one's.
//   288716705  flowers from the side, standing 3 to 5 cm over the moss.
//
// Estimated, no photograph showing it: how many shoots a plant has, the mat's
// depth, its berries while green, and how bronze it goes by midwinter.
//
// Triangles (V4.79): a leaf is eight, or four where it lies low; a flower 160,
// a berry 150. In flower a plant is 58,000, two thirds of it leaves.

(function () {
  const KINDS = {
    'vaccinium oxycoccos': {
      skin: 'glossy', green: '#506c2b', under: ['#aebfa6', 0.85], cold: { fruit: '#4d6229', rest: '#4d6046' },
      thread: ['#5f3a2a', '#a04a44'], thick: 0.0004,
      // A leaf (m), its width a share of its length; how a bronze one is tinted.
      leaf: { long: 0.0084, wide: 0.42, bronze: [1.6, 0.74, 0.62], young: [1.4, 1.22, 0.8] },
      // A flower (m): a petal, the way it turns (radians from straight ahead: at its foot, at its tip), the beak.
      flower: { petal: 0.0084, wide: 0.004, turn: [1.15, 3.5], mouth: 0.0011, beak: 0.0065, white: '#fcdcea', pink: '#ee8db6', fold: '#dc2f62', collar: '#5e1532', anther: ['#8a4c14', '#d08e30'], style: '#e6bfa6', stalk: ['#a8383f', '#e27186'], rise: [0.020, 0.036] },
      berry: { r: 0.0056, skin: ['#7a1c22', '#4e0e15'], pale: '#cf7760', green: '#a9b65c', scar: '#2e0d10', glint: '#ffe3e0' },
      // Short shoots, turned up at the end and crowded with leaves; long threads run
      // over and through them, their leaves further apart: how many, how long, how many leaves.
      grow: { shoots: [216, 200], short: [0.034, 0.062], crowd: 25, threads: [46, 40], long: [0.13, 0.21], leaves: 24, flowering: 0.2 },
    },
  };
  let T = KINDS['vaccinium oxycoccos'];           // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's

  // ── the leaf ────────────────────────────────────────────────────────────────
  // Narrow, leathery, its edges rolled under: from `at` along `d`, its face
  // toward `up`. Eight triangles; four where it lies low (`plain`), or two.
  function leaf(B, at, d, up, len, tint, plain) {
    const side = _hdUnit(_hdCross(up, d)), n = _hdCross(d, side), P = B.leaf, half = 0.5 * len * T.leaf.wide, i = P.pos.length / 3;
    if (!B.whole()) { handKite(P, at, d, _hdMul(side, -1), len * 1.5, half * 5, 0.45, tint, tint); return; }
    const put = (x, w, h, m) => { const p = _hdAdd(at, _hdAdd(_hdMul(d, x * len), _hdAdd(_hdMul(side, w * half), _hdMul(n, h * half)))); p[1] = Math.max(0.0008, p[1]); _hdVert(P, p, [tint[0] * m, tint[1] * m, tint[2] * m], w, 0.4615 + 0.38 * Math.abs(w)); };
    put(0, 0, 0, 0.9);
    const rows = plain ? [[0.42, 1]] : [[0.26, 0.9], [0.72, 0.9]], n0 = rows.length;
    for (const [x, w] of rows) { put(x, -w, -0.3, 1.05); put(x, 0, 0.12, 0.92); put(x, w, -0.3, 1.05); }
    put(1, 0, -0.1, 1.1);
    P.idx.push(i, i + 1, i + 2, i, i + 2, i + 3);
    if (n0 > 1) P.idx.push(i + 1, i + 4, i + 2, i + 2, i + 4, i + 5, i + 2, i + 5, i + 3, i + 3, i + 5, i + 6);
    const e = i + 3 * n0 - 2, t = i + 3 * n0 + 1;
    P.idx.push(e, t, e + 1, e + 1, t, e + 2);
  }

  // ── the flower ──────────────────────────────────────────────────────────────
  // At `o`, facing `ax` (away from its stalk): four petals swept right back over
  // it to a lantern, and out of their middle a maroon collar, eight long gold
  // anthers and the pale style beyond them.
  function flower(B, o, ax, q) {
    const F = T.flower, P = B.pig, s = 0.9 + 0.2 * q(), spin = q() * 6.283, blush = q(), W = C(F.white), K = C(F.pink), whole = B.whole();
    for (let j = 0; j < 4; j++) {
      const f = handRing(ax, spin + j * 1.5708 + 0.25 * (q() - 0.5), 1.5708), a0 = F.turn[0], a1 = F.turn[0] + (F.turn[1] - F.turn[0]) * (0.86 + 0.24 * q());
      const t0 = _hdUnit(_hdAdd(_hdMul(ax, Math.cos(a0)), _hdMul(f.r, Math.sin(a0)))), n0 = _hdUnit(_hdSub(_hdMul(ax, Math.sin(a0)), _hdMul(f.r, Math.cos(a0))));
      handSheet(P, _hdAdd(o, _hdMul(f.r, F.mouth * s)), t0, n0, { len: F.petal * s * (0.92 + 0.16 * q()), wid: F.wide * s * B.n(1, 1.5), rows: B.n(5, 2), cols: B.n(2, 1), profile: (x) => (x < 0.45 ? 0.62 + 0.38 * Math.sin(Math.PI / 2 * x / 0.45) : 0.16 + 0.84 * Math.pow(Math.cos(Math.PI / 2 * (x - 0.45) / 0.6), 0.75)), bend: (x) => (a0 - a1) * (1 - Math.pow(1 - x, 2.2)), cup: -0.45, twist: 0.25 * (q() - 0.5),
        col: (x, u) => handLit(x < 0.12 ? handMix(C(F.fold), K, 0.25) : handMix(W, K, Math.max(0, 0.85 - 1.5 * x) + 0.35 * blush + (u ? 0 : 0.12)), 0.75) });
    }
    const L = F.beak * s, at = (h) => _hdAdd(o, _hdMul(ax, h * L));
    if (!whole) { handSliver(P, at(0), ax, _hdPerp(ax), L * 1.1, L * 0.4, 0, handLit(C(F.collar), 0.2), handLit(C(F.anther[1]), 0.3)); return; }
    handLathe(P, at(-0.12), ax, [[0, 0.0012 * s], [L * 0.28, 0.00145 * s], [L * 0.5, 0.0011 * s], [L * 0.85, 0.0006 * s]], 6, (k) => handLit(k < 0.6 ? C(F.collar) : C(F.anther[0]), 0.2));
    for (let j = 0; j < 8; j++) { const f = handRing(ax, spin + j * 0.7854, 0.04 + 0.16 * q()), b = _hdAdd(at(0.24), _hdMul(f.r, 0.00115 * s)); handKite(P, b, _hdUnit(_hdSub(f.t, _hdMul(f.r, 0.16))), _hdCross(ax, f.r), L * (0.68 + 0.14 * q()), 0.0008 * s, 0.55, handLit(C(F.anther[0]), 0.3), handLit(C(F.anther[1]), 0.4)); }
    handTube(P, [at(0.8), at(1.32)], 0.00022 * s, 3, handLit(C(F.style), 0.3));
  }

  // A bud: a pink egg drawn to a point.
  function bud(B, o, ax, q) {
    const F = T.flower, l = 0.0066 * (0.7 + 0.4 * q());
    handLathe(B.pig, o, ax, [[0, l * 0.14], [l * 0.3, l * 0.26], [l * 0.7, l * 0.17], [l, 0]], B.n(6, 3), (k) => handLit(handMix(C(F.fold), C(F.pink), 0.35 + 0.65 * k), 0.5));
  }

  // ── the berry ───────────────────────────────────────────────────────────────
  // Lying at `o` (its middle), its scar toward `ax`: dark red and shining, or
  // part of it still pale; `size` of what it will be.
  function berry(B, o, ax, size, ripe, q) {
    const K = T.berry, r = K.r * size, whole = B.whole(), sun = _hdUnit([0.35, 0.86, 0.36]), side = _hdPerp(ax), other = _hdCross(ax, side), skin = handMix(C(K.skin[0]), C(K.skin[1]), 0.8 * q()), pale = C(ripe > 0 ? K.pale : K.green), blotch = q() * 6.283;
    const egg = handEgg(r * 2.05, r * (whole ? 1 : 1.25), whole ? 7 : 3, 1, 0.5).map(([a, b]) => [a - r, b]);
    handLathe(B.pig, o, ax, egg, whole ? 10 : 5, (k, an) => { const n = _hdAdd(_hdMul(ax, -Math.cos(Math.PI * k)), _hdMul(_hdAdd(_hdMul(side, Math.cos(an)), _hdMul(other, Math.sin(an))), Math.sin(Math.PI * k))), up = Math.max(0, _hdDot(n, sun)), c = handMix(skin, pale, ripe >= 1 ? 0 : (1 - ripe) * (0.5 + 0.5 * Math.cos(an - blotch))); return handLit(_hdMul(c, 0.7 + 0.75 * up * up), 0.12); });
    if (!whole) return;
    // The window of sky on it, and its scar.
        handStar(B.pig, _hdAdd(o, _hdMul(sun, r * 1.035)), sun, q() * 6.283, 5, [r * 0.17, -r * 0.012], null, handLit(C(K.glint), 0.2), handLit(handMix(C(K.glint), skin, 0.75), 0.2), 0.3);
    if (size > 0.7) handStar(B.pig, _hdAdd(o, _hdMul(ax, r * 1.0)), ax, q() * 6.283, 4, [r * 0.27, r * 0.03], [r * 0.12, r * 0.03], handLit(C(K.scar), 0.1), handLit(C(K.scar), 0.1), 0);
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  // By stage: the share of its flowering shoots in flower, in bud and in berry;
  // how large and ripe its berries are; how many leaves are bronze.
  const STAGES = {
    leaf:   { bronze: 0.16, young: 0.12 },
    flower: { open: 0.82, buds: 0.18, bronze: 0.13, young: 0.24 },
    late:   { open: 0.4, berries: 0.35, size: 0.45, ripe: -1, bronze: 0.1, young: 0.2 },
    green:  { berries: 0.45, size: 0.7, ripe: -1, bronze: 0.08 },
    fruit:  { berries: 0.6, size: 1, ripe: 0.75, bronze: 0.16 },
    rest:   { berries: 0.2, size: 0.96, ripe: 1, bronze: 0.2 },
  };

  function build(B, o) {
    const G = T.grow, L = T.leaf, rnd = o.rnd, W = o.W, whole = B.whole(), S = STAGES[o.stage] || STAGES.leaf, unit = Math.min(1.3, Math.max(0.6, W / 0.45)), v = o.v ? 1 : 0;
    const red = (k) => handLit(handMix(C(T.thread[0]), C(T.thread[1]), k), 0.12);
    // A stem whose end stands at `az`, `rr` out from the middle, lying along the
    // ground to there and turning up by `up`; its leaves from `from` on.
    const stem = (q, az, rr, long, up, n, from, plain) => {
      const h = az + (q() - 0.5) * (long > 0.1 ? 2.2 : 3.2), wig = q() * 6.283, amp = long * (0.02 + 0.05 * q()), m = whole ? (long > 0.1 ? 11 : 5) : 2;
      const raw = handPath([0, 0.002 + 0.006 * q(), 0], handDir(h + (q() - 0.5) * (long > 0.1 ? 1.2 : 1.8), 0.05), handDir(h, up), long, m, 2.2), e = raw[raw.length - 1];
      const pts = raw.map((p, i) => { const w = amp * Math.sin(wig + i * 0.85) * (1 - i / m); return [p[0] + Math.cos(az) * rr - e[0] - Math.sin(h) * w, p[1] + (i ? 0.0015 * Math.sin(wig + i * 1.2) + 0.0015 : 0), p[2] + Math.sin(az) * rr - e[2] + Math.cos(h) * w]; });
      handTube(B.pig, pts, (k) => T.thick * B.n(1, 1.6) * (1.15 - 0.4 * k), 3, (k) => red(k * k));
      for (let j = 0; j < n; j++) {
        const k = from + (1 - from) * (j + 0.6 * q()) / n, p = handAlong(pts, k), s = j % 2 ? 1 : -1, sd = _hdUnit(_hdCross([0, 1, 0], [p.dir[0] + 1e-4, 0, p.dir[2]]));
        const d = _hdUnit(_hdAdd(_hdMul(p.dir, 0.15 + 0.8 * q()), _hdAdd(_hdMul(sd, s * (0.3 + 0.9 * q())), [0, 0.05 + 0.65 * q() * q(), 0]))), face = _hdUnit(_hdAdd([0, 1, 0], _hdAdd(_hdMul(sd, 1.1 * (q() - 0.5)), _hdMul(d, -0.3 * q())))), b = q(), f = 0.66 + 0.5 * q();
        const m2 = b < S.bronze ? L.bronze : k > 0.8 && b > 1 - 3 * (S.young || 0) ? L.young : [1, 1, 1];
        leaf(B, p.at, d, face, unit * L.long * (0.72 + 0.5 * q()) * (k > 0.93 ? 0.72 : 1), [f * m2[0], f * m2[1], f * m2[2]], plain || k < 0.62);
      }
      return { tip: handAlong(pts, 1).at, h: h };
    };
    // In a sunflower's order, so the mat has no hole.
    const N = whole ? G.shoots[v] : 88, R = whole ? G.threads[v] : 12, long = (q, l) => unit * (l[0] + (l[1] - l[0]) * q());
    for (let i = 0; i < N; i++) {
      const q = own(rnd), at = stem(q, i * 2.39996 + 0.5 * q(), W * 0.47 * Math.sqrt((i + 0.5) / N), long(q, G.short), 0.25 + 1.05 * q(), whole ? G.crowd : 9, 0.12, false);
      if (q() < G.flowering * (whole ? 1 : 1.3)) carry(B, at.tip, at.h, S, q);
    }
    for (let i = 0; i < R; i++) { const q = own(rnd); stem(q, i * 2.39996 + 1 + 0.6 * q(), W * (0.18 + 0.31 * q()), long(q, G.long), 0.1 + 0.3 * q(), whole ? G.leaves : 8, 0.05, true); }
  }

  // What a shoot's end carries: one to three red stalks, bent over at the top,
  // a flower or a bud on each; or a berry, let down to the ground on its thread.
  function carry(B, tip, h, S, q) {
    const F = T.flower, whole = B.whole();
    for (let j = 0, many = 1 + Math.floor(q() * 2.4); j < many; j++) {
      const r = q(), open = r < (S.open || 0), shut = !open && r < (S.open || 0) + (S.buds || 0), a = h + (q() - 0.5) * 5;
      if (open || shut) {
        const line = handPath(tip, handDir(a, 1.3), handDir(a, 1.15), F.rise[0] + (F.rise[1] - F.rise[0]) * q(), B.n(3, 1), 1), top = line[line.length - 1], ax = handDir(a + (q() - 0.5), -0.15 - 1.0 * q()), over = _hdAdd(top, _hdAdd(_hdMul(handDir(a, 0.6), 0.002), _hdMul(ax, 0.0008)));
        line.push(over); handTube(B.pig, line, (k) => 0.00042 - 0.00008 * k, 3, (k) => handLit(handMix(C(F.stalk[0]), C(F.stalk[1]), k), 0.3));
        if (whole) for (const s of [1, -1]) { const m = handAlong(line, 0.45), g = handRing(m.dir, a + s * 1.5708, 0.6); handKite(B.pig, m.at, g.t, _hdCross(g.t, g.r), 0.0022, 0.0009, 0.5, handLit(C(F.stalk[1]), 0.3), handLit(C(F.stalk[0]), 0.3)); }
        if (open) flower(B, _hdAdd(over, _hdMul(ax, 0.0012)), ax, q); else bud(B, over, ax, q);
      } else if (S.berries && r > 1 - S.berries) {
        if (!whole && j) continue;
        const size = S.size * (0.82 + 0.3 * q()), rad = T.berry.r * size, far = 0.014 + 0.02 * q(), end = [tip[0] + Math.cos(a) * far, rad * 1.3, tip[2] + Math.sin(a) * far], ax = handDir(a + (q() - 0.5) * 1.5, -0.35 + 0.9 * q()), foot = _hdSub(end, _hdMul(ax, rad));
        foot[1] = Math.max(0.001, foot[1]);
        handTube(B.pig, [tip, _hdAdd(_hdLerp(tip, foot, 0.4), [0, 0.006, 0]), foot], 0.0003, 3, handLit(C(T.thread[0]), 0.2));
        berry(B, end, ax, size, S.ripe < 0 ? -1 : S.ripe >= 1 || q() < S.ripe ? 1 : 0.45 + 0.45 * q(), q);
      }
    }
  }

  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    const k = handPhase(month, p.bloom_start, p.bloom_end), months = (p.bloom_end - p.bloom_start + 12) % 12, f = p.fruit_start ? handPhase(month, p.fruit_start, p.fruit_end) : k - 2;
    if (k >= 0 && k <= 1) return k > 0.99 && months ? 'late' : 'flower';
    if (f >= 0 && f <= 1) return 'fruit';
    if (k > 1 && f < 0 && f > -3) return 'green';
    return k < 0 && k >= -2 ? 'leaf' : 'rest';
  }

  for (const key in KINDS) HAND_MODELS[key] = {
    key: key, variants: 2, leaf: KINDS[key].green, leafAt: KINDS[key].cold, skin: KINDS[key].skin, under: KINDS[key].under,
    stage: stage, build(B, o) { T = KINDS[key]; build(B, o); } };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS, leaf, flower, bud, berry, name: 'cranberry' };
})();
