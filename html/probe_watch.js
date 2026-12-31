// Errors on a 3D probe page, written where the test can read them (V3.37).
//
// A probe writes its result into document.title when it finishes. A viewer that
// THROWS never finishes, so the title stayed empty, and the tests read an empty
// title as "no WebGL in this environment" and skipped. That is how
// buildStructures went missing from V3.22 to V3.37 under a green CI: three
// render gates skipped on every run with exactly that message.
//
// So every error is written into <pre id="probe-errors">, which `--dump-dom`
// carries out whatever the title says, and the tests fail on it
// (tests/test_scene3d_render.py:viewer_errors). A viewer that could not start
// for want of WebGL is not an error: it sets permaBootError (01-core.js), and
// the tests still skip. Load this right after the viewer's iframe, #v.
(function () {
  const box = document.createElement('pre');
  box.id = 'probe-errors';
  document.body.appendChild(box);
  const note = (where, what) => { box.textContent += where + ': ' + what + '\n'; };

  // The probe's own calls into the viewer (permaSetScene and the rest) throw
  // here, on the probe page, not in the frame.
  window.addEventListener('error', (e) => note('probe', e.message || e.error));
  window.addEventListener('unhandledrejection', (e) => {
    note('probe', (e.reason && e.reason.message) || e.reason);
  });

  // The viewer reports its own through _showViewerError (scene3d.html), from
  // its first script on, so wrap that as soon as the frame has one. The frame
  // is outside Qt here, so its qrc: script is missing, and that is not a fault.
  const frame = document.getElementById('v');
  (function wrap() {
    const w = frame.contentWindow;
    if (!w || typeof w._showViewerError !== 'function') { setTimeout(wrap, 20); return; }
    const shown = w._showViewerError;
    w._showViewerError = function (detail) {
      const d = String(detail);
      if (!w.permaBootError && !d.startsWith('failed to load qrc:')) note('viewer', d);
      return shown(detail);
    };
    // A shader that the driver refuses throws nothing: three.js says so on the
    // console, and what it was for is not drawn. (V5.12: all the grass of a
    // meadow was gone that way, and every page here would have passed.)
    const said = w.console.error;
    w.console.error = function (...of) {
      const d = String(of[0]);
      if (/^THREE\.WebGLProgram: Shader Error/.test(d)) note('viewer', 'a shader was refused: ' + (d.match(/ERROR: [^\n]*/g) || ['it does not link']).slice(0, 3).join('; '));
      return said.apply(w.console, of);
    };
  })();

  // What a page measures is drawn at the detail it asked for, however slow the
  // machine. The viewer takes one step down when its frames come slowly
  // (28-adapt.js), and whichever plant was being measured at that moment came
  // back Stylised: one tree in fifteen, another one at each run, and only on a
  // busy machine (V4.66). The page that tests the step does not load this.
  (function hold() {
    const w = frame.contentWindow;
    if (!w || typeof w.permaAdaptHold !== 'function') { setTimeout(hold, 20); return; }
    w.permaAdaptHold();
  })();

  // three.js looks whether a program was refused when it is first drawn with, so
  // what is behind the camera is not looked at. everyShader(w) asks it of all
  // that stands: how many there are.
  window.everyShader = (w) => {
    const r = w.eval('renderer');
    r.compile(w.eval('scene'), w.eval('camera'));
    for (const p of r.info.programs) p.getUniforms();
    return r.info.programs.length;
  };

  // Nobody looks at what the viewer's own loop draws while a page here is run by a test: every picture that is read, the
  // page draws itself. In software those frames were most of what a page took, and on some runs headless Chromium goes on
  // giving it frames, thirty or sixty for each second the page was given, after it has finished too: the camera's page took
  // 12 seconds or 140, by chance (V5.12). So a corner of each is drawn (its shadows and all it hands the card are whole),
  // and when a page's title says what it found, the loop stops. Not in a person's browser, nor on the two pages that are
  // photographed whole, whose script tag says `data-seen`.
  if (/HeadlessChrome/.test(navigator.userAgent) && !('seen' in document.currentScript.dataset)) {
    (function corner() {
      const w = frame.contentWindow;
      if (!w || typeof w.permaAdaptHold !== 'function') { setTimeout(corner, 20); return; }
      const raf = w.requestAnimationFrame.bind(w), r = w.eval('renderer');
      w.requestAnimationFrame = (f) => raf((t) => { r.setScissor(0, 0, 8, 8); r.setScissorTest(true); try { f(t); } finally { r.setScissorTest(false); } });
    })();
    new MutationObserver((_, me) => {
      if (!/^(MEASURED|SHOTS|ACCURACY|GARDEN|WALK|FAILED)/.test(document.title)) return;
      me.disconnect();
      try { frame.contentWindow.eval('renderer.setAnimationLoop(null)'); } catch (e) { /* no viewer came: the page has said so */ }
    }).observe(document.head, { childList: true, subtree: true, characterData: true });
  }

  // A page that waits out seconds of page time has the viewer draw every frame
  // of them, sixty a second while an animal is in view, and where there is no
  // graphics card each is drawn in software: the garden's page took over four
  // minutes, was given up on, and its tests skipped (V4.77). fewerFrames(w), once
  // the scene is in, has the loop come round eight times a second instead. The
  // detail is held first: it goes down when frames come slowly.
  window.fewerFrames = (w) => {
    if (typeof w.permaAdaptHold === 'function') w.permaAdaptHold();
    const raf = w.requestAnimationFrame.bind(w);
    w.requestAnimationFrame = (f) => w.setTimeout(() => raf(f), 120);
  };
})();
