// Part of the Prairie Crocus 3D viewer, split out of the former
// single html/scene3d.html <script> (V2.24). Loaded as an ordered
// CLASSIC script by the bootstrap in scene3d.html — it shares the
// global scope with its siblings (THREE/OrbitControls/mergeGeometries
// are globals set by the bootstrap), so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── Ambient wildlife (V2.12) ─────────────────────────────────────────────────
// The animals the design's plants support, placed on/near a plant they use and
// drawn to look like their real species (from src/scene_wildlife.py). Shown in
// the orbit + walk views; hidden while flying as one creature. A separate group
// (like the beacons) so a scene rebuild doesn't dispose it — the host re-pushes
// wildlife after each scene push.
let WILDLIFE = [];
// wildlifeGroup is forward-declared in 01-core.js (the first chunk) because
// 01-core's pointermove handler reads it — see the note there. Assign, don't
// re-declare, or the two `let`s would collide in the shared global scope.
wildlifeGroup = null;
let wildlifeCritters = [];

function _cmat(hex, opts) {
  opts = opts || {};
  const c = new THREE.Color(hex);
  return new THREE.MeshStandardMaterial({
    color: c, roughness: opts.metal ? 0.35 : 0.82, metalness: opts.metal ? 0.7 : 0.0,
    emissive: c.clone().multiplyScalar(0.28), emissiveIntensity: 0.6,
    flatShading: !!opts.flat });
}
// `gain` scales the beat: 1 is full flight, 0 folds the wings to their resting
// `base` angle. Birds use it to fold on the perch and beat while crossing the
// yard; everything else leaves it at 1 and flaps continuously.
//
// `phase` (V2.36) offsets one creature's beat from the next. Without it every
// flier in the scene drives off the same global `t`, so six butterflies beat in
// PERFECT UNISON — the wings were never frozen, but a synchronised swarm reads
// as clockwork rather than as animals, and that is indistinguishable from
// "they don't flap" in any still frame. Every critter already carries a
// `wanderPh` used for its wander and bob; this is the same number.
//
// `skew` is the FRACTION OF THE BEAT SPENT RAISING THE WINGS, 0.5 being the
// plain symmetric sine every taxon used before. A lepidopteran downstroke is
// the power stroke and is quicker than the recovery, so butterflies want a
// value above 0.5: a long unhurried lift, then a snap. A symmetric beat is the
// other half of why these looked mechanical.
//
// `hold` (V2.46) is WHERE THE WING SITS when the beat stops, and it is the
// difference between a glide and a small fast tremble.
//
// Until now `gain` scaled the amplitude, so a gliding butterfly went on
// oscillating at 22% of full sweep *at full rate* — a rapid shiver, which is
// the least butterfly-like thing a butterfly can do, and half of the author's
// report that the flapping is *"too fast and unnatural… visually
// distracting"*. A gliding lepidopteran holds its wings still, in a shallow V
// above the body, and sails.
//
// So `gain` now interpolates the wing between the beat and a held pose rather
// than shrinking the beat. `hold` defaults to `base` — the authored rest angle,
// which is a folded wing — so a perched bird is unchanged, and at gain 1 the
// result is bit-identical to before.
function flapWings(obj, t, gain, phase, extended) {
  const fp = obj.userData.flap;
  if (!fp || !obj.userData.wings) return;
  const g = gain == null ? 1 : gain;
  // Position within the beat, 0..1.
  let u = ((t * fp.speed + (phase || 0)) / (Math.PI * 2)) % 1;
  if (u < 0) u += 1;
  const k = Math.min(0.9, Math.max(0.1, fp.skew == null ? 0.5 : fp.skew));
  // Time-warp: the first `k` of the cycle covers the up-sweep (v: 0→0.5) and
  // the rest covers the down-sweep (v: 0.5→1). Continuous at u=k and u=1, so
  // the wing never jumps. k=0.5 reduces exactly to the old symmetric beat.
  const v = u < k ? 0.5 * (u / k) : 0.5 + 0.5 * ((u - k) / (1 - k));
  const beat = fp.base + (0.5 - 0.5 * Math.cos(v * Math.PI * 2)) * fp.amp;
  // Extended glide (a sailing butterfly, a soaring hawk) holds `fp.hold`;
  // a folded pause (a bounding chickadee) holds the authored rest angle.
  const hold = (extended && fp.hold != null) ? fp.hold : fp.base;
  const w = hold + (beat - hold) * g;
  for (const { pivot, sign } of obj.userData.wings) pivot.rotation.z = sign * w;
}

// The procedural creature BODIES — and the kind→builder table — are in
// 21-critters.js (split out at V2.46d when this file hit its ceiling again).
// The line the split follows is the one 20-walker.js already set: that file is
// what an animal is MADE OF, this one is how it behaves — sized, placed,
// moved, flapped and pitched.
//
// Nothing in 21-critters.js is called from the animation loop, which is the
// property that matters (see _loopFault in 08-modes.js). `rebuildWildlife`
// reaches the table below at RUNTIME, long after every chunk has loaded, and
// guards for it anyway.

let wildlifeDue = null;                  // those that are to stand, while some of them are still being made (28p-animals.js)
function disposeWildlife() {
  wildlifeDue = null;
  if (!wildlifeGroup) { wildlifeCritters = []; return; }
  scene.remove(wildlifeGroup);
  // Dispose per-critter geometry/materials, but NOT the shared contact-shadow
  // geometry/material (reused across rebuilds) or its shared SHADOW_TEX.
  if (_critShadows) _critShadows.dispose();
  _critShadows = null;
  wildlifeGroup.traverse(o => {
    // Skip sprite geometry (shared THREE internal) and the shared shadow geo.
    const kept = (x) => typeof figureKept === 'function' && figureKept(x);         // the next one like it wears them (07d-figures.js)
    if (o.geometry && !o.isSprite && o.geometry !== _CRIT_SHADOW_GEO && !kept(o.geometry)) o.geometry.dispose();
    const m = o.material;
    if (m) for (const mm of (Array.isArray(m) ? m : [m]))
      if (mm && mm !== _CRIT_SHADOW_MAT && !kept(mm)) {
        if (mm.map && mm.map !== SHADOW_TEX) mm.map.dispose();   // per-label canvas
        mm.dispose();
      }
  });
  wildlifeGroup = null; wildlifeCritters = [];
}

