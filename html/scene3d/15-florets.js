// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html — it shares the global scope
// with its siblings (THREE and friends are globals set by the
// bootstrap). Do not add ES `import`/`export` here.
//
// ── The bloom, as geometry (V2.34, schema v53) ──────────────────────────────
//
// A wildflower in bloom is 60–80% flower to the eye. Until this chunk existed
// the app drew that flower as ONE 64 × 64 image per `flower_form` — fifteen
// pictures for 228 wildflowers — on `MeshBasicMaterial`, which is unlit, so a
// bloom took no sun, cast into no shadow and did not change at dusk. Seven
// copies were scattered in a disc at 90% of the plant's height. The body
// underneath had by then grown real leaves of the species' own outline and size
// at ~1,200 triangles.
//
// That mismatch is what reads as a cheap video game, and it is not a resolution
// problem: a faceted low-poly plant looks *fine* because it is a confident
// abstraction, while a realistically-leaved body wearing a cartoon bloom invites
// a comparison with a real plant and loses it.
//
// So a flower is built from the characters someone standing in front of it would
// actually name (schema v53):
//
//   the FLORET   petal count × petal shape × radial/bilateral symmetry, plus a
//                separate disc in its own colour — a black-eyed Susan IS its
//                dark disc, and it was a yellow blob
//   the ARCHITECTURE  where the florets sit in space, which is most of a forb's
//                silhouette: a goldenrod's plume, a yarrow's flat corymb and a
//                lupine's spike are three ARCHITECTURES, not three textures
//
// Empty data falls back to the billboard (05-flowers.js), so partial coverage is
// never a broken plant. Stylised keeps the billboard on purpose: a flat coloured
// stamp is honest inside a flat-shaded diagram, which is exactly what it is not
// inside a Lifelike scene.
//
// Design principle P5 (perception is constructed, not received) — see
// docs/DESIGN_PHILOSOPHY.md.

const FLORET_ARCHITECTURES = ['solitary', 'raceme', 'spike', 'panicle',
                              'corymb', 'umbel', 'head', 'cyme', 'whorl'];
const PETAL_SHAPES = ['narrow', 'oval', 'notched', 'tubular', 'lipped', 'reflexed'];

// How many florets are DRAWN, against how many the plant carries. A yarrow
// corymb holds ~200 and reads as roughly fifteen white dots at yard scale;
// drawing all 200 would cost 13× for a picture nobody can resolve. sqrt keeps
// the ordering honest (a 200-floret corymb still reads denser than a 12-floret
// raceme) without the count running away.
const _FLORET_CAP = 20;
function _drawnFlorets(n) {
  const want = Math.round(Math.sqrt(Math.max(1, n || 1)) * 2.6);
  return Math.max(1, Math.min(qn(_FLORET_CAP), want));
}

// ── one floret ──────────────────────────────────────────────────────────────

// A petal as a flat tapered blade lying in the XZ plane, its base at the origin
// and its tip out along +X, cupped by `lift` so a flower is a shallow bowl
// rather than a paper cut-out. Position-only, so it merges with its siblings.
function _petal(len, wid, lift, shape) {
  const g = new THREE.BufferGeometry();
  const w = wid * 0.5;
  let v;
  if (shape === 'narrow') {
    // A ray floret: widest a third of the way out, tapering to a point.
    v = [0, 0, 0, len * 0.35, lift * 0.35, -w, len * 0.35, lift * 0.35, w,
         len, lift, 0];
    g.setIndex([0, 1, 2, 1, 3, 2]);
  } else if (shape === 'notched') {
    // Two lobes and a notch at the tip — the mark on a phlox, a geranium, a
    // blanketflower ray.
    v = [0, 0, 0, len * 0.45, lift * 0.5, -w, len * 0.45, lift * 0.5, w,
         len, lift, -w * 0.55, len * 0.72, lift * 0.9, 0, len, lift, w * 0.55];
    g.setIndex([0, 1, 2, 1, 3, 4, 1, 4, 2, 2, 4, 5]);
  } else {
    // oval — the default broad petal.
    v = [0, 0, 0, len * 0.4, lift * 0.45, -w, len * 0.4, lift * 0.45, w,
         len * 0.8, lift * 0.9, -w * 0.6, len * 0.8, lift * 0.9, w * 0.6,
         len, lift, 0];
    g.setIndex([0, 1, 2, 1, 3, 4, 1, 4, 2, 3, 5, 4]);
  }
  g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
  return g;
}

