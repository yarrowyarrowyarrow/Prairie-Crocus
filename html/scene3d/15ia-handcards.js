// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── A plant made by hand, from a distance (V4.54, F369) ─────────────────────
//
// The owner, 22 December 2026, of the first twenty-five: *"Models look good in
// 3d up close. Would like them to look better at a distance too."*
//
// A model is built twice (15j-byhand.js): whole, for the plants nearest the
// eye, and light, for every other. The light one was the plant with fewer of
// everything: four stems of a yarrow's seven, a third of a mat's shoots. From
// across a yard that is the plant thinned out, and across a yard is where most
// plants are seen from.
//
// So beyond the distance a plant is drawn whole, it is now drawn **from
// pictures of its own whole model**. The whole plant is photographed once,
// from eight sides and from above, onto one sheet. In the plant's place stand
// two cards: one upright that turns to face the eye and shows the picture
// taken from nearest where the eye is, and one lying flat with the picture
// from above. Four triangles carry every stem, leaf and flower the whole
// model has, at the colours it has. The light geometry stays where it was,
// drawn as nothing: it is still what casts the plant's shadow, what a click
// picks and what the year slider grows (15j-byhand.js: `aGone`).
//
// **Which card shows follows the eye**: seen from the side a plant is its
// upright card, from overhead the flat one, and between the two each thins
// out through a screen of dots as the other fills in. A mat, wider than two
// and a half times its height, keeps its flat card from every side, because
// from the side a mat is still mostly its top.
//
// **The picture is taken under an even sky**, bright above and dimmer below,
// and nothing else, and the card is then lit by the scene's own sun and sky
// **as a plant is and not as the ground is**: its parts face every way, so it
// takes the mean of the sky's light and the ground's, and a fixed share of
// the sun's wherever the sun stands. So it darkens at dusk and under a tree
// with everything round it, and no picture is taken again when the light
// changes. (Lit as a level surface, which was the first try, a dry yarrow in
// January's low sun over snow was nearly black beside the whole one: stems
// face a low sun and take the snow's light from below, and level ground does
// neither.)
// **Sun and shade are read once a plant**, at its top: a card lit point by
// point takes the shadow of its own light plant as dark streaks. A picture is
// taken once for a kind, stage, size and leaf colour, of the kind's first
// variant: the variants differ by a stem or two, which a distance does not show.
//
// **A smaller copy of the picture keeps as much of it covered** as the full
// one: left to the usual halving, a flower two texels across is averaged away
// by the first copy, and a far plant loses its flowers first.
//
// What a card cannot do: sway, and turn smoothly. Walked round, the picture
// changes eight times in the circle; close to, a card would read as a card,
// which is why the whole plant is what is drawn close to. (Three cards crossed
// at the plant's middle were tried first: from most sides a clump of stems
// showed as two bunches with a gap between.)
//
// This chunk is listed before 15j-byhand.js because the chunks after that one
// are each a plant's (tests/test_hand_models.py); it calls nothing of the
// kit's until a scene is built.

const HAND_CARD = {
  on: true,
  // The rings of pictures: how many round the plant, how far overhead they are
  // taken from (degrees), and how large each is, as a share of the largest. The
  // low ring is what a person walking sees: from an eye 1.65 m up and `eye`
  // metres off the plant's middle, between `up`'s two. The high one is a yard
  // looked over, and the last straight down.
  rings: [{ n: 8, up: [6, 20], size: 1 }, { n: 7, up: 42, size: 0.5 }, { n: 1, up: 90, size: 0.5 }],
  eye: 4.5,
  texel: 0.0028,            // metres a texel of a low picture covers, where the largest picture allows: at three
                            // metres a screen 1,080 pixels tall shows 2.9 mm a pixel, and a picture much
                            // coarser than the screen is a blur (0.005 until V4.56, 0.0035 until V4.61: the
                            // pictures from higher up are half as fine, and are seen from five metres on). A
                            // model of blades a millimetre wide asks for less still: `card: { texel }`
  tile: [128, 192, 256, 384], // the largest picture's side in texels: the smallest that is fine enough
  soft: null,               // a picture's edge as a share of a pixel: null as the canvas allows, or true, or false
  edge: [0, 0.92],          // drawn so: the picture's cover from the first of these to the second is none to all
  shade: [0.25, 0.08],      // how much a picture darkens where the plant is thick, and over what share of its side that is judged
  alpha: 0.3,               // where it cannot be: a texel covered less than this share is not drawn
  turn: 0.12,               // the share of the turn from one picture to the next in which the one becomes the other
  swap: [28, 36],           // degrees overhead over which the low ring gives way to the high one
  over: [0.9, 0.5],         // the view from above takes over at this slope, and this much steeper for each time
                            // the plant is taller than it is wide to one side
  swapOver: 4,              // degrees to either side of there, over which the one goes and the other comes
  rise: [0.15, 0.6],        // how steeply the card's lying part may climb toward the eye, as a share of how steeply
                            // its picture looks down
  sky: 2.8, ground: 0.5,    // the even sky: its strength (π would leave a colour as it is), and the ground's share
  gain: 1.87,               // what the card's light is multiplied by, so that it is as bright as the whole plant
  level: 0.88,              // and by this much seen from level, where a plant shows its shaded side, up to all of
                            // it from twenty degrees up
  pale: 0.012,              // the whiteness a leaf takes from the sky, which an even light does not give it
  dots: 0.125,              // half of one sample's share of a pixel: a screen of dots moves a pixel's cover so far
                            // either way, so that a blade that covers less than a sample is not simply lost
  sun: 0.55,                // the share of the sun's light a plant's parts take, facing every way as they do
  side: 0.24,               // how much more of it with the sun behind the eye, and less looking toward it
  keep: 48,                 // sheets kept; the oldest go
};
const _HD_DEG = Math.PI / 180;
const _HAND_CARDS = new Map();          // key -> {geo, mat, tex, used}
let _hdCardRT = null, _hdCardScene = null, _hdCardFloor = null, _hdCardUsed = 0;

