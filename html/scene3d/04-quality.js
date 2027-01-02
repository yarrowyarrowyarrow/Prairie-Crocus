// Part of the Prairie Crocus 3D viewer, split out of the former
// single html/scene3d.html <script> (V2.24). Loaded as an ordered
// CLASSIC script by the bootstrap in scene3d.html — it shares the
// global scope with its siblings (THREE/OrbitControls/mergeGeometries
// are globals set by the bootstrap), so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── Detail / quality (V1.94) ────────────────────────────────────────────────
// One global knob scales BUILD-TIME geometry density only (blade/blob/tier/tuft
// counts) — never per-frame work, which stays instanced.
//
// V2.34 renamed the three levels Stylised / Balanced / Lifelike, because level 0
// stopped being "the same look, thinner" and became a style of its own (see
// 01b-surface.js setStylised for the argument). "Low" implied worse; Stylised is
// a choice, and on a weak machine it is also by far the cheapest scene the app
// can draw.
let QUALITY = 1;                      // 0 Stylised · 1 Balanced · 2 Lifelike
function qn(n) {                      // scale + round a count, never below 1
  const f = QUALITY === 0 ? 0.6 : (QUALITY === 2 ? 1.35 : 1.0);
  return Math.max(1, Math.round(n * f));
}

// Whether to reach for the baked GLB library at all. Stylised deliberately does
// not: the GLB set IS the realism (real leaf cards, branch skeletons, bark
// grain), so the mode is expressed by falling back to the procedural builders —
// which have always been the library's fallback path and are therefore always
// exercised, never a second renderer that rots.
function useGLB() { return !STYLISED; }

// ── one Detail beside another (V4.90, F398) ─────────────────────────────────
// A change of it is made beside the picture that stands (28l-detail.js), so for a
// while there are two. `now` is the one that what stands is drawn in, or what is
// being built: QUALITY, STYLISED, and what is made once for all the plants of a
// Detail, which is kept here while the other's is in its place. `wanted` is the
// one last chosen, and what is begun from then on is made in it.
const DETAIL = {
  wanted: QUALITY,
  mats: [null, null], arch: [null, null, null],      // MATS, drawn as itself and Stylised; ARCH of each
  made: new Set([QUALITY]),                          // those that something may have been made in
  get now() { return QUALITY; },
  set now(q) {
    if (q === QUALITY) return;
    DETAIL.mats[+STYLISED] = MATS; DETAIL.arch[QUALITY] = ARCH;
    QUALITY = q; setStylised(q === 0);               // level 0 is a STYLE, not a thinning (V2.34)
    MATS = DETAIL.mats[+STYLISED]; ARCH = DETAIL.arch[q];
    DETAIL.made.add(q);
  },
};
// `fn` as if what stands were drawn in `q`.
function detailAs(q, fn) {
  const was = DETAIL.now;
  DETAIL.now = q;
  try { return fn(); } finally { DETAIL.now = was; }
}
// The bodies the caches hold, of Detail `q` or of every one. (Every key of theirs ends with its Detail.)
function bodiesHeld(q) {
  const out = [], add = (a) => { for (const g of a.isBufferGeometry ? [a] : Object.values(a)) if (g && g.isBufferGeometry) out.push(g); };
  for (const all of [TREE_CACHE, SHRUB_CACHE, HERB_CACHE]) for (const [key, a] of all) if (q == null || key.endsWith('q' + q)) add(a);
  [0, 1, 2].forEach((d) => { const arch = d === QUALITY ? ARCH : DETAIL.arch[d]; if (arch && (q == null || q === d)) for (const list of Object.values(arch)) list.forEach((g) => g && add(g)); });
  return out;
}
// The bodies are other than they were: the baked models have come (09-models.js).
function bodiesForget() {
  TREE_CACHE.clear(); SHRUB_CACHE.clear(); HERB_CACHE.clear();
  ARCH = null; DETAIL.arch.fill(null);
}
// Those of every Detail but `stays` go, the graphics card's copies with them.
function bodiesLetGo(stays) {
  const gone = [];
  for (const q of DETAIL.made) {
    if (stays.has(q)) continue;
    gone.push(...bodiesHeld(q));
    for (const all of [TREE_CACHE, SHRUB_CACHE, HERB_CACHE, TUFT_CACHE]) for (const key of [...all.keys()]) if (key.endsWith('q' + q)) all.delete(key);
    DETAIL.arch[q] = null;
    if (q === QUALITY) ARCH = null;
  }
  DETAIL.made = new Set(stays);
  const { geo } = buildersKeep();                    // (a baked model's is every Detail's: 05-flowers.js)
  for (const g of gone) {
    if (geo.has(g)) continue;
    g.dispose();
    for (const read of [_TIP_CACHE, _CROWN_CACHE, _VPROF]) read.delete(g.uuid);          // what was read off it (15b-anchors.js, 22-vines.js)
  }
}

// One low-poly foliage mass — a faceted icosahedron (not a smooth sphere)
// squashed to an ellipsoid by `shape`, so a clump reads as angular leaf masses
// rather than blobs while staying very cheap (20 faces).
function makeFoliageMass(rng, r, shape) {
  const m = new THREE.IcosahedronGeometry(r, 0);
  m.scale(shape[0] * (0.85 + rng() * 0.3),
          shape[1] * (0.85 + rng() * 0.3),
          shape[2] * (0.85 + rng() * 0.3));
  m.rotateY(rng() * Math.PI);
  return m;
}

