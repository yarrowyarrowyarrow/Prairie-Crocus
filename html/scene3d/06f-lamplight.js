// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.

// ── The light that falls out of a window (V5.49, F591) ──────────────────────
// Design principle P5 (perception is constructed, not received) — see
// docs/DESIGN_PHILOSOPHY.md.
//
// A house was black by night. Somewhat more than half its windows have a lamp on behind them
// since V5.49 (02q-house.js), and a lit window throws light: on the snow under it, on the
// bed along the wall, on whoever stands there. A lamp of three.js's own for each of them
// would be another program for every plant in the yard; and a pale patch laid on the ground
// would lie under the plants and light none of them.
//
// So each thing that is lit works it out for itself, as it does the shadow of the insect
// one flies as (06e-flyershade.js): a window is a small sheet that shines, most straight
// ahead and nothing along its own wall. That is a sum for each of the eight nearest the eye, and only when
// one is on: by day, in a house with no outline round it, and in every picture that is not the
// eye's own (a plant photographed for its card) the first number is nought and nothing is worked out.
//
// How much light comes out is an estimate, to look right beside this viewer's moon, which is
// brighter than the real one so that a yard can be seen at all. It goes through what stands in
// its way, for nothing here casts a shadow. But the floor of a raised deck keeps it off the ground
// under it, which was lit through the boards: each lamp knows how far a floor before it goes.

const LAMPLIGHT = {
  on: true,
  most: 8,                 // how many windows are worked out at once
  out: 11,                 // how strong a bare window of a square metre is
  reach: 9.5,              // metres: nothing of it farther off
  full: 0.75,              // what stands close to a window is less bright than the sum says, or a neighbour's pale wall two metres off outshone the house
  ease: 2,                 // metres over which the ninth nearest takes over from the eighth
};
// In the eye's own view, twelve numbers each: where a window's middle is [and how strong it is: nought is none, and none
// after it], which way it looks out [and nothing], and the deck before it (_hsShines, 02q-house.js), or noughts.
const _llU = new Float32Array(12 * LAMPLIGHT.most);

THREE.ShaderChunk.lights_pars_begin += `
uniform vec4 uLamplight[ ${3 * LAMPLIGHT.most} ];
// What falls out of the windows on a face at \`at\` that looks along \`n\`, in the eye's own view.
vec3 lamplight( const in vec3 at, const in vec3 n ) {
  float got = 0.0;
  for ( int i = 0; i < ${3 * LAMPLIGHT.most}; i += 3 ) {
    float strong = uLamplight[ i ].w;
    if ( strong <= 0.0 ) break;
    vec3 to = uLamplight[ i ].xyz - at;
    float r2 = dot( to, to );
    vec3 ahead = uLamplight[ i + 1 ].xyz;
    vec4 deck = uLamplight[ i + 2 ];
    float ends = max( 1.0 - r2 * ${(1 / LAMPLIGHT.reach ** 2).toFixed(5)}, 0.0 ), out_ = - dot( to, ahead );
    if ( deck.y > 0.0 && out_ > 0.0 ) {
      // How far along the way there the floor ends, seen from above; and from how high in the window one would see past its edge.
      vec3 up = viewMatrix[ 1 ].xyz;
      float side = - dot( to, cross( up, ahead ) ), under = dot( to, up ) - deck.x - 0.06;
      float k = min( deck.y / out_, ( side > 0.0 ? deck.z : deck.w ) / max( abs( side ), 0.001 ) );
      strong *= 1.0 - clamp( under * k / ( max( 1.0 - k, 0.001 ) * 2.0 * deck.x ), 0.0, 1.0 );
    }
    got += strong * ends * ends * max( out_, 0.0 ) * max( dot( to, n ), 0.0 ) / ( r2 * ( r2 + 0.5 ) );
  }
  return got / ( 1.0 + ${LAMPLIGHT.full.toFixed(2)} * got ) * vec3( 1.0, 0.66, 0.34 );
}
`;
THREE.ShaderChunk.lights_fragment_begin += `
if ( uLamplight[ 0 ].w > 0.0 ) reflectedLight.directDiffuse += lamplight( geometryPosition, geometryNormal ) * BRDF_Lambert( material.diffuseColor );
`;
for (const kind of ['physical', 'standard', 'lambert', 'phong', 'toon']) THREE.ShaderLib[kind].uniforms.uLamplight = { value: _llU };

// How far a lamp is on that is put on at `at` (aPane's fourth number, 02q-house.js, which says the same to its glass).
function lampOn(at) { return at > 0 ? THREE.MathUtils.smoothstep(houseLamps.value, at - 0.1, at) : 0; }
// Those that matter to `eye`: the nearest, and the farthest of them faintly, so that none comes or goes at once.
const _llV = new THREE.Vector3();
function lamplightFor(eye) {
  _llU[3] = 0;
  const all = LAMPLIGHT.on && houseLamps.value > 0 && designGroup && designGroup.userData.lamps;
  if (!all || !all.length) return;
  const at = eye.getWorldPosition(_llV), near = [];
  for (const w of all) {
    const on = lampOn(w.at); if (!on) continue;
    near.push([Math.hypot(at.x - w.x, at.y - w.y, at.z - w.z), w, on]);
  }
  near.sort((a, b) => a[0] - b[0]);
  const n = Math.min(near.length, LAMPLIGHT.most), next = near.length > n ? near[n][0] : Infinity, e = eye.matrixWorldInverse.elements;
  for (let i = 0; i < n; i++) {
    const [far, w, on] = near[i], o = 12 * i;
    for (let k = 0; k < 3; k++) { _llU[o + k] = e[k] * w.x + e[k + 4] * w.y + e[k + 8] * w.z + e[k + 12]; _llU[o + 4 + k] = e[k] * w.nx + e[k + 8] * w.nz; }
    _llU[o + 3] = LAMPLIGHT.out * w.strong * on * Math.min(1, (next - far) / LAMPLIGHT.ease);
    for (let k = 0; k < 4; k++) _llU[o + 8 + k] = w.deck ? w.deck[k] : 0;
  }
  if (n < LAMPLIGHT.most) _llU[12 * n + 3] = 0;
}
