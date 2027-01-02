// html/scene3d/02h-groundlook.js — how the ground takes the light (V4.81, F393).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// 02g-ground.js builds a square of each ground and says, for every millimetre,
// its colour, which way it faces and how high it stands. This lays them over the
// yard, four things a painted sheet does not have:
//
//   * **Depth, near the eye.** The eye's line is followed down among the blades
//     until it meets one, and the sun's back up from there: a crumb has a lit
//     side, a dark side and a shadow. Past a few steps a blade is thinner than
//     a pixel, and what is drawn is the mean of all that, taken from the same
//     square (`groundMeans`), so nothing changes where one gives way to the
//     other.
//   * **Light through a lawn.** Looking toward the sun, grass glows.
//   * **Slow changes.** A square is even, or its middle would show as a grid
//     across the yard; tufts, patches and hues are laid over it, at sizes that
//     share no measure with it.
//   * **What stands on it.** Under a shrub and along a wall there is less sky.
//     One picture of the yard from above says how much (`groundShade`).
//
// And two things at an edge: grass hangs over a bed's (`buildFringe`), and a
// road has a gutter, a sidewalk its joints (the `run` of a street). A slab of
// concrete has its own, along its own sides (`slabRun`, V5.37), and a walk that bends
// one to each stretch (`stripSlabs`, V5.40).
//
// Stylised detail and winter keep the painted look (02c-site.js).

// How each changes over the yard: by the hand's breadth, by the step, and in
// hue; how much it shines; and `glow`, light through it when the sun is ahead.
// `tint` makes one square serve another ground of the same stuff, `run` is what
// is marked on it, `cut` one that lets what is under it show, and `placed` one laid
// piece by piece (stonesLaid).
const GROUND_LOOK = {
  lawn:        { of: 'lawn', asleep: 'lawn_asleep', vary: [0.14, 0.1, 0.42], shine: 0.05, glow: 0.5, turf: [1.72, 0.03, 1] },
  quiet_lawn:  { of: 'lawn', asleep: 'lawn_asleep', tint: [1.78, 1.53, 1.94], vary: [0.07, 0.1, 0.25], shine: 0.03, glow: 0.35, stage: true },      // round the yard, out to the haze
  bed:         { of: 'bed', vary: [0.18, 0.28, 0], shine: 0, glow: 0 },
  mulch:       { of: 'mulch', vary: [0.1, 0.14, 0], shine: 0.02, glow: 0 },
  road:        { of: 'road', vary: [0.05, 0.12, 0], shine: 0.05, glow: 0, run: 1 },
  sidewalk:    { of: 'sidewalk', vary: [0.05, 0.1, 0.04], shine: 0.02, glow: 0, run: 2 },
  meadow:      { of: 'meadow', asleep: 'lawn_asleep', vary: [0.16, 0.22, 0.45], shine: 0.04, glow: 0.45 },
  young_meadow: { of: 'meadow', asleep: 'lawn_asleep', tint: [1.12, 1.03, 0.8], vary: [0.2, 0.26, 0.7], shine: 0.03, glow: 0.35 },
  seeded:      { of: 'lawn_asleep', tint: [1.0, 0.86, 0.76], vary: [0.1, 0.16, 0.2], shine: 0.02, glow: 0 },
  // What else is laid or left in a yard, of the same few squares and four more.
  concrete:    { of: 'sidewalk', vary: [0.05, 0.1, 0.04], shine: 0.02, glow: 0, run: 3 },
  asphalt:     { of: 'road', vary: [0.05, 0.16, 0], shine: 0.05, glow: 0 },      // a driveway's: a street's stuff, and none of its marks (V5.37)
  flagstone:   { of: 'flagstone', vary: [0.04, 0.1, 0.06], shine: 0.03, glow: 0 },
  pavers:      { of: 'pavers', vary: [0.07, 0.2, 0.08], shine: 0.02, glow: 0 },
  deck:        { of: 'deck', vary: [0.04, 0.12, 0.05], shine: 0.03, glow: 0, sunk: 0.2 },      // a gap is narrower than one step of the eye's way down: straight, by its colour (V5.12)
  gravel:      { of: 'gravel', vary: [0.06, 0.12, 0.04], shine: 0.02, glow: 0 },
  stepping_stones: { of: 'stepping_stones', vary: [0.05, 0.08, 0.05], shine: 0.02, glow: 0, cut: true, placed: true },
  wood_chips:  { of: 'mulch', tint: [1.4, 1.7, 2.0], vary: [0.1, 0.14, 0], shine: 0.02, glow: 0 },
  bare:        { of: 'bed', tint: [3.3, 3.2, 2.7], vary: [0.1, 0.16, 0], shine: 0, glow: 0 },
  snow:        { of: 'snow', vary: [0.03, 0.05, 0.06], shine: 0.04, glow: 0.12, steep: true },      // 02j-snow.js
  field:       { of: 'snow', vary: [0.03, 0.05, 0.06], shine: 0.04, glow: 0.12, stage: true },      // the same, out to the haze
  roof:        { of: 'snow', vary: [0.03, 0.05, 0.06], shine: 0.04, glow: 0.08, high: true },      // and over the ground, where nothing stands on it
  rain_garden: { of: 'bed', tint: [1.1, 1.4, 0.95], vary: [0.12, 0.2, 0.2], shine: 0, glow: 0 },
  rain_floor:  { of: 'bed', tint: [0.72, 0.92, 0.66], vary: [0.12, 0.2, 0.2], shine: 0.02, glow: 0 },
};
// What a lawn and a meadow turn to as their year goes, over their own squares'.
const GROUND_TINT = {
  lawn: { dormant: [1.22, 0.93, 0.86], waking: [0.98, 0.97, 1.16] },      // October: yellowing, still green
  meadow: { green: [0.74, 0.86, 0.7], dormant: [0.94, 0.89, 0.9], waking: [1.0, 0.94, 1.1] },     // duller than a watered lawn; cured, then bleached by its winter
  // Round the yard: the yard's own that month, a third of the way to a pale green, or in spring to straw.
  quiet_lawn: { dormant: [1.0, 0.85, 0.96], waking: [0.72, 0.87, 0.9] },
};

// Shared by every ground: whether the near is followed (28-adapt.js turns it off
// on a machine that cannot keep up), the slow changes, and the yard's shade.
const GROUND_U = { uGdNear: { value: 1 }, uGdWide: { value: null }, uGdTurf: { value: null }, uGdShade: { value: null }, uGdShadeBox: { value: new THREE.Vector4(0, 0, 1, 1) } };

// Slow changes, four of them in one picture that repeats: patches, hue, what is
// between, and tufts.
function _gdWide() {
  if (GROUND_U.uGdWide.value) return;
  const N = 256, data = new Uint8Array(N * N * 4);
  const oct = (seed, cells, n) => { const w = Array.from({ length: n }, (_, k) => groundWave(seed + k, cells << k)); return (u, v) => { let s = 0, a = 0.5, t = 0; for (const f of w) { s += a * f(u, v); t += a; a *= 0.55; } return s / t; }; };
  const four = [oct(601, 4, 5), oct(631, 3, 4), oct(661, 9, 4), oct(691, 18, 3)];
  for (let y = 0, i = 0; y < N; y++) for (let x = 0; x < N; x++) for (const f of four) data[i++] = Math.max(0, Math.min(255, 127.5 + (f((x + 0.5) / N, (y + 0.5) / N) - 0.5) * 420));
  GROUND_U.uGdWide.value = _gdTexture(data, N, N, false, true);
  GROUND_U.uGdTurf.value = _gdTurf();
}
// A grass's tufts from above: how high each place stands, which way it slopes, its tone.
function _gdTurf() {
  const N = 256, w = [groundWave(711, 72), groundWave(712, 36), groundWave(713, 11)], own = groundWave(714, 40), h = new Float32Array(N * N), data = new Uint8Array(N * N * 4), byte = (v) => Math.max(0, Math.min(255, Math.round(255 * v)));
  for (let y = 0, i = 0; y < N; y++) for (let x = 0; x < N; x++, i++) { const u = (x + 0.5) / N, v = (y + 0.5) / N; h[i] = Math.max(0, Math.min(1, (0.52 * w[0](u, v) + 0.34 * w[1](u, v) + 0.14 * w[2](u, v) - 0.5) * 1.9 + 0.5)); }
  for (let y = 0, i = 0; y < N; y++) for (let x = 0; x < N; x++, i++) {
    data[i * 4] = byte(h[i]); data[i * 4 + 1] = byte(0.5 + (h[y * N + (x + 1) % N] - h[y * N + (x + N - 1) % N]) * 1.1); data[i * 4 + 2] = byte(0.5 + (h[(y + 1) % N * N + x] - h[(y + N - 1) % N * N + x]) * 1.1);
    data[i * 4 + 3] = byte((own((x + 0.5) / N, (y + 0.5) / N) - 0.5) * 1.5 + 0.5);
  }
  return _gdTexture(data, N, N, false, true);
}

// ── the shader ──────────────────────────────────────────────────────────────

const _GD_VERT = `varying vec3 vGdW;
#ifdef GD_RUN
attribute vec3 aRun; varying vec3 vGdRun;
#endif
#if defined( GD_EDGE ) || defined( GD_PLACED )
attribute vec4 aEdge; varying vec4 vGdEdge;
#endif
#ifdef GD_FACE
attribute vec4 aFace; attribute vec3 aTan; varying vec4 vGdFace; varying vec3 vGdTan;
#endif
`;
const _GD_PARS = `varying vec3 vGdW;
uniform sampler2D uGdFace, uGdMean, uGdWide, uGdShade, uGdTurf;
uniform vec4 uGdShadeBox, uGdSize, uGdVary;      // size: 1 / side, deep, let through, texels a metre; vary: tufts, patches, hue, shine
uniform float uGdNear, uGdGlow, uGdLeft, uGdRag; uniform vec3 uGdMid; uniform vec4 uGdTuft;
float gdSun = 1.0, gdSky = 1.0, gdShine = 0.0; vec3 gdThrough = vec3( 0.0 ), gdNormal = vec3( 0.0, 1.0, 0.0 );
// How far this is seen as a person on foot sees it, 0 from a hill or a bird's height: there grass is lit no lighter than the ground it is on.
#define gdOnFoot ( 1.0 - smoothstep( 3.0, 8.0, cameraPosition.y - vGdW.y ) * smoothstep( 0.08, 0.26, gdV.y ) )
vec2 gdTurn( vec2 p, float c, float s ) { return vec2( c * p.x - s * p.y, s * p.x + c * p.y ); }
#if defined( GD_STAGE ) || defined( GD_HAZE ) || defined( GD_RUN ) && GD_RUN < 3
uniform vec2 uStageC, uStageR;
#endif
#ifdef GD_WILD
uniform vec2 uGdLow;
#endif
#ifdef GD_PAST
uniform vec3 uGdPast; uniform vec2 uGdPastR;      // what stands on it stands so far, [from, to] metres: past that the ground is as light as that was
#endif
#ifdef GD_RUN
varying vec3 vGdRun;                             // metres along the street, metres from its middle, half its width (of a slab poured in place: slabRun)
float gdHash( float n ) { return fract( sin( n * 91.3458 ) * 47453.5453 ); }
#endif
#if defined( GD_EDGE ) || defined( GD_PLACED )
varying vec4 vGdEdge;                            // where on the square: metres along the edge, across it (0 to 1), and which way it runs
#endif
#ifdef GD_FACE
varying vec4 vGdFace; varying vec3 vGdTan;       // where on the square, metres; how high over the ground; whether inside; and which way it runs (02i-uprights.js)
uniform float uGdSnow; uniform vec2 uGdLap;      // how high a course of lapped boards is, and how far one stands out over the next; none, 0
#endif
`;

