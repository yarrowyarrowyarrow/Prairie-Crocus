// html/map/05j-plants-first.js — a plant that stands in a bed, or under a tree
// already there, has the pointer first (V5.13, F487).
//
// Leaflet's own stylesheet puts every drawn shape over every canvas in a pane,
// and the plants are drawn on one canvas. So a bed lay over the plants in it:
// pointing at one named the bed, a click showed the bed's corners, a drag went
// past it, and a right-click took the whole bed away. Of a planned yard's 199
// plants not one could be clicked, and the bed's colour veiled their own. (The
// owner, 19 December 2026: the areas "interfere a bit with selecting a plant
// as they lay over top". View → Planted Areas, V4.37, takes them off the map;
// this is for when they are on it.)
//
// So the ground lies under the plants. What is drawn flat on it, and the
// crowns of trees already there, are in a pane of their own (areasPane,
// 01-core.js), the largest at the bottom so that the smaller of two can be
// reached. The plants' canvas lies over that and covers the whole map, so it
// lets the pointer through (`sp-ground`, map.html) where there is ground under
// it and no plant. Everywhere else it takes the pointer, as it always has, and
// the outline, the lines and the food web are found by their geometry.
//
// And a press in a bed still moves the map. A bed is full of plants a few
// pixels wide, and a person who drags the map from there would move one at
// every try. So a plant with ground under it, and one of a plan wherever it
// stands (a plan is one placement group, and a drag took all 199 of its
// plants), is clicked first and then dragged. A plant on open ground moves at
// once, with its group, as it did.
//
// So is a tree already there (V5.21, F532). A scan lays crowns metres wide over
// half the map, and a hand that took hold of the map on one of them moved the
// tree instead, without a word. A click picks it up; until then a drag that
// begins on it moves the map.
//
// A classic script, loaded after 05i-drawing.js; everything here runs at call
// time.

var _groundThrough = false;      // is the canvas letting the pointer through?
var _pointer = null;             // the last pointer event, for a plant's tip
var _handedTo = null;            // who was given the pointer here, and not by the browser
var _planGroups = {};            // placement group id -> true, for a plan's
var _treeInHand = null;          // the tree, or the old building mark, a click picked up
var _treeClick = null;           // whose click is on its way to the map
var _groundOrderAsked = false;

function toolInHand() { return currentMode !== 'none' && currentMode !== 'select'; }

// The plant at a layer point, the one the canvas itself would pick (the last
// drawn), or null.
function plantUnder(lp) {
  var got = null;
  for (var o = canvasRenderer._drawFirst; o; o = o.next)
    if (o.layer._pd && o.layer._containsPoint(lp)) got = o.layer;
  return got;
}

function _onGround(el) { return !!(el && el.closest && el.closest('.leaflet-areas-pane')); }

// The drawn ground or the crown the pointer would be on if the canvas were not
// there; null where something else lies between (the food web), or nothing.
function _groundAt(ev) {
  var under = document.elementsFromPoint(ev.clientX, ev.clientY);
  for (var i = 0; i < under.length; i++)
    if (under[i] !== canvasRenderer._container)
      return _onGround(under[i]) ? under[i] : null;
  return null;
}

function _groundHas(ev) {
  if (toolInHand() && ev.type !== 'contextmenu') return false;
  if (!_groundAt(ev)) return false;
  var lp = map.mouseEventToLayerPoint(ev);
  // A bed whose corners are out is dragged by its middle, plants and all.
  var edited = shapeEditId !== null && _getShapePolygon(shapeEditId);
  return !plantUnder(lp) || !!(edited && edited._containsPoint(lp));
}

