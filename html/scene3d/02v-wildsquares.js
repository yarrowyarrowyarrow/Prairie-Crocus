// html/scene3d/02v-wildsquares.js — what the ground of a wild landscape is built of (V5.14, F477).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// Until V5.14 the seven landscapes a person can walk stood on one painted green. Which
// ground each has is src/wild_ground.py's to say; what each is made of is here, built of its
// own pieces and photographed as every ground is (02g-ground.js), and how it lies and what
// stands up out of it is 02w-wildwalk.js.
//
//   parkland      a closed sward half a metre high, old grass under it, low leaves in it
//   mixedgrass    small bunches, and between them soil the sun baked pale
//   foothills     big tussocks of fine blades, domes of grey straw under the green
//   streamside    broad bright blades over dark soil
//   sedge_meadow  long blades out of a mat of last year's
//   forest        a wood's floor: needles, twigs, curled leaves, moss, low leaves over all
//   mountain      the same higher up: long needles, cones, stones, thin grass
//   leaf_floor    under a broadleaved crown, last year's leaves, flat and gone grey
//   needle_floor  under a conifer, its needles, its twigs and its cones
//   moss          fronds one over another, like shingles
//   sward_…       a length of each as it stands, seen from the side
//
// How tall, how thick and what colour are stated estimates (P9), read off photographs of
// plants in such places (docs/plans/V5.14-the-ground-of-a-wild-landscape.md). No kind of
// grass, moss or leaf is named by any of it.
//
// Arithmetic alone, so that a background thread can do it (chunks.js, SCENE3D_THREAD).

// A grass from the frost until it greens up: cured, leaning, more of last year's in it.
const _wsAsleep = (of, more) => Object.assign({}, of, { through: 0.3, lean: [of.lean[0] + 0.32, of.lean[1] + 0.3], straw: 0.55, thatch: Math.round((of.thatch || 0) * 1.6 + 1500), seeds: 0, leaves: Math.round((of.leaves || 0) * 0.12) }, more);

