// html/scene3d/02o-wildground.js — ground a yard is given for wildlife and for water (V5.12, F431).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// Built of its own pieces as every ground is (02g-ground.js) and lit the same way
// (02h-groundlook.js). Until V5.12 a rock garden was a sheet of paint, native lawn and wild
// ground were the same meadow in two tints, one of them orange, and a rain garden was a
// bed's bare soil. What each is made of now is what it is made of:
//
//   scree      what rocks are set in: broken stone of every size, from grit up
//   bunch      native grass, which grows in bunches: blades out of one foot, falling
//              every way, last year's under them, and ground between
//   prairie    the same grown for years: coarser, straw through it, low leaves among it
//   tuft_…     a bunch of either as it stands, seen from the side
//   shreds     shredded bark, which knits together and does not float off in a dip
//   river      stones a stream rounded, down the middle of a swale
//   drift      leaves left over winter, one on another, no two the same brown
//   crust      soil nobody digs: packed by the rain, cracked by the sun, its small stones at the top
//
// Arithmetic alone, so that a background thread can do it (chunks.js, SCENE3D_THREAD).

Object.assign(GROUND_OF, {
  scree: { make: 'scree', size: 1.5, px: 1024, deep: 0.05, grit: 5200, mid: 900, big: 66, base: '#94897a', heap: [220, 130, 80],
           tones: ['#b8ad9d', '#9f978c', '#c9bfad', '#8a847c', '#b09a86', '#958c80', '#d2c9b9', '#7c7670', '#a8937f', '#8f8078'] },
  bunch: { make: 'bunch', size: 1.2, px: 1024, deep: 0.12, through: 0.45, each: 0.07, blades: 84, long: [0.05, 0.145], wide: [0.0009, 0.0020], lean: [0.12, 1.0], bend: [0.7, 2.1],
           low: '#6d7d4c', high: ['#8fae76', '#9dba85', '#81a26c', '#a6b77c', '#92b08d', '#b0b980'], straw: 0.1, thatch: 1500, seeds: 34 },
  bunch_asleep: { make: 'bunch', size: 1.2, px: 1024, deep: 0.11, through: 0.3, each: 0.07, blades: 74, long: [0.05, 0.14], wide: [0.0009, 0.0018], lean: [0.4, 1.35], bend: [0.6, 1.8],
           low: '#85795a', high: ['#b8aa86', '#aa9b78', '#c4b793', '#a09a72', '#b3a27c'], straw: 0.5, thatch: 5200, seeds: 0 },
  prairie: { make: 'bunch', size: 1.6, px: 1024, deep: 0.17, through: 0.42, each: 0.12, blades: 128, long: [0.08, 0.24], wide: [0.0012, 0.0030], lean: [0.1, 1.05], bend: [0.6, 2.0],
           low: '#66733f', high: ['#8bab62', '#99b56c', '#789a55', '#aab573', '#86a26d', '#b5b577'], straw: 0.15, thatch: 2600, seeds: 40, leaves: 260 },
  prairie_asleep: { make: 'bunch', size: 1.6, px: 1024, deep: 0.15, through: 0.3, each: 0.12, blades: 112, long: [0.08, 0.22], wide: [0.0011, 0.0025], lean: [0.45, 1.4], bend: [0.6, 1.7],
           low: '#7b6d4e', high: ['#b19f78', '#a08c66', '#c2b28a', '#93835f', '#ab9670'], straw: 0.55, thatch: 7000, seeds: 0, leaves: 40 },
  drift: { make: 'drift', size: 1.1, px: 1024, deep: 0.05, leaves: 1500, crumbs: 1300, base: '#4a382a',
           tones: ['#a88a62', '#8d6c49', '#c3a67a', '#7a5a40', '#b7925c', '#9b7a52', '#cdb78f', '#6c5342', '#a3673a', '#8a7a66', '#b38a4a'] },
  crust: { make: 'crust', size: 1.4, px: 1024, deep: 0.022, grains: 6400, clods: 520, stones: 620, bits: 90, cracks: 49, base: '#a3907a', heap: [260, 130, 70],
           tones: ['#b7a58d', '#94826c', '#c6b69d', '#857360', '#a99a86'], pebbles: ['#b3aca0', '#9b9184', '#c5bba9', '#8f8881', '#b89d86', '#a6a29b'] },
  // The same grasses as they stand, four bunches from the side: what breaks the flat of it (02p-tufts.js).
  tuft_bunch: { make: 'tufts', laid: true, alone: true, size: 0.48, px: 512, deep: 0.05, through: 0.5, of: 'bunch', blades: 92, spread: 0.95, seeds: 2 },
  tuft_bunch_asleep: { make: 'tufts', laid: true, alone: true, size: 0.48, px: 512, deep: 0.05, through: 0.4, of: 'bunch_asleep', blades: 84, spread: 1.15, seeds: 2 },
  tuft_lawn: { make: 'tufts', laid: true, alone: true, size: 0.4, px: 512, deep: 0.05, through: 0.5, of: 'lawn', blades: 74, spread: 0.8, seeds: 0 },
  tuft_lawn_asleep: { make: 'tufts', laid: true, alone: true, size: 0.4, px: 512, deep: 0.05, through: 0.4, of: 'lawn_asleep', blades: 70, spread: 1.05, seeds: 0 },
  tuft_prairie: { make: 'tufts', laid: true, alone: true, size: 0.96, px: 512, deep: 0.05, through: 0.5, of: 'prairie', blades: 104, spread: 0.8, seeds: 4 },
  tuft_prairie_asleep: { make: 'tufts', laid: true, alone: true, size: 0.96, px: 512, deep: 0.05, through: 0.4, of: 'prairie_asleep', blades: 92, spread: 1.05, seeds: 4 },
  shreds: { make: 'chips', size: 1.1, px: 1024, deep: 0.045, chips: 6600, long: [0.014, 0.1], wide: [0.0018, 0.0068], base: '#3c2d22',
            tones: ['#775a43', '#8a6b51', '#674b37', '#9a7a5d', '#54402f', '#a78a6c', '#6f5441'], heap: [260, 110, 50] },
  river: { make: 'cobbles', size: 1.6, px: 1024, deep: 0.07, stones: 330, small: 1500, base: '#5f574b', heap: [150, 90, 56], radii: [[0.006, 0.017], [0.022, 0.066]],
           tones: ['#a7a197', '#8f8b84', '#b9afa0', '#9b8f82', '#7b7975', '#ac9a89', '#c5beb1', '#87828a', '#a58c7c', '#6c6a68'] },
});

