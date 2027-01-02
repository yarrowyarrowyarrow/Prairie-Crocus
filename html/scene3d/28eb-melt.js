// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings, so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── One moment melts into the next (V5.43, F284) ────────────────────────────
// Design principle P4 (time is the most undervalued design variable) — see
// docs/DESIGN_PHILOSOPHY.md.
//
// A scene that is set down is there, all at once: another month was a cut, and
// twelve of them one after another are a slide show. Now a push may say `soft`,
// so many ms (src/scene3d_play_flow.py: the years and the seasons as they are
// played, and a moment chosen by its name): the picture that stands is copied to
// a sheet over the view just before the new one is set down, and the sheet fades
// from the first frame that shows the new one.
//
// Nothing of a scene is drawn differently for it, and no still, probe or contact
// sheet says `soft`. The sheet takes no clicks and lies under every word on the
// picture. Where the eye itself is on its way, walking, flying or turning, the
// sheet is a picture from where it was: it goes in a quarter of the time, and one
// that is fading hurries as soon as the eye moves.

const MELT = {
  moving: 4,                 // times quicker, where the eye moves
  still: 150,                // ms since it last did, and it stands
  keep: 4000,                // ms after the last one: then its room (a picture as large as the view) is given back
};
let _mlt = null;                         // the sheet: {sheet, pen, ms, no, run, goes}
const _mltEye = new Float64Array(16);
let _mltMoved = -1e9;

function _meltSheet() {
  const sheet = document.createElement('canvas');
  sheet.id = 'melt';
  sheet.setAttribute('aria-hidden', 'true');
  sheet.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;z-index:1;pointer-events:none;display:none';
  document.body.appendChild(sheet);
  return { sheet: sheet, pen: sheet.getContext('2d', { alpha: false }), ms: 0, no: 0, run: null, goes: 0 };
}

// Just before another scene takes this one's place: what is on the screen, kept over it.
function meltFrom(ms) {
  const from = renderer.domElement, now = performance.now();
  if (!(ms > 0) || !designGroup || !_viewNo || !from.width || document.hidden || pageUnseen()) return;
  const m = _mlt || (_mlt = _meltSheet()), s = m.sheet;
  clearTimeout(m.goes);
  // One that has not quite gone is still part of what is on the screen.
  const left = m.ms ? (m.run ? Number(getComputedStyle(s).opacity) : 1) : 0;
  if (s.width !== from.width || s.height !== from.height) { s.width = from.width; s.height = from.height; m.pen.drawImage(from, 0, 0); }
  else if (left < 1) { m.pen.globalAlpha = 1 - left; m.pen.drawImage(from, 0, 0); m.pen.globalAlpha = 1; }
  if (m.run) { m.run.onfinish = null; m.run.cancel(); m.run = null; }
  s.style.display = 'block';
  m.ms = now - _mltMoved < MELT.still ? ms / MELT.moving : ms;
  m.no = _viewNo;
  stayLively(ms + 500);
}
// Each frame, from 28h-quick.js: does the eye move, and has the new one been drawn beneath the sheet?
function stepMelt(now) {
  const e = camera.matrixWorld.elements, m = _mlt;
  let moves = false;
  for (let i = 0; i < 16; i++) if (Math.abs(e[i] - _mltEye[i]) > 1e-4) { moves = true; _mltEye[i] = e[i]; }
  if (moves) _mltMoved = now;
  if (!m || !m.ms) return;
  if (!m.run) {
    if (_viewNo === m.no) return;
    m.run = m.sheet.animate([{ opacity: 1 }, { opacity: 0 }], { duration: m.ms, easing: 'ease-in-out', fill: 'forwards' });
    m.run.onfinish = _meltGone;
  } else if (moves && m.run.playbackRate === 1) m.run.updatePlaybackRate(MELT.moving);
}
function _meltGone() {
  const m = _mlt;
  m.sheet.style.display = 'none';
  m.run.onfinish = null; m.run.cancel(); m.run = null;
  m.ms = 0;
  m.goes = setTimeout(() => { m.sheet.width = m.sheet.height = 1; }, MELT.keep);
}

(function () {
  const setScene = window.permaSetScene;
  if (typeof setScene !== 'function') return;
  window.permaSetScene = function (sc) {
    if (sc && sc.soft) { meltFrom(Number(sc.soft)); sc.soft = 0; }       // (once: the same month may be set down again for another reason)
    return setScene.apply(this, arguments);
  };
})();
