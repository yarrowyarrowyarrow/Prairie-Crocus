// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings, so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── The field journal (V4.13, F329) ─────────────────────────────────────────
// Design principle P11 (the body and the site know things the screen does
// not) — see docs/DESIGN_PHILOSOPHY.md.
//
// The Walk door's 📓: everyone the person has met in the garden, the ones
// caught with the net first, then the ones looked at closely, each newest
// first, with its photograph, when, and how often. The ledger behind it has
// been written since V2.43 and was shown nowhere. What it says is Python's
// (src/field_journal.py, pushed by window.permaSetJournal when the 📓 is
// pressed and again after each catch); this draws it.
//
// A drawer at the picture's right, where *In this garden* is: the two are
// never open at once (opening one closes the other, and the window's button
// follows). A creature whose card this garden has opens it; the card closes
// back onto the journal. Loaded after 28b-garden.js, whose drawer it closes
// and whose showGarden it wraps, and 25-cards.js, whose group signs it reuses.

let JOURNAL = null;           // the block (src/field_journal.py)
let JOURNAL_OPEN = false;     // the drawer is open (the 📓 button)

const _JOURNAL_CSS = [
  '#journal { position: absolute; right: 12px; top: 12px; width: 330px; z-index: 11;',
  '  display: none; max-height: calc(100vh - 24px); overflow-y: auto; box-sizing: border-box;',
  '  background: rgba(20,27,22,.93); color: #eaf1e6; border-radius: 10px;',
  '  padding: 12px 14px 12px; box-shadow: 0 6px 26px rgba(0,0,0,.45);',
  '  font-family: system-ui, sans-serif; font-size: 13px; line-height: 1.4; }',
  'body.journal-open #journal { display: block; }',
  'body.card-open #journal { display: none; }',
  'body.journal-open:not(.card-open) #hud { max-width: calc(100% - 394px); }',
  'body.journal-open:not(.card-open) #bottom-row { right: 384px; }',
  '@media (max-width: 600px) {',
  '  #journal { left: 12px; width: auto; max-height: calc(50vh - 12px); }',
  '  body.journal-open:not(.card-open) #hud, body.journal-open:not(.card-open) #bee-hint',
  '    { display: none !important; }',
  '  body.journal-open:not(.card-open) #bottom-row { right: 10px; }',
  '}',
  '#journal h3 { margin: 0 30px 2px 0; font-size: 16px; font-weight: 700; }',
  '#journal .jhead { margin: 0 0 8px; color: #cfdcc8; }',
  '#journal .jclose { position: absolute; right: 8px; top: 6px; background: none;',
  '  border: 0; color: #b5c4ae; font-size: 20px; line-height: 1; cursor: pointer;',
  '  padding: 2px 5px; min-width: 24px; min-height: 24px; }',
  '#journal .jclose:hover { color: #ffffff; }',
  '#journal .jsec { margin: 10px 0 3px; font-size: 12px; letter-spacing: .4px;',
  '  text-transform: uppercase; color: #b5c4ae; }',
  '#journal ul { list-style: none; margin: 0; padding: 0; }',
  '#journal .arow { display: flex; gap: 8px; align-items: center; padding: 3px 6px;',
  '  border-radius: 6px; border: 1px solid transparent; }',
  '#journal .arow[data-open-fauna] { cursor: pointer; }',
  '#journal .arow[data-open-fauna]:hover, #journal .arow[data-open-fauna]:focus {',
  '  border-color: #a5d6a7; background: rgba(90,140,70,.22); outline: none; }',
  '#journal .atext { display: flex; flex-direction: column; min-width: 0; }',
  '#journal .athumb { flex: none; width: 44px; height: 44px; border-radius: 6px;',
  '  overflow: hidden; background: #223126; text-align: center; line-height: 44px;',
  '  font-size: 22px; }',
  '#journal .athumb img { width: 44px; height: 44px; object-fit: cover; }',
  '#journal .how, #journal .cite, #journal .jnote { color: #b5c4ae; font-size: 12px; }',
  '#journal .sci { font-style: italic; }',
  '#journal .jnone { color: #cfdcc8; margin: 6px 0; }',
  '#journal .jnote { margin: 10px 0 0; }',
].join('\n');

function _jStyle() {
  if (document.getElementById('journal-style')) return;
  const st = document.createElement('style');
  st.id = 'journal-style';
  st.textContent = _JOURNAL_CSS;
  document.head.appendChild(st);
}

function _jEl() {
  let el = document.getElementById('journal');
  if (el) return el;
  el = document.createElement('div');
  el.id = 'journal';
  el.setAttribute('role', 'region');
  el.setAttribute('aria-label', 'Field journal');
  el.addEventListener('click', _jClick);
  el.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter' || ev.key === ' ') _jClick(ev);
  });
  document.body.appendChild(el);
  return el;
}