// A shrub as a multi-stem woody clump (V1.96): a few ascending stems splayed
// from a shared base, each clothed with foliage along its upper length, the whole
// silhouette set by the species' growth form (vase / spreading / mound / thicket
// / irregular). Returns {foliageGeo, stemGeo} so the woody stems carry their own
// bark (or red-osier) colour — no more generic dome.
//
// V2.29: where the species records its own leaf characters, each foliage position
// becomes a small cluster of REAL leaves of that outline and size instead of a
// faceted icosahedron — the "lollipop" look in the shrub screenshots was those
// ellipsoids. Without morphology it stays on the tuned masses, which is honest:
// no data, no invented detail.
const _CLUSTER_LEAVES = 7;         // per foliage position, before quality/cost
function buildShrubGeo(rng, profile, morph) {
  const prof = profile || {};
  const m = morph || {};
  const F = SHRUB_FORMS[prof.form] || SHRUB_FORMS.spreading;
  const fineMul = prof.fine ? 0.82 : 1;
  const stemGeos = [], foliageGeos = [];
  const shape = m.shape || '';
  // A shrub is metres tall with centimetre leaves, so these are far smaller
  // fractions of the unit frame than a forb's (flora_shrubs.build_shrub).
  const leafLen = [0.055, 0.085, 0.13][Math.max(0, Math.min(2, m.grain == null ? 1 : m.grain))]
    * (isCompoundShape(shape) ? 1.5 : 1);
  const nCluster = shape
    ? qn(Math.round(_CLUSTER_LEAVES * leafCountScale(shape))) : 0;
  // A cluster of leaves radiating from one attachment point, filling the volume
  // the faceted mass used to occupy.
  const foliageAt = (at, r) => {
    if (!shape) {
      const mass = makeFoliageMass(rng, r, F.shape);
      mass.translate(at.x, at.y, at.z);
      return [mass];
    }
    const out = [];
    for (let i = 0; i < nCluster; i++) {
      const az = i * 2.39996 + rng() * 0.4;
      const lf = makeBladeOrLeaf(rng, leafLen, leafWidthFor(shape, leafLen),
                                 0.7 + rng() * 0.6, az, null, shape);
      lf.translate(at.x + Math.cos(az) * r * 0.5, at.y + (rng() - 0.5) * r,
                   at.z + Math.sin(az) * r * 0.5);
      out.push(lf);
    }
    return out;
  };

  const nStems = qn(F.stems[0] + Math.floor(rng() * (F.stems[1] - F.stems[0] + 1)));
  for (let i = 0; i < nStems; i++) {
    const az = (i / nStems) * Math.PI * 2 + rng() * 0.7;
    const splay = F.splay * (0.6 + rng() * 0.8);            // lean from vertical
    const h = F.stemH[0] + rng() * (F.stemH[1] - F.stemH[0]);
    const rad = 0.016 + rng() * 0.012;
    const rot = new THREE.Matrix4().makeRotationY(az)
      .multiply(new THREE.Matrix4().makeRotationZ(splay));
    const stem = new THREE.CylinderGeometry(rad * 0.4, rad, h, 4, 1);
    stem.translate(0, h / 2, 0);
    stem.applyMatrix4(rot);
    stemGeos.push(stem);
    // foliage masses spaced along the upper portion of the stem (start..tip)
    const nMass = qn(F.masses[0] + Math.floor(rng() * (F.masses[1] - F.masses[0] + 1)));
    for (let j = 0; j < nMass; j++) {
      const t = F.start + (1 - F.start) * (nMass === 1 ? 0.7 : j / (nMass - 1));
      const at = new THREE.Vector3(0, h * t, 0).applyMatrix4(rot);
      const r = (F.massR[0] + rng() * (F.massR[1] - F.massR[0])) * fineMul;
      at.x += (rng() - 0.5) * 0.08; at.z += (rng() - 0.5) * 0.08;
      for (const g of foliageAt(at, r)) foliageGeos.push(g);
    }
  }
  // A low basal mound fills the bottom of dense forms (mound/spreading/thicket).
  if (F.basal) {
    const nb = qn(2 + Math.floor(rng() * 2));
    for (let i = 0; i < nb; i++) {
      const r = (0.15 + rng() * 0.08) * fineMul;
      const at = new THREE.Vector3((rng() - 0.5) * 0.34, 0.1 + rng() * 0.12,
                                   (rng() - 0.5) * 0.34);
      for (const g of foliageAt(at, r)) foliageGeos.push(g);
    }
  }

  const foliageGeo = mergeGeometries(foliageGeos, false);
  const stemGeo = mergeGeometries(stemGeos, false);
  normalizeUnit([foliageGeo, stemGeo]);     // shared 0..1 frame
  applyFoliageGradient(foliageGeo);
  return { foliageGeo, stemGeo };
}

// A herbaceous plant built to its growth form (V1.98): leafy erect stems
// (fireweed), a low ferny mound (yarrow), a basal leaf rosette under wiry stalks
// (fleabane), a bushy clump, a strappy grassy tuft, a low mat, or arching fern
// fronds. `form` is a HERB_FORMS entry. Returns ONE green geometry — herb stems
// are green, so no separate woody-stem colour is needed.
const _rint = (rng, lo, hi) => lo + Math.floor(rng() * (hi - lo + 1));
// makeBlade leaves carry only a position attribute, so a stem cylinder must be
// stripped to match before mergeGeometries (which requires identical attribute
// sets); normalizeUnit recomputes normals on the merged result.
function _stem(rBot, rTop, h, rot) {
  const s = new THREE.CylinderGeometry(rTop, rBot, h, 4, 1);
  s.translate(0, h / 2, 0); s.applyMatrix4(rot);
  s.deleteAttribute('normal'); s.deleteAttribute('uv');
  return s;
}
// One segment of a forked stem, between two points already in the plant's
// frame. Radii taper with the segment's length so a second-order branch is
// finer than the stem it left, which is what stops a branched forb reading as
// a candelabra of equal poles.
const _UP = new THREE.Vector3(0, 1, 0);
function _stemBetween(a, b, rBot, rTop) {
  const d = new THREE.Vector3().subVectors(b, a);
  const len = Math.max(1e-4, d.length());
  const s = new THREE.CylinderGeometry(rTop, rBot, len, 4, 1);
  s.translate(0, len / 2, 0);
  s.applyMatrix4(new THREE.Matrix4().makeRotationFromQuaternion(
    new THREE.Quaternion().setFromUnitVectors(_UP, d.normalize())));
  s.translate(a.x, a.y, a.z);
  s.deleteAttribute('normal'); s.deleteAttribute('uv');
  return s;
}
// `morph` is the species' own leaf characters (schema v47/v48): `shape` its blade
// outline, `grain` its leaf size against its mature height, `arrangement` whether
// leaves sit in opposite pairs, whorls of three, or a spiral. Omit it and the
// form's authored defaults apply, which is exactly the pre-V2.29 look.
function buildPerennialGeo(rng, form, morph) {
  const F = form || HERB_FORMS.clump;
  const m = morph || {};
  if (STYLISED) return stylisedHerbGeo(rng, F);
  const geos = [];
  const shape = m.shape || F.shape;
  const lL = F.leaf[0] * GRAIN_LEAF_SCALE[Math.max(0, Math.min(2, m.grain == null ? 1 : m.grain))];
  // Width follows the OUTLINE, not the form: a 20 cm arrowhead balsamroot leaf
  // and a 20 cm iris strap are the same length and nothing like the same leaf.
  const lW = m.shape ? leafWidthFor(shape, lL) : F.leaf[1];
  // Opposite leaves come in pairs at one node and whorled in rings of three;
  // alternate ones spiral by the golden angle. That is the field mark separating
  // a penstemon from a goldenrod at a glance.
  const perNode = m.arrangement === 'opposite' ? 2
    : (m.arrangement === 'whorled' ? 3 : 1);
  const cost = leafCountScale(shape);

  // Leafy stems: a forked skeleton with leaves spaced along it (V2.35 — the
  // stem used to be one straight rod, which is right for a blazingstar and
  // wrong for a goldenrod, whose silhouette IS its branching).
  const nStems = F.stems[1] ? qn(_rint(rng, F.stems[0], F.stems[1])) : 0;
  for (let i = 0; i < nStems; i++) {
    const az0 = (i / Math.max(1, nStems)) * Math.PI * 2 + rng() * 0.7;
    const splay = F.splay * (0.5 + rng());
    const h = 0.7 + rng() * 0.3;
    const rot = new THREE.Matrix4().makeRotationY(az0)
      .multiply(new THREE.Matrix4().makeRotationZ(splay));
    const spans = branchSpans(rng, h, m.branching,
                              Math.max(2, Math.floor(14 / Math.max(1, nStems)))).map(
      s => s.map(v => v.clone().applyMatrix4(rot)));
    let run = 0;
    for (const [a, b] of spans) {
      geos.push(_stemBetween(a, b, 0.012, 0.006));
      run += a.distanceTo(b);
    }
    const nLeaf = qn(_rint(rng, F.perStem[0], F.perStem[1]) * cost);
    const nodes = Math.max(1, Math.round(nLeaf / perNode));
    for (let j = 0; j < nodes; j++) {
      const at = alongSpans(spans, run, F.leafFrom
        + (1 - F.leafFrom) * (j / Math.max(1, nodes - 1)));
      const baseAz = (perNode > 1 ? j * 1.5708 : j * 2.39996) + az0;
      for (let k = 0; k < perNode; k++)
        geos.push(makeBladeOrLeaf(rng, lL, lW, F.leafTilt,
                                  baseAz + k * Math.PI * 2 / perNode, at, shape));
    }
  }

  // Basal leaves: a rosette / ferny mound / strap tuft / mat at the ground.
  if (F.basal) {
    const nb = qn(_rint(rng, F.basal[0], F.basal[1]) * cost);
    for (let i = 0; i < nb; i++) {
      const az = rng() * Math.PI * 2;
      const len = lL * (F.fine ? 0.6 + rng() * 0.5 : 1);
      const lf = makeBladeOrLeaf(rng, len, lW, F.leafTilt * (0.8 + rng() * 0.4),
                                 az, null, shape);
      const rr = (F.low ? 0.18 : 0.1) * rng();
      lf.translate(Math.cos(az) * rr, (F.low ? 0.01 : 0.02), Math.sin(az) * rr);
      geos.push(lf);
    }
  }

  // Bare flower stalks rising above the foliage (the flower sprite lands on top).
  if (F.stalks) {
    const ns = qn(_rint(rng, F.stalks[0], F.stalks[1]));
    for (let i = 0; i < ns; i++) {
      const h = 0.75 + rng() * 0.25;
      const lean = 0.05 + rng() * 0.18;
      const rot = new THREE.Matrix4().makeRotationY(rng() * Math.PI * 2)
        .multiply(new THREE.Matrix4().makeRotationZ(lean));
      geos.push(_stem(0.008, 0.005, h, rot));
    }
  }

  const g = mergeGeometries(geos, false);
  normalizeUnit([g]);
  applyFoliageGradient(g);
  return g;
}

