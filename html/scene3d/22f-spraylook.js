// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── A leafy branch end photographed, and worn by a crown's cards (V4.64) ────
//
// 22d-woodysprays.js builds a branch end; this takes its picture and puts it on
// the cards. Two sheets, four branch ends on each (SPRIG_HANGS):
//
//   map     its colour, as it would be with no light on it but what its own
//           leaves keep off it, times how covered a texel is; and the cover
//   faces   which way what is there faces, times the cover; and how much of it
//           is leaf and not twig
//
// A plant's own colour this month (its health, how faint it is drawn) is laid
// on as a share of the colour the picture was taken in, and on the leaves only.
//
// **The light is worked out for each leaf of a card, not for the card.** A card
// is one flat piece; lit as one, a crown is a pile of shingles, each evenly
// bright. Here the sun falls on a texel by which way that leaf lies; comes
// through it, yellower, from behind; and glints on it, and the sky with it, by
// how much of a shine the species has. Far off, where a pixel holds several
// leaves, what the sheet's smaller copies hold is their mean, and the light is
// worked out for the spread of leaves about it (15ia-handcards.js hdSunOn).
//
// **From behind** a card shows the other sides of the same leaves.
//
// **Far off, each card is in a pixel or it is not, by a chance of its own**
// (`spChance`). Where a pixel is as wide as a leaf a card covers a share of
// it, and cards that each write that share cover the same samples of it: ten
// deep, they covered no more than one, and a birch across a yard was half
// gone. `SPRIG.many` is where that begins; close to, an edge is a soft edge.
//
// **Bare twigs are blended** (`SP_HAZE`), at every distance. They cover a tenth
// of what they are drawn across, and in a pixel or not they were pepper. Drawn
// after all that is solid, the wood among it (`SPRIG_BARE_ORDER`), and writing
// no depth, each lays its share over what is behind it: a haze that does not
// shimmer. Leaves cannot be: which is in front matters there.
//
// A picture is taken once for a species' branch end in each state of the year
// that looks different (sprigSeason): out in leaf, coming into it, turning, and
// bare, when what is on a card is the twigs and their buds.

const SPRIG_BARE_ORDER = 52;            // one over the wood's (02f-bark.js WOOD_ORDER)
const SPRIG_CAST = 0.5;                 // the cover from which a leaf casts a shadow
const SPRIG_LETS = 0.9;                 // how much light a leaf's shadow lets by, for each part its leaf lets through (its row's `through`),
const SPRIG_LETS_FROM = [1.5, 3];       // in a crown from the first height to the second, metres (_spDepth): a low shrub's shade is thin enough
const _SPRIG_LOOKS = new Map();         // key -> {key, map, faces, depth, mats, mb, used, built}

// What a plant's leaves are this month: {state, key, ref: the colour its
// leaves are on the mean, from and to: what they turn between, turn: how far,
// size and shut: how far out they are}. `early`: how far out this species'
// already are in the month it comes into leaf; `late`: it flowers before them,
// and its crown is bare twigs still in that month (22c-leafrows.js).
function sprigSeason(p, month, early, late) {
  const s = p.season, plain = Object.create(p);
  plain.health = 1; plain.opacity = 1;
  const look = leafless(p, month) || (late && s && s.look === 'young') ? 'bare' : (s && s.look) || 'green', c = seasonColor(plain, month);
  const t = Math.round(4 * (s && s.t != null ? s.t : 1)) / 4, hex = c.getHexString();
  if (look === 'bare') return { state: 'bare', key: 'bare', ref: c };
  const from = new THREE.Color(p.color || '#66bb6a');           // the plant's plain green
  if (look === 'young') {
    const g = Math.max(t, early || 0);
    springOf(from, p);                                         // 01d-season.js
    return { state: 'young', key: 'young' + g + hex, ref: c, from: from, grown: g, size: 0.4 + 0.5 * g, shut: 0.75 * (1 - g) + 0.12 };
  }
  if (look === 'turning') {
    return { state: 'turn', key: 'turn' + t + hex, ref: c, from: from,
             to: new THREE.Color(fallOf(p)[0]), turn: fallOf(p)[1] * t };                         // 01d-season.js
  }
  return { state: 'leaf', key: 'leaf' + hex, ref: c, from: from };
}

// What a leaf's recorded green is multiplied by in its picture (linear light).
// The catalogue's greens spread wider than leaves do, the purest are the furthest
// off, and the light and the tone curve here take the blue out of any of them. A
// species whose photographs were measured has its own (LEAF_TINTS, 22c-leafrows.js);
// for the rest this is the line through thirty-five of those, which it follows
// closely (0.86 for the red, 0.80 for the blue). Until V4.79 it corrected a third as
// much blue, and an unmeasured currant looked like plastic.
function sprigTint(row, c) {
  if (row.tint) return row.tint;
  const held = (v, lo, hi) => Math.min(hi, Math.max(lo, v)), g = Math.max(c.g, 1e-3);
  return [held(Math.pow(g / Math.max(c.r, 1e-3) / 1.7, 0.6), 0.9, 1.7), 1, held(Math.pow(g / Math.max(c.b, 1e-3) / 2.36, 0.6), 0.9, 2.1)];
}
// The colour its blades are photographed in, in the state `S`. A leaf just
// open is partly spring's own green already (01d-season.js), which nothing is
// taken from.
function sprigGreen(row, S) {
  const f = S.from, k = sprigTint(row, f).map((v, i) => v * (S.cold ? row.winter[i] : 1)), part = S.state === 'young' ? 0.74 : 1, c = S.state === 'turn' ? f : S.ref;
  return [c.r + part * f.r * (k[0] - 1), c.g + part * f.g * (k[1] - 1), c.b + part * f.b * (k[2] - 1)];
}

