// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── A species' own bark (V4.63, F369) ───────────────────────────────────────
//
// The owner, on the reference page, 21 December 2026, of the Paper Birch:
// *"The paper birch has a very unique papery appearance which changes as the
// plant ages and grows."* Of the Balsam Poplar: *"The bark of a mature one is
// cracked and 2 toned."*
//
// The catalogue has one colour and one of five words for a bark. A bark is
// more than that, and it is not one thing on one tree: it goes by how thick
// the wood is and, on an old trunk, by how near the ground. So a species here
// has `looks`, each a pattern (02f-bark.js) with four colours, worn from one
// thickness of wood to the next. **The change with age needs nothing more**:
// a young tree's trunk is thin wood, so it wears what a grown tree's limbs
// do, and whitens or cracks as the year slider thickens it.
//
// Read from the photographs the owner picked for each bark (iNaturalist photo
// ids in each row). Colours are read off them by eye and by the owner's
// clicks; the thicknesses at which one look gives way to the next are
// estimates (P9), from stems whose size can be judged beside a hand or a leaf
// in the same photographs. The catalogue's `bark_color` and `bark_texture`
// are not changed: every other species, and every one of these drawn by rule,
// wears its class at its true size round its own stems (BARK_LOOKS there).

const WOODY_BARKS = {
  // 571664145 (white, dashes in broken lines, curls at its edges), 348354478
  // (a tan-white bole, dashes a centimetre to four long), 41011289 (an old
  // foot, dark and broken, pink where a layer has gone), 8683551 (copper
  // under the paper, its pale pores in lines), 253558234 (the dark brow over
  // a limb), 651403988 and 74028416 (white limbs, dark red-brown twigs).
  'betula papyrifera': {
    lift: 1.32, thin: 0.004,
    twig: ['#4b3029', 0.0045, 0.0100],
    looks: [
      { sheet: 'pores', face: ['#5f3a2c', '#80523f'], under: '#a87a5a', mark: '#cdb39a' },
      { sheet: 'paper', from: [0.012, 0.030], face: ['#f1eee8', '#dfd3c6'], under: '#d6b09a', mark: '#2a2422' },
    ],
    foot: { sheet: 'old', from: [0.065, 0.125], up: 1.1, face: ['#7b7169', '#4d4640'], under: '#ddd2c4', mark: '#241f1c' },
    // The dark brow over a limb, and slips of paper rolled back off the bole.
    brow: '#2b2522', curls: { ribbons: 16, rolls: 5, from: 0.035, out: '#ece6dc', back: '#b98f79' },
  },
  // 349412119 and 361491683 (pale flat ridges, dark furrows between them),
  // 446686561 (the same up a tall trunk), 715376301 (a young stem: smooth,
  // grey-tan, faintly lined across).
  'populus balsamifera': {
    lift: 1.35, thin: 0.005,
    twig: ['#6d5d49', 0.0035, 0.0090],
    looks: [
      { sheet: 'smooth', face: ['#a79c89', '#8a8170'], under: '#b9b09c', mark: '#4f473c' },
      { sheet: 'furrow', from: [0.055, 0.120], face: ['#c3bbad', '#968d7f'], under: '#8a7058', mark: '#342d27' },
    ],
  },
  // 611148120 and 2256716 (crimson, small pale pores, a pale ring at each
  // joint), 617348929 (wine-red wands in winter), 148408129 (an old stem
  // near its foot, grey-green to brown).
  'cornus sericea': {
    lift: 1.2, thin: 0.0032,
    looks: [
      { sheet: 'stem', face: ['#a8202f', '#7d1a27'], under: '#c04350', mark: '#cfa99b' },
      { sheet: 'smooth', from: [0.016, 0.028], face: ['#7f5a50', '#6a4a3f'], under: '#8f6f60', mark: '#3e2d27' },
    ],
  },
  // 253336945 and 346990394 (dark wine-brown canes), 474196270 (older ones
  // tan and grey-brown).
  'rosa woodsii': {
    lift: 1.2, thin: 0.0024,
    looks: [
      { sheet: 'stem', face: ['#6f2b30', '#4f2327'], under: '#8a4a48', mark: '#a98069' },
      { sheet: 'strips', from: [0.006, 0.013], face: ['#8d7462', '#6a5446'], under: '#7a4a38', mark: '#34281f' },
    ],
  },
};
for (const k in WOODY_BARKS) WOODY_BARKS[k].key = k;

