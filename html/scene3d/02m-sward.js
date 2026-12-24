// html/scene3d/02m-sward.js — the lawn at arm's length (V4.86, F393).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// A lawn is a picture of the 19,000 blades that stand on a square metre of it,
// followed into its depth where the eye is near (02g-ground.js, 02h-groundlook.js).
// A pixel of that picture is 1.2 mm wide. Seen from standing height that is less
// than a pixel of the screen. From half a metre it is two or three, and each is a
// strip of paper stood on edge, as tall as the blade it is a picture of: the grass
// round a plant somebody bent down to look at was a comb.
//
// The blades the picture was taken of are known, every one. So where the eye is
// that near they are drawn themselves, each where its own picture lies, lit by the
// same rule, and what is left of the lawn there is the floor they stand on. Nothing
// moves as one gives way to the other, and no blade is there that was not.
//
// It is still the lawn and not a plant of anybody's (V2.29: tufts scattered over a
// yard were taken for the planting): mown to one height, under the level the
// plants stand on, wherever the ground is lawn, and never past an arm's length.
//
// How a blade can stand under the level and be seen: what is painted on the ground
// writes no depth, but the ground beneath it does, 2 cm down. So each blade is drawn
// where the eye's line to it crosses the level, and a fiftieth of the rest of the way,
// which keeps the nearer blade before the farther: the same place on the screen, and
// in front of the ground. What stands on the lawn is in front of all of them, as it
// was. The lawn marks its own pixels as it is painted (the stencil), and a blade is
// seen through those and no others.

const SWARD = {
  near: [1.2, 1.8],            // metres from the eye: to here every blade is drawn, from there on none
  past: 0.16,                  // and they stand this much farther: they are seen through the level nearer than they are
  close: 0.8,                  // to here each has the fold along its middle
  tiles: 4,                    // how many to a side of the square are drawn or left out together
  most: 16,                    // of one tile, at once
  hid: 0.012,                  // left out: what lies all this much under what is seen from above
  kinds: ['lawn', 'meadow', 'young_meadow'],
};

// What is laid for the picture of `kind`, kept as it is laid: for each blade and straw
// its first corner and one past its last. Null for a ground with none to draw.
function swardKeep(kind, P) {
  const of = GROUND_OF[kind];
  if (!of || of.make !== 'grass') return null;
  const laid = [], wrap = P.wrap;
  P.wrap = (n0, ...rest) => { laid.push(n0, P.n); wrap(n0, ...rest); };
  return laid;
}

// One tile of it as {pos, nor, col, own, fine, flat}: x east and z south of its
// south-west corner, y up from the floor, in metres. `nor` is which way it faces;
// `col` its colour as painted and how high it is, of the square's depth; `own` how far
// across its blade it is, then what is the blade's: its chance of being drawn far off,
// and where in the tile it is rooted (x and north, of its side). `fine` and `flat` are
// the same corners, with the fold along the middle and without. `tops` says how high
// what is seen from above stands, a byte a texel as it comes in the square's `face`,
// `W` to a side; `even` makes a place as light as the square is (02g-ground.js:_gdEven).
function swardTile(P, laid, of, i, j, tops, W, even) {
  const S = of.size, n = SWARD.tiles, s = S / n, deep = of.deep, side = (v) => ((Math.floor(v / S * W) % W) + W) % W;
  const pos = [], nor = [], col = [], own = [], fine = [], flat = [], light = [1, 1, 1], quad = (to, a, b, c, d) => to.push(a, b, c, b, d, c);
  for (let q = 0; q < laid.length; q += 2) {
    const n0 = laid[q], n1 = laid[q + 1], across = P.gra[n0 * 3 + 4] === 0 ? 3 : 2, x = P.pos[(n0 + 1) * 3], y = P.pos[(n0 + 1) * 3 + 1];
    if (Math.max(0, Math.min(n - 1, Math.floor(x / s))) !== i || Math.max(0, Math.min(n - 1, Math.floor(y / s))) !== j) continue;
    let seen = false;
    for (let v = n0; v < n1 && !seen; v++) seen = P.pos[v * 3 + 2] > tops[(side(P.pos[v * 3 + 1]) * W + side(P.pos[v * 3])) * 4 + 3] / 255 * deep - SWARD.hid;
    if (!seen) continue;
    if (even) even(x / S, y / S, light);
    const chance = (q * 0.3090169944) % 1, rx = Math.max(0, Math.min(1, x / s - i)), ry = Math.max(0, Math.min(1, y / s - j));
    const rows = (n1 - n0) / across, use = rows > 2 ? [0, rows >> 1, rows - 1] : [0, rows - 1];
    let was = -1;
    for (const r of use) {
      const at = pos.length / 3;
      for (let c = 0; c < across; c++) {
        const v = (n0 + r * across + c) * 3, l = Math.hypot(P.nor[v], P.nor[v + 1], P.nor[v + 2]) || 1;
        pos.push(P.pos[v] - i * s, P.pos[v + 2], j * s - P.pos[v + 1]);
        nor.push(P.nor[v] / l, P.nor[v + 2] / l, -P.nor[v + 1] / l, 0);
        own.push(P.gra[v + 1] * 0.5 + 0.5, chance, rx, ry);
        for (let k = 0; k < 3; k++) col.push(Math.min(1, P.col[v + k] * light[k]));
        col.push(Math.max(0, Math.min(1, P.pos[v + 2] / deep)));
      }
      if (was >= 0) { for (let c = 0; c + 1 < across; c++) quad(fine, was + c, was + c + 1, at + c, at + c + 1); quad(flat, was, was + across - 1, at, at + across - 1); }
      was = at;
    }
  }
  return { pos, nor, col, own, fine, flat };
}

