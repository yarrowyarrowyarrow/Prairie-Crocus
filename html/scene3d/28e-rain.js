// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings, so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── The shower (V4.15, F330; redrawn V5.13, F433 and F434) ──────────────────
// Design principle P5 (perception is constructed: make invisible ecology
// visible) — see docs/DESIGN_PHILOSOPHY.md.
//
// A beat of the Flyover, never a button (the owner, V4.16: "I need less options
// not more"): the sky closes over the yard, it rains for a quarter of a minute,
// and the water off the roof comes down each downspout and runs where Design ›
// Water says it runs. Where it goes is Python's (src/runoff.py, traced on the City's
// heights in the Water page's worker, handed over as src/scene_water.py's
// items by window.permaSetWater); this decides nothing about it. A downspout
// whose way is not known (too flat, no heights) pools where it lands and says
// so: no path is invented for it (P9). One with a rain barrel at its foot
// fills that first, so its water starts later. Each is numbered at its foot,
// with the Water page's own sentence in a note at the top left.
//
// What makes a picture of rain is mostly not the drops:
//
//   * the light (_clouds). No sun, so no shadows; a grey sky that lights
//     everything from above, and the far side of the street in a haze;
//   * wet ground (groundWets, which 02h-groundlook.js asks as it makes a ground's
//     program). What is porous goes dark, what is hard takes a film with the sky in
//     it, and the low places of a walk or a road stand full. A roof's shingles
//     and a wall's boards are drawn as ground is, so they are wet too;
//   * drops in the air at three depths (fallingDepth, 01-core.js), slanting with the wind;
//   * and where they land: a fleck, for a tenth of a second (_flecks).
//
// Drawn on demand and gone when it ends: nothing here runs unless it rains.
// stepRain is called from the render loop (08-modes.js, typeof-guarded: this
// chunk loads later). It falls on the month it was asked for with: while that is
// on its way (28h-quick.js) it waits. (From V4.86, when a scene came to be offered,
// until V5.13 it began at once on the month before, and ended as its own stood.)

let WATER = [];               // the items (src/scene_water.py)
let _rain = null;             // the shower under way: its meshes and clock
let _rainAwaits = false;      // asked for, and its month does not stand yet

const RAIN = {
  seconds: 15,                // how long it rains
  fade: 2.4,                  // and thins out over, while the sky opens
  gather: 2.6,                // seconds the sky takes to close
  from: [0.7, 3.6],           // seconds from which it rains, and rains its hardest
  soak: 6,                    // seconds the ground takes to be wet through,
  dry: 30,                    // and to dry
  fall: 8.2,                  // metres a second (a shower's drops: 6 to 9)
  slant: 0.16,                // of that, along the wind
  shutter: 1 / 26,            // seconds a drop is seen to draw its line in
  depths: [
    { n: 800, box: [13, 11], wide: 0.0035, least: 1.2, most: 3.2, alpha: 0.42, long: 1 },
    { n: 6000, box: [40, 26], wide: 0.005, least: 1.1, most: 2, alpha: 0.5, long: 1.5 },
    { n: 13000, box: [120, 64], wide: 0.012, least: 1, most: 1.4, alpha: 0.42, long: 2.6 },
  ],
  flecks: 5200,               // places where a drop is seen to land: what is hard, for the most part, and the roofs
  round: 6,                   // metres round the yard that has them
  start: 1.5,                 // seconds before the roof's water reaches the ground
  barrel: 3.5,                // more, while a barrel at the foot fills
  run: 1.2,                   // metres a second the water runs over the ground, or as much
  within: 8,                  // as brings the longest run to its end in so many seconds
  wide: [0.13, 0.36],         // metres across: at the pipe, and once it has spread
  pool: 1.15,                 // metres a pool's radius grows to
};
// A shower's sky and light, laid over the hour's own by how far it has closed.
// (Its cloud is a term of the dome's own shader, by `uClouds`: 01-core.js.)
const CLOUD = {
  // The sky's two as they are to be seen: the dome writes its numbers as they stand (01-core.js).
  zenith: new THREE.Color().setRGB(0.5, 0.548, 0.602), horizon: new THREE.Color().setRGB(0.755, 0.79, 0.815), light: new THREE.Color(0xdbe3e9),
  sun: 0.15, sky: 1.95,       // times what each gives on a clear day
  near: 16, far: 330,         // metres from which it hazes, and to
  expose: 1.04,
};

