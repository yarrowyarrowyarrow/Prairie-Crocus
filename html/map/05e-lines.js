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
  Object.keys(hedgerowLayers).forEach(function (id) {
    var line = hedgerowLayers[id] && hedgerowLayers[id]._lineMain;
    if (!line || !line._restStyle) return;
    var rest = line._restStyle;
    line.setStyle(_selectionContains({ kind: 'line', id: id })
      ? { color: '#fdd835', weight: rest.weight + 2, opacity: 1 }
      : rest);
  });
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
    var reach = Math.max(6, (line.options.weight || 3) / 2 + 3);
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
  if (!id) return false;
  var oe = e.originalEvent || {};
  if (oe.shiftKey || oe.ctrlKey || oe.metaKey) {
    toggleSelection({ kind: 'line', id: id });
  } else {
    selectedItems = [{ kind: 'line', id: id }];
    _refreshSelectionVisuals();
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
