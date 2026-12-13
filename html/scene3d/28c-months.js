// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings, so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── A month you can open (V4.08, F322) ──────────────────────────────────────
// Design principle P4 (time is the most undervalued design variable) — see
// docs/DESIGN_PHILOSOPHY.md.
//
// The owner, of a creature's card: "I'd like to be able to click a month and
// not only see the visual but see a drop down of the plants in bloom and
// insects in flights." So every month on a card is a button, twelve to a row,
// each row's words over it (its months come from Python, src/card_months.py,
// with the cards: the page parses no month text), and so is each of the
// twelve bars at the head of In this garden (28b-garden.js).
//
// A click asks the window for the month (_bridge.monthChosen): the window
// moves its own Season there, the record of the moment, and its next push
// brings the picture, the cards and the drawer that month. From a card the
// card gives way to In this garden on that month, on Plants from a flower or
// fruit row and on Animals from a flying or here row, with a link back to the
// card, the card's plant or animal marked where the drawer lists it, and a
// line saying so where it lists it nowhere (an animal not drawn that month).
// Until the month arrives the drawer names it and dims its lists
// (gardenWant, 28b-garden.js), so no list is shown under another month's name.
//
// Where the page keeps no drawer (the reference community's window pushes no
// garden) the months are drawn the same, as plain cells.
//
// Loaded after 28b-garden.js, whose drawer it opens; 25-cards.js reaches
// seasonBar when a card is drawn, long after load.

const _M_NAMES = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
  'August', 'September', 'October', 'November', 'December'];
const _M_LETTERS = 'JFMAMJJASOND';
// What a month in a row says, and what a month outside it says.
const _M_SAYS = { bloom: ['in flower', 'not in flower'], fruit: ['fruit', 'no fruit'],
  flying: ['flying', 'not flying'], here: ['here', 'not here'] };
// The rows whose month opens the drawer on its animals; the rest on its plants.
const _M_ANIMAL_ROWS = { flying: true, here: true };

const _MONTHS_CSS = [
  '#inspect-card .season { margin: 10px 0 2px; }',
  '#inspect-card .mword { margin: 6px 0 2px; font-size: 12px; color: #b5c4ae; }',
  '#inspect-card .mrow { display: flex; gap: 1px; margin: 0 0 4px; }',
  '#inspect-card .mc { flex: 0 0 24px; width: 24px; height: 24px; box-sizing: border-box;',
  '  margin: 0; padding: 0; border: 0; border-radius: 3px; text-align: center;',
  '  font: 600 12px/24px system-ui, sans-serif; color: #b5c4ae;',
  '  background: rgba(255,255,255,.09); }',
  '#inspect-card button.mc { cursor: pointer; }',
  '#inspect-card button.mc:not(.on):hover { background: rgba(255,255,255,.2); color: #ffffff; }',
  '#inspect-card button.mc.on:hover { filter: brightness(1.15); }',
  '#inspect-card .mc.now { outline: 2px solid #ffe89a; outline-offset: -1px; }',
  '#inspect-card button.mc:focus-visible { outline: 2px solid #ffffff; outline-offset: 1px;',
  '  position: relative; z-index: 1; }',
  // The drawer's twelve bars as buttons (28b-garden.js draws them).
  '#garden button.gbar { font: inherit; color: inherit; background: none; border: 0;',
  '  margin: 0; padding: 0 0 2px; height: 66px; justify-content: flex-end;',
  '  border-radius: 4px; cursor: pointer; }',
  '#garden button.gbar:hover { background: rgba(255,255,255,.08); }',
  '#garden button.gbar:focus-visible { outline: 2px solid #ffffff; outline-offset: 0; }',
  '#garden .gback { display: block; margin: 0 30px 8px 0; font: inherit; font-size: 12px;',
  '  cursor: pointer; border-radius: 5px; min-height: 24px; padding: 2px 8px;',
  '  color: #d7e6d2; background: rgba(90,140,70,.22); border: 1px solid #3a5a3a; }',
  '#garden .gbusy { opacity: .45; }',
  // The card's plant or animal, where the drawer lists it, and the line that
  // says so where it lists it nowhere.
  '#garden .gfrom { box-shadow: inset 3px 0 0 #ffe89a; background: rgba(255,232,154,.10); }',
  '#garden .gfromline { margin: 6px 0 2px; padding: 4px 8px; font-size: 12px; color: #eaf1e6;',
  '  border-left: 3px solid #ffe89a; background: rgba(255,232,154,.10); border-radius: 0 6px 6px 0; }',
].join('\n');

(function () {
  if (document.getElementById('months-style')) return;
  const st = document.createElement('style');
  st.id = 'months-style';
  st.textContent = _MONTHS_CSS;
  document.head.appendChild(st);
})();

// Whether a month here can be opened: the window pushes In this garden and
// listens for the month (the reference window does neither).
function monthsOpen() {
  return typeof GARDEN !== 'undefined' && GARDEN !== null
    && typeof _bridge !== 'undefined' && !!_bridge
    && typeof _bridge.monthChosen === 'function';
}

