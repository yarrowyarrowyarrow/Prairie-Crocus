// html/scene3d/28-adapt.js — the 3D view on the laptop it is for (V3.84, F267).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// The V3.43 review's 3D-8: every picture any session has looked at was drawn in
// software, and nobody knew whether a 365-plant yard moves at 60 frames a
// second or 6 on a real laptop. Three things here:
//
// * **What draws it.** The renderer WebGL reports; drawn in software (WARP,
//   llvmpipe, SwiftShader), a line at the bottom says so, and how it is kept
//   moving. The name goes to Python by the page's title, for the About box.
// * **Detail from the measured frame rate.** The time between frames is read for
//   a few seconds once a scene has settled; while the middle one of those times
//   is slower than SLOW_FPS (V4.86: until then it was how many frames came, and
//   one long wait among sixty good ones, or the loop's own limit, read as a slow
//   computer; see steadyFps) a rung is taken: Fly's soft background (V5.45,
//   28p-soft.js, which nobody gets who has lost anything else), the shadows as coarse
//   as they were until V5.12 (01e-light.js, shadowFine), the pixel ratio to 1, softer
//   shadows off (a cheaper filter, a smaller map), the ground underfoot no
//   longer followed blade by blade (V4.81, 02h-groundlook.js), the pixel ratio
//   to 0.75, then the Detail list one step down (never below Stylised). Each
//   rung once, never back up in a session, so it cannot see-saw; the person's
//   own Detail choice is the ceiling, and a level lowered here is shown on the
//   window's list (title message) and not saved as their choice. **A finer Detail
//   chosen while the line stands is their word** (V5.33, F573; detailChosen): it is
//   drawn as that Detail is, and nothing is turned down again while it stands.
// * **60 frames, in a view nobody moves, only while an animal is in it**
//   (animalInView, asked by the loop in 08-modes.js): wildlife anywhere in the
//   scene had held every frame at 60 with the animals behind the camera.
//
// The pure parts (isSoftwareRenderer, nextRung) run in node
// (tests/test_graphics_adapt.py).

const SLOW_FPS = 22;            // under this the view stops reading as motion
// The detail step changes the look (Balanced to Stylised is a style, V2.34),
// so it waits for a view that is choppy, not merely slow.
const DETAIL_FPS = 15;
const SETTLE_MS = 2000;         // after a scene push, before counting
const WINDOW_MS = 3000;         // frames are counted over this long
const AFTER_STEP_MS = 1500;     // after a rung, before counting again
// Shadows recompile every material, and another detail is other plants: measured
// on llvmpipe, the count right after a shadow change read 2.5 frames a second
// where the view settled at 6.
const AFTER_RECOMPILE_MS = 4000;
const RUNGS = ['background', 'fine_shadows', 'pixels', 'shadows', 'ground', 'fewer_pixels', 'detail'];
const PLAIN_SHADOW = 1024;      // dots across, as at every Detail until V5.12

function isSoftwareRenderer(name) {
  return /swiftshader|llvmpipe|softpipe|lavapipe|basic render|\bwarp\b|software/i
    .test(name || '');
}

// The next rung to take for a view counted at `fps`, given what is drawn now
// (`ctx`: {behind, ratio, soft, map, ground, quality}) and the rungs already taken; null when none.
function nextRung(fps, ctx, taken) {
  if (!(fps < SLOW_FPS)) return null;
  for (const r of RUNGS) {
    if (taken.indexOf(r) >= 0) continue;
    if (r === 'background' && !ctx.behind) continue;
    if (r === 'fine_shadows' && !(ctx.map > PLAIN_SHADOW)) continue;
    if (r === 'pixels' && !(ctx.ratio > 1)) continue;
    if (r === 'shadows' && !ctx.soft) continue;
    if (r === 'ground' && !ctx.ground) continue;
    if (r === 'fewer_pixels' && !(ctx.ratio > 0.75)) continue;
    if (r === 'detail' && !(ctx.quality > 0 && fps < DETAIL_FPS)) continue;
    return r;
  }
  return null;
}

// Frames a second by the middle of the times between them (ms), and null where
// there are too few to say.
function steadyFps(gaps) {
  if (gaps.length < 3) return null;
  const g = Array.from(gaps).sort((a, b) => a - b), n = g.length;
  return 1000 / ((g[(n - 1) >> 1] + g[n >> 1]) / 2);
}

if (typeof module !== 'undefined') {
  module.exports = { isSoftwareRenderer, nextRung, steadyFps, SLOW_FPS, DETAIL_FPS,
                     RUNGS, PLAIN_SHADOW };
}

