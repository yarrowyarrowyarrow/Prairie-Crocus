// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P4 (time is the most undervalued design variable) — see docs/DESIGN_PHILOSOPHY.md
//
// ── A plant that spreads fills its own circle (V5.32, F572) ─────────────────
//
// A strawberry roots wherever a runner touches the ground, a goldenrod comes up
// again from its own roots, and a Blanketflower's seedlings stand beside it. The
// plan counts all of the circle that such a plant spreads over as covered, and the
// picture had the one plant that was put in, in the middle of it: a grown Wild
// Strawberry hid an eighth of the ground it is counted to cover, and a bed called
// 70 % covered looked half bare (the use test of December 2026).
//
// So a plant that is made by hand (15j-byhand.js) and spreads stands as a patch:
// itself, and round it the shoots that have come up since. What is rule here and what
// is not:
//
//   * **how far along it is** is Python's, the plant's `patch` (src/scene3d.py
//     patch_share): none in its first summer, all of them when the circle has filled;
//     and none ever for a plant that nobody has recorded as spreading.
//   * **how many shoots fill it** goes by what its model hides of the ground, which
//     tools/hand_models/patches.py measures: the table below. It is not as many as
//     would hide all of it. A tall plant is open underneath, and soil shows in a bed.
//   * **how large each is**: about as large as the plant. But the farthest out came up
//     last, and of what grows tall they are the shorter for it: a clump of goldenrod is
//     a dome, and with all of one height it stood in the grass like a piece of hedge.
//   * **where they stand** is a spiral out from the plant, each at its own place from
//     the year that it comes up in. Only on ground that is nearer to this plant than to
//     any other that was planted: so two patches meet and do not stand in one another,
//     and whoever presses a shoot has pressed the plant that it belongs to
//     (16-editing.js plantPressed). And only where a seedling may (SEEDBED,
//     02d-kinds.js). One that has no room is left out.
//
// The young ones that come up past the circle as the years go on are another thing and
// were there before: spreadPlacements, 04-quality.js.

// How many plants a full patch is, itself among them, by what fills it. Written by
// `python tools/hand_models/patches.py --write`, never by hand; held to the models by
// tests/test_patches.py. A plant that is not here is one plant.
const HAND_PATCH = {
  // from runners and roots, and what is a mat
  creeps: {
    'achillea borealis': 12, 'agastache foeniculum': 4, 'anemonastrum canadense': 10, 'antennaria microphylla': 3,
    'antennaria neglecta': 5, 'antennaria parvifolia': 5, 'antennaria rosea': 3, 'apocynum androsaemifolium': 12,
    'aralia nudicaulis': 4, 'arctostaphylos uva-ursi': 9, 'artemisia frigida': 4, 'artemisia ludoviciana': 12,
    'asclepias ovalifolia': 12, 'astragalus canadensis': 2, 'calamagrostis canadensis': 11, 'carex sprengelii': 5,
    'chamaenerion angustifolium': 9, 'cornus canadensis': 2, 'dryas drummondii': 2, 'dryas hookeriana': 2,
    'equisetum arvense': 12, 'equisetum hyemale': 12, 'equisetum variegatum': 12, 'eurybia sibirica': 4,
    'euthamia graminifolia': 12, 'eutrochium maculatum': 6, 'fragaria vesca': 11, 'fragaria virginiana': 11,
    'galium boreale': 12, 'galium triflorum': 4, 'geum triflorum': 5, 'glycyrrhiza lepidota': 8, 'helianthus nuttallii': 12,
    'helianthus pauciflorus': 12, 'linnaea borealis': 2, 'lysimachia ciliata': 11, 'maianthemum amplexicaule': 3,
    'maianthemum canadense': 9, 'matteuccia struthiopteris': 7, 'mentha canadensis': 9, 'mitella nuda': 5,
    'monarda fistulosa': 3, 'pascopyrum smithii': 8, 'petasites frigidus': 9, 'potentilla anserina': 4, 'pyrola asarifolia': 2,
    'rubus arcticus': 3, 'rubus pubescens': 3, 'solidago altissima': 12, 'solidago gigantea': 12, 'solidago lepida': 12,
    'solidago missouriensis': 12, 'solidago rigida': 6, 'stachys pilosa': 12, 'symphyotrichum ciliolatum': 4,
    'symphyotrichum ericoides': 5, 'symphyotrichum laeve': 4, 'symphyotrichum lanceolatum': 12, 'symphyotrichum puniceum': 5,
    'thermopsis rhombifolia': 10, 'urtica gracilis': 12, 'vaccinium oxycoccos': 3, 'viola adunca': 12, 'viola palustris': 4,
  },
  // from seed: fewer, and of every size
  seeds: {
    'blitum capitatum': 4, 'cerastium arvense': 12, 'elymus canadensis': 2, 'gaillardia aristata': 9, 'grindelia squarrosa': 6,
    'heterotheca villosa': 4, 'linum lewisii': 9, 'oenothera biennis': 8,
  },
};
const PATCH = {
  creeps: [0.8, 0.2],        // how large a shoot is beside the plant: this, and up to so much more
  domes: [0.6, 0.4],         // and where the plant grows to `tall` metres or more: the farther out, the smaller
  tall: 0.6,
  seeds: [0.6, 0.35],
  casts: 3000,               // the most shoots of a yard that throw a shadow of their own (patchCasts)
};