// A soft contact-shadow disc on the ground under a critter — grounds the
// hovering ones and helps you tell a low bee from a flower.
//
// All of them are one mesh (V4.92). An animal's own `shadow` is only where its
// disc lies, which whoever moves the animal writes; critShadowsNow puts the discs
// there, last thing before the frame is drawn (08-modes.js's loop).
let _CRIT_SHADOW_MAT = null, _CRIT_SHADOW_GEO = null, _critShadows = null;
function makeCritShadow(r) {
  const at = new THREE.Object3D();
  at.scale.set(r, 1, r);
  return at;
}
function critShadowsMade(n) {
  if (!SHADOW_TEX) SHADOW_TEX = makeShadowTexture();
  if (!_CRIT_SHADOW_MAT) _CRIT_SHADOW_MAT = new THREE.MeshBasicMaterial({
    map: SHADOW_TEX, transparent: true, depthWrite: false, color: 0x243018, opacity: 0.5 });
  if (!_CRIT_SHADOW_GEO) _CRIT_SHADOW_GEO = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
  _critShadows = new THREE.InstancedMesh(_CRIT_SHADOW_GEO, _CRIT_SHADOW_MAT, n);
  _critShadows.name = 'animal-shadows'; _critShadows.frustumCulled = false;
  _critShadows.renderOrder = -0.01;               // under a wing seen through, whichever is the nearer
  wildlifeGroup.add(_critShadows);
}
function critShadowsNow() {
  if (!_critShadows || !wildlifeGroup || !wildlifeGroup.visible) return;
  wildlifeCritters.forEach((c, i) => { c.shadow.updateMatrix(); _critShadows.setMatrixAt(i, c.shadow.matrix); });
  _critShadows.instanceMatrix.needsUpdate = true;
}

// ── Life size (V2.46) ────────────────────────────────────────────────────────
//
// Author's report: *"the relative size of the bees, butterflies, birds to the
// person that walks the scene is all wrong. The calligrapher bee seems to be
// the only one rendered smaller/more correctly."*
//
// It was not slightly wrong. Every builder above ends with a hand-chosen
// constant — `g.scale.setScalar(0.9 * (app.size || 1))` — picked by eye in
// V2.12, before there was any morphology to check it against. Measured:
//
//     bee        0.54 m drawn   vs 0.011 m real    27x
//     butterfly  0.83 m         vs 0.079 m          8x
//     bird       0.74 m         vs 0.225 m          6x
//     hoverfly   0.47 m         vs 0.015 m         39x
//
// A bee the size of a cat, beside a 1.75 m walker. There is morphology now —
// bee `body_length_mm`, lep wingspan, and since schema v63 bird `wingspan_mm` —
// so `src/scene_wildlife.py` sends `size: {m, true_m, axis, boost}` per creature
// and the viewer stops deciding how big an animal is (P9).
//
// **Measured, not assumed.** The model is scaled by its own bounding box along
// the named axis, so this is correct for the baked GLBs *and* the procedural
// fallbacks without a table of per-kind fudge factors — and it stays correct if
// somebody re-exports a model at a different size.
//
// ── V2.46c: `m` is the DRAWN size, and the viewer does not choose it ─────────
//
// V2.46 shipped a `Creatures:` multiplier — Life size / x3 / x6 / x12 — to make
// the small ones findable. It was the wrong shape for the problem:
//
//     *"I don't want the birds changing size to x3 or more, they look
//     ridiculous. The bugs are not visible unless x3... I don't know if we need
//     this size changing as a changeable drop down menu."*
//
// Correct on both counts. The thing needing help is not "creatures", it is
// creatures below a few centimetres, and a global knob cannot express that.
// Python now applies a soft **visibility floor** per animal
// (scene_wildlife.VISIBLE_FLOOR_M) — a bee comes up 3x, a goldfinch by 1% —
// and sends the result as `m`, with the honest measurement alongside as
// `true_m` for the label. There is nothing here to set, which is why the
// dropdown is gone rather than merely re-defaulted.

function _extentAlong(obj, axis) {
  const own = obj.userData.long;                 // an insect says its own, without its legs and feelers (21c-insectforms.js)
  if (own && own[axis] > 0) return own[axis] * obj.scale.x;
  obj.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(obj.userData.core || obj);
  if (box.isEmpty()) return 0;
  const s = box.getSize(new THREE.Vector3());
  return axis === 'x' ? s.x : (axis === 'y' ? s.y : s.z);
}

// ── Whose eyes are you looking through? (V2.46d) ────────────────────────────
//
// The visibility floor is a statement about a HUMAN's view: at two to four
// metres a 11 mm bee is a speck, so it gets drawn at 34 mm. In bee mode that
// premise is gone — you are an insect among insects, at insect distances — and
// the floor becomes actively wrong:
//
//     *"I should be the same size as the other bugs but they are still small
//     compared to me as a bee."*
//
// With the floor on, every other insect is drawn about three times its real
// size while your own body is drawn at exactly its real size, so nothing in the
// scene is comparable to you. Off, a bee you fly up to is the size you are.
let CRITTER_LIFE_SIZE = false;

function setCritterLifeSize(on) {
  const want = !!on;
  if (want === CRITTER_LIFE_SIZE) return;
  CRITTER_LIFE_SIZE = want;
  rebuildWildlife();
  if (wildLabelsOn) { buildWildLabels(); updateRoster(); }
}

// ── From afar, and from close by (V5.31, F571) ──────────────────────────────
//
// The floor was the same from everywhere, and since V5.30 insects sit on the flowers: from
// close by a bee was as large as a violet. The owner, 1 January 2027: "Shrink them up
// close". So Python sends a second size, `near_m`: an insect's own, and about a centimetre
// where it is smaller than that. From three metres off it is drawn as it was, from half a
// metre in as `near_m` says, and between the two by the same share for each step of the way.
// (So whoever comes nearer never sees one grow smaller in the picture: a gall wasp, which
// comes down the most, goes from 10 dots to 16 on the way, a bumble bee from 11 to 29.)
const CRITTER_COMES = { from: 3, to: 0.5 };      // m from the eye

// How large an animal of `size` is drawn from `far` metres off. Pure, for the test.
function critterSizeAt(size, far) {
  if (CRITTER_LIFE_SIZE && size.true_m > 0) return size.true_m;
  const near = size.near_m, { from, to } = CRITTER_COMES;
  if (!(near > 0 && near < size.m) || far >= from) return size.m;
  return near * Math.pow(size.m / near, Math.log(Math.max(far, to) / to) / Math.log(from / to));
}

