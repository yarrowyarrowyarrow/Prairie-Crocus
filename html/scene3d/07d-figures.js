// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── A figure is one drawing between two joints (V4.92, F400) ────────────────
//
// An animal, the insect you fly as and the walker are each built of solids, and
// the graphics card was told of every one: a bumble bee among the flowers was
// thirteen, of six colours; the walker a hundred, and most of them again for his
// shadow. The twenty-six animals of a yard were 236 of the 319 drawings of a frame
// of the example yard. What does not move against its neighbour is one shape here,
// and as nearly all of it is plain colour, the colour, the light it gives of itself
// and how it shines go with its points: so every figure wears the same few
// materials (_figureLook), and the card is told nothing new between two animals.
//
// What moves is named by whoever built the figure: its `joints` are the groups that
// turn, or that are shown and hidden by themselves (a bird's folded wings).
// Whatever is painted (a map) or seen through (a wing) stays as it was.

const _figureLooks = new Map();

// The look of all that is plain and drawn on these sides, faceted or smooth.
function _figureLook(m) {
  const key = [m.side, m.flatShading, m.fog].join('|');
  let look = _figureLooks.get(key);
  if (look) return look;
  look = new THREE.MeshStandardMaterial({ vertexColors: true, side: m.side, flatShading: m.flatShading, fog: m.fog });
  look.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec3 aGlow; attribute vec2 aShine; varying vec3 vGlow; varying vec2 vShine;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlow = aGlow; vShine = aShine;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vGlow; varying vec2 vShine;')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vShine.x;')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vShine.y;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance = vGlow;');
  };
  look.customProgramCacheKey = () => 'figure';
  look.userData.kept = true;
  look.dispose = () => {};               // every figure's, so none takes it away with it
  _figureLooks.set(key, look);
  return look;
}

// All there are: the animals wear the faceted, the walker and the insect one flies as the smooth. The graphics card is
// asked for them before a door is entered (28ga-links.js), or somebody would come into the yard and not be seen yet.
function figureLooks() {
  return [[THREE.FrontSide, false], [THREE.DoubleSide, false], [THREE.FrontSide, true], [THREE.DoubleSide, true]]
    .map(([side, flat]) => _figureLook({ side: side, flatShading: flat, fog: true }));
}

// Can the points say all of it? Anything painted, seen through or patched cannot.
function _figurePlain(m) {
  if (!m || m.type !== 'MeshStandardMaterial' || m.transparent || m.alphaTest || m.wireframe) return false;
  if (m.onBeforeCompile !== THREE.Material.prototype.onBeforeCompile || !m.depthWrite || !m.depthTest) return false;
  for (const k of ['map', 'emissiveMap', 'normalMap', 'bumpMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'lightMap', 'displacementMap', 'envMap']) if (m[k]) return false;
  return true;
}

// `list`: [mesh, its place in the joint], all of one look: the one shape of them.
function _figureShape(list) {
  const pos = [], nor = [], col = [], glow = [], shine = [], idx = [];
  const v = new THREE.Vector3(), turn = new THREE.Matrix3();
  for (const [o, at] of list) {
    const g = o.geometry, m = o.material, P = g.attributes.position, N = g.attributes.normal, C = m.vertexColors ? g.attributes.color : null;
    const from = pos.length / 3, mirrored = at.determinant() < 0, e = m.emissive, k = m.emissiveIntensity;
    turn.getNormalMatrix(at);
    for (let i = 0; i < P.count; i++) {
      v.fromBufferAttribute(P, i).applyMatrix4(at); pos.push(v.x, v.y, v.z);
      if (N) { v.fromBufferAttribute(N, i).applyMatrix3(turn).normalize(); nor.push(v.x, v.y, v.z); } else nor.push(0, 1, 0);
      col.push(m.color.r * (C ? C.getX(i) : 1), m.color.g * (C ? C.getY(i) : 1), m.color.b * (C ? C.getZ(i) : 1));
      glow.push(e.r * k, e.g * k, e.b * k); shine.push(m.roughness, m.metalness);
    }
    const n = g.index ? g.index.count : P.count, ix = (i) => from + (g.index ? g.index.getX(i) : i);
    for (let i = 0; i + 2 < n; i += 3) idx.push(ix(i), ix(mirrored ? i + 2 : i + 1), ix(mirrored ? i + 1 : i + 2));   // (a mirror turns a face about)
  }
  const out = new THREE.BufferGeometry();
  for (const [name, a, size] of [['position', pos, 3], ['normal', nor, 3], ['color', col, 3], ['aGlow', glow, 3], ['aShine', shine, 2]]) out.setAttribute(name, new THREE.Float32BufferAttribute(a, size));
  out.setIndex(idx);
  return out;
}

// Joins `root`'s own solids, those between one of its `joints` and the next. To be called once the
// figure is finished: coloured, lifted for the night, and measured by whoever sizes it.
function figureJoined(root, joints) {
  const turns = new Set(joints); turns.add(root);
  root.updateMatrixWorld(true);
  const by = new Map(), gone = [];
  root.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || Array.isArray(o.material) || o.renderOrder || !_figurePlain(o.material)) return;
    let j = o, seen = true;
    while (!turns.has(j)) { seen = seen && j.visible; j = j.parent; }
    if (!seen) return;                                                    // (a band this bee has not: it was never drawn)
    const key = [j.uuid, _figureLook(o.material).uuid, o.castShadow, o.receiveShadow].join('|');
    if (!by.has(key)) by.set(key, { joint: j, all: [] });
    by.get(key).all.push([o, new THREE.Matrix4().copy(j.matrixWorld).invert().multiply(o.matrixWorld)]);
    gone.push(o);
  });
  for (const { joint, all } of by.values()) {
    const first = all[0][0], look = _figureLook(first.material), shape = _figureShape(all);
    if (all.some(([o]) => o === joint)) { joint.geometry.dispose(); joint.material.dispose(); joint.geometry = shape; joint.material = look; continue; }   // (a folded wing is its own joint)
    const one = new THREE.Mesh(shape, look);
    one.castShadow = first.castShadow; one.receiveShadow = first.receiveShadow; one.name = 'figure'; joint.add(one);
  }
  for (const o of gone.reverse()) {                                       // (what hangs on a thing before the thing)
    if (turns.has(o)) continue;
    o.geometry.dispose(); o.material.dispose();
    if (o.children.length) { o.layers.mask = 0; continue; }               // still the place of what hangs on it
    let p = o.parent; p.remove(o);
    while (!turns.has(p) && !p.isMesh && !p.children.length) { const q = p.parent; q.remove(p); p = q; }
  }
  // It is in the shade where it is in the shade (V5.47, F590): until then a robin under a spruce, and the bee one flew as
  // behind a house, were lit as if nothing stood between them and the sun.
  root.traverse((o) => { if (o.isMesh) o.receiveShadow = true; });
  return root;
}

