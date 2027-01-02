// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The conifers: needles all round a twig, and limbs in tiers (V4.65, F369) ─
//
// The owner, on Jack Pine: "Needles should be in clumps, The tree form look
// sparse and deciduous"; on Common Juniper: "The shape is the least accurate
// aspect as it looks disconnected." Until V4.65 a conifer's spray was a flat
// painted mask: a spruce wore dark stars, a pine something like maple leaves.
//
// This builds the branch end needle by needle, at life size, into the same
// pieces 22d-woodysprays.js builds a leafy one into, so everything after is
// that chunk's and 22f-spraylook.js's: how large an end the crown needs, its
// photograph, and the light on it. Three things are a conifer's own:
//
//  * **needles stand all round a twig**, so a twig is a brush with thickness.
//    Each is lit by where it stands on the brush: above, in the sun; beneath,
//    in the shade of the rest (`_ndBrush`);
//  * how they are borne: one by one in a spiral (a spruce), in whorls of three
//    (a juniper), in pairs from a sheath (a pine), in rosettes on spurs along
//    last year's twigs (a tamarack), or as scales pressed to a cord
//    (`needle.borne`);
//  * how a branch divides: a spruce's flat spray, a pine's few candles each
//    ending in a brush, a juniper's crowd of short twigs.
//
// A row, metres and radians. `needle`: `wide`; `long`, by what the recorded
// length is multiplied where the photographs show longer; `per` how many to a metre of
// twig (nodes: whorls, pairs, rosettes); `stand` how far off its twig;
// `sweep` how far those beneath turn up to the light; `bow` how much it
// curves on toward the tip; `held` the share of a twig's length, from its
// tip, that keeps its needles; `new` how much paler this year's are; `white`
// how white its upper side is, the side toward the twig's tip (a juniper's);
// `comb` how far they are combed to a twig's two sides, 1 all the way (a fir's).
// `winter`: what the needles' colour is by in the cold months (`tint`), and
// `rust` what its newest turn to.
// `side`, `angle`, `aspect`: as a leafy row's; `taper`: the spray narrows to
// its tip as a fern does, more than 1 faster; `sub`: metres between the twigs
// on a side twig. `ring`: side twigs in rings instead, `year` metres apart (a
// year's growth), `many` to one, each `share` as long as what grew above it. `clump`: how wide one brush is, which is what the eye takes
// for the leaf from across a yard. `dark` and `inner`: how much its own needles
// and its own depth keep off it; `tint`: what the catalogue's colour, which is
// a whole tree's seen from off, is a needle's by (measured in photographs).
//
// Every number was read off photographs (docs/plans/V4.65-the-conifers.md
// says which), or is its genus's, and only as good as that (P9).

// `tier`: how a conical crown's limbs are borne (`_crTiers`). `gap` between
// whorls up the trunk, `each` limbs to one; `low` and `high` how steeply the
// lowest and the topmost rise; `sag`, and how far its tip then turns up
// (`lift`), in shares of its length; `bare` the share by the trunk with nothing
// on it; `wide` how far its side branches reach, in the same, `side` the angle
// they leave at and `hang` how much they droop; `uneven` how much shorter than
// the outline a limb may be; `flat` how far off level its cards stand round a
// branch, and `up` how much they face the sky; `climb` how steeply a seedling's
// lowest set out; `shape` its own outline, where the catalogue's word for one is
// too coarse: how wide it is from its lowest limb to its top, evenly up it, a
// share of its widest (`tierShape`); `cone`, that it is a cone while it is
// young, whatever it grows into; `whorl` over what share of a gap one whorl's
// limbs leave, less for limbs in layers with the sky between them; `crest` how
// much closer its side branches stand toward the top, where limbs are short and
// a trunk showed through (a fir's steeple); `stout` how thick a limb is for
// its length, by a spruce's. `low`: the same for a juniper's
// (`_wdLow`), with how many `limbs`, how high its `edge` stands to its middle,
// how many lie along the ground (`skirt`), how steeply a limb sets out
// (`rise`), how far its wood lies under its leaves (`sink`, metres), and the
// share of a limb from the root that shows any (`wood`).