// `obj`, as it was built, made as long as its animal is drawn from afar.
function scaleCritterToLife(obj, size) {
  if (!obj || !size || !(size.m > 0)) return;
  const have = _extentAlong(obj, size.axis || 'z');
  if (!(have > 1e-6)) return;                    // no geometry to measure
  obj.userData.lifeSize = size;
  obj.userData.metre = obj.scale.clone().divideScalar(have);       // its scale, if it were a metre long
  critterSeenFrom(obj, Infinity);
}

// … and now it is seen from there. (One that is being caught is on its way into the net: 17-anim.js.)
function critterSeenFrom(obj, far) {
  const u = obj.userData, size = u.lifeSize;
  if (!size || u.caught) return;
  const now = critterSizeAt(size, far);
  if (now !== u.drawn) obj.scale.copy(u.metre).multiplyScalar(u.drawn = now);
}

// How big this creature is drawn now, in metres — the number the label, the
// threads and its feet on the flower all key off. Zero for a creature from an
// older scene with no size block, which every caller treats as "leave it".
function drawnSizeOf(obj) {
  return (obj && obj.userData && obj.userData.drawn) || 0;
}

// One line about how big it really is, for the hover tip and the dossier.
// Mirrors src/scene_wildlife.size_sentence — an animal shown larger than life
// has to say so, or the app teaches that a leafcutter bee is walnut-sized.
// `drawn`: how large it is drawn where somebody asks; without it, as from afar.
function _sizeLine(size, drawn) {
  if (!size) return '';
  const trueM = Number(size.true_m || size.m || 0);
  if (!(trueM > 0)) return '';
  let measure = trueM < 0.1 ? Math.round(trueM * 1000) + ' mm'
                            : Math.round(trueM * 100) + ' cm';
  if (size.about) measure = 'about ' + measure;           // its genus's typical length, nobody's measurement of it (V5.30)
  if (size.what) measure = size.what + ' ' + measure;     // "wingspan 198 cm"
  const boost = drawn > 0 ? drawn / trueM : Number(size.boost || 1);
  if (boost < 1.15) return measure + ', shown life size';
  // Under 2× a whole number reads "shown 1× life size" (V3.94): one decimal.
  const times = boost < 2 ? (Math.round(boost * 10) / 10).toFixed(1)
                          : String(Math.round(boost));
  return measure + ', shown ' + times + '× life size so you can see it';
}

// All that decides how the animal of `spec` looks, and so which of those that were made before it is a copy of.
// (How large it is drawn is not in it since V5.38: a copy is given the size of its own animal. So whoever goes into
// Fly, where every one is as large as it is, has none of them made again.)
const _critApp = (spec) => spec.app || { kind: spec.kind };
function _critKey(spec) {
  const f = spec.flight, size = spec.size;
  return JSON.stringify([spec.kind, _critApp(spec), !!size && size.m > 0 && (size.axis || 'z'), f && [f.hz, f.render], !!sceneNight,
    typeof MODEL_STATE !== 'undefined' && MODEL_STATE]);
}
function critterMade(spec) { return figureHas(_critKey(spec)); }          // whether setting it down is no more than a copy
// The animal of `spec` as it looks, finished, with nothing said of where it is or what
// it does: a copy of one that was made before (07d-figures.js, V4.95), or made now. All
// that decides its looks is in `_critKey`; whatever else ever does belongs there too.
function critterFigure(spec) {
  const app = _critApp(spec), f = spec.flight, key = _critKey(spec);
  const like = typeof figureLike === 'function' ? figureLike(key) : null;
  if (like) {                                    // (measured when the first was built, in its pieces: joined, its box is another)
    if (like.userData.metre) { like.userData.lifeSize = spec.size; critterSeenFrom(like, Infinity); }
    return like;
  }
  // `typeof`-guarded: 21-critters.js loads after this chunk. This runs from
  // permaSetWildlife, long after load, so the guard is belt-and-braces — but
  // the 19-roster.js regression is what belt-and-braces is for.
  const F = (typeof _CRITTER_FACTORY !== 'undefined') ? _CRITTER_FACTORY : {};
  const make = F[spec.kind] || F[app.kind];
  // A bat or a mouse is its baked model first (09-models.js), and the one in code where that is not
  // there. An insect and a bird have no baked one: they are built (21b-insects.js, V5.30; 21k-birds.js, V5.38).
  const obj = (window.glbCritter && window.glbCritter(spec.kind, app)) || (make && make(app));
  if (!obj) return null;
  // Life size, before anything measures or positions it (V2.46).
  scaleCritterToLife(obj, spec.size);
  if (app.perch_pitch != null) obj.userData.perchPitch = app.perch_pitch;
  // Yaw, then pitch about the bird's OWN wing axis. The default order pitched
  // about the world's x, so a bird that turned to look around rolled over
  // instead of sitting up; at a hawk's 1.0 rad that is a bird on its side.
  obj.rotation.order = 'YXZ';
  // At night, lift each critter's self-illumination so the moths & bats read
  // against the dark instead of disappearing.
  if (sceneNight) obj.traverse(o => {
    const m = o.material;                        // (an insect's are every insect's, and lit for the night as it is built)
    if (m && m.emissive && !m.userData.kept) m.emissiveIntensity = Math.min(1.5, (m.emissiveIntensity || 0.5) * 2.4);
  });
  // How its wings beat, and a blur for those that nobody sees (18-flight.js).
  if (typeof figureFlies === 'function') figureFlies(obj, f);
  // One drawing between two joints (07d-figures.js, V4.92), now that it is coloured, sized and lit for the night.
  if (typeof figureJoined === 'function') figureJoined(obj, [...(obj.userData.wings || []).map((w) => w.pivot), ...(obj.userData.folds || []), ...(obj.userData.air || [])]);
  if (typeof figureMade === 'function') figureMade(key, obj);
  return obj;
}

// How far over the ground an animal is put. `??`: a bird's feet ARE at 0 (V2.97), and a goose's on a pond are under
// it (V5.38: kept at 0 it floated 7 cm too high). Nothing goes about under the snow (V4.83).
function _putAt(x, y, h) {
  const snow = typeof snowTopAt === 'function' ? snowTopAt(x, y) : 0;
  return snow > 0 ? Math.max(h ?? 0.3, snow) : h ?? 0.3;
}

