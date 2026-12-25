// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── An opening that fills in (V4.93, F401) ──────────────────────────────────
//
// The owner, 24 December 2026: *"I think the 3d preview loading is still
// incredible slow. It takes 20 s from when I click the 3d preview button for the
// image to actually load"*. Since V4.86 a yard stands before its plants
// (28h-quick.js yardFirst), and then nothing changed until the last of them was
// made, when all of them came at once.
//
// Now they come as they are made. What a scene needs is known kind by kind
// (28g-ahead.js _ahNeeds), each job of it with the plants it is for: a **lot** is
// the plants of one kind and size, and they can stand when all that they are drawn
// with is there. When enough of them can, a scene of those alone is put together
// beside the one that stands (28i-stands.js), as any month is, and takes its
// place; and the last of these scenes is the yard itself.
//
//   * **it is the yard, less what is still to come**: a plant that is waited for is in
//     the list as one that is coming (28h-quick.js _qkBareOf), and no builder draws it;
//   * **the yard itself is not touched by it.** What stands in the end is the scene that
//     permaSetScene would have built, whatever stood before it (tests/test_waves.py);
//   * **what shows most comes first**: the work is done in the order that fills the picture
//     soonest (lotsInOrder), and the whole of it takes no longer for that;
//   * **only where it is worth it**: with much more to show than what stands, and the rest
//     still a good while away, which on a slow card is a longer one. Nobody who does not
//     see the page (permaUnseen) is shown any.

const WAVES = {
  most: 3,                  // scenes of some of its plants on the way to a yard, at the most:
  first: 0.1,               // the first with so much of it,
  gain: 0.25,               // and each of the others with so much more than the last,
  apart: 500,               // ms after that was seen;
  worth: 1200,              // and none when the rest is only so many ms away
  weigh: 2,                 // how much it must be worth, that it shows some of the yard sooner than it makes the rest later (waveComes)
  aside: 0.1,               // what a plant counts that is not in the view, for somebody may turn round
  looks: 120,               // ms between two looks at what is there: there are some hundred kinds to look through
};

// ── which plants each thing is for ──────────────────────────────────────────
// From the needs of a scene (28g-ahead.js): what is asked for from here on is for `plants`; null: for none of them more than for the rest.
function lotFor(plan, plants) {
  if (!plan.lots) return;
  plan.of = [];
  if (plants) { const lot = { plants: plants, jobs: new Set() }; plan.lots.push(lot); plan.of = [lot]; }
}
// `job` is for those that are asked for just now, whoever asked for it first.
function lotJob(plan, job) {
  if (job) for (const lot of plan.of) if (!lot.jobs.has(job)) { lot.jobs.add(job); (job.lots = job.lots || []).push(lot); }
  return job;
}
function waveThere(job) { return job.done || !!(job.has && job.has()); }
// The place of `job` in the order of what shows most (lotsInOrder); 0: before all.
function lotAt(job) { return job.lots && job.lots.length ? Math.min(...job.lots.map((lot) => lot.at || 0)) : 0; }

// How much of the picture a plant of `sc` is, as a function of it: as large as it looks from where the eye is, and little of
// that where it is not in the view; or as large as it is, while the yard does not stand and there is no eye in it.
function _wvPicture(sc) {
  const face = (p) => Math.max(0, p.height_m || 0) * Math.max(0, p.canopy_m || 0);
  if (!designGroup || _qkNewYard(sc)) return face;
  const e = camera.position, to = camera.getWorldDirection(new THREE.Vector3());
  const edge = Math.cos(Math.atan(Math.tan(camera.fov * Math.PI / 360) * Math.hypot(1, camera.aspect)));      // (the view's corner)
  return (p) => {
    const x = p.x - e.x, z = -p.y - e.z, y = terrainHeightAt(p.x, p.y, sc.terrain || null) + (p.height_m || 0) / 2 - e.y, d = Math.hypot(x, y, z);
    return face(p) / Math.max(4, d * d) * (x * to.x + y * to.y + z * to.z > edge * d ? 1 : WAVES.aside);
  };
}
// About how long a job takes, ms: a thread's, or a picture that the page takes, which is as long as the last were for the card.
function _wvWork(ask) {
  return !ask ? _ahEach : ask.what === 'bodies' ? 56 * ask.vs.length : ask.what === 'bark' ? 180 : ask.what === 'ends' ? 90
    : ask.what === 'plant' ? (ask.lod < 2 ? 2 : ask.part ? 6 : 60) : 0;
}
// The lots in the order that their work is done in: always the one next that shows most of the yard for what is still
// to be done for it, which is less where an earlier one wants the same. `job.lot` is its place in that; the ground has none.
function lotsInOrder(plan) {
  const looks = _wvPicture(plan.sc);
  const left = plan.lots.map((lot) => {
    lot.at = 0;
    return { lot: lot, size: lot.plants.reduce((n, p) => n + looks(p), 0), jobs: [...lot.jobs].filter((j) => !waveThere(j)) };
  }).filter((l) => l.jobs.length);
  for (const l of left) for (const j of l.jobs) j.lot = 0;
  for (let at = 1; left.length; at++) {
    let best = 0, most = -1;
    left.forEach((l, i) => {
      const worth = l.size / l.jobs.reduce((ms, j) => ms + (j.lot ? 0 : _wvWork(j.ask)), 1);
      if (worth > most) { most = worth; best = i; }
    });
    const [l] = left.splice(best, 1);
    l.lot.at = at;
    for (const j of l.jobs) j.lot = j.lot || at;
  }
  plan.sorted = 0;
}
// The page's own part of it in that order too (28g-ahead.js aheadStep), with what its jobs add on the way: a slow card is
// so long over the pictures that whoever's come last cannot stand before the end.
function pageInOrder(plan) {
  if (!plan.lots || plan.steps || plan.sorted === plan.page.length) return;
  if (plan.sorted === undefined) lotsInOrder(plan);                      // (the threads had nothing to do)
  for (const j of plan.page) j.lot = lotAt(j);
  plan.page.sort((a, b) => a.lot - b.lot);
  plan.sorted = plan.page.length;
}