const TIER_BASE = { stout: 1, whorl: 0.7, gap: 0.36, each: 5, low: -0.24, high: 0.85, sag: 0.09, lift: 0.17, bare: 0.08, wide: 0.36, side: 1.0, hang: 0.16, uneven: 0.34, flat: 0.7, up: 0.75, climb: 0.45, per: 2.2 };
const NEEDLE_BASE = {
  aspect: 0.7, stalk: 0, side: 0.022, angle: 0.85, taper: 0.8, sub: 0.03, plane: 0.45, climb: 0.15, least: 5, clump: 0.022,
  back: [1, 1, 1], flip: 0, gloss: 0.3, through: 0.22, open: 1, dark: 0.42, inner: 0.22, tint: [1.62, 1.36, 1.25],
  needle: { borne: 'spiral', wide: 0.0013, per: 1700, stand: 0.95, sweep: 0.7, bow: 0.2, held: 1, new: 0.35 },
  leaf: { wide: 0.07, vein: 'par', veins: 0, pale: 0, quilt: 0, ruled: 0 },        // what 22f-spraylook.js asks of a leaf
  twig: { col: '#a9794e', old: '#7d6a52', r: 0.0014, zig: 0.012 }, bud: { len: 0.004, wid: 0.0028, col: '#8a5a36' },
};
const NEEDLE_BY_SPECIES = {
  // Blue-green under a pale bloom and stiff, on pale tan twigs, each side twig a bottle brush, and they stand every
  // way from the branch (630812003, 145863430; the owner ticked its leaves when they lay in flat, dark fronds).
  'picea glauca': { aspect: 0.62, taper: 0.6, side: 0.026, angle: 0.8, plane: 0.95, climb: 0.3, sub: 0.034, clump: 0.027, tint: [1.95, 1.72, 1.82], inner: 0.16, twig: { col: '#c08f62', old: '#8a7159' },
    tier: { flat: 1.15, up: 0.55, hang: 0.22 } },
  // Half as long, blunt and closer, on rusty twigs.
  'picea mariana': { aspect: 0.55, taper: 0.6, tint: [1.62, 1.32, 1.12], tier: { gap: 0.27, each: 5, low: -0.5, high: 0.5, sag: 0.14, lift: 0.26, wide: 0.42, hang: 0.3 }, side: 0.016, sub: 0.022, clump: 0.016, needle: { wide: 0.0012, per: 2100, stand: 1.05 }, twig: { col: '#9a5f3a', old: '#6d5846', r: 0.0012 } },
  // Pairs, spread in a V and a little twisted, on the last hand's breadth or two of each shoot.
  'pinus banksiana': { tier: { gap: 0.44, each: 5, low: 0.0, high: 0.95, sag: 0.04, lift: 0.16, bare: 0.3, wide: 0.46, side: 0.95, hang: -0.3, uneven: 0.6, flat: 1.4, up: 0.45, per: 2.4 },
    aspect: 0.95, ring: { year: 0.1, many: 3, share: 0.85 }, angle: 0.95, plane: 1, climb: 0.55, clump: 0.05, open: 1, through: 0.24, gloss: 0.35,
    needle: { borne: 'pair', long: 1.3, wide: 0.0014, per: 620, stand: 0.72, sweep: 0.35, bow: 0.3, held: 0.17, new: 0.2, vee: 0.3 },
    twig: { col: '#8d5f3c', old: '#6f5a4a', r: 0.0026, zig: 0.02 }, bud: { len: 0.012, wid: 0.005, col: '#8a4a30' } },
  // The Jack Pine's kin (V5.16): pairs half as long again and kept for longer, a hand or two of each shoot a brush, on
  // short limbs that climb: a narrow yellow-green column beside the dark spruces (180617017, 465824131, 603535494).
  'pinus contorta': { tier: { gap: 0.5, each: 5, low: 0.05, high: 0.95, sag: 0.05, lift: 0.2, bare: 0.2, wide: 0.44, side: 0.9, hang: -0.3, uneven: 0.42, flat: 1.4, up: 0.45, per: 2.4, cone: 1, whorl: 0.45, crest: 0.25, shape: [0.62, 0.88, 1, 0.98, 0.9, 0.78, 0.6, 0.36, 0.1] },
    aspect: 0.9, ring: { year: 0.13, many: 3, share: 0.82 }, angle: 0.85, plane: 1, climb: 0.6, clump: 0.06, open: 1, through: 0.24, gloss: 0.35,
    needle: { borne: 'pair', wide: 0.0014, per: 560, stand: 0.62, sweep: 0.3, bow: 0.28, held: 0.22, new: 0.25, vee: 0.22 },
    twig: { col: '#a8683c', old: '#7d6656', r: 0.0028, zig: 0.02 }, bud: { len: 0.014, wid: 0.0055, col: '#8f4a2c' } },
  // Soft and flat, most to the two sides of a tan twig, in sprays that hang from limbs in layers, the sky between them
  // and their ends turned up; a round top (102119061, 159545535, 482637536).
  'pseudotsuga menziesii': { tier: { gap: 0.95, each: 7, low: -0.12, high: 0.72, sag: 0.12, lift: 0.3, bare: 0.1, wide: 0.44, hang: 0.3, uneven: 0.4, flat: 0.8, up: 0.65, whorl: 0.3, crest: 0.4, shape: [0.88, 1, 0.93, 0.83, 0.72, 0.6, 0.46, 0.31, 0.1] },
    aspect: 0.66, taper: 0.7, side: 0.03, angle: 0.85, plane: 0.75, climb: 0.1, sub: 0.038, clump: 0.036, back: [1.08, 1.12, 1.25], inner: 0.18,
    needle: { comb: 0.55, wide: 0.0016, per: 1350, stand: 1.05, sweep: 0.4, new: 0.45 },
    twig: { col: '#b08a5c', old: '#85735f', r: 0.0014 }, bud: { len: 0.0085, wid: 0.0034, col: '#7a4630' } },
  // Blunt and flat, in two ranks like the teeth of a comb, dark and shining with two white lines beneath, in flat ferny
  // sprays on close whorls: an even spire with a steeple for a top (322665353, 266620436, 52682838).
  'abies balsamea': { tier: { gap: 0.36, each: 7, low: -0.14, high: 0.8, sag: 0.05, lift: 0.12, wide: 0.44, hang: 0.06, uneven: 0.2, flat: 0.5, up: 0.85, whorl: 0.35, crest: 0.6, shape: [0.94, 1, 0.88, 0.74, 0.59, 0.44, 0.29, 0.15, 0.03] },
    aspect: 0.7, taper: 0.75, side: 0.036, angle: 0.8, plane: 0.22, climb: 0.08, sub: 0.042, clump: 0.036, back: [1.25, 1.3, 1.6], gloss: 0.45,
    needle: { comb: 0.72, wide: 0.0017, per: 1350, stand: 1.15, sweep: 0.3, bow: 0.1, new: 0.3 },
    twig: { col: '#b39a78', old: '#8d8377', r: 0.0015 }, bud: { len: 0.004, wid: 0.0036, col: '#8a5638' } },
  // Soft rosettes along fine twigs, gold in fall, and only their spurs in winter.
  'larix laricina': { tier: { gap: 0.42, each: 5, low: -0.12, high: 0.7, sag: 0.06, lift: 0.1, wide: 0.42, hang: 0.12, uneven: 0.45, flat: 1.1, up: 0.6 }, aspect: 0.8, side: 0.05, angle: 1.0, taper: 0.7, sub: 0.06, plane: 0.7, climb: 0.05, clump: 0.03, open: 0.75, through: 0.34, gloss: 0.15,
    needle: { borne: 'rosette', wide: 0.0009, per: 75, many: 17, stand: 0.85, sweep: 0.2, bow: 0.15, held: 1, new: 0 },
    twig: { col: '#a5744a', old: '#6e5a48', r: 0.0012, zig: 0.02 }, bud: { len: 0.0025, wid: 0.0024, col: '#5a4636' } },
  // Threes, sharp, standing straight out, a white stripe down each one's upper side.
  'juniperus communis': { low: { limbs: 44, edge: 0.34, skirt: 0.36, bare: 0.2, wide: 0.34, side: 0.85, hang: -0.25, flat: 1.2, up: 0.55, per: 2.4, rise: 0.5, sink: 0.05, wood: 0.45 }, aspect: 0.78, side: 0.022, angle: 0.8, taper: 0.6, sub: 0.024, plane: 0.8, climb: 0.1, clump: 0.026, through: 0.2, gloss: 0.3,
    tint: [1.42, 1.66, 0.95], dark: 0.58, inner: 0.42, winter: [0.98, 0.72, 0.56],
    needle: { borne: 'whorl', long: 1.4, wide: 0.0017, per: 210, stand: 0.9, sweep: 0.1, bow: -0.12, held: 1, new: 0.4, white: 0.36 },
    twig: { col: '#b08a58', old: '#8a6a4a', r: 0.0011, zig: 0.02 } },
  // Cords of scales, blue-green, in close ferny sprays that stand up off trailing limbs.
  'juniperus horizontalis': { low: { limbs: 46, edge: 0.5, skirt: 0.45, bare: 0.1, wide: 0.3, side: 0.8, hang: -0.5, flat: 1.1, up: 0.7, per: 2.2, rise: 0.12, sink: 0.035, wood: 0.5 }, tint: [1.14, 1.22, 0.96], dark: 0.55, inner: 0.36, winter: [0.92, 0.82, 0.54], rust: '#7d5439', aspect: 0.6, side: 0.011, angle: 0.7, taper: 0.6, sub: 0.008, plane: 0.7, climb: 0.25, clump: 0.014, through: 0.26, gloss: 0.25,
    needle: { borne: 'scale', wide: 0.0013, per: 2300, stand: 0.36, sweep: 0, bow: 0, held: 1, new: 0.5 },
    twig: { col: '#8f9a72', old: '#8a6a4a', r: 0.0009, zig: 0.03 }, bud: { len: 0 } },
  // The same cords on a tree (V5.16): steep limbs from the ground up, each ending in a flame of its own, grey-green and
  // olive in winter (630238520, 559055635, 623222316).
  'juniperus scopulorum': { tier: { gap: 0.2, each: 5, low: 0.34, high: 1.25, sag: 0, lift: 0.14, bare: 0.12, wide: 0.36, side: 0.7, hang: -0.5, uneven: 0.5, flat: 1.1, up: 0.6, climb: 0.9, per: 2.2, shape: [0.9, 1, 0.97, 0.9, 0.8, 0.67, 0.52, 0.33, 0.1] },
    dark: 0.5, inner: 0.32, winter: [1.05, 0.88, 0.62], aspect: 0.6, side: 0.02, angle: 0.62, taper: 0.6, sub: 0.013, plane: 0.8, climb: 0.25, clump: 0.016, through: 0.24, gloss: 0.2,
    needle: { borne: 'scale', long: 0.5, wide: 0.0012, per: 1900, stand: 0.36, sweep: 0, bow: 0, held: 1, new: 0.3 },
    twig: { col: '#8f9a72', old: '#8a6a4a', r: 0.0008, zig: 0.03 }, bud: { len: 0 } },
  // V5.39, the three that are planted in town. Stiff and thick, all round an orange-tan twig and bent on toward its tip, powder
  // blue at its newest, on level limbs in shelves from the lawn up with the dark between them (143549745, 119227370, 106777035).
  'picea pungens': { aspect: 0.66, taper: 0.62, side: 0.036, angle: 0.84, plane: 0.62, climb: 0.2, sub: 0.046, clump: 0.042, tint: [1.8, 1.72, 1.74], inner: 0.2, gloss: 0.35,
    needle: { wide: 0.0016, per: 1250, stand: 0.98, sweep: 0.3, bow: 0.28, new: 0.5 },
    tier: { gap: 0.56, each: 7, low: -0.06, high: 0.72, sag: 0.06, lift: 0.06, bare: 0.06, wide: 0.42, hang: 0.08, uneven: 0.26, flat: 0.7, up: 0.8, whorl: 0.34, crest: 0.4, shape: [0.95, 1, 0.91, 0.79, 0.66, 0.52, 0.37, 0.21, 0.05] },
    twig: { col: '#b87a4a', old: '#8a7058', r: 0.0021, zig: 0.01 }, bud: { len: 0.009, wid: 0.006, col: '#b07040' } },
  // Pairs as long as a finger, stiff and twisted, grey-green with the blue of their wax; heavy limbs from low down, each
  // ending in a cloud of its own with the sky between them, and a round top (116441667, 126862245, 116139232).
  'pinus sylvestris': { tier: { stout: 1.8, gap: 0.95, each: 5, low: -0.05, high: 0.95, sag: 0.08, lift: 0.2, bare: 0.42, wide: 0.55, side: 0.95, hang: -0.15, uneven: 0.6, flat: 1.2, up: 0.5, per: 2.5, whorl: 0.75, cone: 1, shape: [0.78, 0.95, 1, 0.98, 0.93, 0.85, 0.72, 0.53, 0.22] },
    aspect: 0.95, ring: { year: 0.14, many: 3, share: 0.84 }, angle: 0.9, plane: 1, climb: 0.55, clump: 0.036, open: 1, through: 0.2, gloss: 0.35, tint: [1.66, 1.64, 1.42],
    needle: { borne: 'pair', long: 1.1, wide: 0.0014, per: 430, stand: 0.95, sweep: 0.2, bow: 0.3, held: 0.24, new: 0.3, vee: 0.3 },
    twig: { col: '#a98a5c', old: '#8a6a50', r: 0.0028, zig: 0.02 }, bud: { len: 0.011, wid: 0.0045, col: '#9a5a3a' } },
  // The Tamarack's kin, its needles longer by half and more to a spur, on straw-coloured twigs, its level limbs a little up at
  // their ends: a broad open spire (35229675, 132499867, 69880822).
  'larix sibirica': { tier: { gap: 0.5, each: 5, low: -0.06, high: 0.68, sag: 0.05, lift: 0.15, wide: 0.44, hang: 0.14, uneven: 0.4, flat: 1.0, up: 0.6, whorl: 0.45, crest: 0.3, shape: [0.9, 1, 0.93, 0.82, 0.69, 0.55, 0.4, 0.23, 0.06] },
    aspect: 0.8, side: 0.055, angle: 1.0, taper: 0.7, sub: 0.066, plane: 0.7, climb: 0.05, clump: 0.045, open: 0.8, through: 0.3, gloss: 0.15, tint: [1.46, 1.28, 1.36],
    needle: { borne: 'rosette', long: 1.25, wide: 0.001, per: 66, many: 26, stand: 0.9, sweep: 0.2, bow: 0.2, held: 1, new: 0 },
    twig: { col: '#c9ab7c', old: '#7c6853', r: 0.0014, zig: 0.02 }, bud: { len: 0.003, wid: 0.003, col: '#5a4434' } },
};

