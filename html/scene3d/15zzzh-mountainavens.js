// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The mountain avens, made by hand (V5.15, F501) ──────────────────────────
// A mat of short leafy tufts on woody stems that lie on the ground, over a floor
// of its own dead leaves; out of some tufts a stalk with one flower, then a head
// of styles wound together, then a ball of silver feathers. It keeps its leaves
// all winter. Every number that tells the two apart is a row of `KINDS`, in
// metres where it is a length: a third of the genus would be a row.
//
// What each photograph (iNaturalist, by id) gave. *Dryas drummondii*, yellow:
//   39572      with a bar of 5 mm in it: a leaf's blade 14 to 18 mm long and 5.5 to 7
//              wide, broadest above its middle, a wedge at its foot, round at its
//              end, nine or ten round scallops a side with a sunk vein to each
//              notch, on a tan stalk; the flower hung from a hook of white wool, its
//              cup 8 mm wide, olive with wine edges and bristling with dark red
//              hairs, its yellow petals 6 mm out of it.
//   138256677  the same cup from the side: eight or so pointed lobes, black-red
//              hairs a millimetre long.
//   288095942  into a flower: lapped petals, their ends turned out, a ring of
//              orange-gold anthers on a dark throat; about a centimetre across.
//   289827437  the edge of a mat in flower: leaves standing in tufts, the young
//              frosted grey, some showing white backs; brown litter below them.
//   146602814  the wound heads, two dozen in a small half square metre: the cup turned
//              up, its petals shrivelled orange, and out of it a horn 22 to 26 mm
//              long, mauve striped with cream, bent over level, all to one side.
//   86040437, 148633302  the balls of feathers, 5 to 6 cm across, cream, one can see
//              through them; thin straw stalks four to seven leaves tall.
//   376026923  the mat out of season: the ground wholly covered, the leaves russet,
//              olive and grey-brown, one in seven or so turned over, silver-white,
//              and last year's stalks standing in it.
// *Dryas hookeriana*, white:
//   218692849, 218350441  the flower: eight petals (seven to nine), round, nearly as
//              broad as long, lapped, yellow at the foot; sixty or more gold
//              stamens over the middle two fifths of it, green-gold styles.
//   410896613, 87628477, 90879314  the mat: a flower is twice a leaf's length;
//              leaves dark, broadest below their middle, deeply scalloped, rolled
//              under at the edge; the mat is open, grey-brown dead leaves and
//              red-brown stems between its tufts; a bud is a red-brown hairy egg.
//   143234421  a wound head: a loose yellow-green flame 22 mm tall on a red-brown cup.
//   175410676  the same going pink and cream; leaves with white backs.
//   95123033   the ball, 4 cm across, dense and white; a third of the leaves, the
//              older, yellow, orange and red-brown, those at the stems' ends green.
//
// Estimated, no photograph showing it: how many tufts a plant has and how deep the
// mat is; how many of them flower (the catalogue says four stems, and the
// photographs show three to seven times that on as much ground: here about
// twenty); every month's share of buds, heads and balls; and the white one's
// winter, which is taken from the yellow's. The catalogue's 3 cm is the white
// one's flower: the yellow's is half that.