// Whether a picture's cover can be drawn as a share of a pixel: the canvas
// keeps several samples a pixel (it asks for them: 01-core.js), and the share
// of them a card covers is then its picture's alpha. A blade thinner than a
// texel is a faint line that way. Cut out, which is all one sample a pixel
// allows, it is a blob or nothing: V4.55's fescue from three metres was a
// bowl of blotches (docs/plans/V4.56-the-far-pictures-soft.md).
function _hdCardSoft() {
  if (HAND_CARD.soft !== null) return !!HAND_CARD.soft;
  try {
    const gl = renderer.getContext();
    return gl.getParameter(gl.SAMPLES) > 1;
  } catch (e) {
    return false;
  }
}

// Where each picture is on its sheet, in shares of it. The low ring is two
// rows of four, and under them one row half as high holds the high ring and
// the view from above: four pictures wide by two and a half.
const _HD_GRID = { cols: 4, rows: 2.5 };
function _hdCardViews(px, lowUp) {
  const [low, high, top] = HAND_CARD.rings, half = px * high.size, out = [];
  for (let k = 0; k < low.n; k++) out.push({ az: k * 2 * Math.PI / low.n, up: lowUp, x: (k % 4) * px, y: Math.floor(k / 4) * px, side: px });
  for (let k = 0; k < high.n; k++) out.push({ az: k * 2 * Math.PI / high.n, up: high.up * _HD_DEG, x: k * half, y: 2 * px, side: half });
  out.push({ az: 0, up: top.up * _HD_DEG, x: high.n * half, y: 2 * px, side: half });
  return out;
}