// A plant's own bark, or null: a species with none here, one marked `by_rule`,
// or a body with no place on its stems to look one up by.
function woodyBarkFor(p) {
  if (!p || p.by_rule || STYLISED) return null;
  return WOODY_BARKS[(p.species || '').toLowerCase()] || null;
}

// ── what stands off it ──────────────────────────────────────────────────────

// A point on a trunk's face: `turn` round it, `y` up it (metres), `off` metres
// out from the bark.
function _wbOn(tr, turn, y, off) {
  const t = Math.max(0, Math.min(1, (y - tr.y0) / Math.max(1e-3, tr.y1 - tr.y0))), c = _crAt(tr.pts, t);
  const r = _crTaper(tr.r, t) + off;
  return [c[0] + Math.cos(turn) * r, c[1], c[2] + Math.sin(turn) * r];
}

// A strip of quads through pairs of points (`a[i]`, `b[i]`), its own colour
// (`tone(i)` darkens or lightens it along) and not the bark's, facing out
// from the trunk, or in with `back`. `wood` is how thick the trunk is there
// against how thick it must be to carry the thing at all, and is written
// below nothing: the shader (02f-bark.js) then paints no bark on it, and
// folds it away on a tree of this shape that is still too thin.
function _wbStrip(B, a, b, hex, back, wood, tone) {
  const base = B.pos.length / 3, c = new THREE.Color(hex), n = a.length;
  for (let i = 0; i < n; i++) {
    const k = tone ? tone(i / (n - 1)) : 1;
    for (const q of [a[i], b[i]]) {
      B.pos.push(q[0], q[1], q[2]); B.col.push(c.r * k, c.g * k, c.b * k); B.wd.push(1, 0, 0, -wood);
    }
  }
  for (let i = 0; i < n - 1; i++) {
    const p = base + i * 2;
    if (back) B.idx.push(p, p + 2, p + 1, p + 1, p + 2, p + 3); else B.idx.push(p, p + 1, p + 2, p + 1, p + 3, p + 2);
  }
}

// A slip of paper come away from the bole at `turn` and `y`: `run` metres
// along the face, lifting, then rolled back on itself by `roll` radians at
// `rad`, so its under face is what shows. `tall` high, its edges ragged.
function _wbPeel(B, tr, turn, y, way, tall, run, roll, rad, K, rnd) {
  const top = [], low = [], rT = _crTaper(tr.r, y / tr.y1), wood = rT / K.from;
  let x = 0, out = 0.001, dir = 0.06;
  for (let s = 0; s <= 7; s++) {
    const w = tall * (0.5 + 0.13 * (rnd() - 0.5)) * (s ? 1 : 0.85), up = tall * 0.10 * (rnd() - 0.5);
    top.push(_wbOn(tr, turn + way * x / rT, y + up + w, out)); low.push(_wbOn(tr, turn + way * x / rT, y + up - w, out));
    const step = s < 2 ? run / 2 : rad * roll / 5;
    dir += s < 2 ? 0.16 : roll / 5;
    x += Math.cos(dir) * step; out += Math.sin(dir) * step;
  }
  _wbStrip(B, top, low, K.out, way > 0, wood, (k) => 0.72 + 0.28 * Math.min(1, 2 * k));
  _wbStrip(B, top, low, K.back, way < 0, wood, (k) => 0.55 + 0.45 * k);
}

