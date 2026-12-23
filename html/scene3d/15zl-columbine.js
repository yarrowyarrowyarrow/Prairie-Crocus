// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Blue Columbine, made by hand (V4.75, F369) ──────────────────────────
//
// *Aquilegia brevistyla*. The owner, on the reference page, 21 December 2026:
// *"Flower is more intracate and delicate with inner petals, outter petals and
// a centre"*. Ticked as most wrong: colour, petals, size, centre, place.
//
// What the photographs show (iNaturalist, each the owner's own pick), sizes
// scaled from the finger in 530497850:
//
//   * **the flower face on** (534732424): five violet sepals, 17 mm from the
//     middle to their points, narrow and pointed, their ends touched with red
//     and blotched pale, each narrowed at its foot where it passes between two
//     petals. In front of them five petals, each a tube with its mouth to you:
//     a deep violet well with a round cream lip turned outward, half as far out
//     as the sepals. In the middle a small tuft of some two dozen gold anthers;
//   * **from the side** (530497850, 530610900): every petal runs back between
//     two sepals as a spur 7 or 8 mm long, violet-blue, bowed out a little and
//     hooked in at its end, with a small knob there. The blade is cream, lilac
//     toward its foot. A bud is an egg drawn out to a point, dark, with five
//     short knobs at its back;
//   * **where they stand** (530610900, 401125739, 294410231): a thin stem,
//     olive to purple-brown, forks once or twice, with a small leaf of three
//     plain ovals at each fork, and each long stalk carries one flower. Buds
//     hang, flowers hang or look out, now and then one looks up;
//   * **the fruit** (89818400, 534732424, 530610900): five upright pods joined
//     at the foot, together 18 mm by 8, pale green with brown-red beaks turned
//     out a little; pinkish tan by autumn;
//   * **the leaf** (297521051, 525373757): cut in three and three again on
//     thin stalks, every piece a wedge about 28 mm long and as wide, itself cut
//     in three round lobes, each with two or three scallops.
//
// How many stems a plant has, and how many leaves, are estimates: the
// photographs show one to three stems together.

