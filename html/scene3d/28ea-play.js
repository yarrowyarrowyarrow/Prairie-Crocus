// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings, so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── The player (V5.43, F284) ────────────────────────────────────────────────
// Design principle P4 (time is the most undervalued design variable) — see
// docs/DESIGN_PHILOSOPHY.md.
//
// "▶ Play the years" and "▶ Play the seasons" end the window's When and Season
// lists, in Look, in Walk and in Fly. While one plays, this is at the foot of the
// picture, where the eye is: pause and go on, which moment it is, how far along,
// and ✕. It stands in the place of the mode's instructions, which come back (but
// for one that asks for an answer, `acts`: 28f-hint-fold.js).
//
// The window plays (src/scene3d_play_flow.py) and is the only one that knows
// what comes next: `says` is {key: 'year' or 'month', steps: [[year, month], …],
// at, held, ended}, and what is pressed here is asked of it. Two things are the
// page's own: the words are of the scene that STANDS, since the one the window has
// asked for may be a second away, and a step is filled in when its picture is there.
//
// Space pauses it, but for somebody who flies, whose way up that is
// (06-fly.js). Esc stops it: after a card that is open has closed
// (10-inspect.js), and before it would go back to Look (29-camera.js).
//
// **What is played stands with all its pictures on.** A slider's month stands as
// soon as it can and is given its photographs after (28o-late.js), since a hand
// waits for it. Nobody waits here, and a year that came up as its light plants,
// grew, and was then given its pictures would be seen to change twice. So a step
// waits for them (`playRuns`: lateFor, _ahKeeps, _qkHad), and is given those that
// are there before it grows (`playDressed`, from 05b-grow.js).

let PLAY = null;                         // what plays, as the window says it; null where nothing does
function playRuns() { return !!PLAY && !PLAY.ended; }
function playDressed() { if (playRuns()) lateNow(0); }

const _PLAY_CSS = [
  '#player { display: none; margin: 0 auto; align-items: center; gap: 2px; box-sizing: border-box;',
  '  pointer-events: auto; padding: 4px; border-radius: 22px; border: 1px solid #3a5a3a;',
  '  background: rgba(18,28,20,.86); color: #eef4ec; font: 13.5px/1.25 system-ui, sans-serif; }',
  'body.playing #player { display: flex; }',
  'body.playing #bee-hint:not(.acts), body.playing #hint-chip { display: none !important; }',
  '#player button { display: grid; place-items: center; width: 32px; height: 32px; padding: 0;',
  '  border: 0; border-radius: 16px; background: transparent; color: #eef4ec; cursor: pointer; }',
  '#player button:hover { background: rgba(90,140,70,.38); }',
  '#player button:focus-visible { outline: 3px solid #b6dfa6; }',
  '#player svg { width: 16px; height: 16px; fill: currentColor; }',
  '#play-where { min-width: 9.5em; padding: 0 8px; text-align: center; }',
  '#play-says { display: block; font-weight: 600; white-space: nowrap; }',
  '#play-dots { display: flex; justify-content: center; gap: 4px; margin-top: 5px; }',
  '#play-dots i { width: 6px; height: 6px; border-radius: 3px; background: rgba(238,244,236,.3); }',
  '#play-dots i.been { background: #b6dfa6; }',
].join('\n');

const _PLAY_ICONS = {
  pause: 'M4 3h3v10H4zM9 3h3v10H9z',
  on: 'M5 3l8 5-8 5z',
  again: 'M8 2.2V.4l3.6 2.8L8 6V4.2a4.3 4.3 0 1 0 4.3 4.3h2A6.3 6.3 0 1 1 8 2.2z',
  stop: 'M3.5 4.6 4.6 3.5 8 6.9l3.4-3.4 1.1 1.1L9.1 8l3.4 3.4-1.1 1.1L8 9.1l-3.4 3.4-1.1-1.1L6.9 8z',
};

