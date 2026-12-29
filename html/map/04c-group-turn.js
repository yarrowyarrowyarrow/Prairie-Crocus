// html/map/04c-group-turn.js — what was placed together picked together, and
// a selection turned as a whole (V4.37, F376).
//
// The owner, 19 December 2026: "The ability to select and rotate/move as a
// whole the beds (or other elements) that were placed together or selected
// together." Moving came in V3.85 (04b-move.js). Two things were missing:
//
// * **Picking a group.** A row, a grid or a circle of yard things is stored
//   as one placement group (V3.82), and the map was never told. Python now
//   says which area and which object is in which group
//   (setPlacementGroups, after every draw of the design), and the selection
//   badge offers "Whole group" while one of a group is picked, as an
//   object's right-click does. A plant has carried its group since V2.13.
// * **Turning.** The badge's ↺ and ↻, and R with two or more things picked,
//   turn everything picked 15° about its middle: each plant, object, area,
//   line, measurement and note goes round, and an object's own bearing
//   turns with it. Python hears it through the call a drag makes
//   (onSelectionDragged, with `turn`), so it is one undo step
//   (src/selection_turn.py, which turns the design by the same arithmetic).
//
// The middle is the mean of the things' own middles, which a turn about it
// leaves where it was: twenty-four turns bring everything back.
//
// A classic script, loaded after 04b-move.js, whose selectionMovers and
// _partsOf it uses; everything here runs at call time.

var SEL_TURN_DEG = 15;
var _shapeGroups = {};        // shape id -> placement group id

// Python's word on who was placed with whom: {shapes: {id: group},
// objects: [[structId, lat, lng, group], ...], plans: [group, ...]}, the last
// the groups that are a plan's, which is not dragged as one (03-plants.js).
function setPlacementGroups(groups) {
  _shapeGroups = (groups && groups.shapes) || {};
  _planGroups = {};
  ((groups && groups.plans) || []).forEach(function (g) { _planGroups[g] = true; });
  var objects = (groups && groups.objects) || [];
  Object.keys(structureMarkers).forEach(function (sid) {
    var st = structureMarkers[sid] && structureMarkers[sid]._pdObject;
    if (!st) return;
    st.groupId = '';
    for (var i = 0; i < objects.length; i++) {
      var o = objects[i];
      if (o[0] === st.structId && Math.abs(o[1] - st.lat) < 1e-7 &&
          Math.abs(o[2] - st.lng) < 1e-7) { st.groupId = o[3]; break; }
    }
  });
}

function _groupOfItem(it) {
  if (it.kind === 'plant') return it.groupId || '';
  if (it.kind === 'shape') return _shapeGroups[it.shapeId] || '';
  if (it.kind === 'structure') {
    var g = structureMarkers[it.structureId];
    return (g && g._pdObject && g._pdObject.groupId) || '';
  }
  return '';
}

// Everything on the map in one of `groups` ({id: true}), as selection items.
function _groupMembers(groups) {
  var out = [];
  Object.keys(plantMarkers).forEach(function (mid) {
    var c = plantMarkers[mid];
    if (c && c._pd && groups[c._pd.groupId]) out.push(c._pd);
  });
  Object.keys(structureMarkers).forEach(function (sid) {
    var st = structureMarkers[sid] && structureMarkers[sid]._pdObject;
    if (st && groups[st.groupId])
      out.push({ kind: 'structure', structureId: sid, structId: st.structId,
                 lat: st.lat, lng: st.lng });
  });
  Object.keys(_shapeGroups).forEach(function (shid) {
    if (groups[_shapeGroups[shid]] && shapeLayers[shid])
      out.push({ kind: 'shape', shapeId: shid });
  });
  return out;
}

function _selectedGroups() {
  var groups = {};
  selectedItems.forEach(function (it) {
    var g = _groupOfItem(it);
    if (g) groups[g] = true;
  });
  return groups;
}

