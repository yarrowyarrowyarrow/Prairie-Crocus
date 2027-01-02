/* Prairie Crocus — 3D viewer: plant surfaces and the material that wears them.
 *
 * Design principle P5 — see docs/DESIGN_PHILOSOPHY.md
 *
 * Everything in this viewer was flat-shaded vertex colour until V2.29: no bark
 * texture, no leaf texture, so a trunk was one brown and a crown one green and
 * the app read as a diagram rather than an illustration. The sprite audit put
 * texture LAST on its list of improvements precisely because it multiplies
 * whatever variety is already there — "texturing a library that has 75 distinct
 * looks just makes 75 nicer-looking repeats". Items 1-4 have since landed, so
 * this is now the level-up it was held back to be.
 *
 * Surfaces are procedural rather than UV-mapped images, for two reasons that are
 * contract, not preference (docs/3D_ASSETS.md):
 *   * the baked GLBs carry POSITION, NORMAL and COLOR_0 and NO texture
 *     coordinates, and tests/test_model_assets.py forbids them embedding
 *     textures at all;
 *   * these are INSTANCED meshes, so one per-archetype UV set would repeat
 *     identically across every instance anyway.
 * So the pattern is sampled from OBJECT space in the fragment shader, offset per
 * instance so two neighbouring aspens are not stamped from the same grain.
 *
 * WHY ONE TEXTURE PER CLASS RATHER THAN ONE SHARED ATLAS. The roadmap (F63)
 * specified a single 1024² atlas with bark rows and leaf rows. An atlas earns
 * its keep when one material has to reach several patterns; here each material
 * samples exactly one class, so the atlas buys nothing and costs real fidelity:
 * a ten-row atlas gives each pattern ~100px of vertical space, and bark grain
 * has to tile VERTICALLY up a trunk, which a row inside an atlas cannot do
 * without bleeding into its neighbour. Ten separate 512² canvases tile freely on
 * both axes, need no row uniform and no inset fudge, and cost less texture
 * memory than the atlas would (2.6 Mpx against a 1024² per... nothing). The
 * generated-at-runtime part of the roadmap's design is kept exactly: no asset
 * files, nothing to fetch, nothing to bundle, deterministic.
 */

// ── the surface vocabulary ──────────────────────────────────────────────────
// Bark classes are the ones a person can actually name at ten paces, which is
// the right granularity for a legible model (P5) and for what the seed data can
// honestly record (P9). Species → class comes from the catalogue
// (`bark_texture`, schema v52), never from a genus table in here — same rule as
// `flower_form` and `fruit_form`.
const BARK_CLASSES = ['smooth', 'furrowed', 'papery', 'shaggy', 'scaly'];
const LEAF_SURFACES = ['matte', 'glossy', 'pubescent', 'glaucous'];

// Per-genus fallback for a species with nothing recorded — an honest default
// rather than an invented measurement, and the same shape as the profile tables
// in 02-plants.js.
const BARK_BY_GENUS = {
  betula: 'papery', populus: 'smooth', quercus: 'furrowed', salix: 'furrowed',
  picea: 'scaly', pinus: 'scaly', abies: 'smooth', pseudotsuga: 'furrowed',
  larix: 'scaly', juniperus: 'shaggy', prunus: 'smooth', malus: 'scaly',
  amelanchier: 'smooth', cornus: 'smooth', alnus: 'smooth', corylus: 'smooth',
  acer: 'smooth', sorbus: 'smooth', crataegus: 'scaly', ribes: 'shaggy',
  rubus: 'shaggy', elaeagnus: 'shaggy', shepherdia: 'shaggy',
};

function barkClassFor(p) {
  const rec = (p && p.bark_texture || '').toLowerCase();
  if (BARK_CLASSES.indexOf(rec) >= 0) return rec;
  return BARK_BY_GENUS[(p && p.genus || '').toLowerCase()] || 'furrowed';
}

function leafSurfaceFor(p) {
  const rec = (p && p.leaf_surface || '').toLowerCase();
  return LEAF_SURFACES.indexOf(rec) >= 0 ? rec : 'matte';
}

// ── the procedural surfaces ─────────────────────────────────────────────────
// Mid grey is "leave the colour alone": the shader reads one channel and treats
// 0.5 as unity, so a pattern's MEAN is a brightness shift as well as its
// variance being a texture. That is deliberate for the leaf surfaces — a
// pubescent leaf really is paler than a glossy one of the same pigment.
const DETAIL_PX = 512;
let DETAIL_TEX = null;

