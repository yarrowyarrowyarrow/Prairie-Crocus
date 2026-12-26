// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// A plant made by hand (V4.96, F369): COMMON MARE'S-TAIL (Hippuris vulgaris), 0.6 m tall, 0.45 m across. Read from
// iNaturalist photographs (their ids in brackets). The owner has not reviewed it.
//
// * A colony of single unbranched stems that rise out of the water like bottle brushes, some twenty to a plant's room
//   (344729250, 434908135, 318716719), each wholly clothed in rings of eight to twelve soft narrow leaves, 1.5 to 2.5 cm long,
//   that stand out level and turn up at the end, the lowest hanging (22579274, 298924486). The rings close up toward the top, the last
//   ones a bud (77951696, 77947604). Grey-green, bluer in the shade, yellow-green at the tip only; the stem rust-brown from the water
//   to just under that tip, or ochre (22579274, 22579207, 344729250).
// * The flower is a dark red bead in the crook of a leaf, one stamen and nothing else, half a dozen of them in view at every joint, so
//   that a dark beaded line runs down the spike (22579274, 22579207); the fruit a green speck.
//
// Through the year: up by May, brown stubs once it has died back.
// Estimates: how many stems a plant has, how far down the joints are red.
(function () {
  const add = _hdAdd, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const own = (h, through) => lit(handRgb(h), through == null ? 0.15 : through);

  // One leaf, a soft strap that stands out from the stem and turns up: three steps (two near the tip), a point at its end.
  function strap(part, p, d, n, len, wid, turn, c0, c1) {
    handSheet(part, p, d, n, { len: len, wid: wid, rows: len > 0.011 ? 3 : 2, cols: 1, bend: (x) => turn * x * x, uv: 'par', profile: (x) => (x > 0.99 ? 0.5 : 0.86 + 0.14 * Math.sin(3 * x)), col: (x) => mix(c0, c1, x) });
  }
  function build(B, o) {
    const { rnd, H, W, stage } = o, whole = B.whole(), n = B.n(31, 16), R = W * 0.42, rest = stage === 'rest', half = stage === 'leaf' ? 0.85 : 1;
    for (let i = 0; i < n; i++) {
      const r = R * Math.sqrt((i + 0.4) / n) * (0.85 + 0.3 * rnd()), a = i * GOLD + 0.7 * rnd(), foot = [Math.cos(a) * r, 0, Math.sin(a) * r];
      const len = H * (rest ? 0.12 + 0.3 * rnd() : (0.42 + 0.56 * Math.pow(rnd(), 0.7)) * half), az = a + 2 * (rnd() - 0.5), pts = handPath(foot, handDir(az, 1.42 - 0.1 * rnd()), handDir(az + 1, 1.5), len, B.n(7, 2), 0.7);
      if (rest) { handTube(B.pig, pts, (k) => 0.0021 * (1 - 0.5 * k), B.n(5, 3), own(['#5b4433', '#7a5f43', '#44352a'][i % 3], 0.1), 1); continue; }
      // Rust-brown, or on one in four ochre, up to the crowded tip, which is green.
      const red = handRgb(i % 4 === 1 ? '#9c8a52' : '#a25f47'), green = handRgb('#93ad5c'), bare = len * (0.06 + 0.1 * rnd());
      handTube(B.pig, pts, (k) => 0.0024 * (1 - 0.62 * k), B.n(6, 3), (k) => lit(mix(red, green, Math.max(0, Math.min(1, (k - 0.8) * 7))), 0.2), 1);
      if (!whole) {                                          // its outline: a slim spindle of green
        const q = handAlong(pts, 0.2), e = handAlong(pts, 1);
        handLathe(B.leaf, q.at, unit(_hdSub(e.at, q.at)), [[0, 0.007], [len * 0.2, 0.017], [len * 0.55, 0.012], [len * 0.84, 0]], 5, () => [0.9, 0.9, 0.9]);
        continue;
      }
      // Whorl on whorl: far apart and long low down, close and short toward a pointed tip.
      const tone = 0.86 + 0.28 * rnd(), many = 7 + Math.round(1.4 * rnd()), long = 0.0215 * (0.85 + 0.3 * rnd()) * Math.min(1, W / 0.3);
      let s = bare, w = 0;
      for (let last = false; !last; ) {
        if (s > len - 0.0022) { s = len; last = true; }      // the last ring closes over the tip
        const k = s / len, t = (len - s) / len, q = handAlong(pts, k), grow = Math.min(1, 0.24 + (len - s) / 0.085), l = long * grow * (k < 0.3 ? 0.75 + k : 1), at0 = rnd() * TAU, open = last ? 0.3 : 1.66 - 1.3 * (1 - grow) + 0.6 * Math.max(0, 1 - (s - bare) / 0.05);
        for (let j = 0; j < many; j++) {
          const v = handRing(q.dir, at0 + (j + 0.08 * rnd()) / many * TAU, open + 0.05 * (rnd() - 0.5)), g = tone * (0.92 + 0.16 * rnd()), y = (1 - grow) * 1.25, c = [(0.72 + 0.62 * y) * g, (0.8 + 0.42 * y) * g, (0.84 - 0.1 * y) * g];
          strap(B.leaf, add(q.at, mul(v.r, 0.002 * (1 - 0.5 * k))), v.t, v.n, l * (0.85 + 0.3 * rnd()), 0.0028 * (0.6 + 0.4 * grow), 0.8 + 0.12 * rnd() - 0.5 * (1 - grow), c, mul(c, 1.16));
        }
        // The flowers have no petals: one dark red anther on the crook of a leaf, then a green nutlet.
        if ((stage === 'flower' || stage === 'seed') && s > Math.max(bare + 0.03, len * 0.42) && len - s > 0.026) for (let j = 0; j < many; j += stage === 'flower' ? 2 : 3) {
          const v = handRing(q.dir, at0 + (j + 0.12) / many * TAU, 1.5708), red = stage === 'flower';
          handPod(B.pig, add(add(q.at, mul(v.r, 0.0029 - 0.0008 * k)), mul(q.dir, 0.0004)), q.dir, red ? 0.0026 : 0.0021, red ? 0.0013 : 0.0008, 0.5, own(red ? '#4d1c1c' : '#5f7030', 0.2), own(red ? '#7a2f2d' : '#7d8f45', 0.2), own(red ? '#96463c' : '#8d9c52', 0.2));
        }
        if (last) break;
        s += 0.0128 * (0.3 + 0.76 * Math.min(1, t * 2.6)) * (0.92 + 0.16 * rnd()); w++;
      }
    }
  }
  const stage = (p, month) => {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 7);
    return ph < 0 ? 'leaf' : ph <= 1 ? 'flower' : 'seed';
  };
  HAND_MODELS['hippuris vulgaris'] = {
    key: 'hippuris vulgaris', variants: 2, leaf: '#6c8c4c', under: ['#a6bd9c', 0.5], skin: 'matte', stage: stage,
    rises: { leaf: true }, card: { texel: 0.0016 }, build: build,
  };
})();
