// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html — it shares the global scope
// with its siblings (THREE and friends are globals set by the
// bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// How a leaf is lit (F186, V2.94). Seen from a person's height, every crown in
// the viewer read as a black cut-out against the sky, and green from above.
// Two things did it, measured in docs/plans/V2.94-leaves-let-light-through.md:
//
// * A leaf card faces the sky, as a leaf does, so from below a crown is mostly
//   undersides, and an opaque card's underside gets the ground's bounce and no
//   sun. A real leaf seen from below glows: it lets through a good share of the
//   light on its other side. So a leaf takes the sun and the sky falling on its
//   far side too, times the share it lets through (LEAF_TRANSLUCENCY), and a leaf
//   in another's shadow stays in it: the direct light's colour already carries
//   the shadow map.
// * The baked shading (a GLB's grey COLOR_0) multiplied the leaf's colour, so
//   it darkened the sun as well as the sky, and a sunlit leaf inside the crown
//   was shaded twice, once by the shadow map and once by the bake. Occlusion is
//   what the sky cannot reach, so it now dims the sky light, and only a share
//   (BAKE_ON_SUN) of the direct light, the part the 1024-texel shadow map is too
//   coarse to resolve at leaf scale. A tinted colour (the procedural crowns'
//   warm-top gradient) keeps its hue: only its brightness is taken as shade.
//
// Materials opt in through plantMaterial's `translucency`; the surface presets
// take theirs from LEAF_TRANSLUCENCY by key (01b-surface.js surfaceMaterial).

// The share of the light on a leaf's far side that it lets through, per preset.
// Broad leaves the most, needles (thick, and bunched in tufts) the least.
// A grass blade lets light through as a leaf does (V3.48): without it half of
// every tuft, the blades seen from their shaded side, drew near black.
const LEAF_TRANSLUCENCY = { crown: 0.55, shrubLeaf: 0.55, herbLeaf: 0.45, needle: 0.3,
                            blade: 0.5 };
// How much of the baked shade still falls on the sun (the rest on the sky only).
const BAKE_ON_SUN = 0.3;

// What comes through a leaf is yellower than what comes off it: its green takes
// the blue and some of the red (V4.84; the crowns' branch ends since V4.64).
const LEAF_THROUGH = [1.0, 1.3, 0.55];
// How a leaf's skin shines, by its surface (V4.84): `rough`, how wide the sun's
// gleam on it is spread, and `sky`, how much of the sky it shows, both over what
// a smooth skin of its kind would: wax and down scatter what a bare cuticle
// mirrors. `sun`: how pale a leaf goes that faces between the sun and the eye, and
// how narrowly: its face is thousands of small wet hills, so the gleam is broad,
// and yet only some leaves of a plant have it, which is what tells one from the
// next. (Laid on every leaf the sun is on, it matched the photographs' greens by
// number and looked like dust.) It follows the leaf's own bend, and its veins by
// LEAF_GLEAM: read off every mesh of its net it made crumpled foil. `down`: the pale rim a hairy leaf has where it is
// looked along. `pale`: how much paler its under face is, which is duller too.
const LEAF_SKIN = { matte: { rough: 0.58, sun: [0.06, 11], sky: 0.9, down: 0, pale: 0.16 }, glossy: { rough: 0.38, sun: [0.08, 22], sky: 1.2, down: 0, pale: 0.2 },
                    pubescent: { rough: 0.85, sun: [0.022, 5], sky: 0.35, down: 0.14, pale: 0.3 }, glaucous: { rough: 0.7, sun: [0.032, 8], sky: 0.5, down: 0.05, pale: 0.12 } };
const LEAF_GLEAM = 0.3;
const LEAF_BARE = 1.14;       // what a leaf's own colour is times on a plant that is darker inside (15ib-handdepth.js): set so
                               // that the greens of a bed run from dark to light as they do in photographs