const _WS = {
  parkland: { make: 'bunch', size: 1.6, px: 1024, deep: 0.18, through: 0.42, each: 0.115, blades: 130, long: [0.09, 0.26], wide: [0.0011, 0.0030], lean: [0.1, 1.1], bend: [0.6, 2.0],
              low: '#59663d', high: ['#71874e', '#7d9258', '#657b47', '#959e64', '#748a5b', '#a8a672'], straw: 0.22, thatch: 3400, seeds: 36, leaves: 380 },
  mixedgrass: { make: 'bunch', size: 1.4, px: 1024, deep: 0.1, through: 0.4, each: 0.1, blades: 104, long: [0.05, 0.15], wide: [0.0007, 0.0016], lean: [0.2, 1.3], bend: [0.8, 2.3],
                low: '#75775c', high: ['#8d9b72', '#9ba27a', '#7f8f6c', '#a9a981', '#8c9e80', '#b3af88'], straw: 0.36, thatch: 4600, seeds: 44, leaves: 90, old: ['#c0b591', '#a89d7d', '#8c8267'], soil: '#7c705a', heap: [260, 130, 70] },
  foothills: { make: 'bunch', size: 1.6, px: 1024, deep: 0.2, through: 0.42, each: 0.2, blades: 330, long: [0.13, 0.31], wide: [0.0007, 0.0015], lean: [0.05, 1.25], bend: [0.6, 2.0],
               low: '#626e55', high: ['#7a8e6a', '#889b76', '#6d826a', '#9ba277', '#81977c', '#a5a983'], straw: 0.32, thatch: 5600, seeds: 30, leaves: 90, old: ['#b9ad8a', '#a09372', '#857a5f'], soil: '#4d4335' },
  streamside: { make: 'bunch', size: 1.6, px: 1024, deep: 0.2, through: 0.5, each: 0.105, blades: 104, long: [0.12, 0.33], wide: [0.0020, 0.0046], lean: [0.05, 0.95], bend: [0.5, 1.8],
                low: '#4f6838', high: ['#6c8c46', '#7a9850', '#5f7f40', '#87a05a', '#719758', '#92a765'], straw: 0.09, thatch: 1800, seeds: 12, leaves: 560, soil: '#33291f' },
  sedge_meadow: { make: 'bunch', size: 1.6, px: 1024, deep: 0.2, through: 0.48, each: 0.1, blades: 112, long: [0.14, 0.34], wide: [0.0016, 0.0036], lean: [0.08, 1.1], bend: [0.6, 2.0],
                  low: '#546935', high: ['#6a8f42', '#77994b', '#5e843b', '#87a457', '#73944f', '#97a663'], straw: 0.15, thatch: 6200, seeds: 8, leaves: 120, old: ['#cdbc8d', '#b19d70', '#8f7d58'], soil: '#292219' },
};
Object.assign(GROUND_OF, _WS, {
  parkland_asleep: _wsAsleep(_WS.parkland, { low: '#7c6c4b', high: ['#bda978', '#ab9666', '#ccb988', '#9b875d', '#b59e6e'] }),
  mixedgrass_asleep: _wsAsleep(_WS.mixedgrass, { low: '#9a8c6e', high: ['#c6b792', '#b5a57f', '#d1c4a1', '#a89a78', '#bfae89'] }),
  foothills_asleep: _wsAsleep(_WS.foothills, { low: '#847a5f', high: ['#bcae87', '#a99c78', '#cbbd97', '#988c6d', '#b2a57e'] }),
  streamside_asleep: _wsAsleep(_WS.streamside, { low: '#71603f', high: ['#b39b69', '#a08957', '#c2ab79', '#8e794d', '#ab9360'] }),
  sedge_meadow_asleep: _wsAsleep(_WS.sedge_meadow, { low: '#806e4a', high: ['#c5ae78', '#b39c67', '#d3bd89', '#a18b5a', '#bda570'] }),

  // A wood's floor, bottom to top: `heave` the share of its depth it rises and falls by; how many of each thing lie on it;
  // `moss` the share of it that moss has, by the damper half of a slow wave; `low` how many low leafy things stand over it.
  forest: { make: 'duff', size: 1.5, px: 1024, deep: 0.13, through: 0.45, heave: 0.3, heap: [240, 120, 64], base: '#4a3d30', crumbs: 900,
            needles: 3200, needle: [0.010, 0.026], needleTones: ['#7c614a', '#8f7355', '#644c39', '#a28764', '#806a54'], twigs: 60, cones: 5, stones: 0,
            fallen: 460, big: 1, leafTones: ['#7d6b58', '#6c5b49', '#8d7a65', '#5b4c3c', '#766451', '#9c8971'], moss: 0.3, fronds: 4200, mossTones: ['#5f7134', '#6e8040', '#50632b', '#7f8c49', '#465a28'],
            low: 420, lowTall: [0.03, 0.14], lowTones: ['#4b6637', '#567241', '#637f49', '#425a32', '#6e8752', '#52703b'],
            each: 0.19, some: 0.16, blades: 36, long: [0.06, 0.15], wide: [0.0012, 0.0026], lean: [0.1, 1.0], bend: [0.6, 1.9], straw: 0.2, low_: '#4d5c33', high: ['#667d42', '#74884d', '#5a713a'] },
  mountain: { make: 'duff', size: 1.5, px: 1024, deep: 0.1, through: 0.42, heave: 0.4, heap: [230, 120, 64], base: '#574636', crumbs: 1500,
              needles: 5200, needle: [0.018, 0.058], needleTones: ['#8b725a', '#9e8468', '#745d49', '#b2987a', '#85705c', '#665242'], twigs: 110, cones: 20, stones: 150,
              stoneTones: ['#a9a297', '#8f8980', '#bdb5a8', '#7e7972', '#9f9184'], fallen: 24, big: 0.8, leafTones: ['#75634f', '#64533f', '#86735c'], moss: 0.13, fronds: 1800, mossTones: ['#6a7a3c', '#7b8a48', '#586a31', '#8b9653'],
              low: 300, lowTall: [0.015, 0.09], lowTones: ['#4c6e36', '#5a7c40', '#426230', '#6a874b', '#758a55'],
              each: 0.13, some: 0.4, blades: 44, long: [0.05, 0.13], wide: [0.0009, 0.0019], lean: [0.15, 1.15], bend: [0.7, 2.1], straw: 0.34, low_: '#5f6740', high: ['#74874f', '#84945c', '#677a48', '#959a69'] },
  leaf_floor: { make: 'duff', size: 1.2, px: 1024, deep: 0.055, heave: 0.2, heap: [240, 120, 64], base: '#40342a', crumbs: 700,
                needles: 0, needle: [0.01, 0.02], needleTones: ['#8d6d4c'], twigs: 54, cones: 0, stones: 0,
                fallen: 1250, big: 1, leafTones: ['#85776a', '#73665a', '#978a7a', '#62564b', '#7d7063', '#a89b89', '#6b5e51', '#574b41', '#8c7d6b'], moss: 0.05, fronds: 700, mossTones: ['#7c8f41', '#90a24f', '#6a7f38'],
                low: 50, lowTall: [0.015, 0.05], lowTones: ['#64853f', '#75954b', '#58783a'],
                each: 0.12, some: 0.13, blades: 22, long: [0.03, 0.09], wide: [0.0010, 0.0022], lean: [0.1, 1.0], bend: [0.6, 1.9], straw: 0.3, low_: '#62703f', high: ['#7d9350', '#8b9d5c', '#708747'] },
  needle_floor: { make: 'duff', size: 1.2, px: 1024, deep: 0.05, heave: 0.34, heap: [230, 120, 64], base: '#46372a', crumbs: 1100,
                  needles: 9000, needle: [0.011, 0.040], needleTones: ['#785d45', '#8b6e53', '#624a37', '#9f8364', '#6f5a45', '#54402f', '#87705a'], twigs: 96, cones: 15, stones: 0,
                  fallen: 26, big: 0.8, leafTones: ['#a38c70', '#8a745b', '#b9a486'], moss: 0.1, fronds: 1300, mossTones: ['#7c8f41', '#90a24f', '#6a7f38'],
                  low: 16, lowTall: [0.012, 0.04], lowTones: ['#64853f', '#75954b', '#58783a'], each: 0, some: 0 },
  moss: { make: 'duff', size: 1.0, px: 1024, deep: 0.05, heave: 0.7, base: '#3f4a24', crumbs: 0,
          needles: 420, needle: [0.010, 0.03], needleTones: ['#96724d', '#ab865d', '#7a5a3c'], twigs: 14, cones: 1, stones: 0,
          fallen: 18, big: 0.9, leafTones: ['#a38c70', '#8a745b', '#b9a486'], moss: 1, fronds: 7200, mossTones: ['#61753a', '#718445', '#516630', '#828f50', '#475b2b', '#90995c'],
          low: 60, lowTall: [0.012, 0.045], lowTones: ['#5b7c3d', '#6c8e48', '#50703a'], each: 0, some: 0 },

  // As each stands, from the side (02p-tufts.js).
  sward_parkland: { make: 'sward', laid: true, alone: true, size: 1.0, cols: 2, rows: 4, px: 1024, feet: 5, deep: 0.05, through: 0.5, of: 'parkland', blades: 408, fat: 0.0038, spread: 0.52, heads: 6 },
  sward_parkland_asleep: { make: 'sward', laid: true, alone: true, size: 1.0, cols: 2, rows: 4, px: 1024, feet: 5, deep: 0.05, through: 0.4, of: 'parkland_asleep', blades: 380, fat: 0.0036, spread: 0.72, heads: 6 },
  sward_mixedgrass: { make: 'sward', laid: true, alone: true, size: 1.0, cols: 2, rows: 6, px: 1024, feet: 6, deep: 0.05, through: 0.45, of: 'mixedgrass', blades: 437, fat: 0.0034, spread: 0.95, heads: 5, forms: [0, 0, 2] },
  sward_mixedgrass_asleep: { make: 'sward', laid: true, alone: true, size: 1.0, cols: 2, rows: 6, px: 1024, feet: 6, deep: 0.05, through: 0.4, of: 'mixedgrass_asleep', blades: 408, fat: 0.0033, spread: 1.05, heads: 5, forms: [0, 0, 2] },
  sward_foothills: { make: 'sward', laid: true, alone: true, size: 1.0, cols: 2, rows: 4, px: 1024, feet: 3, deep: 0.05, through: 0.45, of: 'foothills', blades: 646, fat: 0.0025, spread: 0.72, heads: 5, forms: [0, 1], old: ['#cabf9c', '#b3a680', '#918563', '#a69670'] },
  sward_foothills_asleep: { make: 'sward', laid: true, alone: true, size: 1.0, cols: 2, rows: 4, px: 1024, feet: 3, deep: 0.05, through: 0.4, of: 'foothills_asleep', blades: 608, fat: 0.0025, spread: 0.88, heads: 5, forms: [0, 1], old: ['#cabf9c', '#b3a680', '#918563', '#a69670'] },
  sward_streamside: { make: 'sward', laid: true, alone: true, size: 1.0, cols: 2, rows: 4, px: 1024, feet: 5, deep: 0.05, through: 0.55, of: 'streamside', blades: 285, fat: 0.0054, spread: 0.46, heads: 3, forms: [1, 1, 0] },
  sward_streamside_asleep: { make: 'sward', laid: true, alone: true, size: 1.0, cols: 2, rows: 4, px: 1024, feet: 5, deep: 0.05, through: 0.4, of: 'streamside_asleep', blades: 266, fat: 0.005, spread: 0.7, heads: 3, forms: [1, 1, 0] },
  sward_sedge_meadow: { make: 'sward', laid: true, alone: true, size: 1.0, cols: 2, rows: 4, px: 1024, feet: 5, deep: 0.05, through: 0.52, of: 'sedge_meadow', blades: 351, fat: 0.0046, spread: 0.56, heads: 3, forms: [0] },
  sward_sedge_meadow_asleep: { make: 'sward', laid: true, alone: true, size: 1.0, cols: 2, rows: 4, px: 1024, feet: 5, deep: 0.05, through: 0.4, of: 'sedge_meadow_asleep', blades: 342, fat: 0.0043, spread: 0.85, heads: 3, forms: [0] },
  sward_forest: { make: 'sprays', laid: true, alone: true, size: 1.0, cols: 2, rows: 4, px: 1024, deep: 0.06, through: 0.5, of: 'forest', stems: 30, blades: 60, fat: 0.0044, spread: 0.6 },
  sward_mountain: { make: 'sprays', laid: true, alone: true, size: 1.0, cols: 2, rows: 4, px: 1024, deep: 0.06, through: 0.48, of: 'mountain', stems: 22, blades: 120, fat: 0.0036, spread: 0.72 },
});
// A wood's floor keeps its moss and most of its low leaves through the cold; what was grass is straw, and more has come down.
Object.assign(GROUND_OF, {
  forest_asleep: Object.assign({}, GROUND_OF.forest, { through: 0.35, fallen: 760, low: 250, lowTones: ['#5f6d3e', '#73793f', '#8a7a4a', '#7a5f3d', '#56683a'], straw: 0.95, mossTones: ['#77873f', '#8a974b', '#667636', '#9ba457'] }),
  mountain_asleep: Object.assign({}, GROUND_OF.mountain, { through: 0.32, low: 120, lowTones: ['#6f7447', '#86784a', '#7a5f3d', '#61703f'], straw: 0.95 }),
  sward_forest_asleep: Object.assign({}, GROUND_OF.sward_forest, { of: 'forest_asleep', stems: 13, blades: 80 }),
  sward_mountain_asleep: Object.assign({}, GROUND_OF.sward_mountain, { of: 'mountain_asleep', stems: 9 }),
});