function rebuildWildlife() {
  disposeWildlife();
  if (!WILDLIFE.length) return;
  wildlifeGroup = new THREE.Group();
  for (const spec of WILDLIFE) {
    const app = _critApp(spec);
    let obj;
    try { obj = critterFigure(spec); }
    catch (e) { continue; }
    if (!obj) continue;
    const gy = terrainHeightAt(spec.x, spec.y, lastTerrain);
    const anchor = new THREE.Vector3(spec.x, gy, -spec.y);
    obj.position.set(anchor.x, gy + _putAt(spec.x, spec.y, spec.h), anchor.z);
    // Backref so hover can name the creature + the plant it's using.
    obj.userData.critterInfo = { name: spec.name || '', on: spec.on || '',
                                 rel: spec.rel || '', kind: spec.kind,
                                 onId: spec.on_id,
                                 // Its round (V4.10, F323): each route point's
                                 // plant {id, name, rel}, or null (the sky, the
                                 // water). 10c-rounds.js lists it on the card
                                 // and 10-inspect.js draws the threads from it.
                                 stops: Array.isArray(spec.stops) ? spec.stops : [],
                                 // How this species flies (V2.36) — see
                                 // _FLIGHT_STYLE. The key matches the column
                                 // name (lepidoptera_attributes.flight_style)
                                 // so there is nothing to rename in between.
                                 // Empty falls back to 'fluttery', the old
                                 // behaviour, which is what an undescribed
                                 // species gets.
                                 flight: (app && app.flight_style) || '',
                                 rest: (app && app.resting_posture) || '',
                                 // How big it really is, and whether the screen
                                 // is exaggerating (V2.46c). This is what the
                                 // removed Creatures: dropdown was actually
                                 // for — except it names the animal, the real
                                 // measurement and the exact factor, only when
                                 // there is one (P5 + P9). Read when it is
                                 // asked for: an insect is not as large from
                                 // near as from afar (V5.31).
                                 get size() { return _sizeLine(spec.size, drawnSizeOf(obj)); } };
    const flier = obj.userData.anim === 'flier' || obj.userData.anim === 'hover';
    // The contact shadow follows the animal's real size too — a half-metre
    // smudge under an 11 mm bee is the same mistake in a second place, and it
    // was doing most of the work of making the insects look enormous.
    const drawn = drawnSizeOf(obj);
    const shadow = makeCritShadow(drawn > 0
      ? Math.max(0.05, Math.min(flier ? 0.5 : 0.4, drawn * 2.2))
      : (flier ? 0.5 : 0.4));
    shadow.position.set(anchor.x, gy + 0.02 + _putAt(spec.x, spec.y, 0), anchor.z);
    // Route: the plants this species uses, as world targets (x, ground+perchH, z).
    // The animal travels between them (V2.13) instead of orbiting one plant.
    const route = (spec.route && spec.route.length ? spec.route
                   : [[spec.x, spec.y, spec.h ?? 0.3]]).map(w => {
      const at = new THREE.Vector3(w[0], 0, -w[1]);
      if (obj.userData.anim === 'walk' || obj.userData.anim === 'ground') resolveCritterCollision(at, 0.25);      // beside its plant, and not in the garage (V5.30)
      at.y = terrainHeightAt(at.x, -at.z, lastTerrain) + _putAt(at.x, -at.z, w[2]);
      return at;
    });
    if (obj.userData.anim === 'walk' || obj.userData.anim === 'ground') obj.position.copy(route[0]);
    wildlifeCritters.push({
      obj, shadow, anchor, h: spec.h ?? 0.3, seed: (spec.seed || 0) % 1000,
      anim: obj.userData.anim, route, ri: 0, dwell: 0,
      pos: obj.position.clone(),
      // Collision radius (V2.46). Half the animal, floored — a bee is 11 mm and
      // a sub-centimetre radius makes the obstacle test worthless numerically
      // without making it visibly wrong.
      bodyR: Math.max(0.04, drawn * (obj.userData.anim === 'walk' ? 0.2 : 0.5)),
      speed: (0.7 + ((spec.seed || 0) % 50) / 45),   // m/s scale per animal
      wanderPh: ((spec.seed || 0) % 628) / 100,
      form: (app && app.form) || '',                 // an insect's body (21c-insectforms.js), which says how it feeds
      afloat: !(spec.stops || []).some(Boolean),     // a walker whose stops are no plants is a duck on its pond (src/bird_body_plan.py)
    });
    // Real wingbeat physics for this species (V2.45, 18-flight.js). Guarded
    // with `typeof` because that chunk loads after this one; without it the
    // authored constants stay in place and the viewer behaves as before.
    if (typeof initFlight === 'function') {
      initFlight(wildlifeCritters[wildlifeCritters.length - 1], spec.flight);
    }
    wildlifeGroup.add(obj);
  }
  if (typeof figuresTrim === 'function') figuresTrim(FIGURES.most);
  critShadowsMade(wildlifeCritters.length); critShadowsNow();
  // V2.46c (F110): the other animals stay visible in bee mode. This was
  // `!beeMode` — right when the ambient creatures were cat-sized and would have
  // filled a bee's view; wrong now that they are honest, because sharing a
  // flower patch with other pollinators is the point of being down there.
  wildlifeGroup.visible = true;
  scene.add(wildlifeGroup);
}

// Per-taxon travel speed (m/s) + dwell (s) when it reaches a plant. (How long an insect stays: GOES, 21h-goings.js.)
const _WILD_MOVE = {
  flier:  { spd: 1.6, dwell: 1.6, bob: 0.05 },   // bats, and how fast an insect flies
  hover:  { spd: 1.2, dwell: 1.1, bob: 0.06 },   // hummingbird/dragonfly darts
  // V2.45b: 4.5 m/s crossed a 20 m yard in under three seconds, and with
  // the old exponential ease most of that happened in the first half
  // second. Halved so a bird can actually be watched.
  perch:  { spd: 2.2, dwell: 3.2, bob: 0.02 },   // birds: fly, then a long sit (`bob`: how far its twig dips as it lands)
  ground: { spd: 2.2, dwell: 1.4, bob: 0.0 },    // mammals: scurry then freeze
  // V2.97 (F174): a grouse, a crane or a goose walks, a duck swims (the same
  // motion at the waterline), and a hawk with no tree circles without landing,
  // one turn of a 8-18 m circle in 10-30 s rather than a frantic 6.
  walk:   { spd: 0.45, dwell: 5.0, bob: 0.0 },
  soar:   { spd: 3.0, dwell: 0, bob: 0.0 },
};
const _WV = new THREE.Vector3();

