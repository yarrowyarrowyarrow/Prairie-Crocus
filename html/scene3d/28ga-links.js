// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── A scene's programs, asked for side by side (V4.86, F396) ────────────────
//
// Every way of drawing a surface is a program the graphics card's driver has to
// compile, and a yard needs some thirty to fifty of them. three.js asks for one,
// waits for it, draws with it, and asks for the next: on a computer with four
// cores three of them stand idle, and the window with them. The driver takes
// them all at once if it is only asked (KHR_parallel_shader_compile), and says
// when each is there.
//
// So once a scene is built, every program its next frame will use is asked for
// (startPrograms), those of its shadows too, and the frame is drawn when they
// have come. The picture that stands stays up meanwhile, and the page goes on
// answering.
//
// And some are asked for before there is anything to draw with them. What the
// photographs are taken with (askCameras) the first photograph needs there and
// then, so the app's page asks as it starts. What a plant is drawn with is asked
// for when the first of its kind is made (soonDrawn), and is linked while the
// rest are. Only where the driver works beside the page: elsewhere the page
// would stand for them all at the next thing it asks.
//
// What comes into a scene that already stands (a door's markers, a net) is asked
// for in the same way, and is not drawn until its own has come (newcomersWait).
//
// It cannot change a picture: these are the programs that the frame would have
// asked for, by three.js's own `compile`. One that is asked for wrongly is one
// too many; one that is missed is compiled in the frame, as it always was.

const LINKS = {
  wait: 30000,              // ms a frame waits for them at the most
  come: 4000,               // and what comes into a scene that stands, for its own (newcomersWait)
};
let _lnWanted = false;                   // a scene has been built, and no frame of it drawn
let _lnFrom = 0;                         // when its programs were asked for, while they are waited for
let _lnTarget = null, _lnDepth = null;   // what a shadow is drawn onto, and with, in name only
const _lnNowhere = () => {};

// What casts a shadow of what `walk` goes through, each as if it were made of what its
// shadow is drawn with (WebGLShadowMap's getDepthMaterial, which three.js keeps to itself).
function _lnCasters(walk, fn) {
  const turned = { [THREE.FrontSide]: THREE.BackSide, [THREE.BackSide]: THREE.FrontSide, [THREE.DoubleSide]: THREE.DoubleSide };
  walk((o) => {
    if (!o.castShadow || !(o.isMesh || o.isLine || o.isPoints) || !o.geometry) return;
    for (const m of [].concat(o.material || [])) {
      if (!m.visible) continue;
      const d = o.customDepthMaterial || _lnDepth;
      d.side = m.shadowSide !== null ? m.shadowSide : turned[m.side];
      d.alphaMap = m.alphaMap; d.map = m.map; d.wireframe = m.wireframe;
      d.alphaTest = m.alphaToCoverage === true ? 0.5 : m.alphaTest;
      fn(Object.create(o, { material: { value: d } }));
    }
  });
}

function _lnReady() {
  if (_lnTarget) return;
  _lnTarget = new THREE.WebGLRenderTarget(1, 1);
  _lnDepth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
}
// Ask for every program that what `walk` goes through will be drawn with and casts its shadow
// with, in the scene that stands, and wait for none of them. The number asked for.
function _lnAsk(walk) {
  const all = renderer.info.programs, had = all ? all.length : 0, keep = renderer.getRenderTarget();
  _lnReady();
  const seen = { traverse: walk, traverseVisible: _lnNowhere }, cast = { traverse: (fn) => _lnCasters(walk, fn), traverseVisible: _lnNowhere };
  // A shadow is drawn as in a scene with these lights and nothing else: no fog, no sky.
  const dark = { isScene: true, fog: null, environment: null, background: null, traverseVisible: (fn) => scene.traverseVisible(fn) };
  try {
    renderer.setRenderTarget(null);
    renderer.compile(seen, camera, scene);
    if (renderer.shadowMap.enabled && sun.castShadow) {
      renderer.setRenderTarget(_lnTarget);
      renderer.compile(cast, sun.shadow.camera, dark);
      _lnDepth.map = _lnDepth.alphaMap = null;
    }
  } finally {
    renderer.setRenderTarget(keep);
  }
  if (typeof holdPrograms === 'function') holdPrograms();
  return (renderer.info.programs || []).length - had;
}
// All that the next frame uses. (compile looks at what is hidden too: a model that is not near yet. What is in sight goes first.)
function startPrograms() {
  const n = _lnAsk((fn) => scene.traverseVisible(fn));
  _lnSoon = _lnSoon.filter((o) => !_lnOf(o.material));                   // (most are in it; what is only drawn near the eye is asked for after)
  return n;
}
function _lnOf(mat) { return renderer.properties.get(mat).currentProgram; }