// ── what can stand ──────────────────────────────────────────────────────────
// Which plants of `plan`'s scene are still waited for, and how much of its picture the others are.
function waveWaits(plan) {
  const waits = new Set();
  for (const lot of plan.lots) if (![...lot.jobs].every(waveThere)) for (const p of lot.plants) waits.add(p);
  const looks = _wvPicture(plan.sc);
  let size = 0, all = 0;
  for (const p of plan.sc.plants) {
    if (!standing(p)) continue;
    if (p.plant_type === 'vine' || handClimbs(p)) waits.add(p);          // (it comes with the last: what it climbs may be waited for)
    const s = looks(p);
    all += s;
    if (!waits.has(p)) size += s;
  }
  return { waits: waits, share: all ? size / all : 1 };
}
// The yard that stands without all of its plants: how much of it is there, after how many of these
// scenes; when it was seen, how long it took from its beginning till then, and when it was last looked at.
let _wvStands = null;
function _wvYard(share, waves) { _wvStands = { share: share, waves: waves, seen: 0, took: 0, looked: 0 }; }
// From yardFirst, _qkTake and _qkTime (28h-quick.js): none of its plants stand, or those of `making`; and it has been seen.
function waveNone() { _wvYard(0, 0); }
function waveStands(making) { _wvYard(making.share, wavesStand() + 1); }
function waveSeen(begun) { if (_wvStands) { _wvStands.seen = performance.now(); _wvStands.took = _wvStands.seen - begun; } }
function wavesStand() { return _wvStands ? _wvStands.waves : 0; }

// How it goes with what `plan` needs: `left` of the threads' part of it, and of the page's own (28g-ahead.js aheadStep).
function wavePace(plan, now, left) {
  const did = [plan.geos.length - left[0], plan.page.length - left[1]];
  plan.pace = { from: plan.pace ? plan.pace.from : { at: now, did: did }, did: did, left: left };      // (some of it was there)
}
// ms until the rest is there, if it goes on as it has gone so far: each part by itself, for a slow card is
// long over its pictures, which are the page's, when the threads have done.
function _wvToGo(plan, now) {
  const { from, did, left } = plan.pace;
  return Math.max(...left.map((n, k) => (n ? (now - from.at) * n / Math.max(0, did[k] - from.did[k]) : 0)));      // (Infinity: none of it is there yet)
}
// From the loop, while `o` is waited for and its yard stands without all of its plants (28h-quick.js
// stepOffer): {sc, share} of those that can stand, if that is to be shown.
function waveComes(o, now) {
  const plan = o.plan, W = _wvStands;
  if (!W || !W.seen || W.waves >= WAVES.most || !plan.lots || !plan.lots.length || plan.steps || now - W.looked < WAVES.looks) return null;
  W.looked = now;
  const rest = _wvToGo(plan, now);
  if ((W.waves && now - W.seen < WAVES.apart) || rest < WAVES.worth) return null;
  const { waits, share } = waveWaits(plan), more = share - W.share;
  if (more < (W.waves ? WAVES.gain : WAVES.first)) return null;
  // It shows so much more of the yard for as long as the rest takes, and what is still to come is later for it by
  // about as long as the last took, from its beginning until it was seen: seconds, on a slow card.
  if (more * rest < WAVES.weigh * W.took * (1 - share)) return null;
  return { sc: _qkBareOf(plan.sc, waits), share: share };
}
