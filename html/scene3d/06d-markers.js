// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── Fly's markers, one drawing for all of them (V4.92, F400) ────────────────
//
// A flower that the flyer can drink from now carries a small warm core, a soft
// glow and a thin ring; a plant its young eat, a green facet and a glow
// (rebuildBeacons, 06-fly.js, whose rule it is which plant gets which). Each of
// those was an object with a look of its own, so that it could breathe and fade
// by itself: a bumble bee over the example park in July had 1,048 flowers, and
// a frame of it 3,800 drawings, two thirds of them these.
//
// Now the facets are one mesh and all the rest is another, and the graphics card
// works out for each one how large it is and how much of it is seen, from the
// moment and from how far off the eye is. All that is left to do here is to put
// them in order, the farthest first, for they are seen through one another; and
// only when the eye has moved.

// In the shader's words: `d` is how far off the eye is; `fade` is 0 at the eye and
// 1 from 1.8 m, for a marker 0.6 m off would fill half the screen; `got` is 1 where its
// nectar has been taken, `host` where it is a plant the young eat; uBeat is the pulse,
// the bob, and the facets' own bob and turn, and aMark.w its own moment in them.
const FLY_MARKS = {
  colours: { CORE: 0xffd75e, GLOW: 0xffc94d, RING: 0xffcf4a, GOT: 0x9fd68a, GREEN: 0x8fe06a },
  facet: { color: 0x6ab04a, roughness: 0.6, emissive: 0x1f4d1a, emissiveIntensity: 0.6, flatShading: true },
  moved: 0.15,             // m the eye goes until they are put in order again
};
const _MK_VERTEX = `
attribute vec4 aMark;
attribute vec2 aIs;
attribute float aPart;
uniform vec4 uBeat;
uniform vec3 uSoft;
varying vec2 vAt;
varying vec4 vMark;
varying float vPart;
#include <common>
#include <fog_pars_vertex>
void main() {
  float got = aIs.x, host = aIs.y, d = distance( cameraPosition, aMark.xyz ), fade = clamp( ( d - 0.7 ) / 1.1, 0.0, 1.0 ), pulse = sin( uBeat.x + aMark.w );
  vec3 at = aMark.xyz;
  float size;
  if ( aPart < 0.5 ) {
    // The glow. Dim near the eye as well, so that a close one never washes the view white.
    size = mix( mix( 0.5 * clamp( d / 6.0, 0.3, 1.0 ) * ( 1.0 + 0.12 * pulse ), 0.45, got ), 0.9 * ( 1.0 + 0.18 * pulse ), host );
    vMark = vec4( mix( mix( GLOW, GOT, got ), GREEN, host ), mix( mix( 0.45 * clamp( d / 5.0, 0.35, 1.0 ), 0.12, got ) * fade, 0.4, host ) );
  } else {
    at.y += 0.08 * ( 1.0 - got ) * sin( uBeat.y + aMark.w );
    if ( aPart < 1.5 ) {
      size = 1.0 - host;
      vMark = vec4( mix( CORE, GOT, got ), mix( 0.95, 0.55, got ) * fade );
    } else {
      // The ring holds a few pixels' width far off, growing a little with the distance, and is gone once its flower is drunk from.
      size = ( 1.0 - got ) * ( 1.0 - host ) * ( 0.34 + min( 0.5, d * 0.022 ) ) * ( 1.0 + 0.08 * pulse );
      vMark = vec4( RING, 0.9 * fade );
    }
  }
  vec4 mvPosition = viewMatrix * vec4( at, 1.0 );
  // Where the garden behind is soft (28p-soft.js) a far one is drawn with it, and goes soft as it does, and a near one over it.
  float behind = smoothstep( uSoft.x, uSoft.y, - mvPosition.z );
  vMark.a *= uSoft.z < 0.5 ? 1.0 : uSoft.z < 1.5 ? behind : 1.0 - behind;
  // A ball is round from anywhere; a glow and a ring are flat, and face the eye.
  mvPosition.xyz += size * ( aPart > 0.5 && aPart < 1.5 ? mat3( viewMatrix ) * position : position );
  gl_Position = projectionMatrix * mvPosition;
  vAt = uv;
  vPart = aPart;
  #include <fog_vertex>
}`;
const _MK_FRAGMENT = `
uniform sampler2D tGlow;
uniform sampler2D tRing;
varying vec2 vAt;
varying vec4 vMark;
varying float vPart;
#include <common>
#include <fog_pars_fragment>
void main() {
  vec4 glow = texture2D( tGlow, vAt ), ring = texture2D( tRing, vAt ), of = vPart < 0.5 ? glow : vPart > 1.5 ? ring : vec4( 1.0 );
  float seen = vMark.a * of.a;
  gl_FragColor = vec4( vMark.rgb * of.rgb, 1.0 );
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
  // A glow adds its light to what is behind it; a core and a ring cover it.
  gl_FragColor = vec4( gl_FragColor.rgb * seen, vPart < 0.5 ? 0.0 : seen );
}`;

const _mkBeat = { value: new THREE.Vector4() }, _mkSoft = { value: new THREE.Vector3(0, 1, 0) };
let _mk = null, _mkTurn = 0;             // {all: [{pos, phase, visited?, host?}], where, is, far, order, from}, of the group that stands