// What the ground is doing while a juniper is in its winter bronze (seasonGround).
const _SP_COLD = { dormant: 1, snow: 1, waking: 1 };

// ── the photograph ──────────────────────────────────────────────────────────
const _SP_VEINS = { pinnate: 0, arc: 1, palm: 2, par: 3 };
const _SP_PALE = [0.5, 0.56, 0.54];          // a needle's white side (22g-conifers.js)
const _SP_PHOTO = {};
function _spPhotoLeaf() {
  return _SP_PHOTO.leaf || (_SP_PHOTO.leaf = new THREE.ShaderMaterial({
    side: THREE.DoubleSide,
    uniforms: { uCol: { value: new THREE.Vector3() }, uBack: { value: new THREE.Vector3() }, uFall: { value: new THREE.Vector3() }, uPale: { value: new THREE.Vector3(..._SP_PALE) },
                uTurn: { value: 0 }, uTurns: { value: 0 }, uVein: { value: new THREE.Vector4() }, uWide: { value: 1 }, uQuilt: { value: 0 }, uSunk: { value: 0 }, uFine: { value: 0.75 }, uLobe: { value: new THREE.Vector2(0.8, 9) }, uNet: { value: 0 }, uNew: { value: new THREE.Vector4() } },
    vertexShader: `attribute vec3 aAt, aOwn;
varying vec3 vAt, vOwn, vN;
void main() {
  vAt = aAt; vOwn = aOwn; vN = normalMatrix * normal;
  gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,
    fragmentShader: `layout( location = 1 ) out highp vec4 spFaces;
varying vec3 vAt, vOwn, vN;       // across and up the blade in shares of its length, and how far to its margin; its own chance, how new, its shade
uniform vec3 uCol, uBack, uFall, uPale;
uniform float uTurn, uTurns, uWide, uQuilt, uSunk, uFine, uNet;        // (the last: how much the net of small veins crinkles it)
uniform vec2 uLobe;              // how far off the midrib the main vein of its side lobes is, and of the pair below them
uniform vec4 uVein, uNew;         // their kind, how many, how steep, how pale; an opening leaf's own colour, and how much of it is left
void main() {
  float ax = abs( vAt.x ), y = vAt.y, off = ax, ph;
  if ( uVein.x < 0.5 ) ph = ( y - ax * uVein.z ) * uVein.y;                               // leaving the midrib, straight
  else if ( uVein.x < 1.5 ) ph = ( y - uVein.z * 1.5 * ax - 1.9 * ax * ax ) * uVein.y;     // and curving on to the tip
  else if ( uVein.x < 2.5 ) {                                                             // side veins off a main vein to each lobe
    float way = atan( ax, y ), to = way > 0.5 * ( uLobe.x + uLobe.y ) ? uLobe.y : way > 0.5 * uLobe.x ? uLobe.x : 0.0;
    vec2 q = vec2( abs( ax * cos( to ) - y * sin( to ) ), ax * sin( to ) + y * cos( to ) );
    off = q.x; ph = ( q.y - uVein.z * q.x ) * uVein.y;
  }
  else ph = vAt.x / uWide * uVein.y * 2.0 + 0.5;                                          // along it
  // Ruled lines are a corduroy's: on a crinkled leaf each vein stands nearer one of its neighbours than the other.
  ph += 0.55 * uNet * sin( 2.3 * ph + 9.0 * vOwn.x + ( vAt.x > 0.0 ? 1.9 : 0.0 ) );
  float fw = fwidth( ph ), mid = fwidth( vAt.x ), thin = min( 1.0, uVein.y / 8.0 );         // (few veins are no broader than many)
  float line = ( 1.0 - smoothstep( 0.035 * thin, 0.06 * thin + fw, abs( fract( ph ) - 0.5 ) ) ) * ( 1.0 - smoothstep( 0.35, 0.9, fw ) ) * ( 1.0 - 0.45 * vAt.z );
  float rib = uVein.x > 2.5 ? 0.0 : ( 1.0 - smoothstep( 0.006, 0.014 + mid, off ) ) * ( 1.0 - 0.6 * y );
  float veins = max( rib, uFine * line );
  bool front = gl_FrontFacing;
  vec3 n = normalize( vN ) * ( front ? 1.0 : -1.0 );
  // The blade stands up between its veins and is pressed in along them: in pads, or by a fine groove.
  vec2 up = vec2( dFdx( ph ), dFdy( ph ) );
  float steep = length( up ), g = ( fract( ph ) - 0.5 ) / max( 0.07, 1.2 * fw );
  if ( steep > 1e-6 ) n = normalize( n + vec3( up / steep * ( uQuilt * sin( 6.2832 * ph ) - uSunk * g * exp( 0.5 - 0.5 * g * g ) ) * ( 1.0 - smoothstep( 0.2, 0.6, fw ) ) * ( front ? 1.0 : -0.7 ), 0.0 ) );
  if ( uNet > 0.0 ) {
    vec2 net = vAt.xy * 52.0 + 2.6 * vec2( sin( vAt.y * 19.0 + 8.0 * vOwn.x ), cos( vAt.x * 23.0 + 5.0 * vOwn.x ) );
    n = normalize( n + uNet * 0.4 * vec3( cos( net.x ) * sin( net.y ), sin( net.x ) * cos( net.y ), 0.0 ) * ( 1.0 - smoothstep( 0.9, 2.2, max( fwidth( net.x ), fwidth( net.y ) ) ) ) );
  }
  // Each leaf a little its own; the newest, at the shoots' ends, paler and yellower.
  vec3 c = uCol;
  if ( uTurns > 0.0 ) {
    // Turning, each in its own time, and from the margin in.
    float t = clamp( uTurn + ( vOwn.x - 0.5 ) * uTurns + 0.22 * ( vAt.z - 0.5 ) * uTurns, 0.0, 1.0 );
    c = mix( uCol, uFall, t );
    c *= 0.86 + 0.28 * fract( vOwn.x * 7.31 );
  } else {
    c *= mix( vec3( 0.8, 0.84, 0.9 ), vec3( 1.2, 1.14, 1.0 ), vOwn.x );
    float young = max( 0.0, vOwn.y );
    c = mix( c, c * vec3( 1.7, 1.42, 1.02 ), 0.6 * young );
    c = mix( c, uNew.rgb * ( 0.85 + 0.3 * vOwn.x ), uNew.a * ( 0.3 + 0.7 * young ) );
    c = mix( c, uPale, max( 0.0, - vOwn.y ) );                                             // a needle's white side, or an old leaf's rust (22c-leafrows.js aged)
  }
  c *= 0.94 + 0.12 * y;
  if ( front ) c *= mix( vec3( 1.0 ), vec3( 1.7, 1.55, 1.25 ), veins * uVein.w );
  else c = c * mix( uBack, vec3( 1.0 ), max( 0.0, - vOwn.y ) ) * ( 1.0 - 0.14 * line + 0.25 * rib );      // (one going over is that colour on both sides)
  c *= mix( 1.0, vOwn.z, 0.8 );
  gl_FragColor = vec4( clamp( c * ${SPRIG.room.toFixed(3)}, 0.0, 1.0 ), 1.0 );
  spFaces = vec4( 0.5 + 0.5 * n, 1.0 );
}`,
  }));
}
function _spPhotoWood() {
  return _SP_PHOTO.wood || (_SP_PHOTO.wood = new THREE.ShaderMaterial({
    vertexShader: `attribute vec3 aCol;
varying vec3 vC, vN;
void main() { vC = aCol; vN = normalMatrix * normal; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }`,
    fragmentShader: `layout( location = 1 ) out highp vec4 spFaces;
varying vec3 vC, vN;
void main() {
  gl_FragColor = vec4( vC * ${SPRIG.room.toFixed(3)}, 1.0 );
  spFaces = vec4( 0.5 + 0.5 * normalize( vN ), 0.0 );
}`,
  }));
}

// A branch end's pieces (sprigPieces) as they are photographed: its wood over its leaves, and
// what it wears over both (22k-woodyparts.js), where they are exactly as far off.
function _spMeshes(pieces) {
  return pieces.map((q) => {
    const g = new THREE.BufferGeometry();
    for (const [name, list, size] of q.attrs) g.setAttribute(name, new THREE.BufferAttribute(list, size));
    g.setIndex(new THREE.BufferAttribute(q.index, 1));
    const mesh = new THREE.Mesh(g, q.leaf ? _spPhotoLeaf() : _spPhotoWood());
    mesh.renderOrder = q.leaf ? 0 : 0.1;
    return mesh;
  });
}

// Can these graphics take the pictures? Asked once, of one leaf photographed
// small: it has to be there, green, and facing the camera. A crown is planned
// by the answer, so where it is no the crown is the painted one it always was.
let _spCan = null;
function woodySpraysCan() {
  if (typeof renderer === 'undefined' || !renderer) return true;       // under Node, where there is only the geometry
  if (_spCan !== null) return _spCan;
  const B = _spNew(), row = LEAF_BASE, u = _spPhotoLeaf().uniforms;
  sprigBlade(B, [0, -0.5, 0], [0, 1, 0], [0, 0, 1], 1, row.leaf, sprigOutline(row.leaf, 60), [0.5, 0], { rise: 0, droop: 0, twist: 0, fold: 0, cup: 0, ph: 0 });
  u.uCol.value.set(0.1, 0.4, 0.1); u.uBack.value.set(1, 1, 1); u.uTurns.value = 0; u.uQuilt.value = u.uSunk.value = u.uNet.value = 0; u.uVein.value.set(0, 4, 0.35, 0);
  const meshes = _spMeshes(sprigPieces(B, 0)), pic = handPhotograph(meshes, [{ az: 0, up: 0, at: 0, x: 0, y: 0, side: 16, box: [-0.5, 0.5, -0.5, 0.5] }], 16, 16, false);
  for (const m of meshes) m.geometry.dispose();
  const mid = (16 * 7 + 7) * 4, a = pic && handPhotoPixels(pic.map), n = pic && handPhotoPixels(pic.faces), k = (8 * 3 + 3) * 4;
  _spCan = !!(pic && a[mid + 3] > 200 && a[mid + 1] > a[mid] + 20 && n[k + 2] > 200);
  if (pic) { pic.map.dispose(); pic.faces.dispose(); }
  if (!_spCan) console.warn('[scene3d] a branch end could not be photographed: crowns wear painted sprays');
  return _spCan;
}

// How the four are to be built for the state `S`; and those a thread has built so
// (28gc-aheadwoody.js), until they are photographed: [{ends, twigs, pieces}].
const _SP_ENDS = new Map();
const _spHow = (S) => ({ leafy: S.state !== 'bare', size: S.size, shut: S.shut, cold: !!S.cold, px: _spTile()[1] });
// (Those a catkin takes a twig out of need their wood, which a thread does not send: another name, F510.)
const _spWhole = (S) => !!S.worn && S.worn.list.some((w) => w.twig === 'whole');
const _spEndsKey = (sp, how, whole) => [sp.key, how.leafy, how.size, how.shut, how.cold, how.px, whole ? 'wood' : ''].join('|');

// Photograph the four branch ends of `sp` as they are in the state `S`.
function _spTake(sp, S) {
  const row = sp.row, o = row.leaf, u = _spPhotoLeaf().uniforms, [w, h] = _spTile();
  u.uCol.value.set(...(S.from ? sprigGreen(row, S) : [S.ref.r, S.ref.g, S.ref.b]));      // (bare: none are drawn)
  const other = S.state === 'young' ? row.new : S.cold ? row.rust : '', opening = other ? new THREE.Color(other) : null;        // (a juniper's tips are bronze in the cold)
  u.uNew.value.set(...(opening ? [opening.r, opening.g, opening.b, 0.9 - 0.6 * (S.grown || 0)] : [0, 0, 0, 0]));
  u.uBack.value.set(...row.back); u.uPale.value.set(...(row.aged ? handRgb(row.aged[1]) : _SP_PALE));
  u.uFall.value.set(S.to ? S.to.r : 0, S.to ? S.to.g : 0, S.to ? S.to.b : 0);
  u.uTurn.value = S.turn || 0; u.uTurns.value = S.state === 'turn' ? row.turns || 1.15 : 0;
  u.uVein.value.set(_SP_VEINS[o.vein] || 0, o.veins, o.vein === 'palm' ? 1.1 : o.ruled == null ? 0.35 : o.ruled, o.pale);
  u.uQuilt.value = 0.55 * o.quilt; u.uSunk.value = o.sunk || 0; u.uFine.value = o.fine == null ? 0.75 : o.fine; u.uNet.value = o.net || 0; u.uLobe.value.set(...(Array.isArray(o.lobe) ? o.lobe : [o.lobe || 0.8, 9]));
  u.uWide.value = o.wide || 1;
  const meshes = [], views = [], wide = sprigApart(sp), how = _spHow(S), key = _spEndsKey(sp, how, _spWhole(S)), given = _SP_ENDS.get(key);
  _SP_ENDS.delete(key);
  const ends = sp.tiles.map((t, i) => ({ g: t.g, box: t.box, dx: i * wide, fore: 1.1 * sp.L * (row.parts ? row.parts.len : 1), B: given ? given[i] : sprigEnd(sp, i, how) }));
  // Its blossom, its berries or its catkins, on its own shoots or in place of them (22k-woodyparts.js).
  const worn = S.worn ? woodyWornMeshes(S.worn, ends, sp.seed, S.ref, S.surf) : [];
  ends.forEach((t, i) => {
    meshes.push(..._spMeshes(t.B.pieces || sprigEndPieces(sp, t.B, i)));
    views.push({ az: 0, up: 0, at: 0, x: (i % 2) * w, y: Math.floor(i / 2) * h, side: w, tall: h,
                 box: [t.box[0] + i * wide, t.box[1] + i * wide, t.box[2], t.box[3]] });
  });
  _hdLeafy.value = 0;                                      // no leaf: neither the month's colour nor a leaf's light is theirs
  const pic = handPhotograph(meshes.concat(worn), views, 2 * w, 2 * h, false, 4);
  _hdLeafy.value = 1;
  for (const m of meshes) m.geometry.dispose();
  if (pic) pic.worn = worn.reduce((n, m) => n + m.userData.worn, 0);
  for (const m of worn) { if (m.userData.lent) m.geometry.dispose(); m.dispose(); }
  return pic;
}
const _spTile = () => (QUALITY >= 2 ? SPRIG.tile : SPRIG.tile.map((n) => Math.round(n * 0.7 / 8) * 8));

// What the cards of a crown wear this month, as 01b-surface.js surfaceMaterial
// takes it: {key, map, faces, depth, sprig, ...}; null where the crown is not
// of these cards or no picture could be taken. `geo`: its leaves' geometry.
function _spState(sp, p, month) {
  const S = sprigSeason(p, month, sp.row.early, sp.row.late);
  if (sp.row.winter && S.state === 'leaf' && _SP_COLD[seasonGround(month)]) { S.cold = true; S.key += '|cold'; }
  S.worn = window.woodyWorn ? woodyWorn(p, month) : null; S.surf = leafSurfaceFor(p);
  S.look = ['sprig', sp.key, S.key, S.worn ? S.worn.key : '', QUALITY, _hdCardSoft() ? 's' : 'd'].join('|');
  return S;
}
// What two looks have in common that one of them can be worn for the other, in the other's colour (28o-late.js).
const _spLike = (sp, state) => [sp.key, state === 'bare' ? 'bare' : 'leaf', QUALITY, _hdCardSoft() ? 's' : 'd'].join('|');
// What the cards of a crown are built to wear: a painted spray's outline, or a leafy branch end's pictures as they are
// this month; or what is worn until those are there (28o-late.js).
function crownLook(geo, p, month) {
  if (!geo.userData.sprig) return geo.userData.cut;
  return (typeof lateLook === 'function' && lateLook(geo, p, month)) || woodySprigLook(geo, p, month);
}
function woodySprigLook(geo, p, month) {
  const sp = geo && geo.userData.sprig;
  if (!sp || typeof renderer === 'undefined' || !renderer) return null;
  const S = _spState(sp, p, month), soft = _hdCardSoft(), key = S.look;
  let c = _SPRIG_LOOKS.get(key);
  if (!c) {
    const pic = _spTake(sp, S);
    if (!pic) return null;
    const [w, h] = _spTile();
    c = { key: key, like: _spLike(sp, S.state), sprig: sp, state: S.state, worn: pic.worn, map: pic.map, faces: pic.faces, ref: S.ref.clone(), row: sp.row, soft: soft, mats: new Map(),
          depth: _spDepth(pic.map, sp.row), mb: 4 * w * h * 4 * (4 / 3) * 1.25 / 1e6 };
    _SPRIG_LOOKS.set(key, c);
  }
  return handAsked(c);                              // 15id-handgeo.js
}
// Its shadow is its leaves', by the picture's own cover. A texel of the shadow
// is some centimetres of ground, several leaves wide: cut at half cover, young
// leaves cast nothing and grown ones cast boards. Each card is in a texel or
// not by a chance of its own, as it is in a pixel far off (`spChance`).
//
// **One leaf does not put out the sun (V4.80).** In life its shadow is soft a
// hand's breadth behind it, the sun being as wide as it is, and light comes
// through it and round it off the leaves beside. A shadow map knows only there
// or not there, so everything under the first leaf was as dark as under the
// tenth: a crown lit on top and near black below a hard line. So a card's
// chance is lowered by the light its species' leaf lets through: the first
// leaves keep off half the sun, the next half of what is left, and the shade
// deepens down through the crown. How much was set against photographs of the
// same plants, the darker half of each crown beside its lighter half
// (docs/plans/V4.80-thirteen-flowers.md). They also say from what height: a
// shrub to the knee or the hip has few leaves one behind another, was already
// as light in its shade as it is in life, and would only have gone flat. A
// needle, which lets little through, shades nearly as it did.
function _spDepth(map, row) {
  const mat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: map, alphaTest: SPRIG_CAST, side: THREE.DoubleSide });
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uSpLets = { value: SPRIG_LETS * row.through };
    shader.vertexShader = 'attribute vec4 aAlong;\nvarying float vSpOwn;\nvarying float vSpLets;\nuniform float uSpLets;\n'
      + shader.vertexShader.replace('#include <begin_vertex>', _SP_OWN + `
  vSpLets = uSpLets;
#ifdef USE_INSTANCING
  // A body is built one unit tall: how far its plant stretches it is its height.
  vSpLets *= smoothstep( ${SPRIG_LETS_FROM[0].toFixed(2)}, ${SPRIG_LETS_FROM[1].toFixed(2)}, length( instanceMatrix[ 1 ].xyz ) );
#endif
#include <begin_vertex>`);
    shader.fragmentShader = 'varying float vSpOwn;\nvarying float vSpLets;\n' + _SP_CHANCE + shader.fragmentShader.replace('#include <alphatest_fragment>', `
  vec2 spW = fwidth( vMapUv );
  if ( ( 1.0 - vSpLets ) * diffuseColor.a < 0.02 + 0.96 * spChance( vMapUv, max( spW.x, spW.y ) ) ) discard;`);
  };
  mat.customProgramCacheKey = () => 'sprig-shadow';
  return mat;
}
// A crown's mesh in what it wears (`cut`: a look from here, or a painted
// spray's mask): the shadow that is cast by it, and where in the frame it is
// drawn. A crown whose picture was not taken is not shown: its cards uncut
// would be a pile of boards. `b`: the bucket of a month's builder, which has it on (28o-late.js).
function wearCut(mesh, cut, b, month) {
  if (cut) mesh.customDepthMaterial = cut.depth;
  else if (mesh.geometry.userData.sprig) mesh.visible = false;
  // Twigs of two millimetres are finer than the shadow is drawn: the limbs cast the bare crown's.
  if (cut && cut.state === 'bare') { mesh.renderOrder = SPRIG_BARE_ORDER; mesh.castShadow = false; }
  if (b && cut && cut.sprig && typeof lateCrown === 'function') lateCrown(mesh, cut, b, month);
}

// At the end of a build (04-quality.js): of the looks the scene is not drawn
// with, the longest unused go, until the rest are under SPRIG.keep megabytes.
function woodySpraysTrim(dear) {
  for (const c of handGoing([..._SPRIG_LOOKS.values()], SPRIG.keep, dear)) {
    c.map.dispose(); c.faces.dispose(); c.depth.dispose();
    for (const m of c.mats.values()) m.dispose();
    _SPRIG_LOOKS.delete(c.key);
  }
}

// ── how a card wears it ─────────────────────────────────────────────────────
// The cards' material: `preset` says how it sways (04-quality.js MAT_PRESETS).
function sprigMaterial(preset, cut) {
  let mat = cut.mats.get(preset.key);
  if (mat) return mat;
  const haze = cut.state === 'bare';
  mat = new THREE.MeshLambertMaterial({ map: cut.map, alphaToCoverage: cut.soft && !haze, side: THREE.DoubleSide, vertexColors: true });
  if (haze) Object.assign(mat, { transparent: true, depthWrite: false, forceSinglePass: true });
  else mat.alphaTest = SPRIG_CAST;               // for its shadow only (three.js takes that from here): the shader below cuts by its own rule
  const wind = preset.wind || 0, stiff = preset.stiffness == null ? 1 : preset.stiffness, toss = preset.toss || 0;
  mat.onBeforeCompile = (shader) => {
    applySprigLook(shader, cut);
    shader.uniforms.uSpToss = { value: Number((1.2 * toss).toFixed(4)) };
    if (wind > 0) applyWindShader(shader, wind, stiff, false, toss > 0 ? _SP_TOSS : '');
  };
  mat.customProgramCacheKey = () => 'sprig' + (haze ? '-haze' : cut.soft ? '-soft' : '') + (wind > 0 ? '|s' : '') + (wind > 0 && toss > 0 ? '|toss' : '') + JSON.stringify([SPRIG.room, SPRIG.petal, SPRIG.turn, SPRIG.over, SPRIG.thin, SPRIG.many, SPRIG.crisp]);
  mat.userData.sprig = { state: cut.state, h: cut.sprig.h, leaves: cut.sprig.leaves };
  mat.userData.sway = windGives(wind, stiff);
  cut.mats.set(preset.key, mat);
  return mat;
}

// The leaves tossing on the twig that holds them (V4.76; 04-quality.js `toss`):
// a card swings about its own foot, a few degrees, to a beat of its own and a
// little more downwind than up. The branch under it has already swayed.
// (How far is `uSpToss`, a number handed over: 01b-surface.js.)
const _SP_TOSS = `  float spBeat = 6.2832 * fract( vSpOwn ), spPace = 1.8 + 1.4 * fract( 7.0 * vSpOwn );
  transformed += aSide.y * length( aAlong.xyz ) * uSpToss * uWindAmp * gust * shelter * ( normal * sin( uTime * spPace + spBeat )
    + vec3( windTo.x, 0.0, windTo.y ) * ( 0.4 + 0.6 * sin( uTime * spPace * 0.63 + 2.0 * spBeat ) ) );`;

// An even chance for a place on this card, the same from one frame to the next
// and another on the card behind it (`_SP_OWN`, a number of the card's own).
// `px`: the share of the sheet a pixel is wide. (Wyman and McGuire's hashed
// alpha testing, on the card's own sheet.)
const _SP_OWN = '  vSpOwn = 97.0 * fract( 43.7585 * dot( aAlong.xyz, vec3( 12.9898, 78.233, 37.719 ) ) );';
const _SP_CHANCE = `float spDraw( vec2 p ) { return fract( 1.0e4 * sin( 17.0 * p.x + 0.1 * p.y ) * ( 0.1 + abs( sin( 13.0 * p.y + p.x ) ) ) ); }
float spChance( vec2 at, float px ) {
  float s = - log2( max( px, 1.0e-6 ) ), lo = exp2( floor( s ) ), f = fract( s ), m = max( min( f, 1.0 - f ), 1.0e-4 );
  float x = mix( spDraw( floor( at * lo ) + vSpOwn ), spDraw( floor( at * lo * 2.0 ) + vSpOwn + 31.0 ), f );
  // Two chances mixed fall mostly in the middle: spread even again.
  return x < m ? x * x / ( 2.0 * m * ( 1.0 - m ) ) : x < 1.0 - m ? ( x - 0.5 * m ) / ( 1.0 - m ) : 1.0 - ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * m * ( 1.0 - m ) );
}
`;
// How a card is seen from where the eye is (`at`: how far before it, how far to
// its side): how far round its twig it has turned to it, and how far out it
// then stands, 1 whole and 0 drawn in to its foot. `on`: how nearly its twig
// points at the eye. What hangs on a card goes in with it (22k-woodyparts.js):
// berries were left in the sky where their leaves had been (V4.76).
const spSeen = (f = (v) => Number(v).toFixed(4)) => `float spTurned( vec2 at ) { return ${f(SPRIG.turn)} * at.y * clamp( at.x / ${f(SPRIG.over)}, -1.0, 1.0 ); }
float spOut( vec2 at, float turned, float on ) {
  return smoothstep( ${f(SPRIG.slim[0])}, ${f(SPRIG.slim[1])}, sqrt( max( 0.0, 1.0 - on * on ) ) )
    * smoothstep( ${f(SPRIG.thin[0])}, ${f(SPRIG.thin[1])}, abs( at.x * cos( turned ) + at.y * sin( turned ) ) );
}
`;
// Snow on a conifer's boughs (V4.83): on what faces up, where the crown is open to
// the sky, and not on every twig: it slides off, and the wind has some of it.
// How much, for all of them: SNOW_ON (02j-snow.js).
const SPRIG_NONE = { value: 0 };
function applySprigLook(shader, cut) {
  const row = cut.row, C = HAND_CARD, f = (v) => Number(v).toFixed(4), ref = cut.ref, inv = (x) => 1 / Math.max(x, 0.004);
  Object.assign(shader.uniforms, {
    uSpFaces: { value: cut.faces }, uSpRef: { value: new THREE.Vector3(inv(ref.r), inv(ref.g), inv(ref.b)) },
    // From behind it is the other sides of the same leaves: most turned their faces to the light, so most now show their backs.
    uSpSnow: row.needle && typeof SNOW_ON !== 'undefined' ? SNOW_ON : SPRIG_NONE, uSpBehind: { value: new THREE.Vector3(...row.back.map((v) => Math.pow(v, (1 - 1.6 * row.flip) * (1 - (row.round || 0))))) }, uSpGloss: { value: row.gloss }, uSpThrough: { value: row.through },
    // How many of its leaves' widths the sheet is wide: over a pixel's share of it, how many a pixel is.
    uSpLeaf: { value: 2 * cut.sprig.h * row.aspect / (row.clump || cut.sprig.L * (row.parts ? row.parts.len : 1) * (row.leaf.shape ? 0.8 : row.leaf.wide)) },
  });
  shader.vertexShader = `attribute vec4 aAlong;        // the way its twig runs, and whether its picture is turned over left to right
attribute vec2 aSide;         // how far to the side of its twig this corner is, and how far along it
varying vec3 vSpUp, vSpRight;
varying float vSpShade, vSpOwn;
uniform float uSpToss;
` + spSeen() + shader.vertexShader.replace('#include <color_vertex>', `#include <color_vertex>
${_SP_OWN}
  vSpShade = clamp( ( color.r + color.g + color.b ) / 3.0, 0.05, 1.0 );
  vColor.xyz /= vSpShade;`).replace('#include <defaultnormal_vertex>', `#include <defaultnormal_vertex>
  vec4 spUp = vec4( aAlong.xyz, 0.0 );
#ifdef USE_INSTANCING
  spUp = instanceMatrix * spUp;
#endif
  vSpUp = normalize( ( modelViewMatrix * spUp ).xyz );
  vSpRight = cross( vSpUp, normalize( transformedNormal ) ) * aAlong.w;`).replace('#include <begin_vertex>', `#include <begin_vertex>
  // A card seen from its side is a line. It turns about its own twig toward the
  // eye, the nearer of its faces first: most from beside it, not at all from
  // straight before it or behind it. As the eye crosses its edge it goes over
  // from one face to the other, quickly and not at once, so nothing jumps as a
  // person walks round; and for as long as it is a line it draws in to its foot.
  // The whole card by its foot, or its corners would each turn by their own
  // measure. Its light stays as it was.
#ifdef USE_INSTANCING
  mat4 spTo = modelViewMatrix * instanceMatrix;
#else
  mat4 spTo = modelViewMatrix;
#endif
  vec3 spT = normalize( aAlong.xyz ), spN = normalize( normal - spT * dot( normal, spT ) ), spS = cross( spT, spN );
  vec3 spFoot = position - aSide.x * spS - aSide.y * aAlong.xyz, spEye = - ( spTo * vec4( spFoot, 1.0 ) ).xyz;
  vec2 spAt = vec2( dot( spEye, normalize( mat3( spTo ) * spN ) ), dot( spEye, normalize( mat3( spTo ) * spS ) ) );   // where the eye is: before it, and to its side
  spAt /= max( length( spAt ), 0.0001 );
  float spPhi = spTurned( spAt );
  vec3 spGo = aSide.x * ( spS * ( cos( spPhi ) - 1.0 ) - spN * sin( spPhi ) );
  transformed += spGo;
  // One whose twig points at the eye is its leaves squeezed to slivers, and no turning helps: it draws in too.
  // (Added to, never set: the wind has moved it by now, and its foot must go with its twig.)
  transformed += ( 1.0 - spOut( spAt, spPhi, dot( normalize( spEye ), normalize( mat3( spTo ) * aAlong.xyz ) ) ) ) * ( spFoot - position - spGo );
  // Low down it was laid to clear the ground (_spLie), and turning can put a side of it under: that side is laid on the ground,
  // where its picture was cut off along a straight line.
  transformed.y = max( transformed.y, min( position.y, 0.01 ) );`);
  shader.fragmentShader = (cut.state === 'bare' ? '#define SP_HAZE\n' : '') + `varying vec3 vSpUp, vSpRight;
varying float vSpShade, vSpOwn;
uniform sampler2D uSpFaces;
uniform vec3 uSpRef, uSpBehind;
uniform float uSpGloss, uSpThrough, uSpLeaf, uSpSnow;
vec3 spFacing = vec3( 0.0 );
float spLeaf = 0.0, spPetal = 0.0;
${_SP_CHANCE}${HAND_SUN_ON}
` + shader.fragmentShader.replace('#include <lights_lambert_pars_fragment>', `#include <lights_lambert_pars_fragment>
void RE_Direct_Sprig( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal,
    const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material,
    inout ReflectedLight reflectedLight ) {
  float m = min( 1.0, length( geometryNormal ) ), c = dot( geometryNormal, directLight.direction ), on = hdSunOn( c, m );
  // What comes through a leaf is yellower than what comes off it; through a petal, most of it and as it was.
  vec3 through = ( uSpThrough * spLeaf * vec3( 1.2, 1.12, 0.6 ) + ${f(SPRIG.petal)} * spPetal ) * hdSunOn( - c, m );
  // Its shine: broader the more ways the leaves in this pixel face.
  vec3 h = normalize( directLight.direction + geometryViewDir );
  float tight = mix( 6.0, 44.0, uSpGloss ) * m * m + 2.0, nh = max( 0.0, dot( geometryNormal / max( m, 0.05 ), h ) );
  float shine = uSpGloss * spLeaf * 0.045 * ( tight + 2.0 ) * 0.125 * pow( nh, tight ) * step( 0.0, c );
  reflectedLight.directDiffuse += directLight.color * mix( 1.0, vSpShade, 0.3 ) * ( ( on + through ) * BRDF_Lambert( material.diffuseColor ) + on * shine );
}
#undef RE_Direct
#define RE_Direct RE_Direct_Sprig`).replace('#include <map_fragment>', `
  vec4 spC = texture2D( map, vMapUv, ${f(Math.log2(C.sharp))} );           // over part of the pixel: HAND_CARD.sharp says why
  float spDot = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );
  float spA = clamp( ( spC.a - ${f(C.edge[0])} ) / ${f(C.edge[1] - C.edge[0])}, 0.0, 1.0 );
  // Far enough off that a pixel is as wide as a leaf, a card covers a share of
  // it. Cards that each cover the same share cover the same samples: five deep
  // at four tenths, a crown was four tenths there and not nine. So there each
  // is in a pixel or not, by a chance of its own.
  vec2 spW = fwidth( vMapUv );
  float spPx = max( spW.x, spW.y ), spMany = smoothstep( ${f(SPRIG.many[0])}, ${f(SPRIG.many[1])}, spPx * uSpLeaf );
  if ( spA < 0.01 ) discard;
#ifdef SP_HAZE
  diffuseColor.a *= spA;
#else
#ifdef ALPHA_TO_COVERAGE
  float spEven = clamp( spA + ${f(C.dots)} * ( 2.0 * spDot - 1.0 ), 0.0, 1.0 );
#else
  float spEven = step( 0.02 + 0.96 * spDot, spA );
#endif
  if ( spMany > 0.0 ) spEven = mix( spEven, clamp( 0.5 + ${f(SPRIG.crisp)} * ( spA - spChance( vMapUv, spPx ) ), 0.0, 1.0 ), spMany );
#ifdef ALPHA_TO_COVERAGE
  if ( spEven < 0.01 ) discard;
  diffuseColor.a *= spEven;
#else
  if ( spEven < 0.5 ) discard;
#endif
#endif
  vec4 spN = texture2D( uSpFaces, vMapUv, ${f(Math.log2(C.sharp))} );
  float spCover = max( spC.a, 0.02 ), spFront = gl_FrontFacing ? 1.0 : -1.0;
  spLeaf = clamp( spN.a / spCover, 0.0, 1.0 );
  spC.rgb /= spCover * ${f(SPRIG.room)};
  diffuseColor.rgb *= spC.rgb;
  // What is no leaf and brighter than any twig is a petal, a catkin's silk or a white berry.
  spPetal = ( 1.0 - spLeaf ) * smoothstep( 0.3, 0.55, max( spC.r, max( spC.g, spC.b ) ) );
  vec3 spWay = ( spN.rgb * 2.0 - 1.00392 ) / spCover;
  spWay /= max( 1.0, length( spWay ) );`).replace('#include <alphatest_fragment>', '').replace('#include <color_fragment>', `
  // The plant's own colour this month, on its leaves and not its twigs.
  diffuseColor.rgb *= mix( vec3( 1.0 ), vColor * uSpRef * ( spFront > 0.0 ? vec3( 1.0 ) : uSpBehind ), spLeaf );`).replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  // (\`normal\` is the card's, turned to the eye; a leaf's is by the card's front.)
  spFacing = spFront * ( vSpRight * spWay.x + vSpUp * spWay.y + normal * spFront * spWay.z );
  if ( uSpSnow > 0.0 ) {
    vec3 spSky = ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz;
    // By the card more than by the needle: it lies along a twig in a ridge. (Both are
    // turned to the eye, so from below there is none.)
    float spLies = 0.62 * dot( normal, spSky ) + 0.5 * dot( spFacing, spSky );
    // In clots, each some fingers wide, and one twig in three has none left.
    vec2 spAt = vMapUv * 15.0 + 31.0 * fract( vSpOwn * 3.7 ), spIn = floor( spAt ), spF = fract( spAt ); spF *= spF * ( 3.0 - 2.0 * spF );
    float spClot = mix( mix( spDraw( spIn ), spDraw( spIn + vec2( 1.0, 0.0 ) ), spF.x ), mix( spDraw( spIn + vec2( 0.0, 1.0 ) ), spDraw( spIn + 1.0 ), spF.x ), spF.y );
    float spHeld = uSpSnow * smoothstep( 0.35, 0.9, vSpShade ) - 0.75 * spClot - 0.55 * smoothstep( 0.35, 0.75, fract( vSpOwn * 7.31 ) );
    float spWhite = smoothstep( 0.0, 0.16, spLies + spHeld - 0.42 );
    diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.78, 0.82, 0.88 ), spWhite ); spLeaf *= 1.0 - spWhite;
    spFacing = mix( spFacing, spSky * 0.9, 0.6 * spWhite );
  }
  normal = spFacing;`).replace('#include <lights_fragment_begin>', `#include <lights_fragment_begin>
#if defined( RE_IndirectDiffuse ) && ( NUM_HEMI_LIGHTS > 0 )
  irradiance += ( uSpThrough * spLeaf + ${f(SPRIG.petal)} * spPetal ) * getHemisphereLightIrradiance( hemisphereLights[ 0 ], - geometryNormal );
  // The sky in a leaf's shine: more the flatter it is looked along.
  vec3 spN1 = spFacing / max( length( spFacing ), 0.05 ), spSee = normalize( vViewPosition );
  float spFlat = 1.0 - clamp( dot( spN1, spSee ), 0.0, 1.0 );
  spFlat *= spFlat; spFlat *= spFlat;
  vec3 spBack = reflect( - spSee, spN1 );
  float spUpward = smoothstep( -0.15, 0.6, dot( spBack, ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz ) );
  reflectedLight.directDiffuse += uSpGloss * spLeaf * vSpShade * ( 0.018 + 0.45 * spFlat ) * spUpward * hemisphereLights[ 0 ].skyColor * RECIPROCAL_PI;
#endif`).replace('#include <aomap_fragment>', `#include <aomap_fragment>
  reflectedLight.indirectDiffuse *= vSpShade;`);
}

window.woodySpraysCan = woodySpraysCan;
window.woodySpraysTrim = woodySpraysTrim;