// What a bark adds to its tree: over each limb a dark brow, its two arms
// hanging down either side of it, wider on a thicker limb; and on a bole that
// has turned to paper, ribbons and rolls of it that have come away along one
// side. `rnd` is its own, so the crown above is the one the tree had without
// it. The angle a limb leaves at and a point's turn round its trunk are one
// angle here (03e-crowns.js _crLimbs).
function woodyBarkAdds(G, trunks, bark, rnd) {
  const B = G.S;
  if (bark.brow) {
    for (const j of G.joints) {
      const rT = _crTaper(j.tr.r, j.t);
      if (j.r < 0.006) continue;
      const y = j.tr.y0 + (j.tr.y1 - j.tr.y0) * j.t, reach = Math.min(1.25 * rT, 1.3 * j.r + 0.02 + 0.03 * rnd());
      const fall = reach * (0.75 + 0.5 * rnd()), thick = 0.5 * j.r + 0.008 + 0.006 * rnd(), top = [], low = [];
      for (let i = -3; i <= 3; i++) {
        const k = i / 3, x = k * reach, drop = fall * Math.pow(Math.abs(k), 1.4), w = thick * (1 - 0.82 * Math.abs(k));
        const yy = y + 1.05 * j.r + thick * 0.4 - drop, turn = j.a + x / Math.max(0.01, rT);
        top.push(_wbOn(j.tr, turn, yy + w, 0.02 * rT + 0.002)); low.push(_wbOn(j.tr, turn, yy - w * 0.9, 0.02 * rT + 0.002));
      }
      _wbStrip(B, top, low, bark.brow, true, rT / 0.022);
    }
  }
  if (bark.curls) {
    const K = bark.curls;
    for (const tr of trunks) {
      if (tr.y0 > 0.01) continue;
      const high = Math.min(6, 0.45 * (tr.y1 - tr.y0)), n = K.ribbons + K.rolls;
      for (let i = 0; i < n; i++) {
        const big = i < K.rolls, y = 0.3 + (high - 0.3) * Math.pow(((i * 0.618) % 1) * 0.9 + 0.1 * rnd(), 1.25);
        const way = rnd() < 0.5 ? -1 : 1, turn = rnd() * 6.283;
        if (big) _wbPeel(B, tr, turn, y, way, 0.05 + 0.11 * rnd(), 0.02 + 0.03 * rnd(), 3.4 + 2 * rnd(), 0.008 + 0.007 * rnd(), K, rnd);
        else _wbPeel(B, tr, turn, y, way, 0.006 + 0.012 * rnd(), 0.018 + 0.035 * rnd(), 1.8 + 2.6 * rnd(), 0.006 + 0.006 * rnd(), K, rnd);
      }
    }
  }
}

const _WB_MADE = new Map();

// The material a body's wood wears (03d-woody.js, 04-quality.js). Geometry
// that does not say where it is on its stems (a baked tree, the plain
// procedural one) keeps its class's old lookup.
function woodMaterial(p, cls, geo, vc) {
  if (!geo || !geo.getAttribute('aWood')) return surfaceMaterial(MAT_PRESETS.bark, cls, vc);
  const spec = woodyBarkFor(p) || BARK_LOOKS[cls] || BARK_LOOKS.furrowed;
  let mat = _WB_MADE.get(spec.key);
  if (!mat) {
    mat = plantMaterial(Object.assign({}, MAT_PRESETS.bark, { vertexColors: true, wood: spec }));
    _WB_MADE.set(spec.key, mat);
  }
  return mat;
}

// The colour its instances carry: white where the bark brings its own, and
// the plant's one recorded colour where a class multiplies it.
function woodColour(p, geo, fallback) {
  return geo && geo.getAttribute('aWood') && woodyBarkFor(p) ? '#ffffff' : fallback;
}

// The end of a body's key (22k-woodyparts.js woodyBodyKey), so one drawn by
// rule never shares a made one's.
function woodyBarkKey(p) { return woodyBarkFor(p) ? '|bark' : ''; }

window.WOODY_BARKS = WOODY_BARKS;
window.woodyBarkFor = woodyBarkFor;
window.woodyBarkKey = woodyBarkKey;
window.woodyBarkAdds = woodyBarkAdds;