// The place on the square an eye at \`v\` sees, from where its line meets the
// tops: (east, north, up), up is toward the sky. \`at\` in squares.
const _GD_NEAR = `
vec2 gdMeet( vec2 at, vec3 v, float lod, out float high ) {
  int strides = int( mix( float( GD_STEPS ), float( GD_STEPS ) * 0.4, clamp( lod * 0.6, 0.0, 1.0 ) ) );
  float each = 1.0 / float( strides ), z = 1.0, was = 1.0, h, hWas = 1.0, across = uGdSize.w / uGdSize.x;
  vec2 go = - v.xy / ( v.z + 0.12 ) * uGdSize.y * uGdSize.x * each;
  // A stride longer than a blade is wide would step over it: there the heights are read as coarsely.
  float lodGo = max( lod, log2( max( length( go ) * across, 1.0 ) ) - 1.0 );
  h = textureLod( uGdFace, at, lodGo ).a;
  for ( int i = 0; i < strides; i ++ ) {
    if ( h >= z ) break;
    was = z; hWas = h; z -= each; at += go;
    h = textureLod( uGdFace, at, lodGo ).a;
  }
  float over = max( h - z, 0.0 ), under = max( was - hWas, 0.0 ), k = over > 0.0 ? over / max( over + under, 1e-4 ) : 0.0;
  at -= go * k; z += each * k;
  // Then twice nearer, by the heights as they are.
  for ( int i = 0; i < 2; i ++ ) {
    h = textureLod( uGdFace, at, max( lod, lodGo - 1.5 - 1.5 * float( i ) ) ).a;
    float d = clamp( ( h - z ) / each, - 1.0, 1.0 ) * 0.5; at -= go * d; z += each * d;
  }
  high = h; return at;
}
// How much of the sun reaches a place \`high\` up, what stands toward it in the way.
float gdReach( vec2 at, float high, vec3 l, float lod ) {
  vec2 go = l.xy / max( l.z, 0.08 ) * uGdSize.y * uGdSize.x * ( 1.0 - high ); float lit = 1.0;
  for ( int i = 1; i <= GD_SHADE_STEPS; i ++ ) {
    float t = float( i ) / float( GD_SHADE_STEPS ); t *= t;
    lit = min( lit, 1.0 - clamp( ( textureLod( uGdFace, at + go * t, lod + t * 2.0 ).a - high - 0.05 - t * ( 1.0 - high ) ) * 5.0, 0.0, 1.0 ) );
  }
  return mix( 0.5 * uGdSize.z, 1.0, lit );                    // what a blade lets by reaches the next
}
`;

