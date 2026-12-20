// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings, so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── The mode's instructions fold to the corner (V4.37, F377) ────────────────
// The owner, 19 December 2026: "When I open "fly as", the instructions should
// be minimizable, the whole tab can be minimized to the corner to no block
// the view of the bee visually." The hint (#bee-hint) sits at the bottom
// centre, which since V4.34 is where the insect you fly as is drawn, and it
// is three lines long in a narrow window.
//
// A − at the hint's end folds it; folded, a chip in the corner (with the
// graphics note and the creature chips, clear of the middle) keeps what
// changes while flying: how many flowers are drunk from of how many, and the
// way to the nearest. A press on the chip, or H, opens it again. Walk has the
// same hint and folds the same way. The choice is kept for the session and,
// where the page may store it, for the next.
//
// Nothing that writes the hint knows: they show and hide it as they did
// (setBeeVisionUI, setWalkHintUI, viewerSay, the tour), and this watches the
// element. A line that asks for an answer (the tour's "plant one" buttons)
// opens the hint, since a folded one could not be answered.

let HINT_FOLDED = false;
try { HINT_FOLDED = localStorage.getItem('pc-hint-folded') === '1'; } catch (_) {}

const _HINT_FOLD_CSS = [
  'body.hint-folded #bee-hint { display: none !important; }',
  '#hint-fold, #hint-chip { font: 13px system-ui, sans-serif; color: #eef4ec;',
  '  background: rgba(18,28,20,.86); border: 1px solid #3a5a3a; border-radius: 8px;',
  '  min-width: 24px; min-height: 24px; cursor: pointer; pointer-events: auto; display: none; }',
  // On the hint's top right corner, placed from where the hint is drawn
  // (syncHintFold): out of the row's flow, so the row lays out as it did.
  '#hint-fold { position: absolute; width: 26px; height: 26px; padding: 0;',
  '  border-radius: 13px; line-height: 1; }',
  '#hint-chip { padding: 4px 10px; line-height: 1.4; }',
  '#hint-fold:hover, #hint-chip:hover { background: rgba(90,140,70,.38); }',
  '#hint-fold:focus-visible, #hint-chip:focus-visible { outline: 3px solid #b6dfa6; }',
].join('\n');

// What the chip says: the little that changes while flying, else what a
// press brings back. Pure, given the fly view's state.
function hintChipWords(fly, icon, got, total, arrow) {
  if (!fly) return '🚶 How to walk';
  if (!total) return icon + ' How to fly';
  return icon + ' ' + got + '/' + total + (arrow && got < total ? ' ' + arrow : '');
}

function _hintChipNow() {
  if (typeof beeMode === 'undefined' || !beeMode) return hintChipWords(false);
  const icon = _CREATURE_ICON[beeKind] || '🐝';
  const total = beeBeacons.length;
  const got = beeBeacons.filter((b) => b.visited).length;
  let arrow = '';
  const nu = got < total ? nearestUnvisited() : null;
  if (nu) {
    const brg = Math.atan2(nu.b.pos.x - camera.position.x,
                           -(nu.b.pos.z - camera.position.z)) - beeYaw;
    arrow = _ARROWS[((Math.round(brg / (Math.PI / 4)) % 8) + 8) % 8];
  }
  return hintChipWords(true, icon, got, total, arrow);
}

function syncHintFold() {
  const h = document.getElementById('bee-hint');
  const fold = document.getElementById('hint-fold');
  const chip = document.getElementById('hint-chip');
  if (!h || !fold || !chip) return;
  // A line that asks for an answer is never left folded.
  if (HINT_FOLDED && h.classList.contains('acts')) { setHintFolded(false, true); return; }
  const shown = h.style.display === 'block';
  document.body.classList.toggle('hint-folded', HINT_FOLDED);
  // Not while something else has the hint off the page (a drawer over a
  // narrow window hides it): a − with nothing to fold would hang in the air.
  const drawn = shown && !HINT_FOLDED && h.getClientRects().length > 0;
  fold.style.display = drawn ? 'block' : 'none';
  if (drawn) {
    const r = h.getBoundingClientRect();
    const rr = fold.parentNode.getBoundingClientRect();
    // Mostly outside the corner, so it covers none of the words, and never
    // past the row's right end.
    fold.style.left = Math.round(Math.min(r.right - rr.left - 18,
                                          rr.width - 26)) + 'px';
    fold.style.top = Math.round(r.top - rr.top - 18) + 'px';
  }
  chip.style.display = shown && HINT_FOLDED ? 'block' : 'none';
  if (shown && HINT_FOLDED) {
    const words = _hintChipNow();
    if (chip.textContent !== words) chip.textContent = words;
  }
}

// `quiet` keeps the choice: the hint opened itself to ask something.
function setHintFolded(folded, quiet) {
  HINT_FOLDED = !!folded;
  if (!quiet) { try { localStorage.setItem('pc-hint-folded', HINT_FOLDED ? '1' : '0'); } catch (_) {} }
  syncHintFold();
}
window.permaFoldHint = setHintFolded;

(function () {
  const row = document.getElementById('bottom-row');
  const corner = document.getElementById('corner');
  const h = document.getElementById('bee-hint');
  if (!row || !corner || !h) return;
  const style = document.createElement('style');
  style.textContent = _HINT_FOLD_CSS;
  document.head.appendChild(style);
  const fold = document.createElement('button');
  fold.id = 'hint-fold'; fold.type = 'button'; fold.textContent = '−';
  fold.title = 'Fold these instructions into the corner (H)';
  fold.setAttribute('aria-label', 'Fold the instructions into the corner');
  fold.onclick = () => setHintFolded(true);
  row.appendChild(fold);
  const chip = document.createElement('button');
  chip.id = 'hint-chip'; chip.type = 'button';
  chip.title = 'Show the instructions (H)';
  chip.setAttribute('aria-label', 'Show the instructions');
  chip.onclick = () => setHintFolded(false);
  corner.appendChild(chip);
  new MutationObserver(syncHintFold).observe(h, {
    attributes: true, attributeFilter: ['style', 'class'], childList: true,
    characterData: true, subtree: true });
  // A drawer opening or closing changes what is on the page, not the hint.
  new MutationObserver(syncHintFold).observe(document.body, {
    attributes: true, attributeFilter: ['class'] });
  addEventListener('resize', syncHintFold);
  syncHintFold();
})();

addEventListener('keydown', (e) => {
  if (e.code !== 'KeyH' || e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
  if (typeof _typingIn === 'function' && _typingIn(e.target)) return;
  const h = document.getElementById('bee-hint');
  if (!h || h.style.display !== 'block') return;
  setHintFolded(!HINT_FOLDED);
  e.preventDefault();
});