const _NEEDLE_ROWS = new Map();
function needleRowFor(p) {
  const d = p.drawn, sp = (p.species || '').toLowerCase(), own = NEEDLE_BY_SPECIES[sp];
  if (!own) return null;
  if (_NEEDLE_ROWS.has(sp)) return _NEEDLE_ROWS.get(sp);
  const row = _lrOver(NEEDLE_BASE, own);
  row.needled = true; row.per = 1; row.needle = Object.assign({}, NEEDLE_BASE.needle, own.needle);
  row.tint = LEAF_TINTS[sp] || row.tint;
  if (own.tier) row.tier = Object.assign({}, TIER_BASE, own.tier);
  if (own.low) row.low = own.low;
  row.leaf = Object.assign({}, row.leaf, { wide: row.needle.wide / Math.max(0.004, d.leaf_m) });
  row.key = [sp, d.leaf_shape].join('|');
  _NEEDLE_ROWS.set(sp, row);
  return row;
}

const _ND_BOWED = [0, 0.75, 0.45, 1, 0.82, 0.9, 1, 0], _ND_STRAIGHT = [0, 0.75, 0.8, 0.95, 1, 0];
// One needle, `len` long, from `from` along `d`: a strip that faces the eye,
// as a round thing does from anywhere, and is lit by `n`. `bow`: how far it
// turns toward `toward` by its tip, and no longer for it.
function _ndNeedle(B, from, d, len, wide, n, own, bow, toward) {
  const L = B.leaf, base = L.pos.length / 3, flat = _lbLen2(d[0], d[1]);
  if (flat < 0.12) return;                                          // end on: a dot
  const sx = d[1] / flat * wide / 2, sy = -d[0] / flat * wide / 2, across = wide / 2 / len;
  const steps = bow ? _ND_BOWED : _ND_STRAIGHT;                      // [how far along, how wide there] and again
  if (bow) len /= _hdLen(_hdAdd(d, _hdMul(toward, bow)));
  for (let i = 0; i < steps.length; i += 2) {
    const y = steps[i], w = steps[i + 1];
    const k = bow * y * y * len, x = from[0] + d[0] * len * y + toward[0] * k, v = from[1] + d[1] * len * y + toward[1] * k, z = from[2] + d[2] * len * y + toward[2] * k;
    if (w) {
      L.pos.push(x + -1 * sx * w, v + -1 * sy * w, z, x + sx * w, v + sy * w, z); L.at.push(-1 * across * w, y, 1, across * w, y, 1);
      L.own.push(own[0], own[1], 1, own[0], own[1], 1); L.nrm.push(n[0], n[1], n[2], n[0], n[1], n[2]);
    } else { L.pos.push(x + 0 * sx * w, v + 0 * sy * w, z); L.at.push(0 * across * w, y, 0); L.own.push(own[0], own[1], 1); L.nrm.push(n[0], n[1], n[2]); }
  }
  const last = steps.length / 2 - 2;
  for (let i = 0; i < last; i++) L.idx.push(base + 2 * i, base + 2 * i + 1, base + 2 * i + 2, base + 2 * i + 1, base + 2 * i + 3, base + 2 * i + 2);
  L.idx.push(base + 2 * last, base + 2 * last + 1, base + 2 * last + 2);
  B.n++;
}

