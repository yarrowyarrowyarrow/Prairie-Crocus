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
// and the sun gets less of the sun.
//
// **And it stands in the shade of what is round it from its foot up** (V5.35,
// F577; _hdCardSunlit). At each corner of each row the sun's shadow is looked
// up at eight places about there, and the row gets the share of the sun that
// reaches them: in the evening a bed's tops are lit and its feet are dark, as
// whole plants' are. Until then it was read once a plant, at its top, for a
// card shaded point by point takes the shadow of its own light plant as dark
// streaks: and with the sun 8 degrees up every plant past five metres was one
// bright tone from foot to tip. A mean of eight has no streaks.
//
// A sheet is taken once for a kind, stage, size and leaf colour, of the kind's
// first variant: the variants differ by a stem or two, which a distance does
// not show. Where they are a plant's sexes each has its own: `card: { each }`.
//
// **And it goes with the wind** (V5.44, F367): each corner of a card is bent, where
// it stands, as far as the plant's own stems and leaves are there (01b-surface.js
// _windBends), so a plant one comes near to neither starts nor stops. Until then
// every plant past five metres stood still.
//
// What a card cannot do: turn smoothly. Close to, it would read as a card, which
// is why the whole plant is what is drawn close to.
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
  low: 0.65,                // but a plant no taller than this (metres) is looked down on by whoever stands near it: from
                            // three metres and nearer its high pictures are what they see, past the few that are drawn
                            // whole, so those are as large as its low ones (V5.32: half as fine, a mat was a blur there)
  texel: 0.0028,            // metres a texel of a low picture covers, where the largest picture allows: at three
                            // metres a screen 1,080 pixels tall shows 2.9 mm a pixel, and a picture much
                            // coarser than the screen is a blur (0.005 until V4.56, 0.0035 until V4.61: a
                            // tall plant's pictures from higher up are half as fine, and seen from farther). A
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
  sky: 0.05,                // the whiteness a leaf takes from the sky (V4.84: 01c-leaves.js LEAF_SKIN, over all the ways its leaves face)
  shade: { reach: 0.14, side: 0.16, sun: 0.4, sky: 0.6 }, // a plant shades itself: how far toward the light it is
                            // looked for and over how wide a square, in shares of a picture's side, and how much of
                            // the sun's light and of the sky's it keeps off where there is nothing but plant
  sunlit: { reads: 8, deep: 0.15, off: 0.03 }, // how many places the sun's shadow is looked up at about a corner of the
                            // card, how far before it and behind it (shares of the plant's half width), and how many
                            // metres toward the sun from there, or every leaf would lie in the shade of itself
  gleam: [0.25, 0.9],       // how much rougher than its own skin a far leaf mirrors the sun, and how rough what is no leaf is:
                            // three.js spreads the gleam of whatever turns its face within a pixel, a whole leaf's by
                            // 0.22 from five metres and 0.30 from eight, a petal's and a stem's, 0.5 of their own, by 0.56
  under: 0.25,              // a picture looked at from lower than it was taken shows more of the plant's lit tops than
                            // there are to see: it is darker by so much for each unit between the sines of the two
  keep: 96,                 // megabytes of the graphics card's memory for sheets the standing scene is not drawn with:
                            // a year looked through leaves one a kind for each month that changes it (a sheet is 1
                            // to 16 MB; before V4.61 forty-eight of any size were kept, the scene's own among them)
};
const _HD_DEG = Math.PI / 180;
const _HAND_CARDS = new Map();          // key -> {geo, mat, pic: {map, faces}, shape, mb, used}
const HAND_CLOCK = { value: 0 };         // seconds, by the loop's clock (15j-byhand.js: stepHandModels)

// Whether a picture's cover can be drawn as a share of a pixel: the canvas
// keeps several samples a pixel (it asks for them: 01-core.js), and the share
// of them a card covers is then its picture's alpha. A blade thinner than a
// texel is a faint line that way. Where it keeps one, a pixel is drawn or not
// by a screen of dots, as often as its cover says. (Cut out at a share of its
// cover, which was the way until V4.61, such a blade is a blob or nothing:
// V4.55's fescue from three metres was a bowl of blotches.)
// (Asked of a canvas once: an answer from the graphics card is waited for.)
let _hdSamples = null;                   // {gl, many}
function _hdCardSoft() {
  if (HAND_CARD.soft !== null) return !!HAND_CARD.soft;
  try {
    const gl = renderer.getContext();
    if (!_hdSamples || _hdSamples.gl !== gl) _hdSamples = { gl: gl, many: gl.getParameter(gl.SAMPLES) > 1 };
    return _hdSamples.many;
  } catch (e) {
    return false;
  }
}