// Yaw that points a critter's NOSE along (dx, dz).
//
// Every critter model in this app faces -Z: the procedural builders put the
// beak/nose/head at negative z and the tail/abdomen at positive z, and the
// baked GLBs follow the same rule (assetlib/fauna.py: "forward = +Y in Blender
// = -Z in the viewer"). A three.js Y-rotation of θ sends local (0,0,-1) to
// (-sinθ, -cosθ), so the yaw that lands it on (dx, dz) is atan2(-dx, -dz).
//
// This used to be atan2(dx, dz) — which orients +Z, i.e. the TAIL, along the
// travel vector, so every bee, bird, butterfly and hare in the preview flew
// exactly backwards. It is one sign, invisible in a still frame and obvious the
// moment anything moves; a user's eye caught it, no test did. Both call sites
// go through here now so they cannot drift apart again (the spotlight bee had
// its own third variant, atan2(dx, -dz), which mirrored the heading instead).
function critterHeading(dx, dz) {
  return Math.atan2(-dx, -dz);
}

// ── A flying bird is not a perched bird moved sideways (V2.46d) ─────────────
//
//     *"The birds do not look real when they fly. They look like a perched
//     bird. Are we basing their flight path on anything because the bobbing up
//     and down in the air also looks rather unrealistic."*
//
// Two answers. **Yes**, the path is based on something: bounding flight — a
// burst of beats, then wings folded and a genuinely ballistic drop, with the
// dip derived from the pause by s = ¼gt² (src/flight_model.py). For a chickadee
// that is a ~21 cm rise and fall, which is what a small passerine actually
// does.
//
// **But nothing was pitching the bird.** `o.rotation.x` was never touched, so a
// perched pose — nose up, tail down — translated through the air and rose and
// fell inside it like a lift. The bobbing looked wrong because the body was not
// answering to it: a real bird's nose drops as it falls and lifts as it climbs,
// and that attitude is most of what "flying" looks like at a distance.
//
// The pitch is MEASURED off the animal's own motion (vertical speed against
// horizontal) rather than tuned, so it cannot disagree with the physics driving
// the bounce — and it stays right if the bout numbers ever change.
const _PERCH_PITCH = 0.45;         // nose-up, the way a passerine sits on a twig
const _MAX_DIVE = 0.55;            // rad; a songbird does not stoop like a falcon

// Long wings cannot stay spread on a perch (V2.97): what is only there at rest (`folds`: a bird's
// whole shut body, V5.38) shows then, and its beating pair and what is only there in the air, then.
function _wingState(o, flying) {
  const f = o.userData.folds;
  if (!f || o.userData._flying === flying) return;
  o.userData._flying = flying;
  for (const w of o.userData.wings || []) w.pivot.visible = flying || !!o.userData.pose;   // (a butterfly's are held, not folded away: 21f-scalewings.js)
  for (const n of o.userData.air || []) n.visible = flying;      // an insect's legs, drawn up and trailing
  for (const n of f) n.visible = !flying;
}

function _birdAttitude(c, o, flying, dt) {
  // A hawk or owl sits upright (app.perch_pitch, V2.97); a songbird at 0.45.
  let want = o.userData.perchPitch != null ? o.userData.perchPitch : _PERCH_PITCH;
  if (flying) {
    const vy = c._prevY == null ? 0 : (o.position.y - c._prevY) / Math.max(1e-4, dt);
    const vh = Math.max(0.2, c._vh || 1.0);
    want = Math.max(-_MAX_DIVE, Math.min(_MAX_DIVE, Math.atan2(vy, vh)));
  }
  c._prevY = o.position.y;
  // Ease, so a bird leaving a perch tips forward over a few frames instead of
  // snapping flat, and flares nose-up as it settles.
  const k = Math.min(1, dt * 6);
  c._pitch = (c._pitch == null ? want : c._pitch + (want - c._pitch) * k);
  o.rotation.x = c._pitch;
}

// Always-on name label: small, constant on-screen size, and only for
// creatures within ~13 m (the roster is the full list) so distant labels
// don't pile up. Fades out with distance.
function _labelNow(c) {
  if (!c.label) return;
  const o = c.obj, d = camera.position.distanceTo(o.position);
  // V3.39: only the ones the open card is about, or the nearest few
  // (25-cards.js, loaded after the loop starts, hence the guard).
  c.label.visible = d <= 13 && !(typeof labelWanted === 'function' && !labelWanted(o.userData.critterInfo, d));
  if (!c.label.visible) return;
  const hh = 0.02 * Math.max(1.5, d);
  c.label.scale.set((c.label.userData.aspect || 4) * hh, hh, 1);
  // Sit the label just clear of the animal, not 28 cm over a bee's head
  // pointing at empty air (V2.46).
  const _d = drawnSizeOf(o);
  const clear = _d ? Math.max(0.05, Math.min(0.28, _d * 1.2)) : 0.28;
  c.label.position.set(o.position.x, o.position.y + clear + hh * 0.7, o.position.z);
  c.label.material.opacity = Math.max(0.25, Math.min(0.95, (13 - d) / 6));
}

