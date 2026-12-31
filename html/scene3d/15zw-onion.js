// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Nodding Onion, made by hand (V4.83, F369) ───────────────────────────
// A tuft of soft keeled straps, arching and lying over, and out of it five or
// four smooth round stems, each bent right over in a crook just under its
// head: some twenty small bells on long thin stalks that all leave one point.
// A bell hangs while it is a bud and while it is open; as it goes over its
// stalk turns up, so that the finished head is a ball of papery cups.
// Every number is a row of `KINDS`, in metres where it is a length.
//
// What each photograph (iNaturalist, by id) gave:
//   538049810  a head from the side: the crook as tight as the bells are long,
//              a torn papery collar where the stalks leave it; six bells
//              hanging straight, the outer ones on stalks held out level and
//              the bell tipped down, an old one turned up; three broad outer
//              petals spread like hoods over three narrower that stay a cup,
//              a darker line down each; pale threads half as long as the bell
//              past its mouth, tan at the ends; stalks dark red-purple.
//   120632     another, blush white: seventeen hanging, five gone over and
//              turned up, shut again to an egg with a crown of points and the
//              style standing out of it.
//   417940699  a head in full turned-up age: a ball of two dozen cream cups.
//   89503262   the pods in a hand: green, three-lobed, in torn paper; the
//              outer stalks bent up like a J.
//   45727133   closer: round pods, pale green flushed pink and dimpled, the
//              petals' tips curled out over them; small ones that failed among
//              them; the stem gone straw-orange, its crook still there.
//   469015024  a clump in spring: four or five shoots of six straps, blue-green,
//              lying out every way, a few gone pink and tan from the tip; last
//              year's stems standing over them, tan, crooks and all, with
//              heads of grey-white paper.
//   195708634  another in a pot, fuller and more upright, the straps keeled.
//
// Estimated, no photograph showing it: the black seed in a split pod, the bud
// in its papery wrap in spring, and how many heads a plant of this size holds.
// One photograph in flower is lilac and the other blush white: the bells here
// are between them.
//
// Triangles (V4.83): an open bell is 440 with its stalk, a bud 310, a pod 170,
// a strap 48. In flower a plant is 45,000, nine tenths of it the bells.