// The card, in the vertex shader. It is one sheet of paper bent once: from its
// crease on the plant's axis, low down, one half stands up and the other lies
// along the ground toward the eye. So what is in front of the plant's middle
// is nearer and is never under the ground, and what stands up stands up. Each
// half is tilted to where that plant's own leaves and flowers are: a mat's
// upright half leans far back, a spire's hardly at all (_hdCardShape). `uv`
// is 0 to 1 across, and up it 0 the front, 0.5 the crease and 1 the top. A
// point's place in a picture is where it falls along the way that picture was
// taken, so a card seen from between two of them still has its leaves on the
// ground and its stems at their height. From nearly overhead a flat card (`uv`
// 2 to 3 up) with the view from above takes its place, at the height of what
// is seen from there.
function _hdCardVertex() {
  const C = HAND_CARD, f = (v) => Number(v).toFixed(5), [low, high] = C.rings, r = (deg) => f(deg * _HD_DEG);
  const c1 = f(Math.cos(high.up * _HD_DEG)), s1 = f(Math.sin(high.up * _HD_DEG));
  return `
#ifdef USE_INSTANCING
  // Where the eye is from the plant's middle, in the plant's own measure and turn.
  vec3 hdO = ( modelMatrix * instanceMatrix * vec4( 0.0, 0.0, 0.0, 1.0 ) ).xyz;
  vec3 hdX = ( modelMatrix * vec4( instanceMatrix[ 0 ].xyz, 0.0 ) ).xyz, hdZ = ( modelMatrix * vec4( instanceMatrix[ 2 ].xyz, 0.0 ) ).xyz;
  float hdWide = max( length( hdX ), 0.00001 ), hdTall = max( length( instanceMatrix[ 1 ].xyz ), 0.00001 ), hdR = uHdBox.x;
  vec3 hdTo = cameraPosition - hdO - vec3( 0.0, 0.5 * hdTall, 0.0 );
  vec2 hdFront = vec2( dot( hdTo, hdX ), dot( hdTo, hdZ ) ) / ( hdWide * hdWide );
  float hdAway = length( hdFront );
  hdFront = hdAway > 0.0001 ? hdFront / hdAway : vec2( 0.0, 1.0 );
  float hdUp = atan( hdTo.y / hdTall, max( hdAway, 0.0001 ) );
  // A few millimetres of each plant's own, so that two lying side by side do not flicker.
  float hdOwn = 0.004 * fract( sin( dot( hdO.xz, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ) / hdTall;
  vHdLit = mix( ${f(C.level)}, 1.0, smoothstep( 0.0, 0.35, sin( hdUp ) ) );
  vHdOver = smoothstep( uHdBox.w - ${r(C.swapOver)}, uHdBox.w + ${r(C.swapOver)}, hdUp );
  if ( uv.y > 1.5 ) {
    transformed = vec3( ( 2.0 * uv.x - 1.0 ) * hdR, uHdBox.z + hdOwn, ( 5.0 - 2.0 * uv.y ) * hdR );
    vHdAt = vec4( uv.x, uv.y - 2.0, 0.0, 0.0 );
    vHdA = vec4( 0.875, 0.8, 0.875, 0.8 ); vHdB = vHdA; vHdMix = vec4( 0.0, 0.0, 0.0, 0.5 );
  } else {
    float hdHigh = smoothstep( ${r(C.swap[0])}, ${r(C.swap[1])}, hdUp ), hdC0 = uHdLow.x, hdS0 = uHdLow.y;
    float hdS = 0.0, hdH = hdOwn;                                      // toward the eye, and up from the crease
    if ( uv.y < 0.25 && hdUp > 0.0 ) {
      float hdRise = mix( uHdTilt.x, uHdTilt.y, hdHigh );
      float hdA = ( hdOwn * hdC0 - uHdSpan.x ) / ( hdS0 - hdRise * hdC0 ), hdB = ( hdOwn * ${c1} - uHdSpan.z ) / ( ${s1} - hdRise * ${c1} );
      hdS = max( 0.0, hdHigh >= 1.0 ? hdB : hdHigh <= 0.0 ? hdA : max( hdA, hdB ) );
      hdH += hdRise * hdS;
    } else if ( uv.y > 0.75 ) {
      float hdLean = mix( uHdTilt.z, uHdTilt.w, hdHigh ), hdCs = cos( hdLean ), hdSn = sin( hdLean );
      float hdA = uHdSpan.y / ( hdC0 * hdCs + hdS0 * hdSn ), hdB = uHdSpan.w / ( ${c1} * hdCs + ${s1} * hdSn );
      float hdT = hdHigh >= 1.0 ? hdB : hdHigh <= 0.0 ? hdA : max( hdA, hdB );
      hdH += hdT * hdCs; hdS = - hdT * hdSn;
    }
    float hdOut = ( 2.0 * uv.x - 1.0 ) * hdR;
    transformed = vec3( hdFront.y * hdOut + hdFront.x * hdS, uHdBox.y + hdH, - hdFront.x * hdOut + hdFront.y * hdS );
    // Its place in the low ring's picture and in the high one's, and which pictures those are.
    vHdAt = vec4( uv.x, ( hdH * hdC0 - hdS * hdS0 - uHdSpan.x ) / ( uHdSpan.y - uHdSpan.x ),
                  uv.x, ( hdH * ${c1} - hdS * ${s1} - uHdSpan.z ) / ( uHdSpan.w - uHdSpan.z ) );
    float hdAz = atan( hdFront.y, hdFront.x ) - 1.5707963;
    vec3 hdJ0 = hdNearest( hdAz, ${f(low.n)} ), hdJ1 = hdNearest( hdAz, ${f(high.n)} );
    vHdA = vec4( mod( hdJ0.x, 4.0 ) * 0.25, floor( ( hdJ0.x + 0.5 ) / 4.0 ) * 0.4, mod( hdJ0.y, 4.0 ) * 0.25, floor( ( hdJ0.y + 0.5 ) / 4.0 ) * 0.4 );
    vHdB = vec4( hdJ1.x * 0.125, 0.8, hdJ1.y * 0.125, 0.8 );
    vHdMix = vec4( hdHigh, hdJ0.z, hdJ1.z, 1.0 );
  }
  // Whichever does not show at all is not drawn.
  if ( uv.y > 1.5 ? vHdOver <= 0.0 : vHdOver >= 1.0 ) transformed = vec3( 0.0 );
#endif
  transformed *= 1.0 - aGone;`;
}