// How many shoots of its patch have come up round `p`.
function _patchOf(p) {
  const key = (p.species || '').toLowerCase(), how = HAND_PATCH.seeds[key] ? 'seeds' : 'creeps';
  return [(HAND_PATCH[how][key] || 1) - 1, how];
}
function patchShoots(p) { return Math.round(_patchOf(p)[0] * (+p.patch || 0)); }

// Where every plant of a scene has its foot, by squares half a metre wide: for patchMine.
function patchFeet(plants) {
  const step = 0.5, by = new Map();
  for (const p of plants || []) {
    if (!takesRoom(p)) continue;
    const k = Math.floor(p.x / step) * 65536 + Math.floor(p.y / step);
    if (by.has(k)) by.get(k).push(p); else by.set(k, [p]);
  }
  return { step, by };
}
// Is (x, y) nearer to `p` than to any other plant that was put in?
function patchMine(feet, p, x, y) {
  const own = (x - p.x) * (x - p.x) + (y - p.y) * (y - p.y), r = Math.sqrt(own), s = feet.step;
  for (let i = Math.floor((x - r) / s); i <= Math.floor((x + r) / s); i++) {
    for (let j = Math.floor((y - r) / s); j <= Math.floor((y + r) / s); j++) {
      for (const q of feet.by.get(i * 65536 + j) || []) if ((x - q.x) * (x - q.x) + (y - q.y) * (y - q.y) < own) return false;
    }
  }
  return true;
}

// The shoots round `p`: [{dx, dz (metres from it), mul (its size beside it), turn, k (which of them it is)}].
function patchPlacements(p, feet) {
  const [all, how] = _patchOf(p), n = patchShoots(p), out = [];
  if (!n) return out;
  // The circle that it fills in the end, and a foot no farther out than that its leaves reach the edge.
  const wide = Math.max(0.1, +p.mature_canopy_m || +p.canopy_m), full = wide * (1 + (p.spread_rate || 0)) / 2;
  const dome = how === 'creeps' && +p.mature_height_m >= PATCH.tall, [least, more] = PATCH[dome ? 'domes' : how];
  const q = Math.max(0.35 * full, full - 0.225 * wide) / Math.sqrt(all);
  const seed = indHash(p), phase = (seed % 628) / 100, may = SEEDBED && SEEDBED(p);
  for (let k = 1; k <= n; k++) {
    const j = Math.sin((k + seed % 97) * 12.9898) * 43758.5453, any = j - Math.floor(j);
    const r = q * Math.sqrt(k) * (0.9 + 0.1 * any), a = phase + k * _GOLDEN, dx = Math.cos(a) * r, dz = Math.sin(a) * r;
    if ((may && !may(p.x + dx, p.y + dz)) || !patchMine(feet, p, p.x + dx, p.y + dz)) continue;
    out.push({ dx, dz, mul: least + more * (dome ? 0.75 * (1 - k / all) + 0.25 * any : any), turn: k * 2.1, k });
  }
  return out;
}