// "first met 14 Jul · met 3 times, last 20 Jul · in your garden": the line
// under a name. Not "caught 14 Jul": the ledger keeps the first meeting and
// the last, not the day of the catch, which can be either or neither.
function journalWhen(e) {
  const bits = [];
  if (e.first) bits.push('first met ' + e.first);
  if (e.times > 1) bits.push('met ' + e.times + ' times'
    + (e.last && e.last !== e.first ? ', last ' + e.last : ''));
  if (e.where) bits.push(e.where);
  return bits.join(' · ');
}

function _jRow(e) {
  const card = !!(DOSSIER && DOSSIER.fauna && DOSSIER.fauna[e.name]);
  const thumb = e.photo
    ? '<span class="athumb"><img src="/__image?k=' + encodeURIComponent(e.photo.key)
      + '" alt="" decoding="async" data-gone="img"></span>'
    : '<span class="athumb sign">' + ((typeof animalSign === 'function'
        && animalSign(e.name, e.group)) || '•') + '</span>';
  return '<li class="arow"' + (card ? ' data-open-fauna="' + esc(e.name)
      + '" tabindex="0" title="Open its card"' : '') + '>'
    + thumb + '<span class="atext"><b>' + esc(e.name) + '</b>'
    + (e.scientific && e.scientific !== e.name
      ? '<span class="how sci">' + esc(e.scientific) + '</span>' : '')
    + '<span class="how">' + esc(journalWhen(e)) + '</span>'
    + (e.photo ? '<span class="cite">photo: ' + esc(e.photo.credit) + '</span>' : '')
    + '</span></li>';
}

function renderJournal() {
  const el = _jEl();
  document.body.classList.toggle('journal-open', JOURNAL_OPEN);
  if (!JOURNAL_OPEN) return;
  const J = JOURNAL || {};
  const caught = J.caught || [], seen = J.seen || [];
  let html = '<button class="jclose" data-journal-close title="Close"'
    + ' aria-label="Close the field journal">×</button>'
    + '<h3>📓 Field journal</h3>';
  if (J.head) html += '<p class="jhead">' + esc(J.head) + '</p>';
  if (!caught.length && !seen.length) {
    html += '<p class="jnone">' + esc(J.empty || 'Nothing yet.') + '</p>';
  }
  if (caught.length) {
    html += '<div class="jsec">🥅 Caught</div><ul>' + caught.map(_jRow).join('') + '</ul>';
  }
  if (seen.length) {
    html += '<div class="jsec">🔍 Seen</div><ul>' + seen.map(_jRow).join('') + '</ul>';
  }
  if (J.plants) html += '<p class="jnote">' + esc(J.plants) + '</p>';
  el.innerHTML = html;
}

function _jClick(ev) {
  const t = ev.target.closest('[data-journal-close],[data-open-fauna]');
  if (!t) return;
  ev.preventDefault();
  if (t.hasAttribute('data-journal-close')) { showJournal(false, true); return; }
  const name = t.getAttribute('data-open-fauna');
  if (typeof resetCardTrail === 'function') resetCardTrail();
  selection = null;
  openCard('fauna', name, true);
  if (typeof comeToIt === 'function') comeToIt(name);       // 10d-cometo.js (V5.30)
}

// Open or close. ``fromPage``: closed by its own ×, so the window's 📓
// follows. Opening it closes *In this garden*, whose 🌼 follows the same way.
function showJournal(on, fromPage) {
  JOURNAL_OPEN = !!on;
  if (JOURNAL_OPEN && typeof GARDEN_OPEN !== 'undefined' && GARDEN_OPEN
      && typeof showGarden === 'function') {
    showGarden(false, true);
  }
  renderJournal();
  if (fromPage && typeof _bridge !== 'undefined' && _bridge && _bridge.journalShown) {
    _bridge.journalShown(JOURNAL_OPEN);
  }
}

window.permaSetJournal = function (block) {
  JOURNAL = block && typeof block === 'object' ? block : null;
  if (JOURNAL_OPEN) renderJournal();
};

// The Walk door's 📓.
window.permaShowJournal = function (on) { showJournal(on, false); };

// *In this garden* opening, by its 🌼 or a month asked for on a card
// (28c-months.js), closes the journal: every way in goes through showGarden,
// a classic-script global its callers look up when they call it.
(function () {
  _jStyle();
  if (typeof showGarden !== 'function') return;
  const openGarden = showGarden;
  showGarden = function (on, fromPage, focusSel) {
    if (on && JOURNAL_OPEN) showJournal(false, true);
    return openGarden(on, fromPage, focusSel);
  };
})();
