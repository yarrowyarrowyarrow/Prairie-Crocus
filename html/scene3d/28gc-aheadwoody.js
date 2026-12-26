// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── Trees and shrubs, grown by a thread (V4.86, F396) ───────────────────────
//
// A tree's or a shrub's body is grown from its numbers (03d-woody.js,
// 03e-crowns.js): its wood branch by branch, and then how large a leafy branch
// end must be for the cards its triangles buy to cover it, which is looked for,
// each size tried being four ends built leaf by leaf. For every state of the
// year those four are built again, finer, to be photographed (22f-spraylook.js).
// All of it is arithmetic, a tenth of a second to a plant and in one piece, and
// done by the page it was most of what a yard of shrubs took to open.
//
// So threads do it. This chunk is loaded by the page and by a thread
// (chunks.js): the first half is what a thread does and gives, the second what
// the page asks for and how it takes it. Both run the functions that always
// grew them, and tests/test_quick_scene.py has both grow every tree and shrub.
//
// A thread has no canvas and no graphics card. What it would have read off a
// painted spray is told it with what it is asked (`painted`); and it is asked
// only where the page has found that the card can photograph a branch end.

// ── what a thread gives ─────────────────────────────────────────────────────
// The painted sprays there are, as the numbers a crown is planned by.
function _awPainted() {
  return [_WD_SPRAYS, _CR_BRANCHLETS, _CR_NEEDLES].map((all) => [...all].map(([name, s]) =>
    [name, { key: s.key, w: s.w, h: s.h, leaves: s.leaves, cluster: s.cluster, cover: s.cover, leafCover: s.leafCover, reach: s.reach }]));
}
function _awToldPainted(lists) {
  [_WD_SPRAYS, _CR_BRANCHLETS, _CR_NEEDLES].forEach((all, i) => { for (const [name, s] of lists[i]) if (!all.has(name)) all.set(name, s); });
}
// What a branch end came to, less its row, which the page has.
const _awEnd = (sp) => Object.assign({}, sp, { row: null });
// A geometry with all that is said of it. What is said by naming one of the
// page's own things (a painted spray, a branch end's row) is left for it to say.
function _awGive(g) {
  const data = Object.assign({}, g.userData), of = data.woody;
  if (data.sprig) data.sprig = _awEnd(data.sprig);
  if (data.cut) data.cut = null;
  if (of) data.woody = Object.assign({}, of, { plan: Object.assign({}, of.plan, { spray: null, sprig: null }) });
  return { attrs: Object.keys(g.attributes).map((n) => [n, g.attributes[n].array, g.attributes[n].itemSize]), index: g.index.array, data: data };
}
// The bodies of one kind: each of its random builds that is asked for.
function bodiesGiven(m) {
  QUALITY = m.q;
  _awToldPainted(m.painted);
  return m.vs.map((v) => {
    const a = m.tree ? buildCrownGeo(m.p, v) : buildWoodyGeo(m.p, v);
    return { leaves: _awGive(a.foliageGeo), wood: _awGive(m.tree ? a.branchGeo : a.stemGeo) };
  });
}
// A branch end's four, as they are photographed.
function endsGiven(m) {
  const sp = { row: sprigRowFor(m.p), L: m.L, h: m.h, seed: m.seed };
  return SPRIG_HANGS.map((g, i) => {
    const B = sprigEnd(sp, i, m.how);
    return { ends: B.ends, twigs: B.twigs, pieces: sprigEndPieces(sp, B, i) };
  });
}