function _mkInstanced(shape, many, wide) {
  const geo = new THREE.InstancedBufferGeometry();
  geo.index = shape.index;
  for (const name in shape.attributes) geo.setAttribute(name, shape.attributes[name]);
  for (const name in wide) geo.setAttribute(name, new THREE.InstancedBufferAttribute(new Float32Array(many * wide[name]), wide[name]));
  geo.instanceCount = many;
  return geo;
}

// What the facets wear, and what all the rest does. One of each for good: a flight ends and another begins, and a month
// changes under the bee, and the program of a look that was thrown away is compiled anew.
let _mkLooks = null;
function markerLooks() {
  if (_mkLooks) return _mkLooks;
  if (!GLOW_TEX) GLOW_TEX = makeGlowTexture();
  if (!HALO_TEX) HALO_TEX = makeHaloTexture();
  const facet = new THREE.MeshStandardMaterial(FLY_MARKS.facet), defines = {};
  facet.onBeforeCompile = (sh) => {
    sh.uniforms.uBeat = _mkBeat;
    sh.vertexShader = 'attribute vec4 aMark;\nuniform vec4 uBeat;\n' + sh.vertexShader.replace('#include <begin_vertex>', `
  float mkC = cos( uBeat.w ), mkS = sin( uBeat.w );
  vec3 transformed = aMark.xyz + vec3( mkC * position.x + mkS * position.z, position.y + 0.05 * sin( uBeat.z + aMark.w ), mkC * position.z - mkS * position.x );`);
  };
  facet.customProgramCacheKey = () => 'fly-facet';
  for (const [name, hex] of Object.entries(FLY_MARKS.colours)) { const c = new THREE.Color(hex); defines[name] = `vec3( ${[c.r, c.g, c.b].map((v) => v.toFixed(6)).join(', ')} )`; }
  const rest = new THREE.ShaderMaterial({ defines, vertexShader: _MK_VERTEX, fragmentShader: _MK_FRAGMENT, fog: true, transparent: true, depthWrite: false,
    uniforms: Object.assign(THREE.UniformsUtils.clone(THREE.UniformsLib.fog), { uBeat: _mkBeat, uSoft: _mkSoft, tGlow: { value: GLOW_TEX }, tRing: { value: HALO_TEX } }),
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
  facet.dispose = rest.dispose = () => {};
  return (_mkLooks = [facet, rest]);
}

// The markers of the plants in `flowers` and `hosts` ({pos, phase, visited}), as they are now.
function flyMarkers(flowers, hosts) {
  const group = new THREE.Group(), [facet, rest] = markerLooks();
  _mk = null;
  if (hosts.length) {
    const geo = _mkInstanced(new THREE.IcosahedronGeometry(0.16, 0), hosts.length, { aMark: 4 });
    hosts.forEach((h, i) => geo.attributes.aMark.setXYZW(i, h.pos.x, h.pos.y, h.pos.z, h.phase));
    group.add(Object.assign(new THREE.Mesh(geo, facet), { name: 'facets' }));
  }
  const all = flowers.concat(hosts.map((h) => ({ pos: h.pos, phase: h.phase, host: true })));
  if (all.length) {
    const part = (shape, n) => { shape.deleteAttribute('normal'); shape.setAttribute('aPart', new THREE.BufferAttribute(new Float32Array(shape.attributes.position.count).fill(n), 1)); return shape; };
    const geo = _mkInstanced(mergeGeometries([part(new THREE.PlaneGeometry(1, 1), 0), part(new THREE.SphereGeometry(0.08, 10, 8), 1), part(new THREE.PlaneGeometry(1, 1), 2)]),
                             all.length, { aMark: 4, aIs: 2 });
    // (After whatever else can be seen through: each was sorted in among it by itself.)
    group.add(Object.assign(new THREE.Mesh(geo, rest), { name: 'markers', renderOrder: 4 }));
    _mk = { all: all, where: geo.attributes.aMark, is: geo.attributes.aIs, far: new Float32Array(all.length), order: all.map((_, i) => i), from: null };
  }
  for (const mesh of group.children) mesh.frustumCulled = false;                      // it is wherever its plants are
  return group;
}

// Which of them the next drawing is of (28p-soft.js): 0 all, 1 those farther than `from` metres, 2 those nearer. Between, each has its share in both.
function markersSoft(from, which) { _mkSoft.value.set(from, 1.4 * from, which); }

// The nectar of one of them has been taken.
function markerDrunk() { if (_mk) _mk.from = null; }

// The moment, from beeStep: and, where the eye has moved, the farthest first.
function markersNow(t, dt) {
  const round = (x) => x % (2 * Math.PI), eye = camera.position;
  _mkTurn = round(_mkTurn + dt * 0.7);
  _mkBeat.value.set(round(t * 0.004), round(t * 0.0035), round(t * 0.003), _mkTurn);
  if (!_mk || (_mk.from && _mk.from.distanceTo(eye) < FLY_MARKS.moved)) return;
  const { all, where, is, far, order } = _mk;
  all.forEach((b, i) => { far[i] = b.pos.distanceToSquared(eye); });
  order.sort((a, b) => far[b] - far[a]);
  order.forEach((n, i) => {
    const b = all[n];
    where.setXYZW(i, b.pos.x, b.pos.y, b.pos.z, b.phase);
    is.setXY(i, b.visited ? 1 : 0, b.host ? 1 : 0);
  });
  where.needsUpdate = is.needsUpdate = true;
  _mk.from = eye.clone();
}
