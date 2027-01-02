// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.

// ── The shadow of the insect one flies as (V5.47, F118) ─────────────────────
// Design principle P5 (perception is constructed, not received) — see
// docs/DESIGN_PHILOSOPHY.md.
//
// The V3.98 review: nothing says how high over the plants one flies. What says it
// out of doors is one's own shadow: far off and faint on the lawn below, and nearer and
// darker until the two meet on the petal. The sun's shadow map cannot draw it (one dot
// of it is as wide as a bee, 01e-light.js), and a disc on the ground lies under the bed
// and not on it, which is where one looks.
//
// So each thing that the sun lights works out for itself whether the insect stands
// between it and the sun: a body, which is a line with a width, and four wings, which are
// ovals that lie as the wings do at that moment. That is sums and no drawing, and it falls
// on whatever there is: lawn, leaf, petal, wall. The sun is half a degree across, so an edge
// that is thrown a metre is nine millimetres wide, and a bee's shadow is gone from two or
// three metres on; a big butterfly's is not. Nothing of it is a choice but how clear a
// bee's wings are.
//
// It is added to three.js's own text for a light from far off, which every surface that is lit
// has in it, and its numbers are one list that all of them read. In every other door, and in
// every picture that is not the eye's own (a plant photographed for its card), the
// first number is nought and nothing is worked out.

const FLYER_SHADE = {
  on: true,
  sun: 0.0047,                                         // half the sun's width, by how far off it is
  eye: 0.0007,                                         // no edge is finer than about a dot of the screen
  wings: { bee: 0.35, butterfly: 0.95, moth: 0.95 },   // how much of the sunlight its wings keep: a bee's are clear
  plate: 1.32,                                         // how far a wing reaches, by how far the corners of its plate are spread
};
// The eye's own view, in metres, four numbers each: [the insect's middle, how far it reaches: 0 is none], its head, its
// tail [and half its width], and of each wing its middle [and how much it keeps], half its length and half its width.
const _fsU = new Float32Array(60);

THREE.ShaderChunk.lights_pars_begin += `
uniform vec4 uFlyer[ 15 ];
// How much of the sun's light the insect lets through to \`at\`, in the eye's own view.
float flyerLets( const in vec3 at, const in vec3 sun ) {
  vec3 to = uFlyer[ 0 ].xyz - at;
  float reach = uFlyer[ 0 ].w, up = dot( to, sun ), eye = ${FLYER_SHADE.eye} * length( at ) + 1e-5, edge = max( up, 0.0 ) * ${FLYER_SHADE.sun} + eye;
  vec3 off = to - up * sun;
  if ( up < 0.0 || dot( off, off ) > ( reach + edge ) * ( reach + edge ) ) return 1.0;
  // Its body: the line from its head to its tail, as the sun sees it.
  vec3 a = uFlyer[ 1 ].xyz - at, ab = uFlyer[ 2 ].xyz - at;
  a -= dot( a, sun ) * sun; ab -= dot( ab, sun ) * sun; ab -= a;
  // (Where the sun's width is more than its own, the shade is as much wider as it is fainter: what it keeps is the same.)
  float wide = uFlyer[ 2 ].w, far = max( wide, edge ), long_ = length( ab ), lets = 1.0;
  float part = wide * ( 1.57 * wide + long_ ) / ( far * ( 1.57 * far + long_ ) );
  a += clamp( - dot( a, ab ) / max( dot( ab, ab ), 1e-12 ), 0.0, 1.0 ) * ab;
  lets -= part * ( 1.0 - smoothstep( abs( wide - edge ), wide + edge, length( a ) ) );
  // Its wings: where the ray to the sun goes through the plane of each.
  for ( int i = 3; i < 15; i += 3 ) {
    vec3 u = uFlyer[ i + 1 ].xyz, v = uFlyer[ i + 2 ].xyz, n = cross( u, v );
    float uu = dot( u, u ), vv = dot( v, v ), d = dot( sun, n );
    if ( abs( d ) > 0.02 * sqrt( uu * vv ) ) {                       // (edge on to the sun it throws none)
      vec3 c = uFlyer[ i ].xyz - at;
      float t = dot( c, n ) / d, by = max( t, 0.0 ) * ${FLYER_SHADE.sun} + eye, k = by / sqrt( min( uu, vv ) );
      vec3 q = t * sun - c;
      float e = length( vec2( dot( q, u ) / uu, dot( q, v ) / vv ) );
      lets *= 1.0 - uFlyer[ i ].w * min( 1.0, abs( d ) / ( by * by ) ) * ( 1.0 - smoothstep( abs( 1.0 - k ), 1.0 + k, e ) );
    }
  }
  // (Nothing within its own reach: it does not stand in its own light.)
  return mix( 1.0, lets, smoothstep( reach, 1.3 * reach, length( to ) ) );
}
`;
THREE.ShaderChunk.lights_fragment_begin = THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );',
  '$&\n\t\tif ( uFlyer[ 0 ].w > 0.0 ) directLight.color *= flyerLets( geometryPosition, directLight.direction );');
// (A list of this kind is handed to every look as itself and not as a copy.)
for (const kind of ['physical', 'standard', 'lambert', 'phong', 'toon']) THREE.ShaderLib[kind].uniforms.uFlyer = { value: _fsU };

