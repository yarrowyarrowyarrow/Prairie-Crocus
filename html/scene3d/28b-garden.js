// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings, so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── In this garden (V4.06, F321) ────────────────────────────────────────────
// Design principle P5 (perception is constructed, not received) — see
// docs/DESIGN_PHILOSOPHY.md.
//
// The owner, of the 3D view: what is in the garden belongs to the moment, so
// one 🌼 button in row 1, the same in every door, opens a drawer at the
// picture's right (YD16): the month's twelve bars, the plants in flower (and
// fruit, and later, and done), and the animals the picture draws, then
// everything recorded eating these plants that month near the yard (YD18).
// Hovering a row lights that kind's plants, a ring on the ground round each
// sized to its crown and nothing that grows with nearness (the V2.12 glow
// blazed white over half the picture near the camera), or rings a creature,
// with its name, and the ring follows it. A click opens the card, whose back
// link returns to the list.
//
// A creature's card lights its plants too (YD17): its rows on hover, and
// *Light its plants here* all of them, which the Fly door's ✨ *Show its
// plants* presses (window.permaShowCreature). The labels and the touring bee
// of V2.12's spotlight are gone with it.
//
// What the drawer says is Python's (src/garden_list.py, pushed with each scene
// by window.permaSetGarden); the picture's animals are the viewer's own
// WILDLIFE (07-wildlife.js), which change with the hour. Loaded after
// 25-cards.js, whose card it opens and whose rows it reuses; `stepGarden` is
// called from the animation loop through a typeof guard (08-modes.js).
//
// Since V4.08 (F322) its twelve bars are buttons, and a month on a card opens
// the drawer on that month (28c-months.js): the drawer names the month asked
// for at once and dims its lists until the window's push brings it.

let GARDEN = null;            // the month's block (src/garden_list.py)
let GARDEN_OPEN = false;      // the drawer is open (the 🌼 button)
let _gTab = 'plants';         // 'plants' or 'animals'
const _gFolds = {};           // which folds a person opened, kept across pushes
let _gHover = null;           // the plant ids a hovered row lights
let _gPinned = null;          // the plant ids a card's button lights: {ids, key}
let _gRingName = '';          // the creature a hovered row rings
let gardenGroup = null;       // the rings on the ground
let _gCrit = null;            // {ring, label}: the sprites that follow a creature
let _gWant = 0;               // the month asked for and not here yet (V4.08)
let _gWantTimer = null;       // gives up waiting for it
let _gBack = null;            // the card a month was opened from: {type, key, row, trail}
const GARDEN_LIGHT = 0xffe89a;
// How long the drawer waits for a month the window was asked for (ms).
const GARDEN_WAIT_MS = 4000;