// Built once, reused across every scene rebuild (deterministic seeds).
// ARCH holds the cheap shrub/peren/ground variant arrays; trees are built
// lazily and memoised by (class, form, tier, sub) in TREE_CACHE.
let ARCH = null;
let MATS = null;     // shared plant materials (per-instance colour does the rest)
let SHADOW_TEX = null;
const TREE_SUBVARS = 3;    // distinct random branchings per species, so a stand
                           // of one species reads as individuals, not clones
const TREE_WOOD = 24;      // measured trees, above which a yard has a wood of them (treeBuckets)

// How tall a plant is DRAWN, in metres: one answer for the body and for
// everything that sits on it (V2.88). Each layer floors the recorded height
// for its own model, and groundcover caps it. Until V2.88 the flowers, fruit
// and seed heads read the RECORDED height instead, so nine groundcovers wore
// their flowers above a mat capped at 18 cm (Canada Anemone's at 60 cm), and
// the 0.5 m floor that suits a reed drew a 2 cm duckweed 25 times too tall.
// src/scene_wildlife.py perches animals on the same cap
// (GROUNDCOVER_DRAWN_MAX_M; tests/test_accuracy_render.py keeps them equal).
const _BODY_H = { tree: [0.4, Infinity], shrub: [0.2, Infinity],
                  grass: [0.3, Infinity], sedge: [0.3, Infinity],
                  rush: [0.3, Infinity], aquatic: [0.05, Infinity],
                  groundcover: [0.05, 0.18] };
// Python decides some heights once, as `drawn`: a vine's climb from what stands
// beside it (src/vine_habit.py, V2.89), a floating or submerged plant's height
// over the water (src/pond_habit.py, V2.90). An undecided vine lies on the
// ground, no higher than vine_habit.SPRAWL_HEIGHT_M (tests/test_accuracy_render.py
// keeps the two equal). A horsetail has no reed or grass body to floor it.
const _VINE_SPRAWL_H = 0.30;
function fullBodyHeightOf(p) {   // bodyHeightOf (01d-season.js) is this x the season
  if (p && p.drawn) return Math.max(0.02, p.drawn.height_m);
  if (p && p.plant_type === 'vine') return Math.max(0.05, Math.min(_VINE_SPRAWL_H, p.height_m || 0));
  if (p && p.growth_form === 'jointed') return Math.max(0.05, p.height_m || 0);
  const r = _BODY_H[p && p.plant_type] || [0.08, Infinity];   // herbs
  return Math.min(r[1], Math.max(r[0], (p && p.height_m) || 0));
}

// A tree's structural tier — which is a SIZE class, not a growth stage. The
// asset set carries three builds per species and this picks between them from
// the plant's height right now (which already folds the growth year in, since
// height_m = mature height x the year's growth factor).
//
// It used to key off scale_factor alone, i.e. "how far along is this tree", so
// every mature tree got the most complex build and every young one the
// sparsest — regardless of whether "mature" meant a 3 m pin cherry or a 25 m
// white spruce. That reads especially wrong on conifers: a young spruce is not
// a sparse adult, it is a small DENSE cone foliated to the ground, and the
// sparse build drew a 5 m sapling as a bare mast (V2.29). Growth still moves a
// tree up through the tiers — it just arrives there by getting bigger.
const _TIER_H_M = [3, 9];        // <3 m small · 3–9 m medium · >9 m large
function tierFor(p) {
  const h = (p && p.height_m) || 0;
  return h < _TIER_H_M[0] ? 0 : (h < _TIER_H_M[1] ? 1 : 2);
}

// Horizontal instance scale for an archetype whose authored proportions were
// preserved by normalizeUnit: its geometry is `2·unitHalfWidth` wide at height
// 1, so dividing lands the instance on exactly canopy_m across — and the two
// axes only agree (leaving foliage clumps round) when the archetype was
// authored at the species' real height/canopy. 0.5 is the pre-V2.29 squashed
// frame, so an archetype without the mark behaves exactly as it always did.
function unitXZ(geo, canopy_m) {
  const hw = (geo && geo.userData && geo.userData.unitHalfWidth) || 0.5;
  return canopy_m / (2 * hw);
}

// Per-individual sub-variation from position (+ species id): two trees of the
// same species standing apart get different branchings, so a grove looks
// natural rather than procedurally stamped.
function indHash(p) {
  const xi = Math.round((p.x || 0) * 10), zi = Math.round((p.y || 0) * 10);
  return Math.abs(((xi * 73856093) ^ (zi * 19349663) ^ hashPid(p.plant_id)) | 0);
}

