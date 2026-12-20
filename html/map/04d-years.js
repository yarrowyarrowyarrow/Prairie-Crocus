// html/map/04d-years.js — a year of the planting picked on the map, and what
// is picked moved to a year (V4.37, F378).
//
// A design's planting can be split over several years (src/planting_years.py;
// Design › Over time). The map is where a person sees which plants a year is,
// and where they pick the ones to move:
//
// * selectStage: Python names a year's plants (by where they stand), its
//   beds and its things, and they become the selection, lit as any is.
// * stageSelection: what is picked is named back to Python with the year it
//   should go in, through the call a drag makes (onSelectionDragged, with
//   `stage_year` and nothing moved), so it is one undo step there.
//
// A classic script, loaded after 04c-group-turn.js; it uses 04b-move.js's
// selectionMovers.

function _spotKey(lat, lng) { return (+lat).toFixed(7) + ',' + (+lng).toFixed(7); }

// Returns how many things were picked.
function selectStage(spots) {
  var want = {};
  ((spots && spots.plants) || []).forEach(function (p) { want[_spotKey(p[0], p[1])] = true; });
  selectedItems = [];
  Object.keys(plantMarkers).forEach(function (mid) {
    var c = plantMarkers[mid];
    if (c && c._pd && want[_spotKey(c._pd.lat, c._pd.lng)]) selectedItems.push(c._pd);
  });
  ((spots && spots.shapes) || []).forEach(function (id) {
    if (shapeLayers[id] && map.hasLayer(shapeLayers[id]))
      selectedItems.push({ kind: 'shape', shapeId: id });
  });
  var objects = (spots && spots.objects) || [];
  Object.keys(structureMarkers).forEach(function (sid) {
    var st = structureMarkers[sid] && structureMarkers[sid]._pdObject;
    if (!st) return;
    for (var i = 0; i < objects.length; i++) {
      var o = objects[i];
      if (o[0] === st.structId && Math.abs(o[1] - st.lat) < 1e-7 &&
          Math.abs(o[2] - st.lng) < 1e-7) {
        selectedItems.push({ kind: 'structure', structureId: sid,
                             structId: st.structId, lat: st.lat, lng: st.lng });
        break;
      }
    }
  });
  _refreshSelectionVisuals();
  return selectedItems.length;
}

// Tell Python that what is picked goes in in `year`. Returns how many things
// were named (0 tells nobody).
function stageSelection(year) {
  var s = selectionMovers(true);
  var out = { stage_year: +year, dlat: 0, dlng: 0, structures: [], shapes: [],
              lines: [], measurements: [], notes: [], stayed: s.stayed,
              plants: { originals: [], moved: [] } };
  var n = 0;
  s.movers.forEach(function (m) {
    if (m.kind === 'plant') {
      out.plants.originals.push({ markerId: m.pd.markerId, plantId: m.pd.plantId,
                                  lat: m.pd.lat, lng: m.pd.lng });
    } else if (m.kind === 'structure') {
      out.structures.push([m.st.structId, m.st.lat, m.st.lng]);
    } else if (m.kind === 'shape') {
      out.shapes.push(m.item.shapeId);
    } else if (m.kind === 'line') {
      out.lines.push(m.item.id);
    } else { return; }
    n++;
  });
  if (bridge && bridge.onSelectionDragged) bridge.onSelectionDragged(JSON.stringify(out));
  return n;
}