if (typeof window !== 'undefined' && typeof renderer !== 'undefined') {
  (function adapt() {
    const params = new URLSearchParams(location.search);
    const mode = params.get('graphics') || 'auto';
    const gl = renderer.getContext();
    let name = '';
    try {
      const ext = gl.getExtension('WEBGL_debug_renderer_info');
      name = String(gl.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL
                                        : gl.RENDERER) || '');
    } catch (e) { name = ''; }
    const software = isSoftwareRenderer(name);
    window.permaRenderer = { webgl: true, name, software, mode };
    document.title = 'prairie-crocus:renderer:' + encodeURIComponent(name);

    const state = { taken: [], fps: null, stepAt: 0, ms: 0, gaps: [], theirs: false };
    const WHOLE = { most: viewRatioMost, map: SHADOW_MOST, type: renderer.shadowMap.type };      // what a computer that keeps up is given
    let pushedAt = performance.now(), last = 0, lastFrame = 0;
    // A scene push builds geometry for a second or more: never counted.
    const setScene = window.permaSetScene;
    if (typeof setScene === 'function') {
      window.permaSetScene = function () {
        pushedAt = performance.now();
        return setScene.apply(this, arguments);
      };
    }

    function ctxNow() {
      return { behind: typeof softNow === 'function' && softNow(), ratio: renderer.getPixelRatio(),
               soft: renderer.shadowMap.type === THREE.PCFSoftShadowMap, map: sun.shadow.mapSize.x,
               ground: typeof GROUND_U !== 'undefined' && QUALITY > 0 && GROUND_U.uGdNear.value > 0,
               quality: typeof DETAIL === 'undefined' ? 0 : DETAIL.wanted };
    }

    function pixelsAt(most) {
      viewRatioMost = most;
      renderer.setPixelRatio(viewRatio());
      renderer.setSize(...viewSize());
    }
    function shadowAgain() { if (typeof placeShadow === 'function' && lastSceneObj && !sceneNight) placeShadow(lastSceneObj); }
    function shadowsOf(type) {
      renderer.shadowMap.type = type;
      if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; }
      // Those of a month that is kept, or is being put together, too (28i-stands.js, V4.88).
      for (const root of [scene].concat(typeof standGroups === 'function' ? standGroups() : [])) root.traverse((o) => {
        const ms = o.material ? [].concat(o.material) : [];
        ms.forEach((m) => { m.needsUpdate = true; });
      });
      // All of them compiled again: asked for together, with the picture up meanwhile (28ga-links.js, V4.86).
      if (typeof wantPrograms === 'function') wantPrograms();
    }

    function take(rung) {
      state.taken.push(rung);
      if (typeof SOFT !== 'undefined') SOFT.on = false;
      if (rung === 'pixels' || rung === 'fewer_pixels') pixelsAt(rung === 'pixels' ? 1 : 0.75);
      if (rung === 'fine_shadows') { SHADOW_MOST = PLAIN_SHADOW; shadowAgain(); }
      if (rung === 'shadows') {
        shadowsOf(THREE.PCFShadowMap);
        sun.shadow.mapSize.set(512, 512); SHADOW_MOST = 512;          // (01e-light.js, shadowFine)
      }
      if (rung === 'ground') GROUND_U.uGdNear.value = 0;
      if (rung === 'detail' && typeof window.permaSetQuality === 'function') {
        const q = Math.max(0, DETAIL.wanted - 1);
        (window.permaOfferQuality || window.permaSetQuality)(q, true);      // beside the one that stands (28l-detail.js, V4.90)
        document.title = 'prairie-crocus:detail:' + q + ':' + Date.now();
      }
      state.stepAt = performance.now();
      showNote();
    }

    // Somebody chose another Detail, with a yard standing (28l-detail.js). A finer one, in spite of the line: all that was
    // taken is given back, and the line goes. Until V5.33 Lifelike chosen so was drawn at three quarters of the dots, on plain
    // ground with plain shadows, under a line that said it had less detail. A plainer one, and the ladder is at work again.
    window.detailChosen = function (q, was) {
      state.theirs = q > was && (state.theirs || software || state.taken.length > 0);
      if (state.theirs) {
        state.taken = [];
        if (typeof SOFT !== 'undefined') SOFT.on = !software;
        GROUND_U.uGdNear.value = 1;
        if (viewRatioMost !== WHOLE.most) pixelsAt(WHOLE.most);
        if (renderer.shadowMap.type !== WHOLE.type) shadowsOf(WHOLE.type);
        if (SHADOW_MOST !== WHOLE.map) { SHADOW_MOST = WHOLE.map; shadowAgain(); }
      }
      showNote();
    };

    const WORDS = {
      background: 'everything in focus', fine_shadows: 'plainer shadows', pixels: 'a lower resolution', shadows: 'plainer shadows', ground: 'plainer ground',
      fewer_pixels: 'a lower resolution', detail: 'less detail',
    };

    function showNote() {
      const box = document.getElementById('gfx-note');
      if (!box) return;
      const lines = [];
      const undone = params.get('undone');
      if (undone) {
        lines.push('The way of drawing you chose last time did not start, '
          + 'so it is drawn as before.');
      }
      // (The button under it is the way back from a choice: there it stays.)
      if (software && !(state.theirs && mode === 'auto')) {
        lines.push('Drawn without the graphics card, so it moves slowly.');
      } else if (mode === 'card' && !software) {
        lines.push('Drawn with a graphics card the browser inside the app '
          + 'distrusts. If the picture looks wrong, use it as before.');
      }
      const how = [...new Set(state.taken.map((r) => WORDS[r]))];
      if (how.length) {
        lines.push('To keep it moving, it is drawn with '
          + (how.length > 1 ? how.slice(0, -1).join(', ') + ' and '
             + how[how.length - 1] : how[0]) + '.');
      }
      let html = lines.join(' ');
      if (mode === 'card' || mode === 'software') {
        html += '<br><button type="button" data-graphics="auto">'
          + 'Use the graphics card as before</button>';
      }
      box.innerHTML = html;
      box.style.display = lines.length ? 'block' : 'none';
    }

    // Read off the loop's own frames (08-modes.js), once a second. A second in
    // which the next months were being made ready (28g-ahead.js, V4.86) says how
    // busy the page was and not how fast it draws: it is left out, and never
    // the reason for plainer ground.
    setInterval(() => {
      const t = performance.now(), was = last, from = Math.max(lastFrame, _gapNo - _gaps.length);
      last = t; lastFrame = _gapNo;
      const restart = () => { state.ms = 0; state.gaps = []; };
      if (state.held || state.theirs || document.hidden || (typeof pageUnseen === 'function' && pageUnseen()) || t - pushedAt < SETTLE_MS) { restart(); return; }
      const rungWas = state.taken[state.taken.length - 1];
      const wait = rungWas === 'detail' || rungWas === 'shadows'
        ? AFTER_RECOMPILE_MS : AFTER_STEP_MS;
      if (state.stepAt && t - state.stepAt < wait) { restart(); return; }
      if (!was || (typeof quickBusyAt === 'function' && quickBusyAt() > was)) return;
      state.ms += t - was;
      for (let i = from; i < lastFrame; i++) state.gaps.push(_gaps[i % _gaps.length]);
      const fps = state.ms < WINDOW_MS ? null : steadyFps(state.gaps);
      if (fps === null) return;
      state.fps = fps;
      restart();
      const rung = nextRung(state.fps, ctxNow(), state.taken);
      if (rung) take(rung);
    }, 1000);

    // A tool taking pictures wants the detail it asked for, however slow the
    // machine it is on (html/yard_probe.html: on a busy one the overhead view
    // of V4.64's yard came back Stylised, among seventeen that were not).
    window.permaAdaptHold = () => { state.held = true; };
    // For a probe or a person at the readout: what was measured and taken.
    window.permaAdapt = () => Object.assign(ctxNow(), {
      fps: state.fps, taken: state.taken.slice(), renderer: name, software,
      mode, map: sun.shadow.mapSize.x });
    // A probe steps it without waiting for frames headless Chromium stops
    // drawing (see the scene-3d notes): the rung a slow count would take.
    window.permaAdaptStep = (fps) => {
      const rung = state.theirs ? null : nextRung(fps == null ? 1 : fps, ctxNow(), state.taken);
      if (rung) take(rung);
      return rung;
    };
    showNote();
  })();
}

// Whether any animal is inside the camera's view, worked out at most every
// 400 ms (the loop asks every frame). With none in view a view nobody moves is
// drawn some thirty times a second; an animal behind the camera beats its wings unseen.
let _inViewAt = -1e9, _inView = false;
function animalInView(t) {
  if (t - _inViewAt < 400) return _inView;
  _inViewAt = t;
  _inView = false;
  if (typeof wildlifeGroup === 'undefined' || !wildlifeGroup
      || !wildlifeGroup.visible) return false;
  const fr = new THREE.Frustum().setFromProjectionMatrix(
    new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix,
                                         camera.matrixWorldInverse));
  const p = new THREE.Vector3();
  const kids = wildlifeGroup.children;
  for (let i = 0; i < kids.length && i < 400; i++) {
    if (!kids[i].visible || kids[i].isInstancedMesh) continue;
    kids[i].getWorldPosition(p);
    if (fr.containsPoint(p)) { _inView = true; break; }
  }
  // (Their shadows are one thing that stands at the yard's middle: where each lies is its animal's to say.)
  if (!_inView) _inView = wildlifeCritters.some((c) => fr.containsPoint(c.shadow.position));
  return _inView;
}
