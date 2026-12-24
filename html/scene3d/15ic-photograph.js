// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── The camera a far picture is taken with (V4.54; one pass since V4.86, F396) ──
//
// A plant past a few metres is a picture of its own whole model: a herb's sheet
// of sixteen (15ia-handcards.js), a branch end's (22f-spraylook.js), a flower's
// or a cone's on its shrub (22k-woodyparts.js). All of them are taken here.
//
// Until V4.86 each side was a render of its own, and after each the graphics
// card brought its four samples a pixel down to one over the whole sheet,
// sixteen times for one sheet; then both sheets were read back, which waits for
// the card to finish everything it was asked for, halved in script, and sent
// up again. A month of a garden is a hundred sheets. Now:
//
//   * the views are drawn in **one pass** (THREE.ArrayCamera: a camera a view,
//     each in its own part of the sheet), and brought down once;
//   * the sheet **stays on the card**: copied from the target it was drawn on
//     to a texture of its own, and the facings halved by a shader. The rule is
//     the script's, to the last bit: tests/test_quick_scene.py reads both.
//
// So nothing waits, and a sheet has no copy in the page's memory. Two things
// follow. A probe that asks what is in one reads it back (handPhotoPixels),
// which waits. And if the graphics card is taken away (a driver restarted, a
// laptop woken), three.js sends back up everything that has a copy, and the
// sheets have none: they are thrown away and taken again (28h-quick.js).

// `targets`: how many sizes of sheet are kept ready to draw on. `taken`: pictures so far (28g-ahead.js keeps the card in step by it).
const HAND_PHOTO = { samples: 4, targets: 4, taken: 0 };
const _hdTargets = new Map();                    // 'W|H' -> {rt, half}, the last used last
let _hdCardScene = null, _hdHalver = null, _hdReader = null;

function _hdTarget(W, H) {
  const key = W + '|' + H;
  let t = _hdTargets.get(key);
  _hdTargets.delete(key);
  if (!t) {
    const rt = new THREE.WebGLRenderTarget(W, H, { samples: HAND_PHOTO.samples, depthBuffer: true, count: 2 });
    rt.textures[0].colorSpace = THREE.SRGBColorSpace;
    for (const tex of rt.textures) { tex.minFilter = tex.magFilter = THREE.NearestFilter; }
    t = { rt: rt, half: new THREE.WebGLRenderTarget(W >> 1, H >> 1, { depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }) };
  }
  _hdTargets.set(key, t);
  for (const [old, o] of _hdTargets) {
    if (_hdTargets.size <= HAND_PHOTO.targets) break;
    o.rt.dispose(); o.half.dispose(); _hdTargets.delete(old);
  }
  return t;
}
// What was drawn on: tens of megabytes a size, and nothing to keep between two months.
function handPhotoRest() {
  for (const t of _hdTargets.values()) { t.rt.dispose(); t.half.dispose(); }
  _hdTargets.clear();
}

// A sheet at half its size, each texel the mean of the four under it, rounded
// as 8-bit numbers are: half as fine will do for which way things face.
function _hdHalves() {
  if (!_hdHalver) {
    const tri = new THREE.BufferGeometry();
    tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    const mat = new THREE.ShaderMaterial({ uniforms: { uFrom: { value: null } }, depthTest: false, depthWrite: false, toneMapped: false,
      vertexShader: 'void main() { gl_Position = vec4( position, 1.0 ); }',
      fragmentShader: `uniform highp sampler2D uFrom;
void main() {
  ivec2 p = 2 * ivec2( gl_FragCoord.xy );
  highp vec4 s = texelFetch( uFrom, p, 0 ) + texelFetch( uFrom, p + ivec2( 1, 0 ), 0 ) + texelFetch( uFrom, p + ivec2( 0, 1 ), 0 ) + texelFetch( uFrom, p + ivec2( 1, 1 ), 0 );
  gl_FragColor = floor( ( floor( 255.0 * s + 0.5 ) + 2.0 ) / 4.0 ) / 255.0;
}` });
    const mesh = new THREE.Mesh(tri, mat), scn = new THREE.Scene();
    mesh.frustumCulled = false; scn.add(mesh);
    _hdHalver = { scene: scn, mat: mat, camera: new THREE.Camera() };
  }
  return _hdHalver;
}
function _hdHalve(from, to) {
  const half = _hdHalves();
  half.mat.uniforms.uFrom.value = from;
  renderer.setRenderTarget(to);
  renderer.render(half.scene, half.camera);
  half.mat.uniforms.uFrom.value = null;
}

