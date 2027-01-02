// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.

// ── One flower sharp, and the garden behind it soft (V5.45, F366) ───────────
// Design principle P5 (perception is constructed, not received) — see
// docs/DESIGN_PHILOSOPHY.md.
//
// A photograph of a flower is known by this before by anything else: the flower is
// sharp and what is behind it is a wash of its colours. To the eye of an insect that
// hangs before one, every blade of the far bed was as sharp as the petal at its nose.
// The owner's answer, asked on 20 December 2026: "try".
//
// It is the Fly door's alone, and has no button. What one flies at is
// worked out (softAt): the nearest plant in the middle of the picture, or the
// flower that the autopilot is on its way to. **Only what lies behind it goes soft**, the
// more the farther behind and the nearer one is, as with a lens; what is before it, and
// it itself, are drawn as they always were, dot for dot. So to take the wrong plant for
// what is meant costs a little softness and never the flower itself. Where nothing is
// within SOFT.far it is nothing at all, and the frame is drawn as in every other door.
//
// How a frame is drawn then:
//
//   1. the yard, as ever, but onto a picture of its own that keeps how far off each dot is.
//      It says that it is the screen (`isXRRenderTarget`, as 10d-cometo.js's does), so each
//      surface is drawn with the program it has. Last of all comes `cut`, which writes into
//      each dot how much of it stands before what goes soft (its alpha: a dot is four, and
//      the card asks the depth of each);
//   2. what is behind, at half the size, each dot with how far it is to be spread (`half`),
//      spread over a disc (`wide`) and evened out (`even`). A dot that is sharp gives
//      nothing to it, or every petal had a glow of its own colour round it;
//   3. the two laid together on the screen, with the depths (`join`);
//   4. and over them, sharp, what belongs to the flight and not to the garden: the insect one
//      flies as, the lights on its flowers and the name of the one ahead. Its wings say
//      nothing of how far off they are, and a name that is out of focus is none.
//
// It comes as the flyer slows down and goes as it sets out, so the way is always seen clear. It is
// the first thing a computer that cannot keep up gives up (28-adapt.js), and is not begun where
// there is no graphics card.

const SOFT = {
  on: !(window.permaRenderer && window.permaRenderer.software),      // not without a graphics card, nor where one cannot keep up (28-adapt.js)
  near: 0.7, far: 9,        // m: what one flies at is never taken for nearer, and past `far` all is sharp
  behind: 1.25,             // times as far as it, and a hand: there it begins
  most: 0.0125,             // how far a dot is spread, of the picture's height, by one a metre off, behind which there is nothing
  cap: 0.016,               // and at the most
  ease: 0.3,                // s in which the eye settles on another
  slow: [1.5, 3.5],         // m/s: on its way (BEE_SPEED, 06-fly.js) all is sharp, and as it slows down before a flower the rest goes soft
  look: 120,                // ms from one look for what is ahead to the next
  least: 0.6,               // dots: less than this is not worth a drawing
  taps: 28,                 // how many dots of the half picture each of the soft one is made of
};
let _sf = null;                          // its pictures and its sheets, while there are any
let _sfCan = true;                       // false on a card that will not
const _sfAhead = { at: -1e9, u: 0, to: 0, was: 0 };      // one over how far off it is: as it is seen now, and as it was found
const _sfD = new THREE.Vector3(), _sfSize = new THREE.Vector2();

