// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The grey shrubs of the dry prairie: their flowers, made by hand (V5.16, F402) ─
//
// Until now a sagebrush was a few thick sticks with a yellow ball or two on
// them. Its leaves are a row of 22c-leafrows.js, its stems 22h-habit.js's and
// 22e-woodybark.js's; this is what stands on them (22k-woodyparts.js), from
// photographs by their iNaturalist ids:
//
// **The Silver Sagebrush**, *Artemisia cana* (456394798, 41251168, 41251169,
// 46387068, 434873630, 117913): in August and September narrow wands of 12 to
// 25 cm stand over its leaves, a few dozen to a shrub, each a close spike of
// small heads: short side sprays all round a pale felted stem, three to seven
// heads on one, nodding, 4 mm across, a woolly grey-green cup with a brush of
// yellow florets out of the end of it, orange as they go over, and a narrow
// silver leaf standing out beside each spray. In winter the wands are brown
// and still there (602392024, 168362271).
//
// **The Big Sagebrush**, *Artemisia tridentata* (V5.19: 96211456, 110262286,
// 437231170, 238209820, 179998775): stiffer and narrower plumes of 20 to 30 cm,
// many together like a broom a hand or more above the leaves, of far more and
// smaller heads, 2 to 3 mm, nodding, greenish-white with little yellow to see;
// ochre as they go to seed, straw and still standing the winter through.
//
// Estimates, stated (P9): the share of its shoots that end in a wand; that the
// dead ones are down by the time it is in leaf again.