function _lcg(seed) {
  let n = seed;
  return () => (n = (n * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
}

// A vertical run with lateral wander, used by every bark class that has grain.
function _fissure(g, rnd, s, x, opts) {
  const step = opts.step || 14, wander = opts.wander || 6;
  g.beginPath();
  let y = -10, xx = x;
  g.moveTo(xx, y);
  while (y < s + 10) {
    y += step * (0.6 + rnd() * 0.8);
    xx += (rnd() - 0.5) * wander;
    g.lineTo(xx, y);
  }
  g.stroke();
}

function _barkSmooth(g, rnd, s) {
  // Aspen and balsam poplar: a pale, almost featureless bole whose whole
  // character is horizontal lenticel dashes and the black scars where a branch
  // was shed. Drawn wrong (as fissures) an aspen stops being an aspen.
  for (let i = 0; i < 90; i++) {
    const x = rnd() * s, y = rnd() * s, w = 4 + rnd() * 16;
    g.strokeStyle = `rgba(48,46,40,${0.10 + rnd() * 0.22})`;
    g.lineWidth = 1 + rnd() * 1.6;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y + (rnd() - 0.5) * 2); g.stroke();
  }
  for (let i = 0; i < 7; i++) {          // shed-branch scars
    const x = rnd() * s, y = rnd() * s, r = 7 + rnd() * 16;
    const grd = g.createRadialGradient(x, y, 0, x, y, r);
    grd.addColorStop(0, 'rgba(28,26,22,0.62)');
    grd.addColorStop(0.7, 'rgba(60,56,48,0.24)');
    grd.addColorStop(1, 'rgba(128,128,128,0)');
    g.fillStyle = grd;
    g.beginPath(); g.ellipse(x, y, r, r * 0.72, 0, 0, Math.PI * 2); g.fill();
  }
}

function _barkFurrowed(g, rnd, s) {
  // Bur oak, mature poplar, Douglas-fir: deep vertical fissures with a lit ridge
  // beside each shadow. The paired light/dark stroke is what makes a flat canvas
  // read as relief under a single directional light.
  for (let i = 0; i < 130; i++) {
    const x = rnd() * s;
    g.lineWidth = 2 + rnd() * 7;
    g.strokeStyle = `rgba(26,22,18,${0.20 + rnd() * 0.30})`;
    _fissure(g, rnd, s, x, { step: 16, wander: 7 });
    g.lineWidth = 1 + rnd() * 3;
    g.strokeStyle = `rgba(236,230,214,${0.07 + rnd() * 0.13})`;
    _fissure(g, rnd, s, x + 3 + rnd() * 4, { step: 16, wander: 7 });
  }
}

function _barkPapery(g, rnd, s) {
  // Paper birch: horizontal peeling bands, dark lenticel dashes, and the curled
  // lifting edge that catches light. Horizontal, emphatically — birch is the one
  // bark in the catalogue whose grain runs the other way.
  for (let i = 0; i < 26; i++) {
    const y = rnd() * s, h = 3 + rnd() * 13;
    g.fillStyle = `rgba(40,36,32,${0.07 + rnd() * 0.16})`;
    g.fillRect(0, y, s, h);
    g.fillStyle = `rgba(252,250,244,${0.10 + rnd() * 0.20})`;
    g.fillRect(0, y + h, s, 1 + rnd() * 3);              // the lifted curl
  }
  for (let i = 0; i < 150; i++) {
    const x = rnd() * s, y = rnd() * s, w = 6 + rnd() * 34;
    g.strokeStyle = `rgba(30,26,22,${0.24 + rnd() * 0.34})`;
    g.lineWidth = 1 + rnd() * 2.4;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y); g.stroke();
  }
}

function _barkShaggy(g, rnd, s) {
  // Juniper, silverberry, older currant canes: long fibrous strips lifting away
  // from the stem, torn rather than fissured.
  for (let i = 0; i < 70; i++) {
    const x = rnd() * s, w = 3 + rnd() * 13;
    g.fillStyle = `rgba(34,29,24,${0.12 + rnd() * 0.26})`;
    g.fillRect(x, 0, w, s);
    g.fillStyle = `rgba(228,220,204,${0.06 + rnd() * 0.14})`;
    g.fillRect(x + w, 0, 1 + rnd() * 2.5, s);
    for (let k = 0; k < 5; k++) {                        // torn ends
      const y = rnd() * s;
      g.fillStyle = `rgba(20,17,14,${0.20 + rnd() * 0.26})`;
      g.fillRect(x - 1, y, w + 2, 1 + rnd() * 3);
    }
  }
}