// How far off is what one flies at, in metres (Infinity: nothing is ahead).
function softAt() {
  const eye = camera.position, sc = lastSceneObj;
  if (beeAuto) return eye.distanceTo(beeAuto.pos);
  camera.getWorldDirection(_sfD);
  const flat = Math.max(1e-3, Math.hypot(_sfD.x, _sfD.z));
  let best = _sfD.y < -0.02 ? (eye.y - groundAtCamera()) / -_sfD.y : Infinity;
  for (const p of sc && sc.plants || []) {
    const dx = p.x - eye.x, dz = -p.y - eye.z, to = (dx * _sfD.x + dz * _sfD.z) / flat;
    if (to < 0 || to > SOFT.far + 1 || !standing(p)) continue;
    // The part of it that is nearest to where one looks: of a tree its stem, for its crown is overhead.
    const h = bodyHeightOf(p), foot = terrainHeightAt(p.x, p.y, lastTerrain), wide = Math.min(0.5, h > 2.5 ? 0.2 : 0.5 * (p.canopy_m || 0.3));
    const dy = Math.min(foot + h, Math.max(foot + (h > 2.5 ? 0 : 0.25 * h), eye.y + _sfD.y / flat * to)) - eye.y;
    const along = dx * _sfD.x + dy * _sfD.y + dz * _sfD.z, off = Math.sqrt(Math.max(0, dx * dx + dy * dy + dz * dz - along * along));
    if (along > 0 && off < 0.7 * wide + 0.12 * along) best = Math.min(best, along - 0.5 * wide);
  }
  return best;
}
// Whether it is done at all: in Fly, and not of a yard that is drawn as a drawing (Stylised).
function _sfMay() { return SOFT.on && _sfCan && beeMode && QUALITY > 0; }
// How far a dot that lies endlessly far behind is spread, in dots of the picture (0: everything is in focus).
function softBy(now) {
  if (!_sfMay() || !lastSceneObj || !designGroup) { _sfAhead.at = -1e9; _sfAhead.u = 0; return 0; }
  if (now - _sfAhead.at > SOFT.look) { _sfAhead.to = 1 / Math.max(SOFT.near, softAt()); _sfAhead.at = now; }
  _sfAhead.u += (_sfAhead.to - _sfAhead.u) * (1 - Math.exp(-Math.min(0.1, (now - _sfAhead.was) / 1000) / SOFT.ease));
  _sfAhead.was = now;
  const tall = renderer.getDrawingBufferSize(_sfSize).y, slow = 1 - THREE.MathUtils.smoothstep(beeVel.length(), SOFT.slow[0], SOFT.slow[1]);
  const by = tall * slow * Math.min(SOFT.cap, SOFT.most * Math.max(0, _sfAhead.u - 1 / SOFT.far));
  return by < SOFT.least ? 0 : by;
}

// ── the sheets ──────────────────────────────────────────────────────────────
const _SF_HEAD = 'precision highp float;\nprecision highp int;\nout vec4 dot_;\n';
// How much of the most a dot is spread, by its depth: uEye is (near * far, far, far - near), uFrom where it begins.
const _SF_BEHIND = 'uniform sampler2D tDeep;\nuniform vec3 uEye;\nuniform float uFrom;\n'
  + 'float behind(ivec2 at) { float z = uEye.x / (uEye.y - texelFetch(tDeep, at, 0).r * uEye.z); return clamp(1.0 - uFrom / z, 0.0, 1.0); }\n';
