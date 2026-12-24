// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── A plant made by hand, from a distance (V4.54, F369; V4.61) ──────────────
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
// So beyond the distance a plant is drawn whole, it is drawn **from pictures
// of its own whole model**, on one card: a dozen triangles that carry every
// stem, leaf and flower the whole model has. The light geometry stays where it
// was, drawn as nothing: it is still what casts the plant's shadow, what a
// click picks and what the year slider grows (15j-byhand.js: `aGone`).
//
// Until V4.61 the pictures were taken level with the plant and from straight
// above, stood on two flat cards, and lit alike all over. Measured beside the
// whole plant (tools/hand_models/far.py) the two were alike in one view, a
// level one, and nobody looks at a yard from the height of a leaf: from where
// a walker's eye is, and from the height the 3D view opens at, a mat was a
// line, a fireweed's leaves were a rosette laid over its flowers, and every
// leaf was one tone. Four things changed:
//
// **The pictures are taken from where the eye is.** A ring of eight from a
// walker's height, a ring of seven from half way up the sky, and one from
// straight above. **A plant shows one of them** (handCardsTurn), the nearest to
// where the eye is, and keeps it until the next is nearer by a little; then
// the one becomes the other in a quarter of a second. (Shown as a mixture of
// the two nearest wherever the eye stood between them, a quarter of a bed was
// at any time a pale double of itself.)
//
// **The card stands where the plant's own parts are** (_hdCardShape). It is one
// sheet bent along its height, each row as far before or behind the plant's
// middle as what is seen there is: a mat's leaves lie on the ground toward the
// eye and away from it, and the flower stalks over them stand up. So a
// picture taken from fifteen degrees up is still right from five and from
// twenty-five.
//
// **Which way every leaf faces is photographed with its colour**, on a second
// sheet, and the card is lit by it (handCardLit): sun on the leaves that face
// it, light through those that have it behind them, sky from above and the
// ground's light from below, wherever the sun stands. No picture is taken
// again when the light changes, and none carries a light of its own. (Before,
// a card was lit as a level surface, then as one standing sheet with five
// numbers fitted to make it pass for a plant; a far plant had half the light
// and dark in it of a near one, and an aster was a third too bright.)
//
// **A plant shades itself** (hdStands): what has more of the plant between it
// and the sun gets less of the sun. Shade from anything else, a tree or a
// fence, is read once a plant, at its top: a card shaded point by point takes
// the shadow of its own light plant as dark streaks.
//
// A sheet is taken once for a kind, stage, size and leaf colour, of the kind's
// first variant: the variants differ by a stem or two, which a distance does
// not show. Where they are a plant's sexes each has its own: `card: { each }`.
//
// What a card cannot do: sway, and turn smoothly. Close to, it would read as a
// card, which is why the whole plant is what is drawn close to.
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
  dots: 0.125,              // half of one sample's share of a pixel: a screen of dots moves a pixel's cover so far
                            // either way, so that a blade that covers less than a sample is not simply lost
  sharp: 0.5,               // a picture is read over this share of a pixel's width. Over all of it, as the graphics card
                            // would, a far plant has six tenths of the light and dark in it of one drawn whole, and
                            // reads as washed out beside it; over half, seven; and less than half would sparkle
  turn: 0.06,               // how far past half way to the next picture round a plant keeps the one it shows
  swap: [25, 28],           // degrees overhead: over the second a plant goes over to the high ring, under the first back
                            // to the low one. About there each is as far from the plant as the other
  over: [0.9, 0.5],         // the view from above takes over at this slope, and this much steeper for each time
                            // the plant is taller than it is wide to one side
  swapOver: 1.5,            // and goes back this many degrees under there
  fade: 0.25,               // seconds in which one picture becomes the next
  bends: 8,                 // the rows its shape is read at, from the front of the plant to its top
  rise: 0.15,               // what lies in front of the plant keeps this share of the slope its picture looks down
                            // at off the ground, clear of uneven ground
  through: 0.42,            // the share of the light on its far side that a leaf or a petal lets through
  lift: 0.4,                // what lets more through than that (`handLit`: a crocus's silk, nine tenths) is photographed
                            // brighter by this much of the difference. All of it is right only for what has the sun
                            // behind it; at two fifths eight such plants are as bright as whole ones from four sides
  room: 0.6,                // the share of a sheet's full scale that white is written at, so that it can hold what is
                            // brighter: cut off at white, a crocus from across a yard was a quarter too dark
  sheen: 0.012,             // the whiteness a leaf takes from the sun
  sky: 0.05,                // and from the sky (V4.84: 01c-leaves.js LEAF_SKIN, over all the ways its leaves face)
  shade: { reach: 0.14, side: 0.16, sun: 0.4, sky: 0.4 }, // a plant shades itself: how far toward the light it is
                            // looked for and over how wide a square, in shares of a picture's side, and how much of
                            // the sun's light and of the sky's it keeps off where there is nothing but plant
  keep: 96,                 // megabytes of the graphics card's memory for sheets the standing scene is not drawn with:
                            // a year looked through leaves one a kind for each month that changes it (a sheet is 1
                            // to 10 MB; before V4.61 forty-eight of any size were kept, the scene's own among them)
};
const _HD_DEG = Math.PI / 180;
const _HAND_CARDS = new Map();          // key -> {geo, mat, pic: {map, faces}, shape, mb, used}
const HAND_CLOCK = { value: 0 };         // seconds, by the loop's clock (15j-byhand.js: stepHandModels)
let _hdCardRT = null, _hdCardScene = null, _hdCardUsed = 0, _hdCardBuilt = 0;

// Whether a picture's cover can be drawn as a share of a pixel: the canvas
// keeps several samples a pixel (it asks for them: 01-core.js), and the share
// of them a card covers is then its picture's alpha. A blade thinner than a
// texel is a faint line that way. Where it keeps one, a pixel is drawn or not
// by a screen of dots, as often as its cover says. (Cut out at a share of its
// cover, which was the way until V4.61, such a blade is a blob or nothing:
// V4.55's fescue from three metres was a bowl of blotches.)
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

