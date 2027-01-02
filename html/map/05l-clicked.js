// html/map/05l-clicked.js — the one thing that was clicked last, and the Delete
// key (V5.48, F589).
//
// A bed clicked on the map shows its corners, a fence turns yellow, a plant
// lights up, and Delete did nothing to most of them: it took only what Select
// or a Shift-click had picked. A person who draws on computers presses Delete
// first. So where nothing is picked, Delete takes the thing that was clicked
// last, for as long as the map shows that it was. What was picked with Select or
// Shift goes as it always did.
//
// One thing at a time, or nobody can tell what the key would take: a click puts
// down whatever the click before it had lit (clickedOn).
//
// A click is a small thing to lose something by. So a plant goes by itself and
// never with its drift, its community or its plan, whose right-click offers
// them. What marks what is really there stays, and Python says so on the bottom
// line (clickStays; src/clicked_thing.py is the same rule for a drawn area). And
// with a tool in the hand, a menu open or the pin on its way, nothing goes.
//
// What a click picks looks as anything picked does, so an object and a
// measurement, which showed nothing, turn yellow as a fence always did.
//
// A classic script, loaded after 05k-hollows.js; everything here runs at call
// time.

var _clicked = null;       // what a plain click was last on, named as selectedItems names one
var _clickHit = false;     // has the click on its way to the map found something?
var _thingClick = null;    // whose click that is: an object's, or a measurement's own
var _goAsked = false, _goTold = 0;     // whether Edit › Delete is offered, as Python was told

// A plain click was on `item`, or a menu brought its corners out. `pick`: it
// shows that by being picked, as a fence does. Called before the other kinds are
// lit, for a pick let go of redraws every plant as it is at rest.
function clickedOn(item, pick) {
  var had = _clickPicked();
  if (_sitePinDropArmed) pick = had = false;             // the pin's click, not this
  if (item.kind !== 'plant') dropPick();                  // 05j-plants-first.js
  if (item.kind !== 'shape' && shapeEditId !== null) exitShapeEditMode();
  if (item.kind !== 'boundary' && boundaryEditId !== null) exitBoundaryEditMode();
  if (_lineEditId && _lineEditId !== item.id) exitLineCorners();
  _clickHit = true;
  _clicked = _sitePinDropArmed ? null : item;
  if (had || pick) { selectedItems = pick ? [item] : []; _refreshSelectionVisuals(); }
  tellWhatGoes();
}

// Is the one thing picked there because a plain click was on it?
function _clickPicked() { return selectedItems.length === 1 && selectedItems[0] === _clicked; }
// Is nothing picked, but by a plain click?
function onlyClicked() { return !selectedItems.length || _clickPicked(); }

function _letGoOfClick() {
  if (_clickPicked()) { selectedItems = []; _refreshSelectionVisuals(); }
}

// From the badge (01-core.js), whenever what is picked changes. Once something is
// picked with Select or Shift, that is what the hand was on last.
function pickedChanged() {
  if (!onlyClicked()) _clicked = null;
  tellHowManyGo();
}

// A click that adds to what is picked, or takes away from it.
function addsToPick(e) {
  var oe = e.originalEvent || {};
  return !!(oe.shiftKey || oe.ctrlKey || oe.metaKey);
}

// Nothing was clicked any more: a tool is taken up (setMode, 05-features.js), or a
// list picks plants (selectPlantsBySpecies, 01-core.js: what takes a kind away
// picks it and deletes what is picked, and there may be none of it here).
function forgetClick() {
  _letGoOfClick();
  dropPick();
  _clicked = null;
}

// ── The map's own click, with no tool in the hand (01-core.js) ────────────
// A bed's click and a plant's stop at them (and say so themselves); the rest
// come here. A click on nothing puts down what the last one was on, and so does
// one on the yard's outline, which then shows its corners.
function idleClick(e) {
  var more = addsToPick(e);
  _clickHit = false;
  dropPick();                                             // 05j-plants-first.js
  takeTree(e);                                            // (and so is this)
  if (!_takeThing(e) && boundaryClicked(e)) {             // 02-boundary.js
    if (!_clickHit && !more) _letGoOfClick();
    return;
  }
  if (shapeEditId !== null) exitShapeEditMode();
  else if (boundaryEditId !== null) exitBoundaryEditMode();
  if (!_clickHit && !more) _letGoOfClick();
}