// ── before there is anything to draw ────────────────────────────────────────
let _lnKnown = new WeakSet();            // the materials whose program has been asked for so
let _lnSoon = [], _lnTint = null, _lnCameras = {};
const _lnAny = {};
// A piece of something, standing for all: a program knows a shape's columns by name, not what
// is in them, but for how many numbers a colour is: a made plant's leaves have three, and the
// rest of it four (15id-handgeo.js).
function lnPiece(part) {
  const wide = part && part !== 'leaf' ? 4 : 3;
  if (_lnAny[wide]) return _lnAny[wide];
  const g = _lnAny[wide] = new THREE.BufferGeometry();
  for (const [name, n] of [['position', 3], ['normal', 3], ['color', wide], ['uv', 2]]) g.setAttribute(name, new THREE.BufferAttribute(new Float32Array(3 * n), n));
  return g;
}
function _lnMany(geo, mat, cut) {
  const mesh = instancedMesh(geo, 1, mat);
  mesh.instanceColor = _lnTint || (_lnTint = new THREE.InstancedBufferAttribute(new Float32Array(3), 3));
  if (cut) wearCut(mesh, cut);           // 22f-spraylook.js
  return mesh;
}
function _lnBeside() { return typeof renderer !== 'undefined' && !!renderer && renderer.extensions.has('KHR_parallel_shader_compile'); }
// `mat` will be drawn on `geo`, many times over: 28g-ahead.js, as each kind of thing is first made.
function soonDrawn(geo, mat, cut) {
  if (!mat || _lnKnown.has(mat) || !_lnBeside()) return;
  _lnKnown.add(mat);
  _lnSoon.push(_lnMany(geo, mat, cut));
}
// Asked for once a yard stands, and is seen: its own programs are linked before its plants'.
function askSoon() {
  if (!_lnSoon.length || !designGroup || _lnWanted || _lnFrom) return;
  const some = _lnSoon.splice(0);
  _lnAsk((fn) => some.forEach(fn));
}
// What the ground, the plants and the branch ends are photographed with (02g-ground.js,
// 15ia-handcards.js, 22f-spraylook.js), and halved (15ic-photograph.js): as `render` asks
// for them, each in a scene with no light in it, onto something that is not the screen.
function askCameras() {
  _lnKnown = new WeakSet(); _lnSoon = []; _lnFigures = false;
  if (!_lnBeside() || DETAIL.wanted === 0) return 0;
  const stage = new THREE.Scene(), keep = renderer.getRenderTarget(), had = (renderer.info.programs || []).length, half = _hdHalves().mat;
  _lnCameras = { ground: [_gdCameras().mat], sprig: [_spPhotoLeaf(), _spPhotoWood(), half], plant: HAND_PARTS.map((part) => _hdPhotoMaterial(part)) };
  for (const mat of [..._lnCameras.ground, ..._lnCameras.sprig, ...(typeof comeLooks === 'function' ? comeLooks() : [])]) stage.add(new THREE.Mesh(lnPiece(), mat));
  HAND_PARTS.forEach((part, i) => stage.add(_lnMany(lnPiece(part), _lnCameras.plant[i])));
  _lnCameras.plant.push(half);
  _lnReady();
  try {
    renderer.setRenderTarget(_lnTarget);
    renderer.compile(stage, new THREE.Camera());
  } finally {
    renderer.setRenderTarget(keep);
  }
  return renderer.info.programs.length - had;
}
// What comes with a door: the walker and the insect one flies as (07d-figures.js), with their shadows, their wings
// (21b-insects.js), a bird's feathers (21k-birds.js) and Fly's markers (06d-markers.js). While nobody waits for anything
// (28h-quick.js).
let _lnFigures = false;
function askFigures() {
  if (_lnFigures || !designGroup || _lnWanted || _lnFrom || !_lnBeside()) return;
  _lnFigures = true;
  const some = figureLooks().map((look) => Object.assign(new THREE.Mesh(lnPiece(), look), { castShadow: true }));
  for (const look of [...wingLooks(), ...birdLooks(), ...markerLooks(), ...(typeof softLooks === 'function' ? softLooks() : [])]) some.push(new THREE.Mesh(lnPiece(), look));
  _lnAsk((fn) => some.forEach(fn));
  if (typeof manAhead === 'function') manAhead(_lnAsk);                    // and the walker himself, who is a file (V4.98, 20b-gardener.js)
}
// What the ground of a yard on its way is drawn with (28gb-aheadground.js's yardMaterials).
function askYard(sc) {
  if (!_lnBeside() || DETAIL.wanted === 0) return;
  const mats = detailAs(DETAIL.wanted, () => yardMaterials(sc)), some = [...mats.map((mat) => new THREE.Mesh(lnPiece(), mat)), ...detailAs(DETAIL.wanted, () => yardPieces(sc))];
  _lnAsk((fn) => some.forEach(fn));      // (and held from here on, so its material can go)
  for (const mat of mats) if (mat.userData.nothing) mat.dispose();
}
// Whether a picture by `which` of them would be taken at once: not while its program is being
// linked, and there is something else to do. Yes where nobody asked for it.
function cameraReady(which) {
  const mats = _lnCameras[which];
  if (mats && !mats.every((m) => { const p = _lnOf(m); return !p || p.isReady(); })) return false;
  _lnCameras[which] = null;
  return true;
}
function programsToCome() {
  let n = 0;
  for (const p of renderer.info.programs || []) if (!p.isReady()) n++;
  return n;
}

