// html/map/04b-move.js — a drag moves everything selected (V3.85, F279).
//
// Until V3.85 a drag moved only the plants in a selection: a pond or a brush
// pile was selected and stayed put (the V3.69 tester: "Can't select all items
// for moving around such as water feature, brush pile"). Now a press on
// anything selected, held and moved, carries the lot: plants, objects, drawn
// areas, fences, walls, hedges and swales, measurements and notes, told to
// Python in one call (onSelectionDragged), one undo step. What marks what is
// really there stays where it is: a building, a tree already there, the lot
// line, and a door, downspout or spigot on a wall (it is on a wall that does
// not move); Python says so on the status line.
//
// A press on a plant goes through the plant's own drag (03-plants.js), which
// asks this file for the rest (selMoveBegin / selMoveTo / selMoveEnd). A press
// on anything else selected is caught here, before Leaflet sees it, because
// the plants' canvas covers most of what is drawn (V3.11): the hit is worked
// out from the geometry, as a click on the boundary or a line is.
//
// A classic script: everything here runs at call time, except the document
// listeners at the bottom, which look for the map when an event comes.

var _selMove = null;          // the drag in progress: movers, what stays, delta
var _selPress = null;         // a press on something selected, not yet a drag
var _selMoveDropped = 0;      // when a drag ended, so its click is not a click

// What a drag of the selection carries, and what it leaves.
function selectionMovers(withPlants) {
  var movers = [], stayed = { building: 0, tree: 0, boundary: 0, wall: [] };
  selectedItems.forEach(function (it) {
    if (it.kind === 'plant' && withPlants) {
      var c = plantMarkers[it.markerId];
      if (c && c._pd) movers.push({ kind: 'plant', item: it, group: c, pd: c._pd });
    } else if (it.kind === 'structure') {
      var g = structureMarkers[it.structureId];
      if (!g) return;
      if (g._pdExisting) {
        stayed[g._pdExisting.structId === 'existing_tree' ? 'tree' : 'building']++;
      } else if (g._pdObject && g._pdObject.onWall) {
        stayed.wall.push(g._pdObject.name);
      } else if (g._pdObject) {
        movers.push({ kind: 'structure', item: it, group: g, st: g._pdObject });
      }
    } else if (it.kind === 'shape') {
      var poly = shapeLayers[it.shapeId] && _getShapePolygon(it.shapeId);
      if (!poly || !poly._shape) return;
      var sh = poly._shape;
      if (sh.heightM > 0) {        // a building's or a tree's outline: it casts
        stayed[sh.casterKind === 'tree' || /tree/i.test(sh.shapeType)
               ? 'tree' : 'building']++;
      } else {
        movers.push({ kind: 'shape', item: it, group: shapeLayers[it.shapeId],
                      poly: poly });
      }
    } else if (it.kind === 'line' && hedgerowLayers[it.id]) {
      movers.push({ kind: 'line', item: it, group: hedgerowLayers[it.id] });
    } else if (it.kind === 'measure') {
      measureLayers.forEach(function (mg) {
        if (mg._measure && mg._measure.id === it.measureId)
          movers.push({ kind: 'measure', item: it, group: mg });
      });
    } else if (it.kind === 'note' && annotations[it.id]) {
      movers.push({ kind: 'note', item: it, group: annotations[it.id].marker });
    } else if (it.kind === 'boundary') {
      stayed.boundary++;
    }
  });
  return { movers: movers, stayed: stayed };
}

// ── Every part of a drawn thing, and where it was ─────────────────────────
function _llCopy(x) {
  return Array.isArray(x) ? x.map(_llCopy) : L.latLng(x.lat, x.lng);
}
function _llShift(x, d) {
  return Array.isArray(x) ? x.map(function (y) { return _llShift(y, d); })
                          : L.latLng(x.lat + d.lat, x.lng + d.lng);
}
function _partsOf(layer) {
  var parts = [];
  function one(l) {
    if (l.getLatLngs && l.setLatLngs) parts.push({ l: l, many: _llCopy(l.getLatLngs()) });
    else if (l.getLatLng && l.setLatLng) parts.push({ l: l, one: _llCopy(l.getLatLng()) });
  }
  if (layer.eachLayer && !layer.getLatLng && !layer.getLatLngs) layer.eachLayer(one);
  else one(layer);
  if (layer._pd) {                                   // a plant's name label
    var lbl = plantLabels[layer._pd.markerId];
    if (lbl) one(lbl);
  }
  return parts;
}

