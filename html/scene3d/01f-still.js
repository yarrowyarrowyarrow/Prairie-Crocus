// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── What stands still is not worked out again (V4.92, F400) ─────────────────
//
// A yard stands still but for its wind, which the graphics card works out by
// itself. Until V4.92 every frame did all of it over regardless, and a card is
// kept waiting by the drawings it is told of, not by their size: the owner's
// was busy for a sixth of the time while the example park went at 35 frames a
// second (24 December). Two things are kept here from one frame to the next.
//
// ITS SHADOW. The sun's shadows are drawn into a map whose frame is fixed on the
// yard (01e-light.js): it goes by the sun and by what stands, not by the eye, and
// no plant sways in it. So it is drawn again when something that casts has
// changed. What goes on moving is drawn by itself over a copy of the rest: the
// walker, the plants that lean as he goes by, a year's growth. It was 914 of the
// park's 1,921 drawings. And that map is kept too, for as long as none of those has
// moved on (V4.98): the walker is one of them always, and where he only stands and
// breathes, or sits on a bench, he says that he has moved when it shows in his shadow
// (`skeleton.turns`, 20b-gardener.js), and not in every frame.
//
// Nobody has to say that a thing has moved: every frame looks through all that
// casts (where it is, how many of it there are, its shape and what it wears, and
// whether any of those has been written since), 0.3 ms for the park's nine hundred.
// The one thing it cannot see is a depth material whose own numbers change
// while it stays the same material (`cut.depth`, 03d-woody.js and
// 22f-spraylook.js: theirs do not); whoever makes one that does must call
// castsAgain(). And a browser can lose what three.js has told it in the middle of
// a frame (sayDepthAgain, 01-core.js): so a map is never kept for good either.
// (Once in five seconds and no oftener than in sixty frames, V5.32: where there is
// no graphics card all of them can take seconds, and then little else was done.)
//
// ITS PLACE. three.js works out where every object is from its position, turn and
// size in every frame. Nothing of the design moves as an object once it stands
// (standsStill, at the foot).
//
// And what is drawn for its shadow and nothing else is not drawn into the
// picture (CASTS_ONLY, 01-core.js; castsOnly, below).

const CASTS = {
  on: true,                // (off: every frame draws all of them, as it did)
  rest: 500,               // ms since it last moved until a thing is one of the still ones again
  again: 1500,             // and since those were last drawn, where it is only for its sake
  sure: 5000,              // and until they are drawn again whatever anybody has seen,
  frames: 60,              // and that so many frames later at the soonest
};
const _cs = {
  of: null, given: null,   // whose map it is (three.js makes another for a card that came back), and the one it was last given
  still: null, over: null, // the map of what stands still, and that with what moves drawn over it
  stale: true, at: 0, drew: 0,       // the still ones have to be drawn again; when they last were, and in which frame
  fresh: true,             // and so has what moves, over them
  rec: new Map(),          // what casts -> how it was when it was last looked at
  turn: 0, seen: 0,
  moving: [], tops: [],    // what moves, and those of it that hang on nothing else that does
  sun: [], laid: false,
  frames: { kept: 0, over: 0, still: 0 },      // how many frames drew nothing, what moves over the rest, and the rest again
};

// Whatever is known of the map is not so any more.
function castsAgain() { _cs.stale = true; }

// The sun, the frame it is cast into and the size of the map: has any of it changed?
function _csSun(map) {
  const s = sun.shadow, c = s.camera, a = sun.matrixWorld.elements, b = sun.target.matrixWorld.elements;
  const now = [a[12], a[13], a[14], b[12], b[13], b[14], c.left, c.right, c.top, c.bottom, c.near, c.far, c.zoom, s.mapSize.x, s.mapSize.y, map.type];
  const same = now.every((v, i) => v === _cs.sun[i]);
  _cs.sun = now;
  return !same;
}