// The needles on a twig `pts`, `len` long, from the share `from` of the way
// along it to its tip.
function _ndBrush(B, E, pts, len, from) {
  const { row, rnd, chance, spot, g } = E, N = row.needle, up = _hdMul(g, -1), kind = N.borne, few = E.few;
  // Seen small, a rosette has fewer needles first and then there are fewer of them.
  const many = kind === 'whorl' ? 3 : kind === 'rosette' ? Math.max(5, Math.round(N.many / Math.min(3, few))) : 1;
  const gap = (kind === 'rosette' ? Math.max(1, few * many / N.many) : few) / N.per, turn = rnd() * 6.283, wide = N.wide * few;
  let j = 0;
  // (Where each stands is `spot`'s, which nothing else asks: a tamarack's spurs in January are where its needles were.)
  for (let s = from * len + gap * spot(); s <= len; s += gap * (0.8 + 0.4 * spot()), j++) {
    const q = handAlong(pts, s / len), a = q.dir, X = _hdUnit(_hdSub([1, 0, 0], _hdMul(a, a[0]))), Z = _hdCross(a, X);
    const ahead = Math.max(0, 1 - (len - s) / (0.8 * E.L)), fresh = N.new * Math.max(0, Math.min(1, (s / len - 0.45) * 2.5));
    const spur = kind === 'rosette' ? _hdUnit(_hdAdd(_hdAdd(_hdMul(X, Math.cos(turn + j * 2.39996)), _hdMul(Z, Math.sin(turn + j * 2.39996))), _hdMul(up, 0.35))) : null;
    const foot = spur ? _hdAdd(q.at, _hdMul(spur, 0.0028)) : q.at;
    if (spur) sprigTwig(B, [q.at, foot], 0.0013, 0.0012, E.old, E.old, 4);
    if (!E.leafy) continue;
    for (let i = 0; i < many; i++) {
      const az = kind === 'whorl' ? turn + j * 1.0472 + i * 2.0944 : turn + j * 2.39996 + i * 2.39996;
      let r, axis = a, stand = N.stand * (1 - 0.6 * ahead) + (chance() - 0.5) * 0.3;
      if (spur) {                                        // out of the end of a spur, every way but back into the twig
        const u = _hdPerp(spur), v = _hdCross(spur, u);
        r = _hdAdd(_hdMul(u, Math.cos(az)), _hdMul(v, Math.sin(az))); axis = spur; stand = N.stand * 1.7 * Math.sqrt((i + 0.4) / many) + (chance() - 0.5) * 0.25;
      } else {
        r = _hdAdd(_hdMul(X, Math.cos(az)), _hdMul(Z, Math.sin(az) * (1 - (N.comb || 0))));
        if (N.comb) r = _hdLen(r) < 0.05 ? X : _hdUnit(r);
        const low = -_hdDot(r, up);
        if (low > 0) { r = _hdAdd(r, _hdMul(up, N.sweep * low * 1.6)); r = _hdSub(r, _hdMul(a, _hdDot(r, a))); r = _hdLen(r) < 0.1 ? X : _hdUnit(r); }
      }
      const d = _hdUnit(_hdAdd(_hdMul(axis, Math.cos(stand)), _hdMul(r, Math.sin(stand)))), k = E.L * (0.78 + 0.3 * chance()) * (1 - 0.35 * ahead);
      // Lit as the brush is where it stands: outward from the twig, and a little by its own turn.
      const out = spur ? _hdAdd(_hdMul(spur, 0.6), _hdMul(d, 0.4)) : r;
      // (A combed one lies flat, its face to where its spray's is.)
      const flat = 0.8 * (1 - 0.7 * (N.comb || 0)), n = _hdUnit([out[0] * flat + (chance() - 0.5) * 0.7, out[1] * flat + (chance() - 0.5) * 0.7, out[2] * 0.8 + 0.5]);
      // What is seen of a needle is its back, or, where it leans away from the eye, its white upper side.
      const own = [chance(), N.white ? fresh - (1 + fresh) * N.white * Math.max(0, Math.min(1, 1.4 * (axis[2] * Math.sin(stand) - r[2] * Math.cos(stand)))) : fresh], at = spur ? foot : _hdAdd(foot, _hdMul(r, row.twig.r * 0.8));
      if (kind === 'pair') {
        const w = _hdUnit(_hdCross(d, chance() < 0.5 ? r : _hdCross(d, r))), vee = N.vee * (0.6 + 0.8 * chance());
        for (const side of [1, -1]) _ndNeedle(B, at, _hdUnit(_hdAdd(d, _hdMul(w, side * vee))), k * (0.9 + 0.2 * chance()), wide, n, own, N.bow * (0.4 + chance()), _hdUnit(_hdAdd(a, _hdMul(w, -side * 0.8))));
      } else _ndNeedle(B, at, d, k, wide, n, own, few > 2 ? 0 : N.bow * (0.5 + chance()), a);
    }
  }
}