// Lazily build + cache one tree archetype, keyed by (class, form, tier, sub).
// Only the combinations a scene actually uses are generated. Conifers are
// clean cone stacks; deciduous are Da Vinci crowns shaped by their form.
const TREE_CACHE = new Map();
function getTreeArch(cls, prof, form, tier, sub) {
  const ck = cls === 'conifer' ? (prof.conifer || 'standard') : 'd';
  // QUALITY is in the key so Low/Med/High keep distinct cached archetypes.
  const key = cls + '_' + ck + '_' + prof.id + '_' + form + '_' + tier + '_' + sub + '_q' + QUALITY;
  let a = TREE_CACHE.get(key);
  if (a) return a;
  // Blender GLB archetype first (09-models.js), procedural as the fallback.
  a = (useGLB() && window.glbTreeArch
       && window.glbTreeArch(cls, ck, prof.id, form, tier)) || null;
  if (!a) {
    if (cls === 'conifer') {
      const seed = 5000 + (_FORM_SEED[form] || 0) + tier * 11 + sub * 191 + (_CK_SEED[ck] || 0);
      // Both pine kinds take the open tufted builder; everything else is a
      // whorled cone. (The scraggly-vs-spire difference between jack pine and
      // lodgepole is baked into the GLB; the procedural fallback draws them
      // alike, which is the honest limit of the fallback set.)
      a = (ck === 'pine' || ck === 'pine_jack')
        ? buildPineGeo(form, tier, mulberry32(seed))
        : buildConiferGeo(form, tier, mulberry32(seed), ck);
    } else {
      const cfg = decidCfg(form, tier, prof);
      const seed = 100 + (_FORM_SEED[form] || 0) + tier * 11 + sub * 191 + prof.id.charCodeAt(0);
      a = treeToGeometry(generateDaVinciTree(0.06, 0.42, 0, cfg, mulberry32(seed)),
                         cfg, mulberry32(seed + 7));
    }
  }
  TREE_CACHE.set(key, a);
  return a;
}

// Which groundcover unit a species gets: its own (blade class × grain class),
// looked up in the manifest. Falls back to the plant-id hash when there are no
// baked models, where the units really are interchangeable procedural draws.
// Which aspect unit a grass / aquatic / vine gets: its own height ÷ canopy,
// looked up in the manifest. Falls back to the plant-id hash when there are no
// baked models — the procedural fallback really does draw three interchangeable
// random tufts, so a hash is the honest answer there.
function aspectBucket(p, kind) {
  const i = useGLB() && window.glbLayerVariantIndex
    ? window.glbLayerVariantIndex(kind, aspectVariantKeyFor(p, kind))
    : null;
  return i == null ? hashPid(p.plant_id) : i;
}

function groundcoverBucket(p) {
  const i = useGLB() && window.glbLayerVariantIndex
    ? window.glbLayerVariantIndex('groundcover', variantKeyFor(p, 'groundcover'))
    : null;
  return i == null ? hashPid(p.plant_id) : i;
}

// Shrubs (SHRUB_CACHE) and herbs (HERB_CACHE) are built per-profile on demand; the
// rest are these shared variant arrays, each one built when a plant asks for it
// (V4.86: every yard built them all, four horsetails for a quarter of a second).
function buildArchetypes() {
  if (!ARCH) ARCH = { ground: [], grass: [], aquatic: [], horsetail: [] };
}
const _glbLayer = (kind, i) => useGLB() && window.glbLayerArch && window.glbLayerArch(kind, i);
// Groundcover ships one unit per (blade class × grain class) its 32 species
// use, so the count comes from the manifest rather than a hard-coded 2. Two
// procedural seeds remain the fallback when there are no baked models.
const _archMany = {
  ground: () => (useGLB() && window.glbLayerCount && window.glbLayerCount('groundcover')) || 2,
  grass: () => 3, aquatic: () => 3,
  horsetail: () => 4,           // plain, whorled at the middle nodes, whorled throughout, mare's-tail
};
const _ARCH_MAKE = {
  ground: (v) => _glbLayer('groundcover', v) || buildGroundcoverGeo(mulberry32([331, 379][v % 2])),
  grass: (v) => _glbLayer('grass', v) || buildGrassGeo(mulberry32([421, 457, 503][v])),
  aquatic: (v) => _glbLayer('aquatic', v) || buildAquaticGeo(mulberry32([541, 587, 631][v])),
  horsetail: (v) => buildHorsetailGeo(mulberry32(811 + 37 * v), v),
};
function layerArch(layer, v) { return ARCH[layer][v] || (ARCH[layer][v] = _ARCH_MAKE[layer](v)); }


// Presets for the surfaces that vary BY SPECIES (F63). `surfaceMaterial(preset,
// cls)` builds one material per (preset × class) on first use — a birch's papery
// bark and an oak's furrowed bark are genuinely different shaders' worth of
// look, and plants are already bucketed into one InstancedMesh per archetype
// variant, so this is one lookup per bucket rather than a per-plant cost.
//
// `wind` is how far a plant bends, a share of its height at its top in a fresh
// wind: SWAY for everything that stands on one skeleton, its wood, its leaves
// and what a model puts among them (V4.76). Until then a crown's leaves had a
// figure four times its branches', and slid over them: at the top of a grown
// birch by a metre each way. A crown too full to see into had hidden it.
//
// `toss` is how its leaves move on the twigs that hold them, and the STIFFNESS
// CLASS (F68), ordered the way the plants are: a mature spruce's needles (0.03)
// barely move in wind that has a grass blade (0.11) lying flat, a broadleaf
// crown (0.07) tosses, and a forb leaf (0.09) flutters. Multiplied by the site's
// real wind speed through uWindAmp, so a calm June day and a 40 km/h chinook
// are visibly different weather on the same yard.
const SWAY = 0.015;
const MAT_PRESETS = {
  bark: { key: 'bark', detailKind: 'bark', roughness: 0.92, wind: SWAY,
          vertexColors: true, detailScale: 1.0, detailAmount: 0.5 },
  crown: { key: 'crown', detailKind: 'leaf', roughness: 0.85, wind: SWAY, toss: 0.07,
           vertexColors: true, doubleSide: true, detailScale: 9.0,
           detailAmount: 0.34 },
  shrubLeaf: { key: 'shrubLeaf', detailKind: 'leaf', roughness: 0.82,
               wind: SWAY, toss: 0.06, vertexColors: true, flatShading: true,
               doubleSide: true, detailScale: 12.0, detailAmount: 0.30 },
  herbLeaf: { key: 'herbLeaf', detailKind: 'leaf', roughness: 0.8, wind: 0.09,
              vertexColors: true, doubleSide: true, detailScale: 14.0,
              detailAmount: 0.28 },
  // Conifers wear needles, which have one surface and no class axis — their one
  // visible mark is the pale stomatal band running the needle's length.
  needle: { key: 'needle', detailKind: 'needle', roughness: 0.88, wind: SWAY, toss: 0.03,
            vertexColors: true, doubleSide: true, detailScale: 22.0,
            detailAmount: 0.30 },
};