// A scene has just been built (28h-quick.js), or is drawn another way from now on (28-adapt.js).
function wantPrograms() { _lnWanted = true; _lnFrom = 0; }
function programsWanted() { return _lnWanted || _lnFrom > 0; }
// From the loop, after its steps and before the frame is drawn: true while it is
// better not to, for it would stand and wait.
function stepPrograms(now) {
  if (_lnWanted) {
    _lnWanted = false;
    startPrograms();
    _lnFrom = programsToCome() ? now : 0;                                // (one asked for early may not have come yet)
  }
  if (!_lnFrom) { askSoon(); return false; }
  if (programsToCome() && now - _lnFrom < LINKS.wait) return true;
  _lnFrom = 0;
  return false;
}

// ── what comes into a scene that stands (V4.90, F398) ───────────────────────
// A door's markers, the creature that is flown and the walker, a net, a label, the
// first stars of an evening: the frame that first drew one stood still for its
// program, and the Fly door brings four. It is asked for with the others, and is not
// drawn until its program is there. From the loop, just before a frame is drawn: what comes
// back puts it as it was, so that nothing else (a click, a picture for somebody) ever finds it hidden.
const _lnCame = new WeakMap(), _lnNew = [];                              // when each was asked for; those of this frame
function _lnLate(o) {
  const late = (m) => { if (!m || m.visible === false) return false; const p = _lnOf(m); return p ? !p.isReady() : !_lnCame.has(o); };
  return Array.isArray(o.material) ? o.material.some(late) : late(o.material);
}
function newcomersWait(now) {
  if (!designGroup || !_lnBeside()) return null;
  _lnNew.length = 0;
  const look = (o) => { if (o.material && _lnLate(o)) _lnNew.push(o); };
  for (const o of scene.children) if (o !== designGroup) o.traverseVisible(look);
  if (!_lnNew.length) return null;
  const some = _lnNew.filter((o) => !_lnCame.has(o));
  for (const o of some) _lnCame.set(o, now);
  if (some.length) _lnAsk((fn) => some.forEach(fn));
  const wait = _lnNew.filter((o) => now - _lnCame.get(o) < LINKS.come && _lnLate(o)), was = wait.map((o) => o.layers.mask);
  for (const o of wait) o.layers.mask = 0;
  return () => wait.forEach((o, i) => { o.layers.mask = was[i]; });
}