// The branch end: as sprigBuild's (22d-woodysprays.js), which calls this for a
// row with needles.
function needledBuild(row, L, h, g, seed, how) {
  const rnd = mulberry32(seed), B = _spNew(), N = row.needle, tw = row.twig, px = how.px || SPRIG.tile[1];
  B.leaf.nrm = [];
  // Seen small, fewer of them and as much wider: what they cover is the same.
  const E = { row, L: L * (how.size || 1) * (N.long || 1), g, rnd, chance: mulberry32(seed + 104729), spot: mulberry32(seed + 7919), leafy: how.leafy !== false,
              few: Math.max(1, Math.min(8, Math.round(h / px / N.wide))), young: handRgb(tw.col), old: handRgb(tw.old), bud: handRgb(row.bud.col) };
  const top = Math.max(h * 0.5, h - 0.75 * L), half = h * row.aspect / 2, up = _hdMul(g, -1);
  const twig = (from, dir, len, r, order) => {
    const toward = _hdUnit(_hdAdd(dir, _hdMul(up, row.climb * (order ? 1 : 0.3))));
    const pts = handPath(from, dir, toward, len, order ? 5 : 8, 1).map((q, i) => (i ? _hdAdd(q, [(rnd() - 0.5) * tw.zig * len, 0, (rnd() - 0.5) * tw.zig * len]) : q));
    const first = B.wood.idx.length;
    sprigTwig(B, pts, r, Math.max(0.0005, r * 0.5), order > 1 ? E.young : E.old, E.young, 4);
    const e = pts[pts.length - 1], dirE = _hdUnit(_hdSub(e, pts[pts.length - 2]));
    B.ends.push([e[0], e[1], e[2], ...dirE]);
    B.twigs[B.ends.length - 1] = { from: from, idx: [first, B.wood.idx.length] };        // for what is photographed along it (22k)
    if (row.bud.len) _spBud(B, e, dirE, row.bud.len, row.bud.wid, E.bud);
    // How much of it is needled: all of it, or what the last few years' growth is.
    const kept = N.held >= 1 ? len : Math.min(len, N.held * (0.8 + 0.4 * rnd()));
    _ndBrush(B, E, pts, len, Math.max(order ? 0.02 : 0.05, 1 - kept / len));
    return pts;
  };
  // Its side twigs, two ways in the plane it is seen in, and out of it as `plane` says.
  const sides = (pts, len, gap, width, order, r) => {
    const n = Math.floor(len * 0.93 / gap);
    for (let j = 0; j < n; j++) {
      const t = Math.min(0.94, (gap * (j + 0.35 + 0.3 * rnd()) + 0.04 * len) / len), q = handAlong(pts, t);
      const l = width * Math.pow(1 - t, row.taper) * (0.72 + 0.5 * rnd()) / Math.max(0.4, Math.sin(row.angle));
      if (l < 1.2 * L && l < 0.02) continue;
      const ang = row.angle * (0.85 + 0.3 * rnd()), az = (j % 2 ? Math.PI : 0) + (rnd() - 0.5) * 2 * row.plane * 1.5;
      const X = _hdUnit(_hdSub([1, 0, 0], _hdMul(q.dir, q.dir[0]))), Z = _hdCross(q.dir, X);
      const dir = _hdUnit(_hdAdd(_hdMul(q.dir, Math.cos(ang)), _hdAdd(_hdMul(X, Math.sin(ang) * Math.cos(az)), _hdMul(Z, Math.sin(ang) * Math.sin(az)))));
      const kid = twig(q.at, dir, l, r * 0.7, order);
      if (order < 2 && l > 2.4 * row.sub) sides(kid, l, row.sub, l * 0.42, order + 1, r * 0.7);
    }
  };
  // A pine's come in rings, one where each year's growth ended, and each has
  // grown for as many years as what is above it on the twig it left.
  const rings = (pts, len, order, r) => {
    const { year, many, share } = row.ring;
    for (let s = len - year * (0.55 + 0.5 * rnd()); s > 0.05 * len; s -= year * (0.75 + 0.5 * rnd())) {
      const k = Math.max(1, many - order + 1), turn = rnd() * 6.283, q = handAlong(pts, s / len);
      const X = _hdUnit(_hdSub([1, 0, 0], _hdMul(q.dir, q.dir[0]))), Z = _hdCross(q.dir, X);
      for (let i = 0; i < k; i++) {
        const az = turn + i * 6.2832 / k + (rnd() - 0.5) * 0.9, ang = row.angle * (0.75 + 0.5 * rnd()), l = (len - s) * share * (0.55 + 0.6 * rnd());
        if (l < 0.8 * L) continue;
        const dir = _hdUnit(_hdAdd(_hdMul(q.dir, Math.cos(ang)), _hdAdd(_hdMul(X, Math.sin(ang) * Math.cos(az)), _hdMul(Z, Math.sin(ang) * Math.sin(az) * row.plane))));
        const kid = twig(q.at, dir, l, Math.max(tw.r * 0.8, r * 0.7), order);
        if (order < 3 && l > 1.3 * year) rings(kid, l, order + 1, r * 0.7);
      }
    }
  };
  const main = twig([0, 0, 0], _hdUnit([(rnd() - 0.5) * 0.12, 1, (rnd() - 0.5) * 0.12]), top, tw.r * 1.7, 0);
  if (row.ring) rings(main, top, 1, tw.r * 1.3); else sides(main, top, row.side, half, 1, tw.r * 1.3);
  return B;
}