const _RAIN_CSS = [
  '#rain-note { position: absolute; left: 14px; top: calc(8.5% + 12px); z-index: 9; display: none;',
  '  max-width: min(360px, 44%); background: rgba(20,27,32,.86); color: #e8eef2; border-radius: 8px;',
  '  padding: 9px 13px; font-family: system-ui, sans-serif; font-size: 13px; line-height: 1.45; }',
  'body.raining #rain-note { display: block; }',
  '#rain-note b { color: #a9d8ff; }',
  '#rain-note ul { margin: 4px 0 0; padding-left: 16px; }',
].join('\n');

function _rainDom() {
  if (document.getElementById('rain-note')) return;
  const css = document.createElement('style');
  css.textContent = _RAIN_CSS;
  document.head.appendChild(css);
  const note = document.createElement('div');
  note.id = 'rain-note';
  note.setAttribute('role', 'status');
  document.body.appendChild(note);
}

// What the note says: one line a downspout, in the Water page's words
// (_esc is 06-fly.js's).
// Downspouts that say the same are said once, with their numbers.
function rainNoteHtml(items) {
  if (!items.length)
    return '<b>Rain.</b> No downspout is drawn, so where the roof\'s water goes ' +
           'is not shown: place a downspout on a wall of the house.';
  const said = new Map();
  items.forEach((w, i) => {
    const words = w.words || 'Where it runs is not known.';
    if (!said.has(words)) said.set(words, []);
    said.get(words).push(i + 1);
  });
  const nums = (ns) => ns.length === 1 ? String(ns[0])
    : ns.slice(0, -1).join(', ') + ' and ' + ns[ns.length - 1];
  return '<b>Rain: where the roof\'s water goes</b><ul>' +
    [...said].map(([words, ns]) => '<li><b>' + nums(ns) + '</b>: ' + _esc(words) + '</li>').join('') +
    '</ul>';
}

// The points a downspout's water passes, in the scene's metres: down the pipe
// to the splash block, out to where it lands, then its run.
function waterRoute(w) {
  const pts = [w.spout, w.start].concat(w.path || []);
  const out = [];
  for (const p of pts) {
    const last = out[out.length - 1];
    if (!last || Math.hypot(p[0] - last[0], p[1] - last[1]) > 0.05) out.push(p);
  }
  return out;
}

