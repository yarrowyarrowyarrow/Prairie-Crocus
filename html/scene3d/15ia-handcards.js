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
  sides: 8,                 // pictures round the plant
  cols: 3, rows: 3,         // the sheet: the sides in order, then the view from above in the last place
  texel: 0.0035,            // metres a texel of a picture covers, where the largest picture allows: at three
                            // metres a screen 1,080 pixels tall shows 2.9 mm a pixel, and a picture much
                            // coarser than the screen is a blur (0.005 until V4.56). A model of blades a
                            // millimetre wide asks for less still: `card: { texel }`
  tile: [128, 192, 256, 384], // a picture's side in texels: the smallest that is fine enough
  soft: null,               // a picture's edge as a share of a pixel: null as the canvas allows, or true, or false
  edge: [0.15, 0.6],        // drawn so: the picture's cover from the first of these to the second is none to all
  shade: [0.25, 0.08],      // how much a picture darkens where the plant is thick, and over what share of its side that is judged
  alpha: 0.3,               // where it cannot be: a texel covered less than this share is not drawn
  mat: 2.5,                 // wider than this many times its height, a plant is the flat card alone
  flat: [0.34, 0.62],       // how far overhead the eye is (0 level, 1 above) as the flat card comes in
  up: [0.72, 0.92],         // and as the upright one goes
  matUp: [0.2, 0.45],       // a mat's upright card goes sooner: from above a mat is its flat card
  sky: 2.8, ground: 0.5,    // the even sky: its strength (π would leave a colour as it is), and the ground's share
  gain: 1.93,               // what the card's light is multiplied by, so that it is as bright as the whole plant
  sun: 0.55,                // the share of the sun's light a plant's parts take, facing every way as they do
  slab: 0.3,                // a mat's upright picture holds only what is within this share of its radius of the middle
  keep: 48,                 // sheets kept; the oldest go
};
const _HAND_CARDS = new Map();          // key -> {geo, mat, tex, used}
let _hdCardRT = null, _hdCardScene = null, _hdCardUsed = 0;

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