// All that stands of `plants` (15j-byhand.js handLayerSteps): [{nth: which of them, k, and as above}], `k` 0 for the plant
// itself, -1 for a young one farther out. Those come first, and then the shoots, the innermost of every patch before the next:
// so what throws a shadow is the first of them (patchCasts).
function patchBodies(plants, year, feet) {
  const out = [], shoots = [];
  plants.forEach((p, nth) => {
    spreadPlacements(p, year).forEach((s, i) => out.push(Object.assign({ nth, k: i ? -1 : 0, turn: i ? s.dx * 3 : 0 }, s)));
    for (const s of patchPlacements(p, feet)) shoots.push(Object.assign({ nth }, s));
  });
  return out.concat(shoots.sort((a, b) => a.k - b.k));
}

// ── its shade ───────────────────────────────────────────────────────────────
// How much more of it there is on its ground than of one plant, for 15ib-handdepth.js handCrowds: `beside`, as it is to a plant
// next to it, and `within`, what the rest of it is to a shoot of its own.
function patchThick(p) {
  const s = 1 + (p.spread_rate || 0) * (+p.patch || 0), n = (1 + patchShoots(p)) / (s * s);      // (in the circle that it has filled)
  return { beside: Math.max(1, n), within: Math.max(0, n - 1) };
}

// What the sun's shadows cost goes by the triangles of all that throws one, and all of a yard is drawn into them whenever a
// thing has moved (01f-still.js). In a yard of a home every shoot throws its own. In a garden of two thousand plants there are
// six thousand shoots, and the shadows would take twice as long as they did: there the innermost of each patch do, and the shade
// of a bed is one shade. Which of them do is the same for the whole of a scene: the first so many of every patch.
function patchCasts(plants) {
  const many = [];
  for (const p of plants || []) if (takesRoom(p)) for (let k = patchShoots(p); k > 0; k--) many[k] = (many[k] || 0) + 1;
  let all = 0, k = 1;
  while (k < many.length && all + (many[k] || 0) <= PATCH.casts) all += many[k++] || 0;
  return k - 1;
}
// Of what `mesh` draws only the first `n` throw a shadow.
function castsFirst(mesh, n) {
  let all = 0;
  mesh.onBeforeShadow = () => { all = mesh.count; mesh.count = Math.min(all, n); };
  mesh.onAfterShadow = () => { mesh.count = all; };
}

// ── it is one plant ─────────────────────────────────────────────────────────
// Every mesh of a plant made by hand says whose each of its bodies is (`own`: the plant's place in the scene's list) and which
// of that plant's it is (`shoot`: `k` above). So whoever grows it, leans it or lifts it out need not look for it.
//
// All that is drawn of the plant whose body `nth` of `mesh` is, its patch with it: [{mesh, i}]. Null where the mesh does not say, or
// it is a young one, which nobody put in.
function patchOf(mesh, nth) {
  const { own, shoot } = mesh.userData;
  if (!own || shoot[nth] < 0) return null;
  const parts = plantsGroup.children.filter((o) => o.userData.own === own), out = [];
  for (let i = 0; i < own.length; i++) if (own[i] === own[nth] && shoot[i] >= 0) for (const o of parts) out.push({ mesh: o, i });
  return out;
}
if (typeof module !== 'undefined') module.exports = { HAND_PATCH, PATCH, patchShoots, patchFeet, patchMine, patchPlacements, patchBodies, patchThick, patchCasts, castsFirst };
