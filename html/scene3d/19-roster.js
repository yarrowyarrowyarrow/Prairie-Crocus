// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html — it shares the global scope
// with its siblings, so load ORDER is dependency order. Do not add ES
// `import`/`export` here.

// ── Who lives here: the roster and the labels (V2.46 split) ─────────────────
//
// Split out of 07-wildlife.js when that file reached its 800-line ceiling
// (creature life-size scaling and obstacle collision landed in the same
// increment). The line the split follows: 07 is the ANIMALS — how they are
// built, how big they are, where they go, what their wings do. This file is
// everything that *explains* them to a person — the corner roster and the
// floating name labels (P5: make the invisible ecology visible). Since V4.06
// the 3D window lists them in In this garden (28b-garden.js); the roster and
// the labels are the reference ecosystems' *Identify* now.
//
// `wildLabelsOn`, `WILD_SUMMARY`, `WILDLIFE`, `wildlifeGroup` and
// `wildlifeCritters` are all declared in 07-wildlife.js and shared through the
// classic-script global scope, as everywhere else in this viewer.

// The heading over each kind of animal, in the order they are read: every `kind` Python
// gives one (src/scene_wildlife.py; tests/test_insect_forms.py holds the two equal), or
// it is counted and named nowhere. A wasp and a true bug have no sign of their own, and
// since V5.30 they are not listed under somebody else's.
const _KIND_LABEL = { bee: '🐝 Bees', butterfly: '🦋 Butterflies', moth: '🌙 Moths',
  wasp: 'Wasps & sawflies', fly: '🪰 Flies & dragonflies', beetle: '🐞 Beetles',
  bug: 'True bugs & aphids', ant: '🐜 Ants', grasshopper: '🦗 Grasshoppers & crickets',
  bird: '🐦 Birds', mammal: '🦇 Mammals' };
const _KIND_ORDER = Object.keys(_KIND_LABEL);

// The roster (V3.39). Until now a wall: every creature out, by group, under a
// count of everything the plants support. The owner: the standalone "who
// lives here" "simply overwhelms and does not encourage learning". So one
// line, and the creatures out now folded under it, each a link to its card
// (25-cards.js), the ones known only by a Latin name folded again. The count
// is the scene's animals recorded as food for (src/scene_dossier.py `reach`,
// the V3.20 rule: each once, shelter alone not counted), and falls back to
// the summary pushed with the creatures.
let _rosterOpen = false;

function _rosterTotal() {
  const reach = (typeof DOSSIER !== 'undefined' && DOSSIER && DOSSIER.reach)
    || WILD_SUMMARY || {};
  return Object.values(reach).reduce((a, b) => a + (b | 0), 0);
}

function _rosterRow(name) {
  const known = DOSSIER.fauna && DOSSIER.fauna[name];
  return '<div class="row' + (known ? ' link" data-open-fauna="' + _escHtml(name)
    + '" tabindex="0' : '') + '">' + _escHtml(name) + '</div>';
}

// Shown or not, said on the body too, so the summary keeps clear of the
// roster only while it is there (V4.04).
function _rosterShown(el, on) {
  el.style.display = on ? 'block' : 'none';
  document.body.classList.toggle('roster-open', !!on);
}

function updateRoster() {
  const el = document.getElementById('wild-roster');
  if (!el) return;
  if (!wildLabelsOn || !WILDLIFE.length) { _rosterShown(el, false); return; }
  const byKind = {}, seen = new Set();
  for (const c of WILDLIFE) {
    if (!c.name || seen.has(c.name)) continue;
    seen.add(c.name);
    (byKind[c.kind] = byKind[c.kind] || []).push(c.name);
  }
  const total = _rosterTotal();
  let html = '<h4>' + (total ? 'This landscape is recorded as food for ' + total
    + ' kinds of animals.' : 'Who is out') + '</h4>';
  html += '<details class="outnow"' + (_rosterOpen ? ' open' : '') + '><summary>'
    + seen.size + (seen.size === 1 ? ' is' : ' are') + ' out now</summary>';
  for (const k of _KIND_ORDER) {
    const list = byKind[k]; if (!list || !list.length) continue;
    const named = [], latin = [];
    for (const name of list) {
      const f = DOSSIER.fauna && DOSSIER.fauna[name];
      (f && f.english === false ? latin : named).push(name);
    }
    html += '<div class="grp">' + (_KIND_LABEL[k] || k) + ' · ' + list.length + '</div>';
    html += named.map(_rosterRow).join('');
    if (latin.length) {
      html += '<details class="latin"><summary>and ' + latin.length
        + ' known only by a Latin name</summary>' + latin.map(_rosterRow).join('')
        + '</details>';
    }
  }
  el.innerHTML = html + '</details>';
  _rosterShown(el, true);
  const fold = el.querySelector('details.outnow');
  if (fold) fold.addEventListener('toggle', () => { _rosterOpen = fold.open; });
}
function _escHtml(s) {
  return String(s || '').replace(/[&<>]/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
}

function buildWildLabels() {
  clearWildLabels();
  if (!wildlifeGroup) return;
  for (const c of wildlifeCritters) {
    const lab = makeTextSprite(); setSpriteText(lab, c.obj.userData.critterInfo.name || '?');
    lab.material.depthTest = true;      // occlude behind plants → less clutter
    lab.renderOrder = 5;
    wildlifeGroup.add(lab); c.label = lab;
  }
}
function clearWildLabels() {
  for (const c of wildlifeCritters) {
    if (c.label) {
      wildlifeGroup && wildlifeGroup.remove(c.label);
      if (c.label.material.map) c.label.material.map.dispose();
      c.label.material.dispose(); c.label = null;
    }
  }
}

window.permaSetWildlifeLabels = function (on) {
  wildLabelsOn = !!on;
  if (wildLabelsOn) { buildWildLabels(); updateRoster(); }
  else { clearWildLabels(); const el = document.getElementById('wild-roster'); if (el) _rosterShown(el, false); }
};

// V2.12's "Show its plants" spotlight (a glowing column and a name label over
// each plant, and one of the creature touring them) went in V4.06: a
// creature's card lights its plants now, rings on the ground with no labels
// (28b-garden.js, the owner's YD17), and the Fly door's ✨ presses it.