// `skin`: a row of LEAF_SKIN for a leaf; none for a petal or a blade of grass. `bare`: what its colour is times.
// All of it is handed to the program as numbers (01b-surface.js), so every leaf is one.
function applyLeafLight(shader, T, skin, bare) {
  const k = BAKE_ON_SUN.toFixed(3), f = (v) => Number(v).toFixed(4), n = (v) => Number(f(v));
  shader.uniforms.uLeafThrough = { value: LEAF_THROUGH.map((v) => (skin ? n(v * T) : Number(T.toFixed(3)))) };
  if (skin) {
    shader.uniforms.uLeafSkin = { value: [n(skin.sun[0]), n(skin.sun[1]), n(skin.sky), n(skin.down)] };
    shader.uniforms.uLeafFace = { value: [n(bare || 1), n(skin.pale)] };
  }
  shader.vertexShader = 'varying float vLeafAO;\n' + shader.vertexShader.replace(
    '#include <color_vertex>',
    ['#include <color_vertex>',
     'vLeafAO = 1.0;',
     '#if defined( USE_COLOR ) && ! defined( USE_COLOR_ALPHA )',
     // vColor is color x instanceColor; keep the hue, move the brightness.
     '  vLeafAO = clamp( ( color.r + color.g + color.b ) / 3.0, 0.05, 1.0 );',
     '  vColor.xyz /= vLeafAO;',
     '#endif'].join('\n'));
  if (skin) shader.fragmentShader = shader.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
diffuseColor.rgb *= uLeafFace.x;
if ( ! gl_FrontFacing ) diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 1.25 * dot( diffuseColor.rgb, vec3( 0.2126, 0.7152, 0.0722 ) ) ), uLeafFace.y );`);
  // The face the gleam is read off: set once the leaf's relief has tipped the normal.
  if (skin) shader.fragmentShader = shader.fragmentShader.replace('#include <normal_fragment_maps>',
    `#include <normal_fragment_maps>\nlsFace = normalize( mix( nonPerturbedNormal, normal, ${f(LEAF_GLEAM)} ) );`);
  shader.fragmentShader = 'varying float vLeafAO;\nuniform vec3 uLeafThrough;\n' + (skin ? 'uniform vec4 uLeafSkin;\nuniform vec2 uLeafFace;\nvec3 lsFace;\n' : '') + shader.fragmentShader.replace(
    '#include <lights_physical_pars_fragment>',
    ['#include <lights_physical_pars_fragment>',
     'void RE_Direct_Leaf( const in IncidentLight directLight, const in vec3 geometryPosition,',
     '    const in vec3 geometryNormal, const in vec3 geometryViewDir,',
     '    const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material,',
     '    inout ReflectedLight reflectedLight ) {',
     '  RE_Direct_Physical( directLight, geometryPosition, geometryNormal, geometryViewDir,',
     '                      geometryClearcoatNormal, material, reflectedLight );',
     '  float dotNLb = saturate( dot( - geometryNormal, directLight.direction ) );',
     '  reflectedLight.directDiffuse += uLeafThrough * dotNLb * directLight.color',
     '                                  * BRDF_Lambert( material.diffuseColor );',
     skin ? '  reflectedLight.directSpecular += uLeafSkin.x * pow( saturate( dot( lsFace, normalize( directLight.direction + geometryViewDir ) ) ), uLeafSkin.y )'
       + ' * saturate( dot( lsFace, directLight.direction ) ) * directLight.color;' : '',
     '}',
     '#undef RE_Direct',
     '#define RE_Direct RE_Direct_Leaf'].join('\n'),
  ).replace(
    '#include <lights_fragment_begin>',
    ['#include <lights_fragment_begin>',
     '#if defined( RE_IndirectDiffuse ) && ( NUM_HEMI_LIGHTS > 0 )',
     '  irradiance += uLeafThrough * getHemisphereLightIrradiance( hemisphereLights[ 0 ],',
     '                                                    - geometryNormal );',
     skin ? [
     // The sky in its skin: a little from straight on, most where it is looked along.
     '  vec3 lsUp = ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz;',
     '  float lsFlat = 1.0 - saturate( dot( geometryNormal, geometryViewDir ) );',
     '  float lsF = lsFlat * lsFlat; lsF = lsF * lsF * lsFlat;',
     '  float lsHigh = smoothstep( -0.3, 0.7, dot( reflect( - geometryViewDir, geometryNormal ), lsUp ) );',
     '  vec3 lsSky = mix( 0.4 * hemisphereLights[ 0 ].groundColor, hemisphereLights[ 0 ].skyColor, lsHigh ) * RECIPROCAL_PI;',
     '  reflectedLight.indirectSpecular += lsSky * vLeafAO * ( uLeafSkin.z * ( 0.04 + 0.6 * lsF ) + uLeafSkin.w * lsFlat * lsFlat * lsFlat );'].join('\n') : '',
     '#endif'].join('\n'),
  ).replace(
    '#include <aomap_fragment>',
    ['#include <aomap_fragment>',
     'reflectedLight.indirectDiffuse *= vLeafAO;',
     'reflectedLight.directDiffuse *= mix( 1.0, vLeafAO, ' + k + ' );'].join('\n'));
}