// Before anything on the map hears the pointer: is it the plants' here, or the
// ground's? Where that has changed, this event was on its way to the wrong one
// of the two, and is given to the other.
function _whoseHere(ev) {
  var canvas = canvasRenderer._container, t = ev.target, moved = ev.type === 'mousemove';
  if (moved && ev.buttons) return;                 // a drag keeps what it began on
  _pointer = ev;
  if (!canvas) return;
  var changed = false;
  if (t === canvas || _groundThrough || _onGround(t)) {
    changed = _groundHas(ev) !== _groundThrough;
    if (changed) {
      _groundThrough = !_groundThrough;
      map.getContainer().classList.toggle('sp-ground', _groundThrough);
    }
  }
  if (moved && !changed) return;
  var to = document.elementFromPoint(ev.clientX, ev.clientY);
  if (!to || to === t || !(to === canvas || _onGround(to))) return;
  // (A press on one and its release on the other make a click on what holds
  // them both.)
  if (!(t === canvas || _onGround(t) || t.contains(to))) return;
  ev.stopImmediatePropagation();
  if (moved) {
    canvasRenderer._mouseHoverThrottled = false;   // now, not at the next move
    t.dispatchEvent(_like(ev, 'mouseout', to));
    to.dispatchEvent(_like(ev, 'mouseover', t));
    _handedTo = to;
  }
  to.dispatchEvent(_like(ev, ev.type, null));
}

// The browser goes on thinking that the pointer is on the one it sent the move
// to, and says goodbye to that one alone. So who was handed the pointer is told
// when it goes on to a third thing or off the map: a fast hand left a path's
// words standing there until it crossed the path again (V5.20, F522).
function _offTheHanded(ev) {
  var was = _handedTo;
  if (!was || ev._handed) return;
  _handedTo = null;                                // on to it for real, or off it
  if (ev.relatedTarget !== was) was.dispatchEvent(_like(ev, 'mouseout', ev.relatedTarget));
}

function _like(ev, type, related) {
  var like = new MouseEvent(type, { bubbles: true, cancelable: true, view: window,
    detail: ev.detail, clientX: ev.clientX, clientY: ev.clientY,
    screenX: ev.screenX, screenY: ev.screenY, button: ev.button,
    buttons: ev.buttons, shiftKey: ev.shiftKey, ctrlKey: ev.ctrlKey,
    altKey: ev.altKey, metaKey: ev.metaKey, relatedTarget: related });
  like._handed = true;
  return like;
}

// From 01-core.js's initMap, before the selection box's handlers: what is given
// to the other of the two goes through them once.
function initPlantsFirst() {
  ['mousemove', 'mousedown', 'click', 'dblclick', 'contextmenu'].forEach(function (type) {
    map.getContainer().addEventListener(type, _whoseHere, true);
  });
  map.getContainer().addEventListener('mouseout', _offTheHanded, true);
  map.on('layeradd', function (ev) {
    if (ev.layer.options && ev.layer.options.pane === 'areasPane') orderGround();
  });
}

// While a bed's corners are out the bed has the pointer; a click on a plant in
// it, or a right-click, is the plant's all the same.
function plantAnswers(e) {
  var c = plantUnder(map.mouseEventToLayerPoint(e.originalEvent));
  if (!c) return false;
  if (shapeEditId !== null) exitShapeEditMode();
  c.fire(e.type, e);
  return true;
}

// The largest ground at the bottom: a bed under a tree's crown, a tree on a
// lawn, a path through a bed can each be reached, whichever was drawn last.
function orderGround() {
  if (_groundOrderAsked) return;
  _groundOrderAsked = true;
  setTimeout(function () {
    _groundOrderAsked = false;
    var all = [];
    function add(l, m2) {
      if (l && l.options.pane === 'areasPane' && map.hasLayer(l)) all.push({ l: l, m2: m2 });
    }
    layBridges();                                        // 05k-hollows.js
    Object.keys(shapeLayers).forEach(function (id) {
      var p = _getShapePolygon(id), sh = p && p._shape;
      // A deck lies on the hollow it bridges, though it is the larger of them.
      if (sh) add(p, sh.over < sh.areaM2 ? 0.999 * sh.over : sh.areaM2);
    });
    // What a hollow is drawn with goes right over it (05k-hollows.js).
    eachHollow(function (h) {
      h.layers.forEach(function (l) { add(l, h.polygon ? h.polygon._shape.areaM2 : h.m2); });
    });
    Object.keys(structureMarkers).forEach(function (sid) {
      var st = structureMarkers[sid] && structureMarkers[sid]._pdExisting;
      if (st && st.layer.getRadius) add(st.layer, Math.PI * Math.pow(st.layer.getRadius(), 2));
    });
    all.sort(function (a, b) { return b.m2 - a.m2; })
       .forEach(function (g) { g.l.bringToFront(); });
  }, 0);
}