// (Blended in the opaque pass, after the ground and before the wood that stands in
// it: it lies 3 cm up, and cut a dark band across every stem's foot until V4.63.)
const softShadow = (opacity) => new THREE.MeshBasicMaterial({ map: SHADOW_TEX, transparent: false,
  blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
  depthWrite: false, color: 0x2b3a20, opacity });

function ensurePlantMats() {
  if (MATS) return;
  if (!SHADOW_TEX) SHADOW_TEX = makeShadowTexture();
  MATS = {
    branch:  plantMaterial({ roughness: 0.92, wind: SWAY,
               detail: 'bark.furrowed', detailScale: 1.0, detailAmount: 0.5 }),
    // Tree crowns became part-ribbon in V2.29: the OUTERMOST clumps are now
    // rosettes of real leaf cards (assetlib/flora_trees.py) so a birch's
    // silhouette is made of birch leaves, while interior clumps stay closed
    // ellipsoids. Mixed geometry, so it takes the ribbon's rule — the first
    // build with cards on FrontSide drew every broadleaf crown almost black,
    // which is the same bug the shrubs had, one archetype family later. When
    // geometry changes KIND, every material applied to it is unreviewed.
    foliage: surfaceMaterial(MAT_PRESETS.crown, 'matte', true),
    // Shrub foliage is now REAL LEAVES — flat ribbons (V2.29) — where the older
    // faceted masses were closed icosahedra. A solid can be FrontSide, which is
    // what this material was; a flat ribbon under backface culling is INVISIBLE
    // from behind, so the V2.29 shrub rebuild silently deleted most of every
    // shrub's foliage and the whole family rendered as bare wiry canes in
    // midsummer. Every geometry check passed — the leaves were built, budgeted,
    // sized and positioned correctly, and simply not drawn.
    // Flat-shaded still, so the procedural fallback's faceted masses (used where
    // a species records no leaf shape) stay crisp low-poly clumps (V1.96).
    shrubFoliage: surfaceMaterial(MAT_PRESETS.shrubLeaf, 'matte', true),
    // Flat leaf blades for herbaceous plants (V1.98) — double-sided so a leaf
    // shows from both faces, gentle sway.
    leaf:    surfaceMaterial(MAT_PRESETS.herbLeaf, 'matte', true),
    // Flat grass/reed blades read from both sides and catch top light via
    // lifted normals (V1.92) — lush tufts rather than thin spindly stalks.
    blade:   plantMaterial({ roughness: 0.72, wind: 0.11, vertexColors: true,
               doubleSide: true, detail: 'leaf.matte', detailScale: 16.0,
               detailAmount: 0.26, translucency: LEAF_TRANSLUCENCY.blade }),
    simple:  plantMaterial({ roughness: 0.9, wind: 0.06 }),
    ground:  plantMaterial({ roughness: 0.95, wind: 0.02, vertexColors: true }),
    // Slightly lighter than pre-V2.12 — ACES tone mapping deepens darks.
    shadow: softShadow(0.7),
    // Under a crown on a trunk there is less sky and as much sun: as dark as a shrub's
    // it was a second shadow beside the tree's own (V5.12).
    shade: softShadow(0.2),
  };
}

// Unit geometries (height 1, half-width 0.5) for the simpler layers.
const GEO = {
  cone:   new THREE.ConeGeometry(0.5, 1, 7).translate(0, 0.5, 0),
  shadow: new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
};


// Spread visualisation (F35): a self-sowing / rhizomatous plant scatters
// offspring around the parent that keep accumulating as the years advance — a
// colony creeping outward, not a one-time burst. Offspring positions are
// deterministic per (plant, k) — a golden-angle spiral with sqrt-spaced radii
// for even areal density — so as `year` reveals more of them (K below), the
// ones already shown stay put and new ones appear at the growing frontier.
// Returns {dx, dz (scene metres from the plant), mul (archetype scale)} per
// instance; non-spreaders get a single full-size placement. One that would come
// up on a path or in the lawn is left out (SEEDBED, 02d-kinds.js, V5.25).
const _NO_SPREAD = [{ dx: 0, dz: 0, mul: 1 }];
const _GOLDEN = Math.PI * (3 - Math.sqrt(5));   // golden angle ≈ 137.5°
function spreadPlacements(p, year) {
  const rate = p.spread_rate || 0;              // 0 none · 0.3 slow · 0.6 self-seed · 1 aggressive
  if (rate <= 0.01) return _NO_SPREAD;
  const cap = p.plant_type === 'groundcover' ? 14 : 10;   // bound instance count
  // ~one new offspring every (3 / rate) years → continuous, year-driven spread.
  const K = Math.min(cap, Math.round(rate * (year || 0) / 3));
  if (K <= 0) return _NO_SPREAD;
  const c = Math.max(0.3, p.canopy_m);
  const reach = c * (1.4 + rate * 2.2);         // frontier grows with aggressiveness
  const base = hashPid(p.plant_id) % 97;
  const phase = (hashPid(p.plant_id) % 360) * Math.PI / 180;
  const out = [{ dx: 0, dz: 0, mul: 1 }], may = SEEDBED && SEEDBED(p);
  for (let k = 1; k <= K; k++) {
    const f = k / cap;                          // 0 near … 1 frontier (stable per k)
    const j = Math.sin((k + base) * 12.9898) * 43758.5453;
    const jr = 0.78 + 0.22 * (j - Math.floor(j));   // deterministic radial jitter
    const rr = reach * Math.sqrt(f) * jr;
    const ang = phase + k * _GOLDEN, dx = Math.cos(ang) * rr, dz = Math.sin(ang) * rr;
    if (may && !may(p.x + dx, p.y + dz)) continue;
    out.push({ dx, dz, mul: 0.72 - 0.34 * f });  // newer/outer offspring are smaller
  }
  return out;
}