// The card's material: the pictures nearest where the eye is, one becoming
// the next over the last of the turn between them; drawn by their cover
// (`soft`), or cut out by it. `shape` is _hdCardShape's.
function _hdCardMaterial(tex, soft, shape, px) {
  const mat = new THREE.MeshLambertMaterial(soft ? { map: tex, alphaToCoverage: true }
                                                 : { map: tex, alphaTest: HAND_CARD.alpha });
  // The picture is taken a little under its true colours, so that a pale leaf
  // or a white petal is not flattened against the top of what a sheet can
  // hold, and the card is brightened by as much when it is lit. (Taken bright
  // and lit dim, which was the first try, pale leaves went yellow and pink
  // petals white: the yard's sheet showed it.)
  mat.color.setScalar(HAND_CARD.gain);
  const f = (v) => Number(v).toFixed(4), C = HAND_CARD, E = C.edge;
  const box = new THREE.Vector4(shape.R, shape.lie, shape.top, shape.over), span = new THREE.Vector4(...shape.spans[0], ...shape.spans[1]);
  const low = new THREE.Vector2(Math.cos(shape.low), Math.sin(shape.low)), tilt = new THREE.Vector4(...shape.rises, ...shape.leans);
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uHdBox = { value: box }; shader.uniforms.uHdSpan = { value: span }; shader.uniforms.uHdClear = { value: 2 / px };
    shader.uniforms.uHdLow = { value: low }; shader.uniforms.uHdTilt = { value: tilt };
    shader.vertexShader = `attribute float aGone;
uniform vec4 uHdBox, uHdSpan;     // half its width, the crease, the flat card's height, and where that takes over; the rings' lowest and highest rows
uniform vec4 uHdTilt;             // for each ring, how steeply the lying half climbs, and how far back the standing one leans
uniform vec2 uHdLow;              // the low ring's cosine and sine
varying vec4 vHdAt, vHdA, vHdB, vHdMix;
varying float vHdOver, vHdLit;    // how far the view from above has taken over, and how bright it is seen from here
// The picture nearest a bearing, the next nearest, and how much of that one shows.
vec3 hdNearest( float az, float n ) {
  float at = az * n / 6.2831853, j = floor( at + 0.5 );
  at -= j;
  return vec3( mod( j, n ), mod( j + ( at < 0.0 ? -1.0 : 1.0 ), n ), 0.5 * smoothstep( ${f(0.5 - C.turn)}, 0.5, abs( at ) ) );
}
` + shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>' + _hdCardVertex())
      .replace('#include <worldpos_vertex>', `#include <worldpos_vertex>
// Sun or shade for the whole plant, read at its top.
#if defined( USE_SHADOWMAP ) && defined( USE_INSTANCING )
  worldPosition = modelMatrix * instanceMatrix * vec4( 0.0, 1.0, 0.0, 1.0 );
#endif`);
    handCardLit(shader, C.side);
    // (After `map`'s own line, which the pictures are read from.)
    shader.fragmentShader = shader.fragmentShader.replace('#include <map_pars_fragment>', `#include <map_pars_fragment>
varying vec4 vHdAt, vHdA, vHdB, vHdMix;
varying float vHdOver, vHdLit;    // how far the view from above has taken over, and how bright it is seen from here
uniform float uHdClear;
// One picture at a place in it, its colour times its cover; nothing past its edge.
vec4 hdTap( vec2 at, vec2 tile, float side, vec2 dx, vec2 dy ) {
  float clear = uHdClear / side;
  if ( min( at.x, at.y ) < clear || max( at.x, at.y ) > 1.0 - clear ) return vec4( 0.0 );
  vec2 size = vec2( 0.25, 0.4 ) * side;
  vec4 c = textureGrad( map, tile + at * size, dx * size, dy * size );
#ifdef ALPHA_TO_COVERAGE
  c.a = clamp( ( c.a - ${f(E[0])} ) / ${f(E[1] - E[0])}, 0.0, 1.0 );
#endif
  return vec4( c.rgb * c.a, c.a );
}`).replace('#include <map_fragment>', `
  vec4 hdDx = dFdx( vHdAt ), hdDy = dFdy( vHdAt ), hdSum = vec4( 0.0 );
  if ( vHdMix.x < 0.999 ) {
    vec4 hdC = hdTap( vHdAt.xy, vHdA.xy, vHdMix.w, hdDx.xy, hdDy.xy ) * ( 1.0 - vHdMix.y );
    if ( vHdMix.y > 0.001 ) hdC += hdTap( vHdAt.xy, vHdA.zw, vHdMix.w, hdDx.xy, hdDy.xy ) * vHdMix.y;
    hdSum += hdC * ( 1.0 - vHdMix.x );
  }
  if ( vHdMix.x > 0.001 ) {
    vec4 hdC = hdTap( vHdAt.zw, vHdB.xy, 0.5, hdDx.zw, hdDy.zw ) * ( 1.0 - vHdMix.z );
    if ( vHdMix.z > 0.001 ) hdC += hdTap( vHdAt.zw, vHdB.zw, 0.5, hdDx.zw, hdDy.zw ) * vHdMix.z;
    hdSum += hdC * vHdMix.x;
  }
  // While the flat card takes over, a screen of dots shares the pixels out: each
  // is one card's or the other's, so the plant is never twice as thick nor half.
  if ( vHdOver > 0.0 && vHdOver < 1.0 ) {
    bool hdDot = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) < vHdOver;
    if ( hdDot != ( vHdMix.w < 0.75 ) ) discard;
  }
  if ( hdSum.a < 0.01 ) discard;
  diffuseColor *= vec4( ( hdSum.rgb / hdSum.a + ${f(C.pale)} ) * vHdLit, hdSum.a );
#ifdef ALPHA_TO_COVERAGE
  diffuseColor.a = clamp( diffuseColor.a + ${f(C.dots)} * ( 2.0 * fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) - 1.0 ), 0.0, 1.0 );
#endif`);
  };
  mat.customProgramCacheKey = () => 'hand-card' + (soft ? '-soft' : '') + JSON.stringify([C.rings, E, C.turn, C.swap, C.swapOver, C.level, C.pale, C.dots, C.side]);
  return mat;
}