// The card material: lit as a level surface, its upright card turned to the
// eye and given the picture from that side; drawn by the picture's cover
// (`soft`), or cut out by it.
function _hdCardMaterial(tex, soft) {
  const mat = new THREE.MeshLambertMaterial(soft ? { map: tex, alphaToCoverage: true }
                                                 : { map: tex, alphaTest: HAND_CARD.alpha });
  // The picture is taken a little under its true colours, so that a pale leaf
  // or a white petal is not flattened against the top of what a sheet can
  // hold, and the card is brightened by as much when it is lit. (Taken bright
  // and lit dim, which was the first try, pale leaves went yellow and pink
  // petals white: the yard's sheet showed it.)
  mat.color.setScalar(HAND_CARD.gain);
  const f = (v) => Number(v).toFixed(4), C = HAND_CARD;
  mat.onBeforeCompile = (shader) => {
    shader.vertexShader = 'attribute float aGone;\nattribute float aFlat;\nvarying float vHandShow;\n'
      + shader.vertexShader.replace(
        '#include <uv_vertex>',
        ['#include <uv_vertex>',
         'vHandShow = 1.0;',
         '#ifdef USE_INSTANCING',
         // Where the eye is from the plant's middle, and how far overhead.
         '  vec3 hdMid = ( modelMatrix * instanceMatrix * vec4( 0.0, 0.5, 0.0, 1.0 ) ).xyz;',
         '  vec3 hdTo = cameraPosition - hdMid;',
         '  float hdUp = abs( normalize( hdTo ).y );',
         '  if ( aFlat > 1.5 ) vHandShow = 1.0;',
         '  else if ( aFlat > 0.5 ) vHandShow = smoothstep( ' + f(C.flat[0]) + ', ' + f(C.flat[1]) + ', hdUp );',
         '  if ( aFlat < 0.5 || aFlat > 2.5 ) {',
         '    vHandShow = aFlat > 2.5 ? 1.0 - smoothstep( ' + f(C.matUp[0]) + ', ' + f(C.matUp[1]) + ', hdUp )',
         '      : 1.0 - smoothstep( ' + f(C.up[0]) + ', ' + f(C.up[1]) + ', hdUp );',
         // The picture taken from nearest where the eye is, in the plant's own turn.
         '    vec3 hdX = normalize( ( modelMatrix * vec4( instanceMatrix[ 0 ].xyz, 0.0 ) ).xyz );',
         '    vec3 hdZ = normalize( ( modelMatrix * vec4( instanceMatrix[ 2 ].xyz, 0.0 ) ).xyz );',
         '    float hdAz = atan( dot( hdTo, hdZ ), dot( hdTo, hdX ) );',
         '    float hdJ = mod( floor( ( hdAz - 1.5707963 ) / ' + f(2 * Math.PI / C.sides) + ' + 0.5 ), ' + f(C.sides) + ' );',
         '    vMapUv = ( vec2( mod( hdJ, ' + f(C.cols) + ' ), floor( hdJ / ' + f(C.cols) + ' ) ) + vMapUv ) / vec2( '
           + f(C.cols) + ', ' + f(C.rows) + ' );',
         '  }',
         '#endif'].join('\n')
      ).replace(
        '#include <begin_vertex>', '#include <begin_vertex>\ntransformed *= 1.0 - aGone;'
      ).replace(
        '#include <project_vertex>',
        ['#ifdef USE_INSTANCING',
         '  vec4 mvPosition;',
         '  if ( aFlat > 0.5 && aFlat < 2.5 ) {',
         '    mvPosition = modelViewMatrix * instanceMatrix * vec4( transformed, 1.0 );',
         '  } else {',
         // Upright: on the plant's axis at this height, then out level and square to the eye.
         '    vec4 hdAt = modelMatrix * instanceMatrix * vec4( 0.0, transformed.y, 0.0, 1.0 );',
         '    vec3 hdR = vec3( hdTo.z, 0.0, - hdTo.x );',
         '    float hdL = length( hdR );',
         '    hdR = hdL > 0.00001 ? hdR / hdL : vec3( 1.0, 0.0, 0.0 );',
         '    hdAt.xyz += hdR * transformed.x * length( ( modelMatrix * vec4( instanceMatrix[ 0 ].xyz, 0.0 ) ).xyz );',
         '    mvPosition = viewMatrix * hdAt;',
         '  }',
         '  gl_Position = projectionMatrix * mvPosition;',
         '#else',
         '  #include <project_vertex>',
         '#endif'].join('\n')
      ).replace(
        '#include <worldpos_vertex>',
        ['#include <worldpos_vertex>',
         // Sun or shade for the whole plant, read at its top.
         '#if defined( USE_SHADOWMAP ) && defined( USE_INSTANCING )',
         '  worldPosition = modelMatrix * instanceMatrix * vec4( 0.0, 1.0, 0.0, 1.0 );',
         '#endif'].join('\n'));
    handCardLit(shader);
    shader.fragmentShader = 'varying float vHandShow;\n' + shader.fragmentShader.replace(
      '#include <alphatest_fragment>',
      ['#include <alphatest_fragment>',
       '#ifdef ALPHA_TO_COVERAGE',
       // Several samples a pixel: the picture's cover, less where the card is
       // going or coming, is the share of them drawn.
       '  diffuseColor.a = clamp( ( diffuseColor.a - ' + f(C.edge[0]) + ' ) / ' + f(C.edge[1] - C.edge[0]) + ', 0.0, 1.0 ) * vHandShow;',
       '  if ( diffuseColor.a < 0.02 ) discard;',
       '#else',
       // One sample: thinned through a screen of dots where it is going or coming.
       '  if ( vHandShow < 0.999 ) {',
       '    float hdDot = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );',
       '    if ( vHandShow <= hdDot ) discard;',
       '  }',
       '#endif'].join('\n'));
  };
  mat.customProgramCacheKey = () => (soft ? 'hand-card-soft' + C.edge.join('-') : 'hand-card');
  return mat;
}

// A card lit as a plant is and not as the ground is: a plant's parts face
// every way, so its picture is lit level, where the sky's light and the
// ground's count alike, and turned from the sun's side just far enough to
// take a fixed share of it wherever it stands. Its own function since V4.57:
// a picture of a part of a tree or a shrub (22k-woodyparts.js) is lit by the
// same rule.
function handCardLit(shader) {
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
     '    float hdA = min( 1.0, ' + Number(HAND_CARD.sun).toFixed(4) + ' / hdLen );',
     '    normal = normalize( hdLevel * hdA + cross( hdUpV, hdLevel ) * sqrt( 1.0 - hdA * hdA ) );',
     '  }',
     '#endif'].join('\n'));
}