// Build one simple plant layer: bucket items across `variants` archetypes,
// instance each bucket (including spread offspring), scale per item via
// scaleOf(p) → [sx, sy, sz]. `noRot` keeps groundcover flat with no Y spin.
// `bucketOf(p)` optionally decides which archetype unit a plant gets. Without
// it, layers spread over their variants by plant-id hash — right for grass,
// aquatic and vine, whose units are interchangeable random draws. Groundcover
// units are NOT interchangeable: each carries a different leaf outline, so its
// bucket is the species' own (blade × grain) key. Passing a hash there would
// hand a strawberry a linear-leaved mat.
function buildLayer(list, variants, mat, archOf, scaleOf, month, year, noRot,
                    terrain, bucketOf) {
  if (!list || !list.length) return;
  const buckets = Array.from({ length: variants }, () => []);
  for (const p of list) {
    const b = bucketOf ? bucketOf(p) : hashPid(p.plant_id) % variants;
    buckets[((b % variants) + variants) % variants].push(p);
  }
  buckets.forEach((items, v) => {
    if (!items.length) return;
    const places = items.map(p => spreadPlacements(p, year));
    const total = places.reduce((s, pl) => s + pl.length, 0);
    const arch = archOf(v);
    const mesh = instancedMesh(arch, total, mat);
    const names = new Array(total), ids = new Array(total);
    let idx = 0;
    items.forEach((p, ii) => {
      // scaleOf gives [canopy_m, height_m, canopy_m]; the horizontal pair is
      // divided by the archetype's authored width (unitXZ).
      const [cx, sy, cz] = scaleOf(p);
      const sx = unitXZ(arch, cx), sz = unitXZ(arch, cz);
      const rotY0 = noRot ? 0 : (indHash(p) % 628) / 100;
      const col = bodyColor(p, month);                 // 01d-season.js
      places[ii].forEach((pl, k) => {
        const m = pl.mul;
        const wx = p.x + pl.dx, wy = p.y + pl.dz;
        const rotY = noRot ? 0 : rotY0 + (k ? pl.dx : 0);
        const gy = terrainHeightAt(wx, wy, terrain);
        setInst2(mesh, idx, wx, gy, -wy,
                 sx * m, sy * (noRot ? 1 : m), sz * m, rotY, col);
        if (!k) noteBloomBody(p, null, wx, gy, -wy, sx * m, sy * (noRot ? 1 : m), rotY, mat.userData.sway);      // (15b-anchors.js)
        names[idx] = p.common_name || '';
        ids[idx] = p.plant_id;
        idx++;
      });
    });
    mesh.userData.pick = names;
    mesh.userData.pickId = ids;
    plantsGroup.add(mesh);
  });
}

// The shrub layer (getShrubArch, buildShrubLayer, SHRUB_CACHE) is in
// 03d-woody.js since V3.49: this file was at its ceiling.

// Herb archetypes are growth-form specific (HERB_CACHE), cached by
// (form × variant × quality). One green geometry per form (leaves + stems +
// stalks are all herbaceous).
const HERB_VARIANTS = 3;
const HERB_CACHE = new Map();
function getHerbArch(formName, v, vkey, morph) {
  const key = formName + '_' + v + '_' + vkey + '_q' + QUALITY;
  let a = HERB_CACHE.get(key);
  if (a) return a;
  a = (formName === 'leafy' && buildLeafyGeo(morph, v)) ||     // 03c-leafy.js (V3.48)
      (useGLB() && window.glbHerbArch && window.glbHerbArch(formName, vkey)) ||
      buildPerennialGeo(mulberry32(29 + v * 89 + formName.charCodeAt(0) * 7),
                        HERB_FORMS[formName], morph);
  HERB_CACHE.set(key, a);
  return a;
}

// The leaf characters both procedural builders read, gathered in one place so the
// scene-record field names appear once. `arrangement`/`shape` stay empty where
// the seed data has nothing to say, and the builders keep their tuned defaults —
// an honest empty beats an invented leaf.
// Stylised passes NO shape, which is the same switch a species with no recorded
// morphology already takes: the builders fall back to their form's tuned
// defaults, and buildShrubGeo's foliage positions become faceted masses again
// (makeFoliageMass) rather than clusters of real leaves. Grain still varies,
// because a plant with big leaves reads bigger-leaved even as a diagram.
function morphOf(p, family) {
  return {
    shape: STYLISED ? '' : (p.leaf_shape || ''),
    arrangement: STYLISED ? '' : (p.leaf_arrangement || '').toLowerCase(),
    // How the stem forks (schema v53). Suppressed at Stylised for the same
    // reason as the leaf characters: a faceted mound has no stem to fork.
    branching: STYLISED ? '' : (p.stem_branching || '').toLowerCase(),
    grain: grainClassFor(p.leaf_size_cm, p.mature_height_m || p.height_m, family),
  };
}

// Which of a herb's bodies each of `list` wears, and who else does.
function herbBuckets(list) {
  const buckets = {};
  for (const p of list) {
    const own = window.leafyKeyFor && leafyKeyFor(p);   // its own numbers (V3.48)
    const formName = own ? 'leafy' : herbFormFor(p);
    const v = hashPid(p.plant_id) % HERB_VARIANTS;
    // The variant key is part of the bucket key because it changes the geometry:
    // two species sharing a form but not a leaf would otherwise be instanced from
    // whichever of them the bucket happened to build first.
    const vkey = own || variantKeyFor(p, 'herb', formName);
    // Leaf surface joins the key for the same reason it does on trees: one mesh,
    // one material. It pays off most here — the woolly and silvery forbs
    // (pussytoes, pearly everlasting, the sages, silky lupine) are where a
    // reader's eye actually goes looking for that character.
    const surf = leafSurfaceFor(p);
    const bk = formName + '_' + v + '_' + vkey + '_' + surf;
    (buckets[bk] = buckets[bk]
      || { formName, v, vkey, surf, morph: own ? p : morphOf(p, 'herb'), items: [] })
      .items.push(p);
  }
  return buckets;
}
function herbArchOf(b) { return getHerbArch(b.formName, b.v, b.vkey, b.morph); }

function buildHerbLayer(list, month, year, terrain) {
  if (!list || !list.length) return;
  const buckets = herbBuckets(list);
  for (const key in buckets) {
    const { surf, items } = buckets[key], arch = herbArchOf(buckets[key]);
    const places = items.map(p => spreadPlacements(p, year));
    const total = places.reduce((s, pl) => s + pl.length, 0);
    const mesh = instancedMesh(arch, total,
      surfaceMaterial(MAT_PRESETS.herbLeaf, surf, true, null, !!arch.attributes.uv));
    const cards = window.leafyCardsMesh && leafyCardsMesh(arch, total, surf);   // a mat (V3.65)
    const names = new Array(total), ids = new Array(total);
    let idx = 0;
    items.forEach((p, ii) => {
      const c = unitXZ(arch, Math.max(0.15, p.canopy_m));
      const h = bodyHeightOf(p);
      const rotY0 = (indHash(p) % 628) / 100;
      const col = bodyColor(p, month);                 // 01d-season.js
      places[ii].forEach((pl, k) => {
        const m = pl.mul, x = p.x + pl.dx, wy = p.y + pl.dz;
        const rotY = rotY0 + (k ? pl.dx : 0);
        const gy = terrainHeightAt(x, wy, terrain);
        setInst2(mesh, idx, x, gy, -wy, c * m, h * m, c * m, rotY, col);
        if (cards) setInst2(cards, idx, x, gy, -wy, c * m, h * m, c * m, rotY, col);
        if (!k) noteBloomBody(p, arch, x, gy, -wy, c * m, h * m, rotY, mesh.material.userData.sway);
        names[idx] = p.common_name || '';
        ids[idx] = p.plant_id;
        idx++;
      });
    });
    mesh.userData.pick = names;
    mesh.userData.pickId = ids;
    plantsGroup.add(mesh);
    if (cards) { cards.userData.pick = names; cards.userData.pickId = ids; plantsGroup.add(cards); }
  }
}