// A card lit as a plant is and not as the ground is: a plant's parts face
// every way, so its picture is lit level, where the sky's light and the
// ground's count alike, and turned from the sun's side just far enough to
// take a fixed share of it wherever it stands, or, by `side`, somewhat more
// seen from the sun's side than from the other. Its own function since V4.57:
// a picture of a part of a tree or a shrub (22k-woodyparts.js) is lit by the
// same rule.
function handCardLit(shader, side) {
  shader.fragmentShader = shader.fragmentShader.replace(
    '#include <normal_fragment_maps>',
    ['#include <normal_fragment_maps>',
     '#if NUM_DIR_LIGHTS > 0',
     '  vec3 hdUpV = normalize( ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz );',
     '  vec3 hdSun = directionalLights[ 0 ].direction;',
     '  vec3 hdLevel = hdSun - hdUpV * dot( hdSun, hdUpV );',
     '  float hdLen = length( hdLevel );',
     '  if ( hdLen > 0.001 ) {',
     '    hdLevel /= hdLen;',
     '    float hdA = min( 1.0, ' + Number(HAND_CARD.sun).toFixed(4) + ' * ( 1.0 + ' + Number(side || 0).toFixed(4)
       + ' * dot( hdLevel, normalize( vViewPosition ) ) ) / hdLen );',
     '    normal = normalize( hdLevel * hdA + cross( hdUpV, hdLevel ) * sqrt( 1.0 - hdA * hdA ) );',
     '  }',
     '#endif'].join('\n'));
}

// What a plant's card and its pictures are cut to, in the model's units
// (heights), read off every point of the whole model:
//   R      half its width
//   lie    the crease's height: just off the ground, where a plant's stems are
//          (at its leaves', a tussock's own foot lay down toward the eye)
//   top    how high, on the mean, what is seen from above is: where the card
//          lies when the eye is overhead
//   over   how far overhead that is (radians)
//   low    how far overhead the low ring's pictures are taken from (radians)
//   spans  for each ring, the lowest and highest row any side's picture needs,
//          from the crease
//   rises, leans  for each ring, how steeply the card's lying half climbs and
//          how far back its standing half leans: toward the middle of what is
//          seen on each, weighed by area
// Nothing under the ground counts: the ground is in the picture and hides it.
function _hdCardShape(whole, mh) {
  const N = 24, high = new Float32Array(N * N).fill(-1), all = [];
  let R = 0, y1 = 0;
  for (const part of HAND_PARTS) if (whole[part]) all.push(whole[part].attributes.position.array);
  const faces = HAND_PARTS.filter((part) => whole[part]).map((part) => whole[part].index.array);
  for (const p of all) {
    for (let i = 0; i < p.length; i += 3) { R = Math.max(R, p[i] * p[i] + p[i + 2] * p[i + 2]); y1 = Math.max(y1, p[i + 1]); }
  }
  R = Math.sqrt(R) * 1.04;
  if (!(R > 0) || !(y1 > 0)) return null;
  for (const p of all) {
    for (let i = 0; i < p.length; i += 3) {
      const at = Math.min(N - 1, Math.floor((p[i] / R + 1) / 2 * N)) * N + Math.min(N - 1, Math.floor((p[i + 2] / R + 1) / 2 * N));
      high[at] = Math.max(high[at], p[i + 1]);
    }
  }
  let sum = 0, n = 0;
  for (const y of high) if (y >= 0) { sum += y; n++; }
  const C = HAND_CARD, top = n ? sum / n : 0.5 * y1, lie = Math.min(top, 0.012 / mh), spans = [];
  const eye = Math.max(C.rings[0].up[0] * _HD_DEG, Math.min(C.rings[0].up[1] * _HD_DEG, Math.atan((1.65 - 0.5 * y1 * mh) / C.eye)));
  const rises = [], leans = [];
  for (const up of [eye, C.rings[1].up * _HD_DEG]) {
    const c = Math.cos(up), s = Math.sin(up), on = [0, 0, 1e-9, 0];       // the front's height and reach, the rest's
    let v0 = -0.01, v1 = 0.01;
    all.forEach((p, which) => {
      for (let i = 0; i < p.length; i += 3) {
        const v = (Math.max(0, p[i + 1]) - lie) * c, r = Math.sqrt(p[i] * p[i] + p[i + 2] * p[i + 2]) * s;
        if (v - r < v0) v0 = v - r;
        if (v + r > v1) v1 = v + r;
      }
      const f = faces[which];                    // one triangle in three is plenty to weigh a plant by
      for (let i = 0; i + 2 < f.length; i += 9) {
        const [A, B, D] = [f[i] * 3, f[i + 1] * 3, f[i + 2] * 3];
        const ax = p[B] - p[A], ay = p[B + 1] - p[A + 1], az = p[B + 2] - p[A + 2];
        const bx = p[D] - p[A], by = p[D + 1] - p[A + 1], bz = p[D + 2] - p[A + 2];
        const area = Math.hypot(ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx);
        const x = (p[A] + p[B] + p[D]) / 3, y = Math.max(0, (p[A + 1] + p[B + 1] + p[D + 1]) / 3 - lie), z = (p[A + 2] + p[B + 2] + p[D + 2]) / 3;
        for (let k = 0; k < 8; k++) {
          const back = x * Math.cos(k * Math.PI / 4) + z * Math.sin(k * Math.PI / 4), at = y * c + back * s < 0 ? 0 : 2;
          on[at] += area * y; on[at + 1] += area * back;
        }
      }
    });
    const clear = 0.02 * (v1 - v0), slope = s / c;
    spans.push([v0 - clear, v1 + clear]);
    rises.push(slope * Math.max(C.rise[0], Math.min(C.rise[1], on[1] < 0 ? on[0] / -on[1] / slope : 0)));
    leans.push(Math.max(0, Math.min(1.2, Math.atan(on[3] / on[2]))));
  }
  return { R: R, y1: y1, lie: lie, top: top, low: eye, spans: spans, rises: rises, leans: leans,
           over: Math.max(48 * _HD_DEG, Math.min(74 * _HD_DEG, Math.atan(C.over[0] + C.over[1] * y1 / R))) };
}