// ── A leaf's own surface: its midrib, its veins, its fold (V4.34, F359) ──────
//
// The owner, 19 December 2026: the plants are to be far more real. At an
// insect's distance (the plan's sheet) every leaf was its true outline in its
// true green, and one flat colour from edge to edge: a paper cut-out. What a
// leaf has that paper has not is three things, none of them an outline:
//
//   * a **midrib**, paler than the blade, strongest at the stalk;
//   * **veins**: leaving the midrib at an angle and running to the margin on
//     a broad leaf, lying along the blade on a grass's or a lily's, with the
//     blade a little quilted between them;
//   * a **fold**: the two halves rise from the midrib, so the sun falls on
//     one more than the other and a leaf is never evenly lit.
//
// None of it is geometry. A blade built by 03c-leafy.js carries where each
// vertex is ON the leaf (`uv`: x from −1 at one margin through 0 on the midrib
// to 1 at the other, y from 0 at the stalk to 1 at the tip; 2 to 3 for a leaf
// whose veins run along it; x of 9 for what is not a leaf), and the fragment
// shader draws the rest: the colour from x and y, the fold by tipping the
// normal across the blade. It costs no triangle, so it changes no budget and
// no plant's count of leaves. Far away, where a vein is thinner than a pixel,
// it fades to nothing by the screen's own derivative, so it cannot shimmer.
//
// What nothing records, and is the same estimate for every species (P9): how
// many pairs of veins (LEAF_VEINS), the angle they leave at, how far a blade
// folds (LEAF_FOLD), how much paler a vein is. A species' leaf is still told
// apart by what IS recorded: its outline, size, colour and arrangement.
const LEAF_VEINS = 6.5;        // pairs down a broad leaf
const LEAF_FOLD = 0.55;        // the slope each half rises at from the midrib
// A leaf whose veins run its length: a grass's, a sedge's, a lily's, a needle.
const LEAF_PARALLEL = { linear: 1, strap: 1, needle: 1, awl: 1, scale: 1 };