// How wide a crown with its own outline is, `t` of the way up the tree (`shape`,
// in a row's `tier`): `base` the share of it that is bare trunk.
function tierShape(shape, t, base) {
  if (t < base * 0.98) return 0;
  const u = _wdClamp((t - base) / Math.max(0.05, 1 - base), 0, 1) * (shape.length - 1), i = Math.min(shape.length - 2, Math.floor(u));
  return shape[i] + (shape[i + 1] - shape[i]) * (u - i);
}

// ── the limbs of a conical crown ────────────────────────────────────────────
// A spruce is its tiers: whorl over whorl of limbs, each clothed from close by
// the trunk to its tip by side branches lying nearly level, the low ones
// hanging and turning up at the end, the top ones climbing. Limbs that forked
// at random to a clump of leaves at each end, which is a broadleaf's way
// (`_crLimbs`, 03e-crowns.js), were poles with bunches on them.
function _crTiers(G, trunks) {
  const P = G.P, rng = G.rng, { H, R } = P, T = P.tiers, tr = trunks[0], up = [0, 1, 0];
  // (A young one's whorls are as far apart as it has grown in a year, a hand's breadth on a seedling; its limbs are
  // thin and climb, none hangs yet, and its leader is a shoot as long as a limb: V4.99.)
  const few = P.young || 0, y0 = Math.max(0.02 + 0.08 * few, P.base) * H, y1 = 0.965 * H, groups = Math.max(3, Math.round((y1 - y0) / Math.max(T.gap * (1 - 0.7 * few), H / 64))), limbs = [];
  const turn = rng() * 6.283, low = T.low + (T.climb - T.low) * 0.8 * few, high = Math.max(T.high, low + 0.3);
  // A pine is a cone while it is young, and loses the shape as it grows; so is any seedling.
  const cone = P.form === 'irregular' || T.cone ? _wdClamp((0.9 - P.tier) / 0.5, 0, 1) : few, own = G.env;
  if (cone) G.env = (t) => (t < P.base * 0.98 ? 0 : cone * (0.12 + 0.88 * crownEnvelope('conical', t, P.base)) + (1 - cone) * own(t));
  for (let g = 0; g < groups; g++) {
    for (let k = 0; k < T.each; k++) {
      const y = y0 + (y1 - y0) * (g + 0.5 + (rng() - 0.5) * T.whorl) / groups, u = _wdClamp((y - y0) / (y1 - y0), 0, 1);
      const a = turn + g * 2.39996 + (k + (rng() - 0.5) * 0.5) * 6.2832 / T.each, e = low + (high - low) * Math.pow(u, 1.3) + (rng() - 0.5) * 0.24;
      const A = _crAt(tr.pts, y / tr.y1), dir = [Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)];
      // As long as the outline lets it be where it ends, and most a little less.
      let l = R * 1.15;
      for (let it = 0; it < 24; it++) {
        const q = _lbAdd(A, dir, l);
        if (q[1] <= H && _lbLen2(q[0], q[2]) <= R * G.env(_wdClamp(q[1] / H, P.base, 1)) + Math.min(0.04, 0.2 * R)) break;
        l *= 0.9;
      }
      l = Math.max(Math.min(0.12, 0.5 * R), l * (1.04 - T.uneven * Math.pow(rng(), 1.6)));
      const long = 1 - 0.8 * u, sag = T.sag * l * long * (1 - few), lift = T.lift * l * long;
      const pts = [A, _lbAdd(_lbAdd(A, dir, l * 0.36), up, -0.6 * sag), _lbAdd(_lbAdd(A, dir, l * 0.72), up, -sag), _lbAdd(_lbAdd(A, dir, l), up, lift - sag)];
      for (const q of pts) q[1] = Math.max(q[1], 0.06 * H > 0.14 ? 0.14 : 0.06 * H);        // the lowest rest on the grass, not in it
      limbs.push({ pts, l, u, a, y });
    }
  }
  for (const q of limbs) {
    q.r = (1 - 0.6 * few) * Math.max(0.004, Math.min(_crTaper(tr.r, q.y / tr.y1) * 0.5, 0.004 + 0.009 * T.stout * q.l));
    if (G.joints) G.joints.push({ tr, t: q.y / tr.y1, a: q.a, r: q.r });
  }
  _crClothe(G, limbs, few ? Object.assign({}, T, { hang: T.hang * (1 - few) }) : T);
  G.shoots.push({ a: _crAt(tr.pts, 0.94 - 0.14 * few), b: tr.pts[tr.pts.length - 1] });
  // How dark it is in there: by how far in from the outline, at its own height.
  // (Needles pass the light about among them: a spruce's is never black.)
  G.out = (q) => {
    const x = _wdClamp(_lbLen2(q[0], q[2]) / Math.max(0.12, R * G.env(_wdClamp(q[1] / H, P.base, 0.97))), 0, 1);
    return Math.sqrt(0.3 + 0.7 * x * x);
  };
}