// ── the look ────────────────────────────────────────────────────────────────

const _SW_VERT = `attribute vec4 aSwNor, aSwCol, aSwOwn; attribute vec2 aSwSlope;
varying vec4 vSwCol; varying vec3 vGdW, vSwUp, vSwNor; varying float vSwAcross;
uniform vec4 uGdSize; uniform vec2 uGdStand;
`;
const _SW_UP = 'vec3 objectNormal = vec3( - aSwSlope.x, 1.0, - aSwSlope.y );';
const _SW_AT = `vec3 swP = vec3( position.x, dot( aSwSlope, position.xz ) - uGdSize.y + position.y, position.z ), swO = cameraPosition - instanceMatrix[ 3 ].xyz;
float swH = max( 0.02, swO.y - dot( aSwSlope, swO.xz ) );
vec3 transformed = mix( swO + ( swP - swO ) * ( swH / ( swH + uGdSize.y - position.y ) ), swP, 0.02 );
vec2 swR = vec2( aSwOwn.z, - aSwOwn.w ) / ( uGdSize.x * SW_TILES );
if ( aSwOwn.y < smoothstep( uGdStand.x, uGdStand.y, distance( swO, vec3( swR.x, dot( aSwSlope, swR ), swR.y ) ) ) ) transformed = swO;      // not this one, from here
vGdW = instanceMatrix[ 3 ].xyz + swP; vSwUp = vec3( - aSwSlope.x, 1.0, - aSwSlope.y ); vSwNor = aSwNor.xyz; vSwCol = aSwCol; vSwAcross = aSwOwn.x * 2.0 - 1.0;
`;
const _SW_PARS = `varying vec4 vSwCol; varying vec3 vSwUp, vSwNor; varying float vSwAcross;
`;
const _SW_MAP = `
vec3 gdV = normalize( cameraPosition - vGdW ), gdN = normalize( vSwUp ), gdT = normalize( vec3( 1.0, 0.0, 0.0 ) - gdN * gdN.x ), gdB = cross( gdN, gdT ), gdL = vec3( 0.0, 1.0, 0.0 );
#if NUM_DIR_LIGHTS > 0
gdL = inverseTransformDirection( directionalLights[ 0 ].direction, viewMatrix );
#endif
vec2 gdM = vec2( vGdW.x, - vGdW.z ), gdAt = gdM * uGdSize.x;
vec3 gdEye = vec3( dot( gdV, gdT ), dot( gdV, gdB ), max( dot( gdV, gdN ), 0.03 ) ), gdRay = vec3( dot( gdL, gdT ), dot( gdL, gdB ), dot( gdL, gdN ) );
vec3 swN = normalize( vSwNor ); if ( dot( swN, gdV ) < 0.0 ) swN = - swN;
vec3 gdTilt = vec3( dot( swN, gdT ), dot( swN, gdB ), dot( swN, gdN ) );
float gdHigh = vSwCol.a, gdReached = gdReach( gdAt, gdHigh, gdRay, 0.0 ), gdCos = dot( gdTilt, gdRay ), gdClose = 1.0, gdShineBy = 1.0;
vec4 gdFace = textureLod( uGdFace, gdAt, 1.0 ), gdColour = vec4( pow( vSwCol.rgb, vec3( 2.2 ) ), 1.0 );
gdSun = gdReached * ( max( gdCos, 0.0 ) + uGdSize.z * max( - gdCos, 0.0 ) );
gdSky = gdFace.b * mix( 0.35, 1.0, smoothstep( - 0.6, 0.0, gdHigh - gdFace.a ) );
// The threads that run along it, where it is wide enough on the screen to have any.
gdColour.rgb *= 1.0 + 0.1 * cos( vSwAcross * 19.0 ) * ( 1.0 - smoothstep( 0.05, 0.16, fwidth( vSwAcross ) ) );
GD_SLOW
gdSky *= texture2D( uGdShade, ( gdM - uGdShadeBox.xy ) * uGdShadeBox.zw ).r;
diffuseColor *= gdColour;
gdNormal = normalize( mix( gdN, swN, 0.75 ) );
GD_GLOW
`;

