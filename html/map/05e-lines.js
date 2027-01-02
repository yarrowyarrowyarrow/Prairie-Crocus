// html/map/05e-lines.js — a line in the selection (V3.78, F279's lines).
//
// Fences, walls, hedges and swales were in no selection path. These are the
// hooks 04-tools.js passes on from 01-core.js (the box, Select All, the
// selection's look, Delete), and the map-level click and right-click that
// 02-boundary.js asks first, because the plants' canvas covers every line once
// a plant is drawn. Split from 05b-yard.js, which was at its ceiling; the lines
// themselves (hedgerowLayers, a group's _lineMain and _lineMenu) are drawn
// there. A classic script: everything here is called at run time, never on load.


// The box catches a line when a corner or the middle of a side is inside.
function lineMarqueeHits(bounds, hits) {
  Object.keys(hedgerowLayers).forEach(function (id) {
    var g = hedgerowLayers[id], line = g && g._lineMain;
    if (!line || !map.hasLayer(g)) return;
    var pts = line.getLatLngs();
    var near = pts.some(function (p, i) {
      if (bounds.contains(p)) return true;
      var q = pts[i + 1];
      return q && bounds.contains(L.latLng((p.lat + q.lat) / 2, (p.lng + q.lng) / 2));
    });
    if (near) hits.push({ kind: 'line', id: id });
  });
}

function refreshLineSelection() {
  if (_lineEditId && !hedgerowLayers[_lineEditId]) exitLineCorners();  // a redraw
  Object.keys(hedgerowLayers).forEach(function (id) {
    var line = hedgerowLayers[id] && hedgerowLayers[id]._lineMain;
    if (!line || !line._restStyle) return;
    var rest = line._restStyle, sel = _selectionContains({ kind: 'line', id: id });
    line.setStyle(sel ? { color: '#fdd835', weight: rest.weight + 2, opacity: 1 }
                      : rest);
    if (hedgerowLayers[id]._hollow) hedgerowLayers[id]._hollow.look(sel);
  });
  eachHollow(function (h) { if (h.polygon) h.look(); });    // 05k-hollows.js
}

// Off the map, for a Delete (Python is told by deleteSelected, once).
function removeLineById(id) {
  var g = hedgerowLayers[id];
  if (g) { try { map.removeLayer(g); } catch (e) {} }
  delete hedgerowLayers[id];
}

// The line under a map point, within its drawn width plus a few pixels,
// or null. Asked by the map's click and right-click (02-boundary.js),
// because once a plant is drawn the plants' canvas covers every line, as
// it covers the boundary (V3.11): the line's own handlers then hear
// nothing.
function lineAt(latlng) {
  var p = map.latLngToContainerPoint(latlng), best = null, bestD = Infinity;
  Object.keys(hedgerowLayers).forEach(function (id) {
    var g = hedgerowLayers[id], line = g && g._lineMain;
    if (!line || !map.hasLayer(g)) return;
    var pts = line.getLatLngs().map(function (q) { return map.latLngToContainerPoint(q); });
    var reach = Math.max(6, (line.options.weight || 3) / 2 + 3, hollowReachPx(g));
    for (var i = 0; i + 1 < pts.length; i++) {
      var d = L.LineUtil.pointToSegmentDistance(p, pts[i], pts[i + 1]);
      if (d <= reach && d < bestD) { best = id; bestD = d; }
    }
  });
  return best;
}

// A click with no tool armed: pick the line, or Shift/Ctrl adds or takes
// it away. True when it was on one.
function lineClicked(e) {
  var id = lineAt(e.latlng);
  if (_lineEditId && id !== _lineEditId) exitLineCorners();
  if (!id) return measureClicked(e);                    // 05l-clicked.js
  var oe = e.originalEvent || {};
  if (oe.shiftKey || oe.ctrlKey || oe.metaKey) {
    toggleSelection({ kind: 'line', id: id });
  } else {
    var had = selectedItems.length === 1 && _selectionContains({ kind: 'line', id: id });
    clickedOn({ kind: 'line', id: id }, true);
    if (had) editLineCorners(id);     // picked already: its corners (V3.85)
  }
  return true;
}

function lineContextMenu(e) {
  var id = lineAt(e.latlng), g = id && hedgerowLayers[id];
  if (!g || !g._lineMenu) return false;
  L.DomEvent.stop(e);
  g._lineMenu(e.originalEvent.clientX, e.originalEvent.clientY);
  return true;
}

// ── A line redrawn, and its corners moved (V3.85, F279) ────────────────────
// Until V3.85 a line could not be moved or reshaped, only removed. A line is
// drawn again from what it was drawn with (05b-yard.js keeps it on the group
// as _lineCfg), so its length, label and right-click menu follow it.
function redrawLine(id, pts) {
  var g = hedgerowLayers[id], cfg = g && g._lineCfg, keep = currentMode;
  if (!cfg || !pts || pts.length < 2) return;
  loadHedgerow(Object.assign({}, cfg, { points: pts, hedge_id: id }));
  if (currentMode !== keep) setMode(keep);     // loadHedgerow ends in 'none'
}

var _lineEditId = null, _lineHandles = [];

// A handle on every corner; drag one and the line follows, and Python is told
// the new corners when it is let go (one undo step).
function editLineCorners(id) {
  exitLineCorners();
  var g = hedgerowLayers[id], line = g && g._lineMain;
  if (!line) return;
  _lineEditId = id;
  var pts = line.getLatLngs().map(function (p) { return [p.lat, p.lng]; });
  pts.forEach(function (pt, i) {
    var h = L.marker(pt, { draggable: true, keyboard: false, icon: L.divIcon({
      className: 'sp-line-handle', iconSize: [12, 12] }) }).addTo(map);
    h.on('drag', function () {
      var at = h.getLatLng();
      pts[i] = [at.lat, at.lng];
      var cur = hedgerowLayers[id] && hedgerowLayers[id]._lineMain;
      if (cur) cur.setLatLngs(pts);
    });
    h.on('dragend', function () {
      redrawLine(id, pts.slice());
      if (bridge && bridge.onLineGeomChanged)
        bridge.onLineGeomChanged(id, JSON.stringify(pts));
      editLineCorners(id);              // the redrawn line's handles
    });
    _lineHandles.push(h);
  });
}

function exitLineCorners() {
  _lineHandles.forEach(function (h) { try { map.removeLayer(h); } catch (e) {} });
  _lineHandles = [];
  _lineEditId = null;
}

document.addEventListener('keydown', function (ev) {
  if (ev.key === 'Escape' && _lineEditId) exitLineCorners();
});