// Where each picture is on its sheet, in shares of it. The low ring is two
// rows of four, and under them one row half as high holds the high ring and
// the view from above: four pictures wide by two and a half. Of a low plant
// (`fine`) those are as large as the rest, and the sheet is four by four.
const _HD_GRID = { cols: 4, rows: 2.5, fine: 4 };
function _hdCardViews(px, lowUp, fine) {
  const [low, high, top] = HAND_CARD.rings, side = fine ? px : px * high.size, n = _HD_GRID.cols * px / side, out = [];
  const at = (k) => ({ x: (k % n) * side, y: 2 * px + Math.floor(k / n) * side, side: side });
  for (let k = 0; k < low.n; k++) out.push({ az: k * 2 * Math.PI / low.n, up: lowUp, x: (k % 4) * px, y: Math.floor(k / 4) * px, side: px });
  for (let k = 0; k < high.n; k++) out.push({ az: k * 2 * Math.PI / high.n, up: high.up * _HD_DEG, ...at(k) });
  out.push({ az: 0, up: top.up * _HD_DEG, ...at(high.n) });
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
// Last, how much of the sun reaches that corner: of some places spread evenly
// over its share of the card, and a little before and behind it, those that no
// shadow lies on. (The shares of a turn are the golden ones of three numbers
// at once, so that few places are spread as evenly as few can be.)
function _hdCardVertex() {
  const C = HAND_CARD, f = (v) => Number(v).toFixed(5), [low, high] = C.rings, L = C.sunlit;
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
    vHdA = hdPicture( 15.0, 1.0 ); vHdB = vec4( 0.0 ); vHdFlat = 1.0; vHdLow = 1.0;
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
    float hdUp = hdTo.y / hdTall;
    vHdLow = mix( clamp( 1.0 + ${f(C.under)} * ( hdUp / max( length( vec2( hdAway, hdUp ) ), 0.0001 ) - hdS0 ), 0.7, 1.2 ), 1.0, hdHigh );
  }
  vHdSky = ${HAND_CROWD_SKY('transformed.y')}; vHdSun = 1.0;
  // Whichever does not show at all is not drawn.
  if ( uv.y > 1.5 ? vHdOver <= 0.0 : vHdOver >= 1.0 ) transformed = vec3( 0.0 );
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
  else if ( aGone < 0.5 ) {
    vec3 hdSun = - normalize( vec3( directionalShadowMatrix[ 0 ][ 0 ].z, directionalShadowMatrix[ 0 ][ 1 ].z, directionalShadowMatrix[ 0 ][ 2 ].z ) );
    vHdSun = 0.0;
    for ( int k = 0; k < ${L.reads}; k ++ ) {
      vec3 g = fract( 0.5 + float( k ) * vec3( 0.8191725, 0.6710436, 0.5497005 ) ), at = transformed;
      if ( uv.y > 1.5 ) at.xz *= g.xy;
      else {
        at.xz = mix( hdFront * dot( at.xz, hdFront ), at.xz, g.x ) + hdFront * ( 2.0 * g.z - 1.0 ) * ${f(L.deep)} * hdR;
        at.y = max( 0.01, at.y + ( g.y - 0.5 ) / ${f(C.bends - 1)} );
      }
      vHdSun += hdSunlit( at, hdSun );
    }
    vHdSun = mix( 1.0, vHdSun / ${f(L.reads)}, directionalLightShadows[ 0 ].shadowIntensity );
  }
#endif
  {                             // and the wind has it over, picture, sun and all, as far as the plant itself
${_windBends('transformed', 'transformed').join('\n')}
  transformed += windBy;
  }
#endif
  transformed *= 1.0 - aGone;`;
}

// Whether the sun reaches a place, in the plant's own measure: what the whole
// plants' own shader asks of the same map, for one point and with no blur.
function _hdCardSunlit() {
  return `
#include <packing>
#if defined( USE_SHADOWMAP ) && defined( USE_INSTANCING ) && NUM_DIR_LIGHT_SHADOWS > 0
uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
float hdSunlit( vec3 at, vec3 sun ) {
  vec4 c = directionalShadowMatrix[ 0 ] * vec4( ( modelMatrix * instanceMatrix * vec4( at, 1.0 ) ).xyz + ${HAND_CARD.sunlit.off.toFixed(4)} * sun, 1.0 );
  if ( min( c.x, c.y ) < 0.0 || max( max( c.x, c.y ), c.z ) > 1.0 ) return 1.0;        // past the map's edge nothing is known to shade it
  return step( c.z + directionalLightShadows[ 0 ].shadowBias, unpackRGBAToDepth( textureLod( directionalShadowMap[ 0 ], c.xy, 0.0 ) ) );
}
#endif`;
}