// The blades of `kind` as `lawn`, its own material, has them: the same picture, the
// same light, and the same colour, which turns with the year.
function _swMaterial(kind, lawn, made) {
  const mat = groundLit(new THREE.MeshStandardMaterial({ roughness: 1, side: THREE.DoubleSide, stencilWrite: true, stencilFunc: THREE.EqualStencilFunc, stencilRef: swardMark(kind) }),
                        made, GROUND_LOOK[kind], 0, false, { vert: _SW_VERT, up: _SW_UP, at: _SW_AT.replace('SW_TILES', SWARD.tiles.toFixed(1)), pars: _SW_PARS, map: _SW_MAP });
  mat.color = lawn.color;
  mat.userData.look = 'sward';
  return mat;
}

// ── where the eye is ────────────────────────────────────────────────────────

// What a lawn writes on its own pixels: 0 is everything else that is painted.
function swardMark(kind) { return SWARD.kinds.indexOf(kind) + 1; }

let _sward = null;                 // {scene, kinds: [{kind, up, made, mat, tiles, rings}], group, last}
const _swFrustum = new THREE.Frustum(), _swLook = new THREE.Matrix4(), _swBall = new THREE.Sphere(), _swPut = new THREE.Matrix4();

// The lawns of this scene, asked once a push.
function _swScene(sc) {
  if (_sward && _sward.group) scene.remove(_sward.group);
  const S = _sward = { scene: sc, kinds: [], group: null };
  if (!sc || QUALITY === 0 || seasonSnow(sc.month) || typeof groundSquare !== 'function') return S;
  for (const kind of SWARD.kinds) {
    const rings = (sc.surfaces || []).filter((s) => s.kind === kind && s.ring && s.ring.length > 2 && !(s.lift_m > 0)).map((s) => s.ring);
    if (!rings.length) continue;
    const lawn = siteMat(kind, sc.month), made = lawn.userData.made;
    if (!made || !made.laid) continue;
    S.kinds.push({ kind, made, rings, up: _SITE_LIFT_M * (SURFACE_LOOK[kind].rank + 1), mat: _swMaterial(kind, lawn, made), meshes: [] });
  }
  if (S.kinds.length) { S.group = new THREE.Group(); S.group.name = 'sward'; scene.add(S.group); }
  return S;
}

// A square's tiles, one more at each call until all are cut: a few thousandths of a
// second each. True when they are all there; what they were cut from is let go.
function _swTiles(made, all) {
  const n = SWARD.tiles, had = made.tiles || (made.tiles = []), { P, laid } = made.laid;
  while (had.length < n * n) {
    const k = had.length, t = swardTile(P, laid, made.of, k % n, k / n | 0, made.face.image.data, made.face.image.width, made.even), byte = (a) => new THREE.BufferAttribute(Uint8Array.from(a, (v) => Math.round(v * 255)), 4, true);
    had.push({ position: new THREE.Float32BufferAttribute(t.pos, 3), aSwNor: new THREE.BufferAttribute(Int8Array.from(t.nor, (v) => Math.round(v * 127)), 4, true),
               aSwCol: byte(t.col), aSwOwn: byte(t.own), index: [t.flat, t.fine].map((i) => new THREE.Uint16BufferAttribute(i, 1)) });
    if (!all && had.length < n * n) return false;
  }
  if (P) made.laid = { P: null, laid: null };
  return true;
}

