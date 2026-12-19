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

function applyLeafLight(shader, T) {
  const t = T.toFixed(3), k = BAKE_ON_SUN.toFixed(3);
  shader.vertexShader = 'varying float vLeafAO;\n' + shader.vertexShader.replace(
    '#include <color_vertex>',
    ['#include <color_vertex>',
     'vLeafAO = 1.0;',
     '#if defined( USE_COLOR ) && ! defined( USE_COLOR_ALPHA )',
     // vColor is color x instanceColor; keep the hue, move the brightness.
     '  vLeafAO = clamp( ( color.r + color.g + color.b ) / 3.0, 0.05, 1.0 );',
     '  vColor.xyz /= vLeafAO;',
     '#endif'].join('\n'));
  shader.fragmentShader = 'varying float vLeafAO;\n' + shader.fragmentShader.replace(
    '#include <lights_physical_pars_fragment>',
    ['#include <lights_physical_pars_fragment>',
     'void RE_Direct_Leaf( const in IncidentLight directLight, const in vec3 geometryPosition,',
     '    const in vec3 geometryNormal, const in vec3 geometryViewDir,',
     '    const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material,',
     '    inout ReflectedLight reflectedLight ) {',
     '  RE_Direct_Physical( directLight, geometryPosition, geometryNormal, geometryViewDir,',
     '                      geometryClearcoatNormal, material, reflectedLight );',
     '  float dotNLb = saturate( dot( - geometryNormal, directLight.direction ) );',
     '  reflectedLight.directDiffuse += ' + t + ' * dotNLb * directLight.color',
     '                                  * BRDF_Lambert( material.diffuseColor );',
     '}',
     '#undef RE_Direct',
     '#define RE_Direct RE_Direct_Leaf'].join('\n'),
  ).replace(
    '#include <lights_fragment_begin>',
    ['#include <lights_fragment_begin>',
     '#if defined( RE_IndirectDiffuse ) && ( NUM_HEMI_LIGHTS > 0 )',
     '  irradiance += ' + t + ' * getHemisphereLightIrradiance( hemisphereLights[ 0 ],',
     '                                                    - geometryNormal );',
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

function applyLeafRelief(shader) {
  shader.vertexShader = 'varying vec2 vLeafUv;\n' + shader.vertexShader.replace(
    '#include <begin_vertex>', '#include <begin_vertex>\nvLeafUv = uv;');
  shader.fragmentShader = 'varying vec2 vLeafUv;\n' + shader.fragmentShader.replace(
    '#include <color_fragment>',
    ['#include <color_fragment>',
     'if ( abs( vLeafUv.x ) < 1.5 ) {',
     '  float lrPar = step( 1.5, vLeafUv.y );',
     '  float lrV = vLeafUv.y - 2.0 * lrPar, lrA = abs( vLeafUv.x );',
     '  float lrFw = fwidth( vLeafUv.x );',
     // None of it where the whole blade is a few pixels wide.
     '  float lrNear = 1.0 - smoothstep( 0.3, 0.85, lrFw );',
     '  float lrMid = ( 1.0 - smoothstep( 0.02, 0.09 + lrFw, lrA ) ) * ( 1.0 - 0.55 * lrV );',
     '  float lrPh = mix( ( lrV - lrA * 0.38 ) * ' + LEAF_VEINS.toFixed(2)
       + ', vLeafUv.x * 2.5, lrPar );',
     '  float lrF = fwidth( lrPh );',
     '  float lrLine = ( 1.0 - smoothstep( 0.05, 0.12 + lrF, abs( fract( lrPh ) - 0.5 ) ) )',
     '    * ( 1.0 - smoothstep( 0.3, 0.7, lrF ) ) * ( 1.0 - 0.5 * lrA ) * mix( 1.0, 0.55, lrPar );',
     // Veins are paler and yellower than the blade they run in.
     '  float lrVein = max( lrMid, lrLine * 0.7 ) * lrNear;',
     '  diffuseColor.rgb *= mix( vec3( 1.0 ), vec3( 1.5, 1.44, 1.0 ), lrVein );',
     // The blade deeper toward the stalk, and quilted between its veins.
     '  diffuseColor.rgb *= mix( 1.0, ( 0.9 + 0.14 * lrV )',
     '    * ( 1.0 + 0.085 * cos( 6.2832 * lrPh ) * ( 1.0 - lrPar ) ), lrNear );',
     '}'].join('\n'),
  ).replace(
    '#include <normal_fragment_begin>',
    ['#include <normal_fragment_begin>',
     'if ( abs( vLeafUv.x ) < 1.5 ) {',
     // Across the blade, in view space, from how x changes over the screen.
     '  vec3 lrDx = dFdx( - vViewPosition ), lrDy = dFdy( - vViewPosition );',
     '  vec3 lrR1 = cross( lrDy, normal ), lrR2 = cross( normal, lrDx );',
     '  vec3 lrG = sign( dot( lrDx, lrR1 ) ) * ( dFdx( vLeafUv.x ) * lrR1 + dFdy( vLeafUv.x ) * lrR2 );',
     '  float lrLen = length( lrG );',
     '  if ( lrLen > 1e-9 ) {',
     '    float lrSide = vLeafUv.x / ( abs( vLeafUv.x ) + 0.12 );',
     '    normal = normalize( normal - ' + LEAF_FOLD.toFixed(2) + ' * lrSide * ( lrG / lrLen ) );',
     '  }',
     '}'].join('\n'));
}