// The wood of each of `limbs` ({pts, l: its length, r: its radius, u: how far
// up the crown, 0 to 1}), and the shoots its cards are laid along: its own end,
// and side branches to its two sides from `bare` of the way along it, as many
// as the crown's cards will clothe.
function _crClothe(G, limbs, T) {
  const P = G.P, rng = G.rng, up = [0, 1, 0], shade = 0.6;
  const thick = (u) => 1 - (T.crest || 0) * u, all = limbs.reduce((s, q) => s + q.l / thick(q.u), 0), every = _wdClamp(all / Math.max(1, P.cards / T.per - limbs.length), 0.05, 0.4);
  for (const { pts, l, r, u } of limbs) {
    // (A juniper's limbs are under its leaves, and only seen near the root.)
    const wood = T.sink ? [0, 1, 2, 3].map((i) => { const q = _crAt(pts, i / 3 * T.wood); return i ? [q[0], Math.max(0.01, q[1] - T.sink), q[2]] : q; }) : pts;
    if (r > 2.2 * G.tube) _crTube(G.S, wood, r, r * 0.2, 4, shade);
    else for (let i = 0, m = 3 + Math.round(_wdClamp(1.5 * l, 0, 3)); i < m; i++) woodStrip(G.S, _crAt(wood, i / m), _crAt(wood, (i + 1) / m), r * (1 - 0.8 * i / m), r * (1 - 0.8 * (i + 1) / m), shade);
    G.shoots.push({ a: _crAt(pts, 0.74), b: pts[pts.length - 1] });
    const n = Math.max(1, Math.round((0.93 - T.bare) * l / (every * thick(u)))), first = rng() < 0.5 ? 1 : -1;
    for (let j = 0; j < n; j++) {
      const s = T.bare + (0.93 - T.bare) * (j + 0.2 + 0.6 * rng()) / n, d = _crDir(pts, s), across = _lbUnit(_lbCross(d, up)), side = (j % 2 ? 1 : -1) * first;
      const b = T.wide * l * Math.min(1, 0.5 + (s - T.bare) / 0.3) * Math.pow(1 - s, 0.7) * (0.7 + 0.6 * rng()) + 0.03, w = T.side * (1 - 0.3 * s) * (0.8 + 0.4 * rng());
      const to = _lbUnit([d[0] * Math.cos(w) + across[0] * side * Math.sin(w), d[1] * Math.cos(w) + across[1] * side * Math.sin(w) - T.hang * (0.3 + 1.4 * rng()) * (1 - 0.7 * u), d[2] * Math.cos(w) + across[2] * side * Math.sin(w)]);
      const from = _crAt(pts, s), end = _lbAdd(from, to, b);
      end[1] = Math.max(end[1], Math.min(from[1], 0.05));                                        // on the grass, not under it
      if (b > 0.12 && !T.sink) woodStrip(G.S, from, end, Math.max(0.002, 0.35 * r * (1 - 0.5 * s)), 0.0016, shade);
      G.shoots.push({ a: from, b: end });
    }
  }
}