// From the loop, each frame (08-modes.js, typeof-guarded), and for a still.
function stepSward(t, still) {
  const S = _sward && _sward.scene === lastSceneObj ? _sward : _swScene(lastSceneObj);
  GROUND_U.uGdStand.value.set(-2, -1);
  if (!S.kinds.length) return 0;
  S.group.visible = false;
  if (!(GROUND_U.uGdNear.value > 0)) return 0;
  const e = camera.position, high = e.y - groundHeightAt(e.x, -e.z, lastTerrain), reach = SWARD.near[1] + SWARD.past;
  let ready = true, drawn = 0;
  for (const K of S.kinds) ready = _swTiles(K.made, still) && ready;
  if (!ready || !(high > 0) || high >= SWARD.near[1]) return 0;
  camera.updateMatrixWorld();
  _swFrustum.setFromProjectionMatrix(_swLook.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  for (const K of S.kinds) {
    const n = SWARD.tiles, s = K.made.size / n, r = s * 0.71, x = e.x, y = -e.z, near = [];
    for (let J = Math.floor((y - reach) / s); J <= Math.floor((y + reach) / s); J++) for (let I = Math.floor((x - reach) / s); I <= Math.floor((x + reach) / s); I++) {
      const cx = (I + 0.5) * s, cy = (J + 0.5) * s, ground = groundHeightAt(cx, cy, lastTerrain) + K.up;
      const dx = Math.max(0, Math.abs(cx - x) - s / 2), dy = Math.max(0, Math.abs(cy - y) - s / 2), d = dx * dx + dy * dy + (e.y - ground) * (e.y - ground);
      if (d > reach * reach) continue;
      _swBall.center.set(cx, ground, -cy); _swBall.radius = r + SWARD.past;
      if (!_swFrustum.intersectsSphere(_swBall) || !_swOn(K, I, J, s)) continue;
      near.push([d, I, J, ground]);
    }
    near.sort((a, b) => a[0] - b[0]);
    for (const m of K.meshes) if (m) m.count = 0;
    for (const [d, I, J, ground] of near) {
      const fine = QUALITY > 1 && d < SWARD.close * SWARD.close ? 1 : 0, k = (((J % n) + n) % n) * n + (((I % n) + n) % n), m = K.meshes[k * 2 + fine] || _swMesh(S, K, k, fine);
      if (m.count >= SWARD.most) continue;
      const cx = (I + 0.5) * s, cy = (J + 0.5) * s, sx = (groundHeightAt(cx + s / 2, cy, lastTerrain) - groundHeightAt(cx - s / 2, cy, lastTerrain)) / s, sz = (groundHeightAt(cx, cy - s / 2, lastTerrain) - groundHeightAt(cx, cy + s / 2, lastTerrain)) / s;
      m.setMatrixAt(m.count, _swPut.makeTranslation(I * s, ground - sx * s / 2 + sz * s / 2, -J * s));
      m.geometry.attributes.aSwSlope.setXY(m.count, sx, sz); m.count++; drawn++;
      m.instanceMatrix.needsUpdate = m.geometry.attributes.aSwSlope.needsUpdate = true;
    }
    for (const m of K.meshes) if (m) m.visible = m.count > 0;
  }
  S.group.visible = drawn > 0;
  GROUND_U.uGdStand.value.set(...SWARD.near);
  return drawn;
}

// One tile's blades, wherever it lies near the eye.
function _swMesh(S, K, k, fine) {
  const { index, ...own } = K.made.tiles[k], g = new THREE.BufferGeometry();
  for (const name in own) g.setAttribute(name, own[name]);
  g.setAttribute('aSwSlope', new THREE.InstancedBufferAttribute(new Float32Array(SWARD.most * 2), 2)); g.setIndex(index[fine]);
  const m = K.meshes[k * 2 + fine] = new THREE.InstancedMesh(g, K.mat, SWARD.most);
  m.frustumCulled = false; m.receiveShadow = true; m.renderOrder = SITE_ORDER + _SITE_UP - 0.45;      // over what is painted, under fallen leaves
  m.name = 'sward'; S.group.add(m);
  return m;
}

// Whether any of a tile lies on a lawn of its kind; kept, a yard at a time.
function _swOn(K, I, J, s) {
  const on = K.on || (K.on = new Map()), key = I * 65536 + J;
  if (!on.has(key)) {
    let any = false;
    for (let q = 0; q < 9 && !any; q++) { const x = (I + (q % 3) / 2) * s, y = (J + (q / 3 | 0) / 2) * s; any = K.rings.some((r) => _inRing(x, y, r)); }
    on.set(key, any || K.rings.some((r) => r.some(([x, y]) => x >= I * s && x <= (I + 1) * s && y >= J * s && y <= (J + 1) * s)));
  }
  return on.get(key);
}

// For a still and a probe: whatever is near now.
function swardNow() { return stepSward(0, true); }

if (typeof window !== 'undefined') {
  window.stepSward = stepSward;
  window.swardNow = swardNow;
}
if (typeof module !== 'undefined') module.exports = { SWARD, swardKeep, swardTile };