// A texture on the graphics card and nowhere else, with what `from` holds.
function _hdKept(from, w, h, colorSpace, aniso) {
  const tex = new THREE.DataTexture(null, w, h, THREE.RGBAFormat);
  tex.colorSpace = colorSpace; tex.anisotropy = aniso || 1;
  tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter;
  tex.source.dataReady = false;            // there is nothing to send: only room is made
  tex.needsUpdate = true;
  // (three.js's own copyTextureToTexture asks the card ten questions a picture, and each waits for its answer.)
  renderer.initTexture(tex);
  const gl = renderer.getContext(), state = renderer.state, own = (t) => renderer.properties.get(t).__webglTexture;
  if (!_hdReader) _hdReader = gl.createFramebuffer();
  state.bindFramebuffer(gl.READ_FRAMEBUFFER, _hdReader);
  gl.framebufferTexture2D(gl.READ_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, own(from), 0);
  state.bindTexture(gl.TEXTURE_2D, own(tex));
  gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 0, 0, w, h);
  gl.generateMipmap(gl.TEXTURE_2D);
  state.unbindTexture();
  state.bindFramebuffer(gl.READ_FRAMEBUFFER, null);
  return tex;
}

// Photograph `meshes`, whose materials write a colour and a facing, onto sheets
// `W` by `H` texels. Each view is {az, up: where it is taken from, round the
// plant and overhead (radians); x, y, side (and tall, where it is not square):
// its place on the sheet; box: [left, right, bottom, top] of what is in it, from
// the point `at` up the plant's axis}. `floor`: leave out what is under height 0.
// Still: a plant photographed swaying would lean. Returns {map, faces}, two
// textures, or null where the renderer cannot (a page with none).
//
// Each is taken over nothing at all, so a texel holds its colour, and which way
// it faces, **times how covered it is**, and the smaller copies the graphics
// card makes of a sheet are then right: a flower two texels across is not
// averaged with the emptiness round it. The shaders divide by the cover again.
function handPhotograph(meshes, views, W, H, floor, aniso) {
  if (typeof renderer === 'undefined' || !renderer) return null;
  if (!_hdCardScene) _hdCardScene = new THREE.Scene();
  for (const mesh of meshes) { mesh.frustumCulled = false; _hdCardScene.add(mesh); }
  const { rt, half } = _hdTarget(W, H), wind = typeof windUniforms !== 'undefined' ? windUniforms.uWindAmp : { value: 0 }, keep = {
    target: renderer.getRenderTarget(), colour: renderer.getClearColor(new THREE.Color()), alpha: renderer.getClearAlpha(),
    auto: renderer.autoClear, shadows: renderer.shadowMap.autoUpdate, wind: wind.value };
  let out = null;
  try {
    renderer.shadowMap.autoUpdate = false; renderer.autoClear = false; wind.value = 0;
    _hdFloor.value = floor ? 0 : -1e9;
    renderer.setClearColor(0x000000, 0);
    rt.scissorTest = false; rt.viewport.set(0, 0, W, H);
    renderer.setRenderTarget(rt);
    renderer.clear();
    const gl = renderer.getContext();
    gl.clearBufferfv(gl.COLOR, 1, [0.5, 0.5, 0.5, 0]);          // facing no way at all
    const all = new THREE.ArrayCamera(views.map((v) => {
      const cam = new THREE.OrthographicCamera(v.box[0], v.box[1], v.box[3], v.box[2], 0.01, 1);
      const c = Math.cos(v.up), s = Math.sin(v.up), x = -Math.sin(v.az), z = Math.cos(v.az);
      const off = 4 * Math.max(cam.right, cam.top, -cam.bottom) + 4;
      cam.far = 2 * off;
      cam.up.set(-x * s, c, -z * s); cam.position.set(x * c * off, v.at + s * off, z * c * off); cam.lookAt(0, v.at, 0);
      cam.updateProjectionMatrix(); cam.updateMatrixWorld();
      cam.viewport = new THREE.Vector4(v.x, v.y, v.side, v.tall || v.side);
      return cam;
    }));
    renderer.render(_hdCardScene, all);
    HAND_PHOTO.taken++;
    _hdHalve(rt.textures[1], half);
    out = { map: _hdKept(rt.textures[0], W, H, THREE.SRGBColorSpace, aniso), faces: _hdKept(half.texture, W >> 1, H >> 1, THREE.NoColorSpace) };
  } catch (e) {
    console.warn('[scene3d] a picture could not be taken: ' + e);
  } finally {
    renderer.setRenderTarget(keep.target);
    renderer.setClearColor(keep.colour, keep.alpha);
    renderer.autoClear = keep.auto; renderer.shadowMap.autoUpdate = keep.shadows; wind.value = keep.wind;
    for (const mesh of meshes) { _hdCardScene.remove(mesh); if (mesh.dispose) mesh.dispose(); }
  }
  return out;
}

// What is in a sheet, for a probe and for the one question whether these
// graphics can take a picture at all: it waits for the card to have drawn it.
function handPhotoPixels(tex) {
  const gl = renderer.getContext(), w = tex.image.width, h = tex.image.height, out = new Uint8Array(w * h * 4);
  if (tex.image.data) return tex.image.data;
  const own = renderer.properties.get(tex).__webglTexture;
  if (!own) return out;
  const was = gl.getParameter(gl.READ_FRAMEBUFFER_BINDING), fb = gl.createFramebuffer();
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER, fb);
  gl.framebufferTexture2D(gl.READ_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, own, 0);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, out);
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER, was);
  gl.deleteFramebuffer(fb);
  return out;
}