const _GARDEN_CSS = [
  '#garden { position: absolute; right: 12px; top: 12px; width: 330px; z-index: 11;',
  '  display: none; max-height: calc(100vh - 24px); overflow-y: auto; box-sizing: border-box;',
  '  background: rgba(20,27,22,.93); color: #eaf1e6; border-radius: 10px;',
  '  padding: 12px 14px 12px; box-shadow: 0 6px 26px rgba(0,0,0,.45);',
  '  font-family: system-ui, sans-serif; font-size: 13px; line-height: 1.4; }',
  'body.garden-open #garden { display: block; }',
  'body.card-open #garden { display: none; }',
  'body.garden-open:not(.card-open) #hud { max-width: calc(100% - 394px); }',
  'body.garden-open:not(.card-open) #bottom-row { right: 384px; }',
  // Beside the map: a sheet over the top half, where the street and the house
  // see sky and roofs, so the planting it lights stays in sight below it.
  // The modes show the hint with an inline display (06-fly.js, 08-modes.js,
  // 20-walker.js), which only !important outranks.
  '@media (max-width: 600px) {',
  '  #garden { left: 12px; width: auto; max-height: calc(50vh - 12px); }',
  '  body.garden-open:not(.card-open) #hud, body.garden-open:not(.card-open) #bee-hint',
  '    { display: none !important; }',
  '  body.garden-open:not(.card-open) #bottom-row { right: 10px; }',
  '}',
  '#garden h3 { margin: 0 30px 8px 0; font-size: 16px; font-weight: 700; }',
  '#garden .gclose { position: absolute; right: 8px; top: 6px; background: none;',
  '  border: 0; color: #b5c4ae; font-size: 20px; line-height: 1; cursor: pointer;',
  '  padding: 2px 5px; min-width: 24px; min-height: 24px; }',
  '#garden .gclose:hover { color: #ffffff; }',
  '#garden .gbars { display: flex; gap: 1px; align-items: flex-end; margin: 2px 0 10px; }',
  '#garden .gbar { flex: 0 0 24px; display: flex; flex-direction: column; align-items: center; }',
  '#garden .gbar i { display: block; width: 16px; border-radius: 3px 3px 0 0; background: #e0b84a; }',
  '#garden .gbar.gap i { background: #e8a23a; height: 4px; }',
  '#garden .gbar span { font-size: 12px; color: #b5c4ae; margin-top: 2px; width: 22px;',
  '  text-align: center; border-radius: 4px; line-height: 18px; }',
  '#garden .gbar.now span { outline: 2px solid #ffe89a; color: #ffffff; font-weight: 700; }',
  '#garden .gtabs { display: flex; gap: 6px; margin: 0 0 8px; }',
  '#garden .gtabs button { flex: 1 1 0; font: inherit; font-weight: 600; cursor: pointer;',
  '  min-height: 30px; border-radius: 7px; border: 1px solid #4f7a4b; color: #dcebd6;',
  '  background: rgba(90,140,70,.14); }',
  '#garden .gtabs button[aria-selected="true"] { background: #3d7a3d; color: #ffffff;',
  '  border-color: #a5d6a7; }',
  '#garden .gsec { margin: 8px 0 3px; font-size: 12px; letter-spacing: .4px;',
  '  text-transform: uppercase; color: #b5c4ae; }',
  '#garden ul { list-style: none; margin: 0; padding: 0; }',
  '#garden .grow { display: flex; align-items: center; gap: 8px; min-height: 26px;',
  '  padding: 1px 6px; border-radius: 6px; border: 1px solid transparent; cursor: pointer; }',
  '#garden .grow:hover, #garden .grow:focus { border-color: #a5d6a7;',
  '  background: rgba(90,140,70,.22); outline: none; }',
  '#garden .gdot { flex: none; width: 12px; height: 12px; border-radius: 50%;',
  '  border: 1px solid rgba(255,255,255,.35); }',
  '#garden .gname { flex: 1 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis;',
  '  white-space: nowrap; }',
  '#garden .gn { flex: none; color: #cfdcc8; font-variant-numeric: tabular-nums; }',
  '#garden .gm { flex: none; min-width: 92px; white-space: nowrap; text-align: right;',
  '  color: #b5c4ae; font-size: 12px; }',
  '#garden details { margin: 6px 0 0; }',
  '#garden summary { cursor: pointer; color: #cfe8c8; min-height: 24px; line-height: 24px; }',
  '#garden .gnone, #garden .gabout { color: #b5c4ae; font-size: 12px; margin: 4px 0; }',
  '#garden .ggrp { margin: 8px 0 2px; font-weight: 600; color: #b7d8ea; }',
  '#garden .arow { display: flex; gap: 8px; align-items: center; padding: 3px 6px;',
  '  border-radius: 6px; border: 1px solid transparent; cursor: pointer; }',
  '#garden .arow:hover, #garden .arow:focus { border-color: #a5d6a7;',
  '  background: rgba(90,140,70,.22); outline: none; }',
  '#garden .arow .atext { display: flex; flex-direction: column; min-width: 0; }',
  // (Until V5.22 nothing here said how large: a photograph came in at its own
  // size, some 500 px, and pushed the drawer sideways.)
  '#garden .athumb { flex: none; width: 34px; height: 34px; border-radius: 6px;',
  '  overflow: hidden; background: #223126; text-align: center; line-height: 34px;',
  '  font-size: 18px; }',
  '#garden .athumb img { width: 34px; height: 34px; object-fit: cover; }',
  '#garden .how, #garden .cite { color: #b5c4ae; font-size: 12px; }',
  '#garden .rrow { padding: 3px 6px; border-radius: 6px; min-height: 24px; box-sizing: border-box; }',
  '#garden .rrow[data-open-fauna] { cursor: pointer; }',
  '#garden .rrow[data-open-fauna]:hover, #garden .rrow[data-open-fauna]:focus {',
  '  background: rgba(90,140,70,.22); outline: none; }',
  '#garden .ghint { margin: 10px 0 0; color: #b5c4ae; font-size: 12px; }',
  '#garden .gwould { margin: 0 0 8px; padding: 4px 6px; border-left: 3px solid #e8a23a; }',
  '#garden .wrow { display: flex; align-items: center; gap: 8px; min-height: 28px; }',
  '#garden .plant-one { flex: none; font: inherit; font-size: 12px; cursor: pointer;',
  '  border-radius: 5px; min-height: 24px; color: #10200f; background: #8fc47e;',
  '  border: 1px solid #b6dfa6; padding: 2px 8px; }',
  '#garden .plant-one:disabled { cursor: default; color: #dcebd6; background: rgba(90,140,70,.22);',
  '  border-color: #4f7a4b; }',
  '#inspect-card .ilight { display: block; margin: 8px 0 2px; font: inherit; font-weight: 600;',
  '  min-height: 28px; padding: 3px 10px; border-radius: 7px; cursor: pointer;',
  '  color: #eaf1e6; background: rgba(90,140,70,.22); border: 1px solid #5f8a5a; }',
  '#inspect-card .ilight[aria-pressed="true"] { background: #3d7a3d; border-color: #ffe89a; }',
].join('\n');