function _barkScaly(g, rnd, s) {
  // Spruce, pine, hawthorn: irregular plates with dark gaps between them. Drawn
  // as filled cells with a shadowed lower edge, which is what separates a plate
  // from a fissure at any distance.
  for (let i = 0; i < 240; i++) {
    const x = rnd() * s, y = rnd() * s;
    const w = 10 + rnd() * 30, h = 7 + rnd() * 20;
    g.fillStyle = rnd() < 0.5
      ? `rgba(214,204,186,${0.06 + rnd() * 0.15})`
      : `rgba(44,38,31,${0.08 + rnd() * 0.18})`;
    g.beginPath();
    g.ellipse(x, y, w * 0.5, h * 0.5, (rnd() - 0.5) * 0.6, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = `rgba(22,19,16,${0.18 + rnd() * 0.22})`;
    g.lineWidth = 1 + rnd() * 2;
    g.stroke();
  }
}

// Foliage break-up. Deliberately low-contrast — this is a break-up, not a
// pattern — but the four surfaces differ in MEAN as well as in grain, which is
// most of what separates a glaucous sage from a glossy dogwood on screen.
function _leafSurface(g, rnd, s, kind) {
  const cfg = {
    matte:     { blobs: 260, amp: 0.15, lift: 0.00, spec: 0 },
    glossy:    { blobs: 200, amp: 0.20, lift: 0.03, spec: 46 },
    pubescent: { blobs: 300, amp: 0.10, lift: 0.10, spec: 0, hair: 900 },
    glaucous:  { blobs: 170, amp: 0.07, lift: 0.13, spec: 0, bloom: true },
  }[kind] || {};
  if (cfg.lift) {
    g.fillStyle = `rgba(255,255,255,${cfg.lift * 2})`;
    g.fillRect(0, 0, s, s);
  }
  for (let i = 0; i < (cfg.blobs || 0); i++) {
    const x = rnd() * s, y = rnd() * s, r = 8 + rnd() * 52;
    const dark = rnd() < 0.5;
    const a = 0.04 + rnd() * cfg.amp;
    const grd = g.createRadialGradient(x, y, 0, x, y, r);
    grd.addColorStop(0, dark ? `rgba(28,42,22,${a})` : `rgba(238,248,218,${a})`);
    grd.addColorStop(1, 'rgba(128,128,128,0)');
    g.fillStyle = grd;
    g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
  }
  for (let i = 0; i < (cfg.spec || 0); i++) {   // glossy: hard little highlights
    const x = rnd() * s, y = rnd() * s, w = 10 + rnd() * 46;
    g.strokeStyle = `rgba(255,255,255,${0.10 + rnd() * 0.26})`;
    g.lineWidth = 1 + rnd() * 3;
    g.beginPath();
    g.moveTo(x, y); g.lineTo(x + w, y + (rnd() - 0.5) * 14); g.stroke();
  }
  for (let i = 0; i < (cfg.hair || 0); i++) {   // pubescent: fine pale down
    const x = rnd() * s, y = rnd() * s;
    g.fillStyle = `rgba(255,255,250,${0.05 + rnd() * 0.16})`;
    g.fillRect(x, y, 1 + rnd(), 1 + rnd() * 3);
  }
  if (cfg.bloom) {                              // glaucous: waxy powder
    for (let i = 0; i < 1400; i++) {
      const x = rnd() * s, y = rnd() * s;
      g.fillStyle = `rgba(250,252,255,${0.04 + rnd() * 0.10})`;
      g.fillRect(x, y, 1 + rnd() * 2, 1 + rnd() * 2);
    }
  }
}

function _needleSurface(g, rnd, s) {
  // A needle's one visible mark is the pale stomatal band running its length.
  for (let i = 0; i < 220; i++) {
    const x = rnd() * s;
    g.strokeStyle = rnd() < 0.45
      ? `rgba(226,238,232,${0.08 + rnd() * 0.18})`
      : `rgba(28,40,32,${0.08 + rnd() * 0.20})`;
    g.lineWidth = 1 + rnd() * 3;
    g.beginPath(); g.moveTo(x, 0); g.lineTo(x + (rnd() - 0.5) * 6, s); g.stroke();
  }
}

function makeDetailTexture(kind) {
  const s = DETAIL_PX, cv = document.createElement('canvas');
  cv.width = cv.height = s;
  const g = cv.getContext('2d');
  g.fillStyle = '#808080';
  g.fillRect(0, 0, s, s);
  // Seeded per kind so every class is deterministic and none is a copy.
  const rnd = _lcg(7 + kind.length * 131 + (kind.charCodeAt(0) || 0) * 17);
  if (kind === 'needle') _needleSurface(g, rnd, s);
  else if (kind.indexOf('bark') === 0) {
    ({ smooth: _barkSmooth, furrowed: _barkFurrowed, papery: _barkPapery,
       shaggy: _barkShaggy, scaly: _barkScaly }[kind.slice(5)]
     || _barkFurrowed)(g, rnd, s);
  } else _leafSurface(g, rnd, s, kind.slice(5));
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.needsUpdate = true;
  return t;
}

function detailTexture(kind) {
  if (!DETAIL_TEX) DETAIL_TEX = {};
  if (!DETAIL_TEX[kind]) DETAIL_TEX[kind] = makeDetailTexture(kind);
  return DETAIL_TEX[kind];
}

// ── sway ────────────────────────────────────────────────────────────────────
// Its own function so the material above does not have to know how wind works,
// and so F68's real-wind version has one place to land.
//
// **One wind over the yard (V5.44, F367).** Whatever grows leans the way the
// wind goes and swings about that lean: near or far, whole or as its picture
// (15ia-handcards.js), leaf, stem and flower. Until then the sway was added
// before a plant is turned to face its own way, so no two went the same way,
// and none the wind's. Two things are in it (_windSway):
//
// * **The gusts, which go over the yard with the wind**, two metres in a
//   second and some fourteen from one to the next: a bed bows from one end to
//   the other. They come as the air does that pushes, by its square.
// * **Each plant's own beat**, about one a second for a flower and half of that
//   for wood: what is stiffer is slower here, for it is taller.
//
// `host` (V4.57): the material is on something that SITS ON another plant (a
// blossom on a shrub's shoot, 22k-woodyparts.js) and is moved as the point of
// that plant it sits on is moved, whole and never bent: where the plant
// stands, its turn and its width's scale come from the instanced attribute
// `aHost` (x, z, radians, scale), the point and how stiff the plant is there
// from `aAt` (the plant's own frame, a unit tall; its material's `wind`). It is
// the one formula (_windSway) either way, so a cluster rides with its leaves.
// `host` 'bends' (V5.44): something that reaches along its plant, a flower on
// its stalk, goes at each of its corners as the plant does there; `aAt` is then
// its plant's foot, one over how tall that is drawn, nothing, and how it gives
// (15b-anchors.js ridesOn).
//
// **A number that differs from one plant to the next is handed to the program,
// and not written into it** (V4.86). Written in, each plant's leaf was a program
// of its own: the 129 plants of one bed asked for 86, of which 61 were the same
// 75 KB of text with another number in it, and the driver has to put each into
// the graphics card's own language before anything is drawn with it. Handed over,
// that bed asks for 23. So: a uniform for a number, and a program's name (its
// `customProgramCacheKey`) says which parts its text has and no number at all.
// tests/test_quick_scene.py holds both: one name, one text; and no two texts
// that differ only in their numbers.
// (`more`: what else of its own moves, written where the gust and the shelter are known. `nods`: see _windBends.)
function applyWindShader(shader, strength, stiffness, host, more, nods) {
  windHands(shader, windGives(strength, stiffness), nods);
  if (host) {
    // After the instance matrix, in the yard's own axes. (Its shade is looked up
    // where it is at rest: three.js works that place out by itself.)
    shader.vertexShader = 'attribute vec4 aHost;\nattribute vec4 aAt;\n' + WIND_PARS + shader.vertexShader.replace(
      '#include <project_vertex>',
      ['vec4 mvPosition = vec4( transformed, 1.0 );',
       '#ifdef USE_INSTANCING',
       '  mvPosition = instanceMatrix * mvPosition;',
       '#endif',
       '{',
       '  vec3 iPos = vec3(aHost.x, 0.0, aHost.y);'].concat(host !== 'bends' ? ['  vec4 at = aAt;'] : [
       '  vec2 off = (mvPosition.xz - aHost.xy) / aHost.w, turn = vec2(cos(aHost.z), sin(aHost.z));',
       '  vec4 at = vec4(turn.x * off.x - turn.y * off.y, (mvPosition.y - aAt.x) * aAt.y, turn.y * off.x + turn.x * off.y, aAt.w);'],
        _windSway('at.y', 'at.x', 'at.z', 'at.w'),
        ['  mvPosition.xz += wv * amp * aHost.w * uWindDir;',
         more || '',
         '}',
         'mvPosition = modelViewMatrix * mvPosition;',
         'gl_Position = projectionMatrix * mvPosition;']).join('\n'));
    return;
  }
  shader.vertexShader = 'vec3 windMoved;\n' + WIND_PARS + shader.vertexShader.replace(
    '#include <begin_vertex>',
    ['#include <begin_vertex>', '{'].concat(_windBends('transformed', 'position'), [
      '  transformed += windBy;',
      '  windMoved = windBy;',
      '  #ifdef USE_INSTANCING',
      '  windMoved = mat3(instanceMatrix) * windBy;',
      '  #endif',
      more || '',
      '}',
    ]).join('\n'))
    // A plant that leans takes its own leaves' shade along. The sun's shadow is
    // drawn of plants at rest (01f-still.js), so that is where it is looked up.
    .replace('#include <worldpos_vertex>', ['#include <worldpos_vertex>',
      '#ifdef USE_SHADOWMAP',
      '  worldPosition.xyz -= mat3(modelMatrix) * windMoved;',
      '#endif'].join('\n'));
}

// How far a material gives to the wind, as the program has it: who sits on it
// works out the same sum from it (21g-seats.js), so it is rounded in one place.
function windGives(strength, stiffness) { return Number((strength * (stiffness ?? 1)).toFixed(5)); }
const WIND_PARS = 'uniform float uTime, uWindAmp, uGust, uWindLean, uHasShelter, uSway, uNod;\n'
  + 'uniform vec2 uWindDir;\nuniform sampler2D uShelter;\nuniform vec4 uShelterRect;\n';
function windHands(shader, gives, nods) {
  for (const u of ['uTime', 'uWindDir', 'uWindAmp', 'uGust', 'uWindLean', 'uShelter', 'uShelterRect', 'uHasShelter'])
    shader.uniforms[u] = windUniforms[u];
  shader.uniforms.uSway = { value: gives };
  shader.uniforms.uNod = { value: nods ? 1 : 0 };
}

// Where the wind has a point of a plant that is drawn by its own row of numbers,
// as GLSL: it leaves `windBy`, how far it is moved in the plant's own frame, and
// `windTo`, the way the wind goes there (a plant is turned to face its own way,
// and all are to lean one way). `at`: the point, as it is by then; `as`: where
// it was made, by which the parts of one plant swing a little one after another.
//
// A stem that goes over takes what it carries over with it. `uNod` (a wildflower,
// a grass: 15j-byhand.js): what is on the far side of the plant from the wind
// goes down and what is on the near side up, as on stems that come from one
// foot, and all of it a little down, for a stem is no longer for being bent.
function _windBends(at, as) {
  return [
    '  vec2 windTo = uWindDir;',
    '  #ifdef USE_INSTANCING',
    '  vec3 iPos = vec3(instanceMatrix[3][0], instanceMatrix[3][1], instanceMatrix[3][2]);',
    '  windTo = vec2(dot(instanceMatrix[0].xz, uWindDir), dot(instanceMatrix[2].xz, uWindDir)) / max(0.00001, length(instanceMatrix[0].xyz));',
    '  #else',
    '  vec3 iPos = vec3(0.0);',
    '  #endif',
  ].concat(_windSway(at + '.y', as + '.x', as + '.z', 'uSway'), [
    '  float over = wv * amp, up = max(' + at + '.y, 0.001), out_ = dot(' + at + '.xz, windTo);',
    '  vec3 windBy = vec3(over * windTo.x, - uNod * over * (2.0 * out_ / (up + abs(out_)) + 0.667 * over / up), over * windTo.y);',
  ]);
}

// The same for the grass that is no plant of the design (a meadow's bunches and the blades
// at the eye, 02p-tufts.js, 02r-blades.js), as GLSL: what stands `up` of the way up something
// `tall` m high with its foot at `at` (x, z) goes as its neighbours go. (V5.44: it stood like
// wire between flowers that waved.)
const GRASS_GIVES = 0.11;
function grassSways(at, tall, up) {
  return ['{', '  vec3 iPos = vec3((' + at + ').x, 0.0, (' + at + ').y);'].concat(_windSway(up, '0.0', '0.0', 'uSway'),
    ['  transformed.xz += wv * amp * ' + tall + ' * uWindDir;', '}']).join('\n');
}

// The sway as GLSL, for a plant standing at `iPos`: it leaves `wv`, the wave,
// and `amp`, how far, in the plant's own frame. `y`, `x` and `z` name where on
// the plant the point is, and `k` how stiff the plant is there.
function _windSway(y, x, z, k) {
  return [
    '  float hf = clamp(' + y + ', 0.0, 1.2);',           // taller verts sway more
    // How far downwind it stands: a gust's front is no ruled line either.
    '  float front = dot(iPos.xz, uWindDir) + 0.9 * sin(0.37 * (iPos.x * uWindDir.y - iPos.z * uWindDir.x));',
    // A beat of its own, by where it stands. (A smooth sum, and no hash: 21g-seats.js has to come to the same.)
    '  float own = sin(iPos.x * 2.3 + iPos.z * 3.1);',
    '  float puff = 0.5 * sin(uTime * 0.9 - front * 0.45 + own * 0.4) + 0.3 * sin(uTime * 1.7 - front * 0.85 + own)',
    '             + 0.3 * sin(uTime * 0.23 - front * 0.11);',
    '  float gust = 1.0 + uGust * puff;',
    '  float beat = sin(uTime * (2.0 + 40.0 * ' + k + ') + own * 3.0 + ' + x + ' * 1.1 + ' + z + ' * 0.8);',
    // (Where nobody knows the wind a plant swings about upright: uWindLean is nought.)
    '  float wv = gust * (0.6 * (gust - 1.0 + uWindLean) + 0.5 * beat);',
    // How much of its sway this plant keeps where it stands. 1.0 in the open;
    // less inside the lee of the design's own windbreaks.
    '  float shelter = 1.0;',
    '  if (uHasShelter > 0.5) {',
    '    vec2 suv = vec2((iPos.x - uShelterRect.x) / max(1e-4, uShelterRect.z),',
    // Scene +y north is -z in the viewer, which is how the grid was written.
    '                    (-iPos.z - uShelterRect.y) / max(1e-4, uShelterRect.w));',
    '    if (suv.x > 0.0 && suv.x < 1.0 && suv.y > 0.0 && suv.y < 1.0)',
    '      shelter = texture2D(uShelter, suv).r;',
    '  }',
    '  float amp = ' + k + ' * hf * hf * uWindAmp * shelter;',
  ];
}

// ── the site's real wind → the uniforms (F68) ───────────────────────────────
// src/wind_scene.py puts {from_deg, mean_kmh, season, approximate, shelter?} on
// the scene. Everything here is a UNIFORM, so a month change re-aims the whole
// yard without recompiling a single shader.
let _SHELTER_TEX = null;

window.applySceneWind = applySceneWind;
function applySceneWind(wind) {
  const u = windUniforms;
  if (!wind || wind.from_deg == null) {
    u.uWindDir.value.set(0.82, 0.57);       // the pre-F68 diagonal
    u.uWindAmp.value = 1.0;
    u.uGust.value = 0.35;
    u.uWindLean.value = 0;                  // (nobody knows which way: nothing leans)
    u.uHasShelter.value = 0;
    return;
  }
  // Degrees the wind blows FROM, 0 = N (src.wind's convention). The vector
  // points where it blows TO, in scene axes: +x east, and north is -z.
  const rad = (wind.from_deg + 180) * Math.PI / 180;
  u.uWindDir.value.set(Math.sin(rad), -Math.cos(rad));
  // A calm day should barely move and a 40 km/h prairie wind should be
  // unmistakable, but the sway is stylised, so this is a bounded ramp rather
  // than a physical model (P9 — no false precision).
  const kmh = Math.max(0, Math.min(45, wind.mean_kmh || 0));
  u.uWindAmp.value = 0.45 + kmh / 45 * 1.25;
  u.uGust.value = 0.22 + kmh / 45 * 0.55;
  u.uWindLean.value = 1;
  const sh = wind.shelter;
  if (!sh || !sh.keep || !sh.keep.length) { u.uHasShelter.value = 0; return; }
  const data = new Uint8Array(sh.cols * sh.rows);
  for (let i = 0; i < data.length && i < sh.keep.length; i++) data[i] = sh.keep[i];
  if (_SHELTER_TEX) _SHELTER_TEX.dispose();
  _SHELTER_TEX = new THREE.DataTexture(data, sh.cols, sh.rows,
                                       THREE.RedFormat, THREE.UnsignedByteType);
  _SHELTER_TEX.minFilter = _SHELTER_TEX.magFilter = THREE.LinearFilter;
  _SHELTER_TEX.needsUpdate = true;
  u.uShelter.value = _SHELTER_TEX;
  u.uShelterRect.value.set(sh.min_x, sh.min_y,
                           sh.max_x - sh.min_x, sh.max_y - sh.min_y);
  u.uHasShelter.value = 1;
}

// ── the material ────────────────────────────────────────────────────────────

function plantMaterial(opts = {}) {
  const mat = new THREE.MeshStandardMaterial({
    roughness: opts.roughness ?? 0.9,
    vertexColors: !!opts.vertexColors,
    side: opts.doubleSide ? THREE.DoubleSide : THREE.FrontSide,
    flatShading: !!opts.flatShading,
  });
  // A leafy shoot drawn as one card, cut to its leaves' outline (03d-woody.js).
  if (opts.cut) { mat.alphaMap = opts.cut.map; mat.alphaTest = opts.cut.test; }
  // Its leaves' relief, painted beside the mask (03d-woody.js, V4.34): the
  // colour is lifted by what "unchanged" is painted as.
  if (opts.cut && opts.cut.shade && typeof CARD_NEUTRAL !== 'undefined') {
    mat.map = opts.cut.shade; mat.color.setScalar(255 / CARD_NEUTRAL);
  }
  const strength = opts.wind || 0;
  mat.userData.sway = windGives(strength, opts.stiffness);        // how far it gives to the wind: who sits on it asks (21g-seats.js)
  // Bark round its own stem, where the geometry says where that is (02f-bark.js, V4.63).
  const wood = opts.wood || null;
  const detail = wood ? '' : (opts.detail || '');
  const dscale = opts.detailScale || 1.0;
  const damount = opts.detailAmount ?? 0.55;
  // Bark is a cylinder and its grain runs up the trunk; foliage has no axis
  // worth respecting and takes a triplanar blend instead.
  const cylindrical = detail.indexOf('bark') === 0;
  if (strength > 0 || detail) {
    mat.onBeforeCompile = (shader) => {
      if (detail) {
        shader.uniforms.uDetail = { value: detailTexture(detail) };
        // How fine its grain is, and how far it goes.
        shader.uniforms.uDetailAt = { value: [Number((cylindrical ? dscale * 3.0 : dscale).toFixed(3)), Number(damount.toFixed(3))] };
        // Object-space position + a per-instance offset, so the grain follows
        // the geometry (it does not swim when a plant sways or the camera
        // moves) but neighbouring copies of one archetype are not identical.
        shader.vertexShader = 'varying vec3 vDetailPos;\nvarying vec3 vDetailNrm;\n'
          + shader.vertexShader;
        shader.vertexShader = shader.vertexShader.replace(
          '#include <begin_vertex>',
          ['#include <begin_vertex>',
           '{',
           '  #ifdef USE_INSTANCING',
           '  vec3 dOff = vec3(instanceMatrix[3][0], instanceMatrix[3][1], instanceMatrix[3][2]);',
           '  #else',
           '  vec3 dOff = vec3(0.0);',
           '  #endif',
           '  vDetailPos = position + fract(dOff * 0.37) * 3.1;',
           '  vDetailNrm = normal;',
           '}'].join('\n'));
        shader.fragmentShader =
          'uniform sampler2D uDetail;\nuniform vec2 uDetailAt;\nvarying vec3 vDetailPos;\n'
          + 'varying vec3 vDetailNrm;\n' + shader.fragmentShader;
        const uv = cylindrical
          ? ['  vec2 dUV = vec2(atan(vDetailPos.x, vDetailPos.z) * 0.6,',
             '                  vDetailPos.y * uDetailAt.x);',
             '  float d = texture2D(uDetail, dUV).r;'].join('\n')
          // Triplanar: three planar samples blended on the surface normal. The
          // old cheap two-plane mix(xz, xy, 0.5) smeared on any face that faced
          // the third axis, which on a leaf card — a flat quad at an arbitrary
          // angle — is most of them, and the smear is exactly the streaking the
          // detail exists to avoid.
          : ['  vec3 dN = abs(normalize(vDetailNrm)) + 1e-5;',
             '  dN /= (dN.x + dN.y + dN.z);',
             '  float ds = uDetailAt.x;',
             '  float d = texture2D(uDetail, vDetailPos.yz * ds).r * dN.x',
             '          + texture2D(uDetail, vDetailPos.xz * ds).r * dN.y',
             '          + texture2D(uDetail, vDetailPos.xy * ds).r * dN.z;'].join('\n');
        shader.fragmentShader = shader.fragmentShader.replace(
          '#include <color_fragment>',
          ['#include <color_fragment>',
           '{',
           uv,
           // 0.5 in the texture is "unchanged"; the amount sets how far the
           // light and dark halves can pull the base colour.
           '  diffuseColor.rgb *= 1.0 + (d - 0.5) * 2.0 * uDetailAt.y;',
           '}'].join('\n'));
      }
    };
  }
  if (wood) {
    const before = mat.onBeforeCompile;
    mat.onBeforeCompile = (shader) => { before(shader); applyBark(shader, wood); };
  }
  if (strength > 0) {
    const withDetail = mat.onBeforeCompile;
    mat.onBeforeCompile = (shader) => {
      withDetail(shader);
      applyWindShader(shader, strength, opts.stiffness ?? 1.0, opts.host, '', opts.nods);
    };
  }
  // How a leaf is lit: light through it, shade only on the sky (01c-leaves.js).
  const trans = opts.translucency || 0, skin = opts.skin ? LEAF_SKIN[opts.skin] || LEAF_SKIN.matte : null;
  if (trans > 0) {
    const before = mat.onBeforeCompile;
    mat.onBeforeCompile = (shader) => { before(shader); applyLeafLight(shader, trans, skin, opts.bare); };
  }
  // A blade's own midrib, veins and fold, where its geometry says where each
  // vertex is on the leaf (01c-leaves.js, V4.34).
  const relief = !!opts.relief && typeof applyLeafRelief === 'function';
  if (relief) {
    const before = mat.onBeforeCompile;
    mat.onBeforeCompile = (shader) => { before(shader); applyLeafRelief(shader); };
  }
  // The cache key has to name every branch of the injection above, or three.js
  // reuses one compiled program for materials whose shaders differ. It names no
  // number: those are handed over, and materials that differ in them share one.
  if (strength > 0 || detail || trans > 0 || relief || wood) {
    mat.customProgramCacheKey = () =>
      'plant' + (strength > 0 ? '|s' : '') + (detail ? (cylindrical ? '|cyl' : '|tri') : '')
      + (trans > 0 ? '|t' : '') + (skin ? '|k' : '') + (relief ? '|r' : '') + (opts.host ? '|h' : '') + (wood ? '|w' + barkWords(wood).key : '');
  }
  return mat;
}

// ── per-class material caches ───────────────────────────────────────────────
// One material per (preset × surface class), built on first use. Plants are
// already bucketed into one InstancedMesh per archetype variant, so this is a
// single lookup per bucket and never a per-plant cost.
const _MAT_CACHE = {};

// `vc` is whether the GEOMETRY this will wear carries a colour attribute. It is
// not cosmetic: a baked GLB part ships COLOR_0 (grayscale AO) while the
// procedural fallback's bark has position and normal only, and a
// vertexColors:true material over geometry with no colour attribute renders
// black. The two paths have always needed two materials for this reason; the
// flag is what keeps that true now that the material is also per-surface-class.
// `relief`: the geometry carries each vertex's place on its leaf (V4.34): only
// then, because a geometry with no `uv` reads as all midrib.
function surfaceMaterial(preset, cls, vc, cut, relief) {
  if (cut && cut.sprig) return sprigMaterial(preset, cut);           // a leafy branch end's pictures (22f-spraylook.js)
  relief = !!relief && !STYLISED;
  const key = preset.key + '|' + cls + '|' + (vc ? 'c' : '') + (STYLISED ? '|s' : '')
    + (cut ? '|' + cut.key : '') + (relief ? '|r' : '');
  if (!_MAT_CACHE[key]) {
    _MAT_CACHE[key] = plantMaterial(Object.assign({}, preset, STYLISED
      // Stylised drops the whole surface layer: no bark grain, no leaf veining,
      // no stomatal band, and every face flat-shaded so the facets READ as
      // facets. Half-measures are what this mode exists to avoid — a procedural
      // vein pattern on a twenty-face icosahedron is neither a leaf nor a
      // confident abstraction, it is a smudge.
      ? { vertexColors: !!vc, detail: '', flatShading: true }
      : { vertexColors: !!vc,
          detail: relief ? '' : cls ? preset.detailKind + '.' + cls : preset.detailKind },
      // A blade that says where each point of it is has a leaf's own face, and its skin's shine (V4.84).
      relief && LEAF_SKIN[cls] ? { skin: cls, roughness: LEAF_SKIN[cls].rough } : {},
      { translucency: preset.translucency ?? LEAF_TRANSLUCENCY[preset.key] ?? 0, cut, relief }));
  }
  return _MAT_CACHE[key];
}

// ── Stylised (V2.34) ────────────────────────────────────────────────────────
// Detail level 0 stopped being "the same look with fewer triangles" and became a
// STYLE. The reason is an observation from the field: the faceted low-poly
// plants that V2.29–V2.33 replaced read BETTER than what came after them at the
// same distance — and that is not nostalgia, it is the uncanny valley. A faceted
// green mass is a confident abstraction; the eye accepts it as a diagram of a
// shrub and stops grading it. The moment geometry claims realism — real leaf
// blades, real bark grain — the eye starts comparing it to an actual plant, and
// everything still abstract (a 64-pixel unlit bloom, a straight stem) flips from
// "stylised" to "broken".
//
// So the two ends are each internally coherent rather than one being a degraded
// copy of the other: Stylised is diagrammatic all the way down, Lifelike is
// specific all the way down, and Balanced is the middle the app shipped. This
// also gives weak machines a real answer, which is what level 0 was for.
//
// Everything Stylised needs already existed — the procedural builders are the
// permanent GLB fallback and makeFoliageMass survived at one call site — so the
// mode is a switch, not a second renderer.
let STYLISED = false;
// Materials are cached per (preset × class × vertex-colour × style): two styles
// may stand beside each other (04-quality.js DETAIL, V4.90), and neither wears the
// other's.
function setStylised(on) { STYLISED = !!on; }
window.permaStylised = () => STYLISED;