// How many things placed with what is picked are not picked yet.
function groupMatesUnpicked() {
  var groups = _selectedGroups();
  if (!Object.keys(groups).length) return 0;
  return _groupMembers(groups).filter(function (m) {
    return !_selectionContains(m); }).length;
}

// Pick everything that was placed with anything picked. Returns how many
// were added.
function selectWholeGroups() {
  var added = 0;
  _groupMembers(_selectedGroups()).forEach(function (m) {
    if (!_selectionContains(m)) { selectedItems.push(m); added++; }
  });
  _refreshSelectionVisuals();
  return added;
}

// An object's right-click: "Select the 12 placed with it" (05b-yard.js).
function groupMenuItems(item) {
  var gid = _groupOfItem(item), groups = {};
  if (!gid) return [];
  groups[gid] = true;
  var n = _groupMembers(groups).length;
  if (n < 2) return [];
  return [{ label: '▣ Select the ' + n + ' placed together',
            action: function () {
              if (!_selectionContains(item)) selectedItems.push(item);
              selectWholeGroups();
            } }, 'sep'];
}

// Pure: (lat, lng) turned `degrees` clockwise, as seen on the map, about
// (clat, clng), in metres so a shape keeps its size.
// src/selection_turn.turned is this, held to it by tests/test_selection_turn.py.
function turnedAbout(lat, lng, degrees, clat, clng) {
  var mLat = 111320, mLng = 111320 * Math.cos(clat * Math.PI / 180) || 1e-9;
  var a = degrees * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
  var east = (lng - clng) * mLng, north = (lat - clat) * mLat;
  return [clat + (-east * s + north * c) / mLat,
          clng + (east * c + north * s) / mLng];
}

function _meanOf(points) {
  var la = 0, ln = 0;
  points.forEach(function (p) { la += p[0]; ln += p[1]; });
  return [la / points.length, ln / points.length];
}

// A mover's own middle, [lat, lng].
function _moverMiddle(m) {
  if (m.kind === 'plant') return [m.pd.lat, m.pd.lng];
  if (m.kind === 'structure') return [m.st.lat, m.st.lng];
  if (m.kind === 'shape') return _meanOf(m.poly._shape.points);
  if (m.kind === 'line') return _meanOf(m.group._lineCfg.points);
  if (m.kind === 'measure') return _meanOf(m.group._measure.points);
  var ll = m.group.getLatLng();                              // a note
  return [ll.lat, ll.lng];
}

function _turnLatLngs(x, deg, c) {
  if (Array.isArray(x)) return x.map(function (y) { return _turnLatLngs(y, deg, c); });
  var t = turnedAbout(x.lat, x.lng, deg, c[0], c[1]);
  return L.latLng(t[0], t[1]);
}