// ── a low juniper ───────────────────────────────────────────────────────────
// Limbs from one root, spreading every way and lying on the ones below, the
// inner ones higher, each clothed nearly from its foot with its tip turned up.
// Laid as any mat's (`_woodyStems`, 03d-woody.js) they were spokes, with a ring
// of leaves at their ends and nothing in the middle.
function _wdLow(G) {
  const P = G.P, rng = G.rng, { H, R } = P, T = P.low, limbs = [], turn = rng() * 6.283;
  const n = Math.max(12, Math.round(T.limbs * (0.45 + 0.55 * P.tier))), dome = (x) => T.edge + (1 - T.edge) * Math.sqrt(Math.max(0, 1 - x * x));
  for (let i = 0; i < n; i++) {
    const x = Math.sqrt((i + 0.4) / n), a = turn + i * 2.39996 + (rng() - 0.5) * 0.35, c = Math.cos(a), s = Math.sin(a);
    // Every so many of the outer ones lie along the ground, under the rest.
    const lies = x > 0.45 && rng() < T.skirt, far = R * x * (0.86 + 0.2 * rng()), top = Math.max(0.05, H * dome(x) * (lies ? 0.18 + 0.3 * rng() : 0.8 + 0.24 * rng()));
    const at = (f, h) => [c * far * f - s * far * 0.1 * Math.sin(3 * f + i), Math.max(0.03, top * h), s * far * f + c * far * 0.1 * Math.sin(3 * f + i)];
    const pts = [[c * 0.04 * R, 0, s * 0.04 * R], at(0.34, T.rise), at(0.72, 0.4 + 0.42 * T.rise), at(1, 1)];
    let l = 0;
    for (let k = 1; k < 4; k++) l += _lbLen(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1], pts[k][2] - pts[k - 1][2]);
    limbs.push({ pts, l, u: 0.3, r: Math.max(0.003, 0.004 + 0.006 * l) });
  }
  _crClothe(G, limbs, T);
  G.out = (q) => {
    const x = _lbLen2(q[0], q[2]) / R, k = _wdClamp(Math.max(x, q[1] / Math.max(0.05, H * dome(Math.min(1, x)))), 0, 1);
    return Math.sqrt(0.25 + 0.75 * k * k * k);
  };
}