// How its body and its wings lie, from where their corners are: each is an oval as wide as those are spread.
const _fsV = new THREE.Vector3(), _fsM = new THREE.Matrix4(), _fsN = new THREE.Matrix4();
// Of all that hangs on `root` and is not in `wings`, in the frame of `root`; or of one mesh in its own.
function _fsSpread(root, wings) {
  const into = new THREE.Matrix4().copy(root.matrixWorld).invert(), m = new THREE.Matrix4(), one = new THREE.Matrix4();
  let n = 0, x = 0, y = 0, z = 0, xx = 0, yy = 0, zz = 0, xz = 0;
  const put = (v) => { n++; x += v.x; y += v.y; z += v.z; xx += v.x * v.x; yy += v.y * v.y; zz += v.z * v.z; xz += v.x * v.z; };
  const walk = (o) => {
    if (wings && wings.has(o)) return;
    const P = o.isMesh && o.geometry.attributes.position;
    if (P) {
      m.multiplyMatrices(into, o.matrixWorld);
      if (o.isInstancedMesh) for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, one); put(_fsV.setFromMatrixPosition(one).applyMatrix4(m)); }      // (its hairs)
      else for (let i = 0; i < P.count; i++) put(_fsV.fromBufferAttribute(P, i).applyMatrix4(m));
    }
    if (wings) o.children.forEach(walk);
  };
  walk(root);
  if (!n) return null;
  x /= n; y /= n; z /= n;
  return { at: new THREE.Vector3(x, y, z), xx: Math.max(1e-12, xx / n - x * x), yy: Math.max(1e-12, yy / n - y * y), zz: Math.max(1e-12, zz / n - z * z), xz: xz / n - x * z };
}
function _fsParts(root, kind) {
  const joints = new Set((root.userData.wings || []).map((w) => w.pivot)), plates = [];
  root.updateWorldMatrix(true, true);
  for (const joint of joints) joint.traverse((o) => { if (o.isMesh && plates.length < 4) plates.push(o); });
  const b = _fsSpread(root, joints);
  if (!b) return null;
  // (The corners of a ball lie at 0.58 of its half width from its middle, as they are spread.)
  const half = 1.73 * Math.sqrt(b.zz), wide = 1.73 * Math.sqrt(Math.min(b.xx, b.yy)), ends = Math.max(0, half - wide);
  return { body: [new THREE.Vector3(b.at.x, b.at.y, b.at.z - ends), new THREE.Vector3(b.at.x, b.at.y, b.at.z + ends)], wide: wide,
    wings: plates.map((plate) => {
      // (A wing is a plate that lies level in its own frame, with the wing painted on it: an oval of as much as that is.)
      const w = _fsSpread(plate), turn = 0.5 * Math.atan2(2 * w.xz, w.xx - w.zz), c = Math.cos(turn), s = Math.sin(turn), mid = (w.xx + w.zz) / 2, far = Math.hypot((w.xx - w.zz) / 2, w.xz);
      const long = FLYER_SHADE.plate * Math.sqrt(mid + far), across = FLYER_SHADE.plate * Math.sqrt(Math.max(1e-12, mid - far));
      return { plate: plate, at: w.at, u: new THREE.Vector3(c * long, 0, s * long), v: new THREE.Vector3(-s * across, 0, c * across), keeps: FLYER_SHADE.wings[kind] || 0.5 };
    }) };
}
// Where they are, as `eye` sees them. (Whether it is to be seen in this very picture is not asked: the garden of a
// soft frame is drawn without it, 28p-soft.js, and has its shadow in it.)
function flyerShadeFor(eye) {
  _fsU[3] = 0;
  if (!FLYER_SHADE.on || !beeMode || !beeAvatar) return;
  const U = beeAvatar.userData, parts = U.shade || (U.shade = _fsParts(beeAvatar, beeKind) || { body: null });
  if (!parts.body) return;
  const put = (i, v) => { _fsU[i] = v.x; _fsU[i + 1] = v.y; _fsU[i + 2] = v.z; };
  const view = eye.matrixWorldInverse, of = _fsM.multiplyMatrices(view, beeAvatar.matrixWorld), size = of.getMaxScaleOnAxis(), mid = new THREE.Vector3().setFromMatrixPosition(of);
  let reach = 0;
  for (const i of [0, 1]) { _fsV.copy(parts.body[i]).applyMatrix4(of); put(4 + 4 * i, _fsV); reach = Math.max(reach, _fsV.distanceTo(mid) + parts.wide * size); }
  _fsU[11] = parts.wide * size;
  for (let i = 0; i < 4; i++) {
    const w = parts.wings[i], at = 12 + 12 * i;
    _fsU.fill(0, at, at + 12);
    if (!w) continue;
    const m = _fsN.multiplyMatrices(view, w.plate.matrixWorld);
    _fsV.copy(w.at).applyMatrix4(m); put(at, _fsV); _fsU[at + 3] = w.keeps;
    const far = _fsV.distanceTo(mid);
    // (A direction, with its length: the joint may be larger or smaller than a metre.)
    for (const [k, d] of [[4, w.u], [8, w.v]]) { const e = m.elements; put(at + k, _fsV.set(e[0] * d.x + e[8] * d.z, e[1] * d.x + e[9] * d.z, e[2] * d.x + e[10] * d.z)); if (k === 4) reach = Math.max(reach, far + _fsV.length()); }
  }
  put(0, mid); _fsU[3] = reach;
}
// (three.js calls these when everything has its place, just before it draws, and when it has drawn.)
scene.onBeforeRender = (r, s, eye) => { if (eye !== camera) return; flyerShadeFor(eye); if (typeof lamplightFor === 'function') lamplightFor(eye); };
scene.onAfterRender = () => { _fsU[3] = 0; if (typeof _llU !== 'undefined') _llU[3] = 0; };