Object.assign(GROUND_LOOK, {
  rock:         { of: 'scree', vary: [0.05, 0.11, 0.07], shine: 0.03, glow: 0 },
  young_meadow: { of: 'bunch', asleep: 'bunch_asleep', vary: [0.13, 0.2, 0.5], shine: 0.04, glow: 0.42, cut: true, shore: true },
  meadow:       { of: 'prairie', asleep: 'prairie_asleep', vary: [0.16, 0.24, 0.6], shine: 0.04, glow: 0.42, cut: true, shore: true },
  rain_garden:  { of: 'shreds', vary: [0.1, 0.16, 0], shine: 0.02, glow: 0 },
  // Its floor, where the rain stands and what it carried settles: damp, and as it nears the sides only what stands highest.
  rain_floor:   { of: 'shreds', tint: [0.62, 0.62, 0.64], vary: [0.1, 0.16, 0], shine: 0.05, glow: 0, cut: true, shore: true },
  swale:        GROUND_LOOK.lawn,
  // Leaves left where they fell, a winter's worth (02k-litter.js lays the few that blew off it).
  leaves:       { of: 'drift', vary: [0.08, 0.14, 0.25], shine: 0.02, glow: 0.08, cut: true, shore: true },
  // Nothing lives in it that nobody has seen there: no burrow is drawn (P9).
  bare:         { of: 'crust', tint: [0.68, 0.7, 0.72], vary: [0.13, 0.2, 0.06], shine: 0.01, glow: 0, cut: true, shore: true },
  river:        { of: 'river', vary: [0.05, 0.12, 0.05], shine: 0.05, glow: 0, cut: true, shore: true },
});