// ── the pieces ──────────────────────────────────────────────────────────────

// A frond of moss: a stem, and leaves along both sides of it that grow short toward its tip.
function _wsFrond(P, x, y, z, az, len, up, col, light) {
  const n0 = P.n, t0 = P.t, c = Math.cos(az), s = Math.sin(az), n = 7, tilt = (t) => up * (1 - 1.2 * t);
  for (let k = 0; k < n; k++) {
    const t = (k + 0.4) / n, px = x + c * len * t, py = y + s * len * t, pz = z + up * len * (t - 0.6 * t * t), long = len * 0.4 * Math.sin(Math.PI * (0.22 + 0.7 * t)), half = len * 0.052, l = light * (0.7 + 0.5 * t);
    for (const e of [-1, 1]) {
      const a = az + e * 0.98, dx = Math.cos(a), dy = Math.sin(a), nx = -c * tilt(t) + e * s * 0.45, ny = -s * tilt(t) - e * c * 0.45;
      const i = P.at(px - dy * half, py + dx * half, pz, nx, ny, 0.9, col, l * 0.86, 0, 0); P.at(px + dy * half, py - dx * half, pz, nx, ny, 0.9, col, l * 0.92, 0, 0); P.at(px + dx * long, py + dy * long, pz - long * 0.12, nx, ny, 0.9, col, l * 1.12, 1, 0);
      P.tri(i, i + 1, i + 2);
    }
  }
  const tip = P.at(x + c * len, y + s * len, z + up * len * 0.4, 0, 0, 1, col, light * 1.2, 1, 0); P.at(x + c * len * 0.72 - s * len * 0.05, y + s * len * 0.72 + c * len * 0.05, z + up * len * 0.42, 0, 0, 1, col, light, 0, 0); P.at(x + c * len * 0.72 + s * len * 0.05, y + s * len * 0.72 - c * len * 0.05, z + up * len * 0.42, 0, 0, 1, col, light, 0, 0);
  P.tri(tip, tip + 1, tip + 2);
  P.wrap(n0, t0, x, y, len * 1.3);
}
// A cone lying on its side, its scales one over another and a little open.
function _wsCone(P, x, y, z, az, len, half, tones, light, rng) {
  const n0 = P.n, t0 = P.t, c = Math.cos(az), s = Math.sin(az), rows = 9;
  for (let j = 0; j < rows; j++) {
    const t = (j + 0.3) / rows, r = half * Math.pow(Math.sin(Math.PI * (0.16 + 0.8 * t)), 0.7), u = (t - 0.5) * len;
    for (let k = 0; k < 8; k++) {
      const a = (k + (j % 2) / 2) / 8 * 6.283, h = Math.sin(a); if (h < -0.35) continue;
      const out = Math.cos(a), wide = r * 0.5, on = len / rows * 1.7, l = light * (0.62 + 0.3 * rng()), tone = tones[(j + k) % tones.length], px = (q, w, d) => { const v = r * d * out + w * -h, e = u + q; return [x + e * c - v * s, y + e * s + v * c, z + half + r * d * h + w * out * 0.6]; };
      const nx = -out * s + 0.4 * c, ny = out * c + 0.4 * s, nz = 0.25 + h, A = px(-on * 0.3, -wide * 0.6, 0.86), B = px(-on * 0.3, wide * 0.6, 0.86), C = px(on * 0.7, wide, 1.06), D = px(on * 0.7, -wide, 1.06), E = px(on, 0, 1.12);
      const i = P.at(...A, nx, ny, nz, tone, l * 0.6, 0, 0); P.at(...B, nx, ny, nz, tone, l * 0.6, 0, 1); P.at(...C, nx, ny, nz, tone, l, 1, 1); P.at(...D, nx, ny, nz, tone, l, 1, 0); P.at(...E, nx, ny, nz, tone, l * 1.22, 1, 0.5);
      P.tri(i, i + 1, i + 2); P.tri(i, i + 2, i + 3); P.tri(i + 3, i + 2, i + 4);
    }
  }
  P.wrap(n0, t0, x, y, len);
}
// Something low and leafy, one of three habits by chance: a ring of leaves on top of a short stem, small ones by pairs
// along a runner, or leaves in threes.
function _wsLow(P, x, y, z, tall, tones, light, rng) {
  const n0 = P.n, t0 = P.t, tone = tones[Math.floor(rng() * tones.length)], turn = rng() * 6.283, way = rng(), leaf = (px, py, pz, a, up, len, half, form, l) => { const d = _upUnit([Math.cos(a), Math.sin(a), up]), m = _upUnit([-Math.cos(a) * up, -Math.sin(a) * up, 1]); _upLeaf(P, [px, py, pz], d, m, len, half, form, tone, l, 0.22); };
  if (way < 0.42) {
    const n = 5 + Math.floor(rng() * 2), len = 0.022 + 0.022 * rng();
    for (let k = 0; k < n; k++) leaf(x, y, z + tall, turn + k / n * 6.283 + (rng() - 0.5) * 0.2, 0.12 + rng() * 0.22, len * (0.85 + 0.3 * rng()), len * 0.33, 'oval', light * (0.92 + 0.16 * rng()));
  } else if (way < 0.72) {
    const n = 6 + Math.floor(rng() * 5); let px = x, py = y, a = turn;
    for (let k = 0; k < n; k++) { const len = 0.010 + 0.007 * rng(); for (const e of [-1, 1]) leaf(px, py, z + tall * 0.4 + 0.003, a + e * 1.45, 0.35, len, len * 0.44, 'round', light * (0.9 + 0.2 * rng())); px += Math.cos(a) * 0.014; py += Math.sin(a) * 0.014; a += (rng() - 0.5) * 0.7; }
  } else {
    const n = 2 + Math.floor(rng() * 3);
    for (let q = 0; q < n; q++) { const a = turn + q / n * 6.283 + rng() * 0.6, out = 0.02 + 0.03 * rng(), len = 0.018 + 0.016 * rng(), px = x + Math.cos(a) * out, py = y + Math.sin(a) * out, b = rng() * 6.283; for (const e of [-1, 0, 1]) leaf(px, py, z + tall * (0.6 + 0.4 * rng()), b + e * 1.35, 0.2, len, len * 0.36, 'oval', light * (0.9 + 0.2 * rng())); }
  }
  P.wrap(n0, t0, x, y, 0.13);
}