const _GD_MAP = `
#ifdef GD_STAGE
// Under the yard's own lawn or the snow nothing of it is seen (groundShade): nothing is worked out.
// (Windows' compiler goes on regardless and takes this colour: it is spared the loops below.)
bool gdHidden = texture2D( uGdShade, ( vec2( vGdW.x, - vGdW.z ) - uGdShadeBox.xy ) * uGdShadeBox.zw ).b < 0.004;
if ( gdHidden ) {
  // Where a crack shows it after all, it is what lies round it in the shade.
  vec3 gdDay = ambientLightColor;
#if NUM_HEMI_LIGHTS > 0
  gdDay += hemisphereLights[ 0 ].skyColor * 0.6;
#endif
#if NUM_DIR_LIGHTS > 0
  gdDay += directionalLights[ 0 ].color * 0.12;
#endif
  gl_FragColor = vec4( diffuse * uGdMid * RECIPROCAL_PI * gdDay, 1.0 );
#include <tonemapping_fragment>
#include <colorspace_fragment>
  return;
}
#endif
vec3 gdV = cameraPosition - vGdW; float gdFar = length( gdV ); gdV /= gdFar;
vec3 gdN = inverseTransformDirection( normalize( vNormal ), viewMatrix );
#ifdef GD_FACE
bool gdBack = dot( gdN, gdV ) < 0.0 && ! gl_FrontFacing; if ( gdBack ) gdN = - gdN;
#else
if ( gdN.y < 0.0 ) gdN = - gdN;
#endif
vec3 gdT = normalize( vec3( 1.0, 0.0, 0.0 ) - gdN * gdN.x ), gdB = cross( gdN, gdT );
vec3 gdL = vec3( 0.0, 1.0, 0.0 );
#if NUM_DIR_LIGHTS > 0
gdL = inverseTransformDirection( directionalLights[ 0 ].direction, viewMatrix );
#endif
#ifdef GD_FACE
vec2 gdM = vGdFace.xy;
gdT = normalize( vGdTan - gdN * dot( gdN, vGdTan ) ); gdB = cross( gdN, gdT );
#else
vec2 gdM = vec2( vGdW.x, - vGdW.z );
#ifdef GD_STEEP
gdM += vMapUv;                                                // down a bank's face the square runs on (02j-snow.js)
#endif
#endif
#if defined( GD_EDGE ) || defined( GD_PLACED )
gdT = normalize( vec3( vGdEdge.z, 0.0, - vGdEdge.w ) - gdN * dot( gdN, vec3( vGdEdge.z, 0.0, - vGdEdge.w ) ) ); gdB = cross( gdN, gdT );
vec2 gdAt = vGdEdge.xy * vec2( uGdSize.x, 1.0 );
#else
vec2 gdAt = gdM * uGdSize.x;
#endif
vec3 gdEye = vec3( dot( gdV, gdT ), dot( gdV, gdB ), max( dot( gdV, gdN ), 0.03 ) ), gdRay = vec3( dot( gdL, gdT ), dot( gdL, gdB ), dot( gdL, gdN ) );
vec2 gdDx = dFdx( gdAt ), gdDy = dFdy( gdAt );
// Near is where a pixel is finer than a blade: how wide it is on the ground, and in the picture.
vec2 gdFoot = 0.5 * log2( max( vec2( dot( gdDx, gdDx ), dot( gdDy, gdDy ) ), 1e-12 ) ) - log2( uGdSize.x );
float gdWide = 0.5 * ( gdFoot.x + gdFoot.y ), lod = max( 0.0, gdWide + log2( uGdSize.w ) ), gdClose = uGdNear * ( 1.0 - smoothstep( 0.7, 2.9, gdWide + 9.966 ) ), gdHigh = 0.5, gdReached = 1.0;
#ifdef GD_STAGE
if ( gdHidden ) gdClose = 0.0;
#endif
#ifdef GD_FLAT
gdClose = 0.0;
#elif ! defined( GD_EDGE )
if ( gdClose > 0.0 ) {
  vec2 met = gdMeet( gdAt, gdEye, lod, gdHigh );
  gdAt = mix( gdAt, met, min( 1.0, gdClose * 3.0 ) );
  gdReached = gdReach( gdAt, gdHigh, gdRay, lod );
}
#endif
vec2 gdOver = vec2( 0.0 ), gdYard = gdM; float gdTurfBy = 1.0;
#ifdef GD_FLAT
if ( vGdFace.w > 1.01 ) gdYard = vec2( vGdW.x, - vGdW.z );      // standing grass is another green where it stands, not where it lies on its picture
#endif
#ifdef GD_TURF
// Past where a blade is a blade a lawn is still tufts, each in front of the ones behind it. So there too the eye's line
// is followed down, among those: laid flat, their light and dark were smears along the ground (V5.12).
float gdLat = exp2( min( gdFoot.x, gdFoot.y ) ), gdStand = uGdNear * ( 1.0 - gdClose ) * smoothstep( 0.0163, 0.007, gdLat * uGdTuft.x );
if ( gdStand > 0.0 ) {
  float lodT = max( 0.0, log2( gdLat * uGdTuft.x * 256.0 ) ), each = 1.0 / float( GD_TURF ), z = 1.0, was = 1.0, h = 0.0, hWas = 1.0;
  vec2 back = vec2( gdV.x, - gdV.z ) * ( uGdTuft.y / max( gdV.y, 0.09 ) ), at = gdM + back;
  for ( int i = 0; i <= GD_TURF; i ++ ) {
    h = textureLod( uGdTurf, at * uGdTuft.x, lodT ).r;
    if ( h >= z ) break;
    was = z; hWas = h; z -= each; at -= back * each;
  }
  float over = max( h - z, 0.0 ), k = over / max( over + max( was - hWas, 0.0 ), 1e-4 ); z += each * k; at += back * each * k;
  vec4 tuft = textureLod( uGdTurf, at * uGdTuft.x, lodT );
  gdOver = at - gdM;
  // Its tip has the sky and its foot has not, one side the sun and the other not; and as light on the whole as it was.
  gdTurfBy = 1.0 + gdStand * uGdTuft.z * ( 0.5 * ( z - 0.49 - 0.07 * max( 0.0, 1.0 - gdV.y / 0.45 ) ) - 0.28 * dot( tuft.gb * 2.0 - 1.0, vec2( gdL.x, - gdL.z ) ) + 0.22 * ( tuft.a - 0.5 ) );
}
// Under what stands on it, seen between that: dark. From above it is what is seen.
gdTurfBy *= 1.0 - uGdTuft.w * uGdNear * smoothstep( 0.8, 0.35, gdV.y )
#ifdef GD_SHORE
  * smoothstep( 0.5, 0.05, abs( vMapUv.x ) )
#endif
  ;
#endif
#ifdef GD_STAGE
// It fills half of every picture, and is quiet: one reading, as fine as the pixel is wide and not as it is
// long. (Read along its length as the yard's own is, this was half of the frame.)
float gdLodOut = max( lod - 0.25, max( gdFoot.x, gdFoot.y ) + log2( uGdSize.w ) - 1.25 );
vec4 gdColour = textureLod( map, gdAt, gdLodOut );
#else
vec4 gdColour = textureGrad( map, gdAt, gdDx, gdDy );
#endif
#ifdef GD_FLAT
// Thin things fade as they are averaged: kept as wide as they are. Seen edge on a picture
// is nothing. And where there is nothing, nothing more is asked.
gdColour.a *= ( 1.0 + GD_FLAT * lod ) * smoothstep( 0.06, 0.34, abs( dot( gdN, gdV ) ) );
// Standing grass from overhead is what is seen of it from there, which is the ground's own picture: a card is a line.
gdColour.a *= mix( 1.0, smoothstep( 0.9, 0.55, gdV.y ), step( 1.0, vGdFace.w ) );
#ifdef GD_WILD
gdColour.a *= 1.0 - smoothstep( uGdLow.x, uGdLow.y, gdV.y );      // and what is on the slopes past a walk goes sooner
#endif
#ifdef GD_FAR
// What stands past a walk is seen from within it: from outside, only what is beyond, and nothing from overhead (02x-horizon.js).
vec2 gdOut = cameraPosition.xz - uStageC; float gdAway = length( gdOut );
gdColour.a *= 1.0 - smoothstep( 0.95 * uStageR.x, 1.25 * uStageR.x, gdAway ) * smoothstep( - 0.3, 0.15, dot( gdOut / max( gdAway, 0.01 ), normalize( vGdW.xz - uStageC ) ) );
gdColour.a *= smoothstep( 0.8, 0.5, gdV.y );
#endif
#ifndef GD_FINE
if ( gdColour.a < alphaTest ) discard;
#elif defined( ALPHA_TO_COVERAGE )
// Fine grass is there by the share of each pixel that it covers, and not wholly or not at all (V5.12):
if ( gdColour.a < 0.02 ) discard;
#else
// as dots, as often, where the canvas keeps one sample of each.
if ( gdColour.a < 0.02 + 0.96 * fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) ) discard;
#endif
#endif
#ifdef GD_STAGE
vec4 gdFace = textureLod( uGdFace, gdAt, gdLodOut );
#else
vec4 gdFace = textureGrad( uGdFace, gdAt, gdDx, gdDy );
#endif
vec3 gdTilt = vec3( gdFace.xy * 2.0 - 1.0, 0.0 ); gdTilt.z = sqrt( max( 0.02, 1.0 - dot( gdTilt.xy, gdTilt.xy ) ) );
#ifdef GD_FLAT
// From behind, what leaned to one side leans to the other, and what faced up faces down.
if ( ! gl_FrontFacing ) gdTilt.xy *= vec2( - 1.0, gdBack ? 1.0 : - 1.0 );
#endif
float gdCos = dot( gdTilt, gdRay );
#ifdef GD_FLAT
vec4 gdMean = vec4( 1.0, 1.0, 0.5, 1.0 );                    // a leaf alone has no mean: its own light is below
#else
vec4 gdMean = texture2D( uGdMean, vec2( gdEye.z, max( gdRay.z, 0.0 ) ) * ( 1.0 - 1.0 / GD_MEAN ) + 0.5 / GD_MEAN );
#endif
#ifdef GD_EDGE
// As bright as the lawn it hangs from, whichever way its blades lie.
float gdOwn = ( max( gdCos, 0.0 ) + uGdSize.z * max( - gdCos, 0.0 ) ) * gdFace.b / max( gdRay.z, 0.2 );
gdSun = gdMean.r * mix( 1.0, clamp( gdOwn / 0.72, 0.2, 1.5 ), gdClose ); gdSky = gdMean.g;
gdColour.rgb *= mix( gdMean.b * 2.0, 1.0, gdClose );
#else
// Far off, the mean; and what is still wider than a pixel keeps its lit side and its dark.
gdSun = mix( gdMean.r * clamp( gdCos / max( gdRay.z, 0.25 ), 0.35, 1.7 ), gdReached * ( max( gdCos, 0.0 ) + uGdSize.z * max( - gdCos, 0.0 ) ), gdClose );
gdSky = mix( gdMean.g, gdFace.b, gdClose );
// Along the ground an eye meets blades, never the gaps the picture from above shows.
gdColour.rgb = mix( gdColour.rgb, uGdMid, ( 1.0 - gdClose ) * ( 1.0 - gdEye.z ) * smoothstep( 0.62, 0.2, gdFace.a ) );
gdColour.rgb *= mix( gdMean.b * 2.0, 1.0, gdClose );
#endif
// Slow changes, over whatever it is.
#ifdef GD_STAGE
// What comes again every thirteen metres is not seen in a yard; out to the haze it is a field
// of rows. So two that never fall in step, each only where a third and wider one says.
vec4 gdWideA = mix( texture2D( uGdWide, gdTurn( gdM, 0.857, 0.515 ) / 13.0 ), texture2D( uGdWide, gdTurn( gdM, 0.383, 0.924 ) / 31.0 + 0.37 ),
  smoothstep( 0.3, 0.7, texture2D( uGdWide, gdTurn( gdM, 0.96, - 0.28 ) / 157.0 ).r ) );
#else
vec4 gdWideA = texture2D( uGdWide, gdTurn( gdYard, 0.857, 0.515 ) / 13.0 );
#endif
vec4 gdWideB = texture2D( uGdWide, gdTurn( gdYard, 0.956, - 0.292 ) / 2.9 );
#ifdef GD_STAGE
float gdTuft = 0.0;
#else
// And by the tuft, a hand across and less: what the eye has at five steps, where blades are no longer blades (V5.12).
vec4 gdWideC = texture2D( uGdWide, gdTurn( gdYard + gdOver, 0.829, 0.559 ) / 0.71 );      // (never textureGrad: two of those were a seventh of a frame)
float gdTuft = gdWideC.r + gdWideC.a - 1.0;
#endif
gdColour.rgb *= gdTurfBy;
#ifdef GD_PAST
gdColour.rgb *= mix( vec3( 1.0 ), uGdPast, gdOnFoot * smoothstep( uGdPastR.x, uGdPastR.y, distance( vGdW.xz, uStageC ) ) );
#endif
gdColour.rgb *= 1.0 + uGdVary.x * ( ( gdWideB.a + gdWideB.b - 1.0 ) * 1.2 + gdTuft * 0.8 ) + uGdVary.y * ( gdWideA.r + 0.5 * gdWideA.b - 0.75 ) * 1.6;
gdColour.rgb *= mix( vec3( 1.0 ), gdWideA.g > 0.5 ? vec3( 1.22, 1.05, 0.72 ) : vec3( 0.86, 0.98, 1.12 ), uGdVary.z * abs( gdWideA.g - 0.5 ) * 2.0 );
float gdShineBy = 1.0;
#ifdef GD_SHORE
// A band of stones ends at its stones: toward either side only the taller ones are left
// (02l-water.js), and those that stand in the water are wet.
// Grass let grow comes and goes along its edge, by the step and by the hand (uGdRag).
float gdBand = abs( vMapUv.x ); gdBand += uGdRag * ( gdWideB.b + gdWideC.r - 1.0 ) * smoothstep( 0.0, 0.3, gdBand );
gdColour.a *= smoothstep( - 0.05, 0.05, gdFace.a - mix( - 0.2, 0.86, smoothstep( 0.3, 1.0, gdBand ) ) - 3.0 * max( 0.0, gdBand - 1.0 ) ) * smoothstep( 1.0, 0.94, abs( vMapUv.x ) );
gdColour.rgb *= 1.0 - 0.5 * smoothstep( - 0.25, - 0.6, vMapUv.x ) * smoothstep( 0.75, 0.45, gdFace.a );
#endif
#ifdef GD_RUN
GD_STREET
#endif
#ifdef GD_LEFT
// What a shovel or a plough left: a film in every low place, trodden patches, and the
// damp round them darker than the dry (02j-snow.js).
float gdTrod = gdWideB.r * 0.5 + gdWideA.a * 0.2 + texture2D( uGdWide, gdTurn( gdM, 0.8, 0.6 ) / 0.83 ).a * 0.3, gdFilm = 1.0 - uGdLeft, gdWheels = 0.0;
#if defined( GD_RUN ) && GD_RUN < 3
// Along a street everything that was dragged, driven or trodden is long and narrow.
float gdOwn = gdTrod;
vec4 gdLong = texture2D( uGdWide, vec2( vGdRun.x / 31.0, vGdRun.y / 3.1 ) ), gdFine = texture2D( uGdWide, vec2( vGdRun.x / 7.3, vGdRun.y / 1.3 ) );
gdTrod = gdLong.r * 0.34 + gdLong.a * 0.26 + gdFine.a * 0.22 + gdTrod * 0.18 + 0.4 * step( 0.0, vGdRun.z ) * smoothstep( 0.9, 0.1, vGdRun.z - abs( vGdRun.y ) );      // more along each side
#if GD_RUN == 1
gdWheels = exp( - pow( ( abs( abs( vGdRun.y ) - abs( vGdRun.z ) * 0.46 + 0.3 * ( gdLong.b - 0.5 ) ) - 0.78 ) / 0.3, 2.0 ) );
gdTrod -= 0.42 * gdWheels;                                    // and little under the wheels
#else
if ( vGdRun.z < 0.0 ) gdTrod = gdOwn;                         // but a driveway's way over to it is shovelled as the drive is (crossingRun, 02u-street.js)
#endif
#endif
float gdSnowy = smoothstep( gdFilm - 0.1, gdFilm + 0.14, gdTrod - 0.12 * ( gdFace.a - 0.5 ) );
gdColour.rgb *= 1.0 - 0.3 * smoothstep( gdFilm - 0.3, gdFilm, gdTrod );
// Driven over it is ground to a grey with the grit in it.
gdColour.rgb = mix( gdColour.rgb, mix( vec3( 0.6, 0.63, 0.68 ), vec3( 0.36, 0.35, 0.33 ), min( 1.0, gdWheels * 1.3 + 0.25 * ( uGdLeft - 0.3 ) ) ) * ( 0.9 + 0.2 * gdWideB.a ), gdSnowy * 0.92 );
gdSun = mix( gdSun, max( gdRay.z, 0.0 ), gdSnowy ); gdSky = mix( gdSky, 1.0, gdSnowy );
#endif
#ifdef GD_FACE
// A face turned from the sun has none of it, and near its foot there is less sky.
#ifdef GD_FLAT
if ( vGdFace.w < 1.01 )
#endif
gdSky *= 1.0 - 0.45 * exp( - max( vGdFace.z, 0.0 ) / 0.16 );
#ifdef GD_FLAT
// A leaf alone: the sun on it, or through it from behind. A stem inside a thicket is
// round, and what is seen of it is lit by where the sun is from the eye.
gdSun = max( gdCos, 0.0 ) + uGdSize.z * max( - gdCos, 0.0 );
gdSun = mix( gdSun, length( gdL.xz ) * mix( uGdSize.z, 0.8, 0.5 + 0.5 * dot( normalize( gdV.xz + 1e-5 ), normalize( gdL.xz + 1e-5 ) ) ), min( vGdFace.w, 1.0 ) );
gdSun = mix( gdSun, max( gdL.y, 0.0 ), max( vGdFace.w - 1.0, 0.0 ) );      // grass that stands in its own kind: that much of it lit as they are together, by how high the sun is (02p-tufts.js)
gdSun *= 0.35 + 0.65 * gdFace.b; gdSky *= 0.5 + 0.5 * gdFace.b;
if ( vGdFace.w > 1.01 ) {      // and the deeper in it the darker
  float deep = 1.0 - vGdFace.z, dim = 1.0 - 0.66 * smoothstep( 0.12, 0.95, deep ), hid = 1.0 - 0.5 * deep;
#ifdef GD_WILD
  // (A wild ground's are twice as wide as high: from above, their dark feet were lines ruled on it. There each is of the ground's own tone, V5.14.)
  float side = gdOnFoot * smoothstep( 0.72, 0.28, gdV.y ), high = mix( 0.74, 1.0, gdOnFoot ); dim = mix( 0.77 * high, dim, side ); hid = mix( 0.8 * high, hid, side );
#endif
  gdSun *= dim; gdSky *= hid;
}
#else
gdSun *= smoothstep( - 0.05, 0.14, gdRay.z );
// Each board stands out over the top of the one under it, and in the sun its shadow lies along there: longer the higher
// the sun is, and where a pixel is wider than it, as much of it as that pixel holds (V5.12: a wall was ruled lines).
if ( uGdLap.x > 0.0 ) {
  float lapOf = min( 0.45, uGdLap.y * max( gdRay.y, 0.0 ) / max( gdRay.z, 0.15 ) / uGdLap.x ), lapW = max( fwidth( vGdFace.y ) / uGdLap.x, 0.01 ), lapA = vGdFace.y / uGdLap.x + 0.5 * lapW, lapB = lapA - lapW;
  float lapIn = ( floor( lapA ) - floor( lapB ) ) * lapOf + max( 0.0, fract( lapA ) - 1.0 + lapOf ) - max( 0.0, fract( lapB ) - 1.0 + lapOf );
  gdSun *= 1.0 - 0.94 * clamp( lapIn / lapW, 0.0, 1.0 );
}
#endif
#elif ! defined( GD_HIGH )
gdSky *= texture2D( uGdShade, ( gdM - uGdShadeBox.xy ) * uGdShadeBox.zw ).r;
#endif
#if ! defined( GD_FLAT ) && ! defined( GD_EDGE ) && ! defined( GD_CUT )
gdColour.a = 1.0;
#endif
diffuseColor *= gdColour;
#ifdef GD_FACE
// Snow lies on what faces up.
float gdWhite = uGdSnow * smoothstep( 0.45, 0.8, gdN.y + 0.25 * ( gdFace.a - 0.5 ) );
diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.8, 0.83, 0.88 ), gdWhite ); gdSun = mix( gdSun, max( gdRay.z, 0.0 ), gdWhite ); gdSky = mix( gdSky, 1.0, gdWhite );
#endif
gdNormal = normalize( mix( gdN, gdT * gdTilt.x + gdB * gdTilt.y + gdN * gdTilt.z, 0.35 + 0.4 * gdClose ) );
// Toward the sun a blade is seen against it: what it lets by is yellower than what it sends back.
// (From overhead none is seen against it: what it lets by goes on down.)
float gdAhead = max( 0.0, - dot( normalize( gdV.xz + 1e-5 ), normalize( gdL.xz + 1e-5 ) ) );
gdThrough = uGdGlow * gdAhead * gdAhead * ( 1.0 - gdEye.z * gdEye.z ) * ( 1.0 - 0.5 * gdRay.z ) * mix( 0.6, gdHigh * gdReached, gdClose ) * pow( max( diffuseColor.rgb, 0.0 ), vec3( 0.8 ) ) * vec3( 1.15, 1.1, 0.4 );
gdShine = uGdVary.w * gdShineBy * pow( max( 0.0, dot( gdTilt, normalize( gdEye + gdRay ) ) ), 18.0 ) * mix( 0.7, gdReached, gdClose );
`;