// The card's points: front, crease and top, and the flat card's two edges. The
// vertex shader places them (_hdCardVertex); these are where they stand for a
// click and for what is off the screen.
function _hdCardGeometry(shape) {
  const { R, lie, top, y1 } = shape, pos = [], uv = [], nrm = [];
  for (const [y, z, row] of [[lie, R, 0], [lie, 0, 0.5], [y1, 0, 1], [top, R, 2], [top, -R, 3]]) {
    for (const x of [0, 1]) { pos.push((2 * x - 1) * R, y, z); uv.push(x, row); nrm.push(0, 1, 0); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(nrm), 3));
  g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2));
  g.setIndex([0, 1, 3, 0, 3, 2, 2, 3, 5, 2, 5, 4, 6, 7, 9, 6, 9, 8]);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.5 * y1, 0), 2 * R + y1);
  return g;
}

// How far the whole model reaches: [radius, lowest, highest], in its own units.
function _hdCardBounds(whole) {
  let r = 0, y0 = 0, y1 = 0;
  for (const part of HAND_PARTS) {
    const g = whole[part];
    if (!g) continue;
    const p = g.attributes.position.array;
    for (let i = 0; i < p.length; i += 3) {
      r = Math.max(r, Math.hypot(p[i], p[i + 2]));
      y0 = Math.min(y0, p[i + 1]); y1 = Math.max(y1, p[i + 1]);
    }
  }
  return [r * 1.04, y0, y1 * 1.02];
}

// Photograph the whole model onto one sheet `W` by `H` texels. Each view is
// {az, up: where it is taken from, round the plant and overhead (radians);
// x, y, side: its place on the sheet; box: [left, right, bottom, top] of what
// is in it, from the point `at` up the plant's axis}. `floor`: a ground at
// height 0 that hides what is under it. Returns a texture, or null where the
// renderer cannot (a lost context; a page with none).
function _hdCardPicture(whole, surf, leafCol, views, W, H, soft, floor) {
  if (typeof renderer === 'undefined' || !renderer) return null;
  const C = HAND_CARD;
  if (!_hdCardRT || _hdCardRT.width !== W || _hdCardRT.height !== H) {
    if (_hdCardRT) _hdCardRT.dispose();
    _hdCardRT = new THREE.WebGLRenderTarget(W, H, { samples: 4, depthBuffer: true });
    _hdCardRT.texture.colorSpace = THREE.SRGBColorSpace;
  }
  if (!_hdCardScene) {
    _hdCardScene = new THREE.Scene();
    const sky = new THREE.HemisphereLight(0xffffff, 0xffffff, C.sky);
    sky.groundColor.setScalar(C.ground);
    _hdCardFloor = new THREE.Mesh(new THREE.PlaneGeometry(200, 200).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ colorWrite: false }));
    _hdCardFloor.renderOrder = -1;
    _hdCardScene.add(sky, _hdCardFloor);
  }
  _hdCardFloor.visible = !!floor;
  const meshes = [], one = new THREE.Matrix4(), white = new THREE.Color(1, 1, 1);
  for (const part of HAND_PARTS) {
    if (!whole[part]) continue;
    const mesh = new THREE.InstancedMesh(whole[part], handMaterial(part, surf), 1);
    mesh.setMatrixAt(0, one);
    mesh.setColorAt(0, part === 'leaf' ? leafCol : white);
    mesh.frustumCulled = false;
    _hdCardScene.add(mesh);
    meshes.push(mesh);
  }
  const rt = _hdCardRT, keep = {
    target: renderer.getRenderTarget(), colour: renderer.getClearColor(new THREE.Color()),
    alpha: renderer.getClearAlpha(), auto: renderer.autoClear, shadows: renderer.shadowMap.autoUpdate };
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 1);
  let pixels = null;
  try {
    renderer.shadowMap.autoUpdate = false;
    renderer.autoClear = true;
    // The ground of the picture is the leaf's own colour and wholly clear, so
    // an edge thinned by distance fades to leaf and not to black.
    renderer.setClearColor(leafCol, 0);
    rt.scissorTest = true;
    for (const v of views) {
      rt.viewport.set(v.x, v.y, v.side, v.side); rt.scissor.set(v.x, v.y, v.side, v.side);
      [cam.left, cam.right, cam.bottom, cam.top] = v.box;
      const c = Math.cos(v.up), s = Math.sin(v.up), x = -Math.sin(v.az), z = Math.cos(v.az);
      const off = 4 * Math.max(cam.right, cam.top, -cam.bottom) + 4;
      cam.far = 2 * off;
      cam.up.set(-x * s, c, -z * s); cam.position.set(x * c * off, v.at + s * off, z * c * off); cam.lookAt(0, v.at, 0);
      cam.updateProjectionMatrix();
      renderer.setRenderTarget(rt);
      renderer.render(_hdCardScene, cam);
    }
    pixels = new Uint8Array(W * H * 4);
    renderer.readRenderTargetPixels(rt, 0, 0, W, H, pixels);
  } catch (e) {
    pixels = null;
  } finally {
    renderer.setRenderTarget(keep.target);
    renderer.setClearColor(keep.colour, keep.alpha);
    renderer.autoClear = keep.auto;
    renderer.shadowMap.autoUpdate = keep.shadows;
    for (const mesh of meshes) { _hdCardScene.remove(mesh); mesh.dispose(); }
  }
  if (!pixels) return null;
  handCardShade(pixels, W, views, C.shade[0], C.shade[1]);
  const tex = new THREE.DataTexture(pixels, W, H, THREE.RGBAFormat);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.mipmaps = handCardCopies(pixels, W, H, !soft ? C.alpha : C.edge[0] > 0 ? (C.edge[0] + C.edge[1]) / 2 : 0);
  tex.generateMipmaps = false;
  tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  return tex;
}

