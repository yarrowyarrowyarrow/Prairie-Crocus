// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── A change of Detail without a wait (V4.90, F398) ─────────────────────────
//
// The owner, 24 December 2026: *"Next focus on improving the speed at which 3d
// scene loads and also speed at which scene changes"*, and *"I do not want to
// drop quality"*. Whoever was slow at Lifelike and tried Balanced, or the other
// way round, had every body in the yard built again inside the click: in the
// example park the picture stood still for nine seconds.
//
// Now it is one more scene that is on its way (28h-quick.js). The month that
// stands goes on moving in the Detail it has, the threads make the other's bodies,
// it is put together beside it and takes its place whole. What each is drawn in
// goes with it: `DETAIL.now` is of whatever stands or is being built, and
// `DETAIL.wanted` the one last chosen (04-quality.js), which everything that is
// begun from then on is made in.
//
//   * **it is the picture there was**: built by the same builders, it is the one
//     that permaSetQuality builds at once, dot for dot (tests/test_detail.py);
//   * **back is a step**: the month it was changed in is kept in the other Detail,
//     where there is room for it (28k-kept.js), so that the two can be compared;
//   * **and then it is let go**: a park's trees are 180 megabytes in Balanced and
//     290 in Lifelike, and on the graphics card as much again. When no month
//     stands, is kept or is being made in a Detail, its bodies go (stepDetails).

// What the line at the top left says while another is on its way, after what it says of the yard. (Of a yard that stands
// without its plants it says that they are.)
function detailSays() {
  const hud = document.getElementById('hud'), was = document.getElementById('detail-word');
  if (was) was.remove();
  if (!lastSceneObj || !designGroup || _qkStandsBare() || DETAIL.wanted === DETAIL.now) return;
  const word = document.createElement('span');
  word.id = 'detail-word';
  word.textContent = ' \u00a0·\u00a0 drawing it in ' + (DETAIL.wanted > DETAIL.now ? 'more' : 'less') + ' detail…';
  hud.appendChild(word);
}

// From the loop (28k-kept.js stepKept), when there is nothing else to be let go.
function stepDetails() {
  if (DETAIL.made.size < 2) return;
  const stays = new Set([DETAIL.now, DETAIL.wanted, ..._kpAll.concat(_stNow || []).map(_stDetail)]);
  if ([...DETAIL.made].some((q) => !stays.has(q))) bodiesLetGo(stays);
}

(function () {
  // The app's window, and the ladder of 28-adapt.js, which says `itself`: the yard in another Detail, as soon as it can be.
  window.permaOfferQuality = function (level, itself) {
    const q = Math.max(0, Math.min(2, level | 0));
    if (q === DETAIL.wanted) return;
    if (!DETAIL.wanted) _qkCameras = false;          // (Stylised photographs nothing: 28ga-links.js)
    const was = DETAIL.wanted, stands = designGroup && lastSceneObj;
    DETAIL.wanted = q;
    if (stands && !itself && typeof detailChosen === 'function') detailChosen(q, was);      // somebody's choice, and what goes with it (28-adapt.js)
    if (_qkOffer) _qkOffer.plan = null;              // what waits is made of other things
    if (!stands) { DETAIL.now = q; return; }         // there is nothing to go on showing
    aheadForget();                                   // and the months next to it are wanted in this one now
    if (_stNow && _stNow.quiet) standDrop(_stNow);
    const last = _qkOffer || _qkMaking || { sc: lastSceneObj }, same = (a, b) => a.plants === b.plants;                 // (the same list: 28j-named.js)
    // Only another Detail of what stands, or some of the plants of a yard that is opened (28n-waves.js): nobody wants it any more.
    if (_qkMaking && (_qkMaking.part || same(_qkMaking.sc, lastSceneObj))) _qkUnmake();
    // What will stand with no more said: another month that is nearly there is shown as it is, and then in this one.
    const [sc, detail] = _qkMaking ? [_qkMaking.sc, _stDetail(_qkMaking.stand)] : [lastSceneObj, DETAIL.now];
    if (same(sc, last.sc) && detail === q) _qkOffer = null;
    else if (!_qkOffer && !_qkComing) window.permaOfferScene(Object.assign({}, last.sc, { ease_growth: false, soft: 0 }));
    if (last.wild && !_qkComing) window.permaSetWildlife(...last.wild);                  // (the animals of an hour that came meanwhile)
    if (!_qkComing && !_qkOffer && !_qkMaking && !_qkWatch) _qkShown();                  // back, before the other was there
    detailSays();
  };
  // At once: what waits is made of other things too.
  const setQuality = window.permaSetQuality;
  if (typeof setQuality === 'function') {
    window.permaSetQuality = function () {
      const was = DETAIL.wanted, out = setQuality.apply(this, arguments);
      if (!was && DETAIL.wanted) _qkCameras = false;
      if (_qkOffer) _qkOffer.plan = null;
      return out;
    };
  }
})();
