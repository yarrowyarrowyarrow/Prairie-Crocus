// html/scene3d/02r-blades.js — grass that stands, near the eye (V5.12, F431).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// A lawn is a photograph of its own blades, followed down among them near by
// (02h-groundlook.js), and it lies flat all the same: at the foot of a bench, along a
// path, against the light, nothing stands up out of it. So within a few steps of the
// eye real blades do, from the same grass in the same colours: a clump of ten, a few
// hundred clumps to a square metre, made for the metre the eye comes to and kept.
//
// At the foot of what stands on a lawn they are longer, for nobody mows right up to a post
// (tuftsAtFeet, 02p-tufts.js), and those are seen from farther.
//
//   buildBlades(group, sc)   the yard's own: what grows where
//   stepBlades(t)            each frame: those near the eye, in what it sees (08-modes.js)
//   bladesNow()              at once, for a picture somebody is to have (05-flowers.js)
//
// They go with the wind as what grows among them does (V5.44, 01b-surface.js grassSways); a mown lawn's are too short to show it.
//
// The farther a clump stands the smaller it is, each to its own distance, until it has
// gone into the print: no line is seen where they end, and from across a yard none is
// drawn at all. They are drawn, never counted, and say nothing of what kind of grass it
// is: how tall each ground's stand is a stated estimate (P9). None in snow, none at
// Stylised, and none on a machine that no longer follows the ground (28-adapt.js).

// `reach`: metres from the eye; `per`: clumps to a square metre; `most` in one picture; each by Detail.
// `tall`: the least and most a clump stands over the ground; `wide` how far it spreads beside a lawn's; `lean` how far it
// falls to one side for each metre up; `dry` how many of its blades are last year's; `seed` how many clumps have a stalk
// that has gone to seed. `feet`: times as far as those at a thing's foot are seen.
const BLADES = {
  reach: [0, 3.6, 5.6], per: [0, 170, 380], most: [0, 5000, 20000], feet: 2.7,
  kinds: {
    lawn: { tall: [0.018, 0.046], wide: 1, lean: 1.1, dry: 0.05, seed: 0 },
    quiet_lawn: { tall: [0.018, 0.046], wide: 1, lean: 1.1, dry: 0.07, seed: 0 },
    young_meadow: { tall: [0.05, 0.17], wide: 1.15, lean: 1.15, dry: 0.16, seed: 0.12 },
    meadow: { tall: [0.12, 0.4], wide: 1.5, lean: 1.0, dry: 0.24, seed: 0.3 },
  },
};
const _BL_KINDS = Object.keys(BLADES.kinds), _BL_TILE = 1;

let _blades = null;                                        // the yard's own that stands: { mesh, ground, colour, vary, dry } (28i-stands.js)
let _BL_GROUND = { key: '', tiles: new Map(), at: null, feet: null };  // what grows where, for as long as nothing there has changed
const _BL = { geo: null, mat: null, u: null, last: null, planes: null };

// ── one clump ───────────────────────────────────────────────────────────────

function _blClump() {
  const rng = mulberry32(0x91ad), pos = [], root = [], way = [], nor = [], ix = [];
  for (let b = 0; b < 10; b++) {
    const r = 0.038 * Math.sqrt(rng()), a = rng() * 6.283, out = a + (rng() - 0.5) * 2.4, lean = b ? 0.1 + 0.95 * rng() * rng() : 0.3, tall = b < 2 ? 1 : 0.45 + 0.5 * rng(), lx = Math.cos(out), lz = Math.sin(out), half = 0.0010 + 0.0010 * rng(), tone = (b + 0.5) / 10, v = pos.length / 3;
    // How far up, which side and how wide; and (`w` over 2) what is the seed head of the one that can have gone to seed.
    const rows = b ? [[0, 1], [0, -1], [0.5, 0.86], [0.5, -0.86], [1, 0.05]] : [[0, 1], [0, -1], [0.6, 0.8], [0.6, -0.8], [0.78, 10.55], [0.78, -10.55], [1, 0.05]];
    for (const [up, w] of rows) {
      const off = lean * Math.pow(up, 1.8), slope = lean * 1.8 * Math.pow(Math.max(up, 0.15), 0.8), l = Math.hypot(1, slope), head = Math.abs(w) > 2, q = head ? w - 10 * Math.sign(w) : w;
      pos.push(lx * off * tall, up * tall, lz * off * tall); root.push(r * Math.cos(a), r * Math.sin(a), tone); way.push(-lz * q, lx * q, head ? -half : half); nor.push(lx / l, slope / l, lz / l);
    }
    for (let k = 0; k + 3 < rows.length; k += 2) ix.push(v + k, v + k + 1, v + k + 3, v + k, v + k + 3, v + k + 2);
    const t = v + rows.length - 3; ix.push(t, t + 1, t + 2);
  }
  const geo = new THREE.InstancedBufferGeometry(), most = BLADES.most[2];
  for (const [name, of, n] of [['position', pos, 3], ['aRoot', root, 3], ['aWay', way, 3], ['normal', nor, 3]]) geo.setAttribute(name, new THREE.BufferAttribute(new Float32Array(of), n));
  geo.setIndex(ix);
  for (const name of ['aAt', 'aBe']) geo.setAttribute(name, new THREE.InstancedBufferAttribute(new Float32Array(most * 4), 4).setUsage(THREE.DynamicDrawUsage));
  geo.instanceCount = 0;
  return geo;
}