Object.assign(GROUND_MAKE, {
  scree: (P, of, rng) => {
    const S = of.size, tones = of.tones.map(_gdRgb), a = groundWave(41, 4), b = groundWave(42, 11), z = (u, v) => of.deep * (0.2 * a(u, v) + 0.12 * b(u, v));
    P.grain = [0, 0, 3]; _gdFloor(P, 40, z, _gdRgb(of.base), () => 0.86);
    const lay = (n, r0, r1, pow, corners) => {
      const side = Math.round(Math.sqrt(n));
      for (let i = 0; i < side * side; i++) {
        const [x, y] = _gdPlace((i * 7919) % (side * side), side, S, rng), r = r0 + (r1 - r0) * Math.pow(rng(), pow), tone = tones[Math.floor(rng() * tones.length)], light = 0.84 + rng() * 0.32, at = z(x / S, y / S);
        P.grain = [0, 0, r > 0.012 ? 1.6 : 0.9];
        // A stone broken once and little worn; a few the ice rolled round.
        if (rng() < 0.78) _gdStone(P, x, y, at - r * 0.25, r, r * (0.5 + rng() * 0.55), 0.7, tone, light, rng, corners); else _gdPebble(P, x, y, at - r * 0.1, r, tone, light, rng);
      }
    };
    lay(of.grit, 0.0016, 0.005, 1.4, 5); lay(of.mid, 0.005, 0.014, 1.8, 6); lay(of.big, 0.016, 0.034, 1.6, 8);
  },
  crust: (P, of, rng) => {
    const S = of.size, a = groundWave(61, 4), b = groundWave(62, 9), c = groundWave(63, 31), tint = groundWave(64, 7), z = (u, v) => of.deep * (0.36 * a(u, v) + 0.2 * b(u, v) + 0.07 * c(u, v)), tones = of.tones.map(_gdRgb), pebbles = of.pebbles.map(_gdRgb), dark = _gdRgb('#54442f');
    // Its skin, paler where it dried first and darker in what is low; no edge to either.
    P.grain = [0, 0, 0.8]; const n0 = P.n, N = 88, base = _gdRgb(of.base), pale = tones[2], damp = tones[3], fine = groundWave(65, 19);
    for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) {
      const u = i / N, v = j / N, e = 1 / N, h = z(u, v), dry = Math.min(1, Math.max(0, (0.55 * tint(u, v) + 0.45 * fine(u, v) - 0.38) * 2.2)), low = Math.max(0, 0.3 - h / of.deep) * 1.6;
      P.at(u * S, v * S, h, (z(u - e, v) - z(u + e, v)) / (2 * e * S), (z(u, v - e) - z(u, v + e)) / (2 * e * S), 1, base.map((q, k) => (q + (pale[k] - q) * 0.75 * dry) * (1 - low) + damp[k] * low), 0.94 + 0.12 * fine(v, u), u, v);
    }
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const a = n0 + j * (N + 1) + i, b = a + N + 1; P.tri(a, a + 1, b); P.tri(a + 1, b + 1, b); }
    // Where it dried and drew apart: grooves two sides wide that wander, thin out and here and there send off another.
    P.grain = [0, 0, 0.6];
    const crack = (x0, y0, way, steps, wide, more) => {
      const n0 = P.n, t0 = P.t, e = 0.011; let x = x0, y = y0, a = way, pull = 0;
      for (let i = 0; i <= steps; i++) {
        const t = i / steps, nx = -Math.sin(a), ny = Math.cos(a), w = wide * Math.min(1, 5 * (1 - t), 0.25 + 5 * t) * (0.55 + 0.75 * rng()), h = z(x / S, y / S);
        P.at(x - nx * w, y - ny * w, h + 0.0002, nx * 1.2, ny * 1.2, 0.9, dark, 1.35, t, -1); P.at(x, y, h + 0.0004, 0, 0, 1, dark, 0.8, t, 0); P.at(x + nx * w, y + ny * w, h + 0.0002, -nx * 1.2, -ny * 1.2, 0.9, dark, 1.35, t, 1);
        if (i) { const q = P.n - 3; for (const o of [0, 1]) { P.tri(q - 3 + o, q - 2 + o, q + o); P.tri(q - 2 + o, q + 1 + o, q + o); } }
        if (more && i > 2 && rng() < 0.05) side.push([x, y, a + (rng() < 0.5 ? 1 : -1) * (1.1 + 0.6 * rng()), Math.round(4 + rng() * 11), wide * 0.7]);
        pull = pull * 0.4 + (rng() - 0.5) * 0.95; a += pull; x += Math.cos(a) * e; y += Math.sin(a) * e; a += (way - a) * 0.12;
      }
      P.wrap(n0, t0, x0, y0, steps * e + 0.01);
    }, side = [];
    for (let i = 0; i < of.cracks; i++) { const [x, y] = _gdPlace(i, Math.round(Math.sqrt(of.cracks)), S, rng); crack(x, y, rng() * 6.283, Math.round(12 + 34 * rng() * rng()), 0.0005 + 0.0011 * rng(), true); }
    for (const q of side) crack(...q, false);
    // Grit the rain washed clean, a few stones it left standing, and what blew there.
    P.grain = [0, 0, 1];
    for (let i = 0; i < of.grains; i++) { const x = rng() * S, y = rng() * S, r = 0.0007 + 0.0017 * Math.pow(rng(), 2.2); _gdLump(P, x, y, z(x / S, y / S), r, 0.7, tones[Math.floor(rng() * tones.length)], 0.8 + rng() * 0.45, rng, 5); }
    P.grain = [0, 0, 4];
    for (let i = 0; i < of.clods; i++) { const x = rng() * S, y = rng() * S, r = 0.0016 + 0.0055 * Math.pow(rng(), 2.6); _gdLump(P, x, y, z(x / S, y / S) - r * 0.1, r, 0.6, tones[Math.floor(rng() * 2) * 4], 0.88 + rng() * 0.2, rng, 7); }
    P.grain = [0, 0, 1.5];
    for (let i = 0; i < of.stones; i++) { const x = rng() * S, y = rng() * S, r = 0.0018 + 0.0125 * Math.pow(rng(), 4.6); _gdPebble(P, x, y, z(x / S, y / S) - r * 0.4, r, pebbles[Math.floor(rng() * pebbles.length)], 0.82 + rng() * 0.36, rng); }
    const straw = [_gdRgb('#c2b083'), _gdRgb('#9a835c'), _gdRgb('#75614a')];
    for (let i = 0; i < of.bits; i++) { const x = rng() * S, y = rng() * S; _gdStraw(P, x, y, z(x / S, y / S) + 0.001, rng() * 6.28, 0.01 + rng() * rng() * 0.05, 0.0005 + rng() * 0.0009, 0, (rng() - 0.5) * 0.6, straw[i % 3], 0.75 + rng() * 0.4); }
  },
  drift: (P, of, rng) => {
    const S = of.size, tones = of.tones.map(_gdRgb), side = Math.round(Math.sqrt(of.leaves));
    P.grain = [0, 0, 3]; _gdFloor(P, 16, () => 0, _gdRgb(of.base), () => 0.8);
    for (let i = 0; i < of.crumbs; i++) _gdLump(P, rng() * S, rng() * S, 0.001, 0.002 + rng() * 0.005, 0.7, tones[3 + Math.floor(rng() * 5)], 0.5 + rng() * 0.3, rng, 5);
    P.grain = [0, 0, 0.35];
    for (let i = 0; i < side * side; i++) {
      const [x, y] = _gdPlace((i * 7919) % (side * side), side, S, rng), kind = rng(), big = 0.65 + 0.75 * rng();
      const [form, len, half] = kind < 0.42 ? ['oval', 0.056, 0.0175] : kind < 0.7 ? ['heart', 0.05, 0.021] : kind < 0.84 ? ['leaflet', 0.05, 0.018] : ['oval', 0.07, 0.0095];
      _ltLeaf(P, x, y, 0.002 + of.deep * 0.78 * i / (side * side), rng() * 6.283, len * big, half * big, form, (rng() - 0.2) * 1.5, (rng() - 0.3) * 2.0, (rng() - 0.5) * 0.6, 0.74 + rng() * 0.42, tones[Math.floor(rng() * tones.length)]);
    }
  },
  // A bunch from the side, as a sprig of a hedge is (02i-uprights.js): four to a square, each standing
  // on its cell's lower edge. The blades arch over as far as their own length pulls them.
  tufts: (P, of, rng) => {
    const its = GROUND_OF[of.of], c = of.size / 2, low = _gdRgb(its.low), high = its.high.map(_gdRgb), straw = [_gdRgb('#cdbd90'), _gdRgb('#b29f72'), _gdRgb('#98855d')], fat = c * 0.0038;
    const blade = (x, y, z, a, len, half, bend, from, to, light) => {
      const n = 6, n0 = P.n; let px = x, py = y, way = a;
      for (let k = 0; k <= n; k++) {
        const t = k / n, w = half * (t < 0.55 ? 1 : 1 - (t - 0.55) * 2.1), g = Math.min(1, t * 1.6), col = from.map((v, q) => v + (to[q] - v) * g), l = light * (0.9 + 0.42 * t), s = Math.sin(way), u = Math.cos(way);
        // Its broad side is toward the eye and a little to one side; where it arches it faces up.
        P.at(px - u * w, py + s * w, z + 0.0004, -u * 0.5, 0.25 + 0.6 * Math.abs(s), 0.8, col, l, t, -1); P.at(px + u * w, py - s * w, z, u * 0.5, 0.25 + 0.6 * Math.abs(s), 0.8, col, l * 0.93, t, 1);
        if (k) { const i = n0 + k * 2; P.tri(i - 2, i - 1, i); P.tri(i - 1, i + 1, i); }
        px += s * len / n; py += u * len / n; way += bend * (0.4 + 1.2 * t) / n;
        if (py < y + 0.002) py = y + 0.002;
      }
    };
    P.grain = [0, 0, 0.4];
    for (let i = 0; i < 4; i++) {
      const x0 = (i % 2 + 0.5) * c, y0 = (i >> 1) * c + c * 0.012, own = Math.floor(rng() * high.length), big = 0.78 + 0.2 * rng(), foot = c * (0.07 + 0.05 * rng()), toward = (rng() - 0.5) * 0.35;
      const reach = (a, len, bend) => { let x = 0, y = 0, w = a, wide = 0, tall = 0; for (let k = 0; k < 6; k++) { x += Math.sin(w) * len / 6; y += Math.cos(w) * len / 6; w += bend * (0.4 + 1.2 * k / 6) / 6; wide = Math.max(wide, Math.abs(x)); tall = Math.max(tall, y); } return Math.min(1, 0.4 * c / Math.max(wide, 1e-6), 0.95 * c / Math.max(tall, 1e-6)); };
      for (let k = 0; k < of.blades; k++) {
        const q = 2 * rng() - 1, a = of.spread * q * Math.pow(Math.abs(q), 0.35) + toward, dry = rng() < its.straw * 1.3 + 0.1, x = x0 + foot * (0.6 * q + 0.8 * (rng() - 0.5)), len = c * big * (0.45 + 0.6 * Math.pow(rng(), 0.7)), bend = Math.sign(a || 1) * (0.25 + 1.25 * rng()) * (0.55 + Math.abs(a)), fit = reach(a, len, bend);
        const tone = dry ? straw[Math.floor(rng() * 3)] : high[rng() < 0.6 ? own : Math.floor(rng() * high.length)];
        blade(x, y0, 0.004 + 0.038 * rng(), a, len * fit, fat * (0.6 + 0.8 * rng()), bend, dry ? straw[2] : low, tone, 0.86 + rng() * 0.36);
      }
      // A stalk or two that has gone to seed, over the rest.
      for (let k = 0; k < of.seeds; k++) {
        const a = (rng() - 0.5) * 0.5 + toward, len = c * (0.8 + 0.15 * rng()), bend = Math.sign(a || 1) * 0.35, fit = reach(a, len, bend), h = len * fit, x = x0 + (rng() - 0.5) * foot;
        blade(x, y0, 0.042, a, h, fat * 0.42, bend, straw[1], straw[0], 1.05);
        for (let j = 0; j < 13; j++) { const t = 0.7 + 0.3 * j / 13, w = a + bend * 0.75 * t, d = j % 2 ? 0.45 : -0.45; blade(x + Math.sin(a + bend * 0.32 * t) * h * t, y0 + Math.cos(a + bend * 0.32 * t) * h * t, 0.044, w + d, c * 0.03, fat * 0.75, 0, straw[1], straw[0], 1.0 + 0.1 * rng()); }
      }
    }
  },
  bunch: (P, of, rng) => {
    const S = of.size, low = _gdRgb(of.low), high = of.high.map(_gdRgb), straw = [_gdRgb('#c0b082'), _gdRgb('#a59368'), _gdRgb('#8d7b56')], soil = _gdRgb('#43382a'), top = of.deep * 0.98;
    _gdFloor(P, 24, () => 0, soil, () => 0.9);
    P.grain = [0, 0, 0.4];
    for (let i = 0; i < of.thatch; i++)
      _gdStraw(P, rng() * S, rng() * S, 0.002 + rng() * of.deep * 0.16, rng() * 6.28, 0.015 + rng() * 0.05, 0.0006 + rng() * 0.0011, (rng() - 0.4) * 0.2, (rng() - 0.5) * 0.6, straw[i % 3], 0.6 + rng() * 0.45);
    // Low leaves of whatever flowers there, not one of them anything by name.
    for (let i = 0; i < (of.leaves || 0); i++) {
      const x = rng() * S, y = rng() * S, turn = rng() * 6.28, n = 4 + Math.floor(rng() * 5), n0 = P.n, t0 = P.t, big = 0.012 + rng() * 0.022, tone = high[Math.floor(rng() * 3)], light = 0.78 + rng() * 0.3;
      for (let k = 0; k < n; k++) { const a = turn + k / n * 6.283, up = 0.25 + rng() * 0.4, d = _upUnit([Math.cos(a), Math.sin(a), up]), m = _upUnit([-Math.cos(a) * up, -Math.sin(a) * up, 1]); _upLeaf(P, [x, y, 0.012 + rng() * 0.02], d, m, big * (1.3 + rng() * 0.8), big * 0.34, 'oval', tone, light, 0.25); }
      P.wrap(n0, t0, x, y, big * 2.4);
    }
    const side = Math.round(S / of.each);
    for (let i = 0; i < side * side; i++) {
      // A bunch: old and wide, or young; each a little its own green, some more straw than leaf.
      const [x, y] = _gdPlace(i, side, S, rng), size = 0.55 + 0.6 * Math.pow(rng(), 0.8), own = Math.floor(rng() * high.length), dead = of.straw * (0.3 + 1.6 * rng()), n = Math.round(of.blades * size * (0.7 + rng() * 0.5)), toward = rng() * 6.28, foot = of.each * 0.17 * size;
      for (let k = 0; k < n; k++) {
        const a = rng() * 6.283, r = foot * Math.sqrt(rng()), dry = rng() < dead, az = a + (rng() - 0.5) * 1.5 + 0.35 * Math.sin(toward - a), out = 0.3 + 0.7 * rng(), tone = dry ? straw[Math.floor(rng() * 3)] : high[rng() < 0.6 ? own : Math.floor(rng() * high.length)];
        _gdBlade(P, x + r * Math.cos(a), y + r * Math.sin(a), 0.003, az, _gdBetween(rng, of.long) * size, _gdBetween(rng, of.wide) / 2, of.lean[0] + (of.lean[1] - of.lean[0]) * out * (0.35 + 0.65 * r / foot), _gdBetween(rng, of.bend), top, dry ? straw[2] : low, tone, 0.8 + rng() * 0.38, (rng() - 0.5) * 0.9);
      }
    }
    // Here and there a stalk that has gone to seed, lying over.
    for (let i = 0; i < (of.seeds || 0); i++) {
      const x = rng() * S, y = rng() * S, az = rng() * 6.28, len = 0.05 + rng() * 0.06, h = of.deep * (0.6 + 0.35 * rng());
      _gdStraw(P, x, y, h, az, len, 0.0006, 0, 0.1, straw[0], 1.1);
      for (let k = 0; k < 9; k++) { const t = 0.55 + 0.05 * k; _gdStraw(P, x + Math.cos(az) * len * t, y + Math.sin(az) * len * t, h + 0.001, az + (k % 2 ? 0.7 : -0.7), 0.007, 0.0011, 0, 0, straw[k % 2], 1.05); }
    }
  },
});