// (Light is added as light and not as the numbers it is written in: squared and back is near enough.)
const _SF_SHEETS = {
  // Into the yard's own picture, over all of it: nothing of a dot's colour, and as its alpha 1 (01-core.js's closeTheCanvas, just before), or 0
  // for each of its four that lies farther off than uCut.
  cut: 'void main() { dot_ = vec4(0.0); }',
  // Half the size: of each four dots those that are behind, and how far they are to be spread. None, and it is a hole: nothing is taken from it.
  // (Nor from one along an edge, which is of two things: a red petal would have a red glow round it.)
  half: _SF_BEHIND + `uniform sampler2D tSharp;
void main() {
  ivec2 at = 2 * ivec2(gl_FragCoord.xy), last = textureSize(tSharp, 0) - 1;
  vec4 sum = vec4(0.0);
  float n = 0.0;
  for (int i = 0; i < 4; i++) {
    ivec2 a = min(at + ivec2(i & 1, i >> 1), last);
    float by = behind(a);
    vec4 c = texelFetch(tSharp, a, 0);
    if (by > 0.0 && abs(c.a - 0.5) > 0.4) { sum += vec4(c.rgb * c.rgb, by); n += 1.0; }
  }
  dot_ = n > 0.0 ? vec4(sqrt(sum.rgb / n), max(sum.a / n, 0.004)) : vec4(0.0);
}`,
  // Each dot is made of what is spread as far as to it, and of nothing that is spread farther than it is itself: what is
  // far behind does not run over what is a little behind.
  wide: `uniform sampler2D tHalf;
uniform float uWide;
uniform vec2 uTaps[TAPS];
void main() {
  vec4 me = texelFetch(tHalf, ivec2(gl_FragCoord.xy), 0);
  float mine = me.a * uWide;
  vec4 sum = vec4(me.rgb * me.rgb, 1.0);
  for (int i = 0; i < TAPS; i++) {
    vec2 off = uTaps[i] * mine;
    vec4 c = texelFetch(tHalf, ivec2(gl_FragCoord.xy + off), 0);
    float w = c.a > 0.0 ? clamp(c.a * uWide - length(off) + 1.0, 0.0, 1.0) : 0.0;
    sum += vec4(c.rgb * c.rgb * w, w);
  }
  dot_ = me.a > 0.0 ? vec4(sqrt(sum.rgb / sum.a), me.a) : vec4(0.0);
}`,
  // And once more, a third as far: the disc above is made of a few dots, and a white petal before a dark hedge would be as
  // many. What lies beside a hole reaches a dot into it, for the last sheet asks between the dots.
  even: `uniform sampler2D tHalf;
uniform float uWide;
uniform vec2 uTaps[TAPS];
void main() {
  float mine = max(1.0, 0.4 * texelFetch(tHalf, ivec2(gl_FragCoord.xy), 0).a * uWide);
  vec4 sum = vec4(0.0);
  for (int i = 0; i < TAPS; i += 2) {
    vec4 c = texelFetch(tHalf, ivec2(gl_FragCoord.xy + uTaps[i] * mine), 0);
    if (c.a > 0.0) sum += vec4(c.rgb * c.rgb, 1.0);
  }
  dot_ = sum.a > 0.0 ? vec4(sqrt(sum.rgb / sum.a), 1.0) : vec4(0.0);
}`,
  // The two on the screen. The dots along the edge of something sharp are part of it and part of the garden behind, which is how an
  // edge is smooth, and only the garden's part goes soft: left as they were, every stem had a seam of the sharp garden along it. How
  // much of each there is the card has said (`cut`). What its own colour is there is read from the dots about it: from those that
  // are all of it, and where there are none (a stem no wider than a dot), from how the colour goes with the share.
  join: _SF_BEHIND + `uniform sampler2D tSharp, tSoft;
uniform float uBy;
in vec2 vAt;
float much(ivec2 at) { return smoothstep(0.35, 1.6, behind(at) * uBy); }
void main() {
  ivec2 at = ivec2(gl_FragCoord.xy), last = textureSize(tSharp, 0) - 1;
  vec4 c = texelFetch(tSharp, at, 0), wash = texture(tSoft, vAt);
  vec3 soft = wash.rgb / max(wash.a, 0.001);
  float by = wash.a > 0.001 ? much(at) : 0.0;
  if (abs(c.a - 0.5) < 0.4 && wash.a > 0.001) {
    vec4 all = vec4(0.0);
    vec3 one = vec3(0.0), two = vec3(0.0);
    float aa = 0.0, ab = 0.0, bb = 0.0;
    for (int i = 0; i < 9; i++) {
      ivec2 a = clamp(at + ivec2(i % 3 - 1, i / 3 - 1), ivec2(0), last);
      vec4 k = texelFetch(tSharp, a, 0);
      float f = 1.0 - k.a;
      if (k.a > 0.9) all += vec4(k.rgb, 1.0);
      one += k.a * k.rgb; two += f * k.rgb; aa += k.a * k.a; ab += k.a * f; bb += f * f;
      by = max(by, much(a));
    }
    float d = aa * bb - ab * ab;
    vec3 own = all.a > 0.0 ? all.rgb / all.a : d > 0.01 ? clamp((bb * one - ab * two) / d, 0.0, 1.0) : c.rgb;
    soft = mix(soft, own, c.a);
  }
  dot_ = vec4(mix(c.rgb, soft, by), 1.0);
  gl_FragDepth = texelFetch(tDeep, at, 0).r;
}`,
};
let _sfLooks = null;
function softLooks() {
  if (_sfLooks) return Object.values(_sfLooks);
  const taps = Array.from({ length: SOFT.taps }, (_, i) => { const a = 2.39996 * i, r = Math.sqrt((i + 0.5) / SOFT.taps); return new THREE.Vector2(r * Math.cos(a), r * Math.sin(a)); });
  const U = { tSharp: { value: null }, tDeep: { value: null }, tHalf: { value: null }, tSoft: { value: null }, uEye: { value: new THREE.Vector3() }, uFrom: { value: 1 },
    uBy: { value: 1 }, uWide: { value: 1 }, uTaps: { value: taps }, uCut: { value: 0 } };
  _sfLooks = {};
  for (const [name, text] of Object.entries(_SF_SHEETS)) {
    const own = Object.fromEntries(Object.entries(U).filter(([u]) => new RegExp('\\b' + u + '\\b').test(text)));
    _sfLooks[name] = new THREE.RawShaderMaterial({
      glslVersion: THREE.GLSL3, defines: { TAPS: SOFT.taps }, uniforms: own, depthTest: name === 'join', depthWrite: name === 'join', depthFunc: THREE.AlwaysDepth, toneMapped: false,
      vertexShader: 'in vec3 position;\nout vec2 vAt;\nvoid main() { vAt = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: _SF_HEAD + text });
  }
  const cut = _sfLooks.cut;
  cut.uniforms = { uCut: U.uCut };
  cut.vertexShader = 'in vec3 position;\nuniform float uCut;\nvoid main() { gl_Position = vec4(position.xy, uCut, 1.0); }';
  Object.assign(cut, { transparent: true, depthTest: true, depthFunc: THREE.LessDepth, blending: THREE.CustomBlending,
                       blendSrc: THREE.ZeroFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.ZeroFactor });
  _sfLooks.half.userData.U = U;
  return Object.values(_sfLooks);
}
function _sfStage() {
  const size = renderer.getDrawingBufferSize(_sfSize), w = Math.max(2, size.x), h = Math.max(2, size.y);
  if (_sf && _sf.w === w && _sf.h === h) return _sf;
  softAway();
  softLooks();
  const yard = new THREE.WebGLRenderTarget(w, h, { samples: 4, generateMipmaps: false, depthTexture: new THREE.DepthTexture(w, h, THREE.UnsignedIntType) });
  yard.texture.internalFormat = 'RGBA8'; yard.texture.colorSpace = renderer.outputColorSpace;
  const small = () => new THREE.WebGLRenderTarget((w + 1) >> 1, (h + 1) >> 1, { depthBuffer: false, generateMipmaps: false });
  const sheet = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)));
  const paper = new THREE.Scene(), over = new THREE.Scene(), cut = new THREE.Group(), last = new THREE.Mesh(sheet.geometry, _sfLooks.cut);
  sheet.frustumCulled = last.frustumCulled = false; paper.add(sheet); over.matrixWorldAutoUpdate = false;
  cut.renderOrder = 1e9; cut.add(last); last.raycast = () => {};                    // (after everything there is in the yard)
  last.onBeforeRender = closeTheCanvas;
  return (_sf = { w: w, h: h, yard: yard, a: small(), b: small(), sheet: sheet, paper: paper, over: over, cut: cut, cam: new THREE.Camera(), sure: false });
}
// Their room on the graphics card is given back (the Fly door is left, or the window has another size).
function softAway() {
  if (!_sf) return;
  _sf.yard.depthTexture.dispose();
  for (const t of [_sf.yard, _sf.a, _sf.b]) t.dispose();
  _sf.sheet.geometry.dispose();
  _sf = null;
}