// A street's own marks, by where they are along it and from its middle. The
// road: the tar at its joints, the wheels' tracks, a concrete gutter and the
// top of its curb. The sidewalk: a slab a metre and a half, each its own tone.
const _GD_STREET = {
  1: `float gdAcross = abs( vGdRun.y ), gdHalf = abs( vGdRun.z ), gdEdgeAt = gdHalf - gdAcross;
float gdLane = abs( gdAcross - gdHalf * 0.46 ), gdWheel = exp( - pow( ( gdLane - 0.78 ) / 0.3, 2.0 ) );
gdColour.rgb *= 1.0 + 0.1 * gdWheel - 0.1 * exp( - pow( gdLane / 0.34, 2.0 ) );
float gdCell = floor( vGdRun.x / 8.0 ), gdTar = 9.0;
for ( float k = - 1.0; k <= 1.0; k += 1.0 ) {
  float c = gdCell + k, where = ( c + 0.5 + 0.7 * ( gdHash( c ) - 0.5 ) ) * 8.0;
  vec4 wob = textureLod( uGdWide, vec2( vGdRun.y * 0.045 + gdHash( c + 0.3 ), 0.37 + gdHash( c + 0.7 ) ), 0.0 );
  gdTar = min( gdTar, abs( vGdRun.x - where - ( wob.r - 0.5 ) * 0.9 - ( wob.a - 0.5 ) * 0.16 ) + step( 0.7, gdHash( c + 0.9 ) ) * 9.0 );
}
vec4 gdSeam = texture2D( uGdWide, vec2( vGdRun.x * 0.021, 0.71 ) );
gdTar = min( gdTar, abs( vGdRun.y - ( gdSeam.r - 0.5 ) * 0.22 ) + 0.012 ) + 9.0 * step( 50.0, gdHalf );      // (a turning circle, a corner, a gutter alone: 02u-street.js)
float gdWet = 1.0 - smoothstep( 0.018, 0.03 + fwidth( gdTar ), gdTar ); gdWet *= min( 1.0, 0.035 / max( fwidth( gdTar ), 0.001 ) );
gdColour.rgb = mix( gdColour.rgb, vec3( 0.018 ), 0.85 * gdWet ); gdShineBy = 1.0 + 0.6 * gdWet;
if ( vGdRun.z > 2.6 ) {
  float w = fwidth( gdEdgeAt ), in_ = 1.0 - smoothstep( 0.42 - w, 0.42 + w, gdEdgeAt );
  float grain = dot( gdColour.rgb, vec3( 0.3333 ) );
  vec3 kerb = vec3( 0.33, 0.32, 0.29 ) * ( 0.8 + 1.6 * grain ) * ( 0.94 + 0.12 * gdHash( floor( vGdRun.x / 3.0 ) ) );
  float lip = smoothstep( 0.15 + w, 0.17 + w, gdEdgeAt ) * ( 1.0 - smoothstep( 0.2, 0.25 + w, gdEdgeAt ) );
  kerb *= 1.0 - 0.5 * lip * min( 1.0, 0.05 / max( w, 0.001 ) );
  kerb *= 1.0 - 0.35 * ( 1.0 - smoothstep( 0.005, 0.012 + fwidth( vGdRun.x ), abs( fract( vGdRun.x / 3.0 ) - 0.5 ) * 0.0 + abs( mod( vGdRun.x, 3.0 ) - 1.5 ) ) ) * min( 1.0, 0.012 / max( fwidth( vGdRun.x ), 0.001 ) );
  gdColour.rgb = mix( gdColour.rgb, kerb, in_ );
  // Grit gathers along it.
  gdColour.rgb = mix( gdColour.rgb, vec3( 0.2, 0.18, 0.15 ), 0.45 * smoothstep( 0.75, 0.42, gdEdgeAt ) * ( 1.0 - in_ ) * gdWideB.b );
}`,
  2: `float gdSlab = floor( vGdRun.x / 1.5 ), gdW = max( fwidth( vGdRun.x ), 0.0008 ), gdJoint = abs( fract( vGdRun.x / 1.5 + 0.5 ) - 0.5 ) * 1.5, gdRim = abs( abs( vGdRun.z ) - abs( vGdRun.y ) );
gdColour.rgb *= 0.93 + 0.15 * gdHash( gdSlab ) + 0.05 * ( gdWideB.r - 0.5 );
gdColour.rgb *= 1.0 - 0.62 * ( 1.0 - smoothstep( 0.004, 0.006 + gdW, gdJoint ) ) * min( 1.0, 0.012 / gdW );
gdColour.rgb *= 1.0 - 0.1 * smoothstep( 0.06, 0.0, gdJoint ) - 0.12 * smoothstep( 0.09, 0.0, gdRim );`,
  // A slab poured in place: tooled both ways, along its own sides (slabRun). Until V5.37 they went north and east,
  // a metre and a half apart, and over any patio that stood askew they ran slantwise.
  3: `float gdEach = vGdRun.z; vec2 gdSlabs = vGdRun.xy, gdWs = max( fwidth( gdSlabs ) * gdEach, vec2( 0.0008 ) ), gdJoints = abs( fract( gdSlabs + 0.5 ) - 0.5 ) * gdEach;
gdColour.rgb *= 0.96 + 0.08 * fract( sin( dot( floor( gdSlabs ), vec2( 12.9898, 78.233 ) ) ) * 43758.5453 );
vec2 gdCuts = ( 1.0 - smoothstep( vec2( 0.004 ), 0.006 + gdWs, gdJoints ) ) * min( vec2( 1.0 ), 0.012 / gdWs );
gdColour.rgb *= 1.0 - 0.6 * max( gdCuts.x, gdCuts.y );`,
};

const _GD_LIGHT = `#include <lights_physical_pars_fragment>
void RE_Direct_Ground( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal,
    const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
  reflectedLight.directDiffuse += directLight.color * ( gdSun * BRDF_Lambert( material.diffuseColor ) + gdThrough * RECIPROCAL_PI + vec3( gdShine ) );
}
#undef RE_Direct
#define RE_Direct RE_Direct_Ground`;