// A tube floret (a penstemon throat, a bergamot's, a thistle's): a short open
// cylinder pointing along +X. No spreading petals to draw — the tube IS the
// flower, and pretending otherwise is what made every tubular species look like
// a daisy.
function _tube(len, wid) {
  const g = new THREE.CylinderGeometry(wid * 0.42, wid * 0.62, len, 6, 1, true);
  g.rotateZ(-Math.PI / 2);
  g.translate(len * 0.5, 0, 0);
  g.deleteAttribute('normal');
  g.deleteAttribute('uv');
  return g.toNonIndexed();
}

// One floret, in a frame 1.0 across (so the caller scales by real diameter) with
// its face looking up +Y and its stem attachment at the origin.
//
// A bilateral flower is not a daisy with the petals moved: it is a banner above,
// two wings out to the sides and a keel below (the pea), or an upper and a lower
// lip (the mints and penstemons). Drawing it radially is the single most
// common way a generated flower gives itself away.
function _buildFloret(petals, shape, symmetry) {
  const parts = [];
  const n = Math.max(1, Math.min(60, petals || 5));
  if (shape === 'tubular') {
    // Radially arranged tubes on a small head (a thistle, a blazingstar).
    const m = Math.max(3, Math.min(9, n || 5));
    for (let i = 0; i < m; i++) {
      const a = (i / m) * Math.PI * 2;
      const t = _tube(0.5, 0.16);
      t.rotateZ(0.95);                    // stand them up, splayed outward
      t.rotateY(a);
      parts.push(t);
    }
  } else if (symmetry === 'bilateral') {
    const banner = _petal(0.52, 0.60, 0.10, shape === 'lipped' ? 'oval' : shape);
    banner.rotateZ(0.85);                             // upright behind
    parts.push(banner);
    for (const s of [-1, 1]) {
      const wing = _petal(0.44, 0.26, 0.05, 'oval');
      wing.rotateZ(0.18);
      wing.rotateY(s * 0.85);
      parts.push(wing);
    }
    const keel = _petal(0.40, 0.22, -0.04, 'narrow');
    keel.rotateZ(-0.45);                              // the lower lip / keel
    parts.push(keel);
  } else {
    const len = 0.5, lift = shape === 'narrow' ? 0.06 : 0.11;
    const wid = Math.min(0.62, (2 * Math.PI * len * 0.62) / n);
    for (let i = 0; i < n; i++) {
      const p = _petal(len, wid, lift, shape);
      p.rotateY((i / n) * Math.PI * 2);
      parts.push(p);
    }
  }
  const g = mergeGeometries(parts, false);
  g.computeVertexNormals();
  return g;
}

// The disc / eye, in the same frame: a shallow dome at the centre. Its size is
// the ray-vs-disc balance — a coneflower is mostly cone, an aster mostly ray.
function _buildDisc(arch, symmetry) {
  const r = arch === 'head' ? 0.20 : 0.11;
  const g = new THREE.SphereGeometry(r, 8, 5, 0, Math.PI * 2, 0, Math.PI * 0.55);
  g.scale(1, arch === 'head' ? 0.9 : 0.55, 1);
  g.deleteAttribute('uv');
  return g;
}