// How much of its rise and fall a bird shows, `flown` metres from the perch it left and with `toGo` to the next: none at either
// end, all of it between. It was at the top of a beat as it left and let go of it as it landed, a metre in one frame (V5.33).
function boundRoom(flown, toGo) {
  const x = Math.max(0, Math.min(1, flown / 1.5, (toGo - 0.25) / 1.5));      // (0.25: where it has arrived)
  return x * x * (3 - 2 * x);
}
// How high the ground is there, and the snow on it. An animal and its shadow ask as they go: on a lot that slopes it is not
// what it was where the animal was first put, which is what birds, bats and mice went by until V5.33.
const _goesGround = (x, z) => terrainHeightAt(x, -z, lastTerrain) + (typeof snowTopAt === 'function' ? snowTopAt(x, -z) : 0);
// Where the feet of one that walks are: on the ground under it, and up on to a raised bed, or down from one, in a hop. It
// begins that a moment before the edge, and stands there until it is up, if the bed is right before it as it sets off. Until
// V5.33 it went straight from the height of one plant to that of the next, through whatever ground there was between them.
function _footing(c, to, pace, dt) {
  const p = c.obj.position, x = to.x - p.x, z = to.z - p.z, far = Math.hypot(x, z) || 1, here = _goesGround(p.x, p.z), ahead = 0.1 + 0.25 * pace;
  let edge = here, next = here;
  if (c.dwell <= 0) for (let m = 0.03; m <= ahead; m += Math.max(0.03, ahead / 8)) {
    const k = Math.min(1, m / far);
    next = Math.max(next, _goesGround(p.x + x * k, p.z + z * k));
    if (m <= 0.07) edge = next;
  }
  const up = next > here + 0.15 ? next : here;
  c.foot = c.foot === undefined ? up : c.foot + Math.max(-4 * dt, Math.min(4 * dt, up - c.foot));
  c.waits = edge > c.foot + 0.1;
  return c.foot;
}