// The card, in the vertex shader. It is one sheet that stands where the plant's
// own parts are: at each of its rows, as far before or behind the plant's
// middle as what the picture shows on that row is on the mean (_hdCardShape).
// So a mat's leaves lie on the ground toward the eye and away from it, and the
// flower stalks over them stand up. `uv` is 0 to 1 across, and up it 0 the
// front and 1 the top. A point's place in a picture is where it falls along
// the way that picture was taken, so a card seen from between two of them
// still has its leaves on the ground and its stems at their height. From
// nearly overhead a flat card (`uv` 2 to 3 up) with the view from above takes
// its place, at the height of what is seen from there.
function _hdCardVertex() {
  const C = HAND_CARD, f = (v) => Number(v).toFixed(5), [low, high] = C.rings;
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
  // A few millimetres of each plant's own, so that two lying side by side do not flicker.
  float hdOwn = 0.004 * fract( sin( dot( hdO.xz, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ) / hdTall;
  // The picture it showed, the one it shows, and how far the one has become the other (handCardsTurn).
  float hdNew = clamp( ( uHdNow - aView.z ) / ${f(C.fade)}, 0.0, 1.0 );
  vHdOver = mix( step( 14.5, aView.x ), step( 14.5, aView.y ), hdNew );
  if ( uv.y > 1.5 ) {
    transformed = vec3( ( 2.0 * uv.x - 1.0 ) * hdR, uHdBox.y + hdOwn, ( 5.0 - 2.0 * uv.y ) * hdR );
    vHdAt = vec4( uv.x, uv.y - 2.0, 0.0, 0.0 ); vHdFront = normalize( hdZ.xz );
    vHdA = hdPicture( 15.0, 1.0 ); vHdB = vec4( 0.0 ); vHdFlat = 1.0;
  } else {
    float hdWas = aView.x > 14.5 ? aView.y : aView.x, hdIs = aView.y > 14.5 ? aView.x : aView.y;
    float hdHigh = mix( step( ${f(low.n - 0.5)}, hdWas ), step( ${f(low.n - 0.5)}, hdIs ), hdNew ), hdC0 = uHdLow.x, hdS0 = uHdLow.y;
    // Where this row stands, up and back from the plant's foot: in the low ring's shape, the high one's, or on the way.
    vec2 hdAt = uHdBend[ int( uv.y * ${f(C.bends - 1)} + 0.5 ) ];
    float hdV0 = mix( uHdSpan.x, uHdSpan.y, uv.y ), hdV1 = mix( uHdSpan.z, uHdSpan.w, uv.y );
    float hdS = mix( hdAt.x, hdAt.y, hdHigh );
    float hdH = mix( ( hdV0 - hdAt.x * hdS0 ) / hdC0, ( hdV1 - hdAt.y * ${s1} ) / ${c1}, hdHigh ) + hdOwn;
    float hdOut = ( 2.0 * uv.x - 1.0 ) * hdR;
    transformed = vec3( hdFront.y * hdOut - hdFront.x * hdS, hdH, - hdFront.x * hdOut - hdFront.y * hdS );
    vHdFront = normalize( hdTo.xz + vec2( 0.0, 0.0001 ) );
    // Its place in a picture of the low ring's and in one of the high one's.
    vHdAt = vec4( uv.x, ( hdH * hdC0 + hdS * hdS0 - uHdSpan.x ) / ( uHdSpan.y - uHdSpan.x ),
                  uv.x, ( hdH * ${c1} + hdS * ${s1} - uHdSpan.z ) / ( uHdSpan.w - uHdSpan.z ) );
    vHdA = hdPicture( hdWas, 1.0 - hdNew ); vHdB = hdPicture( hdIs, hdNew ); vHdFlat = 0.0;
  }
  vHdSky = ${HAND_CROWD_SKY('transformed.y')};
  // Whichever does not show at all is not drawn.
  if ( uv.y > 1.5 ? vHdOver <= 0.0 : vHdOver >= 1.0 ) transformed = vec3( 0.0 );
#endif
  transformed *= 1.0 - aGone;`;
}

// The card's material: the picture each plant shows, drawn by its cover
// (`soft`), or cut out by it. `shape` is _hdCardShape's.
function _hdCardMaterial(pic, soft, shape, px, surf) {
  const mat = new THREE.MeshLambertMaterial({ map: pic.map, alphaToCoverage: soft });
  const f = (v) => Number(v).toFixed(4), C = HAND_CARD, E = C.edge, c1 = C.rings[1].up * _HD_DEG;
  const box = new THREE.Vector3(shape.R, shape.top, shape.over), span = new THREE.Vector4(...shape.spans[0], ...shape.spans[1]);
  const low = new THREE.Vector2(Math.cos(shape.low), Math.sin(shape.low));
  const bend = shape.bends[0].map((b, i) => new THREE.Vector2(b, shape.bends[1][i]));
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uHdBox = { value: box }; shader.uniforms.uHdSpan = { value: span }; shader.uniforms.uHdClear = { value: 2 / px };
    shader.uniforms.uHdLow = { value: low }; shader.uniforms.uHdBend = { value: bend }; shader.uniforms.uHdFaces = { value: pic.faces };
    shader.uniforms.uHdNow = HAND_CLOCK;
    shader.vertexShader = `attribute float aGone;
attribute vec2 aCrowd;            // how much of the sky its neighbours keep off its foot, and off its top (15ib-handdepth.js)
attribute vec3 aView;             // the picture it showed, the one it shows, and since when (seconds)
uniform float uHdNow;
uniform vec3 uHdBox;              // half its width, the flat card's height, and how far overhead that takes over
uniform vec4 uHdSpan;             // the lowest and the highest row of the low ring's pictures, and of the high one's
uniform vec2 uHdLow;              // the low ring's cosine and sine
uniform vec2 uHdBend[ ${C.bends} ];        // how far back each row stands, for the low ring's pictures and for the high one's
varying vec4 vHdAt, vHdA, vHdB;   // its place in a low picture and a high one; the picture it showed and the one it shows
varying vec2 vHdFront;            // level, toward the eye: which way the card faces in the world
varying float vHdOver, vHdFlat, vHdSky; // how far the view from above has taken over; this is the flat card; what sky is left it
// Picture \`k\`: where it is on the sheet, how large, and how much of it shows.
vec4 hdPicture( float k, float share ) {
  if ( k < ${f(C.rings[0].n - 0.5)} ) return vec4( mod( k, 4.0 ) * 0.25, floor( ( k + 0.5 ) / 4.0 ) * 0.4, 1.0, share );
  return vec4( ( k - ${f(C.rings[0].n)} ) * 0.125, 0.8, 0.5, share );
}
` + shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>' + _hdCardVertex())
      .replace('#include <worldpos_vertex>', `#include <worldpos_vertex>
// Sun or shade for the whole plant, read at its top.
#if defined( USE_SHADOWMAP ) && defined( USE_INSTANCING )
  worldPosition = modelMatrix * instanceMatrix * vec4( 0.0, 1.0, 0.0, 1.0 );
#endif`);
    handCardLit(shader, surf);
    // (After `map`'s own line, which the pictures are read from.)
    shader.fragmentShader = shader.fragmentShader.replace('#include <map_pars_fragment>', `#include <map_pars_fragment>${HAND_PASS}
varying vec4 vHdAt, vHdA, vHdB;
varying vec2 vHdFront;
varying float vHdOver, vHdFlat, vHdSky;
uniform float uHdClear;
uniform vec2 uHdLow;
vec4 hdSum = vec4( 0.0 );         // the colours times their cover, and the cover
vec3 hdWay = vec3( 0.0 );         // which way they face times their cover: to the right, up, toward the eye
vec2 hdKept = vec2( 0.0 );        // how much of the sun's light and of the sky's the plant keeps off them
vec3 hdSunAt = vec3( 0.0 );       // where the sun is: to the right, up, toward the eye
// How much of the plant stands a little way \`toward\` a light from a place in a
// picture: all that counts when the light runs across the picture, none when it
// comes from where the picture was taken.
float hdStands( vec2 at, vec2 toward, vec2 tile, vec2 size, float side ) {
  float across = dot( toward, toward );
  at += toward * ${f(C.shade.reach)};
  vec2 in_ = smoothstep( 0.0, 0.08, at ) * smoothstep( 0.0, 0.08, 1.0 - at );
  return across * in_.x * in_.y * textureLod( map, tile + clamp( at, 0.0, 1.0 ) * size, log2( max( 1.0, 2.0 / uHdClear * side * ${f(C.shade.side)} ) ) ).a;
}
// \`share\` of one picture at a place in it; nothing past its edge. \`up\`: the
// cosine and sine of how far overhead it was taken from.
void hdTap( vec2 at, vec2 tile, float side, vec2 dx, vec2 dy, vec2 up, float share ) {
  float clear = uHdClear / side;
  if ( min( at.x, at.y ) < clear || max( at.x, at.y ) > 1.0 - clear ) return;
  vec2 size = vec2( 0.25, 0.4 ) * side, p = tile + at * size;
  dx *= ${f(C.sharp)} * size; dy *= ${f(C.sharp)} * size;
  vec4 c = textureGrad( map, p, dx, dy );
  if ( c.a < 0.004 ) return;
  vec3 way = hdWhichWay( p, dx, dy );
  float a = share * clamp( ( c.a - ${f(E[0])} ) / ${f(E[1] - E[0])}, 0.0, 1.0 );
  hdSum += a * vec4( c.rgb / ( c.a * ${f(C.room)} ), 1.0 );
  hdWay += a * vec3( way.x, way.y * up.x + way.z * up.y, way.z * up.x - way.y * up.y );
  if ( share >= 0.5 ) hdKept = vec2( hdStands( at, vec2( hdSunAt.x, hdSunAt.y * up.x - hdSunAt.z * up.y ), tile, size, side ),
                                    hdStands( at, vec2( 0.0, up.x ), tile, size, side ) );
}
void hdShow( vec4 v, vec4 dx, vec4 dy ) {
  if ( v.w < 0.001 ) return;
  if ( v.z > 0.75 ) hdTap( vHdAt.xy, v.xy, v.z, dx.xy, dy.xy, uHdLow, v.w );
  else hdTap( vHdAt.zw, v.xy, v.z, dx.zw, dy.zw, vec2( ${f(Math.cos(c1))}, ${f(Math.sin(c1))} ), v.w );
}`).replace('#include <map_fragment>', `
  vec4 hdDx = dFdx( vHdAt ), hdDy = dFdy( vHdAt );
  vec3 hdRight = vec3( vHdFront.y, 0.0, - vHdFront.x ), hdToward = vec3( vHdFront.x, 0.0, vHdFront.y );
#if NUM_DIR_LIGHTS > 0
  vec3 hdSunW = inverseTransformDirection( directionalLights[ 0 ].direction, viewMatrix );
  hdSunAt = vec3( dot( hdSunW, hdRight ), hdSunW.y, dot( hdSunW, hdToward ) );
#endif
  if ( vHdFlat > 0.5 ) {
    hdTap( vHdAt.xy, vHdA.xy, 0.5, hdDx.xy, hdDy.xy, vec2( 0.0, 1.0 ), 1.0 );
  } else {
    hdShow( vHdA, hdDx, hdDy );
    hdShow( vHdB, hdDx, hdDy );
  }
  float hdDot = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );
  // While the flat card takes over, a screen of dots shares the pixels out: each
  // is one card's or the other's, so the plant is never twice as thick nor half.
  if ( vHdOver > 0.0 && vHdOver < 1.0 && ( hdDot < vHdOver ) != ( vHdFlat > 0.5 ) ) discard;
#ifdef ALPHA_TO_COVERAGE
  if ( hdSum.a < 0.01 ) discard;
  diffuseColor *= vec4( hdSum.rgb / hdSum.a, clamp( hdSum.a + ${f(C.dots)} * ( 2.0 * hdDot - 1.0 ), 0.0, 1.0 ) );
#else
  if ( hdSum.a < 0.02 + 0.96 * hdDot ) discard;      // one sample a pixel: the dots that its cover comes to
  diffuseColor.rgb *= hdSum.rgb / hdSum.a;
#endif
  hdWay /= hdSum.a;
  hdFacing = ( viewMatrix * vec4( hdRight * hdWay.x + vec3( 0.0, hdWay.y, 0.0 ) + hdToward * hdWay.z, 0.0 ) ).xyz;
  // What its neighbours leave of the sky, to a leaf and to a petal (15ib-handdepth.js).
  float hdLeft = mix( dot( hdPass( diffuseColor.rgb, 0.8, 1.0 - vHdSky ), vec3( 0.2126, 0.7152, 0.0722 ) ), vHdSky, hdLeaf( diffuseColor.rgb ) );
  hdReach = ( 1.0 - vec2( ${f(C.shade.sun)}, ${f(C.shade.sky)} ) * hdKept ) * vec2( mix( 1.0, hdLeft, ${f(BAKE_ON_SUN)} ), hdLeft );`);
  };
  mat.customProgramCacheKey = () => 'hand-card' + (soft ? '-soft' : '') + JSON.stringify([C.rings, E, C.sharp, C.fade, C.bends, C.dots, C.through, C.room, C.sheen, C.shade]);
  return mat;
}

// A card lit as what is in its picture is: by which way it faces there, which
// was photographed with its colour. A pixel of a far plant holds several
// leaves, and what the sheet's smaller copies hold is their mean: as long as 1
// where they face one way, shorter the more ways they face. The sky's light
// on them is the light on that mean exactly. The sun's is worked out for a
// spread of leaves about it, so that a plant is not darker for being small.
// Light comes through a leaf from behind it, as it does up close
// (01c-leaves.js). The shader that asks says, for each pixel, which way
// (`hdFacing`, in the eye's frame) and how much of the sun's light and of the
// sky's reaches it (`hdReach`). A picture of a part of a tree or a shrub is
// lit by the same rule (22k-woodyparts.js).
// (`HAND_SUN_ON` is apart because a tree's leaves are lit by it too: 22f-spraylook.js.)
const HAND_SUN_ON = `
// The sun's light on a spread of leaves: \`c\` how far their mean faces it, \`m\` how long the mean is.
float hdSunOn( float c, float m ) {
  float wide = 0.25 + 0.5 * c + 0.15625 * ( 3.0 * m * c * c - m * m * m );
  return max( 0.0, mix( wide, max( c, 0.0 ), smoothstep( 0.7, 1.0, m ) ) );
}
`;
// `surf`: what its leaves' surface is, matte unless said.
function handCardLit(shader, surf) {
  const C = HAND_CARD, f = (v) => Number(v).toFixed(4), S = LEAF_SKIN[surf] || LEAF_SKIN.matte;
  shader.uniforms.uHdSkin = { value: new THREE.Vector3(S.sun[0], S.sun[1], C.sky * S.sky / LEAF_SKIN.matte.sky) };
  const leafy = 'vec3( ' + LEAF_THROUGH.map((v) => f(v * LEAF_TRANSLUCENCY.herbLeaf)).join(', ') + ' )';
  shader.fragmentShader = `uniform sampler2D uHdFaces;
uniform vec3 uHdSkin;              // its leaves' gleam in the sun, how tight it is, and the sky's light on them (LEAF_SKIN)
vec3 hdFacing = vec3( 0.0 );
vec2 hdReach = vec2( 1.0 );
// How much of what is in a pixel is leaf, by how green it is, and what comes through it: what
// comes through a leaf is greener than it is (01c-leaves.js), through a petal it is the petal's.
float hdLeaf( vec3 c ) { return smoothstep( 0.03, 0.22, ( c.g - max( c.r, c.b ) ) / max( c.g, 0.01 ) ); }
vec3 hdThrough( vec3 c ) { return mix( vec3( ${f(C.through)} ), ${leafy}, hdLeaf( c ) ); }
// Which way what is at a place on the sheet faces, on the mean: to the picture's right, up it, out of it.
vec3 hdWhichWay( vec2 p, vec2 dx, vec2 dy ) {
  vec4 n = textureGrad( uHdFaces, p, dx, dy );
  return ( n.rgb * 2.0 - 1.00392 ) / max( n.a, 0.02 );
}${HAND_SUN_ON}` + shader.fragmentShader.replace('#include <lights_lambert_pars_fragment>', `#include <lights_lambert_pars_fragment>
void RE_Direct_Card( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal,
    const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material,
    inout ReflectedLight reflectedLight ) {
  float c = dot( geometryNormal, directLight.direction ), m = min( 1.0, length( geometryNormal ) ), on = hdSunOn( c, m );
  reflectedLight.directDiffuse += directLight.color * hdReach.x
    * ( ( on + hdThrough( material.diffuseColor ) * hdSunOn( - c, m ) ) * BRDF_Lambert( material.diffuseColor )
      // and the gleam of its leaves that face between the sun and the eye (LEAF_SKIN), the wider the more ways they face here
      + on * mix( ${f(C.sheen)}, uHdSkin.x * pow( saturate( dot( geometryNormal, normalize( directLight.direction + geometryViewDir ) ) / max( m, 0.05 ) ), uHdSkin.y * m * m ) * ( 0.2 + 0.8 * m * m ), hdLeaf( material.diffuseColor ) ) );
}
#undef RE_Direct
#define RE_Direct RE_Direct_Card`).replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  normal = hdFacing;`).replace('#include <lights_fragment_begin>', `#include <lights_fragment_begin>
#if defined( RE_IndirectDiffuse ) && ( NUM_HEMI_LIGHTS > 0 )
  irradiance += hdThrough( diffuseColor.rgb ) * getHemisphereLightIrradiance( hemisphereLights[ 0 ], - geometryNormal );
  irradiance *= hdReach.y;
  // The sky in its leaves' skin: on what is turned up to it, and more of it the flatter that is looked along.
  reflectedLight.directDiffuse += uHdSkin.z * hdLeaf( diffuseColor.rgb ) * hdReach.y * ( 1.3 - 0.8 * saturate( dot( geometryNormal, geometryViewDir ) ) )
    * ( 0.55 + 0.45 * dot( geometryNormal, ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz ) )
    * hemisphereLights[ 0 ].skyColor * RECIPROCAL_PI;
#endif`);
}

// Which picture a plant shows, by its number on the sheet (_hdCardViews): the
// low ring's, the high one's, then the view from above. `az` is the eye's
// bearing round the plant as a share of a turn, `up` how far overhead it is and
// `over` where the view from above takes over (radians), `was` the one it
// shows, or -1. That one is kept a little past where the next is nearer, or a
// plant on the line between two would go back and forth as the eye trembles.
function handCardView(az, up, over, was) {
  const C = HAND_CARD, n0 = C.rings[0].n, n1 = C.rings[1].n, ring = was < 0 ? -1 : was < n0 ? 0 : was < n0 + n1 ? 1 : 2;
  if (up > over - (ring === 2 ? C.swapOver * _HD_DEG : 0)) return n0 + n1;
  const high = up > (ring > 0 ? C.swap[0] : C.swap[1]) * _HD_DEG ? 1 : 0, n = high ? n1 : n0, at = az * n;
  if (high === ring) {
    const off = at - (was - (high ? n0 : 0));
    if (Math.abs(off - n * Math.round(off / n)) < 0.5 + C.turn) return was;
  }
  return (high ? n0 : 0) + ((Math.round(at) % n) + n) % n;
}

// Choose for every plant, from where the eye is, and note since when it shows
// what it does. `still`: for a picture, or a scene just built: no fading. One
// that has gone round by more than a picture since the last choice does not
// fade either: it would show a side the eye has left behind.
function handCardsTurn(buckets, eye, now, still) {
  const n0 = HAND_CARD.rings[0].n, n1 = HAND_CARD.rings[1].n, since = still ? -1e6 : now / 1000;
  const beside = (a, b, n) => { const d = Math.abs(a - b); return d === 1 || d === n - 1; };
  for (const b of buckets) {
    if (!b.card) continue;
    const m = b.card.instanceMatrix.array, g = b.card.geometry;
    let first = false;
    if (!g.attributes.aView) {
      const view = new THREE.InstancedBufferAttribute(new Float32Array(3 * b.count), 3);
      view.setUsage(THREE.DynamicDrawUsage);
      g.setAttribute('aView', view);
      first = true;
    }
    const view = g.attributes.aView, a = view.array;
    let turned = first;
    for (let i = 0, o = 0; i < b.count; i++, o += 16) {
      const wide = m[o] * m[o] + m[o + 1] * m[o + 1] + m[o + 2] * m[o + 2], tall = Math.hypot(m[o + 4], m[o + 5], m[o + 6]);
      if (!(wide > 1e-10) || !(tall > 1e-5)) continue;           // not grown yet
      const x = eye.x - m[o + 12], y = eye.y - m[o + 13] - 0.5 * tall, z = eye.z - m[o + 14];
      const fx = (x * m[o] + y * m[o + 1] + z * m[o + 2]) / wide, fz = (x * m[o + 8] + y * m[o + 9] + z * m[o + 10]) / wide;
      const was = first ? -1 : a[3 * i + 1];
      const is = handCardView((Math.atan2(fz, fx) - Math.PI / 2) / (2 * Math.PI), Math.atan2(y / tall, Math.hypot(fx, fz)), b.over, was);
      if (is === was && !(still && a[3 * i + 2] > since)) continue;
      const soon = was < 0 || still || (was < n0 && is < n0 && !beside(was, is, n0))
        || (was >= n0 && is >= n0 && was < n0 + n1 && is < n0 + n1 && !beside(was, is, n1));
      a[3 * i] = soon ? is : was; a[3 * i + 1] = is; a[3 * i + 2] = soon ? -1e6 : since;
      turned = true;
    }
    if (turned) view.needsUpdate = true;
  }
}

// What a plant's card and its pictures are cut to, in the model's units
// (heights), read off the whole model:
//   R      half its width
//   top    how high, on the mean, what is seen from above is: where the card
//          lies when the eye is overhead
//   over   how far overhead that is (radians)
//   low    how far overhead the low ring's pictures are taken from (radians)
//   spans  for each ring, the lowest and highest row any side's picture needs,
//          from the plant's foot
//   bends  for each ring, how far behind the plant's middle (before it, where
//          less than none) what is seen on each of `HAND_CARD.bends` rows is
// Nothing under the ground counts: it is left out of the picture.
function _hdCardShape(whole, mh) {
  const C = HAND_CARD, N = 24, high = new Float32Array(N * N).fill(-1), all = [];
  let R = 0, y1 = 0;
  for (const part of HAND_PARTS) if (whole[part]) all.push([whole[part].attributes.position.array, whole[part].index.array]);
  for (const [p] of all) {
    for (let i = 0; i < p.length; i += 3) { R = Math.max(R, p[i] * p[i] + p[i + 2] * p[i + 2]); y1 = Math.max(y1, p[i + 1]); }
  }
  R = Math.sqrt(R) * 1.04;
  if (!(R > 0) || !(y1 > 0)) return null;
  for (const [p] of all) {
    for (let i = 0; i < p.length; i += 3) {
      const at = Math.min(N - 1, Math.floor((p[i] / R + 1) / 2 * N)) * N + Math.min(N - 1, Math.floor((p[i + 2] / R + 1) / 2 * N));
      high[at] = Math.max(high[at], p[i + 1]);
    }
  }
  let sum = 0, n = 0;
  for (const y of high) if (y >= 0) { sum += y; n++; }
  const low = Math.max(C.rings[0].up[0] * _HD_DEG, Math.min(C.rings[0].up[1] * _HD_DEG, Math.atan((1.65 - 0.5 * y1 * mh) / C.eye)));
  const spans = [], bends = [], high1 = C.rings[1].up * _HD_DEG;
  for (const [up, from, to] of [[low, 0, C.swap[1] * _HD_DEG], [high1, C.swap[0] * _HD_DEG, 65 * _HD_DEG]]) {
    const c = Math.cos(up), s = Math.sin(up);
    let v0 = -0.01, v1 = 0.01;
    for (const [p] of all) {
      for (let i = 0; i < p.length; i += 3) {
        const v = Math.max(0, p[i + 1]) * c, r = Math.sqrt(p[i] * p[i] + p[i + 2] * p[i + 2]) * s;
        if (v - r < v0) v0 = v - r;
        if (v + r > v1) v1 = v + r;
      }
    }
    const clear = 0.02 * (v1 - v0);
    spans.push([v0 -= clear, v1 += clear]);
    bends.push(handCardBends(all, c, s, v0, v1, C.bends, [0.8 * Math.cos(from) / Math.sin(up - from), 0.8 * Math.cos(to) / Math.sin(to - up)], C.rise));
  }
  return { R: R, y1: y1, top: n ? sum / n : 0.5 * y1, low: low, spans: spans, bends: bends,
           over: Math.max(48 * _HD_DEG, Math.min(74 * _HD_DEG, Math.atan(C.over[0] + C.over[1] * y1 / R))) };
}

// How far back each of `n` rows of a picture stands, from its lowest row `v0`
// to its highest `v1`: the mean, by how large it is seen, of how far behind the
// plant's middle each piece on that row is, over the eight sides. `all` is
// [positions, indices] of the model's parts; `c` and `s` the cosine and sine of
// how far overhead the picture is taken from. One sheet cannot fold over
// itself, so from a row to the next it goes back by no more than `slope[0]`
// times the rise and comes forward by no more than `slope[1]` times it: what
// keeps the rows in their order from every height the picture is seen from.
// And no row is under the ground.
function handCardBends(all, c, s, v0, v1, n, slope, rise) {
  const sum = new Float64Array(n), way = new Float64Array(n), step = (v1 - v0) / (n - 1);
  for (const [p, f] of all) {
    for (let i = 0; i + 2 < f.length; i += 9) {          // one piece in three is plenty to go by
      const A = f[i] * 3, B = f[i + 1] * 3, D = f[i + 2] * 3;
      const ax = p[B] - p[A], ay = p[B + 1] - p[A + 1], az = p[B + 2] - p[A + 2];
      const bx = p[D] - p[A], by = p[D + 1] - p[A + 1], bz = p[D + 2] - p[A + 2];
      const nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
      const x = (p[A] + p[B] + p[D]) / 3, y = Math.max(0, (p[A + 1] + p[B + 1] + p[D + 1]) / 3), z = (p[A + 2] + p[B + 2] + p[D + 2]) / 3;
      for (let k = 0; k < 8; k++) {
        const fx = Math.sin(k * Math.PI / 4), fz = Math.cos(k * Math.PI / 4), back = -(x * fx + z * fz);
        const seen = Math.abs((nx * fx + nz * fz) * c + ny * s), at = Math.max(0, Math.min(n - 1.001, (y * c + back * s - v0) / step));
        const j = Math.floor(at), w = at - j;
        sum[j] += seen * (1 - w); way[j] += seen * (1 - w) * back; sum[j + 1] += seen * w; way[j + 1] += seen * w * back;
      }
    }
  }
  const out = [], least = 1e-3 * sum.reduce((a, b) => a + b, 0);
  let most = 0;
  for (let j = 0; j < n; j++) {
    out.push(sum[j] > least ? way[j] / sum[j] : NaN);
    if (sum[j] > sum[most]) most = j;
  }
  // From the fullest row out each way, a bare row standing as the last one did.
  const v = (j) => v0 + j * step, off = (j, b) => Math.min(b, v(j) < 0 ? v(j) / (s * (1 - rise)) : v(j) / s);
  out[most] = off(most, out[most]);
  for (let j = most + 1; j < n; j++) out[j] = off(j, Math.max(out[j - 1] - slope[1] * step, Math.min(out[j - 1] + slope[0] * step, isNaN(out[j]) ? out[j - 1] : out[j])));
  for (let j = most - 1; j >= 0; j--) out[j] = off(j, Math.max(out[j + 1] - slope[0] * step, Math.min(out[j + 1] + slope[1] * step, isNaN(out[j]) ? out[j + 1] : out[j])));
  return out;
}

// The card's points: its rows, and the flat card's two edges. The vertex
// shader places them (_hdCardVertex); these are where they stand for a click
// and for what is off the screen.
function _hdCardGeometry(shape) {
  const { R, top, y1 } = shape, n = HAND_CARD.bends, pos = [], uv = [], nrm = [], idx = [], rows = [];
  for (let j = 0; j < n; j++) rows.push([y1 * j / (n - 1), 0, j / (n - 1)]);
  rows.push([top, R, 2], [top, -R, 3]);
  rows.forEach(([y, z, row], j) => {
    for (const x of [0, 1]) { pos.push((2 * x - 1) * R, y, z); uv.push(x, row); nrm.push(0, 1, 0); }
    if (j < n - 1 || j === n) idx.push(2 * j, 2 * j + 1, 2 * j + 3, 2 * j, 2 * j + 3, 2 * j + 2);
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(nrm), 3));
  g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2));
  g.setIndex(idx);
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