// A material lit as `made`'s square is. \`run\` is a street's (1 the road, 2 the
// sidewalk), \`edge\` a fringe's. Everything that differs from ground to ground is
// a uniform, so there are three programs for all of them.
function groundLit(mat, made, look, run, edge) {
  _gdWide();
  const v = look.vary, own = { uGdFace: { value: made.face }, uGdMean: { value: made.mean }, uGdSize: { value: new THREE.Vector4(1 / made.size, made.deep * (look.sunk || 1), made.of.through || 0, made.map.image.width / made.size) },
    uGdVary: { value: new THREE.Vector4(v[0], v[1], v[2], look.shine) }, uGdGlow: { value: look.glow }, uGdMid: { value: made.mid }, uGdLeft: { value: look.left || 0 }, uGdRag: { value: look.rag || 0 }, uGdLap: { value: new THREE.Vector2(...(look.lap || [0, 0])) }, uGdTuft: { value: look.turf ? new THREE.Vector4(1 / look.turf[0], look.turf[1], look.turf[2], look.turf[3] || 0) : new THREE.Vector4() } };
  if (look.wild) own.uGdLow = { value: new THREE.Vector2(...(look.low || [2, 3])) };
  if (look.past) Object.assign(own, { uGdPast: { value: new THREE.Vector3(...look.past.slice(0, 3)) }, uGdPastR: { value: new THREE.Vector2(...look.past.slice(3)) } });
  mat.map = made.map; mat.userData.ground = own;
  const half = look.stage ? 1 : 0;         // round the yard half the steps: the picture is the same (V4.97)
  mat.defines = Object.assign(mat.defines || {}, { GD_STEPS: (QUALITY > 1 ? 28 : 16) >> half, GD_SHADE_STEPS: (QUALITY > 1 ? 6 : 4) >> half, GD_MEAN: GROUND_MEAN.toFixed(1) }, run ? { GD_RUN: run } : {}, edge ? { GD_EDGE: 1 } : {}, look.left ? { GD_LEFT: 1 } : {}, look.stage ? { GD_STAGE: 1 } : look.haze ? { GD_HAZE: 1 } : {}, look.steep ? { GD_STEEP: 1 } : {}, look.wild ? { GD_WILD: 1 } : {}, look.far ? { GD_FAR: 1 } : {}, look.past ? { GD_PAST: 1 } : {}, look.high ? { GD_HIGH: 1 } : {}, look.placed ? { GD_PLACED: 1 } : {}, look.cut ? { GD_CUT: 1 } : {}, look.shore ? { GD_SHORE: 1 } : {}, look.face ? { GD_FACE: 1 } : {}, look.turf ? { GD_TURF: QUALITY > 1 ? 8 : 6 } : {}, look.flat ? { GD_FLAT: look.fine ? '0.12' : '0.3' } : {}, look.fine ? { GD_FINE: 1 } : {});
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, GROUND_U, own, run < 3 || look.stage || look.haze ? _STAGE_U : {});
    if (look.sways) windHands(shader, GRASS_GIVES, false);                     // 01b-surface.js
    shader.vertexShader = _GD_VERT + (look.sways ? WIND_PARS : '') + shader.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