// A plant shades itself, and a picture taken under an even sky does not know
// it: the thick middle of a tussock came out paler than its thin edge, where
// the plant drawn whole is darkest there. So each picture of the sheet (`views`:
// its corner and its side, in texels) is darkened by how covered it is round
// about: the mean cover within `reach` of its side, squared, times `most`. A thin edge or
// a lone stem keeps its colour; the heart of a dense plant loses up to `most`.
// In place, on the colours only.
function handCardShade(pixels, width, views, most, reach) {
  if (!(most > 0)) return pixels;
  for (const { x: tx, y: ty, side: px, up } of views) {
    const deep = most * (0.3 + 0.7 * Math.pow(Math.cos(up || 0), 2));
    if (deep < 0.01) continue;
    const r = Math.max(1, Math.round(px * reach)), n = 2 * r + 1;
    const row = new Float32Array(px), dens = new Float32Array(px * px);
    // The mean cover in a square round each texel: along the rows, then the columns.
    for (let y = 0; y < px; y++) {
      const at = ((ty + y) * width + tx) * 4 + 3;
      let sum = 0;
      for (let x = -r; x <= r; x++) sum += pixels[at + Math.min(px - 1, Math.max(0, x)) * 4];
      for (let x = 0; x < px; x++) {
        row[x] = sum / n;
        sum += pixels[at + Math.min(px - 1, x + r + 1) * 4] - pixels[at + Math.max(0, x - r) * 4];
      }
      dens.set(row, y * px);
    }
    for (let x = 0; x < px; x++) {
      let sum = 0;
      for (let y = -r; y <= r; y++) sum += dens[Math.min(px - 1, Math.max(0, y)) * px + x];
      for (let y = 0; y < px; y++) {
        row[y] = sum / n;
        sum += dens[Math.min(px - 1, y + r + 1) * px + x] - dens[Math.max(0, y - r) * px + x];
      }
      for (let y = 0; y < px; y++) {
        const d = row[y] / 255, k = 1 - deep * d * d, i = ((ty + y) * width + tx + x) * 4;
        pixels[i] *= k; pixels[i + 1] *= k; pixels[i + 2] *= k;
      }
    }
  }
  return pixels;
}