// The materials a model is photographed with: its own (15j-byhand.js), to where
// they would be lit. What is taken instead is, on one sheet, the colour, and on
// another which way it faces: the picture's right, up it and out of it. A leaf's
// own shade (01c-leaves.js: `vLeafAO`) is taken into its colour by about as
// much as the sun and the sky between them would show of it, and what a petal
// or a hair lets through past a leaf's share (`vHandT`), as light on both its
// sides. `_hdLeafy`: how much of a leaf a petal is, for a sheet that asks (a
// branch end's: 22f-spraylook.js), where the light goes by it.
const _HD_PHOTO = {}, _hdFloor = { value: 0 }, _hdLeafy = { value: 1 };
function _hdPhotoMaterial(kind, surf, how) {
  const own = handMaterial(kind, surf, false, how), key = own.customProgramCacheKey() + '|photo';
  if (_HD_PHOTO[key]) return _HD_PHOTO[key];
  const mat = own.clone(), lit = kind === 'leaf' ? 'mix( 1.0, vLeafAO, 0.45 )'
    : 'mix( vec3( 1.0 ), hdPass( diffuseColor.rgb, vHandT, vHandDeep ), 0.45 ) * max( 1.0, 1.0 + ' + HAND_CARD.lift.toFixed(3) + ' * ( vHandT - ' + HAND_CARD.through.toFixed(3) + ' ) )';
  mat.onBeforeCompile = (shader) => {
    own.onBeforeCompile(shader);
    shader.uniforms.uHdFloor = _hdFloor; shader.uniforms.uHdLeafy = _hdLeafy;
    shader.vertexShader = 'varying float vHdY;\n' + shader.vertexShader.replace('#include <project_vertex>', 'vHdY = position.y;\n#include <project_vertex>');
    shader.fragmentShader = 'layout( location = 1 ) out highp vec4 hdFaces;\nvarying float vHdY;\nuniform float uHdFloor, uHdLeafy;\n'
      + shader.fragmentShader.replace('#include <opaque_fragment>', `
  if ( vHdY < uHdFloor ) discard;                    // the ground hides it
  gl_FragColor = vec4( diffuseColor.rgb * ${HAND_CARD.room.toFixed(3)} * ${lit}, 1.0 );
  hdFaces = vec4( 0.5 + 0.5 * normalize( normal ), ${kind === 'leaf' ? '1.0' : 'uHdLeafy'} );`);
  };
  mat.customProgramCacheKey = () => key;
  _HD_PHOTO[key] = mat;
  return mat;
}