// The drag begins: from the plant's drag (withPlants false: it moves the
// plants itself) or from a press here (withPlants true).
function selMoveBegin(startLatLng, withPlants) {
  var s = selectionMovers(withPlants);
  if (typeof shapeEditId !== 'undefined' && shapeEditId !== null) exitShapeEditMode();
  if (typeof exitLineCorners === 'function') exitLineCorners();
  s.movers.forEach(function (m) { m.parts = _partsOf(m.group); });
  s.start = L.latLng(startLatLng.lat, startLatLng.lng);
  s.d = { lat: 0, lng: 0 };
  _selMove = s;
  return s;
}

function selMoveTo(latlng) {
  var s = _selMove;
  if (!s) return;
  s.d = { lat: latlng.lat - s.start.lat, lng: latlng.lng - s.start.lng };
  s.movers.forEach(function (m) {
    m.parts.forEach(function (p) {
      if (p.many) p.l.setLatLngs(_llShift(p.many, s.d));
      else p.l.setLatLng(_llShift(p.one, s.d));
    });
  });
}

// The drag ends. False when the selection was plants alone, which keep their
// own call (onSelectionMoved, a cheaper undo); otherwise Python hears the lot.
function selMoveEnd(plantOriginals, plantsMoved) {
  var s = _selMove;
  _selMove = null;
  if (!s) return false;
  var st = s.stayed;
  if (!s.movers.length && !st.building && !st.tree && !st.boundary
      && !st.wall.length) return false;
  var out = { dlat: s.d.lat, dlng: s.d.lng, structures: [], shapes: [],
              lines: [], measurements: [], notes: [], stayed: st,
              plants: { originals: (plantOriginals || []).slice(),
                        moved: (plantsMoved || []).slice() } };
  s.movers.forEach(function (m) { _settle(m, s.d, out); });
  _selMoveDropped = Date.now();
  if (bridge && bridge.onSelectionDragged) bridge.onSelectionDragged(JSON.stringify(out));
  _refreshSelectionVisuals();
  return true;
}

// Each kind keeps its own record of where it is; bring it up to date.
function _settle(m, d, out) {
  if (m.kind === 'plant') {
    var pd = m.pd, at = m.group.getLatLng();
    out.plants.originals.push({ markerId: pd.markerId, plantId: pd.plantId,
                                lat: pd.lat, lng: pd.lng });
    pd.lat = at.lat; pd.lng = at.lng;
    out.plants.moved.push({ markerId: pd.markerId, plantId: pd.plantId,
                            lat: pd.lat, lng: pd.lng });
  } else if (m.kind === 'structure') {
    var o = m.st;
    out.structures.push([o.structId, o.lat, o.lng]);
    o.lat += d.lat; o.lng += d.lng;
    _redrawObject(o);                                  // 05b-yard.js
    m.item.lat = o.lat; m.item.lng = o.lng;            // read by Delete
    if (o.layer._struct) { o.layer._struct.lat = o.lat; o.layer._struct.lng = o.lng; }
  } else if (m.kind === 'shape') {
    out.shapes.push(m.item.shapeId);
    m.poly._shape.points = m.poly._shape.points.map(function (p) {
      return [p[0] + d.lat, p[1] + d.lng]; });
  } else if (m.kind === 'line') {
    out.lines.push(m.item.id);
    var cfg = m.group._lineCfg;
    if (cfg) redrawLine(m.item.id, cfg.points.map(function (p) {
      return [p[0] + d.lat, p[1] + d.lng]; }));
  } else if (m.kind === 'measure') {
    out.measurements.push(m.item.measureId);
    m.group._measure.points = m.group._measure.points.map(function (p) {
      return [p[0] + d.lat, p[1] + d.lng]; });
  } else if (m.kind === 'note') {
    out.notes.push(m.item.id);
    var a = annotations[m.item.id], ll = a.marker.getLatLng();
    a.lat = ll.lat; a.lng = ll.lng;
  }
}

// A note dragged on its own (its marker's own drag): until V3.85 only the page
// knew, so it went back to where it was on the next open.
function noteDragged(id, before, after) {
  if (!bridge || !bridge.onSelectionDragged) return;
  bridge.onSelectionDragged(JSON.stringify({
    dlat: after.lat - before.lat, dlng: after.lng - before.lng,
    notes: [id], stayed: { building: 0, tree: 0, boundary: 0, wall: [] } }));
}

// ── A note in the selection (V3.85): until then a note could not be picked ──
function noteClicked(id, e) {
  var oe = e.originalEvent || {};
  L.DomEvent.stop(e);
  if (currentMode !== 'none' && currentMode !== 'select') return;
  if (oe.shiftKey || oe.ctrlKey || oe.metaKey) {
    toggleSelection({ kind: 'note', id: id });
  } else {
    selectedItems = [{ kind: 'note', id: id }];
    _refreshSelectionVisuals();
  }
}