// An object's own click and a measurement's are noted there, and taken when the
// map's click comes to it: that one knows whether a tool or the pin had it.
function thingClicked(item, e) { _thingClick = { item: item, ev: e.originalEvent }; }

function _takeThing(e) {
  var was = _thingClick;
  _thingClick = null;
  if (!was || was.ev !== e.originalEvent || _sitePinDropArmed) return false;
  if (addsToPick(e)) toggleSelection(was.item);
  else if (!onlyClicked() || clickStays(was.item)) return false;    // as it was
  else clickedOn(was.item, true);
  return true;
}

// A measurement is a dashed line two pixels wide: a click beside it is on it, as
// it is for a fence. Asked by lineClicked (05e-lines.js), where there is no line.
function measureClicked(e) {
  var p = map.latLngToContainerPoint(e.latlng), id = null, least = 7;
  if (!measureVisible) return false;
  measureLayers.forEach(function (g) {
    var q = g._measure.points.map(function (x) { return map.latLngToContainerPoint(x); });
    var d = L.LineUtil.pointToSegmentDistance(p, q[0], q[1]);
    if (d <= least) { least = d; id = g._measure.id; }
  });
  if (!id) return false;
  thingClicked({ kind: 'measure', measureId: id }, e);
  return _takeThing(e);
}

// ── What Delete does with it ──────────────────────────────────────────────

// Does the map still show that it was clicked?
function _stillShows(it) {
  if (!_isThere(it) || !_shownOnMap(it)) return false;    // 04-tools.js
  if (it.kind === 'measure' && !measureVisible) return false;
  return _selectionContains(it) ||
    (it.kind === 'shape' ? shapeEditId === it.shapeId
      : it.kind === 'boundary' ? boundaryEditId === it.boundaryId
      : it.kind === 'plant' ? _scopeAnchorId === it.markerId
      : it.kind === 'structure' && !!_treeInHand && _treeInHand.id === it.structureId);
}

// What marks what is really there is not taken by a mere click: the outline, a
// building, a tree already there (one still to plant goes), what is on a wall,
// and the ground Python says so of.
function clickStays(it) {
  if (it.kind === 'boundary') return true;
  if (it.kind === 'structure') {
    var g = structureMarkers[it.structureId] || {}, st = g._pdExisting;
    return st ? !st.toPlant : !!(g._pdObject && g._pdObject.onWall);
  }
  var poly = it.kind === 'shape' && _getShapePolygon(it.shapeId), sh = poly && poly._shape;
  return !!sh && (sh.stays || sh.heightM > 0);
}

// What goes, in a list, when nothing is picked but by a click: one thing or none
// (deleteSelected, 01-core.js). Where that stays, Python tells the person why.
function clickedToGo() {
  if (!_clicked || toolInHand() || _sitePinDropArmed || _ctxMenu || !_stillShows(_clicked)) return [];
  if (!clickStays(_clicked)) return [_clicked];
  if (bridge && bridge.onSelectionDeleted)
    bridge.onSelectionDeleted(JSON.stringify({ stays: _clicked }));
  return [];
}

// How many things Edit › Delete would take now.
function howManyGo() {
  if (!onlyClicked()) return selectedItems.length;
  return _clicked && _stillShows(_clicked) && !clickStays(_clicked) ? 1 : 0;
}

// Told once the click is over: a bed's corners are out before it is clicked on,
// and a plant is lit after.
function tellWhatGoes() {
  if (_goAsked) return;
  _goAsked = true;
  setTimeout(function () {
    _goAsked = false;
    if (howManyGo() !== _goTold) tellHowManyGo();
  }, 0);
}

function tellHowManyGo() {
  _goTold = howManyGo();
  if (bridge && bridge.onSelectionCount) bridge.onSelectionCount(_goTold);
}
