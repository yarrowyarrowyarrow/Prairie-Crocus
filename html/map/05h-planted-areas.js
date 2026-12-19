// html/map/05h-planted-areas.js — the planted areas switched off (V4.37, F379).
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