// The cards' own geometry, in the model's units (heights): one upright card
// through the plant's axis, which the material turns to the eye, and one
// flat at `lie`. Every normal points up. `aFlat` says which a
// vertex is of: 0 upright, 1 flat, and for a mat 3 upright and 2 flat. An upright vertex's uv is its place in whichever picture the
// material chooses; a flat one's is its place on the sheet.
function _hdCardGeometry(R, y0, y1, lie, px, mat) {
  const pos = [], uv = [], nrm = [], idx = [], flat = [], C = HAND_CARD;
  const m = 2 / px;                              // texels kept clear of the next picture
  const quad = (corners, kind, at) => {          // corners in order: u0v0, u1v0, u1v1, u0v1
    const base = pos.length / 3, where = [[0, 0], [1, 0], [1, 1], [0, 1]];
    corners.forEach((p, i) => {
      const u = m + where[i][0] * (1 - 2 * m), v = m + where[i][1] * (1 - 2 * m);
      pos.push(p[0], p[1], p[2]);
      nrm.push(0, 1, 0);
      flat.push(kind);
      uv.push(at ? (at[0] + u) / C.cols : u, at ? (at[1] + v) / C.rows : v);
    });
    idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
  };
  quad([[-R, y0, 0], [R, y0, 0], [R, y1, 0], [-R, y1, 0]], mat ? 3 : 0, null);
  quad([[-R, lie, R], [R, lie, R], [R, lie, -R], [-R, lie, -R]], mat ? 2 : 1,
       [C.sides % C.cols, Math.floor(C.sides / C.cols)]);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(nrm), 3));
  g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2));
  g.setAttribute('aFlat', new THREE.BufferAttribute(new Float32Array(flat), 1));
  g.setIndex(idx);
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

