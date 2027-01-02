// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── The ground, made ahead of the yard (V4.86, F396) ────────────────────────
//
// A lawn, a bed's soil, a street are each drawn with a square built of its own
// blades and crumbs, photographed from above and read (02g-ground.js). A small
// yard needs seven of them, a hedge or a pond more, October one of fallen
// leaves, and each was made the first time a scene was built with it: more than
// two seconds with the window frozen, at the opening and again in the first
// winter and the first spring.
//
// Three steps, and the page has only the middle one: a thread builds the
// pieces, the graphics card photographs them, a thread reads the picture. The
// page asks for the picture and does not wait for it (_gdPhotograph's `later`).
//
// What a scene will ask for is groundWants, which is the builders' own choices
// (siteSquare, hedgeOf, litterTime) and what is in the yard. One it misses is made
// when it is asked for, as all of them were.

// The rows of GROUND_OF that `sc` is drawn with, a lawn before what hangs from it.
function groundWants(sc) {
  if (typeof QUALITY === 'undefined' || QUALITY === 0) return [];
  const m = sc.month || 6, snow = seasonSnow(m), out = new Set(), surfaces = sc.surfaces || [];
  const want = (name) => { const of = GROUND_OF[name]; if (of && GROUND_MAKE[of.make]) { if (of.like) out.add(of.like); out.add(name); } };
  const lies = (kind) => want(siteSquare(kind, m));
  if (snow) want('snow');
  for (const s of surfaces) {
    const flags = typeof flagsLie === 'function' && flagsLie(s, m); if (s.kind === 'pavers' && !snow) want('course');       // V5.12, 02t-laid.js
    lies(flags ? 'flag_bed' : layAs(s, m));
    if (s.shore_m) lies('shore');
    if (s.floor) lies('rain_floor');
    if (s.edge === 'boards') want('boards');
    if (typeof tuftsOf === 'function' && TUFTS[s.kind]) want(tuftsOf(s.kind, m));
  }
  const open = openGround(sc); if (open && !snow) lies(open);                 // round the yard (V4.97), or a wild landscape (V5.14)
  if (open && TUFTS[open]) want(tuftsOf(open, m));
  if (open && typeof horizonWants === 'function') horizonWants(sc).forEach(want);            // the trees past a walk
  if (hasFringe(sc) && !snow) want(seasonGround(m) === 'waking' ? 'lawn_asleep_edge' : 'lawn_edge');
  if (sc.street) { lies('road'); lies('sidewalk'); }
  if ((sc.mulch_rings || []).length) lies('mulch');
  if (!snow && typeof firesOnLawn === 'function' && firesOnLawn(sc).length) { lies('scorch'); lies('dead_grass'); }
  if (!snow && surfaces.some((s) => s.level)) lies('scorch');                 // under a deck that stands at a height (V5.42, 02ya-deck.js)
  for (const ln of sc.lines || []) {
    if (ln.kind === 'strip') { if (SURFACE_LOOK[ln.look]) lies(ln.look); if (ln.floor_m) lies(ln.look === 'swale' ? 'river' : 'rain_floor'); }
    else if (ln.kind === 'wall') { if (!(typeof wallSet === 'function' && wallSet((sc.lines || []).filter((l) => l.kind === 'wall').map((l) => [l.points || [], l.height_m || 1.2])))) want('stones'); }
    else if (ln.kind === 'frame' || ln.kind === 'fence') { if (ln.fence_kind !== 'chain_link') want('boards'); }
    else { const of = hedgeOf(HEDGE_LOOK[ln.hedge_kind] ? ln.hedge_kind : 'other', m); want('hedge_' + of); want('sprig_' + of); }
  }
  if (litterTime(sc)) want('litter');
  const own = _agOwn(sc);
  if (own.length) { want('laps'); want('shingles'); want('sidewalk'); if (own.some((b) => !/gable|hip/.test((b.roof || {}).form))) want('road'); }
  return [...out];
}
// What houseDressed (02q-house.js, V5.12) will dress: your own house, garage and shed.
function _agOwn(sc) { return (sc.buildings || []).filter((b) => b.kind !== 'canopy' && b.own && b.paint && (b.ring || []).length > 2); }