// Photograph the whole model onto sheets `W` by `H` texels. Each view is
// {az, up: where it is taken from, round the plant and overhead (radians);
// x, y, side: its place on the sheet; box: [left, right, bottom, top] of what
// is in it, from the point `at` up the plant's axis}. `floor`: leave out what
// is under height 0. `how`: a model's own word on its leaves (handMaterial).
// Still: a plant photographed swaying would lean. Returns
// {map, faces}, two textures, or null where the renderer cannot (a lost
// context; a page with none).
//
// Each is taken over nothing at all, so a texel holds its colour, and which way
// it faces, **times how covered it is**, and the smaller copies the graphics
// card makes of a sheet are then right: a flower two texels across is not
// averaged with the emptiness round it. The shaders divide by the cover again.
function _hdCardPicture(whole, surf, leafCol, views, W, H, floor, how) {
  if (typeof renderer === 'undefined' || !renderer) return null;
  const meshes = [], one = new THREE.Matrix4(), white = new THREE.Color(1, 1, 1);
  for (const part of HAND_PARTS) {
    if (!whole[part]) continue;
    const mesh = new THREE.InstancedMesh(whole[part], _hdPhotoMaterial(part, surf, how), 1);
    mesh.setMatrixAt(0, one);
    mesh.setColorAt(0, part === 'leaf' ? leafCol : white);
    meshes.push(mesh);
  }
  return handPhotograph(meshes, views, W, H, floor);
}