// ── one that was made before (V4.95, F404) ──────────────────────────────────
//
// A step of the Season slider has its own animals, and most of them look like those
// of the step before: a year of the example park, by day and by night, is some sixty
// figures, and a month brings none to nine that were not in it yet. All twenty-six
// were made from the start all the same, at every step, and that took longer than the
// month did. So a finished figure is kept under all that it was made from
// (07-wildlife.js critterFigure), and the next one like it is a copy: joints of its own
// to turn, and the same shapes and looks, which the graphics card has.

const FIGURES = { most: 96 };            // kept at the most: more than a year of any yard has
const _figuresMade = new Map();          // what it was made from -> {root, says}; the one asked for last is the last
const _figuresWear = new WeakSet();      // the shapes and looks of those: whoever lets an animal go leaves them

// `root` again, standing for itself, and wearing the same. What a figure says of itself (`says`, its userData:
// which of its things are wings, how they beat) is said anew of the copy; three.js would write it out as text,
// with everything that hangs on a wing.
function _figureAgain(root, says) {
  const to = new Map();
  const copy = (o) => {
    const own = o.userData;
    o.userData = {};
    const c = o.clone(false);
    o.userData = own;
    to.set(o, c);
    for (const k of o.children) c.add(copy(k));
    return c;
  };
  const its = (v) => {
    if (!v || typeof v !== 'object') return v;
    if (v.isObject3D) return to.get(v) || null;
    if (Array.isArray(v)) return v.map(its);
    return Object.getPrototypeOf(v) === Object.prototype ? Object.fromEntries(Object.entries(v).map(([k, w]) => [k, its(w)])) : v;
  };
  const c = copy(root);
  c.userData = its(says);
  return c;
}
function figureHas(key) { return _figuresMade.has(key); }
// One like what was made of `key`, or null where none was, or not lately.
function figureLike(key) {
  const made = _figuresMade.get(key);
  if (!made) return null;
  _figuresMade.delete(key); _figuresMade.set(key, made);
  return _figureAgain(made.root, made.says);
}
// `root` is what is made of `key`, finished, and nothing has moved it yet.
function figureMade(key, root) {
  const as = _figureAgain(root, root.userData), says = as.userData;
  as.userData = {};
  as.traverse((o) => { if (o.geometry) _figuresWear.add(o.geometry); for (const m of [].concat(o.material || [])) _figuresWear.add(m); });
  _figuresMade.set(key, { root: as, says: says });
}
function figureKept(x) { return _figuresWear.has(x); }
// Those that were not asked for the longest go, down to `most`.
function figuresTrim(most) {
  for (const [key, made] of _figuresMade) {
    if (_figuresMade.size <= most) return;
    _figuresMade.delete(key);
    made.root.traverse((o) => { for (const x of [o.geometry].concat(o.material || [])) if (x) { _figuresWear.delete(x); x.dispose(); } });
  }
}