// `tier` (V4.34, 15g-petals.js): undefined is the flat petal above, as the
// nodding flowers and the pond's still ask for it; 0 the flat petal carrying
// the gradient; 1 and 2 a petal with its outline, curve and pigment. A tube
// is a tube at every tier.
const _FLORET_CACHE = new Map();
function floretGeometry(petals, shape, symmetry, tier) {
  const lively = tier != null && typeof lifelikeFloret === 'function';
  const key = petals + '|' + shape + '|' + symmetry + '|' + (lively ? tier : '');
  let g = _FLORET_CACHE.get(key);
  if (!g) {
    if (!lively) g = _buildFloret(petals, shape, symmetry);
    else if (tier < 1 || shape === 'tubular') g = petalTint(_buildFloret(petals, shape, symmetry));
    else g = lifelikeFloret(petals, shape, symmetry, tier);
    _FLORET_CACHE.set(key, g);
  }
  return g;
}
const _DISC_CACHE = new Map();
function discGeometry(arch, symmetry, tier, petals) {
  const lively = tier != null && typeof lifelikeDisc === 'function';
  const boss = lively && tier >= 2 && arch !== 'head' && symmetry !== 'bilateral'
    && petals > 0 && petals <= 12;
  const key = arch + '|' + symmetry + '|' + (lively ? Math.min(tier, 2) : '') + (boss ? 'b' : '');
  let g = _DISC_CACHE.get(key);
  if (!g) {
    g = lively ? lifelikeDisc(arch, symmetry, Math.max(1, tier), petals) : _buildDisc(arch, symmetry);
    _DISC_CACHE.set(key, g);
  }
  return g;
}

// ── where the florets sit ───────────────────────────────────────────────────
//
// Returns positions in a UNIT INFLORESCENCE frame: y from 0 (where the head
// meets its stalk) to 1, radius within ±0.5. The caller scales that frame to the
// head's real size and drops it on the plant. `tilt` is the floret's nod from
// face-up; `spin` its bearing about the stem.
function floretPlacements(arch, count, rnd) {
  const out = [];
  const push = (x, y, z, tilt, spin, scale) =>
    out.push({ x, y, z, tilt, spin, scale: scale == null ? 1 : scale });
  const n = Math.max(1, count);
  switch (arch) {
    case 'solitary':
      push(0, 1, 0, 0, 0);
      break;
    case 'head':
      // The florets ARE the head: one face-up flower, drawn as the floret plus
      // its disc. Anything more is invisible at the scale a head is seen.
      push(0, 1, 0, 0, 0);           // tilt and bearing: headSpray (V3.64)
      break;
    case 'raceme':
    case 'spike': {
      // Up an axis, oldest at the bottom, each on a short pedicel (a raceme) or
      // sessile against the stem (a spike). Both face outward, so the classic
      // lupine/penstemon column reads from any angle.
      const ped = arch === 'raceme' ? 0.16 : 0.05;
      for (let i = 0; i < n; i++) {
        const t = n === 1 ? 1 : i / (n - 1);
        const a = i * 2.39996;
        const r = ped * (0.7 + 0.6 * rnd());
        push(Math.cos(a) * r, 0.08 + 0.92 * t, Math.sin(a) * r,
             1.15 + (rnd() - 0.5) * 0.5, a + Math.PI,
             // Buds at the growing tip are smaller than the open flowers below.
             0.72 + 0.34 * (1 - t));
      }
      break;
    }
    case 'panicle': {
      // A branching spray, widest low and tapering to a point — the goldenrod
      // plume, and the reason nine Solidago species should not look like discs.
      for (let i = 0; i < n; i++) {
        const t = n === 1 ? 1 : i / (n - 1);
        const a = i * 2.39996;
        const r = (0.42 * (1 - t) + 0.05) * (0.5 + rnd());
        push(Math.cos(a) * r, 0.10 + 0.90 * t, Math.sin(a) * r,
             0.9 + (rnd() - 0.5) * 0.7, a + Math.PI, 0.7 + 0.4 * (1 - t));
      }
      break;
    }
    case 'corymb': {
      // Flat-topped: florets at DIFFERENT stem heights reaching the SAME level.
      // That flat plate is what makes a yarrow a landing platform for the short-
      // tongued bees and flies that work it — the shape is the ecology.
      for (let i = 0; i < n; i++) {
        const a = i * 2.39996, r = Math.sqrt((i + 0.5) / n) * 0.48;
        push(Math.cos(a) * r, 0.94 + rnd() * 0.06, Math.sin(a) * r,
             0.06 + rnd() * 0.16, rnd() * 6.28);
      }
      break;
    }
    case 'umbel': {
      // Rays from ONE point, so the cluster domes: the Apiaceae signature, and
      // the nodding onion's.
      for (let i = 0; i < n; i++) {
        const a = i * 2.39996, f = Math.sqrt((i + 0.5) / n);
        const r = f * 0.46;
        push(Math.cos(a) * r, 1 - f * f * 0.22, Math.sin(a) * r,
             f * 0.9 + rnd() * 0.15, a + Math.PI);
      }
      break;
    }
    case 'whorl': {
      // Rings around the stem at intervals — the mints, and mare's tail.
      const rings = Math.max(1, Math.min(4, Math.round(n / 5)));
      const per = Math.max(2, Math.round(n / rings));
      for (let k = 0; k < rings; k++) {
        const y = 0.25 + 0.75 * (rings === 1 ? 1 : k / (rings - 1));
        for (let i = 0; i < per; i++) {
          const a = (i / per) * Math.PI * 2 + k * 0.7;
          push(Math.cos(a) * 0.16, y, Math.sin(a) * 0.16,
               1.35 + (rnd() - 0.5) * 0.3, a + Math.PI);
        }
      }
      break;
    }
    default: {          // cyme — the terminal flower opens first, then the sides
      push(0, 1, 0, 0.2 + rnd() * 0.2, rnd() * 6.28);
      for (let i = 1; i < n; i++) {
        const a = i * 2.39996, t = i / n;
        const r = 0.16 + 0.30 * t;
        push(Math.cos(a) * r, 0.98 - 0.34 * t, Math.sin(a) * r,
             0.35 + rnd() * 0.5, a + Math.PI, 0.8 + 0.25 * (1 - t));
      }
      break;
    }
  }
  return out;
}