// Each point's distance along the route, metres.
function routeLengths(pts) {
  const out = [0];
  for (let i = 1; i < pts.length; i++)
    out.push(out[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return out;
}

// Where along the route `s` metres from its start lies, [x, y].
function routeAt(pts, lens, s) {
  if (pts.length === 1) return pts[0];
  s = Math.max(0, Math.min(lens[lens.length - 1], s));
  let i = 1;
  while (i < lens.length - 1 && lens[i] < s) i++;
  const seg = lens[i] - lens[i - 1] || 1, k = (s - lens[i - 1]) / seg;
  return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k,
          pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k];
}

// ── the sky closes ──────────────────────────────────────────────────────────

const _FOG_CLEAR = [scene.fog.near, scene.fog.far];
let _cloudK = 0;              // how far it has: 0 the hour's own light, 1 a shower's
function _sunAltNow() {
  const v = skyU.uSunDir.value, s = lastSceneObj && lastSceneObj.sun;
  if (s && sunVector(s.azimuth_deg, s.altitude_deg).distanceToSquared(v) < 1e-12) return s.altitude_deg;
  return Math.asin(Math.max(-1, Math.min(1, v.y))) * 180 / Math.PI;
}
// The hour's own light is said again first, by what always says it: whatever moved the sun
// meanwhile is heard, and at 0 the light is what it was to the last bit.
function _clouds(k) {
  if (sceneNight || (!k && !_cloudK)) { _cloudK = 0; skyU.uClouds.value = 0; scene.fog.near = _FOG_CLEAR[0]; scene.fog.far = _FOG_CLEAR[1]; return; }
  updateAtmosphere(_sunAltNow());
  relight();
  _cloudK = skyU.uClouds.value = k;
  scene.fog.near = _FOG_CLEAR[0]; scene.fog.far = _FOG_CLEAR[1];
  if (!k) return;
  skyU.uZenith.value.lerp(CLOUD.zenith, k); skyU.uHorizon.value.lerp(CLOUD.horizon, k);
  skyU.uSunGlow.value.multiplyScalar(1 - k);
  sun.color.lerp(CLOUD.light, k);
  sun.intensity *= 1 + (CLOUD.sun - 1) * k;
  hemi.color.lerp(CLOUD.light, k); hemi.intensity *= 1 + (CLOUD.sky - 1) * k;
  hemi.groundColor.copy(groundLight(_cloudTmp)).multiply(groundAlbedo()).multiplyScalar((1 - 0.35 * k) / hemi.intensity);
  renderer.toneMappingExposure *= 1 + (CLOUD.expose - 1) * k;
  _hazeOfSky();
  scene.fog.near = _FOG_CLEAR[0] * Math.pow(CLOUD.near / _FOG_CLEAR[0], k); scene.fog.far = _FOG_CLEAR[1] * Math.pow(CLOUD.far / _FOG_CLEAR[1], k);
}
const _cloudTmp = new THREE.Color();

// ── wet ground ──────────────────────────────────────────────────────────────

// How wet it is, how hard it is raining (both 0 to 1) and when it is, for every ground there is.
const RAIN_WET = { uRnWet: { value: 0 }, uRnFalls: { value: 0 }, uRnNow: { value: 0 } };
// What each kind of ground does in the rain, by what it is made of (GROUND_OF's `make`): how dark it goes,
// and how much of a film it holds. (Dry soil and concrete go to half or so; grass sheds it.)
const _WET_KINDS = {
  grass: [0.84, 0.16], fringe: [0.84, 0], soil: [0.6, 0.3], chips: [0.62, 0.25], asphalt: [0.5, 0.95], concrete: [0.56, 0.8], slabs: [0.58, 0.75],
  stepping: [0.58, 0.7], gravel: [0.62, 0.4], cobbles: [0.55, 0.8], shingles: [0.74, 0.5], laps: [0.86, 0.3], snow: [1, 0],
};
const _RINGS = `float rnHash( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
// Rings where drops land in standing water: which way it leans at \`m\`, metres, and none where a pixel is \`wide\`r than one.
vec2 rnRings( vec2 m, float now, float wide ) {
  vec2 lean = vec2( 0.0 );
  if ( wide > 0.03 ) return lean;
  for ( int k = 0; k < 3; k ++ ) {
    float each = 0.24 - 0.05 * float( k ); vec2 q = m / each + float( k ) * 7.31, c = floor( q ), f = fract( q ) - 0.5;
    float h = rnHash( c ), beat = now * ( 1.2 + h ) + h * 17.0, n = floor( beat ), life = fract( beat );
    vec2 d = f - ( vec2( rnHash( c + n ), rnHash( c - n - 3.1 ) ) - 0.5 ) * 0.5; float r = length( d ), off = ( r - life * 0.42 ) / 0.07;
    lean += d / max( r, 1e-3 ) * sin( off * 3.0 ) * exp( - off * off ) * ( 1.0 - life );
  }
  return lean * smoothstep( 0.03, 0.006, wide );
}
`;
const _WET_PARS = `uniform float uRnWet, uRnFalls, uRnNow; uniform vec2 uRnKind; uniform vec3 uRnZen, uRnHor;
` + _RINGS;
const _WET_MAP = `
if ( uRnWet > 0.0 ) {
  // A wall takes less than what faces the sky, and the low places of what is hard fill first.
  float rnUp = smoothstep( 0.1, 0.55, gdN.y ), rnOn = uRnWet * mix( 0.4, 1.0, rnUp );
  float rnLow = smoothstep( 0.5, 0.68, gdWideA.r * 0.6 + gdWideB.b * 0.34 + 0.16 * ( 1.0 - gdFace.a ) ) * smoothstep( 0.45, 0.75, uRnKind.y ) * smoothstep( 0.7, 0.97, gdN.y ) * smoothstep( 0.35, 1.0, uRnWet );
  gdColour.rgb *= mix( 1.0, uRnKind.x * ( 1.0 - 0.3 * rnLow ), rnOn );
  // The sky is seen in it, the more the lower one looks along it.
  vec3 rnN = normalize( mix( gdN + ( gdT * gdTilt.x + gdB * gdTilt.y ) * 0.3, gdN, rnLow ) );
  if ( rnLow > 0.05 && uRnFalls > 0.0 ) { vec2 rnR = rnRings( vec2( vGdW.x, - vGdW.z ), uRnNow, 0.0012 * gdFar / max( gdEye.z, 0.15 ) ) * 0.22 * uRnFalls * rnLow; rnN = normalize( rnN + vec3( rnR.x, 0.0, - rnR.y ) ); }
  float rnF = 0.025 + 0.975 * pow( 1.0 - clamp( dot( rnN, gdV ), 0.0, 1.0 ), 5.0 );
  vec3 rnSky = mix( uRnZen, uRnHor, pow( 1.0 - clamp( reflect( - gdV, rnN ).y, 0.0, 1.0 ), 2.2 ) );
  totalEmissiveRadiance += rnSky * rnSky * rnF * mix( 0.45 * uRnKind.y, 1.25, rnLow ) * rnOn;
}
`;
// The one thing 02h-groundlook.js asks of this chunk, as it writes a ground's program: `of` is its row of GROUND_OF.
function groundWets(shader, fragment, of) {
  Object.assign(shader.uniforms, RAIN_WET, { uRnZen: skyU.uZenith, uRnHor: skyU.uHorizon, uRnKind: { value: new THREE.Vector2(...(_WET_KINDS[of && of.make] || [0.75, 0.2])) } });
  return _WET_PARS + fragment.replace('diffuseColor *= gdColour;', _WET_MAP + 'diffuseColor *= gdColour;');
}
// What has no square of its own (a plain path, a ground of the person's own colour, all of it at Stylised) is a picture
// on a sheet: it wears a darker twin of its paint while it is wet, and its own again. (Its own is shared, and kept.)
let _painted = null;          // [the mesh, its paint, the twin's, how dark it goes]
function _paintWets(wet) {
  if (!_painted) {
    if (!wet || !designGroup) return;
    _painted = [];
    designGroup.traverse((o) => {
      const mat = o.isMesh && o.renderOrder < 0 ? o.material : null;
      if (!mat || !mat.isMeshStandardMaterial || mat.userData.ground || Object.prototype.hasOwnProperty.call(mat, 'onBeforeCompile')) return;
      const look = SURFACE_LOOK[mat.userData.look] || SURFACE_LOOK.custom;
      _painted.push([o, mat, mat.clone(), look.hard ? 0.6 : 0.82]);
    });
    for (const p of _painted) p[0].material = p[2];
  }
  for (const [mesh, dry, twin, dark] of _painted) { if (!wet) { if (mesh.material === twin) mesh.material = dry; twin.dispose(); } else twin.color.copy(dry.color).multiplyScalar(1 + (dark - 1) * wet); }
  if (!wet) _painted = null;
}
let _wetAt = 0;               // when it was last asked how wet it is
function _wetter(t, much) {
  const dt = Math.min(0.2, Math.max(0, t - _wetAt) / 1000), w = RAIN_WET.uRnWet;
  _wetAt = t;
  w.value = Math.min(1, Math.max(0, w.value + dt * (much > 0 ? much / RAIN.soak : -1 / RAIN.dry)));
  RAIN_WET.uRnFalls.value = much; RAIN_WET.uRnNow.value = (t / 1000) % 3600;
  _paintWets(w.value);
}
// Dry at once: another scene stands.
function _dryAll() { RAIN_WET.uRnWet.value = RAIN_WET.uRnFalls.value = 0; _paintWets(0); }

// ── what is made once, and kept ─────────────────────────────────────────────
// A material made anew is a program made anew, and the picture stands for it: these are
// asked for while the Flyover plays its first beats (askRain), and never let go of.

const _RAIN_VERT_FLAT = `attribute vec2 aAt; varying vec2 vAt; varying vec3 vW;
void main() { vAt = aAt; vec4 w = modelMatrix * vec4( position, 1.0 ); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
// Water lying or running: the sky in it, by the angle it is seen at, over a blue that says water where a film has no
// colour of its own (it is there to be followed), and rings where drops land.
const _RAIN_WATER = `uniform sampler2D uWide; uniform vec3 uZenith, uHorizon; uniform float uNow, uReach, uMuch, uFalls;
varying vec2 vAt; varying vec3 vW;
${_RINGS}vec4 rnWater( vec2 lean, float there, float foam ) {
  vec3 v = normalize( cameraPosition - vW ), n = normalize( vec3( lean.x, 1.0, lean.y ) );
  float f = 0.03 + 0.97 * pow( 1.0 - clamp( dot( n, v ), 0.0, 1.0 ), 4.0 );
  vec3 sky = mix( uZenith, uHorizon, pow( 1.0 - clamp( reflect( - v, n ).y, 0.0, 1.0 ), 1.6 ) );
  vec3 col = mix( vec3( 0.17, 0.33, 0.44 ), sky, clamp( 0.12 + 1.4 * f + 0.75 * dot( lean, vec2( 0.6, - 0.8 ) ), 0.0, 1.0 ) );
  return vec4( mix( col, vec3( 0.86, 0.91, 0.94 ), foam ), there * clamp( 0.6 + f + 0.35 * foam, 0.0, 0.93 ) * uMuch );
}
`;
const _RAIN_RUN = _RAIN_WATER + `void main() {
  // Along it, metres from the pipe; across it, -1 to 1. It comes in threads, its sides wander, and it is on its way.
  vec4 slow = texture2D( uWide, vec2( 0.37, vAt.y * 0.09 ) ), quick = texture2D( uWide, vec2( vAt.x * 0.3, vAt.y * 0.52 - uNow * 0.62 ) ), fine = texture2D( uWide, vec2( vAt.x * 0.75 + 0.3, vAt.y * 1.5 - uNow * 1.7 ) );
  float side = abs( vAt.x + ( slow.g - 0.5 ) * 0.7 ), half_ = 0.5 + 0.42 * slow.r;
  float there = smoothstep( half_, half_ - 0.3, side + ( quick.a - 0.5 ) * 0.3 ) * smoothstep( uReach, uReach - 0.7, vAt.y + ( quick.r - 0.5 ) * 0.5 + side * 0.5 );
  if ( there <= 0.004 ) discard;
  // White where it leaves the pipe, and in a thread or two after that.
  float white = 0.22 * smoothstep( 0.72, 0.95, fine.a * 0.55 + quick.b * 0.55 ) + 0.75 * smoothstep( 0.5, 0.0, vAt.y ) * smoothstep( 0.3, 0.8, fine.a );
  vec2 lean = vec2( 0.45 * quick.g + fine.g - 0.72, 0.45 * quick.b + fine.r - 0.72 ) * 0.4 + rnRings( vW.xz, uNow, fwidth( vW.x ) + fwidth( vW.z ) ) * 0.4 * uFalls;
  gl_FragColor = rnWater( lean, there, min( 0.9, white ) );
}`;
const _RAIN_POOL = _RAIN_WATER + `void main() {
  // Metres from where it lands. No pool is round.
  vec4 broad = texture2D( uWide, vW.xz * 0.11 ), near_ = texture2D( uWide, vW.xz * 0.42 );
  float edge = uReach * ( 0.66 + 0.75 * ( broad.r - 0.3 ) + 0.3 * ( near_.a - 0.5 ) ), r = length( vAt ), there = smoothstep( edge, edge - 0.09 - 0.1 * uReach, r );
  if ( there <= 0.004 ) discard;
  gl_FragColor = rnWater( rnRings( vW.xz, uNow, fwidth( vW.x ) + fwidth( vW.z ) ) * 0.5 * uFalls + ( near_.gb - 0.5 ) * 0.06, there, 0.0 );
}`;
// Where a drop lands: a fleck a hand's breadth from its last, and gone before the next.
const _RAIN_FLECK_VERT = `attribute vec4 aBeat; uniform float uNow, uFocal, uMuch; varying float vThere;
float rnHash( float n ) { return fract( sin( n * 91.3458 ) * 47453.5453 ); }
void main() {
  float beat = uNow * aBeat.y + aBeat.x * 31.0, n = floor( beat ), life = fract( beat ) / aBeat.y;      // seconds since it landed
  vec3 p = position + vec3( rnHash( n + aBeat.x * 17.0 ) - 0.5, 0.0, rnHash( n * 1.7 + aBeat.x * 5.0 ) - 0.5 ) * aBeat.z;
  p.y += 0.02 + 0.5 * life - 4.0 * life * life;
  vec4 v = viewMatrix * vec4( p, 1.0 );
  vThere = step( rnHash( n + aBeat.x * 3.0 ), uMuch ) * smoothstep( 0.17, 0.02, life );
  float px = ( 0.009 + 0.11 * life ) * uFocal / max( - v.z, 0.1 );
  vThere *= aBeat.w * min( 1.0, px / 1.2 );
  gl_PointSize = clamp( px, 1.2, 6.0 );
  gl_Position = vThere > 0.0 ? projectionMatrix * v : vec4( 2.0, 2.0, 2.0, 1.0 );
}`;
const _RAIN_FLECK_FRAG = `varying float vThere; void main() { float r = length( gl_PointCoord - 0.5 ) * 2.0; gl_FragColor = vec4( 0.88, 0.92, 0.95, vThere * smoothstep( 1.0, 0.3, r ) * 0.75 ); }`;

let _rainKit = null;
function _kit() {
  if (_rainKit) return _rainKit;
  _gdWide();                                                             // 02h-groundlook.js: the slow changes, which water has too, and cloud
  skyU.uCloudMap.value = GROUND_U.uGdWide.value;
  const flat = (fragmentShader) => new THREE.ShaderMaterial({ vertexShader: _RAIN_VERT_FLAT, fragmentShader, transparent: true, depthWrite: false, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -12,
    uniforms: { uWide: GROUND_U.uGdWide, uZenith: skyU.uZenith, uHorizon: skyU.uHorizon, uNow: { value: 0 }, uReach: { value: 0 }, uMuch: { value: 1 }, uFalls: { value: 1 } } });
  _rainKit = {
    drops: RAIN.depths.map((d) => fallingDepth(d, false)), run: flat(_RAIN_RUN), pool: flat(_RAIN_POOL),
    fleck: new THREE.ShaderMaterial({ vertexShader: _RAIN_FLECK_VERT, fragmentShader: _RAIN_FLECK_FRAG, transparent: true, depthWrite: false,
      uniforms: { uNow: { value: 0 }, uFocal: { value: 1 }, uMuch: { value: 0 } } }),
  };
  return _rainKit;
}
// One downspout's own water: the same program, with a reach of its own.
function _waterMat(of) {
  const mat = of.clone();
  Object.assign(mat.uniforms, { uWide: of.uniforms.uWide, uZenith: of.uniforms.uZenith, uHorizon: of.uniforms.uHorizon });      // (a clone copies what it should share)
  return mat;
}
let _rainAsked = false;
function askRain() {
  if (_rainAsked || typeof _lnAsk !== 'function' || !_lnBeside()) return;
  _rainAsked = true;
  const kit = _kit(), some = [...kit.drops, new THREE.Mesh(lnPiece(), kit.run), new THREE.Mesh(lnPiece(), kit.pool), new THREE.Points(lnPiece(), kit.fleck)];
  _lnAsk((fn) => some.forEach(fn));                                      // 28ga-links.js
}

// ── where it lands ──────────────────────────────────────────────────────────

// On whatever is there: a deck, a raised bed, the ground (terrainHeightAt).
function _onGround(x, y, up) {
  return new THREE.Vector3(x, terrainHeightAt(x, y, lastTerrain) + up, -y);
}
// How high a building's roof is over (x, y), by the shape the scene says it has (02c-site.js); null off it.
function roofAt(b, x, y) {
  if (!b.ring || b.kind === 'canopy' || !_inRing(x, y, b.ring)) return null;
  const roof = b.roof || {}, top = b.height_m || 3;
  if (!roof.ridge || !(roof.rise_m > 0)) return top;
  const [[ax, ay], [bx, by]] = roof.ridge, l = Math.hypot(bx - ax, by - ay) || 1, off = (px, py) => Math.abs((px - ax) * (by - ay) - (py - ay) * (bx - ax)) / l;
  return top - roof.rise_m * Math.min(1, off(x, y) / Math.max(0.5, ...b.ring.map((p) => off(p[0], p[1]))));
}
function _flecks(sc) {
  const b = (sc && (sc.focus || sc.bounds)) || lastBounds, n = RAIN.flecks, rng = mulberry32(4177), pos = new Float32Array(n * 3), beat = new Float32Array(n * 4);
  const houses = (sc && sc.buildings) || [], hard = sc && typeof snowSwept === 'function' ? snowSwept(sc) : [];       // what is shovelled in winter (02j-snow.js)
  const x0 = b.min_x - RAIN.round, y0 = b.min_y - RAIN.round, w = b.max_x + RAIN.round - x0, h = b.max_y + RAIN.round - y0;
  for (let i = 0, tries = 0; i < n; tries++) {
    const x = x0 + rng() * w, y = y0 + rng() * h; let up = null;
    for (const one of houses) if ((up = roofAt(one, x, y)) !== null) { up += landHeightAt(one.ring[0][0], one.ring[0][1], lastTerrain); break; }
    const on = up !== null ? 0.6 : hard.some((r) => x > r.x0 && x < r.x1 && y > r.y0 && y < r.y1 && _inRing(x, y, r.ring)) ? 1 : 0.35;
    if (on === 0.35 && tries < n * 12 && rng() > 0.1) continue;          // among leaves and grass it is hardly seen
    pos[i * 3] = x; pos[i * 3 + 1] = up === null ? terrainHeightAt(x, y, lastTerrain) : up; pos[i * 3 + 2] = -y;
    beat[i * 4] = rng(); beat[i * 4 + 1] = 1.6 + 1.6 * rng(); beat[i * 4 + 2] = up === null ? 1.1 : 0.2; beat[i * 4 + 3] = on; i++;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('aBeat', new THREE.BufferAttribute(beat, 4));
  const pts = new THREE.Points(geo, _kit().fleck);
  pts.name = 'rain-flecks'; pts.frustumCulled = false; pts.renderOrder = 55; pts.raycast = () => {};
  return pts;
}

function _numberSprite(n) {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  g.fillStyle = '#1b5f99'; g.beginPath(); g.arc(64, 64, 56, 0, Math.PI * 2); g.fill();
  g.strokeStyle = '#ffffff'; g.lineWidth = 7; g.stroke();
  g.fillStyle = '#ffffff'; g.font = '600 68px system-ui, sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(n), 64, 68);
  // Hidden behind a wall as anything at the foot of one is.
  const map = new THREE.CanvasTexture(c);
  map.colorSpace = THREE.SRGBColorSpace;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, fog: false, toneMapped: false }));
  sp.scale.set(0.46, 0.46, 1);
  sp.renderOrder = 65;
  return sp;
}

// The way of one downspout's water as a strip that lies on the ground: narrow at the
// pipe, and spreading as it goes. `aAt` is where across it, and how far along.
function _runStrip(pts, lens) {
  const total = lens[lens.length - 1], n = Math.max(3, Math.min(500, Math.ceil(total / 0.2))), pos = [], at = [], idx = [], ACROSS = 4;
  const way = Array.from({ length: n + 1 }, (_, i) => routeAt(pts, lens, total * i / n));
  // A corner is a bend and not a fold: each place is the middle of what is round it.
  for (let turn = 0; turn < 3; turn++) for (let i = 1; i < n; i++) way[i] = [(way[i - 1][0] + 2 * way[i][0] + way[i + 1][0]) / 4, (way[i - 1][1] + 2 * way[i][1] + way[i + 1][1]) / 4];
  for (let i = 0; i <= n; i++) {
    const a = way[Math.max(0, i - 1)], b = way[Math.min(n, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = (b[1] - a[1]) / l, ny = (a[0] - b[0]) / l, s = total * i / n;
    const half = 0.5 * (RAIN.wide[0] + (RAIN.wide[1] - RAIN.wide[0]) * Math.min(1, s / 2.5)) * 1.5;
    for (let k = 0; k <= ACROSS; k++) {
      const u = k / ACROSS * 2 - 1, x = way[i][0] + nx * half * u, y = way[i][1] + ny * half * u;
      pos.push(x, terrainHeightAt(x, y, lastTerrain) + 0.02, -y); at.push(u, s);
      if (i < n && k < ACROSS) { const v = i * (ACROSS + 1) + k; idx.push(v, v + 1, v + ACROSS + 1, v + 1, v + ACROSS + 2, v + ACROSS + 1); }
    }
  }
  return _flatGeo(pos, at, idx);
}
function _poolSheet(x0, y0, r) {
  const N = 10, pos = [], at = [], idx = [];
  for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) {
    const u = (i / N * 2 - 1) * r, v = (j / N * 2 - 1) * r;
    pos.push(x0 + u, terrainHeightAt(x0 + u, y0 + v, lastTerrain) + 0.018, -(y0 + v)); at.push(u, v);
    if (i < N && j < N) { const k = j * (N + 1) + i; idx.push(k, k + 1, k + N + 1, k + 1, k + N + 2, k + N + 1); }
  }
  return _flatGeo(pos, at, idx);
}
function _flatGeo(pos, at, idx) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('aAt', new THREE.Float32BufferAttribute(at, 2));
  geo.setIndex(idx);
  return geo;
}

// One downspout's water: its run over the ground, and a pool where it lands when
// its way is not known (or at the end of a run that pools or is caught).
function _waterOf(w, n, group) {
  const pts = waterRoute(w), lens = routeLengths(pts), total = lens[lens.length - 1], kit = _kit();
  const it = { w, pts, lens, total, delay: RAIN.start + (w.barrels ? RAIN.barrel : 0), pace: Math.max(RAIN.run, total / RAIN.within), run: null, pool: null };
  const lay = (geo, mat, name) => {
    const mesh = new THREE.Mesh(geo, _waterMat(mat));
    mesh.name = name; mesh.renderOrder = 50; mesh.raycast = () => {};
    group.add(mesh);
    return mesh;
  };
  if (pts.length > 1) it.run = lay(_runStrip(pts, lens), kit.run, 'water-run');
  const end = w.path && w.path.length ? pts[pts.length - 1] : w.start;
  if (!w.path || !w.path.length || w.ends === 'pools' || w.ends === 'caught') it.pool = lay(_poolSheet(end[0], end[1], RAIN.pool * 1.3), kit.pool, 'water-pool');
  const label = _numberSprite(n);
  label.position.copy(_onGround(w.start[0], w.start[1], 0.75));
  group.add(label);
  return it;
}

// ── the shower ──────────────────────────────────────────────────────────────

// Start (or stop) it.
function startRain(on) {
  stopRain();
  if (on === false) return;
  _rainDom();
  const group = new THREE.Group();
  group.name = 'rain-moment';
  scene.add(group);
  const kit = _kit(), flecks = _flecks(lastSceneObj);
  group.add(...kit.drops, flecks);
  for (const mesh of kit.drops) { mesh.name = 'rain'; mesh.userData.u.uGone.value.set(0, 0, 0); }
  const items = WATER.map((w, i) => _waterOf(w, i + 1, group));
  document.getElementById('rain-note').innerHTML = rainNoteHtml(WATER);
  document.body.classList.add('raining');
  _rain = { group, flecks, items, t0: null, was: null };
}

// At once: nothing of it is left but the ground, which dries as ground does (stepRain).
function stopRain() {
  if (!_rain) return;
  const kept = new Set([..._kit().drops, _rain.flecks]);
  scene.remove(_rain.group);
  _rain.flecks.geometry.dispose();
  _rain.group.traverse((o) => {
    if (kept.has(o)) return;                                             // (what is made once)
    if (o.geometry && !o.isSprite) o.geometry.dispose();
    if (o.material) { if (o.material.map) o.material.map.dispose(); o.material.dispose(); }
  });
  _rain.group.clear();
  _rain = null;
  _clouds(0);
  document.body.classList.remove('raining');
}

const _easeRain = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
// How far on it is at `age` seconds: how closed the sky, and how hard it rains.
function rainAt(age) {
  const over = _easeRain((age - RAIN.seconds) / RAIN.fade);
  return { sky: _easeRain(age / RAIN.gather) * (1 - over), much: _easeRain((age - RAIN.from[0]) / (RAIN.from[1] - RAIN.from[0])) * (1 - _easeRain((age - RAIN.seconds) / (RAIN.fade * 0.75))) };
}

// One frame of it. `t` is the render loop's, in milliseconds.
function stepRain(t) {
  if (cinematic && WATER.length) askRain();
  if (_rainAwaits && !_sceneComes()) { _rainAwaits = false; startRain(true); }
  if (!_rain) { if (RAIN_WET.uRnWet.value > 0) _wetter(t, 0); return; }
  if (_rain.t0 === null) _rain.t0 = _rain.was = _wetAt = t;
  const age = (t - _rain.t0) / 1000, dt = Math.min(0.1, Math.max(0, t - _rain.was) / 1000), kit = _kit();
  _rain.was = t;
  if (age > RAIN.seconds + RAIN.fade) { stopRain(); return; }
  const { sky, much } = rainAt(age);
  _clouds(sky);
  skyU.uCloudGo.value.set(0.0021 * age, 0.0009 * age);
  _wetter(t, much);
  // It comes in gusts, and slants the more in them.
  const wind = windUniforms.uWindDir.value, gust = 1 + 0.35 * Math.sin(age * 0.9) * Math.sin(age * 0.37 + 1), lean = RAIN.fall * RAIN.slant * gust, v = [wind.x * lean, -RAIN.fall, wind.y * lean];
  RAIN.depths.forEach((d, i) => {
    const mesh = kit.drops[i], u = mesh.userData.u;
    u.uLong.value.set(...v).multiplyScalar(RAIN.shutter * d.long);
    u.uTint.value.copy(skyU.uHorizon.value).lerp(_WHITE_RAIN, 0.35);
    fallingGoes(mesh, v.map((q) => q * dt), much * (0.8 + 0.2 * gust), t);
  });
  const now = (t / 1000) % 3600, f = kit.fleck.uniforms;
  f.uNow.value = now; f.uFocal.value = renderer.domElement.height / 2 * camera.projectionMatrix.elements[5]; f.uMuch.value = much;
  // The roof's water: it lets go as the rain does.
  for (const it of _rain.items) {
    const run = Math.max(0, age - it.delay) * it.pace, left = 1 - _easeRain((age - RAIN.seconds) / RAIN.fade);
    for (const mesh of [it.run, it.pool]) if (mesh) { const u = mesh.material.uniforms; u.uNow.value = now; u.uMuch.value = left; u.uFalls.value = much; }
    if (it.run) it.run.material.uniforms.uReach.value = run * (it.total + 1.2) / Math.max(it.total, 0.1);
    if (it.pool) it.pool.material.uniforms.uReach.value = Math.min(RAIN.pool, Math.max(0, it.run ? run - it.total : run) * 0.3);
  }
  stayLively(200);
}
const _WHITE_RAIN = new THREE.Color(1, 1, 1);

window.permaSetWater = function (items) {
  WATER = Array.isArray(items) ? items : [];
};
function _sceneComes() { return typeof quickNow === 'function' && quickNow().waiting; }
window.permaRain = function (on) {
  _rainAwaits = on !== false && _sceneComes();
  startRain(on !== false && !_rainAwaits);
};

// Another scene (the yard edited, another month of it, another design) ends the shower: its water
// was traced on the yard as it was. The same one made again, in another Detail say, does not.
(function () {
  const setScene = window.permaSetScene;
  if (typeof setScene !== 'function') return;
  window.permaSetScene = function (sc) {
    if (sc !== lastSceneObj) { stopRain(); _dryAll(); } else _paintWets(0);      // (its sheets are made again)
    return setScene.apply(this, arguments);
  };
})();