// ── what a leaf's face is made of between its veins (V4.84) ─────────────────
//
// Beside a photograph taken from as near, the leaf above was still paint: flat
// between straight pale stripes. A leaf's blade bulges between its veins, which
// lie in creases, so each of its panels goes from light to dark; and between
// the veins is a net of finer ones, each mesh of it a small dome. `leafNet` is
// one square of that net that repeats, made once: how its surface leans (r, g:
// across the leaf and along it, 0.5 none), its lines (b) and how unevenly the
// green lies (a). A leaf reads it at its own place on the blade, once a pixel,
// where it had read a sheet of blotches three times.
const LEAF_NET = { px: 256, cells: [9, 27], deep: [0.7, 0.3] };
const LEAF_PANEL = 0.34;       // how steeply a panel falls to its vein, at the most
const LEAF_MESH = 0.09;        // and a mesh of the net to its lines
let _leafNetTex = null;
function leafNetPixels(N, seed) {
  const rnd = (function (v) { return () => { v = (v + 0x6D2B79F5) | 0; let t = Math.imul(v ^ (v >>> 15), 1 | v); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; })(seed || 7);
  const high = new Float32Array(N * N), line = new Float32Array(N * N), out = new Uint8Array(N * N * 4);
  LEAF_NET.cells.forEach((M, k) => {
    // How far each point is from the line between the two nearest of `M` by `M` scattered points.
    const px = new Float32Array(M * M), py = new Float32Array(M * M);
    for (let c = 0; c < M * M; c++) { px[c] = (c % M) + 0.12 + 0.76 * rnd(); py[c] = Math.floor(c / M) + 0.12 + 0.76 * rnd(); }
    for (let y = 0, o = 0; y < N; y++) {
      for (let x = 0; x < N; x++, o++) {
        const u = x / N * M, v = y / N * M, iu = Math.floor(u), iv = Math.floor(v);
        let a = 9, b = 9;
        for (let dy = -1; dy <= 1; dy++) {
          for (let dx = -1; dx <= 1; dx++) {
            const cx = (iu + dx + M) % M, cy = (iv + dy + M) % M, c = cy * M + cx;
            const ex = px[c] - cx + iu + dx - u, ey = py[c] - cy + iv + dy - v, d = Math.sqrt(ex * ex + ey * ey);
            if (d < a) { b = a; a = d; } else if (d < b) b = d;
          }
        }
        const e = b - a;
        high[o] += LEAF_NET.deep[k] / M * Math.sqrt(Math.min(1, e / 0.7));
        line[o] = Math.max(line[o], (k ? 0.6 : 1) * Math.max(0, 1 - e / (k ? 0.16 : 0.07)));
      }
    }
  });
  // How unevenly the green lies: soft blotches of two sizes and a grain, all of them joining at the edges.
  const soft = (M) => { const g = Array.from({ length: M * M }, rnd), s = (t) => t * t * (3 - 2 * t);
    return (x, y) => { const u = x / N * M, v = y / N * M, a = Math.floor(u), b = Math.floor(v), fu = s(u - a), fv = s(v - b), at = (i, j) => g[((b + j) % M) * M + (a + i) % M];
      return (at(0, 0) * (1 - fu) + at(1, 0) * fu) * (1 - fv) + (at(0, 1) * (1 - fu) + at(1, 1) * fu) * fv; }; };
  const big = soft(5), small = soft(17);
  for (let y = 0, o = 0; y < N; y++) {
    for (let x = 0; x < N; x++, o++) {
      const l = high[y * N + (x + N - 1) % N], r = high[y * N + (x + 1) % N], d = high[((y + N - 1) % N) * N + x], u = high[((y + 1) % N) * N + x];
      const byte = (w) => Math.max(0, Math.min(255, Math.round(w * 255)));
      out[4 * o] = byte(0.5 + 0.5 * (r - l) * N * 0.5 / 1.6); out[4 * o + 1] = byte(0.5 + 0.5 * (u - d) * N * 0.5 / 1.6);
      out[4 * o + 2] = byte(line[o]); out[4 * o + 3] = byte(0.5 * big(x, y) + 0.3 * small(x, y) + 0.2 * rnd());
    }
  }
  return out;
}
function leafNet() {
  if (_leafNetTex) return _leafNetTex;
  const N = LEAF_NET.px, t = _leafNetTex = new THREE.DataTexture(leafNetPixels(N), N, N, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true; t.anisotropy = 4;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  return t;
}

function applyLeafRelief(shader) {
  const f = (v) => Number(v).toFixed(4);
  shader.uniforms.uLeafNet = { value: leafNet() };
  shader.vertexShader = 'varying vec2 vLeafUv;\n' + shader.vertexShader.replace(
    '#include <begin_vertex>', '#include <begin_vertex>\nvLeafUv = uv;');
  shader.fragmentShader = 'varying vec2 vLeafUv;\nuniform sampler2D uLeafNet;\nvec4 lrNet = vec4( 0.5, 0.5, 0.0, 0.5 );\nfloat lrPh = 0.0, lrT = 0.5, lrShow = 0.0, lrNear = 0.0;\n'
    + shader.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
if ( abs( vLeafUv.x ) < 1.5 ) {
  float lrPar = step( 1.5, vLeafUv.y );
  float lrV = vLeafUv.y - 2.0 * lrPar, lrA = abs( vLeafUv.x );
  float lrFw = fwidth( vLeafUv.x );
  // None of it where the whole blade is a few pixels wide.
  lrNear = 1.0 - smoothstep( 0.3, 0.85, lrFw );
  lrNet = texture2D( uLeafNet, vec2( vLeafUv.x, vLeafUv.y ) * mix( vec2( 0.45, 2.0 ), vec2( 2.2, 0.35 ), lrPar ) );
  float lrMid = ( 1.0 - smoothstep( 0.012, 0.05 + lrFw, lrA ) ) * ( 1.0 - 0.6 * lrV );
  // Where between two veins this is: each half of the blade by its own, and none dead straight.
  lrPh = mix( ( lrV - lrA * 0.38 ) * ${f(LEAF_VEINS)} + 0.16 * ( lrNet.a - 0.5 ), vLeafUv.x * 2.5, lrPar );
  float lrF = fwidth( ( lrV - lrA * 0.38 ) * ${f(LEAF_VEINS)} * ( 1.0 - lrPar ) + vLeafUv.x * 2.5 * lrPar );
  lrShow = lrNear * ( 1.0 - smoothstep( 0.3, 0.7, lrF ) );
  lrT = fract( lrPh ) - 0.5;
  float lrLine = ( 1.0 - smoothstep( 0.015, 0.05 + lrF, abs( lrT ) ) ) * lrShow * ( 1.0 - 0.5 * lrA ) * mix( 1.0, 0.55, lrPar );
  // Veins are paler and yellower than the blade they run in, the net's by less.
  float lrVein = max( lrMid * lrNear, max( lrLine * 0.62, lrNet.b * lrNear * 0.2 ) );
  diffuseColor.rgb *= mix( vec3( 1.0 ), vec3( 1.5, 1.44, 1.0 ), lrVein );
  // The blade deeper toward the stalk, deepest in its panels' middles, and not one green all over.
  diffuseColor.rgb *= mix( 1.0, ( 0.93 + 0.1 * lrV ) * ( 1.0 - 0.07 * ( 1.0 - 2.0 * abs( lrT ) ) * lrShow )
    * ( 0.87 + 0.26 * lrNet.a ), lrNear );
}`).replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
if ( abs( vLeafUv.x ) < 1.5 ) {
  // Across the blade and along it, in view space, from how its own measures change over the screen.
  vec3 lrDx = dFdx( - vViewPosition ), lrDy = dFdy( - vViewPosition );
  vec3 lrR1 = cross( lrDy, normal ), lrR2 = cross( normal, lrDx );
  float lrDet = sign( dot( lrDx, lrR1 ) );
  vec3 lrGx = lrDet * ( dFdx( vLeafUv.x ) * lrR1 + dFdy( vLeafUv.x ) * lrR2 );
  vec3 lrGy = lrDet * ( dFdx( vLeafUv.y ) * lrR1 + dFdy( vLeafUv.y ) * lrR2 );
  float lrLx = length( lrGx ), lrLy = length( lrGy );
  if ( lrLx > 1e-9 && lrLy > 1e-9 ) {
    float lrSide = vLeafUv.x / ( abs( vLeafUv.x ) + 0.12 ), lrPar = step( 1.5, vLeafUv.y );
    // How its height goes, up its own face: the two halves up from the midrib, each panel up from
    // its veins, each mesh of the net from its lines. (What is a crease above is a ridge beneath.)
    vec3 lrUp = ${f(LEAF_FOLD)} * lrSide * lrGx / lrLx;
    vec3 lrGp = mix( lrGy - 0.38 * sign( vLeafUv.x ) * lrGx, lrGx, lrPar );
    lrUp += ${f(LEAF_PANEL)} * lrShow * lrT / ( abs( lrT ) + 0.05 ) * ( 1.0 - 2.0 * abs( lrT ) ) * lrGp / max( length( lrGp ), 1e-9 );
    lrUp += ${f(LEAF_MESH)} * lrNear * ( ( lrNet.r * 2.0 - 1.0 ) * lrGx / lrLx + ( lrNet.g * 2.0 - 1.0 ) * lrGy / lrLy );
    normal = normalize( normal - faceDirection * lrUp );
  }
}`);
}