// Photograph the whole model onto one sheet: the sides in order, each from
// where the eye would stand to see it, then the view from above in the last
// place. Returns a texture, or null where the renderer cannot (a lost
// context; a page with none).
function _hdCardPicture(whole, surf, leafCol, R, y0, y1, px, mat, soft) {
  if (typeof renderer === 'undefined' || !renderer) return null;
  const C = HAND_CARD, W = px * C.cols, H = px * C.rows;
  if (!_hdCardRT || _hdCardRT.width !== W || _hdCardRT.height !== H) {
    if (_hdCardRT) _hdCardRT.dispose();
    _hdCardRT = new THREE.WebGLRenderTarget(W, H, { samples: 4, depthBuffer: true });
    _hdCardRT.texture.colorSpace = THREE.SRGBColorSpace;
  }
  if (!_hdCardScene) {
    _hdCardScene = new THREE.Scene();
    const sky = new THREE.HemisphereLight(0xffffff, 0xffffff, C.sky);
    sky.groundColor.setScalar(C.ground);
    _hdCardScene.add(sky);
  }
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
  const cam = new THREE.OrthographicCamera(-R, R, y1, y0, 0.01, 8 * R + 8), mid = (y0 + y1) / 2;
  let pixels = null;
  try {
    renderer.shadowMap.autoUpdate = false;
    renderer.autoClear = true;
    // The ground of the picture is the leaf's own colour and wholly clear, so
    // an edge thinned by distance fades to leaf and not to black.
    renderer.setClearColor(leafCol, 0);
    rt.scissorTest = true;
    for (let k = 0; k <= C.sides; k++) {
      const x = (k % C.cols) * px, y = Math.floor(k / C.cols) * px;
      rt.viewport.set(x, y, px, px); rt.scissor.set(x, y, px, px);
      if (k === C.sides) {
        cam.left = -R; cam.right = R; cam.top = R; cam.bottom = -R;
        cam.up.set(0, 0, -1); cam.position.set(0, y1 + 4 * R + 4, 0); cam.lookAt(0, 0, 0);
      } else {
        const a = k * 2 * Math.PI / C.sides;
        cam.left = -R; cam.right = R; cam.top = y1 - mid; cam.bottom = y0 - mid;
        cam.up.set(0, 1, 0);
        cam.position.set(-Math.sin(a) * (4 * R + 4), mid, Math.cos(a) * (4 * R + 4)); cam.lookAt(0, mid, 0);
      }
      // A mat from the side is a hedge if every shoot in it is in the picture:
      // only the band through its middle is, and the flat card is the rest.
      const slab = mat && k < C.sides ? R * C.slab : 0;
      cam.near = slab ? 4 * R + 4 - slab : 0.01; cam.far = slab ? 4 * R + 4 + slab : 8 * R + 8 + y1;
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
  handCardShade(pixels, W, H, px, C.shade[0], C.shade[1]);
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
// the plant drawn whole is darkest there. So each picture of the sheet (`px`
// texels a side) is darkened by how covered it is round about: the mean cover
// within `reach` of the picture's side, squared, times `most`. A thin edge or
// a lone stem keeps its colour; the heart of a dense plant loses up to `most`.
// In place, on the colours only.
function handCardShade(pixels, width, height, px, most, reach) {
  if (!(most > 0)) return pixels;
  const r = Math.max(1, Math.round(px * reach)), n = 2 * r + 1;
  const row = new Float32Array(px), dens = new Float32Array(px * px);
  for (let ty = 0; ty + px <= height; ty += px) {
    for (let tx = 0; tx + px <= width; tx += px) {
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
          const d = row[y] / 255, k = 1 - most * d * d, i = ((ty + y) * width + tx + x) * 4;
          pixels[i] *= k; pixels[i + 1] *= k; pixels[i + 2] *= k;
        }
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

// The cards for one kind of plant as it is drawn now, or null: cards off, or
// no picture could be taken. `b` is 15j's bucket.
function handCardsFor(b, leafCol) {
  if (!HAND_CARD.on) return null;
  const soft = _hdCardSoft();
  const key = [b.model.key, b.stage, b.mh.toFixed(2), b.mw.toFixed(2), b.surf, leafCol.getHexString(),
               soft ? 'soft' + HAND_CARD.edge.join('-') : 'cut', HAND_CARD.shade.join('-')].join('|');
  let c = _HAND_CARDS.get(key);
  if (!c) {
    const whole = handGeometry(b.model, b.stage, 0, 2, b.mh, b.mw);
    const [R, y0, y1] = _hdCardBounds(whole);
    if (!(R > 0) || !(y1 > y0)) return null;
    // A picture's side: fine enough for the longer of its two spans, in metres.
    const span = Math.max(2 * R, y1 - y0) * b.mh, sizes = HAND_CARD.tile;
    const texel = (b.model.card && b.model.card.texel) || HAND_CARD.texel;
    const px = sizes.find((n) => span / n <= texel) || sizes[sizes.length - 1];
    const mat = 2 * R > HAND_CARD.mat * (y1 - y0);
    const tex = _hdCardPicture(whole, b.surf, leafCol, R, y0, y1, px, mat, soft);
    if (!tex) return null;
    // The flat card lies where a plant is fullest seen from above: most of
    // the way up it, and for a mat two thirds.
    c = { geo: _hdCardGeometry(R, y0, y1, y0 + (y1 - y0) * (mat ? 0.66 : 0.85), px, mat),
          mat: _hdCardMaterial(tex, soft), tex: tex, px: px, key: key, flatOnly: mat, soft: soft };
    _HAND_CARDS.set(key, c);
    if (_HAND_CARDS.size > HAND_CARD.keep) {
      let old = null;
      for (const v of _HAND_CARDS.values()) if (v !== c && (!old || v.used < old.used)) old = v;
      if (old) { old.geo.dispose(); old.mat.dispose(); old.tex.dispose(); _HAND_CARDS.delete(old.key); }
    }
  }
  c.used = ++_hdCardUsed;
  return c;
}

// For a probe: each sheet's size and the share of it that is covered.
function handCardsNow() {
  const out = [], cut = Math.round(HAND_CARD.alpha * 255);
  for (const c of _HAND_CARDS.values()) {
    const d = c.tex.image.data;
    let n = 0;
    for (let i = 3; i < d.length; i += 4) if (d[i] >= cut) n++;
    out.push({ key: c.key, side: c.px, cover: n / (d.length / 4), flat: !!c.flatOnly, copies: c.tex.mipmaps.length,
               soft: !!c.soft });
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