// ── Which press moves a plant ─────────────────────────────────────────────

// Is it clicked before it is dragged? One of a plan is, and one with drawn
// ground or a tree's crown under it.
function plantClickedFirst(pd, ev) {
  return !!_planGroups[pd.groupId] || !!(ev && _groundAt(ev));
}

// Would a press here, held and moved, move this plant (and what goes with it)?
function plantTakesPress(pd, ev) {
  return _dragScopeMarkerId === pd.markerId || _selectionContains(pd) ||
    !plantClickedFirst(pd, ev);
}

// Put down what a click on a plant or a tree picked up: a click elsewhere, or
// Escape.
function dropPick() {
  _dragScopeMarkerId = null;
  _dragScopeIndex = 0;
  _clearScopeHighlight();                          // 03-plants.js; and the tree
  tellWhatGoes();                                  // 05l-clicked.js
}

// ── A tree that is there already ──────────────────────────────────────────

function inTheHand(st) { return _treeInHand === st; }

// Its own click, which goes on to the map's (the scan's review reads that one).
function existingClicked(st, e) { _treeClick = { st: st, ev: e.originalEvent }; }

// From the map's click (01-core.js): was it on a tree? Then that is picked up.
function takeTree(e) {
  var was = _treeClick;
  _treeClick = null;
  if (!was || was.ev !== e.originalEvent) return;
  if (!addsToPick(e))                              // 05l-clicked.js
    clickedOn({ kind: 'structure', structureId: was.st.id, structId: was.st.structId });
  _treeInHand = was.st;
  existingLooks(was.st);
}

function dropTree() {
  var st = _treeInHand;
  _treeInHand = null;
  if (st) existingLooks(st);
}

// How it looks and what it says, in the hand and out of it: again when its kind
// or its crown changes, or it says what it was until the design is opened again
// (V5.13, F512).
function existingLooks(st) {
  var held = inTheHand(st), el = st.layer.getElement && st.layer.getElement();
  if (el) el.style.cursor = held ? 'move' : 'pointer';
  st.layer.setStyle({ color: held ? '#fdd835' : st.ink, weight: held ? 4 : 2 });
  st.layer.setTooltipContent(existingTip(st));
}

// A tree's one number is its crown's: alone it reads as the height.
function existingTip(st) {
  var tree = st.structId === 'existing_tree';
  return '<b>' + escH(st.icon) + ' ' + escH(st.name || 'Tree') + '</b><br>' +
    '<span style="color:#b0bec5;font-size:12px">' +
    (tree ? 'Crown ' : '') + Number(st.sizeM) + (tree ? ' m across' : ' m') +
    (st.toPlant ? ' when grown' : '') + '<br>' +
    (inTheHand(st) ? 'Drag' : 'Click, then drag') + ' to move · right-click to ' +
    (tree ? 'change it' : 'remove') + '</span>';
}

// What a plant says under the pointer: only its name while a tool is in hand.
function plantTip(circle) {
  var pd = circle._pd, say = 'Right-click for options';
  if (toolInHand()) return escH(pd.commonName);
  if (_scopeAnchorId === pd.markerId) say = _scopeWords(pd);
  else if (plantClickedFirst(pd, _pointer)) say = 'Click, then drag to move · right-click for options';
  return escH(pd.commonName) +
    '<br><span style="color:#b0bec5;font-size:12px">' + escH(say) + '</span>';
}