const _BL_VERT = `attribute vec3 aRoot; attribute vec3 aWay; attribute vec4 aAt; attribute vec4 aBe;
uniform float uBlReach, uBlPixel; uniform vec3 uBlCol[ BL_KINDS ], uBlVary[ BL_KINDS ]; uniform vec4 uBlHow[ BL_KINDS ]; uniform sampler2D uGdWide;
varying vec3 vBlC, vBlN, vBlW; varying float vBlUp;
vec2 blTurn( vec2 p, float c, float s ) { return vec2( c * p.x - s * p.y, s * p.x + c * p.y ); }
`;
// The slow changes are the ground's own (02h-groundlook.js), or the blades of a pale patch would be a dark one's.
const _BL_AT = `
float blFar = distance( aAt.xyz, cameraPosition ), blC = cos( aAt.w ), blS = sin( aAt.w );
int blK = int( aBe.w + 0.5 );
float blRnd = fract( aBe.z ), blReach = uBlReach * ( aBe.z > 1.0 ? BL_FEET : 1.0 );
float blGrow = 1.0 - smoothstep( blReach * ( 0.3 + 0.55 * blRnd ), blReach * ( 0.45 + 0.55 * blRnd ), blFar );
float blStalk = aRoot.z < 0.1 ? step( fract( blRnd * 57.3 ), uBlHow[ blK ].z ) : 0.0;
float blTall = aBe.x * blGrow * ( 1.0 + 0.5 * blStalk ), blHalf = max( abs( aWay.z ) * ( aWay.z < 0.0 ? 1.0 + 2.6 * blStalk : 1.0 - 0.45 * blStalk ), uBlPixel * blFar );
vec2 blOut = blTurn( aRoot.xy * aBe.y + position.xz * blTall * uBlHow[ blK ].x + aWay.xy * blHalf, blC, blS );
vec3 transformed = vec3( aAt.x + blOut.x, aAt.y + position.y * blTall - 0.006, aAt.z + blOut.y );
if ( blGrow <= 0.0 ) transformed = aAt.xyz - vec3( 0.0, 1.0, 0.0 );
vBlW = transformed; vBlUp = position.y;
BL_WIND
vec2 blN2 = blTurn( normal.xz, blC, blS ); vBlN = vec3( blN2.x, normal.y, blN2.y );
vec2 blM = vec2( aAt.x, - aAt.z );
vec4 blWideA = textureLod( uGdWide, blTurn( blM, 0.857, 0.515 ) / 13.0, 0.0 ), blWideB = textureLod( uGdWide, blTurn( blM, 0.956, - 0.292 ) / 2.9, 0.0 ), blWideC = textureLod( uGdWide, blTurn( blM, 0.829, 0.559 ) / 0.71, 0.0 );
vBlC = uBlCol[ blK ] * ( 1.0 + uBlVary[ blK ].x * ( ( blWideB.a + blWideB.b - 1.0 ) * 1.2 + ( blWideC.r + blWideC.a - 1.0 ) * 0.8 ) + uBlVary[ blK ].y * ( blWideA.r + 0.5 * blWideA.b - 0.75 ) * 1.6 );
vBlC *= mix( vec3( 1.0 ), blWideA.g > 0.5 ? vec3( 1.22, 1.05, 0.72 ) : vec3( 0.86, 0.98, 1.12 ), uBlVary[ blK ].z * abs( blWideA.g - 0.5 ) * 2.0 );
// No two of a colour: one yellower, one bluer, and here and there one that is last year's.
float blOwn = fract( aRoot.z * 7.37 + blRnd * 31.7 ), blDry = max( blStalk, step( fract( aRoot.z * 3.1 + blRnd * 91.3 ), uBlHow[ blK ].y ) );
vBlC *= mix( vec3( 0.80, 0.90, 0.78 ), vec3( 1.24, 1.14, 1.12 ), blOwn ) * ( 0.88 + 0.24 * fract( blRnd * 17.9 ) );
vBlC = mix( vBlC, dot( vBlC, vec3( 0.3, 0.6, 0.1 ) ) * vec3( 1.50, 1.42, 0.90 ), blDry );
`;
const _BL_PARS = `varying vec3 vBlC, vBlN, vBlW; varying float vBlUp;
uniform sampler2D uBlMean, uGdShade; uniform vec4 uGdShadeBox; uniform float uBlGlow;
float gdSun = 1.0, gdSky = 1.0, gdShine = 0.0; vec3 gdThrough = vec3( 0.0 );
`;
const _BL_MAP = `
vec3 blV = normalize( cameraPosition - vBlW ), blL = vec3( 0.0, 1.0, 0.0 ), blN = normalize( vBlN );
#if NUM_DIR_LIGHTS > 0
blL = inverseTransformDirection( directionalLights[ 0 ].direction, viewMatrix );
#endif
// As bright as the ground they stand in is from here, by the same table; each then by how it faces, and darker toward its foot.
vec4 blMean = texture2D( uBlMean, vec2( max( blV.y, 0.03 ), max( blL.y, 0.0 ) ) * ( 1.0 - 1.0 / BL_MEAN ) + 0.5 / BL_MEAN );
float blFace = dot( blN, blL ), blOver = blFace * dot( blN, blV );
gdSun = blMean.r * ( 0.6 + 1.5 * abs( blFace ) * ( blOver > 0.0 ? 1.0 : 0.66 ) ) * mix( 0.52, 1.28, smoothstep( 0.0, 0.7, vBlUp ) );
gdSky = blMean.g * mix( 0.6, 1.3, vBlUp ) * texture2D( uGdShade, ( vec2( vBlW.x, - vBlW.z ) - uGdShadeBox.xy ) * uGdShadeBox.zw ).r;
diffuseColor.rgb = vBlC * blMean.b * 2.0 * mix( vec3( 0.86, 0.84, 0.92 ), vec3( 1.05, 1.06, 0.98 ), vBlUp );
float blAhead = max( 0.0, - dot( normalize( blV.xz + 1e-5 ), normalize( blL.xz + 1e-5 ) ) );
gdThrough = uBlGlow * blAhead * blAhead * ( 1.0 - blV.y * blV.y ) * ( 1.0 - 0.5 * blL.y ) * vBlUp * pow( max( diffuseColor.rgb, 0.0 ), vec3( 0.8 ) ) * vec3( 1.15, 1.1, 0.4 );
gdShine = 0.05 * vBlUp * pow( max( 0.0, abs( dot( blN, normalize( blV + blL ) ) ) ), 14.0 );
`;