// ── what casts, and whether it has changed ──────────────────────────────────
// How a thing was when it was last looked at.
function _csSeen() {
  return { where: new Float64Array(16).fill(NaN), shape: null, at3: null, index: null, wears: null, map: null, cut: null, dark: null,
           from: 0, to: 0, many: 0, each: 0, wrote: 0, wore: 0, at: 0, turn: 0, moves: false };
}
// How what a mesh wears stands, as far as its shadow goes, and how often that has been written: a number.
function _csWorn(m) {
  if (m.isMaterial) return 8 * (m.version + (m.map ? m.map.version : 0) + (m.alphaMap ? m.alphaMap.version : 0)) + 2 * m.side + (m.visible ? 1 : 0) + m.alphaTest / 2;
  let n = 0;
  for (const one of m) n = 3 * n + _csWorn(one) + 97 * one.id + 31 * (one.map ? one.map.id : 0);
  return n;
}
// Is `o` other than it was when `r` was written? `r` says how it is now. (A few hundred of these to a frame: so one long question.)
function _csChanged(o, r) {
  const at = o.matrixWorld.elements, was = r.where, g = o.geometry, p = g.attributes.position, x = g.index, d = g.drawRange, m = o.material, k = o.customDepthMaterial || null;
  const each = o.instanceMatrix ? o.instanceMatrix.version : o.isSkinnedMesh ? o.skeleton.turns || 0 : 0, wrote = (p.version || 0) + (x ? x.version : 0) + (k ? _csWorn(k) : 0), wore = _csWorn(m);
  const many = o.count === undefined ? g.instanceCount || 0 : o.count, map = m.map || null, cut = m.alphaMap || null;
  let same = r.each === each && r.many === many && r.shape === g && r.wears === m && r.wore === wore && r.wrote === wrote && r.at3 === p && r.index === x
    && r.from === d.start && r.to === d.count && r.dark === k && r.map === map && r.cut === cut;
  for (let i = 0; same && i < 16; i++) same = was[i] === at[i];
  if (same) return false;
  was.set(at);
  r.each = each; r.many = many; r.shape = g; r.wears = m; r.wore = wore; r.wrote = wrote; r.at3 = p; r.index = x; r.from = d.start; r.to = d.count; r.dark = k; r.map = map; r.cut = cut;
  return true;
}
// All that would be drawn into the map now, as three.js goes through it. `back`: what has rested may go back among the still ones.
function _csLook(o, camera, now, back, under) {
  if (o.visible === false) return;
  if (o.castShadow && (o.isMesh || o.isLine || o.isPoints) && o.layers.test(camera.layers)) {
    let r = _cs.rec.get(o);
    // (One that is handed to the card before its month stands is drawn as nothing, 28i-stands.js: the still ones are not drawn again for that.)
    if (!r) { _cs.rec.set(o, r = _csSeen()); _csChanged(o, r); r.at = now; _cs.fresh = true; if (!(r.moves = !!o.isSkinnedMesh || !(o.isInstancedMesh ? r.many : r.to))) _cs.stale = true; }
    else if (_csChanged(o, r)) { r.at = now; _cs.fresh = true; if (!r.moves) r.moves = _cs.stale = true; }
    else if (r.moves && back && !o.isSkinnedMesh && now - r.at > CASTS.rest) { r.moves = false; _cs.stale = true; }
    r.turn = _cs.turn; _cs.seen++;
    if (r.moves) { _cs.moving.push(o); if (!under) _cs.tops.push(o); under = true; }
  }
  const kids = o.children;
  for (let i = 0; i < kids.length; i++) _csLook(kids[i], camera, now, back, under);
}