// The same of any `meshes` whose materials write a colour and a facing. A view
// is `side` texels square, or `side` by `tall`. (22d-woodysprays.js)
function handPhotograph(meshes, views, W, H, floor) {
  if (typeof renderer === 'undefined' || !renderer) return null;
  if (!_hdCardRT || _hdCardRT.width !== W || _hdCardRT.height !== H) {
    if (_hdCardRT) _hdCardRT.dispose();
    _hdCardRT = new THREE.WebGLRenderTarget(W, H, { samples: 4, depthBuffer: true, count: 2 });
    _hdCardRT.textures[0].colorSpace = THREE.SRGBColorSpace;
  }
  if (!_hdCardScene) _hdCardScene = new THREE.Scene();
  for (const mesh of meshes) { mesh.frustumCulled = false; _hdCardScene.add(mesh); }
  const rt = _hdCardRT, wind = typeof windUniforms !== 'undefined' ? windUniforms.uWindAmp : { value: 0 }, keep = {
    target: renderer.getRenderTarget(), colour: renderer.getClearColor(new THREE.Color()), alpha: renderer.getClearAlpha(),
    auto: renderer.autoClear, shadows: renderer.shadowMap.autoUpdate, wind: wind.value };
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 1);
  let map = null, faces = null;
  try {
    renderer.shadowMap.autoUpdate = false; renderer.autoClear = false; wind.value = 0;
    _hdFloor.value = floor ? 0 : -1e9;
    renderer.setClearColor(0x000000, 0);
    rt.scissorTest = false; rt.viewport.set(0, 0, W, H);
    renderer.setRenderTarget(rt);
    renderer.clear();
    const gl = renderer.getContext();
    gl.clearBufferfv(gl.COLOR, 1, [0.5, 0.5, 0.5, 0]);          // facing no way at all
    rt.scissorTest = true;
    for (const v of views) {
      const tall = v.tall || v.side;
      rt.viewport.set(v.x, v.y, v.side, tall); rt.scissor.set(v.x, v.y, v.side, tall);
      [cam.left, cam.right, cam.bottom, cam.top] = v.box;
      const c = Math.cos(v.up), s = Math.sin(v.up), x = -Math.sin(v.az), z = Math.cos(v.az);
      const off = 4 * Math.max(cam.right, cam.top, -cam.bottom) + 4;
      cam.far = 2 * off;
      cam.up.set(-x * s, c, -z * s); cam.position.set(x * c * off, v.at + s * off, z * c * off); cam.lookAt(0, v.at, 0);
      cam.updateProjectionMatrix();
      renderer.setRenderTarget(rt);
      renderer.render(_hdCardScene, cam);
    }
    map = new Uint8Array(W * H * 4); faces = new Uint8Array(W * H * 4);
    renderer.readRenderTargetPixels(rt, 0, 0, W, H, map, undefined, 0);
    renderer.readRenderTargetPixels(rt, 0, 0, W, H, faces, undefined, 1);
  } catch (e) {
    map = null;
  } finally {
    renderer.setRenderTarget(keep.target);
    renderer.setClearColor(keep.colour, keep.alpha);
    renderer.autoClear = keep.auto; renderer.shadowMap.autoUpdate = keep.shadows; wind.value = keep.wind;
    for (const mesh of meshes) { _hdCardScene.remove(mesh); if (mesh.dispose) mesh.dispose(); }
  }
  if (!map) return null;
  const sheet = (data, w, h) => {
    const tex = new THREE.DataTexture(data, w, h, THREE.RGBAFormat);
    tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter;
    tex.needsUpdate = true;
    return tex;
  };
  // Half as fine will do for which way things face: a quarter of the memory.
  const out = { map: sheet(map, W, H), faces: sheet(handCardHalf(faces, W, H), W >> 1, H >> 1) };
  out.map.colorSpace = THREE.SRGBColorSpace;
  return out;
}