// Black or white, whichever reads better on a row's colour (WCAG's relative
// luminance): the flower's own colour can be anything from white to purple.
function monthInk(hex) {
  const m = /^#?([0-9a-f]{6})$/i.exec(String(hex || '').trim());
  if (!m) return '#000000';
  const n = parseInt(m[1], 16);
  const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
  const L = 0.2126 * lin((n >> 16) & 255) + 0.7152 * lin((n >> 8) & 255) + 0.0722 * lin(n & 255);
  return (L + 0.05) / 0.05 >= 1.05 / (L + 0.05) ? '#000000' : '#ffffff';
}

// A card's months (25-cards.js draws it under the plant's words and over an
// animal's facts): each row's words, then its twelve months.
function seasonBar(entry) {
  const rows = (entry && entry.year) || [];
  if (!rows.length) return '';
  const now = (typeof lastSceneObj !== 'undefined' && lastSceneObj && lastSceneObj.month) || 0;
  const open = monthsOpen();
  let h = '<div class="season">';
  for (const r of rows) {
    const on = new Set(r.months || []);
    const held = new Set(r.held || []);
    const says = _M_SAYS[r.row] || [r.row, 'not ' + r.row];
    const colour = r.color || '#e8c454';
    const ink = monthInk(colour);
    // The row's one stop for the Tab key: the month on screen, else its first.
    const stop = now || (r.months && r.months[0]) || 1;
    h += '<div class="mword">' + esc(r.words || says[0]) + '</div><div class="mrow"'
      + (open ? ' role="group" data-months aria-label="'
        + esc(says[0].charAt(0).toUpperCase() + says[0].slice(1)) + ': open a month"'
        : ' aria-hidden="true"') + '>';
    for (let m = 1; m <= 12; m++) {
      const lit = on.has(m), kept = !lit && held.has(m);
      const words = _M_NAMES[m - 1] + ': ' + (lit ? says[0] : kept ? 'fruit held on the plant'
        : says[1]) + (m === now ? ', shown now' : '');
      const cls = 'mc' + (lit ? ' on' : '') + (kept ? ' held' : '') + (m === now ? ' now' : '');
      const style = lit ? 'background:' + colour + ';color:' + ink
        : kept ? 'box-shadow:inset 0 0 0 2px ' + colour : '';
      h += open
        ? '<button type="button" class="' + cls + '" data-month="' + m + '" data-mrow="'
          + esc(r.row) + '" tabindex="' + (m === stop ? 0 : -1) + '"'
          + (m === now ? ' aria-current="true"' : '') + ' aria-label="' + esc(words)
          + '" title="' + esc(words) + '"' + (style ? ' style="' + esc(style) + '"' : '')
          + '>' + _M_LETTERS[m - 1] + '</button>'
        : '<span class="' + cls + '" title="' + esc(words) + '"'
          + (style ? ' style="' + esc(style) + '"' : '') + '>' + _M_LETTERS[m - 1] + '</span>';
    }
    h += '</div>';
  }
  return h + '</div>';
}

// The month asked for. `from` is {card: {type, key}, row} for a card's month,
// nothing for a bar in the drawer.
function chooseMonth(m, from) {
  m = Number(m);
  if (!(m >= 1 && m <= 12)) return;
  // The month is asked for first, so the drawer a card opens is already
  // waiting for it and never shows the last month's lists undimmed.
  if (typeof gardenWant === 'function') gardenWant(m);
  if (from && from.card && typeof gardenFromCard === 'function') {
    gardenFromCard(from.card, _M_ANIMAL_ROWS[from.row] ? 'animals' : 'plants', from.row, m);
  }
  if (typeof _bridge !== 'undefined' && _bridge && _bridge.monthChosen) _bridge.monthChosen(m);
}

function _mCardClick(ev) {
  const t = ev.target.closest && ev.target.closest('button[data-month]');
  if (!t || !selection) return;
  ev.preventDefault();
  chooseMonth(Number(t.getAttribute('data-month')),
              { card: { type: selection.type, key: selection.key },
                row: t.getAttribute('data-mrow') });
}

// One stop for Tab in a row of months; the arrows go along it, Home and End
// to its ends. The keys stay in the row: the walker and the flight read the
// arrows on the window, and a month with the focus is not a step.
const _M_STEP = { ArrowLeft: -1, ArrowRight: 1, Home: -99, End: 99 };
function _mKey(ev) {
  const b = ev.target && ev.target.closest
    && ev.target.closest('[data-months] [data-month], [data-months] [data-gmonth]');
  if (!b) return;
  if (ev.key === 'ArrowUp' || ev.key === 'ArrowDown' || ev.key === 'Enter' || ev.key === ' ') {
    ev.stopPropagation();          // the button's own click; the card may scroll
    return;
  }
  const step = _M_STEP[ev.key];
  if (!step) return;
  ev.preventDefault();
  ev.stopPropagation();
  const all = [...b.closest('[data-months]').querySelectorAll('[data-month], [data-gmonth]')];
  const to = all[Math.max(0, Math.min(all.length - 1, all.indexOf(b) + step))];
  for (const x of all) x.tabIndex = -1;
  to.tabIndex = 0;
  to.focus();
}

(function () {
  const card = document.getElementById('inspect-card');
  if (card) card.addEventListener('click', _mCardClick);
  document.addEventListener('keydown', _mKey);
})();