function _gStyle() {
  if (document.getElementById('garden-style')) return;
  const st = document.createElement('style');
  st.id = 'garden-style';
  st.textContent = _GARDEN_CSS;
  document.head.appendChild(st);
}

function _gEl() {
  let el = document.getElementById('garden');
  if (el) return el;
  _gStyle();
  el = document.createElement('div');
  el.id = 'garden';
  el.setAttribute('role', 'region');
  el.setAttribute('aria-label', 'In this garden');
  document.body.appendChild(el);
  el.addEventListener('click', _gClick);
  el.addEventListener('keydown', _gKey);
  el.addEventListener('mouseover', _gOver);
  el.addEventListener('focusin', _gOver);
  el.addEventListener('mouseout', _gOut);
  el.addEventListener('focusout', _gOut);
  el.addEventListener('toggle', _gToggle, true);    // toggle does not bubble
  return el;
}

function _gAttr(s) { return esc(String(s == null ? '' : s)).replace(/"/g, '&quot;'); }

// ── the drawer ──────────────────────────────────────────────────────────────

// The year in twelve bars, the month shown ringed (the month asked for, while
// it comes). Since V4.08 each is a button that opens its month (28c-months.js),
// where the window listens for one; else a picture, as V4.06 drew it.
function _gBars(g) {
  const most = Math.max(1, ...g.bars.map((b) => b.kinds | 0));
  const shown = _gWant || g.month;
  const open = typeof monthsOpen === 'function' && monthsOpen();
  const said = g.bars.map((b) => b.letter + ' ' + (b.kinds | 0)).join(', ');
  let h = open
    ? '<div class="gbars" role="group" data-months aria-label="The year here: open a month">'
    : '<div class="gbars" role="img" aria-label="'
      + _gAttr('Kinds in flower here each month: ' + said) + '">';
  for (const b of g.bars) {
    const px = b.kinds ? Math.max(4, Math.round(44 * b.kinds / most)) : 0;
    const cls = 'gbar' + (b.m === shown ? ' now' : '') + (b.gap ? ' gap' : '');
    const inner = '<i' + (b.gap ? '' : ' style="height:' + px + 'px"') + '></i><span>'
      + esc(b.letter) + '</span>';
    const words = _gAttr(_gBarWords(b));
    h += open
      ? '<button type="button" class="' + cls + '" data-gmonth="' + b.m + '" tabindex="'
        + (b.m === shown ? 0 : -1) + '"' + (b.m === shown ? ' aria-current="true"' : '')
        + ' aria-label="' + words + '" title="' + words + '">' + inner + '</button>'
      : '<div class="' + cls + '" title="' + words + '">' + inner + '</div>';
  }
  return h + '</div>';
}

// ── a month asked for (V4.08, F322; 28c-months.js asks) ─────────────────────

// Ring the month asked for and dim the lists until the window's push brings
// it; nothing to wait for when it is the month already shown.
function gardenWant(m) {
  clearTimeout(_gWantTimer);
  _gWant = GARDEN && GARDEN.month !== m ? m : 0;
  if (_gWant) {
    _gWantTimer = setTimeout(() => { _gWant = 0; if (GARDEN_OPEN) renderGarden(); },
                             GARDEN_WAIT_MS);
  }
  if (GARDEN_OPEN) renderGarden('[data-gmonth="' + m + '"]');
}

// A month on a card: the card gives way to the drawer on that month, which
// keeps a link back to it and marks the card's plant or animal wherever it
// lists it (`row` is the row of months clicked: bloom, fruit, flying, here).
function gardenFromCard(card, tab, row, m) {
  const back = { type: card.type, key: card.key, row: row || '', trail: cardTrail.slice() };
  clearSelection();                  // its lights go out with it
  _gBack = back;
  _gTab = tab === 'animals' ? 'animals' : 'plants';
  // ... and the window's 🌼 follows; the focus goes to the month, as the
  // card's button it was on has gone.
  showGarden(true, true, m ? '[data-gmonth="' + m + '"]' : null);
}

function _gBackLink() {
  if (!_gBack) return '';
  const e = _gBack.type === 'fauna' ? DOSSIER.fauna[_gBack.key]
                                    : DOSSIER.plants[String(_gBack.key)];
  return e ? '<button type="button" class="gback" data-gback>← back to '
    + esc(e.name) + '</button>' : '';
}

// Where the focus was, to put it back after the drawer is drawn again (a push
// redraws it under a person reading it with the keyboard).
function _gFocusOf(el) {
  const a = document.activeElement;
  if (!a || a === el || !el.contains(a)) return null;
  for (const name of ['data-gmonth', 'data-gtab', 'data-gplant', 'data-gcritter',
                      'data-open-fauna', 'data-gback', 'data-gclose']) {
    if (a.hasAttribute(name)) {
      const v = a.getAttribute(name);
      return v ? '[' + name + '="' + CSS.escape(v) + '"]' : '[' + name + ']';
    }
  }
  return null;
}

function _gBarWords(b) {
  const name = b.name || b.letter;
  if (b.gap) return name + ': nothing here in flower';
  return name + ': ' + (b.kinds | 0) + (b.kinds === 1 ? ' kind' : ' kinds') + ' in flower';
}

function _gKinds(n) { return n + (n === 1 ? ' kind' : ' kinds'); }

// The card a month was opened from is about this plant or animal (V4.08).
function _gIsFrom(type, key) {
  return !!_gBack && _gBack.type === type && String(_gBack.key) === String(key);
}
function _gMark(type, key) {
  return _gIsFrom(type, key) ? ' gfrom" aria-current="true' : '';
}

function _gPlantRow(r) {
  return '<li class="grow' + _gMark('plant', r.plant_id) + '" data-gplant="'
    + _gAttr(r.plant_id) + '" tabindex="0">'
    + '<span class="gdot" style="background:' + _gAttr(r.color || '#7d8f77') + '"></span>'
    + '<span class="gname">' + esc(r.name) + '</span>'
    + '<span class="gn">×' + (r.count | 0) + '</span>'
    + '<span class="gm">' + esc(r.months || '') + '</span></li>';
}

function _gFold(key, summary, rows, open) {
  if (!rows.length) return '';
  const isOpen = key in _gFolds ? _gFolds[key] : !!open;
  return '<details data-gfold="' + key + '"' + (isOpen ? ' open' : '') + '><summary>'
    + esc(summary) + '</summary><ul>' + rows.map(_gPlantRow).join('') + '</ul></details>';
}

function _gPlants(g) {
  let h = '<div class="gsec">In flower in ' + esc(g.name)
    + (g.flowering.length ? ' · ' + _gKinds(g.flowering.length) : '') + '</div>';
  if (g.flowering.length) h += '<ul>' + g.flowering.map(_gPlantRow).join('') + '</ul>';
  else h += '<div class="gnone">Nothing here is in flower in ' + esc(g.name) + '.</div>';
  const grasses = g.grasses.length;
  h += _gFold('grasses', 'and ' + grasses + (grasses === 1 ? ' grass' : ' grasses')
    + ' in flower', g.grasses, false);
  h += _gFold('fruit', 'In fruit · ' + _gKinds(g.fruit.length), g.fruit,
              !g.flowering.length);
  h += _gFold('later', 'Flowering later · ' + _gKinds(g.later.length), g.later, false);
  h += _gFold('done', 'Done for this year · ' + _gKinds(g.done.length), g.done, false);
  h += _gFold('unknown', 'No flowering recorded · ' + _gKinds(g.unknown.length),
              g.unknown, false);
  return h;
}

const _G_TAXON = { bee: 'bee', butterfly: 'lepidoptera', moth: 'lepidoptera',
  bird: 'bird', mammal: 'mammal' };      // (and all the others are other insects)

// The animals the picture draws now, each once, by the roster's groups.
function _gDrawn() {
  const byKind = {}, seen = new Set();
  for (const c of (typeof WILDLIFE !== 'undefined' ? WILDLIFE : [])) {
    if (!c || !c.name || seen.has(c.name)) continue;
    seen.add(c.name);
    (byKind[c.kind] = byKind[c.kind] || []).push(c.name);
  }
  return { byKind: byKind, n: seen.size };
}

function _gAnimalRow(name, kind) {
  const f = DOSSIER.fauna && DOSSIER.fauna[name];
  const taxon = (f && f.taxon) || _G_TAXON[kind] || 'other_insect';
  const p = faunaPhoto(name);
  return '<li class="arow' + _gMark('fauna', name) + '" data-gcritter="' + _gAttr(name) + '"'
    + (f ? ' data-open-fauna="' + _gAttr(name) + '"' : '') + ' tabindex="0">'
    + animalThumb(name, taxon) + '<span class="atext"><b>' + esc(name) + '</b>'
    + (p ? '<span class="cite">photo: ' + esc(p.credit) + '</span>' : '')
    + '</span></li>';
}

// The card a month was opened from, at the head of its tab: what the drawer
// says of its plant or animal in the month shown, in the drawer's own words,
// so it need not be hunted for down a long list (its row there is marked too).
// Not while the month is on its way: it would be the last month's.
const _G_SEASON_SAYS = { flying: [' flies in ', ' does not fly in '],
  here: [' is here in ', ' is not here in '] };
function _gFromLine(g, out) {
  if (!_gBack || _gWant) return '';
  const fauna = _gBack.type === 'fauna';
  if (fauna !== (_gTab === 'animals')) return '';
  const e = fauna ? DOSSIER.fauna && DOSSIER.fauna[_gBack.key]
    : DOSSIER.plants && DOSSIER.plants[String(_gBack.key)];
  if (!e) return '';
  const words = fauna ? _gAnimalSays(g, out, e) : _gPlantSays(g, e);
  if (!words) return '';
  return '<div class="gfromline"' + (fauna ? ' data-gcritter="' + _gAttr(e.name) + '"'
    : ' data-open-plant="' + _gAttr(_gBack.key) + '"') + '><b>' + esc(e.name) + '</b>'
    + esc(words) + '</div>';
}

// "flies in June: pollen from Wild Raspberry · not drawn in the picture now",
// "does not fly in December": its season by the card's own row, what it is
// recorded eating here then, and whether the picture draws it now. Nothing
// claimed of why not.
function _gAnimalSays(g, out, e) {
  const rows = e.year || [];
  const row = rows.find((r) => r.row === _gBack.row) || rows[0];
  const says = row && _G_SEASON_SAYS[row.row];
  if (!says) return '';
  if (!(row.months || []).includes(g.month)) return says[1] + g.name;
  const rec = (g.recorded || []).find((r) => r.name === e.name);
  const drawn = Object.keys(out.byKind).some((k) => out.byKind[k].includes(e.name));
  const gap = !rec && (e.gaps || []).includes(g.month);
  return says[0] + g.name + (rec ? ': ' + rec.what : gap ? ': nothing here feeds it then' : '')
    + (drawn ? ' · in the picture now' : ' · not drawn in the picture now');
}

// Plant one from a month (V4.09, F335): in a month of its own season when
// nothing here feeds the card's animal, up to three natives not in the design
// that would (src/what_it_feeds.py `_would_feed`), each with Plant one where
// the window can put it on the trowel.
function _gWould(g) {
  if (!_gBack || _gWant || _gBack.type !== 'fauna' || _gTab !== 'animals') return '';
  const e = DOSSIER.fauna && DOSSIER.fauna[_gBack.key];
  if (!e || !(e.gaps || []).includes(g.month)) return '';
  if ((g.recorded || []).some((r) => r.name === e.name)) return '';
  const names = DOSSIER.would_names || {};
  const ids = ((e.would || {})[String(g.month)] || []).filter((i) => names[String(i)]);
  if (!ids.length) return '';
  let h = '<div class="gwould"><div class="gabout">Natives that would feed it in ' + esc(g.name)
    + ', planted:</div><ul>';
  for (const pid of ids) {
    h += '<li class="wrow"><span class="gname">' + esc(names[String(pid)]) + '</span>'
      + (typeof canPlant === 'function' && canPlant(pid)
        ? '<button class="plant-one" data-plant-one="' + _gAttr(pid) + '">Plant one</button>' : '')
      + '</li>';
  }
  return h + '</ul></div>';
}

// "in flower in June", "done flowering for this year · fruit held on the
// plant": the sections of the Plants tab its rows are in.
function _gPlantSays(g, e) {
  const pid = String(_gBack.key);
  const has = (list) => (list || []).some((r) => String(r.plant_id) === pid);
  const said = [];
  if (has(g.flowering) || has(g.grasses)) said.push('in flower in ' + g.name);
  else if (has(g.later)) said.push('flowering later');
  else if (has(g.done)) said.push('done flowering for this year');
  else if (has(g.unknown)) said.push('no flowering recorded');
  if (has(g.fruit)) {
    const year = (e.year || []).find((r) => r.row === 'fruit');
    said.push(year && (year.held || []).includes(g.month) ? 'fruit held on the plant'
      : 'in fruit');
  }
  return said.length ? ': ' + said.join(' · ') : '';
}

function _gAnimals(g) {
  const out = _gDrawn();
  let h = '<div class="gsec">In the picture now · ' + out.n + '</div>';
  if (typeof beeMode !== 'undefined' && beeMode) {
    h += '<div class="gnone">Hidden while you fly: Look or Walk to see them.</div>';
  } else if (!insectsOn) {
    h += '<div class="gnone">' + esc(INSECTS_OFF) + '</div>';
  } else if (!out.n) {
    h += '<div class="gnone">No animal is drawn in the picture at this moment.</div>';
  }
  for (const k of _KIND_ORDER) {
    const list = out.byKind[k];
    if (!list || !list.length) continue;
    const named = [], latin = [];
    for (const name of list) {
      const f = DOSSIER.fauna && DOSSIER.fauna[name];
      (f && f.english === false ? latin : named).push(name);
    }
    h += '<div class="ggrp">' + esc(_KIND_LABEL[k] || k) + ' · ' + list.length + '</div>';
    h += '<ul>' + named.map((n) => _gAnimalRow(n, k)).join('') + '</ul>';
    if (latin.length) {
      const key = 'latin-' + k;
      const open = key in _gFolds ? _gFolds[key] : false;
      h += '<details data-gfold="' + key + '"' + (open ? ' open' : '') + '><summary>and '
        + latin.length + ' known only by a Latin name</summary><ul>'
        + latin.map((n) => _gAnimalRow(n, k)).join('') + '</ul></details>';
    }
  }
  const rec = g.recorded || [];
  if (rec.length) {
    const open = 'recorded' in _gFolds ? _gFolds.recorded : !out.n;
    h += '<details data-gfold="recorded"' + (open ? ' open' : '') + '><summary>'
      + esc('Recorded eating these plants in ' + g.name + ' · ' + rec.length)
      + '</summary><div class="gabout">' + esc(g.about || '') + '</div><ul>';
    for (const r of rec) {
      const f = DOSSIER.fauna && DOSSIER.fauna[r.name];
      h += '<li class="rrow' + _gMark('fauna', r.name) + '"'
        + (f ? ' data-open-fauna="' + _gAttr(r.name)
        + '" data-gcritter="' + _gAttr(r.name) + '" tabindex="0"' : '') + '><b>'
        + esc(r.name) + '</b><span class="how"> ' + esc(r.what)
        + (r.in_flight ? ' · in flight' : '') + '</span></li>';
    }
    h += '</ul></details>';
  } else {
    h += '<div class="gabout">Nothing is recorded eating these plants in '
      + esc(g.name) + '.</div>';
  }
  return h;
}

function renderGarden(focusSel) {
  const el = _gEl();
  document.body.classList.toggle('garden-open', GARDEN_OPEN);
  if (!GARDEN_OPEN) { el.innerHTML = ''; return; }
  const g = GARDEN;
  const keep = el.scrollTop;
  const focus = focusSel || _gFocusOf(el);
  if (!g) {
    el.innerHTML = '<button class="gclose" data-gclose aria-label="Close In this garden"'
      + ' title="Close">×</button><h3>In this garden</h3>'
      + '<div class="gnone">Nothing is planted yet.</div>';
    return;
  }
  const out = _gDrawn();
  // The month asked for is named at once; its lists come with the push.
  const wanted = _gWant && g.bars[_gWant - 1];
  let h = '<button class="gclose" data-gclose aria-label="Close In this garden"'
    + ' title="Close">×</button>' + _gBackLink()
    + '<h3>In this garden · ' + esc(wanted ? wanted.name : g.name) + '</h3>' + _gBars(g)
    + '<div class="gtabs" role="tablist">'
    + '<button type="button" role="tab" data-gtab="plants" aria-selected="'
    + (_gTab === 'plants') + '">Plants · ' + _gKinds(g.kinds) + '</button>'
    + '<button type="button" role="tab" data-gtab="animals" aria-selected="'
    + (_gTab === 'animals') + '">Animals' + (wanted ? '' : ' · ' + out.n + ' here')
    + '</button></div>'
    + '<div role="tabpanel"' + (wanted ? ' class="gbusy" aria-busy="true"' : '') + '>'
    + _gFromLine(g, out) + _gWould(g) + (_gTab === 'plants' ? _gPlants(g) : _gAnimals(g)) + '</div>'
    + '<p class="ghint">'
    + (typeof monthsOpen === 'function' && monthsOpen() ? 'Click a month to go to it. ' : '')
    + (_gTab === 'plants'
      ? 'Hover a name to light its plants in the picture; click it for its card.'
      : 'Hover a name to find it in the picture; click it for its card.') + '</p>';
  el.innerHTML = h;
  el.scrollTop = keep;
  if (focus) { const f = el.querySelector(focus); if (f) f.focus(); }
}

// ── what a person does in it ────────────────────────────────────────────────

function _gToggle(ev) {
  const d = ev.target;
  if (d && d.matches && d.matches('details[data-gfold]')) {
    _gFolds[d.getAttribute('data-gfold')] = d.open;
  }
}

function _gOpenCard(type, key) {
  // The card takes the drawer's place, and its back link returns to it.
  _gBack = null;
  resetCardTrail();
  cardTrail.push({ type: 'garden', key: '' });
  selection = null;
  openCard(type, key, true);
}

// ← back to the card a month was opened from, with the trail it had.
function _gBackToCard() {
  const b = _gBack;
  _gBack = null;
  if (!b) return;
  resetCardTrail();
  cardTrail.push(...b.trail);
  selection = null;
  openCard(b.type, b.key, true);
}

function _gClick(ev) {
  const t = ev.target.closest('[data-gclose],[data-gtab],[data-gplant],[data-open-fauna],'
    + '[data-gmonth],[data-gback],[data-plant-one]');
  if (!t) return;
  ev.preventDefault();
  if (t.hasAttribute('data-plant-one')) {
    if (typeof plantOne === 'function') plantOne(t);
  } else if (t.hasAttribute('data-gclose')) {
    showGarden(false, true);
  } else if (t.hasAttribute('data-gmonth')) {
    if (typeof chooseMonth === 'function') chooseMonth(Number(t.getAttribute('data-gmonth')));
  } else if (t.hasAttribute('data-gback')) {
    _gBackToCard();
  } else if (t.hasAttribute('data-gtab')) {
    _gTab = t.getAttribute('data-gtab');
    _gRing('');
    renderGarden('[data-gtab="' + _gTab + '"]');
  } else if (t.hasAttribute('data-gplant')) {
    const pid = Number(t.getAttribute('data-gplant'));
    _gPinned = { ids: [pid], key: 'plant:' + pid };
    _gHover = null;
    _gOpenCard('plant', pid);
    _gRelight();
  } else {
    _gRing('');
    _gOpenCard('fauna', t.getAttribute('data-open-fauna'));
    if (typeof comeToIt === 'function') comeToIt(t.getAttribute('data-open-fauna'));       // 10d-cometo.js (V5.30)
  }
}

function _gKey(ev) {
  if (ev.key === 'Enter' && ev.target.matches('[data-gplant],[data-open-fauna]')) _gClick(ev);
}

function _gOver(ev) {
  const plant = ev.target.closest && ev.target.closest('[data-gplant],[data-open-plant]');
  if (plant) {
    const pid = Number(plant.getAttribute('data-gplant') || plant.getAttribute('data-open-plant'));
    if (!_gHover || _gHover[0] !== pid) { _gHover = [pid]; _gRelight(); }
    return;
  }
  const crit = ev.target.closest && ev.target.closest('[data-gcritter],[data-open-fauna]');
  if (crit) _gRing(crit.getAttribute('data-gcritter') || crit.getAttribute('data-open-fauna'));
}

function _gOut(ev) {
  if (!ev || !ev.target || !ev.target.closest) return;
  const row = ev.target.closest('[data-gplant],[data-open-plant],[data-gcritter],[data-open-fauna]');
  if (!row) return;
  const to = ev.relatedTarget;
  if (to && row.contains(to)) return;              // still inside the row
  if (row.matches('[data-gplant],[data-open-plant]')) { _gHover = null; _gRelight(); }
  else _gRing('');
}

// ── the lights: rings on the ground round each plant of a kind ──────────────

function _gDisposeLights() {
  if (!gardenGroup) return;
  scene.remove(gardenGroup);
  gardenGroup.traverse((o) => {
    if (o.geometry) o.geometry.dispose();
    if (o.material) o.material.dispose();
  });
  gardenGroup = null;
}

// The plants of these kinds standing in the scene on screen.
function gardenPlants(ids) {
  const want = new Set((ids || []).map(Number));
  const sc = (typeof lastSceneObj !== 'undefined') ? lastSceneObj : null;
  return want.size && sc ? (sc.plants || []).filter((p) => standing(p) && want.has(p.plant_id))
    : [];
}

function _gRelight() {
  _gDisposeLights();
  const ids = _gHover || (_gPinned && _gPinned.ids);
  const plants = gardenPlants(ids);
  if (!plants.length || typeof scene === 'undefined') return;
  gardenGroup = new THREE.Group();
  gardenGroup.name = 'garden-lights';
  const ringMat = new THREE.MeshBasicMaterial({ color: GARDEN_LIGHT, side: THREE.DoubleSide,
    transparent: true, opacity: 0.95, depthWrite: false, polygonOffset: true,
    polygonOffsetFactor: -8, polygonOffsetUnits: -16 });
  const discMat = new THREE.MeshBasicMaterial({ color: GARDEN_LIGHT, side: THREE.DoubleSide,
    transparent: true, opacity: 0.18, depthWrite: false, polygonOffset: true,
    polygonOffsetFactor: -8, polygonOffsetUnits: -16 });
  for (const p of plants) {
    // The crown's own size, and a band a person can see from the street.
    const r = Math.max(0.22, (p.canopy_m || 0.5) / 2 + 0.06);
    const w = Math.max(0.07, r * 0.16);
    const ring = new THREE.Mesh(new THREE.RingGeometry(r, r + w, 48).rotateX(-Math.PI / 2), ringMat);
    const disc = new THREE.Mesh(new THREE.CircleGeometry(r, 48).rotateX(-Math.PI / 2), discMat);
    onGround(p.x, p.y, lastTerrain, 0.05);          // sets _v and _q (02-plants.js)
    for (const m of [ring, disc]) {
      m.position.copy(_v); m.quaternion.copy(_q);
      m.renderOrder = 20;
      gardenGroup.add(m);
    }
  }
  scene.add(gardenGroup);
}

// Whether a card's button has these plants lit (25-cards.js asks when it draws).
function gardenIsPinned(key) { return !!(_gPinned && _gPinned.key === key); }

function _gPin(ids, key) {
  _gPinned = ids && ids.length ? { ids: ids.map(Number), key: key } : null;
  _gRelight();
}

// The card closed (10-inspect.js clearSelection): what it lit goes out.
function gardenCardClosed() {
  _gPinned = null; _gHover = null;
  _gRing('');
  _gRelight();
  if (GARDEN_OPEN) renderGarden();
}

// ── a creature found: a ring that follows it, and its name ──────────────────

function _gRingTexture() {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 128;
  const g = cv.getContext('2d');
  g.strokeStyle = 'rgba(20,27,22,.85)'; g.lineWidth = 14;
  g.beginPath(); g.arc(64, 64, 50, 0, Math.PI * 2); g.stroke();
  g.strokeStyle = '#ffe89a'; g.lineWidth = 8;
  g.beginPath(); g.arc(64, 64, 50, 0, Math.PI * 2); g.stroke();
  const tex = new THREE.CanvasTexture(cv);
  if (THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function _gRing(name) {
  name = name || '';
  if (name === _gRingName) return;
  _gRingName = name;
  if (_gCrit) {
    for (const s of [_gCrit.ring, _gCrit.label]) {
      scene.remove(s);
      if (s.material.map) s.material.map.dispose();
      s.material.dispose();
    }
    _gCrit = null;
  }
  if (!name || typeof scene === 'undefined') return;
  const ring = new THREE.Sprite(new THREE.SpriteMaterial({ map: _gRingTexture(),
    transparent: true, depthTest: false, depthWrite: false, sizeAttenuation: false }));
  ring.renderOrder = 998;
  ring.scale.set(0.075, 0.075, 1);       // a constant size on screen, near or far
  const label = makeTextSprite();
  setSpriteText(label, name);
  label.material.sizeAttenuation = false;
  label.scale.set((label.userData.aspect || 4) * 0.034, 0.034, 1);
  ring.visible = label.visible = false;
  scene.add(ring, label);
  _gCrit = { ring: ring, label: label };
}

const _gAt = new THREE.Vector3();
// Each frame (08-modes.js, typeof-guarded): the ring and the name follow the
// creature; while it is not drawn (flying, or not out now) they hide.
function stepGarden() {
  if (!_gCrit) return;
  let found = null;
  if (wildlifeGroup && wildlifeGroup.visible) {
    for (const c of wildlifeCritters) {
      const info = c.obj && c.obj.userData.critterInfo;
      if (info && info.name === _gRingName) { found = c.obj; break; }
    }
  }
  _gCrit.ring.visible = _gCrit.label.visible = !!found;
  if (!found) return;
  found.getWorldPosition(_gAt);
  _gCrit.ring.position.copy(_gAt);
  // The name just above the ring, at the ring's size on screen.
  const d = Math.max(0.5, camera.position.distanceTo(_gAt));
  _gCrit.label.position.set(_gAt.x, _gAt.y + d * 0.05, _gAt.z);
}

// Is the drawer about the animals now (27-views.js shows the creature-speed
// chips while one is the subject)?
function gardenShowsAnimals() { return GARDEN_OPEN && _gTab === 'animals'; }

// ── the card's light (25-cards.js draws the button) ─────────────────────────

function _gCardClick(ev) {
  const t = ev.target.closest && ev.target.closest('[data-light-plants]');
  if (!t) return;
  ev.preventDefault();
  const key = t.getAttribute('data-light-key');
  if (gardenIsPinned(key)) _gPin(null);
  else _gPin(t.getAttribute('data-light-plants').split(',').filter(Boolean), key);
  t.setAttribute('aria-pressed', gardenIsPinned(key) ? 'true' : 'false');
}

(function () {
  const card = document.getElementById('inspect-card');
  if (!card) return;
  _gStyle();
  card.addEventListener('click', _gCardClick);
  card.addEventListener('mouseover', _gOver);
  card.addEventListener('focusin', _gOver);
  card.addEventListener('mouseout', _gOut);
  card.addEventListener('focusout', _gOut);
})();

// ── host hooks ──────────────────────────────────────────────────────────────

function showGarden(on, fromPage, focusSel) {
  GARDEN_OPEN = !!on;
  if (!GARDEN_OPEN) { _gHover = null; _gBack = null; _gRing(''); _gRelight(); }
  renderGarden(focusSel);
  // Closed in the page (its ×): the window's 🌼 button follows.
  if (fromPage && typeof _bridge !== 'undefined' && _bridge && _bridge.gardenShown) {
    _bridge.gardenShown(GARDEN_OPEN);
  }
}

// Pushed with each scene by src/scene3d_window.py (src/garden_list.py).
window.permaSetGarden = function (block) {
  GARDEN = block && Array.isArray(block.bars) ? block : null;
  // The month asked for has come (V4.08); another month's push, a slider
  // moving under it, leaves it waiting.
  if (!GARDEN || GARDEN.month === _gWant) { _gWant = 0; clearTimeout(_gWantTimer); }
  if (GARDEN_OPEN) renderGarden();
  _gRelight();                       // the plants moved, grew or went
};

// The 🌼 button in row 1.
window.permaShowGarden = function (on) { showGarden(on, false); };

// The Fly door's ✨ Show its plants: its card open with *Light its plants
// here* pressed, from wherever the camera is; the flight goes on. The card's
// button is the one light, so what is lit is what the card lists, in its
// count, and pressing it again puts them out (the Fly door's own list of the
// creature's plants can hold a kind the card does not name). Only a creature
// with no card is lit from the window's list.
window.permaShowCreature = function (c) {
  if (!c || !c.name) return;
  const key = 'fauna:' + c.name;
  if (DOSSIER.fauna && DOSSIER.fauna[c.name]) {
    resetCardTrail();
    selection = null;
    _gPinned = null;
    _gHover = null;
    openCard('fauna', c.name, true);
    const button = document.querySelector('#inspect-card [data-light-plants]');
    if (button) button.click();
    else _gRelight();
    return;
  }
  _gPin((c.plant_ids || []).map(Number), key);
};