(function () {
  // What differs between the kinds, in metres (the Red Columbine is to come as
  // a second row). `spur`: the middle of the tube and its half width, from its
  // mouth to the end of its hook: [how far out from the flower's middle, how
  // far forward, how wide].
  const KINDS = {
    'aquilegia brevistyla': {
      green: '#69993f', under: ['#c3d2c4', 0.5], dry: '#6f6150', dead: '#75695c',
      basal: { n: [20, 18, 7], len: [0.03, 0.04], reach: [0.06, 0.4], rise: [0.46, 0.14], set: [1.4, 0.9], be: [0.45, 0], stalk: 0.0009 },
      wedge: { half: 0.8, cut: 0.42, scallop: 0.17, droop: 0.22, cup: 0.16 },
      stems: [6, 5, 4], reach: 0.3, short: 0.38, set: 1.3, thick: [0.0015, 0.0007], each: [4, 3], node: [0.5, 0.7], head: { wide: 0.055, deep: 0.3 },
      stem: ['#74734a', '#7b5054'],
      sepal: { len: 0.0176, wid: 0.0082, lean: [0.8, 1.34], col: ['#6143a8', '#7646ab', '#91599f'], pale: '#c4b3d6', tip: '#98365c' },
      spur: { path: [[0.0044, 0.0018, 0.0028], [0.0045, -0.001, 0.0019], [0.0048, -0.0038, 0.00125], [0.0047, -0.0064, 0.0009], [0.0038, -0.0082, 0.00068], [0.0025, -0.0084, 0.0006], [0.0018, -0.0073, 0.0009]],
              col: ['#8579c8', '#574cb4'] },
      blade: { len: 0.0092, flare: 0.003, inside: ['#2c1b6e', '#57469c', '#f2eedf'], outside: ['#857bca', '#cfc6df', '#efeadb'] },
      stamens: { n: 26, len: 0.0096, spread: 0.24, thread: '#e2e2b4', anther: '#dfc55c', green: '#8a9a3c' },
      bud: { col: ['#55507a', '#4a3f52', '#7f8a56'], knob: '#6a60ac' },
      pod: { len: 0.0158, rad: 0.002, col: ['#a6b750', '#b89a84', '#8b7c6a'], beak: ['#8f5a3c', '#8c5a58', '#63554a'] },
    },
  };
  let T = KINDS['aquilegia brevistyla'];
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const _UP = [0, 1, 0];
  const flat = (az) => [Math.cos(az), 0, Math.sin(az)];
  const square = (up, d) => _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d))));

  // A line from `a`, setting off along `da`, to `b`: a stalk to where its end is wanted.
  function arc(a, da, b, n) {
    const m = _hdAdd(a, _hdMul(da, _hdLen(_hdSub(b, a)) * 0.5)), out = [];
    for (let i = 0; i <= n; i++) { const t = i / n; out.push(_hdLerp(_hdLerp(a, m, t), _hdLerp(m, b, t), t)); }
    return out;
  }
  // A leaf's own green, no two alike.
  function green(q) { const s = 0.82 + 0.3 * q(), y = 0.16 * (q() - 0.5); return [s * (1 + 1.2 * y), s * (1 + 0.2 * y), s * (1 - y)]; }

  // ── the leaf ────────────────────────────────────────────────────────────────
  // One wedge of a leaf from its foot `at` along `dir`, its face to `up`, `L`
  // long: cut in three, each lobe scalloped (E.cut 0: a plain oval).
  function wedge(B, at, dir, up, L, hue, dead, rnd) {
    const E = T.wedge, part = dead ? B.pig : B.leaf, side = _hdUnit(_hdCross(up, dir)), whole = B.whole(), own = dead && C(dead);
    const n = whole ? 12 : 6, fine = whole ? 3 : 1, rings = whole ? [0.42, 0.76] : [], half = E.half * (0.88 + 0.24 * rnd()), base = part.pos.length / 3;
    const droop = E.droop * (dead ? 3 : 0.3 + 1.4 * rnd()), cup = E.cup * (dead ? 4 : 1), cut = E.cut * (0.8 + 0.4 * rnd());
    const put = (t, u, rim) => {
      // How near to a cut between two lobes, 0 to 1; and which side of a scallop.
      const q = (u + 1) * 1.5, g = Math.max(0, 1 - Math.min(Math.abs(q - 1), Math.abs(q - 2)) / 0.4), s = Math.abs(Math.sin(q * Math.PI * 2));
      const r = t * (1 - 0.14 * u * u) * (1 - cut * g * g * Math.max(0, t - 0.3) / 0.7) * (rim ? 1 - E.scallop * (1 - s) : 1), th = u * half, X = r * Math.cos(th), Y = r * Math.sin(th);
      const h = cup * (Math.abs(Y) * 0.9 - 0.05 * g * t) - droop * X * X;
      const p = _hdAdd(at, _hdAdd(_hdMul(dir, X * L), _hdAdd(_hdMul(side, Y * L), _hdMul(up, h * L)))), v = 0.88 + 0.15 * t - 0.05 * g * t;
      p[1] = Math.max(dead ? 0.009 : 0.002, p[1]);
      if (own) return _hdVert(part, p, handLit(_hdMul(own, v * hue[1]), 0.25), 9, 0);
      // Its veins fan from the foot. `u` keeps to one side of nought, where the shader would put a midrib and fold the wedge on it.
      _hdVert(part, p, [hue[0] * v * (rim ? 1.06 : 0.97), hue[1] * v * (rim ? 0.95 : 1), hue[2] * v * 0.92], 0.76 + 0.6 * u, 2 + t);
    };
    put(0, 0);
    for (const t of rings) for (let c = 0; c <= n; c++) put(t, 2 * c / n - 1);
    for (let c = 0; c <= n * fine; c++) put(1, 2 * c / (n * fine) - 1, 1);
    let from = base + 1;
    if (!rings.length) { for (let c = 0; c < n; c++) part.idx.push(base, from + c, from + c + 1); return; }
    for (let c = 0; c < n; c++) part.idx.push(base, from + c, from + c + 1);
    for (let k = 1; k < rings.length; k++, from += n + 1) for (let c = 0; c < n; c++) { const a = from + c, e = a + n + 1; part.idx.push(a, e, a + 1, a + 1, e, e + 1); }
    const rim = from + n + 1;
    for (let c = 0; c < n; c++) {
      const a = from + c, r = rim + 3 * c;
      part.idx.push(a, r, r + 1, a, r + 1, a + 1, a + 1, r + 1, r + 2, a + 1, r + 2, r + 3);
    }
  }
  // Three wedges from one point; `twice`: three such on stalks of their own.
  function thirds(B, at, dir, up, L, twice, hue, dead, rnd) {
    for (const s of [0, 1, -1]) {
      const a = s * (twice ? 1.05 : 1.12) * (0.88 + 0.24 * rnd()), d = _hdUnit(_hdAdd(_hdTurn(dir, up, a), _hdMul(up, 0.35 * (rnd() - 0.4)))), f = square(up, d);
      if (!twice) { wedge(B, at, d, f, L * (s ? 0.88 : 1) * (0.88 + 0.24 * rnd()), _hdMul(hue, 0.93 + 0.14 * rnd()), dead, rnd); continue; }
      const line = handPath(at, d, _hdUnit(_hdAdd(d, _hdMul(up, -0.25))), L * (s ? 0.85 : 1.2) * (0.8 + 0.4 * rnd()), B.n(2, 1), 1), e = line[line.length - 1];
      handTube(B.pig, line, T.basal.stalk * 0.6, 3, handLit(dead ? C(dead) : C('#8f9a5c'), 0.2));
      if (B.whole()) thirds(B, e, d, f, L, false, _hdMul(hue, 0.94 + 0.12 * rnd()), dead, rnd);
      else wedge(B, e, d, f, L * 1.35, hue, dead, rnd);
    }
  }
  // A small plain leaflet, one of the two or three at a fork.
  function oval(B, at, dir, up, len, hue) {
    handSheet(B.leaf, at, dir, up, { len: len, wid: len * 0.46, rows: 3, cols: 2, profile: handOutline(0.42, 0.25, 0.85, 0.9), bend: [0.15, -0.4], cup: 0.4, uv: 'leaf',
                                     col: (x, u) => [hue[0] * (0.9 + 0.12 * Math.abs(u)), hue[1] * 0.96, hue[2] * 0.9] });
  }

  // ── the flower ──────────────────────────────────────────────────────────────
  // One petal: its blade round the tube's mouth, higher on the outer side, and
  // the tube running back to the end of its hook. `r` is the way out from the
  // flower's middle, `s` the flower's size. Its under face is the tube's inside.
  function petal(B, o, ax, r, s, rnd) {
    const G = T.blade, S = T.spur, P = B.pig, path = S.path, b = _hdCross(_hdMul(ax, -1), r), n = 16, m = 8, rows = [1, 0.62, 0.3], base = P.pos.length / 3;
    const long = G.len * (0.9 + 0.2 * rnd()), flare = G.flare * (0.6 + 0.8 * rnd()), inn = G.inside.map(C), out = G.outside.map(C), tube = S.col.map(C), [R0, A0, W0] = path[0];
    const at = (R, A, w) => _hdAdd(o, _hdMul(_hdAdd(_hdMul(r, R), _hdAdd(_hdMul(ax, A), _hdMul(b, w))), s));
    const three = (c, t) => (t < 0.32 ? handMix(c[0], c[1], t / 0.32) : handMix(c[1], c[2], (t - 0.32) / 0.22));
    for (const x of rows) {
      for (let j = 0; j < n; j++) {
        const a = j / n * 6.2832, g = Math.pow(0.5 + 0.5 * Math.cos(a), 0.7), w = W0 * (1 + 0.22 * x), t = x * g, ruff = x === 1 ? 0.0005 * Math.sin(4 * a + 9000 * long) * g : 0;
        const p = at(R0 + Math.cos(a) * w + flare * x * x * g + ruff, A0 + long * t - 0.35 * flare * x * x * g * g - ruff, Math.sin(a) * w * (1 + 0.16 * x));
        // Its edge is pale all the way round, a thread of it on the side of the stamens.
        _hdVert(P, p, handLit(three(out, t), 0.7), 9, 0, three(inn, x === 1 ? Math.max(t, 0.47) : t));
      }
    }
    path.forEach((q, i) => {
      const u = path[Math.max(0, i - 1)], v = path[Math.min(path.length - 1, i + 1)], dr = v[0] - u[0], da = v[1] - u[1], l = Math.hypot(dr, da) || 1, k = i / (path.length - 1);
      for (let j = 0; j < m; j++) {
        const a = j / m * 6.2832, c = Math.cos(a) * q[2];
        _hdVert(P, at(q[0] - da / l * c, q[1] + dr / l * c, Math.sin(a) * q[2]), handLit(handMix(tube[0], tube[1], k), 0.35), 9, 0, _hdMul(inn[0], Math.max(0.4, 1 - 0.25 * i)));
      }
    });
    // The blade's rim is round, sixteen to the turn; the tube has half as many.
    const ring = (from, count, k) => { for (let j = 0; j < k; j++) { const a = from + j, e = from + (j + 1) % k; P.idx.push(a, e, a + count, e, e + count, a + count); } };
    for (let i = 0; i < rows.length - 1; i++) ring(base + i * n, n, n);
    const low = base + (rows.length - 1) * n, top = low + n;
    for (let j = 0; j < m; j++) { const a = low + 2 * j, q = top + j, q1 = top + (j + 1) % m; P.idx.push(a, a + 1, q, a + 1, low + (2 * j + 2) % n, q1, a + 1, q1, q); }
    for (let i = 0; i < path.length - 1; i++) ring(top + i * m, m, m);
  }
  // A flower at `o`, opening along `ax`, `s` of its size; `open` 0 to 1: how wide its sepals are spread.
  function bloom(B, o, ax, s, open, rnd) {
    const P = B.pig, K = T.sepal, c = K.col.map(C), pale = C(K.pale), red = C(K.tip), spin = rnd() * 6.283, A = T.stamens;
    if (!B.whole()) {
      const R = K.len * s * Math.sin(K.lean[0] + (K.lean[1] - K.lean[0]) * open), up = K.len * s * Math.cos(K.lean[0] + (K.lean[1] - K.lean[0]) * open);
      handStar(P, o, ax, spin, 5, [R * 1.1, up], [R * 0.45, up * 0.4], handLit(c[0], 0.4), handLit(c[1], 0.4));
      handStar(P, _hdAdd(o, _hdMul(ax, 0.004 * s)), ax, spin + 0.63, 5, [0.0092 * s, 0.006 * s], [0.006 * s, 0.004 * s], handLit(C(A.anther), 0.4), handLit(C(T.blade.inside[2]), 0.5));
      for (let k = 0; k < 5; k++) { const f = handRing(ax, spin + 0.63 + k * 1.2566, 2.8); handPod(P, _hdAdd(o, _hdMul(f.r, 0.004 * s)), f.t, 0.0085 * s, 0.0016 * s, 0.2, handLit(C(T.spur.col[0]), 0.3), handLit(C(T.spur.col[0]), 0.3), handLit(C(T.spur.col[1]), 0.3)); }
      return;
    }
    const outline = handOutline(0.5, 0.1, 0.95, 1.4);       // narrow at the foot, where it passes between two spurs
    for (let k = 0; k < 5; k++) {
      const az = spin + k * 1.2566, f = handRing(ax, az + 0.628, K.lean[0] + (K.lean[1] - K.lean[0]) * open + 0.24 * (rnd() - 0.5)), turn = 0.5 * (rnd() - 0.35), tw = 0.5 * (rnd() - 0.5), m = rnd() * 6.283;
      handSheet(P, _hdAdd(o, _hdAdd(_hdMul(f.r, 0.0014 * s), _hdMul(ax, -0.0026 * s))), f.t, f.n, {
        len: K.len * s * (0.92 + 0.16 * rnd()), wid: K.wid * s * (0.92 + 0.16 * rnd()), rows: 8, cols: 2, profile: outline, bend: (x) => 0.15 - turn * x * x, cup: 0.45, twist: (x) => tw * x,
        col: (x, u) => {
          const blot = Math.max(0, Math.sin(11 * x + 3 * u + m) * Math.sin(7 * x - 5 * u + 2 * m)) * Math.max(0, x - 0.25) * 1.7;
          return handLit(handMix(handMix(x < 0.45 ? handMix(c[0], c[1], x / 0.45) : handMix(c[1], c[2], (x - 0.45) / 0.55), pale, blot), red, Math.max(0, (x - 0.8) / 0.2)), 0.55);
        },
        back: (x, u) => handMix(handMix(c[0], c[1], x), pale, 0.18 + 0.22 * Math.abs(u)) });
      petal(B, o, ax, handRing(ax, az, 1.57).r, s, rnd);
    }
    // The tuft in the middle.
    for (let i = 0; i < A.n; i++) {
      const v = Math.sqrt((i + 0.5) / A.n), f = handRing(ax, i * 2.39996, v * A.spread * (0.8 + 0.5 * rnd())), a = _hdAdd(o, _hdMul(f.r, 0.0012 * s * v)), l = A.len * s * (0.82 + 0.26 * rnd());
      const e = _hdAdd(a, _hdMul(f.t, l)), side = _hdMul(_hdCross(f.t, f.n), 0.00022 * s), at = P.pos.length / 3, tc = handLit(C(A.thread), 0.4);
      for (const p of [_hdSub(a, side), _hdAdd(a, side), e]) _hdVert(P, p, tc, 9, 0);
      P.idx.push(at, at + 1, at + 2);
      const h = 0.0021 * s, w = 0.00052 * s, gold = _hdMul(C(A.anther), 0.88 + 0.24 * ((i * 0.618) % 1));
      handLathe(P, e, _hdUnit(_hdAdd(f.t, _hdMul(f.r, 0.9 * ((i * 0.382) % 1)))), [[0, w * 0.6], [h * 0.6, w], [h, w * 0.4]], 4, () => handLit(gold, 0.3));
    }
    for (let k = 0; k < 5; k++) { const f = handRing(ax, spin + k * 1.2566, 0.12); handSliver(P, _hdAdd(o, _hdMul(f.r, 0.0008 * s)), f.t, _hdCross(f.t, f.n), A.len * 0.95 * s, 0.0011 * s, 0, handLit(C(A.green), 0.3), handLit(C(A.thread), 0.3)); }
  }
  // A bud: an egg drawn to a point, hanging, its five spurs still short knobs.
  function bud(B, o, ax, s, rnd) {
    const P = B.pig, K = T.bud, c = K.col.map(C), q = 0.0010 * s, spin = rnd() * 6.283;
    handLathe(P, o, ax, [[0, 1.4 * q], [1.6 * q, 3.2 * q], [6 * q, 4 * q], [11 * q, 3.1 * q], [15.5 * q, 1.1 * q], [18 * q, 0]], B.n(10, 5),
              (k, a) => handLit(_hdMul(k < 0.5 ? handMix(c[0], c[1], k * 2) : handMix(c[1], c[2], k * 2 - 1), B.whole() ? 1 + 0.3 * Math.cos(5 * a) : 1), 0.25));
    for (let k = 0; k < (B.whole() ? 5 : 0); k++) {
      const f = handRing(ax, spin + k * 1.2566, 2.75);
      handPod(P, _hdAdd(o, _hdAdd(_hdMul(f.r, 2.8 * q), _hdMul(ax, 1.4 * q))), f.t, 5.2 * q, 1.1 * q, 0.6, handLit(C(K.knob), 0.3), handLit(C(K.knob), 0.3), handLit(_hdMul(C(K.knob), 0.7), 0.3));
    }
  }
  // Five pods upright, joined at the foot, their beaks turned out. `ripe`: 0 green, 1 pinkish tan; `old`: dry, and open at the top.
  function pods(B, o, ax, s, ripe, old, rnd) {
    const K = T.pod, P = B.pig, body = old ? C(K.col[2]) : handMix(C(K.col[0]), C(K.col[1]), ripe), beak = old ? C(K.beak[2]) : handMix(C(K.beak[0]), C(K.beak[1]), ripe), spin = rnd() * 6.283;
    const w = [0.45, 1, 1.05, 0.7, 0.18, 0.05];
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + k * 1.2566, (old ? 0.24 : 0.07) + 0.06 * rnd()), g = handRing(ax, spin + k * 1.2566, old ? 0.9 : 0.5), L = K.len * s * (0.9 + 0.2 * rnd()), a = _hdAdd(o, _hdMul(f.r, 0.0013 * s));
      const pts = [a, _hdAdd(a, _hdMul(f.t, L * 0.3)), _hdAdd(a, _hdMul(f.t, L * 0.68)), _hdAdd(a, _hdMul(f.t, L))];
      pts.push(_hdAdd(pts[3], _hdMul(g.t, L * 0.1)), _hdAdd(pts[3], _hdAdd(_hdMul(g.t, L * 0.2), _hdMul(f.r, L * 0.05))));
      const line = B.whole() ? pts : [pts[0], pts[1], pts[3], pts[5]], wd = B.whole() ? w : [0.45, 1, 0.7, 0.05];
      handTube(P, line, (q) => K.rad * s * wd[Math.round(q * (line.length - 1))], B.n(5, 3), (q) => handLit(q > 0.7 ? beak : _hdMul(body, 0.9 + 0.25 * q), 0.3));
    }
  }

  // ── the plant, by stage ─────────────────────────────────────────────────────
  // `what`: what a stalk carries, by how old it is (0 the first of its stem to
  // open, 1 the last), its stem and its place.
  const STAGES = {
    leaf:   {},
    budded: { tall: 0.86, what: () => 'bud' },
    flower: { tall: 1, what: (a, i, k) => (k === 0 && i % 2 ? 'pod' : a > 0.9 && i % 3 ? 'bud' : 'open') },
    late:   { tall: 1, what: (a, i, k) => (a > 0.6 || (k === 1 && i % 2) ? 'open' : 'pod') },
    seed:   { tall: 1, what: () => 'ripe' },
    dry:    { tall: 0.95, lie: 1, what: () => 'dry' },
  };

  function rosette(B, o, v, dry) {
    const rnd = o.rnd, E = T.basal, n = B.n(E.n[v], E.n[2]);
    for (let i = dry ? n - Math.min(n, 4) : 0; i < n; i++) {
      const q = mulberry32(Math.floor(rnd() * 1e9)), az = i * 2.39996 + 0.5 * (q() - 0.5), s = Math.sqrt((i + 0.6) / n), at = (p) => p[0] + (p[1] - p[0]) * s;
      const r = o.W * at(E.reach) * (0.85 + 0.3 * q()), L = (E.len[0] + (E.len[1] - E.len[0]) * q()) * (dry ? 0.7 : 1);
      const to = [Math.cos(az) * r, dry ? 0.02 : o.H * at(E.rise) * (0.8 + 0.4 * q()), Math.sin(az) * r];
      const line = arc([Math.cos(az) * 0.008, 0.003, Math.sin(az) * 0.008], handDir(az, dry ? 0.3 : at(E.set)), to, B.n(6, 2)), dir = handDir(az + 0.6 * (q() - 0.5), dry ? 0 : at(E.be) + 0.4 * (q() - 0.5));
      handTube(B.pig, line, (k) => E.stalk * (1 - 0.35 * k), B.n(4, 3), (k) => handLit(dry ? C(T.dry) : handMix(C(T.stem[1]), C('#8f9a5c'), Math.min(1, 1.6 * k)), 0.2));
      thirds(B, to, dir, square(_hdTurn(_UP, dir, 0.6 * (q() - 0.5)), dir), L, true, green(q), dry ? T.dry : '', q);
    }
  }

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, dry = !!S.lie, v = o.v ? 1 : 0, whole = B.whole();
    rosette(B, o, v, dry);
    if (!S.what) return;
    const n = B.n(T.stems[v], T.stems[2]), wood = C(T.dead);
    for (let i = 0; i < n; i++) {
      const az = i * 2.39996 + 0.5 * rnd(), r = W * T.reach * Math.sqrt((i + 0.3) / n), top = H * S.tall * (1 - T.short * (i / n) * (0.6 + 0.6 * rnd())), hue = rnd();
      // Olive on one stem, purple-brown on the next.
      const c0 = handMix(C(T.stem[0]), C(T.stem[1]), 0.6 * hue), c1 = handMix(C(T.stem[0]), C(T.stem[1]), 0.35 + 0.65 * hue), col = (k) => handLit(dry ? wood : handMix(c0, c1, k), 0.15);
      const way = (a, d, y) => [Math.cos(az) * r * y / top + Math.cos(a) * d, y, Math.sin(az) * r * y / top + Math.sin(a) * d], spin = rnd() * 6.283;
      const nodes = [way(spin, 0.01, top * T.node[0]), way(spin + 2, 0.018, top * T.node[1])];
      const one = arc([Math.cos(az) * 0.01, 0.003, Math.sin(az) * 0.01], handDir(az + rnd() - 0.5, T.set), nodes[0], B.n(7, 3)), d0 = _hdUnit(_hdSub(one[one.length - 1], one[one.length - 2]));
      const two = arc(nodes[0], d0, nodes[1], B.n(4, 1)), d1 = _hdUnit(_hdSub(two[two.length - 1], two[two.length - 2]));
      handTube(B.pig, one, (k) => T.thick[0] + (T.thick[1] * 1.3 - T.thick[0]) * k, B.n(5, 3), (k) => col(0.6 * k));
      handTube(B.pig, two, T.thick[1] * 1.15, B.n(5, 3), (k) => col(0.6 + 0.2 * k));
      if (!dry) {
        const a = spin + 4 * rnd(), f = handDir(a, 0.5), q = green(rnd);
        // A leaf at the lower fork, on the taller stems one below it, and plain ovals at the upper fork.
        const e = _hdAdd(nodes[0], _hdMul(f, 0.012));
        handTube(B.pig, [nodes[0], e], T.basal.stalk * 0.7, 3, col(0.5));
        thirds(B, e, handDir(a, 0.1), square(_UP, handDir(a, 0.1)), 0.027 * (0.85 + 0.3 * rnd()), false, q, '', rnd);
        if (whole) {
          const g = handAlong(one, 0.5), b = a + 2.6, h = _hdAdd(g.at, _hdMul(handDir(b, 0.7), 0.03));
          handTube(B.pig, [g.at, h], T.basal.stalk * 0.7, 3, col(0.4));
          thirds(B, h, handDir(b, 0.1), square(_UP, handDir(b, 0.1)), 0.024, i % 2 === 0, green(rnd), '', rnd);
          for (let k = 0; k < 3; k++) oval(B, nodes[1], handDir(a + 1 + k * 1.9, 0.35), _UP, 0.019 * (0.8 + 0.4 * rnd()), green(rnd));
        }
      }
      const many = Math.max(2, T.each[v] + Math.round(1.6 * rnd() - 0.6));
      for (let k = 0; k < many; k++) {
        const what = S.what(many > 1 ? k / (many - 1) : 0, i, k), a = spin + k * 2.39996, up = what === 'pod' || what === 'ripe' || what === 'dry', size = 0.9 + 0.2 * rnd(), hold = up ? 0.021 : 0.006;
        const p = way(a, T.head.wide * Math.sqrt((k + 0.4) / many), top * (1 - T.head.deep * (k + 0.5 * rnd()) / many) - hold), from = k % 2 ? 0 : 1;
        const d = from ? d1 : d0, line = arc(nodes[from], _hdUnit(_hdAdd(_hdMul(d, 1.2), _hdMul(flat(a), 0.5))), p, B.n(6, 1)), g = _hdUnit(_hdSub(p, line[line.length - 2]));
        handTube(B.pig, line, T.thick[1] * 0.8, B.n(4, 3), (q) => col(0.8 + 0.2 * q));
        if (whole && !dry) {
          const m = handAlong(line, 0.58), t = rnd() * 6.283;
          for (const s of [0, 3.1]) oval(B, m.at, handDir(t + s, 0.6), _UP, 0.0085 * (0.7 + 0.6 * rnd()), green(rnd));
        }
        // A pod stands up; a flower hangs, looks out, and now and then up; a bud hangs.
        if (up) { pods(B, p, _hdUnit(_hdLerp(g, _UP, 0.6)), size, what === 'pod' ? 0.15 * rnd() : 0.25 + 0.7 * rnd(), what === 'dry', rnd); continue; }
        const q = rnd(), el = what === 'bud' ? -1.2 : q < 0.45 ? -0.85 + 0.4 * rnd() : q < 0.85 ? -0.25 + 0.45 * rnd() : 0.7, face = handDir(a + 1.6 * (rnd() - 0.5), el);
        const neck = handPath(p, g, face, what === 'bud' ? 0.013 : 0.011, B.n(4, 1), 1), e = neck[neck.length - 1];
        handTube(B.pig, neck, T.thick[1] * 0.7, B.n(4, 3), col(1));
        if (what === 'bud') bud(B, e, face, size * (0.7 + 0.35 * rnd()), rnd);
        else bloom(B, e, face, size, el < -0.4 ? 0.35 + 0.45 * rnd() : 0.7 + 0.3 * rnd(), rnd);
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 7);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.75) return 'flower';
    return ph <= 1 ? 'late' : 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, under: KINDS[key].under, stage: stage,
      rises: { leaf: true }, build: (B, o) => { T = KINDS[key]; build(B, o); },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();
