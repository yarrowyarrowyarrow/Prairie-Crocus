// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── A plate of small flowers and its berries, made by hand: the Red Osier
//    Dogwood (V4.66, F369) ──────────────────────────────────────────────────
//
// A shrub here is the body the app grows for it (03d-woody.js). This is the one
// part its model sets on that body's shoot ends (22k-woodyparts.js), through
// its year: **a cyme**, a stalk that forks and forks again and brings every end
// up to one shallow dome, the same stalks from bud to fruit. Built on
// 15j-byhand.js's pen from photographs (iNaturalist photo ids).
//
// **The Red Osier Dogwood**, *Cornus sericea* (the owner ticked every box for
// it and wrote no note):
//   * in flower (301866430, 302586019, 48219792): a creamy dome 4.5 to 6 cm
//     across and a third as high, on a stalk of its own clear of the last pair
//     of leaves. One flower is a star of four pointed petals 9 mm across, flat
//     and a little bent back, with four white stamens between them that stand
//     past it and carry small tan heads, a cream disc and a short stout style.
//     It opens unevenly: whole forks are still in bud, blunt cream eggs half a
//     flower long, beside forks in full flower;
//   * past flower (302586019, the same plant on the same day): a starburst of
//     dark red stalks with a dark knob on each, and one to a dozen green
//     berries among them. Some clusters are still in flower beside it;
//   * in fruit (221057288, 554377561, 561155284, 739074715): ten to fifteen
//     berries of 7 to 8 mm, green, then yellow-green, then a dull porcelain
//     white, each with a dark eye and the stub of its style, on stalks from
//     dark red to near black. One cluster holds green ones and white; the
//     flowers that set nothing are small knobs on their stalks among them.
//     Packed into a ball on one shoot and open on the next.
//
// Estimates, stated (P9): how many of a shrub's shoot ends carry a cluster and
// how many flowers one holds (read off the photographs, where they can be
// counted), what share is still in bud, and every colour, read by eye. The
// catalogue's own flower and fruit colours are not changed. A berry's shine is
// painted, for the scene has no sky to reflect. Nothing is recorded held into
// winter for the dogwood, and nothing is shown.