Object.assign(GROUND_MAKE, {
  duff: (P, of, rng) => {
    const S = of.size, hill = groundWave(71, 4), knob = groundWave(72, 11), damp = groundWave(73, 3), wet = groundWave(74, 8), z = (u, v) => of.deep * of.heave * (0.62 * hill(u, v) + 0.38 * knob(u, v)), at = (x, y) => z(x / S, y / S), rgb = (list) => (list || []).map(_gdRgb), pick = (list) => list[Math.floor(rng() * list.length)];
    // Whether moss has a place: its share of the square, by two slow waves, so that it is in patches with no straight side.
    const mossy = (x, y) => { const u = x / S, v = y / S; return of.moss >= 1 || 0.6 * damp(u, v) + 0.4 * wet(u, v) < 0.24 + 0.5 * of.moss - (of.moss < 0.01 ? 1 : 0); };
    P.grain = [0, 0, of.heap ? 3 : 0.6]; _gdFloor(P, 44, z, _gdRgb(of.base), () => 0.86);
    const needleTones = rgb(of.needleTones), leafTones = rgb(of.leafTones), mossTones = rgb(of.mossTones), lowTones = rgb(of.lowTones);
    P.grain = [0, 0, 1]; for (let i = 0; i < of.crumbs; i++) { const x = rng() * S, y = rng() * S; _gdLump(P, x, y, at(x, y), 0.0014 + 0.0042 * rng() * rng(), 0.7, pick(rng() < 0.5 ? needleTones : leafTones), 0.55 + 0.35 * rng(), rng, 5); }
    if (of.stones) { P.grain = [0, 0, 1.5]; const tones = rgb(of.stoneTones); for (let i = 0; i < of.stones; i++) { const x = rng() * S, y = rng() * S, r = 0.003 + 0.04 * Math.pow(rng(), 5); (r > 0.012 ? _gdStone(P, x, y, at(x, y) - r * 0.3, r, r * (0.4 + 0.3 * rng()), 0.5, pick(tones), 0.84 + 0.3 * rng(), rng, 7) : _gdPebble(P, x, y, at(x, y) - r * 0.3, r, pick(tones), 0.84 + 0.3 * rng(), rng)); } }
    // What came down, one thing over another as it fell: leaves, then needles over and under them, then twigs.
    const layer = of.deep * 0.34, leaves = () => {
      P.grain = [0, 0, 7.02];
      const side = Math.max(1, Math.round(Math.sqrt(of.fallen)));
      for (let i = 0; i < side * side; i++) {
        const [x, y] = _gdPlace((i * 7919) % (side * side), side, S, rng), kind = rng(), big = of.big * (0.7 + 0.6 * rng());
        const [form, len, half] = kind < 0.5 ? ['round', 0.046, 0.021] : kind < 0.72 ? ['heart', 0.066, 0.024] : kind < 0.9 ? ['oval', 0.056, 0.018] : ['oval', 0.07, 0.009];
        // (Its own chance goes with it: a leaf's blotches are by that, 02g-ground.js.)
        P.grain = [0, 0, 7 + rng() * 0.98];
        _ltLeaf(P, x, y, at(x, y) + 0.001 + layer * i / (side * side), rng() * 6.283, len * big, half * big, form, (rng() - 0.35) * 1.0, (rng() - 0.35) * 1.4, (rng() - 0.5) * 0.4, 0.72 + rng() * 0.4, pick(leafTones));
      }
    }, needles = (n, z0, z1) => { P.grain = [0, 0, 0.5]; for (let i = 0; i < n; i++) { const x = rng() * S, y = rng() * S; _gdStraw(P, x, y, at(x, y) + z0 + (z1 - z0) * rng(), rng() * 6.283, _gdBetween(rng, of.needle), 0.00045 + 0.0005 * rng(), (rng() - 0.5) * 0.12, (rng() - 0.5) * 0.35, pick(needleTones), 0.7 + 0.5 * rng()); } };
    needles(Math.round(of.needles * 0.62), 0.001, layer * 0.6);
    if (of.fallen) leaves();
    needles(Math.round(of.needles * 0.38), layer * 0.4, layer * 1.02);
    P.grain = [0, 0, 1.7];
    for (let i = 0; i < of.twigs; i++) {
      const x = rng() * S, y = rng() * S, az = rng() * 6.283, len = 0.03 + 0.15 * rng() * rng(), half = 0.0008 + 0.0022 * rng() * rng(), tone = [[0.42, 0.35, 0.28], [0.53, 0.46, 0.38], [0.36, 0.28, 0.21]][i % 3], h = at(x, y) + layer * (0.6 + 0.5 * rng()), l = 0.8 + 0.35 * rng();
      _gdStraw(P, x, y, h, az, len, half, 0, (rng() - 0.5) * 0.4, tone, l);
      for (let k = 0; k < 3; k++) if (rng() < 0.6) { const t = 0.3 + 0.5 * rng(); _gdStraw(P, x + Math.cos(az) * len * t, y + Math.sin(az) * len * t, h + 0.001, az + (rng() < 0.5 ? 1 : -1) * (0.5 + 0.5 * rng()), len * (0.2 + 0.25 * rng()), half * 0.6, 0.05, (rng() - 0.5) * 0.3, tone, l); }
    }
    // Fronds one over another, the lower ones first; the highest of a mound catch the light.
    P.grain = [0, 0, 0.3];
    const side = Math.round(Math.sqrt(of.fronds / Math.max(0.05, of.moss)));
    for (let pass = 0; pass < 2; pass++) for (let i = 0; i < side * side; i += 2) {
      const [x, y] = _gdPlace((i * 7919 + pass * 31) % (side * side), side, S, rng); if (!mossy(x, y)) continue;
      const u = x / S, v = y / S, high = (z(u, v) / (of.deep * of.heave) - 0.5), len = 0.017 + 0.02 * rng();
      _wsFrond(P, x, y, at(x, y) + 0.002 + pass * 0.006 + (of.moss < 1 ? 0.004 : 0), rng() * 6.283, len, 0.3 + 0.5 * rng(), pick(mossTones), (0.78 + 0.14 * pass + 0.5 * high) * (0.88 + 0.26 * rng()));
    }
    if (of.each) { P.grain = [0, 0, 0.4]; _wgBunches(P, Object.assign({}, of, { low: of.low_ }), rng, _WG_OLD.map(_gdRgb), at); }
    P.grain = [0, 0, 1.2];
    for (let i = 0; i < of.cones; i++) { const x = rng() * S, y = rng() * S, len = 0.026 + 0.022 * rng(); _wsCone(P, x, y, at(x, y) + layer * 0.7, rng() * 6.283, len, len * (0.24 + 0.14 * rng()), [[0.55, 0.42, 0.3], [0.64, 0.5, 0.36], [0.47, 0.35, 0.25]], 0.95 + 0.2 * rng(), rng); }
    // In patches, as they spread from the root: thick here and hardly any there.
    P.grain = [0, 0, 0.35]; const thick = groundWave(75, 5);
    for (let i = 0, n = 0; n < of.low && i < of.low * 6; i++) {
      const x = rng() * S, y = rng() * S; if (rng() > Math.pow(thick(x / S, y / S), 1.4) * 1.5) continue;
      n++; _wsLow(P, x, y, at(x, y) + layer * 0.4, _gdBetween(rng, of.lowTall), lowTones, 0.8 + 0.32 * rng(), rng);
    }
  },
  // What grows low in a wood as it stands, from the side: a length of it, leafy stems and some blades of grass out of the
  // litter all along, lower toward either end. (One plant to a picture, it was sprigs stuck in a floor.)
  sprays: (P, of, rng) => {
    const its = GROUND_OF[of.of], cw = of.size / of.cols, ch = of.size / of.rows, low = _gdRgb(its.low_), high = its.high.map(_gdRgb), tones = its.lowTones.map(_gdRgb), straw = ['#b9ab84', '#a39570', '#857658'].map(_gdRgb), stem = _gdRgb('#5d5a3c'), fat = ch * of.fat;
    P.grain = [0, 0, 0.35];
    for (let i = 0; i < of.cols * of.rows; i++) {
      const x0 = (i % of.cols) * cw, y0 = Math.floor(i / of.cols) * ch + ch * SWARD_GAP, most = ch * (1 - 2 * SWARD_GAP), g = SWARD_GAP * ch / cw, within = (x) => Math.min(x0 + (1 - g) * cw, Math.max(x0 + g * cw, x));
      // Two or three to a length that stand higher than the rest, and what is between them.
      const crests = Array.from({ length: 3 }, (_, k) => [(k + 0.2 + 0.6 * rng()) / 3, 0.55 + 0.45 * rng()]), rise = (u) => { let v = 0.34; for (const [m, h] of crests) v = Math.max(v, h * Math.exp(-(((u - m) / 0.13) ** 2))); return v * (1 - 0.5 * Math.pow(Math.abs(2 * u - 1), 3)); };
      for (let k = 0; k < of.blades; k++) {
        const u = 0.05 + 0.9 * rng(), a = of.spread * (2 * rng() - 1) * (0.5 + 0.6 * rng()), dry = rng() < its.straw, h = most * rise(u) * (0.3 + 0.75 * Math.pow(rng(), 1.6)), x = x0 + u * cw, len = Math.min(h / Math.max(0.4, Math.cos(a)), Math.min(x - x0, x0 + cw - x) / Math.max(0.1, Math.sin(Math.abs(a) + 0.35)));
        _wgBlade(P, x, y0, 0.006 + 0.03 * rng(), a, Math.max(0.02 * ch, len), fat * (0.5 + 0.7 * rng()), Math.sign(a) * 0.6 * rng(), dry ? straw[2] : low, dry ? straw[Math.floor(rng() * 3)] : high[Math.floor(rng() * high.length)], 0.8 + 0.34 * rng());
      }
      for (let k = 0; k < of.stems; k++) {
        const near = k / of.stems, u = 0.07 + 0.86 * ((k * 0.618) % 1), h = most * rise(u) * (0.42 + 0.56 * rng()), foot = x0 + u * cw, top = within(foot + (rng() - 0.5) * 0.12 * ch), tone = tones[Math.floor(rng() * tones.length)], light = (0.74 + 0.3 * near) * (0.9 + 0.22 * rng()), depth = 0.012 + 0.03 * near;
        _upTwig(P, [foot, y0, depth], [top, y0 + h * 0.9, depth], ch * 0.0045, stem, light * 0.8);
        const leaf = (px, py, a, up, len, half, form) => { const d = _upUnit([Math.cos(a), up, 0.75 * Math.sin(a)]), m = _upUnit([-Math.cos(a) * up * 0.7, 0.8, 0.62]); if (within(px + d[0] * len) === px + d[0] * len) _upLeaf(P, [px, py, depth], d, m, len, half, form, tone, light * (0.92 + 0.18 * rng()), 0.3); };
        if (rng() < 0.5) { const n = 5 + Math.floor(rng() * 2), len = ch * (0.14 + 0.08 * rng()), turn = rng() * 6.283; for (let j = 0; j < n; j++) leaf(top, y0 + h * 0.9, turn + j / n * 6.283, 0.12 + 0.2 * rng(), len, len * 0.36, 'oval'); }
        else for (let j = 0, n = 3 + Math.floor(rng() * 3); j < n; j++) { const t = 0.3 + 0.68 * j / (n - 1), len = ch * (0.12 + 0.05 * rng()) * (1.15 - 0.4 * t); for (const e of [0, Math.PI]) leaf(foot + (top - foot) * t, y0 + h * 0.9 * t, e + (rng() - 0.5) * 0.7, 0.35 + 0.2 * rng(), len, len * 0.4, 'oval'); }
      }
    }
  },
});