function _blMat() {
  if (_BL.mat) return _BL.mat;
  const vec = (n) => Array.from({ length: _BL_KINDS.length }, () => (n === 4 ? new THREE.Vector4() : new THREE.Vector3()));
  _BL.u = { uBlReach: { value: 1 }, uBlPixel: { value: 0.001 }, uBlCol: { value: vec(3) }, uBlVary: { value: vec(3) }, uBlHow: { value: vec(4) }, uBlMean: { value: null }, uBlGlow: { value: 0.5 } };
  const mat = _BL.mat = new THREE.MeshStandardMaterial({ roughness: 1, side: THREE.DoubleSide });
  mat.name = 'blades'; mat.defines = Object.assign(mat.defines || {}, { BL_KINDS: _BL_KINDS.length, BL_MEAN: GROUND_MEAN.toFixed(1), BL_FEET: BLADES.feet.toFixed(2) });
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, GROUND_U, _BL.u); windHands(shader, GRASS_GIVES, false);
    shader.vertexShader = _BL_VERT + WIND_PARS + shader.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3( 0.0, 1.0, 0.0 );')
      .replace('#include <begin_vertex>', _BL_AT.replace('BL_WIND', 'if ( blTall > 0.08 ) ' + grassSways('aAt.xz', 'blTall', 'position.y')));
    shader.fragmentShader = _BL_PARS + shader.fragmentShader.replace('#include <lights_physical_pars_fragment>', _GD_LIGHT)
      .replace('#include <map_fragment>', _BL_MAP)
      .replace('#include <normal_fragment_maps>', 'normal = normalize( ( viewMatrix * vec4( mix( vec3( 0.0, 1.0, 0.0 ), blN, 0.25 ), 0.0 ) ).xyz );')
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= gdSky;');
  };
  mat.customProgramCacheKey = () => 'blades';
  mat.dispose = () => {};                                  // every month's, and kept
  return mat;
}
function bladesShared() { return _BL.geo ? [_BL.geo] : []; }        // (what a rebuild must not free: 05-flowers.js)