// Which layer draws each of `plants`: {byKind: {tree, shrub, ...}, byHand}.
function plantsByKind(plants) {
  const byKind = { tree: [], shrub: [], vine: [], groundcover: [], grass: [],
                   aquatic: [], herb: [], horsetail: [], pond: [], succulent: [], tuft: [] };
  // A species with a model made by hand is drawn whole by it: body, flowers,
  // seed (15j-byhand.js, V4.48), and by no other layer.
  const byHand = [];
  for (const p of plants || []) {
    if (window.handModelFor && handModelFor(p)) { byHand.push(p); continue; }
    // A horsetail is jointed stems whatever its type (V2.89); a wetland plant or a
    // succulent is the body Python gave it (V2.90 23-pond.js, V2.93 24-succulents.js).
    const pb = p.drawn && p.drawn.body;
    if (p.growth_form === 'jointed' || pb === 'whorled') { byKind.horsetail.push(p); continue; }
    if (window.SUCCULENT_BODIES && SUCCULENT_BODIES[pb]) { byKind.succulent.push(p); continue; }
    // A grass, sedge or rush read off its photographs (03f-tufts.js, V3.51);
    // at Stylised it keeps the tuft its type has always had.
    if (pb === 'tuft') { (tuftKeyFor(p) ? byKind.tuft : byKind.grass).push(p); continue; }
    if (pb && ['reed', 'herb', 'leafy', 'woody', 'crown'].indexOf(pb) < 0) { byKind.pond.push(p); continue; }
    // A woody mat filed as a groundcover is drawn as the shrub it is (V3.67b).
    let t = pb === 'herb' || pb === 'leafy' ? 'herb' : pb === 'woody' ? 'shrub' : p.plant_type;
    if (t === 'sedge' || t === 'rush') t = 'grass';   // graminoids share blades
    const k = byKind[t] ? t : 'herb';
    byKind[k].push(p);
  }
  return { byKind, byHand };
}

// Trees, bucketed by crown class (conifer vs deciduous) × crown form (from
// the plant's aspect ratio: slender/oval/spreading) × maturity tier (young
// trees are simpler) × per-individual sub-variation (so repeats of one
// species aren't identical clones).
// A wood that was measured tree by tree (V4.93, F401: the example park's ravine
// forest) is drawn from a crown of each size there is in it (src/existing_trees.py
// grown_as), and each size has a branching of its own: one build of each will do.
function treeBuckets(list, month, all) {
  const buckets = {}, wood = (all || list).filter((p) => p.existing && takesRoom(p)).length > TREE_WOOD;     // (all: with those still to come, 28n-waves.js)
  for (const p of list) {
    const prof = profileFor(p);
    // A genus profile may force a needle crown (larch keeps deciduous needle-
    // drop) or a crown form, so a species reads right regardless of dimensions.
    const cls = (p.foliage_type === 'evergreen' || prof.conifer) ? 'conifer' : 'deciduous';
    const form = treeFormFor(p, prof);
    const t = tierFor(p);
    const ck = cls === 'conifer' ? (prof.conifer || 'standard') : 'd';
    // Surface classes join the bucket key (F63): one InstancedMesh carries one
    // material, so a papery-barked birch and a furrowed-barked oak cannot share
    // a bucket even when everything else about them matches.
    const bark = barkClassFor(p);
    const surf = cls === 'conifer' ? 'needle' : leafSurfaceFor(p);
    // A tree whose crown was read is drawn from it (03e-crowns.js, V3.50).
    const own = window.crownKeyFor && crownKeyFor(p);
    const sub = wood && own && p.existing ? hashPid(own) % 7 : indHash(p) % TREE_SUBVARS;
    const key = (own ? 'own|' + own : cls + '_' + ck + '_' + prof.id + '_' + form + '_' + t)
      + '_' + sub + '_' + bark + '_' + surf + woodyWornKey(p, month);
    (buckets[key] = buckets[key] || { cls, prof, form, t, sub, bark, surf, own, leaves: surf === 'needle' ? surf : 'crown', items: [] })
      .items.push(p);
  }
  return buckets;
}
function treeArchOf(b) { return b.own ? getCrownArch(b.items[0], b.sub) : getTreeArch(b.cls, b.prof, b.form, b.t, b.sub); }