(function () {
  const rgb = woodyHue;
  const KINDS = {
    'artemisia cana': {
      len: 0.23, wid: 0.085, young: 0.35, from: 0.06, sprays: [26, 22], heads: [3, 6], stalk: [0.004, 0.013], head: [0.0052, 0.0027], tuft: 0.0026, bits: 4, bit: [0.0084, 0.0068], goldy: 0.62,
      leaf: [0.012, 0.03], stem: '#b9b8a2', cup: '#a6ad88', wool: '#c9ccb0', gold: '#e0bb35', old: '#c58a34', blade: '#a9b09c', over: 0.46,
      dry: { stem: '#8d7a62', cup: '#8f7a5e', wool: '#a89478', gold: '#7d6348', blade: '#9c9484' },
      sit: { flower: [0.72, 380, 0.05], late: [0.72, 380, 0.05], rest: [0.55, 300, 0.04] },
    },
    'artemisia tridentata': {
      len: 0.3, wid: 0.085, young: 0.35, from: 0.12, sprays: [31, 26], heads: [3, 7], bow: 0.4, stalk: [0.004, 0.02], head: [0.0040, 0.0019], tuft: 0.0014, sides: 4, points: 3, steep: 0.45, bits: 5, bit: [0.0072, 0.0052], goldy: 0.25,
      leaf: [0.008, 0.02], stem: '#b9baa6', cup: '#b0b598', wool: '#d3d5be', gold: '#cfc37c', old: '#b4925a', blade: '#a9b2a0', over: 0.6,
      dry: { stem: '#aca28f', cup: '#afa48d', wool: '#c5bba5', gold: '#9b9180', blade: '#aaa596' },
      sit: { flower: [0.65, 280, 0.1], late: [0.65, 280, 0.1], rest: [0.5, 220, 0.07] },
    },
  };

  // One head from `at` along `ax`: a woolly cup and the florets out of its end.
  function head(B, at, ax, T, C, size, late) {
    const [long, rad] = T.head.map((v) => v * size), wool = rgb(C.wool), cup = rgb(C.cup), gold = handMix(rgb(C.gold), rgb(C.old || C.gold), late);
    handLathe(B.pig, at, ax, [[0, 0.0003], [0.3 * long, 0.86 * rad], [0.68 * long, rad], [long, 0.72 * rad]], T.sides || 5, (k, a) => handLit(handMix(cup, wool, 0.3 + 0.4 * Math.sin(3 * a) * k), 0.25));
    handStar(B.pig, _hdAdd(at, _hdMul(ax, long)), ax, size * 40, T.points || 5, [T.tuft * 1.15 * size, 0.0011], [0.5 * T.tuft * size, 0.0004], handLit(_hdMul(gold, 0.8), 0.4), handLit(gold, 0.5), 0.4);
  }

  // A wand up +y, turning toward the sky (+z) as it goes.
  function wand(B, o, T) {
    const own = woodyOwn(o), r0 = own(0), C = o.stage === 'rest' ? Object.assign({}, T, T.dry) : T, late = o.stage === 'late' ? 0.55 : 0, H = o.H;
    const long = H * (0.72 + 0.24 * r0()), lean = (0.12 + 0.2 * r0()) * (T.bow || 1), n = B.n(T.sprays[0], T.sprays[1]), turn = r0() * 6.283;
    const line = handPath([0, 0, 0], _hdUnit([0.06 * (r0() - 0.5), 1, 0]), _hdUnit([0.1 * (r0() - 0.5), 1, lean]), long, B.n(6, 3), 1);
    handTube(B.pig, line, (k) => 0.0013 * (1 - 0.7 * k), B.n(5, 3), handLit(rgb(C.stem), 0.15), 1);
    for (let i = 0; i < n; i++) {
      const q = own(i + 1), k = (i + 0.3 + 0.4 * q()) / n, on = handAlong(line, T.from + (1 - T.from) * k), f = handRing(on.dir, turn + i * 2.39996, (T.steep || 0.75) + 0.35 * q());
      // Longest a little above its foot, and shorter to its tip.
      const l = (T.stalk[0] + (T.stalk[1] - T.stalk[0]) * Math.sin(Math.PI * Math.min(1, 0.22 + 0.78 * k))) * (0.7 + 0.6 * q());
      const end = _hdAdd(on.at, _hdMul(f.t, l)), side = _hdCross(f.t, f.n), blade = T.leaf[0] + (T.leaf[1] - T.leaf[0]) * (1 - 0.6 * k) * q(), face = handLit(_hdMul(rgb(C.blade), 0.85 + 0.3 * q()), 0.25);
      const up = _hdUnit(_hdAdd(_hdMul(on.dir, 0.8), _hdMul(f.r, 0.75 + 0.4 * q())));
      if (o.stage !== 'rest' || q() < 0.4) handKite(B.pig, on.at, up, side, blade, 0.0026, 0.55, face, face);
      const m = Math.round(T.heads[0] + (T.heads[1] - T.heads[0]) * Math.sin(Math.PI * Math.min(1, 0.25 + 0.7 * k)) * (0.6 + 0.5 * q()));
      if (!B.whole()) {
        // A tuft of it: three leaning kites, wool at the foot and gold at the tip; or, where its heads are small and many, `bits`
        // of it along a thread, each a few heads together, nodding every way.
        const foot = handLit(rgb(C.cup), 0.25), tip = handLit(handMix(rgb(C.gold), rgb(C.old || C.gold), late), 0.4), big = T.bit;
        if (T.bits) {
          const pale = handLit(handMix(rgb(C.wool), rgb(C.gold), T.goldy + 0.3 * late), 0.35);
          handSliver(B.pig, on.at, f.t, side, l, 0.0014, 0, foot, foot);
          for (let j = 0; j < T.bits; j++) {
            const h = handRing(f.t, turn + j * 2.39996 + i, 0.75 + 0.5 * q()), s = 0.8 + 0.45 * q();
            handKite(B.pig, _hdAdd(on.at, _hdMul(f.t, l * (0.12 + 0.86 * (j + 0.5) / T.bits))), _hdUnit(_hdAdd(h.t, _hdMul(on.dir, 0.3 - 0.6 * q()))), j % 2 ? _hdCross(h.t, h.n) : h.n, big[0] * s, big[1] * s, 0.6, foot, j % 3 ? pale : tip);
          }
          continue;
        }
        for (const x of [-1, 0, 1]) handKite(B.pig, on.at, _hdUnit(_hdAdd(f.t, _hdAdd(_hdMul(side, 0.62 * x), _hdMul(on.dir, 0.3 * x)))), x ? side : f.n, l + 0.0085, 0.0125, 0.58, foot, tip);
        continue;
      }
      handTube(B.pig, [on.at, end], 0.0004, 3, handLit(rgb(C.stem), 0.2));
      for (let j = 0; j < m; j++) {
        // Along the last of the spray, nodding every way from it.
        const p = handAlong([on.at, end], m < 2 ? 1 : 0.25 + 0.75 * j / (m - 1)).at, h = handRing(f.t, turn + j * 2.39996 + i, 0.9);
        head(B, p, _hdUnit(_hdAdd(h.t, _hdMul(on.dir, -0.35 + 0.5 * q()))), T, C, 0.85 + 0.35 * q(), late * q() * 2);
      }
    }
  }

  function wandYear(T) {
    return (p, month) => {
      const grown = p.drawn && p.drawn.mature_h, b = woodyYear(p, month).bloom;
      if ((p.opacity == null ? 1 : p.opacity) < 0.25 || (grown && p.height_m < T.young * grown) || b === null) return '';
      if (b >= 0 && b <= 1) return b < 1 ? 'flower' : 'late';
      return b > 1 || b < -4 ? 'rest' : '';                      // dead and standing, until it comes into leaf
    };
  }

  for (const key in KINDS) {
    const T = KINDS[key];
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: 0.7, over: T.over,
      parts: [{
        name: 'wand', len: T.len, wid: T.wid, variants: 5, tile: 192, stage: wandYear(T),
        sit: { share: (s) => (T.sit[s] || [0])[0], most: (s) => (T.sit[s] || [0, 0])[1], ends: (s) => (T.sit[s] || [0, 0, 0])[2], how: 'along', back: 0.02 },
        build: (B, o) => wand(B, o, T),
      }],
    };
  }
})();