// ── what grows where ────────────────────────────────────────────────────────

// (x, y) -> which grass is seen there, or -1: the topmost ground, where no path, wall or ring of mulch lies over it.
function _blAt(sc) {
  const lies = _gdLies(sc), over = _tuftLines(sc), stones = flagsOver(sc);
  const low = (sc.structures || []).filter((s) => /fire_pit|downspout/.test(s.struct_id || '')).map((s) => [s.x, s.y, s.struct_id === 'fire_pit' ? (s.size_m || 2) * 0.33 : 0.3]).concat(shelterFeet(sc));
  const rooms = byMetre(shelterRooms(sc).map((r) => [inRingOf(r), _tuftBox(r, 0)]), ([, b]) => b);           // (02y-shelter.js: a cabana's floor)
  return (x, y) => {
    const k = _BL_KINDS.indexOf(_gdTopAt(lies, x, y));
    if (k < 0 || over(x, y) || stones && stones(x, y)) return -1;
    for (const [a, b, r] of low) if (Math.hypot(x - a, y - b) < r) return -1;
    for (const [has] of rooms(x, y)) if (has(x, y)) return -1;
    return k;
  };
}

// A grass that grows in bunches (V5.14): (x, y) drawn in to the foot of the one it belongs to, `each` metres apart.
function _blBunch(x, y, each) {
  const i = Math.floor(x / each), j = Math.floor(y / each), h = (a, b) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
  const cx = (i + 0.25 + 0.5 * h(i, j)) * each, cy = (j + 0.25 + 0.5 * h(j + 71.3, i)) * each; return [cx + (x - cx) * 0.42, cy + (y - cy) * 0.42];
}

// The clumps of one square metre, those that are seen from farthest first: [x, up, -y, turn] and [tall, wide, own, kind] of each.
function _blTile(i, j, ground, terrain) {
  const rng = mulberry32((i * 73856093) ^ (j * 19349663) ^ 0x2b1d), per = BLADES.per[QUALITY], side = Math.ceil(Math.sqrt(per)), out = [];
  for (let n = 0; n < side * side; n++) {
    let x = (i + ((n % side) + rng()) / side) * _BL_TILE, y = (j + (Math.floor(n / side) + rng()) / side) * _BL_TILE; const a = rng(), b = rng(), c = rng(), k = ground.at(x, y);
    if (k < 0) continue;
    const of = BLADES.kinds[_BL_KINDS[k]]; if (of.some && (a * 97.13) % 1 > of.some) continue;
    if (of.each) [x, y] = _blBunch(x, y, of.each);
    const patch = 0.5 + 0.25 * (Math.sin(x * 2.1 + 1.3 * Math.sin(y * 1.7)) + Math.sin(y * 2.6 + 0.9 * Math.sin(x * 1.3)));
    out.push([x, groundHeightAt(x, y, terrain), -y, a * 6.283, Math.min(ground.low ? ground.low(x, y) : 9, of.tall[0] + (of.tall[1] - of.tall[0]) * Math.pow(b, 1.5) * (0.55 + 0.7 * patch)), of.wide * (0.75 + 0.5 * a), c, k]);
  }
  out.sort((p, q) => q[6] - p[6]);
  const at = new Float32Array(out.length * 4), be = new Float32Array(out.length * 4);
  out.forEach((c, n) => { at.set(c.slice(0, 4), n * 4); be.set(c.slice(4), n * 4); });
  return { n: out.length, at, be, own: out.map((c) => c[6]) };
}