// The moment that stands, in the words of the list that plays. Pure.
function playWords(key, year, month) { return key === 'year' ? whenWords(year, month) : _HUD_MONTHS[month] || ''; }
// How many of its steps have been: those before the one it is at, and that one from when the picture is of it. Pure.
function playBeen(says, sc) {
  const step = says.steps[says.at];
  return says.at + (step && sc && sc.year === step[0] && sc.month === step[1] ? 1 : 0);
}
// What the left button does now: [its picture, its name]. Pure.
function playButton(says, flies) {
  if (says.ended) return ['again', 'Play again'];
  return [says.held ? 'on' : 'pause', (says.held ? 'Go on' : 'Pause') + (flies ? '' : ' (Space)')];
}

const _play = {};                        // its parts, and what they say now

function _playAsk(what) { if (PLAY && _bridge && _bridge.playAsked) _bridge.playAsked(what); }

function playSays() {
  document.body.classList.toggle('playing', !!PLAY);
  if (!PLAY || !_play.go) return;
  const sc = lastSceneObj || {}, been = playBeen(PLAY, sc);
  const [icon, name] = playButton(PLAY, typeof beeMode !== 'undefined' && beeMode);
  const now = [playWords(PLAY.key, sc.year, sc.month), icon, name, been, PLAY.steps.length, PLAY.key].join('|');
  if (now === _play.now) return;
  _play.now = now;
  _play.box.setAttribute('aria-label', PLAY.key === 'year' ? 'The years, played' : 'The seasons, played');
  _play.says.textContent = playWords(PLAY.key, sc.year, sc.month);
  _play.go.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="' + _PLAY_ICONS[icon] + '"/></svg>';
  _play.go.title = name;
  _play.go.setAttribute('aria-label', name);
  _play.dots.innerHTML = PLAY.steps.map((_s, i) => (i < been ? '<i class="been"></i>' : '<i></i>')).join('');
}

window.permaSetPlay = function (says) {
  PLAY = says && Array.isArray(says.steps) && says.steps.length ? says : null;
  _play.now = '';
  playSays();
};

(function () {
  const row = document.getElementById('bottom-row');
  if (!row) return;
  const style = document.createElement('style');
  style.textContent = _PLAY_CSS;
  document.head.appendChild(style);
  const box = document.createElement('div');
  box.id = 'player';
  box.setAttribute('role', 'group');
  box.innerHTML = '<button type="button" id="play-go"></button>'
    + '<span id="play-where"><span id="play-says" aria-live="polite"></span><span id="play-dots" aria-hidden="true"></span></span>'
    + '<button type="button" id="play-stop" title="Stop here (Esc)" aria-label="Stop here">'
    + '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="' + _PLAY_ICONS.stop + '"/></svg></button>';
  row.appendChild(box);
  const part = (id) => box.querySelector('#' + id);
  Object.assign(_play, { box: box, go: part('play-go'), says: part('play-says'), dots: part('play-dots') });
  _play.go.addEventListener('click', () => _playAsk('hold'));
  part('play-stop').addEventListener('click', () => _playAsk('stop'));

  // The words follow the scene that is set down.
  const setScene = window.permaSetScene;
  if (typeof setScene === 'function') {
    window.permaSetScene = function () {
      const out = setScene.apply(this, arguments);
      playSays();
      return out;
    };
  }
  // Before anybody else hears of it: in Look Space pauses the animals (07-wildlife.js). A button that has the keys
  // is pressed by it, as any is.
  addEventListener('keydown', (e) => {
    if (!PLAY || e.code !== 'Space' || e.ctrlKey || e.metaKey || e.altKey || _typingIn(e.target)) return;
    if ((typeof beeMode !== 'undefined' && beeMode) || (e.target && e.target.tagName === 'BUTTON')) return;
    if (!e.repeat) _playAsk('hold');
    e.preventDefault();
    e.stopPropagation();
  }, true);
  addEventListener('keydown', (e) => {
    if (!PLAY || e.code !== 'Escape' || e.defaultPrevented) return;
    if (!e.repeat) _playAsk('stop');
    e.preventDefault();
  });
})();