// ── a frame ─────────────────────────────────────────────────────────────────
// From the loop (08-modes.js), in place of its own drawing: true where it has been drawn.
function softFrame(now) {
  const by = softBy(now);
  if (!by) { if (!_sfMay()) softAway(); return false; }
  const r = renderer, info = r.info.render, auto = r.autoClear, shadows = r.shadowMap.autoUpdate, sum = { calls: 0, triangles: 0, points: 0, lines: 0 };
  const count = () => { for (const k in sum) sum[k] += info[k]; };
  // What belongs to the flight is not in the garden's picture, nor what falls between it and the eye. (A far light is.)
  const shown = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
  const mine = [beeAvatar, beeNameSprite, ...beeBursts.map((b) => b.pts), ...FALLING].filter((o) => o && shown(o));
  const lights = beaconGroup && shown(beaconGroup) ? beaconGroup.getObjectByName('markers') : null, from = SOFT.behind / _sfAhead.u + 0.1;
  let done = false;
  try {
    const s = _sfStage(), look = _sfLooks, U = look.half.userData.U, gl = r.getContext();
    if (!s.sure) for (let i = 0; i < 8 && gl.getError(); i++);
    // (What is spread by less than a dot is as good as sharp: what lies nearer than where that ends is before, in `cut`.)
    const near = camera.near, far = camera.far, ends = by > 1 ? from / (1 - 0.95 / by) : far;
    U.uCut.value = ends < far ? 2 * (far - near * far / ends) / (far - near) - 1 : 1;
    for (const o of mine) o.visible = false;
    markersSoft(from, 1);
    s.yard.isXRRenderTarget = true;
    r.setRenderTarget(s.yard);
    scene.children.push(s.cut);
    try { r.render(scene, camera); } finally { scene.children.splice(scene.children.indexOf(s.cut), 1); s.yard.isXRRenderTarget = false; for (const o of mine) o.visible = true; }
    count();
    if (!s.sure) { if (gl.getError() || gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error('the card will not'); s.sure = true; }
    const wide = by / 2;
    U.tSharp.value = s.yard.texture; U.tDeep.value = s.yard.depthTexture;
    U.uEye.value.set(camera.near * camera.far, camera.far, camera.far - camera.near); U.uFrom.value = from; U.uBy.value = by; U.uWide.value = wide;
    r.autoClear = false; r.shadowMap.autoUpdate = false;
    const lay = (name, half, to) => { s.sheet.material = look[name]; U.tHalf.value = half; r.setRenderTarget(to); r.render(s.paper, s.cam); count(); };
    lay('half', null, s.a);
    lay('wide', s.a.texture, s.b);
    lay('even', s.b.texture, s.a);
    U.tSoft.value = s.a.texture;
    lay('join', null, null);
    done = true;
    if (lights) mine.push(lights);
    if (mine.length) {
      for (const k of ['fog', 'environment', 'environmentIntensity', 'environmentRotation']) s.over[k] = scene[k];
      markersSoft(from, 2);
      s.over.children = [hemi, sun, ...mine];
      r.render(s.over, camera); count();
    }
  } catch (e) {
    _sfCan = false;
    console.warn('[scene3d] no soft background: ' + e);
  } finally {
    r.setRenderTarget(null); r.autoClear = auto; r.shadowMap.autoUpdate = shadows;
    markersSoft(0, 0);
    if (_sf) _sf.over.children = [];
    if (!_sfCan) softAway();
    if (done) Object.assign(info, sum);
  }
  return done;
}
// Whether it is being drawn so now (28-adapt.js, which may have to give it up; a probe).
function softNow() { return !!_sf; }