// Those at the foot of what stands on a lawn, by the metre they stand in.
function _blFeet(sc, terrain) {
  const rng = mulberry32(0x77c1), by = new Map();
  for (const [x, y, tall] of tuftsAtFeet(sc)) { const k = Math.floor(x) + ',' + Math.floor(y); if (!by.has(k)) by.set(k, []); by.get(k).push([x, groundHeightAt(x, y, terrain), -y, rng() * 6.283, tall, 0.8 + 0.6 * rng(), 1 + 0.999 * rng(), 0]); }
  for (const [k, list] of by) { const at = new Float32Array(list.length * 4), be = new Float32Array(list.length * 4); list.forEach((c, n) => { at.set(c.slice(0, 4), n * 4); be.set(c.slice(4), n * 4); }); const [i, j] = k.split(',').map(Number); by.set(k, { n: list.length, at, be, i, j }); }
  return [...by.values()];
}

function buildBlades(group, sc) {
  _blades = null;
  if (typeof QUALITY === 'undefined' || QUALITY === 0 || seasonSnow(sc.month) || typeof groundSquare !== 'function') return;
  const waking = seasonGround(sc.month) === 'waking', open = openGround(sc), wild = open && open !== 'quiet_lawn' && BLADES.kinds[open] ? open : null, square = groundSquare(wild ? siteSquare(wild, sc.month) : waking ? 'lawn_asleep' : 'lawn');      // (no lawn is made for a walk: V5.14)
  if (!square || !square.mean) return;
  const key = JSON.stringify([QUALITY, sc.ground, sc.ground === 'quiet_lawn' && sc.street, (sc.surfaces || []).map((s) => [s.kind, s.lift_m, s.ring]), (sc.buildings || []).map((b) => [b.kind, b.ring]), (sc.lines || []).map((l) => [l.kind, l.width_m, l.points]), (sc.structures || []).map((s) => [s.struct_id, s.x, s.y, s.size_m, s.bearing_deg, s.facing_deg]), !!(typeof THINGS !== 'undefined' && THINGS.told), sc.mulch_rings || 0, treesByFoot(sc), sc.terrain || 0, wild && _wwLows(sc)]);
  if (key !== _BL_GROUND.key) _BL_GROUND = { key, tiles: new Map(), at: _blAt(sc), feet: _blFeet(sc, sc.terrain || null), low: wild ? wildLow(sc) : null };
  const mesh = new THREE.Mesh(_BL.geo || (_BL.geo = _blClump()), _blMat());
  mesh.name = 'blades'; mesh.receiveShadow = true; mesh.frustumCulled = false; mesh.visible = false; mesh.matrixAutoUpdate = false; mesh.raycast = () => {};
  group.add(mesh);
  const year = seasonGround(sc.month), lies = new Set([sc.ground, ...(sc.surfaces || []).map((s) => s.kind)]);      // (a square is made for grass that is there)
  _blades = { mesh, ground: _BL_GROUND, terrain: sc.terrain || null, mean: square.mean, glow: waking ? 0.2 : GROUND_LOOK.lawn.glow, rows: _BL_KINDS.map((k) => {
    const look = GROUND_LOOK[k], made = lies.has(k) && groundSquare(k === wild ? siteSquare(k, sc.month) : waking ? look.asleep : look.of), own = look.tint || [1, 1, 1], turned = groundTints(k)[year] || [1, 1, 1], among = BLADES.kinds[k].light || (typeof TUFTS !== 'undefined' && TUFTS[k] ? TUFTS[k].light : [1, 1, 1]);
    // (Among grass that stands in bunches they are as light as those, or each is a dark tick against them: 02p-tufts.js.)
    return { col: (made || square).mid.toArray().map((v, c) => v * own[c] * turned[c] * among[c]), vary: look.vary, how: [BLADES.kinds[k].lean, k === wild && year !== 'green' ? 0.12 : waking ? 0.45 : year === 'dormant' ? BLADES.kinds[k].dry + 0.2 : BLADES.kinds[k].dry, waking ? 0 : BLADES.kinds[k].seed, 0] };
  }) };
  _BL.last = null;
}

// ── those near the eye ──────────────────────────────────────────────────────

