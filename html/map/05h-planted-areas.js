// html/map/05h-planted-areas.js — what is taken off the map and stays in the
// design: the planted areas (V4.37, F379), and the outlines (V5.13, F497;
// below).
//
// The owner, on the example park: the areas "interfere a bit with selecting a
// plant as they lay over top so they should be able to be toggled off." View
// → Planted Areas (src/map_furniture_flow.py) takes the ground plants stand
// in off the map: a drawn area Python marked `planted` (src/planted_areas.py:
// a bed, a meadow, a mulched area, never a raised bed or a path). Off the
// map it takes no click, and the selection box and Select All leave it
// (01-core.js and 04-tools.js ask whether a layer is on the map).
//
// An area drawn or loaded while they are off goes off too: finishShape
// (05-features.js) is every area's way onto the map, so it is asked here
// after each. A classic script, loaded after 05-features.js.

var _plantedAreasShown = true;

function _isPlantedArea(shapeId) {
  var poly = typeof _getShapePolygon === 'function' && _getShapePolygon(shapeId);
  return !!(poly && poly._shape && poly._shape.planted);
}

function setPlantedAreasVisible(visible) {
  _plantedAreasShown = !!visible;
  var dropped = false;
  Object.keys(shapeLayers).forEach(function (id) {
    var g = shapeLayers[id];
    if (!g || !_isPlantedArea(id)) return;
    if (_plantedAreasShown) { if (!map.hasLayer(g)) g.addTo(map); return; }
    if (map.hasLayer(g)) map.removeLayer(g);
    for (var i = selectedItems.length - 1; i >= 0; i--)       // never picked unseen
      if (selectedItems[i].kind === 'shape' && selectedItems[i].shapeId === id) {
        selectedItems.splice(i, 1); dropped = true;
      }
  });
  if (dropped) _refreshSelectionVisuals();
}

var _finishShapeShown = finishShape;
finishShape = function () {
  _finishShapeShown.apply(this, arguments);
  if (!_plantedAreasShown) setPlantedAreasVisible(false);
};

// ── The outlines (V5.13, F497) ──────────────────────────────────────────────
// The View row's Outline took off the yard's own line, and the owner, on the
// example park: "there are also smaller boundary outlines that I would like to
// be able to toggle off in the same way." The line round each bed, path and
// lawn goes with it now, and its colour stays, so the ground still reads. A
// line is drawn all the same round what is picked, or having its corners moved;
// round what stands up (a house is its walls); and round what is filled so
// faintly that without one it would be gone.
//
// The switch is remembered here, so what is drawn, loaded or redrawn while it
// is off (an undo redraws the whole design) is off too.

var _outlinesShown = true;

function areaLineShows(sh, picked) {
  return _outlinesShown || !!picked || shapeEditId === sh.id ||
    sh.heightM > 0 || sh.fillOpacity < 0.1;
}

// One yard's outline, its lengths and its area, on the map or off it.
function showOutline(b) {
  [b.layer, b.labelsLayer, b.areaLabel].forEach(function (l) {
    if (!l) return;
    if (_outlinesShown) l.addTo(map); else map.removeLayer(l);
  });
}

function setBoundaryVisible(visible) {
  _outlinesShown = !!visible;
  boundaries.forEach(showOutline);
  _refreshSelectionVisuals();                         // the areas (01-core.js)
}