// Turn everything picked `degrees` clockwise about its middle and tell
// Python. Returns how many things turned.
function turnSelection(degrees) {
  var s = selectionMovers(true);
  s.movers = s.movers.filter(function (m) {
    return m.kind !== 'line' || (m.group._lineCfg && m.group._lineCfg.points); });
  if (!s.movers.length) return 0;
  if (typeof shapeEditId !== 'undefined' && shapeEditId !== null) exitShapeEditMode();
  if (typeof exitLineCorners === 'function') exitLineCorners();
  var deg = +degrees || SEL_TURN_DEG;
  var c = _meanOf(s.movers.map(_moverMiddle));
  function about(p) { return turnedAbout(p[0], p[1], deg, c[0], c[1]); }
  var out = { dlat: 0, dlng: 0, turn: { deg: deg, lat: c[0], lng: c[1] },
              structures: [], shapes: [], lines: [], measurements: [],
              notes: [], stayed: s.stayed,
              plants: { originals: [], moved: [] } };
  s.movers.forEach(function (m) {
    if (m.kind === 'line') {                 // drawn again from its corners
      out.lines.push(m.item.id);
      redrawLine(m.item.id, m.group._lineCfg.points.map(about));
      return;
    }
    if (m.kind === 'structure') {            // drawn again from its record
      var o = m.st, t = about([o.lat, o.lng]);
      out.structures.push([o.structId, o.lat, o.lng]);
      o.lat = t[0]; o.lng = t[1];
      o.bearing = (((o.bearing || 0) + deg) % 360 + 360) % 360;
      _redrawObject(o);
      m.item.lat = o.lat; m.item.lng = o.lng;
      if (o.layer._struct) { o.layer._struct.lat = o.lat; o.layer._struct.lng = o.lng; }
      return;
    }
    _partsOf(m.group).forEach(function (p) {
      if (p.many) p.l.setLatLngs(_turnLatLngs(p.many, deg, c));
      else p.l.setLatLng(_turnLatLngs(p.one, deg, c));
    });
    if (m.kind === 'plant') {
      var pd = m.pd, at = m.group.getLatLng();
      out.plants.originals.push({ markerId: pd.markerId, plantId: pd.plantId,
                                  lat: pd.lat, lng: pd.lng });
      pd.lat = at.lat; pd.lng = at.lng;
      out.plants.moved.push({ markerId: pd.markerId, plantId: pd.plantId,
                              lat: pd.lat, lng: pd.lng });
    } else if (m.kind === 'shape') {
      out.shapes.push(m.item.shapeId);
      m.poly._shape.points = m.poly._shape.points.map(about);
    } else if (m.kind === 'measure') {
      out.measurements.push(m.item.measureId);
      m.group._measure.points = m.group._measure.points.map(about);
    } else if (m.kind === 'note') {
      out.notes.push(m.item.id);
      var a = annotations[m.item.id], ll = a.marker.getLatLng();
      a.lat = ll.lat; a.lng = ll.lng;
    }
  });
  if (typeof _refitSpeciesNumbers === 'function') _refitSpeciesNumbers();
  if (bridge && bridge.onSelectionDragged) bridge.onSelectionDragged(JSON.stringify(out));
  _refreshSelectionVisuals();
  return s.movers.length;
}

// R with two or more things picked turns them all (05b-yard.js asks before
// it turns the one object under the pointer).
function turnSelectionKey() {
  if (currentMode !== 'none' && currentMode !== 'select') return false;
  if (selectionMovers(true).movers.length < 2) return false;
  return turnSelection(SEL_TURN_DEG) > 0;
}

// ── The badge (01-core.js draws it and asks) ──────────────────────────────
var _BADGE_BTN = 'min-width:24px;min-height:24px;margin:0 2px;padding:0 6px;' +
  'font:inherit;color:#fdd835;background:transparent;cursor:pointer;' +
  'border:1px solid #fdd835;border-radius:4px';

function selectionBadgeExtras() {
  var html = '';
  if (selectionMovers(true).movers.length)
    html += ' · <button id="_pd_sel_ccw" style="' + _BADGE_BTN +
      '" title="Turn what is selected 15° anticlockwise" aria-label="Turn ' +
      'the selection 15 degrees anticlockwise">↺</button>' +
      '<button id="_pd_sel_cw" style="' + _BADGE_BTN +
      '" title="Turn what is selected 15° clockwise (R)" aria-label="Turn ' +
      'the selection 15 degrees clockwise">↻</button>';
  var more = groupMatesUnpicked();
  if (more)
    html += ' · <button id="_pd_sel_grp" style="' + _BADGE_BTN +
      '" title="Select everything that was placed with it">Whole group (+' +
      more + ')</button>';
  return html;
}

function bindSelectionBadgeExtras() {
  var hooks = { _pd_sel_ccw: function () { turnSelection(-SEL_TURN_DEG); },
                _pd_sel_cw: function () { turnSelection(SEL_TURN_DEG); },
                _pd_sel_grp: selectWholeGroups };
  Object.keys(hooks).forEach(function (id) {
    var el = document.getElementById(id);
    if (el) el.onclick = function (ev) { ev.preventDefault(); hooks[id](); };
  });
}