// ── the layer ───────────────────────────────────────────────────────────────

// How far a multi-floret inflorescence reaches, as a multiple of what its
// florets alone would occupy. A goldenrod's florets are 6 mm and its plume is
// 25 cm; a yarrow's are 5 mm and its corymb is 8 cm across. The architecture,
// not the floret, sets that — which is the whole reason this column exists
// separately from flower_diameter_cm.
const _ARCH_REACH = { raceme: 2.6, spike: 2.6, panicle: 3.4, corymb: 1.7,
                      umbel: 1.6, whorl: 2.4, cyme: 1.7 };

// Fallback head count from the branching habit, for a species with no recorded
// flowering_stems. One head per stem when the stem does not fork; one per
// branch tip when it does — the same skeleton 03-herbs.js:branchSpans builds.
const _BRANCH_HEADS = { unbranched: 4, branched_above: 8,
                        branched_throughout: 14 };

// An inflorescence is part of a plant's recorded height, not added on top of it.
const _REACH_OF_HEIGHT = 0.45;

// `_inflorescence` (a cluster's reach and floret size) lives in 15e-heads.js (V3.64).

// Which plants this layer can draw. Everything else goes back to the billboard.
function floretsApply(p) {
  return !STYLISED && !!p.flower_arch && !p.inflorescence_form;
}