function animateWildlife(tRaw) {
  // Advance the clock BEFORE the visibility check, not after. Anything drawn
  // outside `wildlifeGroup` that reads the same clock (V2.12's spotlight
  // creature did, until V4.06) would otherwise freeze its wings in a mode
  // where nothing is paused.
  const dt = _wildDt(tRaw);
  const t = _wildClock;    // creature-time; the whole body below is unchanged
  updateWildSpeedChip();   // diffs before touching the DOM; also hides the chip
  if (!wildlifeGroup || !wildlifeGroup.visible) return;
  if (typeof seatsAfresh === 'function') seatsAfresh();
  for (const c of wildlifeCritters) {
    const o = c.obj, ph = c.wanderPh, mv = _WILD_MOVE[c.anim] || _WILD_MOVE.flier;
    if (INSECT_KINDS.has(o.userData.critterInfo.kind)) {       // on its flowers, and from one to the next (21h-goings.js, V5.30)
      if (typeof insectGoes === 'function') insectGoes(c, dt, t);
      _labelNow(c);
      continue;
    }
    const single = c.route.length < 2, stop = c.route[c.ri];
    const tgt = c.dwell > 0 || typeof critterAim !== 'function' ? stop : critterAim(c, stop, dt);     // … or a corner it goes round first (18b-ways.js)
    if (!tgt) { c.ri = (c.ri + 1) % c.route.length; continue; }
    if (c.dwell > 0) {
      c.dwell -= dt;                              // resting at / on a plant
      c.pos.y += (stop.y - c.pos.y) * Math.min(1, dt * 4);
      if (c.dwell <= 0) { if (single) c.dwell = mv.dwell; else c.ri = (c.ri + 1) % c.route.length; }      // (who has one perch has nowhere to fly: V5.33)
    } else {
      _WV.subVectors(tgt, c.pos); _WV.y = 0;
      const flat = _WV.length();
      if (flat < 0.25 && tgt === stop) {          // arrived → dwell
        if (c.anim === 'soar') c.ri = (c.ri + 1) % c.route.length;
        else { c.dwell = mv.dwell * (0.6 + (c.seed % 40) / 50); c.flown = 0; }
      } else if (c.anim === 'perch' || c.anim === 'soar') {
        // Birds fly between perches: a direct flight, then a long sit.
        //
        // V2.45b — CONSTANT SPEED, not a lerp. `c.pos.lerp(tgt, dt * 3.0)` is
        // an exponential ease: it launches the bird at enormous speed and
        // decelerates into the perch. Nothing alive moves like that, and it is
        // the other half of the author's report — *"the birds move too fast for
        // me to see what they are doing"* and *"their flight still does not
        // resemble a natural flight for a bird"*. A real bird holds a roughly
        // steady airspeed and stops by braking at the end.
        //
        // The speed is also halved (see _WILD_MOVE.perch): a chickadee really
        // does cross ten metres in about a second, but a yard is only twenty
        // metres wide and a creature that is gone before you can look at it
        // teaches nothing (P5). This is a deliberate legibility choice, not a
        // claim about airspeed — unlike the wingbeat, which stays exact.
        const step = Math.min(flat, mv.spd * c.speed * dt);
        _WV.multiplyScalar(1 / (flat || 1));
        c.pos.addScaledVector(_WV, step); c.flown = (c.flown || 0) + step;
        c.pos.y += (tgt.y - c.pos.y) * Math.min(1, dt * 2.2);
        c._vh = mv.spd * c.speed;        // what _birdAttitude pitches against
        // Not through the house (V2.46). Resolved on the PATH, not on the drawn
        // position, or the bird would keep pushing into the wall and be shoved
        // back out every frame — a jitter instead of a detour.
        if (typeof resolveCritterCollision === 'function')
          resolveCritterCollision(c.pos, c.bodyR, tgt);
        o.position.copy(c.pos);
        // Face the way it is going. Every other travel branch does this; this
        // one never did, so a bird crossed the yard sideways — a gap the V2.29
        // heading fix left because it only touched the generic branch.
        o.rotation.y = critterHeading(tgt.x - c.pos.x, tgt.z - c.pos.z);
      } else {
        _WV.multiplyScalar(1 / (flat || 1));
        c.pos.addScaledVector(_WV, c.waits ? 0 : Math.min(flat, mv.spd * c.speed * dt));
        // Climb or descend toward the waypoint's own height. Without this a
        // flier keeps the altitude it SPAWNED at for the whole cruise (the
        // horizontal step above deliberately zeroes _WV.y).
        c.pos.y += (tgt.y - c.pos.y) * Math.min(1, dt * 1.6);
        if (typeof resolveCritterCollision === 'function')
          resolveCritterCollision(c.pos, c.bodyR, tgt);
        o.position.copy(c.pos);
        o.rotation.y = critterHeading(_WV.x, _WV.z);
      }
    }
    // Height + local idle motion by kind.
    if (c.anim === 'flier' || c.anim === 'hover') {
      _wingState(o, true);                        // a hovering hummingbird's wings
      const wob = single ? 0.18 : 0.0;            // lone fliers wander in place
      o.position.x = c.pos.x + Math.sin(t * 0.0016 + ph) * wob;
      o.position.z = c.pos.z + Math.cos(t * 0.0019 + ph) * wob;
      o.position.y = c.pos.y + Math.sin(t * 0.005 + ph) * mv.bob;
      // The bout envelope: full amplitude through the burst, and through the
      // glide the wings go STILL in a shallow V (V2.46 — they used to keep
      // trembling at 22%).
      flapWings(o, t, typeof beatGain === 'function' ? beatGain(c, t) : 1, ph, true);
      // ...and the body answers to it: it sinks between bursts.
      if (typeof boundOffset === 'function') o.position.y += boundOffset(c, t);
      if (c.shadow) c.shadow.position.set(o.position.x, _goesGround(o.position.x, o.position.z) + 0.02, o.position.z);
    } else if (c.anim === 'perch' || c.anim === 'soar') {
      const flying = c.anim === 'soar' || c.dwell <= 0;
      _wingState(o, flying);
      // **The height came from the DESTINATION, not from the flight** (V2.46d).
      // The travel branch above climbs `c.pos.y` toward the next perch, and
      // this line then threw that away and used `tgt.y` — so a bird was drawn
      // at its destination's height for the whole crossing, whatever its own
      // path was doing. In the air the bound offset below is the vertical motion.
      //
      // At rest it has a twig of its own under it, which goes where it goes (V5.38). So it sits the way it came and does not
      // look about by turning round, the twig with it: the twig dips as it lands, springs, and comes to rest but for a breath.
      if (flying) c.sat = null;
      else if (!c.sat) c.sat = { at: t, yaw: c.yaw === undefined ? ph : c.yaw };
      const sits = flying ? 0 : Math.max(0, t - c.sat.at) / 1000;
      o.position.y = c.pos.y - Math.sin(sits * 10) * mv.bob * (0.1 + 0.9 * Math.exp(-1.8 * sits));
      if (!flying) o.rotation.y = c.sat.yaw + Math.sin(t * 0.0009 + ph) * 0.06;
      // Wings BEAT in flight and fold on the perch. This branch never called
      // flapWings at all, so every bird in the app sat with its wings locked in
      // the authored rest pose — sticking straight out sideways — and crossed
      // the yard without moving them, while every insect flapped. One of the
      // two independent reasons; the other was an amplitude of zero.
      // A BOUNDING bird folds its wings between bursts; a soaring or
      // flap-gliding one holds them out and rides (V2.46). `extended` picks
      // which pose the pause settles into — perched is always folded.
      flapWings(o, t, c.dwell > 0 ? 0
                : (typeof beatGain === 'function' ? beatGain(c, t) : 1), ph,
                c.dwell <= 0 && !!(c.flight && c.flight.style !== 'bounding'));
      // THE ZIPLINE FIX (V2.45). The horizontal path is still the lerp above,
      // but the height now comes from the wingbeat: a bounding bird climbs on
      // the burst and drops ballistically while its wings are folded. Nothing
      // else in this function made the body answer to the wings at all, which
      // is why a chickadee crossed the yard like a cable car.
      if (flying && typeof boundOffset === 'function') {
        o.position.y += boundOffset(c, t) * (c.anim === 'soar' ? 1 : boundRoom(c.flown || 0, Math.hypot(stop.x - c.pos.x, stop.z - c.pos.z)));
      }
      _birdAttitude(c, o, flying, dt);
      if (c.shadow) c.shadow.position.set(o.position.x, _goesGround(o.position.x, o.position.z) + 0.02, o.position.z);
    } else if (c.anim === 'walk') {
      o.position.y = c.afloat ? c.pos.y : _footing(c, tgt, mv.spd * c.speed, dt);      // on the water of its pond, or on the ground it walks over
      o.rotation.x = 0;
      _wingState(o, false);
      if (!c.afloat && typeof birdSteps === 'function') birdSteps(o, dt);
      if (c.shadow) c.shadow.position.set(o.position.x, _goesGround(o.position.x, o.position.z) + 0.02, o.position.z);
    } else if (c.anim === 'ground') {
      const hop = c.dwell > 0 ? 0 : Math.abs(Math.sin(t * 0.02 + ph)) * 0.06;
      o.position.y = _footing(c, tgt, mv.spd * c.speed, dt) + 0.02 + hop;
      if (c.shadow) c.shadow.position.set(o.position.x, _goesGround(o.position.x, o.position.z) + 0.02, o.position.z);
    }
    // It turns round, and does not snap (V5.30): at the corner of a house, as it comes down, as it is off again.
    if (c.yaw !== undefined) { const d = o.rotation.y - c.yaw; o.rotation.y = c.yaw + Math.atan2(Math.sin(d), Math.cos(d)) * Math.min(1, 7 * dt); }
    c.yaw = o.rotation.y;
    _labelNow(c);
  }
  // Of the labels wanted, the nearest of each name, none overlapping (F314).
  if (wildLabelsOn && typeof declutterWildLabels === 'function') declutterWildLabels(wildlifeCritters);
}
// ── The creature clock (F121, V2.54) ────────────────────────────────────────
//
// Design principle P5 (perception is constructed, not received) — see
// docs/DESIGN_PHILOSOPHY.md. A chickadee that crosses the yard before you can
// focus on it teaches nothing, however exact its wingbeat is. Being able to
// stop one and look at it is the whole point of drawing them.
//
// `animateWildlife` runs on TWO clocks, and only one of them is obvious:
//
//   dt          → travel and the dwell countdown (position integration)
//   absolute t  → the WINGBEAT (flapWings), the wander wobble, the bob, the
//                 look-around, the hop, boundOffset and beatGain
//
// So scaling `dt` alone — the intuitive way to slow the animals down — gives
// you a bird hovering motionless in mid-air with its wings beating at full
// speed. Both clocks have to move together or "pause" is a physics glitch.
//
// Hence a wildlife-LOCAL clock, advanced here in creature-time and read by
// `animateWildlife` in place of the raw frame timestamp. Every `t` expression
// in the body then keeps working untouched, and one multiplier controls
// travel, wings, bob and hop coherently.
//
// `_wildSpeed = 0` is the pause: there is no separate paused flag, because two
// pieces of state that must agree are two pieces of state that can disagree.
let _wildPrevT = 0;
let _wildClock = 0;        // milliseconds of creature-time — the unit `t` is in
let _wildSpeed = 1;        // 0 = paused; 0.25 / 0.5 = slow motion
function _wildDt(t) {
  // The 0.05 clamp predates this and is load-bearing twice over: it stops a
  // frame hitch teleporting a creature, and it means RESUMING FROM A PAUSE
  // cannot jump either, however long the pause was — the first frame after it
  // advances at most 50 ms like any other stall.
  // Nor does it ever run backwards (V5.30): what flies keeps its speed from one
  // frame to the next, and seconds of minus seven made that no number for good.
  const raw = _wildPrevT ? Math.max(0, Math.min(0.05, (t - _wildPrevT) / 1000)) : 0.016;
  _wildPrevT = t;
  const dt = raw * _wildSpeed;
  _wildClock += dt * 1000;
  return dt;
}