// The card's material: the picture each plant shows, drawn by its cover
// (`soft`), or cut out by it. `shape` is _hdCardShape's.
function _hdCardMaterial(pic, soft, shape, px, surf, fine, wind) {
  const mat = new THREE.MeshLambertMaterial({ map: pic.map, alphaToCoverage: soft });
  const f = (v) => Number(v).toFixed(4), C = HAND_CARD, E = C.edge, c1 = C.rings[1].up * _HD_DEG;
  const box = new THREE.Vector3(shape.R, shape.top, shape.over), span = new THREE.Vector4(...shape.spans[0], ...shape.spans[1]);
  const low = new THREE.Vector2(Math.cos(shape.low), Math.sin(shape.low)), sheet = new THREE.Vector2(1 / _HD_GRID[fine ? 'fine' : 'rows'], fine ? 1 : C.rings[1].size);
  const bend = shape.bends[0].map((b, i) => new THREE.Vector2(b, shape.bends[1][i]));
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uHdBox = { value: box }; shader.uniforms.uHdSpan = { value: span }; shader.uniforms.uHdClear = { value: 2 / px };
    shader.uniforms.uHdLow = { value: low }; shader.uniforms.uHdBend = { value: bend }; shader.uniforms.uHdFaces = { value: pic.faces };
    shader.uniforms.uHdSheet = { value: sheet };
    shader.uniforms.uHdNow = HAND_CLOCK;
    windHands(shader, windGives(wind || HAND_WIND), true);                // 01b-surface.js
    shader.vertexShader = `${WIND_PARS}attribute float aGone;
attribute vec2 aCrowd;            // how much of the sky its neighbours keep off its foot, and off its top (15ib-handdepth.js)
attribute vec3 aView;             // the picture it showed, the one it shows, and since when (seconds)
uniform float uHdNow;
uniform vec3 uHdBox;              // half its width, the flat card's height, and how far overhead that takes over
uniform vec4 uHdSpan;             // the lowest and the highest row of the low ring's pictures, and of the high one's
uniform vec2 uHdLow;              // the low ring's cosine and sine
uniform vec2 uHdSheet;            // a low picture's share of the sheet's height, and how large a high one is beside it
uniform vec2 uHdBend[ ${C.bends} ];        // how far back each row stands, for the low ring's pictures and for the high one's
varying vec4 vHdAt, vHdA, vHdB;   // its place in a low picture and a high one; the picture it showed and the one it shows
varying vec2 vHdFront;            // level, toward the eye: which way the card faces in the world
varying float vHdOver, vHdFlat;   // how far the view from above has taken over; this is the flat card
varying float vHdSky, vHdSun, vHdLow; // what sky is left it, what sun, and both by how low it is looked at from
// Picture \`k\`: where it is on the sheet, how large (less than none: a high one), and how much of it shows.
vec4 hdPicture( float k, float share ) {
  if ( k < ${f(C.rings[0].n - 0.5)} ) return vec4( mod( k, 4.0 ) * 0.25, floor( ( k + 0.5 ) / 4.0 ) * uHdSheet.x, 1.0, share );
  float n = k - ${f(C.rings[0].n)}, wide = 4.0 / uHdSheet.y;
  return vec4( mod( n, wide ) / wide, ( 2.0 + floor( ( n + 0.5 ) / wide ) * uHdSheet.y ) * uHdSheet.x, - uHdSheet.y, share );
}
` + shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>' + _hdCardVertex())
      .replace('#include <shadowmap_pars_vertex>', '#include <shadowmap_pars_vertex>' + _hdCardSunlit());
    handCardLit(shader, surf);
    // (After `map`'s own line, which the pictures are read from.)
    shader.fragmentShader = shader.fragmentShader.replace('#include <map_pars_fragment>', `#include <map_pars_fragment>${HAND_PASS}
varying vec4 vHdAt, vHdA, vHdB;
varying vec2 vHdFront;
varying float vHdOver, vHdFlat, vHdSky, vHdSun, vHdLow;
uniform float uHdClear;
uniform vec2 uHdLow, uHdSheet;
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
  vec2 size = vec2( 0.25, uHdSheet.x ) * side, p = tile + at * size;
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
  if ( v.z > 0.0 ) hdTap( vHdAt.xy, v.xy, v.z, dx.xy, dy.xy, uHdLow, v.w );
  else hdTap( vHdAt.zw, v.xy, - v.z, dx.zw, dy.zw, vec2( ${f(Math.cos(c1))}, ${f(Math.sin(c1))} ), v.w );
}`).replace('#include <map_fragment>', `
  vec4 hdDx = dFdx( vHdAt ), hdDy = dFdy( vHdAt );
  vec3 hdRight = vec3( vHdFront.y, 0.0, - vHdFront.x ), hdToward = vec3( vHdFront.x, 0.0, vHdFront.y );
#if NUM_DIR_LIGHTS > 0
  vec3 hdSunW = inverseTransformDirection( directionalLights[ 0 ].direction, viewMatrix );
  hdSunAt = vec3( dot( hdSunW, hdRight ), hdSunW.y, dot( hdSunW, hdToward ) );
#endif
  if ( vHdFlat > 0.5 ) {
    hdTap( vHdAt.xy, vHdA.xy, uHdSheet.y, hdDx.xy, hdDy.xy, vec2( 0.0, 1.0 ), 1.0 );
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
  hdReach = vHdLow * ( 1.0 - vec2( ${f(C.shade.sun)}, ${f(C.shade.sky)} ) * hdKept ) * vec2( vHdSun * mix( 1.0, hdLeft, ${f(BAKE_ON_SUN)} ), hdLeft );`);
  };
  mat.customProgramCacheKey = () => 'hand-card' + (soft ? '-soft' : '') + JSON.stringify([C.rings, E, C.sharp, C.fade, C.bends, C.dots, C.through, C.room, C.shade, C.sunlit, C.gleam, C.under]);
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
  shader.uniforms.uHdSkin = { value: new THREE.Vector4(S.sun[0], S.sun[1], C.sky * S.sky / LEAF_SKIN.matte.sky, Math.pow(Math.min(1, S.rough + C.gleam[0]), 4)) };
  const leafy = 'vec3( ' + LEAF_THROUGH.map((v) => f(v * LEAF_TRANSLUCENCY.herbLeaf)).join(', ') + ' )';
  shader.fragmentShader = `uniform sampler2D uHdFaces;
uniform vec4 uHdSkin;              // its leaves' gleam in the sun, how tight it is, the sky's light on them, and how rough they are from here (LEAF_SKIN)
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
// The gleam of a spread of leaves about \`n\` (\`m\`, how long their mean is): what one of them would show at \`h\`, half way
// from the sun to the eye, \`k\` how tight that is, over all the ways they face. So a far plant in low sun is flecked
// with light as a whole one is (V5.35), and takes it where the few that face that way are. Only a leaf with the sun
// (\`l\`) and the eye (\`v\`) on one side of it has any: with the sun eight degrees up before the eye, one that lies
// within eight degrees of level. Counted without that, a bed looked at against the evening sun was straw-coloured.
float hdGleam( vec3 n, float m, vec3 h, float k, vec3 l, vec3 v ) {
  float w = max( 0.02, m * ( 3.0 - m * m ) / max( 1.0 - m * m, 0.02 ) );
  vec3 to = n * w + h * k;           // about which way those face that would gleam, and, by its length, how closely
  float L = max( length( to ), 0.01 ), t = 0.85 / sqrt( L );
  return w / ( 1.0 - exp( - 2.0 * w ) ) * exp( L - w - k ) / L * max( 0.0, 0.5 * ( tanh( t * dot( to, l ) ) + tanh( t * dot( to, v ) ) ) );
}
void RE_Direct_Card( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal,
    const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material,
    inout ReflectedLight reflectedLight ) {
  float c = dot( geometryNormal, directLight.direction ), m = min( 1.0, length( geometryNormal ) ), on = hdSunOn( c, m );
  vec3 h = directLight.direction + geometryViewDir, n = geometryNormal / max( m, 0.001 );
  float lh = max( 0.05, 0.5 * length( h ) ), leafy = hdLeaf( material.diffuseColor ), a2 = mix( ${f(Math.pow(C.gleam[1], 4))}, uHdSkin.w, leafy );
  vec3 l = directLight.direction, v = geometryViewDir;
  h = normalize( h );
  // The light on them and through them; what their skin mirrors, by the law a whole plant's material goes by, its
  // roughness a leaf's or a petal's; and what goes pale between the sun and the eye (LEAF_SKIN).
  reflectedLight.directDiffuse += directLight.color * hdReach.x
    * ( ( on + hdThrough( material.diffuseColor ) * hdSunOn( - c, m ) ) * BRDF_Lambert( material.diffuseColor )
      + lh * ( RECIPROCAL_PI / a2 * 0.25 / ( lh * sqrt( lh * lh * ( 1.0 - a2 ) + a2 ) ) * ( 0.04 + 0.96 * exp2( ( - 5.55473 * lh - 6.98316 ) * lh ) ) * hdGleam( n, m, h, 2.0 / a2, l, v )
        + leafy * uHdSkin.x * hdGleam( n, m, h, uHdSkin.y, l, v ) ) );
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
  const outs = all.map(([p]) => new Float64Array(p.length / 3));           // how far each point is from the plant's middle
  all.forEach(([p], q) => {
    const far = outs[q];
    for (let i = 0, v = 0; i < p.length; i += 3, v++) {
      const x = p[i], z = p[i + 2], rr = x * x + z * z, y = p[i + 1];
      if (rr > R) R = rr;
      if (y > y1) y1 = y;
      far[v] = Math.sqrt(rr);
    }
  });
  R = Math.sqrt(R) * 1.04;
  if (!(R > 0) || !(y1 > 0)) return null;
  for (const [p] of all) {
    for (let i = 0; i < p.length; i += 3) {
      const a = (p[i] / R + 1) / 2 * N | 0, b = (p[i + 2] / R + 1) / 2 * N | 0, at = (a < N ? a : N - 1) * N + (b < N ? b : N - 1), y = p[i + 1];
      if (y > high[at]) high[at] = y;
    }
  }
  let sum = 0, n = 0;
  for (const y of high) if (y >= 0) { sum += y; n++; }
  const low = Math.max(C.rings[0].up[0] * _HD_DEG, Math.min(C.rings[0].up[1] * _HD_DEG, Math.atan((1.65 - 0.5 * y1 * mh) / C.eye)));
  const spans = [], bends = [], high1 = C.rings[1].up * _HD_DEG;
  for (const [up, from, to] of [[low, 0, C.swap[1] * _HD_DEG], [high1, C.swap[0] * _HD_DEG, 65 * _HD_DEG]]) {
    const c = Math.cos(up), s = Math.sin(up);
    let v0 = -0.01, v1 = 0.01;
    all.forEach(([p], q) => {
      const far = outs[q];
      for (let i = 1, k = 0; i < p.length; i += 3, k++) {
        const y = p[i], v = y > 0 ? y * c : 0, r = far[k] * s, a = v - r, b = v + r;
        if (a < v0) v0 = a;
        if (b > v1) v1 = b;
      }
    });
    // (Under the foot of a tall thin plant that margin, seen nearly level, is a
    // long way in front of it: 1.67 of its radius, the great bulrush's. V4.91.)
    const clear = 0.02 * (v1 - v0);
    spans.push([v0 -= Math.min(clear, 0.55 * R * s), v1 += clear]);
    bends.push(handCardBends(all, c, s, v0, v1, C.bends, [0.8 * Math.cos(from) / Math.sin(up - from), 0.8 * Math.cos(to) / Math.sin(to - up)], C.rise));
  }
  return { mh: mh, R: R, y1: y1, top: n ? sum / n : 0.5 * y1, low: low, spans: spans, bends: bends,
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
  const sum = new Float64Array(n), way = new Float64Array(n), step = (v1 - v0) / (n - 1), FX = new Float64Array(8), FZ = new Float64Array(8);
  for (let k = 0; k < 8; k++) { FX[k] = Math.sin(k * Math.PI / 4); FZ[k] = Math.cos(k * Math.PI / 4); }
  const end = n - 1.001;
  for (const [p, f] of all) {
    for (let i = 0, m = f.length - 2; i < m; i += 9) {          // one piece in three is plenty to go by
      const A = f[i] * 3, B = f[i + 1] * 3, D = f[i + 2] * 3, Ax = p[A], Ay = p[A + 1], Az = p[A + 2], Bx = p[B], By = p[B + 1], Bz = p[B + 2], Dx = p[D], Dy = p[D + 1], Dz = p[D + 2];
      const ax = Bx - Ax, ay = By - Ay, az = Bz - Az, bx = Dx - Ax, by = Dy - Ay, bz = Dz - Az;
      const nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
      const x = (Ax + Bx + Dx) / 3, y = (Ay + By + Dy) / 3, z = (Az + Bz + Dz) / 3, high = y > 0 ? y * c : 0, up = ny * s;
      for (let k = 0; k < 8; k++) {
        const fx = FX[k], fz = FZ[k], back = -(x * fx + z * fz), lit = (nx * fx + nz * fz) * c + up, seen = lit < 0 ? -lit : lit;
        let at = (high + back * s - v0) / step;
        at = at > 0 ? (at < end ? at : end) : 0;
        const j = at | 0, w = at - j, here = seen * (1 - w), next = seen * w;
        sum[j] += here; way[j] += here * back; sum[j + 1] += next; way[j + 1] += next * back;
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
// (Kept by the material and not by its program's name: many share one program, and differ in the numbers they hand it.)
const _HD_PHOTO = new Map(), _hdFloor = { value: 0 }, _hdLeafy = { value: 1 };
function _hdPhotoMaterial(kind, surf, how) {
  const own = handMaterial(kind, surf, false, how), had = _HD_PHOTO.get(own);
  if (had) return had;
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
  mat.customProgramCacheKey = () => own.customProgramCacheKey() + '|photo';
  _HD_PHOTO.set(own, mat);
  return mat;
}

// Photograph the whole model onto sheets `W` by `H` texels (15ic-photograph.js says
// what a view is). `how`: a model's own word on its leaves (handMaterial).
function _hdCardPicture(whole, surf, leafCol, views, W, H, floor, how, aniso) {
  if (typeof renderer === 'undefined' || !renderer) return null;
  const meshes = [], one = new THREE.Matrix4(), white = new THREE.Color(1, 1, 1);
  for (const part of HAND_PARTS) {
    if (!whole[part]) continue;
    const mesh = new THREE.InstancedMesh(whole[part], _hdPhotoMaterial(part, surf, how), 1);
    mesh.renderOrder = handOrder(part);
    mesh.setMatrixAt(0, one);
    mesh.setColorAt(0, part === 'leaf' ? leafCol : white);
    meshes.push(mesh);
  }
  return handPhotograph(meshes, views, W, H, floor, aniso);
}

// The card for one kind of plant as it is drawn now, or null: cards off, or
// no picture could be taken. `b` is 15j's bucket. The picture is the kind's
// first variant's, unless its model says each is a plant of its own, as where
// they are its sexes: `card: { each: true }`.
function handCardVariant(b) { return b.model.card && b.model.card.each ? b.v : 0; }
function handCardKey(b, leafCol) {
  return [b.model.key, b.stage, handCardVariant(b), b.mh.toFixed(2), b.mw.toFixed(2), b.surf, leafCol.getHexString(),
          _hdCardSoft() ? 'soft' : 'dots'].join('|');
}
function handCardsFor(b, leafCol) {
  if (!HAND_CARD.on) return null;
  const soft = _hdCardSoft(), own = b.model.card || {}, v = handCardVariant(b), key = handCardKey(b, leafCol);
  let c = _HAND_CARDS.get(key);
  if (!c) {
    // (`shape`, where a thread worked it out with the plant, and for this height: 28g-ahead.js.)
    const whole = handGeometry(b.model, b.stage, v, 2, b.mh, b.mw), shape = whole.shape && whole.shape.mh === b.mh ? whole.shape : _hdCardShape(whole, b.mh);
    if (!shape) return null;
    // A picture's side: fine enough for the longer of its two spans, in metres.
    const { R, spans } = shape, sizes = HAND_CARD.tile;
    const across = Math.max(2 * R, spans[0][1] - spans[0][0]) * b.mh, texel = own.texel || HAND_CARD.texel;
    const px = sizes.find((n) => across / n <= texel) || sizes[sizes.length - 1], fine = b.mh <= HAND_CARD.low, rows = _HD_GRID[fine ? 'fine' : 'rows'];
    const views = _hdCardViews(px, shape.low, fine);
    for (const view of views) {
      const span = view.up > 1.5 ? [-R, R] : spans[view.up === shape.low ? 0 : 1];
      view.at = 0; view.box = [-R, R, span[0], span[1]];
    }
    const pic = _hdCardPicture(whole, b.surf, leafCol, views, _HD_GRID.cols * px, rows * px, true, b.model);
    if (!pic) return null;
    handGeoSeen(whole);
    // Four bytes a texel, a third more for the smaller copies, a quarter of it all again for `faces`.
    c = { geo: _hdCardGeometry(shape), mat: _hdCardMaterial(pic, soft, shape, px, b.surf, fine, b.model.wind), pic: pic, px: px, key: key,
          shape: shape, soft: soft, mb: _HD_GRID.cols * rows * px * px * 4 * (4 / 3) * 1.25 / 1e6 };
    _HAND_CARDS.set(key, c);
  }
  return handAsked(c);                                           // 15id-handgeo.js
}

// The card of the plants of `b`, a bucket of `H` (15j-byhand.js), whose light plants stand: each has its picture where that
// one is, as tall, as wide and turned the same. From then on the light one is only its shadow and the handle (castsOnly,
// 01f-still.js), but for those of `H.shown`, which are drawn whole and show neither.
function handCardOn(H, b, c) {
  const n = b.count, geo = _hdOwn(c.geo, n, 0, b.crowd), card = b.card = new THREE.InstancedMesh(geo, c.mat, n);
  card.castShadow = card.receiveShadow = false;                          // (which shade it stands in, its own shader asks: _hdCardSunlit)
  Object.assign(card.userData, b.ref.userData, { part: 'hand_card' });      // (whose each is: so the year slider grows it and a click finds it)
  b.over = c.shape.over;
  card.instanceMatrix.array.set(b.ref.instanceMatrix.array);
  for (let i = 0; i < n; i++) card.setColorAt(i, H.items[b.from + i].pigCol);
  _hdDrawnBy(H, b);
  for (const part of HAND_PARTS) if (b.far[part]) castsOnly(b.far[part]);
  handCardsTurn([b], camera.position, 0, true);
  if (typeof brushToo === 'function') brushToo(card, b.ref);             // 20c-brush.js: it leans with it
  H.group.add(card);
  const all = H.group.children, last = HAND_PARTS.map((part) => b.far[part]).filter(Boolean).pop();
  all.splice(all.indexOf(last) + 1, 0, all.pop());                       // (after its light plants, whenever it comes)
  return card;
}
function handCardOff(H, b) {
  const card = b.card, own = card.geometry;
  b.card = null;
  H.group.remove(card);
  if (b.crowd) own.deleteAttribute('aCrowd');                            // (the light plants')
  card.dispose(); own.dispose();
  _hdDrawnBy(H, b);
  for (const part of HAND_PARTS) if (b.far[part]) { delete b.far[part].onAfterRender; b.far[part].layers.set(0); }
}
// Which of its plants the light ones of `b` leave to its card, and either to the whole ones.
function _hdDrawnBy(H, b) {
  const all = HAND_PARTS.map((part) => b.far[part]).concat(b.card).filter(Boolean);
  for (const mesh of all) { const gone = mesh.geometry.attributes.aGone; gone.array.fill(b.card && mesh !== b.card ? 1 : 0); gone.needsUpdate = true; }
  for (const i of H.shown) if (H.items[i].b === b) for (const mesh of all) mesh.geometry.attributes.aGone.setX(H.items[i].i, 1);
}

// At the end of a build (15j-byhand.js buildHandLayer), and of looking ahead: 15id-handgeo.js handGoing.
function handCardsTrim(dear) {
  for (const c of handGoing([..._HAND_CARDS.values()], HAND_CARD.keep, dear)) {
    c.geo.dispose(); c.mat.dispose(); c.pic.map.dispose(); c.pic.faces.dispose();
    _HAND_CARDS.delete(c.key);
  }
}

// For a probe: each sheet's picture side, the share of it that is covered, and
// how its card is bent and where the flat one lies (in the plant's heights). Not
// of those in `read`, a set of keys.
function handCardsNow(read) {
  const out = [];
  for (const c of _HAND_CARDS.values()) {
    if (read && read.has(c.key)) continue;
    const d = handPhotoPixels(c.pic.map);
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
if (typeof module !== 'undefined') module.exports = { HAND_CARD, handCardBends, handCardView, handCardsTurn };