function buildFlorets(plants, month, terrain) {
  if (!plants || !plants.length) return;
  const buckets = new Map();
  const _c = new THREE.Color(), _cc = new THREE.Color();
  // What is under a head or a solitary flower, and its disc's shape
  // (15i-backs.js, V4.41, F363); nothing, and the dome, without that chunk.
  const backOf = typeof flowerBack === 'function' ? flowerBack : () => '';
  const profileOf = typeof discProfile === 'function' ? discProfile : () => 'dome';
  for (const p of plants) {
    const arch = FLORET_ARCHITECTURES.indexOf(p.flower_arch) >= 0
      ? p.flower_arch : 'cyme';
    const shape = PETAL_SHAPES.indexOf(p.petal_shape) >= 0 ? p.petal_shape : 'oval';
    const sym = p.flower_symmetry === 'bilateral' ? 'bilateral' : 'radial';
    const petals = Math.max(0, Math.min(60, p.petal_count == null ? 5 : p.petal_count));
    // petal_count 0 is a real value — the rayless composites (a thistle, sage,
    // pussytoes) have no ray florets at all, and drawing them five is exactly
    // the invented detail P9 forbids. They render as their disc alone.
    const back = backOf(p, arch), profile = profileOf(p, arch);
    const key = petals + '|' + shape + '|' + sym + '|' + arch + '|' + back + '|' + profile;
    let b = buckets.get(key);
    if (!b) { b = { arch, shape, sym, petals, back, profile, items: [] }; buckets.set(key, b); }
    b.items.push(p);
  }

  const drawn = [];
  // A flower not on a stem's tip is held by a stalk (15i-backs.js): seven
  // numbers to one, foot to top, for every kind at once.
  const stalks = { st: [], col: [], names: [], ids: [] };
  for (const b of buckets.values()) {
    const petalXf = [], petalCol = [], discXf = [], discCol = [];
    const names = [], ids = [], discNames = [], discIds = [];
    const backXf = [], backCol = [], backNames = [], backIds = [];
    // How far up its own axis a flower stands from where it is attached.
    const depth = b.back && typeof backDepth === 'function'
      ? backDepth(b.back, b.petals, b.profile) : 0;
    for (const p of b.items) {
      const gy = terrainHeightAt(p.x, p.y, terrain);
      // The height the body is DRAWN at (04-quality.js), so the flowers sit on
      // a capped groundcover rather than floating above it (V2.88).
      const h = Math.max(0.05, bodyHeightOf(p));
      const frac = Math.max(0.3, Math.min(1.3, p.flower_height_frac || 1.0));
      const rad = Math.max(0.10, p.canopy_m * 0.5);
      const seed = hashPid(p.plant_id || 1);
      let s = seed >>> 0;
      const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
      _c.set(p.flower_color || '#ffffff');
      const hasDisc = !!p.flower_center_color;
      if (hasDisc) _cc.set(p.flower_center_color);
      // The back and the stalks are the plant's own green for the month.
      const green = b.back ? bodyColor(p, month) : null;
      const drawn = _drawnFlorets(p.florets_per_head);
      const { reach, floret } = _inflorescence(p, b.arch, drawn, h);
      const cluster = b.arch !== 'head' && b.arch !== 'solitary';
      // How many inflorescences the plant carries — most of what "in full
      // bloom" looks like. The billboard used a flat seven for every forb; a
      // mature bergamot holds thirty heads and a pasqueflower holds two.
      //
      // The species' own figure (flowering_stems, schema v54) wins. Failing
      // that, derive it from HOW THE STEM FORKS rather than from canopy: an
      // unbranched forb holds one head per stem, a plant that branches
      // throughout holds one per branch tip, and that is a real structural
      // relationship where canopy was only a proxy for spread. Scaled by the
      // plant's own growth so a first-year plug does not flower like a clump.
      const grown = Math.max(0.25, Math.min(1, p.scale_factor == null
                                              ? 1 : p.scale_factor));
      const heads = qn(Math.max(1, Math.round(grown * (
        p.plant_type === 'tree' || p.plant_type === 'shrub' ? woodyBloomCount(p)
        : p.flowering_stems > 0 ? p.flowering_stems
        : _BRANCH_HEADS[p.stem_branching] || 6))));
      // Flowers are held on STEMS, and stems converge on one crown: they do not
      // fill the canopy disc the way leaves do. The billboard spread its quads
      // right out to the canopy edge (sqrt-spaced for even areal density, which
      // is correct for foliage and wrong for blooms) and a lupine came out with
      // racemes floating half a metre off its own stem.
      const spread = b.arch === 'corymb' || b.arch === 'umbel' ? 0.55 : 0.42;
      const va = bloomAnchors(p, heads, month);        // on its body (15b-anchors.js)
      // One inflorescence to a stem tip (15b-anchors.js). At Lifelike `qn`
      // asks for a third more than the body drew stems, and the extra ones
      // were drawn on tips that already carried one, in the same place at
      // another angle: a double flower on a third of an aster's stems (V4.41).
      const count = va && va.length && va[0].top ? Math.min(heads, va.length) : heads;
      for (let k = 0; k < count; k++) {
        const a = rnd() * Math.PI * 2;
        const rr = rad * spread * Math.sqrt(rnd());
        const q = va && va[(k * (va.length % 7 ? 7 : 1) + (seed >>> 0)) % va.length];    // on its leaves
        const hx = q ? q.x + q.nx * 0.03 : p.x + Math.cos(a) * rr;
        const hz = q ? q.z + q.nz * 0.03 : -(p.y + Math.sin(a) * rr);
        // Where on the stem the inflorescence sits. flower_height_frac is the
        // species' own answer (schema v53) — a scape holds its head clear of the
        // foliage, a clump carries them among the leaves. A head sits on its
        // stem tip; a CLUSTER hangs from the top of the plant (V2.88), because
        // a recorded height is to the top of the flowers, not to where they begin.
        // A succulent's anchor is where the bloom's TOP is (V2.93, `top`).
        // A head or a solitary flower is attached at its anchor, a twig's
        // too (V4.41: it floated 1.1 of its width over the twig).
        const drop = q && (q.top || !cluster) ? reach * 1.1 : cluster ? reach * 0.55 : 0;
        const hy = q ? Math.max(gy + 0.02, q.y - drop) : cluster
          ? Math.max(gy + 0.1 * h, gy + h * frac * (0.86 + 0.14 * rnd()) - reach * 1.1)
          : gy + h * frac * (0.70 + 0.22 * rnd());
        // A head faces out from the plant and a counted cluster of a branched
        // aster is a spray of heads (15e-heads.js headSpray, V3.64).
        const spray = headSpray(p, b.arch, hx, hy, hz, p.x, -p.y, reach, rnd, count);
        const tip = { x: hx, y: hy + reach * 1.1, z: hz };
        spray.forEach((sp, j) => {
        const spin0 = sp.spin == null ? rnd() * Math.PI * 2 : sp.spin;
        const lean = sp.tilt == null ? (rnd() - 0.5) * 0.30 : sp.tilt;
        let [hx, hy, hz] = [sp.x, sp.y, sp.z];
        if (b.back) {
          // It stands on its neck's foot, where it was attached, and what is
          // not on a stem's tip is held by a stalk (15i-backs.js).
          const foot = { x: hx, y: hy + reach * 1.1, z: hz };
          const ax = flowerAxis(lean, spin0), up = depth * floret;
          hx += ax[0] * up; hy += ax[1] * up; hz += ax[2] * up;
          // A body that did not note its stems (an archetype's) splays them from
          // its crown: the line from the tip to the crown stands for the stem.
          const from = j ? stalkFrom(tip, (q && q.down) || [{ x: p.x, y: gy, z: -p.y }],
                                     foot, floret, gy + 0.3 * h)
            : !q ? { x: foot.x, y: gy, z: foot.z }
            : !q.top ? { x: q.x, y: q.y, z: q.z } : null;
          if (from) {
            stalks.st.push(from.x, from.y, from.z, foot.x, foot.y, foot.z, stalkRadius(floret));
            stalks.col.push(green.r, green.g, green.b);
            stalks.names.push(p.common_name || '');
            stalks.ids.push(p.plant_id);
          }
        }
        for (const f of floretPlacements(b.arch, drawn, rnd)) {
          const sc = floret * f.scale;
          // The unit inflorescence frame is `reach` tall and `reach` across;
          // rotate the whole head about its own axis so a bed is not a rank of
          // clones, then place each floret inside it at its own size.
          const cs = Math.cos(spin0), sn = Math.sin(spin0);
          const fx = f.x * cs - f.z * sn, fz = f.x * sn + f.z * cs;
          petalXf.push(hx + fx * reach, hy + f.y * reach * 1.1, hz + fz * reach,
                       f.tilt + lean, f.spin + spin0, sc);
          petalCol.push(_c.r, _c.g, _c.b);
          names.push(p.common_name || '');
          ids.push(p.plant_id);
          if (hasDisc) {
            discXf.push(hx + fx * reach, hy + f.y * reach * 1.1, hz + fz * reach,
                        f.tilt + lean, f.spin + spin0, sc);
            discCol.push(_cc.r, _cc.g, _cc.b);
            discNames.push(p.common_name || '');
            discIds.push(p.plant_id);
          }
          if (b.back) {
            backXf.push(hx + fx * reach, hy + f.y * reach * 1.1, hz + fz * reach,
                        f.tilt + lean, f.spin + spin0, sc);
            backCol.push(green.r, green.g, green.b);
            backNames.push(p.common_name || '');
            backIds.push(p.plant_id);
          }
        }
        });
      }
    }
    drawn.push({ b, petalXf, petalCol, names, ids, discXf, discCol, discNames, discIds,
                 backXf, backCol, backNames, backIds });
  }
  // The detail each kind of flower gets, out of one budget for the scene
  // (V4.34, 15g-petals.js): the kinds with the fewest flowers first.
  const tiers = typeof petalTiers === 'function'
    ? petalTiers(drawn.map((d) => ({ count: Math.max(d.petalXf.length, d.discXf.length) / 6,
                                   petals: d.b.petals, disc: d.discXf.length > 0 })),
                 PETAL_BUDGET[Math.max(1, Math.min(2, QUALITY))])
    : null;
  // The backs' detail out of a budget of their own (15i-backs.js), so the
  // petals' tiers are what they were.
  const backs = typeof backTiers === 'function'
    ? backTiers(drawn.map((d) => ({ count: d.backXf.length / 6, kind: d.b.back,
                                    petals: d.b.petals, profile: d.b.profile })),
                BACK_BUDGET[Math.max(1, Math.min(2, QUALITY))])
    : null;
  drawn.forEach((d, i) => {
    const b = d.b, tier = tiers ? tiers[i] : undefined;
    if (b.petals > 0) {
      _addFloretMesh(floretGeometry(b.petals, b.shape, b.sym, tier),
                     d.petalXf, d.petalCol, d.names, d.ids);
    }
    if (d.discXf.length) {
      // A disc whose shape is its name: a column, a cone, a ball (15i-backs.js).
      const disc = b.profile !== 'dome' && typeof discProfileGeometry === 'function'
        ? discProfileGeometry(b.profile, tier) : discGeometry(b.arch, b.sym, tier, b.petals);
      _addFloretMesh(disc, d.discXf, d.discCol, d.discNames, d.discIds).userData.disc = true;      // (where an insect sits on it: 21g-seats.js)
    }
    if (backs && d.backXf.length) {
      addFlowerBacks(backGeometry(b.back, b.petals, b.profile, backs[i]),
                     d.backXf, d.backCol, d.backNames, d.backIds);
    }
  });
  if (typeof addFlowerStalks === 'function') {
    addFlowerStalks(stalks.st, stalks.col, stalks.names, stalks.ids);
  }
}