// Current speed, for the HUD chip that has to show it.
function wildlifeSpeed() { return _wildSpeed; }
function setWildlifeSpeed(mult) {
  const m = Number(mult);
  _wildSpeed = (isFinite(m) && m >= 0) ? m : 1;
  if (_wildSpeed > 0) _wildLastSpeed = _wildSpeed;   // what the spacebar restores
  updateWildSpeedChip();
}

// ── The speed chip ──────────────────────────────────────────────────────────
//
// Deliberately NOT an eleventh button on the 3D window's toolbar, which is
// already eight buttons, three sliders and two combos over two rows — the
// literal F89 complaint. It lives beside the creatures it controls, appears
// only when there are creatures, and drives a plain JS function rather than a
// window.perma* hook, so it costs the Python bridge nothing.
const _WILD_SPEEDS = [[0, '❚❚', 'Paused'], [0.25, '¼×', 'Quarter speed'],
                      [0.5, '½×', 'Half speed'], [1, '1×', 'Normal speed']];
let _wildLastSpeed = 1;      // the step the spacebar toggles back to
let _chipEl = null, _chipShown = null, _chipSpeed = null;

function _buildWildSpeedChip(el) {
  const lbl = document.createElement('span');
  lbl.className = 'lbl'; lbl.textContent = 'Creatures';
  el.appendChild(lbl);
  for (const [mult, face, title] of _WILD_SPEEDS) {
    const b = document.createElement('button');
    b.textContent = face; b.title = title; b.dataset.mult = String(mult);
    b.addEventListener('click', () => setWildlifeSpeed(mult));
    el.appendChild(b);
  }
}

// Only while animals are the subject (27-views.js, V3.44): it sat over every
// picture. It also stays for as long as they are slowed or paused, whatever
// the subject, and the Space key follows the same rule: a scene frozen with
// nothing on screen saying so reads as a hang.
function _speedBarWanted() {
  return !!(wildlifeGroup && wildlifeGroup.visible && wildlifeCritters.length
    && (_wildSpeed !== 1 || typeof animalsAreSubject !== 'function'
        || animalsAreSubject()));
}

function updateWildSpeedChip() {
  const el = _chipEl || (_chipEl = document.getElementById('wild-speed'));
  if (!el) return;
  if (!el.childElementCount) _buildWildSpeedChip(el);
  // Called once a frame, so both halves diff before touching the DOM.
  const show = _speedBarWanted();
  if (show !== _chipShown) { el.classList.toggle('on', show); _chipShown = show; }
  if (_wildSpeed !== _chipSpeed) {
    _chipSpeed = _wildSpeed;
    for (const b of el.querySelectorAll('button'))
      b.classList.toggle('sel', Number(b.dataset.mult) === _wildSpeed);
  }
}

// Space is the universal pause key and it is ALREADY TAKEN: _BEE_MOVE_CODES in
// 06-fly.js binds it to "ascend" in bee mode. So it only means pause in the
// modes where you are watching rather than flying — the same mode discipline
// that file already sets. Without this guard, pausing would silently steal the
// bee's up key.
addEventListener('keydown', (e) => {
  if (e.code !== 'Space') return;
  if (typeof beeMode !== 'undefined' && beeMode) return;
  if (typeof walkMode !== 'undefined' && walkMode) return;
  if (!_speedBarWanted()) return;
  setWildlifeSpeed(_wildSpeed > 0 ? 0 : _wildLastSpeed);
  e.preventDefault();
});

// The insects, on or off (V5.22, F535; the ⚙ row's *Insects*). One switched
// off is not in WILDLIFE, so that the lists, the cards and the net say what the
// picture shows. The birds, the bats and the mice stay, and whoever you fly as.
const INSECT_KINDS = new Set(['bee', 'butterfly', 'moth', 'fly', 'wasp', 'beetle', 'bug', 'ant', 'grasshopper']);
const INSECTS_OFF = 'Insects are switched off: ⚙, then Insects.';
let insectsOn = true;
let _wildPlaced = [];                  // the animals of the scene, drawn or not
function wildlifeSeen(list) { return insectsOn ? list : list.filter((c) => !INSECT_KINDS.has(c.kind)); }
function _wildStands() {
  WILDLIFE = wildlifeSeen(_wildPlaced);
  if (typeof animalsWait === 'function' && animalsWait()) return;        // in the app's window, until the new ones among them are made (28p-animals.js)
  wildlifeStands();
}
function wildlifeStands() {
  rebuildWildlife();
  if (wildLabelsOn) { buildWildLabels(); updateRoster(); }
}
// At once, and never held for a scene that is on its way: that one comes with
// animals of its own.
window.permaSetInsects = function (on) {
  if (!!on === insectsOn) return;
  insectsOn = !!on;
  if (typeof holdPrograms === 'function') holdPrograms();
  _wildStands();
  if (typeof cardFollows === 'function') cardFollows();
  if (typeof renderGarden === 'function') renderGarden();
  if (typeof stayLively === 'function') stayLively();
};

window.permaSetWildlife = function (list, summary) {
  _wildPlaced = Array.isArray(list) ? list : [];
  // Optional {taxon: distinct-species-count} the design supports (from the
  // Habitat Value Score's fauna tally) — shown as the roster headline so the
  // ecological reach behind the score is legible right where you see them.
  WILD_SUMMARY = summary && typeof summary === 'object' ? summary : null;
  _wildStands();
};
let WILD_SUMMARY = null;

// The roster and the always-on labels are in
// 19-roster.js (split out at V2.46 when this file hit its ceiling). They are
// *presentation over* the wildlife; everything above is the wildlife itself.
// `wildLabelsOn` and `WILD_SUMMARY` stay declared here because this file
// writes them; 19-roster.js reads them and owns the drawing.
let wildLabelsOn = false;