// A sheet at half its size, each texel the mean of the four under it.
function handCardHalf(from, width, height) {
  const w = width >> 1, h = height >> 1, to = new Uint8Array(w * h * 4), row = width * 4;
  for (let y = 0, o = 0; y < h; y++) {
    for (let i = y * 2 * row, x = 0; x < w; x++, i += 4) {
      for (let k = 0; k < 4; k++, i++, o++) to[o] = (from[i] + from[i + 4] + from[i + row] + from[i + row + 4] + 2) >> 2;
    }
  }
  return to;
}

// The card for one kind of plant as it is drawn now, or null: cards off, or
// no picture could be taken. `b` is 15j's bucket. The picture is the kind's
// first variant's, unless its model says each is a plant of its own, as where
// they are its sexes: `card: { each: true }`.
function handCardsFor(b, leafCol) {
  if (!HAND_CARD.on) return null;
  const soft = _hdCardSoft(), own = b.model.card || {}, v = own.each ? b.v : 0;
  const key = [b.model.key, b.stage, v, b.mh.toFixed(2), b.mw.toFixed(2), b.surf, leafCol.getHexString(),
               soft ? 'soft' : 'dots'].join('|');
  let c = _HAND_CARDS.get(key);
  if (!c) {
    const whole = handGeometry(b.model, b.stage, v, 2, b.mh, b.mw), shape = _hdCardShape(whole, b.mh);
    if (!shape) return null;
    // A picture's side: fine enough for the longer of its two spans, in metres.
    const { R, spans } = shape, sizes = HAND_CARD.tile;
    const across = Math.max(2 * R, spans[0][1] - spans[0][0]) * b.mh, texel = own.texel || HAND_CARD.texel;
    const px = sizes.find((n) => across / n <= texel) || sizes[sizes.length - 1], views = _hdCardViews(px, shape.low);
    for (const view of views) {
      const span = view.up > 1.5 ? [-R, R] : spans[view.side === px ? 0 : 1];
      view.at = 0; view.box = [-R, R, span[0], span[1]];
    }
    const pic = _hdCardPicture(whole, b.surf, leafCol, views, _HD_GRID.cols * px, _HD_GRID.rows * px, true, b.model);
    if (!pic) return null;
    // Four bytes a texel, a third more for the smaller copies, a quarter of it all again for `faces`.
    c = { geo: _hdCardGeometry(shape), mat: _hdCardMaterial(pic, soft, shape, px, b.surf), pic: pic, px: px, key: key,
          shape: shape, soft: soft, mb: _HD_GRID.cols * _HD_GRID.rows * px * px * 4 * (4 / 3) * 1.25 / 1e6 };
    _HAND_CARDS.set(key, c);
  }
  c.used = ++_hdCardUsed;
  return c;
}