function noteMarqueeHits(bounds, hits) {
  Object.keys(annotations).forEach(function (id) {
    var a = annotations[id];
    if (a && a.marker && map.hasLayer(a.marker) && bounds.contains(a.marker.getLatLng()))
      hits.push({ kind: 'note', id: id });
  });
}

function refreshNoteSelection() {
  Object.keys(annotations).forEach(function (id) {
    var el = annotations[id].marker && annotations[id].marker.getElement();
    if (el) el.classList.toggle('sp-picked', _selectionContains({ kind: 'note', id: id }));
  });
}

// ── The press: is it on something selected? ───────────────────────────────
// A press is a click till the hand has gone 5 px, and moves nothing before it
// has: `heldFrom(press)` gives what is asked with each move, and says so. The
// drags of a plant and of a selection had the rule in their own words. An
// outline's corner, a bed whose corners are out, a tree and a bench had none:
// a second click on a bed was a move by nothing, with a step of its own for
// Undo, and a hand that shook shifted what it pressed (V5.20, F523).
function heldFrom(press) {
  var x = press.clientX, y = press.clientY, gone = false;
  return function (now) {
    if (!gone && now) {
      var dx = now.clientX - x, dy = now.clientY - y;
      gone = dx * dx + dy * dy >= 25;
    }
    return gone;
  };
}

function _selectedUnder(ev, latlng, lp) {
  var p = map.latLngToContainerPoint(latlng);
  return selectionMovers(false).movers.some(function (m) {
    if (m.kind === 'line') return lineAt(latlng) === m.item.id;
    if (m.kind === 'note') return m.group.getElement() &&
                                  m.group.getElement().contains(ev.target);
    if (m.kind === 'measure') {
      var q = m.group._measure.points.map(function (x) {
        return map.latLngToContainerPoint(x); });
      return L.LineUtil.pointToSegmentDistance(p, q[0], q[1]) <= 7;
    }
    var layer = m.kind === 'shape' ? m.poly : m.st.layer;
    return !!(layer._containsPoint && layer._containsPoint(lp));
  });
}

function _selPressStart(ev) {
  if (typeof map === 'undefined' || !map || !map.getContainer) return;
  if (!map.getContainer().contains(ev.target) || !selectedItems.length) return;
  if (ev.button !== 0 || ev.shiftKey || ev.ctrlKey || ev.metaKey) return;
  if (currentMode !== 'none' && currentMode !== 'select') return;
  var t = ev.target;
  if (t.closest && t.closest('.leaflet-control, .sp-boundary-handle, .sp-line-handle'))
    return;
  var latlng = map.mouseEventToLatLng(ev), lp = map.mouseEventToLayerPoint(ev);
  var c = plantUnder(lp);               // 05j-plants-first.js
  if (c && plantTakesPress(c._pd, ev)) return;    // its drag carries the rest
  if (!_selectedUnder(ev, latlng, lp)) return;
  ev.stopPropagation();
  ev.preventDefault();
  try { map.dragging.disable(); } catch (_) {}
  _selPress = { x: ev.clientX, y: ev.clientY, latlng: latlng, armed: false };
  document.addEventListener('mousemove', _selPressMove, true);
  document.addEventListener('mouseup', _selPressUp, true);
}

function _selPressMove(ev) {
  var p = _selPress;
  if (!p) return;
  if (!p.armed) {
    var dx = ev.clientX - p.x, dy = ev.clientY - p.y;
    if (dx * dx + dy * dy < 25) return;            // 5 px: still a click
    p.armed = true;
    selMoveBegin(p.latlng, true);
  }
  selMoveTo(map.mouseEventToLatLng(ev));
}

function _selPressUp() {
  document.removeEventListener('mousemove', _selPressMove, true);
  document.removeEventListener('mouseup', _selPressUp, true);
  var p = _selPress;
  _selPress = null;
  try { map.dragging.enable(); } catch (_) {}
  if (p && p.armed) selMoveEnd([], []);
}

document.addEventListener('mousedown', _selPressStart, true);
// The click a drag ends with is not a click: it would pick or edit what was
// under the pointer when it let go.
document.addEventListener('click', function (ev) {
  if (_selMoveDropped && Date.now() - _selMoveDropped < 400) {
    _selMoveDropped = 0;
    ev.stopPropagation();
    ev.preventDefault();
  }
}, true);