// ── what the page asks for, and takes ───────────────────────────────────────
function _awGeo(d) {
  const g = new THREE.BufferGeometry();
  for (const [name, list, size] of d.attrs) g.setAttribute(name, new THREE.BufferAttribute(list, size));
  g.setIndex(new THREE.BufferAttribute(d.index, 1));
  g.userData = d.data;
  woodySays(d.data);                                                     // (its twig ends, when they are asked for: 03d-woody.js)
  return g;
}
function _awBody(out, p, tree) {
  const leaves = _awGeo(out.leaves), wood = _awGeo(out.wood), u = leaves.userData, plan = u.woody.plan;
  plan.spray = tree ? crownSpray(p.drawn) : woodySpray(p.drawn);
  if (u.sprig) {
    if (!_SPRIGS.has(u.sprig.key)) _SPRIGS.set(u.sprig.key, Object.assign(u.sprig, { row: sprigRowFor(p) }));
    u.sprig = plan.sprig = _SPRIGS.get(u.sprig.key);
  } else u.cut = plan.spray;
  return Object.assign(tree ? { branchGeo: wood } : { stemGeo: wood }, { foliageGeo: leaves, vertexColorBark: true });
}
// The bodies `buckets` are drawn with (treeBuckets, shrubBuckets) as jobs for a
// thread: bucket -> its job. A kind's builds are one job, for they try the same
// branch ends. None where the page is to grow them itself.
function aheadBodies(plan, buckets, tree) {
  const out = new Map(), kinds = new Map(), store = tree ? TREE_CACHE : SHRUB_CACHE;
  if (STYLISED || HABIT_FORMS.off || SPRIG.on === false || !woodySpraysCan()) return out;
  for (const k in buckets) {
    const b = buckets[k];
    if (!b.own) continue;
    const name = 'bodies|' + (tree ? '' : b.prof.id + '|') + b.own, p = tree ? b.items[0] : b.morph;
    if (!kinds.has(name)) kinds.set(name, { p: p, of: new Map(), in: [] });
    const kind = kinds.get(name);
    kind.of.set(tree ? b.sub : b.v, tree ? crownArchKey(b.own, b.sub) : shrubArchKey(b.prof, b.v, b.vkey));
    kind.in.push(k);
  }
  for (const [name, kind] of kinds) {
    const p = kind.p, want = [...kind.of].filter(([, key]) => !store.has(key));
    if (!want.length) continue;
    if (tree) crownSpray(p.drawn); else woodySpray(p.drawn);            // (painted now, if it was not: a thread is told of it)
    const job = _ahThread(plan, { key: name + '|' + want.map(([v]) => v).join() + '|q' + QUALITY, first: 3.5,
      ask: { what: 'bodies', tree: tree, p: p, vs: want.map(([v]) => v), q: QUALITY, painted: _awPainted() },
      has: () => want.every(([, key]) => store.has(key)),
      take: (made) => want.forEach(([, key], i) => { if (!store.has(key)) store.set(key, _awBody(made[i], p, tree)); }),
      make: () => {} });                                                 // (the page grows each when it comes to it: 28g-ahead.js)
    for (const k of kind.in) out.set(k, job);
  }
  return out;
}
// The twig ends that a month's flowers or fruit will stand on (22k-woodyparts.js partFrames),
// on the leafy shoots or the bare: worked out when they are asked for, which is here.
function aheadTwigs(b, month, leaves, wood) {
  const p = b.items.find((q) => woodyPictures(q, month).length), on = p && (woodyYear(p, month).bare ? wood : leaves);
  return on ? on.userData.sites : null;
}
// The picture a crown wears in `month` (woodySprigLook): `name`, for the page, once what it is
// taken of is there. That is its four branch ends, and then the blossom, the berries or the
// catkins they carry, which are not known before.
function aheadCrown(plan, name, geo, b, month) { _ahLag(plan, () => _awCrown(plan, name, geo, b, month)); }
function _awCrown(plan, name, geo, b, month) {
  const p = b.items[0], sp = geo.userData.sprig, S = _spState(sp, p, month), how = _spHow(S), key = _spEndsKey(sp, how);
  const look = (after) => _ahPage(plan, name, () => {
    const cut = woodySprigLook(geo, p, month);
    if (cut) soonDrawn(geo, crownMaterial(b, cut), cut);
  }, () => cameraReady('sprig') && cameraReady('plant') && (!after || after.every(_ahMade)));
  if (_SPRIG_LOOKS.has(S.look)) { handAsked(_SPRIG_LOOKS.get(S.look)); look(); return; }
  const keep = (four) => {
    for (const old of _SP_ENDS.keys()) { if (_SP_ENDS.size < 48) break; _SP_ENDS.delete(old); }        // (of scenes that never came)
    _SP_ENDS.set(key, four);
  };
  // Where a catkin takes a twig's place the leaves are shaded by what wood is left: the page's own to build.
  const mine = !!S.worn && S.worn.list.some((w) => w.twig === 'whole');
  const ends = mine ? null : _ahThread(plan, { key: 'ends|' + key, first: 3.2, ask: { what: 'ends', p: b.told || p, L: sp.L, h: sp.h, seed: sp.seed, how: how },
    has: () => _SP_ENDS.has(key) || _SPRIG_LOOKS.has(S.look), take: keep, make: () => {} });
  if (!S.worn) look([ends]);
  else _ahPage(plan, 'worn|' + name, () => {
    if (mine && !_SP_ENDS.has(key)) keep(SPRIG_HANGS.map((g, i) => sprigEnd(sp, i, how)));
    const four = _SP_ENDS.get(key);
    look(four ? woodyWornAsks(S.worn, four.map((B, i) => ({ B: B, g: sp.tiles[i].g })), sp.seed).map(([w, v, cut]) => _awWorn(plan, w, v, cut)) : []);
  }, ends && (() => _ahMade(ends)));
  if (ends) _ahNow(ends);
}
// And what a twining vine's shoots wear, as a crown's do (22j-twining.js buildTwiner).
function aheadTwiner(plan, p, month) {
  const own = window.twinerFor && twinerFor(p);
  if (own) _ahPage(plan, 'vine|' + own.row.key + '|' + own.L, () => {
    const piece = Object.create(lnPiece(), { userData: { value: { sprig: twinerEnd(own) } } });
    aheadCrown(plan, 'look|vine|' + own.row.key + '|' + own.L, piece, { items: [p], told: Object.assign({}, p, { drawn: own.drawn }), leaves: 'shrubLeaf', surf: leafSurfaceFor(p) }, month);
  });
}
// One build of a part that is worn: whole it is the one the part itself is drawn with, and cut it is lent.
function _awWorn(plan, w, v, cut) {
  const H = cut * w.part.len, of = { model: w.model.key, part: w.part.name, kind: w.kind };
  if (cut >= 1) return _ahGeo(plan, w.kit, of, w.stage, v, 2, H, w.part.wid);
  const key = handLentKey(w.kit, w.stage, v, 2, H, w.part.wid);
  const job = _ahThread(plan, { key: 'lent|' + key, first: 2, ask: Object.assign({ what: 'plant', stage: w.stage, v: v, lod: 2, H: H, W: w.part.wid }, of),
                                has: () => _HAND_LENT.has(key), take: (out) => handLend(key, out), make: () => {} });
  _ahNow(job);
  return job;
}