// ── the map ─────────────────────────────────────────────────────────────────
// In place of three.js's own drawing of it, which is `cast` (01-core.js): `map`
// is its WebGLShadowMap, and `of` what that was called with.
function castShadows(cast, map, of) {
  const [lights, root, camera] = of, mask = camera.layers.mask, ours = root === scene && lights.length === 1 && lights[0] === sun;
  camera.layers.enable(CASTS_ONLY);
  try {
    // (Where nothing is to be cast, the map that stands is only looked up: what is laid over a frame, 28p-soft.js.)
    if (!ours || !CASTS.on) { if (lights.includes(sun) && (map.autoUpdate || map.needsUpdate)) castsAgain(); cast.apply(map, of); }
    else if (map.enabled && (map.autoUpdate || map.needsUpdate)) _csDraw(cast, map, of, performance.now());
  } finally { camera.layers.mask = mask; }
}
function _csDraw(cast, map, of, now) {
  const shadow = sun.shadow, camera = of[2];
  if (_cs.of !== map) { _cs.of = map; _cs.stale = true; }
  if (shadow.map !== _cs.given) {        // somebody threw it away, for one of another size (28-adapt.js)
    for (const m of [_cs.still, _cs.over]) if (m && m !== shadow.map) m.dispose();
    _cs.still = shadow.map; _cs.over = null; _cs.stale = true;
  }
  if (_csSun(map) || !_cs.still || (now - _cs.at > CASTS.sure && _cs.turn - _cs.drew >= CASTS.frames)) _cs.stale = true;
  _cs.turn++; _cs.seen = 0; _cs.moving.length = _cs.tops.length = 0; _cs.fresh = false;
  _csLook(scene, camera, now, _cs.stale || now - _cs.at > CASTS.again, false);
  if (_cs.rec.size !== _cs.seen) for (const [o, r] of _cs.rec) if (r.turn !== _cs.turn) { _cs.rec.delete(o); _cs.fresh = true; if (!r.moves) _cs.stale = true; }
  const over = _cs.tops.length > 0 && (_cs.stale || _cs.fresh || !_cs.over);
  _cs.frames[_cs.stale ? 'still' : over ? 'over' : 'kept']++;
  if (_cs.stale) {
    shadow.map = _cs.still;              // (three.js makes one where there is none)
    for (const o of _cs.moving) o.castShadow = false;
    try { cast.apply(map, of); } finally { for (const o of _cs.moving) o.castShadow = true; }
    _cs.still = shadow.map; _cs.stale = false; _cs.at = now; _cs.drew = _cs.turn;
  }
  if (over) {
    const clear = renderer.clear;
    shadow.map = _cs.over;
    renderer.clear = () => _csLay(_cs.still, shadow.map);         // what stands still is what this one begins as
    try { cast.call(map, of[0], { visible: true, layers: camera.layers, children: _cs.tops }, camera); } finally { renderer.clear = clear; }
    _cs.over = shadow.map;
  } else shadow.map = _cs.tops.length ? _cs.over : _cs.still;
  _cs.given = shadow.map;
}
// One map copied into another, its depths too: `to` is being drawn into.
function _csLay(from, to) {
  const gl = renderer.getContext(), of = (t) => renderer.properties.get(t).__webglFramebuffer, first = !_cs.laid;
  if (first) for (let i = 0; i < 8 && gl.getError(); i++);
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER, of(from));
  gl.blitFramebuffer(0, 0, from.width, from.height, 0, 0, to.width, to.height, gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT, gl.NEAREST);
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER, of(to));
  _cs.laid = true;
  if (first && gl.getError()) CASTS.on = false;                   // a card that cannot: all of them in every frame, then
}

// `mesh` is here for its shadow, and for whoever clicks on it: in the picture it
// is drawn as nothing. It is drawn so once, that its program and its numbers are
// there when something near the eye is drawn with them, and then not again.
function castsOnly(mesh) {
  mesh.onAfterRender = function () { this.layers.set(CASTS_ONLY); delete this.onAfterRender; };
}

// ── its place ───────────────────────────────────────────────────────────────
// `group` is a design that has just been put together (05-flowers.js permaSetScene, 28i-stands.js).
// The walker, the animals, the flyer's markers, the rings and the labels are in
// groups of their own, and a plant that leans or grows is written into its
// mesh's own numbers: so nothing in here moves in Look, Walk or Fly, and each of
// the park's thousand has its place for good. What is added to it later is
// worked out in every frame, as three.js does. A thing that is to move after
// all says so itself: `matrixAutoUpdate = true`.
function standsStill(group) {
  group.updateMatrixWorld(true);
  group.traverse((o) => { o.matrixAutoUpdate = false; if (o.children.length) o.updateMatrixWorld = _stillPlaces; });
}
function _stillPlaces(all) {
  if (all || this.matrixAutoUpdate || this.matrixWorldNeedsUpdate) { THREE.Object3D.prototype.updateMatrixWorld.call(this, all); return; }
  const kids = this.children;
  for (let i = 0; i < kids.length; i++) {
    const o = kids[i];
    if (o.matrixAutoUpdate || o.matrixWorldNeedsUpdate || o.children.length) o.updateMatrixWorld(false);
  }
}
