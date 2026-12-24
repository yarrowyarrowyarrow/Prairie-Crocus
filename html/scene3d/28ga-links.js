// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── A scene's programs, asked for side by side (V4.86, F396) ────────────────
//
// Every way of drawing a surface is a program the graphics card's driver has to
// compile, and a yard needs forty to ninety of them. three.js asks for one,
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
// It cannot change a picture: these are the programs that the frame would have
// asked for, by three.js's own `compile`. One that is asked for wrongly is one
// too many; one that is missed is compiled in the frame, as it always was.

const LINKS = {
  wait: 30000,              // ms a frame waits for them at the most
};
let _lnWanted = false;                   // a scene has been built, and no frame of it drawn
let _lnFrom = 0;                         // when its programs were asked for, while they are waited for
let _lnTarget = null, _lnDepth = null;   // what a shadow is drawn onto, and with, in name only
const _lnNowhere = () => {};

// What casts a shadow, each as if it were made of what its shadow is drawn with
// (WebGLShadowMap's getDepthMaterial, which three.js keeps to itself).
function _lnCasters(fn) {
  const turned = { [THREE.FrontSide]: THREE.BackSide, [THREE.BackSide]: THREE.FrontSide, [THREE.DoubleSide]: THREE.DoubleSide };
  scene.traverseVisible((o) => {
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

// Ask for every program the next frame uses and does not have, and wait for
// none of them. The number asked for.
function startPrograms() {
  const all = renderer.info.programs, had = all ? all.length : 0, keep = renderer.getRenderTarget();
  if (!_lnTarget) {
    _lnTarget = new THREE.WebGLRenderTarget(1, 1);
    _lnDepth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  }
  // (compile looks at what is hidden too: a model that is not near yet. What is in sight goes first.)
  const seen = { traverse: (fn) => scene.traverseVisible(fn), traverseVisible: _lnNowhere };
  const cast = { traverse: _lnCasters, traverseVisible: _lnNowhere };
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
function programsToCome() {
  let n = 0;
  for (const p of renderer.info.programs || []) if (!p.isReady()) n++;
  return n;
}

// A scene has just been built (28h-quick.js).
function wantPrograms() { _lnWanted = true; _lnFrom = 0; }
// From the loop, after its steps and before the frame is drawn: true while it is
// better not to, for it would stand and wait.
function stepPrograms(now) {
  if (_lnWanted) {
    _lnWanted = false;
    _lnFrom = startPrograms() ? now : 0;
  }
  if (!_lnFrom) return false;
  if (programsToCome() && now - _lnFrom < LINKS.wait) return true;
  _lnFrom = 0;
  return false;
}
