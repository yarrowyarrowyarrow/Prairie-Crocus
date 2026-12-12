// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC script by
// the bootstrap in scene3d.html (html/scene3d/chunks.js) — it shares the
// global scope with its siblings, so load ORDER is dependency order. Do not
// add ES `import`/`export` here.
//
// ── Tour the year, paced by its flowers (V4.01, F319) ───────────────────────
//
// The owner, after using it (docs/feedback/2026-12-12-owner-3d-notes.txt):
//
//     *"Tour the year rapidly flies through as many plants as it can before
//     the month moves forward. It should be able to get through all the plants
//     before the month moves forward. If there are no plants it states this
//     before moving forward. It should only be flying during the months listed
//     that it flies."*
//
// The window moved the month on a 4 s timer whatever the flyer had reached.
// Now the flyer visits one flower of each kind in bloom for its creature,
// nearest first, and then asks the window for the next month
// (bridge.tourNext); the window keeps to the creature's flight months
// (src/scene3d_tour.py). A month with nothing in flower for it says so, names
// the plants that would flower then (permaSetTourPlan), and moves on after a
// few seconds. "All the plants" is read as every kind: a month of the worked
// example has 27 flowers of 7 kinds for its bumble bee. Called from beeStep
// and the HUD in 06-fly.js, both typeof-guarded; nothing here runs at load.

let tourSeen = { month: 0, ids: new Set() };   // the kinds visited this month
let tourAt = null;                             // the flower it is flying to
let tourDoneAt = 0;                            // when this month ran out of kinds
let tourAskedFor = 0;                          // the month whose next was asked for
let tourPlan = { months: [], would: {}, recorded: true };  // scene3d_tour.plan
const TOUR_LINGER_MS = 1500;                   // after the last kind of a month
const TOUR_EMPTY_MS = 5000;                    // on a month with nothing for it

function _tourMonthCheck() {
  if (tourSeen.month === sceneMonth) return;
  tourSeen = { month: sceneMonth, ids: new Set() };
  tourAt = null; tourDoneAt = 0;
}
// The kinds in flower for the creature this month, as plant ids.
function _tourKinds() { return new Set(beeBeacons.map((b) => b.pid)); }

// A flower drunk from on the tour is its kind visited (collectBeacon).
function tourCollected(b) {
  if (!tourMode) return;
  _tourMonthCheck();
  tourSeen.ids.add(b.pid);
}

// One tick of the tour, from beeStep: fly to the nearest flower of a kind not
// yet visited this month; when there is none (or none was in flower), wait a
// moment and ask the window for the next month, once a month.
function tourStep(t) {
  _tourMonthCheck();
  if (tourAt && !beeAuto) {               // arrived, or a hand took over
    if (camera.position.distanceTo(tourAt.pos) < 1.6) tourSeen.ids.add(tourAt.pid);
    tourAt = null;
  }
  if (beeAuto) return;
  let best = null, bd = Infinity;
  for (const b of beeBeacons) {
    if (tourSeen.ids.has(b.pid)) continue;
    const d = camera.position.distanceTo(b.pos);
    if (d < bd) { bd = d; best = b; }
  }
  if (best) {
    tourAt = best; tourDoneAt = 0;
    beeAuto = { key: best.key, pos: best.pos.clone() };
    return;
  }
  if (!tourDoneAt) { tourDoneAt = t; updateBeeHud(t); }
  const wait = beeBeacons.length ? TOUR_LINGER_MS : TOUR_EMPTY_MS;
  if (t - tourDoneAt > wait && tourAskedFor !== sceneMonth) {
    // Out in one month of the year: round that month again, as asking for
    // the next would leave the slider where it is and the flyer idle.
    if (_tourNextMonth() === sceneMonth) { tourSeen.ids.clear(); tourDoneAt = 0; return; }
    tourAskedFor = sceneMonth;
    if (typeof _bridge !== 'undefined' && _bridge && _bridge.tourNext) _bridge.tourNext();
  }
}

// The tour's next month after this one, round the year, for the HUD's "on to".
function _tourNextMonth() {
  const ms = tourPlan.months && tourPlan.months.length ? tourPlan.months
    : [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];
  const later = ms.filter((m) => m > sceneMonth);
  return later.length ? later[0] : ms[0];
}
function _orList(names) {
  const b = names.map((n) => '<b>' + _esc(n) + '</b>');
  return b.length < 2 ? b.join('') : b.slice(0, -1).join(', ') + ' or ' + b[b.length - 1];
}

// The tour's line in the fly HUD (updateBeeHud): the month and how many of its
// kinds in flower are visited; when a month has nothing for the creature, that,
// and what would flower then.
function tourHud(icon, who, hostHint) {
  _tourMonthCheck();
  const month = _MONTHS3[sceneMonth], nextM = _tourNextMonth();
  const onTo = nextM === sceneMonth ? ' It flies only in ' + month + '.'
    : ' On to ' + _MONTHS3[nextM] + '…';
  const kinds = _tourKinds().size;
  if (!kinds) {
    const would = (tourPlan.would || {})[sceneMonth] || [];
    return '🌸 <b>' + month + '</b> · ' + icon + ' ' + who
      + ': nothing it drinks from is in flower here.'
      + (would.length ? ' Planted, ' + _orList(would) + ' would be.' : '')
      + (tourPlan.recorded === false
        ? ' Its flight season is not recorded, so the tour visits every month.' : '')
      + onTo + hostHint;
  }
  const seen = [...tourSeen.ids].filter((id) => _tourKinds().has(id)).length;
  if (seen >= kinds)
    return '🌸 <b>' + month + '</b>: all ' + kinds + ' kind' + (kinds === 1 ? '' : 's')
      + ' in flower for ' + icon + ' ' + who + ' visited.' + onTo + hostHint;
  return '🌸 <b>Touring the year</b> · ' + month + ' · ' + icon + ' ' + who
    + ' · kinds in flower visited ' + seen + '/' + kinds + hostHint
    + ' · steer with WASD any time and the tour waits for you';
}

// Toggle the seasonal nectar tour: the flyer visits each kind in flower and the
// window moves the month on when it asks (V4.01: on a timer before).
window.permaSetBeeTour = function (on) {
  tourMode = !!on;
  tourSeen = { month: 0, ids: new Set() };
  tourAt = null; tourDoneAt = 0; tourAskedFor = 0;
  if (!tourMode) beeAuto = null;
  updateBeeHud();
};

// The tour's months and, for each, the plants that would flower for the
// creature (src/scene3d_tour.plan), pushed with its targets.
window.permaSetTourPlan = function (plan) {
  tourPlan = { months: (plan && plan.months) || [], would: (plan && plan.would) || {},
               recorded: !(plan && plan.recorded === false) };
  if (beeMode) updateBeeHud();
};