// A square's key -> the reading of its picture, from when the picture is asked for until it is read.
const _agShots = new Map();
let _agCards = 0;                        // how often the graphics card has been taken away (28h-quick.js)

// What `plan` (28g-ahead.js) needs for its ground: for each square, its pieces, its picture and its reading.
function aheadGround(plan) {
  for (const kind of groundWants(plan.sc)) {
    const { key, W, H } = groundSize(kind), name = 'square|' + key;
    if (key in GROUND_SQUARES || plan.seen.has(name)) continue;
    let read = _agShots.get(key);
    if (!read) {
      const like = GROUND_OF[kind].like, lawn = like && groundSize(like).key;
      const built = _ahThread(plan, { key: 'ground|' + kind, first: 9, ask: { what: 'ground', kind: kind }, has: () => _GROUND_BUILT.has(kind) || key in GROUND_SQUARES,
                                      take: (out) => _GROUND_BUILT.set(kind, out), make: () => _GROUND_BUILT.set(kind, groundBuilt(kind)) });
      const keep = (r) => { if (!(key in GROUND_SQUARES)) { const made = GROUND_SQUARES[key] = r && groundMade(kind, r, W, H); if (made) _agUpload(made); } _agShots.delete(key); };
      read = { key: name, first: 9, ask: null, has: () => key in GROUND_SQUARES, take: keep, make: () => { const a = read.ask; keep(groundRead(kind, a.map, a.face, W, H, a.want)); } };
      _ahPage(plan, 'shot|' + key, () => _agShoot(read, kind, key, W, H, keep, lawn), () => (built.has() || _ahMade(built)) && (!lawn || lawn in GROUND_SQUARES) && cameraReady('ground'));
    }
    _ahThread(plan, read);
  }
}
// What the ground of `sc`, its fences, walls, hedges and pond are drawn with, before any of it is
// there: the builders' own materials, with nothing on them. A program does not know what it is given
// to show, so theirs are asked for while the squares are still being made (28ga-links.js).
let _agNothing = null;
function yardMaterials(sc) {
  if (typeof QUALITY === 'undefined' || QUALITY === 0) return [];
  const m = sc.month || 6, snow = seasonSnow(m), had = new Set(Object.keys(SITE_MATS)), lines = (sc.lines || []).map((l) => l.kind);
  _gdStandIn = _agNothing || (_agNothing = new THREE.DataTexture(new Uint8Array(4), 1, 1));
  try {
    for (const kind of new Set([...(sc.surfaces || []).flatMap((s) => [layAs(s, m), s.shore_m && 'shore', s.floor && 'rain_floor']),
      ...(sc.street ? ['road', 'sidewalk'] : []), ...(!snow && firesOnLawn(sc).length ? ['scorch', 'dead_grass'] : []), ...(!snow && (sc.surfaces || []).some((s) => s.level) ? ['scorch'] : [])])) if (kind) siteMat(kind, m);
    siteOpenGround(sc);
    { const open = openGround(sc); if (open && TUFTS[open]) uprightMat(tuftsOf(open, m), open, wildTone(open, m), false); if (typeof horizonMats === 'function') horizonMats(sc); }
    if (snow) { snowMat('field'); snowMat('snow'); snowMat('snow', { side: THREE.DoubleSide }); snowMat('roof', { side: THREE.DoubleSide }); } else if (hasFringe(sc)) fringeMat(false);
    if (lines.some((k) => k !== 'strip') || _agOwn(sc).length) uprightMat('boards', 'boards', null, snow);
    if (lines.includes('hedge')) uprightMat('sprig_other', 'sprigs', null, snow);
    for (const kind of new Set((sc.surfaces || []).map((s) => s.kind))) if (TUFTS[kind] && TUFTS[kind].of) uprightMat(tuftsOf(kind, m), kind, null, false);
    if (litterTime(sc)) litterMat();
  } finally { _gdStandIn = null; }
  const out = lastSceneObj || openGround(sc) ? [] : [stageGround(groundMatFor(m), sc.bounds)];     // (a meadow round it, kept as it is)
  for (const k in SITE_MATS) {
    const mat = SITE_MATS[k];
    if (!had.has(k) && (mat.map === _agNothing || mat.userData.water)) { mat.userData.nothing = true; out.push(mat); delete SITE_MATS[k]; }
  }
  return out;
}
// And what stands and lies on it since V5.12, each a piece in the one material all of its kind have, which is kept:
// the things (02m-things.js, once it is known what they are made of), a house's glass, blades of grass, loose leaves.
function yardPieces(sc) {
  const out = [], own = _agOwn(sc).length > 0, looks = THINGS.told ? _agWorn(sc, own) : [];
  for (const look of looks) thingMat(look);                 // (and its sheets are on their way)
  if ((sc.surfaces || []).some((s) => boardsLie(s, sc.month))) out.push(new THREE.Mesh(lnPiece('stem'), thingMat(BOARD.look, 'boards')));
  if (looks.length) out.push(Object.assign(new THREE.Mesh(lnPiece('stem'), thingMat(looks[0])), { castShadow: true }));
  if (own) out.push(new THREE.Mesh(lnPiece('stem'), _hsGlass()));
  if ((hasFringe(sc) || openGround(sc)) && !seasonSnow(sc.month || 6)) out.push(new THREE.Mesh(lnPiece(), _blMat()));
  const lies = new Set((sc.surfaces || []).flatMap((s) => (LOOSE.of[s.kind] || []).map((row) => (row.as === 'lump' ? 'lump' : 'flat'))));
  for (const as of lies) out.push(_lnMany(lnPiece(), _lsMat(as)));
  return out;
}
// The looks of all that: what each thing is made of, stones, and a house's trim. (A door's panes are the windows'.)
function _agWorn(sc, own) {
  const out = new Set(own ? ['paint'] : []), of = (id) => { for (const p of THINGS.made.get(id) || []) if (p.look !== 'glass') out.add(p.look); };
  for (const s of sc.structures || []) of(s.struct_id);
  if ((sc.surfaces || []).some((s) => (s.rocks || []).length || s.shore_m || /flagstone|stepping|pavers/.test(s.kind)) || (sc.lines || []).some((l) => l.kind === 'wall' || l.look === 'swale')) of('rocks');
  if ((sc.surfaces || []).some((s) => boardsLie(s, sc.month))) out.add(BOARD.look);
  return [...out];
}
// Whether that is all there, so that the yard can stand on it before its plants do (28h-quick.js).
function aheadGroundMade(plan) {
  return plan.geos.every((j) => j.done || !/^(ground|square)\|/.test(j.key)) && plan.page.every((j) => j.done || !j.key.startsWith('shot|'));
}
function _agShoot(read, kind, key, W, H, keep, lawn) {
  if (key in GROUND_SQUARES || (lawn && !GROUND_SQUARES[lawn])) { keep(null); return; }
  _agShots.set(key, read);
  HAND_PHOTO.taken++;                                                    // counted with the plants': no more are asked for than the card keeps up with
  const built = _GROUND_BUILT.get(kind) || groundBuilt(kind), cards = _agCards;
  _GROUND_BUILT.set(kind, built);                                        // (a scene built meanwhile finds them)
  Promise.resolve(groundPictured(kind, built, W, H, true)).catch(() => null).then((got) => {
    if (cards !== _agCards) { _agShots.delete(key); return; }            // the card it was asked of is gone: it is asked for again
    _GROUND_BUILT.delete(kind);
    if (!got) { keep(null); return; }
    read.ask = { what: 'square', kind: kind, map: got.map, face: got.face, W: W, H: H, want: lawn && GROUND_SQUARES[lawn] ? _gdTone(GROUND_SQUARES[lawn].map.image.data) : null };
    _ahNow(read);
  });
}
// To the graphics card now, and not in the frame the yard is first seen in.
function _agUpload(made) {
  if (typeof renderer === 'undefined' || !renderer || !renderer.initTexture) return;
  for (const t of [made.map, made.face, made.mean]) if (t) renderer.initTexture(t);
}