(function () {
  // What differs from kind to kind. len, wid: the box a cluster is built in (m).
  // spread, far, carry: as 22k-woodyparts.js and 22m-cherries.js have them.
  // tilt, side: radians the cluster's own axis has turned from its twig toward
  // the sky, and sideways, by variant, so that no three face one way.
  // flower, fruit: the cyme (`cyme`) in flower and in fruit: stem, its stalk; out
  // and up, how far its dome reaches and rises (m); fall, how much of that rise
  // it has lost at the rim; rays, how many heads it forks into; crowd, how wide a
  // head is by the dome; n, its ends by variant.
  // open: the flower: across (m), petals, how wide by the flower's radius, how
  // flat it lies and how it bends; its stamens [how many, how long, how far they
  // lean], and the head on each. shut: a bud's length and radius (m). heads:
  // the share of each head's flowers that are open, one number a head.
  // past: by variant, the share of a cluster that has finished in its last month.
  // set: berries by variant [in the last month of flower, in fruit]. berry: its
  // radius (m). mix: by variant, the share of its fruit still green, and turning.
  const KINDS = {
    'cornus sericea': {
      len: 0.056, wid: 0.086, spread: 1, far: 'plate', back: 0,
      tilt: [0.42, 0.12, 0.72], side: [-0.22, 0.26, 0.06],
      flower: { stem: 0.02, out: 0.0195, up: 0.017, fall: 0.62, rays: 6, crowd: 0.42, n: [68, 76, 60] },
      fruit: { stem: 0.018, out: 0.0155, up: 0.0185, fall: 0.75, rays: 5, crowd: 0.46, n: [34, 34, 40], wide: [1, 1.35, 1.15] },
      open: { across: 0.0096, petals: 4, wid: 0.45, lean: 1.5, bend: [0.14, -0.55], stamens: [4, 1, 0.8], head: [0.125, 0.042] },
      shut: [0.0052, 0.0016], heads: [0.96, 0.94, 0.5, 0.97, 0.88, 0.94],
      past: [1, 0.35, 1], set: [[4, 3, 11], [15, 11, 13]], berry: 0.0038, mix: [[0, 0], [0.1, 0.12], [0.25, 0.4]],
      carry: { bud: [0.36, 720], flower: [0.4, 800], late: [0.36, 720], fruit: [0.38, 760] },
      petal: '#fbf9ee', shade: '#e6e8cc', disc: '#ece3ae', anther: '#cfb27c', style: '#dfe2b0', bud: '#f3f0dc', young: '#cfdaa2', ovary: '#9fba6c',
      stalk: '#a3b765', stalk1: '#7d3038', wood: ['#4c2430', '#7b6250', '#96494e'], knob: '#9a4448', knob2: '#b5b452', stub: '#3a2426',
      unripe: '#a9c257', turning: '#d3d98a', ripe: '#eaede7', pale: '#d3dbc8', eye: '#2b2023', glint: '#ffffff',
    },
  };
  let T = KINDS['cornus sericea'];             // the kind being built

  function colours() {
    if (!T.C) {
      T.C = {};
      for (const name in T) if (typeof T[name] === 'string' && T[name][0] === '#') T.C[name] = handRgb(T[name]);
      T.C.wood = T.wood.map(handRgb);
    }
    return T.C;
  }

  // ── small shapes ──────────────────────────────────────────────────────────
  // A bead of six triangles: an anther, a knob, a bud a metre off.
  function bead(part, o, ax, len, rad, c0, c1) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), at = part.pos.length / 3, mid = _hdAdd(o, _hdMul(ax, len * 0.5));
    _hdVert(part, o, c0, 9, 0);
    for (let j = 0; j < 3; j++) {
      _hdVert(part, _hdAdd(mid, _hdAdd(_hdMul(U, rad * Math.cos(j * 2.0944)), _hdMul(V, rad * Math.sin(j * 2.0944)))), c1 || c0, 9, 0);
    }
    _hdVert(part, _hdAdd(o, _hdMul(ax, len)), c1 || c0, 9, 0);
    for (let j = 0; j < 3; j++) part.idx.push(at, at + 1 + (j + 1) % 3, at + 1 + j, at + 4, at + 1 + j, at + 1 + (j + 1) % 3);
  }
  // One triangle: `wid` across at its foot, a point at its end.
  function dart(part, p, t, side, len, wid, c0, c1) {
    const at = part.pos.length / 3, h = _hdMul(side, wid / 2);
    _hdVert(part, _hdAdd(p, h), c0, 9, 0); _hdVert(part, _hdAdd(p, _hdMul(t, len)), c1 || c0, 9, 0); _hdVert(part, _hdSub(p, h), c0, 9, 0);
    part.idx.push(at, at + 1, at + 2);
  }
  // A stalk from `a` to `b`: a three-sided rod near the eye, one sliver further off.
  function stalk(B, a, b, rad, c) {
    if (B.whole()) handTube(B.pig, [a, b], rad, 3, c);
    else { const d = _hdSub(b, a); dart(B.pig, b, _hdMul(_hdUnit(d), -1), _hdPerp(_hdUnit(d)), _hdLen(d), rad * 3.2, c); }
  }

  // ── the cyme ──────────────────────────────────────────────────────────────
  // From `foot` along `ax`: rays to a few heads, one in the middle and the rest
  // round it, each head's ends in threes on a fork of their own. Its stalks are
  // drawn here, `thick` at the ends. Back come the ends: where each is (`at`),
  // the way it faces (`dir`), how far out it is (`k`: 0 the middle, 1 the rim)
  // and which head it is of.
  function cyme(B, foot, ax, F, n, wood, thick, rnd) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), spin = rnd() * 6.283, ends = [], grow = F.grow || 1;
    const out = F.out * grow, up = F.up * grow;
    const on = (x, y) => {                                     // a point of the dome, from its place on the flat
      const q = Math.hypot(x, y);
      return _hdAdd(foot, _hdAdd(_hdAdd(_hdMul(U, x * out), _hdMul(V, y * out)), _hdMul(ax, up * (1 - F.fall * q * q))));
    };
    let left = n;
    for (let h = 0; h < F.rays; h++) {
      const az = spin + (h - 1) * 6.2832 / (F.rays - 1) + 0.3 * (rnd() - 0.5), far = h ? 0.62 + 0.1 * (rnd() - 0.5) : 0.06;
      const cx = Math.cos(az) * far, cy = Math.sin(az) * far, m = Math.round(left / (F.rays - h)), turn = rnd() * 6.283, mine = [];
      left -= m;
      for (let j = 0; j < m; j++) {
        const q = F.crowd * Math.sqrt((j + 0.45) / m) * (0.9 + 0.2 * rnd()), a = turn + j * 2.39996;
        const x = cx + q * Math.cos(a), y = cy + q * Math.sin(a), k = Math.hypot(x, y), at = _hdAdd(on(x, y), _hdMul(ax, up * 0.16 * (rnd() - 0.5)));
        const away = k > 1e-3 ? _hdAdd(_hdMul(U, x / k), _hdMul(V, y / k)) : U, lean = Math.min(1.25, k * (F.lean || 0.95)) + 0.24 * (rnd() - 0.5);
        mine.push({ at: at, dir: _hdUnit(_hdAdd(_hdMul(ax, Math.cos(lean)), _hdMul(away, Math.sin(lean)))), k: k, head: h, r: rnd(), a: Math.atan2(y - cy, x - cx) });
      }
      // The ray, bowed up; then threes of its ends, neighbours, on forks of their own.
      const top = on(cx, cy), fork = _hdLerp(_hdAdd(foot, _hdMul(ax, up * 0.06 * (h % 3))), top, 0.46);
      const mid = _hdAdd(_hdLerp(foot, fork, 0.5), _hdMul(_hdAdd(_hdMul(U, cx), _hdMul(V, cy)), out * 0.12));
      if (B.whole()) handTube(B.pig, [foot, mid, fork], (k) => thick * (1.9 - 0.4 * k), 3, wood);
      else stalk(B, foot, top, thick * 1.8, wood);
      mine.sort((p, q) => p.a - q.a);
      for (let j = 0; j < mine.length; j += 3) {
        const three = mine.slice(j, j + 3);
        let c = [0, 0, 0];
        for (const e of three) c = _hdAdd(c, _hdMul(e.at, 1 / three.length));
        const f2 = _hdAdd(_hdLerp(fork, c, 0.42), _hdMul(ax, -up * 0.03));
        if (B.whole()) stalk(B, fork, f2, thick * 1.25, wood);
        for (const e of three) { e.from = f2; ends.push(e); }
      }
    }
    return ends;
  }
  // Which of the ends set fruit: `count` of them, more of the outer than of the
  // inner. Berries press each other aside, so those nearer than `gap` are moved
  // apart until they no more than touch.
  function setFruit(ends, count, gap) {
    const took = ends.slice().sort((a, b) => (b.k + 0.9 * b.r) - (a.k + 0.9 * a.r)).slice(0, count);
    for (let turn = 0; turn < 16; turn++) {
      for (let i = 0; i < took.length; i++) {
        for (let j = 0; j < i; j++) {
          const way = _hdSub(took[i].at, took[j].at), d = _hdLen(way);
          if (d >= gap || d < 1e-7) continue;
          const push = _hdMul(way, (gap - d) / d * 0.5);
          took[i].at = _hdAdd(took[i].at, push); took[j].at = _hdSub(took[j].at, push);
        }
      }
    }
    return new Set(took);
  }

  // ── the dogwood's flower ──────────────────────────────────────────────────
  // A spearhead: widest a third of the way along, drawn to a point.
  const SPEAR = (x) => (x < 0.36 ? 0.5 + 0.5 * Math.sin(1.5708 * x / 0.36) : Math.pow(Math.max(0, 1 - (x - 0.36) / 0.64), 0.8));

  function star(B, o, ax, d, turn) {
    const C = colours(), F = T.open, P = B.pig, r = d / 2, n = F.petals, step = 6.2832 / n;
    if (!B.whole()) {
      for (let k = 0; k < n; k++) {
        const f = handRing(ax, turn + k * step, F.lean + 0.15 * Math.sin(turn * 5 + k * 2.3));
        dart(P, _hdSub(o, _hdMul(f.t, r * 0.05)), f.t, _hdCross(f.t, f.n), r * 0.96, r * F.wid * 1.15, handLit(handMix(C.disc, C.petal, 0.62), 0.7), handLit(C.petal, 0.8));
      }
      return;
    }
    for (let k = 0; k < n; k++) {
      const a = Math.sin(turn * 7 + k * 2.1), b = Math.sin(turn * 11 + k * 3.7), f = handRing(ax, turn + (k + 0.05 * b) * step, F.lean + 0.14 * a);
      handSheet(P, _hdAdd(o, _hdMul(f.r, r * 0.1)), f.t, f.n, {
        len: r * 0.93, wid: r * F.wid, rows: 3, cols: 1, profile: SPEAR, bend: [F.bend[0], F.bend[1] + 0.3 * b], twist: (x) => 0.35 * b * x,
        col: (x) => handLit(handMix(C.shade, C.petal, 0.3 + x * 1.9), 0.8) });
    }
    // The square cream disc, the style, and the stamens between the petals.
    const at = P.pos.length / 3;
    _hdVert(P, _hdAdd(o, _hdMul(ax, r * 0.1)), handLit(C.disc, 0.4), 9, 0);
    for (let k = 0; k < n; k++) _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(handRing(ax, turn + (k + 0.5) * step, 1.5708).r, r * 0.24), _hdMul(ax, r * 0.05))), handLit(handMix(C.disc, C.ovary, 0.25), 0.4), 9, 0);
    for (let k = 0; k < n; k++) P.idx.push(at, at + 1 + k, at + 1 + (k + 1) % n);
    handTube(P, [o, _hdAdd(o, _hdMul(ax, r * 0.5))], (k) => r * (0.055 + 0.025 * k), 3, handLit(C.style, 0.4));
    for (let k = 0; k < F.stamens[0]; k++) {
      const a = Math.sin(turn * 9 + k * 2.7), f = handRing(ax, turn + (k + 0.5 + 0.08 * a) * step, F.stamens[2] + 0.2 * a), side = _hdCross(ax, f.r);
      const e = handSheet(P, _hdAdd(o, _hdMul(f.r, r * 0.16)), f.t, k % 2 ? side : f.n, { len: r * F.stamens[1], wid: r * 0.055, rows: 1, cols: 1, profile: () => 1, col: () => handLit(C.petal, 0.6) });
      // A tan head lying across its end.
      handSheet(P, _hdSub(e.at, _hdMul(side, r * F.head[0])), side, f.n, { len: r * F.head[0] * 2, wid: r * F.head[1] * 2.2, rows: 1, cols: 1, profile: () => 1, col: () => handLit(C.anther, 0.3) });
    }
  }

  // A bud: a blunt egg on the green ovary under it.
  function bud(B, o, ax, len, rad, young) {
    const C = colours(), white = handMix(C.bud, C.young, young);
    if (!B.whole()) { bead(B.pig, o, ax, len * 0.95, rad, handLit(C.ovary, 0.3), handLit(white, 0.6)); return; }
    handLathe(B.pig, o, ax, [[0, rad * 0.45], [len * 0.2, rad * 0.72], [len * 0.3, rad * 0.66], [len * 0.55, rad], [len * 0.82, rad * 0.86], [len, 0]], 5,
              (k) => handLit(k < 0.35 ? C.ovary : handMix(white, C.young, k > 0.9 ? 0.25 : 0), 0.45));
  }

  // A flower that set nothing, or has only just: a small knob on its stalk, the style still on it.
  function knob(B, o, ax, rad, c) {
    const C = colours();
    if (!B.whole()) { dart(B.pig, _hdAdd(o, _hdMul(ax, rad * 2.2)), _hdMul(ax, -1), _hdPerp(ax), rad * 2.6, rad * 2, handLit(c, 0.2)); return; }
    bead(B.pig, o, ax, rad * 2.3, rad, handLit(c, 0.2));
    dart(B.pig, _hdAdd(o, _hdMul(ax, rad * 2)), ax, _hdPerp(ax), rad * 1.8, rad * 0.6, handLit(C.stub, 0.1));
  }

  // A berry at `o` along `ax`, `r` its radius: paler toward the light and
  // greener at its stalk, a soft point of light on it, and at its far end a dark
  // eye with the stub of the style.
  function berry(B, o, ax, r, col, foot, sun, rnd) {
    const C = colours(), U = _hdPerp(ax), V = _hdCross(ax, U), whole = B.whole();
    handLathe(B.pig, o, ax, handEgg(r * 1.94, r, B.n(7, 3), 1, 0.54), B.n(10, 5), (k, a) => {
      const t = 2 * k - 1, s = Math.sqrt(Math.max(0, 1 - t * t));
      const d = _hdDot(_hdAdd(_hdMul(ax, t), _hdAdd(_hdMul(U, Math.cos(a) * s), _hdMul(V, Math.sin(a) * s))), sun);
      const body = handMix(foot, col, 0.35 + k * 1.5);
      return handLit(handMix(body, C.glint, whole ? 0.55 * Math.max(0, Math.min(1, (d - 0.78) / 0.2)) : 0), 0.25);
    });
    const end = _hdAdd(o, _hdMul(ax, r * 1.9));
    if (!whole) { dart(B.pig, _hdSub(end, _hdMul(ax, r * 0.02)), ax, U, r * 0.35, r * 0.55, handLit(C.eye, 0.05)); return; }
    handLathe(B.pig, end, ax, [[-r * 0.05, r * 0.23], [r * 0.06, r * 0.17], [r * 0.03, 0]], 6, () => handLit(C.eye, 0.05));
    dart(B.pig, end, _hdUnit(_hdAdd(ax, _hdMul(U, 0.5 * (rnd() - 0.5)))), V, r * 0.5, r * 0.16, handLit(C.eye, 0.05));
  }

  // ── through the year ──────────────────────────────────────────────────────
  function build(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % 3, fruit = st === 'fruit' || st === 'green' || st === 'turn' || st === 'held';
    const G = fruit ? T.fruit : T.flower, done = st === 'late' ? T.past[v] : 0;
    const F = Object.assign({}, G, { grow: st === 'bud' ? 0.62 : 1, out: G.out * (G.wide ? G.wide[v] : 1) });
    // A cluster that has finished shows its stalks, and they have turned red.
    const wood = handLit(fruit ? C.wood[v] : done > 0.9 ? C.stalk1 : handMix(C.stalk, C.stalk1, 0.3 * done), 0.18);
    const to = _hdUnit([Math.sin(T.side[v]), Math.cos(T.tilt[v]), Math.sin(T.tilt[v])]);
    const stem = handPath([0, 0, 0], [0, 1, 0], to, F.stem * F.grow, B.n(4, 1), 1), foot = stem[stem.length - 1];
    handTube(B.pig, stem, (k) => 0.00095 - 0.00015 * k, B.n(5, 3), wood);
    const ends = cyme(B, foot, to, F, F.n[v], wood, 0.00032, rnd), sun = _hdUnit([0.3, 0.55, 0.75]);
    const set = fruit || done ? setFruit(ends, T.set[fruit ? 1 : 0][v], T.berry * (fruit ? 1.96 : 1.5)) : new Set();
    for (const e of ends) {
      const x = e.r, y = rnd();
      if (set.has(e) && (fruit || x < done)) {
        const m = T.mix[v], unripe = !fruit || x < m[0], turning = !unripe && x < m[0] + m[1];
        const r = T.berry * (0.92 + 0.16 * y) * (fruit ? (unripe ? 0.86 : 1) : 0.62 + 0.2 * y), col = unripe ? handMix(C.unripe, C.turning, 0.35 * y) : turning ? handMix(C.turning, C.ripe, y * 0.6) : C.ripe;
        stalk(B, e.from, e.at, 0.0004, wood);
        berry(B, _hdSub(e.at, _hdMul(e.dir, r * 0.1)), e.dir, r, col, unripe || turning ? C.unripe : C.pale, sun, rnd);
        continue;
      }
      if (fruit || x < done) {
        // Set nothing: shorter than the rest, for nothing has pulled it out.
        const at = _hdLerp(e.from, e.at, fruit ? 0.72 : 0.8);
        stalk(B, e.from, at, 0.0003, wood);
        knob(B, at, e.dir, 0.00085 + 0.0004 * y, handMix(C.knob, fruit && y > 0.55 ? C.knob2 : C.stub, fruit ? 0.7 * y : 0.4));
        continue;
      }
      stalk(B, e.from, e.at, 0.00028, wood);
      if (st === 'bud' || rnd() > T.heads[(e.head + v * 2) % T.heads.length]) {
        const s = st === 'bud' ? 0.62 : 0.86 + 0.24 * y;
        bud(B, e.at, e.dir, T.shut[0] * s, T.shut[1] * s, st === 'bud' ? 0.75 : 0.45 * rnd());
      } else star(B, e.at, e.dir, T.open.across * (0.9 + 0.2 * y), rnd() * 6.283);
    }
  }

  // Its year, from the plant's own months (22k-woodyparts.js woodyYear).
  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return '';       // nearly gone, it carries none
    const y = woodyYear(p, month), within = (x) => x !== null && x >= 0 && x <= 1;
    if (within(y.bloom)) return y.bloom < 1 ? 'flower' : 'late';
    if (within(y.fruit)) return 'fruit';
    if (y.held) return 'held';
    // Between its flowering and its fruit: green, and turning in the month before.
    if (y.bloom !== null && y.bloom > 1 && y.fruit !== null && y.fruit < 0) return y.fruit > -1.5 ? 'turn' : 'green';
    // The month before it flowers, if it is in leaf by then.
    if (y.bloom !== null && y.bloom < 0 && y.bloom > -1.5 && !y.bare) return 'bud';
    return '';
  }

  for (const key in KINDS) {
    const K = KINDS[key];
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: K.spread,
      parts: [{
        name: 'cyme', len: K.len, wid: K.wid, variants: 3, far: K.far || 'cross', tile: 128, stage: stage,
        sit: { share: (s) => (K.carry[s] || [0, 0])[0], most: (s) => (K.carry[s] || [0, 0])[1], ends: (s) => (K.carry[s] || [0, 0])[0],
               how: 'along', back: K.back },
        build: (B, o) => { T = K; build(B, o); },
      }],
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, KINDS: KINDS };
})();