vGdW = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;
#ifdef GD_RUN
vGdRun = aRun;
#endif
#if defined( GD_EDGE ) || defined( GD_PLACED )
vGdEdge = aEdge;
#endif
#ifdef GD_FACE
vGdFace = aFace; vGdTan = normalize( mat3( modelMatrix ) * aTan );
#endif
${look.sways ? grassSways('position.xz - aTan.xz * uv.y', 'uv.x', 'step( 0.0001, uv.x )') : ''}`);
    let f = shader.fragmentShader.replace('#include <lights_physical_pars_fragment>', _GD_LIGHT + _GD_NEAR)
      .replace('#include <map_fragment>', _GD_MAP.replace('GD_STREET', _GD_STREET[run] || ''))
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize( ( viewMatrix * vec4( gdNormal, 0.0 ) ).xyz );')
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= gdSky;');
    if (run && run < 3 || look.stage || look.haze) f = f.replace('#include <fog_fragment>', '#ifdef USE_FOG\ngl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, smoothstep( uStageR.x, uStageR.y, distance( vGdW.xz, uStageC ) ) );\n#endif\n#include <fog_fragment>');
    if (typeof groundWets === 'function') f = groundWets(shader, f, made.of);   // rain (28e-rain.js, V5.13)
    shader.fragmentShader = _GD_PARS + f;
  };
  mat.customProgramCacheKey = () => 'ground|' + (run || 0) + (edge ? '|edge' : '') + (look.cut ? '|cut' : '') + (look.placed ? '|placed' : '') + (look.face ? '|face' : '') + (look.turf ? '|turf' : '') + (look.flat ? '|flat' : '') + (look.fine ? '|fine' : '') + (look.sways ? '|sways' : '') + (look.left ? '|left' : '') + (look.stage ? '|stage' : look.haze ? '|haze' : '') + (look.steep ? '|steep' : '') + (look.wild ? '|wild' : '') + (look.far ? '|far' : '') + (look.past ? '|past' : '') + (look.high ? '|high' : '') + (look.shore ? '|shore' : '') + QUALITY;
  return mat;
}

// The material for a drawn surface of `kind`, `asleep` in spring, or null for
// one with no square of its own (the caller paints it as before).
function groundMaterial(kind, asleep, opts, left) {
  const its = GROUND_LOOK[kind], look = left || its && its.pasts ? Object.assign({}, its, left ? { left } : {}, its.pasts ? { past: its.pasts[asleep ? 1 : 0] } : {}) : its;
  if (!look || typeof QUALITY === 'undefined' || QUALITY === 0) return null;
  const made = groundSquare(asleep && look.asleep || look.of);
  if (!made) return null;
  const mat = groundLit(new THREE.MeshStandardMaterial(Object.assign({}, opts, { roughness: 1 }, look.cut ? _gdBlend() : {})), made, look, look.run, false);
  mat.userData.look = kind;
  if (look.tint) mat.color.setRGB(...look.tint);
  return mat;
}
// Blended, yet not `transparent`: those are drawn after the plants, and would cover their feet.
function _gdBlend() {
  return { blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor };
}
// What the year does to a grass: its own row, a yard's meadows the meadow's, any other a lawn's.
const groundTints = (kind) => GROUND_TINT[kind] || (/meadow/.test(kind) ? GROUND_TINT.meadow : GROUND_TINT.lawn);
// A lawn turns with its year; what hangs over its edge turns with it.
function groundTurn(mat, ground, kind) {
  const own = GROUND_LOOK[kind] && GROUND_LOOK[kind].tint || [1, 1, 1], turned = groundTints(kind)[ground] || [1, 1, 1];
  mat.color.setRGB(own[0] * turned[0], own[1] * turned[1], own[2] * turned[2]);
}

// ── how much sky the ground sees ────────────────────────────────────────────

// The yard from above, white where the whole sky is seen: dimmed under every
// plant by its spread, along every wall by its height. The sun's own shadows are
// the shadow map's; this is what is left where there is no sun, and what a plant
// had none of: it stood on ground as bright as open lawn.
//
// Never none: light comes through leaves, round them and up off the ground. One
// crown's shade was multiplied by the next one's until V4.83, and the soil under
// three shrubs was black (7 of 255 on the middling pixel, two thirds of them under
// 12). In 414 photographs of plants the darkest fiftieth of the lower part is under
// 26 of 255, the darkest twentieth under 37; from the house the review's lot has
// 30 and 41 with this, 18 and 30 without.
const GROUND_LEAST = 0.5;
function groundShade(sc) { atOnce(groundShadeSteps(sc)); }        // 04-quality.js
function* groundShadeSteps(sc) {
  const b = sc && (sc.focus || sc.bounds);
  if (!b || typeof document === 'undefined') return;
  // As far round the yard as its crowns reach, and at the border none: what is on the border goes on outward for ever.
  let pad = 3; for (const p of sc.plants || []) { const r = (p.canopy_m || 0) * 0.8 + 1.5; pad = Math.max(pad, b.min_x - p.x + r, p.x - b.max_x + r, b.min_y - p.y + r, p.y - b.max_y + r); }
  pad = Math.min(8, pad);
  const N = 512, x0 = b.min_x - pad, y0 = b.min_y - pad, w = b.max_x - b.min_x + 2 * pad, h = b.max_y - b.min_y + 2 * pad;
  let cv = groundShade.canvas; if (!cv) { cv = groundShade.canvas = document.createElement('canvas'); cv.width = cv.height = N; }
  const g = cv.getContext('2d'), sx = N / w, sy = N / h, X = (x) => (x - x0) * sx, Y = (y) => N - (y - y0) * sy;
  g.globalCompositeOperation = 'source-over'; g.fillStyle = '#fff'; g.fillRect(0, 0, N, N); g.globalCompositeOperation = 'multiply';
  const bare = seasonLeavesDown(sc.month); let nth = 0;
  for (const p of (sc.plants || []).filter(standing)) {
    if (++nth % 100 === 0) yield;
    const leafy = /evergreen/.test(p.foliage_type || '') || !bare, woody = /tree|shrub/.test(p.plant_type || ''), tall = p.height_m || 0.3, r = Math.max(0.1, (p.canopy_m || 0.4) / 2);
    // A crown high up shades wide and faintly, a bush at its foot and hard.
    const lifted = woody ? Math.min(1, Math.max(0, (tall - 2.5) / 6)) : 0, k = (woody ? 0.72 - 0.34 * lifted : 0.55) * (leafy ? 1 : woody ? 0.35 : 0.4), R = r * (1.15 + 0.5 * lifted) + 0.04;
    const px = X(p.x), py = Y(p.y), grd = g.createRadialGradient(px, py, 0, px, py, R * sx), c = (q) => { const v = Math.round(255 * (1 - k * q)); return `rgb(${v},${v},${v})`; };
    grd.addColorStop(0, c(1)); grd.addColorStop(0.5, c(0.8)); grd.addColorStop(0.8, c(0.32)); grd.addColorStop(1, c(0));
    g.fillStyle = grd; g.fillRect(px - R * sx, py - R * sx, 2 * R * sx, 2 * R * sx);
  }
  // Along a wall half the sky is wall: six soft lines round it, each wider.
  const along = (ring, tall, closed) => {
    g.lineJoin = 'round'; g.strokeStyle = 'rgb(232,232,232)';
    for (let i = 1; i <= 6; i++) { g.lineWidth = 2 * sx * Math.min(2.4, tall * 0.45) * i * i / 36; g.beginPath(); ring.forEach((q, k) => (k ? g.lineTo(X(q[0]), Y(q[1])) : g.moveTo(X(q[0]), Y(q[1])))); if (closed) g.closePath(); g.stroke(); }
  };
  for (const s of sc.buildings || []) if (s.kind !== 'canopy' && s.ring && s.ring.length > 2) along(s.ring, s.height_m || 3, true);
  for (const s of sc.lines || []) if (s.kind !== 'strip' && (s.points || []).length > 1 && (s.kind !== 'fence' || s.fence_kind === 'board')) along(s.points, s.height_m || 1.2, false);
  for (const s of sc.surfaces || []) if (s.edge === 'boards' && s.lift_m > 0 && s.ring) along(s.ring, 0.6, true);       // a deck (V5.12)
  // What stands or lies on it by itself, and down in a dip (V5.12).
  const spot = (x, y, r, k) => { const px = X(x), py = Y(y), R = r * sx, grd = g.createRadialGradient(px, py, 0, px, py, R), c = (q) => { const v = Math.round(255 * (1 - k * q)); return `rgb(${v},${v},${v})`; }; grd.addColorStop(0, c(1)); grd.addColorStop(0.62, c(0.85)); grd.addColorStop(1, c(0)); g.fillStyle = grd; g.fillRect(px - R, py - R, 2 * R, 2 * R); };
  for (const s of sc.structures || []) if (s.facing_deg == null) spot(s.x, s.y, 0.12 + 0.62 * Math.max(0.14, s.size_m || 0.6), 0.42);
  for (const s of sc.surfaces || []) for (const [x, y, r] of s.rocks || []) if (r > 0.1) spot(x, y, r * 1.35, 0.5);
  if (typeof SITE_SHAPES !== 'undefined') for (const s of SITE_SHAPES) if (s.up < 0) {
    g.lineJoin = g.lineCap = 'round'; const pts = s.line || s.ring, deep = Math.min(1, -s.up / 0.24);
    if (s.ring) { g.save(); g.beginPath(); pts.forEach((q, k) => (k ? g.lineTo(X(q[0]), Y(q[1])) : g.moveTo(X(q[0]), Y(q[1])))); g.closePath(); g.clip(); g.fillStyle = 'rgb(196,196,196)'; g.fill(); g.globalCompositeOperation = 'screen'; }
    for (let i = 1; i <= 5; i++) {
      const v = Math.round(s.ring ? 14 * deep : 255 - 14 * deep); g.strokeStyle = `rgb(${v},${v},${v})`; g.lineWidth = 2 * sx * (s.ring ? s.bank * (1.1 - i * 0.18) : s.half * (1.02 - i * 0.16));
      g.beginPath(); pts.forEach((q, k) => (k ? g.lineTo(X(q[0]), Y(q[1])) : g.moveTo(X(q[0]), Y(q[1])))); if (s.ring) g.closePath(); g.stroke();
    }
    if (s.ring) g.restore();
    g.globalCompositeOperation = 'multiply';
  }
  g.globalCompositeOperation = 'source-over';
  for (const [ax, ay, bx, by] of [[0, 0, 1.4 * sx, 0], [N, 0, N - 1.4 * sx, 0], [0, 0, 0, 1.4 * sy], [0, N, 0, N - 1.4 * sy]]) {
    const out = g.createLinearGradient(ax, ay, bx, by); out.addColorStop(0, 'rgba(255,255,255,1)'); out.addColorStop(0.15, 'rgba(255,255,255,1)'); out.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = out; g.fillRect(0, 0, N, N);
  }
  // Lifted at the dark end only: open ground stays as it was.
  const v = Math.round(255 * GROUND_LEAST);
  g.globalCompositeOperation = 'screen'; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(0, 0, N, N);
  // And in its blue, what of the open ground lies under something that hides it whole: none there.
  // (A lawn lies three centimetres over it, and along its near edge the eye sees under that far. So
  // it does where the snow ends at what was shovelled.)
  g.globalCompositeOperation = 'lighter'; g.fillStyle = g.strokeStyle = '#00f'; g.fillRect(0, 0, N, N);
  const round = (ring) => { g.beginPath(); ring.forEach((q, k) => (k ? g.lineTo(X(q[0]), Y(q[1])) : g.moveTo(X(q[0]), Y(q[1])))); g.closePath(); };
  const hides = (draw) => { g.globalCompositeOperation = 'multiply'; g.fillStyle = '#ff0'; draw(); };
  const seen = (ring) => { g.globalCompositeOperation = 'lighter'; g.lineJoin = 'round'; g.lineWidth = 1.8 * Math.max(sx, sy); round(ring); g.stroke(); };
  if (typeof snowDeep === 'function' && snowDeep(sc) > 0.01) { hides(() => g.fillRect(2, 2, N - 4, N - 4)); for (const s of snowSwept(sc)) seen(s.ring); }
  else for (const s of sc.surfaces || []) if (s.base && s.ring && s.ring.length > 2) { round(s.ring); hides(() => g.fill()); seen(s.ring); }
  let t = GROUND_U.uGdShade.value;
  if (!t || !t.isCanvasTexture) { t = GROUND_U.uGdShade.value = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; }
  t.needsUpdate = true; GROUND_U.uGdShadeBox.value.set(x0, y0, 1 / w, 1 / h);
}

// ── a street, measured along itself ─────────────────────────────────────────

// Where each corner of a street's ring lies along it and from its middle, on
// the mesh as `aRun`. A ring is a strip, a long side first; its other side may
// follow the yard's outline (V4.94, src/scene_site.py), and where it does the
// strip is as wide as at the end it closes on.
function groundRun(geo, ring, from) {
  const [ax, ay] = ring[0], [bx, by] = ring[1], [cx, cy] = ring[ring.length - 1], len = Math.hypot(bx - ax, by - ay) || 1, ux = (bx - ax) / len, uy = (by - ay) / len;
  const wide = Math.hypot(cx - ax, cy - ay), mx = (ax + cx) / 2, my = (ay + cy) / 2, pos = geo.attributes.position, run = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i) - mx, y = -pos.getZ(i) - my;
    run[i * 3] = (from || 0) + x * ux + y * uy; run[i * 3 + 1] = x * -uy + y * ux; run[i * 3 + 2] = wide / 2;
  }
  geo.setAttribute('aRun', new THREE.BufferAttribute(run, 3));
  return len;
}

// How concrete is tooled: across its narrow side in two, or in more where a slab
// would be wider than `most`; not at all where one would be less than `least`; and
// along it in slabs about as long as they are wide.
const SLAB_M = { least: 1.1, most: 3.0 };
// [how many slabs, along its longest side and across, how long one is]. `own`: the
// ring in metres along that side and across it, from one corner of its box.
function slabsOf(ring) {
  let ux = 1, uy = 0, most = 0;
  ring.forEach(([ax, ay], i) => { const [bx, by] = ring[(i + 1) % ring.length], l = Math.hypot(bx - ax, by - ay); if (l > most) { most = l; ux = (bx - ax) / l; uy = (by - ay) / l; } });
  const s = ring.map(([x, y]) => x * ux + y * uy), c = ring.map(([x, y]) => y * ux - x * uy), s0 = Math.min(...s), c0 = Math.min(...c);
  const long = Math.max(0.01, Math.max(...s) - s0), wide = Math.max(0.01, Math.max(...c) - c0), in_ = (by, m) => Math.max(1, Math.round(by / m));
  const across = Math.min(long, wide) < 2 * SLAB_M.least ? 1 : Math.max(2, Math.ceil(Math.min(long, wide) / SLAB_M.most - 0.05)), each = Math.min(long, wide) / across;
  const n = long >= wide ? [in_(long, each), across] : [across, in_(wide, each)];
  return { ux, uy, s0, c0, n, pitch: [long / n[0], wide / n[1]] };
}
// Where each corner of it lies in its slabs, on the mesh as `aRun`: slabs along, slabs across, and how long one is.
// (Counted from a number of its own, for each slab is a little paler or darker than the next, and no two drives alike.)
function slabRun(geo, ring) {
  const { ux, uy, s0, c0, pitch } = slabsOf(ring), pos = geo.attributes.position, run = new Float32Array(pos.count * 3);
  const from = Math.abs(Math.floor(ring[0][0] * 7 + ring[0][1] * 13)) % 97;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = -pos.getZ(i);
    run[i * 3] = from + (x * ux + y * uy - s0) / pitch[0]; run[i * 3 + 1] = (y * ux - x * uy - c0) / pitch[1]; run[i * 3 + 2] = (pitch[0] + pitch[1]) / 2;
  }
  geo.setAttribute('aRun', new THREE.BufferAttribute(run, 3));
}

// ── and a walk that bends (V5.40) ───────────────────────────────────────────

// Cut by one box's sides, as a drive is, a walk that turns had joints askew to all but one of its stretches. A mason
// cuts each stretch square, and makes the corner a slab of its own; a walk that winds is cut as its sides fan out.

// A strip of one width along a line that turns (`strip_m`, src/path_line.py), wherever its ring begins: its two sides from
// one end to the other, corner facing corner, and which way each stretch runs; the longer of the two ends first. null for
// anything else, a straight one too.
function stripOf(ring) {
  const all = ring.length, n = all / 2;
  if (n < 3 || n % 1) return null;
  const way = ([ax, ay], [bx, by]) => { const l = Math.hypot(bx - ax, by - ay) || 1e-9; return [(bx - ax) / l, (by - ay) / l]; };
  for (let from = 0; from < n; from++) {
    const one = [], other = [], ways = [], wide = [];
    for (let i = 0; i < n; i++) { one.push(ring[(from + i) % all]); other.push(ring[(from + all - 1 - i) % all]); }
    for (let i = 0; i + 1 < n; i++) {
      const u = way(one[i], one[i + 1]), v = way(other[i], other[i + 1]), off = (p) => (p[1] - one[i][1]) * u[0] - (p[0] - one[i][0]) * u[1];
      if (u[0] * v[0] + u[1] * v[1] < 0.9986) break;                     // two sides of one stretch run alike
      ways.push(u); wide.push(off(other[i]), off(other[i + 1]));
    }
    const w = wide.reduce((m, v) => m + v, 0) / wide.length;
    if (ways.length < n - 1 || Math.abs(w) < 0.1 || wide.some((v) => Math.abs(v - w) > 0.04 * Math.abs(w) + 0.02)) continue;
    const long = (i) => Math.hypot(one[i][0] + other[i][0] - one[i + 1][0] - other[i + 1][0], one[i][1] + other[i][1] - one[i + 1][1] - other[i + 1][1]);
    return long(0) >= long(n - 2) ? { one, other, ways, wide: w } : { one: one.reverse(), other: other.reverse(), ways: ways.reverse().map(([x, y]) => [-x, -y]), wide: -w };
  }
  return null;
}

// Its slabs, in pieces with four corners: [{ring, x, y, each}], `x` and `y` what `aRun` says along its first side and the one
// across from it, and along the two between (the joints are where either is a whole number). Every turn over `SLAB_TURN`
// (radians) is a corner, and where the walk goes on from one by less than `SLAB_SCRAP` of a slab, to its end or to the
// next, that is poured with it. null where two corners run into each other.
const SLAB_TURN = 0.7, SLAB_SCRAP = 0.35;
function stripSlabs(ring) {
  const s = stripOf(ring); if (!s) return null;
  const n = s.one.length, w = Math.abs(s.wide), side = Math.sign(s.wide), across = w < 2 * SLAB_M.least ? 1 : Math.max(2, Math.ceil(w / SLAB_M.most - 0.05)), each = w / across;
  const turn = (i) => Math.atan2(s.ways[i - 1][0] * s.ways[i][1] - s.ways[i - 1][1] * s.ways[i][0], s.ways[i - 1][0] * s.ways[i][0] + s.ways[i - 1][1] * s.ways[i][1]);
  const mid = s.one.map(([x, y], i) => [(x + s.other[i][0]) / 2, (y + s.other[i][1]) / 2]);
  // The line square across stretch `i`, `t` metres on from its beginning; and how far on a line's two ends are there.
  const square = (i, t) => { const [x, y] = mid[i], [ux, uy] = s.ways[i], h = s.wide / 2; return [[x + t * ux + h * uy, y + t * uy - h * ux], [x + t * ux - h * uy, y + t * uy + h * ux]]; };
  const on = (i, p) => (p[0] - mid[i][0]) * s.ways[i][0] + (p[1] - mid[i][1]) * s.ways[i][1];
  // Its runs, from corner to corner: where each begins and ends, and the gentle turns in it.
  const runs = [{ stops: [{ i: 0, t: 0, line: [s.one[0], s.other[0]] }] }], stop = (i, t, line) => ({ i, t, line });
  for (let i = 1; i < n; i++) {
    const run = runs[runs.length - 1], t = on(i - 1, mid[i]), a = i + 1 < n ? turn(i) : 0;
    if (Math.abs(a) <= SLAB_TURN) { run.stops.push(stop(i - 1, t, [s.one[i], s.other[i]])); continue; }
    const back = w / 2 * Math.tan(Math.abs(a) / 2), inner = a * side > 0 ? 1 : 0;      // which side of the line is the inside of the turn
    run.stops.push(stop(i - 1, t - back, square(i - 1, t - back)));
    runs.push({ stops: [stop(i, back, square(i, back))], corner: { inner, out: [s.one[i], s.other[i]][1 - inner] } });
  }
  const from = Math.abs(Math.floor(ring[0][0] * 7 + ring[0][1] * 13)) % 97, out = []; let k = from;
  for (let r = 0; r < runs.length; r++) {
    const { stops, corner } = runs[r], z = stops[stops.length - 1]; let long = 0;
    stops.forEach((p, j) => { const q = stops[j - 1]; p.at = long += !q ? 0 : q.i === p.i ? p.t - q.t : Math.hypot(mid[p.i][0] + p.t * s.ways[p.i][0] - q.line[0][0] / 2 - q.line[1][0] / 2, mid[p.i][1] + p.t * s.ways[p.i][1] - q.line[0][1] / 2 - q.line[1][1] / 2); });
    if (long < -0.01 || stops.some((p, j) => j && p.at < stops[j - 1].at - 0.01)) return null;
    const scrap = corner && across === 1 && long < SLAB_SCRAP * each, low = scrap ? long / (long + w) : 0;
    if (corner) {
      const before = runs[r - 1].stops, [f1, f2] = [before[before.length - 1].line, stops[0].line].map((l) => l[1 - corner.inner]), c = stops[0].line[corner.inner];
      out.push({ ring: [c, f1, corner.out, f2], x: [k, k + across], y: [low, across], each });
      if (scrap && long > 0.01) out.push({ ring: [z.line[corner.inner], c, f2, z.line[1 - corner.inner]], x: [k, k + 1], y: [0, low], each });
      k += across;
    }
    if (scrap || long < 0.01) continue;
    const count = Math.max(1, Math.round(long / each)), pitch = long / count, cuts = stops.slice();
    for (let j = 1; j < count; j++) {
      const at = j * pitch, next = stops.findIndex((p) => p.at > at), i = stops[next].i, t = stops[next].t - (stops[next].at - at), line = square(i, t);
      // Square across its stretch, but where that runs into a turn: there it is cut as the sides fan out, by `x` alone.
      if (Math.min(...stops[next].line.map((p) => on(i, p))) - t > 0.05 && t - Math.max(...stops[next - 1].line.map((p) => on(i, p))) > 0.05) cuts.push({ i, t, at, line });
    }
    cuts.sort((a, b) => a.at - b.at);
    for (let j = 1; j < cuts.length; j++) {
      const a = cuts[j - 1], b = cuts[j];
      if (b.at - a.at > 1e-4) out.push({ ring: [a.line[0], a.line[1], b.line[1], b.line[0]], x: [k + a.at / pitch, k + b.at / pitch], y: [0, across], each: (each + pitch) / 2 });
    }
    k += count;
  }
  return out;
}

// Those slabs as one geometry, each laid by `lay(ring)`: a place in one is as far along it as it is from the one side and the other.
function slabsLaid(slabs, lay) {
  const off = ([ax, ay], [bx, by], x, y) => Math.abs((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / (Math.hypot(bx - ax, by - ay) || 1e-9);
  const geos = slabs.map(({ ring: [a, b, c, d], x, y, each }) => {
    const geo = lay([a, b, c, d]), pos = geo.attributes.position, run = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) {
      const px = pos.getX(i), py = -pos.getZ(i), x0 = off(a, b, px, py), x1 = off(c, d, px, py), y0 = off(d, a, px, py), y1 = off(b, c, px, py);
      run[i * 3] = x[0] + (x[1] - x[0]) * x0 / (x0 + x1 || 1); run[i * 3 + 1] = y[0] + (y[1] - y[0]) * y0 / (y0 + y1 || 1); run[i * 3 + 2] = each;
    }
    geo.setAttribute('aRun', new THREE.BufferAttribute(run, 3));
    return geo;
  });
  const laid = geos.filter((g) => g.attributes.position.count);
  return laid.length > 1 ? mergeGeometries(laid, false) : laid[0] || geos[0];
}

// ── stones let into a lawn ──────────────────────────────────────────────────

// Where whole stones lie in a ring, [x, y, how large, which way] each: none over
// its edge (laid as a pattern they were cut along it), and a step from one to the
// next. Looked for from one end to the other, so on a narrow path they fall to
// the left and the right by turns, as feet do.
const STONE_M = 0.31, STONE_STEP_M = 0.66;       // from a stone's middle to its farthest edge, and to the next one's middle
function stoneSpots(ring) {
  const pts = _stops(ring.concat([ring[0]]), 0.5), mx = pts.reduce((s, p) => s + p[0], 0) / pts.length, my = pts.reduce((s, p) => s + p[1], 0) / pts.length;
  let xx = 0, yy = 0, xy = 0; for (const [x, y] of pts) { xx += (x - mx) * (x - mx); yy += (y - my) * (y - my); xy += (x - mx) * (y - my); }
  const long = 0.5 * Math.atan2(2 * xy, xx - yy), c = Math.cos(long), s = Math.sin(long), own = ring.map(([x, y]) => [(x - mx) * c + (y - my) * s, (y - my) * c - (x - mx) * s]);
  const a0 = Math.min(...own.map((p) => p[0])), a1 = Math.max(...own.map((p) => p[0])), b0 = Math.min(...own.map((p) => p[1])), b1 = Math.max(...own.map((p) => p[1]));
  const clear = (a, b) => own.reduce((m, p, i) => { const q = own[(i + 1) % own.length], dx = q[0] - p[0], dy = q[1] - p[1], t = Math.max(0, Math.min(1, ((a - p[0]) * dx + (b - p[1]) * dy) / (dx * dx + dy * dy || 1))); return Math.min(m, Math.hypot(a - p[0] - dx * t, b - p[1] - dy * t)); }, 1e9);
  const hash = (k) => { const v = Math.sin(k * 12.9898 + 4.1) * 43758.5453; return v - Math.floor(v); }, each = Math.max(0.09, Math.sqrt((a1 - a0) * (b1 - b0) / 4000)), may = [];
  let k = 0, widest = 0;
  for (let a = a0 + each / 2; a < a1; a += each) for (let b = b0 + each / 2; b < b1; b += each) {
    const p = a + (hash(++k) - 0.5) * each * 0.8, q = b + (hash(k + 0.5) - 0.5) * each * 0.8;
    if (_inRing(p, q, own)) { const d = clear(p, q); widest = Math.max(widest, d); may.push([p, q, d, k]); }
  }
  // Where the way is narrower than a stone, smaller ones.
  const size = Math.max(0.3, Math.min(1, 0.88 * widest / STONE_M)), need = Math.min(STONE_M * size, 0.88 * widest), out = [];
  for (const [p, q, d, i] of may) if (d >= need && !out.some((o) => Math.hypot(o[0] - p, o[1] - q) < STONE_STEP_M * size)) out.push([p, q, i]);
  return out.map(([p, q, i]) => [mx + p * c - q * s, my + p * s + q * c, size * (0.9 + 0.1 * hash(i + 0.25)), hash(i + 0.75) * Math.PI * 2]);
}

// Those stones as one mesh's geometry, `up` over the ground: each a small square
// that knows which stone of the picture it shows and which way it is turned.
function stonesLaid(ring, terrain, up, size) {
  const pos = [], at = [], idx = [], q = 0.36;
  stoneSpots(ring).forEach(([x, y, k, turn], i) => {
    const [cx, cy] = GROUND_STONES[i % GROUND_STONES.length], c = Math.cos(turn), s = Math.sin(turn), v = pos.length / 3;
    for (const [u, w] of [[-q, -q], [q, -q], [q, q], [-q, q]]) {
      const px = x + (u * c - w * s) * k, py = y + (u * s + w * c) * k;
      pos.push(px, groundHeightAt(px, py, terrain) + up, -py); at.push(cx * size + u, cy + w / size, c, s);
    }
    idx.push(v, v + 1, v + 2, v, v + 2, v + 3);
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('aEdge', new THREE.Float32BufferAttribute(at, 4));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); geo.setIndex(idx); geo.computeVertexNormals();
  return geo;
}

// ── grass over an edge ──────────────────────────────────────────────────────

// Which drawn surface is seen at a place, by the order they are painted; none
// under a building, and where nothing is drawn the open ground, if that is a lawn.
// `lies`: a scene's surfaces, the last painted first, and its buildings, each with
// the box it is in: a park has three hundred outlines, and was asked for every
// hand's breadth of every edge (V4.86).
function _gdLies(sc) {
  const boxed = (kind, ring, r) => { const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]); return { kind, in: inRingOf(ring), r, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) }; };
  const tops = (sc.surfaces || []).map((s, i) => (s.ring && s.ring.length > 2 ? boxed(s.kind, s.ring, (SURFACE_LOOK[s.kind] || SURFACE_LOOK.custom).rank + i * 1e-3) : null)).filter((b) => b && b.r > -1);
  if (sc.ground === 'quiet_lawn') for (const [kind, ring] of streetLies(sc)) tops.push(boxed(kind, ring, 0));       // 02u-street.js
  const by = (list) => byMetre(list, (b) => [b.x0, b.y0, b.x1, b.y1]);
  return { open: openGround(sc), tops: by(tops.sort((a, b) => b.r - a.r)), roofs: by((sc.buildings || []).filter((b) => b.kind !== 'canopy' && b.ring && b.ring.length).map((b) => boxed(b.kind, b.ring, 0))) };
}
function _gdTopAt(lies, x, y) {
  const over = (b) => x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1 && b.in(x, y), top = lies.tops(x, y).find(over);
  return (top || lies.open) && !lies.roofs(x, y).some(over) ? (top ? top.kind : lies.open) : null;
}

// What the strip below is drawn with, kept as the surfaces' own are: `lawn` the yard's
// own or the quiet one round it, in one program (it ends well before the haze begins).
function fringeMat(asleep, kind = 'lawn') {
  const made = groundSquare(asleep ? 'lawn_asleep_edge' : 'lawn_edge'), lawn = groundSquare(asleep ? 'lawn_asleep' : 'lawn');
  if (!made || !lawn) return null;
  const key = 'fringe' + (kind === 'lawn' ? '' : '|' + kind) + (asleep ? '|d' : '') + QUALITY;
  let mat = SITE_MATS[key];
  if (!mat) {
    mat = SITE_MATS[key] = groundLit(new THREE.MeshStandardMaterial(Object.assign({ roughness: 1 }, _gdBlend(), _sitePulled())), Object.assign({}, made, { mean: lawn.mean }), Object.assign({}, GROUND_LOOK[kind], { stage: false }), 0, true);
    mat.userData.look = 'fringe';
  }
  return mat;
}
// A bed cut into a lawn, a path across it: along every edge that has lawn on its
// far side, a strip of grass hanging over it, laid last. It is paint like what
// it lies on: no depth, and drawn before anything that stands. Round a pond it
// hangs over the stones, whose far side is not the pond's own edge. The street's
// edges are such edges too, as far as the yard's own stage goes (V4.97).
//
// Where it lies is the yard's and not the month's, so the strip itself is kept
// for as long as nothing it lies along has changed: a park has two hundred
// outlines, and they were walked again for every step of a slider (V4.86).
let _FRINGE = { key: '', geos: {} };         // geos: by the lawn that hangs over
function siteSharedGeos() { return Object.values(_FRINGE.geos); }      // (what a rebuild must not free: 05-flowers.js)
function fringeOf(sc) {
  const key = JSON.stringify([sc.ground === 'quiet_lawn' && [sc.street, sc.bounds], (sc.surfaces || []).map((s) => [s.kind, s.lift_m, s.shore_m, s.ring]), (sc.buildings || []).map((b) => [b.kind, b.ring]), (sc.lines || []).filter((l) => l.sunk_m), sc.mulch_rings || 0, sc.terrain || 0]);
  if (key !== _FRINGE.key) {
    for (const geo of siteSharedGeos()) geo.dispose();
    _FRINGE = { key: key, geos: _fringeLaid(sc) };
  }
  return _FRINGE.geos;
}
function buildFringe(group, sc) {
  const m = sc.month;
  if (typeof QUALITY === 'undefined' || QUALITY === 0 || _winter(m) || !hasFringe(sc)) return;
  const geos = fringeOf(sc);
  if (geos.cut) { const mesh = new THREE.Mesh(geos.cut, cutMat()); mesh.name = 'cut-edge'; mesh.renderOrder = SITE_ORDER + _SITE_UP - 0.6; group.add(mesh); }
  for (const kind in geos) {
    if (kind === 'cut') continue;
    const mat = fringeMat(seasonGround(m) === 'waking', kind);
    if (!mat) return;
    groundTurn(mat, seasonGround(m), kind);
    const mesh = new THREE.Mesh(geos[kind], mat);
    mesh.name = 'fringe' + (kind === 'lawn' ? '' : ':' + kind); mesh.receiveShadow = true; mesh.renderOrder = SITE_ORDER + _SITE_UP - 0.5;     // over every painted surface, under a raised bed
    group.add(mesh);
  }
}
// Where a spade went down along a lawn there is a step, a hand wide, that little light gets into: how dark, by what lies
// on its far side (V5.12; a bed lay in the lawn like a carpet).
const CUT = { wide: 0.085, dark: { bed: 0.62, mulch: 0.6, rain_garden: 0.45, rock: 0.45, gravel: 0.42, wood_chips: 0.55, flagstone: 0.3, pavers: 0.34, concrete: 0.34, asphalt: 0.34 }, row: [[-0.012, 0], [0.004, 1], [0.022, 0.85], [0.085, 0]],
  // What was dug is damp along its edge, a foot in, and dry on its crown; and nobody holds a spade to a line.
  dug: /^(bed|mulch|rain_garden)$/, damp: [[-0.012, 0], [0.004, 1], [0.022, 0.85], [0.08, 0.42], [0.2, 0.2], [0.42, 0]] };
function cutMat() { return SITE_MATS.cut || (SITE_MATS.cut = new THREE.MeshBasicMaterial(Object.assign({ color: 0x0c0805, vertexColors: true }, _gdBlend(), _sitePulled()))); }
// Whether a scene has edges at all that grass could hang over.
// (A walk has no lawn, and nothing cut into one: V5.14.)
function hasFringe(sc) { const open = openGround(sc); return !(open && open !== 'quiet_lawn') && !!((sc.surfaces || []).length || (sc.ground === 'quiet_lawn' && sc.street)); }
// Its strips, all of one lawn in one: {lawn, quiet_lawn}, each where there are any.
function _fringeLaid(sc) {
  const t = sc.terrain || null, of = GROUND_OF.lawn_edge, lies = _gdLies(sc), laid = { lawn: [[], [], []], quiet_lawn: [[], [], []] }, cut = [[], [], []];
  const strip = (ring, rank, within, kind) => {
    const area = ring.reduce((s, p, i) => { const q = ring[(i + 1) % ring.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0);
    const pts = _stops((area > 0 ? ring : ring.slice().reverse()).concat([area > 0 ? ring[0] : ring[ring.length - 1]]), 0.35), n = pts.length - 1;   // the inside on its left
    if (n < 3) return;
    const ways = Array.from({ length: n }, (_, i) => { const dx = pts[i + 1][0] - pts[i][0], dy = pts[i + 1][1] - pts[i][1], l = Math.hypot(dx, dy) || 1; return [dx / l, dy / l, l]; });
    // Where each stop's strip lies: across the mean of the two stretches it joins.
    const across = pts.map((_, i) => { const a = ways[(i + n - 1) % n], b = ways[i % n]; let nx = -a[1] - b[1], ny = a[0] + b[0]; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l; const k = Math.min(1.6, 1 / Math.max(0.3, nx * -b[1] + ny * b[0])); return [nx * k, ny * k]; });
    const up = _SITE_LIFT_M * (rank + 1) + 0.002; let along = Math.abs(ring[0][0] * 3.7 + ring[0][1] * 1.3) % 1;
    for (let i = 0; i < n; i++) {
      const [ux, uy, l] = ways[i], mx = (pts[i][0] + pts[i + 1][0]) / 2 + uy * 0.05, my = (pts[i][1] + pts[i + 1][1]) / 2 - ux * 0.05;
      const on = !within || within(mx, my) ? laid[_gdTopAt(lies, mx, my)] : null;
      if (on) {
        const [pos, edge, idx] = on, v0 = pos.length / 3;
        for (const [j, s] of [[i, 0], [i, 1], [i + 1, 0], [i + 1, 1]]) {
          const d = of.from + s * of.tall * (CUT.dug.test(kind) ? 0.92 + 0.2 * Math.sin(pts[j][0] * 3.9 + pts[j][1] * 5.3 + 1.8 * Math.sin(pts[j][0] * 2.3 - pts[j][1] * 1.9)) : 1), x = pts[j][0] + across[j][0] * d, y = pts[j][1] + across[j][1] * d;
          pos.push(x, groundHeightAt(x, y, t) + up, -y); edge.push(along + (j > i ? l : 0), s, ux, uy);
        }
        idx.push(v0, v0 + 2, v0 + 1, v0 + 1, v0 + 2, v0 + 3);
        const dark = CUT.dark[kind];
        if (dark) {
          const [cp, cc, ci] = cut, c0 = cp.length / 3, row = CUT.dug.test(kind) ? CUT.damp : CUT.row, n = row.length;
          // Deeper here and shallower there, as a spade goes.
          for (const j of [i, i + 1]) for (const [d, a] of row) { const deep = 0.8 + 0.35 * Math.sin(pts[j][0] * 5.1 + 1.7 * Math.sin(pts[j][1] * 4.3)), x = pts[j][0] + across[j][0] * d * deep, y = pts[j][1] + across[j][1] * d * deep; cp.push(x, groundHeightAt(x, y, t) + up - 0.001, -y); cc.push(1, 1, 1, a * dark * (0.75 + 0.25 * deep)); }
          for (let q = 0; q + 1 < n; q++) ci.push(c0 + q, c0 + n + q, c0 + q + 1, c0 + q + 1, c0 + n + q, c0 + n + q + 1);
        }
      }
      along += l;
    }
  };
  for (const s of sc.surfaces || []) if (!/^(lawn|meadow|young_meadow|seeded|stepping_stones)$/.test(s.kind) && !(s.lift_m > 0) && !(s.shore_m > 0) && s.ring && s.ring.length > 2) strip(s.ring, (SURFACE_LOOK[s.kind] || SURFACE_LOOK.custom).rank, null, s.kind);
  if (typeof ringOut === 'function') for (const s of sc.surfaces) if (s.shore_m > 0 && s.ring && s.ring.length > 2) strip(ringOut(s.ring, s.shore_m * 0.42), SURFACE_LOOK.shore.rank);
  for (const [x, y, r] of sc.mulch_rings || []) strip(Array.from({ length: 20 }, (_, i) => [x + r * Math.cos(i * Math.PI / 10), y + r * Math.sin(i * Math.PI / 10)]), SURFACE_LOOK.mulch.rank, null, 'mulch');
  if (lies.open) {
    const b = sc.bounds, near = (x, y) => x > b.min_x - 12 && x < b.max_x + 12 && y > b.min_y - 12 && y < b.max_y + 12;
    for (const [, ring] of streetLies(sc)) { const q = _tuftBox(ring, 12); if (q[0] < b.max_x && q[2] > b.min_x && q[1] < b.max_y && q[3] > b.min_y) strip(ring, 0, near); }
  }
  const out = {};
  if (cut[2].length) {
    const geo = out.cut = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(cut[0], 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(cut[1], 4)); geo.setIndex(cut[2]);
  }
  for (const kind in laid) {
    const [pos, edge, idx] = laid[kind];
    if (!idx.length) continue;
    const geo = out[kind] = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('aEdge', new THREE.Float32BufferAttribute(edge, 4));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); geo.setIndex(idx); geo.computeVertexNormals();
  }
  return out;
}