// Which sheets go when a scene has been built: none it is drawn with (used
// since `built`, the count at the end of the last), and of the others the
// longest unused, until the rest are under `keep` megabytes.
function handCardsOver(all, built, keep) {
  let mb = 0;
  return all.filter((c) => c.used <= built).sort((a, b) => b.used - a.used).filter((c) => (mb += c.mb) > keep);
}
// At the end of a build (15j-byhand.js buildHandLayer).
function handCardsTrim() {
  for (const c of handCardsOver([..._HAND_CARDS.values()], _hdCardBuilt, HAND_CARD.keep)) {
    c.geo.dispose(); c.mat.dispose(); c.pic.map.dispose(); c.pic.faces.dispose();
    _HAND_CARDS.delete(c.key);
  }
  _hdCardBuilt = _hdCardUsed;
}

// For a probe: each sheet's picture side, the share of it that is covered, and
// how its card is bent and where the flat one lies (in the plant's heights).
function handCardsNow() {
  const out = [];
  for (const c of _HAND_CARDS.values()) {
    const d = c.pic.map.image.data;
    let n = 0;
    for (let i = 3; i < d.length; i += 4) n += d[i];
    out.push({ key: c.key, side: c.px, cover: n / 255 / (d.length / 4), soft: !!c.soft,
               top: c.shape.top, over: c.shape.over / _HD_DEG, bends: c.shape.bends, mb: c.mb });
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
  window.handCardsTrim = handCardsTrim;
  window.handCardsTurn = handCardsTurn;
  window.handCardsNow = handCardsNow;
}
if (typeof module !== 'undefined') module.exports = { HAND_CARD, handCardHalf, handCardBends, handCardsOver, handCardView, handCardsTurn };