// The sheet and its smaller copies, each half the last down to one texel:
// [{data, width, height}]. A copy's colour is the mean of the four texels
// under it, weighted by how covered each is, and its cover their mean: drawn
// by its cover (`alpha` 0), a copy then covers as much as the sheet does. Cut
// out at `alpha`, a mean would thin the plant with every halving, so there
// the cover is scaled until the same share of the copy passes `alpha` as of
// the sheet itself.
function handCardCopies(pixels, width, height, alpha) {
  const cut = Math.max(1, Math.round(alpha * 255)), out = [{ data: pixels, width: width, height: height }];
  let want = 0;
  for (let i = 3; i < pixels.length; i += 4) if (pixels[i] >= cut) want++;
  want /= pixels.length / 4;
  let from = pixels, w = width, h = height;
  while (w > 1 || h > 1) {
    const w2 = Math.max(1, w >> 1), h2 = Math.max(1, h >> 1);
    const to = new Uint8Array(w2 * h2 * 4), seen = new Uint32Array(256);
    for (let y = 0; y < h2; y++) {
      for (let x = 0; x < w2; x++) {
        let r = 0, g = 0, b = 0, a = 0, r0 = 0, g0 = 0, b0 = 0;
        for (let k = 0; k < 4; k++) {
          const sx = Math.min(w - 1, x * 2 + (k & 1)), sy = Math.min(h - 1, y * 2 + (k >> 1));
          const i = (sy * w + sx) * 4, al = from[i + 3];
          r += from[i] * al; g += from[i + 1] * al; b += from[i + 2] * al; a += al;
          r0 += from[i]; g0 += from[i + 1]; b0 += from[i + 2];
        }
        const o = (y * w2 + x) * 4;
        to[o] = a ? r / a : r0 / 4; to[o + 1] = a ? g / a : g0 / 4; to[o + 2] = a ? b / a : b0 / 4;
        to[o + 3] = Math.round(a / 4);          // rounded: cut down each time, a thin plant's cover drains away
        seen[to[o + 3]]++;
      }
    }
    // The cover that as many texels reach as the sheet has covered: it becomes `cut`.
    let n = 0, at = 255;
    for (; at > 0; at--) { n += seen[at]; if (n >= want * w2 * h2) break; }
    const k = alpha > 0 && at > 0 && at < cut ? cut / at : 1;
    if (k > 1) for (let i = 3; i < to.length; i += 4) to[i] = Math.min(255, to[i] * k);
    out.push({ data: to, width: w2, height: h2 });
    from = to; w = w2; h = h2;
  }
  return out;
}

// The card for one kind of plant as it is drawn now, or null: cards off, or
// no picture could be taken. `b` is 15j's bucket. The picture is the kind's
// first variant's, unless its model says each is a plant of its own, as where
// they are its sexes: `card: { each: true }`.
function handCardsFor(b, leafCol) {
  if (!HAND_CARD.on) return null;
  const soft = _hdCardSoft(), own = b.model.card || {}, v = own.each ? b.v : 0;
  const key = [b.model.key, b.stage, v, b.mh.toFixed(2), b.mw.toFixed(2), b.surf, leafCol.getHexString(),
               soft ? 'soft' + HAND_CARD.edge.join('-') : 'cut', HAND_CARD.shade.join('-')].join('|');
  let c = _HAND_CARDS.get(key);
  if (!c) {
    const whole = handGeometry(b.model, b.stage, v, 2, b.mh, b.mw), shape = _hdCardShape(whole, b.mh);
    if (!shape) return null;
    // A picture's side: fine enough for the longer of its two spans, in metres.
    const { R, lie, spans } = shape, sizes = HAND_CARD.tile;
    const across = Math.max(2 * R, spans[0][1] - spans[0][0]) * b.mh, texel = own.texel || HAND_CARD.texel;
    const px = sizes.find((n) => across / n <= texel) || sizes[sizes.length - 1], views = _hdCardViews(px, shape.low);
    for (const view of views) {
      const span = view.up > 1.5 ? [-R, R] : spans[view.side === px ? 0 : 1];
      view.at = lie; view.box = [-R, R, span[0], span[1]];
    }
    const tex = _hdCardPicture(whole, b.surf, leafCol, views, _HD_GRID.cols * px, _HD_GRID.rows * px, soft, true);
    if (!tex) return null;
    c = { geo: _hdCardGeometry(shape), mat: _hdCardMaterial(tex, soft, shape, px), tex: tex, px: px, key: key,
          shape: shape, soft: soft };
    _HAND_CARDS.set(key, c);
    if (_HAND_CARDS.size > HAND_CARD.keep) {
      let old = null;
      for (const o of _HAND_CARDS.values()) if (o !== c && (!old || o.used < old.used)) old = o;
      if (old) { old.geo.dispose(); old.mat.dispose(); old.tex.dispose(); _HAND_CARDS.delete(old.key); }
    }
  }
  c.used = ++_hdCardUsed;
  return c;
}

// For a probe: each sheet's size, the share of it that is covered, and where
// its card is creased and lies (in the plant's heights).
function handCardsNow() {
  const out = [], cut = Math.round(HAND_CARD.alpha * 255);
  for (const c of _HAND_CARDS.values()) {
    const d = c.tex.image.data;
    let n = 0;
    for (let i = 3; i < d.length; i += 4) if (d[i] >= cut) n++;
    out.push({ key: c.key, side: c.px, cover: n / (d.length / 4), copies: c.tex.mipmaps.length, soft: !!c.soft,
               lie: c.shape.lie, top: c.shape.top, over: c.shape.over / _HD_DEG });
  }
  return out;
}

// What a scene's rebuild must not free (15j-byhand.js: handShared).
function handCardsShared() {
  const geos = [], mats = [];
  for (const c of _HAND_CARDS.values()) { geos.push(c.geo); mats.push(c.mat); }
  return { geos: geos, mats: mats };
}

if (typeof window !== 'undefined') {
  window.handCardsFor = handCardsFor;
  window.handCardsShared = handCardsShared;
  window.handCardsNow = handCardsNow;
}
if (typeof module !== 'undefined') module.exports = { HAND_CARD, handCardCopies, handCardShade };