(function () {
  const KINDS = {
    'allium cernuum': {
      green: '#67906c', under: ['#93ab8a', 0.45],
      // A strap (m): how long, how wide; gone over from its tip.
      strap: { long: [0.19, 0.29], wide: 0.0078, old: ['#7c9a6c', '#b9a06f', '#c99f8b'], dead: ['#b49c6c', '#94794e', '#c9b68c'], foot: '#d9d9ba' },
      // A stem: from its foot up; in fruit; dead. Its crook: how tight, how far down after it.
      stem: { thick: [0.0017, 0.00115], live: ['#7d9a5c', '#6f7a4a', '#6b3f56'], ripe: ['#b0a260', '#c69a55', '#c98f52'], dead: ['#94887a', '#7f7264', '#9c9083'], crook: 0.0055, drop: 0.0045 },
      collar: ['#ece6ee', '#cdbfd2'],
      head: { many: 22, stalk: [0.0165, 0.0225], thick: 0.00045, live: ['#94606c', '#7d4058'], ripe: ['#a9a55e', '#b08c50'], dead: ['#c2b597', '#9a8a70'] },
      // A bell (m): its petals [long, wide], outer and inner; its colours outside from foot to edge, inside, the line down it.
      bell: { out: [0.0074, 0.0050], inn: [0.0082, 0.0046], foot: '#a663bb', skin: '#c583da', edge: '#deb3ea', face: '#e6c8ef', rib: '#94529f', thread: '#f2eaf6', gold: '#cf9a4a', brown: '#7d5a38', germ: '#9fb562',
        // and the two its photographs lie between, in the same order from its foot: lilac (538049810), blush (120632). No head goes all the way to either.
        lilac: ['#8157b8', '#a47fdc', '#c9b0ee', '#d6c6f2', '#6f479c'], blush: ['#cf8aa8', '#e8b9cc', '#f5dfe6', '#f8ebee', '#bd7f98'] },
      // Shut again: greener at the foot, where the pod swells.
      over: { foot: '#c9cba0', skin: '#e2cfe0', edge: '#efdcec', rib: '#b98ab4' },
      pod: { r: 0.0032, green: ['#93b062', '#b3c37c', '#c08468'], ripe: ['#cfc08c', '#e6dcb8', '#bda06a'], paper: ['#f3f1e4', '#cfd0a8'], seed: '#1d1b1c' },
      husk: ['#b9aea4', '#6f6460', '#94867a'],
      grow: { stems: [5, 4], extra: [1, 2], straps: [6, 5], dead: 4 },
    },
  };
  let T = KINDS['allium cernuum'];                      // the kind being built
  const _C = {};
  const C = (hex) => (Array.isArray(hex) ? hex : _C[hex] || (_C[hex] = handRgb(hex)));
  const three = (cols, x) => (x < 0.5 ? handMix(C(cols[0]), C(cols[1]), x * 2) : handMix(C(cols[1]), C(cols[2]), x * 2 - 1));
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's
  const DOWN = [0, -1, 0];

  // ── the bell ────────────────────────────────────────────────────────────────
  // How far off the flower's axis a petal heads, from its foot to its tip, and
  // how wide it is there: out of the foot across the axis, round, and along it.
  // The three outer ones of an open bell arch out like hoods and hang; the
  // three inner stay a cup.
  const AT = [0, 0.2, 0.45, 0.72, 0.92, 1], WIDE = { out: [0.36, 0.86, 1, 0.9, 0.5, 0], inn: [0.34, 0.8, 1, 0.92, 0.5, 0] };
  const WAY = {
    shut: { out: [1.45, 0.7, 0.06, -0.3, -0.7, -0.9], inn: [1.45, 0.66, 0.04, -0.28, -0.66, -0.85], cup: [1.15, 1.1] },
    open: { out: [1.5, 1.12, 0.78, 0.52, 0.36, 0.3], inn: [1.45, 0.64, 0.12, -0.1, -0.16, -0.1], cup: [0.95, 1.05] },
    over: { out: [1.45, 0.78, 0.1, -0.4, -0.3, 0.35], inn: [1.45, 0.76, 0.08, -0.38, -0.36, 0.1], cup: [1.1, 1.1] },
  };

  // One petal from the flower's foot at `o`, `az` round its axis `ax`: a sheet
  // cupped about the axis, its outside darker toward the foot, and down the
  // outside a darker line. `lift` opens it further (radians at its tip).
  function petal(P, o, ax, az, way, wide, long, w, cup, cols, lit, lift) {
    const r = handRing(ax, az, 0).r, side = _hdCross(ax, r), base = P.pos.length / 3, last = AT.length - 1, mid = [];
    const foot = C(cols.foot), skin = C(cols.skin), edge = C(cols.edge), face = C(cols.face || cols.edge);
    let c = _hdAdd(o, _hdMul(r, 0.0004)), x0 = 0, a0 = way[0];
    AT.forEach((x, i) => {
      const a = way[i] + lift * x, m = (a + a0) / 2, l = long * (x - x0), hw = 0.5 * w * wide[i], ph = cup * (0.3 + 0.7 * Math.min(1, x * 3));
      c = _hdAdd(c, _hdAdd(_hdMul(ax, Math.cos(m) * l), _hdMul(r, Math.sin(m) * l))); x0 = x; a0 = a;
      const inn = _hdSub(_hdMul(ax, Math.sin(a)), _hdMul(r, Math.cos(a)));
      for (const u of i === last ? [0] : [-1, -0.5, 0, 0.5, 1]) {
        const body = handMix(foot, skin, x * 2.4), tone = handMix(body, edge, u * u * 0.6 + 0.3 * x * x);
        _hdVert(P, _hdAdd(c, _hdAdd(_hdMul(side, hw * Math.sin(u * ph) / ph), _hdMul(inn, hw * (1 - Math.cos(u * ph)) / ph))),
                handLit(_hdMul(handMix(face, body, 0.35 * (1 - x)), lit), 0.75), 9, 0, _hdMul(tone, lit * (u ? 1 : 0.94)));
      }
      mid.push(_hdSub(c, _hdMul(inn, 0.00008)));
    });
    for (let i = 0; i < last; i++) for (let j = 0; j < 4; j++) {
      const a = base + i * 5 + j, e = base + (i + 1) * 5 + (i === last - 1 ? 0 : j);
      P.idx.push(a, e, a + 1); if (i < last - 1) P.idx.push(a + 1, e, e + 1);
    }
    // The line down its back.
    const b = P.pos.length / 3, ink = handLit(_hdMul(C(cols.rib), lit), 0.5), n = last - 1;
    for (let i = 0; i < n; i++) for (const s of [-1, 1]) _hdVert(P, _hdAdd(mid[i], _hdMul(side, s * 0.00015)), ink, 9, 0);
    _hdVert(P, mid[n], ink, 9, 0);
    for (let i = 0; i < n - 1; i++) { const a = b + 2 * i; P.idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    P.idx.push(b + 2 * n - 2, b + 2 * n - 1, b + 2 * n);
  }

  // The petals' colours of one head, `x` of the way to the lilac (below nought) or to the blush.
  function tinted(x) {
    const F = T.bell, to = x < 0 ? F.lilac : F.blush, out = {};
    ['foot', 'skin', 'edge', 'face', 'rib'].forEach((part, i) => { out[part] = handMix(C(F[part]), C(to[i]), Math.abs(x)); });
    return out;
  }

  // A flower at `o` whose mouth looks along `ax`, its petals of `tint`. how: 'shut' (a bud), 'open',
  // 'over' (closed again to an egg with a crown, its style standing out).
  function bell(B, o, ax, how, size, q, tint) {
    const F = T.bell, P = B.pig, s = size, spin = q() * 6.283, lit = 0.93 + 0.14 * q(), over = how === 'over', cols = over ? T.over : tint || F, L = F.inn[0] * s * 0.78, way = WAY[how];
    for (let k = 0; k < 6; k++) {
      const outer = k % 2 === 0, d = outer ? F.out : F.inn, open = how === 'open';
      petal(P, o, ax, spin + k * 1.0472 + 0.1 * (q() - 0.5), outer ? way.out : way.inn, outer ? WIDE.out : WIDE.inn, d[0] * s * (how === 'shut' ? 0.95 : 1), d[1] * s * (over ? 1.1 : 1), way.cup[outer ? 0 : 1], cols,
            lit * (0.95 + 0.1 * q()), open ? (outer ? 0.7 * (q() - 0.45) : 0.16 * (q() - 0.5)) : 0.1 * (q() - 0.5));
    }
    if (how === 'shut') return;
    const thread = handLit(C(F.thread), 0.6), u = _hdPerp(ax), v = _hdCross(ax, u);
    const out = (a, r) => _hdAdd(_hdMul(u, Math.cos(a) * r), _hdMul(v, Math.sin(a) * r));
    // The style; and, while it is open, six threads past the mouth, each its own length, with an anther across its end.
    const from = _hdAdd(o, _hdMul(ax, L * 0.45)), lean = q() * 6.283;
    handTube(P, [from, _hdAdd(o, _hdAdd(_hdMul(ax, L + (over ? 0.0058 : 0.004) * s), out(lean, 0.0008 * s)))], (k) => 0.00028 - 0.00008 * k, 3, thread);
    if (over) { for (let k = 0; k < 2; k++) handSliver(P, from, _hdUnit(_hdAdd(ax, out(lean + 2 + k, 0.2))), _hdPerp(ax), L * 0.95, 0.00035, 0, thread, handLit(C(F.brown), 0.3)); return; }
    handStar(P, _hdAdd(o, _hdMul(ax, L * 0.5)), ax, spin, 5, [0.0013 * s, -L * 0.25], null, handLit(C(F.germ), 0.4), handLit(C(F.germ), 0.4));
    for (let k = 0; k < 6; k++) {
      const a = spin + 0.5 + k * 1.0472, late = q() < 0.5, e = _hdAdd(o, _hdAdd(_hdMul(ax, L + (0.0002 + 0.0042 * q()) * s), out(a, (0.0011 + 0.0016 * q()) * s)));
      handTube(P, [_hdAdd(from, out(a, 0.0008 * s)), e], (x) => 0.00025 - 0.00008 * x, 3, thread);
      const lie = _hdUnit(_hdAdd(out(a + 1.2 + q(), 1), _hdMul(ax, 1.1 * q()))), gold = handLit(C(F.gold), 0.4), brown = handLit(C(F.brown), 0.3);
      if (late) handPod(P, _hdSub(e, _hdMul(lie, 0.0005 * s)), lie, 0.0011 * s, 0.00042 * s, 0.5, brown, gold, brown);
      else handLathe(P, _hdSub(e, _hdMul(lie, 0.0009 * s)), lie, [[0, 0.0002 * s], [0.0006 * s, 0.00052 * s], [0.0014 * s, 0.00048 * s], [0.002 * s, 0]], 4, (x) => (x < 0.5 ? gold : handLit(_hdMul(C(F.gold), 1.15), 0.4)));
    }
  }

  // ── the pod ─────────────────────────────────────────────────────────────────
  // One in the paper of its flower at `o`, looking along `ax`: round, three
  // lobes, a dimple in its top flecked with rust; the six petals round it torn,
  // their ends curled out over it. ripe: open in three, straw, black seed in it.
  function pod(B, o, ax, ripe, size, q) {
    const K = T.pod, P = B.pig, s = size, R = K.r * s, spin = q() * 6.283, tones = ripe ? K.ripe : K.green, u = _hdPerp(ax), v = _hdCross(ax, u);
    const way = (a) => _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a))), base = P.pos.length / 3;
    const rings = ripe ? [[0, 0.25], [0.42, 0.95], [0.84, 1.14], [1.1, 1.3]] : [[0, 0.25], [0.4, 0.86], [1.05, 1.04], [1.68, 0.7], [1.66, 0.14]];
    rings.forEach(([h, r], i) => { for (let j = 0; j < 9; j++) {
      const a = spin + j * 0.69813, three3 = Math.cos(3 * j * 0.69813), top = i / (rings.length - 1), seam = 1 + 0.1 * three3, tall = ripe && i === 3 ? 0.4 * three3 : 0;
      _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(ax, (h + tall) * R), _hdMul(way(a), r * R * (1 + 0.1 * three3)))),
              handLit(_hdMul(handMix(handMix(C(tones[0]), C(tones[1]), top), C(tones[2]), ripe ? 0.4 * top : top * top * (0.1 + 0.75 * q())), seam), 0.3), 9, 0, ripe ? _hdMul(C(tones[1]), 0.85) : null);
    } });
    for (let i = 0; i < rings.length - 1; i++) for (let j = 0; j < 9; j++) { const a = base + i * 9 + j, b = base + i * 9 + (j + 1) % 9; P.idx.push(a, b, a + 9, b, b + 9, a + 9); }
    const coal = handLit(C(K.seed), 0);
    if (ripe) for (let j = 0; j < 4; j++) { const a = spin + 0.5 + j * 1.7, p = _hdAdd(o, _hdAdd(_hdMul(ax, R * (0.7 + 0.25 * q())), _hdMul(way(a), R * 0.5))); handPod(P, p, _hdUnit(_hdAdd(way(a + 1.6), _hdMul(ax, 0.9 * q()))), R * 0.95, R * 0.36, 0.5, coal, coal, coal); }
    for (let k = 0; k < 6; k++) paper(P, o, ax, spin + 0.35 + k * 1.0472 + 0.3 * (q() - 0.5), R, 0.0078 * s * (0.72 + 0.4 * q()), 0.0038 * s, K.paper, q);
    handSliver(P, _hdAdd(o, _hdMul(ax, R * 1.6)), _hdUnit(_hdAdd(ax, _hdMul(way(q() * 6.283), 0.4))), _hdPerp(ax), 0.0042 * s, 0.0003, 0, handLit(C(K.paper[1]), 0.5), handLit(C(K.paper[1]), 0.5));
  }

  // A dry petal hugging a pod of radius `R`, creased down its middle, its end
  // drawn in and curled out.
  function paper(P, o, ax, az, R, long, wid, cols, q) {
    const curl = 0.3 + 1.4 * q(), r0 = handRing(ax, az, 0).r, side = _hdCross(ax, r0), at = P.pos.length / 3, tone = 0.86 + 0.24 * q(), skew = 0.6 * (q() - 0.5);
    let c = _hdAdd(o, _hdMul(r0, R * 0.25)), x0 = 0, a0 = 1.25;
    [[0, 0.45, 1.25], [0.32, 1, 0.42], [0.62, 0.95, -0.2], [0.82, 0.42, -0.1], [1, 0, curl]].forEach(([x, w, a], i) => {
      const f = handRing(ax, az, (a + a0) / 2), g = handRing(ax, az, a);
      c = _hdAdd(c, _hdAdd(_hdMul(f.t, long * (x - x0)), _hdMul(side, i > 2 ? skew * long * 0.2 : 0))); x0 = x; a0 = a;
      for (const e of i === 4 ? [0] : [-1, 0, 1]) _hdVert(P, _hdAdd(c, _hdAdd(_hdMul(side, e * w * wid / 2), _hdMul(g.n, e ? 0.2 * w * wid : -0.03 * wid))), handLit(_hdMul(handMix(C(cols[1]), C(cols[0]), 0.2 + x + 0.3 * Math.abs(e)), tone), 0.75), 9, 0);
    });
    for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) { const a = at + i * 3 + j, e = at + (i + 1) * 3 + (i === 3 ? 0 : j); P.idx.push(a, e, a + 1); if (i < 3) P.idx.push(a + 1, e, e + 1); }
  }

  // What stands through the winter: a crumpled wad of grey paper, the petals
  // torn, folded over one another and out.
  function husk(B, o, ax, size, q) {
    const spin = q() * 6.283, tone = 0.75 + 0.4 * q(), R = 0.0017 * size, bent = _hdUnit(_hdAdd(ax, [0.7 * (q() - 0.5), 0.5 * (q() - 0.5), 0.7 * (q() - 0.5)]));
    handLathe(B.pig, o, bent, [[0, 0.0006], [R, R], [R * 2.1, R * 0.7]], 6, (k, a) => handLit(_hdMul(C(T.husk[1]), tone * (0.8 + 0.3 * Math.sin(a * 2 + spin))), 0.2));
    for (let k = 0, n = 5 + Math.floor(q() * 3); k < n; k++) {
      const p = _hdAdd(o, _hdMul(bent, 0.0016 * size * q())), way = _hdUnit(_hdAdd(bent, [0.9 * (q() - 0.5), 0.7 * (q() - 0.5), 0.9 * (q() - 0.5)]));
      paper(B.pig, p, way, spin + k * 2.39996, R, 0.0066 * size * (0.45 + 0.7 * q()), 0.0036 * size * (0.6 + 0.5 * q()), [T.husk[k % 2 ? 0 : 2], T.husk[1]], q);
    }
  }

  // ── the head ────────────────────────────────────────────────────────────────
  // All its stalks leave the one point `at`, the crook's end, which looks along
  // `dir`. The first of them hang straight, the next stand out further and
  // further to level and their bells tip down; the oldest, in fruit all of
  // them, curve up. S: what share of them is what; `age` moves it on.
  function head(B, at, dir, S, age, q) {
    const K = T.head, whole = B.whole(), spin = q() * 6.283, n = Math.round(K.many * (0.86 + 0.28 * q())), F = T.bell, U = _hdPerp(dir), V = _hdCross(dir, U), hue = 1.1 * (q() - 0.5);
    const kind = S.husks ? 'dead' : S.pods > 0.9 ? 'ripe' : 'live', ink = (k) => handLit(handMix(C(K[kind][0]), C(K[kind][1]), k), 0.25);
    const shut = Math.max(0, (S.buds || 0) - age), old = (S.over || 0) + (S.pods || 0) + (S.husks || 0) + age * (S.buds ? 1 : 0);
    for (let i = 0; i < n; i++) {
      const k = (i + 0.5) / n, a = spin + i * 2.39996, mine = Math.max(0.001, k + 0.22 * (((i * 0.7548777 + 0.3) % 1) - 0.5));
      const what = mine >= 1 - old ? (S.husks ? 'husk' : S.pods && ((i * 0.618 + 0.1) % 1) < S.pods / Math.max(0.01, old) ? 'pod' : 'over') : mine < shut ? 'shut' : 'open';
      const up = what !== 'shut' && what !== 'open' && (S.pods > 0.9 || !S.husks || q() < 0.55);
      if (S.husks && q() < 0.42) continue;                            // some have fallen
      const r = _hdAdd(_hdMul(U, Math.cos(a)), _hdMul(V, Math.sin(a))), way = (t) => _hdUnit(_hdAdd(_hdMul(dir, Math.cos(t)), _hdMul(r, Math.sin(t))));
      const th = up && S.pods > 0.9 ? 0.75 + 2.2 * k : up ? 1.35 + 0.5 * q() : 0.08 + 1.95 * Math.pow(k, 0.95), long = (K.stalk[0] + (K.stalk[1] - K.stalk[0]) * q()) * (up ? 1.08 : 1);
      const d0 = way(th), d1 = up ? _hdUnit(_hdAdd(way(Math.min(3, th + 0.75)), [0, 0.55 + 0.5 * q(), 0])) : _hdUnit(_hdAdd(way(th * 0.86), [0, -0.12, 0]));
      const line = handPath(at, d0, d1, long, whole ? 4 : 1, up ? 0.8 : 1.3), e = line[line.length - 1];
      if (S.husks && whole) for (let j = 1; j < 4; j++) line[j] = _hdAdd(line[j], [0.0016 * (q() - 0.5), 0.0016 * (q() - 0.5), 0.0016 * (q() - 0.5)]);
      const ax = up ? _hdUnit(_hdAdd(d1, [0, 0.25, 0])) : _hdUnit(_hdAdd(way(th * 0.52), [0, -0.55, 0]));
      if (!whole) { handSliver(B.pig, line[0], d0, _hdPerp(d0), long, 0.0012, 0, ink(0), ink(1)); handKite(B.pig, e, ax, _hdPerp(ax), 0.0075, 0.007, 0.55, handLit(C(what === 'husk' ? T.husk[1] : what === 'pod' ? T.pod.green[0] : F.skin), 0.5), handLit(C(what === 'husk' ? T.husk[0] : what === 'pod' ? T.pod.paper[0] : F.edge), 0.5)); continue; }
      line.push(_hdAdd(e, _hdMul(_hdUnit(_hdAdd(d1, ax)), 0.0011)));
      handTube(B.pig, line, (x) => K.thick * (1 + 0.75 * Math.pow(x, 7)), 4, ink);
      const foot = line[line.length - 1];
      if (what === 'pod') pod(B, foot, ax, S.ripe && q() < S.ripe, q() < 0.22 ? 0.6 : 0.9 + 0.2 * q(), q);
      else if (what === 'husk') husk(B, foot, ax, 0.85 + 0.3 * q(), q);
      else bell(B, foot, ax, what, what === 'shut' ? 0.62 + 0.36 * q() : 0.92 + 0.16 * q(), q, tinted(hue + 0.3 * (q() - 0.5) + (what === 'shut' ? -0.12 : 0)));
    }
    // The torn paper it all came out of.
    if (whole) for (let j = 0; j < 4; j++) {
      const f = handRing(dir, spin + j * 1.7, 1.25 - 0.9 * q()), l = 0.0032 + 0.003 * q();
      handSheet(B.pig, _hdSub(at, _hdMul(dir, 0.0004)), f.t, f.n, { len: l, wid: 0.0034, rows: 2, cols: 2, profile: (x) => 0.75 + 0.35 * Math.sin(x * 5 + j), bend: -0.5, cup: 0.4, wave: { amp: 0.4, k: 1.4, ph: j }, col: (x) => handLit(handMix(C(kind === 'dead' ? T.husk[1] : T.collar[1]), C(kind === 'dead' ? T.husk[0] : T.collar[0]), x), 0.8) });
    }
  }

  // ── the leaf ────────────────────────────────────────────────────────────────
  // A strap from a shoot at `at`, going out `az` round it, first at `el` off
  // the ground and hanging by its end; where it comes down to the ground it
  // lies along it, and it reaches no further than `room`. `old`: gone pink and
  // tan from its tip; 'dead': withered, lying about.
  function strap(B, at, az, el, long, hang, room, q, old) {
    const L = T.strap, dead = old === 'dead', part = old ? B.pig : B.leaf, d = handDir(az, el), up = [-Math.cos(az) * Math.sin(el), Math.cos(el), -Math.sin(az) * Math.sin(el)], s = 0.86 + 0.26 * q(), roll = 1.2 * (q() - 0.5), from = 0.45 + 0.3 * q(), rows = B.n(12, 3), lie = 0.003 + 0.004 * q();
    // The way it heads, every half step: hung as it would hang, then laid on the ground.
    const heads = (l) => { let y = at[1], x = 0; const out = [el]; for (let i = 1; i <= 2 * rows; i++) { const step = l / (2 * rows); let a = el - hang * Math.pow(i / (2 * rows), 1.35); if (y + Math.sin(a) * step < lie) a = Math.asin(Math.max(-1, Math.min(1, (lie - y) / step))); y += Math.sin(a) * step; x += Math.cos(a) * step; out.push(a); } out.push(x); return out; };
    let way = heads(long);
    const far = way.pop();
    if (far > room) { long *= room / far; way = heads(long); way.pop(); }
    const tip = (x) => Math.max(0, (x - from) / (1 - from)), cols = L.old.map(C);
    return handSheet(part, at, d, up, {
      len: long, wid: L.wide * (dead ? 0.6 : 0.62 + 0.62 * q()), rows: rows, cols: B.n(2, 1),
      profile: (x) => (x < 0.12 ? 0.6 + 0.4 * x / 0.12 : Math.pow(Math.max(0, Math.cos(1.5708 * Math.pow((x - 0.12) / 0.88, 3.2))), 0.7)),
      bend: (x) => way[Math.round(Math.max(0, Math.min(1, x)) * 2 * rows)] - el, twist: (x) => roll * x, cup: dead ? 1.1 : 0.62, uv: 'par',
      col: !old ? (x, u) => { const m = s * (0.8 + 0.25 * x) * (u ? 1 : 0.86); return [m * (1 + 0.25 * Math.max(0, 0.12 - x) / 0.12), m, m * 0.96]; }
        : dead ? (x, u) => handLit(_hdMul(three(L.dead, (x + from) % 1), s * (u ? 1 : 0.8)), 0.3)
        : (x, u) => handLit(_hdMul(handMix(cols[0], handMix(cols[1], cols[2], tip(x) * 1.2), tip(x) * 2.2), s * (u ? 1 : 0.85)), 0.4) });
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  // By stage: how tall its stems (of what they will be); what share of a
  // head's flowers are buds, open, gone over, pods (`ripe`: split), or winter's
  // paper; `wrap`: the whole head still in its bud.
  const STAGES = {
    leaf:   {},
    budded: { tall: 0.6, wrap: 1 },
    bud:    { tall: 0.93, buds: 0.68, open: 0.32 },
    flower: { tall: 1, buds: 0.24, open: 0.56, over: 0.2 },
    late:   { tall: 1, buds: 0.02, open: 0.28, over: 0.36, pods: 0.34 },
    seed:   { tall: 1, pods: 1, ripe: 0.14 },
    dry:    { tall: 0.97, husks: 1 },
  };

  // A stem from `at`: up, leaning `lean` toward `az`, over in its crook toward
  // `to`, and a little down. Returns its line and the way its end looks.
  function stem(B, at, az, lean, to, tall, S, q) {
    const K = T.stem, whole = B.whole(), R = K.crook * (S.pods > 0.9 ? 1.5 : 1) * (0.85 + 0.4 * q()), tones = S.husks ? K.dead : S.pods > 0.9 ? K.ripe : K.live;
    const pts = handPath(at, handDir(az, 1.5708 - lean * 0.4), handDir(az, 1.5708 - lean * 1.5), Math.max(0.02, tall - R * 1.2), B.n(9, 3), 1.1), top = pts[pts.length - 1];
    const d = _hdUnit(_hdSub(top, pts[pts.length - 2])), side = _hdUnit(_hdSub([Math.cos(to), 0, Math.sin(to)], _hdMul(d, d[0] * Math.cos(to) + d[2] * Math.sin(to))));
    // Round the bend: from the way the stem was going to straight down, or past it.
    const past = Math.acos(Math.max(-1, Math.min(1, _hdDot(d, DOWN)))) + 0.12 * (q() - 0.5), n = B.n(9, 3);
    let c = top, a0 = 0;
    for (let j = 1; j <= n; j++) { const a = past * j / n, m = (a + a0) / 2; c = _hdAdd(c, _hdMul(_hdAdd(_hdMul(d, Math.cos(m)), _hdMul(side, Math.sin(m))), R * (a - a0))); a0 = a; pts.push(c); }
    const dir = _hdAdd(_hdMul(d, Math.cos(past)), _hdMul(side, Math.sin(past)));
    pts.push(_hdAdd(c, _hdMul(dir, K.drop)));
    const bent = 0.88;                                              // from about here up it is in the crook
    handTube(B.pig, pts, (k) => K.thick[0] + (K.thick[1] - K.thick[0]) * Math.min(1, k * 2.2) + (k < 0.12 ? 0.0011 * (1 - k / 0.12) : 0) + (k > 0.6 ? 0.00022 : 0), B.n(6, 3),
             (k) => handLit(k < 0.08 ? handMix(C(S.husks ? K.dead[2] : T.strap.foot), C(tones[0]), k / 0.08) : three(tones, Math.min(1, k < 0.4 ? k * 0.9 : 0.36 + (k - 0.4) * 1.8)), 0.12));
    return { pts, at: pts[pts.length - 1], dir, bent };
  }

  function build(B, o) {
    const G = T.grow, L = T.strap, rnd = o.rnd, H = o.H, W = o.W, v = o.v ? 1 : 0, whole = B.whole(), S = STAGES[o.stage] || STAGES.leaf, spin = rnd() * 6.283;
    const shoots = G.stems[v] + G.extra[v], tall = Math.min(1, H / 0.4), dead = !!S.husks;
    for (let i = 0; i < shoots; i++) {
      const q = own(rnd), az = spin + i * 2.39996, r = W * 0.17 * Math.sqrt((i + 0.35) / shoots), at = [Math.cos(az) * r, 0.0005, Math.sin(az) * r], turn = q() * 6.283;
      // Its straps in two ranks a little out of true, the inner upright, the outer lying over.
      const many = G.straps[v] + (q() < 0.4 ? 1 : 0);
      for (let j = 0; j < many; j++) {
        const k = j / (many - 1), out = az + (j % 2 ? 0.9 : -0.9) * (0.5 + 1.1 * q()) + (i < 2 ? turn + j * 2.4 : 0), lift = 0.004 + 0.02 * (1 - k) * q();
        if (!whole && j % 3 === 1) continue;
        const long = (L.long[0] + (L.long[1] - L.long[0]) * q()) * (0.75 + 0.25 * k) * tall * (dead ? 0.8 : 1), room = W * (0.5 + 0.18 * q());
        if (dead) { if (q() < 0.7) strap(B, [at[0], 0.004, at[2]], out, 0.25 + 0.3 * q(), long, 0.35 + 0.3 * q(), room * 0.86, q, 'dead'); continue; }
        strap(B, [at[0], lift, at[2]], out, 1.47 - 0.6 * k - 0.15 * q(), long, 0.5 + 1.25 * k + 0.45 * q(), room, q, k > 0.55 && q() < 0.3 ? 'old' : '');
      }
      if (!dead && whole && q() < 0.6) strap(B, [at[0], 0.003, at[2]], az + 2 * (q() - 0.5), 0.2, 0.09 + 0.05 * q(), 0.3, W * 0.5, q, 'dead');
      if (i >= G.stems[v] || !S.tall) continue;
      const lean = 0.05 + 0.2 * q(), t = stem(B, at, az + 0.8 * (q() - 0.5), lean, turn, H * S.tall * (i ? 0.78 + 0.2 * q() : 1), S, q);
      if (S.wrap) {
        // The head in its papery wrap: a pointed bud, hanging.
        handLathe(B.pig, _hdSub(t.at, _hdMul(t.dir, 0.001)), t.dir, [[0, 0.0012], [0.003, 0.0044], [0.009, 0.0052], [0.015, 0.0028], [0.022, 0]], B.n(8, 4), (k, a) => handLit(handMix(handMix(C('#b7c08a'), C('#e3cfd6'), k * 1.3), C('#b98fa2'), 0.25 + 0.25 * Math.cos(a * 3)), 0.5));
        continue;
      }
      head(B, t.at, t.dir, S, 0.3 * (((i * 0.618 + 0.2) % 1) - 0.5) * (S.buds > 0.1 ? 1 : 0), q);
    }
  }

  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    if (diedBack(p, month)) return 'dry';
    const k = handPhase(month, p.bloom_start, p.bloom_end), months = (p.bloom_end - p.bloom_start + 12) % 12;
    if (k < 0) return k >= -1 ? 'budded' : 'leaf';
    if (k > 1) return 'seed';
    return k > 0.99 && months ? 'late' : k > 0 || months < 2 ? 'flower' : 'bud';
  }

  for (const key in KINDS) HAND_MODELS[key] = {
    key: key, variants: 2, leaf: KINDS[key].green, under: KINDS[key].under, rises: { leaf: true, budded: true }, card: { texel: 0.002 },
    stage: stage, build(B, o) { T = KINDS[key]; build(B, o); } };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS, bell, pod, husk, head, strap, stem, name: 'onion' };
})();