(function () {
  const KINDS = {
    'dryas drummondii': {
      green: '#5d7149', under: ['#b0b5ab', 0.88], cold: { leaf: '#666d4c', dry: '#666a49', rest: '#6b5c50' },
      // A leaf's blade (m), its width a share of its length, its stalk, how its half width runs from foot to tip, how many
      // scallops a side and how deep, how far its tip hangs and its halves rise [least, more], and how it leans out of its tuft: young, old.
      leaf: { long: 0.0265, wide: 0.45, stalk: 0.0115, out: [0.12, 0.4, 0.63, 0.8, 0.91, 0.98, 1, 0.97, 0.87, 0.64, 0.3], lobes: 7, bite: 0.13,
              droop: [0.12, 0.5], fold: [-0.12, 0.62], lean: [0.3, 1.32], stem: ['#a37b55', '#8f9a58'] },
      // By stage, a share and a colour, from the youngest leaf of a tuft to the oldest.
      leaves: {
        leaf: [[0.24, '#7a8668'], [0.32, '#677049'], [0.26, '#6f6649'], [0.18, '#6c5547']],
        bud: [[0.36, '#87947f'], [0.4, '#5c734a'], [0.18, '#50653f'], [0.06, '#7a6f45']],
        flower: [[0.3, '#828f7a'], [0.43, '#5a7048'], [0.22, '#4d623e'], [0.05, '#7f7345']],
        late: [[0.22, '#7b8972'], [0.46, '#566c45'], [0.26, '#4a5f3c'], [0.06, '#837644']],
        seed: [[0.18, '#76856c'], [0.45, '#546a43'], [0.27, '#4c5f3c'], [0.1, '#867643']],
        dry: [[0.3, '#5e6d49'], [0.28, '#696b4a'], [0.24, '#75684a'], [0.18, '#7a5a49']],
        rest: [[0.24, '#605f4e'], [0.26, '#69594b'], [0.3, '#76574a'], [0.2, '#83796f']] },
      turned: { rest: 0.12, dry: 0.06, leaf: 0.05, all: 0.022 },
      // Tufts, leaves in each, how high they stand, the leaves lying under them, the dead ones, how far the mat reaches, and the colours of the dead (last: mould) and of the stems.
      grow: { tufts: [208, 196], many: [6.6, 9.2], high: [0.006, 0.02], low: 440, dead: 300, reach: 0.385, floor: ['#7b6a5b', '#9a9085', '#6b4f3e', '#b7b0a6', '#3f3533'], crumbs: 760, bark: ['#574a41', '#7c6455'] },
      // How tall what stands on a stalk is, by what it is, a share of the plant's height [least, most].
      tall: { bud: [0.24, 0.4], open: [0.38, 0.64], horn: [0.5, 0.82], ball: [0.62, 0.9], bare: [0.5, 0.85] }, heads: [19, 17],
      stalk: { r: 0.00085, wool: ['#8c8069', '#d9d4c6'], hook: '#f0eee6', green: ['#8d7f73', '#a79b8f'], dry: ['#7a6957', '#a69377'], nod: { bud: [2.2, 0.5], open: [2.05, 0.75], horn: [0.45, 0.6] } },
      cup: { r: 0.0042, deep: 0.0046, lobes: 8, long: 0.005, wide: 0.0034, out: 0.12, col: ['#6f6b3c', '#87824e', '#592a2b'], hair: ['#2c1218', '#5f2229'], hairs: 66, hair_long: 0.0017 },
      petal: { many: 8, odd: 0.3, long: 0.0132, wide: 0.0082, from: [0.0024, 0.0026], lean: [0.03, 0.36], bend: [0.12, -0.6], cup: 0.75, bow: 0.16, notch: 0.05, col: ['#f0c412', '#fbe43c', '#f7dc2c'], back: '#f0d63a', shape: [0.5, 0.72, 0.95, 1, 0.72] },
      boss: { many: 20, styles: 0, long: [0.0042, 0.0064], lean: [0.1, 0.36], from: 0.0036, thread: '#d8a92a', anther: ['#e39a1e', '#f2bd3a'], middle: '#7d8432' },
      bud: { long: 0.0098, wide: 0.0082, peep: '#ecd84a' },
      // The wound head: strands, how long, how thick at its root and along it, how often it winds and how early in its length, how far it bends
      // over, how wide a strand is at its root and its tip (none: edge to edge), how it flares at the end, how brown its cup has gone and how much of the
      // cup's lobes still stands, the silk inside, its colours, and those it goes to.
      horn: { strands: 13, long: 0.04, r: 0.0031, run: [1, 1.02, 0.94, 0.8, 0.6, 0.3], turns: 0.8, wind: 1, over: 1.5, early: 0.42, loose: 0, width: null, flick: 0, brown: 0.25, lobes: 1, core: null,
              cols: ['#7d5a66', '#957481', '#b3a198', '#64454f', '#a2858b'], tip: '#bdb394', aged: '#a3918f', wisps: 6, rag: '#a35c36' },
      ball: { many: 46, r: 0.029, wide: 0.0125, hair: [HAND_COAT, 0.62], foot: '#a5673f', shaft: '#c9a877', silk: '#ddcdb0', husk: ['#75523d', '#a08263'] },
    },
    'dryas hookeriana': {
      green: '#50653d', under: ['#b4b8b0', 0.88], cold: { leaf: '#5a6243', seed: '#57663c', dry: '#62603f', rest: '#625245' },
      leaf: { long: 0.0212, wide: 0.46, stalk: 0.0075, out: [0.34, 0.74, 0.92, 1, 1, 0.97, 0.92, 0.85, 0.74, 0.54, 0.26], lobes: 7, bite: 0.2,
              droop: [0.1, 0.62], fold: [-0.3, 0.6], lean: [0.32, 1.4], stem: ['#a08a4c', '#8c6a45'] },
      leaves: {
        leaf: [[0.3, '#667654'], [0.34, '#566442'], [0.22, '#666044'], [0.14, '#684b3c']],
        flower: [[0.24, '#6a7b5b'], [0.47, '#4c623b'], [0.25, '#415532'], [0.04, '#75603a']],
        late: [[0.2, '#647654'], [0.48, '#4b613a'], [0.26, '#425632'], [0.06, '#866a38']],
        seed: [[0.2, '#61744e'], [0.44, '#4f653a'], [0.12, '#a98440'], [0.12, '#9a6034'], [0.12, '#6d4434']],
        dry: [[0.3, '#58683e'], [0.24, '#6e6741'], [0.2, '#8f653b'], [0.26, '#714536']],
        rest: [[0.24, '#575a43'], [0.26, '#625042'], [0.3, '#6b4b3f'], [0.2, '#7c7268']] },
      turned: { rest: 0.11, dry: 0.05, leaf: 0.04, all: 0.02 },
      grow: { tufts: [214, 200], many: [6.6, 9.2], high: [0.003, 0.013], low: 470, dead: 430, reach: 0.375, floor: ['#77685b', '#938a80', '#64493a', '#aaa39a', '#3b3131'], crumbs: 860, bark: ['#553f35', '#80594a'] },
      tall: { bud: [0.24, 0.45], open: [0.42, 0.82], horn: [0.55, 0.88], ball: [0.6, 0.95], bare: [0.45, 0.85] }, heads: [21, 19],
      stalk: { r: 0.00075, wool: ['#6f5b3c', '#9a9460'], hook: '#a39c6c', green: ['#5f5530', '#8f8a50'], dry: ['#705a49', '#998468'], nod: { bud: [0.3, 0.7], open: [0.08, 0.5], horn: [0, 0.35] } },
      cup: { r: 0.0036, deep: 0.0034, lobes: 8, long: 0.0068, wide: 0.0026, out: 1.5, col: ['#6d6a34', '#7f7a40', '#6b3226'], hair: ['#4a201a', '#8a4632'], hairs: 20, hair_long: 0.0008 },
      petal: { many: 8, odd: 0.25, long: 0.0152, wide: 0.0134, from: [0.0026, 0.0024], lean: [1.12, 0.3], bend: [0.05, 0.3], cup: 0.42, bow: 0.2, notch: 0.05, col: ['#e6d27a', '#f3f1e8', '#f1efe5'], back: '#eceade', shape: [0.34, 0.68, 0.96, 1, 0.7] },
      boss: { many: 56, styles: 16, long: [0.0036, 0.0072], lean: [0.12, 1.15], from: 0.0026, thread: '#dba51d', anther: ['#dd8f1c', '#f0b732'], middle: '#b3b03c' },
      bud: { long: 0.0118, wide: 0.0084, peep: '#efe7b8' },
      horn: { strands: 52, long: 0.0225, r: 0.0034, run: [0.8, 1.9, 2.4, 2.25, 2.3], turns: 0.44, wind: 0.62, over: 0.35, early: 1, loose: 1, width: [0.0012, 0.00022], flick: 0.38, brown: 0.6, lobes: 0.42, core: { wide: 1.05, col: ['#d3d9a4', '#8f9c48'] },
              cols: ['#8fa22f', '#b2be52', '#d2d994', '#a0b03c', '#c0ca6c'], tip: '#a9b445', aged: '#c4a592', wisps: 0, rag: null },
      ball: { many: 50, r: 0.021, wide: 0.0115, hair: [HAND_SILK, 0.42], foot: '#7a4c36', shaft: '#cfc8ba', silk: '#e4e2dc', husk: ['#573a2d', '#80604b'] },
    },
  };
  let T = KINDS['dryas drummondii'];                // the kind being built
  const _C = {}, C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const own = (rnd) => mulberry32(1 + Math.floor(rnd() * 1e9));   // dice of its own: one part's rolls do not move the next's
  const some = (r, q) => r[0] + (r[1] - r[0]) * q;
  const table = (t, x) => { const f = Math.max(0, Math.min(1, x)) * (t.length - 1), i = Math.min(t.length - 2, Math.floor(f)); return t[i] + (t[i + 1] - t[i]) * (f - i); };

  // ── the leaf ────────────────────────────────────────────────────────────────
  // A blade from `at` along `d`, its upper face to `up`. Each half is a fan between
  // the midrib and the edge with corners of its own, so that the two sides of a
  // folded leaf take the light apart. `fine`: 2, every scallop round; 1, fewer and
  // plainer; 0, a plain blade for what lies low in the mat. Where a corner is on the
  // leaf (its `uv`) is counted so that the veins 01c-leaves.js draws run to the notches.
  function leaf(B, at, d, up, len, tint, fine, q) {
    const P = B.leaf, L = T.leaf, side = _hdUnit(_hdCross(up, d)), n = _hdCross(d, side), hw = 0.5 * len * L.wide * (0.86 + 0.28 * q());
    const per = typeof LEAF_VEINS !== 'undefined' ? LEAF_VEINS : 6.5, drop = L.droop[0] + L.droop[1] * q(), fold = L.fold[0] + L.fold[1] * q(), lift = 0.05 + 0.2 * q(), sway = 0.3 * (q() - 0.5);
    const N = fine === 2 ? L.lobes : fine ? 5 : 0, mid = fine === 2 ? [0, 0.28, 0.56, 0.8, 1] : [0, 0.5, 1];
    const spot = (x, y) => {                                      // `x` along the blade, `y` metres off its midrib
      const p = _hdAdd(at, _hdAdd(_hdMul(d, x * len), _hdAdd(_hdMul(side, y + sway * len * x * x), _hdMul(n, len * (lift * x - drop * x * x) + fold * Math.abs(y)))));
      p[1] = Math.max(0.0012, p[1]);
      return p;
    };
    // The edge from foot to tip: [how far along, its half width, which vein, how bright].
    const edge = [[0, L.out[0] * hw, 0, 0.84]];
    for (let i = 0; i < N; i++) {
      const a = 0.02 + 0.96 * i / N, w = 0.96 / N;
      if (i) edge.push([a, table(L.out, a) * hw * (1 - L.bite), i, 0.74]);
      for (const k of fine === 2 ? [0.3, 0.8] : [0.6]) edge.push([a + k * w, table(L.out, a + k * w) * hw * (1 + 0.35 * L.bite), i + k, 1.08]);
    }
    if (!N) for (const x of [0.4, 0.87]) edge.push([x, table(L.out, x) * hw * 1.04, 0, 1]);
    const vein = (x) => (N ? (x + 0.13) * N / 0.96 / per : x * 0.8);
    for (const s of [-1, 1]) {
      const m = P.pos.length / 3, dim = s < 0 ? 0.97 : 1;
      const put = (p, u, v, k) => _hdVert(P, p, [tint[0] * k * dim, tint[1] * k * dim, tint[2] * k * dim], u, v);
      for (const x of mid) put(spot(x, 0), 0, vein(x), 0.9 + 0.12 * x);
      for (const [x, w, k, b] of edge) put(spot(x, s * w), s, N ? k / per + 0.38 : x * 0.8 + 0.3, b);
      const M = mid.length, tip = M - 1;
      for (let i = 0, j = 0; i < tip || j < edge.length - 1;) {
        const a = m + i, e = m + M + j, on = i < tip && (j === edge.length - 1 || mid[i + 1] <= edge[j + 1][0] + 0.02), f = on ? a + 1 : e + 1;
        if (s > 0) P.idx.push(a, f, e); else P.idx.push(a, e, f);
        if (on) i++; else j++;
      }
    }
  }

  // A strip of two triangles from `a` to `b`: a leaf's stalk.
  function strip(part, a, b, side, wa, wb, ca, cb) {
    const m = part.pos.length / 3;
    _hdVert(part, _hdSub(a, _hdMul(side, wa)), ca, 9, 0); _hdVert(part, _hdAdd(a, _hdMul(side, wa)), ca, 9, 0);
    _hdVert(part, _hdSub(b, _hdMul(side, wb)), cb, 9, 0); _hdVert(part, _hdAdd(b, _hdMul(side, wb)), cb, 9, 0);
    part.idx.push(m, m + 2, m + 1, m + 1, m + 2, m + 3);
  }

  // ── what a stalk carries ────────────────────────────────────────────────────
  // A sheet whose end is round: the middle of each row goes on ahead of its edges
  // (`bow`, of its length), but for a small notch at the very end.
  function round(part, o, t, n, sp, bow, notch) {
    const from = part.pos.length, e = handSheet(part, o, t, n, sp), c = sp.cols + 1;
    for (let i = 1; i <= sp.rows; i++) {
      for (let j = 0; j < c; j++) {
        const x = i / sp.rows, u = -1 + 2 * j / sp.cols, s = sp.len * (bow * x * x * x * u * u + (i === sp.rows ? notch * Math.max(0, 1 - 2 * Math.abs(u)) : 0)), k = from + 3 * (i * c + j);
        for (let a = 0; a < 3; a++) part.pos[k + a] -= e.dir[a] * s;
      }
    }
    return e;
  }

  // The cup from the stalk's end `o` along `ax`: a small bowl, its pointed lobes
  // (`out`, how far they lean off the axis) and its dark hairs. `dry`: 0 fresh, 1 brown.
  function cup(B, o, ax, g, out, dry, q, stand) {                  // `stand`, how much of its lobes' length is left standing
    const K = T.cup, P = B.pig, r = K.r * g, l = K.deep * g, spin = q() * 6.283, husk = [C(T.ball.husk[0]), C(T.ball.husk[1])], W = 0.9 + 0.2 * q();
    const a = _hdMul(handMix(C(K.col[0]), husk[0], dry), W), b = _hdMul(handMix(C(K.col[1]), husk[1], dry), W), rim = _hdMul(handMix(C(K.col[2]), husk[0], dry), W);
    handLathe(P, _hdSub(o, _hdMul(ax, 0.0006 * g)), ax, [[0, r * 0.22], [l * 0.22, r * 0.78], [l * 0.6, r * 1.04], [l, r * 0.98]], 7, (k, an) => handLit(handMix(handMix(b, a, k), rim, 0.1 + 0.22 * k * (Math.round(an * 1.114) % 2)), 0.2));
    for (let k = 0; k < K.lobes; k++) {
      const f = handRing(ax, spin + k * 6.2832 / K.lobes + 0.12 * (q() - 0.5), out + 0.16 * (q() - 0.5)), from = _hdAdd(o, _hdAdd(_hdMul(ax, l * 0.82), _hdMul(f.r, r * 0.97)));
      handSheet(P, from, f.t, f.n, { len: K.long * (stand || 1) * g * (0.88 + 0.24 * q()), wid: K.wide * g, rows: 2, cols: 2, profile: (x) => (x < 0.1 ? 0.8 : x < 0.6 ? 1 : 0.06), bend: [0, dry ? -0.7 * q() : 0.25], cup: 0.5,
        col: (x, u) => handLit(handMix(a, rim, 0.25 + 0.5 * Math.abs(u)), 0.35), back: (x, u) => handMix(b, rim, Math.min(1, 0.15 + 0.75 * Math.abs(u) + 0.4 * x)) });
    }
    if (dry > 0.6) return;
    for (let i = 0; i < K.hairs; i++) {
      const k = Math.sqrt((i + 0.5) / K.hairs), f = handRing(ax, i * 2.39996 + spin, 1.571), up = l * (0.1 + (T.cup.out > 0.6 ? 0.7 : 1.6) * k), wide = r * (up < l ? 0.55 + 0.5 * Math.sin(1.571 * Math.min(1, up / l * 1.3)) : 1.04 + 0.5 * out * (up / l - 1));
      const p = _hdAdd(o, _hdAdd(_hdMul(ax, up), _hdMul(f.r, wide))), t = _hdUnit(_hdAdd(f.r, _hdMul(ax, 0.5 * (q() - 0.45))));
      handSliver(P, p, t, _hdUnit(_hdCross(t, [q() - 0.5, q() - 0.5, q() - 0.5])), K.hair_long * g * (0.6 + 0.8 * q()), 0.00022 * g, 0, handLit(C(K.hair[0]), 0.1), handLit(C(K.hair[1]), 0.2));
    }
  }

  // A flower facing `ax`: the cup, the petals out of it, lapped, and the stamens.
  function flower(B, o, ax, g, q) {
    const S = T.petal, F = T.boss, P = B.pig, tone = 0.94 + 0.1 * q(), spin = q() * 6.283, c0 = _hdMul(C(S.col[0]), tone), c1 = _hdMul(C(S.col[1]), tone), c2 = _hdMul(C(S.col[2]), tone), bk = _hdMul(C(S.back), tone);
    if (!B.whole()) { const w = T.cup.out > 0.6; handStar(P, _hdAdd(o, _hdMul(ax, w ? 0.004 : 0)), ax, spin, 6, w ? [S.long, 0.003] : [S.wide * 0.6, 0.015], null, handLit(c1, 0.6), handLit(c1, 0.6), 0); return; }
    cup(B, o, ax, g, T.cup.out, 0, q);
    const n = S.many + (q() < S.odd ? (q() < 0.5 ? 1 : -1) : 0), open = q();
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, spin + k * 6.2832 / n + 0.2 * (q() - 0.5), S.lean[0] + S.lean[1] * (0.75 * open + 0.25 * q()) + (k % 2 ? 0.05 : -0.03)), far = _hdAdd(o, _hdAdd(_hdMul(ax, (S.from[0] + 0.0004 * (k % 2)) * g), _hdMul(f.r, S.from[1] * g)));
      round(P, far, f.t, f.n, { len: S.long * g * (0.9 + 0.2 * q()), wid: S.wide * g * (0.9 + 0.18 * q()), rows: 3, cols: 4, profile: (x) => table(S.shape, x), bend: [S.bend[0], S.bend[1] * (0.6 + 0.8 * q())], cup: S.cup * (0.7 + 0.6 * q()), wave: { amp: 0.1, k: 0.9, ph: q() * 6 },
        col: (x, u) => handLit(_hdMul(x < 0.24 ? c0 : handMix(c1, c2, x), 1 - 0.05 * ((Math.round(2 * u + 2) + k) % 2)), 0.62), back: (x) => (x < 0.24 ? handMix(c0, bk, 0.5) : bk) }, S.bow, S.notch * q());
    }
    // The stamens: a thread and its anther each, the outer lying further out, about green-gold styles.
    const base = _hdAdd(o, _hdMul(ax, F.from * g));
    handStar(P, _hdAdd(base, _hdMul(ax, 0.0012 * g)), ax, spin, 7, [0.0024 * g, -0.0012 * g], null, handLit(_hdMul(C(F.middle), 0.8), 0.3), handLit(_hdMul(C(F.middle), 0.6), 0.3), 0.2);
    for (let i = 0; i < F.styles; i++) {
      const k = Math.sqrt((i + 0.5) / F.styles), f = handRing(ax, i * 2.39996, 0.1 + 0.5 * k);
      handSliver(P, _hdAdd(base, _hdMul(f.r, 0.0019 * g * k)), f.t, _hdUnit(_hdCross(f.t, f.n)), 0.0034 * g * (0.8 + 0.4 * q()), 0.0009 * g, 0, handLit(_hdMul(C(F.middle), 0.75), 0.4), handLit(_hdMul(C(F.middle), 1.2), 0.5));
    }
    for (let i = 0; i < F.many; i++) {
      const k = Math.sqrt((i + 0.5) / F.many), lean = F.lean[0] + (F.lean[1] - F.lean[0]) * k * (0.8 + 0.35 * q()), f = handRing(ax, i * 2.39996 + spin, lean), a = _hdAdd(base, _hdMul(f.r, 0.0022 * g * k)), side = _hdCross(f.t, f.n), long = g * some(F.long, q()) * (0.75 + 0.25 * k);
      handSliver(P, a, f.t, side, long, 0.00026 * g, 1, handLit(_hdMul(C(F.thread), 0.8), 0.5), handLit(C(F.thread), 0.5));
      const e = _hdAdd(a, _hdMul(f.t, long - 0.0003 * g)), c = handMix(C(F.anther[0]), C(F.anther[1]), q()), way = _hdUnit(_hdAdd(f.t, _hdMul(side, 1.6 * (q() - 0.5))));
      handKite(P, e, way, _hdUnit(_hdCross(way, f.n)), 0.0012 * g, 0.00085 * g, 0.5, handLit(c, 0.3), handLit(_hdMul(c, 1.1), 0.3));
    }
  }

  // A bud: the cup's lobes shut over a point of petal.
  function bud(B, o, ax, g, q) {
    const K = T.cup, D = T.bud, P = B.pig, l = D.long * g, r = 0.5 * D.wide * g, a = C(K.col[0]), b = C(K.col[1]), rim = C(K.col[2]), peep = q() < 0.45;
    if (!B.whole()) { handLathe(P, o, ax, handEgg(l, r, 3, 0.8, 0.8), 4, () => handLit(rim, 0.2)); return; }
    handLathe(P, o, ax, [[0, r * 0.3], [l * 0.14, r * 0.8], [l * 0.36, r], [l * 0.62, r * 0.86], [l * 0.85, r * 0.46], [l, r * 0.06]], 16,
              (k, an) => handLit(peep && k > 0.9 ? C(D.peep) : handMix(handMix(b, a, k), rim, (Math.round(an / 0.3927) % 2 ? 0.62 : 0.12) + 0.25 * k), 0.2));
    for (let i = 0; i < K.hairs; i++) {
      const k = (i + 0.5) / K.hairs, f = handRing(ax, i * 2.39996, 1.571), w = r * Math.pow(Math.sin(Math.PI * Math.pow(0.08 + 0.84 * k, 0.8)), 0.8), p = _hdAdd(o, _hdAdd(_hdMul(ax, l * (0.08 + 0.84 * k)), _hdMul(f.r, w * 0.98))), t = _hdUnit(_hdAdd(f.r, _hdMul(ax, 0.6 * (q() - 0.3))));
      handSliver(P, p, t, ax, K.hair_long * g * (0.7 + 0.6 * q()), 0.00026 * g, 0, handLit(C(K.hair[0]), 0.2), handLit(C(K.hair[1]), 0.3));
    }
  }

  // The styles wound together: strands laid round a line that leaves the cup along
  // `ax` and bends over toward `lie`; edge to edge and tapering (a horn), or swept
  // round a pale silky middle like hair in a wind (a flame). `old`, 0 to 1: how far
  // its colours have gone to those it ends with.
  function horn(B, o, ax, lie, g, old, q) {
    const K = T.horn, P = B.pig, whole = B.whole(), l = K.long * g * (0.86 + 0.28 * q()), spin = q() * 6.283, hand = q() < 0.85 ? 1 : -1, rows = whole ? K.run.length - 1 : 2, root = _hdAdd(o, _hdMul(ax, T.cup.deep * 0.5 * g));
    const end = _hdUnit(_hdLerp(ax, lie, Math.min(1, K.over * (0.7 + 0.45 * q())))), line = handPath(root, ax, end, l, rows, K.early), fade = old * old * 0.85;
    if (!whole) { handTube(P, line, (k) => K.r * g * table(K.run, k), 4, handLit(C(K.cols[0]), 0.3), 1); return; }
    cup(B, o, ax, g, Math.min(0.35, T.cup.out), K.brown, q, K.lobes);
    if (K.rag) {                                                   // its petals, shrivelled, still round its root
      for (let k = 0; k < 7; k++) {
        const f = handRing(ax, spin + k * 0.9 + 0.5 * q(), 0.05 + 0.5 * q()), c = _hdMul(C(K.rag), 0.7 + 0.6 * q());
        handSheet(P, _hdAdd(o, _hdAdd(_hdMul(ax, T.cup.deep * 0.95 * g), _hdMul(f.r, K.r * 1.12 * g))), f.t, f.n,
          { len: 0.0044 * g * (0.7 + 0.6 * q()), wid: 0.0048 * g, rows: 2, cols: 1, profile: (x) => [0.8, 1, 0.72][Math.round(2 * x)], bend: [0.3, 0.5 - 1.3 * q()], twist: 1.6 * (q() - 0.5), col: () => handLit(c, 0.45), back: () => _hdMul(c, 0.85) });
      }
    }
    const tint = (hex, k) => handMix(handMix(C(hex), C(K.tip), k * k * 0.75), C(K.aged), fade);
    if (K.core) {
      const fat = K.r * K.core.wide * g;
      handLathe(P, root, _hdUnit(_hdLerp(ax, end, 0.5)), [[0, K.r * 0.7 * g], [l * 0.24, fat * 0.9], [l * 0.5, fat], [l * 0.72, fat * 0.6], [l * 0.84, 0.0002]], 12,
        (k, an) => handLit(_hdMul(handMix(handMix(C(K.core.col[0]), C(K.core.col[1]), 0.5 - 0.5 * Math.cos(6 * (an - hand * 2.1 * k))), C(K.aged), fade), 0.95 - 0.25 * k), 0.4));
    }
    // Where strand `j` is, `k` of the way along: round the line, winding as it goes.
    const up = _hdPerp(_hdUnit(_hdCross(ax, _hdAdd(end, [0.013, 0.007, 0.011])))), far = [];
    for (let i = 0; i <= rows; i++) { const d = _hdUnit(_hdSub(line[Math.min(rows, i + 1)], line[Math.max(0, i - 1)])), u = _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d)))); far.push([line[i], d, u, _hdCross(d, u)]); }
    for (let j = 0; j < K.strands; j++) {
      const a0 = spin + j * 6.2832 / K.strands, hex = K.cols[(j * 3) % K.cols.length], lit = 0.9 + 0.2 * q(), m = P.pos.length / 3;
      const stop = 1 - K.loose * 0.42 * q(), size = 1 + (K.loose ? 0.3 * (q() - 0.6) : 0.08 * ((j * 7) % 3 - 1));
      const turn = K.turns * (1 + K.loose * 0.35 * (q() - 0.5)), out_ = K.flick * l * (q() - 0.15);
      for (let i = 0; i <= rows; i++) {
        const k = i / rows, [p, d, u, v] = far[i], a = a0 + hand * turn * 6.2832 * Math.pow(k, K.wind), rad = K.r * g * table(K.run, k) * size + out_ * k * k * k, at = _hdSub(p, _hdMul(d, l * k * (1 - stop)));
        const half = 0.5 * (K.width ? some(K.width, Math.pow(k, 1.4)) * g : 6.2832 / K.strands * 1.35 * rad), out = _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a))), way = _hdAdd(_hdMul(u, -Math.sin(a)), _hdMul(v, Math.cos(a)));
        // Across a strand is square to where it is going, which is partly round and partly along.
        const slope = K.width ? Math.min(1.2, 0.5 * turn * 6.2832 * rad / l / Math.max(0.35, k)) : 0, side = _hdUnit(_hdSub(way, _hdMul(d, hand * slope)));
        const w = handLit(_hdMul(tint(hex, k), lit * (k ? 1 : 0.8)), 0.45), mid = _hdAdd(at, _hdMul(out, rad));
        _hdVert(P, _hdSub(mid, _hdMul(side, half)), w, 9, 0); _hdVert(P, _hdAdd(mid, _hdMul(side, half)), [w[0] * 0.8, w[1] * 0.8, w[2] * 0.8, w[3]], 9, 0);
        if (i) P.idx.push(m + 2 * i - 2, m + 2 * i - 1, m + 2 * i, m + 2 * i, m + 2 * i - 1, m + 2 * i + 1);
      }
    }
    for (let j = 0; j < K.wisps; j++) {                            // and what has come loose of it
      const k = 0.35 + 0.6 * q(), e = far[Math.min(rows, Math.round(k * rows))], a = q() * 6.283, out = _hdAdd(_hdMul(e[2], Math.cos(a)), _hdMul(e[3], Math.sin(a))), t = _hdUnit(_hdAdd(e[1], _hdMul(out, 0.2 + 0.3 * q())));
      handSliver(P, _hdAdd(e[0], _hdMul(out, K.r * g * table(K.run, k) * 0.8)), t, _hdCross(t, out), l * (0.2 + 0.25 * q()), 0.0004 * g, 0, handLit(C(K.tip), 0.6), handLit(C(K.tip), 0.7));
    }
  }

  // The ball of feathers over the dry cup: every style a thread that curls, thrown
  // out all round, in a haze of long hairs (86040437, 148633302); `torn`, the share
  // the wind has taken. The hairs are two strips of drawn silk crossed on the thread,
  // which widen as they go out (`hair`: whose, and how much of it: the yellow one's is
  // thin enough to see through). Drawn as barbs on a shaft they were a twig of fir.
  function ball(B, o, ax, g, torn, q) {
    const K = T.ball, P = B.pig, spin = q() * 6.283, whole = B.whole(), at = _hdAdd(o, _hdMul(ax, T.cup.deep * 0.7 * g)), r = K.r * g * (0.88 + 0.24 * q()), n = whole ? K.many : 10;
    if (whole) cup(B, o, ax, g, 1.3, 1, q);
    for (let i = 0; i < n; i++) {
      if (q() < torn) continue;
      const f = handRing(ax, i * 2.39996 + spin, Math.acos(1 - 1.62 * (i + 0.5) / n) + 0.16 * (q() - 0.5)), l = r * (0.84 + 0.3 * q()), sway = 0.8 * (q() - 0.5), tw = 2.4 * (q() - 0.5), tone = 0.9 + 0.18 * q(), side = _hdTurn(f.n, f.t, q() * 6.283);
      const c0 = handLit(_hdMul(C(K.shaft), tone), 0.6), c1 = handLit(_hdMul(C(K.silk), tone), 0.8), from = _hdAdd(at, _hdMul(f.t, 0.0008 * g));
      if (!whole) { handSliver(P, at, f.t, side, l, 0.0012, 1, c0, c1); continue; }
      const curl = 1.1 + 0.8 * q(), way = (x) => curl * x * x * (sway > 0 ? 1 : -1);
      handSheet(P, from, f.t, side, { len: l, wid: 0.0005 * g, rows: 4, cols: 1, profile: (x) => 1 - 0.6 * x, bend: way, col: (x) => handLit(handMix(C(K.foot), _hdMul(C(K.shaft), tone), Math.min(1, 3 * x)), 0.6) });
      for (let j = 0; j < 2; j++) {
        handSheet(B.fuzz, from, f.t, j ? _hdCross(side, f.t) : side, { len: l * (1.02 + 0.12 * q()), wid: K.wide * g, rows: 3, cols: 1, profile: (x) => 0.14 + 0.86 * Math.pow(x, 0.8), bend: (x) => (j ? 0.7 * tw : way(x)), twist: (x) => 0.5 * tw * x, uv: handRun(K.hair[0], K.hair[1], q()),
          col: (x) => handLit(_hdMul(handMix(C(K.shaft), C(K.silk), Math.min(1, x * 1.8)), tone), 0.85) });
      }
    }
  }

  // ── the stalk ───────────────────────────────────────────────────────────────
  // From `at`, `long` metres, leaning a little and bent over at its end by `nod`
  // radians toward `h`. Returns where it ends and which way it heads there.
  function stalk(B, at, h, lean, long, nod, look, q) {
    const K = T.stalk, whole = B.whole(), g = 1 + 0.2 * (q() - 0.5), up = handDir(h + 2.2 * (q() - 0.5), 1.5708 - lean), way = handDir(h, 0), pts = handPath(at, up, _hdUnit(_hdLerp(up, [0, 1, 0], 0.6)), long, whole ? 4 : 1, 1);
    const d = _hdUnit(_hdSub(pts[pts.length - 1], pts[pts.length - 2])), axis = _hdUnit(_hdCross(d, way)), bends = whole ? Math.max(1, Math.round(nod / 0.5)) : 1, step = whole ? 0.0105 / 5 : 0.006;
    let p = pts[pts.length - 1], t = d;
    for (let i = 1; i <= bends; i++) { t = _hdTurn(d, axis, nod * i / bends); p = _hdAdd(p, _hdMul(t, step)); pts.push(p); }
    const c0 = C(K[look][0]), c1 = C(K[look][1]), hook = look === 'wool' ? C(K.hook) : c1, n = pts.length, from = (n - 1 - bends) / (n - 1);
    // The wool thickens at the hook, where the stalk is youngest.
    handTube(B.pig, pts, (k) => K.r * g * (look === 'wool' && k >= from ? 1.35 : 1.12 - 0.2 * k), whole ? 5 : 3, (k) => handLit(k >= from ? handMix(c1, hook, Math.min(1, 0.4 + (k - from) / Math.max(0.01, 1 - from))) : handMix(c0, c1, k / from), 0.2));
    return { at: p, dir: t };
  }

  // ── the mat ─────────────────────────────────────────────────────────────────
  // What the stalks carry, by stage, as shares of them; `old`: last year's bare ones among them.
  const STAGES = {
    leaf:   { bare: 0.3 },
    bud:    { bud: 0.62, open: 0.3, bare: 0.08 },
    flower: { bud: 0.14, open: 0.86 },
    late:   { open: 0.27, horn: 0.63, ball: 0.1 },
    seed:   { horn: 0.12, ball: 0.88 },
    dry:    { ball: 0.3, bare: 0.6, torn: 0.5 },
    rest:   { bare: 0.62 },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, whole = B.whole(), v = o.v ? 1 : 0, G = T.grow, L = T.leaf, name = STAGES[o.stage] ? o.stage : 'leaf', S = STAGES[name];
    const base = C((T.cold && T.cold[name]) || T.green), kinds = T.leaves[name] || T.leaves.flower, over = T.turned[name] == null ? T.turned.all : T.turned[name];
    // A leaf's colour as a share of the plant's: the older it is in its tuft (`age`, 0 to 1) the further down the stage's list.
    const paint = (age, q) => {
      let k = Math.max(0, Math.min(0.999, 0.55 * age + 0.6 * (q() - 0.5) + 0.22)), i = 0;
      while (i < kinds.length - 1 && k >= kinds[i][0]) { k -= kinds[i][0]; i++; }
      const c = C(kinds[i][1]), m = 0.84 + 0.32 * q();
      return [c[0] / base[0] * m, c[1] / base[1] * m, c[2] / base[2] * m];
    };
    // The mat's own outline: no circle.
    const w1 = rnd() * 6.283, w2 = rnd() * 6.283, w3 = rnd() * 6.283, R = G.reach * W, rim = (a) => R * (1 + 0.12 * Math.sin(2 * a + w1) + 0.09 * Math.sin(3 * a + w2) + 0.06 * Math.sin(7 * a + w3));
    const mound = (x, z) => 0.5 + 0.5 * Math.sin(x * 21 + w1) * Math.sin(z * 24 + w2);
    const N = whole ? G.tufts[v] : 62, tufts = [], gap = Math.sqrt(Math.PI * R * R / N);
    for (let i = 0; i < N; i++) {
      const q = own(rnd), a = i * 2.39996 + w3, k = Math.pow((i + 0.5) / N, 0.54), r = rim(a) * k, x = Math.cos(a) * r + gap * 0.9 * (q() - 0.5), z = Math.sin(a) * r + gap * 0.9 * (q() - 0.5);
      tufts.push({ at: [x, some(G.high, 0.45 * mound(x, z) + 0.55 * q()) * (1 - 0.45 * k * k) + 0.002, z], out: k, a: a, q: q, size: 0.8 + 0.4 * q() });
    }
    // Stems that run out past its edge over the bare ground, a tuft at the end of each and one or two on the way.
    for (let i = 0, n = whole ? 13 : 0; i < n; i++) {
      const q = own(rnd), a = i * 6.2832 / n + 0.5 * q(), r0 = rim(a) * 0.78, turn = q() < 0.5 ? -1 : 1, line = handPath([Math.cos(a) * r0, 0.0025, Math.sin(a) * r0], handDir(a - turn * 0.5, 0), handDir(a + turn * (0.4 + 0.9 * q()), 0.05), rim(a) * (0.27 + 0.24 * q()), 5, 1);
      handTube(B.pig, line, (k) => 0.0013 - 0.0005 * k, 3, (k) => handLit(handMix(C(G.bark[0]), C(G.bark[1]), k), 0.1));
      for (const k of [0.5, 0.75, 1]) if (k === 1 || q() < 0.85) { const p = handAlong(line, k); tufts.push({ at: _hdAdd(p.at, [0, 0.003, 0]), out: 1.15, a: a, q: q, size: 0.6 + 0.4 * q(), few: true }); }
    }
    if (whole) floor(B, rim, paint, rnd);
    for (const t of tufts) tuft(B, t, paint, over, name);
    // The stalks stand in tufts scattered over the mat, by a stride of their own.
    const many = whole ? T.heads[v] : Math.ceil(T.heads[v] * 0.6), lie = w1, kindsOf = ['bud', 'open', 'horn', 'ball', 'bare'];
    for (let j = 0; j < many; j++) {
      const q = own(rnd), t = tufts[Math.floor(((j + 0.5) / many * 0.94 + 0.05 * (q() - 0.5)) * N) % N];
      let k = (j * 0.7549 + 0.37) % 1, what = '';
      for (const w of kindsOf) { if (what || !S[w]) continue; if (k < S[w]) what = w; else k -= S[w]; }
      if (!what) continue;
      const g = 0.88 + 0.22 * q(), h = what === 'horn' ? lie + 1.1 * (q() - 0.5) : q() * 6.283, tall = Math.max(0.02, some(T.tall[what], q()) * H - t.at[1]), nod = T.stalk.nod[what] ? T.stalk.nod[what][0] + T.stalk.nod[what][1] * q() : 0.4 * q();
      const e = stalk(B, t.at, h, 0.1 + 0.25 * q(), tall, nod, what === 'bud' || what === 'open' ? 'wool' : what === 'horn' ? 'green' : 'dry', q);
      if (what === 'bud') bud(B, e.at, e.dir, g * (0.7 + 0.3 * q()), q);
      else if (what === 'open') flower(B, e.at, e.dir, g, q);
      else if (what === 'horn') horn(B, e.at, e.dir, handDir(h, 0.3 * q() - 0.12), g, q(), q);
      else if (what === 'ball') ball(B, e.at, e.dir, g, S.torn ? S.torn * (0.7 + 0.6 * q()) : 0.04 + 0.08 * q(), q);
      else if (whole) cup(B, e.at, e.dir, g * 0.85, 0.7 + 0.8 * q(), 1, q);
    }
  }

  // A leaf of four triangles, a little folded: the dead ones, and those the tufts hide.
  function plain(part, at, d, side, len, wid, fold, c0, c1) {
    const m = part.pos.length / 3, n = _hdCross(side, d), h = wid / 2, put = (x, y, z, c, u) => _hdVert(part, _hdAdd(at, _hdAdd(_hdMul(d, x * len), _hdAdd(_hdMul(side, y * h), _hdMul(n, z * h)))), c, u, x);
    put(0, 0, 0, c0, 0); put(0.42, -0.95, fold, c1, -1); put(0.86, -0.72, fold, c1, -1); put(1, 0, 0.3 * fold, c0, 0); put(0.86, 0.72, fold, c1, 1); put(0.42, 0.95, fold, c1, 1);
    for (const [i, j, k] of [[0, 2, 1], [0, 3, 2], [0, 4, 3], [0, 5, 4]]) part.idx.push(m + i, m + j, m + k);
  }

  // Under the tufts: dark leaf mould with a torn edge, the woody stems, the dead leaves of
  // other years lying every way, and the living ones that lie flat among them.
  function floor(B, rim, paint, rnd) {
    const G = T.grow, P = B.pig, mould = C(G.floor[4]), q = own(rnd), m = P.pos.length / 3, n = 26, rings = [0.2, 0.42, 0.63, 0.83, 1];
    const lift = (k) => 2.1 - 1 * k * k;                           // `k`, how far out it is
    // The mould is mottled, no two corners of it alike, or it is a coat of paint.
    const bit = (k) => handLit(_hdMul(handMix(mould, C(G.floor[Math.floor(3 * q())]), 0.45 * q() * q()), (0.55 + 0.6 * q()) * lift(k)), 0.05);
    _hdVert(P, [0, 0.0022, 0], bit(0), 9, 0);
    for (const k of rings) for (let i = 0; i < n; i++) {
      const a = (i + 0.5 * (q() - 0.5)) / n * 6.2832, r = rim(a) * (k < 1 ? k + 0.08 * (q() - 0.5) : 0.9 + 0.22 * (q() - 0.6));
      _hdVert(P, [Math.cos(a) * r, k < 1 ? 0.0021 : 0.0006, Math.sin(a) * r], bit(k), 9, 0);
    }
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      P.idx.push(m, m + 1 + j, m + 1 + i);
      for (let k = 0; k < rings.length - 1; k++) { const a = m + 1 + k * n + i, b = m + 1 + k * n + j; P.idx.push(a, b, a + n, b, b + n, a + n); }
    }
    for (let i = 0; i < 15; i++) {
      const a = i * 2.39996, r = rim(a), line = handPath([Math.cos(a) * r * 0.12, 0.004, Math.sin(a) * r * 0.12], handDir(a + 0.8 * (q() - 0.5), 0), handDir(a + 1.4 * (q() - 0.5), 0), r * (0.62 + 0.24 * q()), 5, 1);
      handTube(P, line.map((p, j) => [p[0], 0.0036 + 0.003 * ((i + j) % 3), p[2]]), (k) => 0.0015 - 0.0007 * k, 3, (k) => handLit(_hdMul(handMix(C(G.bark[0]), C(G.bark[1]), k * k), lift(k)), 0.1));
    }
    for (let i = 0; i < G.dead + G.low; i++) {
      const dead = i < G.dead, N = dead ? G.dead : G.low, j = dead ? i : i - G.dead, a = j * 2.39996 + (dead ? 1 : 2.3), far = Math.sqrt((j + 0.5) / N), r = rim(a) * (dead ? 1.06 : 0.97) * far, l = T.leaf.long * (dead ? 0.6 + 0.4 * q() : 0.85 + 0.35 * q());
      const d = handDir(q() * 6.283, dead ? 0.3 * (q() - 0.35) : 0.05 + 0.3 * q()), at = [Math.cos(a) * r + 0.022 * (q() - 0.5), dead ? 0.0035 + 0.006 * q() : 0.005 + 0.007 * q(), Math.sin(a) * r + 0.022 * (q() - 0.5)];
      let s = _hdUnit(_hdCross([0, 1, 0], d));
      s = _hdTurn(s, d, (dead ? 0.9 : 0.6) * (q() - 0.5));
      if (dead) { const k = q(), c = _hdMul(C(G.floor[k < 0.4 ? 0 : k < 0.62 ? 1 : k < 0.92 ? 2 : 3]), (0.62 + 0.45 * q()) * (0.45 + 0.55 * lift(far))); plain(P, at, d, _hdMul(s, -1), l, l * (0.3 + 0.18 * q()), 0.7 * (q() - 0.3), handLit(_hdMul(c, 0.8), 0.12), handLit(c, 0.12)); }
      else { const c = _hdMul(paint(0.75 + 0.25 * q(), q), 0.82 + 0.4 * (1 - far * far)); plain(B.leaf, at, d, _hdMul(s, -1), l, l * T.leaf.wide, 0.3, _hdMul(c, 0.9), c); }
    }
    // Crumbs of old leaf and stalk, some millimetres each: what makes the mould litter and no cloth.
    for (let i = 0; i < G.crumbs; i++) {
      const a = i * 2.39996 + 0.7, far = Math.sqrt((i + 0.5) / G.crumbs), r = rim(a) * far, d = handDir(q() * 6.283, 0), k = q(), c = handLit(_hdMul(C(G.floor[k < 0.34 ? 0 : k < 0.48 ? 1 : k < 0.72 ? 2 : k < 0.8 ? 3 : 4]), (0.36 + 0.5 * q()) * lift(far)), 0.1);
      const at = [Math.cos(a) * r + 0.024 * (q() - 0.5), 0.0026 + 0.0014 * q(), Math.sin(a) * r + 0.024 * (q() - 0.5)];
      handSliver(P, at, d, _hdUnit(_hdCross([0, 1, 0], d)), 0.006 + 0.014 * q() * q(), 0.0016 + 0.0042 * q(), i % 2, c, c);
    }
  }

  // One tuft: its leaves from the youngest, upright in its middle, to the oldest, spread below it.
  function tuft(B, t, paint, over, name) {
    const q = t.q, L = T.leaf, whole = B.whole(), G = T.grow, cold = name === 'rest' ? 0.3 : name === 'dry' ? 0.12 : 0, ax = _hdUnit(_hdAdd([0, 1, 0], _hdAdd(_hdMul(handDir(t.a, 0), 0.12 + 0.34 * t.out * t.out), [0.5 * (q() - 0.5), 0, 0.5 * (q() - 0.5)])));
    const n = !whole ? 4 : t.few ? 4 : Math.round(some(G.many, q())), spin = q() * 6.283, stem = C(L.stem[q() < 0.5 ? 0 : 1]);
    if (whole && !t.few && q() < 0.4) {                            // the shoot it stands on, turned up out of the mat
      const h = t.a + 2.4 * (q() - 0.5), foot = [t.at[0] - Math.cos(h) * 0.022, 0.003, t.at[2] - Math.sin(h) * 0.022];
      handTube(B.pig, [foot, [(foot[0] + t.at[0]) / 2, 0.35 * t.at[1] + 0.002, (foot[2] + t.at[2]) / 2], t.at], (k) => 0.0014 - 0.0004 * k, 3, (k) => handLit(handMix(C(G.bark[0]), C(G.bark[1]), k), 0.1));
    }
    for (let j = 0; j < n; j++) {
      const age = n > 1 ? j / (n - 1) : 0.5, f = handRing(ax, spin + j * 2.39996 + 0.5 * (q() - 0.5), Math.min(1.5, some(L.lean, Math.pow(age, 0.62)) + cold * (1 - age) + 0.36 * (q() - 0.5)));
      let d = f.t;
      if (d[1] < 0.03) d = _hdUnit([d[0], 0.03 + 0.12 * q(), d[2]]);
      const len = L.long * t.size * (j ? 0.8 + 0.42 * q() : 0.62), at = _hdSub(t.at, _hdMul(ax, 0.0045 * age)), foot = _hdAdd(at, _hdMul(d, L.stalk * t.size * (j ? 0.7 + 0.6 * q() : 0.4))), flip = whole && q() < over && age > 0.3;
      at[1] = Math.max(0.0015, at[1]); foot[1] = Math.max(0.0016, foot[1]);
      let up = _hdUnit(_hdAdd(_hdSub(_hdMul([0, 1, 0], 1), _hdMul(d, d[1])), _hdMul(f.n, 0.35)));
      up = _hdTurn(up, d, 0.9 * (q() - 0.5));
      if (flip) up = _hdMul(up, -1);
      const tint = paint(age, q);
      if (!whole) { handKite(B.leaf, at, d, _hdMul(_hdUnit(_hdCross(up, d)), -1), len * 2, len * 1.1, 0.55, tint, tint); continue; }
      if (j < 4) strip(B.pig, at, foot, _hdUnit(_hdCross(up, d)), 0.0006, 0.0005, handLit(stem, 0.25), handLit(stem, 0.25));
      leaf(B, foot, d, up, len, tint, j === 1 && t.size > 1 ? 2 : j < (t.few ? 2 : t.size > 0.9 ? 4 : 3) ? 1 : 0, q);
    }
  }

  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    const start = p.bloom_start || 6, end = p.bloom_end || start, long = (end - start + 12) % 12, k = handPhase(month, start, end);
    if (k >= 0 && k <= 1) return long > 1 && k === 0 ? 'bud' : long && k === 1 ? 'late' : 'flower';
    const f = p.fruit_start ? handPhase(month, p.fruit_start, p.fruit_end || p.fruit_start) : -9;
    if (k > 1) return k <= 2 || (f >= 0 && f <= 1) ? 'seed' : k <= 4 ? 'dry' : 'rest';
    return k >= -1 ? 'leaf' : 'rest';
  }

  for (const key in KINDS) HAND_MODELS[key] = {
    key: key, variants: 2, leaf: KINDS[key].green, leafAt: KINDS[key].cold, under: KINDS[key].under, skin: 'pubescent', stage: stage, card: { texel: 0.0025 },
    build(B, o) { T = KINDS[key]; build(B, o); } };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS };
})();