// A floret takes the SUN, which the billboard never did: MeshBasicMaterial is
// unlit, so a bed of flowers stayed the same flat colour at noon, at dusk and in
// the shade of the tree beside it. This is a bloom's whole relationship with the
// scene it is in, and it was the second half of why the flowers read as pasted
// on rather than growing there.
// The share of the light on a petal's far side that it lets through (01c-leaves.js
// does the same for a leaf at 0.45 to 0.55; a petal is thinner).
const PETAL_TRANSLUCENCY = 0.8;
// How much of its own colour a petal gives in the shade, by day and by night: asked for as each picture is drawn, and
// the same program either way (01b-surface.js). It was written in, and dusk had to make every flower's program again.
const PETAL_LIFT = Object.defineProperty({}, 'value', { get: () => (sceneNight ? 0.45 : 0.22) });
// `pigment`: for a geometry that carries its own colour (15g-petals.js, RGBA).
const _FLORET_MATS = {};
function floretMaterial(pigment) {
  const which = pigment ? 'p' : 'f';
  if (_FLORET_MATS[which]) return _FLORET_MATS[which];
  const _FLORET_MAT = _FLORET_MATS[which] = new THREE.MeshStandardMaterial({
    roughness: pigment ? 0.55 : 0.62, metalness: 0.0, side: THREE.DoubleSide,
    vertexColors: !!pigment,
    // Petals are thin and translucent — a real one glows when the sun is behind
    // it. A small emissive lift stands in for the transmission that would cost a
    // second render pass, and it is what keeps a shaded bloom from going grey.
    emissive: 0x000000, emissiveIntensity: 1.0,
  });
  _FLORET_MAT.onBeforeCompile = (shader) => {
    // Emissive from the INSTANCE colour, so each species' bloom lifts in its own
    // hue rather than every flower in the scene lifting in one.
    shader.uniforms.uLift = PETAL_LIFT;
    shader.fragmentShader = 'uniform float uLift;\n' + shader.fragmentShader.replace(
      '#include <emissivemap_fragment>',
      ['#include <emissivemap_fragment>',
       '#ifdef USE_INSTANCING_COLOR',
       '  totalEmissiveRadiance += vInstanceColor * uLift;',
       '#endif'].join('\n'));
    // A petal is thinner than a leaf: seen from behind or below it shows its
    // colour, not a shadow (V3.48). Until this, every flower seen from the side
    // was half bright faces and half near-black backs.
    if (typeof applyLeafLight === 'function') applyLeafLight(shader, PETAL_TRANSLUCENCY);
  };
  _FLORET_MAT.customProgramCacheKey = () => 'floret' + which;
  return _FLORET_MAT;
}