// A builder that can stop (V4.88, 28i-stands.js: a month is put together a few ms at a time beside the one
// that stands) is written as a generator, `…Steps`: it stops where another month may be drawn before it goes
// on, so never with anything in hand that is shared (`_m`, `_v` and the like). This is all of it, at once.
function atOnce(steps) {
  for (;;) { const s = steps.next(); if (s.done) return s.value; }
}
function buildPlants(group, plants, month, year, terrain) {
  if (plantsGroup) { group.remove(plantsGroup); disposeDesignGroup(plantsGroup, typeof standLiving === 'function' ? standLiving() : null); }
  atOnce(plantsSteps(group, plants, month, year, terrain));
}
function* plantsSteps(group, plants, month, year, terrain) {
  plantsGroup = new THREE.Group();
  group.add(plantsGroup);
  buildArchetypes();
  ensurePlantMats();
  month = month || 6;
  year = year || 0;

  // Succession: drop plants the closing canopy has shaded to death (V2.21), so
  // the year-N scene is the climax community — the survivors — not every plant
  // ever placed. Undefined health_state (older scenes / existing trees) is kept.
  // The scene's own list is kept too: a vine names its host by index into it.
  const scenePlants = plants || [];
  plants = scenePlants.filter(standing);     // 01-core.js: nor `gone` (V3.43)
  if (typeof lateBegins === 'function') lateBegins();           // 28o-late.js
  if (window.vinesReset) vinesReset();
  if (window.bloomBodiesReset) bloomBodiesReset();

  const { byKind, byHand } = plantsByKind(plants);
  yield;

  // Trees: one pair of meshes a bucket, its wood and its leaves.
  if (byKind.tree.length) {
    const buckets = treeBuckets(byKind.tree, month, scenePlants);
    for (const key in buckets) {
      yield;
      const { prof, bark, surf, own, items } = buckets[key];
      const arch = treeArchOf(buckets[key]);
      // Its leaves' outline, or a leafy branch end's pictures as they are this month (22f-spraylook.js).
      const cut = crownLook(arch.foliageGeo, items[0], month);
      const places = items.map(p => spreadPlacements(p, year));
      const total = places.reduce((s, pl) => s + pl.length, 0);
      const vcBark = !!arch.vertexColorBark;
      const branch = instancedMesh(arch.branchGeo, total,
        woodMaterial(items[0], bark, arch.branchGeo, vcBark));
      branch.renderOrder = WOOD_ORDER;                          // over the shadow it stands in (02f-bark.js)
      const foliage = instancedMesh(arch.foliageGeo, total,
        crownMaterial(buckets[key], cut));                      // 03d-woody.js
      wearCut(foliage, cut, buckets[key], month);               // 22f-spraylook.js
      const names = new Array(total), ids = new Array(total);
      let idx = 0;
      items.forEach((p, ii) => {
        const h = bodyHeightOf(p);
        const c = unitXZ(arch.foliageGeo, Math.max(0.4, p.canopy_m));
        const rotY0 = (indHash(p) % 628) / 100;
        const bare = leafless(p, month);               // 01d-season.js
        // The species' own bark colour (schema v47) if the seed data has it,
        // else the genus default the viewer has always used.
        const bcol = fadeToward(woodColour(p, arch.branchGeo, p.bark_color || prof.bark || '#5d4433'), p.opacity);
        const fcol = bodyColor(p, month);
        places[ii].forEach((pl, k) => {
          const m = pl.mul, x = p.x + pl.dx, wy = p.y + pl.dz, z = -wy;
          const rotY = rotY0 + (k ? pl.dx + pl.dz : 0);
          const gy = terrainHeightAt(x, wy, terrain);
          if (!k && window.noteVineHost) {     // something a vine can climb
            // Its own crown names its leafy ends first, so flowers sit on them.
            noteVineHost(p, bare ? [arch.branchGeo] : (own ? [arch.foliageGeo, arch.branchGeo]
                                                           : [arch.branchGeo, arch.foliageGeo]),
                         x, gy, z, c * m, h * m, rotY);
          }
          setInst2(branch, idx, x, gy, z, c * m, h * m, c * m, rotY, bcol);
          if (bare && !(cut && cut.sprig)) setInst2(foliage, idx, x, gy, z, 0.001, 0.001, 0.001, rotY, _white);
          else setInst2(foliage, idx, x, gy, z, c * m, h * m, c * m, rotY, fcol);
          names[idx] = p.common_name || '';
          ids[idx] = p.plant_id;
          idx++;
        });
      });
      // Pick from the trunk too, so a bare-winter tree still names on hover.
      branch.userData.pick = names; foliage.userData.pick = names;
      branch.userData.pickId = ids; foliage.userData.pickId = ids;
      plantsGroup.add(branch, foliage);
    }
  }

  // Shrubs — bucketed by genus profile so dogwood shows red stems, willow stands
  // upright, etc. (V1.94). One InstancedMesh per (profile × variant).
  yield;
  buildShrubLayer(byKind.shrub, month, year, terrain);
  yield;

  // Herbaceous plants (wildflower / herb / fern) — built to each species' growth
  // form (V1.98): fireweed erect, yarrow ferny, fleabane rosette, etc.
  buildHerbLayer(byKind.herb, month, year, terrain);
  yield;

  // Grasses / sedges / rushes — dense flat-blade tufts (V1.92).
  buildLayer(byKind.grass, _archMany.grass(), MATS.blade, (v) => layerArch('grass', v),
             (p) => [Math.max(0.16, p.canopy_m), bodyHeightOf(p),
                     Math.max(0.16, p.canopy_m)], month, year, false, terrain,
             (p) => aspectBucket(p, 'grass'));

  buildTuftLayer(byKind.tuft, month, year, terrain);     // 03f-tufts.js (V3.51)
  yield;

  // Aquatic / emergent marsh plants — tall erect reed/strap-leaf clumps; the
  // cattail's brown spike comes from the flower layer (V1.92).
  buildLayer(byKind.aquatic, _archMany.aquatic(), MATS.blade, (v) => layerArch('aquatic', v),
             (p) => [Math.max(0.18, p.canopy_m), bodyHeightOf(p),
                     Math.max(0.18, p.canopy_m)], month, year, false, terrain,
             (p) => aspectBucket(p, 'aquatic'));
  // Horsetails — jointed stems, whorled or plain as the species records its
  // branching (V2.89, 14-layers.js buildHorsetailGeo).
  buildLayer(byKind.horsetail, _archMany.horsetail(), MATS.blade, (v) => layerArch('horsetail', v),
             (p) => [Math.max(0.1, p.canopy_m), bodyHeightOf(p),
                     Math.max(0.1, p.canopy_m)], month, year, false, terrain,
             horsetailBucket);
  // Vines — on the tree or shrub beside them, or on the ground (V2.89,
  // 22-vines.js). After the trees and shrubs, which note where they stand.
  if (window.noteHandHosts) noteHandHosts(byHand, month, terrain);
  yield;
  if (window.buildVines) yield* vinesSteps(byKind.vine, scenePlants, month, year, terrain);
  // Floating leaves, submerged plants, broad leaves on stalks (V2.90, 23-pond.js).
  if (window.buildPond) buildPond(byKind.pond, month, year, terrain);
  // Pads, balls, swords, fleshy stems (V2.93, 24-succulents.js), before the flowers.
  if (window.buildSucculents) buildSucculents(byKind.succulent, month, year, terrain);

  // Groundcover — a creeping mat of REAL leaves since V2.29 (it was faceted
  // domes), so each species gets the unit carrying its own leaf outline.
  buildLayer(byKind.groundcover, _archMany.ground(), MATS.leaf,
             (v) => layerArch('ground', v),
             (p) => [Math.max(0.18, p.canopy_m), bodyHeightOf(p),
                     Math.max(0.18, p.canopy_m)], month, year, true, terrain,
             groundcoverBucket);

  yield;
  // Contact shadows under trees and tall shrubs, not near-vanished ones, on the slope (V3.04).
  const shadowed = byKind.tree
    .concat(byKind.shrub.filter(p => (p.height_m || 0) > 1.2))
    .filter(p => (p.opacity ?? 1) >= 0.2);
  const clear = (p) => p.plant_type === 'tree' && p.foliage_type !== 'evergreen';
  for (const [under, mat] of [[shadowed.filter((p) => !clear(p)), MATS.shadow], [shadowed.filter(clear), MATS.shade]]) {
    if (!under.length || (typeof snowLies === 'function' && snowLies())) continue;      // (on snow a flat disc is half under it: 02j-snow.js)
    const sh = instancedMesh(GEO.shadow, under.length, mat, false);
    under.forEach((p, i) => {
      const c = Math.max(0.4, p.canopy_m) * 1.35;
      onGround(p.x, p.y, terrain, 0.03); _s.set(c, 1, c);   // sets _v and _q
      _m.compose(_v, _q, _s);
      sh.setMatrixAt(i, _m);
    });
    sh.name = 'contact-shadows'; sh.renderOrder = WOOD_ORDER - 1; plantsGroup.add(sh);
  }

  if (byHand.length) {
    yield* handLayerSteps(byHand, month, year, terrain, scenePlants);
    const drawn = new Set(byHand);
    plants = plants.filter(p => !drawn.has(p));
  }
  // A tree or a shrub whose parts are made by hand carries them on the body
  // drawn above (22k-woodyparts.js, V4.57): its blossom and its fruit are
  // then the model's, and the two general layers below leave that plant out.
  yield;
  const made = window.buildWoodyParts && (yield* woodyPartsSteps(plants, month, year, terrain));
  yield;
  // Flowers — real-coloured blooms on plants in flower for this month (V1.90).
  buildFlowers(plants.filter(p => !(made && made.flowers.has(p))), month, terrain);
  yield;
  // Fruit — berries on fleshy-fruited plants in their fruit season (V2.0).
  buildFruit(plants.filter(p => !(made && made.fruit.has(p))), month, terrain);
  if (typeof handTrims === 'function') handTrims();          // what other months were drawn with (15id-handgeo.js)
}