const _BL_MS = 3;                                          // of a frame, for metres the eye has not been near before
function stepBlades(t, still) {
  if (typeof stepLoose === 'function') stepLoose(still);    // and what lies loose there (02s-loose.js)
  const B = _blades; if (!B) return;
  const near = QUALITY > 0 && GROUND_U.uGdNear.value > 0, e = camera.position, reach = BLADES.reach[QUALITY], up = e.y - groundHeightAt(e.x, -e.z, B.terrain), at_ = (r) => (near && up < r ? Math.sqrt(r * r - Math.max(0, up) ** 2) : 0), round = at_(reach), feet = B.ground.feet.length ? at_(reach * BLADES.feet) : 0;
  if (!(round > 0 || feet > 0)) { B.mesh.visible = false; _BL.last = null; return; }
  camera.updateMatrixWorld();
  const now = _BL.last, eye = camera.matrixWorld.elements;
  if (now && now.of === B && now.done && !still && now.fov === camera.fov && now.eye.every((v, i) => Math.abs(v - eye[i]) < 1e-4)) return;
  const u = _BL.u, high = renderer.getDrawingBufferSize(_BL.size || (_BL.size = new THREE.Vector2())).y || 700;
  u.uBlReach.value = reach; u.uBlPixel.value = 0.42 * 2 * Math.tan(camera.fov * Math.PI / 360) / high; u.uBlMean.value = B.mean; u.uBlGlow.value = B.glow;
  B.rows.forEach((r, k) => { u.uBlCol.value[k].fromArray(r.col); u.uBlVary.value[k].fromArray(r.vary); u.uBlHow.value[k].fromArray(r.how); });
  const see = _BL.see || (_BL.see = new THREE.Frustum()), ball = _BL.ball || (_BL.ball = new THREE.Sphere()), ahead = camera.getWorldDirection(_BL.ahead || (_BL.ahead = new THREE.Vector3()));
  see.setFromProjectionMatrix((_BL.m || (_BL.m = new THREE.Matrix4())).multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  // How far the metre at (i, j) is, or null for one that is out of reach or out of the picture. (One that somebody is to have may be wider than the window.)
  const seen = (i, j, r) => {
    const x = i + 0.5, y = j + 0.5, flat = Math.hypot(Math.max(0, Math.abs(x - e.x) - 0.5), Math.max(0, Math.abs(y + e.z) - 0.5));
    if (flat > r) return null;
    ball.center.set(x, e.y - up, -y); ball.radius = 0.95;
    return (still ? (x - e.x) * ahead.x - up * ahead.y + (-y - e.z) * ahead.z < -0.95 : !see.intersectsSphere(ball)) ? null : Math.hypot(flat, Math.max(0, up));
  };
  const at = _BL.geo.attributes.aAt, be = _BL.geo.attributes.aBe, most = BLADES.most[QUALITY], since = performance.now(), want = []; let n = 0, done = true;
  const lay = (tile, m) => { m = Math.min(m, most - n); if (m <= 0) return; at.array.set(m === tile.n ? tile.at : tile.at.subarray(0, m * 4), n * 4); be.array.set(m === tile.n ? tile.be : tile.be.subarray(0, m * 4), n * 4); n += m; };
  if (feet > 0) for (const tile of B.ground.feet) if (seen(tile.i, tile.j, feet) !== null) lay(tile, tile.n);
  if (round > 0) for (let i = Math.floor(e.x - round); i <= e.x + round; i++) for (let j = Math.floor(-e.z - round); j <= -e.z + round; j++) { const far = seen(i, j, round); if (far !== null) want.push([far, i, j]); }
  want.sort((a, b) => a[0] - b[0]);
  for (const [far, i, j] of want) {
    const name = i + ',' + j; let tile = B.ground.tiles.get(name);
    if (!tile) {
      if (!still && performance.now() - since > _BL_MS) { done = false; continue; }
      if (B.ground.tiles.size > 600) B.ground.tiles.clear();
      B.ground.tiles.set(name, tile = _blTile(i, j, B.ground, B.terrain));
    }
    // Those that have gone into the print by here are at the end of its list.
    const least = (far / reach - 0.45) / 0.55; let m = tile.n;
    if (least > 0) { let a = 0, b = m; while (a < b) { const c = (a + b) >> 1; if (tile.own[c] > least) a = c + 1; else b = c; } m = a; }
    lay(tile, m);
  }
  for (const a of [at, be]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; }
  _BL.geo.instanceCount = n; B.mesh.visible = n > 0; B.mesh.userData.count = n;
  _BL.last = { of: B, done, eye: Array.from(eye), fov: camera.fov };
}
function bladesNow() { stepBlades(performance.now(), true); }