function _addFloretMesh(geo, xf, col, names, ids) {
  const count = xf.length / 6;
  if (!count) return;
  const mesh = instancedMesh(geo, count, floretMaterial(!!geo.attributes.color), false);
  const q = new THREE.Quaternion(), e = new THREE.Euler();
  const v = new THREE.Vector3(), s = new THREE.Vector3(), m = new THREE.Matrix4();
  const c = new THREE.Color();
  for (let i = 0; i < count; i++) {
    const o = i * 6, sc = xf[o + 5];
    v.set(xf[o], xf[o + 1], xf[o + 2]);
    s.set(sc, sc, sc);
    // The floret is built face-up (+Y), so `tilt` nods it away from vertical
    // and `spin` turns it about the stem — the same YXZ order the billboard
    // quads use, minus the -PI/2 that stood a face-on drawing up.
    e.set(xf[o + 3], xf[o + 4], 0, 'YXZ');
    q.setFromEuler(e);
    m.compose(v, q, s);
    mesh.setMatrixAt(i, m);
    mesh.setColorAt(i, c.setRGB(col[i * 3], col[i * 3 + 1], col[i * 3 + 2]));
  }
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.userData.pick = names;
  mesh.userData.pickId = ids;
  mesh.userData.part = 'floret';        // named for permaMeasure (V2.88)
  plantsGroup.add(mesh);
  return mesh;
}

window.buildFlorets = buildFlorets;
window.floretsApply = floretsApply;
