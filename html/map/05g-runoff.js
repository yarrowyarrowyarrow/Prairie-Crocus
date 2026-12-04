// html/map/05g-runoff.js — where each downspout's water runs (V3.83, F281).
//
// Python follows the water (src/runoff.py, on the finest ground heights to be
// had, src/site_heights.py) and hands the whole list here a moment after any
// change and after every full redraw (src/runoff_flow.py), so this only draws:
// a dashed blue line from where the water lands to where it goes, a small
// drop where it starts, and, where a rain garden would catch it, a dashed
// circle at the size the roof asks for. A click on the circle, with no tool
// chosen, asks Python to add that rain garden (bridge.onRainGardenOffered);
// the Yard tab's Downspout row has the same as a button, for the keyboard.
// The line and the drop take no clicks; the circle sits in a pane above the
// plants' canvas so it can take one.
//
// V3.87 (F298): the water goes round what stands on the ground (Python's
// src/runoff_ground.py), so this draws three more things Python hands over:
// `lead`, the extension from the downspout to where the water lands, as a
// solid grey-blue pipe; `overflow`, where a full rain garden or pond spills,
// dotted; and an orange end where the water stands against a wall
// (`ends: 'against'`), a foundation's problem, said in the Yard tab.

    var _runoffLayer = null, _runoffItems = [];

    function _runoffPane() {
      if (!map.getPane('runoffPane')) {
        var pane = map.createPane('runoffPane');
        pane.style.zIndex = 640;           // over the plants' canvas (400s)
      }
      return 'runoffPane';
    }

    // Whether a click on the circle may add a rain garden: only with no
    // tool chosen, or the selection tool, so a click while placing plants
    // places a plant.
    function runoffClickable(mode) {
      return mode === 'none' || mode === 'select' || !mode;
    }

    function setRunoff(list) {
      _runoffItems = list || [];
      if (typeof map === 'undefined' || !map) return;
      var pane = _runoffPane();
      if (_runoffLayer) map.removeLayer(_runoffLayer);
      _runoffLayer = L.layerGroup();
      _runoffItems.forEach(function(r) {
        if (r.lead && r.lead.length > 1) {
          L.polyline(r.lead, {
            pane: pane, interactive: false, color: '#607d8b', weight: 4,
            opacity: 0.95, lineCap: 'butt'
          }).addTo(_runoffLayer);
        }
        if (r.path && r.path.length > 1) {
          L.polyline(r.path, {
            pane: pane, interactive: false, color: '#1e88e5', weight: 3,
            opacity: 0.9, dashArray: '6 5', lineCap: 'round'
          }).addTo(_runoffLayer);
          var end = r.path[r.path.length - 1];
          var wall = r.ends === 'against';
          L.circleMarker(end, {
            pane: pane, interactive: false, radius: wall ? 6 : 4,
            color: wall ? '#ef6c00' : '#1e88e5', weight: 2,
            fillColor: wall ? '#ffcc80' : '#bbdefb', fillOpacity: 1
          }).addTo(_runoffLayer);
        }
        if (r.overflow && r.overflow.length > 1) {
          L.polyline(r.overflow, {
            pane: pane, interactive: false, color: '#26a69a', weight: 3,
            opacity: 0.9, dashArray: '1 6', lineCap: 'round'
          }).addTo(_runoffLayer);
        }
        if (r.start) {
          L.circleMarker(r.start, {
            pane: pane, interactive: false, radius: 3, color: '#0d47a1',
            weight: 1, fillColor: '#1e88e5', fillOpacity: 1
          }).addTo(_runoffLayer);
        }
        if (r.spot) {
          var c = L.circle([r.spot.lat, r.spot.lng], {
            pane: pane, radius: r.spot.r, color: '#00796b', weight: 2,
            dashArray: '5 4', fillColor: '#4db6ac', fillOpacity: 0.15
          });
          c.bindTooltip('A rain garden here would catch this downspout’s ' +
                        'water. Click to add it.', { sticky: true });
          c.on('click', function(e) {
            if (!runoffClickable(typeof currentMode === 'undefined'
                                 ? 'none' : currentMode)) return;
            if (e && e.originalEvent) L.DomEvent.stop(e);
            if (typeof bridge !== 'undefined' && bridge &&
                bridge.onRainGardenOffered) {
              bridge.onRainGardenOffered(r.key);
            }
          });
          c.addTo(_runoffLayer);
        }
      });
      _runoffLayer.addTo(map);
    }

    function runoffItems() { return _runoffItems; }

    if (typeof module !== 'undefined') {
      module.exports = { runoffClickable: runoffClickable };
    }
